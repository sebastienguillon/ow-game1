"""German five-door hatchback of the 1970s. Run as in carkit.py.

Traced from a side photo, one from straight ahead, and front and rear three-quarter ones. What makes the shape: flat, folded faces
with small radii, a broad rear pillar that leans into a flat tailgate, a black grille between round lamps that reach below it,
wide rolled wheel arches, and one thin moulding along the flank.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, TRACK, RADIUS = 1.200, .688, .285
SEAT_AT = (.332, -.095, .458)
FRONT, REAR = 1.855, -1.735
PLATE_TEXT = "2718 GF 75"
CENTRE = Curve((REAR, .800), (-1.730, .822), (-1.708, .846), (-1.66, .888), (-1.45, 1.070), (-1.25, 1.243), (-1.215, 1.272), (-1.185, 1.293), (-1.14, 1.312), (-1.0, 1.338),
               (-.80, 1.360), (-.50, 1.375), (-.15, 1.381), (.10, 1.374), (.24, 1.357), (.32, 1.335), (.365, 1.310), (.45, 1.236), (.60, 1.105), (.75, .974), (.80, .934),
               (.84, .922), (.95, .914), (1.16, .892), (1.40, .861), (1.58, .832), (1.72, .796), (1.80, .773), (1.83, .763), (1.848, .755), (FRONT, .750))
WIDTH = Curve((REAR, .672), (-1.65, .698), (-1.50, .726), (-1.20, .750), (-.80, .760), (-.20, .766), (.70, .766), (1.20, .756), (1.45, .741), (1.65, .724), (1.80, .708), (FRONT, .700))
STRIP = Curve((REAR, .710), (-1.0, .713), (.70, .718), (1.40, .711), (FRONT, .704))
CREST = Curve((REAR, .800), (-1.70, .830), (-1.60, .880), (-1.40, .892), (.75, .890), (1.0, .862), (1.4, .812), (1.65, .772), (1.80, .744), (FRONT, .728))


def w(inward, ends=0.0, front=0.0):
    """ends: how much less the flank leans in at the nose and at the tail, where the corners are square."""
    return lambda y: WIDTH(y) - inward + ends * max(smooth(-1.45, -1.70, y), smooth(1.38, 1.78, y)) - front * smooth(-.10, .65, y)


def up(k):
    """Between the moulding (0) and the foot of the windows (1)."""
    return lambda y: STRIP(y) + k * (CREST(y) - STRIP(y))


BOTTOM = Curve((REAR, .42), (-1.62, .37), (-1.48, .30), (-1.40, .252), (1.55, .252), (1.75, .262), (FRONT, .280))
LINES = [Line(BOTTOM, w(.095), 1), Line(lambda y: BOTTOM(y) + .012, w(.060), 1, fine=True), Line(lambda y: max(BOTTOM(y) + .03, .290), w(.036), 1),
         Line(lambda y: max(BOTTOM(y) + .04, .350), w(.024), 2), Line(lambda y: max(BOTTOM(y) + .05, .464), w(.015), 1, True), Line(lambda y: max(BOTTOM(y) + .06, .475), w(.002), 2, True),
         Line(lambda y: max(BOTTOM(y) + .08, .600), w(.004), 2), Line(STRIP, w(0), 1), Line(up(.35), w(.012, .006), 2), Line(up(.70), w(.037, .023), 2), Line(CREST, w(.070, .044), 2),
         Line(1.00, w(.101, .014, .014), 2), Line(1.10, w(.134, 0, .022), 2), Line(1.20, w(.167, 0, .028), 2), Line(1.30, w(.205, 0, .034), 2), Line(1.45, w(.268, 0, .034), 1)]


def top(x, y):
    a = abs(x)
    bow = float(np.interp(y, [-1.70, -1.60, -1.25, -1.10, .28, .37, .78, .86, 1.0], [0, -.03, -.03, 0, 0, .12, .15, .10, 0]))
    z = CENTRE(y + bow * x * x)
    hood, hatch = smooth(.80, .90, y), smooth(-1.10, -1.30, y)
    nose = smooth(1.45, 1.82, y)
    return z - (1 - max(hood, hatch)) * .062 * x * x - hatch * .030 * x * x - hood * (.040 * x * x + .012 * smooth(.50, .70, a)) * (1 - nose)


def corner(y):
    return .046 + .024 * smooth(.75, 1.0, y) - .036 * smooth(1.55, 1.80, y)


def warp(x, y, z):
    f, b = smooth(1.50, FRONT, y), smooth(-1.45, REAR, y)
    a = abs(x)
    x *= 1 - f * .75 * max(.47 - z, 0)   # below the bumper the corners are drawn in
    y -= f * (.030 * x * x + .032 * (min(a, .70) / .70) ** 14 + .70 * max(.46 - z, 0) ** 1.25)
    y += b * (.020 * x * x + .036 * (min(a, .67) / .67) ** 14 + .5 * max(.46 - z, 0))
    return x, y, z


STATIONS = [*np.linspace(REAR, -1.62, 14), *np.linspace(-1.58, -1.34, 9), *np.linspace(-1.31, -1.08, 14), *np.linspace(-1.0, .20, 15), *np.linspace(.24, .92, 36), *np.linspace(.98, 1.60, 11),
            *np.linspace(1.64, FRONT, 18)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .05, .10, .15, .21, .28, .36, .45, .55, .66, .77, .89, 1], warp, .012, .014)

ARCH_F = smooth_line([(1.476, .235), (1.474, .310), (1.450, .455), (1.360, .567), (1.205, .620), (1.072, .604), (.952, .552), (.875, .450), (.838, .330), (.828, .235)], 3)
ARCH_B = smooth_line([(-.826, .235), (-.838, .295), (-.900, .420), (-.972, .540), (-1.095, .600), (-1.225, .600), (-1.342, .555), (-1.420, .448), (-1.458, .315), (-1.466, .235)], 3)
DOOR_GLASS = [(.606, .892, .018), (.262, 1.279, .028), (-.02, 1.284, .3), (-.236, 1.278, .012), (-.156, .884, .014)]
REAR_GLASS = [(-.314, .886, .014), (-.336, 1.272, .012), (-.60, 1.268, .3), (-.868, 1.250, .030), (-1.120, .982, .035), (-1.066, .884, .028), (-.70, .883, .3)]
SCREEN = mirror_x([(0, 1.302, .5), (.26, 1.301, .3), (.472, 1.288, .040), (.628, .948, .045), (.34, .944, .3), (0, .943, .5)])
BACKLIGHT = mirror_x([(0, 1.262, .5), (.25, 1.258, .3), (.432, 1.246, .035), (.462, .940, .060), (.440, .886, .045), (.25, .880, .3), (0, .878, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [DOOR_GLASS, REAR_GLASS], SCREEN, BACKLIGHT, (-1.52, .66, .235, (-.80, .60)), .44, None, (.016, .022), (.008, .008), .016, .04, (.034, .080))
LAMP_AT, LAMP_R = (.545, .647), .085
FRAME = [(-.658, .585), (.658, .585), (.658, .729), (-.658, .729)]


def shell(parts, panes):
    skin = CAR.shell(parts, panes)
    right = []
    front = [(.322, 1.286), (.476, 1.122), (.582, 1.018), (.656, .905), (.705, .716), (.712, .460), (.690, .306)]
    post = [(-.281, 1.300), (-.240, .880), (-.236, .710), (-.236, .306)]
    back = [(-.930, 1.268), (-1.070, 1.112), (-1.160, .985), (-1.166, .950), (-1.078, .712), (-1.052, .672), (-.930, .575), (-.858, .430), (-.822, .306)]
    right += lines(skin, SIDE_R, front, post, back, [(.690, .306), (-.822, .306)])
    drip = [(.742, .942), (.555, 1.108), (.372, 1.278), (.300, 1.320), (0, 1.336), (-.50, 1.332), (-.90, 1.312), (-1.185, 1.272)]
    right.append(ribbon(skin, SIDE_R, eaves(COACH, smooth_line(drip, 6), .034), .009, PAINT, .006, step=.018, crown=.004))
    # Quarter lights: the posts in both side windows.
    for a, b in (((.272, 1.262), (.386, .892)), ((-.858, 1.245), (-.856, .892))):
        right.append(ribbon(skin, SIDE_R, [a, b], .017, TRIM, .0, step=.04, crown=.004))
    for a, b in ((1.800, .722), (.700, -.229), (-.243, -1.070), (-1.088, -1.680)):
        path = [(y, STRIP(y)) for y in np.linspace(a, b, 7)]
        right += [strip(skin, SIDE_R, path, .017, .004, TRIM, .08), ribbon(skin, SIDE_R, path, .007, CHROME, .0045, step=.08, crown=.002)]
    right += [strip(skin, SIDE_R, [(.690, .294), (-.810, .294)], .012, .004, TRIM, .2), ribbon(skin, SIDE_R, [(.690, .294), (-.810, .294)], .005, RIM, .0042, step=.2, crown=.001)]
    for y, z in ((-.090, .800), (-.962, .796)):
        right += pull(skin, y, z, .200, .030)
    right.append(lock(skin, -.090, .764))
    parts += both(right)
    parts += cap(skin, SIDE_R, (-1.338, .787), .048, TRIM, TRIM)
    # The bonnet reaches from the lamps to the screen; its slots feed the heater.
    side = [(.612, 1.822), (.636, 1.65), (.650, 1.45), (.646, 1.15), (.622, .92), (.606, .815)]
    parts += both(lines(skin, FROM_TOP, side))
    parts.append(seam(skin, FROM_TOP, [(-.606, .815), (-.30, .838), (0, .845), (.30, .838), (.606, .815)]))
    for i in range(26):
        x = -.3125 + i * .025
        parts.append(ribbon(skin, FROM_TOP, [(x - .006, .880 - .1 * x * x), (x + .006, .904 - .1 * x * x)], .010, TRIM, .0012))
    parts += both([ribbon(skin, FROM_TOP, [(.330, .925), (.372, 1.10), (.410, 1.32), (.430, 1.50)], .016, PAINT, .0005, step=.04, crown=.004)])
    # Tailgate: it takes the whole width, so its gap runs down the corners.
    parts += both([seam(skin, FROM_BACK, [(.530, 1.284), (.560, 1.130), (.596, .930), (.612, .880), (.632, .842)])] + lines(skin, SIDE_R, [(-1.700, .820), (-1.704, .700), (-1.700, .560), (-1.694, .500)], n=3))
    parts.append(seam(skin, FROM_BACK, [(x, .553) for x in np.linspace(-.650, .650, 21)], n=0))
    parts.append(seam(skin, FROM_BACK, [(-.530, 1.284), (-.25, 1.294), (0, 1.297), (.25, 1.294), (.530, 1.284)]))
    parts += wiper(skin, ((.035, .956, .460, .972), (-.290, .956, .060, .985)), size=.0060)
    return skin


def face(parts, skin):
    ahead = on(skin, FROM_FRONT)
    parts += [patch("panel", skin, FROM_FRONT, rounded(box_of(-.668, .668, .575, .738), .012), TRIM, .002, .05), ribbon(skin, FROM_FRONT, rounded(FRAME, .010), .008, CHROME, .005, True, .03, .004)]
    for z in np.linspace(.600, .718, 9):
        parts.append(strip(skin, FROM_FRONT, [(x, z) for x in np.linspace(-.448, .448, 9)], .0048, .009, PLASTIC, .12))
    for x in (-.318, -.212, -.106, .106, .212, .318):
        parts.append(strip(skin, FROM_FRONT, [(x, .592), (x, .726)], .0040, .007, PLASTIC, .2))
    parts += badges.vw(badges.Place(ahead(0, .657, .008), (0, 1, .05)), .046, z=.007)
    right = []
    x, z = LAMP_AT
    y = ahead(x, z, 0).y
    right.append(turned([(-.06, .101), (.006, .101), (.010, .098), (.008, .088), (-.02, .086)], 36, TRIM, (x, y, z), (0, 1, 0)))
    right += round_lamp((x, y + .006, z), LAMP_R, bulge=.020, flutes=12, rim=.006)
    parts += both(right)


def rear(parts, skin):
    back = on(skin, FROM_BACK)
    parts.append(patch("bed", skin, FROM_BACK, rounded(box_of(-.262, .262, .577, .706), .006), TRIM, .0015, .05))
    right = [area(back, box_of(.250, .648, .577, .706), TRIM, .002, 14, 6)]
    for x0, x1, z0, z1, m in ((.256, .398, .637, .701, TAIL), (.402, .502, .637, .701, REFLECTOR), (.506, .645, .637, .701, AMBER), (.256, .645, .582, .631, TAIL)):
        right.append(quad_lens(lambda u, v, d: back(u, v, d + .004), box_of(x0, x1, z0, z1), m, .010, max(5, int((x1 - x0) * 44)), 6))
    parts += both(right)
    parts += number_plate(Vector((0, back(0, .642, 0).y - .010, .642)), True, TRIM, PLATE, (.480, .108), label=PLATE_TEXT)
    at = back(0, .776, 0)
    parts.append(turned([(-.004, .020), (.004, .020), (.007, .016), (.018, .014), (.020, 0)], 22, CHROME, at, (0, -1, 0)))
    for x, text, wide in ((-.545, "VOLKSWAGEN", .185), (.585, "Golf CL", .105)):
        parts.append(badges.word(badges.spot(skin, FROM_BACK, (x, .735), True), text, .0175, CHROME, wide))
    parts.append(tube([(.34, -1.45, .235), (.36, -1.62, .245), (.36, -1.745, .238)], .018, PLASTIC, 12))


def beam(front):
    half = [(.700, 1.850), (.694, 1.884), (.640, 1.916), (.360, 1.930), (0, 1.935)] if front else [(.690, -1.722), (.684, -1.750), (.630, -1.774), (.360, -1.785), (0, -1.790)]
    tip = [(.752, 1.535), (.748, 1.700), (.740, 1.840), (.724, 1.904), (.690, 1.926)] if front else [(.738, -1.525), (.734, -1.640), (.727, -1.720), (.712, -1.764), (.680, -1.783)]
    return half, tip, (.450 if front else .397)


def bumper(front):
    """Chrome with a black band let into it, and black caps around the corners. In front the band holds the flashers."""
    half, tip, z = beam(front)
    path = plan(half, 4)
    prof = [(z + .084, .075), (z + .090, .024), (z + .087, .005), (z + .077, 0), (z + .069, .003), (z + .067, .010), (z + .023, .010), (z + .021, .003), (z + .013, 0), (z + .003, .005), (z, .024), (z + .006, .075)]
    out = [wrap(path, prof, CHROME, bands={5: TRIM})]
    end = [Vector(p) for p in smooth_line(tip, 4)]
    out += both([wrap(end, [(z + .100, .06), (z + .100, .012), (z + .094, .002), (z + .086, 0), (z + .004, 0), (z - .004, .002), (z - .010, .012), (z - .010, .06)], PLASTIC)])
    if front:
        xs, ys = zip(*sorted((p.x, p.y) for p in path))
        out += both([quad_lens(lambda u, v, d: Vector((u, float(np.interp(u, xs, ys)) - .009 + d, v)), box_of(.520, .668, z + .025, z + .065), AMBER, .008, 9, 4)])
    return out


def bumpers(parts):
    parts += bumper(True) + bumper(False)
    parts += number_plate(Vector((0, 1.868, .386)), False, TRIM, PLATE, (.480, .100), label=PLATE_TEXT)
    parts += [box((0, 1.60, .345), (.78, .26, .08), TRIM, .012, 1), box((0, -1.60, .345), (1.10, .20, .06), TRIM, .012, 1)]
    parts.append(wrap(plan([(.575, 1.590), (.560, 1.660), (.480, 1.712), (.250, 1.735), (0, 1.740)], 3), [(.318, .05), (.318, .014), (.306, .008), (.262, -.004), (.256, .004), (.262, .05)], PLASTIC))


def wheel():
    """Pressed steel: slots in a raised band, a bright trim ring and a plain cap."""
    t = .078
    tire = [(.058, .180), (.071, .196), (t, .216), (t, .236), (.072, .260), (.061, .275), (.047, .283), (.032, RADIUS), (.029, .278), (.024, .278), (.021, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.078, 0, None), (.077, .040, PLASTIC), (.072, .066, PLASTIC), (.066, .076, PLASTIC), (.050, .080, TRIM), (.050, .086, RIM), (.064, .096, RIM), (.066, .118, RIM), (.050, .128, RIM)], 24),
             vents(.050, .128, .156, 8, .52, RIM, .62),
             spin([(.050, .156, None), (.040, .163, RIM), (.046, .170, RIM), (.058, .174, CHROME), (.064, .180, CHROME), (.060, .187, CHROME), (-.058, .184, TRIM), (-.058, 0, TRIM)], 24)]
    parts += badges.vw(badges.Place((.0765, 0, 0), (1, 0, 0)), .030, RIM, None, .0020, 20)
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts):
    cabin(parts, SEAT_AT, [0, math.pi], .33, .885, .62, shelf=(-1.36, .850, .32))
    parts += looking_glass(.255, 1.222, (0, 1.290))


def traffic(level):
    if level == "far":
        stations = [REAR, -1.708, -1.45, -1.22, -1.14, -.90, -.20, .16, .34, .50, .70, .81, .95, 1.40, 1.66, 1.80, FRONT]
    else:
        stations = [REAR, -1.70, -1.22, -1.12, -.20, .22, .38, .81, .95, 1.50, 1.80, FRONT]
    parts, hull = CAR.light(level, stations)
    parts.append(decal(hull, FROM_FRONT, box_of(-.665, .665, .577, .740), TRIM, .004))
    parts.append(decal(hull, FROM_BACK, box_of(-.250, .250, .580, .703), TRIM, .004))
    x, z = LAMP_AT
    n = 10 if level == "far" else 6
    right = [decal(hull, FROM_FRONT, [(x + .092 * math.cos(i * math.tau / n), z + .092 * math.sin(i * math.tau / n)) for i in range(n)], LAMP, .009),
             decal(hull, FROM_BACK, box_of(.252, .640, .580, .636), TAIL, .005), decal(hull, FROM_BACK, box_of(.252, .400, .636, .703), TAIL, .005),
             decal(hull, FROM_BACK, box_of(.400, .504, .636, .703), REFLECTOR, .005), decal(hull, FROM_BACK, box_of(.504, .640, .636, .703), AMBER, .005)]
    if level == "far":
        right += [decal(hull, SIDE_R, [(b, .705), (a, .705), (a, .723), (b, .723)], TRIM, .004) for a, b in ((1.42, -.23), (-.23, -1.66))]
        right += [box((.800, .400, .958), (.140, .055, .094), TRIM)]
    parts += both(right)
    for front in (True, False):
        half, tip, z = beam(front)
        half = [(tip[0][0], tip[0][1]), (tip[2][0], tip[2][1])] + ([half[2]] if level == "far" else []) + [half[4]]
        parts.append(wrap(plan(half, 0), [(z + .085, .075), (z + .090, .010), (z + .066, 0), (z + .024, 0), (z, .010), (z + .005, .075)], CHROME, bands={2: TRIM}))
    return parts + [box((0, 1.868, .386), (.48, .012, .100), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += door_mirror((.800, .400, .958), (.150, .058, .098), TRIM, (.688, .415, .905), bevel=.012)
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("golf1", AXLE, RADIUS, .156, TRACK, .187, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False), build)
