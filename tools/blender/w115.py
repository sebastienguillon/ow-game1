"""Mercedes-Benz 220 D of 1975 (W115 in its second form, from September 1973 on): the diesel saloon of the Paris taxi ranks. Run as in carkit.py.

Measured in twelve photos of eleven cars at once. What makes the shape: an upright cabin with wide bright strips up both pillars, a long bonnet
whose middle rises to a low, pointed grille in a chrome shell, tall single lamps that bulge like barrels in chrome frames, one moulding
all around the car, and wide ribbed tail lamps under it.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from classic_wheels import mesh
from family import *

AXLE, TRACK, RADIUS = 1.375, (.724, .720), .318
FRONT, REAR = 2.030, -2.475
SEAT_AT = (.360, -.060, .490)
PLATE_TEXT = "7352 MD 75"
LAG = .090   # how far the bonnet's edge beside the grille lies behind its middle

# Heights, over the place along the car. C: the middle of bonnet, roof and boot. J: the joint beside the bonnet. K: the crest of the wing.
C = Curve((.60, .976), (1.00, .973), (1.10, .971), (1.27, .966), (1.443, .955), (1.617, .942), (1.705, .932), (1.794, .920), (1.884, .904), (1.974, .885), (FRONT, .870))
J = Curve((.60, .967), (.90, .959), (1.10, .951), (1.30, .940), (1.50, .927), (1.64, .913), (1.75, .892), (1.80, .876), (1.847, .853), (1.876, .831), (1.905, .808), (1.932, .787), (1.940, .779))
K = Curve((.60, .972), (.80, .967), (.95, .962), (1.11, .957), (1.27, .951), (1.43, .943), (1.51, .936), (1.59, .927), (1.674, .917), (1.757, .904), (1.84, .888), (1.89, .872), (1.943, .850))
ROOF = Curve((-1.80, .890), (-1.70, .980), (-1.66, 1.013), (-1.50, 1.157), (-1.33, 1.308), (-1.255, 1.372), (-1.225, 1.384), (-1.18, 1.392), (-1.11, 1.403), (-.97, 1.419), (-.83, 1.430), (-.60, 1.441), (-.40, 1.446), (-.20, 1.445),
             (0, 1.440), (.15, 1.432), (.30, 1.420), (.40, 1.406), (.45, 1.395), (.60, 1.36))
DECK = Curve((-2.50, .700), (-2.460, .750), (-2.443, .800), (-2.432, .840), (-2.422, .862), (-2.408, .880), (-2.390, .892), (-2.36, .902), (-2.30, .914), (-2.15, .938), (-2.0, .957), (-1.85, .971), (-1.70, .981), (-1.5, .990))
# Where the tail stands behind its lowest line, by height, and how much its corners lie ahead of the middle at x = .70.
LEAN = Curve((.36, .036), (.46, .030), (.54, .024), (.60, .015), (.66, .004), (.70, 0), (.73, .006), (.764, .020), (.80, .032), (.845, .046), (.863, .054), (.88, .068), (.90, .088), (.95, .10))
BOW_B = Curve((.36, .020), (.68, .012), (.73, .020), (.80, .045), (.835, .058), (.863, .070), (.90, .075), (1.0, .075))
# The flank: half widths, and the heights of its foot, of the moulding and of the crest below the windows, which runs along both wings.
WIDTH = Curve((REAR, .700), (-2.471, .722), (-2.463, .740), (-2.450, .753), (-2.430, .763), (-2.40, .770), (-2.34, .779), (-2.23, .792), (-2.0, .812), (-1.7, .832), (-1.187, .848), (-.286, .855), (.30, .853), (.685, .846), (1.0, .839), (1.3, .831),
              (1.6, .8195), (1.75, .8095), (1.85, .7990), (1.94, .7865))
BOTTOM = Curve((REAR, .386), (-2.455, .388), (-2.42, .399), (-2.38, .407), (-2.32, .403), (-2.22, .392), (-2.06, .372), (-1.96, .362), (-1.87, .356), (-1.80, .354), (-1.74, .300), (-1.0, .286), (.93, .286), (1.60, .300), (1.68, .400), (1.74, .425), (1.80, .425), (1.836, .425), (1.875, .432), (1.90, .455), (1.94, .500))
STRIP = Curve((-2.43, .706), (-2.396, .711), (-2.183, .719), (-1.963, .727), (-1.589, .737), (-1.187, .743), (-.717, .743), (-.27, .745), (0, .746), (.71, .747), (1.07, .746), (1.383, .741), (1.706, .732), (1.94, .722))
CREST = Curve((-2.43, .820), (-2.34, .858), (-2.28, .871), (-2.11, .889), (-1.8, .907), (-1.5, .919), (-1.2, .927), (-.89, .932), (-.57, .935), (-.07, .935), (.364, .934), (.72, .932), (.99, .924), (1.08, .921), (1.267, .911), (1.455, .901), (1.645, .888),
              (1.742, .876), (1.839, .861), (1.89, .851), (1.94, .840))


def forward(s):
    return smooth(1.50, FRONT, s)


def aft(s):
    return smooth(-2.12, REAR, s)


def lag(x):
    """The bonnet's front edge seen from above: round in the middle, straight from the grille to the lamps."""
    t = (abs(x) / .345) ** 2
    return LAG * t / (1 + t ** 4) ** .25


def true(s):
    """Where the flank of a station lies along the car."""
    return s - LAG * forward(s) + .016 * aft(s)


def pane(z):
    """Half width in the plane of the side windows."""
    return .769 - (z - .978) * .322


def w(inward):
    """Half width of the flank, `inward` of its widest line. Towards the lamp the shoulder gets as square as the lamp's frame."""
    return lambda s: WIDTH(true(s)) - inward * (1 - .74 * smooth(1.60, 1.935, true(s)))


low = lambda s: BOTTOM(true(s))
tuck = lambda doors, tail: lambda s: w(doors + (tail - doors) * smooth(-1.70, -1.84, s))(s)   # how far the foot of the flank is drawn in: much under the doors, little behind the rear wheel
strip_z = lambda d: lambda s: STRIP(true(s)) + d
crest_z = lambda d: lambda s: CREST(true(s)) + d


def bulge(t, inward, fine=False):
    return Line(lambda s: STRIP(true(s)) * (1 - t) + CREST(true(s)) * t, w(inward), 2, fine=fine)


def upper(z, fine=False):
    """The plane of the windows. Beside the bonnet and the boot nothing is left of it: there the wing just leans inwards above its crest."""
    def x(s):
        k = max(smooth(-1.62, -2.05, s), smooth(1.40, 1.75, s))
        return (pane(z) - .012 * smooth(-1.25, -1.60, s)) * (1 - k) + k * (w(.0675)(s) - .45 * (z - CREST(true(s)) - .022))
    return Line(z, x, 2, fine=fine)


LINES = [Line(low, tuck(.062, .034), 1), Line(lambda s: low(s) + .016, tuck(.046, .020), 1, fine=True), Line(lambda s: max(low(s) + .045, .345), tuck(.017, .009), 1), Line(lambda s: max(low(s) + .09, .440), tuck(.0075, .0045), 1, fine=True),
         Line(lambda s: max(low(s) + .14, .565), w(.0015), 1), Line(strip_z(-.030), w(0), 1), Line(strip_z(0), w(0), 1, fine=True), bulge(.30, .0065, True), bulge(.55, .0155), bulge(.78, .0300, True), Line(crest_z(-.0075), w(.0435), 1, fine=True),
         Line(crest_z(0), w(.0510), 1, True), Line(crest_z(.0055), w(.0590), 1, fine=True), Line(crest_z(.022), w(.0675), 2), upper(1.000), upper(1.12, True), upper(1.26), upper(1.42)]


class Screen(Windscreen):
    """The pillar keeps its straight edge, but only close to the screen: further down lies the door, which knows nothing of it."""

    def flank(self, x, y):
        straight, (_, _, zh, _, _), (_, _, zf, _, _) = super().flank(x, y), *self.lines[:2]
        if straight is x:
            return x
        z0 = zh + (zf - zh) * min(max((y - self.head) / (self.foot - self.head), 0), 1)
        return lambda z: x(z) + (straight(z) - x(z)) * smooth(z0 - .14, z0 - .03, z)


GLASS_AT = Screen((.624, .276, 1.387, .165, .010), (.770, .655, .966, .245, .007), (.650, .905, .095), ((.777, .966), (.640, 1.387)), .036, (.030, .045), reach=1.06)


HOOD_EDGE = Curve((.90, .652), (1.10, .654), (1.50, .640), (1.64, .629), (1.75, .616), (1.80, .604), (1.847, .585), (1.876, .571), (1.932, .561))   # half the width of the bonnet, up to its joint
HOOD_FRONT = Curve((0, 0), (.06, .004), (.115, .015), (.17, .045), (.214, .09), (.26, .16), (.295, .245), (.32, .33), (.340, .45), (.360, .62), (.385, .775), (.42, .875), (.47, .945), (.52, .98), (.561, 1))   # how it falls to the sides at its front edge
ROOF_BOW = Curve((-1.80, .20), (-1.70, .235), (-1.25, .195), (-1.02, 0))


def hood(x, s):
    """The bonnet between its middle and the joint, and the wing outside of it. In front the middle stands out as wide as the grille."""
    a, y = abs(x), s - forward(s) * lag(x)
    xj = HOOD_EDGE(y)
    c, j = C(s), J(true(s))
    if a <= xj:
        u = a / xj
        front = HOOD_FRONT(a)
        k = smooth(1.15, 1.98, s)
        return c - (c - j) * (u * u * (1 - k) + front * k)
    k = K(true(s))
    return j + (k - j) * smooth(0, 1, (a - xj) / (.716 - xj)) ** .8 - .30 * max(a - .716, 0)


def boot(x, y):
    return DECK(y - .070 * (x / .70) ** 2 * smooth(-1.90, -2.33, y)) - .075 * x * x * (1 - .75 * smooth(-2.0, -2.36, y))


def top(x, s):
    if s > .60:
        return hood(x, s)
    if s < -1.80:
        z, b = .90, aft(s)
        for _ in range(12):
            z = .5 * z + .5 * boot(x, s + b * (LEAN(z) + BOW_B(z) * (x / .70) ** 2))
        return z
    bow = ROOF_BOW(s)
    roof = ROOF(s - bow * x * x) - float(np.interp(s, [-1.70, -1.25, -.9, .2, .45], [.02, .055, .075, .078, .05])) * x * x
    return max(roof, boot(x, s)) if s < -1.55 else roof


def corner(s):
    front = smooth(.90, 1.10, s)
    rear_ = smooth(-1.72, -1.95, s)
    roof = smooth(.42, .10, s) * smooth(-1.25, -1.05, s)
    return .020 + .018 * front + .020 * rear_ + .030 * roof, .016 + .008 * front + .006 * rear_ + .012 * roof


def warp(x, y, z):
    b = aft(y)
    return x, y - forward(y) * lag(x) + b * (LEAN(z) + BOW_B(z) * (x / .70) ** 2), z


HOOD_AT = [.70, .660, .625, .598, .574, .552, .50, .44, .40, .372, .345, .31, .27, .20, .10, 0]


def across(s):
    """Columns of the top: over the bonnet they stay with its joint, its ridges and the middle."""
    n = len(HOOD_AT)
    even = [(i / (n - 1)) ** 1.25 for i in range(n)]
    if s < .95:
        return even
    x = COACH.flank(s)
    half = x(COACH.edge(s, x)) - corner(s)[0]
    k = smooth(.95, 1.35, s)
    return [0] + [e * (1 - k) + k * max(.02 * i, 1 - a / half) for i, (e, a) in enumerate(zip(even, HOOD_AT)) if 0 < i < n - 1] + [1]


def ends(a, b, n):
    return [a + (b - a) * (1 - math.sin(t)) for t in np.linspace(0, math.pi / 2, n)]


STATIONS = [*np.linspace(REAR, -2.36, 12), *np.linspace(-2.32, -1.92, 6), *np.linspace(-1.86, -1.66, 7), *np.linspace(-1.61, -1.30, 7), *np.linspace(-1.265, -1.10, 7), *np.linspace(-1.00, .05, 8), *np.linspace(.10, .98, 22),
            *np.linspace(1.05, 1.62, 8), *np.linspace(1.67, 1.90, 7), *np.linspace(1.925, FRONT, 8)]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .005, .008, screen=GLASS_AT)
COACH.valley = "deep"
COACH.cols = {None: 8, "far": (2, 0), "tiny": (1, 0)}     # the tail is bowed: with straight rows its upper edge folds over
COACH.few = {"far": [0, .20, .55, 1], "tiny": [0, .45, 1]}

ARCH_F = smooth_line([(1.748, .280), (1.750, .380), (1.749, .432), (1.741, .490), (1.729, .535), (1.711, .579), (1.685, .616), (1.649, .648), (1.597, .672), (1.540, .686), (1.468, .690), (1.388, .689), (1.309, .683), (1.263, .671), (1.218, .651), (1.174, .621),
                      (1.131, .585), (1.088, .545), (1.053, .508), (1.020, .465), (.988, .417), (.962, .374), (.943, .338), (.915, .280)], 2)
ARCH_B = smooth_line([(-.990, .280), (-.998, .346), (-1.004, .395), (-1.012, .438), (-1.026, .482), (-1.045, .526), (-1.070, .567), (-1.098, .597), (-1.132, .617), (-1.180, .630), (-1.240, .636), (-1.300, .638), (-1.358, .637), (-1.435, .630), (-1.496, .616), (-1.549, .597),
                      (-1.601, .569), (-1.646, .535), (-1.684, .501), (-1.721, .460), (-1.752, .418), (-1.780, .380), (-1.806, .340), (-1.840, .280)], 2)
FRONT_GLASS = [(.464, .975, .010), (.2315, 1.341, .030), (.208, 1.351, .012), (-.02, 1.353, .3), (-.254, 1.351, .010), (-.220, .976, .010)]
REAR_GLASS = [(-.322, .976, .010), (-.321, 1.351, .010), (-.55, 1.348, .3), (-.76, 1.341, .3), (-.872, 1.331, .04), (-.922, 1.303, .05), (-.978, 1.243, .3), (-1.053, 1.153, .3), (-1.130, 1.058, .3), (-1.196, .975, .010)]
BACKLIGHT = mirror_x([(0, 1.364, .5), (.30, 1.359, .3), (.50, 1.349, .2), (.618, 1.336, .055), (.724, .982, .022), (.36, .987, .3), (0, .990, .5)])
REAR_WELL = .56   # how far from the middle the rear wheel wells begin


def wider(path, d=.030):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the flare."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.30, top_, p[1]))) for p in path]


CAR = Family(COACH, (ARCH_F, ARCH_B), [FRONT_GLASS, REAR_GLASS], GLASS_AT.outline(), BACKLIGHT, (-1.62, .80, .285, (-.92, .72)), .47, .336, (.013, .034, .026), (None, None), .012, .045, lips=(None, None), rubber=(TIRE, TIRE))

FRONT_DOOR = [(.578, .958), (.618, .951), (.653, .938), (.676, .917), (.690, .890), (.700, .854), (.705, .810), (.708, .772), (.713, .752), (.711, .727), (.709, .678), (.705, .618), (.700, .544), (.693, .476), (.688, .411), (.683, .353)]
MIDDLE = [(-.273, .968), (-.279, .950), (-.283, .920), (-.287, .874), (-.289, .835), (-.285, .796), (-.277, .773), (-.268, .755), (-.268, .730), (-.274, .703), (-.279, .662), (-.281, .601), (-.283, .533), (-.287, .456), (-.291, .393), (-.291, .353)]
REAR_DOOR = [(-1.225, .966), (-1.226, .941), (-1.221, .904), (-1.208, .857), (-1.192, .798), (-1.179, .750), (-1.170, .724), (-1.158, .708), (-1.135, .695), (-1.090, .678), (-1.050, .661), (-1.017, .640), (-.990, .614), (-.966, .578), (-.946, .531), (-.934, .484),
             (-.927, .423), (-.923, .353)]
A_FRONT = [(.624, .974), (.559, 1.051), (.464, 1.155), (.397, 1.254), (.340, 1.318), (.303, 1.352)]   # both edges of the wide strip on the screen pillar, in side view
A_REAR = [(.553, .976), (.498, 1.054), (.455, 1.112), (.390, 1.205), (.330, 1.278), (.262, 1.352)]
GUTTER = [(.300, 1.366), (.262, 1.379), (.220, 1.387), (.150, 1.390), (0, 1.392), (-.29, 1.394), (-.555, 1.392), (-.72, 1.389), (-.80, 1.386), (-.865, 1.380)]
C_FRONT = [(-.865, 1.369), (-.905, 1.355), (-.945, 1.327), (-.990, 1.280), (-1.041, 1.219), (-1.125, 1.121), (-1.190, 1.028), (-1.224, .976)]
C_REAR = [(-.865, 1.389), (-.915, 1.380), (-.962, 1.354), (-1.010, 1.306), (-1.060, 1.250), (-1.140, 1.156), (-1.215, 1.056), (-1.268, .976)]
BONNET = [(.650, .905), (.655, 1.10), (.650, 1.30), (.640, 1.50), (.629, 1.64), (.616, 1.75), (.604, 1.80), (.585, 1.847), (.571, 1.876), (.565, 1.905)]
LID = [(.7135, -1.618), (.707, -1.655), (.700, -1.700), (.680, -1.76), (.665, -1.84), (.652, -1.98), (.645, -2.10), (.646, -2.25), (.6475, -2.280)]
FOOT = Frame((0, -1.70, .98), (1, 0, 0), (0, 1, -1), Vector((0, 1, 1)).normalized())   # a drawing board that looks down into the bend at the foot of the rear window
FLAP = [(.2705, .5410), (.4560, .5410), (.4560, .6815), (.2705, .6815)]
NOTCH = [(-.494, .34), (-.480, .388), (-.460, .406), (-.425, .4135), (-.345, .4135), (-.318, .402), (-.302, .382), (-.296, .34)]   # in the apron, over the exhaust
ASLANT = Frame((0, -2.40, .87), (1, 0, 0), (0, 1, -1), Vector((0, 1, 1)).normalized())
LID_EDGE = [(.6475, .110), (.6490, .080), (.6500, .047), (.6520, .0226), (.6548, -.0165)]
LID_FACE = [(.6547, .8312), (.657, .790), (.661, .746), (.660, .7255)]

# The lamp unit in front view: its glass, and the chrome frame around it.
GLASS_F = [(.6045, .5505, .020), (.7590, .5515, .020), (.7700, .690, .3), (.7640, .8365, .036), (.5945, .8335, .036), (.5890, .690, .3)]
FRAME_F = [(.5920, .5385, .026), (.7770, .5395, .028), (.7875, .690, .3), (.7825, .8495, .050), (.6900, .8630, .16), (.5800, .8500, .045), (.5775, .690, .3)]
# The grille: outline of the shell where it meets the bonnet, and of its opening.
SHELL = [(.338, .5250, .016), (.350, .660, .3), (.3605, .800, .034), (.300, .8490, .060), (.214, .8640, .3), (.115, .8715, .3), (0, .8740, .5)]
OPENING = [(.3275, .5365, .010), (.3365, .670, .3), (.3440, .8060, .024), (.17, .8060, .3), (0, .8060, .5)]


def mirrored_ring(half, n=6):
    """A closed outline from its right half, which runs from the foot up to the middle."""
    right = half + [(-p[0], *p[1:]) for p in half[-2::-1]]
    return rounded(right, .02, n)


def flare(skin, path, wide=.072):
    """The rolled edge of a wheel arch. Over the top of the wheel it stands out from the flank like a soft wave, on the way down it fades into the panel (gone 43 cm above
    the road), and it ends level with the lower edge of the body. The metal is folded in by 2 cm, behind that the well is black."""
    line = resample(path, .008, False)
    outs = []
    for i in range(len(line)):
        t = line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]
        outs.append(Vector((t.y, -t.x)).normalized())
    over = lambda p: p.y - max(BOTTOM(p.x) + .003, .338)

    def lane(u):
        """The line beside the arch at a distance u, from floor to floor, as a function of 0..1."""
        pts = [p + o * u for p, o in zip(line, outs)]
        inside = [i for i, p in enumerate(pts) if over(p) >= 0]
        a, b = inside[0], inside[-1]
        a = a - over(pts[a]) / (over(pts[a]) - over(pts[a - 1])) if a else 0
        b = b + over(pts[b]) / (over(pts[b]) - over(pts[b + 1])) if b < len(pts) - 1 else b

        def at_(s):
            k = min(max(a + (b - a) * s, 0), len(pts) - 1.001)
            return pts[int(k)].lerp(pts[int(k) + 1], k % 1), outs[int(k)]
        return at_
    # (distance from the edge, how far it stands out over the wheel, and where the wave has died out)
    wave = ((-.0010, -.0190, -.0190), (-.0015, .0035, .0006), (.0030, .0092, .0014), (.0170, .0112, .0013), (.034, .0086, .0010), (.052, .0036, .0005), (wide, -.0008, -.0008))
    lanes = [lane(max(u, .002)) for u, _, _ in wave]
    n = round(sum((q - p).length for p, q in zip(line, line[1:])) / .050)
    steps = sorted({0, .010, .022, .036, 1 - .036, 1 - .022, 1 - .010, 1} | {i / n for i in range(2, n - 1)})
    rows, inner = [], []
    for s_ in steps:
        a = smooth(.43, .60, lanes[0](s_)[0].y)
        row = []
        for (u, h, flat), at_ in zip(wave, lanes):
            p, out = at_(s_)
            hit = next(filter(None, (SIDE_R.shoot(skin, p + Vector((0, up))) for up in (0, .002, .004, .008))))
            back = min(u - .002, 0)
            row.append(Vector((hit[0].x + flat + (h - flat) * a, p.x + out.x * back, p.y + out.y * back)))
        rows.append(row)
        inner.append([row[0] + Vector((-.042, 0, 0)), row[0]])
    look = Vector((0, (line[0].x + line[-1].x) / 2, .3)) - rows[len(rows) // 2][0]
    out = [sheet(rows, PAINT, SIDE_R.d), sheet(inner, TIRE, -Vector((0, look.y, look.z)))]
    # The simplifier has to keep the points where two marks (UV.y, which the game doesn't read) meet: every third row, or the arch gets corners from 16 m on.
    for o, across in zip(out, (len(wave) - 1, 1)):
        o.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [3 + f.index // across // 3 % 2 for f in o.data.polygons])
    return out


def dark_wells(hull):
    """Hardly any light gets into the wheel wells."""
    bare = {i for f in hull.data.polygons if hull.data.materials[f.material_index] != mat(TIRE) for i in f.vertices}
    deep = [any(min(p[0] for p in a) - .05 < v.co.y < max(p[0] for p in a) + .05 for a in (ARCH_F, ARCH_B)) and abs(v.co.x) > .44 and v.index not in bare for v in hull.data.vertices]
    dimmed(hull, [.06 if d else 1 for d in deep])


def shell(parts, panes):
    """As `Family.shell`, but the foot of the screen lies lower than the bonnet before it: rays from the front would lay its rubber and glass on the bonnet."""
    hull = COACH.hull()
    skin, screen = Skin(hull), behind(hull, lambda x: GLASS_AT.y(1, x) + .015)
    front, rear_ = rounded(CAR.screen, CAR.round_screen), rounded(CAR.backlight, CAR.round_screen)
    sides_ = [rounded(line, CAR.round_glass) for line in CAR.glass]
    room = COACH.room(*CAR.room[:3], shelf=CAR.room[3], close=True, bowed=True)
    cut(room, wheel_houses(wider(ARCH_B), REAR_WELL, CABIN, CAR.houses))   # not `CAR.space`: these rear wells begin further out than those in front
    wells = tub(wider(ARCH_F), CAR.inner) + tub(wider(ARCH_B), REAR_WELL)
    for o in wells:
        o.data.materials[0] = mat(TIRE)   # the satin TRIM mirrors the sky in there
    cuts = [room] + wells
    for line in sides_:
        cuts += hole(line)
    cuts += [pocket(screen, FROM_FRONT, front, .20, TRIM, .09), pocket(skin, FROM_BACK, rear_, .20, TRIM, .09)]
    cuts += [prism([tuple(p) for p in mirrored_ring([(.340, .545, .01), (.350, .660, .3), (.345, .800, .02), (.17, .815, .3), (0, .820, .5)])], "y", 1.86, 2.2, TRIM)]
    beside = rounded([(.376, .530, .001), (.5785, .530, .001), (.5785, .7735, .004), (.376, .7735, .026)], .02, 5)
    cuts += [prism([(s * p.x, p.y) for p in beside], "y", 1.885, 2.2, TRIM) for s in SIDES]
    cuts.append(prism(NOTCH, "y", -2.60, -2.20, TIRE))
    carve(hull, cuts, CAR.sill, under=-.9)
    dark_wells(hull)
    parts.append(hull)
    right = flare(skin, ARCH_F) + flare(skin, ARCH_B)
    for line in sides_:
        g, seal = glaze(skin, SIDE_R, line, CAR.seal[0], rubber=TIRE)
        panes += both([g])
        right += seal
    for s, f, line, wide in ((screen, FROM_FRONT, front, CAR.seal[1]), (skin, FROM_BACK, rear_, CAR.seal[2])):
        g, seal = glaze(s, f, line, wide, None, .12, rubber=TIRE)
        panes.append(g)
        parts += seal
    parts.append(ribbon(screen, FROM_FRONT, rounded(GLASS_AT.outline(.0085), .045), .013, RIM, .0062, True, .035, .003))
    parts.append(ribbon(skin, FROM_BACK, rear_, .012, RIM, .0062, True, .035, .003))
    parts += both(right)
    return skin, screen


def gap(skin, line, width=.0055, frame=FROM_TOP, lift=.0016):
    """A joint across rounded metal: a little proud and in short steps, or it sinks into the facets."""
    return ribbon(skin, frame, line, width, TIRE, lift, step=.015)


def loft(skin, frame, one, other, material, n=18, lift=.0035, crown=.004):
    """A strip between two lines on the skin, for trim whose width changes."""
    a, b = resample(smooth_line(one, 4), .01, False), resample(smooth_line(other, 4), .01, False)
    rows, p = [], on(skin, frame)
    for i in range(n + 1):
        u, v = (line[min(int(round(i / n * (len(line) - 1))), len(line) - 1)] for line in (a, b))
        rows.append([p(*u.lerp(v, t), d) for t, d in ((0, -.002), (.04, lift * .8), (.20, lift + crown * .7), (.5, lift + crown), (.80, lift + crown * .7), (.96, lift * .8), (1, -.002))])
    return sheet(rows, material, frame.d)


def moulding(skin, line):
    """The bright strip along the flanks with its rubber insert."""
    return [sweep(skin, SIDE_R, line, [(-.0108, -.004), (-.0108, .0060), (-.0070, .0088), (.0030, .0100), (.0085, .0072), (.0108, -.004)], RIM, False, .13),
            sweep(skin, SIDE_R, [(y, z - .0032) for y, z in line], [(-.0036, .006), (-.0030, .0116), (.0030, .0122), (.0036, .006)], TIRE, False, .13)]


def handle(skin, y, z):
    """The door handle: a bar pointed in front, and a bracket with a round push button below its rear end."""
    p = on(skin, SIDE_R)
    ys = [y + .006, y, y - .012, y - .040, y - .070, y - .140, y - .185, y - .215, y - .222]
    half = [.0015, .0045, .0075, .0110, .0115, .0112, .0112, .0112, .0100]
    out_ = [.006, .012, .018, .026, .029, .030, .029, .026, .020]
    grip = [[p(a, z + h * u, 0) + Vector((o * k, 0, 0)) for u, k in ((-1, .30), (-1, .72), (-.70, .94), (-.1, 1.0), (.55, .94), (1, .66), (1, .30))] for a, h, o in zip(ys, half, out_)]
    parts = [sheet(grip, CHROME, SIDE_R.d)]
    parts.append(sheet([[r[0], r[-1]] for r in grip], TRIM, -SIDE_R.d))
    foot = sheet([[p(y - .062 + dy, z + dz, h) for dz, h in ((-.0135, -.001), (-.0135, .010), (.008, .012), (.008, -.001))] for dy in (.040, .036, .012, .006)], CHROME, SIDE_R.d)
    plate_ = rounded([(y - .220, z - .0375), (y - .158, z - .0375), (y - .150, z + .009), (y - .220, z + .009)], .009, 3)
    parts += [foot, patch("bracket", skin, SIDE_R, plate_, CHROME, .0045, .03), ribbon(skin, SIDE_R, plate_, .003, TRIM, .0010, True, .03)]
    at, nor, _ = SIDE_R.shoot(skin, (y - .189, z - .0125))
    parts.append(turned([(.002, .0165), (.0062, .0165), (.0066, .0140), (.0062, .0125)], 14, TRIM, at, nor))
    parts.append(turned([(.004, .0118), (.0215, .0112), (.0235, .0095), (.0225, .0070), (.0205, 0)], 14, CHROME, at, nor))
    return parts


def sides(skin):
    out = lines(skin, SIDE_R, FRONT_DOOR, MIDDLE, REAR_DOOR, [(.683, .3535), (.10, .3535), (-.291, .3535)], [(-.291, .3535), (-.923, .3535)], [(-1.800, .446), (-1.96, .450), (-2.287, .458)])
    # The gaps around the painted door frames, below the bright strips.
    around_ = [(.541, .980), (.466, 1.066), (.400, 1.150), (.334, 1.236), (.287, 1.296), (.246, 1.347), (.222, 1.366), (.190, 1.3735), (0, 1.376), (-.29, 1.378), (-.55, 1.376), (-.80, 1.370), (-.868, 1.358), (-.910, 1.340), (-.954, 1.303), (-1.020, 1.226), (-1.110, 1.119),
               (-1.176, 1.025), (-1.209, .978)]
    out.append(ribbon(skin, SIDE_R, smooth_line(around_, 4), .010, TIRE, .0008, step=.03))
    out.append(ribbon(skin, SIDE_R, [(-.291, 1.374), (-.283, 1.17), (-.272, .978)], .011, TIRE, .0010, step=.04))
    # Wide strips up the pillars, joined by the drip rail.
    out += [loft(skin, SIDE_R, A_FRONT, A_REAR, RIM), loft(skin, SIDE_R, C_REAR, C_FRONT, RIM)]
    out.append(ribbon(skin, SIDE_R, eaves(COACH, smooth_line(GUTTER, 4), .008), .016, RIM, .0065, step=.03, crown=.004))
    # Posts beside the middle joint and the divider in the rear door.
    for line, wide in (([(-.2690, 1.350), (-.2365, .979)], .017), ([(-.3060, 1.350), (-.3055, .979)], .017)):
        out.append(ribbon(skin, SIDE_R, line, wide, RIM, .0014, step=.05, crown=.003))
    out.append(ribbon(skin, SIDE_R, [(-.8780, 1.329), (-.8850, 1.15), (-.8860, .979)], .021, TIRE, -.0010, step=.05, crown=.0015))
    out.append(ribbon(skin, SIDE_R, [(-.8780, 1.329), (-.8850, 1.15), (-.8860, .979)], .012, RIM, .0015, step=.05, crown=.0035))
    # The bright rail at the foot of the windows; its pieces meet at the door gaps. It goes on around the foot of both screens.
    for a, b in ((.545, -.268), (-.278, -1.222)):
        out.append(strip(skin, SIDE_R, [(y, .9665) for y in np.linspace(a, b, 8)], .0165, .0085, RIM, .10))
    # The moulding, from behind the lamp to the corner of the tail, and the sill's.
    for a, b in ((1.902, .714), (.704, -.265), (-.275, -1.171), (-1.181, -2.370)):
        out += moulding(skin, [(y, STRIP(y)) for y in np.linspace(a, b, 9)])
    p = on(skin, SIDE_R)
    out.append(sheet([[p(y, STRIP(y) + a * k, d * h) for a, d in ((-.0108, -.004), (-.0108, .0060), (-.0070, .0088), (.0030, .0100), (.0085, .0072), (.0108, -.004))] for y, k, h in ((1.902, 1, 1), (1.914, .97, .97), (1.922, .78, .85), (1.927, .42, .55), (1.929, .05, .10))], RIM, SIDE_R.d))
    out += [strip(skin, SIDE_R, [(.940, .3400), (0, .3400), (-.995, .3420)], .0145, .0060, RIM, .20), strip(skin, SIDE_R, [(.940, .3385), (0, .3385), (-.995, .3405)], .0045, .0072, TIRE, .20)]
    for y in (-.046, -.955):
        out += handle(skin, y, .8575)
    return both(out)


def rail(skin, screen):
    """The bright rail goes on from the doors around the foot of the windscreen, and behind the rear window."""
    out, prof = [], ((-.0105, -.002), (-.0105, .0065), (-.006, .0095), (.004, .0095), (.0095, .006), (.0105, -.002))
    # In front: along the lower line of the screen's seal, and back along the pillar's foot to the door.
    rows = []
    path = [(x, GLASS_AT.y(1, x) + .004, None) for x in np.linspace(-.764, .764, 33)]
    pts = []
    for x, y, _ in path:
        h = FROM_TOP.shoot(skin, (x, y))
        pts.append((h[0], h[1]))
    for i, (p, nor) in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]).normalized()
        side = nor.cross(t).normalized()
        if side.y < 0:
            side = -side
        up = (nor + Vector((0, -.35, .25))).normalized()
        rows.append([p + side * a + up * d for a, d in prof])
    out.append(sheet(rows, RIM, (0, -1, -1)))
    foot = [(y, .9665) for y in np.linspace(.548, .672, 6)]
    out += both([strip(skin, SIDE_R, foot, .0165, .0085, RIM, .03)])
    return out + behind_glass(skin)


def below_glass(skin, x, d):
    """A place `d` below the foot of the rear window, measured along the metal, and the normal there."""
    p, nor, _ = FROM_BACK.shoot(skin, (x, float(np.interp(abs(x), [0, .36, .724], [.990, .987, .982]))))
    v, long = (p - FOOT.o).dot(FOOT.v), 0
    while long < d:
        v -= .0015
        q, nor, _ = FOOT.shoot(skin, (x, v))
        long, p = long + (q - p).length, q
    return p, nor


def behind_glass(skin):
    """The bright strip lies right against the rubber of the rear window all the way across, turns the corner and runs on as the strip under the side windows.
    (Laid on at a fixed height it hung over the boot like a wire: in the middle the boot is as high as the foot of the glass.)"""
    way = [below_glass(skin, x, .0215) for x in np.linspace(0, .690, 16)]
    z = way[-1][0].z
    for t in np.linspace(0, math.pi / 2, 8)[1:]:
        v = Vector((math.sin(t), -math.cos(t), 0))
        way.append(skin.hit(Vector((.690, -1.500, z + (.9665 - z) * math.sin(t))) + v * .4, -v)[:2])
    way += [SIDE_R.shoot(skin, (y, .9665))[:2] for y in np.linspace(-1.44, -1.232, 5)]
    for _ in range(3):   # the bend between glass and boot must not tilt single points
        way = [(p, (way[max(i - 1, 0)][1] + n * 2 + way[min(i + 1, len(way) - 1)][1]).normalized()) for i, (p, n) in enumerate(way)]

    def rows(part, prof, grow=0.0):
        out = []
        for i, (p, n) in part:
            t = (way[i + 1][0] - p if i + 1 < len(way) else p - way[i - 1][0]).normalized()
            if not i:
                t, n = Vector((1, 0, 0)), Vector((0, n.y, n.z)).normalized()
            up = n.cross(t).normalized()
            out.append([p + up * a * (1 + grow * 8) + n * (d + grow) for a, d in prof])
        return out
    prof = ((-.0108, -.003), (-.0108, .0052), (-.0070, .0085), (.0010, .0092), (.0050, .0076), (.0062, .0074), (.0098, .0062), (.0108, .0040), (.0108, -.003))
    strip_ = rows(list(enumerate(way)), prof)
    shade_ = rows(list(enumerate(way))[:16], ((-.0165, .0012), (-.0100, .0012)))   # the gap in front of the boot lid
    out = both([sheet(strip_, RIM, (-.3, 1, -1)), sheet(shade_, TIRE, (0, 1, -1))])
    # The two halves meet under a sleeve.
    mid = rows([(0, way[0])], prof, .0011)[0]
    out.append(sheet([[p + Vector((x, 0, 0)) for p in mid] for x in (-.0125, .0125)], CHROME, (0, 1, -1)))
    return out


def lids(skin):
    out = [gap(skin, GLASS_AT.across(1, .650, n=30), lift=.0012)] + both([gap(skin, BONNET), gap(skin, LID), gap(skin, LID_EDGE, frame=ASLANT), gap(skin, LID_FACE, frame=FROM_BACK)])
    out.append(gap(skin, [(x, .7255) for x in np.linspace(-.660, .660, 45)], frame=FROM_BACK))
    return out


def louvres(skin):
    """The slots of the air intake before the screen, pressed into the painted panel, and the two washer jets on the bonnet."""
    out = []
    for i in range(46):
        x = -.440 + i * .880 / 45
        a, b = GLASS_AT.between(.36, x), GLASS_AT.between(.84, x + .012)
        out.append(ribbon(skin, FROM_TOP, [a, b], .0085, TIRE, .0010))
    for x in (.155, -.270):
        at, nor, _ = FROM_TOP.shoot(skin, (x, 1.045))
        out.append(turned([(-.002, .009), (.003, .0085), (.0075, .006), (.0085, 0)], 10, RIM, at, nor))
        out.append(box(at + nor * .0085, (.010, .012, .005), TIRE, .001, 1))
    return out


def wipers(screen):
    """Two bright arms that turn against each other and overlap in the middle, with black blades."""
    p, out = on(screen, FROM_FRONT), []
    for k, x0, bend_, x1, tip in ((1, .400, (.245, 1.036), .085, 0), (-1, .405, (.260, 1.040), .055, .010)):
        # From the pivot up to the bend, then along the blade's middle.
        pivot = Vector((k * x0, .884, .972))
        knee, end = p(k * bend_[0], bend_[1] + tip, .014), p(k * x1, 1.060 + tip * 1.4, .015 + tip * .7)
        near = pivot.lerp(knee, .30) + Vector((0, .006, .006))
        out += [turned([(-.016, .0125), (.006, .0115), (.014, .009), (.016, 0)], 12, RIM, pivot, (0, .35, 1)), tube([pivot + Vector((0, 0, .008)), near], .0062, RIM, 6), tube([near, knee, end], .0040, RIM, 6)]
        line = [p(k * x, z + tip, .0075 + tip * .7) for x, z in zip(np.linspace(x1 + .195, x1 - .225, 9), np.linspace(1.036, 1.074, 9))]
        out += [tube(line, .0036, TIRE, 5), tube([q + Vector((0, .006, .003)) for q in line[1:-1]], .0028, TIRE, 4), box(end, (.022, .012, .010), TIRE, .002, 1)]
    return out


# --- The face -------------------------------------------------------------------------------

def around(glass, n=40):
    """Directions from the middle of an outline, in shares of its half width and height, whose points lie evenly on it, and closer together where it turns."""
    lo, hi = [Vector([f(p[k] for p in glass) for k in (0, 1)]) for f in (min, max)]
    mid, half = (lo + hi) / 2, (hi - lo) / 2
    pts = [Vector(p[:2]) for p in glass]
    pts, at_ = pts + pts[:1], [0]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        before = p - pts[i - 1] if i else p - pts[-2]
        turn = abs(before.angle_signed(q - p)) if before.length > 1e-6 and (q - p).length > 1e-6 else 0
        at_.append(at_[-1] + (q - p).length / .035 + turn / .30)
    out = []
    for t in np.linspace(0, at_[-1], n, endpoint=False):
        x, y = (float(np.interp(t, at_, [p[k] for p in pts])) for k in (0, 1))
        out.append(Vector(((x - mid.x) / half.x, (y - mid.y) / half.y)))
    return out


def ray_to(outline, shares):
    """The points of an outline in these directions, measured in shares of its own width and height: so corner meets corner."""
    lo, hi = [Vector([f(p[k] for p in outline) for k in (0, 1)]) for f in (min, max)]
    mid, half = (lo + hi) / 2, (hi - lo) / 2
    flat = [((p[0] - mid.x) / half.x, (p[1] - mid.y) / half.y) for p in outline]
    return [Vector((mid.x + p.x * half.x, mid.y + p.y * half.y)) for p in seen(flat, Vector((0, 0)), [v.normalized() for v in shares])]


def seen(outline, mid, rays):
    """Where these rays from `mid` leave a closed outline."""
    out = []
    for look in rays:
        best = 0
        for p, q in zip(outline, outline[1:] + outline[:1]):
            p, q = Vector(p[:2]) - mid, Vector(q[:2]) - mid
            e = q - p
            den = look.cross(e)
            if abs(den) > 1e-12:
                r, s = p.cross(e) / den, p.cross(look) / den
                if r > best and -1e-6 <= s <= 1 + 1e-6:
                    best = r
        out.append(mid + look * best)
    return out


def nose_y(x):
    """The front of the grille: two flat halves that meet in an edge."""
    a = abs(x)
    return 2.0845 - .205 * a - .118 * a * a


def lamp_y(x, z):
    """The glass of the lamp, round like a barrel standing on its end."""
    u, v = (x - .681) / .088, (z - .693) / .143
    return 1.951 + .005 * u + max(1 - abs(u) ** 2.5, 0) * (.082 - .036 * min(abs(v), 1.2) ** 2.4)


def course(half, low, high, turn):
    """The outline of shell or opening as points that belong together on both: along the foot, around its corner, up the side, around the shoulder and over the top.
    Matched by angle instead, their distances jumped, and the chrome mirrored that as crumples."""
    pts = [p for p in mirrored_ring(half, 8) if p.x > -1e-6]
    pts = [Vector((0, pts[0].y)), Vector((pts[0].x - .02, pts[0].y))] + pts
    first = lambda test: next(i for i, p in enumerate(pts) if test(p))
    marks = [0, 1, first(lambda p: p.y > low), first(lambda p: p.y > high), first(lambda p: p.y > high and p.x < turn), len(pts) - 1]
    out = []
    for a, b, n in zip(marks, marks[1:], (4, 3, 5, 9, 8)):
        out += even(pts[a:b + 1], n)[:-1]
    out.append(pts[-1])
    return out + [Vector((-p.x, p.y)) for p in out[-2:0:-1]]


def even(line, n):
    """n steps of the same length along a line."""
    at = [0]
    for p, q in zip(line, line[1:]):
        at.append(at[-1] + (q - p).length)
    return [Vector((float(np.interp(t, at, [p.x for p in line])), float(np.interp(t, at, [p.y for p in line])))) for t in np.linspace(0, at[-1], n + 1)]


def grille():
    out = []
    outer, inner = course(SHELL, .545, .775, .285), course(OPENING, .550, .775, .285)
    root = lambda x: 2.024 - LAG * (abs(x) / .345) ** 2 / (1 + (abs(x) / .345) ** 8) ** .25
    front = lambda d: lambda p: nose_y(p.x) + d
    back = lambda d: lambda p: root(p.x) + d
    mix = lambda t: lambda p: root(p.x) * (1 - t) + nose_y(p.x) * t
    # The shell rolls forward in one curve and ends in a bead around the opening.
    out.append(ring(outer, inner, CHROME, [(0, back(-.040)), (.02, mix(.16)), (.06, mix(.44)), (.12, mix(.69)), (.20, mix(.845)), (.32, mix(.935)), (.48, front(-.0022)), (.66, front(-.0006)), (.76, front(-.0014)), (.83, front(.0018)), (.93, front(.0020)), (1, front(-.0015)), (1, front(-.060))]))
    # Four fields of a dark grey mesh behind three bright bars, and the bright bar in the middle.
    lo, hi = .5365, .8060

    def bar(z, h, d, thick, material):
        half = between([tuple(p) for p in inner], min(max(z, lo + .001), hi - .001))[1]
        return wrap([Vector((x, nose_y(x) - d)) for x in (half, half * .5, 0, -half * .5, -half)], [(z - h / 2, thick), (z - h / 2, 0), (z + h / 2, 0), (z + h / 2, thick)], material, caps=False)
    for i in range(1, 16):
        z = lo + (hi - lo) * i / 16
        out.append(bar(z, .0062, .0100, .012, CHROME) if i % 4 == 0 else dimmed(bar(z, .0046, .0195, .020, STEEL), .32))
    for k in range(1, 16):
        for s in SIDES:
            x = s * .333 * k / 15.6
            top_ = (Vector((x + dx, nose_y(x) - d, z)) for z in (lo + .002, hi - .002) for dx, d in ((-.0016, .0185), (.0016, .0185), (.0016, .040), (-.0016, .040)))
            out.append(dimmed(make("fin", list(top_), [[4, 5, 1, 0], [5, 6, 2, 1], [7, 4, 0, 3]], STEEL), .32))
    out.append(box((0, nose_y(0) - .010, (lo + hi) / 2), (.0080, .022, hi - lo), CHROME, .0025, 2))
    dark = sheet([[Vector((x, nose_y(x) - .050, z)) for z in (lo - .004, hi + .004)] for x in np.linspace(-.334, .334, 7)], TIRE, (0, -1, 0))
    out.append(dark)
    # The round badge on the shell, a blue field with the star in a silver wreath, and the star on top of it.
    place = badges.Place((0, 2.0850, .8390), (0, 1, .06))
    out += [turned([(-.012, .0245), (.0025, .0240), (.0040, .0220), (.0032, .0208), (.0030, .0150)], 28, RIM, place.at, place.out)]
    out += badges.star(badges.Place(place.at + place.out * .0024, place.out), .0152, CHROME, BLUE, .0030)
    foot = Vector((0, 2.036, .8715))
    out.append(turned([(-.012, .026), (.004, .0255), (.009, .019), (.012, .011), (.016, .008)], 20, CHROME, foot, (0, .10, 1)))
    out += badges.standing_star(foot + Vector((0, 0, .013)), .0385)
    return out


def lamp():
    """The right lamp unit: one glass for flasher and side lamp on top, headlamp and fog lamp, in a chrome frame that grows out of the wing."""
    glass, frame = rounded(GLASS_F, .02, 4), rounded(FRAME_F, .02, 4)
    shares = around(glass)
    g, f = ray_to(glass, shares), ray_to(frame, shares)
    edge = lambda p: lamp_y(p.x, p.y)

    def level(t, d):
        """Between the wing and the edge of the glass."""
        out = []
        for a, b in zip(f, g):
            p, ye = a.lerp(b, t), edge(b)
            y0 = 1.9400 + .0015 * (a.y - .55) / .3 - .010 * smooth(.66, .56, a.x)
            out.append(Vector((p.x, y0 + (ye - y0) * d + (.003 if d > .9 else 0), p.y)))
        return out
    loop = [level(0, -.6), level(0, .10), level(.02, .42), level(.12, .74), level(.35, .93), level(.70, 1.03), level(.92, 1.06), level(.99, 1.0), level(1.02, .90), level(1.10, .30)]
    rim = sheet([list(r) + [r[0]] for r in loop], CHROME, (0, -1, 0))
    out = [rim]
    inner = badges.grown([tuple(p) for p in glass], -.0005)
    point = lambda x, z, d: Vector((x, lamp_y(x, z) + d, z))

    # One glass over three lamps: the flasher behind its amber field on top, the round mirror of the headlamp, and the fog lamp. Fine flutes run over all of it:
    # every second column of points gets less light.
    (xc, zc), r, wide = (.6795, .7100), .0850, .106   # the mirror is wider than the glass
    top_, foot_, line = max(p[1] for p in inner) - .0006, min(p[1] for p in inner) + .0006, .6165

    def at(u, z, d=0.0):
        x0, x1 = between(inner, z) or (.60, .76)
        return point(x0 + (x1 - x0) * u, z, d)
    arch = lambda u: .7995 - .0170 * (2 * u - 1) ** 2   # the lower edge of the amber field, over the width of the glass

    def bowl(u):
        """The lower and the upper edge of the mirror in this column."""
        h = r * math.sqrt(1 - ((at(u, zc).x - xc) / wide) ** 2)
        return max(zc - h, line + .002), min(zc + h, arch(u) - .001)

    def shine(p, i):
        a, h = (p.x - xc) / wide, (p.z - zc) / r
        far_ = math.hypot(a, h)
        return .04 + .22 * smooth(.10, -.80, h) + .24 * smooth(.80, .97, far_) + (.30 * smooth(-.70, -.30, h) if i % 2 else 0)
    cols = 36
    for low_, high, material, share, light, first in (
            (lambda u: foot_, lambda u: line, PRESSED, (0, .04, .12, .30, .92, 1), lambda p, i: .16 + .34 * (i % 2), 0),
            (lambda u: line, lambda u: bowl(u)[0], PRESSED, (0, 1), lambda p, i: .22 + .30 * (i % 2), 0),
            (lambda u: bowl(u)[0], lambda u: bowl(u)[1], LAMP, (0, .05, .16, .32, .5, .68, .84, .95, 1), shine, 0),
            (lambda u: bowl(u)[1], arch, PRESSED, (0, 1), lambda p, i: .22 + .30 * (i % 2), 0),
            (arch, lambda u: top_, AMBER, (0, .12, .50, .80, 1), lambda p, i: .30 + .36 * (i % 2), 3),
            (arch, lambda u: top_, PRESSED, (0, .50, .80, 1), lambda p, i: .22 + .24 * (i % 2), -3)):
        span = range(first, cols + 1) if first >= 0 else range(0, 1 - first)
        grid, lit = [], []
        for i in span:
            u = i / cols
            a, b = low_(u), high(u)
            for k in share:
                grid.append(at(u, a + (b - a) * k))
                edge_ = min(u, 1 - u) < .02 or k == (1 if low_(u) == foot_ or high(u) == top_ else -1)
                lit.append(.10 if edge_ else min(light(grid[-1], i), 1))
        n = len(share)
        out.append(dimmed(sheet([grid[k:k + n] for k in range(0, len(grid), n)], material, (0, -1, 0)), lit))
    return out


def panel():
    """The painted panel between grille and lamp: a dark slot under the edge of the bonnet, a slope that comes forward from it to a low ridge, the upright panel, and the shelf
    that runs forward to the bumper."""
    prof = [(.790, 1.892), (.776, 1.892), (.7680, 1.8940), (.7640, 1.9005), (.7605, 1.9080), (.7550, 1.9140), (.7460, 1.9200), (.7340, 1.9260), (.7200, 1.9318), (.7120, 1.9358), (.7065, 1.9390), (.7020, 1.9388), (.6970, 1.9352), (.6920, 1.9340), (.66, 1.9342), (.62, 1.9350), (.570, 1.938), (.548, 1.943), (.5385, 1.951), (.5335, 1.965),
            (.530, 1.982), (.518, 1.997), (.495, 2.004)]
    margin = lambda x, y, z: y + max(1.9400 - y, 0) * smooth(.400, .376, x) * smooth(.500, .56, z)
    rows = [[Vector((x, margin(x, y, z) + .010 * smooth(.56, .36, x), z)) for z, y in prof] for x in (.330, .352, .368, .376, .382, .388, .394, .402, .43, .48, .53, .562, .600)]
    out = [sheet(rows, PAINT, (0, -1, 0))]
    # Below the lamp the wing runs on to the bumper.
    side = [(.562, 1.944), (.60, 1.946), (.66, 1.945), (.72, 1.942), (.757, 1.937), (.774, 1.926), (.781, 1.905)]
    shelf = ((-.020, .552), (-.004, .5385), (.008, .5335), (.016, .5285), (.024, .5170), (.030, .4950))
    out.append(sheet([[Vector((x, y + d * (1 if d < 0 else smooth(.795, .74, x)), z)) for d, z in shelf] for x, y in side], PAINT, (0, 0, -1)))
    # Under the grille.
    out.append(sheet([[Vector((x, 1.955 + .055 * (1 - (x / .345) ** 2) * k, z)) for k, z in ((0, .545), (.55, .533), (.95, .529), (1.2, .515), (1.3, .495))] for x in np.linspace(0, .345, 7)], PAINT, (0, 0, -1)))
    return both(out)


APRON = [((.8035, 1.772), (.7985, 1.768, .4330)), ((.8010, 1.830), (.775, 1.808, .3920)), ((.7920, 1.880), (.728, 1.850, .3600)), ((.7690, 1.925), (.664, 1.896, .3420)), ((.7240, 1.965), (.590, 1.940, .3340)), ((.6550, 1.998), (.500, 1.978, .3305)), ((.5650, 2.022), (.400, 2.004, .3300)),
         ((.4500, 2.042), (.300, 2.022, .3300)), ((.3000, 2.058), (.200, 2.034, .3300)), ((.1500, 2.066), (.100, 2.040, .3300)), ((0, 2.069), (0, 2.042, .3300))]


def apron(parts):
    """The painted apron below the bumper, with the wide slot for the air behind it."""
    a = smooth_line([p for p, _ in APRON], 2)
    b = [Vector(p) for p in smooth_line([q[:2] for _, q in APRON], 2)]
    z = [Vector(p).y for p in smooth_line([(i, q[2]) for i, (_, q) in enumerate(APRON)], 2)]
    rows = []
    for p, q, low_ in zip(a, b, z):
        p, q = Vector((p[0], p[1])), Vector((q.x, q.y))
        head = .492 - .088 * smooth(.715, .520, p.x)
        g, h = Vector((p.x, p.y, head)), Vector((q.x, q.y, low_))
        knee = Vector((p.x * .985 + q.x * .015, p.y + .002, min(low_ + .052, head - .010)))
        back_ = Vector((0, -1, 0)) if p.y > 1.9 else Vector((-1, 0, 0))
        row = [g + back_ * .022 + Vector((0, 0, -.004)), g + back_ * .006, g + Vector((0, 0, -.006))]
        g2 = g + Vector((0, 0, -.012))
        row += [(1 - t) ** 2 * g2 + 2 * t * (1 - t) * knee + t * t * h for t in (.15, .35, .55, .75, .90, 1)]
        row += [h + (Vector((q.x * .96, q.y - .020, low_ + .004)) - h)]
        rows.append(row)
    skin_ = sheet(rows, PAINT, (-.2, -1, .3))
    parts += both([skin_])
    face_ = Skin(skin_)
    parts += both([gap(face_, [(.330, .396), (.331, .375), (.327, .352), (.318, .336)], .0045, FROM_FRONT, .0008)])
    parts += [box((0, 1.955, .425), (1.10, .02, .17), TIRE), box((0, 1.83, .345), (1.24, .22, .01), TIRE)]
    parts += [box((0, 1.984, z_), (1.06, .042, .006), PLASTIC, .001, 1) for z_ in (.425, .447)]


# --- The tail -------------------------------------------------------------------------------

LAMP_END = (.4605, .240, .240 + .0785)   # where the rear lamp starts, and how far its board runs across the tail before it turns the corner


def wrapping(skin):
    """A drawing board that runs along the tail and around its corner: (metres from the lamp's inner end, height)."""
    x0, a, b = LAMP_END
    r, c = (b - a) / (math.pi / 2), Vector((x0 + a, REAR + .075, 0))

    def point(q, z, d=0.0):
        if q <= a:
            o, v = Vector((x0 + q, c.y, z)), Vector((0, -1, 0))
        elif q >= b:
            o, v = Vector((c.x, c.y + (q - b), z)), Vector((1, 0, 0))
        else:
            t = (q - a) / r
            o, v = Vector((c.x, c.y, z)), Vector((math.sin(t), -math.cos(t), 0))
        h = skin.hit(o + v * .4, -v)
        return h[0] + v * d
    return point


def tail_lamp(skin):
    """Broad ribs keep the dirt off, with hollows as wide as they are between them; around the corner, in the flasher, they run out. From outside to inside: amber, a red
    reflector over the clear reversing lamp, red. The glass is deep: a rib shines along its upper edge and leaves the hollow below it dark."""
    p, (z0, z1) = wrapping(skin), (.5535, .6865)
    end = lambda z: LAMP_END[2] + .0175 - .021 * (z - z0) / (z1 - z0)   # its front edge leans back
    # (share of the height from the top, how far it stands out, how much light it gets)
    marks = [(0, .8, .14), (.040, .8, .14), (.058, 0, .16)]
    for a, b in ((.144, .250), (.378, .485), (.600, .710), (.822, .935)):
        marks += [(a - .030, 0, .22), (a, .85, .45), (a + .022, 1, .20), (b - .018, 1, .18), (b, .85, .14), (b + .016, 0, .16)]
    marks.append((1, 0, .10))
    clear = .738

    def block(q0, q1, a, b, material, n, glow=0.0):
        rows, light = [], []
        level = [(f, h, l) for f, h, l in marks if a - 1e-6 <= f <= b + 1e-6]
        level = ([] if level[0][0] < a + 1e-3 else [(a, 0, .08)]) + level + ([] if level[-1][0] > b - 1e-3 else [(b, 0, .08)])
        for i in range(n + 1):
            row = []
            for f, h, l in level:
                z = z1 - f * (z1 - z0)
                q = q0 + ((q1(z) if callable(q1) else q1) - q0) * i / n
                row.append(p(q, z, .0060 + .0095 * h * smooth(LAMP_END[2] + .010, LAMP_END[1] + .025, q)))
                light.append(l + (1 - l) * glow)
            rows.append(row)
        return dimmed(sheet(rows, material, Vector((-.5, 1, 0)) if q0 > .15 else (0, 1, 0)), light)
    amber, inner = .2035, .1005
    # Reflector and reversing lamp are one piece, so that no gap opens between them in the simplified version.
    marks = sorted(marks + [(clear, 0, .02), (clear + .012, 0, .20)])
    middle = block(inner + .0008, amber - .0008, 0, 1, TAIL, 2, .12)
    middle.data.materials.append(mat(PRESSED))
    for f in middle.data.polygons:
        if sum(middle.data.vertices[i].co.z for i in f.vertices) / 4 < z1 - clear * (z1 - z0):
            f.material_index = 1
    out = [block(.0015, inner - .0008, 0, 1, TAIL, 2), middle, block(amber + .0008, end, 0, 1, AMBER, 10)]
    # From 16 m on the clear glass is simplified with the body and may go; the sheet behind it counts as a lamp and stays.
    low = z1 - (clear + .010) * (z1 - z0)
    out.append(dimmed(sheet([[p(q, z, .0057) for z in (low, z0 + .003)] for q in (inner + .002, (inner + amber) / 2, amber - .002)], REFLECTOR, (0, 1, 0)), .55))
    # A dark bed closes the ribs above, below and at both ends.
    bed = []
    for q in (0, .12, .235, .248, .260, .272, .284, .296, .308, .320, .345):
        bed.append([p(min(q, end(z)), z, d) for z, d in ((z0 - .004, -.001), (z0 - .003, .0052), (z1 + .003, .0052), (z1 + .004, -.001))])
    out.append(sheet(bed, TIRE, (0, 1, 0)))
    side = [(z1 - f * (z1 - z0), h) for f, h, _ in marks]
    out.append(dimmed(sheet([[p(.0005, z, -.002), p(.0005, z, .0055 + .0095 * h), p(.0018, z, .0060 + .0095 * h)] for z, h in side], TAIL, (1, 0, 0)), .15))
    out.append(dimmed(sheet([[p(end(z), z, .0060), p(end(z) + .001, z, -.002)] for z in np.linspace(z0 + .001, z1 - .001, 6)], AMBER, (-1, -.4, 0)), .12))
    return out


def rear(parts, skin):
    back = on(skin, FROM_BACK)
    p = wrapping(skin)
    parts += both(tail_lamp(skin))
    # The moulding goes on around the corner and across the tail, without rubber; a lock plate sits in its middle.
    rows, z = [], .7055
    prof = ((-.0110, -.002), (-.0110, .0060), (-.0070, .0105), (.0030, .0120), (.0090, .0080), (.0110, .0040), (.0110, -.002))
    x0, a, b = LAMP_END
    xs = [0, .10, .20, .30, .40, .50, .60, .68]
    ring_ = [(lambda a_, d, x=x: back(x, z + a_, d)) for x in xs] + [(lambda a_, d, q=q: p(q, z + a_ + .003 * smooth(b, b + .06, q), d)) for q in (.236, .252, .268, .284, .300, .318, .335, .355)]
    parts += both([sheet([[f(a_, d) for a_, d in prof] for f in ring_], CHROME, (0, 1, 0))])
    at = back(0, z - .0015, 0)
    parts += [box(at + Vector((0, -.0085, 0)), (.108, .013, .0255), CHROME, .0035, 2)]
    parts.append(turned([(0, .0125), (.0085, .0118), (.0105, .009), (.0100, .0065)], 20, CHROME, at + Vector((0, -.013, 0)), (0, -1, 0)))
    parts.append(turned([(.0100, .0065), (.0085, .0055), (.0085, 0)], 14, TRIM, at + Vector((0, -.013, 0)), (0, -1, 0)))
    # The grip below the star: a long blade with a dip in the middle.
    rows = []
    for x in np.linspace(-.210, .210, 33):
        t = abs(x) / .210
        up = .0095 * (1 - t ** 6) - .0060 * smooth(.055, .035, abs(x))
        down = -.0085 * (1 - t ** 4) - .0010
        out_ = .004 + .013 * (1 - t ** 5)
        c = .7475
        rows.append([back(x, c + down, -.001), back(x, c + down, out_ * .75), back(x, c + down * .4, out_), back(x, c + up * .35, out_), back(x, c + up * .85, out_ * .62), back(x, c + up, -.001)])
    parts.append(sheet(rows, RIM, (0, 1, 0)))
    # The star in its ring, and the type on a thin bar.
    spot = badges.spot(skin, FROM_BACK, (0, .8135))
    parts += badges.star(spot, .0515, CHROME, None, .0055, .075, 40)
    parts += badges.type_220d(badges.spot(skin, FROM_BACK, (-.5265, .7520)), metal=RIM)
    # The plate below, lit from the bumper's hollow.
    parts += number_plate(back(0, .6060, .006), True, TRIM, PLATE, (.500, .108), label=PLATE_TEXT)
    # The painted flap over the fuel cap, with a dent for the finger.
    parts.append(ribbon(skin, FROM_BACK, rounded(FLAP, .016, 4), .0042, TIRE, .0010, True, .03))
    dent = [(.2730 + .017 * math.cos(t), .6460 + .0140 * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 9)]
    parts.append(dimmed(patch("dent", skin, FROM_BACK, dent, PAINT, .0012, .03), lambda p: .02 if p.z > .640 else .75))
    # The exhaust under the left side, in a cut-out of the apron.
    pipe = [(-.38, -1.68, .332), (-.38, -1.90, .300), (-.385, -2.15, .315), (-.400, -2.33, .350), (-.4045, -2.440, .3517)]
    piece, ring = badges.marked(1)(tube), badges.marked(1)(turned)  # as emblems, or the pipe is squashed flat from 16 m on
    parts += [piece(pipe, .0275, TRIM, 12), ring([(-.030, .0285), (0, .0285), (.0010, .0258)], 14, TRIM, (-.405, -2.470, .352), (0, -1, 0)), ring([(.0008, .0260), (-.040, .0256), (-.0405, 0)], 14, TIRE, (-.405, -2.470, .352), (0, -1, 0))]


BEAM_F = [(.8385, 1.732), (.8390, 1.790), (.8340, 1.850), (.8210, 1.905), (.7960, 1.950), (.7560, 1.985), (.6850, 2.018), (.5800, 2.045), (.4400, 2.070), (.2800, 2.090), (0, 2.106)]
BEAM_B = [(.7960, -2.318), (.8010, -2.340), (.8045, -2.368), (.8000, -2.404), (.7860, -2.434), (.7560, -2.460), (.6900, -2.482), (.5800, -2.496), (.4000, -2.506), (.2000, -2.512), (0, -2.514)]
UP_B = .006
BEAM = [(.5170, .080), (.5240, .062), (.5245, .034), (.5195, .0120), (.5070, .0015), (.4945, 0), (.4925, .0040), (.4640, .0040), (.4600, 0), (.4500, .0045), (.4420, .0190), (.4440, .070)]
RUBBER = [(.4924, .0060), (.4920, -.0010), (.4880, -.0085), (.4780, -.0120), (.4680, -.0085), (.4640, .0005), (.4636, .0060)]


def beam(line, inner, prof, material, r, middle):
    """A profile along a bumper's path whose ends are closed and rounded with the radius r. middle: (height, depth) of the point towards which they close."""
    def row(i, ahead=0.0, less=0.0):
        toward = (inner[i] - line[i]) / INNER
        end_ = (line[0] - line[1] if i == 0 else line[-1] - line[-2]).normalized() if ahead or less else Vector((0, 0))
        out = []
        for z, d in prof:
            d = min(d, .012 + (d - .012) * (1 - .45 * smooth(.70, .79, abs(line[i].x))))
            z, d = (v + max(-less, min(less, m - v)) for v, m in zip((z, d), middle))
            q = line[i] + toward * d + end_ * ahead
            out.append(Vector((q.x, q.y, z)))
        return out
    steps = [(r * math.sin(a), r * (1 - math.cos(a))) for a in np.radians((84, 60, 38, 18))]
    rows = [row(0, *s) for s in steps] + [row(i) for i in range(len(line))] + [row(len(line) - 1, *s) for s in steps[::-1]]
    n, m = len(rows), len(prof)
    faces = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)]
    return solid(make("beam", [v for r_ in rows for v in r_], faces + [list(range(m)), list(range((n - 1) * m, n * m))], material))


def inside(line, front):
    """The inner path of a bumper: the corners need one of their own, or the deep profile folds over itself."""
    a, b = (1.80, 2.02) if front else (2.36, 2.48)
    return [Vector((p.x - math.copysign(INNER * smooth(.55, .80, abs(p.x)) * min(1, abs(p.x) / .70), p.x), p.y - math.copysign(INNER * smooth(a, b, abs(p.y)), p.y))) for p in line]


def bumper(front, level=None):
    """One bright beam with a black rubber strip in it: a broad face above, a narrow lip below. Its ends are closed and round."""
    half, up = (BEAM_F, 0) if front else (BEAM_B, UP_B)
    raise_ = lambda prof: [(z + up, d) for z, d in prof]
    if level:
        half = [half[i] for i in ((0, 2, 4, 6, 8, len(half) - 1) if level == "far" else (0, 3, 6, len(half) - 1))]
        line = plan(half, 0)
        s = 1 if front else -1
        prof = [(.517, .075), (.523, .020), (.500, 0), (.443, .006), (.445, .070)] if level == "far" else [(.520, .06), (.516, .004), (.445, .004), (.450, .06)]
        out = [wrap(line, raise_(prof), CHROME)]
        out.append(sheet([[Vector((p.x * 1.006, p.y + s * .007, z + up)) for z in (.459, .494)] for p in line], TIRE, (0, -s, 0)))
        return out
    line = plan(half, 2)
    inner = inside(line, front)
    mid = lambda depth: ((BEAM[1][0] + BEAM[-2][0]) / 2 + up, depth)
    # The rubber ends a hand's breadth before the bright ends.
    i = next(k for k in range(1, len(line)) if sum((line[j + 1] - line[j]).length for j in range(k)) > (.012 if front else .020))
    return [beam(line, inner, raise_(BEAM), CHROME, .012 if front else .036, mid(.042)), beam(line[i:-i], inner[i:-i], raise_(RUBBER), TIRE, .012, mid(.006))]


def bumpers(parts):
    for front in (True, False):
        parts += bumper(front)
    for s in SIDES:
        parts.append(turned([(-.002, .0085), (.002, .0080), (.0045, .0050), (.0050, 0)], 12, CHROME, (s * .690, 1.990, .5245), (0, 0, 1)))
    # The two halves of the rear one meet under a bright clasp.
    clasp = [(.5265, .085), (.5315, .062), (.5325, .035), (.5290, .013), (.5200, .0010), (.5090, -.0045), (.4980, -.0055), (.4960, .010), (.4960, .085)]
    parts.append(wrap([Vector((x, -2.5145)) for x in (.026, .023, 0, -.023, -.026)], [(z + .004, d) for z, d in clasp], CHROME))
    parts += number_plate(Vector((0, 2.132, .4900)), False, TRIM, PLATE, (.500, .108), label=PLATE_TEXT)


# --- Wheels, cabin ----------------------------------------------------------------------------

def wheel():
    """Slotted steel wheel under a cover: its middle wears the colour of the car, with the star in a ring, inside a dish of chrome."""
    t = .088
    tire = [(.066, .198), (.079, .214), (t, .238), (t, .262), (.082, .286), (.070, .304), (.054, .3135), (.030, RADIUS), (.027, .311), (.021, .311), (.018, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])] + [(-.0600, .1880, TRIM), (-.0500, .1300, TRIM), (-.0560, 0, TRIM)], 28),   # closed on the inner side too: one looks at it from behind and from below
             spin([(.0835, 0, None), (.0830, .045, PAINT), (.0815, .090, PAINT), (.0790, .1300, PAINT), (.0805, .1325, CHROME), (.0800, .1400, CHROME), (.0745, .1500, CHROME), (.0630, .1575, CHROME), (.0560, .1585, TRIM)], 24),
             vents(.0560, .1585, .1790, 12, .62, RIM, .62),
             spin([(.0560, .1790, None), (.0620, .1825, RIM), (.0740, .1850, CHROME), (.0800, .1900, CHROME), (.0800, .1960, CHROME), (.0745, .2010, CHROME), (.0660, .2015, TRIM)], 24),
             *badges.star(badges.Place((.0822, 0, 0), (1, 0, 0)), .0735, CHROME, None, .0026, .055, 24)]
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def headrest(x, y, z):
    """A cushion whose upper corners stand up, on two posts."""
    half = [(0, .0), (.105, .002), (.138, .020), (.150, .070), (.152, .130), (.143, .176), (.122, .178), (.075, .158), (0, .150)]
    line = [Vector(p) for p in half] + [Vector((-p[0], p[1])) for p in half[-2:0:-1]]
    mid = Vector((0, .082))
    loops = [[Vector((x + q.x, y + d - .22 * (q.y - .08), z + q.y)) for q in (mid + (p - mid) * k for p in line)] for k, d in ((.02, -.056), (.70, -.054), (.93, -.040), (1, -.012), (1, .012), (.93, .040), (.70, .052), (.02, .050))]
    o = sheet([r + [r[0]] for r in loops], SEAT, (0, 1, 0))
    if sum(p.normal.dot(p.center - Vector((x, y, z + .08))) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def interior(parts):
    new = []
    cabin(new, SEAT_AT, [math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6], .33, .960, .665, shelf=(-1.36, .950, .46))
    # The common seats have plain cushions: these cars got theirs with raised corners.
    x, y, z = SEAT_AT
    old = [o for o in new if max(v.co.z for v in o.data.vertices) > z + .62 and min(v.co.z for v in o.data.vertices) > z + .45 and max(v.co.y for v in o.data.vertices) < y - .1]
    print("HEADRESTS", len(old))
    for o in old:
        new.remove(o)
        bpy.data.objects.remove(o)
    beside_wheels(new, wider(ARCH_B), REAR_WELL, CAR.houses + .004)
    parts += new + [headrest(s * x, y - .330, z + .500) for s in SIDES]
    parts += looking_glass(.215, 1.285, (0, 1.350))


def mirrors(parts, skin):
    """Chrome shells with a slanted inner corner in a black rubber frame, on a black foot in the corner of the window."""
    right = []
    x0, x1, z0, z1, y = .775, .957, .990, 1.103, .420
    line = rounded([(x0, z0, .012), (x1, z0 + .004, .016), (x1 + .002, z1 - .002, .020), (x0 + .062, z1, .020), (x0 + .003, z1 - .046, .016)], .012, 3)
    mid = sum(line, Vector((0, 0))) / len(line)
    turn = lambda p, d: Vector((p.x, y + d - .16 * (p.x - x0), p.y))
    shrink = lambda k: [mid + (p - mid) * k for p in line]
    loops = [[turn(p, d) for p in shrink(k)] for k, d in ((.93, .002), (.955, .012), (.93, .032), (.80, .049), (.45, .057), (.02, .0585))]
    right.append(sheet([r + [r[0]] for r in loops], CHROME, (0, -1, 0)))
    loops = [[turn(p, d) for p in shrink(k)] for k, d in ((.90, -.014), (.96, -.020), (1.0, -.012), (1.0, .006), (.955, .013), (.93, .010))]
    right.append(sheet([r + [r[0]] for r in loops], TIRE, (0, 1, 0)))
    v, f, _ = fill(shrink(.91), .05)
    glass = make("mirror", [turn(p, -.0135) for p in v], f, REFLECTOR)
    if sum(p.normal.y * p.area for p in glass.data.polygons) > 0:
        glass.data.flip_normals()
    right.append(glass)
    foot = rounded([(.476, .977), (.352, .977), (.356, 1.030), (.390, 1.092), (.400, 1.098)], .008, 3)
    right.append(patch("foot", skin, SIDE_R, foot, TIRE, .006, .03))
    right.append(box((.775, .412, 1.032), (.050, .040, .085), TIRE, .010, 2))
    parts += both(right)


def traffic(level):
    """The whole car for the distance: the shell from the same lines, and the things one knows it by."""
    near = level == "far"
    if near:
        stations = [REAR, -2.44, -2.36, -2.10, -1.70, -1.26, -1.08, -.50, .22, .40, .62, .90, 1.25, 1.65, 1.85, 1.97, FRONT]
    else:
        stations = [REAR, -2.38, -1.76, -1.25, -.9, .22, .40, .86, 1.55, 1.90, FRONT]
    parts, hull = CAR.light(level, stations)
    band = lambda line, h, material, lift: decal(hull, SIDE_R, [(y, z - h) for y, z in line] + [(y, z + h) for y, z in line[::-1]], material, lift)
    strips = lambda one, other: decal(hull, SIDE_R, [one[0], one[-1], other[-1], other[0]], RIM, .008)
    # Lamps: a chrome block with the glass on it, so that it stands out as the real one does.
    lamp_ = [(.578, .540), (.798, .540), (.800, .850), (.760, .868), (.640, .868), (.578, .855)]
    right = [prism(lamp_, "y", 1.90, 1.965, CHROME)]
    for z0, z1, material, light in ((.552, .617, PRESSED, .45), (.617, .793, LAMP, .40), (.793, .836, AMBER, .60)):
        right.append(dimmed(sheet([[Vector((x, y, z)) for z in (z0, z1)] for x, y in ((.594, 1.968), (.645, 2.012), (.715, 2.012), (.764, 1.968))], material, (0, -1, 0)), light))
    right += [decal(hull, FROM_BACK, [(.4575, .5535), (.660, .5535), (.660, .6865), (.4575, .6865)], TAIL, .008), decal(hull, FROM_BACK, [(.660, .5535), (.762, .5535), (.762, .6865), (.660, .6865)], AMBER, .008),
              decal(hull, SIDE_R, [(-2.358, .5535), (-2.440, .5535), (-2.440, .6865), (-2.381, .6865)], AMBER, .007)]
    for o in right[-3:]:
        dimmed(o, .15)
    if near:
        right += [band([(1.92, STRIP(1.92)), (.7, STRIP(.7))], .0095, RIM, .006), band([(.7, STRIP(.7)), (-1.2, STRIP(-1.2))], .0095, RIM, .006), band([(-1.2, STRIP(-1.2)), (-2.38, STRIP(-2.38))], .0095, RIM, .006),
                  strips(A_FRONT, A_REAR), strips(C_REAR[2:], C_FRONT[2:]), band([(.55, .9665), (-1.24, .9665)], .008, RIM, .006)]
        right.append(box((.866, .425, 1.046), (.170, .060, .100), CHROME))
    else:
        right += [band([(1.92, STRIP(1.92)), (-2.38, STRIP(-2.38))], .010, RIM, .008), box((.866, .425, 1.046), (.170, .060, .100), CHROME)]
    # The wheel covers wear the colour of the car out here too.
    right += [turned([(.0465, .122), (.0745, 0)], 9 if near else 7, PAINT, (x, y, RADIUS), (1, 0, 0)) for x, y in zip(TRACK, (AXLE, -AXLE))]
    parts += both(right)
    # The grille: a pointed chrome shell, a dark grey mesh with the bright cross on it.
    face_ = lambda line, d, material: sheet([[Vector((x, nose_y(x) + d, z)) for z in line(x)] for x in (-.335, 0, .335)], material, (0, -1, 0))
    side = [(.340, .527), (.3605, .800), (.300, .849), (0, .874)]
    out_ = [Vector((x, 0, z)) for x, z in side] + [Vector((-x, 0, z)) for x, z in side[-2::-1]]
    rim = [[Vector((p.x, y_, p.z)) for y_ in (1.90, nose_y(p.x))] for p in out_]
    parts.append(sheet(rim, CHROME, (0, 0, -1)))
    parts.append(sheet([[Vector((p.x, nose_y(p.x), .527)), Vector((p.x, nose_y(p.x), p.z))] for p in out_], CHROME, (0, -1, 0)))
    parts.append(dimmed(face_(lambda x: (.538, .806), .004, STEEL), .25))
    for i in range(1, 4):
        z = .5365 + .2695 * i / 4
        parts.append(face_(lambda x: (z - .005, z + .005), .007, RIM))
    parts.append(sheet([[Vector((x, 2.0955, z)) for z in (.538, .806)] for x in (-.006, .006)], RIM, (0, -1, 0)))
    # Trim across the tail, both plates, the star.
    parts.append(sheet([[Vector((x, REAR - .014 + .016 * (x / .70) ** 2, z)) for z in (.694, .717)] for x in (-.712, -.36, 0, .36, .712)], RIM, (0, 1, 0)))
    parts += [box((0, REAR - .012, .606), (.50, .012, .108), TRIM), box((0, 2.128, .490), (.50, .012, .108), TRIM)]
    if near:
        parts.append(box((0, 2.036, .930), (.070, .006, .070), CHROME))
    for front in (True, False):
        parts += bumper(front, level)
    return parts


def least(p):
    """The least light, above all on the metal just above the bumpers: the baked sky leaves smudges there, one per point of the skin."""
    x = abs(p.x)
    if .505 < p.z < .68 and (p.y > 1.74 and x > .72 or p.y < -2.22):
        return .52
    return .45 if 1.88 < p.y < 1.97 and .33 < x < .60 and .54 < p.z < .765 else 0


def build():
    parts, panes = [], []
    skin, screen = shell(parts, panes)
    parts += sides(skin) + rail(skin, screen) + lids(skin) + louvres(skin) + wipers(screen)
    parts += grille() + both(lamp()) + panel()
    apron(parts)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    mirrors(parts, skin)
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("w115", AXLE, RADIUS, .176, TRACK, .200, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False, bright=least), build)
