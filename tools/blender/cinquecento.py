"""Italian rear-engined city car of the late 1960s. Run as in carkit.py.

Traced from a side photo, one each from straight ahead and behind, and three quarter ones. What makes the shape: one soft egg of
a body whose cabin leans in from a fold that runs on from the edge of the front lid, a nose panel raised between round lamps,
wings that swell over small wheels, a tail that falls in one line from the roof, and thin bumpers with tubes over them.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from family import *

AXLE, TRACK, RADIUS = .920, .565, .250
SEAT_AT = (.263, -.040, .415)
FRONT, REAR = 1.362, -1.492
PLATE_TEXT = "3481 JF 75"
CENTRE = Curve((REAR, .430), (-1.480, .500), (-1.462, .575), (-1.432, .640), (-1.392, .706), (-1.345, .765), (-1.300, .815), (-1.245, .863), (-1.170, .920), (-1.115, .962), (-1.075, 1.000),
               (-1.000, 1.092), (-.930, 1.166), (-.880, 1.203), (-.800, 1.240), (-.700, 1.270), (-.600, 1.289), (-.480, 1.301), (-.300, 1.307), (-.100, 1.303), (.080, 1.294), (.220, 1.281),
               (.300, 1.268), (.350, 1.247), (.390, 1.213), (.435, 1.156), (.500, 1.076), (.560, 1.000), (.610, .938), (.640, .909), (.665, .896), (.700, .889), (.780, .881), (.900, .866), (1.036, .843),
               (1.157, .808), (1.225, .770), (1.275, .706), (1.305, .642), (1.330, .570), (1.350, .490), (FRONT, .420))
KNOTS = (REAR, -1.45, -1.36, -1.28, -1.15, -.92, -.60, -.34, 0, .35, .60, .92, 1.12, 1.21, 1.27, 1.32, FRONT)


def row(*half):
    return Curve(*zip(KNOTS, half))


BELLY = row(.450, .520, .588, .618, .634, .640, .648, .654, .654, .652, .648, .638, .626, .603, .572, .530, .486)
SWELL = row(.435, .495, .540, .560, .570, .574, .606, .630, .633, .626, .612, .592, .584, .574, .548, .505, .460)
FOLD = row(.410, .455, .488, .508, .526, .546, .580, .600, .604, .599, .588, .570, .564, .554, .528, .482, .435)
WAIST = row(.360, .395, .422, .440, .462, .500, .532, .550, .558, .559, .552, .530, .520, .512, .492, .450, .405)
ROOF = [(1.00, row(.34, .36, .38, .40, .43, .474, .511, .525, .532, .537, .537, .53, .52, .50, .47, .43, .38)), (1.137, row(.30, .32, .34, .36, .39, .442, .486, .498, .502, .505, .503, .50, .49, .47, .44, .40, .35)),
        (1.242, row(.28, .30, .32, .34, .36, .400, .450, .465, .472, .475, .472, .47, .46, .44, .41, .37, .32)), (1.360, row(.24, .26, .28, .30, .32, .355, .405, .420, .426, .428, .425, .42, .41, .39, .36, .32, .27))]
BOTTOM = Curve((REAR, .290), (-1.38, .268), (-1.25, .245), (-1.10, .236), (1.12, .230), (1.24, .240), (FRONT, .272))


def inward(curve, d):
    return lambda y: curve(y) - d


def mix(a, b, t):
    return lambda y: a(y) + t * (b(y) - a(y))


LINES = [Line(BOTTOM, inward(BELLY, .075), 1), Line(lambda y: BOTTOM(y) + .012, inward(BELLY, .052), 1, fine=True), Line(lambda y: BOTTOM(y) + .045, inward(BELLY, .030), 2), Line(lambda y: max(BOTTOM(y) + .08, .360), inward(BELLY, .010), 2),
         Line(lambda y: max(BOTTOM(y) + .10, .450), BELLY, 2), Line(.530, inward(BELLY, .005), 2), Line(.590, mix(BELLY, SWELL, .46), 2), Line(.645, SWELL, 3), Line(.716, FOLD, 2, True), Line(.765, mix(FOLD, WAIST, .28), 2),
         Line(.815, mix(FOLD, WAIST, .60), 2), Line(.860, WAIST, 3), *[Line(z, c, 3) for z, c in ROOF]]
FALL = Curve((REAR, .12), (-1.40, .27), (-1.25, .34), (-1.10, .34), (-.90, .30), (-.60, .27), (-.30, .17), (.20, .15), (.38, .13), (.62, .10), (.75, .12), (1.0, .19), (1.20, .25), (1.30, .22), (FRONT, .14))


def top(x, y):
    bow = float(np.interp(y, [.25, .38, .62, .70, .76], [0, .10, .16, .08, 0]))
    return CENTRE(y + bow * x * x) - FALL(y) * x * x


def corner(y):
    return .058 + .006 * smooth(.60, .80, y) + .012 * smooth(-.60, -1.10, y) - .020 * smooth(1.22, FRONT, y)


def raised(x, z):
    """The panel between the lamps stands out a little; its upper edge curves over the emblem."""
    a = abs(x)
    return smooth(.345, .305, a) * smooth(.668 - .20 * a * a, .636 - .20 * a * a, z)


def warp(x, y, z):
    f, b = smooth(.95, 1.25, y), smooth(-.72, -1.02, y)
    a, s = abs(x), 1 if x > 0 else -1
    y -= f * (.30 * x * x + .55 * max(.40 - z, 0) ** 1.2)
    y += b * .21 * x * x + smooth(-1.25, REAR, y) * .45 * max(.42 - z, 0) ** 1.2
    y += .009 * raised(x, z) * smooth(1.20, 1.27, y)
    # The wings swell towards the arches.
    if a > .45 and z < .72:
        r = math.hypot(abs(y) - AXLE, z - RADIUS)
        x += s * .017 * smooth(.410, .345, r) * smooth(.45, .55, a) * smooth(.24, .34, z)
    return x, y, z


STATIONS = [*np.linspace(REAR, -1.24, 24), *np.linspace(-1.225, -.86, 26), *np.linspace(-.82, -.62, 6), *np.linspace(-.56, .16, 14), *np.linspace(.20, .74, 34), *np.linspace(.78, 1.16, 12), *np.linspace(1.185, FRONT, 24)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .05, .11, .17, .24, .31, .39, .47, .56, .65, .74, .83, .92, 1], warp, .022, .022)
COACH.few = {"far": [0, .3, .65, 1], "tiny": [0, .5, 1]}

ARCH_F = smooth_line([(1.146, .215), (1.140, .319), (1.128, .379), (1.095, .458), (1.036, .525), (.959, .566), (.876, .578), (.799, .564), (.722, .513), (.657, .428), (.630, .335), (.612, .215)], 3)
ARCH_B = smooth_line([(-.602, .215), (-.612, .315), (-.636, .386), (-.686, .470), (-.765, .540), (-.859, .576), (-.943, .581), (-1.029, .546), (-1.106, .465), (-1.149, .382), (-1.162, .325), (-1.166, .215)], 3)
DOOR_GLASS = [(.440, .902, .012), (.366, 1.050, .15), (.286, 1.136, .06), (.232, 1.165, .06), (.150, 1.178, .3), (-.160, 1.188, .3), (-.244, 1.168, .045), (-.268, .960, .3), (-.250, .902, .040)]
REAR_GLASS = [(-.356, .905, .035), (-.352, 1.090, .3), (-.352, 1.183, .030), (-.530, 1.176, .3), (-.700, 1.108, .18), (-.838, .955, .12), (-.852, .892, .028), (-.600, .887, .3)]
SCREEN = mirror_x([(0, 1.247, .5), (.330, 1.233, .3), (.440, 1.196, .070), (.464, 1.105, .3), (.466, .975, .3), (.430, .922, .055), (.255, .931, .3), (0, .936, .5)])
BACKLIGHT = mirror_x([(0, 1.198, .5), (.205, 1.193, .3), (.294, 1.172, .052), (.307, 1.100, .3), (.301, 1.007, .042), (.150, 1.005, .3), (0, 1.005, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [DOOR_GLASS, REAR_GLASS], SCREEN, BACKLIGHT, (-.98, .50, .215, (-.42, .56)), .43, None, (.022, .030), (.007, .012), .03, .05, (.004, .016))
LAMP_AT, LAMP_R = (.408, .601), .066
SIDELIGHT = (.467, .466)
CANVAS = [(-.355, .300), (.355, .300), (.372, .10), (.374, -.20), (.366, -.305), (-.366, -.305), (-.374, -.20), (-.372, .10)]
TAIL_LAMP = [(.430, .450), (.503, .450), (.488, .644), (.419, .644)]


def shell(parts, panes):
    skin = CAR.shell(parts, panes)
    right = lines(skin, SIDE_R, [(.572, .840), (.592, .800), (.594, .706), (.592, .518), (.591, .420), (.572, .350), (.510, .312)], [(-.263, .326), (-.318, .344), (-.351, .400), (-.357, .484), (-.352, .677), (-.336, .813), (-.339, .952), (-.312, 1.150)])
    right.append(seam(skin, SIDE_R, [(.510, .312), (-.263, .326)], n=0))
    drip = [(.622, .836), (.588, .872), (.524, .975), (.415, 1.150), (.368, 1.192), (.269, 1.213), (0, 1.224), (-.223, 1.230), (-.546, 1.215), (-.698, 1.190), (-.847, 1.118), (-.959, 1.002), (-1.040, .862)]
    right.append(ribbon(skin, SIDE_R, eaves(COACH, smooth_line(drip, 6), .026), .012, CHROME, .008, step=.018, crown=.005))
    # The post of the quarter light.
    right += [ribbon(skin, SIDE_R, [(.186, 1.172), (.180, .905)], .022, TRIM, .0, step=.04, crown=.004), ribbon(skin, SIDE_R, [(.186, 1.172), (.180, .905)], .010, CHROME, .005, step=.04, crown=.003)]
    right.append(strip(skin, SIDE_R, [(.572, .284), (-.572, .305)], .016, .007, CHROME, .1))
    # A lever for a door handle.
    at, nor = SIDE_R.shoot(skin, (-.302, .794))[:2]
    right += [turned([(-.002, .019), (.006, .018), (.014, .013), (.020, .013), (.026, 0)], 20, CHROME, at, nor), tube([at + nor * .020, at + nor * .026 + Vector((0, .05, .001)), at + nor * .020 + Vector((0, .125, .002))], .0075, CHROME, 8)]
    at, nor = SIDE_R.shoot(skin, (1.168, .650))[:2]
    right += [turned([(-.004, .024), (.004, .023), (.006, .019)], 20, CHROME, at, nor), turned([(.004, .019), (.014, .014), (.017, 0)], 20, AMBER, at, nor)]
    parts += both(right)
    # The front lid: its lower edge runs round the nose and becomes the fold along the doors.
    parts += both(lines(skin, SIDE_R, [(1.160, .702), (1.060, .708), (.902, .719), (.745, .727)], [(.745, .727), (.695, .736), (.668, .765), (.652, .815), (.640, .850)]))
    parts.append(seam(skin, FROM_FRONT, mirror_x([(.553, .703), (.490, .701), (.383, .700), (.232, .699), (0, .698)]), n=4))
    parts.append(ribbon(skin, FROM_TOP, [(0, y) for y in np.linspace(.715, 1.235, 16)], .026, PAINT, .0006, step=.03, crown=.0055))
    parts.append(seam(skin, FROM_TOP, mirror_x([(.545, .640), (.520, .650), (.400, .682), (.200, .705), (0, .712)])))
    glass = on(skin, FROM_FRONT)
    for x0, z0, x1, z1 in ((.075, .928, .285, 1.105), (-.250, .928, -.030, 1.115)):
        spot = lambda t, d, out=0: glass(x0 + (x1 - x0) * t + out, z0 + (z1 - z0) * t, d)
        parts += [tube([spot(0, .004), spot(.03, .018), spot(.70, .022)], .0045, TRIM, 6), tube([spot(t, .013, .008) for t in np.linspace(.36, 1.10, 7)], .0045, TRIM, 5)]
    roof(parts, skin)
    return skin


def roof(parts, skin):
    """The folding cloth over the front seats, lying on the edges of its opening, with a roll at both ends."""
    edge = rounded(CANVAS, .030)
    cloth = patch("cloth", skin, FROM_TOP, edge, CABIN, .013, .045)
    parts.append(cloth)
    parts.append(ribbon(skin, FROM_TOP, edge, .018, CABIN, .004, True, .03, .010))
    over = on(skin, FROM_TOP)
    for y, r, x in ((.292, .011, .350), (-.300, .015, .368)):
        parts.append(tube([over(u, y, .008) for u in np.linspace(-x, x, 15)], r, TRIM, 8))


def face(parts, skin):
    ahead = on(skin, FROM_FRONT)
    right = []
    for (x, z), r, rim in ((LAMP_AT, LAMP_R, .010), (SIDELIGHT, .034, .006)):
        p = ahead(x, z, 0)
        look = (.10, 1, .02)
        right.append(turned([(-.05, r + rim + .004), (.004, r + rim + .004), (.010, r + rim)], 32, PAINT, p + Vector((0, -.012, 0)), look))
        right += round_lamp(p + Vector((.0, .010 if r > .05 else .006, 0)), r, bulge=.022 if r > .05 else .014, flutes=11 if r > .05 else 7, rim=rim, look=look)
    parts += both(right)
    # A plain bar where the maker's mark would be.
    parts += [box(ahead(0, .581, .004), (.054, .012, .076), CHROME, .005, 2), box(ahead(0, .581, .0108), (.040, .003, .062), TAIL, .002, 1)]
    parts += [box(ahead(0, .581, .0118), (.004, .003, .056), CHROME, .001, 1)]


def rear(parts, skin):
    back = on(skin, FROM_BACK)
    parts += [seam(skin, FROM_BACK, mirror_x([(.394, .952), (.275, .970), (0, .978)]), n=5), seam(skin, FROM_BACK, mirror_x([(.394, .862), (.215, .884), (0, .890)]), n=5)]
    parts += both([seam(skin, FROM_BACK, [(.394, .952), (.396, .905), (.394, .862), (.390, .800), (.393, .720), (.405, .560), (.412, .446)], n=5)])
    parts.append(seam(skin, FROM_BACK, mirror_x([(.412, .446), (.300, .441), (0, .441)]), n=0))
    # The air for the engine enters through a row of slots under the window and two banks of louvres in the lid.
    for i in range(41):
        x = -.337 + i * .674 / 40
        z = .948 - .175 * x * x
        parts.append(ribbon(skin, FROM_BACK, [(x, z), (x, z - .051)], .0088, TRIM, .0012, step=.03))
    for k in SIDES:
        for i in range(7):
            t = i / 6
            line = [(k * (.128 + (.336 - .128) * u), .853 - .083 * t - .018 * u * (1 - .4 * t)) for u in np.linspace(0, 1, 6)]
            parts += [ribbon(skin, FROM_BACK, line, .0072, TRIM, .0014, step=.05), ribbon(skin, FROM_BACK, [(x, z + .0060) for x, z in line], .0050, PAINT, .0022, step=.05, crown=.0045)]
    # The lid's handle.
    p = back(0, .868, 0)
    parts += [turned([(-.004, .017), (.008, .016), (.014, .012), (.016, 0)], 20, CHROME, p, (0, -1, .8)), tube([p + Vector((0, -.012, .006)), p + Vector((0, -.030, -.012)), p + Vector((0, -.036, -.052))], .0075, CHROME, 8)]
    lamp = rounded(TAIL_LAMP, .012, 4)
    right = [patch("bed", skin, FROM_BACK, rounded([(p[0] + (.005 if p[0] > .46 else -.005), p[1] + (.005 if p[1] > .5 else -.005)) for p in TAIL_LAMP], .016, 4), CHROME, .010, .03), ribbon(skin, FROM_BACK, lamp, .012, CHROME, .012, True, .02, .004)]
    side = lambda z: (.430 - (z - .450) * .0585, .503 - (z - .450) * .078)
    for z0, z1, m in ((.456, .508, TAIL), (.512, .572, TAIL), (.576, .638, AMBER)):
        a, b = side(z0), side(z1)
        right.append(quad_lens(lambda u, v, d: back(u, v, d + .014), [(a[0] + .006, z0), (a[1] - .006, z0), (b[1] - .006, z1), (b[0] + .006, z1)], m, .010, 5, 6))
    parts += both(right)
    y = back(0, .560, 0).y - .014
    lean = Matrix.Translation((0, y, .558)) @ Matrix.Rotation(-.10, 4, "X")
    plate = [box((0, 0, 0), (.276, .012, .200), TRIM, .006, 1), box((0, .005, 0), (.288, .008, .212), CHROME, .006, 1), lettering("3481", Vector((0, -.0068, .047)), True, PLATE, .098), lettering("JF 75", Vector((0, -.0068, -.047)), True, PLATE, .094)]
    for o in plate:
        o.data.transform(lean)
    parts += plate
    parts += [box((0, back(0, .708, .016).y, .708), (.240, .062, .052), CHROME, .024, 4), box((0, back(0, .684, .022).y, .682), (.200, .040, .008), PLATE, .003, 1)]


def beam(front):
    half = [(.584, 1.236), (.566, 1.278), (.512, 1.326), (.388, 1.380), (.200, 1.408), (0, 1.415)] if front else [(.618, -1.300), (.606, -1.380), (.552, -1.452), (.420, -1.514), (.220, -1.543), (0, -1.550)]
    return half, (.352 if front else .358), (.420 if front else .440)


def bumpers(parts, skin):
    for front in (True, False):
        half, z0, z1 = beam(front)
        h = z1 - z0
        profile = [(z0 + .010, .040), (z0 + .002, .018), (z0, .010), (z0 + h * .10, .003), (z0 + h * .30, 0), (z0 + h * .62, .001), (z0 + h * .78, .005), (z0 + h * .86, .012), (z1 - .003, .016), (z1, .024), (z1 - .010, .040)]
        parts.append(wrap(plan(half, 4), profile, CHROME))
    # The tubes above the bumpers.
    hoop = [(.416, 1.330, .312), (.430, 1.376, .318), (.426, 1.396, .350), (.410, 1.400, .410), (.390, 1.405, .464), (.356, 1.410, .497), (.310, 1.414, .509), (.150, 1.422, .511), (0, 1.424, .512)]
    parts.append(tube(smooth_line(mirror_x(hoop), 4), .0115, CHROME, 10))
    guard = [(.306, -1.500, .302), (.312, -1.556, .296), (.322, -1.575, .330), (.334, -1.574, .395), (.352, -1.568, .438), (.395, -1.553, .458), (.500, -1.510, .462), (.562, -1.466, .478), (.600, -1.405, .508), (.620, -1.330, .521), (.634, -1.262, .508),
             (.640, -1.228, .470), (.636, -1.222, .380), (.622, -1.232, .322), (.590, -1.250, .306)]
    parts += both([tube(smooth_line(guard, 4), .0115, CHROME, 10)])
    parts += number_plate(Vector((0, 1.410, .292)), False, TRIM, PLATE, (.412, .094), label=PLATE_TEXT)
    parts += both([box((.150, 1.395, .335), (.020, .050, .050), TRIM, .003, 1)])
    parts += [box((0, -1.330, .300), (.62, .22, .10), TRIM, .020, 1), tube([(.120, -1.300, .235), (.235, -1.420, .232), (.262, -1.545, .216)], .017, RIM, 12), turned([(0, .013), (.002, 0)], 12, TRIM, (.262, -1.546, .216), (.2, -1, -.12))]


def wheel():
    """A plain painted rim with a rolled edge, and a tall bright cap over the middle."""
    t = .0625
    tire = [(.046, .162), (.056, .176), (t, .196), (t, .212), (.057, .234), (.049, .245), (.036, .2495), (.024, RADIUS), (.022, .244), (.018, .244), (.016, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.072, 0, None), (.072, .016, CHROME), (.066, .022, CHROME), (.064, .044, CHROME), (.056, .062, CHROME), (.038, .078, CHROME), (.030, .084, CHROME), (.028, .090, CHROME), (.018, .091, TRIM)], 24),
             spin([(.016, .088, None), (.020, .100, RIM), (.021, .122, RIM), (.017, .136, RIM), (.022, .142, RIM), (.040, .147, RIM), (.048, .152, RIM), (.053, .160, RIM), (.050, .167, RIM), (.042, .168, RIM), (-.050, .164, TRIM), (-.050, 0, TRIM)], 24)]
    for o in parts:
        finish(o, 38)
    return join("wheel", parts)


def interior(parts):
    """Low pleated seats, a painted dashboard with one dial, and a bench behind."""
    x, y, z = SEAT_AT
    for u in (-x, x):
        parts.append(box((u, y + .034, z - .074), (.440, .412, .120), VINYL, .050, 3))
        for k in range(6):
            parts.append(box((u + (k - 2.5) * .066, y - .174, z + .205), (.060, .070, .360), VINYL, .018, 2, rot=(.218, 0, 0)))
        parts.append(box((u, y - .212, z + .204), (.450, .105, .470), VINYL, .048, 4, rot=(.218, 0, 0), taper=(.87, 1)))
    parts += [box((0, -.600, .420), (.92, .36, .11), VINYL, .046, 3), box((0, -.800, .660), (.90, .11, .40), VINYL, .046, 3, rot=(.22, 0, 0))]
    at = Matrix.Translation((-x, y + .312, z + .338)) @ Matrix.Rotation(1.086, 4, "X")
    for p in [tube([(.180 * math.cos(a), .180 * math.sin(a), 0) for a in np.linspace(0, math.tau, 32, False)], .010, TRIM, 8, True), box((0, 0, 0), (.350, .034, .014), RIM, .006),
              turned([(-.218, .026), (-.006, .032), (.008, .040), (.022, .034), (.022, 0)], 18, TRIM, (0, 0, 0), (0, 0, 1))]:
        p.data.transform(at)
        parts.append(p)
    parts += [box((0, .500, .745), (1.02, .190, .170), PAINT, .040, 3), box((0, .470, .828), (1.00, .200, .040), TRIM, .016, 2), box((-x, .380, .815), (.250, .110, .092), TRIM, .026, 3), box((-x, .323, .816), (.205, .006, .062), INK, .003, 1), box((-x, .319, .800), (.165, .003, .014), PLATE, .001, 1),
              tube([(0, .138, .261), (0, .060, .500)], .009, CHROME), turned([(-.026, .018), (-.012, .025), (.013, .023), (.018, 0)], 12, TRIM, (0, .060, .500), (0, -.24, 1)), box((0, -.10, .245), (1.02, 1.10, .02), CABIN)]
    parts += looking_glass(.300, 1.165, (0, 1.232))


def traffic(level):
    if level == "far":
        stations = [REAR, -1.455, -1.385, -1.27, -1.13, -1.03, -.90, -.72, -.35, .10, .30, .385, .52, .64, .72, .98, 1.17, 1.265, 1.325, FRONT]
    else:
        stations = [REAR, -1.42, -1.25, -1.04, -.88, -.65, .10, .33, .62, .72, 1.05, 1.24, 1.32, FRONT]
    parts, hull = CAR.light(level, stations)
    parts.append(decal(hull, FROM_TOP, CANVAS if level == "far" else [CANVAS[i] for i in (0, 1, 4, 5)], CABIN, .008))
    n = 10 if level == "far" else 6
    disc = lambda x, z, r, n: [(x + r * math.cos(i * math.tau / n), z + r * math.sin(i * math.tau / n)) for i in range(n)]
    right = [decal(hull, FROM_FRONT, disc(*LAMP_AT, .074, n), LAMP, .012)]
    split = [(.424, .574), (.493, .574)]
    right += [decal(hull, FROM_BACK, [TAIL_LAMP[0], TAIL_LAMP[1], split[1], split[0]], TAIL, .006), decal(hull, FROM_BACK, [split[0], split[1], TAIL_LAMP[2], TAIL_LAMP[3]], AMBER, .006)]
    if level == "far":
        right += [decal(hull, FROM_FRONT, disc(*SIDELIGHT, .038, 6), PLATE, .010), decal(hull, FROM_BACK, [(.128, .765), (.336, .755), (.336, .836), (.128, .854)], TRIM, .004), box((.602, -.250, .796), (.022, .130, .016), CHROME)]
    parts += both(right)
    for front in (True, False):
        half, z0, z1 = beam(front)
        half = [half[i] for i in ((0, 1, 2, 3, 5) if level == "far" else (0, 2, 3, 5))]
        parts.append(wrap(plan(half, 0), [(z0, .035), (z0, 0), (z1, .002), (z1, .035)], CHROME))
    if level == "far":
        parts.append(decal(hull, FROM_BACK, [(-.337, .877), (.337, .877), (.337, .929), (0, .948), (-.337, .929)], TRIM, .004))
        parts.append(tube([(-.428, 1.394, .33), (-.390, 1.405, .467), (-.31, 1.415, .509), (.31, 1.415, .509), (.390, 1.405, .467), (.428, 1.394, .33)], .012, CHROME, 4))
        parts += both([tube([(.318, -1.570, .30), (.352, -1.568, .438), (.562, -1.466, .478), (.620, -1.330, .521), (.638, -1.225, .44)], .012, CHROME, 4)])
    return parts + [box((0, 1.410, .292), (.412, .012, .094), TRIM), box((0, COACH.warp(0, -1.470, .56)[1] - .022, .558), (.276, .012, .200), TRIM), box((0, -1.442, .708), (.236, .05, .05), CHROME)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts, skin)
    interior(parts)
    # The driver's round mirror on a thin stalk.
    parts += [tube([(-.548, .440, .862), (-.590, .438, .880), (-.612, .428, .930)], .006, CHROME), turned([(-.030, .006), (-.022, .034), (-.008, .049), (.003, .051), (.004, .047), (.002, 0)], 24, CHROME, (-.618, .424, .944), (.20, -1, .05)),
              turned([(.004, .047), (.005, 0)], 24, REFLECTOR, (-.618, .424, .944), (.20, -1, .05))]
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("cinquecento", AXLE, RADIUS, .125, TRACK, .168, lambda p: True, lift=.018, far_only=traffic, disc=RIM, far_glass=False), build)
