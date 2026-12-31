"""Opel Manta A GT/E of 1974, the fuel-injected coupé with 105 hp, in the black trim it left the works with. Run as in carkit.py.

Measured in fifteen photos of nine cars at once. What makes the shape: a long bonnet that falls to a V-shaped nose with four round lamps in one black opening, a flank without
a crease whose shoulder rolls softly into bonnet and boot, broad flares over the wheels, a cabin that narrows towards the tail, a rear window lying almost flat between
two sail panels, and a tail with four round lamps in a black hollow. A black band runs from the front wing over the door, around the tail and across the boot lid.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, RADIUS = 1.215, .290
SEAT_AT = (.335, -.230, .385)
FRONT, REAR = 1.965, -2.211
PLATE_TEXT = "806 BKR 75"

# Cross-sections of the flank from the sill to the roof, as (height, half width), at places along the car. Where bonnet, windows or boot lid lie lower, the last points only lead on inwards.
SECTIONS = [
    (1.85, [(.262, .712), (.33, .722), (.42, .716), (.50, .700), (.545, .715), (.60, .728), (.655, .733), (.681, .730), (.70, .717), (.714, .694), (.722, .660), (.76, .50)]),
    (1.77, [(.262, .757), (.33, .762), (.42, .755), (.50, .745), (.56, .750), (.62, .755), (.68, .755), (.70, .749), (.718, .736), (.732, .713), (.740, .682), (.744, .655), (.78, .52)]),
    (1.70, [(.262, .770), (.33, .775), (.42, .768), (.50, .757), (.58, .763), (.66, .768), (.70, .766), (.725, .757), (.745, .738), (.760, .710), (.768, .680), (.772, .655), (.80, .52)]),
    (1.55, [(.27, .765), (.33, .778), (.42, .785), (.55, .788), (.65, .789), (.70, .786), (.735, .779), (.765, .765), (.785, .745), (.802, .715), (.812, .685), (.816, .657), (.84, .54)]),
    (1.35, [(.27, .755), (.33, .780), (.45, .798), (.58, .803), (.66, .802), (.70, .799), (.735, .793), (.765, .783), (.79, .768), (.812, .745), (.83, .715), (.842, .685), (.846, .66), (.87, .54)]),
    (1.10, [(.262, .730), (.30, .752), (.42, .790), (.55, .806), (.64, .808), (.70, .804), (.745, .797), (.78, .786), (.81, .769), (.835, .742), (.853, .710), (.862, .683), (.868, .66), (.89, .55)]),
    (.80, [(.262, .722), (.30, .748), (.42, .787), (.54, .806), (.64, .811), (.71, .808), (.765, .801), (.80, .790), (.832, .770), (.858, .742), (.874, .712), (.882, .688), (.888, .66), (.91, .55)]),
    (.50, [(.262, .722), (.30, .748), (.42, .787), (.54, .806), (.64, .811), (.71, .809), (.777, .801), (.838, .781), (.87, .768), (.90, .753), (.915, .740), (.96, .712), (1.03, .680), (1.10, .650), (1.20, .606), (1.30, .562)]),
    (.10, [(.262, .722), (.30, .748), (.42, .787), (.54, .806), (.64, .811), (.71, .809), (.784, .800), (.846, .780), (.88, .768), (.905, .757), (.93, .745), (1.01, .712), (1.10, .667), (1.19, .617), (1.265, .574), (1.33, .530)]),
    (-.40, [(.262, .722), (.305, .748), (.42, .787), (.54, .806), (.64, .811), (.71, .809), (.784, .800), (.82, .790), (.85, .777), (.88, .758), (.905, .742), (.93, .729), (1.01, .692), (1.10, .645), (1.19, .597), (1.265, .555), (1.33, .510)]),
    (-.70, [(.262, .722), (.312, .748), (.42, .789), (.54, .808), (.64, .813), (.71, .811), (.79, .802), (.82, .793), (.85, .779), (.88, .757), (.905, .737), (.93, .720), (1.01, .680), (1.10, .630), (1.19, .578), (1.265, .535), (1.33, .490)]),
    (-.97, [(.28, .730), (.316, .752), (.42, .790), (.54, .810), (.64, .815), (.71, .814), (.79, .806), (.82, .796), (.85, .780), (.88, .753), (.905, .727), (.93, .702), (.985, .650), (1.034, .627), (1.10, .600), (1.19, .552), (1.265, .505), (1.32, .460)]),
    (-1.20, [(.33, .745), (.42, .785), (.54, .808), (.64, .814), (.71, .812), (.79, .806), (.82, .795), (.85, .776), (.875, .745), (.90, .702), (.93, .657), (.96, .628), (.984, .610), (1.032, .594), (1.10, .563), (1.165, .525), (1.22, .480)]),
    (-1.50, [(.35, .720), (.42, .758), (.54, .782), (.64, .790), (.71, .791), (.775, .786), (.82, .774), (.855, .740), (.875, .705), (.90, .645), (.93, .592), (.96, .556), (1.00, .520), (1.05, .485), (1.10, .450)]),
    (-1.70, [(.355, .660), (.42, .708), (.50, .734), (.58, .746), (.66, .752), (.71, .753), (.76, .751), (.80, .742), (.83, .726), (.855, .699), (.875, .672), (.895, .626), (.915, .583), (.95, .525), (1.0, .48)]),
    (-1.90, [(.36, .628), (.385, .648), (.42, .664), (.45, .675), (.50, .694), (.56, .712), (.64, .726), (.71, .731), (.75, .731), (.78, .726), (.81, .714), (.84, .692), (.862, .666), (.880, .634), (.892, .600), (.915, .530)]),
    (-2.05, [(.36, .545), (.385, .586), (.415, .628), (.44, .648), (.465, .661), (.49, .672), (.53, .685), (.60, .702), (.66, .712), (.71, .717), (.745, .718), (.776, .714), (.808, .704), (.837, .686), (.860, .664), (.877, .630), (.886, .598), (.905, .530)]),
    (-2.15, [(.36, .530), (.385, .571), (.415, .612), (.44, .632), (.465, .645), (.49, .656), (.53, .669), (.60, .688), (.66, .698), (.71, .704), (.745, .706), (.776, .702), (.808, .690), (.835, .670), (.855, .645), (.870, .612), (.878, .590), (.90, .50)]),
]
SLICES = [(y, Curve(*points)) for y, points in SECTIONS]


@lru_cache(maxsize=None)
def across_at(z):
    return Curve(*[(y, c(z)) for y, c in SLICES])


def flank(y, z):
    """Half width of the body at the place y and the height z, both measured on the car."""
    return across_at(round(z, 4))(y)


# Along the middle: roof, bonnet and nose. The glass of the rear window and the boot lid behind it follow below.
CENTRE = Curve((-1.034, 1.277), (-.94, 1.290), (-.84, 1.301), (-.74, 1.313), (-.64, 1.326), (-.55, 1.335), (-.46, 1.342), (-.36, 1.345), (-.23, 1.346), (-.08, 1.343), (.01, 1.338), (.11, 1.328), (.20, 1.315), (.264, 1.303),
               (.78, .902), (.86, .896), (.94, .889), (1.05, .879), (1.20, .865), (1.39, .853), (1.59, .834), (1.70, .819), (1.79, .800), (1.87, .772), (1.92, .745), (1.95, .720), (1.965, .706))
LID = Curve((-2.211, .895), (-2.10, .903), (-2.0, .914), (-1.92, .930), (-1.86, .948), (-1.80, .974), (-1.74, 1.007), (-1.704, 1.027))   # the boot lid in the middle
LID_EDGE = Curve((-2.211, .8745), (-2.10, .882), (-2.0, .897), (-1.92, .915), (-1.86, .936), (-1.80, .964), (-1.74, .999), (-1.704, 1.014))   # and half a metre further out
HEAD_B, FOOT_B = -1.034, -1.704   # the rear window, in the middle

# The joint between bonnet and wing, and the crease that sets off the raised middle of the bonnet.
JOINT_X = Curve((.62, .702), (.87, .694), (1.03, .678), (1.15, .668), (1.28, .662), (1.405, .658), (1.60, .656), (1.87, .655))
JOINT_Z = Curve((.62, .893), (.87, .877), (1.03, .866), (1.15, .855), (1.28, .841), (1.405, .826), (1.525, .810), (1.626, .789), (1.673, .779), (1.728, .758), (1.774, .738), (1.821, .717), (1.867, .690))
CREASE = Curve((.78, .440), (1.15, .400), (1.60, .370), (1.965, .350))

BOTTOM = Curve((-2.25, .372), (-1.90, .366), (-1.56, .357), (-1.20, .330), (-.83, .278), (-.19, .268), (.56, .260), (.84, .262), (1.20, .270), (1.56, .275), (1.65, .264), (1.97, .263))
SILL = Curve((-2.25, .400), (-1.56, .385), (-1.20, .355), (-.83, .316), (-.19, .308), (.56, .302), (.84, .300), (1.20, .310), (1.56, .318), (1.97, .300))
# Heights along the flank that lead the rows of its mesh: the foot and the upper edge of the shoulder.
LOW = Curve((-2.25, .770), (-2.0, .790), (-1.0, .793), (-.37, .789), (.34, .778), (.85, .767), (1.05, .757), (1.2, .748), (1.4, .736), (1.6, .712), (1.75, .688), (1.87, .660))
HIGH = Curve((-2.25, .820), (-2.1, .838), (-2.0, .850), (-1.0, .858), (-.37, .852), (.34, .838), (.85, .829), (1.05, .819), (1.2, .806), (1.4, .785), (1.6, .757), (1.75, .722), (1.87, .690))
LEAN_F = Curve((.255, .020), (.330, .021), (.400, .024), (.450, .027), (.520, .020), (.600, .006), (.690, 0), (.72, 0))           # how far the face falls back in the middle
LEAN_FC = Curve((.255, .020), (.330, .022), (.400, .034), (.450, .050), (.500, .060), (.521, .054), (.551, .041), (.603, .019), (.655, .003), (.690, 0))  # and at its corners
LEAN_B = Curve((.355, .215), (.378, .182), (.421, .123), (.475, .082), (.519, .062), (.590, .051), (.651, .050), (.712, .041), (.760, .028), (.808, .012), (.843, 0), (.870, 0), (.895, .004))


def bow_f(x):
    """How far the V-shaped nose falls back beside its middle."""
    a = abs(x)
    return .093 * a + .095 * a * a


def bow_b(x):
    return .075 * x * x


def ahead(s):
    return smooth(1.30, 2.10, s) / .9253


def lean_f(x, z):
    k = min(abs(x) / .70, 1)
    return LEAN_F(z) + (LEAN_FC(z) - LEAN_F(z)) * k * k


def warp(x, y, z):
    """Bends the stations: along the nose, along the two edges of the rear window, along the tail."""
    a = min(abs(x), .52)
    window = (.18 * a * a + .92 * a ** 4) * smooth(-1.98, FOOT_B, y) * (1 - smooth(FOOT_B, HEAD_B, y)) + .28 * a ** 4 * smooth(FOOT_B, HEAD_B, y) * (1 - smooth(HEAD_B, -.70, y))
    y_ = y - ahead(y) * bow_f(x) - smooth(1.80, FRONT, y) * lean_f(x, z)
    return x, y_ + bow_b(x) * smooth(-1.75, REAR, y) + LEAN_B(z) * smooth(-2.0 + .40 * smooth(.52, .40, z), REAR, y) + window * smooth(.875, .935, z), z


SCREEN = Windscreen((.545, .150, 1.288, .114, .015), (.715, .545, .920, .192, .021), (.735, .585, .900, .205, .012), ((.737, .912), (.570, 1.288)), .030, (.050, .045), tight=.014, curl=.8, reach=1.06, back=.30, ahead=.20)


@lru_cache(maxsize=None)
def placed(s, z):
    """Where the flank of the station s really is at the height z, once both ends are bent."""
    y = s
    for _ in range(4):
        y = COACH.warp(flank(y, z), s, z)[1]
    return y


def row(z, n=1, crease=False, fine=False):
    """A row of the mesh along the flank at the height z(place)."""
    def high(s):
        return z(placed(s, z(s)))
    return Line(high, lambda s: flank(placed(s, high(s)), high(s)), n, crease, fine)


def blend(a, b):
    """The upper rows stand closer together where the sail panels run out."""
    return lambda y: HIGH(y) + a + (b - a) * smooth(-.95, -1.40, y)


LINES = [row(BOTTOM), row(lambda y: BOTTOM(y) + (SILL(y) - BOTTOM(y)) * .5, fine=True), row(SILL, 2), row(lambda y: .42 + .02 * smooth(-1.5, -1.9, y)), row(lambda y: .475, fine=True), row(lambda y: .53, 2), row(lambda y: .64), row(lambda y: LOW(y) * .55 + .64 * .45, fine=True),
         row(LOW), row(lambda y: (LOW(y) + HIGH(y)) / 2, fine=True), row(HIGH), row(blend(.012, .010), fine=True), row(blend(.026, .021)), row(blend(.042, .035), fine=True), row(blend(.058, .050)), row(blend(.090, .072), fine=True),
         row(blend(.158, .100), 1), row(blend(.205, .128), fine=True), row(blend(.250, .160)), row(blend(.340, .220)), row(blend(.415, .290), fine=True), row(blend(.500, .360))]


def top(x, s):
    a = abs(x)
    if s > .45:   # (the bonnet: its rear edge ends at .585 at the sides)
        y = s - ahead(s) * bow_f(.655)
        c, jx, jz, k = CENTRE(s), JOINT_X(y), JOINT_Z(y), CREASE(s)
        if a > jx:
            return jz + .06 * min(a - jx, .05)
        raised = .0075 * (1 - smooth(1.35, 1.75, s))
        return c - raised - (c - jz - raised) * (a / jx) ** 2.1 + raised * smooth(k + .012, k - .012, a)
    if s >= HEAD_B:
        a = min(a, .62)
        # The roof falls towards its edges. Towards the rear window it takes over the bow of the glass.
        k = smooth(-.60, HEAD_B, s)
        return CENTRE(s) - (.105 * a * a + .05 * a ** 6) * (1 - k) - (.075 * a * a + .378 * min(a, .50) ** 4) * k
    if s >= FOOT_B:
        t, a = (HEAD_B - s) / (HEAD_B - FOOT_B), min(a, .56)
        b = min(a, .50)
        head, foot = 1.277 - .075 * a * a - .378 * b ** 4, 1.027 - .074 * a * a + .084 * b ** 4
        return head + (foot - head) * t + .018 * t * (1 - t)
    c = LID(s)
    return c - (c - LID_EDGE(s)) * min(a, .66) ** 2 / .25


def corner(s):
    """The sections already roll over into bonnet and lid: only the roof has an edge of its own."""
    return .014 + .030 * smooth(-1.10, -.80, s) * (1 - smooth(.10, .40, s))


def columns(s):
    """Where the lengthwise edges of the top run: the joint of the bonnet and the crease beside its raised middle; evenly elsewhere."""
    if s < SCREEN.sill + .02:
        return [0, .03, .07, .13, .21, .31, .42, .54, .68, .84, 1]
    x = COACH.flank(s)
    r = COACH.corner(s)
    edge = x(COACH.edge(s, x)) - (r[0] if isinstance(r, tuple) else r)
    k = CREASE(s)
    j = min(JOINT_X(s - ahead(s) * bow_f(.655)), edge - .010)
    return [1 - v / edge for v in (edge, (edge + j) / 2, j, j - .05, (j - .05 + k + .012) / 2, k + .012, k, k - .012, .22, .09, 0)]


STATIONS = [*np.linspace(REAR, -2.185, 4), -2.165, -2.14, -2.11, -2.075, -2.035, -1.99, -1.94, -1.89, -1.845, -1.805, -1.77, -1.735, FOOT_B, -1.66, -1.60, -1.53, -1.45, -1.37, -1.29, -1.21, -1.13, -1.075, HEAD_B, -.99, -.93, -.86,
            *np.linspace(-.77, .05, 8), .12, .18, .84, .90, .96, *np.linspace(1.04, 1.60, 8), *np.linspace(1.665, 1.90, 7), 1.925, 1.942, 1.955, FRONT]
COACH = Coach(STATIONS, LINES, top, corner, columns, warp, .012, .010, screen=SCREEN)
COACH.cols = {None: 7, "far": (0, 1), "tiny": (0, 1)}   # the nose is a V from above: from afar it needs its middle, too
COACH.valley = "flat"

ARCH_F = smooth_line([(1.522, .235), (1.530, .300), (1.545, .360), (1.542, .410), (1.526, .461), (1.495, .513), (1.452, .551), (1.408, .573), (1.338, .588), (1.251, .594), (1.165, .592), (1.095, .582), (1.035, .559), (.983, .520), (.939, .456), (.906, .391), (.876, .336), (.848, .290), (.829, .235)], 2)
ARCH_B = smooth_line([(-.834, .235), (-.842, .320), (-.853, .392), (-.884, .462), (-.936, .524), (-.997, .559), (-1.066, .577), (-1.153, .587), (-1.240, .586), (-1.327, .577), (-1.414, .557), (-1.458, .536), (-1.502, .492), (-1.530, .440), (-1.546, .385), (-1.550, .310), (-1.550, .235)], 2)
DOOR_GLASS = [(.434, .926, .012), (.100, 1.226, .075), (-.150, 1.232, .3), (-.377, 1.232, .012), (-.386, .936, .010), (0, .922, .3)]
QUARTER_GLASS = [(-.433, .937, .012), (-.440, 1.231, .012), (-.612, 1.228, .080), (-.870, 1.045, .100), (-.924, .994, .050), (-.850, .952, .090), (-.624, .942, .3)]
BACKLIGHT = mirror_x([(0, 1.268, .5), (.260, 1.262, .3), (.478, 1.236, .010), (.489, 1.030, .050), (.300, 1.031, .3), (0, 1.037, .5)])
# The black frames around the side windows, painted on the pressing.
FRAMES = [(-.889, .943), (-.945, .969), (-.967, 1.004), (-.949, 1.048), (-.886, 1.106), (-.752, 1.207), (-.700, 1.246), (-.671, 1.262), (-.618, 1.274), (-.440, 1.280), (-.261, 1.280), (-.083, 1.277), (.060, 1.270), (.110, 1.258), (.145, 1.236),
          (.222, 1.168), (.351, 1.054), (.480, .922), (.501, .892), (.435, .898), (.169, .902), (-.185, .907), (-.538, .9095), (-.700, .915), (-.810, .925)]


def wider(path, d=.014):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the flare. Not at its feet, where the flare has run out."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (1 + d * smooth(.29, .36, p[1]) / r), p[1] + d * smooth(.25, top_, p[1]))) for p in path]


CAR = Family(COACH, (wider(ARCH_F), wider(ARCH_B)), [DOOR_GLASS, QUARTER_GLASS], SCREEN.outline(), BACKLIGHT, (-1.52, .56, .235, (-.79, .600)), .44, None, (.010, .030, .026), (None, None), .012, .03, lips=(None, None), rubber=(TIRE, TIRE), houses=.022, under=-.95)

FRONT_DOOR = [(.500, .895), (.557, .882), (.600, .835), (.630, .775), (.643, .733), (.654, .664), (.662, .579), (.662, .493), (.653, .382), (.640, .298)]
REAR_DOOR = [(-.4085, .906), (-.418, .890), (-.444, .854), (-.462, .784), (-.470, .697), (-.474, .609), (-.474, .477), (-.473, .407), (-.460, .354), (-.430, .328), (-.390, .3165)]
LID_SIDE = [(.589, -2.186), (.590, -2.100), (.591, -2.020), (.592, -1.900), (.591, -1.800), (.586, -1.735), (.568, -1.683), (.538, -1.645), (.500, -1.622), (.470, -1.622)]   # seen from above
PANEL = [(0, .8635, .4), (.300, .8580, .3), (.560, .8450, .2), (.690, .8370, .095), (.6805, .700, .2), (.6650, .6060, .020), (0, .6060, .4)]   # the black hollow of the tail, seen from behind
OPENING = [(0, .6940, .4), (.300, .6875, .3), (.7300, .6710, .048), (.7060, .5160, .055), (.300, .5145, .3), (0, .5140, .4)]   # lamps and grille, seen from the front

# The band: heights of its outer edges along the flank, up to the tail, where it turns.
BAND_HIGH = [(1.800, .7130), (1.760, .7215), (1.720, .7320), (1.680, .7450), (1.600, .7680), (1.470, .7930), (1.350, .8110), (1.200, .8250), (1.050, .8350), (.850, .8410), (.650, .8440), (.340, .8450), (0, .8480), (-.370, .8520), (-.700, .8570), (-1.0, .8590), (-1.500, .8590), (-1.850, .8590)]
BAND_LOW = [(1.800, .7130), (1.690, .7170), (1.600, .7250), (1.470, .7330), (1.400, .7390), (1.200, .7480), (1.050, .7570), (.850, .7670), (.650, .7730), (.340, .7780), (0, .7840), (-.370, .7890), (-.700, .7920), (-1.0, .7930), (-1.500, .7910), (-1.960, .7900)]
S2, TAU_ = math.sqrt(.5), 2 * math.pi
QUARTER = Frame((0, 0, 0), (0, 1, 0), (-S2, 0, -S2), (-S2, 0, S2))   # a drawing board that sees flank and lid alike


def nose(u, v, d):
    """A point on the face, d ahead of it."""
    return Vector((u, FRONT - bow_f(u) * ahead(FRONT) - lean_f(u, v) + d, v))


def tail(u, v, d):
    """A point on the rear end, d behind it."""
    return Vector((u, REAR + bow_b(u) + LEAN_B(v) - d, v))


def hollow(v):
    """How deep the black panel lies in the tail: most under the lip of the lid."""
    return .010 + .014 * smooth(.74, .86, v)


def panel(u, v, d):
    return tail(u, v, d - hollow(v))


def loft(loops, material, look):
    """A surface through closed loops with equally many points, facing against `look`."""
    return sheet([line + line[:1] for line in loops], material, look)


def flare(skin, path, broad_):
    """The broad flare around a wheel: it swells softly out of the flank, is fullest close to its edge and turns into the well. broad_: its width at the top."""
    rows, pts, high_ = [], resample(path, .046, False), max(p[1] for p in path)
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        k = smooth(.28, high_ - .10, p[1])
        wide = broad_ * (.42 + .58 * k)
        line = []
        for u, h in ((0, -.050), (0, .0040), (.05, .0105), (.16, .0140), (.34, .0128), (.55, .0085), (.76, .0036), (.90, .0010), (1, -.0008)):
            hit = SIDE_R.shoot(skin, p + out * max(u * wide, .016))
            if hit:
                back = min(u * wide - .016, 0)
                line.append(hit[0] + Vector((h * (.35 + .65 * k) if h > 0 else h, out.x * back, out.y * back)))
        if len(line) == 9:
            rows.append(line)
    o = sheet(rows, PAINT, SIDE_R.d)
    finish(o, 50)
    return o


def on_board(p):
    return Vector(((p - QUARTER.o).dot(QUARTER.u), (p - QUARTER.o).dot(QUARTER.v)))


def band(skin):
    """The outer edges of the band on the board `QUARTER`: from the point on the front wing to beyond the middle of the boot lid."""
    def side(line):
        return [on_board(Vector((flank(y, z), y, z))) for y, z in line]

    def lid_(line):
        return [on_board(FROM_TOP.shoot(skin, p)[0]) for p in line]
    front, back = (lambda x: (x, -2.026 + .075 * x * x)), (lambda x: (x, -2.166 + .100 * x * x))
    high = side(BAND_HIGH) + lid_([(.672, -1.945), (.661, -1.966), (.643, -1.983), (.620, -1.993), *[front(x) for x in (.59, .50, .40, .25, .10, -.05)]])
    low = side(BAND_LOW) + side([(-2.010, .7905), (-2.045, .7940), (-2.070, .8040), (-2.090, .8200)]) + lid_([(.665, -2.113), (.635, -2.124), *[back(x) for x in (.59, .50, .40, .25, .10, -.05)]])
    return smooth_line(high, 3), smooth_line(low, 3)


def shifted(line, d):
    """A line on the board, moved sideways by d."""
    out = []
    for i, p in enumerate(line):
        t = line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]
        out.append(p + Vector((-t.y, t.x)).normalized() * d)
    return out


def core(high, low, d):
    """The band inside its two thin lines, d from their outer edges."""
    a, b = shifted(high, d), shifted(low, -d)
    gap = Curve(*[(p.x, p.y) for p in a if p.x > 1.2]), Curve(*[(p.x, p.y) for p in b if p.x > 1.2])
    tip = next(y for y in np.arange(1.80, 1.2, -.002) if gap[0](y) - gap[1](y) > .001)
    return [Vector((tip, (gap[0](tip) + gap[1](tip)) / 2))] + [p for p in a if p.x < tip - .004] + [p for p in b if p.x < tip - .004][::-1]


def bonnet_area():
    """What is black in front of the windscreen, seen from above: bonnet, front panel and cowl, up to a painted rim along the nose."""
    side = [(JOINT_X(y), y) for y in np.linspace(.66, 1.820, 14)]
    rim_ = [(.648, 1.838), (.628, 1.853), (.600, 1.862), (.500, 1.880), (.330, 1.905), (.110, 1.932), (0, 1.942)]
    return mirror_x([(0, SCREEN.y(1, 0) - .02), (.30, SCREEN.y(1, .30) - .02), (.60, SCREEN.y(1, .60) - .02), (.690, .570), *side, *rim_][::-1])


APRON = [(.2690, .3195), (.3265, .3310)]   # heights of the black band around the spoiler and of the thin line above it


def shell(parts, panes):
    def more(skin):
        return [pocket(skin, FROM_FRONT, rounded(mirror_x(OPENING), .04), .080, TIRE, .05, lift=.03),
                pocket(skin, FROM_BACK, rounded(mirror_x(PANEL), .04), lambda p: hollow(p[1]), TIRE, .05, lift=.03, draft=.007),
                # The space under the rear window reaches as far to the sides as its glass.
                pocket(skin, FROM_TOP, mirror_x([(0, -1.062), (.300, -1.058), (.466, -1.046), (.470, -1.300), (.470, -1.590), (.300, -1.650), (0, -1.674)]), .150, CABIN, .08)]

    def paint(hull):
        painted(hull, FROM_TOP, bonnet_area(), SATIN)
        line = core(*band(Skin(hull)), .0105)
        for f in (QUARTER, QUARTER.mirrored()):
            painted(hull, f, line, SATIN)
        # Below the lamps the nose leans back, so that both outlines catch it from above, too.
        for p in hull.data.polygons:
            if p.center.z < .69:
                p.material_index = 0
        for f in (SIDE_R, SIDE_L):
            painted(hull, f, FRAMES, TIRE)
        for low, high in APRON:
            ring = [(-.56, low), (.56, low), (.56, high), (-.56, high)]
            painted(hull, FROM_FRONT, ring, SATIN)
            for f in (SIDE_R, SIDE_L):
                painted(hull, f, [(1.50, low), (2.0, low), (2.0, high), (1.50, high)], SATIN)
    skin = CAR.shell(parts, panes, more, (), paint)
    parts += both([flare(skin, [p for p in ARCH_F if p[1] > .290], .066), flare(skin, [p for p in ARCH_B if p[1] > .300], .068)])
    return skin


def gap(skin, line, width=.0050, frame=FROM_TOP):
    """A joint across rounded metal: a little proud and in short steps, or it sinks into the facets and looks dashed."""
    return ribbon(skin, frame, line, width, TIRE, .0016, step=.020)


@badges.marked(2)
def thin_lines(skin):
    """The lines that run along both edges of the band. They are 5 mm wide: too fine to see from 16 m on."""
    high, low = band(skin)
    return [ribbon(skin, QUARTER, line, .0055, SATIN, .0007, step=.030) for line in (shifted(high, .003), shifted(low, -.003))]


def sides(skin):
    """Joints, louvre and handle, for the right side."""
    out = [seam(skin, SIDE_R, line, .0050, step=.030, n=4) for line in (FRONT_DOOR, REAR_DOOR)]
    out.append(seam(skin, SIDE_R, [(.640, .298), (.30, .302), (-.10, .308), (-.390, .3165)], .0050, step=.09))
    # The gap around the door's frame, and the upright one behind its window.
    out.append(ribbon(skin, SIDE_R, [(-.4085, .908), (-.409, 1.100), (-.4075, 1.279)], .0070, TIRE, .0016, step=.06))
    # The louvre in the sail panel: five blades in a black frame.
    a, b, c, d = (Vector(p) for p in ((-1.239, .984), (-1.031, .985), (-.993, 1.034), (-1.187, 1.032)))
    out.append(patch("louvre", skin, SIDE_R, rounded([a, b, c, d], .006, 3), TIRE, .0012, .05))
    out.append(ribbon(skin, SIDE_R, rounded([a, b, c, d], .006, 3), .0050, TRIM, .0030, True, .03, .0015))
    for t in (.18, .39, .60, .81):
        out.append(ribbon(skin, SIDE_R, [a.lerp(d, t) + Vector((.006, 0)), b.lerp(c, t) - Vector((.006, 0))], .0062, TRIM, .0030, step=.10, crown=.0018))
    return out + handle(skin)


def handle(skin):
    """A black lever over a hollow in the band, with the lock at its rear end."""
    at, nor, _ = SIDE_R.shoot(skin, (-.330, .822))
    lean = math.atan2(nor.z, nor.x)
    out = [patch("cup", skin, SIDE_R, badges.circle(.040, 20, -.330, .8170, .0250), TIRE, .0008, .04), box(at + nor * .016 + Vector((0, .003, .008)), (.0095, .168, .0165), TRIM, .0040, 2, rot=(0, -lean, 0))]
    out.append(box(at + nor * .006 + Vector((0, .068, .008)), (.018, .026, .0140), TRIM, .0040, 1, rot=(0, -lean, 0)))
    p, n, _ = SIDE_R.shoot(skin, (-.388, .8190))
    return out + [turned([(-.002, .0125), (.0085, .0118), (.0105, .0085), (.0095, 0)], 16, RIM, p, n)]


def signs(skin):
    """The ray behind each front wheel and the letters in the band, on both sides."""
    out = []
    for f, k in ((SIDE_R, -1), (SIDE_L, 1)):
        out += badges.ray(badges.spot(skin, f, (.816, .493)), .092, TIRE, .0045, -k)
        out += badges.gte(badges.spot(skin, f, (.722, .8045), True), .136, .0500, PAINT, .090, .10, 0, .0012)
    return out


def lid(skin):
    """The bonnet with its joints, slots, washers and wipers."""
    side = [(JOINT_X(y), y) for y in np.linspace(.640, 1.858, 34)]
    out = both([gap(skin, side, .0050)])
    out.append(gap(skin, [(x, 1.744 - .166 * x * x - .013 * x ** 4) for x in np.linspace(-.655, .655, 29)]))
    out.append(gap(skin, [SCREEN.between(1, x) for x in np.linspace(-.690, .690, 29)]))
    # Two fields of slots, each in two columns.
    right = []
    for x0, x1 in ((.120, .248), (.268, .396)):
        for k in range(6):
            y = .020 + .0140 * k
            right.append(patch("slot", skin, FROM_TOP, [(x, SCREEN.y(2, x) + y + w) for x, w in ((x0, 0), (x1, 0), (x1, .0055), (x0, .0055))], CABIN, .0010, .2))
            right.append(ribbon(skin, FROM_TOP, [(x, SCREEN.y(2, x) + y - .0028) for x in (x0, (x0 + x1) / 2, x1)], .0040, TRIM, .0024, step=.2, crown=.0010))
    out += both(right)
    for x in (-.300, .300):
        at, nor, _ = FROM_TOP.shoot(skin, (x, .960))
        out.append(turned([(-.002, .009), (.005, .008), (.009, .005), (.010, 0)], 10, TRIM, at, nor))
    p = on(skin, FROM_FRONT)
    for (px, py), (ax, az), blade in (((-.545, .672), (-.180, 1.015), [(.040, .992), (-.070, 1.006), (-.180, 1.012), (-.300, 1.004), (-.420, .985)]), ((.065, .748), (.330, 1.010), [(.560, .972), (.450, .993), (.330, 1.006), (.200, 1.008), (.100, 1.003)])):
        at, nor, _ = FROM_TOP.shoot(skin, (px, py))
        out += [turned([(-.004, .013), (.016, .012), (.022, .008), (.023, 0)], 12, TRIM, at, nor),
                tube([at + nor * .017, p(px + (ax - px) * .22, .962, .020), p((px + ax) / 2, (.965 + az) / 2, .024), p(ax, az, .019)], .0052, TRIM, 6), tube([p(x, z, .012) for x, z in blade], .0048, TRIM, 5)]
    at, nor, _ = FROM_TOP.shoot(skin, (-.512, 1.846))
    out += badges.gte(badges.Place(at, nor, (.185, -1, 0), skin), .184, .0470, PAINT, .095, .55, 0, .0010)
    return out


def face(parts):
    """The black opening with its frame, four lamps, the slats and the emblem."""
    outer = rounded(mirror_x(OPENING), .04)
    inner = [Vector(p) for p in badges.grown(outer, -.0095)]
    fine = []
    for line in (outer, inner):
        new = []
        for i, a in enumerate(line):
            b, n = line[(i + 1) % len(line)], max(1, math.ceil((outer[(i + 1) % len(outer)] - outer[i]).length / .05))
            new += [a.lerp(b, k / n) for k in range(n)]
        fine.append(new)
    o = loft([[nose(p.x, p.y, d) for p in line] for line, d in ((fine[0], -.020), (fine[0], .0040), ([a.lerp(b, .4) for a, b in zip(*fine)], .0065), (fine[1], .0030), (fine[1], -.045))], TRIM, (0, -1, 0))
    finish(o, 40)
    parts.append(o)
    right = []
    for x, z, y in ((.614, .592, 1.797), (.439, .597, 1.836)):
        right += round_lamp((x, y, z), .0680, LAMP, RIM, .016, 12, .0055, frosted=False)
        # A black bowl around each lamp.
        right.append(turned([(-.030, .0745), (.012, .0790), (.016, .0815), (.012, .0840), (-.030, .0850)], 28, TRIM, (x, y - .008, z), (0, 1, 0)))
    parts += both(right)
    # Five slats with a lit front edge, bent in the middle like the nose.
    us = [-.352, -.300, -.200, -.100, 0, .100, .200, .300, .352]
    for z in (.6580, .6300, .6020, .5740, .5460):
        o = sheet([[nose(u, z + h, d) for h, d in ((.0030, -.050), (.0032, -.0135), (.0012, -.0110), (-.0022, -.0120), (-.0040, -.050))] for u in us], TRIM, (0, -1, 0))
        finish(o, 30)
        parts.append(o)
        parts.append(sheet([[nose(u, z + h, d) for h, d in ((.0031, -.0131), (.0013, -.0107))] for u in us], STEEL, (0, -1, 0)))
    parts += both([box((.352, nose(.352, .60, 0).y - .032, .6000), (.006, .044, .150), TRIM)])
    place = badges.Place(nose(0, .600, -.0085), (0, 1, 0))
    parts += badges.opel(place, .0415, RIM, .0120, .16, .0150)
    x = -.2445
    out = Vector((-.093 - .19 * .2445, 1, 0))
    parts.append(badges.word(badges.Place(nose(x, .6300, -.0085), out), "OPEL", .0215, RIM, .098, 0, .0040, bold=.075))


def bumper(front, level=None):
    if front:
        half = [(.792, 1.630), (.802, 1.690), (.804, 1.760), (.796, 1.830), (.772, 1.880), (.728, 1.916), (.640, 1.945), (.480, 1.981), (.260, 2.020), (.070, 2.047), (0, 2.050)]
        ways = [(-1, 0), (-1, 0), (-1, -.03), (-.92, -.36), (-.72, -.70), (-.42, -.92), (-.26, -.97), (-.18, -.98), (-.14, -.99), (-.05, -1), (0, -1)]
        z = lambda p: .4785 - .009 * smooth(.45, .80, abs(p.x))
        prof = [(.0180, .105), (.0270, .070), (.0315, .034), (.0285, .0130), (.0180, .0025), (.0030, 0), (-.0150, .0025), (-.0280, .0110), (-.0350, .0260), (-.0350, .040)]
    else:
        half = [(.738, -2.000), (.745, -2.050), (.744, -2.105), (.728, -2.160), (.690, -2.202), (.620, -2.230), (.480, -2.252), (.250, -2.279), (0, -2.290)]
        ways = [(-1, 0), (-1, .03), (-.97, .24), (-.78, .62), (-.45, .89), (-.22, .97), (-.13, .99), (-.07, 1), (0, 1)]
        z = lambda p: .5800
        prof = [(.0250, .105), (.0320, .070), (.0330, .034), (.0270, .0120), (.0150, .0020), (0, 0), (-.0150, .0025), (-.0270, .0110), (-.0320, .0260), (-.0320, .040)]
    if level:
        keep = [0, 3, 5, 7, -1] if level == "far" else [0, 4, -1]
        half, ways = [half[i] for i in keep], [ways[i] for i in keep]
        prof = [prof[i] for i in ((0, 2, 4, 6, 9) if level == "far" else (0, 2, 6, 9))]
    n = 0 if level else 3
    path = plan(half, n)
    inner = plan([(x + a * INNER, y + b * INNER) for (x, y), (a, b) in zip(half, ways)], n)

    def profile(p, i, m):
        # Its ends close in a flat rounded tongue.
        t = 1 if level else min(1, .35 + 9 * min(i, m - 1 - i) / m)
        return [(z(p) + h * t, d) for h, d in prof]
    o = wrap(path, profile, CHROME, inner=inner)
    finish(o, 40)
    return o


def plate(centre, back):
    """The number plate, white on black. Its characters count as lettering: the version from 16 m on would keep a single one of them."""
    *board, text = number_plate(centre, back, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    return board + badges.marked(2)(lambda: [text])()


def bumpers(parts):
    parts += [bumper(True), bumper(False)]
    parts += straps(parts, (0, 1.985, .3560)) + plate(Vector((0, 1.985, .3560)), False) + plate(Vector((0, panel(0, .70, 0).y - .0120, .7050)), True)
    # Amber signals under the front bumper, in black trays.
    right = []
    for u0, u1, v0, v1, d0, d1, m in ((.470, .646, .3850, .4370, -.030, .0060, TIRE), (.476, .640, .3910, .4330, 0, .0150, AMBER)):
        ring = rounded([(u0, v0, .020), (u1, v0, .024), (u1, v1, .006), (u0, v1, .006)], .01, 3)
        o = loft([[nose(p.x, p.y, d) for p in line] for line, d in ((ring, d0), (ring, d1 - .003), ([Vector(q) for q in badges.grown(ring, -.003)], d1))], m, (0, -1, 0))
        finish(o, 40)
        right.append(o)
        ring = [Vector(q) for q in badges.grown(ring, -.003)]
        v, f, _ = fill(ring, .03, False)
        face_ = make("lens", [nose(p.x, p.y, d1) for p in v], f, m)
        if sum(p.normal.y * p.area for p in face_.data.polygons) < 0:
            face_.data.flip_normals()
        right.append(face_)
    # Fog lamps hang below it. Their glass stays dark: it belongs to a switch of its own.
    at = Vector((.404, 2.010, .3420))
    right += [turned([(-.052, 0), (-.050, .030), (-.034, .058), (-.010, .0700), (.004, .0710), (.007, .0670)], 24, CHROME, at, (0, 1, 0)), turned([(-.004, .0670), (-.012, 0)], 20, REFLECTOR, at, (0, 1, 0))]
    right += round_lamp(at, .0670, PRESSED, CHROME, .012, 11, .0030, frosted=False)[1:] + [box(at + Vector((0, -.030, .078)), (.020, .024, .030), CHROME, .004, 1)]
    parts += both(right)
    # Two plate lights sit on the rear bumper.
    for x in (-.132, .132):
        parts.append(box((x, -2.262 + .075 * x * x, .6210), (.056, .046, .022), CHROME, .007, 2, taper=(.90, .70)))
    parts.append(tube([(-.30, -1.42, .380), (-.30, -1.55, .285), (-.300, -1.90, .305), (-.285, -2.060, .318), (-.285, -2.185, .316)], .0210, STEEL, 12))
    parts.append(turned([(0, .0180), (.002, 0)], 12, CABIN, (-.285, -2.1856, .316), (0, -1, 0)))


def tail_lamp(x, z, outer):
    """A round lamp in a chrome ring: the outer one amber over red with a small ring in the middle, the inner one red around a clear eye."""
    at = panel(x, z, .004)
    look = Vector((-.15 * x, -1, 0)).normalized()
    side = look.cross(Vector((0, 0, 1))).normalized()   # (to the left, seen from behind)
    out = [turned([(-.012, .0732), (.0100, .0722), (.0105, .0665), (-.003, .0620)], 28, RIM, at, look), turned([(-.002, .0630), (.0015, .0560)], 28, TIRE, at, look)]
    n, radii = 28, [(0, .0285), (.0165, .0285), (.0180, .0300), (.0215, .0290), (.0400, .0278), (.0525, .0262), (.0565, .0215), (.0575, -.0010)]
    if outer:
        radii[1:4] = [(.0195, .0285), (.0215, .0300), (.0245, .0289)]
    vs = [at + look * radii[0][1]] + [at + side * (r * math.cos(TAU_ * k / n)) + Vector((0, 0, r * math.sin(TAU_ * k / n))) + look * d for r, d in radii[1:] for k in range(n)]
    fs, ms = [], []
    for j in range(len(radii) - 1):
        for k in range(n):
            a, b = 1 + (j - 1) * n + k, 1 + (j - 1) * n + (k + 1) % n
            fs.append([0, 1 + k, 1 + (k + 1) % n] if not j else [a, a + n, b + n, b])
            upper = math.sin(TAU_ * (k + .5) / n) > 0
            ms.append((0 if upper else 1) if outer else 1)
    o = make("lens", vs, fs, AMBER)
    o.data.materials.append(mat(TAIL))
    for p, m in zip(o.data.polygons, ms):
        p.material_index = m
    if sum(p.normal.dot(look) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    finish(o, 40)
    # The clear eye lies on the red glass: from afar it is left out, and no hole stays behind.
    return out + [o] + ([] if outer else [turned([(.0270, .0168), (.0300, .0162), (.0306, 0)], 18, PRESSED, at, look)])


def rear(parts, skin):
    """Joints of the lid, lamps, letters, emblem and lock."""
    parts += both([gap(skin, smooth_line(LID_SIDE, 3), .0050)])
    # Its lower edge crosses the panel, and its sides come down to it.
    us = np.linspace(-.589, .589, 25)
    foot = lambda u: .8090 - .017 * u * u
    parts.append(sheet([[panel(u, foot(u) + h, d) for h, d in ((.0030, .0002), (.0025, .0030), (-.0020, .0012), (-.0030, .0002))] for u in us], TIRE, (0, 1, 0)))
    parts += both([sheet([[panel(.589 + h, v, .0012) for h in (-.0022, .0022)] for v in np.linspace(foot(.589), .8360, 4)], CABIN, (0, 1, 0))])
    # The foot of the panel steps out towards the bumper.
    us = np.linspace(-.655, .655, 21)
    step = sheet([[panel(u, z, d) for z, d in ((.6420, -.003), (.6370, .0060), (.6280, .0190), (.6120, .0230), (.6040, .0200), (.5900, .0050))] for u in us], TRIM, (0, 1, 0))
    finish(step, 40)
    parts.append(step)
    parts += both(tail_lamp(.589, .7150, True) + tail_lamp(.4235, .7155, False))
    parts.append(turned([(-.004, .0150), (.007, .0145), (.010, .0110), (.008, 0)], 16, RIM, panel(0, .8450, 0), (0, -1, 0)))
    parts += badges.gte(badges.Place(panel(.432, .8265, .0075), (-.065, -1, .10)), .124, .0290, RIM, .105, .12, 0, .0035)
    at, nor, _ = FROM_TOP.shoot(skin, (0, -2.0960))
    parts += badges.opel(badges.Place(at, nor, (0, 1, 0)), .0300, RIM, .0060, .17)
    # A pressed slot under the bumper, for the jack.
    p = on(skin, FROM_BACK)
    parts.append(ribbon(skin, FROM_BACK, rounded(box_of(-.098, .098, .5000, .5210), .009, 3), .0050, PAINT, .0002, True, .03, -.0016))


def filler(skin):
    """The bright cap on the right rear wing, with a ray on it."""
    at, nor, _ = SIDE_R.shoot(skin, (-1.655, .570))
    out = [turned([(-.004, .0480), (.0012, .0478), (.0014, .0440)], 28, TIRE, at, nor), turned([(-.004, .0440), (.0050, .0435), (.0072, .0400), (.0080, .0270), (.0084, 0)], 28, RIM, at, nor)]
    return out + badges.ray(badges.Place(at + nor * .0084, nor), .062, TIRE, .0016)


def wheel():
    """The Rostyle wheel: a bright deep rim, a black centre with four satin arms, eight slots and a cap with the emblem."""
    tire = [(.0640, .1790), (.0800, .1900), (.0905, .2090), (.0925, .2300), (.0885, .2560), (.0740, .2760), (.0580, .2850), (.0400, RADIUS), (.0370, .2845), (.0290, .2845), (.0260, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 28),
             spin([(.0300, .1490, None), (.0310, .1560, TRIM), (.0480, .1610, RIM), (.0700, .1640, RIM), (.0755, .1690, CHROME), (.0770, .1810, CHROME), (.0700, .1830, CHROME), (-.0600, .1800, TRIM), (-.0600, 0, TRIM)], 28),
             spin([(.0560, 0, None), (.0560, .0340, TRIM), (.0400, .0540, TRIM), (.0340, .0800, TRIM), (.0290, .1000, TRIM)], 24), vents(.0290, .1000, .1500, 8, .60, TRIM, .62)]
    # The arms rise from the rim to the cap.
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        rows = []
        for r, half, x in ((.0330, .0100, .0600), (.0560, .0105, .0530), (.0900, .0125, .0450), (.1250, .0160, .0400), (.1540, .0220, .0400)):
            rows.append([(x + dx, r * math.cos(a) - w * math.sin(a), r * math.sin(a) + w * math.cos(a)) for dx, w in ((-.012, -half * 1.15), (0, -half), (.0030, 0), (0, half), (-.012, half * 1.15))])
        parts.append(sheet(rows, RIM, (-1, 0, 0)))
        b = k * math.pi / 2
        parts.append(turned([(-.004, .0100), (.012, .0095), (.0175, .0060), (.0190, 0)], 8, CHROME, (.0380, .0620 * math.cos(b), .0620 * math.sin(b)), (1, 0, 0)))
    parts.append(spin([(.0560, .0365, None), (.0760, .0360, RIM), (.0785, .0330, RIM), (.0765, .0285, RIM), (.0765, 0, TRIM)], 24))
    for o in parts:
        finish(o, 34)
    parts += badges.opel(badges.Place((.0765, 0, 0), (1, 0, 0)), .0185, PLATE, .0008, .17)
    return join("wheel", parts)


def interior(parts):
    new = []
    cabin(new, SEAT_AT, [math.pi / 2 * 3, math.pi / 6, math.pi * 5 / 6], .300, .890, .620, shelf=(-1.300, .900, .46))
    # The sports seats have backs that reach higher than the common ones: their headrests stand level with the upper third of the side windows.
    for o in new:
        for v in o.data.vertices:
            if -.72 < v.co.y < -.35 and abs(v.co.x) < .62 and v.co.z > .50:
                v.co.z += .105 * smooth(.50, .86, v.co.z)
    CAR.beside_wheels(new)
    parts += new + looking_glass(.070, 1.215, (0, 1.300))


def mirrors(skin):
    """Black mirrors on both doors, their housings as round as an egg cut in half."""
    at, turn = Vector((.862, .275, .9600)), Matrix.Rotation(-.16, 3, "Z")
    ring = lambda k, y, n=20: [at + turn @ Vector((math.copysign(abs(math.cos(TAU_ * i / n)) ** .80, math.cos(TAU_ * i / n)) * .074 * k, y, math.copysign(abs(math.sin(TAU_ * i / n)) ** .80, math.sin(TAU_ * i / n)) * .051 * k)) for i in range(n)]
    shell_ = loft([ring(k, y) for k, y in ((.90, .004), (.97, -.001), (1, .004), (.99, .020), (.90, .042), (.70, .062), (.40, .074), (.02, .078))], TRIM, (0, -1, 0))
    solid(shell_)
    finish(shell_, 50)
    glass = make("mirror", ring(.91, .003), [list(range(20))], REFLECTOR)
    if glass.data.polygons[0].normal.y > 0:
        glass.data.flip_normals()
    parts = both([shell_, glass])
    right = []
    foot = SIDE_R.shoot(skin, (.372, .8800))
    right += [box(foot[0] + foot[1] * .006, (.018, .070, .026), TRIM, .006, 2, rot=(0, -math.atan2(foot[1].z, foot[1].x), 0)), tube([foot[0] + Vector((.004, 0, 0)), foot[0] + Vector((.030, -.012, .006)), (.850, .318, .930)], .0100, TRIM, 8)]
    return parts + both(right)


def fewer(line, off):
    """The outline with as few points as keep it within `off` metres."""
    def between_(a, b):
        t = (line[b] - line[a]).normalized()
        far, k = max(((abs(t.cross(line[i] - line[a])), i) for i in range(a + 1, b)), default=(0, a))
        return between_(a, k) + between_(k, b) if far > off else [line[a]]
    line = [Vector(p[:2]) for p in line]
    k = max(range(len(line)), key=lambda i: (line[i] - line[0]).length)
    line.append(line[0])
    return between_(0, k) + between_(k, len(line) - 1)


def traffic(level):
    far = level == "far"
    stations = [REAR, -2.10, -1.90, FOOT_B, -1.40, HEAD_B, -.42, .95, 1.30, 1.65, 1.86, FRONT] if far else [REAR, -2.02, FOOT_B, HEAD_B, -.10, 1.10, 1.70, FRONT]
    parts, hull = CAR.light(level, stations)
    full = COACH.hull()
    line = core(*band(Skin(full)), .004)
    bpy.data.objects.remove(full)
    few = fewer(line, .007 if far else .012)
    for f in (QUARTER, QUARTER.mirrored()):
        parts.append(decal(hull, f, few, SATIN, .004))
    parts.append(decal(hull, FROM_TOP, fewer(bonnet_area(), .007 if far else .010), SATIN, .004))
    parts.append(decal(hull, FROM_FRONT, mirror_x([(0, .3230), (.350, .3230), (.690, .3230), (.690, .2700), (.350, .2700), (0, .2700)]), SATIN, .004))
    if far:
        parts += both([decal(hull, SIDE_R, [FRAMES[i] for i in (0, 2, 4, 6, 9, 12, 15, 18, 21)], TRIM, .003)])
    parts.append(decal(hull, FROM_FRONT, mirror_x([(0, .692), (.700, .668), (.715, .640), (.690, .518), (0, .514)]), TIRE, .005))
    parts.append(decal(hull, FROM_BACK, mirror_x([(0, .862), (.590, .840), (.660, .800), (.680, .720), (.662, .606), (0, .606)]), TRIM, .005))
    n = 8 if far else 5
    right = [decal(hull, FROM_FRONT, badges.circle(.070, n, x, z), LAMP, .010) for x, z in ((.614, .592), (.439, .597))]
    right += [decal(hull, FROM_FRONT, box_of(.478, .638, .390, .434), AMBER, .008), decal(hull, FROM_BACK, badges.circle(.066, n, .4235, .7155), TAIL, .010)]
    right += [decal(hull, FROM_BACK, box_of(.533, .645, .715, .771), AMBER, .010), decal(hull, FROM_BACK, box_of(.533, .645, .659, .715), TAIL, .010)]
    parts += both(right)
    if far:
        parts += [decal(hull, FROM_FRONT, box_of(-.345, .345, z, z + .006), RIM, .008) for z in (.572, .628)]
        parts += both([box((.862, .305, .960), (.140, .055, .095), TRIM)])
    return [o for o in parts if o] + [bumper(True, level), bumper(False, level), box((0, 1.985, .356), (.47, .012, .100), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    parts += both(sides(skin) + thin_lines(skin)) + signs(skin) + filler(skin) + lid(skin)
    face(parts)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += mirrors(skin)
    inside = sum(p.area for o in parts if o for p in o.data.polygons if o.data.materials[p.material_index].name == mat(CABIN).name)
    print("CABIN", round(inside, 2))
    return done([o for o in parts if o], panes, wheel())


def bright(p):
    """The bumpers' ends leave no dark blots on the flanks."""
    if abs(p.x) > .60 and p.z > .52 and (p.y > 1.56 or p.y < -1.95):
        return .72
    return 0


if __name__ == "__main__":
    run(Spec("manta", AXLE, RADIUS, .185, (.6645, .660), .183, lambda p: True, lift=.016, far_only=traffic, disc=STEEL, far_glass=False, bright=bright), build)
