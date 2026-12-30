"""Ferrari 275 GTB of 1965, the first series with the short nose. Run as in carkit.py.

Measured in seven photos of one car at once, with their cameras solved together. What makes the shape: a pointed nose that sweeps back into the wings, over a wide
oval mouth; headlamps deep under clear covers that carry the wings on; four slots behind the front wheels and three in the sail panels; a small cabin with
a screen that wraps around to the doors; one slope from the roof past the rear window down to a turned-up lip; haunches that rise beside it; and a tail cut off
in a hollow oval with two round lamps.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import functools
import badges
from family import *
from classic_wheels import mesh, polar, spin
from grand_touring import cockpit
from audi80 import laid, gap

AXLE, TRACK, RADIUS, TIRE_W, LIP = 1.200, (.6885, .6965), .330, .205, .203
FRONT, REAR = 2.034, -2.186
PLATE_TEXT = "4127 QS 75"

# --- the skin -------------------------------------------------------------------------------------------------------------------
# All curves are in true coordinates (y as in a photo). The stations of the skin are bent at both ends and at the windscreen: `true` says where a point of a
# station really lies, and every line looks for its own place there.
SCREEN = Windscreen((.555, -.285, 1.150, .145, .046), (.690, -.030, .899, .385, .008), (.690, .030, .425), pillar=((.697, .884), (.575, 1.128)), seal=.022, round=(.075, .055), tight=.016,
                    level=(.80, .875), back=.24, ahead=.85, curl=.45, reach=1.05)
BOW_NOSE = Curve((0, 0), (.20, .016), (.35, .052), (.42, .076), (.50, .102), (.55, .124), (.59, .146), (.63, .166), (.67, .181), (.72, .194), (.80, .208), (.90, .220))
BOW_TAIL = Curve((0, 0), (.30, .012), (.46, .034), (.55, .050), (.61, .064), (.68, .080), (.72, .090), (.85, .110))


# Beyond the corner of the nose the bend runs out: stations that follow the outline of the car would never cross it.
def ahead(s):
    return min(max((s - 1.00) / (FRONT - 1.00), 0), 1) ** 1.5


def behind_us(s):
    return min(max((-1.40 - s) / (-1.40 - REAR), 0), 1) ** 1.5


# The nose is a sharp edge above the mouth, which leans back from there in the middle of the car.
LEAN = Curve((.20, .098), (.296, .093), (.343, .087), (.40, .065), (.454, .036), (.474, .016), (.486, 0), (.60, 0))


def true(x, s, z):
    x = abs(x)
    y = s - SCREEN.swept(x, s) * smooth(*SCREEN.level, z)
    if s > 1.00:
        y -= ahead(s) * BOW_NOSE(x) + smooth(FRONT - .30, FRONT, s) * LEAN(z) * max(1 - (x / .56) ** 2, 0)
    if s < -1.40:
        y += behind_us(s) * BOW_TAIL(x)
    return y


# The flank: a quarter of an ellipse from the waist (half width and height) up to the crest of the wings or the belt, whose middle is at CX.
WIDTH = Curve((-2.12, .704), (-2.00, .727), (-1.90, .746), (-1.75, .772), (-1.60, .792), (-1.46, .805), (-1.30, .820), (-1.15, .829), (-.95, .840), (-.80, .848), (-.40, .855), (.20, .866), (.55, .870),
              (.90, .867), (1.05, .861), (1.155, .852), (1.30, .831), (1.41, .808), (1.527, .781), (1.63, .755), (1.712, .737), (1.755, .725), (1.80, .702), (1.84, .666), (1.87, .632), (1.90, .59))
WAIST = Curve((-2.10, .566), (-1.80, .580), (-1.50, .605), (-1.15, .620), (-.85, .592), (-.30, .575), (.60, .560), (1.20, .560), (1.55, .555), (1.65, .550), (1.71, .530), (1.755, .500), (1.80, .468), (1.84, .440), (1.90, .415))
CREST = Curve((-2.13, .757), (-2.07, .747), (-1.992, .757), (-1.923, .779), (-1.806, .814), (-1.725, .837), (-1.632, .859), (-1.516, .879), (-1.401, .893), (-1.285, .900), (-1.169, .898), (-1.054, .889), (-.94, .881),
              (-.85, .888), (-.30, .896), (0, .893), (.20, .890), (.45, .887), (.667, .885), (.896, .883), (1.01, .880), (1.123, .873), (1.237, .861), (1.351, .844), (1.465, .819), (1.55, .797), (1.64, .776),
              (1.70, .728), (1.775, .650), (1.83, .582), (1.87, .527), (1.893, .497), (1.92, .465))
CENTRE_X = Curve((-2.10, .585), (-1.75, .622), (-1.50, .636), (-1.15, .636), (-1.00, .615), (-.85, .590), (-.40, .607), (0, .655), (.20, .670), (.45, .650), (.667, .640), (.90, .626), (1.237, .608), (1.465, .592), (1.60, .568), (1.75, .560), (1.90, .555))
EDGE_X = Curve((-2.10, .600), (-1.75, .636), (-1.50, .650), (-1.15, .653), (-1.05, .658), (-.95, .666), (-.85, .6735), (-.30, .677), (0, .692), (.20, .686), (.45, .664), (.667, .653), (.90, .638), (1.237, .620), (1.465, .604), (1.60, .580), (1.75, .572), (1.90, .567))
BOTTOM = Curve((REAR, .437), (-2.12, .425), (-2.04, .372), (-1.97, .327), (-1.738, .283), (-1.60, .264), (-1.54, .225), (1.58, .214), (1.62, .216), (1.685, .234), (1.79, .272), (1.88, .283), (FRONT, .286))
# The middle of the car: roof, rear window, boot lid with its lip; then the bonnet with its flat bulge, which ends in a step before the screen, down to the edge of the nose.
SPINE = Curve((REAR, .748), (-2.165, .759), (-2.132, .764), (-2.049, .769), (-2.001, .793), (-1.941, .823), (-1.882, .851), (-1.822, .877), (-1.763, .904), (-1.715, .924), (-1.667, .943), (-1.584, .971), (-1.465, 1.013),
              (-1.346, 1.060), (-1.227, 1.114), (-1.143, 1.145), (-1.084, 1.158), (-1.013, 1.171), (-.929, 1.186), (-.846, 1.199), (-.763, 1.210), (-.680, 1.218), (-.597, 1.224), (-.514, 1.227), (-.431, 1.228),
              (-.348, 1.226), (-.277, 1.221), (-.218, 1.212), (-.140, 1.196))
HOOD = Curve((.30, .884), (.40, .878), (.449, .874), (.470, .879), (.492, .895), (.516, .904), (.59, .902), (.707, .898), (.823, .892), (.940, .886), (1.057, .876), (1.156, .862), (1.30, .833), (1.42, .801), (1.55, .759),
             (1.661, .719), (1.75, .684), (1.80, .661), (1.87, .631), (1.918, .609), (1.953, .586), (1.988, .557), (2.011, .533), (2.025, .514), (FRONT, .500))
# The joint of the bonnet runs in the valley between the bulge and the wing: its height and its half width.
VALLEY_Z = Curve((.30, .884), (.45, .871), (.531, .868), (.621, .862), (.71, .857), (.80, .851), (.889, .844), (.978, .836), (1.067, .826), (1.156, .814), (1.245, .801), (1.332, .783), (1.419, .764), (1.506, .743), (1.58, .727), (1.66, .7185))
VALLEY_X = Curve((.30, .49), (.45, .487), (.53, .484), (.71, .472), (.889, .452), (1.067, .433), (1.245, .414), (1.419, .389), (1.506, .371), (1.60, .35), (1.70, .34))
# The side of the cabin: its foot, and the ridge where it meets the roof, the rear window and the boot lid.
FOOT_X = Curve((-2.10, .484), (-2.00, .487), (-1.85, .506), (-1.76, .517), (-1.70, .530), (-1.60, .550), (-1.50, .568), (-1.40, .586), (-1.25, .610), (-1.10, .632), (-1.02, .645), (-.95, .657), (-.85, .6715), (-.30, .676), (0, .690), (.45, .660))
RIDGE_X = Curve((REAR, .462), (-2.05, .462), (-1.90, .452), (-1.76, .448), (-1.65, .456), (-1.50, .474), (-1.30, .492), (-1.07, .518), (-.85, .539), (-.30, .543))


def soft(curve, reach):
    """A measured curve without the small bends of its tracing: the mean over `reach` to both sides. Its ends stay where they are."""
    first, last = curve.x[0], curve.x[-1]

    @functools.lru_cache(None)
    def at_(y):
        r = min(reach, abs(y - first), abs(last - y))
        return sum(curve(y + r * k) * w for k, w in ((-1, .05), (-.75, .09), (-.5, .13), (-.25, .15), (0, .16), (.25, .15), (.5, .13), (.75, .09), (1, .05)))
    return at_


WIDTH, WAIST, CENTRE_X, EDGE_X, FOOT_X, RIDGE_X = [soft(c, .15) for c in (WIDTH, WAIST, CENTRE_X, EDGE_X, FOOT_X, RIDGE_X)]
CREST, VALLEY_Z, VALLEY_X = soft(CREST, .07), soft(VALLEY_Z, .10), soft(VALLEY_X, .10)


def swell(a, b, k):
    """The higher of two heights, with a soft fillet between."""
    return (a + b + math.sqrt((a - b) ** 2 + k * k)) / 2


def lid_share(y):
    return smooth(-1.55, -1.78, y) * (1 - smooth(-1.98, -2.12, y))


def roof(x, y):
    """Roof, rear window and boot lid. The rear window is as good as level from side to side."""
    a = min(abs(x), RIDGE_X(y) + .02) if y < -1.60 else abs(x)
    crown = (1 - smooth(-.80, -1.20, y)) * (.10 * a * a + .22 * a ** 4)
    lid = lid_share(y) * (.15 * a * a + .20 * a ** 4)
    z = SPINE(y) - crown - lid
    if y < -1.60:       # the lid ends at the ridge beside it, never below the edge of the wing
        r = RIDGE_X(y)
        z += max(CREST(y) + .006 - (SPINE(y) - .15 * r * r * lid_share(y) - .20 * r ** 4 * lid_share(y)), 0) * min(a / r, 1.15) ** 2
    return z


def bonnet(x, y):
    a = min(abs(x), EDGE_X(y))
    nose = smooth(1.45, 1.80, y)
    low, half = VALLEY_Z(y), VALLEY_X(y)
    inner = HOOD(min(y + BOW_NOSE(a) * nose, FRONT)) - max(HOOD(y) - low, 0) * (1 - smooth(1.60, 1.70, y)) * min(a / half, 1.4) ** 2.6
    d = (EDGE_X(y) - a) / max(EDGE_X(y) - half, .05)
    outer = CREST(y) - max(CREST(y) - low, .02) * d * d
    return swell(inner, outer, (.010 + .010 * smooth(1.40, 1.65, y)) * min(d * 4, 1))


def top(x, y):
    """Seen from above. Between roof and bonnet the windscreen says where the skin lies."""
    return roof(x, y) if y < (SCREEN.y(0, x) + SCREEN.y(1, x)) / 2 else bonnet(x, y)


def place(row):
    """A line of the flank as two functions of the station. row(y) gives (x, z) at the true place."""
    @functools.lru_cache(None)
    def at_(s):
        x, z = row(s)
        for _ in range(16):
            y = true(x, s, z)
            a, b = row(y)
            x, z = (x + a) / 2, (z + b) / 2
        return x, z
    return lambda s: at_(s)[1], lambda s: at_(s)[0]


def low(t):
    """Below the waist (1) down to the sill (0), drawn in more and more; at the tail the panel is rounded below as well."""
    def row(y):
        b, w, h = BOTTOM(y), WIDTH(y), WAIST(y)
        k = smooth(-1.62, -2.05, y)
        z0, x0 = b + (h - b) * t, w - .046 * (1 - t) ** 2
        a = math.radians(90 * (1 - t) ** .75)
        z1, x1 = h - (h - b) * math.sin(a), w - .110 + .110 * math.cos(a)
        return x0 + (x1 - x0) * k, z0 + (z1 - z0) * k
    return row


def shoulder(t):
    """From the waist (0) up to the edge of the flank (1)."""
    def row(y):
        w, h, c, m, e = WIDTH(y), WAIST(y), CREST(y) if y < .30 else bonnet(EDGE_X(y), y), CENTRE_X(y), EDGE_X(y)
        a = math.acos(min(max((e - m) / (w - m), 0), 1)) * t
        return m + (w - m) * math.cos(a), h + (c - h) * math.sin(a) / (math.sqrt(1 - ((e - m) / (w - m)) ** 2) if y > .30 else 1)
    return row


def sail(t):
    """The side of the cabin from its foot (0) up to the ridge (1), and on beyond it."""
    edge = shoulder(1)

    def row(y):
        foot = edge(y)[1] + .001 + .002 * smooth(-1.80, -1.60, y)
        ridge = max(roof(RIDGE_X(y), y) if y < -.05 else 1.17, foot + .004)
        x = FOOT_X(y) + (RIDGE_X(y) - FOOT_X(y)) * t
        bulge = .006 * smooth(-1.00, -.80, y) - .010 * smooth(-1.05, -1.30, y) * smooth(-1.95, -1.70, y)
        x += bulge * 4 * t * (1 - min(t, 1))
        # Beside the bonnet there is no cabin: these rows only carry the crest of the wing on.
        x += (EDGE_X(y) - .003 - .012 * t - x) * smooth(.25, .45, y)
        return x, foot + (ridge - foot) * t
    return row


# Every row lies on the drawn surface itself. A curve through fewer of them bends between two rows, and dark paint shows it as ripples. The light versions do without the second ones.
LOW, SHOULDER = (0, .15, .29, .42, .56, .70, .85), (0, .10, .20, .30, .40, .49, .58, .66, .74, .81, .88, .94, 1)
SAIL = (0, .11, .22, .34, .45, .56, .68, .78, .88, 1.0, 1.25)
LINES = [Line(*place(low(t)), 1, fine=t in (.29, .56, .85)) for t in LOW] + [Line(*place(shoulder(t)), 1, fine=t in (.10, .30, .49, .66, .81, .94)) for t in SHOULDER]
EDGE_ROW, FOOT_ROW, RIDGE_ROW = len(LINES) - 1, len(LINES), len(LINES) + len(SAIL) - 2


def above(line, crest, t):
    """A row of the sail panel. On a bent station it lies further back than the crest of the wing, which falls there: it must stay above it all the same."""
    return Line(lambda s: max(line.z(s), crest(s) + .0010 + .0045 * t), line.x, 1, fine=t in (.11, .34, .56, .78))


LINES += [above(Line(*place(sail(t))), LINES[EDGE_ROW].z, t) for t in SAIL]


def corner(s):
    """How round the skin turns from the side of the cabin into the roof and the rear window; the crests of the front wings are drawn by the lines."""
    if s > .20:
        return .010, .003
    k = smooth(-1.62, -1.85, s)
    return .036 + .030 * k, min(.030, (LINES[RIDGE_ROW].z(s) - LINES[FOOT_ROW].z(s)) * .7)


def station_top(x, s):
    """`top` as a function of the station."""
    x = abs(x)
    y = s
    if s > 1.00:
        y -= ahead(s) * BOW_NOSE(x)
    if s < -1.40:
        y += behind_us(s) * BOW_TAIL(x)
    return top(x, y)


def ends(x, y, z):
    """The bend of nose and tail; the windscreen has already done its part."""
    a = abs(x)
    if y > 1.00:
        y -= ahead(y) * BOW_NOSE(a) + smooth(FRONT - .30, FRONT, y) * LEAN(z) * max(1 - (a / .56) ** 2, 0)
    if y < -1.40:
        y += behind_us(y) * BOW_TAIL(a)
    return x, y, z


STATIONS = [*np.linspace(REAR, -2.05, 12), *np.linspace(-2.02, -1.05, 34), *np.linspace(-1.01, -.12, 18), *np.linspace(.47, .56, 6), *np.linspace(.60, 1.50, 20), *np.linspace(1.54, 1.95, 22), *np.linspace(1.965, FRONT, 7)]


class Body(Coach):
    """The top runs so evenly over the crest of a wing, and over the ridge beside the boot lid, that no search finds the edge between flank and top there: the lines say where it is."""
    def edge(self, y, x):
        return at(LINES[EDGE_ROW].z, y) if y > SCREEN.sill + .03 else at(LINES[RIDGE_ROW].z, y) if y < -1.62 else super().edge(y, x)


COACH = Body(STATIONS, LINES, station_top, corner, [0, .04, .08, .12, .17, .22, .27, .32, .37, .42, .47, .53, .60, .68, .76, .84, .92, 1], ends, .012, .012, screen=SCREEN)
COACH.valley = "level"
COACH.cols.update({None: [.12, .24, .36, .48, .58, .67, .75, .82, .88, .93, .97, 1]})

ARCH_F = smooth_line([(1.622, .150), (1.617, .245), (1.594, .318), (1.571, .381), (1.545, .446), (1.512, .511), (1.468, .573), (1.415, .627), (1.350, .669), (1.279, .694), (1.202, .705), (1.125, .701), (1.051, .682), (.984, .645),
                      (.928, .592), (.883, .530), (.845, .461), (.813, .391), (.788, .315), (.752, .245), (.735, .150)], 2)
ARCH_B = smooth_line([(-.772, .150), (-.784, .245), (-.822, .342), (-.847, .407), (-.874, .473), (-.910, .535), (-.957, .589), (-1.013, .634), (-1.076, .667), (-1.146, .686), (-1.217, .690), (-1.287, .677), (-1.353, .649), (-1.411, .607),
                      (-1.459, .554), (-1.497, .493), (-1.528, .428), (-1.553, .363), (-1.566, .290), (-1.570, .150)], 2)



# --- openings ------------------------------------------------------------------------------------------------------------------
# The ring around a headlamp's cover, in space; the board to draw it on faces it squarely.
RING3 = [(.594, 1.642, .777), (.534, 1.650, .770), (.481, 1.650, .739), (.443, 1.677, .701), (.425, 1.725, .662), (.420, 1.775, .626), (.424, 1.827, .594), (.435, 1.880, .562), (.462, 1.925, .530), (.503, 1.935, .508), (.549, 1.912, .497),
         (.594, 1.876, .494), (.643, 1.842, .501), (.687, 1.801, .517), (.717, 1.757, .546), (.731, 1.713, .587), (.730, 1.680, .640), (.715, 1.652, .691), (.680, 1.628, .734), (.632, 1.632, .769)]


def square_to(points):
    """A drawing board square to a ring of points in space, on the right side of the car."""
    a = np.array(points)
    n = np.linalg.svd(a - a.mean(0))[2][2]
    n = Vector(n if n[1] > 0 else -n)
    u = Vector((n.y, -n.x, 0)).normalized()
    return Frame(a.mean(0), u, -n, n.cross(u) if n.cross(u).z > 0 else u.cross(n))


COVER = square_to(RING3)
RING = smooth_line([((Vector(p) - COVER.o).dot(COVER.u), (Vector(p) - COVER.o).dot(COVER.v)) for p in RING3 + RING3[:1]], 3)[:-1]
LAMP_AT, LAMP_R = Vector((.590, 1.640, .654)), .089

# The door's window: the outer edge of its bright frame, and the bar between the two panes.
FRAME = [(-.186, .902, .012), (-.214, .966), (-.258, 1.050), (-.290, 1.106), (-.318, 1.137), (-.352, 1.151), (-.41, 1.1555), (-.525, 1.1515), (-.640, 1.1445), (-.755, 1.1345), (-.870, 1.1205), (-.924, 1.111, .012), (-.898, 1.022), (-.872, .943),
         (-.848, .876, .006), (-.661, .8815), (-.499, .8860), (-.349, .8890), (-.245, .8945)]
POST = [(-.3548, .8900), (-.4250, 1.1410)]
DOOR_F = [(-.100, .887), (-.022, .884), (.069, .879), (.113, .874), (.154, .864), (.186, .844), (.206, .813), (.216, .776), (.220, .734), (.220, .660), (.214, .575), (.208, .480), (.200, .400), (.191, .341)]
DOOR_B = [(-.845, .867), (-.854, .849), (-.864, .830), (-.872, .806), (-.873, .781), (-.868, .748), (-.860, .712), (-.848, .676), (-.833, .639), (-.800, .568), (-.758, .501), (-.714, .436), (-.688, .406), (-.657, .381), (-.623, .362), (-.585, .349), (-.540, .3425),
          (-.45, .341), (.191, .341)]
SLOTS = [[(.699 - .0890 * k, .637), (.604 - .0888 * k, .4355), (.541 - .0885 * k, .4345), (.637 - .0887 * k, .640)] for k in range(4)]
SAIL_SLOTS = [[(-1.071, 1.070), (-1.011, .915), (-1.073, .913), (-1.127, 1.059)], [(-1.151, 1.051), (-1.097, .915), (-1.158, .913), (-1.208, 1.039)], [(-1.227, 1.030), (-1.185, .915), (-1.249, .913), (-1.286, 1.019)]]
MOUTH = mirror_x([(0, .4865, .5), (.36, .4865, .10), (.462, .455, .055), (.462, .385, .055), (.40, .322, .10), (.20, .308, .5), (0, .307, .5)])
BACKLIGHT = mirror_x([(0, -1.110, .6), (.300, -1.122, .3), (.452, -1.170, .085), (.466, -1.400, .4), (.436, -1.672, .055), (0, -1.680, .6)])
# The rounded edge of the tail, and that of the flat panel sunk into it.
TAIL_EDGE = [(0, .7600), (.30, .7580), (.457, .7540), (.534, .7470), (.602, .7330), (.650, .7080), (.678, .6780), (.692, .6400), (.700, .5890), (.699, .5520), (.688, .5130), (.668, .4820), (.633, .4590), (.592, .4490), (.501, .4460), (0, .4450)]
PANEL_EDGE = [(0, .6885), (.30, .6880), (.458, .6850), (.544, .6770), (.595, .6660), (.630, .6470), (.656, .6170), (.671, .5800), (.6735, .5480), (.660, .5120), (.632, .4820), (.590, .4630), (.536, .4570), (.300, .4545), (.150, .4540), (0, .4540)]


def louvre(skin, line, depth):
    """Cuts one slot: dark ahead, with a painted floor that rises to its rear edge. line: upper front, lower front, lower rear, upper rear corner in side view."""
    a, b, c, d = [SIDE_R.shoot(skin, p)[0] for p in line]
    n = (b - a).cross(d - a).normalized()
    n = n if n.x > 0 else -n
    deep = [p.lerp(q, .42) - n * depth for p, q in ((a, d), (b, c))]
    edge = [p + n * .0012 for p in (a, b, c, d)]
    out = [p + n * .05 for p in edge]
    v = out + edge + deep
    f, m = [[0, 1, 2, 3], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 9, 8], [8, 9, 6, 7], [5, 6, 9], [4, 8, 7]], [PAINT] * 5 + [TIRE, PAINT, PAINT, TIRE]
    o = make("cut", v, f, PAINT)
    o.data.materials.append(mat(TIRE))
    for face, k in zip(o.data.polygons, m):
        face.material_index = int(k == TIRE)
    return solid(o)


def scoop(skin):
    """The painted hollow behind a lamp's cover: it narrows from the ring to a circle around the lamp."""
    ring_ = [COVER.shoot(skin, p)[0] for p in RING]
    n = len(ring_)
    a = [math.atan2(p.z - LAMP_AT.z, p.x - LAMP_AT.x) for p in ring_]
    back = [Vector((LAMP_AT.x + .101 * math.cos(b), LAMP_AT.y - .012, LAMP_AT.z + .101 * math.sin(b))) for b in a]
    front = [p - COVER.d * (.10 - (p - COVER.o).dot(-COVER.d)) for p in ring_]
    edge = [p - COVER.d * .0015 for p in ring_]
    rows = [front, edge, *[[p.lerp(q, t) for p, q in zip(ring_, back)] for t in (.25, .5, .75, 1)]]
    v = [p for r in rows for p in r] + [LAMP_AT - Vector((0, .040, 0))]
    f = [list(range(n))] + [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(rows) - 1) for i in range(n)]
    f += [[(len(rows) - 1) * n + i, (len(rows) - 1) * n + (i + 1) % n, len(v) - 1] for i in range(n)]
    return solid(make("cut", v, f, PAINT))


def hollow_tail(skin):
    """The tail is sunk between its rounded edge and a flat panel."""
    m = 56
    lines_ = []
    for half in (TAIL_EDGE, PANEL_EDGE):
        pts = smooth_line(half, 4)
        whole = [Vector(p) for p in pts] + [Vector((-p[0], p[1])) for p in pts[-2:0:-1]]
        lines_.append(whole)
    n = len(lines_[0])
    top_ = [FROM_BACK.shoot(skin, p)[0] for p in lines_[0]]
    y_in = lambda p: FROM_BACK.shoot(skin, p)[0].y + .024
    floor_ = [Vector((p.x, y_in(p), p.y)) for p in lines_[1]]
    rows = [[p - Vector((0, .10 + p.y - REAR, 0)) for p in top_], [p - Vector((0, .0015, 0)) for p in top_]]
    rows += [[a.lerp(b, t) + Vector((0, .006 * math.sin(math.pi * t), 0)) for a, b in zip(top_, floor_)] for t in (.33, .67, 1)]
    v = [p for r in rows for p in r]
    f = [list(range(n))] + [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(rows) - 1) for i in range(n)]
    # The floor: bars from side to side, as the panel is bowed like the tail.
    last = (len(rows) - 1) * n
    f += [[last + i, last + (i + 1) % n, last + (n - i - 1) % n, last + (n - i) % n] if i else [last, last + 1, last + n - 1] for i in range(n // 2)]
    f = [list(dict.fromkeys(q)) for q in f]
    return solid(make("cut", v, [q for q in f if len(q) > 2], PAINT))


CAR = Family(COACH, (ARCH_F, ARCH_B), [FRAME], SCREEN.outline(), BACKLIGHT, room=(-1.60, .33, .240, (-.93, .610)), inner=.52, sill=None, seal=(.014, .022), round_glass=.02, round_screen=.05, foot=.225, bowed=True)


def inside(outline, by):
    """An outline of straight sides drawn in by some millimetres (out, if negative). The radii given for its corners shrink with it."""
    pts = [Vector(p[:2]) for p in outline]
    n, turn = len(pts), 0
    for i in range(n):
        turn += pts[i - 1].x * pts[i].y - pts[i].x * pts[i - 1].y
    out = []
    for i in range(n):
        a, b = (pts[i] - pts[i - 1]).normalized(), (pts[(i + 1) % n] - pts[i]).normalized()
        na, nb = [Vector((-t.y, t.x)) * (1 if turn > 0 else -1) for t in (a, b)]
        q = pts[i] + (na + nb) * (by / (1 + na.dot(nb)))
        out.append((q.x, q.y, max(outline[i][2] - by, .003)) if len(outline[i]) > 2 else (q.x, q.y))
    return out


def framed(by):
    """The outline of the side window, drawn in by `by` from the outer edge of its bright frame."""
    return rounded(inside(FRAME, by), .02)


def shell(parts, panes):
    hull = COACH.hull()
    skin, screen = Skin(hull), behind(hull, lambda x: SCREEN.y(1, min(abs(x), .69)) + .04)
    front, rear_ = rounded(SCREEN.outline(), .05), rounded(BACKLIGHT, .05)
    cuts = [pocket(screen, FROM_FRONT, front, .20, TRIM, .08), pocket(skin, FROM_TOP, rear_, .10, TRIM, .08)]
    cuts += [CAR.space()] + tub(ARCH_F, .52) + tub(ARCH_B, .52) + hole(framed(.012))
    cuts += both([scoop(skin), *[louvre(skin, s, .034) for s in SLOTS], *[louvre(skin, s, .026) for s in SAIL_SLOTS]])
    cuts += [pocket(skin, FROM_FRONT, rounded(MOUTH, .04), .085, TIRE, .05), hollow_tail(skin)]
    carve(hull, cuts, None, -.93, "round")
    parts.append(hull)
    g, seal = glaze(screen, FROM_FRONT, front, .024, None, .08, rubber=TIRE)
    panes.append(g)
    parts += seal
    g, seal = glaze(skin, FROM_TOP, rear_, .026, None, .08, rubber=TIRE)
    panes.append(g)
    parts += seal
    right = [patch("pane", skin, SIDE_R, framed(.008), GLASS, -.008, .08), badges.marked(7)(patch)("cover", skin, COVER, RING, GLASS, -.0035, .05)]
    panes += both(right)
    right = [lip(skin, [p for p in a if p[1] > .226], rise=.0065, width=.026) for a in (ARCH_F, ARCH_B)]
    parts += both(right)
    return skin, screen


# --- trim ----------------------------------------------------------------------------------------------------------------------------
def bright(skin, frame, outline, width, rise, closed=True, step=.03):
    """A half round bright moulding along a line on the skin."""
    return laid(skin, frame, outline, width, RIM, rise, closed, step, .0030)


def sides(skin):
    out = [laid(skin, SIDE_R, smooth_line(p, 3), .0050, TIRE) for p in (DOOR_F, DOOR_B)]
    side_ = rounded(FRAME, .02)
    out += [laid(skin, SIDE_R, framed(.0205), .010, TIRE, .0010, True, .035), bright(skin, SIDE_R, framed(.0095), .0175, .0035, step=.035)]
    # The dark gap around the door's frame, and the bright strip of the body behind it.
    edge = [p for p in side_ if p[1] > .905]
    k = max(range(len(edge)), key=lambda i: (Vector(edge[i]) - Vector(edge[i - 1])).length)
    edge = [Vector(p[:2]) for p in edge[k:] + edge[:k]]
    behind_ = [p for p in edge if p.x < -.845]
    out += [ribbon(skin, SIDE_R, [p + Vector((-.0045, .0010)) for p in behind_], .0080, TIRE, .0014), bright(skin, SIDE_R, [p + Vector((-.0125, .0030)) for p in behind_ if p.y < 1.112], .0090, .0030, False)]
    out.append(strip(skin, SIDE_R, POST, .0200, .0060, RIM, .05))
    out.append(ribbon(skin, SIDE_R, [(a - .0150, b) for a, b in POST], .010, TIRE, .0010, step=.05))
    # The drip rail: a painted moulding over a dark line, which runs out behind the door.
    rail = [(-.300, 1.094), (-.318, 1.127), (-.340, 1.150), (-.375, 1.1635), (-.44, 1.1680), (-.53, 1.1660), (-.64, 1.1590), (-.75, 1.1490), (-.86, 1.1355), (-.94, 1.1215), (-1.000, 1.1060)]
    out += [strip(skin, SIDE_R, [(y, z + .0060) for y, z in smooth_line(rail, 3)], .0090, .0055, PAINT, .05), ribbon(skin, SIDE_R, [(y, z - .0010) for y, z in smooth_line(rail, 3)], .0060, TIRE, .0012)]
    # The bright sill.
    out.append(strip(skin, SIDE_R, [(y, .3225 + .0060 * (.76 - y)) for y in np.linspace(.770, -.808, 14)], .0170, .0075, RIM, .15))
    # The lever of the door handle and the round button at its rear end.
    p = on(skin, SIDE_R)
    rows = []
    for y, z, h, o in ((-.648, .7905, .0030, .004), (-.655, .7920, .0052, .009), (-.690, .8000, .0062, .015), (-.735, .8070, .0066, .019), (-.775, .8075, .0070, .020), (-.800, .8020, .0085, .018), (-.812, .7960, .0100, .014), (-.8145, .7950, .0100, .002)):
        rows.append([p(y, z + h * u, 0) + Vector((o * k, 0, 0)) for u, k in ((-1, 0), (-1, .55), (-.55, 1), (.55, 1), (1, .55), (1, 0))])
    lever = sheet(rows, CHROME, SIDE_R.d)
    finish(lever, 50)
    at_, nor, _ = SIDE_R.shoot(skin, (-.8255, .7930))
    out += [lever, turned([(-.003, .0165), (.006, .0160), (.0095, .0125), (.0100, .0095), (.0185, .0092), (.0205, .0070), (.0205, 0)], 16, CHROME, at_, nor)]
    # Repeater: a drop of orange glass in a thin bright edge.
    drop = [(1.6400, .6285), (1.6330, .6400), (1.6150, .6445), (1.5900, .6430), (1.5600, .6390), (1.5280, .6345), (1.5600, .6275), (1.5900, .6200), (1.6150, .6145), (1.6330, .6175)]
    out += [patch("repeater", skin, SIDE_R, smooth_line(drop + drop[:1], 2)[:-1], CHROME, .0025, .03), patch("repeater", skin, SIDE_R, [Vector(p[:2]) + Vector((-.0008, .0004)) for p in inside(smooth_line(drop + drop[:1], 2)[:-1], .0032)], AMBER, .0065, .03)]
    # The plate of the coachbuilder below the slots.
    out += [patch("plate", skin, SIDE_R, box_of(.3765, .5120, .3665, .3820), RIM, .0025, .05), patch("plate", skin, SIDE_R, box_of(.3795, .5090, .3690, .3795), PAINT, .0030, .05)]
    return both(out)


def lids(skin, screen):
    hood = [(.4870, .478), (.4860, .531), (.4790, .621), (.4720, .710), (.4630, .800), (.4520, .889), (.4430, .978), (.4330, 1.067), (.4240, 1.156), (.4140, 1.245), (.4020, 1.332), (.3890, 1.419), (.3705, 1.506), (.3480, 1.557), (.3150, 1.592), (.2700, 1.615), (.2000, 1.632), (.1000, 1.6420), (0, 1.6450)]
    out = [gap(skin, smooth_line(hood, 3), .0050)]
    boot = [(0, -1.734), (.090, -1.737), (.180, -1.745), (.270, -1.757), (.340, -1.766), (.404, -1.7710), (.446, -1.7680), (.480, -1.7600), (.504, -1.7650), (.5120, -1.7850), (.5085, -1.848), (.5000, -1.920), (.4900, -1.985), (.4800, -2.045), (.4720, -2.100), (.4670, -2.138)]
    out.append(gap(skin, smooth_line(boot, 3), .0050))
    out = both(out)
    out.append(gap(skin, [(x, .478 - .030 * (x / .487) ** 2) for x in np.linspace(-.487, .487, 25)], .0050))
    # The bright frames of both screens.
    out += [bright(screen, FROM_FRONT, [p + (Vector((0, 1.03)) - p).normalized() * -.0005 for p in [Vector(q[:2]) for q in rounded(SCREEN.outline(), .05)]], .0200, .0045), bright(skin, FROM_TOP, rounded(BACKLIGHT, .05), .0170, .0045)]
    # Two bright wipers, both lying to the right.
    q = on(screen, FROM_FRONT)
    for foot, line in (((.371, .372), ((.634, .9545), (.555, .9690), (.450, .9450))), ((-.341, .300), ((.155, .930), (-.013, .945), (-.197, .926)))):
        at_, nor, _ = FROM_TOP.shoot(skin, foot)
        out.append(turned([(-.004, .0125), (.020, .0115), (.026, .0090), (.028, 0)], 12, CHROME, at_, (0, -.1, 1)))
        blade = smooth_line(line, 4)
        start, end = at_ + Vector((0, -.002, .022)), q(line[1][0], line[1][1] + .003, .020)
        rows = []
        for t, wide, thick in ((0, .0100, .008), (.15, .0095, .008), (.40, .0065, .006), (.60, .0042, .0045), (1, .0030, .0035)):
            m, back = start.lerp(end, t) + Vector((0, .010 * math.sin(math.pi * t), .012 * math.sin(math.pi * t))), Vector((0, -.62, .78))
            rows.append([m + back * a * wide + Vector((0, .78, .62)) * b * thick for a, b in ((-1, -.6), (-1, .6), (-.6, 1), (.6, 1), (1, .6), (1, -.6))])
        out.append(sheet(rows, RIM, (0, -.78, -.62)))
        out += [tube([q(x, z, .006) for x, z in blade], .0035, TIRE, 5), tube([q(x, z + .003, .013) for x, z in blade[1:-1]], .0034, RIM, 5)]
    # Two washers in the step behind the bulge.
    for x in (-.115, .115):
        at_, nor, _ = FROM_TOP.shoot(skin, (x, .440))
        out.append(turned([(-.002, .0080), (.006, .0070), (.010, .0040), (.010, 0)], 8, CHROME, at_, nor))
    return out


def lamps(parts, skin):
    right = [bright(skin, COVER, RING, .0165, .0040, step=.025)]
    right += round_lamp(LAMP_AT + Vector((0, .010, 0)), LAMP_R, LAMP, CHROME, .020, 13, .008)
    # A sidelight of clear glass below each lamp.
    at_ = FROM_FRONT.shoot(skin, (.579, .434))[0]
    look = Vector((.32, 1, -.05)).normalized()
    base = at_ + look * .002
    right += [turned([(-.006, .0400), (.0015, .0395), (.0025, .0350)], 24, TIRE, base, look), turned([(-.004, .0345), (.0060, .0340), (.0080, .0310), (.0060, .0290)], 24, CHROME, base, look),
              turned([(.0050, .0295), (.0110, .0270), (.0170, .0200), (.0200, .0100), (.0205, 0)], 20, PRESSED, base, look), turned([(.0040, .0290), (.0040, 0)], 16, REFLECTOR, base, look)]
    parts += both(right)


def mouth(parts, skin):
    """The oval mouth: a bright edge, five bars across, ten thin upright ones behind them, and the horse."""
    outline = rounded(MOUTH, .04)
    parts.append(bright(skin, FROM_FRONT, outline, .0110, .0035, step=.03))
    face = lambda x, z: FROM_FRONT.shoot(skin, (x, z))[0].y if FROM_FRONT.shoot(skin, (x, z)) else 1.90
    # The bars stand in one smooth sheet behind the opening.
    depth = lambda x: 1.930 - .28 * x * x
    for z in (.3370, .3670, .3970, .4270, .4570):
        x0 = between(outline, z)[1] - .003
        parts.append(sheet([[Vector((x, depth(x) + d, z + h)) for h, d in ((-.0022, -.020), (-.0022, -.0012), (0, 0), (.0022, -.0012), (.0022, -.020))] for x in np.linspace(-x0, x0, 15)], RIM, (0, -1, 0)))
    for x in np.linspace(-.405, .405, 10):
        zs = [z for z in np.linspace(.300, .495, 40) if between(outline, z) and between(outline, z)[1] > abs(x)]
        parts.append(sheet([[Vector((x + dx, depth(x) - .004 + d, z)) for dx, d in ((-.0014, -.055), (-.0014, 0), (.0014, 0), (.0014, -.055))] for z in (zs[0] - .004, zs[-1] + .004)], STEEL, (0, -1, 0)))
    parts += badges.horse(badges.Place((0, depth(0) + .003, .397), (0, 1, 0)), .100, RIM, 0, .006)


def tail(parts, skin, body):
    """What stands on the sunken panel. body: the finished skin with its hollow."""
    p = on(body, FROM_BACK)
    right = []
    # A round lamp in a black rubber and a bright ring: orange above, red below, and a red reflector in the middle.
    at_, look = p(.555, .566, 0), Vector((.05, -1, .02)).normalized()
    right += [turned([(-.004, .0740), (.0060, .0725), (.0080, .0670)], 32, TIRE, at_, look), turned([(.0040, .0680), (.0120, .0670), (.0140, .0640), (.0110, .0615)], 32, CHROME, at_, look)]
    for m, a0, a1 in ((AMBER, 0, math.pi), (TAIL, math.pi, math.tau)):
        rows = []
        for r, d in ((.0235, .0215), (.0360, .0210), (.0490, .0185), (.0580, .0145), (.0620, .0105)):
            rows.append([at_ + Vector((r * math.cos(a), 0, r * math.sin(a))) + look * d for a in np.linspace(a0, a1, 17)])
        right.append(dimmed(sheet(rows, m, -look), .45))
        finish(right[-1], 40)
    right += [turned([(.0195, .0250), (.0235, .0240), (.0245, .0215)], 20, CHROME, at_, look), dimmed(turned([(.0235, .0220), (.0260, .0150), (.0268, 0)], 20, RED, at_, look), .7)]
    parts += both(right)
    # The lid of the boot reaches down over the lip to the panel.
    parts += both([gap(body, [(.4640, .7590), (.4610, .7350), (.4570, .7100), (.4540, .6900)], .0050, FROM_BACK)])
    parts.append(gap(body, [(x, float(np.interp(abs(x), (0, .30, .454), (.6890, .6885, .6860)))) for x in np.linspace(-.454, .454, 25)], .0055, FROM_BACK))
    # The lock with the handle below it, and the maker's name.
    at_, nor, _ = FROM_BACK.shoot(body, (0, .7280))
    look = Vector((0, -1, -.25)).normalized()
    parts += [turned([(-.003, .0165), (.0050, .0160), (.0080, .0130), (.0070, .0100), (.0120, .0090), (.0130, 0)], 18, CHROME, at_, look), box(at_ + look * .010 + Vector((0, 0, -.022)), (.0110, .0120, .0220), CHROME, .003, 2)]
    # The panel swings out under the lip, so the letters lean less than it does and stand clear of it at their feet, or their tops sink in.
    parts += badges.marked(2)(badges.ferrari_word)(badges.Place(Vector((0, -2.1118, .6680)), (0, -1, -.47)), .158, RIM, -.0080, .0016, .66)
    parts += number_plate(p(0, .5680, .010), True, TRIM, PLATE, (.455, .100), label=PLATE_TEXT)


def bumpers(parts, skin):
    """In front two short horns, behind one bar around the corners."""
    for outer, inner, prof, blunt in (
            ([(.330, 1.958), (.350, 1.972), (.420, 1.990), (.500, 1.982), (.570, 1.952), (.630, 1.905), (.685, 1.838), (.728, 1.755), (.752, 1.680), (.760, 1.640)], None,
             [(.3400, .062), (.3440, .038), (.3420, .020), (.3320, .006), (.3150, 0), (.2970, .002), (.2800, .012), (.2680, .030), (.2640, .055)], (0, 1)),):
        path = smooth_line(outer, 3)
        n = len(path)
        long = [0]
        for a, b in zip(path, path[1:]):
            long.append(long[-1] + (Vector(b) - Vector(a)).length)

        def shape(p, i, n_):
            k = min(long[i], long[-1] - long[i]) / .055
            k = math.sqrt(max(1 - (1 - min(k, 1)) ** 2, .02))
            return [(.3040 + (z - .3040) * (.30 + .70 * k) - .010 * (1 - smooth(0, .10, long[i])), .062 + (d - .062) * k) for z, d in prof]
        parts += both([wrap(path, shape, CHROME)])
    half = [(.7720, -1.640), (.7860, -1.700), (.7960, -1.800), (.7940, -1.900), (.7780, -2.000), (.7480, -2.090), (.7000, -2.165), (.6280, -2.215), (.5200, -2.243), (.3500, -2.262), (.1700, -2.272), (0, -2.275)]
    path = plan(half, 3)
    end = 1.640

    def back(p, i, n):
        k = math.sqrt(max(1 - (1 - min((abs(p.y) - end) / .080, 1)) ** 2, .02)) if abs(p.y) < end + .08 else 1
        low = -.022 * smooth(-1.98, -1.66, p.y)
        prof = [(.4400, .090), (.4420, .055), (.4360, .028), (.4220, .010), (.4000, 0), (.3830, .002), (.3680, .013), (.3570, .032), (.3560, .060)]
        return [(.402 + (z - .402) * (.28 + .72 * k) + low, .090 + (d - .090) * k) for z, d in prof]
    parts.append(wrap(path, back, CHROME))
    bar_ = Skin(parts[-1])
    b = on(bar_, FROM_BACK)
    # The joints of its three pieces, the light over the plate, and the reversing lamp below.
    parts += both([ribbon(bar_, FROM_BACK, [(.6280 + .002 * i, .360 + .0125 * i) for i in range(7)], .0030, TIRE, .0008, step=.02)])
    parts += [box((0, -2.235, .4480), (.2050, .0480, .0190), CHROME, .008, 3), box((0, -2.2250, .4400), (.2150, .0400, .0120), TIRE, .003, 1)]
    parts += [box((0, -2.170, .3100), (.1120, .0600, .0600), CHROME, .014, 3), quad_lens(lambda u, v, d: Vector((u, -2.2005 - d, v)), box_of(-.0500, .0500, .2860, .3340), PRESSED, .008, 14, 5)]
    for z in (.2820, .3380):
        parts.append(ribbon(Skin(parts[-1]), FROM_BACK, [(-.05, .31), (.05, .31)], .0010, REFLECTOR, -.004) if z < .3 else box((0, -2.185, .3560), (.0300, .0300, .0400), TRIM, .004, 1))


def exhausts():
    out = []
    for x in (.5010, .4340):
        line = [Vector((x, y, .2720 + (y + 2.205) * -.225)) for y in (-1.560, -2.020)]
        tip = [Vector((x, y, .2720 + (y + 2.205) * -.225)) for y in (-2.015, -2.205)]
        out += [tube(line, .0290, TIRE, 14), tube(tip, .0310, CHROME, 18), dimmed(turned([(.0002, .0290), (.0010, .0275), (.0010, 0)], 18, TIRE, tip[1], tip[1] - tip[0]), .04)]
    out.append(box((.4680, -1.980, .3000), (.1500, .0140, .0160), TIRE, .003, 1))
    out += [box((x, -1.980, .286), (.012, .010, .088), TIRE) for x in (.5010, .4340)]     # it hangs on the floor, and the pipes on it
    out.append(tube([(.46, -.70, .200), (.46, -1.56, .150)], .060, TIRE, 12))
    return both(out)


# --- cabin and wheels ----------------------------------------------------------------------------------------------------------------
SEAT_AT = (.360, -.440, .330)


def interior(parts):
    x, y, z = SEAT_AT
    cockpit(parts, x, y, z, False, .60, RIM, TRIM, SEAT, ahead=.03, lean=.24, hoop=(ORANGE, .172, .0120))
    # The wooden panel of the dashboard with the switches in it, the padded shelf behind the seats, and its two straps.
    parts += [box((.250, y + .435, z + .345), (.700, .012, .066), ORANGE, .004, 1), box((.070, y + .427, z + .345), (.230, .012, .050), RIM, .010, 2)]
    parts += [box((0, -1.255, .650), (1.10, .62, .060), TRIM, .018, 2), box((0, -.925, .520), (1.20, .060, .240), TRIM, .020, 2)]
    for s in SIDES:
        parts += [box((s * .270, -1.250, .683), (.032, .600, .006), CABIN, 0), box((s * .270, -1.050, .688), (.044, .036, .006), RIM, .001, 1)]
    parts += looking_glass(-.215, 1.105, (0, 1.172))
    CAR.beside_wheels(parts)


def wheel():
    """A cast wheel with twenty ribs, a hole in every other field, and a nut with three ears."""
    w = TIRE_W / 2
    tire = [(w * .80, LIP - .006), (w * .93, LIP + .006), (w * .985, LIP + .024), (w, RADIUS * .800), (w * .965, RADIUS * .895), (w * .86, RADIUS * .965), (w * .71, RADIUS * .995), (w * .30, RADIUS)]
    tire += [(-a, r) for a, r in reversed(tire)]
    parts = [spin([(a, r, TIRE if i else None) for i, (a, r) in enumerate(tire)], 28)]
    # Rim: rolled edge, step, barrel; closed on its inner side.
    parts.append(spin([(.0520, .1580, None), (.0560, .1640, RIM), (.0690, .1710, RIM), (.0800, .1880, RIM), (.0830, .1905, RIM), (.0850, .2000, RIM), (.0830, LIP + .0015, RIM)], 30))
    parts.append(spin([(-w * .82, LIP, None), (-w * .82, 0, TRIM)], 24))
    # The dished face: dome, sloping disc with ten holes near its edge.
    parts.append(spin([(.0660, .0700, None), (.0640, .0760, RIM), (.0560, .1040, RIM)], 30))
    parts.append(slotted(.0560, .0500, .1040, .1540))
    parts.append(spin([(.0500, .1540, None), (.0520, .1580, RIM)], 30))
    for k in range(20):
        a = math.tau * (k + .5) / 20
        rows = []
        for r, lift, t in ((.0730, .0075, .0036), (.1000, .0095, .0030), (.1300, .0095, .0028), (.1560, .0050, .0032)):
            base = float(np.interp(r, (.070, .076, .104, .154, .158), (.066, .064, .056, .050, .052)))
            rows.append([(base - .001, r, -t * 1.5), (base + lift, r, -t * .8), (base + lift, r, t * .8), (base - .001, r, t * 1.5)])
        vs = [polar(h, math.hypot(r, s), a + math.atan2(s, r)) for row in rows for h, r, s in row]
        fs = [[4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4] for i in range(3) for j in range(3)] + [[12, 13, 14, 15]]
        o = solid(make("rib", vs, fs, RIM))
        outward = sum((f.normal.x for f in o.data.polygons if abs(f.normal.x) > .7), 0.0)
        if outward < 0:
            o.data.flip_normals()
        parts.append(o)
    # The bright dome, and the nut.
    parts.append(spin([(.1015, 0, None), (.1010, .0210, RIM), (.1040, .0230, CHROME), (.1030, .0330, CHROME), (.0960, .0370, CHROME), (.0850, .0400, CHROME), (.0800, .0580, CHROME), (.0720, .0700, CHROME), (.0660, .0735, CHROME)], 20))
    for k in range(3):
        a = math.radians(20 + 120 * k)
        ear = [(.0300, -.0120), (.0560, -.0085), (.0800, -.0120), (.0840, 0), (.0800, .0120), (.0560, .0085), (.0300, .0120)]
        rows = []
        for h in (.0860, .0985):
            rows.append([polar(h + .10 * max(r - .055, 0), math.hypot(r, s), a + math.atan2(s, r)) for r, s in ear])
        m = len(ear)
        parts.append(solid(make("ear", rows[0] + rows[1], [list(range(m)), list(range(m, 2 * m))] + [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)], CHROME)))
    for o in parts:
        finish(o, 36)
    return join("wheel", parts)


def slotted(x0, x1, r0, r1):
    """The outer part of the wheel's face, which slopes from (x0, r0) to (x1, r1), with a hole in every other field between the ribs."""
    verts, faces, materials = [], [], []
    at_ = lambda r, d=0: x0 + (x1 - x0) * (r - r0) / (r1 - r0) - d
    for k in range(10):
        a, h = math.tau * (k + .5) / 10, math.pi / 10
        s = len(verts)
        ring_ = [(r0, -h), (r1, -h), (r1, -h / 3), (r1, h / 3), (r1, h), (r0, h), (r0, h / 3), (r0, -h / 3)]
        verts += [polar(at_(r), r, a + b) for r, b in ring_]
        e, lo, hi = h * .375, r0 + .0060, r1 - .0050
        slot = [(lo + .004, -e), (hi - .004, -e), (hi, -e * .7), (hi, e * .7), (hi - .004, e), (lo + .004, e), (lo, e * .7), (lo, -e * .7)]
        for d in (0, .010):
            verts += [polar(at_(r, d), r, a + b) for r, b in slot]
        order = [0, 1, 2, 3, 4, 5, 6, 7]
        pair = [(0, 0), (1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 6), (7, 7)]
        for i in range(8):
            j = (i + 1) % 8
            faces += [(s + i, s + j, s + 8 + j, s + 8 + i), (s + 8 + i, s + 8 + j, s + 16 + j, s + 16 + i)]
            materials += [RIM, RIM]
        faces.append(tuple(range(s + 16, s + 24)))
        materials.append(TIRE)
    o = mesh(verts, faces, materials)
    if sum(f.normal.x * f.area for f in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def traffic(level):
    if level == "far":
        stations = [REAR, -2.09, -1.95, -1.70, -1.42, -1.10, -.55, .62, 1.05, 1.42, 1.64, 1.78, 1.92, FRONT]
    else:
        stations = [REAR, -2.02, -1.60, -1.00, -.50, .70, 1.35, 1.65, 1.85, FRONT]
    parts, hull = light(COACH, level, stations, (ARCH_F, ARCH_B), [], [], .52)
    far_ = level == "far"
    thin = lambda line, n: [line[round(i * len(line) / n) % len(line)] for i in range(n)]
    right = [decal(hull, SIDE_R, thin(rounded(FRAME, .02, 1), 14 if far_ else 7), GLASS, .008), decal(hull, FROM_FRONT, [Vector((LAMP_AT.x + a, LAMP_AT.z - .004 + b)) for a, b in badges.circle(.084, 10 if far_ else 6)], LAMP, .010)]
    if far_:
        right.append(ribbon(Skin(hull), COVER, thin(RING, 12), .017, RIM, .010, True, .30))
        right.append(decal(hull, SIDE_R, box_of(-.80, .76, .308, .330), RIM, .008))
    # The bumpers.
    front = [(.335, 1.965), (.480, 1.985), (.640, 1.895), (.735, 1.735), (.760, 1.645)]
    right.append(wrap(front if far_ else front[::2], [(.342, .050), (.336, .006), (.300, 0), (.268, .030)], CHROME))
    bar = plan([(.772, -1.645), (.796, -1.820), (.748, -2.090), (.628, -2.215), (0, -2.275)] if far_ else [(.785, -1.660), (.748, -2.090), (0, -2.275)], 0)
    parts.append(wrap(bar, [(.441, .080), (.432, .010), (.385, 0), (.358, .050)], CHROME))
    if far_:
        parts += [box((0, 1.975, .262), (.455, .012, .100), TRIM), box((0, -2.170, .568), (.455, .024, .100), TRIM)]
    right.append(decal(hull, FROM_BACK, [Vector((.555 + a, .566 + b)) for a, b in badges.circle(.062, 10 if far_ else 6)], TAIL, .010))
    if far_:
        right += [decal(hull, SIDE_R, [s[0], s[1], (Vector(s[1]) + Vector(s[2])) / 2, (Vector(s[0]) + Vector(s[3])) / 2], TIRE, .010) for s in SLOTS + SAIL_SLOTS]
    parts += both(right)
    parts += [decal(hull, FROM_FRONT, thin(rounded(SCREEN.outline(), .05), 18 if far_ else 10), GLASS, .010), decal(hull, FROM_TOP, thin(rounded(BACKLIGHT, .05), 16 if far_ else 8), GLASS, .010),
              decal(hull, FROM_FRONT, thin(rounded(MOUTH, .04), 16 if far_ else 8), TIRE, .010)]
    return parts


def build():
    parts, panes = [], []
    skin, screen = shell(parts, panes)
    body = Skin(parts[0])
    lamps(parts, skin)
    mouth(parts, skin)
    parts += sides(skin) + lids(skin, screen) + exhausts()
    tail(parts, skin, body)
    bumpers(parts, skin)
    interior(parts)
    # The maker's plate on the nose, and the plate below the mouth.
    parts += badges.ferrari_shield(badges.spot(skin, FROM_TOP, (0, 1.900), True), .058, .0035, .80)
    parts += straps(parts, (0, 1.975, .262), drop=-.043) + number_plate(Vector((0, 1.975, .262)), False, TRIM, PLATE, (.455, .100), label=PLATE_TEXT)
    return done(parts, panes, wheel())


def bright_at(p):
    """The painted bowls of the lamps and the sunken tail light themselves."""
    if p.y > 1.55 and .42 < abs(p.x) < .74 and p.z > .48:
        return .75
    if p.y < -2.0 and p.z > .44:
        return .6
    return .5 if (abs(p.x) > .6 and .25 < p.y < .72 and .42 < p.z < .65) else 0


if __name__ == "__main__":
    run(Spec("f275", AXLE, RADIUS, TIRE_W, TRACK, LIP, lambda p: True, lift=.016, far_only=traffic, far_glass=False, bright=bright_at), build)
