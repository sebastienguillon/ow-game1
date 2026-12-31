"""Mid-engined flat-twelve coupe with strakes along its doors: a European car as it stood in Paris in October 1984, with one mirror high on its pillar and wheels with a single
nut. Its lamps rise at night. Run as in carkit.py.

Measured in ten photos whose cameras were solved together. What makes the shape: a low nose in one piece with its bumper; doors that sink in towards the rear behind five blades,
to an opening for the radiators in the wing; a body that grows wider all the way to the rear wheels; two buttresses that run down from the roof to the tail beside a sunken window;
and a flat tail with slats across all of its lamps. The pressing is one skin. Spoiler, blades, slats and rear bumper are parts of their own, as on the real car.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from coachwork import *
from grand_touring import cockpit, loft
from popup import PopUp, panel

AXLE, TRACK, RADIUS = 1.275, (.759, .830), .324
FRONT, REAR = 2.304, -2.045
# The photos were measured with the hubs at these heights, in front and at the rear. In the game both stand at RADIUS: `settled` lowers the body onto its wheels.
HUBS = (.316, .333)
PLATE_TEXT = "6817 XG 75"

# --- The shape ---------------------------------------------------------------------------------
# All lines are written down where they really are. `placed` works out which station of the mesh gets there once both ends and the windscreen have bent it.
# From above, both ends are bowed: how far a point lies behind the middle of the nose, or ahead of that of the tail. Beyond the corner the stations bend no more than the flank allows.
NOSE = Curve((0, 0), (.15, .004), (.30, .017), (.45, .038), (.55, .056), (.615, .076), (.65, .0855), (.676, .0965), (.686, .1030), (.6985, .1140), (.709, .1250), (.72, .131), (.74, .136), (.80, .140), (.95, .143))
STERN = Curve((0, 0), (.40, .001), (.55, .003), (.64, .0075), (.70, .0190), (.76, .036), (.80, .0485), (.84, .062), (.87, .073), (.893, .083), (.912, .094), (.925, .1045), (.935, .110), (.95, .116))
LEAN = Curve((.25, .012), (.297, .012), (.36, .012), (.405, .012), (.442, .014), (.486, 0), (.60, 0))     # the nose in the middle, seen from the side
# The lamps lie behind two lips that run around the nose, above and below them: how far those stand out.
LIPS = Curve((.297, .007), (.305, .0125), (.312, .0145), (.3195, .0145), (.3225, 0), (.4390, 0), (.4415, .0145), (.465, .019), (.4866, .0225), (.4935, .0235), (.5035, .019), (.5115, .012), (.520, .003), (.5235, 0))
CUT_BACK = Curve((.17, .400), (.20, .330), (.232, .260), (.25, .215), (.274, .180), (.333, .115), (.37, .050), (.385, .030), (.42, 0))    # the tail below the bumper


def ends(x, y, z):
    """Bow and rake of nose and tail."""
    a = abs(x)
    if y > 1.75:
        f = smooth(1.75, FRONT, y)
        out, c = (LIPS(z) + LEAN(z) - .013) * f ** 6, smooth(.58, .70, a)         # a lip stands out square to the outline, around the corner too
        y += -NOSE(a - .66 * out * c) * f + .013 * f ** 6 + out * (1 - .25 * c)
    elif y < -1.50:
        y += (STERN(a) + .010 * smooth(.770, .835, z)) * smooth(-1.60, REAR, y) + CUT_BACK(z) * (-1.50 - y) / (-1.50 - REAR)
    return x, y, z


SCREEN = Windscreen(head=(.541, .223, 1.077, .020, .033), foot=(.723, .816, .793, .333, -.015), joint=(.728, .838, .795, .333, .027), pillar=((.762, .768), (.585, 1.077)),
                    seal=.018, round=(.018, .030), tight=.010, level=(.70, .79), back=.36, ahead=.20, curl=.87, reach=1.02)


def bent(x, y, z):
    return ends(*SCREEN.warp(x, y, z))


def placed(line, warp, n=1500):
    """A line (y, x, z), given where it really is, as half width and height over the stations."""
    ys, xs, zs = zip(*line)
    pts = sorted(zip(ys, xs, zs))
    cx, cz = Curve(*[(p[0], p[1]) for p in pts]), Curve(*[(p[0], p[2]) for p in pts])
    out = []
    for t in np.linspace(REAR - .02, FRONT + .03, n):
        x, z = cx(t), cz(t)
        lo, hi = t - .6, t + .6
        for _ in range(26):
            mid = (lo + hi) / 2
            if warp(x, mid, z)[1] < t:
                lo = mid
            else:
                hi = mid
        out.append((lo, x, z))
    s = np.maximum.accumulate(np.array([p[0] for p in out]))
    x, z = np.array([p[1] for p in out]), np.array([p[2] for p in out])
    return (lambda y: float(np.interp(y, s, x))), (lambda y: float(np.interp(y, s, z)))


BOTTOM = [(-2.02, .895, .229), (-1.8, .9, .229), (-1.684, .908, .229), (-1.3, .94, .244), (-.897, .962, .247), (-.55, .957, .2435), (-.27, .943, .241), (.2, .925, .234), (.55, .908, .23),
          (.86, .89, .227), (.935, .879, .228), (1.1, .878, .24), (1.5, .868, .294), (1.632, .856, .299), (1.85, .818, .302), (2, .785, .3), (2.08, .765, .299), (2.1, .7575, .298),
          (2.14, .736, .297), (2.18, .7125, .297), (2.2025, .6975, .297), (2.222, .682, .297)]
LOW = [(-2.02, .895, .345), (-1.972, .93, .35), (-1.93, .941, .355), (-1.9, .942, .357), (-1.8, .945, .36), (-1.68, .95, .36), (-1.28, .976, .36), (-.9, .979, .36), (-.725, .976, .36),
       (-.57, .969, .36), (-.27, .9495, .36), (.2, .93, .36), (.55, .915, .36), (.85, .904, .36), (.95, .898, .36), (1.25, .891, .365), (1.632, .864, .37), (1.85, .824, .38), (2, .788, .404),
       (2.047, .7795, .405), (2.095, .7645, .405), (2.131, .747, .405), (2.16, .729, .405), (2.189, .708, .405), (2.2025, .6985, .405), (2.222, .682, .405)]
BELLY = [(-2.02, .898, .475), (-1.985, .924, .475), (-1.972, .933, .475), (-1.952, .942, .475), (-1.93, .947, .475), (-1.9, .949, .475), (-1.8, .952, .475), (-1.65, .96, .48), (-1.28, .981, .5),
         (-.9, .982, .47), (-.725, .978, .46), (-.57, .971, .455), (-.27, .9495, .455), (.2, .931, .455), (.55, .917, .455), (.85, .906, .455), (.95, .907, .455), (1.25, .9, .465),
         (1.45, .889, .46), (1.632, .869, .448), (1.86, .822, .447), (2, .796, .445), (2.05, .783, .4445), (2.1, .765, .444), (2.13, .7495, .443), (2.16, .7305, .442), (2.19, .71, .442),
         (2.206, .6985, .442), (2.225, .683, .442)]
CREASE = [(-2.02, .9, .602), (-1.985, .925, .602), (-1.972, .934, .602), (-1.952, .943, .602), (-1.93, .948, .602), (-1.9, .95, .602), (-1.75, .957, .65), (-1.5, .97, .698), (-1.276, .98, .722),
          (-.9, .977, .69), (-.72, .97, .665), (-.5, .958, .64), (-.27, .9465, .621), (-.161, .943, .616), (.053, .933, .597), (.375, .922, .575), (.645, .914, .555), (.829, .907, .531),
          (.95, .909, .522), (1.1, .907, .53), (1.29, .899, .54), (1.45, .889, .525), (1.6, .873, .495), (1.7, .85, .487), (1.8, .835, .48), (1.9, .82, .475), (2, .802, .47), (2.05, .789, .468),
          (2.1, .77, .466), (2.13, .7495, .465), (2.16, .7275, .465), (2.19, .7045, .464), (2.198, .6985, .464), (2.215, .686, .464)]
OUTER = [(-2.02, .875, .768), (-1.985, .880, .767), (-1.965, .892, .766), (-1.951, .912, .765), (-1.938, .925, .763), (-1.92, .9315, .761), (-1.9, .934, .76), (-1.75, .943, .775), (-1.51, .955, .79),
         (-1.276, .966, .79), (-1.1, .967, .782), (-.88, .96, .757), (-.71, .953, .735), (-.48, .947, .698), (-.27, .941, .661), (.06, .93, .628), (.3, .923, .6), (.55, .916, .576),
         (.85, .907, .555), (.95, .9085, .553), (1, .907, .564), (1.1, .905, .576), (1.2, .902, .598), (1.29, .8965, .612), (1.4, .89, .594), (1.5, .8825, .566), (1.6, .87, .531),
         (1.7, .852, .516), (1.8, .838, .507), (1.9, .824, .502), (2, .806, .497), (2.05, .793, .494), (2.1, .772, .49), (2.13, .751, .487), (2.16, .7265, .485), (2.19, .702, .4835),
         (2.21, .685, .483)]
SHOULDER = [(-2.02, .850, .826), (-1.985, .856, .827), (-1.963, .866, .827), (-1.950, .884, .828), (-1.938, .896, .829), (-1.92, .905, .829), (-1.9, .909, .829), (-1.75, .918, .834),
            (-1.51, .933, .836), (-1.38, .94, .834), (-1.12, .946, .815), (-.88, .942, .788), (-.71, .939, .767), (-.56, .936, .747), (-.48, .935, .731), (-.27, .932, .694), (.06, .924, .653),
            (.3, .918, .622), (.55, .912, .595), (.85, .904, .571), (.9, .905, .5725), (.95, .904, .579), (1, .9025, .592), (1.1, .9005, .613), (1.2, .898, .646), (1.29, .892, .664),
            (1.4, .886, .638), (1.5, .879, .598), (1.6, .866, .564), (1.7, .846, .545), (1.8, .83, .534), (1.9, .816, .527), (2, .798, .519), (2.05, .785, .516), (2.1, .765, .508),
            (2.13, .745, .499), (2.16, .7225, .492), (2.19, .7015, .4843), (2.21, .6846, .484)]
VALLEY = [(-2.02, .830, .8405), (-1.985, .838, .8415), (-1.96, .850, .842), (-1.945, .862, .8425), (-1.93, .870, .843), (-1.9, .877, .8445), (-1.75, .88, .8465), (-1.51, .885, .8535), (-1.38, .89, .8535), (-1.12, .895, .841), (-.88, .88, .825),
          (-.71, .836, .816), (-.62, .816, .793), (-.47, .825, .762), (-.28, .835, .705), (-.16, .841, .681), (.06, .853, .657), (.27, .864, .628), (.57, .879, .5985), (.85, .893, .577),
          (.9, .8955, .59), (.95, .8965, .605), (1, .8965, .622), (1.1, .895, .642), (1.2, .892, .672), (1.29, .886, .6865), (1.4, .88, .663), (1.5, .871, .632), (1.6, .857, .606),
          (1.7, .836, .587), (1.8, .818, .571), (1.9, .804, .56), (2, .786, .546), (2.05, .772, .539), (2.1, .7525, .527), (2.13, .7345, .513), (2.16, .716, .5), (2.19, .7005, .4852),
          (2.21, .6843, .485)]
# The foot of the windows; behind them the joint between wing and buttress, ahead of them the joint of the bonnet.
FOOT = [(-2.036, .639, .8405), (-1.9, .641, .842), (-1.8, .643, .846), (-1.7, .648, .856), (-1.6, .657, .862), (-1.5, .661, .867), (-1.4, .67, .871), (-1.3, .68, .873), (-1.2, .685, .873),
        (-1.1, .69, .872), (-1, .703, .87), (-.9, .721, .866), (-.8, .735, .858), (-.745, .742, .85), (-.552, .755, .823), (-.387, .763, .804), (-.277, .767, .797), (-.112, .769, .787),
        (.052, .77, .779), (.381, .77, .766), (.6, .767, .766), (.785, .761, .767), (1, .752, .766), (1.1, .7505, .765), (1.2, .7495, .76), (1.3, .7475, .754), (1.4, .746, .742),
        (1.5, .743, .727), (1.6, .738, .709), (1.7, .731, .686), (1.8, .725, .66), (1.9, .718, .628), (2, .712, .593), (2.1, .7075, .544), (2.13, .706, .5265), (2.16, .7045, .507),
        (2.19, .6985, .4865), (2.21, .684, .486)]

CORNER = .6985      # half width where the flank ends and the nose begins


def lipped(line, level=None):
    """A line of the flank, moved out where a lip runs around the corner of the nose; it dies out towards the wheel. level: its height there. It ends on the outline of the nose."""
    pts = sorted(line)
    end = pts[-1][2]
    pts = [p for p in pts if p[0] < 2.1 or p[1] > CORNER + .004]
    pts.append((ends(CORNER, FRONT, .405)[1], CORNER, end))
    out = []
    for i, (y, x, z) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        if level is not None:
            z += (level(y) - z) * smooth(1.62, 1.86, y)
        h = level(FRONT) if level else z
        most = max(LIPS(h) + LEAN(h) - .013, 0) if level or z < .4 else .0100 * (1 - smooth(.495, .550, z))
        away = Vector((b[1] - a[1], -(b[0] - a[0]))).normalized() * -most * smooth(1.86, 2.19, y) if y > 1.86 else Vector((0, 0))
        out.append((y + away.x, x + away.y, z))
    y, x, z = out[-1]
    out[-1] = (ends(x, FRONT, z)[1], x, z)
    return out


def between_lines(a, b, t):
    ya, yb = [Curve(*sorted((p[0], p[i]) for p in a)) for i in (1, 2)], [Curve(*sorted((p[0], p[i]) for p in b)) for i in (1, 2)]
    return [(p[0], ya[0](p[0]) + (yb[0](p[0]) - ya[0](p[0])) * t, ya[1](p[0]) + (yb[1](p[0]) - ya[1](p[0])) * t) for p in b]


# The lips' inner edges are sharp in front and grow softer towards the wheel.
UNDER_LIP = lipped(between_lines(BOTTOM, LOW, .3), Curve((1.8, .3145), (2, .317), (2.1, .3185), (2.2, .3195), (FRONT, .3195)))
BOTTOM, LOW, BELLY, CREASE = lipped(BOTTOM), lipped(LOW, Curve((1.8, .356), (1.9, .347), (2, .337), (2.1, .329), (2.2, .3225), (FRONT, .3225))), lipped(BELLY, Curve((1.8, .438), (2, .4335), (2.1, .4360), (2.2, .4390), (FRONT, .4390))), lipped(CREASE, Curve((1.8, .465), (1.9, .455), (2, .4480), (2.1, .4445), (2.2, .4415), (FRONT, .4415)))
OUTER, SHOULDER, VALLEY, FOOT = [lipped(line) for line in (OUTER, SHOULDER, VALLEY, FOOT)]

# The edge of the roof, and behind it the outer edge of the black strips on the buttresses.
EDGE = [(-2.036, .612, .8412), (-1.90, .616, .8430), (-1.845, .622, .848), (-1.80, .623, .856), (-1.65, .614, .8885), (-1.50, .603, .9225), (-1.35, .591, .9555), (-1.20, .578, .989), (-1.05, .564, 1.0215), (-.90, .551, 1.055), (-.80, .543, 1.074), (-.70, .540, 1.0935), (-.50, .545, 1.109), (-.30, .550, 1.116), (-.10, .557, 1.1155),
        (0, .565, 1.1105), (.10, .573, 1.097), (.20, .585, 1.0745), (.30, .610, 1.035), (.40, .640, .988), (.50, .673, .935), (.60, .700, .880), (.70, .738, .817), (.785, .757, .771)] + [(y, x - .006 + .004 * smooth(1.95, 2.15, y), z + .004 - .0032 * smooth(1.95, 2.15, y)) for y, x, z in FOOT if y > .9]


ROOF = Curve((-.90, 1.1075), (-.866, 1.1135), (-.80, 1.1215), (-.70, 1.1315), (-.60, 1.143), (-.50, 1.152), (-.36, 1.160), (-.20, 1.1625), (-.10, 1.1605), (0, 1.154), (.08, 1.1455), (.13, 1.138), (.18, 1.129), (.243, 1.110), (.40, 1.055))
HOOD = Curve((1.00, .822), (1.15, .822), (1.175, .819), (1.22, .804), (1.266, .789), (1.32, .771), (1.50, .746), (1.70, .709), (1.941, .653), (2.141, .578), (2.25, .5225), (2.2725, .5180), (2.287, .5115), (2.296, .5035), (2.301, .4935), (FRONT, .4866))
DECK = Curve((REAR, .8405), (-1.84, .8425), (-1.82, .843), (-1.55, .868), (-1.20, .890), (-.83, .911))
STRIP_X = Curve((REAR, .586), (-1.86, .586), (-1.80, .580), (-1.65, .567), (-1.50, .555), (-1.35, .544), (-1.20, .531), (-1.05, .519), (-.90, .510))
STRIP_Z = Curve((REAR, .8408), (-1.87, .8430), (-1.84, .847), (-1.80, .8585), (-1.65, .8965), (-1.50, .9315), (-1.35, .9665), (-1.20, 1.0005), (-1.05, 1.0325), (-.90, 1.060), (-.86, 1.066))
WALL = Curve((-1.863, .535), (-1.50, .535), (-1.20, .524), (-.90, .504))      # where the inner walls of the buttresses stand
CUT = -.866            # the rear edge of the roof

EDGE_LINE = Curve(*sorted((y, z) for y, x, z in EDGE if y < .8))
FLANK = [placed(line, bent) for line in (BOTTOM, UNDER_LIP, LOW, BELLY, CREASE, OUTER, SHOULDER, VALLEY)]
FOOT_AT, EDGE_AT = placed(FOOT, bent), placed(EDGE, bent)
FOOT_TOP, EDGE_TOP = placed(FOOT, ends), placed(EDGE, ends)        # the same without the bend of the windscreen, for `top`

# How the metal curves between valley and window: its height at a quarter, a half and three quarters of the way out, as a share.
CURVED = [Curve((-1.0, .10), (-.62, .20), (-.27, .20), (.30, .12), (.83, .027), (.95, .05), (1.10, .11), (1.40, .14), (1.60, .11), (2.05, .06), (2.13, .10)),
          Curve((-1.0, .30), (-.62, .44), (-.27, .44), (.30, .32), (.83, .18), (.95, .24), (1.10, .34), (1.35, .36), (1.60, .30), (2.05, .23), (2.13, .28)),
          Curve((-1.0, .60), (-.62, .72), (-.27, .715), (.30, .63), (.83, .53), (.95, .565), (1.10, .62), (1.35, .62), (1.60, .58), (2.05, .53), (2.13, .57))]


def share(k):
    """A line between the foot of the window (k = 0: a quarter of the way out) and the valley."""
    (fx, fz), (vx, vz) = FOOT_AT, FLANK[-1]
    return (lambda y: fx(y) + (vx(y) - fx(y)) * (k + 1) / 4), (lambda y: fz(y) + (vz(y) - fz(y)) * CURVED[k](y))


def slope(t):
    (fx, fz), (ex, ez) = FOOT_AT, EDGE_AT
    return (lambda y: fx(y) + (ex(y) - fx(y)) * t), (lambda y: fz(y) + (ez(y) - fz(y)) * t)


ALL = FLANK + [share(2), share(1), share(0), FOOT_AT, slope(.33), slope(.67), EDGE_AT]
KEPT = {}


def heights(y):
    """The heights of all lines at a station. Where they run together they keep their order."""
    if y not in KEPT:
        zs = [z(y) for _, z in ALL]
        for i in range(len(zs) - 2, -1, -1):
            zs[i] = min(zs[i], zs[i + 1] - .0008)
        KEPT[y] = zs
    return KEPT[y]


ROWS = [1, 1, 1, 2, 2, 1, 2, 4, 2, 1, 1, 1, 1, 1, 1]
CREASED, FINE = (11, 14), (1, 2, 5, 8, 10, 12)
LINES = [Line((lambda y, i=i: heights(y)[i]), ALL[i][0], ROWS[i], i in CREASED, i in FINE) for i in range(len(ALL))]
LINES.append(Line(lambda y: heights(y)[-1] + .10, lambda y: ALL[-1][0](y) - .07, 1))


def roof(a, y):
    x, z = EDGE_TOP[0](y), EDGE_TOP[1](y)
    rolled = .010 * (1 - math.sqrt(max(1 - max((CUT + .011 - y) / .011, 0) ** 2, 0)))
    return ROOF(y) - (ROOF(y) - z) * (a / x) ** 4 - rolled * (1 - smooth(.85, .97, a / x))


def bonnet(a, y):
    """Its middle is raised between two creases, from the corners of the vent to the lamps."""
    x, z, mid = FOOT_TOP[0](y), FOOT_TOP[1](y), HOOD(y)
    if y > 2.247:
        return mid + (z - mid) * smooth(.88, 1, a / x) ** 1.5
    k = .365 + .02 * smooth(1.3, 1.95, y)
    flat = 1 - smooth(1.95, 2.24, y)
    rise = mid - .009 * flat * min(a / k, 1) ** 2
    if a <= k:
        return rise
    return z + (rise - z) * (1 - ((a - k) / (x - k)) ** (1.7 + .4 * smooth(2.0, 2.2, y)))


def behind_roof(a, y):
    x, z = EDGE_TOP[0](y), EDGE_TOP[1](y)
    floor, inner, top_ = DECK(y), STRIP_X(y), STRIP_Z(y)
    wall = WALL(y)
    if y < -1.875 or a < wall:
        return floor
    if a < inner:
        return floor + (top_ - floor) * (a - wall) / (inner - wall)
    return top_ + (z - top_) * (a - inner) / (x - inner)


def top(x, y):
    """y: along the stations, without the bend of the windscreen."""
    a = abs(x)
    if y < CUT:
        return EDGE_TOP[1](y) + .30 if a > EDGE_TOP[0](y) - .0004 else behind_roof(a, y)
    if y < .60:
        return EDGE_TOP[1](y) + .30 if a > EDGE_TOP[0](y) - .0004 and y < .15 else roof(a, y)
    return FOOT_TOP[1](y) + .30 if a > FOOT_TOP[0](y) - .0004 and y > 1.0 else bonnet(a, y)


def corner(y):
    return .004 if y < CUT + .002 else .004 + .010 * smooth(CUT + .002, -.70, y) * (1 - smooth(.95, 1.10, y))


def columns(y):
    """Where the columns of the top lie: along the strips and walls of the buttresses, and along the crease of the bonnet."""
    xt = LINES[-2].x(y) - corner(y)
    even = [xt * k for k in (1, .985, .955, .91, .85, .77, .67, .55, .42, .28, .14, 0)]
    if y < 0:
        inner, wall = STRIP_X(y), WALL(y)
        own = [xt, (xt + inner) / 2, inner + .003, inner, inner - (inner - wall) * .33, inner - (inner - wall) * .67, wall, wall * .82, wall * .6, wall * .4, wall * .2, 0]
        k = smooth(-.80, CUT, y)
    else:
        c = .365 + .02 * smooth(1.3, 1.95, y)
        own = [xt, xt - (xt - c) * .08, xt - (xt - c) * .22, xt - (xt - c) * .40, xt - (xt - c) * .60, xt - (xt - c) * .80, c + .012, c, c * .75, c * .5, c * .25, 0]
        k = smooth(.95, 1.25, y) * (1 - smooth(2.195, 2.285, y))
    return [1 - (e + (o - e) * k) / xt for e, o in zip(even, own)]


STATIONS = [REAR, -2.030, -2.015, -2.0, -1.985, -1.97, -1.95, -1.925, -1.90, -1.882, -1.870, -1.855, -1.840, -1.82, -1.80, *np.linspace(-1.76, -.92, 20), -.895, -.880, CUT - .008, CUT, CUT + .0015, CUT + .005, CUT + .011, -.845, -.81, -.77, -.72, *np.linspace(-.66, .18, 16),
            *np.linspace(1.18, 1.26, 5), 1.275, 1.295, 1.32, 1.35, *np.linspace(1.40, 2.10, 17), 2.13, 2.155, 2.180, 2.205, 2.225, 2.24, 2.25, 2.262, 2.2725, 2.281, 2.287, 2.292, 2.296, 2.299, 2.301, FRONT]
COACH = Coach(STATIONS, LINES, top, corner, columns, ends, .00005, .003, screen=SCREEN)
COACH.few = {"far": [0, .11, .55, 1], "tiny": [0, .12, 1]}
COACH.cols = {None: ([.2, .4, .6, .78, .88, .93, .965, .985, 1], [.2, .4, .56, .70, .80, .88, .94, .975, 1]), "far": ([.6, .9, 1], [.5, .88, 1]), "tiny": 0}
COACH.valley = "level"

# --- Outlines ----------------------------------------------------------------------------------
ARCH_F = [(1.637, .10), (1.635, .309), (1.630, .394), (1.614, .481), (1.552, .569), (1.480, .628), (1.414, .665), (1.349, .681), (1.284, .685), (1.208, .680), (1.133, .658), (1.068, .620), (1.014, .568), (.972, .503), (.945, .427), (.932, .351), (.926, .231), (.924, .10)]
ARCH_B = [(-.892, .10), (-.892, .244), (-.894, .346), (-.904, .420), (-.922, .484), (-.960, .559), (-1.013, .618), (-1.077, .671), (-1.151, .705), (-1.225, .719), (-1.284, .721), (-1.342, .714), (-1.417, .695), (-1.492, .664), (-1.557, .619), (-1.612, .556), (-1.651, .481), (-1.671, .416), (-1.680, .340), (-1.684, .229), (-1.685, .10)]


# Side view (y, z). The black frame of the windows, and the glass in it: the quarter light and the door's window are one pane behind a bar.
FRAME = [(.778, .765), (.381, .763), (.052, .776), (-.112, .783), (-.277, .792), (-.387, .801), (-.552, .820), (-.745, .841), (-.741, .900), (-.733, 1.000), (-.721, 1.086)]
DOOR_GLASS = [(.665, .788, .006), (.655, .803, .010), (.531, .888, .06), (.414, .940, .06), (.277, 1.000, .06), (.145, 1.044, .05), (.010, 1.066, .05), (-.118, 1.071, .05), (-.328, 1.072, .012), (-.256, .812, .010), (.052, .794, .10)]
REAR_GLASS = [(-.418, 1.073, .010), (-.679, 1.066, .010), (-.695, .854, .010), (-.333, .828, .010)]
# The hollow in the door behind the blades, and the opening in the wing that it leads to.
DOOR = [(.700, .543), (.645, .555), (.375, .575), (.053, .597), (-.161, .616), (-.264, .621), (-.264, .292), (.054, .281), (.376, .276), (.700, .274)]
INTAKE = [(-.258, .630), (-.396, .642), (-.524, .655), (-.577, .655), (-.604, .639), (-.617, .613), (-.598, .538), (-.577, .474), (-.560, .410), (-.534, .351), (-.502, .319), (-.459, .306), (-.374, .295), (-.258, .289)]
INTAKE_DEEP = [(-.404, .643), *INTAKE[2:12], (-.404, .299)]
# From in front (x, z): the mouth for the lamps and the grille.
MOUTH = mirror_x([(0, .4413, .5), (.60, .4413, .3), (.7015, .4410, .005), (.697, .390, .1), (.690, .360, .03), (.672, .335, .02), (.650, .325, .02), (.620, .3195, .05), (0, .3155, .5)])
# From above (x, y): the opening over the engine, the strips on the buttresses, and from behind the sunken window (x, z), whose glass leans.
DECK_HOLE = mirror_x([(0, -.905), (.498, -.905), (.518, -1.20), (.529, -1.50), (.529, -1.780), (.523, -1.822), (.500, -1.843), (.402, -1.851), (.268, -1.866), (0, -1.872)])
STRIP = [(.5450, -.892), (.5405, -.880), (.5310, -.874), (.5220, -.876), (.5155, -.884), (.5140, -.896), (.5850, -1.8204), (.6190, -1.8153)]
BACK = [(.511, .9145), (.4355, 1.0556)]


def back_glass(x, z, d=0.0):
    """A place on the glass of the rear window, or d ahead of it."""
    return Vector((x, -.830 + (z - .9115) * .784 + .010 * (1 - (x / .5) ** 2) + d, z))


def screen_outline(e):
    """The windscreen seen from above, `e` inside the outer edge of its seal: it lies so flat that the bonnet hides its foot from in front."""
    (xu, yu, *_), (xl, yl, *_) = SCREEN.lines[:2]
    side = lambda x: x - e * 1.05
    up = [(t * side(xu + e * .27), SCREEN.y(0, t * xu) + e * .90) for t in (0, .3, .6, .85, 1)]
    low = [(t * side(xl - e * .27), SCREEN.y(1, t * xl) - e * .90) for t in (1, .93, .85, .6, .3, 0)]
    return mirror_x([(*up[0], .5), *[(*p, .3) for p in up[1:-1]], (*up[-1], .030), (*low[0], .016), *[(*p, .3) for p in low[1:-1]], (*low[-1], .5)])


def wider(path, by=.014):
    """The opening of an arch, cut larger than the lip that is laid around it."""
    pts = [Vector(p) for p in path[1:-1]]
    out = []
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out.append(tuple(p + Vector((t.y, -t.x)).normalized() * by))
    return out


def room():
    """The cabin. Its walls stand far in beside the hollows of the doors."""
    o = COACH.room(-.690, 1.060, .150, wall=.040, lid=.026, close=True, bowed=True)
    for v in o.data.vertices:
        most = .700 + .4 * smooth(.690, .775, v.co.z) + .25 * smooth(.45, .70, v.co.y)
        v.co.x = max(-most, min(most, v.co.x))
    cut(o, wheel_houses([(ARCH_F[0][0], .10)] + wider(ARCH_F) + [(ARCH_F[-1][0], .10)], .56, CABIN))
    return o


def niche():
    """The hollow between the buttresses, from the edge of the roof forward to the rear window, with painted walls that swing out to the rear."""
    def ring(y, half):
        return [Vector((x, y(z) if callable(y) else y, z)) for x, z in half + [(-x, z) for x, z in half[::-1]]]
    n = 5
    outer = [Vector(p) for p in ((.5045, .9125), (.5065, .960), (.5090, 1.020), (.5070, 1.046), (.4820, 1.0650), (.4300, 1.0820), (.30, 1.0960), (.15, 1.1010))]
    inner = [Vector(p) for p in ((.5000, .9125), (.4920, .960), (.4640, 1.020), (.4540, 1.043), (.4440, 1.0550), (.4100, 1.0660), (.30, 1.0770), (.15, 1.0800))]
    rows = [ring(-.930, [(p.x - .0030, p.y) for p in outer])]
    for k in range(n + 1):
        t = k / n
        rows.append([Vector((*p, 0)) for p in ()] or ring(lambda z, t=t: -.878 + (back_glass(0, z).y - .004 + .878) * t, [tuple(a.lerp(b, t ** .75)) for a, b in zip(outer, inner)]))
    return loft(rows, PAINT)


def ironed(hull, at, reach, times=8):
    """Evens the skin out around a place where many lines of the mesh run together: the upper corner of the nose."""
    near = [(v, 1 - smooth(.35, 1, (Vector((abs(v.co.x), v.co.y, v.co.z)) - at).length / reach)) for v in hull.data.vertices]
    near = {v.index: k for v, k in near if k > 0 and v.co.z > .4425}
    beside = {i: set() for i in near}
    for e in hull.data.edges:
        a, b = e.vertices
        if a in beside:
            beside[a].add(b)
        if b in beside:
            beside[b].add(a)
    points = hull.data.vertices
    for _ in range(times):
        moved = {i: points[i].co.lerp(sum((points[n].co for n in ring), Vector()) / len(ring), .6 * near[i]) for i, ring in beside.items()}
        for i, p in moved.items():
            points[i].co = p
    return hull


def shell(parts, panes):
    hull = ironed(COACH.hull(), Vector((.704, 2.206, .486)), .058)
    skin = Skin(hull)
    whole = hull.copy()
    whole.data = hull.data.copy()
    # Second colours on the pressing itself: the frame of the side windows, the strips on the buttresses, and all that lies under the tail.
    edge = [(y, EDGE_LINE(y) - .003 - .008 * smooth(.18, .30, y) * (1 - smooth(.50, .66, y))) for y in np.linspace(-.70, .73, 30)]
    black = FRAME + edge
    for frame, line in ((SIDE_R, black), (SIDE_L, black), (FROM_TOP, STRIP), (FROM_TOP, [(-x, y) for x, y in STRIP[::-1]])):
        painted(hull, frame, line, SATIN)
    cuts = [pocket(skin, FROM_TOP, rounded(screen_outline(.009), .02), .10, TRIM, .09)] + [prism([(p[0][0], .05)] + p + [(p[-1][0], .05)], "x", s * .56, s * 1.2, TIRE) for p in (wider(ARCH_F), wider(ARCH_B)) for s in SIDES]
    for line in (DOOR_GLASS, REAR_GLASS):
        cuts += hole(rounded(line, .01), depth=.40)
    cuts += [niche(), room(), prism(rounded(mirror_x([(0, 1.067, .5), (.30, 1.062, .3), (.4200, 1.0480, .022), (.5000, .9200, .016), (0, .9200, .5)]), .01), "y", -.90, -.60, CABIN)]
    cuts.append(pocket(skin, FROM_TOP, DECK_HOLE, .034, TIRE, .12))
    cuts.append(pocket(skin, FROM_FRONT, rounded(MOUTH, .01), .055, TIRE, .05, .06))
    # The recess for the rear lamps runs around both corners. Below it the bumper is a part of its own.
    cuts.append(prism(mirror_x([(0, -1.978), (.60, -1.974), (.70, -1.958), (.80, -1.928), (.87, -1.913), (1.1, -1.913), (1.1, -2.3), (0, -2.3)]), "z", .5830, .7630, TIRE))
    cuts.append(prism([(-2.3, .5835), (-1.919, .5835), (-1.919, .3740), (-2.3, .3740)], "x", -1.1, 1.1, TIRE))
    cuts += openings()
    cuts.append(pocket(skin, FROM_TOP, rounded(VENT, .006), .020, TIRE, .06))
    cuts += both([lamps(parts, whole, skin)])
    cuts += both([pocket(skin, SIDE_R, DOOR, lambda p: hollow(p[0]), PAINT, .04, .04), pocket(skin, SIDE_R, rounded(INTAKE, .004, 1), lambda p: hollow(p[0]), PAINT, .03, .04), pocket(skin, SIDE_R, rounded(INTAKE_DEEP, .004, 1), .20, PAINT, .06, .04)])
    # The narrow inner faces of the two lips and the upright end of the roof have no say in the shading beside them, or it smears.
    carve(hull, cuts, under=-.95, crisp="round", but=lambda c, n: c.y > 1.60 and (n.z < -.06 and .432 < c.z < .447 + .06 * max(1.95 - c.y, 0) or n.z > .06 and .3135 < c.z < .358) or n.y < -.7 and -.90 < c.y < -.85 and .90 < c.z < 1.095)
    blacken(hull, lambda c, n, z: -.63 < c.y < -.262 and .285 < c.z < .628 - (c.y + .258) * .09 and abs(n.x) > .6 and abs(c.x) < (.80 if c.y < -.41 else .9465), SATIN)
    blacken(hull, lambda c, n, z: -.64 < c.y < -.41 and .285 < c.z < .665 and .5 < abs(c.x) < .944 + (c.y + .41) * -.02, SATIN)
    blacken(hull, lambda c, n, z: abs(c.x) < .75 and c.z > .74 and SCREEN.y(1, c.x) - .03 < c.y < SCREEN.y(2, c.x) - .002, TIRE)
    # Inside, all that is not dash or floor is tan: the pillars, the header and the lining of the roof.
    cabin = [i for i, m in enumerate(hull.data.materials) if m in (mat(CABIN), mat(TRIM))]
    lined = [p.index for p in hull.data.polygons if p.material_index in cabin and p.center.z > .785 and -.72 < p.center.y < .80]
    hull.data.materials.append(mat(CREAM))
    for i in lined:
        hull.data.polygons[i].material_index = len(hull.data.materials) - 1
    parts.append(hull)
    right, clear = [], []
    for line in (DOOR_GLASS, REAR_GLASS):
        g, seal = glaze(skin, SIDE_R, rounded(line, .01), .010, sunk=.005, grow=.004, rubber=SATIN)
        clear.append(g)
        right += seal
    g, seal = glaze(skin, FROM_TOP, rounded(screen_outline(.009), .02), .018, None, .09, rubber=TIRE)
    panes.append(g)
    parts += seal
    # The rear window.
    half = [(0, 1.0755), (.15, 1.0745), (.30, 1.0705), (.40, 1.0620), (.4340, 1.0525), (.4500, 1.036), (.4650, 1.010), (.5020, .935), (.5020, .9135), (.30, .9135), (.15, .9135), (0, .9135)]
    rows = [[back_glass(x * t, z) for t in np.linspace(-1, 1, 7)] for x, z in half[1:9]]
    panes.append(sheet(rows, GLASS, (0, 1, 0)))
    ring = mirror_x(half)
    inside = [(x * .943, .985 + (z - .985) * .86) for x, z in ring]
    ring = [(x * 1.014, z if z < .985 else .985 + (z - .985) * 1.09) for x, z in ring]
    closed = lambda r: r + r[:1]
    parts.append(sheet([closed([back_glass(*p, d) for p in line]) for line, d in ((ring, .012), (ring, -.009), (inside, -.009), (inside, .006))], TIRE, (0, 1, 0)))
    panes += both(clear)
    parts += both(right)
    return skin


def stretched(p):
    """Where a point of the body as it is drawn here lies on the car: the nose is 2 cm longer than the lines above have it (they were read before the photos from the side had points on the far side of the car)."""
    return Vector((p.x, p.y + .026 * (max(p.y - 1.64, 0) / .664) ** .9, p.z + .0035 * smooth(1.55, 1.90, p.y)))


def unstretched(p):
    """The other way round."""
    y = p.y
    for _ in range(30):
        y = p.y - .026 * (max(y - 1.64, 0) / .664) ** .9
    return Vector((p.x, y, p.z - .0035 * smooth(1.55, 1.90, y)))


def lowered(y):
    """How far the body comes down at y onto wheels whose hubs are at the same height in front and at the rear. With --flat its height stays as measured, to be laid over the photos."""
    return 0 if "--flat" in ARGS else RADIUS - HUBS[1] + (HUBS[1] - HUBS[0]) * (y + AXLE) / (2 * AXLE)


def settled(*objs):
    """The last word on a finished body."""
    for o in objs:
        for v in o.data.vertices:
            v.co = stretched(v.co)
            v.co.z += lowered(v.co.y)
    return objs


# --- The lamps that rise ---------------------------------------------------------------------------
# Measured in two photos of cars with their lamps up, from above and from low down in front, whose cameras are solved from the grilles, the lamps and the vent. All of it as it stands there, raised, and in the axes of the finished car.
HINGE = (1.961, .604, 52.9)
LID_REAR = [(.381, 1.941), (.7175, 1.890)]                 # the joint behind the lid, as the lines above have it
LID_FOOT = [(.384, 2.186), (.435, 2.184), (.501, 2.177), (.568, 2.167), (.636, 2.154), (.706, 2.132)]      # where its front edge comes down on the shelf: it follows the bow of the nose
SHELF = [(.374, 2.170), (.470, 2.160), (.590, 2.138), (.660, 2.120), (.708, 2.094)]        # the painted shelf before the lamps begins under the closed lid
FACE = ((.3885, 2.142), (.7075, 2.107))                    # the plate around the lamps, from above, at the height of their middle
LEANING = math.radians(5)                                  # it leans back a little; the lamps look straight ahead
EYES = ((.631, .637, True), (.473, .634, False))           # the dipped lamp is the outer one, the main beam stays dark in town
UP = []


def lamps(parts, whole, skin):
    """Lids, housings and lamps, and the painted shelf in front of the lids. Returns the solid that makes room for them."""
    up = PopUp(*HINGE, skin, stretched, unstretched)
    UP[:] = [up]
    side = Curve(*[(y, x) for y, x, z in FOOT if y > 1.0])        # the joint beside the wing
    rear = lambda x: float(np.interp(x, *zip(*LID_REAR)))
    foot, shelf = (Curve(*[(x, unstretched(Vector((x, y, 0))).y) for x, y in line_]) for line_ in (LID_FOOT, SHELF))
    nose_ = lambda x: 2.2545 - NOSE(x)
    # The opening reaches as far as the joint of the nose, for the shelf is a sheet of its own, a little lower than the bonnet beside it.
    outer = [(side(y) - .0012, y) for y in np.linspace(1.888, 2.122, 9)]
    cut_ = up.well([(.3785, rear(.381) - .0024), *[(x, rear(x) - .0024) for x in (.50, .61)], *outer, *[(x, nose_(x) - .001) for x in (.700, .688, .67, .64, .60, .54, .46)], (.3735, nose_(.374) - .001)])
    k = [.0, .04, .13, .25, .37, .50, .63, .75, .87, .96, 1.0]
    line = lambda y, x0, x1: [(x0 + (x1 - x0) * t, y(x0 + (x1 - x0) * t)) for t in k]
    first = line(lambda x: rear(x) + .0026, .3838, side(1.893) - .0045)
    last = line(foot, .3797, side(2.112) - .0045)
    # The lid lies level with the bonnet and ends in a fold that comes down onto the shelf.
    fold = Curve((0, 0), (.5, .0006), (.80, .0020), (.862, .0018), (.886, .0009), (.910, -.0010), (1, -.0052))
    right = up.lid(whole, first, last, 6, lambda x, y, t: fold(t), (.862, .886, .910), lambda t: .009 if t < .95 else .0015, "round")
    ahead = line(lambda x: nose_(x) - .0036, .3765, .7030)
    drop = lambda x, y: -.0088 + .0070 * smooth(foot(x) - .004, nose_(x) - .008, y)
    right += panel(up, whole, line(shelf, .3775, .7040), ahead, 6, lambda x, y, t: drop(x, y))[0]
    # The housing, in the colour of the car.
    (x0, y0), (x1, y1) = FACE
    r = .006
    low = lambda x, y: skin_at(up, x, y) - .055
    turn = lambda x, y, a0, a1: [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(a0, a1, 4)]
    slope, middle = (y1 - y0) / (x1 - x0), max(z for x, z, lit in EYES)
    lean = dict(lean=LEANING, middle=middle)
    house = [up.cheek([*turn(x0 + r, y0 - r, math.pi / 2, math.pi), (x0, 1.985)], low, **lean), up.cheek([(x1, 1.965), *turn(x1 - r, y1 - r, 0, math.pi / 2)], low, **lean)]
    house.append(up.front(x0 + r, x1 - r, y0, y1, lambda x: low(x, 2.12), [(x, z, .0745) for x, z, lit in EYES], lean=LEANING))
    at_ = lambda x, z: y0 + slope * (x - x0) - math.tan(LEANING) * (z - middle)
    for x, z, lit in EYES:
        house += up.lamp((x, at_(x, z), z), .0625, lit, TRIM, .0040, rim=.0080, sunk=.0065, slope=slope, lean=LEANING)
        # Two of the clips that hold the glass.
        for a in (90, 0 if lit else 180):
            u, v = math.cos(math.radians(a)) * .0735, math.sin(math.radians(a)) * .0735
            house.append(box((x + u, at_(x + u, z + v) - .001, z + v), (.011, .010, .009), TRIM, .002, 1))
    right += up.stow(up.under(house))
    parts += both(right)
    return cut_


def turning_lamps():
    """What the game must know to raise them, on the body as it stands on its wheels."""
    y, z, degrees = HINGE
    (x0, y0), (x1, y1) = FACE
    x, height, _ = EYES[0]
    ahead = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return y, z + lowered(y), degrees, (x, ahead, height + lowered(ahead))


def skin_at(up, x, y):
    """The height of the closed bonnet at a place of the finished car."""
    q = unstretched(Vector((x, y, 0)))
    return stretched(up.on(q.x, q.y)).z


# --- The sides ---------------------------------------------------------------------------------
BLADES = [(.506, .568, .598, -.605), (.459, .514, .537, -.591), (.410, .458, .476, -.577), (.363, .402, .416, -.560), (.315, .345, .356, -.533)]     # height in front (y .65), at the joint of the door and at the rear end, and where that is
JOINT = -.270       # the rear edge of the door


HOLLOW = Curve((-.66, .060), (-.404, .055), (-.34, .036), (-.29, .014), (JOINT, .008), (-.24, .012), (-.15, .021), (0, .025), (.20, .023), (.40, .016), (.60, .008), (.70, .004))


def hollow(y):
    """How far the metal lies behind the outer edges of the blades. In the door it sinks in by a finger's breadth and comes out again at the joint. Behind that it turns into the car."""
    return HOLLOW(y)


def blades(skin):
    """The five blades of one side. They begin in the skin itself, stand further and further out of the hollow behind them, and go on across the opening in the wing."""
    p, out = on(skin, SIDE_R), []
    for z0, z1, z2, end in BLADES:
        height = Curve((end, z2), (JOINT, z1), (.20, z1 + (z0 - z1) * .49), (.65, z0))
        for ys in ([.655, .625, .56, .44, .26, .06, -.12, -.20, JOINT + .003], [JOINT - .003, -.32, -.40, -.48, end + .004]):
            rows = []
            for y in ys:
                z, fresh = height(y), smooth(.66, .54, y)
                deep = hollow(y) + .004
                edge, root = .0017 + .0016 * fresh, .0016 + .0016 * fresh + .055 * deep
                proud = -.0015 + .0045 * fresh
                rows.append([p(y, z - root, -deep), p(y, z - edge, proud - .003), p(y, z - edge * .5, proud), p(y, z + edge * .5, proud), p(y, z + edge, proud - .003), p(y, z + root, -deep)])
            o = loft(rows, PAINT)
            finish(o, 40)
            out.append(o)
    return out


def sills(n=12):
    """Below the red edge a black sill runs from wheel to wheel, with a thin bright line on top of it. The light versions have fewer points and no line."""
    side = Curve((-.90, .930), (-.55, .927), (-.27, .915), (.20, .897), (.55, .880), (.93, .852))
    edge = Curve((-.90, .249), (-.55, .2465), (-.27, .244), (.20, .237), (.55, .233), (.93, .231))
    ys = np.linspace(-.885, .925, n)
    line = lambda y: [(side(y) - .10, edge(y) + .006), (side(y) + .002, edge(y) + .006), (side(y) + .004, edge(y) - .008), (side(y) - .004, .155), (side(y) - .014, .127), (side(y) - .030, .118), (side(y) - .20, .118)]
    if n < 12:
        return [sheet([[Vector((x, y, z)) for x, z in line(y)[2:5:2]] for y in ys], SATIN, (-1, 0, 0))]
    o = loft([[Vector((x, y, z)) for x, z in line(y)] for y in ys], SATIN)
    finish(o, 35)
    return [o, tube([Vector((side(y) + .0035, y, edge(y) - .0035)) for y in ys], .0022, RIM, 5)]


FRONT_JOINT = [(.797, .765), (.819, .741), (.836, .705), (.849, .652), (.853, .579), (.856, .471), (.855, .363), (.850, .229)]


def details(parts, skin):
    right = blades(skin) + sills()
    for path in (ARCH_F, ARCH_B):
        right.append(lip(skin, path[1:-1], rise=.004, width=.021, inner=.015, step=.045))
    joint = lambda frame, line, width=.0055, **how: ribbon(skin, frame, line, width, TIRE, .0014, **how)
    # The door. Behind the glass its joint is short, below that it lies in the hollow.
    right.append(joint(SIDE_R, smooth_line(FRONT_JOINT, 3), step=.03))
    right.append(joint(SIDE_R, [(-.294, .799), (-.277, .758), (-.267, .708), (-.269, .660), (-.2695, .628)], step=.03))
    right.append(joint(SIDE_R, [(JOINT, .286), (JOINT, .246)], step=.03))
    p = on(skin, SIDE_R)
    right.append(sheet([[p(y, z, .0012 - hollow(y)) for y in (-.262, -.250, -.238)] for z in np.linspace(.291, .6195, 7)], SATIN, (-1, 0, 0)))
    # Bonnet and lids; the joints between wing, buttress and tail.
    nose = [(x, 2.2545 - NOSE(x)) for x in np.linspace(0, .708, 12)]
    corner_ = [(.7085, 2.13), (.7525, 2.10), (.777, 2.05), (.793, 2.0)]
    right.append(joint(FROM_TOP, [(x, y) for y, x, z in FOOT if 1.02 < y < 2.14], .006, step=.05))
    above = on(skin, FROM_TOP)
    crease = Curve(*[(y, x) for y, x, z in FOOT if y < -.60])
    right.append(tube([above(crease(y), y, .0006) for y in np.linspace(-.748, -2.030, 56)], .0032, TIRE, 4))
    right.append(joint(FROM_BACK, [(.639, .8360), (.639, .768)], .006, step=.03))
    right.append(joint(FROM_TOP, [(.542, -.722), (.40, -.728), (.20, -.731), (0, -.732)], .004, step=.05))
    side = [(2.0, .533), (1.85, .5345), (1.70, .5365), (1.585, .5385)]
    right.append(joint(FROM_TOP, corner_, .005, step=.02))
    right.append(joint(SIDE_R, side, .005, step=.04))
    parts.append(joint(FROM_TOP, [(-x, y) for x, y in nose[::-1]] + nose[1:], .006, step=.05))
    # The bar behind which the quarter light begins.
    right.append(ribbon(skin, SIDE_R, [(.480, .912), (.542, .784)], .022, SATIN, -.0025, step=.04))
    right += [turned([(-.010, .0175), (.001, .0175), (.0035, .0150), (.0020, .0125), (.0020, 0)], 14, TRIM, tuple(p(-.190, .658, 0)), (1, 0, .05)), turned([(.001, .0110), (.0030, .0095), (.0030, 0)], 12, RIM, tuple(p(-.190, .658, .0005)), (1, 0, .05)),
              turned([(-.006, .0160), (.003, .0160), (.005, .0140), (.003, .0125)], 14, TRIM, tuple(p(.959, .550, 0)), (1, 0, .02)), turned([(.002, .0128), (.0060, .0110), (.0095, .0060), (.0105, 0)], 12, AMBER, tuple(p(.959, .550, 0)), (1, 0, .02))]
    parts += both(right)
    for side_, frame in ((1, SIDE_R), (-1, SIDE_L)):
        at_ = frame.shoot(skin, (-.725, .395))[0]
        parts += badges.label(badges.Place(at_, (side_, 0, -.02), (0, 0, 1)), .140, .0195, "pininfarina", TRIM, RIM, .0105, .100, None, .003, slant=.3)
    # The lid over the filler of the tank, on the driver's side only.
    ring = [(-.874 + .072 * math.cos(a), .939 + .072 * math.sin(a)) for a in np.linspace(0, math.tau, 28, False)]
    parts.append(ribbon(skin, SIDE_L, ring, .0045, TIRE, .0014, True, .02))
    at_, out = SIDE_L.shoot(skin, (-.923, .952))[:2]
    parts.append(turned([(-.004, .0085), (.002, .0085), (.0025, .0070), (.0025, 0)], 12, RIM, tuple(at_), tuple(out)))
    parts += badges.ferrari_shield(badges.spot(skin, FROM_TOP, (0, 2.141)), .052)
    vent(parts, skin)
    wipers(parts, skin)
    parts += mirror()


VENT = mirror_x([(0, 1.302, .5), (.18, 1.293, .3), (.3605, 1.266, .006), (.3615, 1.320, .006), (.18, 1.355, .3), (0, 1.367, .5)])


def vent(parts, skin):
    """Fine ribs along the car in the opening ahead of the windscreen."""
    p = on(skin, FROM_TOP)
    low, high = Curve((0, 1.302), (.18, 1.293), (.3605, 1.266)), Curve((0, 1.367), (.18, 1.355), (.3615, 1.320))
    n = 44
    for i in range(n):
        x = -.350 + .700 * (i + .5) / n
        a, b = p(x, low(abs(x)) - .004, -.0060), p(x, high(abs(x)) + .004, -.0060)
        w = Vector((.0032, 0, 0))
        parts.append(sheet([[a - w, b - w], [a + w, b + w]], TRIM, (0, 0, -1)))


def wipers(parts, skin):
    """Two arms that lie towards the driver, their blades along the foot of the screen."""
    p = on(skin, FROM_TOP)
    for base, joint_, middle, ends_ in (((.200, 1.122), (.330, 1.048), (.457, .957), ((.684, .826), (.232, 1.078))), ((-.648, .962), (-.228, 1.021), (-.164, 1.019), ((.084, 1.048), (-.412, .985)))):
        a, b, c, d, e = (Vector(q) for q in (base, joint_, middle, *ends_))
        foot, elbow, head = p(*a, .012), p(*b, .021), p(*c, .030)
        parts.append(turned([(-.014, .015), (.010, .014), (.016, .009), (.016, 0)], 8, TRIM, tuple(p(*a, 0)), (0, .1, 1)))
        parts.append(tube([foot, foot.lerp(elbow, .10) + Vector((0, 0, .006)), foot.lerp(elbow, .5) + Vector((0, 0, .005)), elbow, head], .0055, TRIM, 5))
        blade = [d.lerp(c, t) for t in (0, .25, .5, .75)] + [c.lerp(e, t) for t in (0, .25, .5, .75, 1)]
        parts.append(tube([p(*q, .006) for q in blade], .0045, TIRE, 4))
        parts.append(tube([p(*q, h) for q, h in zip(blade[1:-1], (.012, .019, .024, .027, .024, .019, .012))], .0036, TRIM, 4))


def mirror():
    """The only one: high up beside the driver's head, on two arms that grow out of the pillar and run into its housing."""
    side = [(.498, 1.036), (.512, 1.044), (.536, 1.044), (.556, 1.034), (.576, 1.014), (.594, .986), (.603, .966), (.600, .950), (.586, .940), (.552, .934), (.512, .938), (.500, .948), (.495, .990)]      # (y, z), looked at along x
    mid = Vector((.545, .988))
    body = []
    for x, k in ((-.797, .60), (-.806, .84), (-.824, .96), (-.860, 1), (-.915, 1), (-.945, .97), (-.960, .87), (-.9665, .66)):
        body.append([Vector((x, *(mid + (Vector(q) - mid) * k))) for q in side])
    shell_ = loft(body, PAINT)
    finish(shell_, 60)
    # Marks that the game doesn't read (UV.y): the simplifier can't take a point away where three of them meet, and the mirror keeps its width.
    faces = [5 if abs(p.normal.x) > .90 else 4 if abs(p.normal.y) > abs(p.normal.z) else 3 for p in shell_.data.polygons]
    shell_.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", faces)
    glass = sheet([[Vector((x, .4925, z)) for z in (.947, 1.034)] for x in (-.822, -.948)], REFLECTOR, (0, 1, 0))
    edge = sheet([[Vector((x, .4935, z)) for z in (.940, 1.041)] for x in (-.814, -.956)], TIRE, (0, 1, 0))

    def arm(rows):
        """An arm: (x, from y to y, from z to z), rounded."""
        out = []
        for x, y0, y1, z0, z1 in rows:
            r = min(y1 - y0, z1 - z0) * .45
            out.append([Vector((x, *q)) for q in rounded([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], r, 2)])
        o = loft(out, PAINT)
        finish(o, 60)
        return o
    return [shell_, glass, edge, arm([(-.650, .4775, .531, .931, .953), (-.697, .482, .534, .951, .974), (-.725, .486, .536, .970, .985), (-.770, .490, .546, .978, 1.010), (-.830, .500, .556, .984, 1.036)]),
            arm([(-.655, .488, .552, .900, .9365), (-.697, .492, .552, .919, .951), (-.725, .494, .556, .936, .959), (-.770, .498, .572, .938, .963), (-.830, .502, .590, .940, .968)]),
            arm([(-.656, .477, .553, .8995, .9535), (-.668, .478, .552, .904, .958), (-.696, .482, .552, .918, .972)])]


# --- The front -----------------------------------------------------------------------------------
LIP = [(.852, 1.635), (.838, 1.75), (.815, 1.87), (.79, 1.97), (.765, 2.05), (.738, 2.115), (.707, 2.168), (.678, 2.205), (.628, 2.236), (.55, 2.258), (.45, 2.276), (.30, 2.291), (.15, 2.296), (0, 2.2975)]


def spoiler(points=None):
    """The black apron under the nose, from wheel to wheel. In front it stands ahead of a ledge; at the sides it goes straight up to the body."""
    def profile(p, i, n):
        k = 1 - smooth(.70, .80, abs(p.x))
        return [(.302, .004 + .026 * k), (.297, .003 + .027 * k), (.262, .001 + .035 * k), (.243, .0005 + .0275 * k), (.222, .0125 * k), (.200, 0), (.187, .0015), (.184, .030), (.200, .060)]
    pick = [LIP[i] for i in points] if points else LIP
    o = wrap(plan(pick, 0), (lambda p, i, n: [profile(p, i, n)[k] for k in (0, 2, 5, 7)]) if points else profile, SATIN)
    finish(o, 40)
    return o


def turned_plate(centre, back, lean, size=(.470, .100)):
    """A number plate that leans back by `lean` (rad)."""
    out = number_plate(Vector((0, 0, 0)), back, TRIM, PLATE, size, label=PLATE_TEXT)
    out[-1].data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [2] * len(out[-1].data.polygons))
    for o in out:
        o.data.transform(Matrix.Translation(centre) @ Matrix.Rotation(lean, 4, "X"))
    return out


def nose(parts, panes, skin):
    chin = spoiler()
    low = Skin(chin)
    # On the left the apron takes in air, for the oil cooler.
    cut(chin, [pocket(low, FROM_FRONT, rounded([(-.655, .200), (-.330, .197), (-.352, .285), (-.655, .285)], .010), .045, TIRE, .05, .06)])
    finish(chin, 40)
    lip_at = Curve(*sorted((x, y) for y, x in [(q[1], q[0]) for q in LIP] if x < .8))
    parts += [chin, sheet([[Vector((-x, lip_at(x) - .056, z)) for z in (.186, .290)] for x in np.linspace(.28, .66, 8)], TIRE, (0, -1, 0))]
    p = on(skin, FROM_FRONT)
    right = []
    # The lamps: amber and clear glass above; below, clear glass over a yellow lamp.
    lens = lambda corners, m, d=0.0, flutes=0, rows=5, bulge=.002: quad_lens(lambda u, v, h: p(u, v, h + d), corners, m, bulge, flutes, rows)
    back = lambda corners, m, d, light=1.0: dimmed(area(p, corners, m, d, 8, 2), light)
    upper = [((.384, .396), (.485, .3945), (.485, .4365), (.384, .4365), PRESSED, 12), ((.489, .3945), (.585, .393), (.585, .4365), (.489, .4365), PRESSED, 12), ((.589, .393), (.6965, .389), (.6975, .4345), (.589, .4365), AMBER, 13)]
    for *corners, m, n in upper:
        right.append(lens(corners, m, -.0035, n))
        right.append(back(corners, PLATE if m == PRESSED else AMBER, -.012, .8))
    panes += both([badges.marked(7)(patch)("lamp", skin, FROM_FRONT, rounded([(.386, .3225, .004), (.640, .3270, .02), (.670, .3420, .02), (.6865, .3650, .02), (.6925, .3835, .006), (.386, .3890, .004)], .01), GLASS, -.0035, .03)])
    right.append(dimmed(patch("bowl", skin, FROM_FRONT, rounded([(.389, .3255, .004), (.638, .3300, .02), (.667, .3445, .02), (.683, .3660, .02), (.688, .3800, .006), (.389, .3855, .004)], .01), PLATE, -.018, .03), .45))
    right.append(lens([(.441, .3300), (.628, .3300), (.628, .3780), (.441, .3790)], LAMP, -.016, 16, 5))
    parts += both(right)
    # The grille.
    for z in (.401, .371, .341):
        parts.append(tube([p(x, z, -.032) for x in np.linspace(-.374, .374, 11)], .0036, TRIM, 4))
    for x in (-.372, -.252, -.126, 0, .126, .252, .372):
        parts.append(box(tuple(p(x, .378, -.040)), (.006, .010, .118), TRIM))
    parts += turned_plate(Vector((0, 2.2935, .206)), False, .40)


# --- The rear ------------------------------------------------------------------------------------
HUMP = [(-.862, .360, .945, .366, .906), (-1.00, .372, .943, .380, .902), (-1.21, .380, .936, .401, .893), (-1.33, .366, .932, .406, .886), (-1.46, .3525, .9275, .400, .876)]     # y, half width and height of its upper edge, and of its foot


def engine_lid(parts, skin):
    """The painted hump over the engine, and the black slats around it."""
    rows = []
    for y, x1, z1, x0, z0 in HUMP:
        rows.append([Vector((s * x, y, z)) for s, x, z in ((-1, x0 - .004, z0 - .003), (-1, x0, z0), (-1, x1 + .004, z1 - .005), (-1, x1 - .005, z1), (-1, x1 * .5, z1 + .0018), (1, 0, z1 + .0025), (1, x1 * .5, z1 + .0018), (1, x1 - .005, z1), (1, x1 + .004, z1 - .005), (1, x0, z0), (1, x0 - .004, z0 - .003))])
    rows.append([Vector((s * x, y, z)) for s, x, y, z in ((-1, .390, -1.500, .8705), (-1, .394, -1.500, .8735), (-1, .3535, -1.478, .9215), (-1, .3480, -1.4790, .9255), (-1, .175, -1.4760, .9268), (1, 0, -1.4730, .9270), (1, .175, -1.4760, .9268), (1, .3480, -1.4790, .9255), (1, .3535, -1.478, .9215), (1, .394, -1.500, .8735), (1, .390, -1.500, .8705))])
    rows.append([Vector((s * x, y, z)) for s, x, y, z in ((-1, .385, -1.542, .8690), (-1, .389, -1.542, .8720), (-1, .3505, -1.4865, .9205), (-1, .3440, -1.4850, .9225), (-1, .175, -1.4830, .9240), (1, 0, -1.4800, .9240), (1, .175, -1.4830, .9240), (1, .3440, -1.4850, .9225), (1, .3505, -1.4865, .9205), (1, .389, -1.542, .8720), (1, .385, -1.542, .8690))])
    rows.append([Vector((s * x, y, z)) for s, x, y, z in ((-1, .382, -1.549, .8680), (-1, .383, -1.549, .8700), (-1, .362, -1.547, .8735), (-1, .335, -1.549, .8715), (-1, .175, -1.557, .8705), (1, 0, -1.560, .8700), (1, .175, -1.557, .8705), (1, .335, -1.549, .8715), (1, .362, -1.547, .8735), (1, .383, -1.549, .8700), (1, .382, -1.549, .8680))])
    o = loft(rows, PAINT)
    finish(o, 35)
    parts.append(o)
    side = Curve(*sorted((y, x0) for y, _, _, x0, _ in HUMP), (-.80, .366))
    outer = Curve((-1.872, .20), (-1.858, .36), (-1.843, .500), (-1.822, .5235), (-1.780, .5290), (-1.50, .5290), (-1.20, .5180), (-.905, .4980))
    y = -1.8385
    while y < -.93:
        w = outer(y) - .001
        spans = [(-w, w)] if y < -1.553 else [(side(y) - .030, w)]
        for a, b in spans:
            slat = sheet([[Vector((x, y - .0050, DECK(y) - .014)), Vector((x, y - .0045, DECK(y) - .0025)), Vector((x, y + .0045, DECK(y) - .0025)), Vector((x, y + .0085, DECK(y) - .014))] for x in (a, b)], TRIM, (0, 0, -1))
            finish(slat, 20)
            parts += [slat] if len(spans) == 1 and a < 0 else both([slat])
        y += .0308


def bow(x):
    """Where the outer skin of the tail lies, seen from above."""
    return REAR + STERN(abs(x))


def around(d, x0, x1, n):
    """Points along the outline of the tail from above, `d` inside it."""
    out = []
    for x in np.linspace(x0, x1, n):
        t = Vector((1, (bow(x + .001) - bow(x - .001)) / .002)).normalized()
        out.append(Vector((x, bow(x))) + Vector((-t.y, t.x)) * d)
    return out


SLATS = (.730, .701, .673, .644, .615)


def tail(parts, skin):
    """Behind five slats: the lamps, which turn around the corners, and between them a black panel."""
    right = []

    def lens(x0, x1, z0, z1, m, n, d=.026, flutes=True, light=.7, rows=3):
        line = around(d, x0, x1, n + 1)
        out = [Vector((b.y - a.y, -(b.x - a.x))).normalized() for a, b in zip([line[0]] + line[:-1], line[1:] + [line[-1]])]
        grid = [[Vector((q.x + o_.x * h, q.y + o_.y * h, z)) for z in np.linspace(z0, z1, rows + 1)] for i, (q, o_) in enumerate(zip(line, out)) for h in [.0011 * (i % 2) if flutes else 0]]
        o = sheet(grid, m, (0, 1, 0))
        finish(o, 6 if flutes else 40)
        return dimmed(o, light)
    right += [lens(.523, .628, .6800, .7520, PRESSED, 26), lens(.523, .628, .6800, .7520, PLATE, 2, .032, False, .62), lens(.631, .905, .6800, .7520, AMBER, 60, light=.62), lens(.905, .926, .6800, .7520, AMBER, 4, .0245, light=.5)]
    right += [lens(.523, .641, .5930, .6740, TAIL, 24, light=.50), lens(.644, .742, .5930, .6740, RED, 6, .0245, False, .72, 6), lens(.745, .928, .5930, .6740, TAIL, 40, light=.34)]
    right += [lens(.521, .928, .6745, .6795, TIRE, 14, .0235, False, .6), box((.513, bow(.513) + .024, .6730), (.014, .030, .178), TRIM, .002, 1)]
    parts += both(right)
    path = [(x, bow(x) - .009 * smooth(.72, .82, x)) for x in (.895, .87, .84, .80, .76, .70, .64, .45, .20, 0)]
    flank = on(skin, SIDE_R)
    for z in SLATS:
        w = flank(-1.915, z, 0).x
        parts.append(wrap(plan([(w - .0020, -1.9150), (w - .0035, -1.9270), (w - .0070, -1.9400), (.5 * w + .4475 - .001, -1.9560)] + path, 0), [(z + .0048, .0022), (z + .0032, .0002), (z - .0032, .0002), (z - .0048, .0022), (z - .0048, .0110), (z + .0048, .0110)], SATIN))
        finish(parts[-1], 50)
    # The black end of the grille, on the flank.
    parts += both([sheet([[Vector((flank(y, .69, 0).x + (flank(-1.915, z, 0).x - flank(-1.915, .69, 0).x) - d, y, z)) for z in np.linspace(.585, .762, 4)] for y, d in ((-1.9115, .0030), (-1.927, .0045), (-1.940, .0100))], TIRE, (1, 0, 0))])
    for x in (.27, .40):
        parts += both([box((x, bow(x) + .016, .6730), (.008, .014, .140), TRIM)])
    horse = badges.marked(1)(badges.horse)(badges.Place((0, REAR - .0010, .6780), (0, -1, 0)), .146, SATIN, 0, .0040)
    for o in horse:
        for v in o.data.vertices:
            v.co.x *= .72
    parts += horse
    at_, up = FROM_BACK.shoot(skin, (.493, .7930))[:2]
    parts += badges.testarossa(badges.Place(at_, (0, -1, 0)), .148)
    at_, out = FROM_TOP.shoot(skin, (0, -1.900))[:2]
    parts += badges.marked(1)(badges.ferrari_word)(badges.Place(at_, out, (0, 1, 0)), .196, CHROME, 0, .0050)
    bumper(parts)


BUMPER = [(.9435, -1.944), (.9430, -1.955), (.9415, -1.970), (.936, -1.992), (.924, -2.016), (.900, -2.038), (.86, -2.0555), (.80, -2.0755), (.75, -2.089), (.65, -2.104), (.50, -2.111), (.30, -2.1140), (0, -2.116)]
BUMPER_IN = [(.8435, -1.944), (.8430, -1.950), (.8415, -1.956), (.838, -1.962), (.832, -1.968), (.822, -1.975), (.80, -1.984), (.76, -1.992), (.725, -1.999), (.637, -2.007), (.49, -2.012), (.295, -2.0145), (0, -2.016)]
PIPES = [(.380, .286, .010), (.552, .290, .010), (.552, .407, .012), (.380, .407, .012)]


def bumper(parts, points=None):
    """The painted rear bumper. Its face runs down and forward under the car; at the sides it stands upright and tucks in only at its foot."""
    #          in the middle, around the corner, at the side: how far each height lies inside the outline
    rows = [(.5740, .100, .100, .100), (.5735, .012, .012, .010), (.5715, .003, .003, .002), (.5660, 0, 0, 0), (.5430, .0005, .0045, 0), (.5170, .0035, .0150, 0), (.4920, .0095, .0290, 0), (.4690, .0180, .0430, .0035),
            (.4460, .0290, .0600, .0085), (.4250, .0410, .0800, .0160), (.4040, .0550, .1000, .0310), (.3850, .1050, .1300, .0810)]

    def profile(p, i, n):
        side = smooth(.905, .94, abs(p.x))
        around_ = smooth(.60, .84, abs(p.x)) * (1 - side)
        foot = .385 + .035 * (1 - smooth(1.944, 1.975, -p.y))       # its front corner is rounded
        return [(max(z, foot + .004 * (len(rows) - 1 - k)) if z < .46 else z, m + (c - m) * around_ + (s - m) * side) for k, (z, m, c, s) in enumerate(rows)]
    pick = lambda line: [line[i] for i in points] if points else line
    o = wrap(plan(pick(BUMPER), 0), (lambda p, i, n: [profile(p, i, n)[k] for k in (0, 1, 3, 6, 9, 11)]) if points else profile, PAINT, inner=plan(pick(BUMPER_IN), 0))
    finish(o, 40)
    if points:
        return o
    cut(o, [prism(rounded(mirror_x([(0, .5290, .3), (.2965, .5285, .012), (.2640, .430, .012), (.2625, .395, .01), (0, .395, .3)]), .01), "y", -2.4, -2.060, PAINT), prism(rounded(mirror_x([(0, .374, .3), (.3790, .374, .001), (.3790, .2, .001), (0, .2, .3)]), .001), "y", -2.4, -1.8, TIRE)] + openings()[:2])
    finish(o, 40)
    parts.append(o)
    parts += turned_plate(Vector((0, -2.0640, .4660)), True, 0, (.514, .104))
    # Under it: two pairs of pipes, and slats between them.
    right = []
    for x in (.426, .494):
        right += [turned([(-.24, .0290), (-.004, .0290), (0, .0280), (-.002, .0255), (-.060, .0250), (-.061, 0)], 14, TRIM, (x, -2.050, .3530), (0, -1, 0)), turned([(-.004, .0294), (.0010, .0286), (.0010, .0262), (-.004, .0254)], 14, RIM, (x, -2.050, .3530), (0, -1, 0))]
    parts += both(right)
    for z in (.360, .343, .326, .309, .292):
        y = REAR + CUT_BACK(z) + .004
        parts.append(tube([(x, y + STERN(abs(x)) * .5, z) for x in (-.378, -.19, 0, .19, .378)], .0042, TRIM, 4))
    return o


def openings():
    """The openings under the rear bumper: one for each pair of pipes, and the wide one between them."""
    pair = [prism(rounded(line, .01), "y", -2.4, -1.80, TIRE) for line in (PIPES, [(-x, z, r) for x, z, r in PIPES[::-1]])]
    return pair + [prism(rounded(mirror_x([(0, .375, .4), (.379, .375, .002), (.379, .275, .006), (0, .275, .4)]), .001), "y", -2.4, -1.76, TIRE)]


# --- Inside --------------------------------------------------------------------------------------
SEAT_AT, AHEAD, BACKREST = (.360, .090, .270), .05, .20


def interior(parts):
    """Tan leather and a black dash: seats with tall separate head rests, a black console between them."""
    inside = []
    cockpit(inside, *SEAT_AT, True, dash_end=.60, spokes=TRIM, console=CABIN, leather=CREAM, ahead=AHEAD, lean=BACKREST)
    for o in inside:
        for v in o.data.vertices:
            v.co.z = max(v.co.z, .162)
            if v.co.y < 0 and v.co.z > .782:        # the head rests are tall
                v.co.z = .782 + (v.co.z - .782) * 1.36
    parts += inside
    boss = turned([(.0262, .0190), (.0278, .0180), (.0278, 0)], 12, YELLOW, (0, 0, 0), (0, 0, 1))
    boss.data.transform(Matrix.Translation((-SEAT_AT[0], SEAT_AT[1] + AHEAD + .303, SEAT_AT[2] + .379)) @ Matrix.Rotation(1.121, 4, "X"))
    parts.append(boss)
    parts += [box((0, .0, .156), (1.40, 1.36, .010), CABIN), box((0, .015, .142), (1.64, 1.82, .014), TIRE), box((0, -.662, .59), (1.38, .02, .68), CREAM, .006, 1), box((0, .285, 1.013), (.195, .022, .064), TRIM, .010, 2), box((0, .255, 1.070), (.150, .030, .050), CREAM, .006, 1)]
    # Nobody looks in below the body, from ahead or from behind.
    parts += [sheet([[Vector((x, y, z)) for z in (.142, .30)] for x in (-.80, .80)], TIRE, (0, -y, 0)) for y in (-.88, .92)]
    flank = lambda y, z, d: Vector(COACH.warp(min(COACH.flank(y)(z) - .050, .690) - d, y, z))
    door = sheet([[flank(y, z, .003) for z in (.20, .36, .52, .66, .745)] for y in np.linspace(-.60, .66, 8)], CREAM, (1, 0, 0))
    parts += both([door])


# --- Wheels --------------------------------------------------------------------------------------
def wheel(rear=False):
    """A five-pointed star in one piece with its rim, held by a single nut."""
    half, r, face, name = (.140, .328, .066, "wheel_rear") if rear else (.120, .320, .076, "wheel")
    rim = .2215
    flange = half - .014
    tire = lambda k: [(k * (flange - .001), rim - .003), (k * (half - .006), rim + .012), (k * half, r - .058), (k * (half - .004), r - .026), (k * (half - .016), r - .006), (k * (half - .032), r), (k * .034, r), (k * .031, r - .006), (k * .028, r)]
    corners = 32
    parts = [spin([(x, d, TIRE if i else None) for i, (x, d) in enumerate(tire(1) + tire(-1)[::-1])], corners),
             spin([(face - .030, 0, None), (face - .030, .100, CABIN), (face - .034, .160, TRIM), (face - .016, .1700, PLATE), (face - .006, .1745, PLATE), (flange - .016, .2010, PLATE), (flange - .012, .2050, PLATE), (flange - .001, .2065, PLATE), (flange + .001, .2115, PLATE), (flange, .2195, PLATE), (flange - .006, rim + .0005, PLATE),
                   (-flange, rim + .0005, TRIM), (-flange, 0, TRIM)], corners)]
    out = badges.Place((face, 0, 0), (1, 0, 0))
    five = [math.tau * k / 5 + math.radians(66) for k in range(5)]
    turn = lambda line, a: [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in line]
    window = [tuple(p[:2]) for p in rounded([(.1000, 0, .010), (.1670 * math.cos(.40), .1670 * math.sin(.40), .010), (.1740, 0, .06), (.1670 * math.cos(.40), -.1670 * math.sin(.40), .010)], .006, 2)]
    parts.append(badges.plate(out, [badges.circle(.1755, 32)] + [turn(window, a) for a in five], PLATE, -.014, 0))
    # The hub: a flat dark ring, and in it the one large nut, turned in steps.
    parts.append(spin([(face + .004, .0400, None), (face + .004, .0700, STEEL), (face - .001, .0735, STEEL)], 24))
    parts.append(spin([(face + .050, 0, None), (face + .049, .0215, CHROME), (face + .043, .0240, CHROME), (face + .032, .0340, CHROME), (face + .028, .0435, CHROME), (face + .003, .0460, CHROME)], 24))
    for o in parts:
        finish(o, 34)
    return join(name, parts)


def traffic(level):
    """The car from 68 m on ("far") and from 105 m on ("tiny", which casts the shadow of the near car too): the same curves with few points."""
    far = level == "far"
    stations = [REAR, -1.93, -1.50, -1.10, CUT - .004, CUT + .004, -.45, 1.275, 1.60, 1.95, 2.2545, 2.296, FRONT] if far else [REAR, -1.84, -1.28, CUT - .004, CUT + .004, 1.275, 1.90, 2.2545, FRONT]
    parts, hull = light(COACH, level, stations, (ARCH_F, ARCH_B), [], [], .56)
    k = 2 if far else 1
    us = (-1, -.6, 0, .6, 1) if far else (-1, 0, 1)
    (xu, *_), (xl, *_) = SCREEN.lines[:2]
    screen = [(u * xl, SCREEN.y(1, u * xl)) for u in us] + [(u * xu, SCREEN.y(0, u * xu)) for u in us[::-1]]
    window = [(x, z + .010) for x, z in ((-.470, .925), (.470, .925), (.420, 1.055), (-.420, 1.055))]

    def across(place, x0, x1, z0, z1, m, d, n=1):
        """A sheet along the outline of nose or tail: on the few facets there a decal would have gaps."""
        return sheet([[Vector((x, place(x) + d, z)) for z in (z0, z1)] for x in np.linspace(x0, x1, n + 1)], m, (0, -d, 0))
    front, back = lambda x: ends(x, FRONT, .4415)[1], bow
    n = 2 if far else 1
    decals = [decal(hull, FROM_TOP, screen, GLASS, .008), decal(hull, FROM_BACK, window, GLASS, .010), decal(hull, FROM_TOP, box_of(-.505, .505, -1.850, CUT - .02), TIRE, .008),
              across(back, -.523, .523, .590, .762, TIRE, -.008, 2 * n), across(front, -.382, .382, .3225, .4390, TIRE, .004, 2 * n)]
    low = 0 if far else .014
    frame = [(.720, .775), (-.745, .835), (-.725, 1.070 - low), (-.30, 1.095 - low), (.03, 1.090 - low), (.28, 1.020 - low)]
    right = [decal(hull, SIDE_R, frame, SATIN, .005), decal(hull, SIDE_R, [q[:2] for q in DOOR_GLASS[1:6:2] + DOOR_GLASS[6:10]], GLASS, .009), decal(hull, SIDE_R, [q[:2] for q in REAR_GLASS], GLASS, .009),
             decal(hull, SIDE_R, [(-.275, .600), (-.560, .630), (-.590, .600), (-.500, .330), (-.275, .305)], SATIN, .008)]
    # Blades: painted across the opening, dark wedges in the door.
    if far:
        for z0, z1, z2, end in BLADES:
            right.append(decal(hull, SIDE_R, [(.42, z0 + (z1 - z0) * .25 - .001), (JOINT, z1 - .016), (JOINT, z1 - .004)], CLARET, .009))
            right.append(decal(hull, SIDE_R, [(JOINT, z1 - .004), (end + .02, z2 - .004), (end + .02, z2 + .005), (JOINT, z1 + .005)], PAINT, .012))
        right.append(sheet([[Vector((STRIP_X(y) + .010, y, STRIP_Z(y) + .005)), Vector((STRIP_X(y) + .040, y, STRIP_Z(y) + .003))] for y in (-.90, -1.10, -1.50, -1.80)], SATIN, (0, 0, -1)))
    for x0, x1, z0, z1, m in ((.523, .628, .682, .752, PLATE), (.631, .925, .682, .752, AMBER), (.523, .925, .595, .674, TAIL)):
        right.append(across(back, x0, x1, z0, z1, m, -.008, 1 if x1 < .7 else 2 * n))
    if far:
        for z in SLATS[::2]:
            right.append(across(back, .520, .930, z - .005, z + .005, SATIN, -.013, 3))
    for x0, x1, z0, z1, m in ((.384, .585, .395, .4365, PLATE), (.589, .696, .392, .4365, AMBER), (.384, .690, .3265, .3850, TIRE)):
        right.append(across(front, x0, x1, z0, z1, m, .004, n))
    right.append(across(front, .441, .628, .330, .379, LAMP, .009, n))
    right += sills(5 if far else 3)
    right += UP[0].light([(.385, 1.946), (.706, 1.896), (.702, 2.110), (.386, 2.158)], .50, 2.120, [(x, z, .064, lit) for x, z, lit in EYES], level)
    # The hump over the engine, and the only mirror.
    rows = [[Vector((s * x, y, z)) for s, x, z in ((-1, x0, z0), (-1, x1, z1), (1, x1, z1), (1, x0, z0))] for y, x1, z1, x0, z0 in (HUMP[0], HUMP[2], HUMP[4])]
    rows.append([Vector((s * .390, -1.545, .870)) for s in (-1, -.9, .9, 1)])
    hump = sheet(rows, PAINT, (0, 0, -1))
    housing = box((-.888, .545, .988), (.155, .090, .095), PAINT)
    arm = sheet([[Vector((x, y, z)) for y in (.490, .550)] for x, z in ((-.620, .915), (-.815, .990))], PAINT, (0, 0, -1))
    blade, chin = (bumper(None, [0, 3, 5, 7, 9, 10, 12]), spoiler([0, 3, 5, 7, 9, 11, 13])) if far else (bumper(None, [0, 5, 7, 12]), spoiler([0, 5, 9, 13]))
    plates = [sheet([[Vector((x, y, z)) for x in (-w, w)] for y, z in line], TRIM, (0, side, 0)) for w, line, side in ((.235, ((2.310, .160), (2.270, .255)), -1), (.255, ((-2.119, .418), (-2.119, .516)), 1))]
    floor = [[Vector((x, y, z)) for x in (-.70, .70)] for y, z in ((2.10, .19), (1.62, .17), (-1.62, .20), (-1.80, .30))]
    parts += [o for o in decals if o] + both([o for o in right if o]) + [hump, housing, arm, blade, chin, *plates, sheet(floor, TIRE, (0, 0, 1))]
    settled(*parts)
    return parts


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    details(parts, skin)
    nose(parts, panes, skin)
    engine_lid(parts, skin)
    tail(parts, skin)
    interior(parts)
    body, glass, w = done(parts, panes, wheel())
    settled(body, glass)
    return body, glass, w


def least_light(p):
    """The least light a point gets, where the baked sky finds none."""
    x, y, z = abs(p.x), p.y, p.z
    if x < .70 and z > .15 and (-.70 < y < .80 and z < 1.06 or .79 < y < 1.20 and z < .815):
        return .42                                      # the cabin, and the strip below the windscreen as one sees it from inside
    if x < .17 and y ** 2 + z ** 2 < .049:
        return .74                                      # the wheels: they are baked standing half in the floor, and lie deep in their rims
    if y < -1.72 and .24 < z < .60:
        return .42                                      # the hollow in front of the lamps, and the pipes under the cut-back tail
    if y > 1.9 and .16 < z < .46:
        return .45                                      # the spoiler
    if -.255 < y < .70 and .26 < z < .625 and x > .80:
        # The metal behind the blades of the door: points right under a blade came out as black spots. It gets darker towards the opening, as in the photos.
        return .66 - .38 * smooth(.02, -.25, y)
    if y < -.70 and x < .55 and .85 < z < 1.08:
        return .50                                      # the open niche behind the roof
    return 0


def export(name):
    run(Spec(name, AXLE, RADIUS, .250, TRACK, .2215, lambda p: True, lift=.020, disc=PLATE, bright=least_light, far_only=traffic, far_glass=False, extra=lambda: [wheel(True)], popup=turning_lamps()), build)


if __name__ == "__main__":
    export("testarossa")
