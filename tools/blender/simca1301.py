"""Simca 1301 GL of 1969, the plain family saloon with 62 hp. Run as in carkit.py.

Measured in photos of four cars at once. What makes the shape: a bonnet with two soft ridges that ends in a hanging lip, bent back towards the round lamps; ten bright bars from lamp to
lamp; round wings with one bright line along the whole car; a light cabin with thin bright frames and a large rear window; a long flat boot, and lamps that turn around the corner.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from audi80 import Way, laid, swept
from classic_wheels import mesh, polar, spin
from family import *
from talbot1308 import hair, reflector, swab

AXLE, TRACK, RADIUS = 1.260, (.661, .650), .293
FRONT, REAR = 2.026, -2.253
SEAT_AT = (.350, -.150, .480)
PLATE_TEXT = "163 ANT 13"

# How far both ends bend back towards the sides: the lip of the bonnet, and the tail.
BOW_TOP = Curve((0, 0), (.10, .006), (.20, .024), (.287, .050), (.363, .085), (.45, .117), (.52, .141), (.59, .159), (.66, .170), (.70, .181), (.73, .203), (.76, .240))
BOW_TAIL = Curve((0, 0), (.40, .001), (.60, .003), (.66, .009), (.70, .024), (.72, .039), (.735, .066), (.76, .130))
LEAN_F = Curve((.36, .170), (.40, .130), (.45, .100), (.50, .078), (.56, .068), (.64, .055), (.70, .040), (.722, .016), (.735, .004), (.757, 0), (.90, 0))
LEAN_W = Curve((.36, .150), (.40, .115), (.45, .078), (.50, .052), (.53, .036), (.56, .014), (.60, .002), (.64, 0), (.90, 0))      # the same at the wings
LEAN_B = Curve((.34, .240), (.40, .150), (.44, .100), (.48, .062), (.53, .030), (.57, .012), (.590, .003), (.605, .001), (.68, .009), (.700, .012), (.7115, .010), (.7145, 0), (.95, 0))

# Heights in the middle of the car.
ROOF = Curve((-1.20, 1.300), (-1.15, 1.319), (-1.10, 1.345), (-1.0, 1.373), (-.86, 1.399), (-.66, 1.411), (-.45, 1.412), (-.18, 1.406), (.03, 1.399), (.20, 1.389), (.30, 1.378), (.36, 1.367), (.90, .900))
HOOD = Curve((.80, .913), (.90, .905), (1.0, .899), (1.2, .889), (1.4, .873), (1.6, .851), (1.8, .821), (1.9, .803), (1.96, .790), (2.0, .780), (2.018, .7725), (FRONT, .764))
BOOT = Curve((REAR, .764), (-2.250, .772), (-2.244, .787), (-2.235, .803), (-2.21, .821), (-2.17, .835), (-2.1, .845), (-2.0, .853), (-1.9, .860), (-1.8, .866), (-1.6, .877), (-1.5, .884), (-1.44, .893), (-1.40, .905), (-1.359, .925), (-1.20, .960))
# Two soft ridges run along the bonnet, and further out lie its joints with the wings.
RIDGE = Curve((.80, .489), (1.0, .447), (1.2, .424), (1.4, .408), (1.6, .393), (1.8, .378), (1.94, .363), (2.03, .355))
RIDGE_Z = Curve((.80, .905), (1.0, .892), (1.2, .880), (1.4, .862), (1.6, .839), (1.8, .811), (1.90, .793), (1.925, .779), (1.941, .764), (1.96, .748))
JOINT_X = Curve((.70, .655), (.77, .652), (.90, .646), (1.0, .640), (1.2, .632), (1.4, .621), (1.6, .609), (1.75, .599), (1.85, .589), (1.87, .588))
JOINT_Z = Curve((.70, .890), (.77, .878), (.90, .874), (1.0, .868), (1.2, .855), (1.4, .842), (1.6, .827), (1.75, .813), (1.85, .802), (1.867, .788), (1.88, .776))
LID_X = .640
LID_Z = Curve((REAR, .757), (-2.245, .778), (-2.235, .789), (-2.21, .803), (-2.17, .811), (-2.1, .818), (-2.0, .826), (-1.9, .833), (-1.8, .839), (-1.7, .846), (-1.6, .851), (-1.5, .856), (-1.44, .866), (-1.38, .890), (-1.33, .915), (-1.20, .950))

# The flank along the car: its half width at the bright line, and the highest place of the shoulder: the foot of the windows, or the edge beside the bonnet and the boot.
WIDTH = Curve((-2.20, .720), (-2.15, .728), (-2.0, .741), (-1.8, .754), (-1.6, .763), (-1.4, .771), (-1.2, .778), (-.8, .785), (-.4, .7875), (0, .788), (.4, .7865), (.7, .782), (1.0, .774), (1.2, .766), (1.4, .756), (1.6, .743), (1.79, .727), (1.85, .715), (1.90, .700))
BASE = Curve((-2.25, .690), (-2.10, .715), (-1.80, .745), (-1.50, .757), (1.20, .757), (1.60, .735), (1.86, .695))
REST_X = Curve((-2.26, .652), (-1.45, .654), (-1.36, .668), (-1.28, .692), (-1.20, .697), (.50, .7025), (.60, .705), (.70, .690), (.78, .668), (1.0, .659), (1.2, .651), (1.4, .640), (1.6, .628), (1.75, .618), (1.87, .607))
REST_Z = Curve((-2.253, .747), (-2.245, .770), (-2.235, .782), (-2.21, .797), (-2.17, .806), (-2.1, .814), (-2.0, .822), (-1.8, .8355), (-1.6, .8475), (-1.5, .853), (-1.44, .864), (-1.38, .885), (-1.31, .911), (-1.24, .918), (.52, .918), (.60, .912), (.70, .890), (.78, .8735), (.90, .870), (1.0, .864), (1.2, .851), (1.4, .838), (1.6, .823), (1.75, .809),
               (1.85, .797), (1.867, .783))
BOTTOM = Curve((-2.25, .490), (-2.13, .440), (-2.0, .405), (-1.9, .385), (-1.7, .360), (-1.62, .345), (-1.52, .285), (1.48, .285), (1.58, .320), (1.68, .372), (1.75, .385), (1.85, .390), (2.03, .390))
EDGE = Curve((-2.26, .97), (-1.50, .980), (-1.40, 1.010), (-1.30, 1.075), (-1.20, 1.190), (-1.14, 1.255), (-1.094, 1.283), (-1.0, 1.303), (-.894, 1.318), (-.65, 1.328), (-.45, 1.332), (.30, 1.332), (.90, 1.332))


def pane(y, z):
    """Half width in the plane of the side windows."""
    return .688 - (z - .927) * .264 + .010 * smooth(.15, .55, y)


def forward(s):
    return smooth(1.45, FRONT, s)


def aft(s):
    return smooth(-1.80, REAR, s)


def true(s):
    """Where the flank of a station lies along the car: both ends bend towards the middle."""
    return s - .196 * forward(s) + .050 * aft(s)


def upper(s):
    """The same at the shoulder, which lies further in, and where the stations beside the windscreen are bent."""
    return s - .162 * forward(s) + .006 * aft(s) - (SCREEN.swept(.70, s) if .2 < s < 1.2 else 0)


def wing(s):
    """0 beside the cabin, 1 along the bonnet, where the shoulder rolls over into the top."""
    return smooth(.62, .78, upper(s))


def boot(s):
    return smooth(-1.28, -1.42, s)


CABIN_SIDE = Curve((0, 0), (.267, .066), (.516, .240), (.733, .505), (.919, .835), (1, 1))


def share(t, fine=False):
    """A point of the shoulder: at the share t of the way up from the bright line. Beside the cabin it leans in like a slope, along bonnet and boot it is round."""
    def d(s):
        k = max(wing(s), boot(s))
        return CABIN_SIDE(t) * (1 - k) + (1 - math.sqrt(1 - t * t)) * k
    return Line(lambda s: BASE(true(s)) + (REST_Z(upper(s)) - BASE(true(s))) * t, lambda s: WIDTH(true(s)) + (REST_X(upper(s)) - WIDTH(true(s))) * d(s), 1, fine=fine)


def belt(s):
    """(x, z) of the foot of the windows' plane. Along bonnet and boot it only lies further in, above the skin."""
    y, k = upper(s), max(wing(s), boot(s))
    z = REST_Z(y) + .009
    return Vector((pane(y, z) * (1 - k) + (REST_X(y) - .030) * k, z))


def up(q):
    def z(s):
        return belt(s).y + (EDGE(upper(s)) - belt(s).y) * q

    def x(s):
        k = max(wing(s), boot(s))
        return pane(upper(s), z(s)) * (1 - k) + (belt(s).x - .10 * q) * k
    return z, x


CREASE = .597     # the height at which the rear wing is drawn in towards the bumper
MIDDLE_ = Curve((0, .036), (.04, .026), (.10, .020), (.15, .010), (.19, .005), (.30, .0045), (.52, .003), (.76, .002), (1, .001))
BEHIND_ = Curve((0, .050), (.04, .047), (.10, .043), (.15, .040), (.19, .037), (.30, .031), (.52, .020), (.76, .008), (1, .0010))
AHEAD_ = Curve((0, .045), (.04, .041), (.10, .036), (.15, .032), (.19, .029), (.30, .022), (.52, .012), (.76, .005), (1, .001))


def low(t, n=1, fine=False):
    """A line of the lower flank: at the share t of the way from the sill up to the crease."""
    def x(s):
        y = true(s)
        b, f = smooth(-1.50, -1.80, y), smooth(1.55, 1.75, y)
        return WIDTH(y) - (MIDDLE_(t) * (1 - b - f) + BEHIND_(t) * b + AHEAD_(t) * f)
    return Line(lambda s: BOTTOM(true(s)) * (1 - t) + CREASE * t, x, n, fine=fine)


LINES = [low(0), low(.04, 1, True), low(.10), low(.15, 1, True), low(.19), low(.30), low(.52, 2), low(.76), low(1), Line(lambda s: (CREASE + BASE(true(s))) / 2, lambda s: WIDTH(true(s)) - .0002, 1), Line(lambda s: BASE(true(s)), lambda s: WIDTH(true(s)), 1),
         share(.18, True), share(.36), share(.54), share(.70, True), share(.83), share(.93, True), Line(lambda s: REST_Z(upper(s)), lambda s: REST_X(upper(s)), 1, True),
         Line(lambda s: belt(s).y, lambda s: belt(s).x, 2), Line(*up(.45), 2), Line(*up(.88), 1), Line(*up(1), 1), Line(lambda s: up(1)[0](s) + .15, lambda s: up(1)[1](s) - .040, 1)]


class Screen(Windscreen):
    """The pillar keeps its straight edge, but only close to the screen: further down lies the door, which knows nothing of it."""

    def flank(self, x, y):
        straight, (_, _, zh, _, _), (_, _, zf, _, _) = super().flank(x, y), *self.lines[:2]
        if straight is x:
            return x
        z0 = zh + (zf - zh) * min(max((y - self.head) / (self.foot - self.head), 0), 1)
        return lambda z: x(z) + (straight(z) - x(z)) * smooth(z0 - .15, z0 - .04, z)


SCREEN = Screen((.573, .338, 1.328, .018, .029), (.680, .585, .925, .079, .002), (.652, .773, .090), ((.704, .925), (.601, 1.325)), .034, (.030, .070), reach=1.06)


def window(a, y):
    """Height in the plane of the rear window: its foot is bowed by 6 cm, its head by 8."""
    q = min(a, .70) ** 2 / .345
    y1, z1, y0, z0 = -1.149 + .078 * q, 1.313 - .046 * q, -1.359 + .046 * q, .930 - .003 * q
    return z1 - (z1 - z0) * (y1 - y) / (y1 - y0)


def highest(a, b, r=.008):
    """The higher of two surfaces with a small round between them."""
    d = max(r - abs(a - b), 0) / r
    return max(a, b) + d * d * r * .25


def top(x, s):
    a = min(abs(x), .80)
    if s > .62:      # the bonnet: a flat middle between two ridges, beyond them it falls to its joints; the edge of the wing goes on over a round corner
        y = s - forward(s) * BOW_TOP(a)
        c, r, rz, jx, jz = HOOD(y) if y > 1.90 else HOOD(s - forward(s) * BOW_TOP(a)), RIDGE(y), RIDGE_Z(y), JOINT_X(y), JOINT_Z(y)
        if a > jx:
            return jz + (REST_Z(y) - jz) * min((a - jx) / max(REST_X(y) - jx, .004), 2) ** 1.3
        if a > r:
            t = (a - r) / (jx - r)
            return rz + (jz - rz) * t + .0035 * math.sin(math.pi * t)
        mid = HOOD(s) if s > 1.90 else c
        # Towards the lip the height follows the bent front edge, so that the lip hangs evenly from ridge to ridge.
        return mid + (rz - mid) * (a / r) ** 2
    y = s + aft(s) * BOW_TAIL(a)
    if a > LID_X:
        lid = LID_Z(y) + (REST_Z(y) - LID_Z(y)) * min((a - LID_X) / .013, 2)
    else:
        lid = BOOT(y) + (LID_Z(y) - BOOT(y)) * (a / LID_X) ** 2.4
    roof = ROOF(y - .078 * smooth(-.70, -1.10, y) * a * a / .345) - .110 * a * a - .95 * a ** 6
    if s < -.95:
        glass = window(a, y)
        h = -1.149 + .078 * a * a / .345
        k = smooth(h + .100, h - .010, y)
        roof = roof * (1 - k) + glass * k if y > h - .010 else glass
        return highest(roof, lid)
    return roof


def corner(s):
    front, back = smooth(.60, .86, s), smooth(-1.25, -1.42, s)
    side = 1 - max(front, back)
    c = smooth(-1.00, -1.12, s) * side
    return .010 + (.040 - .022 * c) * side, .008 + (.026 - .010 * c) * side


def warp(x, y, z):
    a = abs(x)
    k = smooth(.42, .60, a)
    lean = LEAN_F(z) * (1 - k) + LEAN_W(z) * k
    return x, y - forward(y) * BOW_TOP(a) - smooth(1.78, FRONT, y) * lean + aft(y) * BOW_TAIL(a) + smooth(REAR + .20, REAR, y) * LEAN_B(z), z


def across(s):
    """Columns of the top from the edge to the middle, some of them beside the ridge of the bonnet and beside the joints."""
    base = [0, .012, .03, .06, .10, .16, .24, .34, .45, .57, .70, .84, 1]
    if -1.42 < s < .80:
        return base
    x = COACH.flank(s)
    half = x(COACH.edge(s, x)) - corner(s)[0]
    if s < 0:
        j = min(max(1 - LID_X / half, .006), .05)
        return [0, j * .5, j, j + .022, j + .06, j + .12, .22, .32, .44, .56, .70, .84, 1]
    y = upper(s)
    j, r = min(max(1 - JOINT_X(y) / half, .006), .10), min(max(1 - RIDGE(y) / half, .20), .60)
    return [0, j * .5, j, j + .02, j + (r - j) * .30, j + (r - j) * .62, r - .035, r - .010, r + .016, r + .055, r + .20, .82, 1]


arc = 1 - np.sin(np.linspace(0, math.pi / 2, 10))
STATIONS = [*(REAR + .075 * arc), *np.linspace(-2.14, -1.60, 11), *np.linspace(-1.55, -1.44, 4), *np.linspace(-1.42, -1.27, 8), *np.linspace(-1.245, -.99, 13), *np.linspace(-.93, .06, 12), *np.linspace(.12, .96, 22), *np.linspace(1.02, 1.90, 15), *(FRONT - .105 * (1 - np.sin(np.linspace(0, math.pi / 2, 12))))]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .006, .006, screen=SCREEN)
COACH.valley = "level"
COACH.cols = {None: ([.18, .40, .62, .78, .87, .92, .96, 1], [.12, .26, .38, .46, .52, .58, .66, .76, .84, .90, .95, 1]), "far": 0, "tiny": 0}

ARCH_F = [(1.800, .235), (1.765, .340), (1.708, .405), (1.655, .452), (1.60, .510), (1.52, .575), (1.43, .629), (1.338, .659), (1.24, .669), (1.145, .656), (1.06, .624), (.987, .567), (.934, .497), (.905, .425), (.890, .350), (.882, .235)]
ARCH_B = [(-.935, .235), (-.940, .350), (-.945, .420), (-.965, .495), (-1.008, .544), (-1.072, .580), (-1.16, .600), (-1.25, .603), (-1.34, .599), (-1.42, .583), (-1.50, .547), (-1.566, .500), (-1.617, .438), (-1.655, .379), (-1.72, .235)]
FRONT_GLASS = [(.2930, .9330, .006), (.2130, 1.2990, .008), (-.2550, 1.2990, .008), (-.2550, .9330, .006)]
VENT_GLASS = [(.4840, .9330, .016), (.4830, .9710, .012), (.3600, 1.1330, .5), (.2360, 1.2960, .010), (.2280, 1.2960, .006), (.3140, .9330, .006)]
REAR_GLASS = [(-.3050, .9330, .006), (-.3350, 1.2990, .008), (-.4500, 1.2970, .5), (-.6700, 1.2880, .5), (-.7980, 1.2770, .006), (-.8510, .9330, .006)]
QUARTER_GLASS = [(-.8810, .9330, .006), (-.8290, 1.2680, .006), (-.8440, 1.2660, .010), (-.8720, 1.2580, .040), (-.9280, 1.2040, .2), (-1.0000, 1.0990, .5), (-1.1020, .9360, .010)]
BACKLIGHT = mirror_x([(0, 1.2930, .5), (.300, 1.2840, .5), (.5480, 1.2520, .075), (.6370, .9450, .035), (.30, .9470, .5), (0, .9480, .5)])


def wider(path, d=.013):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


CAR = Family(COACH, (wider(ARCH_F), wider(ARCH_B)), [FRONT_GLASS, REAR_GLASS, VENT_GLASS, QUARTER_GLASS], SCREEN.outline(), BACKLIGHT, (-1.500, .500, .235, (-.875, .700)), .43, None, (.009, .036, .036), (None, .0190, .0190), .008, .05, lips=(None, None), rubber=(TIRE, TIRE), under=-.95)

FRONT_JOINT = [(.655, .932), (.675, .868), (.690, .810), (.700, .750), (.707, .660), (.709, .545), (.707, .430), (.700, .322)]
MID_JOINT = [(-.287, .918), (-.282, .872), (-.285, .820), (-.288, .755), (-.286, .660), (-.285, .530), (-.279, .420), (-.265, .322)]
REAR_JOINT = [(-1.150, .928), (-1.168, .895), (-1.186, .830), (-1.207, .755), (-1.213, .684), (-1.140, .663), (-1.050, .622), (-.978, .570), (-.917, .503), (-.888, .425), (-.880, .322)]
LINE_Z = Curve((-2.20, .7500), (-1.20, .7570), (.70, .7570), (1.30, .7510), (1.80, .7370))


def gap(skin, line, width=.0055, frame=FROM_TOP):
    """A joint across rounded metal: well proud and in short steps, or it sinks into the facets."""
    return laid(skin, frame, line, width, TIRE, .0028, step=.012, tol=.0002)


# --- Openings --------------------------------------------------------------------------------

LAMP_AT, LAMP_R = Vector((.587, .668)), .113


def lip_edge(x):
    """Height of the lower edge of the bonnet's lip."""
    return float(np.interp(abs(x), (0, .15, .30, .36, .42, .48, .52), (.7240, .7245, .7260, .7290, .7420, .7570, .7630)))


def mouth():
    """The opening for grille and lamps: below the lip, around the outer half of each lamp, and level along the foot."""
    round_ = [LAMP_AT + Vector((math.cos(a), math.sin(a))) * LAMP_R for a in np.linspace(math.radians(126), math.radians(-14), 15)]
    right = [Vector((x, lip_edge(x))) for x in (.10, .20, .30, .335, .36, .39, .42, .45, .48)] + round_ + [Vector((.6970, .6100)), Vector((.6960, .5850)), Vector((.6860, .5650)), Vector((.6640, .5550)), Vector((.40, .5530))]
    return right + [Vector((-p.x, p.y)) for p in reversed(right)]


PLATE_BED = [(-.2720, .5590, .014), (.2720, .5590, .014), (.2720, .7010, .014), (-.2720, .7010, .014)]


def shell(parts, panes):
    def more(skin):
        return [pocket(skin, FROM_FRONT, mouth(), .100, TIRE, .05, lift=.03), pocket(skin, FROM_BACK, rounded(PLATE_BED, .014, 4), .018, PAINT, .05, lift=.03)]
    skin = CAR.shell(parts, panes, more)
    parts += both([flare(skin, [p for p in a if p[1] > .300], k) for a, k in ((smooth_line(ARCH_F, 2), 1.5), (smooth_line(ARCH_B, 2), 1.35))])
    return skin


def flare(skin, path, much):
    """The pressed edge of a wheel arch: a broad soft roll, which stands out a little and runs into the panel at its feet."""
    rows, pts, high_ = [], resample([Vector(p) for p in path], .045, False), max(p[1] for p in path)
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        k = smooth(.30, high_ - .03, p[1])
        broad = (.55 + .45 * k) * much
        row = []
        for u, h in ((0, -.045), (0, .0060), (.0020, .0100), (.006, .0118), (.013, .0114), (.022, .0084), (.032, .0036), (.040, -.0008)):
            hit = SIDE_R.shoot(skin, p + out * max(u * broad, .015))
            if hit:
                back = min(u * broad - .015, 0)
                row.append(hit[0] + Vector((h * (.45 + .55 * k) if h > 0 else h, out.x * back, out.y * back)))
        if len(row) == 8:
            rows.append(row)
    o = sheet(rows, PAINT, SIDE_R.d)
    finish(o, 45)
    return o


# --- Sides -----------------------------------------------------------------------------------

def handle(skin, y0, z0, y1, z1):
    """A slim bright pull on two feet. The rear one is a wedge that carries the button."""
    a, b = SIDE_R.shoot(skin, (y0, z0))[0], SIDE_R.shoot(skin, (y1, z1))[0]
    at = lambda t, d, h: a.lerp(b, t) + Vector((d, 0, h))
    bar_ = sheet([[at(t, d, h) for d, h in ((-.004, .0085 * k), (.6 * o, .0085 * k), (o, .0050 * k), (o, -.0050 * k), (.6 * o, -.0085 * k), (-.004, -.0085 * k))]
                  for t, o, k in ((0, .004, .75), (.03, .014, .9), (.10, .022, .95), (.35, .026, .9), (.62, .027, 1.0), (.74, .027, 1.3))], CHROME, SIDE_R.d)
    finish(bar_, 40)
    wedge = sheet([[at(t, d, h) for d, h in ((-.006, u + .002), (.7 * o, u), (o, u - .004), (o, v + .004), (.7 * o, v), (-.006, v - .002))]
                   for t, o, u, v in ((.70, .022, .011, -.010), (.74, .028, .0125, -.014), (.90, .026, .0135, -.022), (1.0, .016, .0135, -.020), (1.025, .004, .012, -.016))], CHROME, SIDE_R.d)
    finish(wedge, 40)
    button = turned([(.022, .0088), (.0300, .0084), (.0320, .0064), (.0322, 0)], 12, RIM, at(.875, 0, -.0050), (1, 0, 0))
    dark = laid(skin, SIDE_R, [(y0 - .040, z0 - .0060), (y0 + (y1 - y0) * .66, z1 - .0060)], .0110, TIRE, .0010)
    return [o for o in (dark, bar_, wedge, button) if o]


def frame_strip(skin, line, width=.016):
    """The bright frame of a door's window, which lies on the metal beside the rubber."""
    return laid(skin, SIDE_R, line, width, RIM, .0030, crown=.0022)


def line_along(skin):
    """The bright line along the car: two thin edges with a dark groove between them, in one piece for each panel."""
    out = []
    for a, b in ((1.7880, .7060), (.6960, -.2830), (-.2930, -1.2000), (-1.2120, -2.1100)):
        ys = np.linspace(a, b, max(3, round(abs(a - b) / .09)))
        out.append(strip(skin, SIDE_R, [(y, LINE_Z(y)) for y in ys], .0165, .0050, RIM, .3))
        out.append(strip(skin, SIDE_R, [(y, LINE_Z(y) + .0006) for y in ys], .0052, .0066, TIRE, .3))
    # Behind, it turns around the corner and runs into the lower lip of the boot lid.
    us = np.linspace(TAILWAY.of_x(.6450), TAILWAY.of_y(-2.1100), 9)
    z = lambda u: .7180 + (LINE_Z(-2.11) - .7180) * smooth(us[0], us[-3], u)
    for h, d, m in ((.0082, .0052, RIM), (.0026, .0068, TIRE)):
        out.append(sheet([[TAILWAY(u, z(u) + v, e) for v, e in ((-h, -.004), (-h, d * .7), (-h * .6, d), (h * .6, d), (h, d * .7), (h, -.004))] for u in us], m, (-.6, .8, 0)))
    return out


def sides(skin):
    joint_ = badges.marked(1)(laid)
    out = [joint_(skin, SIDE_R, smooth_line([Vector(p) for p in line], 3), .0050, TIRE, .0026) for line in (FRONT_JOINT, MID_JOINT, REAR_JOINT)]
    # The doors' window frames: the front one from the foot of the pillar over the roof's edge down to the middle, the rear one on to the shoulder.
    out += [frame_strip(skin, [(.5480, .9320), (.4180, 1.1260), (.2790, 1.3200)], .0170), frame_strip(skin, [(.2830, 1.3150), (-.3000, 1.3150)], .0170),
            frame_strip(skin, [(-.2760, 1.3200), (-.2740, .9320)], .0200), frame_strip(skin, [(-.2870, .9320), (-.3180, 1.3200)], .0190), frame_strip(skin, [(-.3140, 1.3150), (-.4500, 1.3130), (-.6700, 1.3040), (-.8400, 1.2870)], .0170)]
    out.append(frame_strip(skin, smooth_line([Vector(p) for p in ((-.8300, 1.2880), (-.8700, 1.2800), (-.9060, 1.2590), (-.9460, 1.2120), (-1.0180, 1.1060), (-1.1230, .9360))], 3), .0170))
    out += [frame_strip(skin, [(.3010, .9320), (.2200, 1.3020)], .0130), frame_strip(skin, [(-.8660, .9320), (-.8130, 1.2800)], .0200)]
    # The rubber at the foot of the windows, and the drip rail, whose end runs down before the windscreen's pillar.
    out += [laid(skin, SIDE_R, [(a, .9240), (b, .9240)], .0070, TIRE, .0020) for a, b in ((.5480, -.2780), (-.2900, -1.1300))]
    rail = [Vector(p) for p in ((-1.0880, 1.2700), (-1.0400, 1.2930), (-.8940, 1.3240), (-.6500, 1.3340), (-.4500, 1.3370), (0, 1.3375), (.2550, 1.3360))]
    out += [laid(skin, SIDE_R, rail, .0080, RIM, .0060, crown=.0030), laid(skin, SIDE_R, [p - Vector((0, .0075)) for p in rail], .0070, TIRE, .0024)]
    post = [Vector(p) for p in COACH.post(.017, .03, .97)]
    out.append(laid(skin, SIDE_R, post, .0065, RIM, .0050, crown=.0024))
    # The narrow vent on the rear pillar between two bright edges.
    vent = [Vector((-1.0540, 1.2150)), Vector((-1.2060, .9620))]
    out.append(laid(skin, SIDE_R, vent, .0230, PAINT, .0020, crown=.0030))
    way = (vent[1] - vent[0]).normalized()
    side = Vector((-way.y, way.x)) * .0125
    out += [laid(skin, SIDE_R, [p + side * k for p in vent], .0030, RIM, .0036) for k in (-1, 1)]
    out.append(strip(skin, SIDE_R, [(y, .3085 + .012 * smooth(.6, -.9, y)) for y in np.linspace(.8560, -.9130, 14)], .0125, .0085, RIM, .3))
    # The crease along the rear wing.
    out.append(laid(skin, SIDE_R, [(-1.6000, .5950), (-1.7500, .5970), (-1.9500, .5985), (-2.1100, .5990)], .0220, PAINT, .0002, crown=.0036))
    at_, nor, _ = SIDE_R.shoot(skin, (-.2000, .7570))
    out.append(turned([(.0050, .0100), (.0090, .0094), (.0100, .0070), (.0094, 0)], 12, RIM, at_, nor))
    return [o for o in out if o] + line_along(skin) + handle(skin, -.0480, .8820, -.2650, .8760) + handle(skin, -.9440, .8780, -1.1650, .8810)


def names(skin):
    """The script on the rear wing and the maker's star low on the front one: made once for each side, because a mirror would write backwards."""
    out = []
    for frame in (SIDE_R, SIDE_L):
        for y, how in ((-1.9000, simca_script), (-1.8060, type_plate)):
            y_ = y if frame is SIDE_R else -3.713 - y     # both read from left to right
            out += how(badges.spot(skin, frame, (y_, .7960)))
        out += badges.pentastar(badges.spot(skin, frame, (.7750, .4220)), .0125, .0105)
    return out


@badges.emblem
def simca_script(place):
    """"Simca", as if written by hand in one go."""
    w, h = .0170, .0170
    lines_ = [[(-2.45, .18), (-2.70, .02), (-2.30, -.08), (-1.95, .16), (-2.02, .52), (-2.30, .78), (-2.32, 1.12), (-2.02, 1.32), (-1.72, 1.14)],
              [(-1.62, .40), (-1.40, .72), (-1.42, .20), (-1.22, .02), (-.98, .40), (-.80, .72), (-.86, .02), (-.62, .58), (-.46, .70), (-.40, .52), (-.46, .02), (-.20, .60), (-.04, .70), (.02, .50), (.00, .12), (.18, .02), (.44, .32)],
              [(1.06, .58), (.86, .72), (.60, .52), (.58, .18), (.78, .00), (1.06, .14), (1.36, .48)], [(1.86, .60), (1.62, .72), (1.40, .48), (1.42, .10), (1.64, .02), (1.86, .40), (1.92, .70), (1.84, .16), (2.02, .02), (2.40, .22)], [(-1.36, 1.02), (-1.30, 1.10)]]
    return [badges.stroke(place, badges.curve2([(x * w + y * h * .30, y * h - .009) for x, y in line], 4), .0028, RIM, .0006, .0046) for line in lines_]


@badges.emblem
def type_plate(place):
    """1301 in bright figures on a dark field."""
    w, h, lean = .0440, .0170, .0030
    field = [(-w - lean, -h * .60), (w - lean, -h * .60), (w + lean, h * .75), (-w + lean, h * .75)]
    return [badges.plate(place, [field], TRIM, .0002, .0024), badges.word(badges.Place(place(-.001, .0012, 0), place.out, place.up), "1301", .0160, RIM, .0720, .0024, .0040, bold=.05, slant=.2)]


def mirror(skin):
    """One chrome mirror with round corners, on the driver's door."""
    at, nor, _ = SIDE_L.shoot(skin, (.5150, .9080))
    head = Vector((-.8250, .4300, 1.0000))
    turn = (0, .05, .12)
    out = [box(head, (.1450, .0360, .0880), CHROME, .0170, 4, rot=turn), box(head + Vector((.002, -.0185, 0)), (.1260, .0030, .0700), REFLECTOR, .001, 1, rot=turn), box(head, (.1200, .0260, .0700), REFLECTOR, 0, rot=turn)]
    arm = smooth_line([at + nor * .010, Vector((-.7750, .5000, .9450)), Vector((-.8030, .4700, .9670)), Vector((-.8200, .4450, .9810))], 3)
    return out + [tube(arm, .0062, CHROME, 8), box(at + nor * .005, (.0180, .0700, .0220), CHROME, .0060, 2, rot=(0, .5, 0))]


# --- Bonnet and boot -------------------------------------------------------------------------

def lid(skin, screen):
    """The bonnet with its joints, two rows of slots, the wipers and their nozzles."""
    side = smooth_line([(JOINT_X(y), y) for y in (.7750, .85, .95, 1.10, 1.25, 1.40, 1.55, 1.70, 1.80, 1.8600)], 3)
    out = both([gap(skin, side, .0058)])
    out.append(badges.marked(1)(gap)(skin, [SCREEN.between(1, x) for x in np.linspace(-.6520, .6520, 27)], .0050))
    out += both([gap(skin, [(.6520, .7750), (.6720, .7180), (.6930, .6620)], .0045)])
    for s in SIDES:
        for i in range(15):
            x = s * (.0630 + .0210 * i)
            out.append(patch("slot", skin, FROM_TOP, [(x - .0042, .9520), (x + .0042, .9520), (x + .0042, 1.0480), (x - .0042, 1.0480)], TIRE, .0012, .05))
    # The soft edge along each ridge.
    out += both([laid(skin, FROM_TOP, [(RIDGE(y), y) for y in np.linspace(1.10, 1.93, 9)], .0260, PAINT, .0001, crown=.0016)])
    for x in (.0100, .5100):
        at, nor, _ = FROM_TOP.shoot(skin, (x, 1.0000 if x < .1 else .9200))
        out.append(turned([(-.002, .0075), (.005, .0070), (.009, .0050), (.010, 0)], 8, RIM, at, nor))
    for how in (((.1000, .8480), .2700, (.5650, .9700), (.1700, 1.0000)), ((-.4640, .8000), -.3000, (-.0150, .9850), (-.4000, .9980))):
        out += swab(skin, screen, *how)
    return out


def boot_lid(skin):
    side = [Vector((LID_X - .0040 * smooth(-1.60, -1.90, y), y)) for y in (-1.5000, -1.60, -1.75, -1.90, -2.05, -2.14)]
    out = both([gap(skin, side, .0055)])
    back = [(.6360, .8240), (.6365, .8000), (.6385, .7700), (.6410, .7400), (.6420, .7160)]
    out += both([gap(skin, smooth_line([Vector((.6365, -2.1300)), Vector((.6368, -2.1700)), Vector((.6375, -2.2020))], 3), .0055), gap(skin, smooth_line([Vector(p) for p in back], 3), .0050, FROM_BACK)])
    front = [(.6400, -1.5050), (.6330, -1.4800), (.6100, -1.4700), (.40, -1.4690)]
    out += both([gap(skin, smooth_line([Vector(p) for p in front], 3), .0055)])
    out.append(gap(skin, [(x, -1.4690) for x in np.linspace(-.4000, .4000, 13)], .0055))
    # The crease above the lower edge of the lid, and the dark gap below it.
    out.append(laid(skin, FROM_BACK, [(x, .7430) for x in np.linspace(-.6300, .6300, 11)], .0100, PAINT, .0004, crown=.0030))
    out.append(badges.marked(1)(laid)(skin, FROM_BACK, [(x, .7120) for x in np.linspace(-.6400, .6400, 13)], .0050, TIRE, .0026))
    return [o for o in out if o]


# --- Nose ------------------------------------------------------------------------------------

BARS = Curve((0, 1.9760), (.030, 1.9760), (.045, 1.9845), (.10, 1.9780), (.20, 1.9620), (.30, 1.9380), (.350, 1.9240), (.376, 1.9120), (.48, 1.8620), (.56, 1.8480), (.64, 1.8350), (.70, 1.8180))
PANEL = Way([(0, 1.955), (.10, 1.952), (.20, 1.944), (.30, 1.926), (.40, 1.899), (.507, 1.863), (.60, 1.832), (.66, 1.812), (.690, 1.796), (.712, 1.774), (.725, 1.748), (.733, 1.715), (.738, 1.670)], 1)


def clip(z, gap_=.004):
    """Between which places along the car's width a bar of the grille shows: it stops at the lamp, and goes on beyond it at the foot."""
    h = abs(z - LAMP_AT.y)
    r = .1050 + gap_
    half = math.sqrt(r * r - h * h) if h < r else 0
    if not half:
        return [(0, .6930)]
    return [(0, LAMP_AT.x - half)] + ([(LAMP_AT.x + half, .6930)] if LAMP_AT.x + half < .6800 and z < LAMP_AT.y else [])


def grille(parts):
    """Ten bright bars that follow the lip: level in the middle, bent back beyond the kink. The lower ones lie a little further back and go on below the lamps."""
    for i in range(-2, 10):
        z = .7120 - .0172 * i
        back = .0300 * (.7120 - z) / .155
        for a, b in clip(z):
            a = a if i >= 0 else .3850 if i == -1 else .4500     # two short ones fill the corner beside the lamp, where the lip rises
            xs = [x for x in (.0, .030, .045, .12, .20, .28, .335, .376, .43, .48, .56, .63, .69) if a < x < b - .012]
            xs = [-x for x in reversed([*xs, b])] + ([0] if a == 0 else []) + [*xs, b] if a == 0 else [a, *xs, b]
            rows = [[Vector((x, BARS(abs(x)) - back + d, z + dz)) for dz, d in ((.0044, -.022), (.0040, -.003), (.0018, 0), (-.0018, 0), (-.0040, -.003), (-.0044, -.022))] for x in xs]
            o = badges.marked(1)(sheet)(rows, RIM, (0, -1, 0))
            finish(o, 30)
            parts += [o] if a == 0 else both([o])
    # The black uprights behind them.
    for x in (.1850, .3450):
        parts += both([box((x, BARS(x) - .050, .634), (.008, .050, .160), TIRE)])


def headlamp():
    """The round lamp in its chrome ring, which looks a little outwards."""
    turn = math.radians(9)
    out_, side = Vector((math.sin(turn), math.cos(turn), 0)), Vector((math.cos(turn), -math.sin(turn), 0))
    mid = Vector((LAMP_AT.x, 1.8330, LAMP_AT.y))
    at = lambda x, z, d: mid + side * (x - LAMP_AT.x) + Vector((0, 0, z - LAMP_AT.y)) + out_ * d
    ring_ = badges.marked(1)(turned)([(-.060, .1020), (-.004, .1030), (.0060, .1025), (.0125, .0995), (.0150, .0955), (.0135, .0915), (.0090, .0885), (.0020, .0870)], 40, CHROME, mid, out_)
    edge = [LAMP_AT + Vector((math.cos(a), math.sin(a))) * .0872 for a in np.linspace(0, math.tau, 40, False)]
    out = [ring_] + reflector(at, edge, LAMP_AT, (.112, .112))
    glass = lambda x, z, d: at(x, z, .0060 + .0100 * (1 - ((x - LAMP_AT.x) ** 2 + (z - LAMP_AT.y) ** 2) / .0872 ** 2) + d)
    for x in np.arange(-.0720, .0730, .0090):
        h = math.sqrt(max(.0800 ** 2 - x * x, 0))
        out.append(hair(glass, [(LAMP_AT.x + x, LAMP_AT.y - h * .92), (LAMP_AT.x + x, LAMP_AT.y), (LAMP_AT.x + x, LAMP_AT.y + h * .92)], .0016))
    for z, w in ((.0260, .0760), (-.0300, .0740)):
        out.append(hair(glass, [(LAMP_AT.x + x, LAMP_AT.y + z) for x in np.linspace(-w, w, 5)], .0018))
    return out


def lens(way, u0, u1, low_, high_, material, lift=.010, n=6, bulge=.0040, look=(0, -1, 0), ends=(True, True)):
    """A piece of a lamp's glass between two places along such a way, with sides that go down to the metal."""
    rows = []
    for i, u in enumerate(np.linspace(u0, u1, n)):
        z0, z1, rise = low_(u), high_(u), lift(u) if callable(lift) else lift
        e = .55 if (i == 0 and ends[0]) or (i == n - 1 and ends[1]) else 1
        row = [way(u, z0, -.004)]
        row += [way(u, z0 + (z1 - z0) * t, (rise + bulge * (1 - (2 * t - 1) ** 2)) * e) for t in (.03, .20, .5, .80, .97)]
        rows.append(row + [way(u, z1, -.004)])
    if ends[0]:
        rows = [[way(u0, low_(u0) + (high_(u0) - low_(u0)) * t, -.004) for t in (0, .03, .20, .5, .80, .97, 1)]] + rows
    if ends[1]:
        rows = rows + [[way(u1, low_(u1) + (high_(u1) - low_(u1)) * t, -.004) for t in (0, .03, .20, .5, .80, .97, 1)]]
    o = sheet(rows, material, look)
    finish(o, 35)
    return o


def flasher():
    """The indicator between bumper and lamp: a bright end plate with a screw, a clear piece, and amber glass that turns around the corner."""
    a, b, c, d = PANEL.of_x(.5180), PANEL.of_x(.5540), PANEL.of_x(.6170), PANEL.of_y(1.7250)
    run_ = lambda z0, z1: lambda u: z0 + (z1 - z0) * (u - a) / (d - a)
    low_, high_ = run_(.4760, .4700), run_(.5330, .5230)
    out = [lens(PANEL, a, b, low_, high_, RIM, .0090, 3, .0010, ends=(True, False)), lens(PANEL, b, c, low_, high_, PRESSED, .0095, 4, ends=(False, False)), dimmed(lens(PANEL, c, d, low_, high_, AMBER, .0095, 12, look=(-.5, -.8, 0), ends=(False, True)), .60)]
    at = PANEL((a + b) / 2, .5040, .0100)
    out.append(turned([(-.001, .0070), (.0015, .0062), (.0020, 0)], 10, STEEL, at, PANEL((a + b) / 2, .5040, .02) - at))
    # The pale rim around the glass.
    us = np.linspace(a - .002, d + .003, 14)
    for f, k in ((low_, -1), (high_, 1)):
        out.append(sheet([[PANEL(u, f(u) + k * e, h) for e, h in ((-.0010, .0088), (.0020, .0094), (.0042, .0060), (.0044, -.004))] for u in us], RIM, (-.3, -.9, -.2 * k)))
    return out


def face(parts, skin):
    grille(parts)
    parts += both(headlamp() + flasher())
    # S, I, M, C, A on the bonnet's lip.
    for x, letter, w in ((.2870, "S", .0165), (.1435, "I", .0050), (0, "M", .0215), (-.1435, "C", .0165), (-.2870, "A", .0185)):
        parts.append(name_of(badges.spot(skin, FROM_FRONT, (x, .7450 if abs(x) < .2 else .7455)), letter, .0150, w))
    # The apron: a bright strip between two rows of long dark slots.
    parts.append(strip(skin, FROM_FRONT, [(x, .5210) for x in np.linspace(-.5100, .5100, 15)], .0090, .0070, RIM, .3))
    for s in SIDES:
        for a, b in ((.0370, .3450), (.3680, .5080)):
            for z in (.5390, .5030):
                parts.append(patch("slot", skin, FROM_FRONT, [(s * a, z - .0042), (s * b, z - .0042), (s * b, z + .0042), (s * a, z + .0042)][::int(s)], TIRE, .0016, .04))


@badges.emblem
def name_of(place, letter, high_, wide):
    return badges.word(place, letter, high_, RIM, wide, 0, .0040, bold=.06)


# --- Tail ------------------------------------------------------------------------------------

TAILWAY = Way([(0, REAR), (.40, -2.252), (.60, -2.250), (.66, -2.244), (.70, -2.229), (.72, -2.214), (.735, -2.187), (.741, -2.160), (.7435, -2.120), (.7445, -2.080)], -1, LEAN_B)


def rear_lamp():
    """Amber, dark red and amber behind two pale bars, with the red reflector below in the middle. The outer glass turns around the corner."""
    a, b, c, d = TAILWAY.of_x(.3990), TAILWAY.of_x(.4670), TAILWAY.of_x(.6330), TAILWAY.of_y(-2.1800)
    low_ = lambda u: .6130 + .0020 * smooth(c, d, u)
    high_ = lambda u: .6840 + .0020 * smooth(c, d, u)
    back = (0, 1, 0)
    out = [dimmed(lens(TAILWAY, a, b, low_, high_, AMBER, .0180, 4, .0040, back, (True, False)), .55), dimmed(lens(TAILWAY, b, c, low_, high_, TAIL, .0185, 6, .0040, back, (False, False)), .50), dimmed(lens(TAILWAY, c, d, low_, high_, AMBER, lambda u: .0180 - .0110 * smooth(c, d, u), 12, .0040, (-.5, .8, 0), (False, True)), .55)]
    # The reflector stands a little further out than the glass around it, and hangs below it.
    p, q = TAILWAY.of_x(.4860), TAILWAY.of_x(.5480)
    out.append(dimmed(lens(TAILWAY, p, q, lambda u: .6000, lambda u: .6480, TAIL, .0235, 3, .0010, back), .70))
    for u in (b, c):
        o = sheet([[TAILWAY(u + e, z, h) for z in (.6110, .6880)] for e, h in ((-.0046, .010), (-.0042, .0250), (.0042, .0250), (.0046, .010))], PRESSED, back)
        finish(o, 25)
        out.append(o)
    # The bright rim around all of it.
    line = [(u, high_(u), 1) for u in np.linspace(a, d, 16)] + [(u, low_(u), -1) for u in np.linspace(d, a, 16)]
    shallow = lambda u: 1 - .60 * smooth(c, d, u)
    outer = [Vector((u + (.0055 if i == 15 or i == 16 else -.0055 if i in (0, 31) else 0), z + .0055 * k)) for i, (u, z, k) in enumerate(line)]
    rows = [[TAILWAY(p.x, p.y, -.004), TAILWAY(p.x, p.y, .0110 * shallow(u)), TAILWAY(u, z - .0010 * k, .0130 * shallow(u)), TAILWAY(u, z - .0012 * k, .0040)] for p, (u, z, k) in zip(outer, line)]
    o = sheet(rows + rows[:1], RIM, (0, 1, 0))
    finish(o, 40)
    return out + [o]


def rear(parts, skin):
    parts += both(rear_lamp())
    for x, letter, w in ((-.3600, "S", .0200), (-.1800, "I", .0060), (0, "M", .0260), (.1800, "C", .0200), (.3600, "A", .0225)):
        parts.append(name_of(badges.spot(skin, FROM_BACK, (x, .7700)), letter, .0185, w))
    place = badges.spot(skin, FROM_BACK, (0, .8030))
    parts += [badges.marked(1)(turned)([(-.002, .0165), (.0050, .0160), (.0080, .0130), (.0060, .0105), (.0085, .0080), (.0090, 0)], 20, CHROME, place(0, 0, 0), place.out)]
    # The number plate in its black frame.
    bed = REAR + LEAN_B(.63) + .0180
    frame = rounded([(-.2690, .5660, .010), (.2690, .5660, .010), (.2690, .6960, .010), (-.2690, .6960, .010)], .010, 3)
    inner = [Vector(p) for p in badges.grown(frame, -.0075)]
    o = sheet([[Vector((p.x, bed + .004, p.y)), Vector((p.x, bed - .0220, p.y)), Vector((q.x, bed - .0235, q.y)), Vector((q.x, bed - .0120, q.y))] for p, q in zip(frame + frame[:1], inner + inner[:1])], TIRE, (0, 1, 0))
    finish(o, 25)
    *board, text = number_plate(Vector((0, bed - .0150, .6310)), True, TRIM, PLATE, (.5200, .1100), label=PLATE_TEXT)
    parts += [o] + board + badges.marked(2)(lambda: [text])()
    return parts


# --- Bumpers ---------------------------------------------------------------------------------

BEAM_F = [(.7330, 1.6520), (.7430, 1.7000), (.7480, 1.7600), (.7470, 1.8200), (.7390, 1.8750), (.7200, 1.9150), (.6900, 1.9450), (.6400, 1.9750), (.5500, 2.0030), (.4000, 2.0320), (.2000, 2.0520), (0, 2.0580)]
BEAM_B = [(.7740, -1.7150), (.7860, -1.8000), (.7900, -1.9500), (.7870, -2.0800), (.7750, -2.1650), (.7500, -2.2250), (.7000, -2.2650), (.6000, -2.2920), (.4500, -2.3070), (.2500, -2.3150), (0, -2.3180)]
# (height, how far inside the plan): a flat ledge, the upper face down to a sharp edge, and the lower one that goes in below it.
SECTION_F = [(.4660, .1000), (.4700, .0360), (.4680, .0230), (.4510, .0020), (.4470, 0), (.4420, .0010), (.4220, .0110), (.4100, .0260), (.4070, .0420), (.4110, .1000)]
SECTION_B = [(.5290, .1000), (.5330, .0360), (.5310, .0230), (.5120, .0020), (.5080, 0), (.5030, .0010), (.4800, .0110), (.4660, .0260), (.4630, .0420), (.4670, .1000)]


def bumper(front, level=None):
    """A chrome blade with an edge along it, that ends in a point at the wheel arches."""
    half, prof = (BEAM_F, SECTION_F) if front else (BEAM_B, SECTION_B)
    end, mid = abs(half[0][1]), .449 if front else .508
    if level:
        half = [half[i] for i in ((0, 2, 4, 6, 8, len(half) - 1) if level == "far" else (0, 3, 6, len(half) - 1))]
        prof = [prof[i] for i in ((0, 2, 4, 6, len(prof) - 1) if level == "far" else (0, 4, len(prof) - 1))]
        line = plan(half, 0)
    else:
        line = plan(half, 2)

    def shape(p, i, n):
        t = 1 - smooth(end - .002, end + .070, abs(p.y))
        return [(z + (mid - z) * t * .62, d + t * .010) for z, d in prof]
    o = wrap(line, shape, CHROME)
    if not level:
        finish(o, 26)
    return o


def overrider(front, level=None):
    """An upright chrome horn with a thick black rubber on its front."""
    s = 1 if front else -1
    x0, x1 = (.3160, .3700) if front else (.3940, .4480)
    rows = [(.3420, 2.0560, .040), (.3650, 2.0720, .055), (.4430, 2.0820, .070), (.4900, 2.0800, .080), (.5170, 2.0680, .070), (.5250, 2.0430, .030)] if front else [(.3780, -2.3080, .040), (.4020, -2.3240, .055), (.4800, -2.3340, .070), (.5280, -2.3320, .080), (.5580, -2.3180, .070), (.5660, -2.2920, .030)]
    if level:
        rows = [rows[0], rows[2], rows[-2]]

    def block(rows_, a, b, r, material, deep_=None):
        shape = []
        for z, y, deep in rows_:
            back = y - s * (deep_ if deep_ is not None else deep)
            ring_ = [(a, back), (a, y - s * r), (a + r * .8, y), (b - r * .8, y), (b, y - s * r), (b, back)] if not level else [(a, back), (a, y), (b, y), (b, back)]
            shape.append([Vector((x, q, z)) for x, q in ring_])
        n = len(shape[0])
        faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(shape) - 1) for j in range(n)]
        faces += [tuple(range(n))[::-1], tuple((len(shape) - 1) * n + j for j in range(n))]
        o = mesh([tuple(v) for r_ in shape for v in r_], [f[::-1] for f in faces] if front else faces, [material] * len(faces))
        finish(o, 35)
        return o
    rubber = [(z, y + s * .0200, d) for z, y, d in (rows if level else rows[:-1])]
    if level:
        return [block(rubber, x0 + .002, x1 - .002, .010, TRIM, .060)]
    return [block(rows, x0, x1, .010, CHROME), block([(z + .0040 * (i == 0) - .0030 * (i == len(rubber) - 1), y, d) for i, (z, y, d) in enumerate(rubber)], x0 + .0050, x1 - .0050, .0090, TRIM, .0260)]


def bumpers(parts):
    parts += [bumper(True), bumper(False)] + both(overrider(True) + overrider(False))
    *board, text = number_plate(Vector((0, 2.0450, .3570)), False, TRIM, PLATE, (.5200, .1100), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    parts += both([box((.1500, 2.0280, .3900), (.0240, .0100, .0700), TIRE)])
    # The bright boss on the middle of the rear bumper.
    parts.append(badges.marked(1)(turned)([(-.010, .0350), (.0020, .0350), (.0060, .0310), (.0050, .0240), (.0100, .0190), (.0150, .0130), (.0160, 0)], 22, CHROME, Vector((0, -2.2930, .5280)), Vector((0, -.45, .90)).normalized()))
    # What closes the view below: engine and gearbox, the axles, the shaft to the rear one, the tank, the silencer and its pipe on the right.
    parts += [box((0, 1.36, .290), (.56, .62, .12), TIRE, .03, 1), box((0, 1.26, .270), (1.08, .09, .06), TIRE, .02, 1), box((0, .60, .280), (.24, .90, .12), TIRE, .03, 1), tube([(0, .30, .260), (0, -1.20, .290)], .0300, TIRE, 8), tube([(-.58, -1.26, .293), (.58, -1.26, .293)], .0420, TIRE, 10),
              box((0, -1.26, .295), (.24, .26, .22), TIRE, .06, 2), box((-.20, -1.85, .400), (.60, .42, .13), TIRE, .03, 1)]
    parts += both([box((.655, -.02, .2620), (.070, 1.72, .060), TIRE, .010, 1)])
    parts.append(tube([(.3500, .9000, .2350), (.3800, -.9000, .2550), (.4300, -1.3000, .3800), (.4550, -1.6200, .3600)], .0200, STEEL, 8))
    parts.append(tube([(.4550, -1.6000, .3500), (.4600, -1.9400, .3500)], .0480, STEEL, 14))
    pipe = [Vector(q) for q in ((.4600, -1.9200, .3520), (.4600, -2.0900, .3480), (.4560, -2.2000, .3320), (.4490, -2.3300, .2980))]
    parts += [badges.marked(1)(tube)(smooth_line(pipe, 2), .0195, STEEL, 12), turned([(.0010, .0190), (.0014, .0165), (.0008, 0)], 12, TIRE, pipe[-1], (pipe[-1] - pipe[-2]).normalized())]


def interior(parts):
    """Red cloth on seats and bench, as in most of the pale cars."""
    n = len(parts)
    cabin(parts, SEAT_AT, [math.pi / 2 + a for a in (-1.25, 1.25)], .215, .880, .640, rear=-.90, shelf=(-1.205, .886, .24), pleats=9)
    CAR.beside_wheels(parts)
    for o in parts[n:]:
        for i, m in enumerate(o.data.materials):
            if m and m.name == mat(SEAT).name:
                o.data.materials[i] = mat(CLARET)
    parts += looking_glass(.250, 1.280, (0, 1.350))


def wheel():
    """The silver steel wheel: a ring of small square slots near the rim, and a domed chrome cap with a black ring around its brushed middle."""
    t, n = .0750, 22
    tire = [(.0610, .180), (t, .206), (t, .240), (.0690, .264), (.0520, .2850), (.0320, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[:0:-1]] + [(.003 - tire[0][0], tire[0][1] - .006)])], 30)]
    parts.append(spin([(.0600, 0, None), (.0600, .0270, TIRE), (.0610, .0520, RIM), (.0600, .0720, TIRE), (.0560, .0780, CHROME), (.0500, .0960, CHROME), (.0380, .1120, CHROME), (.0220, .1220, CHROME)], 28))
    # The mark of the swallow in the middle.
    parts.append(mesh([(.0608, -.0120, .0060), (.0608, .0020, -.0090), (.0608, .0140, .0100), (.0608, .0020, -.0020)], [(0, 1, 3), (1, 2, 3)], [RIM, RIM]))
    if parts[-1].data.polygons[0].normal.x < 0:
        parts[-1].data.flip_normals()
    # The disc around the cap, with its slots.
    rs = (.1200, .1430, .1590, .1680)
    verts, faces, mats = [], [], []
    for i in range(2 * n):
        a = math.tau * (i // 2 + (.28 if i % 2 else -.28)) / n
        verts += [polar(x, r, a) for r, x in zip(rs, (.0200, .0240, .0230, .0250))]
    m, count = len(rs), 2 * n
    for i in range(count):
        j = (i + 1) % count
        for q in range(m - 1):
            faces.append((i * m + q, i * m + q + 1, j * m + q + 1, j * m + q))
            mats.append(TIRE if q == 1 and i % 2 == 0 else STEEL)
    disc = mesh(verts, faces, mats)
    if sum(p.normal.x * p.area for p in disc.data.polygons) < 0:
        disc.data.flip_normals()
    parts.append(disc)
    parts.append(spin([(.0250, .1670, None), (.0440, .1700, RIM), (.0570, .1760, RIM), (.0640, .1830, RIM), (-.0600, .1830, TRIM), (-.0600, 0, TRIM)], 32))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


# --- From afar -------------------------------------------------------------------------------

def traffic(level):
    far = level == "far"
    stations = [REAR, -2.16, -1.40, -1.28, -1.10, -.95, .10, .95, 1.35, 1.75, 1.95, FRONT] if far else [REAR, -2.12, -1.38, -1.10, -.90, .10, 1.00, 1.65, 1.96, FRONT]
    parts, hull = CAR.light(level, stations)
    ring_ = lambda r, n: [(LAMP_AT.x + math.cos(a) * r, LAMP_AT.y + math.sin(a) * r) for a in np.linspace(0, math.tau, n, False)]
    parts.append(decal(hull, FROM_FRONT, [(-.690, .560), (.690, .560), (.690, .640), (.520, .752), (.360, .726), (-.360, .726), (-.520, .752), (-.690, .640)], TIRE, .006))
    right = [decal(hull, FROM_FRONT, ring_(.090, 9 if far else 8), LAMP, .020), decal(hull, FROM_FRONT, box_of(.600, .705, .474, .530), AMBER, .012),
             decal(hull, FROM_BACK, box_of(.400, .465, .604, .686), AMBER, .012), decal(hull, FROM_BACK, box_of(.470, .630, .598, .686), TAIL, .012), decal(hull, FROM_BACK, box_of(.636, .722, .604, .686), AMBER, .012)]
    if far:
        right += [decal(hull, FROM_FRONT, ring_(.104, 9), RIM, .014), decal(hull, SIDE_R, [(1.780, .730), (1.780, .745), (-2.120, .758), (-2.120, .744)], RIM, .010)]
        parts += [decal(hull, FROM_FRONT, box_of(-.460, .460, z - .008, z + .008), RIM, .012) for z in (.580, .615, .650, .685)]
        parts.append(box((-.825, .430, 1.000), (.140, .036, .082), CHROME))
    parts += both(right)
    return [o for o in parts if o] + [bumper(True, level), bumper(False, level)] + both(overrider(True, level) + overrider(False, level)) + [box((0, 2.050, .357), (.52, .012, .108), TRIM), box((0, REAR - .004, .631), (.52, .012, .110), TRIM)]


def bright(p):
    """The bumpers' ends leave no dark blots on the flanks."""
    if abs(p.x) > .66 and p.z > .47 and (p.y > 1.62 or p.y < -1.66):
        return .70
    if abs(p.x) < .30 and p.y < -2.18 and .54 < p.z < .72:
        return .60
    return 0


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    parts += both(sides(skin)) + names(skin) + mirror(skin) + lid(skin, skin) + boot_lid(skin)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    inside = sum(p.area for o in parts for p in o.data.polygons if o.data.materials[p.material_index].name == mat(CABIN).name)
    print("CABIN", round(inside, 2))
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("simca1301", AXLE, RADIUS, .150, TRACK, .190, lambda p: True, lift=.014, far_only=traffic, disc=STEEL, far_glass=False, bright=bright), build)
