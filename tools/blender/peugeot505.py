"""Peugeot 505 GR, the saloon of 1981 to 1984. Run as in carkit.py.

Measured in eight photos of five cars at once. What makes the shape: a bonnet whose front edge dips between big swept lamps,
two creases that converge on it, a flank that swells down to a soft step above the black mouldings, painted window
frames that end in a slanting black panel, and a boot lid with a ridge over wide lamps.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
import taxi as cab
from family import *

AXLE, TRACK, RADIUS = 1.3715, .725, .305
SEAT_AT = (.365, -.190, .500)
FRONT, REAR = 2.031, -2.350
PLATE_TEXT = "418 DQN 75"
CENTRE = Curve((REAR, .892), (-2.28, .908), (-2.11, .939), (-1.95, .963), (-1.78, .982), (-1.68, .990), (-1.63, .993), (-1.59, .997), (-1.55, 1.030), (-1.21, 1.357), (-1.16, 1.386), (-1.10, 1.403), (-1.00, 1.415),
               (-.85, 1.422), (-.50, 1.425), (-.20, 1.419), (0, 1.405), (.10, 1.389), (.17, 1.377), (.25, 1.361), (.36, 1.338), (.55, .966), (.70, .948), (.815, .945),
               (.85, .945), (.90, .947), (1.00, .951), (1.10, .948), (1.20, .939), (1.38, .910), (1.543, .872), (1.672, .829), (1.80, .782), (1.90, .748), (1.97, .724), (FRONT, .703))
WIDTH = Curve((REAR, .794), (-2.20, .808), (-1.82, .830), (-1.30, .848), (-1.00, .855), (-.50, .858), (.50, .858), (1.00, .857), (1.40, .851), (1.72, .829), (1.90, .802), (FRONT, .786))
# The flank: the lower edge of the swell, the ledge below it, and the lower edge of the bright strip under the windows.
SWELL = Curve((REAR, .676), (-1.62, .676), (-1.05, .657), (-.27, .645), (.25, .638), (1.08, .619), (FRONT, .612))
LEDGE = Curve((REAR, .646), (-1.63, .648), (-1.05, .628), (.25, .610), (1.08, .601), (FRONT, .594))
BELT = Curve((REAR, .862), (-2.20, .890), (-2.00, .917), (-1.75, .938), (-1.55, .951), (-1.39, .957), (-.30, .946), (.72, .925), (.90, .906), (1.20, .872), (1.40, .848), (1.60, .812), (1.80, .770), (1.97, .738), (FRONT, .730))
BOTTOM = Curve((REAR, .430), (-2.21, .390), (-2.05, .362), (-1.90, .349), (-1.70, .345), (-1.00, .342), (-.50, .338), (.76, .336), (1.00, .338), (1.72, .345), (1.85, .337), (FRONT, .334))
SILL = Curve((-1.72, .420), (-.95, .402), (-.27, .388), (.76, .376), (1.0, .369), (1.74, .378))
STRIP = Curve((-2.222, .594), (-1.65, .592), (-1.03, .583), (-.27, .574), (.77, .557), (1.04, .549))
CREASE = Curve((.80, .560), (1.00, .544), (1.20, .513), (1.40, .490), (1.60, .465), (1.80, .442), (FRONT, .408))


def fade(y):
    """Where the step in the flank is pressed: it runs out before the arches and the bumpers."""
    return max(smooth(-1.075, -1.035, y) * smooth(1.13, 1.06, y), smooth(-2.215, -2.165, y) * smooth(-1.60, -1.66, y))


def w(inward, dent=0.0, front=0.0):
    """Half width, `inward` less than at the widest. dent: how far the step goes in. front: how much more the end narrows."""
    return lambda y: WIDTH(y) - inward - dent * fade(y) + front * smooth(.30, .60, y)


def step(t):
    return lambda y: LEDGE(y) + (SWELL(y) - LEDGE(y)) * t


LINES = [Line(BOTTOM, w(.080), 1), Line(lambda y: BOTTOM(y) + .012, w(.058), 1, fine=True), Line(lambda y: SILL(y) - .005, w(.041), 1, fine=True), Line(SILL, w(.036), 2, True), Line(lambda y: SILL(y) + .075, w(.0190), 2),
         Line(lambda y: LEDGE(y) - .050, w(.0075), 2), Line(lambda y: LEDGE(y) - .006, w(.0030, .0010), 1, True, fine=True), Line(step(.16), w(.0022, .0095), 1, fine=True), Line(step(.45), w(.0012, .0078), 1, fine=True),
         Line(step(.78), w(.0004, .0022), 1, fine=True), Line(SWELL, w(0), 2), Line(lambda y: SWELL(y) + (BELT(y) - SWELL(y)) * .40, w(.0068), 2), Line(lambda y: SWELL(y) + (BELT(y) - SWELL(y)) * .70, w(.0325), 2),
         Line(lambda y: SWELL(y) + (BELT(y) - SWELL(y)) * .87, w(.0600), 2), Line(BELT, w(.0890), 1, True), Line(lambda y: BELT(y) + .022, w(.1050, 0, .004), 2), Line(1.06, w(.1370, 0, .010), 2), Line(1.18, w(.1810, 0, .012), 2),
         Line(1.30, w(.2320, 0, .008), 1), Line(1.45, w(.2950), 1)]

# How the bonnet lies beside its centre line: heights at the middle, halfway to the crease, on it, halfway to the gap and at the gap, over the length.
FOLDS = [(.80, 0, -.002, -.008, -.014, -.016), (1.0, 0, -.004, -.011, -.021, -.033), (1.2, 0, -.007, -.022, -.032, -.044), (1.4, 0, -.004, -.016, -.022, -.034), (1.6, 0, 0, 0, -.008, -.020), (1.8, 0, .006, .022, .024, .019),
         (1.92, 0, .003, .008, .022, .030), (FRONT, 0, .001, -.007, .020, .039)]


def fold(a, y):
    row = [float(np.interp(y, [f[0] for f in FOLDS], [f[k] for f in FOLDS])) for k in range(1, 6)]
    c, e = CREASE(y), float(np.interp(y, [.8, 1.2, 1.6, 1.8, FRONT], [.758, .746, .716, .708, .692]))
    at = [0, c / 2, c, (c + e) / 2, e]
    return row[4] + (row[4] - row[3]) / (at[4] - at[3]) * (a - e) if a > e else float(np.interp(a, at, row))


def top(x, y):
    a = abs(x)
    bow = float(np.interp(y, [-1.70, -1.58, -1.40, -1.21, -1.05, -.90], [0, -.08, -.155, -.17, -.09, 0]))
    z = CENTRE(y + bow * x * x)
    hood, boot = smooth(.55, .66, y), smooth(-1.57, -1.66, y)
    crown = float(np.interp(y, [-1.60, -1.40, -1.21, -1.05, -.90, .05, .20, .38, .60, .80], [.020, .040, .050, .075, .088, .088, .050, .030, .012, .005]))
    lid = float(np.interp(y, [REAR, -2.0, -1.7], [.004, .035, .038]))
    return z - (1 - max(hood, boot)) * crown * x * x + (hood * fold(a, y) if hood else 0) - boot * lid * x * x


# The screen and the rear edge of the bonnet, measured in a side view and two quarter photos.
GLASS_AT = Windscreen((.566, .246, 1.338, .035, .014), (.722, .768, .947, .105, .018), (.716, .838, .102), ((.758, .947), (.612, 1.338)), .026, (.030, .036))


def corner(y):
    return .030 - .012 * smooth(.45, .90, y) - .008 * smooth(1.60, 1.95, y) - .010 * smooth(-1.45, -1.70, y)


def across(y):
    """Columns of the top. On the bonnet one of them follows the crease."""
    t = 1 - CREASE(y) / .748 if y > .80 else .30
    k = smooth(.80, .95, y)
    t = .30 + (t - .30) * k
    return [0, .03, .08, .15, t - .07, t, t + .07, .47, .56, .66, .77, .89, 1]


LEAN_F = Curve((.30, .035), (.34, -.004), (.378, -.004), (.42, .030), (.47, .034), (.55, .024), (.660, .014), (.686, .010), (.700, 0), (.80, 0))
LEAN_B = Curve((.35, .190), (.42, .110), (.47, .060), (.55, .018), (.63, .010), (.782, .007), (.796, 0), (.812, 0), (.860, .010), (.905, .024))


def warp(x, y, z):
    f, b = smooth(1.60, FRONT, y), smooth(-1.85, -2.20, y)
    a = min(abs(x), .82)
    y -= f * (.112 * x * x + .070 * (a / .79) ** 14 + LEAN_F(z + .030 * smooth(.42, .70, a) * -1))
    y += b * (.085 * x * x + .040 * (a / .80) ** 20 + LEAN_B(z))
    return x, y, z


STATIONS = [*np.linspace(REAR, -2.24, 10), *np.linspace(-2.20, -1.73, 11), *np.linspace(-1.69, -1.12, 27), *np.linspace(-1.07, -.02, 20), *np.linspace(.05, .95, 36), *np.linspace(1.0, 1.66, 17), *np.linspace(1.71, FRONT, 19)]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .010, .012, screen=GLASS_AT)
COACH.valley = True

ARCH_F = smooth_line([(1.752, .25), (1.734, .381), (1.698, .443), (1.676, .505), (1.642, .557), (1.589, .610), (1.524, .650), (1.450, .677), (1.367, .687), (1.284, .679), (1.208, .651), (1.134, .601), (1.068, .536), (1.018, .456), (.974, .376), (.955, .25)], 2)
ARCH_B = smooth_line([(-.955, .25), (-.986, .402), (-1.011, .468), (-1.043, .526), (-1.090, .579), (-1.142, .619), (-1.205, .650), (-1.273, .667), (-1.346, .672), (-1.429, .669), (-1.508, .657), (-1.575, .630), (-1.625, .591), (-1.665, .539), (-1.719, .437), (-1.765, .25)], 2)
DOOR_GLASS = [(.590, .974, .012), (.500, 1.072, .10), (.350, 1.194, .30), (.200, 1.284, .20), (.060, 1.330, .20), (-.080, 1.344, .20), (-.302, 1.349, .010), (-.238, .970, .010)]
REAR_GLASS = [(-.354, .971, .010), (-.401, 1.351, .010), (-.933, 1.331, .012), (-1.212, .982, .012)]
SCREEN = GLASS_AT.outline()
BACKLIGHT = mirror_x([(0, 1.342, .5), (.26, 1.339, .3), (.553, 1.326, .035), (.678, 1.001, .028), (.34, 1.008, .3), (0, 1.010, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [DOOR_GLASS, REAR_GLASS], SCREEN, BACKLIGHT, (-1.46, .66, .260, (-.90, .62)), .50, .330, (.014, .026, .030), (None, .008, .008), .012, .030, (.009, .042), rubber=TIRE)
LEFT = Frame((-1.2, 0, 0), (0, 1, 0), (1, 0, 0))


def around(line, d, a, b):
    """The outline of a window, d further out, from the corner a to the corner b."""
    ring = [p[:2] for p in line]
    ring = ring[a:] + ring[:a]
    mid = Vector((sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)))
    out = []
    n = len(ring)
    for i, p in enumerate(ring):
        s, t = (Vector(p) - Vector(ring[i - 1])).normalized(), (Vector(ring[(i + 1) % n]) - Vector(p)).normalized()
        q = Vector((s.y + t.y, -s.x - t.x)).normalized()
        q = -q if q.dot(Vector(p) - mid) < 0 else q
        out.append(Vector(p) + q * (d / max(q.dot(Vector((t.y, -t.x)) if q.dot(Vector((t.y, -t.x))) > 0 else Vector((-t.y, t.x))), .5)))
    return out[:(b - a) % n + 1]


def frames(skin):
    """Bright trims round the glass, the gaps of the painted door frames, and the black panel behind them."""
    out = [ribbon(skin, SIDE_R, around(DOOR_GLASS, .012, 0, 7), .009, CHROME, .003, step=.03, crown=.002), ribbon(skin, SIDE_R, around(REAR_GLASS, .012, 0, 3), .009, CHROME, .003, step=.03, crown=.002),
           patch("panel", skin, SIDE_R, rounded([(-1.389, .961), (-1.272, .961), (-.968, 1.354), (-1.019, 1.349)], .006), TRIM, .003, .03),
           seam(skin, SIDE_R, [(-.301, .950), (-.354, 1.366)], .005, n=0), ribbon(skin, SIDE_R, [(-.902, .976), (-.905, 1.330)], .024, TRIM, .001, step=.04, crown=.004)]
    out.append(seam(skin, SIDE_R, eaves(COACH, smooth_line([*COACH.post(.028, .02, .84, 7), (.100, 1.349), (-.100, 1.361), (-.500, 1.368), (-.940, 1.359)], 5), .026), .006, n=0))
    out.append(ribbon(skin, SIDE_R, eaves(COACH, smooth_line([*COACH.post(.015, .04, .84, 7), (.100, 1.362), (-.100, 1.374), (-.500, 1.381), (-.900, 1.371), (-1.150, 1.334)], 6), .014), .011, PAINT, .006, step=.018, crown=.004))
    return out


def doors(skin):
    front = [(.722, .922), (.745, .892), (.759, .865), (.772, .800), (.782, .721), (.785, .636), (.783, .580), (.777, .513), (.757, .376)]
    post = [(-.301, .946), (-.296, .900), (-.281, .819), (-.263, .698), (-.254, .618), (-.255, .574), (-.258, .500), (-.267, .388)]
    back = [(-1.276, .957), (-1.284, .930), (-1.284, .901), (-1.272, .838), (-1.255, .755), (-1.244, .727), (-1.219, .709), (-1.177, .694), (-1.104, .650), (-1.051, .608), (-1.009, .554), (-.972, .491), (-.945, .402)]
    out = lines(skin, SIDE_R, front, post, back) + [seam(skin, SIDE_R, [(y, SILL(y) - .002) for y in np.linspace(.965, -.980, 14)], .006, n=0)]
    # A flap in the front half of a black recess, and the lock below the front one.
    for y, z in ((-.127, .844), (-1.083, .862)):
        out.append(patch("cup", skin, SIDE_R, rounded([(y - .067, z - .032), (y + .067, z - .032), (y + .067, z + .032), (y - .067, z + .032)], .009), TRIM, .0025, .03))
        at, nor = SIDE_R.shoot(skin, (y + .027, z))[:2]
        out.append(box(at + nor * .003, (.008, .062, .046), RIM, .004, 2))
    out.append(lock(skin, -.189, .769))
    return out


def moulding(skin, *spans):
    """Black mouldings with a thin bright line. spans: their ends as (rear, front, slant of the rear end, slant of the front end)."""
    out = []
    for a, b, sa, sb in spans:
        rows = []
        for t in np.linspace(0, 1, 7):
            row = []
            for u, d in ((-.031, -.002), (-.030, .006), (-.022, .009), (.022, .009), (.030, .006), (.031, -.002)):
                k = (.031 - u) / .062   # 0 at the upper edge, 1 at the lower
                y = (a + sa * k) * (1 - t) + (b + sb * k) * t
                row.append(SIDE_R.shoot(skin, (y, STRIP(y) + u))[0] - SIDE_R.d * d)
            rows.append(row)
        out.append(solid_strip(rows, TRIM))
        out.append(ribbon(skin, SIDE_R, [(a + sa * .6 + .012, STRIP(a) - .010), (b + sb * .6 - .012, STRIP(b) - .010)], .005, RIM, .0095, step=.10))
    return out


def solid_strip(rows, material):
    m, n = len(rows[0]), len(rows)
    vs = [v for r in rows for v in r]
    fs = [[i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k] for i in range(n - 1) for k in range(m - 1)] + [list(range(m)), list(range((n - 1) * m, n * m))]
    return solid(make("strip", vs, fs, material))


def bonnet(skin):
    side = [GLASS_AT.between(1, .706), (.740, .885), (.756, .940), (.760, 1.00), (.747, 1.20), (.733, 1.40), (.716, 1.60), (.700, 1.80), (.692, 1.90), (.686, 1.955)]
    out = both([seam(skin, FROM_TOP, side)])
    # The black grille below the screen, and its wipers.
    out.append(seam(skin, FROM_TOP, GLASS_AT.across(1, .706), n=0))
    out.append(patch("cowl", skin, FROM_TOP, [Vector(p) for p in GLASS_AT.across(.10, .530) + GLASS_AT.across(.94, .490)[::-1]], TIRE, .0026, .03))
    out += [ribbon(skin, FROM_TOP, GLASS_AT.across(t, .520 - .03 * t), .006, PLASTIC, .0044, step=.04) for t in (.30, .52, .74)]
    return out + wiper(skin, ((.050, .970, .535, 1.004), (-.535, .964, -.075, 1.008)), size=.0060)


def shell(parts, panes):
    # Hollow behind the grille and the lamps, or the paint breaks through them in the simpler versions. The number plate lies in a shallow recess.
    skin = CAR.shell(parts, panes, lambda skin: [pocket(skin, FROM_FRONT, [(-.372, .550), (.372, .550), (.402, .676), (-.402, .676)], .030, TRIM),
                                                 pocket(skin, FROM_BACK, [(-.366, .640), (.366, .640), (.372, .784), (-.372, .784)], .020, PAINT),
                                                 *both([pocket(skin, FROM_FRONT, [(.410, .556), (.764, .553), (.712, .706), (.431, .676)], .022, TRIM),
                                                        pocket(skin, FROM_BACK, [(.385, .635), (.786, .635), (.767, .783), (.385, .783)], .022, TRIM)])])
    right = frames(skin) + doors(skin) + moulding(skin, (-2.222, -1.645, .018, -.050), (-1.052, -.277, .045, 0), (-.254, .770, 0, -.005), (.797, 1.055, 0, -.045))
    right.append(ribbon(skin, SIDE_R, [(.706, .936), (.55, .941), (-.302, .957), (-1.268, .967)], .017, CHROME, .004, step=.05, crown=.004))
    parts += both(right) + bonnet(skin)
    # Boot lid: its gaps run back along the edges and down to the lamps.
    lid = lines(skin, FROM_TOP, [(.700, -1.572), (.706, -1.66), (.712, -1.78), (.724, -1.95), (.724, -2.12), (.704, -2.268)]) + lines(skin, FROM_BACK, [(.697, .886), (.696, .860), (.695, .800)], n=0)
    parts += both(lid) + [seam(skin, FROM_BACK, [(x, .7925) for x in np.linspace(-.690, .690, 23)], .005, n=0)]
    # The fuel flap, on the left only.
    parts.append(ribbon(skin, LEFT, rounded([(-1.728, .879), (-1.876, .879), (-1.899, .775), (-1.744, .772)], .022), .0045, TRIM, .0012, True, .02))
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


LAMP_AT = [(.403, .552), (.772, .549), (.717, .7145), (.425, .683)]


def face(parts, skin):
    """Big swept lamps, the grille with its outlined lion between them."""
    ahead = on(skin, FROM_FRONT)
    parts.append(patch("panel", skin, FROM_FRONT, [(-.386, .545), (.386, .545), (.404, .690), (.20, .696), (0, .697), (-.20, .696), (-.404, .690)], TRIM, .0015, .04))
    half = lambda z: .372 + (z - .550) * .235
    for z in np.linspace(.566, .664, 6):
        parts.append(strip(skin, FROM_FRONT, [(x, z) for x in np.linspace(-half(z), half(z), 13)], .0045, .012, PLASTIC, .08))
    for x in np.linspace(-.315, .315, 8):
        if abs(x) > .06:
            parts.append(strip(skin, FROM_FRONT, [(x * .985, .553), (x * 1.05, .677)], .0036, .011, PLASTIC, .08))
    parts.append(ribbon(skin, FROM_FRONT, [(-.407, .674), (-.402, .652), (-.381, .562), (-.372, .552), (-.350, .550), (.350, .550), (.372, .552), (.381, .562), (.402, .652), (.407, .674)], .009, RIM, .006, step=.05, crown=.003))
    parts += badges.lion(badges.Place(ahead(0, .611, .014), (0, 1, .10)), .108, TRIM, RIM, .005)
    right = [area(ahead, [(.384, .546), (.785, .543), (.722, .727), (.402, .6905)], TRIM, .0015, 18, 4), lens(ahead, LAMP_AT, LAMP, .009, 22, milky=True)]
    right.append(ribbon(skin, FROM_FRONT, [(.690, .7185), (.716, .7190), (.726, .710), (.779, .548)], .010, CHROME, .006, step=.025, crown=.003))
    parts += both(right)


def rear(parts, skin, taxi=False):
    back = on(skin, FROM_BACK)
    right = [area(back, [(.374, .625), (.802, .625), (.780, .793), (.374, .793)], TRIM, .0015, 18, 6),
             lens(back, [(.380, .687), (.667, .687), (.665, .789), (.379, .789)], TAIL, .006, 12), lens(back, [(.387, .629), (.669, .629), (.667, .684), (.381, .684)], REFLECTOR, .005, 12, milky=True),
             lens(back, [(.672, .629), (.798, .629), (.777, .789), (.670, .789)], AMBER, .006, 7)]
    parts += both(right)
    y = back(0, .706, 0).y
    parts += number_plate(Vector((0, y - .008, .706)), True, TRIM, PLATE, (.470, .104), label=PLATE_TEXT)
    at, nor, _ = FROM_BACK.shoot(skin, (0, .848))
    parts.append(turned([(-.004, .021), (.004, .021), (.008, .017), (.010, .012), (.020, .011), (.022, 0)], 20, CHROME, at, nor))
    for x, text, wide, high in ((-.505, "PEUGEOT", .205, .0235), (.440, "505", .180, .0290)):
        parts += badges.shadowed(badges.spot(skin, FROM_BACK, (x, .842), True), text, high, wide, RIM, .03, spacing=1.06)
    parts += badges.label(badges.spot(skin, FROM_BACK, (.615, .842), True), .098, .027, "GRD" if taxi else "GR", ink=PLATE, height=.0155, width=.060)
    parts.append(tube([(.470, -1.86, .330), (.540, -2.12, .362), (.570, -2.350, .366)], .023, PLASTIC, 12))


def front_beam(p, i, n):
    """A sloping top, a bright line and a face that leans in below it."""
    k = smooth(1.80, 2.02, p.y)
    return [(.536, .110), (.544 + .006 * k, .055), (.539 + .004 * k, .014), (.526, .003), (.507, 0), (.505, -.002), (.496, -.002), (.494, 0), (.455, .003), (.415, .012), (.390, .023), (.380, .038), (.386, .110)]


def rear_beam(p, i, n):
    k = smooth(-2.24, -2.36, p.y)
    low = .020 * (1 - k)
    return [(.622, .110), (.630, .050), (.625, .014), (.614, .003), (.591, 0), (.589, -.002), (.579, -.002), (.577, 0), (.540, .008), (.505 + low, .026), (.472 + low, .050), (.458 + low, .064), (.466 + low, .110)]


BEAM_F = [(.838, 1.712), (.834, 1.800), (.822, 1.870), (.800, 1.930), (.765, 1.972), (.700, 2.004), (.530, 2.045), (.270, 2.074), (0, 2.087)]
BEAM_B = [(.838, -2.190), (.838, -2.260), (.832, -2.318), (.808, -2.358), (.750, -2.379), (.600, -2.392), (.330, -2.407), (0, -2.413)]


def bumper(front, level=None):
    half, prof = (BEAM_F if front else BEAM_B), (front_beam if front else rear_beam)
    if level:
        half = [half[i] for i in ((0, 2, 4, 6, 8) if front else (0, 2, 4, 5, 7))]
        full, keep = prof, (0, 1, 3, 8, 12) if level == "far" else (0, 2, 9, 12)
        prof = lambda p, i, n: [full(p, i, n)[j] for j in keep]
    o = wrap(plan(half, 0 if level else 4), prof, PLASTIC, bands=None if level else {5: RIM})
    # The ends lean: at the front what is lower starts later, at the back earlier.
    for v in o.data.vertices:
        if front:
            v.co.y += .17 * max(.540 - v.co.z, 0) * (1 - smooth(1.76, 1.90, v.co.y))
        else:
            v.co.y -= .33 * max(v.co.z - .470, 0) * smooth(-2.27, -2.20, v.co.y)
    return o


def bumpers(parts):
    parts += [bumper(True), bumper(False)]
    parts += [box((0, 1.86, .37), (1.20, .26, .06), TRIM, .012, 1), box((0, -2.12, .440), (1.24, .26, .06), TRIM, .012, 1)]
    line = plan(BEAM_F, 4)
    xs, ys = zip(*sorted((p[0], p[1]) for p in line if p[0] >= 0 and p[1] > 1.95))
    face_at = Curve((.380, .038), (.415, .012), (.455, .003), (.494, 0))
    point = lambda u, v, d: Vector((u, float(np.interp(u, xs, ys)) - face_at(v) + d, v))
    right = [area(point, box_of(.447, .723, .426, .490), TRIM, .0015, 14, 3), lens(point, box_of(.549, .719, .431, .486), AMBER, .004, 9, .003), lens(point, box_of(.451, .546, .431, .486), REFLECTOR, .004, 6, .003, True)]
    parts += both(right)
    parts += number_plate(Vector((0, 2.097, .432)), False, TRIM, PLATE, (.470, .096), label=PLATE_TEXT)


def wheel():
    """A pressed steel wheel: ten slots round a wide bright cap that is domed in the middle."""
    t = .083
    tire = [(.064, .186), (.078, .204), (t, .226), (t, .252), (.078, .276), (.068, .293), (.052, .303), (.036, RADIUS), (.033, .298), (.026, .298), (.023, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.074, 0, None), (.074, .010, CHROME), (.069, .013, CHROME), (.068, .030, CHROME), (.061, .052, CHROME), (.053, .060, CHROME), (.054, .066, CHROME), (.054, .108, CHROME), (.048, .122, CHROME), (.041, .124, TRIM)], 32),
             vents(.041, .124, .158, 10, .52, RIM, .62),
             spin([(.041, .158, None), (.038, .164, RIM), (.046, .172, RIM), (.062, .178, RIM), (.068, .190, RIM), (.062, .193, RIM), (-.062, .188, TRIM), (-.062, 0, TRIM)], 32)]
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts):
    cabin(parts, SEAT_AT, [math.pi * 7 / 6, math.pi * 11 / 6], .335, .912, .69, shelf=(-1.36, .945, .34))
    CAR.beside_wheels(parts)
    parts += looking_glass(.115, 1.262, (0, 1.332))


SIGN_AT = (0.215, top(0, 0.215), 0.615)      # where a taxi's sign stands (see taxi.py)


def traffic(level, taxi=False):
    if level == "far":
        stations = [REAR, -2.28, -2.05, -1.67, -1.58, -1.20, -1.08, -.10, .16, .27, .52, .80, .92, 1.35, 1.68, 1.88, FRONT]
    else:
        stations = [REAR, -2.27, -1.63, -1.19, -1.00, .08, .26, .81, 1.40, 1.82, FRONT]
    parts, hull = CAR.light(level, stations)
    blacken(hull, lambda c, n, z: c.y > 1.75 and z < .42)   # so low, coarse facets of the apron would mirror the sky
    parts += [decal(hull, FROM_FRONT, [(-.379, .548), (.379, .548), (.409, .680), (-.409, .680)], TRIM, .004), decal(hull, FROM_BACK, box_of(-.24, .24, .654, .758), TRIM, .004)]
    right = [decal(hull, FROM_FRONT, [(.400, .550), (.782, .546), (.724, .716), (.424, .682)], LAMP, .005), decal(hull, FROM_BACK, box_of(.378, .667, .684, .790), TAIL, .005),
             decal(hull, FROM_BACK, box_of(.384, .667, .628, .684), REFLECTOR, .005), decal(hull, FROM_BACK, [(.667, .628), (.800, .628), (.778, .790), (.667, .790)], AMBER, .005 if level == "far" else .012),
             decal(hull, SIDE_R, [(-1.389, .960), (-1.270, .960), (-.966, 1.352), (-1.020, 1.347)], TRIM, .004)]
    if level == "far":
        right += [decal(hull, SIDE_R, [(b, STRIP(b) - .028), (a, STRIP(a) - .028), (a, STRIP(a) + .028), (b, STRIP(b) + .028)], TRIM, .004) for a, b in ((1.03, -.27), (-.27, -1.02), (-1.68, -2.20))]
        right.append(box((.870, .570, 1.002), (.150, .062, .104), TRIM))
    parts += both(right)
    return parts + [bumper(True, level), bumper(False, level), box((0, 2.106, .432), (.47, .012, .096), TRIM)] + (cab.light(*SIGN_AT, level) if taxi else [])


def build(taxi=False):
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin, taxi)
    bumpers(parts)
    interior(parts)
    parts += door_mirror((.872, .570, 1.002), (.150, .066, .108), TRIM, (.752, .590, .965), bevel=.013)
    if not taxi:
        parts.append(tube([(0, .150, 1.376), (0, .128, 1.398), (0, .085, 1.408), (0, -.560, 1.560)], .0030, TRIM, 5))      # the aerial, where a taxi has its sign
    else:
        parts += cab.roof_sign(skin, *SIGN_AT) + cab.permit(skin, 0.875, 0.720, "11 863") + cab.meter(0.330, 0.896)
    return done(parts, panes, wheel())


def export(taxi=False):
    global PLATE_TEXT
    PLATE_TEXT = "505 DPL 75" if taxi else "418 DQN 75"
    run(Spec("peugeot505_taxi" if taxi else "peugeot505", AXLE, RADIUS, .166, TRACK, .193, lambda p: True, lift=.016, far_only=lambda level: traffic(level, taxi), disc=RIM, far_glass=False), lambda: build(taxi))


if __name__ == "__main__":
    export()
