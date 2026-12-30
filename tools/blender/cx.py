"""Citroen CX 2400 Pallas, the first series of 1975 to 1984. Run as in carkit.py.

Measured in ten photos of five cars at once. What makes the shape: a long low bonnet that ends in two lids over the lamps,
one line from the windscreen over the roof to the edge of the boot, a rear window that is hollow from side to side, and a
flank that covers half of the rear wheel.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, TRACK, RADIUS = 1.4225, (.737, .680), .322
SEAT_AT = (.365, .120, .450)
FRONT, REAR = 2.330, -2.127
PLATE_TEXT = "7318 RS 75"
ROOF = Curve((-1.20, 1.312), (-1.00, 1.342), (-.80, 1.359), (-.50, 1.370), (-.20, 1.372), (.05, 1.366), (.20, 1.355), (.30, 1.344), (.38, 1.332), (.50, 1.310), (.70, 1.26))
HOOD = Curve((.60, .998), (.90, .977), (1.13, .957), (1.20, .951), (1.35, .934), (1.55, .908), (1.75, .880), (1.95, .845), (2.10, .799), (2.20, .752), (2.27, .701), (2.305, .661), (2.330, .624), (2.36, .572))
# The bright rails beside the rear window: how far out and how high. The glass between them hangs lower by DIP.
RAIL_X = Curve((-2.13, .572), (-2.04, .568), (-1.90, .556), (-1.70, .537), (-1.50, .513), (-1.30, .490), (-1.12, .472), (-1.00, .462))
RAIL_Z = Curve((-2.127, .908), (-2.110, .932), (-2.08, .951), (-2.04, .966), (-1.90, 1.028), (-1.70, 1.104), (-1.50, 1.180), (-1.30, 1.249), (-1.12, 1.305), (-1.00, 1.335))
DIP = Curve((REAR, 0), (-2.05, .003), (-1.95, .015), (-1.80, .042), (-1.65, .058), (-1.45, .066), (-1.30, .056), (-1.16, .028), (-1.09, .006), (-1.00, 0))
WIDTH = Curve((REAR, .722), (-2.05, .752), (-1.80, .786), (-1.60, .808), (-1.07, .843), (-.60, .859), (-.14, .861), (.50, .861), (1.11, .859), (1.42, .855), (1.70, .843), (1.90, .828), (2.15, .796), (2.26, .768), (FRONT, .738))
BOTTOM = Curve((REAR, .470), (-1.85, .468), (-1.75, .400), (-1.60, .290), (-1.40, .262), (1.02, .262), (1.20, .280), (1.60, .296), (1.80, .302), (2.00, .322), (FRONT, .336))
SILL = Curve((REAR, .492), (-1.85, .490), (-1.75, .430), (-1.60, .362), (-1.40, .343), (-1.05, .343), (0, .338), (1.02, .335), (1.60, .318), (1.78, .314), (1.95, .330), (FRONT, .348))
STRIP = Curve((-2.05, .612), (-1.60, .607), (-.60, .606), (.40, .602), (1.11, .597))


def w(inward, front=0.0):
    """Half width, `inward` less than at the widest. front: how much more the cabin narrows towards the windscreen."""
    return lambda y: WIDTH(y) - inward * (1 - .50 * smooth(1.95, FRONT, y)) - front * smooth(.10, .85, y) * smooth(1.45, 1.05, y)


def up(t):
    """A height between the widest place and the strip under the windows."""
    return lambda y: .60 + (BELT(y) - .60) * t


def low(t):
    return lambda y: SILL(y) + (.60 - SILL(y)) * t


LINES = [Line(BOTTOM, w(.090), 1), Line(SILL, w(.066), 1, True), Line(low(.05), w(.058), 1, fine=True), Line(low(.22), w(.034), 2), Line(low(.45), w(.0145), 2), Line(low(.70), w(.0030), 2, fine=True), Line(.60, w(0), 2),
         Line(up(.30), w(.0045), 2), Line(up(.60), w(.0200), 2), Line(up(.80), w(.0340), 2, fine=True), Line(up(.90), w(.0440, .006), 1, True), Line(up(1), w(.0850, .022), 1, True), Line(lambda y: BELT(y) + .040, w(.1080, .024), 1),
         Line(1.045, w(.1550, .022), 2), Line(1.154, w(.2100, .020), 2), Line(1.230, w(.2480, .014), 2, fine=True), Line(1.290, w(.2790, .006), 1), Line(1.45, w(.365), 1)]


# How far the ends lean back over the height. In front the lamps do and the grille between them stands upright.
LEAN_F = Curve((.30, .135), (.36, .080), (.42, .032), (.47, .004), (.54, 0), (.60, .014), (.65, .036), (.69, .058), (.72, .064), (.80, .067))
LEAN_B = Curve((.44, .075), (.49, .058), (.55, .042), (.70, .020), (.80, .008), (.86, 0), (.92, 0))


def nose_back(a, z):
    """How far the nose stands behind its middle."""
    return .280 * a * a + .035 * (a / .74) ** 14 + LEAN_F(z) * (smooth(.33, .43, a) if z > .54 else 1)


def warp(x, y, z):
    f, b = smooth(1.72, FRONT, y), smooth(-1.80, -2.10, y)
    a = min(abs(x), .78)
    return x, y - f * nose_back(a, z) + b * (.020 * a * a + .030 * (a / .73) ** 18 + LEAN_B(z)), z


def bonnet_z(a, y):
    """The bonnet and the wings: crowned, with a soft hollow on either side of the grille from which the lids over the lamps rise."""
    crown = float(np.interp(y, [.9, 1.15, 1.35, 1.55, 1.75, 1.95, 2.14, 2.25], [.125, .139, .135, .124, .135, .150, .185, .200]))
    z = HOOD(y) - crown * a * a
    z -= .036 * math.exp(-((a - .335) / .070) ** 2) * smooth(2.02, 2.29, y)
    return z - .55 * max(a - .70, 0) ** 1.5


def top(x, y):
    a = abs(x)
    if y > .60:
        # Where the skin stands before its ends are swept back.
        hood, f = .60 if y > 2 else .80, smooth(1.72, FRONT, y)
        for _ in range(14 if f else 1):
            hood = bonnet_z(a, y - f * nose_back(min(a, .78), hood))
        return hood
    if y > .02:
        return ROOF(y) - .150 * a * a
    t = smooth(-1.00, -1.12, y)
    roof = ROOF(max(y, -1.20)) - (.150 - .060 * smooth(-.50, -1.05, y)) * a * a
    if not t:
        return roof
    r = RAIL_X(y)
    out = max(a - r, 0)
    z = RAIL_Z(y) + (.007 * smooth(-2.02, -2.09, y) - DIP(y)) * (1 - min(a / r, 1) ** 2) - out * float(np.interp(y, [REAR, -2.04, -1.85, -1.3], [.62, .50, .26, .19])) - out * out * (.3 + 1.3 * smooth(-1.80, -2.04, y))
    return roof + (z - roof) * t


# The screen, bent back more and more towards its pillars, and the rear edge of the bonnet right at its seal. Measured in a side view and three quarter photos.
GLASS_AT = Windscreen((.530, .363, 1.308, .050, .014), (.703, .829, .937, .289, .024), (.708, .852, .922, .290, .033), ((.741, .937), (.568, 1.308)), .026, (.045, .036), level=(.60, .88), back=.50, ahead=.42, reach=1.05)


def corner(y):
    return .042 - .024 * smooth(.20, .60, y) + .016 * smooth(1.0, 1.3, y) - .016 * smooth(2.0, 2.3, y)


def across(y):
    """Columns of the top. Behind the roof one of them follows the rail beside the glass, on the nose three follow the edge of the lids."""
    back, nose = smooth(-.85, -1.05, y), smooth(1.0, 1.3, y)
    r = 1 - RAIL_X(max(min(y, -1.0), -2.127)) / (.600 + .012 * smooth(-1.9, -1.4, y) - .030 * smooth(-1.4, -1.1, y))
    a = [0, .05, .11, .18, .26, .34, .42, .50, .59, .70, .85, 1]
    b = [0, r * .5, r] + [r + .05 + (.95 - r) * k for k in (0, .09, .19, .30, .42, .55, .69, .84, 1)]
    c = [0, .06, .14, .22, .30, .37, .42, .465, .51, .57, .77, 1]
    return [p + (q - p) * back + (s - p) * nose for p, q, s in zip(a, b, c)]


# The lower edge of the bright strip under the windows. Ahead of the doors it goes over into the edge of the wings, which lies where flank and bonnet meet.
BELT = Curve((REAR, .895), (-2.05, .912), (-1.80, .918), (.68, .916), (1.0, .916), *[(y, top(WIDTH(y) - .064 * (1 - .50 * smooth(1.95, FRONT, y)), y - GLASS_AT.swept(.8, y)) + .007) for y in np.linspace(1.14, FRONT, 18)])
STATIONS = [*np.linspace(REAR, -2.02, 11), *np.linspace(-1.98, -1.66, 9), *np.linspace(-1.61, -1.20, 9), *np.linspace(-1.165, -1.02, 7), *np.linspace(-.95, .18, 22), *np.linspace(.24, 1.18, 40), *np.linspace(1.24, 1.98, 20), *np.linspace(2.03, FRONT, 17)]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .010, .014, screen=GLASS_AT)
COACH.valley, COACH.hollow = "deep", True
COACH.few = {"far": [0, .12, .38, .54, 1], "tiny": [0, .45, 1]}

ARCH_F = smooth_line([(1.772, .22), (1.768, .330), (1.757, .420), (1.737, .510), (1.683, .607), (1.590, .678), (1.490, .709), (1.376, .709), (1.270, .671), (1.187, .601), (1.127, .517), (1.076, .400), (1.056, .310), (1.050, .22)], 2)
SKIRT = [(-1.056, .20), (-1.056, .346), (-1.130, .357), (-1.230, .374), (-1.390, .416), (-1.560, .452), (-1.700, .480), (-1.800, .496), (-1.806, .30)]
ARCH_B = [Vector(p) for p in SKIRT]
WELL_B = [(-AXLE + .365 * math.cos(b), RADIUS + .365 * math.sin(b)) for b in np.linspace(0, math.pi, 13)]
DOOR_GLASS = [(.652, .938, .012), (.518, 1.058, .10), (.356, 1.193, .25), (.250, 1.252, .10), (.150, 1.277, .10), (-.236, 1.286, .012), (-.140, .938, .012)]
REAR_GLASS = [(-.226, .938, .012), (-.327, 1.285, .012), (-.859, 1.279, .012), (-.923, .938, .012)]
QUARTER = [(-1.094, .938, .012), (-.972, 1.260, .020), (-1.130, 1.222, .3), (-1.420, 1.142, .3), (-1.620, 1.076, .3), (-1.742, 1.024, .018), (-1.738, .975, .040), (-1.690, .940, .030)]
SCREEN = GLASS_AT.outline()
BACKLIGHT = mirror_x([(0, 1.266, .5), (.25, 1.272, .3), (.448, 1.282, .020), (.520, 1.062, .020), (.30, 1.038, .3), (0, 1.026, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [DOOR_GLASS, REAR_GLASS, QUARTER], SCREEN, BACKLIGHT, (-1.74, .97, .285, (-1.10, .66)), .47, .300, (.012, .026, .022), (None, .008, None), .012, .030, (.006, .034), foot=.30, rubber=TIRE, houses=0, bowed=True, kept=True)
LEFT = Frame((-1.2, 0, 0), (0, 1, 0), (1, 0, 0))
GUTTER = [*COACH.post(.014, .04, .90, 7), (.100, 1.324), (-.100, 1.330), (-.500, 1.326), (-.900, 1.307), (-1.100, 1.284), (-1.300, 1.236), (-1.550, 1.154), (-1.800, 1.046)]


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
        edge = Vector((t.y, -t.x))
        out.append(Vector(p) + q * (d / max(abs(q.dot(edge)), .5)))
    return out[:(b - a) % n + 1]


def on_posts(skin):
    """The name on the wide post, made once for each side: mirrored it reads backwards on the left."""
    out = []
    for f in (SIDE_R, SIDE_L):
        out += badges.label(badges.spot(skin, f, (-1.004, 1.018), lift=.0040), .066, .015, "Pallas", PLATE, TRIM, .0095, .044, lift=.002)
        out.append(badges.word(badges.spot(skin, f, (-1.000, 1.042), lift=.0040), "CX", .017, TRIM, .036, 0, .0015, .03))
    return out


def frames(skin):
    """Stainless frames round the glass, the wide post behind the rear door with its louvres, and the drip rail that runs on to the tip of the rear quarter window."""
    out = [ribbon(skin, SIDE_R, around(DOOR_GLASS, .0165, 0, 6), .021, CHROME, .004, step=.03, crown=.002), ribbon(skin, SIDE_R, around(REAR_GLASS, .0165, 0, 3), .021, CHROME, .004, step=.03, crown=.002),
           ribbon(skin, SIDE_R, around(QUARTER, .0155, 1, 7), .019, CHROME, .004, step=.025, crown=.002),
           patch("post", skin, SIDE_R, rounded([(-1.082, .932), (-.968, .932), (-.905, 1.300), (-.950, 1.291)], .004), RIM, .0035, .03),
           seam(skin, SIDE_R, [(-.167, .930), (-.285, 1.310)], .006, n=0), seam(skin, SIDE_R, [(-.961, .930), (-.896, 1.300)], .005, n=0)]
    out += [strip(skin, SIDE_R, [(-1.054 + (z - .945) * .30, z), (-.978 + (z - .945) * .17, z)], .0062, .0045, TRIM, .04) for z in np.linspace(.950, .998, 5)]
    line = eaves(COACH, smooth_line(GUTTER, 6), .012)
    out.append(ribbon(skin, SIDE_R, line, .013, CHROME, .007, step=.018, crown=.004))
    out.append(ribbon(skin, SIDE_R, [p - Vector((0, .0095)) for p in line], .008, TRIM, .002, step=.018))
    return out


def doors(skin):
    front = [(.812, .912), (.835, .893), (.872, .872), (.896, .850), (.911, .800), (.918, .700), (.931, .600), (.927, .450), (.925, .345)]
    post = [(-.165, .925), (-.160, .860), (-.154, .800), (-.143, .700), (-.140, .600), (-.140, .450), (-.149, .345)]
    back = [(-1.058, .926), (-1.076, .905), (-1.094, .860), (-1.092, .800), (-1.080, .700), (-1.062, .600), (-1.029, .450), (-1.006, .345)]
    skirt = [(-1.052, .348), (-1.138, .472), (-1.200, .545), (-1.245, .571), (-1.400, .580), (-1.560, .576), (-1.660, .566), (-1.735, .549), (-1.756, .522), (-1.762, .488)]
    out = lines(skin, SIDE_R, front, post, back, skirt)
    # Flat bright handles across round hollows, and the lock behind the front one.
    for y, z in ((-.010, .768), (-.888, .774)):
        at, nor = SIDE_R.shoot(skin, (y, z))[:2]
        out += [box(at + nor * .010, (.013, .206, .027), CHROME, .005, 2), box(at + nor * .0172, (.0016, .130, .006), RIM, .0006, 1), turned([(.015, .0105), (.0185, .0095), (.0165, .0070), (.0165, 0)], 14, CHROME, at + Vector((0, -.080, 0)), nor)]
        out += [box(at + nor * .003 + Vector((0, k * .086, 0)), (.014, .026, .020), CHROME, .004, 1) for k in SIDES]
    out.append(lock(skin, -.076, .829))
    return out


def moulding(skin, *spans):
    """A black strip with two bright lines. spans: their ends as (rear, front)."""
    out = []
    for a, b in spans:
        out.append(strip(skin, SIDE_R, [(a, STRIP(a)), (b, STRIP(b))], .025, .008, TRIM, .10))
        out += [ribbon(skin, SIDE_R, [(a + .016, STRIP(a) + u), (b - .006, STRIP(b) + u)], .0050, CHROME, .0090, step=.10) for u in (-.0065, .0065)]
    return out


def bonnet(skin):
    side = [GLASS_AT.between(1, .640), (.676, .985), (.700, 1.080), (.712, 1.200), (.714, 1.350), (.710, 1.550), (.702, 1.750), (.685, 1.950), (.671, 2.060), (.661, 2.130)]
    out = both([seam(skin, FROM_TOP, side)])
    # The intake for fresh air on the right: a flat hump that rises from the screen forwards and ends in a steep edge, with louvres in its top.
    p = on(skin, FROM_TOP)
    rows = []
    for t in np.linspace(0, 1, 9):
        left, right, h = .120 + .063 * t, .325 - .020 * t, .022 * t
        y = 1.200 + .455 * t
        rows.append([p(.119 + .016 * t, y + .04 - .010 * t, -.0008)] + [p(left + (right - left) * k, y + .025 * (1 - k), h + .0004) for k in np.linspace(0, 1, 5)] + [p(.326 + .007 * t, y + .004 * t, -.0008)])
    rows.append([p(.135, 1.726, -.0008)] + [p(.135 + .198 * k, 1.726 - .021 * k, -.0008) for k in np.linspace(0, 1, 5)] + [p(.333, 1.705, -.0008)])
    hump = sheet(rows, PAINT, Vector((0, 0, -1)))
    finish(hump, 14)
    out.append(hump)
    top_of = Skin(hump)
    for y in np.linspace(1.295, 1.425, 8):
        out.append(ribbon(top_of, FROM_TOP, [(.158, y + .012), (.286, y)], .0085, TIRE, .0012, step=.05))
    return out + wiper(skin, ((.010, .984, .540, .998),), size=.0062)


def beside_glass(c, y0, y1):
    return y0 < c.y < y1 and abs(c.x) < RAIL_X(c.y) - .003 and c.z > .9


# What is not paint on the pressing itself: the stainless sills, what lies in the dark behind them and behind the rear bumper, the padded ledge between the rear window and the lid,
# and the black strip above that window.
DARK = ((RIM, lambda c, n, z: z < SILL(c.y) + .005 and -1.03 < c.y < 1.035), (TRIM, lambda c, n, z: z < SILL(c.y) + .005 and not -1.03 < c.y < 1.035), (TRIM, lambda c, n, z: c.y < -1.80 and z < .496),
        (PLASTIC, lambda c, n, z: beside_glass(c, -2.033, -1.70)), (TIRE, lambda c, n, z: beside_glass(c, -1.20, -1.093)))


def shell(parts, panes):
    # Hollow behind the grille and the lamps, or the paint breaks through them in the simpler versions. The number plate lies in a pressed panel.
    cups = [[(y + .034 * math.cos(b), z + .036 * math.sin(b)) for b in np.linspace(0, math.tau, 20, False)] for y, z in ((-.002, .768), (-.880, .774))]
    skin = CAR.shell(parts, panes, lambda skin: [prism(WELL_B, "x", s * .47, s * .786, TRIM) for s in SIDES] + [pocket(skin, FROM_FRONT, [(-.292, .512), (.292, .512), (.340, .606), (-.340, .606)], .026, TRIM),
                                                 pocket(skin, FROM_BACK, rounded([(-.338, .582), (.338, .582), (.372, .774), (-.372, .774)], .02), .010, PAINT, draft=.008, lift=.002),
                                                 *both([pocket(skin, FROM_FRONT, [(.345, .548), (.694, .548), (.652, .684), (.446, .684), (.398, .655)], .022, TRIM), pocket(skin, FROM_BACK, [(.534, .556), (.700, .556), (.694, .774), (.602, .842)], .020, TRIM),
                                                        *[pocket(skin, SIDE_R, c, lambda p, c=c: .013 * (1 - (((p[0] - c[0][0] + .034) / .036) ** 2 + ((p[1] - c[0][1]) / .038) ** 2)), PAINT, .012) for c in cups]])],
                     dark=DARK)
    right = frames(skin) + doors(skin) + moulding(skin, (-2.045, -1.086), (-1.046, -.155), (-.126, .912), (.944, 1.112))
    right.append(ribbon(skin, SIDE_R, [(.735, .9205), (.55, .9225), (-.60, .9245), (-1.10, .9245), (-1.69, .9245)], .015, CHROME, .004, step=.05, crown=.004))
    parts += both(right) + on_posts(skin) + bonnet(skin)
    # The rails beside the rear window, the bright edge of the roof above it, and the gap of the lid.
    rail = [(RAIL_X(y) + .002, y) for y in np.linspace(-2.045, -1.105, 24)]
    parts += both([ribbon(skin, FROM_TOP, rail, .022, CHROME, .006, step=.04, crown=.003), seam(skin, FROM_BACK, [(.572, .955), (.594, .932), (.604, .900), (.599, .856)])])
    parts.append(ribbon(skin, FROM_TOP, [(x, -1.075 - .13 * x * x) for x in np.linspace(-.474, .474, 21)], .013, CHROME, .004, crown=.003))
    parts.append(seam(skin, FROM_TOP, [(x, -2.032) for x in np.linspace(-.562, .562, 21)], .005, n=0))
    # The flap over the filler, on the right only.
    parts.append(ribbon(skin, SIDE_R, rounded([(-1.643, .669), (-1.662, .804), (-1.828, .798), (-1.810, .670)], .016), .0045, TRIM, .0012, True, .02))
    parts.append(tube([(0, .300, 1.336), (0, .290, 1.362), (0, .272, 1.376), (0, -.020, 1.610)], .0030, TRIM, 5))
    return skin


# The lamps as strips between an inner and an outer edge: height -> x.
IN_F, OUT_F = Curve((.545, .338), (.600, .366), (.640, .390), (.665, .414), (.683, .452)), Curve((.545, .700), (.600, .686), (.650, .668), (.683, .655))


def IN_B(z):
    return .528 + (z - .549) * .2292


def OUT_B(z):
    return .706 - (z - .549) * .026 if z < .778 else .700 - (z - .778) * 1.36


def between_edges(point, inner, outer, low, high):
    """point(u, v, d) for a lamp that fills the strip between two edges: u and v run from 0 to 1."""
    def at(u, v, d):
        z = low + (high - low) * v
        a, b = inner(z), outer(z)
        return point(a + (b - a) * u, z, d)
    return at


UNIT = [(0, 0), (1, 0), (1, 1), (0, 1)]


def lens(point, material, bulge=.006, flutes=12, lift=.004, milky=False):
    rows = 10 if milky else 6
    o = quad_lens(lambda u, v, d: point(u, v, d + lift), UNIT, material, bulge, flutes, rows)
    if milky:
        frost(o, rows, 0)
        for i, p in enumerate(o.data.polygons):
            if i % rows in (0, rows - 1):
                p.material_index = 1   # leaning up or down, they would mirror the sky or the dark road
    return o


def half(z):
    """Half width of the grille."""
    return .286 + (z - .515) * .58


def face(parts, skin):
    """Lamps that reach under the edge of the bonnet, bright cheeks beside them and a low black grille with four bright bars."""
    ahead = on(skin, FROM_FRONT)
    for z in (.523, .553, .583, .612):
        parts.append(strip(skin, FROM_FRONT, [(x, z) for x in np.linspace(-half(z), half(z), 13)], .0050, .004, CHROME, .08))
    for x in np.linspace(-.264, .264, 15):
        parts.append(strip(skin, FROM_FRONT, [(x * .97, .516), (x * 1.13, .620)], .0040, -.002, PLASTIC, .08))
    parts += badges.chevrons(badges.Place(ahead(0, .584, .010), (0, 1, .06)), .058, .55, .37, CHROME, .006)
    lamp = between_edges(ahead, IN_F, OUT_F, .545, .683)
    edge = between_edges(ahead, lambda z: IN_F(z) - .006 + .55 * max(z - .665, 0), lambda z: OUT_F(z) + .003, .533, .689)
    right = [area(edge, UNIT, TRIM, .0012, 20, 8), lens(lamp, LAMP, .008, 20, milky=True)]
    cheek = between_edges(ahead, half, lambda z: IN_F(max(z, .545)) - .006, .520, .612)
    right.append(area(cheek, UNIT, RIM, .003, 4, 8))
    right.append(ribbon(skin, FROM_FRONT, [(half(z), z) for z in np.linspace(.512, .622, 6)], .006, CHROME, .006))
    parts += both(right)


def rear(parts, skin):
    back = on(skin, FROM_BACK)
    band = lambda a, b: between_edges(back, lambda z: IN_B(z) + .003, lambda z: OUT_B(z) - .003, a, b)
    right = [area(between_edges(back, lambda z: IN_B(z) - .002, lambda z: OUT_B(z) + .002, .545, .853), UNIT, TRIM, .0012, 10, 14), lens(band(.551, .628), TAIL, .005, 9), lens(band(.631, .689), AMBER, .005, 9), lens(band(.692, .744), REFLECTOR, .005, 9, milky=True),
             lens(band(.747, .848), TAIL, .005, 9)]
    parts += both(right)
    # The satin strip over the number plate with the names on it and the lock in its middle.
    parts.append(area(between_edges(back, lambda z: -.584 - (z - .800) * .20, lambda z: .584 + (z - .800) * .20, .800, .852), UNIT, RIM, .0045, 30, 1))
    parts.append(ribbon(skin, FROM_BACK, [(x, .7985) for x in np.linspace(-.584, .584, 21)], .004, TRIM, .002))
    at, nor, _ = FROM_BACK.shoot(skin, (0, .826))
    parts += [box(at + nor * .007, (.066, .014, .062), CHROME, .004, 2), turned([(.013, .013), (.017, .0125), (.0175, .009), (.0155, .008), (.0155, 0)], 18, RIM, at, nor)]
    parts += badges.label(badges.spot(skin, FROM_BACK, (-.478, .826), lift=.0050), .118, .028, "Pallas", PLATE, TRIM, .0160, .086, rim=RIM, lift=.002)
    name = badges.spot(skin, FROM_BACK, (.372, .826), lift=.0050)
    parts += [badges.word(name.moved(-.070), "CITROËN", .0175, TRIM, .124, 0, .0020, .03), badges.word(name.moved(.092), "CX 2400", .0175, TRIM, .112, 0, .0020, .03)]
    parts += badges.chevrons(name.moved(.013, 0, .0005), .020, .62, .42, TRIM, .0025)
    y = back(0, .680, 0).y
    parts += number_plate(Vector((0, y + .004, .680)), True, TRIM, PLATE, (.500, .106), label=PLATE_TEXT)
    # The pipe comes out of the floor. It is marked as emblems are, or the version for 16 to 68 m squashes it into a wedge.
    parts.append(badges.marked(1)(tube)([(-.450, -1.57, .332), (-.640, -2.00, .372), (-.700, -2.165, .386)], .026, PLASTIC, 12))


BEAM_F = [(.816, 2.008), (.808, 2.050), (.780, 2.125), (.738, 2.202), (.690, 2.262), (.600, 2.291), (.480, 2.323), (.355, 2.350), (.200, 2.372), (0, 2.380)]
BEAM_B = [(.806, -1.790), (.803, -1.880), (.788, -1.970), (.752, -2.062), (.700, -2.142), (.600, -2.160), (.350, -2.176), (0, -2.184)]


def front_edges(y):
    """Upper and lower edge of the front bumper: its ends are twice as tall."""
    return .498 + .022 * smooth(2.24, 2.02, y), .424 - .060 * smooth(2.25, 2.02, y)


def rear_edges(y):
    return .512 - .014 * smooth(-2.08, -1.82, y), .447 - .014 * smooth(-2.08, -1.82, y)


def front_beam(p, i, n):
    """A broad bright top that slopes up to the body, and an upright face."""
    hi, lo = front_edges(p.y)
    return [(hi + .034, .120), (hi + .030, .070), (hi + .018, .026), (hi + .006, .005), (hi - .004, 0), (hi - .012, .001), (lo + .012, .001), (lo + .004, 0), (lo - .003, .005), (lo - .004, .030), (lo + .010, .120)]


def rear_beam(p, i, n):
    hi, lo = rear_edges(p.y)
    return [(hi + .042, .110), (hi + .040, .060), (hi + .026, .024), (hi + .008, .006), (hi + .002, .001), (hi - .001, -.007), (hi - .012, -.010), (lo + .014, -.010), (lo + .004, -.007), (lo + .001, .001), (lo - .010, .006), (lo - .016, .020), (lo - .010, .110)]


def bumper(front, level=None):
    line, prof = (BEAM_F if front else BEAM_B), (front_beam if front else rear_beam)
    if level:
        line = [line[i] for i in ((0, 2, 4, 7, 9) if front else (0, 2, 4, 6, 7))]
        full, keep = prof, ((0, 2, 4, 7, 10) if front else (0, 2, 4, 9, 12)) if level == "far" else ((0, 4, 7, 10) if front else (0, 4, 9, 12))
        prof = lambda p, i, n: [full(p, i, n)[j] for j in keep]
    bands = {} if front and not level else {5: TIRE, 6: TIRE, 7: TIRE} if not level else {2: TRIM} if level == "far" else {1: TRIM}
    return wrap(plan(line, 0 if level else 4), prof, CHROME, bands=bands)


def along(line):
    """point(u, z, d) on the face of a bumper: u is the distance from the middle, measured along the bar."""
    path = [p for p in plan(line, 4)]
    path = path[len(path) // 2::-1] if path[0].x > 0 else path[len(path) // 2:]
    far = [0]
    for a, b in zip(path, path[1:]):
        far.append(far[-1] + (b - a).length)

    def point(u, z, d):
        i = min(max(int(np.searchsorted(far, u)), 1), len(far) - 1)
        t = (u - far[i - 1]) / (far[i] - far[i - 1])
        p, s = path[i - 1].lerp(path[i], t), (path[i] - path[i - 1]).normalized()
        n = Vector((s.y, -s.x)) if s.y < 0 else Vector((-s.y, s.x))
        n = n if n.y * line[-1][1] > 0 or abs(n.y) < 1e-6 else -n
        q = p + n * d
        return Vector((q.x, q.y, z))
    return point, far[-1]


def bumpers(parts, skin):
    parts += [bumper(True), bumper(False)]
    parts += [box((0, 2.12, .40), (1.10, .24, .07), TRIM, .012, 1), box((0, -2.00, .465), (1.28, .22, .05), TRIM, .012, 1)]
    point, end = along(BEAM_F)
    # Black caps on the ends, the lamps between them, and a black bar in the middle behind the number plate.
    post = next(u for u in np.linspace(0, end, 200) if point(u, 0, 0).x > .692 or point(u, 0, 0).y < 2.258)
    rows = []
    for t in np.linspace(0, 1, 12):
        u = post + .012 + (end - post - .024) * t
        hi, lo = front_edges(point(u, 0, 0).y)
        d = .009 if 0 < t < 1 else -.001
        rows.append([point(u, z, k) for z, k in ((lo + .012, -.001), (lo + .015, d), (hi - .013, d), (hi - .010, -.001))])
    cap_ = sheet(rows, TRIM, Vector((-.7, -.7, 0)))
    finish(cap_, 40)
    split = post - .108
    right = [cap_, area(point, [(.362, .431), (post - .010, .431), (post - .010, .491), (.362, .491)], TRIM, .0025, 14, 2), quad_lens(lambda u, v, d: point(u, v, d + .004), box_of(.368, split - .001, .436, .486), AMBER, .004, 10)]
    clear = quad_lens(lambda u, v, d: point(u, v, d + .004), box_of(split + .001, post - .016, .436, .486), REFLECTOR, .004, 6, 10)
    frost(clear, 10, 0)
    for i, p in enumerate(clear.data.polygons):
        if i % 10 in (0, 9):
            p.material_index = 1
    right.append(clear)
    # Black blocks below the bar, with ribs.
    right += [box((.456, 2.312, .388), (.132, .110, .088), TRIM, .010, 2, rot=(0, 0, -.20))]
    right += [box((.467, 2.366, z), (.126, .010, .005), PLASTIC, .001, 1, rot=(0, 0, -.20)) for z in np.linspace(.360, .416, 5)]
    parts += both(right)
    rows = [[point(abs(u), z, k) if u >= 0 else Vector((-point(-u, z, k).x, point(-u, z, k).y, z)) for z, k in ((.424, 0), (.426, d), (.486, d), (.494, 0))] for u, d in [(-.330, .001)] + [(u, .024) for u in np.linspace(-.322, .322, 15)] + [(.330, .001)]]
    bar = sheet(rows, TRIM, Vector((0, -1, 0)))
    finish(bar, 40)
    parts.append(bar)
    parts += number_plate(Vector((0, 2.418, .432)), False, TRIM, PLATE, (.500, .106), label=PLATE_TEXT)


def wheel():
    """A bright cap over the whole rim: a wide shallow dish, a stepped ring and a round hub."""
    t = .090
    tire = [(.066, .196), (.082, .212), (t, .236), (t, .264), (.085, .290), (.074, .308), (.058, .319), (.040, RADIUS), (.036, .315), (.028, .315), (.025, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.086, 0, None), (.084, .014, CHROME), (.077, .025, CHROME), (.063, .034, CHROME), (.060, .044, CHROME), (.062, .056, CHROME), (.053, .062, CHROME), (.053, .082, CHROME), (.063, .090, CHROME), (.068, .118, CHROME), (.069, .146, CHROME),
                   (.064, .172, CHROME), (.055, .185, CHROME), (.050, .187, CHROME), (.050, .190, TRIM), (.062, .194, RIM), (.069, .201, RIM), (.062, .204, RIM), (-.062, .198, TRIM), (-.062, 0, TRIM)], 32)]
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts):
    before = len(parts)
    cabin(parts, SEAT_AT, [math.pi * 7 / 6], .575, .900, .680, shelf=(-1.46, .930, .46))
    # The bench stands further back than in a shorter car.
    for o in parts[before:]:
        ys = [v.co.y for v in o.data.vertices]
        if -1.25 < min(ys) and max(ys) < -.53 and max(v.co.x for v in o.data.vertices) > .55 and max(v.co.z for v in o.data.vertices) < .92:
            o.data.transform(Matrix.Translation((0, -.17, 0)))
    parts += looking_glass(.300, 1.235, (0, 1.305))


def traffic(level):
    if level == "far":
        stations = [REAR, -2.09, -2.03, -1.82, -1.45, -1.12, -1.03, -.10, .22, .38, .62, .85, 1.035, 1.45, 1.80, 2.10, 2.24, FRONT]
    else:
        stations = [REAR, -2.05, -1.80, -1.04, -.10, .30, .85, 1.04, 1.70, 2.15, FRONT]
    parts, hull = CAR.light(level, stations)
    for material, test in DARK[:3]:
        blacken(hull, test, material)
    blacken(hull, lambda c, n, z: c.y > 2.0 and z < .46)   # so low, coarse facets of the apron would mirror the sky
    parts += [decal(hull, FROM_FRONT, [(-.288, .512), (.288, .512), (.346, .622), (-.346, .622)], TRIM, .005), decal(hull, FROM_BACK, box_of(-.25, .25, .627, .733), TRIM, .004), decal(hull, FROM_BACK, [(-.584, .800), (.584, .800), (.592, .852), (-.592, .852)], RIM, .004),
              decal(hull, FROM_TOP, [(-.530, -1.80), (.530, -1.80), (.556, -2.03), (-.556, -2.03)], PLASTIC, .004)]
    right = [decal(hull, FROM_FRONT, [(.338, .540), (.702, .540), (.656, .686), (.440, .686), (.385, .640)], LAMP, .006), decal(hull, FROM_BACK, [(.528, .549), (.706, .549), (.704, .630), (.546, .630)], TAIL, .005), decal(hull, FROM_BACK, [(.546, .630), (.704, .630), (.702, .691), (.560, .691)], AMBER, .005),
             decal(hull, FROM_BACK, [(.560, .691), (.702, .691), (.701, .746), (.573, .746)], REFLECTOR, .005), decal(hull, FROM_BACK, [(.573, .746), (.701, .746), (.700, .778), (.598, .852)], TAIL, .005),
             decal(hull, SIDE_R, [(-1.082, .932), (-.968, .932), (-.905, 1.296), (-.950, 1.288)], RIM, .004)]
    if level == "far":
        right += [decal(hull, SIDE_R, [(b, STRIP(b) - .016), (a, STRIP(a) - .016), (a, STRIP(a) + .016), (b, STRIP(b) + .016)], TRIM, .004) for a, b in ((1.11, 0), (0, -1.05), (-1.05, -2.04))]
        right.append(box((.900, .600, .985), (.150, .070, .095), CHROME))
    parts += both(right)
    return parts + [bumper(True, level), bumper(False, level), box((0, 2.425, .432), (.50, .012, .106), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts, skin)
    interior(parts)
    parts += door_mirror((.905, .600, .982), (.160, .070, .098), CHROME, (.780, .625, .925), bevel=.013)
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("cx", AXLE, RADIUS, .166, TRACK, .198, lambda p: True, lift=.016, far_only=traffic, disc=CHROME, far_glass=False), build)
