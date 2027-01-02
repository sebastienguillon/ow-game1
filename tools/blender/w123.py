"""Large German saloon of 1976, in the version with round lamps. Run as in carkit.py.

Traced from side, front and three-quarter photos. What makes the shape: an upright cabin with a thick rear pillar and a
steep, bent rear window, a flat bonnet that rises in the middle towards an upright grille in a chrome shell, round
lamps in a wide ribbed frame with the flashers around the corner, and ribbed tail lamps under the chrome line that runs all around the car.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
import taxi as cab
from family import *

AXLE, TRACK, RADIUS = 1.3975, .728, .308
SEAT_AT = (.361, -.068, .495)
FRONT, REAR = 2.022, -2.468
PLATE_TEXT = "684 DJZ 75"
CENTRE = Curve((REAR, .845), (-2.458, .860), (-2.43, .872), (-2.30, .888), (-2.10, .922), (-1.90, .963), (-1.82, .976), (-1.785, .992), (-1.70, 1.050), (-1.514, 1.180),
               (-1.359, 1.280), (-1.29, 1.314), (-1.22, 1.338), (-1.10, 1.363), (-.87, 1.387), (-.56, 1.398), (-.25, 1.395), (.05, 1.379), (.24, 1.358), (.35, 1.336),
               (.44, 1.312), (.62, .966), (.80, .962), (.92, .958), (1.05, .943), (1.25, .922), (1.50, .894), (1.70, .869), (1.86, .845),
               (1.96, .826), (2.005, .814), (FRONT, .800))
WIDTH = Curve((REAR, .834), (-2.38, .840), (-2.20, .855), (-1.80, .880), (-1.25, .891), (0, .893), (1.0, .891), (1.5, .882), (1.8, .855), (1.93, .824), (FRONT, .802))
DROP = Curve((REAR, .055), (-2.28, .046), (-1.6, .006), (-1.0, 0), (.5, .008), (.9, .032), (1.25, .062), (1.5, .085), (1.75, .104), (1.9, .112), (FRONT, .118))
STRIP = Curve((REAR, .762), (-1.24, .752), (-.32, .745), (.71, .732), (1.82, .700), (FRONT, .694))


def w(inward, tail=0.0, nose=0.0):
    return lambda y: WIDTH(y) - inward - tail * smooth(-1.1, REAR, y) - nose * smooth(.9, FRONT, y)


def above(h):
    return lambda y: h - DROP(y)


BOTTOM = Curve((REAR, .37), (-2.10, .335), (-1.86, .28), (1.74, .278), (1.80, .40), (1.90, .50), (FRONT, .515))
LINES = [Line(BOTTOM, w(.120), 1), Line(lambda y: BOTTOM(y) + .014, w(.080), 1, fine=True), Line(lambda y: max(BOTTOM(y) + .03, .336), w(.052), 2),
         Line(lambda y: max(BOTTOM(y) + .05, .440), w(.026), 2), Line(lambda y: max(BOTTOM(y) + .07, .575), w(.006), 3), Line(lambda y: STRIP(y) - .045, w(0), 1),
         Line(STRIP, w(.0015), 2), Line(above(.822), w(.018), 2), Line(above(.868), w(.044, .004), 2), Line(above(.905), w(.082, .010), 1, fine=True),
         Line(above(.930), w(.122, .024), 1, True), Line(above(.946), w(.146, .026), 1, fine=True), Line(1.03, w(.166, .030), 2), Line(1.13, w(.198, .034), 2), Line(1.25, w(.243, .036), 2),
         Line(1.40, w(.312, .040), 1)]


def top(x, y):
    a = abs(x)
    bow = float(np.interp(y, [-1.95, -1.60, -1.22, -.95], [0, -.41, -.20, 0]))
    z = CENTRE(y + bow * x * x)
    hood, boot = smooth(.50, .62, y), smooth(-1.70, -1.92, y)
    nose = smooth(1.55, FRONT, y)
    # Bonnet: nearly flat, with a raised middle that grows towards the grille and is as wide as its shell, which ends flush with it.
    lid = .012 * x * x + .062 * nose * smooth(.25, .41, a) + (.042 - .018 * nose) * smooth(.50, .80, a)
    return z - (1 - max(hood, boot)) * .055 * x * x - hood * lid - boot * (.030 * x * x + .020 * smooth(.55, .82, a))


# The screen and the rear edge of the bonnet, measured in a side view and two quarter photos.
GLASS_AT = Windscreen((.566, .305, 1.318, .045, .013), (.702, .690, .930, .165, .045), (.715, .745, .170), ((.745, .935), (.606, 1.318)), .028, (.045, .045))


def corner(y):
    return .050 + .050 * smooth(.75, 1.05, y) - .030 * smooth(1.70, FRONT, y) + .022 * smooth(-1.55, -1.85, y)


def warp(x, y, z):
    f, b = smooth(1.66, FRONT, y), smooth(-2.05, REAR, y)
    a = abs(x)
    y -= f * (.030 * x * x + .150 * (a / .83) ** 14 + .10 * max(z - .74, 0))
    y += b * (.045 * x * x + .130 * (a / .84) ** 11 + .62 * max(z - .765, 0) + .10 * max(.62 - z, 0))
    return x, y, z


STATIONS = [*np.linspace(REAR, -2.30, 12), *np.linspace(-2.22, -1.92, 6), *np.linspace(-1.88, -1.10, 40), *np.linspace(-1.0, .05, 14), *np.linspace(.10, 1.02, 44), *np.linspace(1.08, 1.70, 11),
            *np.linspace(1.75, FRONT, 14)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .06, .12, .18, .25, .33, .42, .48, .53, .58, .63, .69, .78, .89, 1], warp, .016, .020, screen=GLASS_AT)

ARCH_F = smooth_line([(1.734, .27), (1.727, .326), (1.683, .473), (1.584, .600), (1.463, .660), (1.322, .679), (1.184, .640), (1.074, .556), (1.007, .458), (.955, .344), (.945, .27)], 3)
ARCH_B = smooth_line([(-.978, .27), (-.985, .315), (-1.009, .375), (-1.071, .474), (-1.172, .580), (-1.299, .641), (-1.432, .656), (-1.561, .626), (-1.668, .567), (-1.747, .489), (-1.836, .367), (-1.868, .28)], 3)
DOOR_GLASS = [(.560, .944, .012), (.196, 1.247, .05), (.110, 1.283, .06), (-.10, 1.290, .3), (-.292, 1.290, .022), (-.268, .944, .014)]
REAR_GLASS = [(-.380, .944, .014), (-.372, 1.292, .022), (-.62, 1.291, .3), (-.930, 1.280, .06), (-1.020, 1.236, .06), (-1.130, 1.100, .3), (-1.224, .944, .014)]
SCREEN = GLASS_AT.outline()
BACKLIGHT = mirror_x([(0, 1.310, .5), (.28, 1.309, .3), (.520, 1.292, .060), (.664, .976, .060), (.34, .992, .3), (0, 1.002, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [DOOR_GLASS, REAR_GLASS], SCREEN, BACKLIGHT, (-1.66, .74, .27, (-.90, .62)), .47, None, (.020, .028, .024), (.010, .010, .014), .02, .05, (.007, .030))
CORNER_F = Frame((.80, 1.95, 0), (-1, 1, 0), (-1, -1, 0))
CORNER_B = Frame((.80, -2.40, 0), (1, 1, 0), (-1, 1, 0))
GRILLE = [(.302, .512, .020), (.330, .720, .3), (.326, .772, .050), (.18, .800, .3), (0, .816, .5), (-.18, .800, .3), (-.326, .772, .050), (-.330, .720, .3), (-.302, .512, .020), (0, .508, .5)]
OPENING = [(.286, .526, .010), (.314, .720, .3), (.310, .752, .020), (.17, .764, .3), (0, .770, .5), (-.17, .764, .3), (-.310, .752, .020), (-.314, .720, .3), (-.286, .526, .010), (0, .524, .5)]
# Where the grille ends in front: the shell stands barely ahead of the lamps, and what is inside lies in a hollow of the body.
SHELL = 2.033
PANEL = [(.338, .548), (.698, .548), (.698, .740), (.338, .740)]
TURN = [(-.106, .548), (.092, .548), (.092, .742), (-.106, .742)]
TAILS = [(-.345, .360), (.625, .360)]


def shell(parts, panes):
    skin = CAR.shell(parts, panes, lambda skin: [prism([tuple(p) for p in rounded(OPENING, .02, 6)], "y", SHELL - .050, 2.2, TRIM)])
    right = []
    # The post of the quarter window, and the chrome frames of the two doors.
    right.append(ribbon(skin, SIDE_R, [(-.900, .946), (-.892, 1.284)], .020, CHROME, .001, crown=.004))
    door = [(.632, .920), (.622, .935), (.270, 1.236), (.196, 1.294), (.110, 1.322), (-.10, 1.330), (-.318, 1.331)]
    rear = [(-.340, 1.331), (-.62, 1.331), (-.955, 1.320), (-1.062, 1.264), (-1.180, 1.120), (-1.262, .996), (-1.296, .926)]
    right += [ribbon(skin, SIDE_R, smooth_line(p, 5), .010, CHROME, .003, step=.02, crown=.003) for p in (door, rear)]
    right += lines(skin, SIDE_R, [(-.329, 1.330), (-.322, 1.10), (-.320, .935), (-.322, .70), (-.328, .336)])
    # Drip rail: from the foot of the windscreen over the roof to the foot of the rear window. It ends on the pillars, above the shoulder: further down it would jump out onto the wing.
    rail_ = [*COACH.post(.034, .05, .95, 6), (.150, 1.349), (-.158, 1.364), (-.515, 1.374), (-.786, 1.370), (-1.002, 1.359), (-1.172, 1.334), (-1.232, 1.290),
             (-1.388, 1.142), (-1.546, .991)]
    right.append(ribbon(skin, SIDE_R, eaves(COACH, smooth_line(rail_, 6), .034), .012, CHROME, .005, step=.018, crown=.004))
    # Chrome along the foot of the windows, and doors.
    right.append(ribbon(skin, SIDE_R, [(.640, .905), (.24, .922), (-.32, .930), (-.85, .933), (-1.30, .931), (-1.552, .928)], .011, CHROME, .003, step=.04, crown=.003))
    right += lines(skin, SIDE_R, [(.655, .905), (.694, .820), (.712, .740), (.722, .620), (.718, .520), (.692, .420), (.664, .336)],
                   [(-1.296, .926), (-1.288, .860), (-1.262, .745), (-1.212, .665), (-1.150, .602)], [(.664, .336), (-.978, .336)])
    # The moulding with its bright edge runs from the flasher to the tail lamp.
    for a, b in ((1.822, .728), (.716, -.314), (-.326, -1.254), (-1.268, -2.330)):
        path = [(y, STRIP(y)) for y in np.linspace(a, b, 5)]
        right += [strip(skin, SIDE_R, path, .021, .007, TRIM, .10), ribbon(skin, SIDE_R, path, .008, CHROME, .0075, step=.10, crown=.002)]
    right.append(strip(skin, SIDE_R, [(.940, .342), (-.970, .342)], .010, .005, CHROME, .20))
    for y in (-.180, -1.125):
        right += pull(skin, y, .812, .185, .032)
    parts += both(right)
    parts.append(ribbon(skin, SIDE_R, rounded([(-1.385, .925), (-1.390, .830), (-1.545, .830), (-1.545, .925)], .016), .0045, TRIM, .0012, True))
    # Bonnet, boot, and the air inlets in front of the windscreen.
    parts += both(lines(skin, FROM_TOP, [GLASS_AT.between(1, .712), (.742, 1.10), (.735, 1.50), (.708, 1.80), (.676, 1.965)]))
    parts.append(seam(skin, FROM_TOP, GLASS_AT.across(1, .712), n=0))
    parts += both([patch("grille", skin, FROM_TOP, GLASS_AT.band(.20, .93, .665, .27, 10), TRIM, .0015, .03)] + [ribbon(skin, FROM_TOP, GLASS_AT.across(t, .655, .285, 10), .0055, PLASTIC, .003, step=.03) for t in (.36, .56, .76)])
    lid = [(.700, -1.72), (.728, -1.95), (.722, -2.25), (.704, -2.38)]
    parts += both(lines(skin, FROM_TOP, lid) + lines(skin, FROM_BACK, [(.703, .905), (.676, .850), (.640, .774)]))
    parts += wiper(skin, ((.02, .994, .49, .990), (-.58, .984, -.06, 1.012)), size=.0058)
    return skin


def face(parts, skin):
    ahead, around = on(skin, FROM_FRONT), on(skin, CORNER_F)
    outer, inner = rounded(GRILLE, .02, 6), rounded(OPENING, .02, 6)
    # Above the opening the shell curves back into the bonnet.
    y = lambda ahead: lambda p: SHELL + ahead - 5 * max(p.y - .755, 0) ** 2
    parts.append(ring(outer, inner, CHROME, [(0, 1.955), (0, y(-.012)), (.16, y(-.004)), (.45, y(0)), (.90, y(-.001)), (1, y(-.005)), (1, SHELL - .049)]))
    # Three groups of thin bars between heavier ones, and a bar down the middle.
    heavy = (.5995, .6765)
    for i in range(17):
        z = .5385 + i * .0133
        span = between(inner, z)
        if span and min(abs(z - h) for h in heavy) > .006:
            parts.append(box((0, SHELL - .023, z), (span[1] - span[0], .022, .0052), RIM, .0012, 1))
    for z in heavy:
        span = between(inner, z)
        parts.append(box((0, SHELL - .019, z), (span[1] - span[0], .030, .0105), CHROME, .003, 2))
    for x in np.linspace(-.27, .27, 19):
        parts.append(box((x, SHELL - .032, .645), (.0032, .012, .235), RIM, .0005, 1))
    parts.append(box((0, SHELL - .016, .646), (.012, .030, .242), CHROME, .004, 2))
    # The star on the bonnet, and the round badge on the grille's shell below it.
    parts += badges.standing_star((0, 1.975, .822), .038)
    parts += badges.star(badges.Place((0, SHELL - .005, .7925), (0, 1, .12)), .0175, CHROME, INK, .005)
    right = [patch("lampbed", skin, FROM_FRONT, rounded(PANEL, .010), RIM, .003, .05), ribbon(skin, FROM_FRONT, rounded(PANEL, .010), .009, TRIM, .004, True, .04, .003)]
    for z in np.linspace(.562, .727, 12):
        right.append(strip(skin, FROM_FRONT, [(x, z) for x in np.linspace(.342, .694, 6)], .0062, .0075, RIM, .1))
    for x, r, b in ((.604, .083, .014), (.427, .062, .011)):
        at = ahead(x, .643, 0)
        right += round_lamp(at + Vector((0, .010, 0)), r, bulge=b, flutes=13 if r > .07 else 10, rim=.009)
    right.append(patch("turnbed", skin, CORNER_F, rounded([(-.106, .548), (.102, .548), (.102, .742), (-.106, .742)], .006), TRIM, .002, .02))
    for i in range(7):
        z = .551 + i * .0270
        right.append(quad_lens(lambda u, v, d: around(u, v, d + .006), [(-.102, z), (.092, z), (.092, z + .0262), (-.102, z + .0262)], AMBER, .010, 0, 4, 2))
    parts += both(right)
    # Body-coloured strip under the lamps, and the shut line of the bonnet above them.
    parts.append(seam(skin, FROM_FRONT, [(x, .7475 + .006 * smooth(.36, .33, abs(x))) for x in np.linspace(-.69, .69, 41)], n=0))
    parts.append(sheet([[Vector((x, y - .20 * (abs(x) / .70) ** 4, z + .100 * (abs(x) / .70) ** 3)) for z, y in ((.292, 1.950), (.296, 1.985), (.284, 1.996), (.258, 1.990), (.246, 1.965), (.246, 1.93))]
                        for x in np.linspace(-.70, .70, 27)], PAINT, (0, -1, 0)))
    parts += [box((0, 1.86, .40), (1.18, .02, .24), TRIM), box((0, 1.88, .385), (.62, .012, .15), PLASTIC, .004, 1)]
    for i in range(6):
        parts.append(box((0, 1.89, .325 + i * .024), (.60, .012, .005), CABIN))


def rear(parts, skin, taxi=False):
    back, around = on(skin, FROM_BACK), on(skin, CORNER_B)
    # The line of the flank goes on across the tail, over the lamps.
    line = [(x, .757) for x in np.linspace(-.800, .800, 33)]
    parts += [strip(skin, FROM_BACK, line, .021, .008, TRIM, .2), ribbon(skin, FROM_BACK, line, .008, CHROME, .0085, step=.2, crown=.002)]
    right = [area(around, [(-.388, .622), (.190, .622), (.190, .744), (-.388, .744)], TRIM, .002, 34, 4)]
    # Deep horizontal ribs keep road dirt off the lamps. From the inside out: rear fog, reverse, tail/brake, amber.
    for u0, u1, m in ((-.384, -.348, RED), (-.346, -.268, REFLECTOR), (-.266, -.150, TAIL), (-.148, .186, AMBER)):
        for i in range(5):
            z = .6245 + i * .0238
            right.append(quad_lens(lambda u, v, d: around(u, v, d + .004), [(u0, z), (u1, z), (u1, z + .0225), (u0, z + .0225)], m, .014 if i % 2 == 0 else .005, 0, 4, 2))
    right.append(sheet([[around(u, z, d) for z, d in ((.622, .001), (.620, .024), (.606, .026), (.602, .001))] for u in np.linspace(-.390, .192, 25)], PLASTIC, (0, 1, 0)))
    parts += both(right)
    parts += number_plate(back(0, .640, .006), True, TRIM, PLATE, (.520, .110), label=PLATE_TEXT)
    parts.append(box(back(0, .728, .010), (.120, .022, .022), PLASTIC, .005, 2))
    parts += badges.star(badges.spot(skin, FROM_BACK, (0, .826)), .040)
    parts += badges.shadowed(badges.spot(skin, FROM_BACK, (-.520, .822), True), "240 D" if taxi else "230 E", .028, .125)
    parts.append(tube([(-.40, -2.10, .27), (-.42, -2.36, .285), (-.42, -2.50, .270)], .021, PLASTIC, 12))


def bumper(front, level=None):
    """A chrome beam with a rubber strip along it, ending in a rubber cap on the flank."""
    s, end = (1, 1.700) if front else (-1, 2.085)
    if front:
        half = [(.876, 1.735), (.878, 1.830), (.858, 1.930), (.800, 2.032), (.700, 2.100), (.420, 2.158), (0, 2.176)]
    else:
        half = [(.880, -2.130), (.882, -2.230), (.868, -2.335), (.820, -2.428), (.720, -2.486), (.420, -2.524), (0, -2.538)]
    prof = [(.524, .100), (.527, .040), (.520, .012), (.500, .002), (.480, 0), (.455, .002), (.432, .010), (.414, .026), (.410, .060), (.416, .100)]
    strip_ = [(.503, .010), (.503, -.006), (.496, -.013), (.462, -.013), (.455, -.006), (.455, .010)]
    if level:
        half = [half[i] for i in ((0, 2, 3, 4, 6) if level == "far" else (0, 3, 4, 6))]
        prof = [prof[i] for i in (0, 1, 3, 7, 9)]
    path = plan(half, 0 if level else 4)
    out = [wrap(path, prof, CHROME)]
    if level:
        z0, z1 = .455, .500
        out.append(sheet([[Vector((p.x * 1.004, p.y + s * .008, z)) for z in (z0, z1)] for p in path], TRIM, (0, -s, 0)))
        return out
    if front:
        cutoff = [i for i, p in enumerate(path) if abs(p.x) > .275]
        k = max(i for i in cutoff if path[i].x > 0)
        out += [wrap(path[:k + 1], strip_, TRIM), wrap(path[len(path) - k - 1:], strip_, TRIM)]
    else:
        out.append(wrap(path, strip_, TRIM))
    for part in (path[:9], path[-9:]):
        out.append(wrap(part, [(.532, .080), (.533, .000), (.524, -.010), (.440, -.010), (.426, .000), (.424, .080)], TRIM))
    return out


def bumpers(parts):
    for front in (True, False):
        parts += bumper(front)
    parts += number_plate(Vector((0, 2.192, .455)), False, TRIM, PLATE, (.500, .108), label=PLATE_TEXT)
    # Dark valance below the tail.
    parts.append(box((0, -2.18, .330), (1.10, .24, .05), TRIM, .012, 1))


def wheel():
    """Steel wheel with a cover in the colour of the car: vented rim, chrome ring, domed middle."""
    t = .098
    tire = [(.076, .192), (.090, .210), (t, .232), (t, .256), (.092, .280), (.080, .296), (.062, .304), (.034, RADIUS), (.031, .300), (.025, .300), (.022, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.104, 0, None), (.103, .030, PAINT), (.099, .058, PAINT), (.103, .064, CHROME), (.101, .071, CHROME), (.095, .076, CHROME), (.092, .104, PAINT), (.086, .116, PAINT),
                   (.088, .120, CHROME), (.084, .134, CHROME)], 28), *badges.star(badges.Place((.1035, 0, 0), (1, 0, 0)), .027, RIM, None, .0015, .10, 18),
             vents(.084, .134, .168, 12, .66, CHROME, .66),
             spin([(.084, .168, None), (.080, .176, RIM), (.082, .182, CHROME), (.088, .187, CHROME), (.086, .194, CHROME), (.070, .194, RIM), (-.070, .190, TRIM), (-.070, 0, TRIM)], 28)]
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts):
    cabin(parts, SEAT_AT, [math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6], .30, .925, .70, shelf=(-1.42, .935, .50))
    CAR.beside_wheels(parts)
    parts += looking_glass(.185, 1.252, (0, 1.315))


SIGN_AT = (0.235, top(0, 0.235), 0.612)      # where a taxi's sign stands (see taxi.py)


def traffic(level, taxi=False):
    if level == "far":
        stations = [REAR, -2.42, -2.20, -1.86, -1.70, -1.34, -1.20, -.50, .22, .38, .62, .86, .98, 1.40, 1.75, 1.93, FRONT]
    else:
        stations = [REAR, -2.36, -1.84, -1.26, -.9, .20, .40, .86, 1.60, 1.95, FRONT]
    parts, hull = CAR.light(level, stations)
    right = [decal(hull, FROM_FRONT, PANEL, RIM, .004), decal(hull, CORNER_F, TURN, AMBER, .005), decal(hull, CORNER_B, [(-.388, .610), (-.150, .610), (-.150, .744), (-.388, .744)], TAIL, .005),
             decal(hull, CORNER_B, [(-.150, .610), (.190, .610), (.190, .744), (-.150, .744)], AMBER, .005)]
    for x, r in ((.604, .083), (.427, .062)):
        right.append(decal(hull, FROM_FRONT, [(x + r * math.cos(b), .643 + r * math.sin(b)) for b in np.linspace(0, math.tau, 10 if level == "far" else 6, False)], LAMP, .008))
    if level == "far":
        right += [decal(hull, SIDE_R, [(1.82, STRIP(1.82) - .011), (.7, STRIP(.7) - .011), (.7, STRIP(.7) + .011), (1.82, STRIP(1.82) + .011)], TRIM, .004),
                  decal(hull, SIDE_R, [(.7, STRIP(.7) - .011), (-2.30, STRIP(-2.3) - .011), (-2.30, STRIP(-2.3) + .011), (.7, STRIP(.7) + .011)], TRIM, .004),
                  box((.822, .545, .985), (.150, .075, .100), CHROME)]
    parts += both(right)
    parts += [decal(hull, FROM_BACK, box_of(-.265, .265, .580, .698), TRIM, .006), prism([p[:2] for p in GRILLE[:4] + GRILLE[5:9]], "y", 1.96, SHELL, CHROME), prism([p[:2] for p in OPENING[:3] + OPENING[6:9]], "y", 2.0, SHELL + .004, TRIM)]
    for front in (True, False):
        parts += bumper(front, level)
    return parts + [box((0, 2.188, .455), (.50, .012, .108), TRIM)] + (cab.light(*SIGN_AT, level) if taxi else [])


def build(taxi=False):
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin, taxi)
    bumpers(parts)
    interior(parts)
    parts += door_mirror((.822, .545, .985), (.150, .075, .100), CHROME, (.735, .570, .935), bevel=.013, seg=2)
    if taxi:
        parts += cab.roof_sign(skin, *SIGN_AT) + cab.permit(skin, 0.860, 0.660, "3 052") + cab.meter(0.295, 0.909)
    return done(parts, panes, wheel())


def export(taxi=False):
    global PLATE_TEXT
    PLATE_TEXT = "240 DKT 75" if taxi else "684 DJZ 75"
    run(Spec("w123_taxi" if taxi else "w123", AXLE, RADIUS, .196, TRACK, .190, lambda p: True, lift=.016, far_only=lambda level: traffic(level, taxi), disc=RIM, far_glass=False), lambda: build(taxi))


if __name__ == "__main__":
    export()
