"""Saab 99 GL, the two-door saloon of 1982 to 1984. Run as in carkit.py.

Measured in ten photos of seven cars at once. What makes the shape: a windscreen bent like a visor, a bonnet that reaches down to
the crease in the flanks and carries two folds away from the ends of the air intake, wings that narrow towards the nose,
a rear window laid back over a short sloping boot, and thick black bumpers.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from classic_wheels import mesh
from badges import circle
from family import *

AXLE, TRACK, RADIUS = 1.2365, .706, .312
SEAT_AT = (.345, -.124, .470)
FRONT, REAR = 2.008, -2.168
PLATE_TEXT = "4552 LV 78"
CENTRE = Curve((REAR, .812), (-2.152, .827), (-2.11, .847), (-2.02, .864), (-1.88, .893), (-1.76, .925), (-1.64, .959), (-1.58, .977), (-1.548, .990), (-1.50, 1.028), (-1.40, 1.112), (-1.30, 1.191), (-1.20, 1.264), (-1.12, 1.318), (-1.06, 1.350), (-1.00, 1.370),
               (-.90, 1.383), (-.70, 1.390), (-.40, 1.392), (-.20, 1.388), (0, 1.381), (.15, 1.373), (.30, 1.363), (.40, 1.353), (.46, 1.340), (.507, 1.319), (.60, 1.238), (.70, 1.150), (.80, 1.058), (.88, .981), (.909, .955), (.93, .934), (.955, .918),
               (1.00, .908), (1.08, .899), (1.23, .885), (1.42, .869), (1.55, .856), (1.68, .837), (1.78, .817), (1.882, .792), (1.94, .770), (1.975, .752), (2.00, .730), (FRONT, .715))
WIDTH = Curve((REAR, .663), (-2.10, .685), (-2.00, .712), (-1.90, .736), (-1.75, .762), (-1.56, .782), (-1.30, .795), (-1.00, .803), (-.40, .805), (.10, .804), (.66, .797), (.90, .793), (1.20, .784), (1.40, .771), (1.55, .756), (1.66, .740), (1.77, .716), (1.89, .673), (1.97, .645), (FRONT, .628))
# The crease along the flank. In front the bonnet's gap follows it.
CREASE = Curve((REAR, .728), (-2.10, .730), (-1.70, .734), (-.40, .736), (.40, .732), (.85, .731), (1.10, .731), (1.35, .730), (1.50, .727), (1.65, .721), (1.80, .711), (1.92, .702), (FRONT, .698))
BOTTOM = Curve((REAR, .420), (-2.00, .360), (-1.70, .300), (-1.50, .245), (1.50, .245), (1.75, .300), (1.95, .360), (FRONT, .380))
SILL = Curve((REAR, .452), (-2.00, .400), (-1.70, .345), (-1.55, .312), (1.52, .312), (1.58, .385), (1.66, .398), (1.80, .404), (1.95, .425), (FRONT, .432))
STRIP = .466   # the middle of the mouldings
RAISED = .012  # the photos show the body this much higher over its wheels than the lines here


def w(inward, front=0.0, back=0.0, high=0.0):
    """Half width, `inward` less than at the widest. front, back: how much more the ends narrow. high: the same for the cabin."""
    return lambda y: WIDTH(y) - inward - front * smooth(1.10, 1.60, y) - back * smooth(-1.20, -1.70, y) - high * (.012 * smooth(-.05, .50, y) + .020 * smooth(-.70, -1.15, y))


def over(d):
    return lambda y: CREASE(y) + d


def share(t):
    return lambda y: SILL(y) + (CREASE(y) - SILL(y)) * t


LINES = [Line(BOTTOM, w(.070), 1), Line(lambda y: BOTTOM(y) + .018, w(.046), 1, fine=True), Line(lambda y: SILL(y) - .010, w(.026), 1, fine=True), Line(SILL, w(.0205, .016, .008), 2, True), Line(share(.18), w(.0150, .016, .008), 2, fine=True), Line(share(.42), w(.0110, .014, .006), 2),
         Line(share(.64), w(.0040, .008, .003), 2), Line(share(.84), w(0, .002), 2), Line(over(-.0060), w(.0010), 1, True, fine=True), Line(over(-.0020), w(.0032), 1, fine=True), Line(over(.0012), w(.0070), 1, True), Line(over(.035), w(.0115), 2), Line(over(.070), w(.0215), 2, fine=True),
         Line(over(.108), w(.0360), 1), Line(over(.143), w(.0510), 1, fine=True), Line(over(.168), w(.0660), 1, True), Line(over(.186), w(.0920), 1, True), Line(.96, w(.1060), 1), Line(1.02, w(.1265), 1, fine=True), Line(1.11, w(.1575, high=.3), 2), Line(1.206, w(.1930, high=.7), 1),
         Line(1.27, w(.2150, high=1), 1), Line(1.33, w(.2400, high=1), 1), Line(1.45, w(.3150, high=1), 1)]


def foot(a):
    """Where the windscreen starts, a from the middle: it runs back to the sides like a visor, as far as the pillars."""
    a = min(a, .665)
    return .909 - 1.36 * a ** 4 - .03 * a * a


def head(a):
    return .507 - 3.4 * min(a, .62) ** 6


def along(a, y):
    """The point of the centre line that belongs to a point beside it."""
    return y if not -.20 < y < 1.02 else float(np.interp(y, [-.20, head(a), foot(a), 1.02], [-.20, .507, .909, 1.02]))


def bent(a, y):
    """How far a station of the mesh lies further back at the side: it follows the bend of the windscreen, so that its foot and its top run along the mesh."""
    if not -.20 < y < 1.40:
        return 0.0
    return (y - float(np.interp(y, [-.20, .507, .909, 1.40], [-.20, head(a), foot(a), 1.40]))) * (1 - smooth(.725, .785, a))


CROWN = Curve((REAR, .080), (-1.60, .080), (-1.55, .110), (-1.487, .200), (-1.42, .220), (-1.30, .280), (-1.10, .300), (-1.00, .270), (-.85, .240), (.30, .230), (.507, .150), (.909, .140))
FOLD_X = Curve((.94, .392), (1.15, .356), (1.40, .350), (1.70, .350))
# How far the bonnet lies below its centre line: over the length, at so many metres from the middle.
BESIDE = (0, .215, .36, .45, .55, .62, .68, .74)
SAG = [(.95, (0, -.004, -.010, -.018, -.034, -.047, -.058, -.075)), (1.20, (0, -.004, -.013, -.019, -.030, -.041, -.052, -.070)), (1.50, (0, -.010, -.024, -.031, -.042, -.054, -.074, -.106)), (1.70, (0, -.010, -.025, -.033, -.046, -.063, -.087, -.122)),
       (1.85, (0, -.009, -.021, -.031, -.049, -.067, -.090, -.115)), (1.93, (0, -.006, -.013, -.022, -.040, -.054, -.075, -.10)), (2.01, (0, -.004, -.009, -.014, -.022, -.030, -.040, -.055))]
SAGS = [(y, Curve(*zip(BESIDE, row))) for y, row in SAG]


def sag(a, y):
    k = min(max(sum(y >= s[0] for s in SAGS) - 1, 0), len(SAGS) - 2)
    (y0, c0), (y1, c1) = SAGS[k], SAGS[k + 1]
    t = min(max((y - y0) / (y1 - y0), 0), 1)
    z = c0(a) + (c1(a) - c0(a)) * t
    if a > BESIDE[-1]:
        z -= (a - BESIDE[-1]) * .40
    # The fold: outside it the bonnet lies a little higher, less and less towards the nose.
    f = FOLD_X(y)
    return z + .0080 * smooth(.93, 1.0, y) * (1 - smooth(1.15, 1.72, y)) * smooth(f - .004, f + .008, a) * (1 - smooth(f + .02, f + .22, a))


def ahead_of(y):
    return smooth(1.60, FRONT, y)


def top(x, y):
    a = abs(x)
    y -= bent(a, y) + ahead_of(y) * .17 * a * a
    s = along(a, y)
    hood = smooth(foot(a) + .02, 1.05, y)
    return CENTRE(s) - (1 - hood) * CROWN(min(s, .909)) * a ** 3 + (hood * sag(a, y) if hood else 0)


def corner(y):
    return float(np.interp(y, [REAR, -1.70, -1.45, -1.25, -1.08, -.90, -.40, .20, .40, .60, .90, 1.10, 1.70, 1.90, FRONT], [.030, .055, .050, .050, .060, .050, .042, .036, .020, .018, .038, .052, .050, .030, .014]))


HALF = Curve((.94, .705), (1.20, .700), (1.55, .680), (1.75, .645), (1.90, .620), (FRONT, .610))


def across(y):
    """Columns of the top, from the edge to the middle. On the bonnet three of them follow the fold."""
    k, f, h = smooth(.70, .94, y), FOLD_X(y), HALF(y)
    at = [.480 + (1 - (f + .010) / h - .480) * k, .520 + (1 - (f + .001) / h - .520) * k, .560 + (1 - (f - .008) / h - .560) * k]
    return [0, .03, .07, .12, .18, .25, .33, .40, *at, .70, .84, 1]


LEAN_F = Curve((.30, .060), (.40, .036), (.50, .018), (.53, .012), (.60, .006), (.69, .004), (.705, 0), (.80, 0))
LEAN_B = Curve((.35, .100), (.45, .060), (.50, .042), (.534, .030), (.575, .014), (.614, .007), (.66, .003), (.70, .004), (.735, .012), (.77, .018), (.797, .030), (.812, .036), (.90, .036))


def warp(x, y, z):
    b = smooth(-1.95, -2.13, y)
    y -= bent(abs(x), y) * smooth(.60, .78, z) + ahead_of(y) * .17 * x * x + smooth(1.88, FRONT, y) * LEAN_F(z)
    y += b * (.056 * x * x + LEAN_B(z))
    return x, y, z


STATIONS = [*np.linspace(REAR, -2.08, 11), *np.linspace(-2.05, -1.66, 9), *np.linspace(-1.62, -1.554, 4), -1.546, *np.linspace(-1.53, -1.46, 4), *np.linspace(-1.42, -1.14, 8), *np.linspace(-1.11, -.94, 8), *np.linspace(-.86, .10, 11), *np.linspace(.17, .44, 9), .475, .500, .511, *np.linspace(.54, .88, 14), .904, .914, *np.linspace(.93, 1.05, 7), *np.linspace(1.08, 1.66, 15), *np.linspace(1.71, FRONT, 19)]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .012, .012)


def arch(line):
    """An arch from its front foot to its rear foot, with feet that reach below the sill."""
    pts = smooth_line(line, 3)
    return [Vector((pts[0].x, .235))] + pts + [Vector((pts[-1].x, .235))]


ARCH_F = [(1.614, .330), (1.593, .425), (1.550, .498), (1.500, .561), (1.450, .609), (1.400, .644), (1.350, .666), (1.300, .679), (1.239, .685), (1.150, .677), (1.100, .666), (1.050, .644), (1.000, .613), (.950, .564), (.886, .500), (.857, .436), (.846, .340)]
ARCH_B = [(-.845, .340), (-.865, .425), (-.905, .500), (-.940, .545), (-1.000, .597), (-1.050, .624), (-1.150, .658), (-1.225, .663), (-1.350, .645), (-1.430, .602), (-1.500, .540), (-1.550, .490), (-1.592, .390), (-1.612, .330)]
DOOR_GLASS = [(.300, 1.268, .012), (.352, 1.222, .012), (.440, 1.088, .010), (.418, .926, .010), (-.322, .926, .012), (-.366, 1.270, .012)]
REAR_GLASS = [(-.402, .928, .012), (-.456, 1.271, .012), (-.925, 1.264, .035), (-1.010, 1.205, .06), (-1.100, 1.075, .06), (-1.124, 1.010, .04), (-1.095, .964, .03), (-1.020, .944, .04)]
SCREEN = mirror_x([(0, 1.314, .5), (.26, 1.309, .3), (.47, 1.300, .10), (.568, 1.280, .030), (.634, 1.090, .30), (.682, .916, .035), (.52, .938, .3), (.30, .952, .4), (0, .957, .5)])
BACKLIGHT = mirror_x([(0, 1.350, .5), (.26, 1.346, .3), (.42, 1.328, .12), (.532, 1.268, .10), (.602, 1.150, .30), (.640, 1.015, .035), (.52, .990, .3), (.30, .992, .4), (0, .994, .5)])
CAR = Family(COACH, (arch(ARCH_F), arch(ARCH_B)), [DOOR_GLASS, REAR_GLASS], SCREEN, BACKLIGHT, (-1.34, .79, .260, (-.80, .60)), .48, .304, (0, .027, .034), (None, None, None), .012, .035, lips=(None, None), rubber=(TIRE, TIRE), bowed=True)
LEFT = Frame((-1.2, 0, 0), (0, 1, 0), (1, 0, 0))
LID = Frame((0, -1.9, .9), (1, 0, 0), (0, .8, -.6), (0, .6, .8))   # from behind and above
CORNER_F = Frame((.9, 1.85, 0), (-math.sin(.65), math.cos(.65), 0), (-math.cos(.65), -math.sin(.65), 0))


def seen(frame, *points):
    """Points in space on a drawing board."""
    return [((Vector(p) - frame.o).dot(frame.u), (Vector(p) - frame.o).dot(frame.v)) for p in points]


def grow(line, d):
    """An outline of (y, z, radius), d further out on every side."""
    pts = [Vector(p[:2]) for p in line]
    n = len(pts)
    turn = sum(a.cross(b) for a, b in zip(pts, pts[1:] + pts[:1])) > 0
    out = []
    for i, p in enumerate(pts):
        s, t = (p - pts[i - 1]).normalized(), (pts[(i + 1) % n] - p).normalized()
        q = Vector((s.y, -s.x)) + Vector((t.y, -t.x))
        q = (q if turn else -q).normalized()
        k = max(abs(q.dot(Vector((s.y, -s.x)))), .5)
        out.append((*(p + q * (d / k)), line[i][2] + d))
    return out


def frames(skin):
    """Black rubber round the glass, the painted frame of the door between two black lines, a black post, and the plate the mirror stands on."""
    # Below the windows runs one black strip.
    # The rubber stays black in the sun only as TIRE. Below the windows it is one strip.
    out = [ribbon(skin, SIDE_R, rounded(line, .012), .019, TIRE, .0020, True, .03, crown=.003) for line in (DOOR_GLASS, REAR_GLASS)]
    out += [ribbon(skin, SIDE_R, [(.600, .9105), (.200, .9125), (-.400, .9135), (-.700, .9180), (-.900, .9270), (-1.020, .9400), (-1.085, .9580)], .024, TIRE, .0032, step=.03, crown=.002),
           patch("post", skin, SIDE_R, rounded([(-.316, .912), (-.412, .912), (-.468, 1.2805), (-.360, 1.2805)], .003), TIRE, .0024, .03), seam(skin, SIDE_R, [(-.383, .908), (-.408, 1.284)], .004, TRIM, n=0),
           patch("panel", skin, SIDE_R, rounded([(.405, .908), (.618, .908), (.604, .934), (.446, 1.098), (.430, 1.098)], .008), TIRE, .0050, .02),
           ribbon(skin, SIDE_R, [(-.3085, .930), (-.3500, 1.262)], .0045, RIM, -.0060, step=.05)]
    rail = eaves(COACH, smooth_line([(.590, .965), (.473, 1.118), (.389, 1.236), (.362, 1.272), (.328, 1.296), (.280, 1.306), (.100, 1.313), (-.400, 1.314), (-.800, 1.309), (-1.000, 1.299), (-1.110, 1.286)], 5), .018)
    return out + [ribbon(skin, SIDE_R, rail, .0085, TIRE, .0020, step=.02, crown=.001)]


def dish(skin, frame, spot, r, deep, material=PAINT, n=28):
    """The rim of a round hollow in the paint, as a soft ring of shade."""
    at, nor, _ = frame.shoot(skin, spot)
    return turned([(.0006, r), (.0022, r * .93), (.0010, r * .86), (-deep, r * .80)], n, material, at, nor)


def doors(skin):
    front = [(.624, .912), (.652, .893), (.664, .848), (.672, .780), (.673, .729), (.670, .648), (.665, .500), (.662, .317)]
    post = [(-.387, .905), (-.393, .828), (-.394, .750), (-.388, .724), (-.378, .655), (-.366, .595), (-.350, .500), (-.336, .415), (-.311, .317)]
    out = lines(skin, SIDE_R, front, post) + [seam(skin, SIDE_R, [(y, .3135) for y in np.linspace(.662, -.311, 11)], .006, n=0)]
    # A thick black grip that reaches back from a round hollow to the lock.
    rows = []
    for y, z, high, out_ in ((-.150, .846, .010, .012), (-.162, .845, .019, .023), (-.245, .839, .022, .028), (-.326, .829, .026, .024), (-.342, .824, .020, .012)):
        at, nor = SIDE_R.shoot(skin, (y, z))[:2]
        rows.append([at + nor * d + Vector((0, 0, u * high)) for u, d in ((-.42, -.004), (-.5, out_ * .55), (-.32, out_), (.32, out_), (.5, out_ * .55), (.42, -.004))])
    out.append(solid_strip(rows, TRIM))
    at, nor = SIDE_R.shoot(skin, (-.331, .806))[:2]
    out += [turned([(-.004, .0155), (.014, .0145), (.017, .0125), (.016, 0)], 18, TRIM, at, nor), turned([(.0162, .0075), (.0175, .007), (.0175, 0)], 12, RIM, at, nor)]
    return out


def solid_strip(rows, material):
    m, n = len(rows[0]), len(rows)
    vs = [v for r in rows for v in r]
    fs = [[i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k] for i in range(n - 1) for k in range(m - 1)] + [list(range(m)), list(range((n - 1) * m, n * m))]
    return solid(make("strip", vs, fs, material))


def moulding(skin, *spans):
    """Black mouldings with a bright strip. spans: their ends as (rear, front, slant of the rear end, slant of the front end)."""
    out = []
    for a, b, sa, sb in spans:
        rows = []
        for t in np.linspace(0, 1, 7):
            row = []
            for u, d in ((-.034, -.002), (-.033, .006), (-.026, .010), (.026, .010), (.033, .006), (.034, -.002)):
                k = (.034 - u) / .068   # 0 at the upper edge, 1 at the lower
                y = (a + sa * k) * (1 - t) + (b + sb * k) * t
                row.append(SIDE_R.shoot(skin, (y, STRIP + u))[0] - SIDE_R.d * d)
            rows.append(row)
        out.append(solid_strip(rows, TIRE))
        out.append(ribbon(skin, SIDE_R, [(a + sa * .7 + .006, STRIP - .018), (b + sb * .7 - .006, STRIP - .018)], .013, RIM, .0112, step=.08, crown=.0015))
    return out


VENT = [((-1.204 - .0243 * i, .884), (-1.146 - .0249 * i, .808)) for i in range(11)]


def vents_of(skin):
    """The slots in the rear pillar, where the air leaves the cabin."""
    out = []
    for (y0, z0), (y1, z1) in VENT:
        out.append(ribbon(skin, SIDE_R, [(y0, z0), (y1, z1)], .0145, TIRE, .0014, step=.03))
    return out


def bonnet(skin):
    side = [(.630, .897), (.700, .890), (.900, .872)]
    out = [seam(skin, SIDE_R, [(y, CREASE(y) + .004) for y in np.linspace(.676, 1.925, 34)], .0062, TIRE, n=0)]
    # Behind, the bonnet ends at the black intake below the screen.
    out.append(seam(skin, FROM_TOP, [(.392, .950), (.460, .925), (.520, .890), (.610, .804), (.668, .706), (.716, .630)], .0045))
    out = both(out)
    back, front = lambda x: .938 - .13 * x * x, lambda x: 1.004 - .32 * x * x
    xs = np.linspace(-.375, .375, 17)
    out.append(patch("cowl", skin, FROM_TOP, rounded([(x, front(x)) for x in xs] + [(.396, .944, .012), (.390, .916, .012)] + [(x, back(x)) for x in xs[::-1]] + [(-.390, .916, .012), (-.396, .944, .012)], .002), TIRE, .0060, .02))
    for x in np.linspace(-.205, .205, 19):
        if abs(x) > .012:
            out.append(ribbon(skin, FROM_TOP, [(x, back(x) + .010), (x, front(x) - .010)], .0055, TRIM, .0090, step=.03, crown=.002))
    at, nor, _ = FROM_TOP.shoot(skin, (0, 1.165))
    out.append(box(at + nor * .003, (.024, .017, .010), TRIM, .004, 2))
    return out + wiper(skin, ((.284, .962, -.217, 1.004), (-.217, .960, -.549, .966)), size=.0055)


FACE = rounded([(-.602, .690, .010), (-.598, .575, .10), (-.548, .527, .035), (0, .524, .5), (.548, .527, .035), (.598, .575, .10), (.602, .690, .010), (.30, .686, .4), (0, .684, .5), (-.30, .686, .4)], .01, 4)
FLASH = seen(CORNER_F, (.612, 1.925, .533), (.700, 1.812, .541), (.719, 1.787, .608), (.712, 1.742, .687), (.6275, 1.932, .686), (.636, 1.932, .607))


def shell(parts, panes):
    skin = CAR.shell(parts, panes, lambda skin: [pocket(skin, FROM_FRONT, FACE, lambda p: .034 + .036 * smooth(.330, .345, abs(p[0])), TRIM, .03), pocket(skin, FROM_BACK, rounded([(-.306, .530), (.306, .530), (.300, .706), (-.300, .706)], .012), .030, TRIM), *both([pocket(skin, SIDE_R, circle(.037, 24, -.198, .846), .014, PAINT, .02, draft=.006, lift=.002)])],
                     dark=[(TRIM, lambda c, n, z: abs(c.y) > 1.60 and c.z < SILL(c.y))])
    right = frames(skin) + doors(skin) + moulding(skin, (-1.975, -1.560, 0, -.030), (-.885, -.366, .025, 0), (-.345, .661, 0, 0), (.673, .868, 0, -.022), (1.550, 1.725, .018, 0)) + vents_of(skin)
    # The arches turn outwards. In front of the wheel the wing ends higher than the sill.
    right += [lip(skin, [p for p in smooth_line(a, 3) if p[1] >= (.392 if p[0] > 1.24 else .312)], rise=.010, width=.046, inner=.012, step=.055) for a in (ARCH_F, ARCH_B)]
    parts += both(right) + bonnet(skin)
    # Boot lid: its gaps run back along the edges and round the corners down to the lamps.
    lid = [seam(skin, LID, seen(LID, (.606, -1.488, 1.000), (.632, -1.525, .985), (.651, -1.600, .955), (.657, -1.700, .923), (.657, -1.800, .894), (.654, -1.900, .870), (.648, -2.000, .850), (.643, -2.070, .832), (.640, -2.110, .806), (.637, -2.128, .775), (.634, -2.134, .734)), .0045, n=4)]
    parts += both(lid) + [seam(skin, FROM_BACK, [(x, .734) for x in np.linspace(-.634, .634, 21)], .0055, TIRE, n=0)]
    # The filler cap, on the left only: a cone in a black ring, in a round hollow.
    spot = (-1.601, .843)
    at, nor, _ = LEFT.shoot(skin, spot)
    parts += [dish(skin, LEFT, spot, .064, .001), turned([(-.004, .051), (.012, .050), (.016, .046), (.015, .040), (.009, .038)], 28, TRIM, at, nor), turned([(.009, .038), (.016, .036), (.021, .012), (.022, 0)], 28, RIM, at, nor)]
    return skin


def lens(point, corners, material, bulge=.006, flutes=12, lift=.004, milky=False):
    rows = 10 if milky else 6
    o = quad_lens(lambda u, v, d: point(u, v, d + lift), corners, material, bulge, flutes, rows)
    if milky:
        frost(o, rows, 0)
        for i, p in enumerate(o.data.polygons):
            if i % rows in (0, rows - 1):
                p.material_index = 1   # leaning up or down, they would mirror the sky or the dark road
    return o


def face(parts, skin):
    """One dark panel from lamp to lamp: two wide openings with thin bars, three slanting slots on either side, and deep lamps."""
    ahead = on(skin, FROM_FRONT)
    slope = lambda x0, x1, z: x0 + (x1 - x0) * (.682 - z) / .147    # the openings narrow downwards
    # The openings are black to the bottom of the hollow. The panel is made of the strips around them.
    parts.append(area(ahead, [(-.262, .533), (.262, .533), (.300, .683), (-.300, .683)], TIRE, -.030, 16, 2))
    for z0, z1, n in ((.622, .681, 6), (.541, .610, 7)):
        for z in np.linspace(z0, z1, n + 2)[1:-1]:
            h = slope(.281, .220, z)
            parts.append(sweep_bar(ahead, h, z))
    pieces = [((-.300, .681), (.300, .681), .0075), ((-.262, .5355), (.262, .5355), .0085)]
    for (x0, z0), (x1, _), high in pieces:
        parts.append(area(ahead, [(x0, z0 - high / 2), (x1, z0 - high / 2), (x1, z0 + high / 2), (x0, z0 + high / 2)], PLASTIC, -.006, 16, 1))
    parts.append(beam(ahead, [(x, .616) for x in np.linspace(-.262, .262, 17)], .013, -.022, -.002, PLASTIC))
    for s in SIDES:
        parts.append(beam(ahead, [(s * x, .616) for x in np.linspace(.052, .256, 9)], .0040, -.004, .001, RIM))
    right = []
    # Between the slots stand ribs that lean with the edges of the openings.
    for x0, x1, wide in ((.2845, .2235, .012), (.3015, .2395, .0055), (.3155, .2535, .0055), (.3335, .2705, .012)):
        right.append(beam(ahead, [(x0, .684), ((x0 + x1) / 2, .6085), (x1, .533)], wide, -.026, -.003, PLASTIC))
    # The panel around the lamp: flat beside the slots, then a hollow that the lamp stands in.
    right.append(area(ahead, [(.283, .528), (.336, .524), (.342, .689), (.342, .689)], PLASTIC, -.0065, 4, 3))
    right += lamp(ahead)
    parts += both(right)
    parts += [badges.word(badges.Place(ahead(0, .613, .004), (0, 1, 0)), "SAAB", .0205, RIM, .084, -.004, .007, .035)]


def beam(point, line, wide, back, front, material):
    """A straight bar with a flat face along a line on the drawing board, from the depth `back` to `front`."""
    rows, n = [], len(line)
    for i, p in enumerate(line):
        t = (Vector(line[min(i + 1, n - 1)]) - Vector(line[max(i - 1, 0)])).normalized()
        q = Vector((-t.y, t.x)) * (wide / 2)
        a, b = Vector(p) - q, Vector(p) + q
        rows.append([point(*a, back), point(*a, front), point(*b, front), point(*b, back)])
    return solid_strip(rows, material)


def sweep_bar(point, half, z):
    return beam(point, [(x, z) for x in np.linspace(-half, half, 13)], .0032, -.024, -.012, PLASTIC)


LAMP_AT = [(.352, .553), (.566, .553), (.566, .669), (.352, .669)]


def lamp(ahead):
    """It looks straight ahead: its inner end stands deeper in the panel, which sweeps back. Carries the headlamp wiper along its inner edge."""
    point = lambda u, v, d: Vector((u, 1.9440 + d - .06 * (v - .61), v))
    out = square_lamp(point, LAMP_AT, .030, .006, .010, .008, 20, TRIM)
    line = rounded(LAMP_AT, .030, 5)
    line = line + line[:1]
    out.append(sheet([[point(*p, .008), point(*p, -.040)] for p in line], TRIM, Vector((0, 0, 0)) + Vector((1, 0, 0))))
    # Saab headlamp wiper: pivot inboard of the bezel, horizontal silver arm, upright black blade resting on the inner side of the lens.
    pivot = ahead(.337, .611, -.0065)
    y_arm = max(pivot.y + .014, 1.964)
    wiper_ = [turned([(-.010, .0075), (.006, .0072), (.012, .0045), (.014, 0)], 10, TRIM, pivot, (0, 1, 0)),
              tube([pivot + Vector((0, .008, 0)), Vector((.337, y_arm, .611)), Vector((.378, y_arm, .611))], .0024, RIM, 6),
              tube([Vector((.378, y_arm - .003, .572)), Vector((.378, y_arm - .004, .650))], .0022, RIM, 5),
              tube([Vector((.378, y_arm - .007, .560)), Vector((.378, y_arm - .008, .662))], .0030, TIRE, 5)]
    out += badges.marked(2)(lambda: wiper_)()
    return out


def flashers(skin):
    """Amber over clear, bent around the corner, in a black frame."""
    point = on(skin, CORNER_F)
    low_f, low_b, mid_b, top_b, top_f, mid_f = FLASH
    grown = [(p[0], p[1]) for p in grow([(*p, 0) for p in (low_f, low_b, mid_b, top_b, top_f, mid_f)], .0085)]
    return [patch("frame", skin, CORNER_F, rounded(grown, .008), TRIM, .0016, .02), lens(point, [mid_f, mid_b, top_b, top_f], AMBER, .013, 11, .006), lens(point, [low_f, low_b, mid_b, mid_f], REFLECTOR, .013, 11, .006, True)]


def rear(parts, skin):
    back = on(skin, FROM_BACK)
    top_z, mid_z, low_z = .705, .613, .534
    inner = lambda z: .312 + (.707 - z) * .14
    outer = lambda z: float(np.interp(z, [.534, .614, .705], [.655, .661, .657]))
    q = lambda x0, x1, z0, z1: [((x0 or inner)(z0) if callable(x0) or x0 is None else x0, z0), (x1(z0) if callable(x1) else x1, z0), (x1(z1) if callable(x1) else x1, z1), ((x0 or inner)(z1) if callable(x0) or x0 is None else x0, z1)]
    right = [area(back, [(inner(.530) - .005, .529), (outer(.534) + .005, .529), (outer(.705) + .005, .7095), (inner(.7095) - .004, .7095)], TRIM, .0015, 16, 8),
             lens(back, q(.462, outer, mid_z + .002, top_z), AMBER, .007, 9), lens(back, q(.366, .460, mid_z + .002, top_z), REFLECTOR, .006, 5, .004, True), area(back, q(inner, .364, mid_z + .002, top_z), RIM, .007, 3, 3),
             lens(back, q(inner, outer, low_z, mid_z - .003), TAIL, .007, 15), area(back, box_of(.432, .528, .552, .592), RED, .0135, 6, 2)]
    # A thin bright bead around the lamp and between its halves.
    bead = [(inner(top_z), top_z), (outer(top_z), top_z), (outer(mid_z), mid_z), (outer(low_z), low_z), (inner(low_z), low_z)]
    right += [ribbon(skin, FROM_BACK, bead, .0035, CHROME, .008, True, .03), ribbon(skin, FROM_BACK, [(inner(mid_z), mid_z), (outer(mid_z), mid_z)], .0032, CHROME, .0085, step=.03)]
    parts += both(right)
    # Between the lamps the plate stands in a black hollow. Below them a black strip closes the gap to the bumper.
    parts.append(patch("fill", skin, FROM_BACK, [(-.650, .490), (.650, .490), (.654, .5335), (-.654, .5335)], TIRE, .0022, .03))
    y = back(0, .612, -.030).y
    parts += number_plate(Vector((0, y - .010, .612)), True, TRIM, PLATE, (.500, .106), label=PLATE_TEXT)
    at, nor, _ = FROM_BACK.shoot(skin, (0, .786))
    parts += [patch("plate", skin, FROM_BACK, rounded(box_of(-.021, .021, .758, .815), .005), TRIM, .006, .02), turned([(.004, .0125), (.012, .0115), (.013, .008), (.011, 0)], 16, RIM, at, nor)]
    for x, text, wide in ((-.520, "SAAB", .146), (.446, "99 GL", .176)):
        parts += [badges.word(badges.spot(skin, FROM_BACK, (x, .776), True), text, .034, TRIM, wide, -.001, .006, .055, 1.06)]
    parts.append(tube([(-.44, -1.50, .285), (-.44, -1.72, .27), (-.47, -2.04, .285), (-.485, -2.180, .255), (-.490, -2.235, .205)], .021, PLASTIC, 12))


def front_beam(p, i, n):
    """A sloping top, a flat face with a groove for the bright line, and a lower edge that turns in."""
    k = smooth(1.75, 2.02, p.y)
    return [(.470, .125), (.494, .118), (.495, .060), (.488, .014), (.478, .003), (.441, 0), (.439, .003), (.430, .003), (.428, 0), (.385, .004), (.358, .016), (.348, .034), (.352, .125)]


def rear_beam(p, i, n):
    return [(.480, .125), (.503, .118), (.503, .055), (.496, .013), (.487, .002), (.450, 0), (.448, .003), (.436, .003), (.434, 0), (.395, .005), (.374, .018), (.366, .036), (.370, .125)]


BEAM_F = [(.768, 1.700), (.768, 1.790), (.760, 1.880), (.731, 1.965), (.672, 2.022), (.550, 2.072), (.300, 2.126), (0, 2.146)]
BEAM_B = [(.772, -1.975), (.768, -2.060), (.756, -2.140), (.717, -2.205), (.636, -2.243), (.450, -2.272), (.240, -2.292), (0, -2.300)]


def bumper(front, level=None):
    half, prof = (BEAM_F if front else BEAM_B), (front_beam if front else rear_beam)
    if level:
        half = [half[i] for i in (0, 2, 3, 4, 7)]
        full, keep = prof, (0, 1, 3, 9, 12) if level == "far" else (0, 2, 9, 12)
        prof = lambda p, i, n: [full(p, i, n)[j] for j in keep]
    o = wrap(plan(half, 0 if level else 4), prof, PLASTIC, bands=None if level else {6: RIM})
    if front:
        # The ends come to a point two thirds down.
        for v in o.data.vertices:
            k = 1 - smooth(1.70, 1.80, v.co.y)
            v.co.y += k * (.075 * max(v.co.z - .404, 0) / .09 + .05 * max(.404 - v.co.z, 0) / .05)
    return o


def bumpers(parts):
    parts += [bumper(True), bumper(False)]
    parts.append(box((0, -2.04, .410), (1.20, .28, .06), TRIM, .012, 1))
    # The apron below the front bumper, and flaps in front of the wheels.
    parts.append(wrap(plan([(.722, 1.630), (.712, 1.760), (.680, 1.850), (.600, 1.915), (.470, 1.955), (.240, 1.985), (0, 1.994)], 3), [(.375, .10), (.375, .004), (.290, 0), (.232, .010), (.214, .032), (.220, .10)], TIRE))
    parts += number_plate(Vector((0, 2.156, .405)), False, TRIM, PLATE, (.500, .106), label=PLATE_TEXT)
    # Mud flaps behind the wheels.
    parts += both([box((.690, -1.640, .235), (.205, .010, .200), TRIM, .003, 1, rot=(.10, 0, 0))])


def ringed(x, r0, r1, r2, r3, count, half, material, deep):
    """A pressed ring with `count` slots, r1 to r2 high and 2 * `half` radians wide, five faces to a sector on both edges."""
    vs, fs, ms = [], [], []
    n = lambda *p: (vs.append(p), len(vs) - 1)[1]
    step = math.tau / count
    for i in range(count):
        a = i * step
        edge = [-.5, -.3, -.1, .1, .3, .5]
        low, high = [n(*polar(x(r0), r0, a + step * e)) for e in edge], [n(*polar(x(r3), r3, a + step * e)) for e in edge]
        cut_ = .22
        ring = [(r1, -half), (r1, half), (r1 + (r2 - r1) * (1 - cut_), half), (r2, half * (1 - cut_)), (r2, -half * (1 - cut_)), (r1 + (r2 - r1) * (1 - cut_), -half)]
        b = [n(*polar(x(r), r, a + e)) for r, e in ring]
        inn = [n(*polar(x(r) - deep, r + (.002 if r < (r1 + r2) / 2 else -.002), a + e * .94)) for r, e in ring]
        fs += [[low[2], low[3], b[1], b[0]], [low[0], low[1], b[0], b[5]], [low[1], low[2], b[0]], [low[3], low[4], b[1]], [low[4], low[5], b[2], b[1]], [b[4], b[3], high[3], high[2]], [b[5], b[4], high[2], high[1]], [b[3], b[2], high[4], high[3]], [low[0], b[5], high[1], high[0]], [b[2], low[5], high[5], high[4]]]
        ms += [material] * 10
        for k in range(6):
            fs.append([b[k], b[(k + 1) % 6], inn[(k + 1) % 6], inn[k]])
            ms.append(material)
        fs.append(inn)
        ms.append(TIRE)
    o = mesh(vs, fs, ms)
    if sum(p.normal.x * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def wheel():
    """A pressed steel wheel in silver: six slots, a flat ring with a sharp shoulder, and a grey cap with four round holes."""
    t = .083
    tire = [(.060, .203), (.074, .219), (t, .240), (t, .262), (.077, .285), (.066, .302), (.050, .309), (.032, RADIUS), (.029, .304), (.024, .304), (.021, RADIUS)]
    face_x = Curve((.100, .046), (.118, .050), (.142, .048), (.186, .034))
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.069, 0, None), (.069, .074, PLASTIC), (.065, .082, PLASTIC), (.052, .092, PLASTIC), (.044, .094, TRIM), (.046, .100, RIM)], 30),
             ringed(face_x, .100, .143, .184, .188, 6, .205, RIM, .016),
             spin([(face_x(.188), .188, None), (.030, .190, RIM), (.036, .193, RIM), (.058, .195, RIM), (.063, .199, RIM), (.063, .206, RIM), (.056, .208, RIM), (-.062, .203, TRIM), (-.062, 0, TRIM)], 30)]
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        parts.append(turned([(0, .0165), (.0012, .0155), (.0012, 0)], 14, TIRE, (.0688, .047 * math.cos(a), .047 * math.sin(a)), (1, 0, 0)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts):
    cabin(parts, SEAT_AT, [math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6], .330, .895, .64, shelf=(-1.26, .915, .32))
    CAR.beside_wheels(parts)
    parts += looking_glass(.205, 1.235, (0, 1.300))


def traffic(level):
    if level == "far":
        stations = [REAR, -2.10, -1.88, -1.60, -1.53, -1.30, -1.07, -.30, .15, .36, .62, .90, 1.0, 1.40, 1.70, 1.88, 1.96, FRONT]
    else:
        stations = [REAR, -2.08, -1.55, -1.07, -.85, .15, .40, .62, .90, 1.40, 1.80, FRONT]
    parts, hull = CAR.light(level, stations)
    parts += [decal(hull, FROM_FRONT, [p[:2] for p in FACE[::2]], TRIM, .004), decal(hull, FROM_BACK, box_of(-.306, .306, .532, .706), TRIM, .004)]
    right = [decal(hull, FROM_FRONT, LAMP_AT, LAMP, .008), decal(hull, CORNER_F, [FLASH[5], FLASH[2], FLASH[3], FLASH[4]], AMBER, .005), decal(hull, CORNER_F, [FLASH[0], FLASH[1], FLASH[2], FLASH[5]], REFLECTOR, .005),
             decal(hull, FROM_BACK, box_of(.320, .656, .534, .612), TAIL, .005), decal(hull, FROM_BACK, box_of(.316, .464, .612, .706), REFLECTOR, .005), decal(hull, FROM_BACK, box_of(.464, .656, .612, .706), AMBER, .005)]
    if level == "far":
        right += [decal(hull, SIDE_R, [(b, STRIP - .032), (a, STRIP - .032), (a, STRIP + .032), (b, STRIP + .032)], TRIM, .004) for a, b in ((.85, -.366), (-.366, -.87), (-1.57, -1.97))]
        right += [decal(hull, SIDE_R, [(-1.146, .806), (-1.396, .806), (-1.450, .886), (-1.204, .886)], TRIM, .004), box((.790, .548, .968), (.138, .070, .110), TRIM)]
        parts.append(decal(hull, FROM_FRONT, box_of(-.258, .258, .609, .623), RIM, .009))
    parts += both(right)
    return raised(parts + [bumper(True, level), bumper(False, level), box((0, 2.158, .405), (.50, .012, .106), TRIM)])


def raised(objs):
    for o in objs:
        if o:
            o.data.transform(Matrix.Translation((0, 0, RAISED)))
    return objs


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    parts += both(flashers(skin))
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += door_mirror((.790, .548, .968), (.138, .070, .112), TRIM, (.690, .545, .935), bevel=.014)
    body, glass, rim = done(parts, panes, wheel())
    raised([body, glass])
    return body, glass, rim


if __name__ == "__main__":
    run(Spec("saab99", AXLE, RADIUS, .166, TRACK, .205, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False), build)
