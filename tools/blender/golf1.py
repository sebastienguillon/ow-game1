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
FRONT, REAR = 1.855, -1.738
PLATE_TEXT = "2718 GF 75"
# At the tail: the shelf under the window, the window in one plane, and the bend into the roof.
CENTRE = Curve((REAR, .838), (-1.70, .853), (-1.668, .8685), (-1.645, .8855), (-1.62, .9075), (-1.43, 1.0835), (-1.24, 1.260), (-1.215, 1.281), (-1.185, 1.299), (-1.14, 1.314), (-1.0, 1.338),
               (-.80, 1.360), (-.50, 1.375), (-.15, 1.381), (.10, 1.374), (.24, 1.359), (.33, 1.341), (.42, 1.316), (.62, .938), (.80, .925), (.95, .914), (1.16, .892), (1.40, .861), (1.58, .832), (1.72, .796), (1.80, .773), (1.83, .763), (1.848, .755), (FRONT, .750))
WIDTH = Curve((REAR, .684), (-1.65, .704), (-1.50, .727), (-1.20, .750), (-.80, .760), (-.20, .766), (.70, .766), (1.20, .756), (1.45, .741), (1.65, .724), (1.80, .708), (FRONT, .700))
STRIP = Curve((REAR, .710), (-1.0, .713), (.70, .718), (1.40, .711), (FRONT, .704))
CREST = Curve((REAR, .800), (-1.70, .830), (-1.60, .880), (-1.40, .892), (.75, .890), (1.0, .862), (1.4, .812), (1.65, .772), (1.80, .744), (FRONT, .728))


def w(inward, ends=0.0, front=0.0):
    """ends: how much less the flank leans in at the nose and at the tail, where the corners are square."""
    return lambda y: WIDTH(y) - inward + ends * max(smooth(-1.45, -1.70, y), smooth(1.38, 1.78, y)) - front * smooth(-.10, .65, y)


def up(k):
    """Between the moulding (0) and the foot of the windows (1)."""
    return lambda y: STRIP(y) + k * (CREST(y) - STRIP(y))


# Behind the rear wheels the body runs down to a painted apron under the bumper.
BOTTOM = Curve((REAR, .275), (-1.62, .272), (-1.48, .262), (-1.40, .252), (1.55, .252), (1.75, .262), (FRONT, .280))
LINES = [Line(BOTTOM, w(.095), 1), Line(lambda y: BOTTOM(y) + .012, w(.060), 1, fine=True), Line(lambda y: max(BOTTOM(y) + .03, .290), w(.036), 1),
         Line(lambda y: max(BOTTOM(y) + .04, .350), w(.024), 2), Line(lambda y: max(BOTTOM(y) + .05, .464), w(.015), 1, True), Line(lambda y: max(BOTTOM(y) + .06, .475), w(.002), 2, True),
         Line(lambda y: max(BOTTOM(y) + .08, .600), w(.004), 2), Line(STRIP, w(0), 1), Line(up(.35), w(.012, .006), 2), Line(up(.70), w(.037, .023), 2), Line(CREST, w(.070, .044), 2),
         Line(1.00, w(.101, .014, .014), 2), Line(1.10, w(.134, 0, .022), 2), Line(1.20, w(.167, 0, .028), 2), Line(1.30, w(.205, 0, .034), 2), Line(1.45, w(.268, 0, .034), 1)]


# The tailgate's edges stand above the window: how far, and where the slope up to them starts and ends (half widths).
RAIL = Curve((REAR, 0), (-1.70, .006), (-1.668, .018), (-1.64, .0215), (-1.60, .020), (-1.50, .012), (-1.42, .006), (-1.32, 0), (-1.0, 0))
FOOT = Curve((REAR, .562), (-1.60, .544), (-1.42, .515), (-1.0, .45))
FOLD = Curve((REAR, .592), (-1.60, .573), (-1.42, .545), (-1.0, .48))


def top(x, y):
    a = abs(x)
    bow = float(np.interp(y, [-1.70, -1.60, -1.25, -1.10], [0, -.008, -.010, 0]))
    z = CENTRE(y + bow * x * x)
    hood, hatch = smooth(.50, .64, y), smooth(-1.10, -1.30, y)
    nose = smooth(1.45, 1.82, y)
    if y < -1.32:
        z += RAIL(y) * smooth(FOOT(y), FOLD(y), a)
    return z - (1 - max(hood, hatch)) * .062 * x * x - hatch * .008 * x * x - hood * (.040 * x * x + .012 * smooth(.50, .70, a)) * (1 - nose)


# The screen and the rear edge of the bonnet, measured in a side view and two quarter photos.
GLASS_AT = Windscreen((.505, .340, 1.312, .032, .016), (.664, .735, .910, .120, .010), (.632, .845, .070), ((.700, .905), (.538, 1.318)), .026, (.050, .040))


def corner(y):
    return .046 + .024 * smooth(.75, 1.0, y) - .036 * smooth(1.55, 1.80, y)


def warp(x, y, z):
    f, b = smooth(1.50, FRONT, y), smooth(-1.45, REAR, y)
    a = abs(x)
    x *= 1 - (f * .75 + b * .95) * max(.47 - z, 0)   # below the bumpers the corners are drawn in
    y -= f * (.030 * x * x + .032 * (min(a, .70) / .70) ** 14 + .70 * max(.46 - z, 0) ** 1.25)
    y += b * (.020 * x * x + .038 * (min(a, .684) / .684) ** 16 + .40 * max(.46 - z, 0))
    return x, y, z


STATIONS = [*np.linspace(REAR, -1.62, 14), *np.linspace(-1.58, -1.34, 9), *np.linspace(-1.31, -1.08, 14), *np.linspace(-1.0, .20, 15), *np.linspace(.24, .92, 36), *np.linspace(.98, 1.60, 11),
            *np.linspace(1.64, FRONT, 18)]


def across(y):
    """The columns of the top. On the tailgate some of them follow the slope beside the window, so that its edges stay sharp."""
    if y > -1.32:
        return [0, .05, .10, .15, .21, .28, .36, .45, .55, .66, .77, .89, 1]
    flank = COACH.flank(y)
    wide = flank(COACH.edge(y, flank)) - corner(y)
    low, high = FOOT(y), min(FOLD(y), wide - .006)
    return [1 - x / wide for x in (wide, high, high - .004, (low + high) / 2, low + .004, low)] + [1 - low / wide * k for k in (.93, .84, .72, .56, .38, .19, 0)]


COACH = Coach(STATIONS, LINES, top, corner, across, warp, .012, .009, screen=GLASS_AT)

ARCH_F = smooth_line([(1.476, .235), (1.474, .310), (1.450, .455), (1.360, .567), (1.205, .620), (1.072, .604), (.952, .552), (.875, .450), (.838, .330), (.828, .235)], 3)
ARCH_B = smooth_line([(-.826, .235), (-.838, .295), (-.900, .420), (-.972, .540), (-1.095, .600), (-1.225, .600), (-1.342, .555), (-1.420, .448), (-1.458, .315), (-1.466, .235)], 3)
DOOR_GLASS = [(.606, .892, .018), (.262, 1.279, .028), (-.02, 1.284, .3), (-.236, 1.278, .012), (-.156, .884, .014)]
REAR_GLASS = [(-.314, .886, .014), (-.336, 1.272, .012), (-.60, 1.268, .3), (-.868, 1.250, .030), (-1.120, .982, .035), (-1.066, .884, .028), (-.70, .883, .3)]
SCREEN = GLASS_AT.outline()
BACKLIGHT = mirror_x([(0, 1.267, .5), (.25, 1.266, .3), (.453, 1.262, .040), (.518, .905, .048), (.25, .903, .3), (0, .903, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [DOOR_GLASS, REAR_GLASS], SCREEN, BACKLIGHT, (-1.52, .66, .235, (-.80, .60)), .44, None, (.016, .026, .027), (.008, .006, None), .016, .04, (.034, .080), rubber=TIRE)
LAMP_AT, LAMP_R = (.545, .647), .085
FRAME = [(-.658, .585), (.658, .585), (.658, .729), (-.658, .729)]


def shell(parts, panes):
    # The number plate lies in a hollow between the lamps: deep under the edge of the tailgate, running out below the plate.
    skin = CAR.shell(parts, panes, lambda skin: [pocket(skin, FROM_BACK, rounded(box_of(-.266, .266, .563, .708), .006), lambda p: .002 + .014 * smooth(.565, .625, p[1]), PAINT, .03, lift=.002)])
    right = []
    front = [(.322, 1.286), (.476, 1.122), (.582, 1.018), (.656, .905), (.705, .716), (.712, .460), (.690, .306)]
    post = [(-.281, 1.300), (-.240, .880), (-.236, .710), (-.236, .306)]
    back = [(-.930, 1.268), (-1.070, 1.112), (-1.160, .985), (-1.166, .950), (-1.078, .712), (-1.052, .672), (-.930, .575), (-.858, .430), (-.822, .306)]
    right += lines(skin, SIDE_R, front, post, back, [(.690, .306), (-.822, .306)])
    drip = [*COACH.post(.030, .05, .95, 6), (.20, 1.330), (0, 1.336), (-.50, 1.332), (-.90, 1.312), (-1.185, 1.272)]
    right.append(ribbon(skin, SIDE_R, eaves(COACH, smooth_line(drip, 6), .034), .009, PAINT, .006, step=.018, crown=.004))
    # Quarter lights: the posts in both side windows.
    for a, b in (((.272, 1.262), (.386, .892)), ((-.858, 1.245), (-.856, .892))):
        right.append(ribbon(skin, SIDE_R, [a, b], .017, TRIM, .0, step=.04, crown=.004))
    for a, b in ((1.800, .722), (.700, -.229), (-.243, -1.070), (-1.088, -1.674)):
        path = [(y, STRIP(y)) for y in np.linspace(a, b, 7)]
        right += [strip(skin, SIDE_R, path, .017, .004, TRIM, .08), ribbon(skin, SIDE_R, path, .007, CHROME, .0045, step=.08, crown=.002)]
    right += [strip(skin, SIDE_R, [(.690, .294), (-.810, .294)], .012, .004, TRIM, .2), ribbon(skin, SIDE_R, [(.690, .294), (-.810, .294)], .005, RIM, .0042, step=.2, crown=.001)]
    for y, z in ((-.090, .800), (-.962, .796)):
        right += pull(skin, y, z, .200, .030)
    right.append(lock(skin, -.090, .764))
    parts += both(right)
    parts += cap(skin, SIDE_R, (-1.338, .787), .048, TRIM, TRIM)
    # The bonnet reaches from the lamps to the screen; its slots feed the heater.
    side = [(.612, 1.822), (.636, 1.65), (.650, 1.45), (.648, 1.15), (.640, .96), GLASS_AT.between(1, .628)]
    parts += both(lines(skin, FROM_TOP, side))
    parts.append(seam(skin, FROM_TOP, GLASS_AT.across(1, .628), n=0))
    for i in range(26):
        x = -.3125 + i * .025
        parts.append(ribbon(skin, FROM_TOP, [(x - .008, GLASS_AT.y(2, x) + .012), (x + .008, GLASS_AT.y(2, x) + .054)], .010, TRIM, .0012))
    parts += both([ribbon(skin, FROM_TOP, [(.330, .925), (.372, 1.10), (.410, 1.32), (.430, 1.50)], .016, PAINT, .0005, step=.04, crown=.004)])
    # Tailgate: it takes the whole width, so its gap runs down the flanks, just outside the edges, and ends above the lamps.
    parts += both(lines(skin, SIDE_R, [(-1.190, 1.268), (-1.216, 1.246), (-1.440, 1.056), (-1.655, .872), (-1.690, .838), (-1.697, .800), (-1.697, .712)],
                        [(-1.697, .712), (-1.697, .600), (-1.694, .532)], n=3))
    parts.append(seam(skin, FROM_BACK, [(x, .7115) for x in np.linspace(-.676, .676, 21)], .006, n=0))
    parts.append(seam(skin, FROM_BACK, [(-.500, 1.290), (-.25, 1.297), (0, 1.299), (.25, 1.297), (.500, 1.290)]))
    parts += wiper(skin, ((.035, .934, .460, .972), (-.290, .936, .060, .985)), size=.0060)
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
    right = [area(back, box_of(.268, .674, .572, .708), TRIM, .003, 18, 6), box((.2675, back(.268, .64, 0).y + .008, .640), (.003, .022, .136), TRIM)]
    for x0, x1, z0, z1, m in ((.284, .398, .648, .703, TAIL), (.404, .497, .648, .703, REFLECTOR), (.502, .672, .648, .703, AMBER),
                              (.284, .394, .577, .634, TAIL), (.399, .497, .577, .634, TAIL), (.502, .672, .577, .634, TAIL)):
        right.append(quad_lens(lambda u, v, d: back(u, v, d + .004), box_of(x0, x1, z0, z1), m, .006, max(5, int((x1 - x0) * (110 if m == REFLECTOR else 60))), 5))
        if m == REFLECTOR:
            frost(right[-1], 5, 0)
    parts += both(right)
    y = back(0, .640, 0).y
    parts += number_plate(Vector((0, y + .003, .637)), True, TRIM, PLATE, (.480, .108), label=PLATE_TEXT)
    parts += both([box((.100, y + .010, .7035), (.060, .022, .012), TRIM, .003, 1)])
    at = back(0, .793, 0)
    parts += [turned([(-.004, .021), (.006, .021), (.010, .018), (.010, .013)], 24, TRIM, at, (0, -1, 0)), turned([(.004, .0125), (.014, .012), (.016, .010), (.016, 0)], 20, CHROME, at, (0, -1, 0))]
    parts += badges.label(badges.spot(skin, FROM_BACK, (-.517, .762), True), .202, .027, "VOLKSWAGEN", RIM, TRIM, .0175, .182)
    # Two plates one step apart, both leaning to the right.
    for x, z, wide, high, text, ink in ((.495, .766, .150, .025, "GOLF", .122), (.590, .758, .066, .027, "CL", .044)):
        place = badges.spot(skin, FROM_BACK, (x, z), True)
        lean = high * .18
        parts.append(badges.plate(place, [(-wide / 2 - lean, -high / 2), (wide / 2 - lean, -high / 2), (wide / 2 + lean, high / 2), (-wide / 2 + lean, high / 2)], TRIM, 0, .003))
        parts.append(badges.word(place, text, high * .74, RIM, ink, .0028, .0040, bold=.05, slant=.30))
    parts.append(tube([(-.36, -1.45, .250), (-.385, -1.60, .250), (-.440, -1.705, .254), (-.478, -1.765, .256)], .019, PLASTIC, 12))


# Both bumpers seen from above, from the wheel arch to the middle, the line INNER inside of them, and their section: (height, how far inside).
ENDS = {True: [(.757, 1.520), (.744, 1.700), (.730, 1.850), (.716, 1.905), (.684, 1.930), (.600, 1.940), (.320, 1.956), (0, 1.962)],
        False: [(.757, -1.538), (.742, -1.660), (.722, -1.760), (.706, -1.790), (.670, -1.804), (.560, -1.811), (.300, -1.820), (0, -1.824)]}
INSIDE = {True: [(.657, 1.520), (.644, 1.690), (.634, 1.790), (.624, 1.815), (.605, 1.830), (.560, 1.840), (.310, 1.856), (0, 1.862)],
          False: [(.657, -1.538), (.642, -1.645), (.630, -1.680), (.620, -1.693), (.600, -1.704), (.530, -1.711), (.290, -1.720), (0, -1.724)]}
SECTION = [(.516, .100), (.508, .045), (.494, .012), (.488, .003), (.4860, .0050), (.4830, .0050), (.4815, .0015), (.4745, .0010), (.4730, .0040), (.4700, .0040), (.4685, .0003),
           (.440, 0), (.4225, .0010), (.4210, .0035), (.4185, .0035), (.4170, .0018), (.400, .012), (.383, .030), (.377, .042), (.384, .100)]


def bumper(front):
    """Grey plastic from arch to arch: a broad ledge, two fine ribs, an upright face and a lip that slopes back. The ends follow the arches."""
    up = .026 if front else 0
    path = plan(ENDS[front], 4)
    beam = wrap(path, [(z + up, d) for z, d in SECTION], PLASTIC, bands={3: TRIM, 4: TRIM, 7: TRIM, 8: TRIM, 12: TRIM, 13: TRIM}, inner=plan(INSIDE[front], 4))
    end = abs(ENDS[front][0][1])
    for v in beam.data.vertices:
        v.co.y += (1 if front else -1) * .40 * max(.500 + up - v.co.z, 0) * smooth(end + .12, end, abs(v.co.y))
    out = [beam]
    if front:
        xs, ys = zip(*sorted((p.x, p.y) for p in path))
        def face(u, v, d):
            return Vector((u, float(np.interp(u, xs, ys)) + d, v))
        out += both([area(face, box_of(.528, .664, .4505, .4935), TRIM, .0015, 8, 2), quad_lens(lambda u, v, d: face(u, v, d + .002), box_of(.532, .660, .4535, .4905), AMBER, .005, 9, 4)])
    return out


def bumpers(parts):
    parts += bumper(True) + bumper(False)
    parts += number_plate(Vector((0, 1.925, .345)), False, TRIM, PLATE, (.480, .100), label=PLATE_TEXT)
    parts += [box((0, 1.60, .345), (.78, .26, .08), TRIM, .012, 1)]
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
    CAR.beside_wheels(parts)
    parts += looking_glass(.255, 1.222, (0, 1.290))


def traffic(level):
    if level == "far":
        stations = [REAR, -1.660, -1.45, -1.23, -1.14, -.90, -.20, .16, .34, .50, .70, .81, .95, 1.40, 1.66, 1.80, FRONT]
    else:
        stations = [REAR, -1.660, -1.23, -1.12, -.20, .22, .38, .81, .95, 1.50, 1.80, FRONT]
    parts, hull = CAR.light(level, stations)
    parts.append(decal(hull, FROM_FRONT, box_of(-.665, .665, .577, .740), TRIM, .004))
    parts.append(decal(hull, FROM_BACK, box_of(-.240, .240, .586, .690), TRIM, .004))
    x, z = LAMP_AT
    n = 10 if level == "far" else 6
    right = [decal(hull, FROM_FRONT, [(x + .092 * math.cos(i * math.tau / n), z + .092 * math.sin(i * math.tau / n)) for i in range(n)], LAMP, .009),
             decal(hull, FROM_BACK, box_of(.272, .670, .576, .636), TAIL, .005), decal(hull, FROM_BACK, box_of(.272, .400, .636, .705), TAIL, .005),
             decal(hull, FROM_BACK, box_of(.400, .500, .636, .705), REFLECTOR, .005), decal(hull, FROM_BACK, box_of(.500, .670, .636, .705), AMBER, .005)]
    if level == "far":
        right += [decal(hull, SIDE_R, [(b, .705), (a, .705), (a, .723), (b, .723)], TRIM, .004) for a, b in ((1.42, -.23), (-.23, -1.66))]
        right += [box((.800, .400, .958), (.140, .055, .094), TRIM)]
    parts += both(right)
    for front in (True, False):
        line, up = ENDS[front], .026 if front else 0
        half = [line[0], line[3], line[5], line[7]] if level == "far" else [line[0], line[3], line[7]]
        parts.append(wrap(plan(half, 0), [(.514 + up, .090), (.488 + up, 0), (.420 + up, 0), (.380 + up, .040)], PLASTIC))
        if front and level == "far":
            parts += both([box((.594, 1.940, .472), (.130, .010, .040), AMBER)])
    return parts + [box((0, 1.925, .345), (.48, .012, .100), TRIM)]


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
