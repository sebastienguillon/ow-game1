"""Mid-engined V8 two-seater with a lift-out roof. Run as in carkit.py.

Traced from two side photos, and through cameras solved from the front, the front quarter and above. What makes the shape: a
sharp low nose whose top is level from one side to the other, without a crown over the wheels, a black line all along the waist, a duct pressed into the door, louvred sail panels with flat faces and a straight crest that fall
to the tail and spread as they go, a domed engine lid between them, a steep small rear window, four round lamps, and star-shaped wheels.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from coachwork import *
from grand_touring import cockpit, exhaust

AXLE, TRACK, RADIUS, TIRE_W, LIP = 1.17, .73, .316, .215, .21
SEAT_AT = (.351, -.080, .252)
FRONT, REAR = 2.160, -1.968
SILL, WAIST = .276, .489
PLATE_TEXT = "5928 VX 75"
# The middle of the car: roof, screen, bonnet.
CENTRE = Curve((-.52, 1.100), (-.46, 1.115), (-.36, 1.130), (-.15, 1.137), (.03, 1.126), (.125, 1.098), (.200, 1.065), (.45, .955), (.70, .845), (.82, .793), (.862, .777),
               (.900, .781), (.96, .789), (1.05, .795), (1.15, .794), (1.296, .780), (1.456, .752), (1.616, .712), (1.716, .684), (1.85, .648), (1.946, .620), (2.06, .574), (FRONT, .528))
# The crest of the sail panels falls in a straight line, seen from the side as well as from above. The engine lid between them is domed.
SAIL = Curve((REAR, .800), (-1.86, .804), (-1.68, .834), (-1.48, .881), (-1.28, .930), (-1.00, .994), (-.70, 1.050), (-.50, 1.078), (-.44, 1.080))
RAIL = Curve((REAR, .694), (-1.90, .688), (-1.68, .660), (-1.48, .6285), (-1.28, .593), (-1.00, .5455), (-.85, .5225), (-.70, .502), (-.60, .4905), (-.50, .4795))
DECK = Curve((REAR, .825), (-1.90, .830), (-1.70, .845), (-1.48, .863), (-1.20, .881), (-.90, .894), (-.660, .901), (-.640, .908), (-.585, 1.040), (-.560, 1.086), (-.52, 1.100), (-.44, 1.115))
BELT = Curve((REAR, .778), (-1.90, .784), (-1.70, .798), (-1.20, .812), (-.44, .797), (.23, .752), (.62, .752), (.80, .752), (1.1, .752), (1.3, .738), (1.5, .700), (1.7, .646), (1.9, .588), (2.06, .537), (FRONT, .508))
WIDTH = Curve((REAR, .818), (-1.90, .834), (-1.60, .844), (-1.17, .850), (-.60, .845), (.20, .840), (.75, .844), (1.17, .846), (1.45, .832), (1.68, .808), (1.90, .782), (2.04, .764), (FRONT, .738))
BOTTOM = Curve((REAR, .400), (-1.88, .385), (-1.62, .310), (-1.54, .300), (-1.46, .168), (1.44, .168), (1.56, .236), (FRONT, .236))


def w(inward, nose=0.0):
    return lambda y: WIDTH(y) - inward - nose * smooth(1.3, FRONT, y)


def house(z):
    """Half width of the cabin at the height z, without the bulge of its sides."""
    return .740 - (z - .80) * .930


def bow(y):
    """Seen from above the sides curve in behind the doors."""
    return .022 * min(y + .20, 0) ** 2


def foot(y):
    """The cabin and the shoulder below it narrow towards the foot of the screen."""
    return .075 * smooth(.10, .70, y) * smooth(1.30, .85, y)


def old_side(y):
    """The skin above the belt from the screen forwards: a curve through few points, which sags between them."""
    low = BELT(y) + .010
    return Curve((BELT(y), WIDTH(y) - .066 - .010 * smooth(1.3, FRONT, y) - foot(y)), (low, min(house(low), WIDTH(y) - .078 - .012 * smooth(1.3, FRONT, y)) - foot(y)),
                 (1.03, house(1.03) - foot(y) * .5), (1.19, house(1.19)))


def post(y, z):
    """The plane of the quarter light, which goes on as the painted face of the windscreen pillar. The pillar is a slim strip of even width between
    two straight lines: this one is its lower edge, from the front corner of the roof to the front end of the door. The screen begins 4 cm above it."""
    return .490 + .381 * (y - .14) + .95 * (1.048 - .575 * (y - .14) - z)


def cabin_line(t):
    """A line of the skin above the belt. Doors, hoop and sail panels are one surface that bulges from the sill to the roof and along the car:
    the line lies at the height t along the doors, and as far up the outer face of the sail panel behind them."""
    k = (t - .807) / .271
    bulge = .100 * k * (1 - k) * (1 if k < 1 else .5)

    def z(y):
        return BELT(y) + .010 + (SAIL(y) - BELT(y) - .010) * k if y < -.50 else max(t, BELT(y) + .010 + .2 * (t - .807))

    def x(y):
        if y < -.50:
            return SILL_LINE(y) + (RAIL(y) - SILL_LINE(y)) * k + bulge
        door = house(z(y)) + bulge - bow(y) - foot(y) * (1 - .5 * k)
        door += (post(y, z(y)) - door) * smooth(-.40, .16, y)
        front = smooth(.66, .84, y)
        return door + (old_side(y)(z(y)) - door) * front if front else door
    return z, x


SILL_LINE = Curve((REAR, .720), (-1.20, .722), (-.50, house(.807) - bow(-.50)))    # where the sail panels rise from the shoulder

LINES = [Line(BOTTOM, w(.120), 1), Line(lambda y: BOTTOM(y) + .012, w(.075), 1, fine=True), Line(lambda y: max(BOTTOM(y) + .020, SILL - .004), w(.060), 1, True),
         Line(lambda y: max(BOTTOM(y) + .024, SILL), w(.046), 2), Line(lambda y: max(BOTTOM(y) + .040, .385), w(.021), 2), Line(.480, w(.003), 1, True, True),
         Line(.498, w(0), 3, True), Line(lambda y: .498 + (BELT(y) - .498) * .36, w(.008), 3), Line(lambda y: .498 + (BELT(y) - .498) * .72, lambda y: WIDTH(y) - .028 - foot(y) * .4, 2),
         Line(BELT, lambda y: WIDTH(y) - .066 - .010 * smooth(1.3, FRONT, y) - foot(y), 1, True),
         Line(lambda y: BELT(y) + .010, lambda y: SILL_LINE(y) if y < -.50 else min(house(BELT(y) + .010), WIDTH(y) - .078 - .012 * smooth(1.3, FRONT, y)) - bow(y) - foot(y), 1),
         Line(*cabin_line(.817), 2, fine=True), Line(*cabin_line(.880), 1, fine=True), Line(*cabin_line(.955), 1, fine=True), Line(*cabin_line(1.03), 2), Line(*cabin_line(1.19), 1)]


# How far the screen curves back towards the sides: not at all under the roof, by a hand's breadth at its foot.
WRAP = Curve((.14, 0), (.28, .110), (.40, .205), (.55, .284), (.71, .332), (.85, .332), (1.10, 0))


def top(x, y):
    a = abs(x)
    if y < -.50:
        edge, crown = RAIL(y), .11 + (.045 * smooth(-.70, -.95, y) - .100 * smooth(-1.25, -1.90, y)) * smooth(-.62, -.70, y)
        lid = DECK(y) - crown * x * x
        return lid + max(SAIL(y) - (DECK(y) - crown * edge * edge), 0) * smooth(edge - .062, edge - .018, a)
    fall = .110 - .070 * smooth(.05, .22, y) + .022 * smooth(.50, .70, y) - .027 * smooth(.80, .94, y)
    return CENTRE(y + WRAP(y) * x * x) - fall * x * x


def corner(y):
    return .020 + .038 * smooth(-.56, -.44, y) - .042 * smooth(.02, .16, y) + .034 * smooth(.68, .84, y) - .034 * smooth(1.5, 2.1, y)


# How far the front lies behind its sharp edge, by height: steep under the bumper, then well rounded towards the chin.
TUCK = Curve((.225, .180), (.250, .145), (.275, .105), (.300, .072), (.335, .042), (.385, .022), (.450, .008), (.505, 0))


def warp(x, y, z):
    f, b = smooth(1.52, FRONT, y), smooth(-1.60, REAR, y)
    a = abs(x)
    # The wings stand out a little around the wheels.
    for wheel in (1.190, -1.174):
        away = math.hypot(y - wheel, z - .316) - .405
        x += math.copysign(.020, x) * smooth(.150, .015, away) * smooth(.60, .72, a) * smooth(.20, .32, z)
    y -= f * (.045 * x * x + .070 * (a / .745) ** 14 + (TUCK(max(z, .225)) if z < .505 else 0))
    y += b * (.030 * x * x + .045 * (a / .82) ** 12 + .30 * max(.56 - z, 0))
    return x, y, z


STATIONS = [*np.linspace(REAR, -1.86, 8), *np.linspace(-1.80, -.72, 19), *np.linspace(-.685, -.50, 16), -.47, -.44, *np.linspace(-.38, .06, 7), .125, *np.linspace(.15, .95, 36),
            *np.linspace(1.0, 1.90, 17), *np.linspace(1.95, FRONT, 12)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .04, .065, .09, .115, .14, .165, .19, .22, .27, .34, .45, .60, .80, 1], warp, .012, .018)
COACH.few = {"far": [0, .11, .55, 1], "tiny": [0, .12, .22, 1]}

ARCH_F = smooth_line([(1.600, .170), (1.580, .272), (1.545, .389), (1.511, .502), (1.471, .575), (1.401, .647), (1.303, .702), (1.184, .719), (1.065, .702), (.966, .643),
                      (.887, .556), (.847, .487), (.818, .370), (.806, .260), (.802, .150)], 3)
ARCH_B = smooth_line([(-.782, .150), (-.787, .272), (-.801, .389), (-.826, .497), (-.876, .575), (-.955, .653), (-1.054, .702), (-1.174, .717), (-1.292, .702), (-1.381, .653),
                      (-1.460, .575), (-1.510, .487), (-1.539, .389), (-1.560, .285), (-1.570, .200)], 3)
SIDE_GLASS = [[(-.424, .814, .012), (-.442, 1.020, .014), (-.15, 1.030, .3), (.132, 1.020, .014), (.324, .762, .010)],
              [(.357, .760, .010), (.183, 1.010, .012), (.624, .760, .010)]]
SCREEN = mirror_x([(0, 1.070, .5), (.26, 1.064, .3), (.4577, 1.052, .032), (.6535, .757, .022), (.40, .781, .3), (0, .790, .5)])
# The same outline from above, for the light versions: on their coarse skin the rays from the front would paint the bonnet as well.
SCREEN_ABOVE = mirror_x([(0, .188, .5), (.26, .190, .3), (.4577, .207, .032), (.6535, .711, .022), (.40, .775, .3), (0, .829, .5)])
BACKLIGHT = mirror_x([(0, 1.052, .5), (.22, 1.049, .3), (.378, 1.036, .030), (.408, .916, .030), (0, .926, .5)])
LOUVRE = [(-.996, .845, .012), (-.968, .830, .012), (-.480, .816, .012), (-.510, 1.022, .016), (-.955, .882, .02)]
SCOOP = [(-.690, .771, .020), (-.440, .772, .1), (-.130, .741, .3), (.185, .706, .012), (.205, .694, .008), (.180, .684, .012), (-.090, .650, .3), (-.424, .632, .2), (-.650, .640, .025),
         (-.678, .690, .1)]
# These two look at the rounded corners.
CORNER_F = Frame((.70, 2.06, 0), (-1, .55, 0), (-.55, -1, 0))


def duct(skin):
    """The hollow in the door: nothing at the mirror, a hand deep where the air goes in."""
    tool = pocket(skin, SIDE_R, rounded(SCOOP, .02), .11, PAINT, .025, .04)
    for v in tool.data.vertices:
        hit = SIDE_R.shoot(skin, (v.co.y, v.co.z))
        if hit and v.co.x < hit[0].x - .02:
            # Shallow along the door, whose inner panel is close behind.
            v.co.x = hit[0].x - .003 - .078 * (1 - smooth(-.66, -.50, v.co.y)) - .030 * (1 - smooth(-.46, .20, v.co.y))
    return tool


def shell(parts, panes):
    hull = COACH.hull()
    skin, screen = Skin(hull), behind(hull, lambda x: .872 - .332 * x * x)
    # Black sills, and the lift-out panel between the screen and the hoop.
    blacken(hull, lambda c, n, z: z < SILL + .002 and -.82 < c.y < .84)
    blacken(hull, lambda c, n, z: (c.z > 1.033 or c.z > 1.012 and n.z > .45) and -.445 < c.y < .128)
    cuts = [COACH.room(-.50, .70, .185, wall=.045, lid=.028)] + tub(ARCH_F, .48) + tub(ARCH_B, .48)
    for line in SIDE_GLASS:
        cuts += hole(rounded(line, .02))
    cuts += [pocket(screen, FROM_FRONT, rounded(SCREEN, .05), .20, TRIM, .09, .02), pocket(skin, FROM_BACK, rounded(BACKLIGHT, .05), .16, TRIM, .09),
             pocket(skin, FROM_FRONT, rounded(box_of(-.690, .690, .302, .492), .040), .12, TRIM, .06)]
    cuts += both([duct(skin), pocket(skin, SIDE_R, rounded(LOUVRE, .012), .011, CABIN, .04, .03, False)])
    slats(parts, cuts, skin)
    carve(hull, cuts)
    # It is dark where the duct turns into the engine bay.
    blacken(hull, lambda c, n, z: n.y > .45 and -.72 < c.y < -.60 and .63 < c.z < .78 and abs(c.x) > .6)
    # The slope under the grille is painted, with three slots in it.
    blacken(hull, lambda c, n, z: c.y > 1.80 and n.y > .3 and .232 < c.z < .301, PAINT)
    parts.append(hull)
    right, clear = [], []
    for line in SIDE_GLASS:
        g, seal = glaze(skin, SIDE_R, rounded(line, .02), .022, sunk=.007)
        clear.append(g)
        right += seal
    for frame, line in ((FROM_FRONT, SCREEN), (FROM_BACK, BACKLIGHT)):
        g, seal = glaze(screen if frame is FROM_FRONT else skin, frame, rounded(line, .05), .020 if frame is FROM_FRONT else .014, None, .10)
        panes.append(g)
        parts += seal
    panes += both(clear)
    # The grille in the sail panels: a black panel, thin bright blades that follow the bulge of the skin and stand level with it, and a round lock.
    side = on(skin, SIDE_R)
    high = lambda y: float(np.interp(y, [-.955, -.510], [.882, 1.022])) - .020
    low = lambda y: float(np.interp(y, [-.968, -.480], [.830, .816])) + .014
    for y in np.linspace(-.912, -.530, 17):
        rows = [[side(y + .020 * (1 - t) + h, low(y) + (high(y) - low(y)) * t, d) for h, d in ((-.0044, -.026), (-.0032, .0015), (.0032, .0015), (.0044, -.026))] for t in (0, .25, .5, .75, 1)]
        right.append(sheet(rows, RIM, (-1, 0, 0)))
    at, nor, _ = SIDE_R.shoot(skin, (-.948, .845))
    right.append(turned([(-.010, .010), (.001, .010), (.003, .008), (.003, 0)], 14, CHROME, at, nor))
    right.append(ribbon(skin, SIDE_R, rounded(LOUVRE, .012), .010, TRIM, .002, True, .025, .002))
    right += [lip(skin, ARCH_F[4:-5], rise=.008, width=.040), lip(skin, ARCH_B[5:-4], rise=.008, width=.040)]
    # Rolled edge of the duct.
    right.append(ribbon(skin, SIDE_R, rounded(SCOOP, .02), .010, PAINT, .0010, True, .016, .003))
    front = [(.646, .752), (.690, .716), (.716, .640), (.728, .560), (.729, .487), (.716, .390), (.702, SILL)]
    rear = [(-.428, .792), (-.436, .700), (-.434, .624), (-.401, .487), (-.352, .395), (-.290, .320), (-.232, SILL)]
    # The engine lid takes the rear of the sail panels along: its edge runs down their face and back along the shoulder.
    lid = [(-.735, 1.036), (-.93, .962), (-1.10, .888), (-1.205, .836), (-1.27, .823), (-1.50, .815), (-1.70, .809), (-1.90, .794)]
    right += [seam(skin, SIDE_R, line) for line in (front, rear, lid)]
    # The black line along the waist.
    for a, b in ((2.040, 1.516), (.846, -.826), (-1.514, -1.905)):
        right.append(ribbon(skin, SIDE_R, [(a, WAIST), (b, WAIST)], .017, TRIM, .0022, step=.06, crown=.002))
    for y, r, m in ((-.338, .015, CHROME),):
        at, nor, _ = SIDE_R.shoot(skin, (y, .567))
        right.append(turned([(-.002, r), (.004, r * .95), (.006, 0)], 14, m, at, nor))
    right.append(strip(skin, SIDE_R, [(-.655, .418), (-.520, .418)], .020, .004, CHROME, .05))
    # Side markers.
    right.append(quad_lens(side, [(1.742, .537), (1.630, .537), (1.630, .574), (1.742, .574)], AMBER, .010, 0, 4))
    right.append(patch("markbed", skin, SIDE_R, rounded([(-1.735, .540), (-1.845, .540), (-1.845, .592), (-1.735, .592)], .006), TRIM, .002, .04))
    right.append(quad_lens(side, [(-1.744, .548), (-1.836, .548), (-1.836, .584), (-1.744, .584)], TAIL, .009, 0, 4))
    # The thick black frame of the window under the painted pillar, and the black post between the two windows: the paint ends in one straight line.
    right.append(ribbon(skin, SIDE_R, [(.186, .990), (.592, .757)], .028, TRIM, .0012, step=.05, crown=.003))
    right.append(patch("post", skin, SIDE_R, [(.100, 1.034), (.128, 1.054), (.200, 1.0125), (.357, .756), (.324, .756), (.132, 1.018)], TRIM, .0008, .04))
    # Edge of the roof panel over the doors, hoop seams.
    right.append(ribbon(skin, SIDE_R, [(-.445, 1.036), (-.15, 1.045), (.116, 1.036)], .018, TRIM, .003, step=.04, crown=.003))
    parts += both(right)
    for y in (.125, -.440):
        parts.append(ribbon(skin, FROM_TOP, [(x, y) for x in np.linspace(-.445, .445, 21)], .010, TRIM, .002, step=.06))
    parts += wiper(screen, ((.10, .796, .52, .800), (-.34, .794, .04, .822)), size=.0050)
    return skin


def slats(parts, cuts, skin):
    """Bonnet, lamp covers with their louvres, and the engine lid."""
    right = [ribbon(skin, FROM_TOP, rounded([(.466, 1.412), (.686, 1.412), (.690, 1.922), (.472, 1.922)], .014), .0060, TRIM, .002, True, .016),
             ribbon(skin, FROM_TOP, [(.415, .812), (.420, 1.922), (.408, 1.940), (0, 1.946)], .0050, TRIM, .002, False, .018)]
    parts += both(right)
    vents = [(-.357, .357, 1.622, 1.720, 4), (-.681, -.471, 1.422, 1.698, 9), (.471, .681, 1.422, 1.698, 9), *[tuple(sorted((k * .165, k * .425))) + (-.880, -.690, 7) for k in SIDES]]
    for left, right, lo, hi, n in vents:
        line = rounded([(left, lo), (right, lo), (right, hi), (left, hi)], .006, 2)
        cuts.append(pocket(skin, FROM_TOP, line, .020, CABIN, .066))
        parts.append(ribbon(skin, FROM_TOP, line, .007, TRIM, .002, True))
        for y in np.linspace(lo, hi, n, False):
            slat = [[FROM_TOP.shoot(skin, (x, y + (hi - lo) * t / n))[0] + Vector((0, 0, dz)) for x in np.linspace(left - .001, right + .001, 7)]
                    for t, dz in ((.10, -.002), (.13, .006), (.24, .0065), (.86, -.009))]
            blade = sheet(slat, TRIM, (0, 0, -1))
            finish(blade, 14)
            parts.append(blade)
    # The yellow shield at the tip of the nose.
    parts += badges.ferrari_shield(badges.spot(skin, FROM_TOP, (0, 2.056)), .072)


def bumper(front, level=None):
    if front:
        half = [(.717, 1.995), (.719, 2.055), (.708, 2.104), (.664, 2.136), (.450, 2.168), (0, 2.184)]
        prof = [(.502, .080), (.505, .020), (.500, .006), (.488, 0), (.444, 0), (.431, .006), (.424, .020), (.426, .090)]
    else:
        half = [(.838, -1.790), (.850, -1.880), (.842, -1.965), (.795, -2.022), (.600, -2.042), (0, -2.052)]
        prof = [(.548, .080), (.550, .024), (.540, .010), (.528, .008), (.522, 0), (.445, 0), (.428, .012), (.424, .080)]
    if level:
        half = [half[i] for i in ((0, 2, 3, 5) if level == "far" else (0, 3, 5))]
        prof = [prof[i] for i in ((0, 3, 4, 7) if front else (0, 3, 5, 7))]
    return wrap(plan(half, 0 if level else 4), prof, TRIM)


def chin(level=None):
    """Lip under the nose, in the colour of the car."""
    half = [(.806, 1.600), (.792, 1.720), (.768, 1.825), (.722, 1.896), (.560, 1.955), (0, 1.990)]
    prof = [(.252, .070), (.244, .030), (.186, 0), (.176, .002), (.170, .012), (.172, .120)]
    if level:
        half, prof = [half[i] for i in (0, 2, 3, 5)], [prof[i] for i in (0, 2, 4, 5)]
    return wrap(plan(half, 0 if level else 4), prof, PAINT)


def face(parts, skin):
    ahead = on(skin, FROM_FRONT)
    blade = bumper(True)
    parts += [blade, chin()]
    # Bright egg crate set back in the dark mouth, a lamp at either end of it, all below the bumper.
    y0 = ahead(0, .36, 0).y - .050
    for z in (.318, .345, .372, .399):
        parts.append(box((0, y0, z), (.92, .020, .005), RIM, .002, 1))
    for x in np.linspace(-.44, .44, 11):
        parts.append(sheet([[Vector((x + h, y0 + .008 + d, z)) for h, d in ((-.0025, -.02), (0, 0), (.0025, -.02))] for z in (.306, .424)], RIM, (0, -1, 0)))
    parts += badges.horse(badges.Place((0, y0 + .010, .362), (0, 1, 0)), .086, CHROME, 0, .006)
    ya = ahead(.556, .36, 0).y - .012
    right = [box((.556, ya - .040, .364), (.176, .060, .106), TRIM, .012, 2), box((.556, ya - .010, .364), (.164, .016, .094), CHROME, .010, 3)]
    lens = quad_lens(lambda u, v, d: Vector((u, ya - .002 + d, v)), box_of(.482, .630, .325, .403), LAMP, .010, 10)
    frost(lens, 6)
    right.append(lens)
    b = on(Skin(blade), FROM_FRONT)
    right += [quad_lens(lambda u, v, d: b(u, v, d + .002), box_of(.536, .668, .438, .490), AMBER, .006, 9, 5),
              quad_lens(lambda u, v, d: b(u, v, d + .002), box_of(.462, .532, .438, .490), REFLECTOR, .006, 5, 5)]
    parts += both(right)
    for a, b in ((-.470, -.215), (-.185, .185), (.215, .470)):
        parts.append(patch("slot", skin, FROM_FRONT, rounded(box_of(a, b, .262, .281), .008), TRIM, .002, .04))
    parts += number_plate(Vector((0, 2.110, .268)), False, TRIM, PLATE, (.400, .084), RIM, PLATE_TEXT)


def rear(parts, skin):
    back = on(skin, FROM_BACK)
    parts.append(bumper(False))
    right = []
    for x, m, eye in ((.512, TAIL, TAIL), (.684, AMBER, REFLECTOR)):
        at = back(x, .715, 0)
        right += [turned([(-.02, .084), (.012, .084), (.020, .080), (.018, 0)], 30, TRIM, at, (0, -1, 0)),
                  turned([(.017, .077), (.024, .075), (.030, .064), (.033, .044), (.033, .033), (.032, 0)], 30, m, at, (0, -1, 0)),
                  turned([(.033, .031), (.037, .029), (.039, .015), (.039, 0)], 22, eye, at, (0, -1, 0))]
        right += [turned([(.029, r + .003), (.034, r + .001), (.031, r)], 24, m, at, (0, -1, 0)) for r in (.050, .062)]
    # Paired pipes and the dark space below the tail.
    for x in (.392, .470):
        right += exhaust(x, -2.010, .365)
    parts += both(right)
    # Shadow line under the lip of the engine lid.
    parts.append(ribbon(skin, FROM_BACK, [(x, .800 - .040 * x * x) for x in np.linspace(-.690, .690, 25)], .009, TRIM, .002, step=.08))
    parts += badges.horse(badges.spot(skin, FROM_BACK, (-.340, .708)), .080, CHROME, 0, .004)
    parts += badges.shadowed(badges.spot(skin, FROM_BACK, (.340, .7270), True), "308", .027, .084, bold=.03)
    parts += [badges.word(badges.spot(skin, FROM_BACK, (.340, y), True), text, high, TRIM, wide, z1=.0025, bold=.02) for y, text, high, wide in ((.6985, "GTS", .0145, .046), (.6765, "quattrovalvole", .0125, .125))]
    parts += badges.ferrari_word(badges.spot(skin, FROM_TOP, (0, -1.905), True), .210, CHROME, 0, .002)
    parts += number_plate(back(0, .706, .006), True, TRIM, PLATE, (.500, .106), label=PLATE_TEXT)
    parts += [box((0, -1.840, .330), (1.36, .16, .110), TRIM, .030, 2), box((0, -1.900, .392), (.56, .06, .030), CABIN, .006, 1)]


def mirrors():
    return both([tube([(.748, .345, .762), (.784, .300, .792), (.814, .270, .814)], .018, TRIM, 8), box((.842, .232, .824), (.158, .078, .100), TRIM, .024, 4, rot=(0, 0, -.16)),
                 box((.835, .192, .824), (.134, .008, .080), REFLECTOR, .004, 1, rot=(0, 0, -.16))])


def interior(parts):
    seats = []
    cockpit(seats, *SEAT_AT, True)
    for o in seats:
        for v in o.data.vertices:       # the cushions rest on the floor
            v.co.z = max(v.co.z, .196)
    parts += seats
    parts += [box((0, .02, .190), (1.36, 1.2, .02), CABIN), box((0, -.470, .600), (1.30, .02, .50), CABIN), box((0, .085, 1.022), (.18, .026, .050), TRIM, .012, 3)]
    for x in (-.032, 0, .032):
        parts.append(box((x, .122, .362), (.008, .099, .003), TRIM, .001, 1))
    parts += both([box((.049, -.017, .347), (.04, .081, .017), SEAT, .006)])


def star_wheel():
    """Five broad flat points that run out into the rim, dark gaps between them."""
    tire = [(.087, .205), (.103, .222), (.108, .256), (.105, .282), (.089, .306), (.067, .316), (.036, .316), (.033, .310), (.030, .316)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.020, 0, None), (.018, .120, CABIN), (.010, .165, TRIM), (.050, .170, TRIM), (.058, .177, PLATE), (.074, .186, PLATE), (.086, .191, PLATE), (.094, .204, PLATE),
                   (.097, .211, PLATE), (-.088, .211, TRIM), (-.088, 0, TRIM)], 24),
             spin([(.098, 0, None), (.098, .021, RIM), (.099, .025, CHROME), (.094, .029, PLATE), (.092, .072, PLATE), (.080, .080, PLATE), (.030, .080, TRIM)], 20)]
    for a in np.linspace(math.pi / 2, math.pi * 2.5, 5, False):
        # Broad at the hub, narrow where it meets the rim.
        blade = prism(rounded([(.040, -.058), (.108, -.040), (.182, -.017), (.182, .017), (.108, .040), (.040, .058)], .006, 1), "x", .040, .088, PLATE)
        for v in blade.data.vertices:
            v.co.x -= .020 * smooth(.080, .180, v.co.y)
        blade.data.transform(Matrix.Rotation(a, 4, "X"))
        parts.append(blade)
        c = (.052 * math.cos(a), .052 * math.sin(a))
        parts.append(spin([(.102, 0, None), (.102, .008, CHROME), (.096, .011, CHROME), (.090, .011, RIM)], 6, c))
    parts += badges.ferrari_cap(badges.Place((.0982, 0, 0), (1, 0, 0)), .0205)
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def traffic(level):
    if level == "far":
        stations = [REAR, -1.88, -1.50, -1.10, -.70, -.645, -.565, -.44, .125, .19, .45, .70, .86, 1.13, 1.45, 1.80, 2.06, FRONT]
    else:
        stations = [REAR, -1.70, -1.10, -.67, -.56, -.44, .125, .20, .70, .87, 1.25, 1.75, FRONT]
    parts, hull = light(COACH, level, stations, (ARCH_F, ARCH_B), [], [], .48)
    blacken(hull, lambda c, n, z: c.z > 1.04 and -.44 < c.y < .125)
    k = 2 if level == "far" else 1
    parts += [decal(hull, FROM_TOP, rounded(SCREEN_ABOVE, .05, k), GLASS, .008), decal(hull, FROM_BACK, rounded(BACKLIGHT, .05, k), GLASS, .008),
              decal(hull, FROM_FRONT, box_of(-.690, .690, .302, .492), TRIM), *both([decal(hull, FROM_TOP, box_of(.165, .425, -.880, -.700), TRIM)]),
              decal(hull, FROM_TOP, box_of(-.357, .357, 1.622, 1.720), TRIM), decal(hull, FROM_BACK, box_of(-.25, .25, .653, .759), TRIM)]
    glass = [[(-.424, .800), (-.442, 1.022), (.150, 1.022), (.612, .764)]]
    right = [decal(hull, SIDE_R, p, GLASS) for p in glass] + [decal(hull, SIDE_R, [p[:2] for p in LOUVRE], TRIM), decal(hull, FROM_TOP, box_of(.471, .681, 1.422, 1.698), TRIM)]
    right += [decal(hull, SIDE_R, [p[:2] for p in (SCOOP[0], SCOOP[1], (.05, .715), (.05, .672), SCOOP[7], SCOOP[8])], TRIM),
              decal(hull, SIDE_R, [(-.82, .180), (.84, .180), (.84, SILL), (-.82, SILL)], TRIM)]
    n = 10 if level == "far" else 6
    for x, m in ((.512, TAIL), (.684, AMBER)):
        right.append(decal(hull, FROM_BACK, [(x + .080 * math.cos(b), .715 + .080 * math.sin(b)) for b in np.linspace(0, math.tau, n, False)], m, .008))
    front, tail, lower = bumper(True, level), bumper(False, level), chin(level)
    right.append(decal(front, FROM_FRONT, box_of(.470, .668, .436, .492), AMBER, .005))
    if level == "far":
        right += [decal(hull, SIDE_R, [(-1.905, .478), (2.040, .478), (2.040, .500), (-1.905, .500)], TRIM, .005), box((.842, .232, .824), (.158, .078, .100), TRIM),
                  decal(hull, FROM_FRONT, box_of(.482, .630, .325, .403), LAMP, .010), box((.351, -.380, .880), (.280, .110, .140), ENAMEL)]
    return parts + both(right) + [front, tail, lower, box((0, -1.840, .330), (1.30, .16, .11), TRIM), box((0, 2.110, .268), (.40, .012, .084), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    interior(parts)
    parts += mirrors()
    return done(parts, panes, star_wheel())


if __name__ == "__main__":
    run(Spec("targa", AXLE, RADIUS, TIRE_W, TRACK, LIP, lambda p: True, lift=.020, far_only=traffic, disc=PLATE, far_glass=False), build)
