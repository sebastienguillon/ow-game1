"""Mini 1000 of 1978, the fourth series: left-hand drive, on ten-inch wheels. Run as in carkit.py.

Measured in eleven photos of three cars at once (a blue one of 1978, a white one of 1976, a green one of 1979). What makes the shape: a box on tiny wheels at its very corners, a roof with a gutter all around it,
welded flanges that stand out from the gutter down to the front wheels and to the rear bumper, wings that carry the round lamps higher than the bonnet between them, and a tail that falls away below a wide window.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from audi80 import laid
from classic_wheels import mesh, spin
from family import *
from talbot1308 import hair, reflector, swab

AXLE, TRACK, RADIUS = 1.018, (.6025, .582), .240
FRONT, REAR = 1.460, -1.449
SEAT_AT = (.290, -.075, .400)
PLATE_TEXT = "518 BKR 75"

# Along the middle: the boot, the rear window, the roof and its lip, and the bonnet down to the bar over the grille.
CENTRE = Curve((REAR, .655), (-1.4445, .690), (-1.436, .730), (-1.424, .757), (-1.407, .779), (-1.387, .799), (-1.364, .818), (-1.342, .836), (-1.324, .861), (-1.313, .881), (-1.255, .956), (-1.135, 1.111), (-1.075, 1.189), (-1.058, 1.207), (-1.030, 1.231),
               (-1.000, 1.253), (-.965, 1.268), (-.917, 1.278), (-.80, 1.290), (-.60, 1.298), (-.40, 1.301), (-.20, 1.300), (.05, 1.292), (.19, 1.283), (.33, 1.268), (.417, 1.2515), (.472, 1.2355), (.505, 1.2275), (.535, 1.220), (.60, 1.10))
HOOD = Curve((.80, .8530), (.875, .8446), (1.00, .8245), (1.153, .799), (1.24, .7810), (1.30, .7650), (1.35, .7450), (1.385, .7250), (1.41, .7060), (1.430, .6840), (1.445, .6590), (1.454, .6340), (FRONT, .6050))
FALL = Curve((-1.44, 0), (-1.30, 0), (-1.10, .02), (-1.02, .10), (-.93, .126), (.30, .126), (.44, .100), (.60, .096))      # how much lower the roof is towards the sides, times x squared
# The joint between bonnet and wing, and the crest of the wing beside it: how far out and how high they lie.
JOINT_X = Curve((.80, .4920), (.90, .4766), (1.00, .4597), (1.10, .4419), (1.20, .4242), (1.326, .4045), (1.373, .3915), (1.417, .3788), (1.443, .3680), (FRONT, .3640))
JOINT_Z = Curve((.80, .8060), (.90, .7926), (1.00, .7783), (1.10, .7632), (1.20, .7467), (1.326, .7255), (1.373, .7080), (1.400, .6880), (1.417, .6680), (1.432, .6420), (1.443, .6180), (1.453, .5980), (FRONT, .5880))
CREST_X = Curve((.80, .545), (1.00, .530), (1.20, .520), (FRONT, .512))
CREST_Z = Curve((.80, .8090), (.95, .7960), (1.087, .7800), (1.20, .7660), (1.335, .7480), (1.400, .7350), (1.440, .7230), (FRONT, .7120))


def bow_f(x, z=.45):
    """How far the face lies behind its middle: the wings begin with a small step."""
    return .10 * x * x + .022 * smooth(.365, .425, abs(x)) * smooth(.215, .310, z)


LEAN_F = Curve((.18, .104), (.22, .079), (.26, .057), (.30, .041), (.35, .025), (.45, .008), (.58, 0), (.75, 0))
OUT_B = Curve((.25, -.020), (.33, .004), (.40, .014), (.50, .0135), (.60, .006), (.66, 0), (.80, 0))      # how much further back the tail lies than its upper edge
BOW_B = Curve((.40, .185), (.65, .195), (.80, .235), (.90, .265), (1.10, .275), (1.20, .30))      # how far it bends forward towards the sides, times x squared
LAMP_AT = Vector((.5120, 1.4360, .6110))


def along(x, s, z):
    """Where a station lies on the finished car."""
    f, a = smooth(1.12, 1.40, s), smooth(-.78, -1.10, s)
    y = s - f * (bow_f(x, z) + LEAN_F(z)) + a * BOW_B(z) * x * x - smooth(-1.20, REAR, s) * OUT_B(z)
    return y


def station_of(x, y, z):
    a, b = y - .25, y + .20
    for _ in range(40):
        m = (a + b) / 2
        a, b = (m, b) if along(x, m, z) < y else (a, m)
    return a


# Half widths of the finished car at these places along it, one row for each height.
PLACES = (-1.440, -1.420, -1.395, -1.346, -1.260, -1.180, -1.100, -1.030, -.950, -.800, -.600, -.280, .100, .400, .620, .840, 1.050, 1.200, 1.300, 1.360, 1.400, 1.425)
WIDTHS = {
    .250: (.450, .515, .570, .612, .640, .655, .667, .677, .684, .690, .694, .696, .697, .697, .696, .693, .685, .667, .640, .610, .572, .505),
    .330: (.455, .525, .576, .616, .643, .658, .671, .681, .688, .694, .698, .700, .701, .701, .700, .697, .689, .671, .644, .613, .575, .510),
    .420: (.460, .532, .580, .618, .643, .659, .673, .683, .690, .696, .700, .702, .703, .702, .701, .698, .691, .673, .647, .616, .578, .515),
    .500: (.460, .530, .577, .615, .640, .657, .672, .682, .688, .693, .697, .699, .700, .699, .698, .696, .690, .674, .650, .626, .600, .540),
    .580: (.452, .518, .564, .605, .633, .651, .667, .677, .682, .687, .690, .692, .692, .691, .690, .688, .683, .669, .652, .640, .628, .585),
    .650: (.440, .500, .543, .590, .622, .641, .657, .666, .671, .676, .679, .680, .680, .679, .677, .675, .670, .657, .643, .632, .620, .575),
    .710: (.410, .472, .518, .568, .605, .627, .643, .651, .657, .662, .665, .666, .666, .665, .663, .660, .654, .641, .623, .606, .588, .535),
    .760: (.360, .415, .465, .530, .583, .610, .627, .635, .641, .647, .650, .651, .651, .649, .646, .641, .633, .617, .592, .560, .525, .480),
    .800: (.300, .360, .410, .480, .556, .591, .610, .620, .626, .632, .636, .638, .638, .636, .632, .622, .610, .592, .565, .535, .500, .460),
    .845: (.280, .330, .380, .440, .520, .566, .592, .603, .609, .615, .619, .621, .622, .620, .614, .600, .585, .565, .540, .510, .480, .440),
    .950: (.260, .300, .340, .400, .455, .506, .545, .563, .575, .589, .600, .608, .609, .604, .597, .580, .565, .545, .520, .490, .460, .420),
    1.050: (.240, .280, .320, .370, .425, .470, .512, .538, .555, .572, .586, .594, .595, .589, .580, .565, .550, .530, .505, .475, .445, .405),
    1.130: (.230, .270, .310, .350, .400, .445, .485, .515, .537, .557, .572, .582, .583, .575, .566, .550, .535, .515, .490, .460, .430, .390),
    1.195: (.220, .260, .300, .340, .385, .425, .462, .492, .517, .541, .559, .572, .572, .562, .553, .540, .525, .505, .480, .450, .420, .380),
    1.270: (.200, .240, .280, .320, .360, .400, .435, .466, .495, .524, .545, .560, .560, .548, .540, .525, .510, .490, .465, .435, .405, .365),
}


def half_at(z):
    return Curve(*[(station_of(x, y, z), x) for y, x in zip(PLACES, WIDTHS[z])])


HALF = {z: half_at(z) for z in WIDTHS}
SILL = Curve((REAR, .386), (-1.27, .386), (-1.08, .330), (-.90, .300), (-.58, .2760), (0, .2602), (.64, .2427), (.90, .2400), (1.15, .2560), (1.30, .2640), (FRONT, .2640))      # the lower edge of the doors
FOOT = Curve((REAR, .290), (-1.30, .300), (-1.10, .240), (-.90, .200), (.80, .186), (1.15, .200), (1.30, .205), (FRONT, .205))


def wide(z, s):
    """Half width of the skin at a height."""
    zs = sorted(HALF)
    k = max(1, min(len(zs) - 1, next((i for i, v in enumerate(zs) if v >= z), len(zs) - 1)))
    a, b = zs[k - 1], zs[k]
    t = min(max((z - a) / (b - a), 0), 1)
    return HALF[a](s) * (1 - t) + HALF[b](s) * t


def row(z, n=2, d=0.0, crease=False, fine=False):
    """A line at a height (a number, or a curve along the car), d inside the skin."""
    return Line(z, lambda s: wide(at(z, s), s) - d, n, crease, fine)


LINES = [row(FOOT, 1, .070), row(lambda s: SILL(s) - .006, 1, .032, True), row(SILL, 1, .004, True), row(lambda s: SILL(s) + .012, 2, -.001, fine=True), row(lambda s: max(.330, SILL(s) + .030)), row(.440), row(.500), row(.580), row(.650), row(.710), row(.760), row(.800), row(.845, 3), row(.950, 3),
         row(1.050), row(1.130), row(1.195), row(1.270, 1)]
SCREEN = Windscreen((.558, .396, 1.190, .139, .030), (.590, .660, .828, .095, .038), (.490, .812, .063), ((.617, .830), (.566, 1.190)), .030, (.080, .062), tight=.012, back=.30, ahead=.20, reach=1.08)


def top(x, s):
    a = abs(x)
    if s < .60:
        return CENTRE(s) - FALL(s) * a * a
    j, zj, c, zc = JOINT_X(s), JOINT_Z(s), CREST_X(s), CREST_Z(s)
    if a < j:
        h = HOOD(s)
        return h - (h - zj) * (a / j) ** 2
    if a < c:
        return zj + (zc - zj) * (1 - (1 - (a - j) / (c - j)) ** 2)
    return zc - 3.0 * (a - c) ** 2


def corner(s):
    w = float(np.interp(s, [REAR, -1.42, -1.36, -1.25, -1.10, -1.00, -.90, .30, .80, 1.0, FRONT], [.020, .045, .060, .055, .050, .055, .060, .060, .040, .030, .024]))
    h = float(np.interp(s, [REAR, -1.42, -1.36, -1.25, -1.10, -1.00, -.90, .30, .80, 1.0, FRONT], [.030, .070, .060, .060, .055, .048, .046, .046, .030, .022, .024]))
    return w, h


EVEN = [0, .035, .08, .14, .21, .28, .35, .43, .51, .59, .67, .75, .83, .92, 1]
SEEN = {}


def across(s):
    """Beyond the windscreen the columns follow the crest of the wing and the joint of the bonnet."""
    k = smooth(.76, .88, s)
    if not k:
        return EVEN
    if s not in SEEN:
        x = COACH.flank(s)
        edge = x(COACH.edge(s, x)) - corner(s)[0]
        j, c = JOINT_X(s), min(CREST_X(s), edge - .02)
        xs = [edge, c + .55 * (edge - c), c + .20 * (edge - c), c - .25 * (c - j), c - .55 * (c - j), c - .80 * (c - j), j + .005, j - .005, .92 * j, .80 * j, .64 * j, .46 * j, .28 * j, .12 * j, 0]
        SEEN[s] = [e + (1 - x_ / edge - e) * k for e, x_ in zip(EVEN, xs)]
    return SEEN[s]


def warp(x, s, z):
    return x, along(x, s, z), z


STATIONS = [REAR, -1.4478, -1.4465, -1.4445, -1.4415, -1.437, -1.431, -1.424, -1.416, -1.407, -1.397, -1.387, -1.375, -1.364, -1.352, -1.342, -1.333, -1.324, -1.313, *np.linspace(-1.29, -1.10, 9), -1.075, -1.066, -1.052, -1.037, -1.020, -1.000, -.980, -.950, -.917, -.87,
            *np.linspace(-.80, .20, 10), .27, .33, .38, .42, .455, .485, .512, *np.linspace(.94, 1.20, 6), 1.24, 1.275, 1.305, 1.330, 1.352, 1.372, 1.389, 1.404, 1.417, 1.428, 1.437, 1.4445, 1.450, 1.4545, 1.458, FRONT]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .010, .008, screen=SCREEN)
COACH.valley, COACH.drape = "level", 5
COACH.cols = {None: ([.17, .34, .52, .68, .80, .88, .95, 1], [.25, .45, .60, .655, .72, .79, .86, .92, .965, 1]), "far": 0, "tiny": 0}


def real(path, x):
    """Places read off the side photo laid flat at x = .69, where they lie at x."""
    k = (7.63 - x) / 6.94
    return [((p[0] + .06) * k - .06, 1.11 - (1.11 - p[1]) * k, *p[2:]) for p in path]


def shrunk(line, n, d=.0040):
    """The edge of the metal inside the bright strip, whose outer edge was measured."""
    pts = [Vector(p) for p in smooth_line(line, n)]
    c = Vector((sum(p.x for p in pts) / len(pts), .24))
    return [c + (p - c) * (1 - d / max((p - c).length, .1)) if p.y > .30 else p for p in pts]


ARCH_F = shrunk([(1.318, .215), (1.311, .262), (1.303, .302), (1.279, .363), (1.255, .409), (1.227, .444), (1.192, .475), (1.148, .5037), (1.0995, .5234), (1.047, .532), (.9986, .531), (.950, .522), (.902, .5037), (.8495, .475), (.8056, .4357), (.775, .398), (.751, .352), (.7267, .302), (.7047, .271), (.688, .235), (.680, .170)], 3)
ARCH_B = shrunk([(-.690, .170), (-.692, .235), (-.700, .294), (-.713, .326), (-.728, .351), (-.7454, .3946), (-.767, .4384), (-.796, .478), (-.831, .511), (-.879, .5415), (-.9274, .5634), (-.971, .574), (-1.015, .5788), (-1.0546, .5775), (-1.098, .570), (-1.142, .5546), (-1.182, .5305), (-1.221, .500), (-1.252, .465), (-1.274, .4275), (-1.289, .397), (-1.302, .360), (-1.310, .280)], 3)
DOOR_GLASS = real([(.560, .836, .012), (.348, 1.166, .045), (-.2215, 1.178, .045), (-.2215, .852, .012)], .600)
QUARTER_GLASS = real([(-.284, .856, .045), (-.284, 1.185, .045), (-.845, 1.177, .055), (-1.012, .868, .055)], .590)
BACKLIGHT = mirror_x([(0, 1.1770, .5), (.300, 1.1700, .3), (.4550, 1.1620, .060), (.4840, .8780, .060), (.300, .8800, .3), (0, .8890, .5)])

CAR = Family(COACH, (ARCH_F, ARCH_B), [DOOR_GLASS, QUARTER_GLASS], SCREEN.outline(), BACKLIGHT, (-1.150, .560, .290, (-.660, .560)), .43, None, (.020, .030, .028), (None, None), .012, .05, lips=(None, None), rubber=(TIRE, TIRE), under=-.95, bowed=True)

FRONT_JOINT = real([(.392, 1.119), (.5965, .8345), (.614, .789), (.617, .780), (.630, .7405), (.639, .692), (.641, .605), (.639, .517), (.632, .429), (.6236, .350), (.6135, .262)], .665)
REAR_JOINT = real([(-.107, 1.194), (-.173, 1.191), (-.213, 1.1736), (-.236, 1.138), (-.2385, 1.103), (-.246, 1.0015), (-.2527, .850), (-.256, .824), (-.294, .760), (-.3066, .721), (-.316, .616), (-.320, .392), (-.3066, .333), (-.280, .300), (-.234, .283)], .665)
FLANGE_F = real([(.379, 1.199), (.500, 1.007), (.632, .804), (.643, .780), (.7047, .6835), (.801, .534), (.836, .485)], .640)
FLANGE_B = real([(-.882, 1.199), (-.996, 1.017), (-1.092, .855), (-1.120, .816), (-1.168, .764), (-1.199, .7235), (-1.252, .631), (-1.296, .539), (-1.322, .456), (-1.331, .400)], .600)
BOOT = [(0, .834), (.150, .8330), (.300, .8290), (.393, .8220), (.446, .787), (.463, .746), (.471, .693), (.478, .550), (.475, .470), (.450, .422), (.400, .410), (0, .410)]


def nose(u, v, d):
    """A point on the grille's face, d ahead of it: it runs on evenly where the wings begin with a step."""
    return Vector((u, FRONT - .10 * u * u - LEAN_F(v) + d, v))


FRAME_OUT = [(.385, .590), (.410, .567), (.435, .522), (.455, .465), (.462, .425), (.455, .393), (.435, .360), (.405, .341), (.300, .3345), (.150, .3325), (0, .3320)]
FRAME_IN = [(.372, .576), (.394, .554), (.419, .512), (.438, .460), (.445, .423), (.438, .396), (.421, .371), (.395, .354), (.298, .3475), (.150, .3455), (0, .3450)]
MOUTH = mirror_x([(0, .580, .5), (.372, .580, .003), *[(*p, .3) for p in FRAME_IN[1:-1]], (0, .3450, .5)])
PLATE_HOLLOW = mirror_x([(0, .6450, .5), (.2850, .6450, .026), (.2850, .4560, .026), (0, .4560, .5)])


# --- The pressing ----------------------------------------------------------------------------

def shell(parts, panes):
    def more(skin):
        lamp = [Vector((LAMP_AT.x + .0965 * math.cos(a), LAMP_AT.z + .0965 * math.sin(a))) for a in np.linspace(0, math.tau, 36, False)]
        return both([pocket(skin, FROM_FRONT, lamp, .085, TIRE, .05, lift=.03)]) + [pocket(skin, FROM_FRONT, rounded(MOUTH, .01), .070, TIRE, .05, lift=.03), pocket(skin, FROM_BACK, rounded(PLATE_HOLLOW, .02, 4), .016, PAINT, .05, draft=.012, lift=.003)] + both([pocket(skin, SIDE_R, rounded([(-.2560, .6880), (-.2120, .6880), (-.2090, .7300), (-.2560, .7340)], .017, 4), .013, PAINT, .03, draft=.010, lift=.003)])
    # The floor below the sills, and what lies in the shade of the rear bumper.
    dark = [(TIRE, lambda c, n, z: c.z < SILL(c.y) - .002 and c.y < 1.29), (TIRE, lambda c, n, z: c.y > 1.20 and c.z < .214)]
    skin = CAR.shell(parts, panes, more, dark)
    parts += both([edging(skin)])
    parts += [ribbon(skin, f, rounded(line, .05), .0085, RIM, .0052, True, .035, .0025) for f, line in ((FROM_FRONT, SCREEN.outline()), (FROM_BACK, BACKLIGHT))]
    return skin


def edging(skin):
    """The bright strip along the edge of the metal: around the front arch, along the sill and around the rear arch."""
    front = [Vector(p) for p in ARCH_F if p[1] > .300 or p[0] < 1]
    front = [p for p in front if p.y > SILL(p.x) + .001]
    back = [Vector(p) for p in ARCH_B if (p[1] > .398 or p[0] > -1) and p[1] > SILL(p[0]) + .002]
    sill = [Vector((y, SILL(y))) for y in np.linspace(.640, -.655, 14)]
    line = resample(front + sill + back, .034, False)
    rows = []
    for i, p in enumerate(line):
        t = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        out = Vector((t.y, -t.x))
        out = -out if out.dot(p - Vector((1.0 if p.x > 0 else -1.0, .25 if abs(p.x) > .66 else 0))) < 0 else out
        hit = SIDE_R.shoot(skin, p + out * .004)
        if hit:
            rows.append([hit[0] + Vector((h, out.x * u, out.y * u)) for u, h in ((-.0030, -.0100), (-.0030, .0030), (-.0018, .0046), (.0022, .0046), (.0036, .0028), (.0036, -.0020))])
    o = badges.marked(1)(sheet)(rows, RIM, SIDE_R.d)
    finish(o, 40)
    return o


def fin(skin, line, high=.0115, thick=.0042):
    """A welded flange: two sheets of metal that stand out from the body side by side."""
    pts = resample(smooth_line([Vector(p) for p in line], 3), .035, False)
    hits = [SIDE_R.shoot(skin, p)[:2] for p in pts]
    rows = []
    for i, (p, nor) in enumerate(hits):
        t = (hits[min(i + 1, len(hits) - 1)][0] - hits[max(i - 1, 0)][0]).normalized()
        side = t.cross(nor).normalized() * (thick / 2)
        rows.append([p - side - nor * .004, p - side * .9 + nor * high * .85, p - side * .5 + nor * high, p + side * .5 + nor * high, p + side * .9 + nor * high * .85, p + side - nor * .004])
    return solid_of(rows, PAINT, 35)


def solid_of(rows, material, angle=40):
    """A closed body from rings of points."""
    n = len(rows[0])
    vs = [tuple(v) for row in rows for v in row]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)] + [tuple(range(n)), tuple((len(rows) - 1) * n + j for j in range(n))]
    o = solid(mesh(vs, fs, [material] * len(fs)))
    finish(o, angle)
    return o


GUTTER = [(0, .5070, 1.2350), (.200, .4906, 1.2312), (.360, .4539, 1.2226), (.460, .4200, 1.2148), (.520, .3990, 1.2098), (.5480, .3840, 1.2070), (.5620, .3600, 1.2055), (.5690, .3200, 1.2050), (.5760, .2000, 1.2045), (.5860, .0000, 1.2035), (.5905, -.2000, 1.2025), (.5890, -.4000, 1.2015),
          (.5790, -.6000, 1.2000), (.5560, -.8000, 1.1985), (.5290, -.9200, 1.1975), (.5180, -.9560, 1.1970), (.5020, -.9780, 1.1970), (.4650, -.9940, 1.1995), (.3600, -1.0320, 1.2055), (.2000, -1.0720, 1.2120), (0, -1.0900, 1.2150)]


def gutter():
    """The ledge around the whole roof, which stands out over the windows."""
    half = [Vector(p) for p in smooth_line([Vector(p) for p in GUTTER], 3)]
    line = half + [Vector((-p.x, p.y, p.z)) for p in half[-2:0:-1]]
    rows, n = [], len(line)
    for i, p in enumerate(line):
        t = line[(i + 1) % n] - line[i - 1]
        inn = Vector((-t.y, t.x, 0)).normalized()
        inn = -inn if inn.dot(Vector((0, -.25, 0)) - Vector((p.x, p.y * .4, 0))) < 0 else inn
        rows.append([p + inn * a + Vector((0, 0, b)) for a, b in ((.050, -.012), (.0060, -.0105), (.0010, -.0080), (0, -.0030), (.0010, .0010), (.0040, .0015), (.0075, -.0015), (.0130, -.0010), (.050, .006))])
    o = sheet(rows + rows[:1], PAINT, (0, 0, -1))
    finish(o, 42)
    return o


# --- Sides -----------------------------------------------------------------------------------

def sides(skin):
    joint = badges.marked(1)(laid)
    out = [joint(skin, SIDE_R, smooth_line([Vector(p) for p in line], 3), .0055, TIRE, .0026, step=.02) for line in (FRONT_JOINT, REAR_JOINT)]
    out += [fin(skin, FLANGE_F), fin(skin, FLANGE_B)]
    # The bright strip at the foot of the windows.
    out.append(badges.marked(1)(laid)(skin, SIDE_R, [(y, .8460 - .0275 * (y + .24) / .82) for y in np.linspace(-.232, .572, 9)], .0100, RIM, .0060, crown=.003))
    # The seams of the front wing: a faint line below the lamp, painted over, and the joint from the bonnet's corner to the flange.
    out.append(badges.marked(2)(laid)(skin, SIDE_R, smooth_line([Vector(p) for p in ((1.392, .5030), (1.340, .5000), (1.290, .4880), (1.245, .4640))], 3), .0040, PAINT, .0002, step=.012, tol=.0002, crown=.0012))
    out.append(badges.marked(2)(laid)(skin, FROM_FRONT, [Vector((x, .5030)) for x in np.linspace(.4550, .5900, 7)], .0040, PAINT, .0002, step=.012, tol=.0002, crown=.0012))
    out.append(joint(skin, FROM_TOP, [Vector((.4930, .8090)), Vector((.5400, .7600)), Vector((.5900, .7080))], .0045, TIRE, .0026, step=.012, tol=.0002))
    # The lever of the door, which points ahead, and the lock in its foot.
    at_, nor, _ = SIDE_R.shoot(skin, (-.2920, .7150))
    ahead = Vector((0, 1, -.02))
    out += [turned([(-.002, .0170), (.0040, .0165), (.0070, .0130), (.0160, .0110), (.0240, .0100), (.0270, .0070), (.0280, 0)], 16, CHROME, at_, nor),
            badges.marked(1)(tube)([at_ + nor * .0190 - ahead * .004, at_ + nor * .0230 + ahead * .025, at_ + nor * .0250 + ahead * .060, at_ + nor * .0210 + ahead * .092], .0070, CHROME, 8)]
    return [o for o in out if o]


def mirror(skin):
    """The one mirror, on the driver's door: a bright box that narrows to the front, on a short bent foot."""
    at_, nor, _ = SIDE_L.shoot(skin, (.5150, .7950))
    c = Vector((-.7350, .4900, .8950))
    rows = []
    for y, w, h, x, z, r in ((-.0230, .1260, .0820, 0, 0, .008), (-.0200, .1360, .0920, 0, 0, .012), (-.0040, .1360, .0920, 0, 0, .012), (.0220, .0960, .0620, .010, -.004, .012), (.0400, .0480, .0300, .022, -.008, .008)):
        rows.append([c + Vector((q.x + x, y + .10 * q.x, q.y + z)) for q in rounded(slab(w, h), r, 3)])
    o = solid_of(rows, CHROME, 30)
    glass = box(c + Vector((0, -.0232, 0)), (.1200, .0030, .0760), REFLECTOR, .001, 1, rot=(0, 0, .10))
    core = box(c + Vector((0, -.0080, 0)), (.1100, .0200, .0720), REFLECTOR, 0, rot=(0, 0, .10))
    look = (nor + Vector((0, 0, .35))).normalized()
    top_ = at_ + look * .034
    foot = turned([(-.004, .0230), (.0060, .0220), (.0240, .0160), (.0380, .0120), (.0440, 0)], 14, CHROME, at_, look)
    return [o, glass, core, foot, tube(smooth_line([top_, top_.lerp(c, .55) + Vector((-.006, 0, -.012)), c + Vector((.014, .010, -.030))], 2), .0100, CHROME, 8)]


def slab(w, h):
    return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]


def filler(skin):
    """The bright cap of the tank, on the left."""
    at_, nor, _ = SIDE_L.shoot(skin, (-1.2300, .7740))
    look = (nor + Vector((0, -.10, .15))).normalized()
    return [turned([(-.012, .0300), (.0050, .0300), (.0060, .0360), (.0180, .0360), (.0225, .0320), (.0230, .0180), (.0290, .0150), (.0300, 0)], 24, CHROME, at_, look)]


# --- Bonnet and boot -------------------------------------------------------------------------

def lid(skin, screen):
    """The bonnet with its joints, its raised middle and its shield, the nozzles and the wipers."""
    joint = badges.marked(1)(laid)
    side = [(COACH.warp(JOINT_X(s), s, top(JOINT_X(s), s))[0], COACH.warp(JOINT_X(s), s, top(JOINT_X(s), s))[1]) for s in (.83, .90, 1.0, 1.1, 1.2, 1.28, 1.34, 1.38, 1.41, 1.43)]
    side = [Vector((.4860, .8080))] + [Vector(p) for p in side if p[1] > .815]
    out = both([joint(skin, FROM_TOP, smooth_line(side, 3), .0060, TIRE, .0028, step=.012, tol=.0002), joint(skin, FROM_FRONT, [Vector((JOINT_X(s), JOINT_Z(s))) for s in (1.40, 1.42, 1.436, 1.448, 1.456)], .0060, TIRE, .0028, step=.012, tol=.0002)])
    out.append(joint(skin, FROM_TOP, [Vector(SCREEN.between(1, x)) for x in np.linspace(-.4880, .4880, 25)], .0055, TIRE, .0028, step=.012, tol=.0002))
    out.append(ribbon(skin, FROM_TOP, [(0, y) for y in np.linspace(.900, 1.405, 22)], .0260, PAINT, .0004, step=.02, crown=.0040))
    for x in (-.0900, .0900):
        at_, nor, _ = FROM_TOP.shoot(skin, (x, .8300))
        out.append(turned([(-.003, .0085), (.0070, .0080), (.0120, .0050), (.0130, 0)], 10, CHROME, at_, nor))
    for how in (((.1580, .7950), .3000, (.4900, .8900), (.1900, .9000)), ((-.2860, .7800), -.1300, (.0600, .9020), (-.2500, .8960))):
        out += swab(skin, screen, *how)
    place = badges.spot(skin, FROM_FRONT, (0, .6640))
    return [o for o in out + badges.mini_shield(place, .0480) if o]


CORNERS = [Vector(p) for p in ((.5070, -1.4420, .4340), (.6060, -1.3960, .4300), (.6110, -1.3460, .6590), (.5080, -1.4120, .6620))]      # of a tail lamp: inner foot, outer foot, outer head, inner head
LAMP_LOOK = Vector((-.42, .90, 0))


def on_lamp(u, v, d):
    """A place on the lamp: its share of the way from the inner to the outer edge and from the foot to the head, and how far it stands out."""
    a, b, c, e = CORNERS
    out = (b - a).cross(e - a).normalized()
    out = out if out.y < 0 else -out
    return a.lerp(e, v).lerp(b.lerp(c, v), u) + out * (d + .0040 * (1 - (2 * u - 1) ** 2) + .0030 * (1 - (2 * v - 1) ** 2))


def rear_lamp():
    """A tall lamp in a bright frame that stands proud of the corner: amber, red, white, and red again."""
    ring_ = lambda m, r: [(p.x / .100, p.y / .230) for p in rounded([(m, m), (.100 - m, m), (.100 - m, .230 - m), (m, .230 - m)], r, 3)]
    path = [ring_(m, r) for m, r in ((0, .014), (0, .014), (.0010, .013), (.0045, .010), (.0060, .008))]
    rows = [[on_lamp(*path[k][i % 16], d) for k, d in enumerate((-.034, -.0060, -.0010, 0, -.0050))] for i in range(17)]
    frame = badges.marked(1)(sheet)(rows, CHROME, LAMP_LOOK)
    # The outer walls look sideways and up: turn each face away from the middle of the lamp.
    c = on_lamp(.5, .5, -.012)
    bm = bmesh.new()
    bm.from_mesh(frame.data)
    for f in bm.faces:
        if f.normal.dot(f.calc_center_median() - c) < 0 and abs(f.normal.dot(LAMP_LOOK.normalized())) < .7:
            f.normal_flip()
    bm.to_mesh(frame.data)
    bm.free()
    finish(frame, 35)
    out = [frame]
    for v0, v1, m, light_ in ((.714, .962, AMBER, .54), (.456, .706, TAIL, .50), (.214, .448, PRESSED, .72), (.038, .206, TAIL, .50)):
        us, vs = np.linspace(.065, .935, 7), np.linspace(v0, v1, 4)
        grid = [[on_lamp(u, vs[0], -.008) for u in us]] + [[on_lamp(u, v, -.0012) for u in us] for v in (v0 + .008, *vs[1:-1], v1 - .008)] + [[on_lamp(u, vs[-1], -.008) for u in us]]
        o = badges.marked(1)(sheet)(grid, m, LAMP_LOOK)
        finish(o, 35)
        out.append(dimmed(o, light_))
        if m == PRESSED:
            out.append(sheet([[on_lamp(u, v, -.0036) for v in (v0 + .006, v1 - .006)] for u in us], REFLECTOR, LAMP_LOOK))
        # The fine lines of the pressed glass.
        for t in np.linspace(.12, .88, 11):
            h = hair(lambda u, v, e: on_lamp(u, v, -.0006), [(t, v0 + (v1 - v0) * k) for k in (.10, .90)], .012)
            h.data.materials[0] = mat(m)
            h.data.attributes["badge"].data.foreach_set("value", [6] * len(h.data.polygons))      # flutes of a lamp, no lettering
            out.append(dimmed(h, light_ * .8))
    us = np.linspace(.045, .955, 6)
    out.append(sheet([[on_lamp(u, v, -.0072) for v in (.02, .35, .68, .98)] for u in us], TIRE, LAMP_LOOK))
    return out


def rear(parts, skin):
    joint = badges.marked(1)(laid)
    parts.append(joint(skin, FROM_BACK, smooth_line(mirror_x(BOOT), 3), .0060, TIRE, .0028, closed=True, step=.012, tol=.0002))
    parts += both(rear_lamp())
    p = on(skin, FROM_BACK)
    # The housing over the plate, with the lamp in its lower side.
    y = p(0, .6800, 0).y
    rows = [[Vector((x, y + .012 - (d + .012) * e, .6790 + dz * f)) for d, dz in ((-.020, -.0230), (.0270, -.0230), (.0310, -.0170), (.0290, .0020), (.0200, .0150), (.0040, .0230), (-.020, .0260))]
            for x, e, f in ((-.1280, .55, .72), (-.1240, .86, .92), (-.1130, 1, 1), (.1130, 1, 1), (.1240, .86, .92), (.1280, .55, .72))]
    parts += [solid_of(rows, PAINT, 50), box((0, y - .0110, .6555), (.1300, .0200, .0040), LAMP)]
    # The handle of the lid.
    at_, nor, _ = FROM_BACK.shoot(skin, (0, .8130))
    out = Vector((0, -.80, .60)).normalized()
    up = Vector((0, .60, .80))
    eye = lambda k, d: [at_ + Vector((1, 0, 0)) * (x * k) + up * (z * k) + out * (d - .10 * (x * k) ** 2) for x, z in [(.0490 * math.cos(a), .0150 * math.sin(a) * abs(math.sin(a)) ** .35) for a in np.linspace(0, math.tau, 24, endpoint=False)]]
    parts.append(badges.marked(1)(solid_of)([eye(1, -.004), eye(1, .0040), eye(.88, .0068), eye(.55, .0090)], CHROME, 50))
    rows = [[at_ + Vector((x, 0, 0)) + out * a * k + up * (b * k - .002) for a, b in ((.0060, -.0050), (.0230, -.0110), (.0270, -.0070), (.0250, .0010), (.0060, .0070))] for x, k in ((-.0190, .75), (-.0150, 1), (.0150, 1), (.0190, .75))]
    parts.append(badges.marked(1)(solid_of)(rows, CHROME, 45))
    parts += badges.mini_1000(badges.spot(skin, FROM_BACK, (0, .7350)), .1580, .0220)
    # Its hinges stand outside, below: painted fins that taper upwards from a broad foot.
    for s in SIDES:
        rows = []
        for z, w, d in ((.4010, .0240, .0120), (.4100, .0220, .0190), (.4200, .0120, .0200), (.4400, .0100, .0160), (.4620, .0080, .0100), (.4760, .0050, .0040)):
            q = p(s * .3470, z, 0)
            rows.append([q + Vector((u * w / 2, v, 0)) for u, v in ((-1, .006), (1, .006), (1, -d * .7), (.5, -d), (-.5, -d), (-1, -d * .7))])
        parts.append(solid_of(rows, PAINT, 40))
    lean = -math.atan2(.013, .111)
    c = Vector((0, -1.4760, .5480))
    board = number_plate(Vector((0, 0, 0)), True, TRIM, PLATE, (.5000, .1050), label=PLATE_TEXT)
    board = board[:-1] + badges.marked(2)(lambda: [board[-1]])()
    for o in board:
        o.data.transform(Matrix.Translation(c) @ Matrix.Rotation(lean, 4, "X"))
    parts += straps(parts, c, back=True) + board


# --- Nose ------------------------------------------------------------------------------------

def collar(skin):
    """The metal of the wing comes forward to meet the ring of the lamp: a sheet that leaves the skin evenly all around."""
    rows, n = [], 56
    for t in (0, .20, .40, .60, .80, 1):
        row_ = []
        for i in range(n):
            a = i * math.tau / n
            far = .1230
            r = .1000 + (far - .1000) * t
            q = Vector((LAMP_AT.x + r * math.cos(a), LAMP_AT.z + r * math.sin(a)))
            hit = FROM_FRONT.shoot(skin, q)
            y, nor = (hit[0].y, hit[1]) if hit and hit[0].y > 1.25 else (1.25, Vector((1, 0, 0)))
            lift = max(0, 1.4165 - y) * (1 - smooth(0, 1, t))
            row_.append(Vector((q.x, y + lift, q.y)) + nor * (.0016 - .0012 * t))
        rows.append(row_ + row_[:1])
    o = sheet(rows, PAINT, (0, -1, 0))
    finish(o, 60)
    return o


def headlamp():
    """A round lamp in a bright ring, on the bulge of the wing: a deep bowl behind a glass of which one sees the fine lines."""
    look, r = Vector((.03, 1, .02)).normalized(), .0885
    side = look.cross(Vector((0, 0, 1))).normalized()
    up, mid, c = side.cross(look), LAMP_AT + Vector((0, .0020, 0)), Vector((0, 0))
    at_ = lambda x, z, d: mid + side * x + up * z + look * d
    ring_ = badges.marked(1)(turned)([(-.026, .1035), (-.010, .1045), (.0000, .1030), (.0060, .0990), (.0082, .0945), (.0065, .0905), (.0010, .0885)], 40, CHROME, mid, look)
    edge = [Vector((math.cos(a), math.sin(a))) * r for a in np.linspace(0, math.tau, 40, False)]
    out = [ring_] + reflector(at_, edge, c, (.114, .114))
    glass = lambda x, z, d: at_(x, z, .0050 + .0130 * (1 - (x * x + z * z) / r ** 2) + d)
    for x in np.arange(-.0720, .0730, .0080):
        h = math.sqrt(max(.0820 ** 2 - x * x, 0))
        out.append(hair(glass, [(x, z) for z in np.linspace(-h * .95, h * .95, 5)], .0014))
    out += [hair(glass, [(x, z) for x in np.linspace(-w, w, 5)], .0016) for z, w in ((.0300, .0760), (-.0340, .0740))]
    return out


def flasher(skin):
    """The small round one below it."""
    p = on(skin, FROM_FRONT)(.5180, .4090, .0030)
    look = (.05, 1, .02)
    out = [turned([(-.030, .0360), (.0090, .0360), (.0150, .0335), (.0150, .0300), (.0100, .0290)], 24, CHROME, p, look), dimmed(turned([(.0100, .0290), (.0200, .0275), (.0270, .0210), (.0300, .0110), (.0310, 0)], 24, AMBER, p, look), .70)]
    return out


def face(parts, skin):
    parts += both([collar(skin)] + headlamp() + flasher(skin))
    # The bright frame: from the bonnet's corners down the sides and along the foot.
    a, b = ([Vector(p) for p in smooth_line([Vector(q) for q in line], 3)] for line in (FRAME_OUT, FRAME_IN))
    rows = []
    for o, i in zip(a, b):
        back = nose(o.x, o.y, 0).y - on(skin, FROM_FRONT)(min(o.x + .002, .60), max(o.y, .20), 0).y
        rows.append([nose(*o, -max(back, 0) - .012), nose(*o, .0020), nose(*o.lerp(i, .18), .0060), nose(*o.lerp(i, .50), .0085), nose(*o.lerp(i, .82), .0060), nose(*i, .0010), nose(*i, -.020)])
    rows += [[Vector((-q.x, q.y, q.z)) for q in row] for row in rows[-2::-1]]
    frame = sheet(rows, CHROME, (0, -1, 0))
    finish(frame, 40)
    parts.append(frame)
    # The strip on the front edge of the bonnet.
    us = np.linspace(-.3660, .3660, 15)
    bar = sheet([[nose(u, z + rise(u), d) for z, d in ((.6085, -.0140), (.6085, .0005), (.6050, .0055), (.5960, .0085), (.5820, .0085), (.5720, .0060), (.5685, .0010), (.5685, -.025))] for u in us], CHROME, (0, -1, 0))
    finish(bar, 40)
    parts += [bar] + both([sheet([[nose(.3660, z + rise(.366), d) for z in (.5685, .5880, .6085)] for d in (-.020, .0030)], CHROME, (-1, 0, 0))])
    # Eleven slim dark bars before a black hollow; the uppermost ones leave room for the lever of the bonnet.
    for k in range(11):
        z = .3660 + .0194 * k
        x = min(float(np.interp(z, [p[1] for p in FRAME_IN[:5]][::-1], [p[0] for p in FRAME_IN[:5]][::-1])) if z > .423 else float(np.interp(z, [p[1] for p in FRAME_IN[4:8]][::-1], [p[0] for p in FRAME_IN[4:8]][::-1])), .444) + .003
        spans = [(-x, x)] if k != 9 else [(-x, -.036), (.036, x)]
        for x0, x1 in spans:
            slat = sheet([[nose(u, z + dz, d) for dz, d in ((.0062, -.0300), (.0058, -.0090), (.0040, -.0060), (-.0035, -.0056), (-.0052, -.0110), (-.0056, -.0300))] for u in np.linspace(x0, x1, 9 if len(spans) == 1 else 5)], TRIM, (0, -1, 0))
            finish(slat, 30)
            parts.append(slat)


def rise(u):
    """The bonnet's front edge is a little higher in the middle."""
    return -.0120 * (abs(u) / .366) ** 2


# --- Bumpers ---------------------------------------------------------------------------------

BEAM_F = [(.7050, 1.3400), (.7050, 1.3640), (.6980, 1.3970), (.6700, 1.4290), (.6000, 1.4550), (.4500, 1.4790), (.2200, 1.4970), (0, 1.5030)]
BEAM_B = [(.6960, -1.3520), (.6960, -1.3760), (.6900, -1.4100), (.6650, -1.4450), (.6000, -1.4750), (.4500, -1.5020), (.2200, -1.5230), (0, -1.5300)]
SECTION = [(.0215, .0300), (.0245, .0200), (.0238, .0110), (.0190, .0040), (.0110, .0006), (0, 0), (-.0110, .0006), (-.0190, .0040), (-.0238, .0110), (-.0245, .0200), (-.0215, .0300)]


def bumper(front, level=None):
    half, z = (BEAM_F, .2930) if front else (BEAM_B, .3770)
    if level:
        half, prof = [half[i] for i in ((0, 2, 3, 4, 5, 7) if level == "far" else (0, 3, 4, 7))], [SECTION[i] for i in ((1, 4, 6, 9) if level == "far" else (1, 5, 9))]
        return wrap(plan(half, 0), [(z + a, b) for a, b in prof], CHROME)
    path = plan(half, 3)

    def shape(p, i, n):
        """The ends are rounded off."""
        k = min(i, n - 1 - i) / 3
        k = math.sqrt(max(0, 1 - (1 - min(k, 1)) ** 2)) * .75 + .25
        return [(z + a * k, .0140 + (b - .0140) * k) for a, b in SECTION]
    o = wrap(path, shape, CHROME)
    finish(o, 40)
    return o


def bumpers(parts):
    parts += [bumper(True), bumper(False)]
    board = number_plate(Vector((0, 0, 0)), False, TRIM, PLATE, (.4900, .0950), label=PLATE_TEXT)
    board = board[:-1] + badges.marked(2)(lambda: [board[-1]])()
    for o in board:
        o.data.transform(Matrix.Translation((0, 1.4900, .2080)) @ Matrix.Rotation(-.085, 4, "X"))
    parts += board
    parts += both([box((.1500, 1.4700, .2350), (.0240, .0500, .0400), TIRE, .003, 1)])
    # Both bars are bolted to short irons.
    parts += both([box((.3000, 1.4350, .2860), (.0300, .0850, .0180), TIRE), box((.3000, -1.4580, .3700), (.0300, .0800, .0180), TIRE)])
    # What closes the view below: the engine with its gearbox, the two frames, and the silencer with its pipe on the left.
    parts += [box((0, 1.10, .250), (.62, .52, .16), TIRE, .03, 1), box((0, 1.02, .240), (1.08, .08, .06), TIRE, .02, 1), box((0, -1.02, .250), (1.04, .09, .07), TIRE, .02, 1), box((0, -1.02, .285), (.80, .46, .09), TIRE, .03, 1)]
    parts.append(tube([(-.1000, -1.3550, .2700), (-.3150, -1.3550, .2700)], .0420, STEEL, 14))
    pipe = [Vector(q) for q in ((-.2900, -1.3600, .2650), (-.3500, -1.3900, .2550), (-.3800, -1.4300, .2480), (-.3820, -1.4900, .2420))]
    parts += [badges.marked(1)(tube)(smooth_line(pipe, 2), .0150, STEEL, 12), turned([(.0010, .0145), (.0014, .0125), (.0008, 0)], 12, TIRE, pipe[-1], (pipe[-1] - pipe[-2]).normalized())]


# --- Inside ----------------------------------------------------------------------------------

def cushion(center, size, bevel, rot, stripe):
    """A cushion in beige cloth with a dark stripe along its middle. stripe: which side of it (a direction) one looks at."""
    o = box(center, size, CREAM, bevel, 3, rot=rot)
    band = box(center, (size[0] * .30, size[1] + (.003 if stripe == "y" else -.05), size[2] + (.003 if stripe == "z" else -.05)), SEAT, bevel * .8, 2, rot=rot)
    return [o, band]


def interior(parts):
    """Two slim seats without head restraints, a bench between the wheels, a black dashboard with an oval of dials in its middle above an open shelf, and a wheel whose one broad spoke spans its lower half."""
    x, y, z = SEAT_AT
    for u in (-x, x):
        parts += cushion((u, y + .045, z - .066), (.4700, .4600, .1150), .042, (.06, 0, 0), "z")
        parts += cushion((u, y - .215, z + .190), (.4500, .0950, .5000), .040, (.21, 0, 0), "y")
        parts.append(box((u, y + .040, z - .1300), (.3800, .3800, .0500), TIRE, .01, 1))
    parts += cushion((0, -.700, .4250), (1.1000, .4000, .1400), .045, (.05, 0, 0), "z")
    parts += cushion((0, -.905, .6550), (1.1000, .1050, .4400), .045, (.24, 0, 0), "y")
    parts.append(box((0, -1.060, .8450), (1.0200, .2800, .0200), CABIN, .004, 1))
    # The steering wheel lies flat, as in a van.
    at_ = Matrix.Translation((-x, y + .330, z + .330)) @ Matrix.Rotation(1.00, 4, "X")
    spoke = [Vector(p) for p in smooth_line([(-.1750, .0150, 0), (-.0900, .0420, 0), (0, .0520, 0), (.0900, .0420, 0), (.1750, .0150, 0)], 3)]
    low_ = [Vector(p) for p in smooth_line([(-.1760, -.0250, 0), (-.0900, -.0220, 0), (0, -.0300, 0), (.0900, -.0220, 0), (.1760, -.0250, 0)], 3)]
    bar = solid_of([[Vector((a.x, a.y, -.006)), Vector((a.x, a.y, .010)), Vector((b.x, b.y, .010)), Vector((b.x, b.y, -.006))] for a, b in zip(spoke, low_)], TRIM, 30)
    for p in [tube([(.186 * math.cos(a), .186 * math.sin(a), 0) for a in np.linspace(0, math.tau, 32, False)], .0100, TRIM, 8, True), bar, turned([(-.260, .030), (-.010, .036), (.004, .040), (.005, 0)], 16, TRIM, (0, 0, 0), (0, 0, 1))]:
        p.data.transform(at_)
        parts.append(p)
    # Dashboard: a painted rail below the screen, the black board that leans away, the padded shelf, the switches under it.
    parts += [box((0, .5600, .8300), (1.1000, .1300, .0260), PAINT, .010, 2), box((0, .5500, .7450), (1.1400, .0500, .1700), CABIN, .010, 1, rot=(-.10, 0, 0)), box((0, .4550, .6500), (1.1200, .2300, .0200), CABIN, .004, 1), tube([(-.5600, .3400, .6520), (.5600, .3400, .6520)], .0150, TRIM, 8),
              box((0, .3560, .6080), (.2300, .0500, .0450), RIM, .012, 2), box((0, .3290, .6080), (.1700, .0040, .0260), TRIM, .002, 1), box((0, .4000, .5100), (.2300, .1600, .1400), TRIM, .012, 1)]
    dial = lambda a, r0, r1, m, d, cx=0: turned([(d, r0), (d + .002, r1), (d + .001, 0)], 24, m, (cx, .5180, .7550), (0, -1, .12))
    oval = turned([(-.060, .0820), (.0060, .0820), (.0100, .0760), (.0060, 0)], 32, RIM, (0, 0, 0), (0, -1, .12))
    for v in oval.data.vertices:
        v.co.x *= 1.85
    oval.data.transform(Matrix.Translation((0, .5200, .7550)))
    parts += [oval, dial(0, .0680, .0660, CHROME, .0100), dial(0, .0610, .0600, INK, .0125), dial(0, .0320, .0310, INK, .0100, .1090), dial(0, .0320, .0310, INK, .0100, -.1090)]
    for s in SIDES:
        parts += [turned([(-.040, .0460), (.0260, .0440), (.0300, .0380), (.0200, .0340), (.0190, 0)], 16, TRIM, (s * .4850, .5100, .7250), (0, -1, .05))]
    parts += [box((0, -.0400, .2800), (1.1800, 1.1800, .0200), CABIN), box((0, .1000, .3050), (.1700, .9000, .0500), CABIN, .02, 1), tube([(0, .2200, .3200), (0, .1700, .5000)], .0070, CHROME, 8), turned([(-.022, .016), (-.010, .022), (.010, .021), (.016, 0)], 12, TRIM, (0, .1700, .5050), (0, -.24, 1)), tube([(0, -.1600, .3300), (0, -.0200, .3900)], .0110, TRIM, 8)]
    CAR.beside_wheels(parts)
    parts += looking_glass(.330, 1.155, (0, 1.230))


def wheel():
    """The plain steel wheel of ten inches in its silver paint, with a small bright cap over the nuts."""
    t = .0725
    tire = [(.0580, .1440), (t, .1720), (.0710, .1980), (.0600, .2240), (.0430, .2370), (.0240, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[:0:-1]] + [(.003 - tire[0][0], tire[0][1] - .006)])], 28),
             spin([(.0600, 0, None), (.0585, .0280, CHROME), (.0540, .0500, CHROME), (.0465, .0660, CHROME), (.0420, .0735, CHROME), (.0438, .0800, CHROME), (.0425, .0880, CHROME), (.0340, .0915, CHROME)], 26),
             spin([(.0350, .0860, None), (.0340, .0970, STEEL), (.0120, .1030, STEEL), (.0100, .1160, STEEL), (.0330, .1220, STEEL), (.0440, .1290, STEEL), (.0560, .1360, STEEL), (.0620, .1415, STEEL), (.0610, .1480, STEEL), (-.0520, .1490, TRIM), (-.0520, 0, TRIM)], 28)]
    for o in parts:
        finish(o, 36)
    return join("wheel", parts)


# --- From afar -------------------------------------------------------------------------------

def disc(x, z, r, n):
    return [(x + r * math.cos(i * math.tau / n), z + r * math.sin(i * math.tau / n)) for i in range(n)]


def traffic(level):
    far = level == "far"
    stations = [REAR, -1.4300, -1.3800, -1.310, -1.075, -1.000, -.90, .25, .44, 1.00, 1.27, 1.385, 1.430, FRONT] if far else [REAR, -1.430, -1.350, -1.30, -1.06, -.95, .30, .95, 1.25, 1.41, FRONT]
    parts, hull = CAR.light(level, stations)
    blacken(hull, lambda c, n, z: c.z < SILL(c.y) - .012 and c.y < 1.25)
    parts.append(decal(hull, FROM_FRONT, mirror_x([(0, .600), (.380, .588), (.455, .465), (.460, .425), (.435, .360), (.400, .341), (0, .332)]), CHROME, .010))
    parts.append(decal(hull, FROM_FRONT, mirror_x([(0, .572), (.375, .568), (.435, .455), (.440, .420), (.415, .368), (.390, .352), (0, .348)]), TRIM, .016))
    n = 9 if far else 6
    at_ = LAMP_AT + Vector((0, .010, 0))
    right = [turned([(-.045, .1040), (0, .1020)], n, CHROME, at_, (0, 1, 0)), turned([(0, .1020), (.0040, .0900)], n, CHROME, at_, (0, 1, 0)), turned([(.0040, .0900), (.016, 0)], n, LAMP, at_, (0, 1, 0))]
    for v0, v1, m in ((.71, .98, AMBER), (.45, .71, TAIL), (.21, .45, PRESSED), (.02, .21, TAIL)) if far else ((.71, .98, AMBER), (.02, .71, TAIL)):
        right.append(dimmed(sheet([[on_lamp(u, v, .006) for v in (v0, v1)] for u in (.03, .97)], m, LAMP_LOOK), .55))
    if far:
        right.append(dimmed(turned([(.004, .0330), (.022, .0200), (.026, 0)], 6, AMBER, (.5180, 1.4000, .4090), (0, 1, 0)), .6))
        right.append(sheet([[on_lamp(u, v, .003) for v in (-.02, 1.02)] for u in (-.03, 1.03)], CHROME, LAMP_LOOK))
        parts.append(box((-.735, .490, .895), (.130, .045, .090), CHROME))
        parts.append(box((0, -1.4610, .6800), (.250, .050, .046), PAINT))
    parts += both(right)
    return [o for o in parts if o] + [bumper(True, level), bumper(False, level), box((0, 1.490, .208), (.49, .012, .095), TRIM), box((0, -1.480, .548), (.50, .012, .105), TRIM, rot=(-.12, 0, 0))]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    parts += both(sides(skin)) + mirror(skin) + filler(skin) + lid(skin, skin) + [gutter()]
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    inside_ = sum(p.area for o in parts for p in o.data.polygons if o.data.materials[p.material_index].name == mat(CABIN).name)
    print("CABIN", round(inside_, 2))
    return done(parts, panes, wheel())


def bright(p):
    """Below the gutter, beside the flanges and around the lamps the paint sees more sky than the baked shade says."""
    if p.y > 1.30 and p.z > .30 and abs(p.x) > .36:
        return .55
    if p.y < -1.38 and p.z > .42:
        return .55
    if 1.16 < p.z < 1.24:
        return .60
    if abs(p.x) > .50 and p.z > .45:
        return .50
    return 0


if __name__ == "__main__":
    run(Spec("mini", AXLE, RADIUS, .145, TRACK, .170, lambda p: True, lift=.014, far_only=traffic, disc=STEEL, far_glass=False, bright=bright), build)
