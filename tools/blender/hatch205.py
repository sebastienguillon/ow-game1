"""First-series five-door 1.1 GL. Run as in carkit.py.

Traced from side, front and rear photos. What makes the shape: a taut wedge from the low bonnet to the high tail, a broad
rear pillar, trapezoid lamps joined by a grille of thin body-coloured bars, wrap-around tail lamps with a ribbed panel
between them, and slim grey bumpers over a lower apron that tucks in.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coachwork import *
from smallcars import seating

AXLE, TRACK, RADIUS = 1.21, .6625, .281
FRONT, REAR = 1.838, -1.800
CENTRE = Curve((REAR, .720), (-1.792, .752), (-1.768, .797), (-1.715, .855), (-1.587, .971), (-1.416, 1.119), (-1.245, 1.257), (-1.125, 1.342),
               (-1.085, 1.359), (-.94, 1.370), (-.69, 1.377), (-.43, 1.379), (-.20, 1.375), (.07, 1.364), (.19, 1.351), (.245, 1.331),
               (.335, 1.267), (.506, 1.158), (.677, 1.048), (.805, .964), (.862, .928), (.90, .921), (1.0, .911), (1.19, .888),
               (1.40, .856), (1.60, .826), (1.72, .806), (1.79, .790), (FRONT, .770))
WIDTH = Curve((REAR, .748), (-1.68, .766), (-1.45, .776), (-1.0, .780), (.2, .781), (1.1, .779), (1.45, .771), (1.65, .760), (FRONT, .744))


def w(inward, tail=0.0, nose=0.0):
    return lambda y: WIDTH(y) - inward - tail * smooth(-.95, REAR, y) - nose * smooth(.9, FRONT, y)


BOTTOM = Curve((REAR, .47), (-1.60, .44), (-1.48, .238), (1.42, .238), (1.56, .42), (FRONT, .47))
LINES = [Line(BOTTOM, w(.095), 1), Line(lambda y: BOTTOM(y) + .024, w(.062), 2), Line(lambda y: max(BOTTOM(y) + .06, .345), w(.029), 2),
         Line(.45, w(.010), 2), Line(.572, w(0), 2, True), Line(.62, w(.003), 3), Line(.73, w(.010), 3), Line(.815, w(.022), 2),
         Line(.868, w(.036, .004), 2), Line(.900, w(.047, .010), 3), Line(1.10, w(.113, .030), 4), Line(1.36, w(.215, .045), 1)]


def top(x, y):
    bow = (.13 + .17 * smooth(.25, .75, y) * smooth(1.35, .92, y)) * smooth(.10, .28, y) - .10 * smooth(-.85, -1.15, y)
    z = CENTRE(y + bow * x * x)
    hood = smooth(.80, .92, y)
    a = abs(x)
    # The bonnet's middle stands a little proud, between two soft folds that run from the lamps to the screen.
    fold = (.009 * smooth(.50, .585, a) + .030 * x * x + .014 * smooth(.60, .76, a)) * (1 - .45 * smooth(1.3, 1.8, y))
    return z - (1 - hood) * (.075 * x * x) - hood * fold


def corner(y):
    return .040 - .008 * smooth(.6, .9, y) + .014 * smooth(-1.0, -1.2, y)


def warp(x, y, z):
    f, b = smooth(1.42, FRONT, y), smooth(-1.42, REAR, y)
    a = abs(x)
    y -= f * (.090 * x * x + .060 * (a / .745) ** 10 + .30 * max(z - .60, 0) + .10 * smooth(.50, .36, z))
    y += b * (.065 * x * x + .065 * (a / .748) ** 11 + .05 * smooth(.56, .40, z))
    return x, y, z


STATIONS = [*np.linspace(REAR, -1.04, 38), *np.linspace(-.97, .10, 16), *np.linspace(.16, .94, 40), *np.linspace(.99, FRONT, 25)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .06, .10, .15, .20, .25, .30, .45, .65, .85, 1], warp, .024, .022)

ARCH_F = smooth_line([(1.512, .30), (1.500, .355), (1.482, .446), (1.440, .528), (1.366, .597), (1.265, .643), (1.164, .652), (1.060, .627),
                      (.955, .558), (.884, .462), (.838, .357), (.806, .264), (.798, .23)], 3)
ARCH_B = smooth_line([(-.852, .23), (-.866, .304), (-.888, .420), (-.938, .520), (-1.035, .588), (-1.177, .609), (-1.300, .594), (-1.400, .523),
                      (-1.462, .437), (-1.490, .345), (-1.498, .29)], 3)
SIDE_GLASS = [[(.560, .888, .010), (.330, 1.044, .3), (.140, 1.224, .06), (.035, 1.274, .15), (-.13, 1.290, .3), (-.332, 1.299, .018), (-.262, 1.03, .3), (-.198, .888, .014)],
              [(-.287, .891, .014), (-.346, 1.09, .3), (-.386, 1.293, .018), (-.62, 1.299, .3), (-.905, 1.294, .04), (-.985, 1.262, .04), (-1.080, 1.128, .3), (-1.206, .925, .016), (-1.190, .891, .010)]]
SCREEN = mirror_x([(0, 1.322, .5), (.34, 1.312, .3), (.500, 1.292, .045), (.672, .966, .045), (.42, .945, .3), (0, .938, .5)])
BACKLIGHT = mirror_x([(0, 1.312, .5), (.32, 1.309, .3), (.474, 1.299, .045), (.618, .998, .060), (.36, .982, .3), (0, .977, .5)])
# These two look at the rounded corners, where the lamps turn into the sides.
CORNER_F = Frame((.70, 1.72, 0), (-1, 1, 0), (-1, -1, 0))
CORNER_B = Frame((.70, -1.72, 0), (1, 1, 0), (-1, 1, 0))
HEADLAMP = [(.404, .602), (.690, .602), (.676, .738), (.432, .730)]


def shell(parts, panes):
    hull = COACH.hull()
    skin = Skin(hull)
    cuts = [COACH.room(-1.38, .74, .27, shelf=(-.80, .67))] + tub(ARCH_F, .455) + tub(ARCH_B, .455)
    for line in SIDE_GLASS:
        cuts += hole(rounded(line, .02))
    cuts += [pocket(skin, FROM_FRONT, rounded(SCREEN, .05), .20, TRIM, .09), pocket(skin, FROM_BACK, rounded(BACKLIGHT, .05), .20, TRIM, .09),
             pocket(skin, FROM_FRONT, rounded(mirror_x([(0, .728), (.420, .724, .008), (.396, .606, .008), (0, .606)]), .01), .034, TRIM, .06)]
    carve(hull, cuts)
    parts.append(hull)
    right, clear = [], []
    for line in SIDE_GLASS:
        g, seal = glaze(skin, SIDE_R, rounded(line, .02), .020)
        clear.append(g)
        right += seal
    for frame, line in ((FROM_FRONT, SCREEN), (FROM_BACK, BACKLIGHT)):
        g, seal = glaze(skin, frame, rounded(line, .05), .026, None, .12)
        panes.append(g)
        parts += seal
    panes += both(clear)
    # Post of the fixed rear quarter light, and the black sail that carries the mirror.
    right.append(ribbon(skin, SIDE_R, [(-.848, .894), (-.874, 1.290)], .030, TRIM, -.001, crown=.004))
    right.append(patch("sail", skin, SIDE_R, rounded([(.558, .892), (.422, .984), (.416, .892)], .006), TRIM, .001, .05))
    right += [lip(skin, ARCH_F, rise=.006, width=.032), lip(skin, ARCH_B, rise=.006, width=.032)]
    front = [(.734, .345), (.748, .405), (.762, .567), (.754, .728), (.714, .846), (.655, .912), (.560, .972), (.350, 1.145), (.205, 1.268),
             (.130, 1.302), (.03, 1.317), (-.13, 1.326), (-.36, 1.331)]
    rear = [(-.36, 1.331), (-.62, 1.331), (-.915, 1.326), (-1.012, 1.286), (-1.108, 1.150), (-1.206, .975), (-1.226, .910), (-1.202, .815),
            (-1.146, .700), (-1.092, .634), (-.996, .594), (-.916, .506), (-.882, .405), (-.868, .345)]
    post = [(-.360, 1.328), (-.340, 1.24), (-.284, 1.03), (-.240, .87), (-.216, .73), (-.205, .607), (-.208, .47), (-.217, .345)]
    right += [seam(skin, SIDE_R, line) for line in (front, rear, post)]
    right.append(seam(skin, SIDE_R, [(.734, .345), (-.868, .345)], n=0))
    # Drip moulding along the roof.
    drip = [(.700, .930), (.480, 1.080), (.250, 1.272), (.160, 1.318), (.03, 1.334), (-.4, 1.345), (-.9, 1.341), (-1.04, 1.325)]
    right.append(ribbon(skin, SIDE_R, smooth_line(drip, 5), .007, TRIM, .0035, step=.018))
    # Rubbing strip.
    for a, b in ((.922, .768), (.754, -.199), (-.212, -.918)):
        right.append(strip(skin, SIDE_R, [(a, .5775 - .003 * (a - .9)), (b, .5775 - .003 * (b - .9))], .026, .008, TRIM, .08))
    # Handles: black flaps in a shallow recess.
    for y, z in ((-.068, .765), (-.995, .775)):
        cup = rounded([(y - .076, z - .025), (y + .076, z - .025), (y + .076, z + .025), (y - .076, z + .025)], .008)
        right.append(patch("cup", skin, SIDE_R, cup, TRIM, .002, .04))
        at, nor = SIDE_R.shoot(skin, (y, z + .006))[:2]
        right.append(box(at + nor * .006, (.012, .140, .030), TRIM, .005, 2, rot=(0, -.10, 0)))
        right.append(ribbon(skin, SIDE_R, [(y - .070, z - .016), (y + .070, z - .016)], .005, SEAT, .009))
    at, nor, _ = SIDE_R.shoot(skin, (-.103, .708))
    right.append(turned([(-.002, .013), (.004, .012), (.006, 0)], 14, CHROME, at, nor))
    parts += both(right)
    # Bonnet, tailgate, and the air inlet in front of the screen.
    parts += both([seam(skin, FROM_TOP, [(.700, .868), (.700, 1.10), (.694, 1.40), (.678, 1.62), (.655, 1.735)])])
    parts.append(seam(skin, FROM_TOP, [(-.700, .868), (-.38, .902), (0, .914), (.38, .902), (.700, .868)]))
    gate = mirror_x([(0, 1.350), (.36, 1.346), (.520, 1.332), (.560, 1.27), (.672, .960), (.692, .850), (.690, .752), (.60, .742), (0, .742)])
    parts.append(ribbon(skin, FROM_BACK, rounded(gate, .02), .0045, TRIM, .0015, True, .02))
    parts += wiper(skin, ((-.10, .950, -.58, 1.000), (.46, .958, .02, 1.012)))
    parts += wiper(skin, ((0, .950, .40, 1.030),), FROM_BACK, .0055)
    # The filler cap sits high in the right rear pillar.
    at, nor, _ = SIDE_R.shoot(skin, (-1.395, .905))
    parts += [turned([(-.004, .050), (.005, .050), (.008, .044), (.006, .038)], 24, TRIM, at, nor),
              turned([(.004, .039), (.012, .036), (.014, 0)], 24, RIM, at, nor), turned([(.013, .012), (.017, 0)], 12, TRIM, at, nor)]
    return skin


def face(parts, skin):
    ahead, around = on(skin, FROM_FRONT), on(skin, CORNER_F)
    # Four thin bars in the colour of the car across a dark opening.
    for i in range(4):
        z = .622 + i * .0290
        half = .398 + (z - .606) * .20
        rows = [[ahead(x, z + h, d) for x in np.linspace(-half, half, 17)] for h, d in ((-.0085, -.022), (-.0080, -.002), (-.004, .003), (.005, .001), (.0080, -.006), (.0085, -.022))]
        bar = sheet(rows, PAINT, (0, -1, 0))
        parts.append(bar)
    shield = rounded([(-.043, .612), (.043, .612), (.047, .722), (-.047, .722)], .008)
    parts.append(prism_on(ahead, shield, .010, TRIM))
    # A plain bright ring where the maker's emblem would be: never the real figure.
    parts.append(tube([ahead(.020 * math.cos(a), .667 + .020 * math.sin(a), .0125) for a in np.linspace(0, math.tau, 16, False)], .0034, CHROME, 5, True))
    right = [patch("lampbed", skin, FROM_FRONT, rounded(HEADLAMP, .010), TRIM, .001, .05)]
    lens = quad_lens(lambda u, v, d: ahead(u, v, d + .004), [(.412, .608), (.686, .608), (.673, .732), (.438, .725)], LAMP, .012, 16)
    frost(lens, 6)
    right.append(lens)
    amber = [(-.066, .604), (.048, .604), (.041, .736), (-.036, .734)]
    right.append(patch("turnbed", skin, CORNER_F, rounded(amber, .006), TRIM, .001, .04))
    right.append(quad_lens(lambda u, v, d: around(u, v, d + .003), [(-.060, .609), (.044, .609), (.037, .731), (-.031, .729)], AMBER, .009, 8, 5))
    at, nor, _ = SIDE_R.shoot(skin, (.895, .700))
    right.append(turned([(-.002, .015), (.006, .014), (.010, .008), (.011, 0)], 12, AMBER, at, nor))
    parts += both(right)


def prism_on(point, outline, depth, material):
    """A flat plate with the given outline standing on the skin."""
    v, f, n = fill(outline, .2)
    m = len(v)
    vs = [point(p[0], p[1], depth) for p in v] + [point(p[0], p[1], -.03) for p in v]
    fs = [list(t) for t in f] + [[i + m for i in reversed(t)] for t in f] + [[i, (i + 1) % n, (i + 1) % n + m, i + m] for i in range(n)]
    return solid(make("plate", vs, fs, material))


def rear(parts, skin):
    back, around = on(skin, FROM_BACK), on(skin, CORNER_B)
    # Ribbed panel from lamp to lamp.
    parts.append(area(back, box_of(-.612, .612, .600, .726), PLASTIC, .005, 40, 10))
    for z in np.linspace(.610, .716, 9):
        parts.append(strip(skin, FROM_BACK, [(x, z) for x in np.linspace(-.608, .608, 33)], .0075, .0085, PLASTIC, .2))
    at = back(0, .662, .006)
    parts += [turned([(-.004, .024), (.008, .024), (.012, .018), (.010, 0)], 18, TRIM, at, (0, -1, 0)), turned([(.010, .010), (.013, 0)], 12, CHROME, at, (0, -1, 0))]
    for x, wide, label in ((-.425, .205, "SERIE 1"), (.400, .100, "1.1"), (.522, .078, "GL")):
        parts.append(prism_on(back, [(x - wide / 2, .646), (x + wide / 2, .646), (x + wide / 2, .686), (x - wide / 2, .686)], .010, TRIM))
        text = lettering(label, Vector((x, 0, .666)), True, RIM, .040)
        for v in text.data.vertices:
            v.co.y = back(v.co.x, v.co.z, .0115).y
        parts.append(text)
    right = [patch("lampbed", skin, CORNER_B, rounded([(-.112, .598), (.114, .598), (.110, .730), (-.112, .730)], .008), TRIM, .003, .015)]
    for u0, u1, v0, v1, m in ((-.107, -.052, .603, .655, REFLECTOR), (-.107, -.052, .660, .725, TAIL), (-.049, .006, .603, .725, TAIL), (.010, .109, .603, .725, AMBER)):
        right.append(quad_lens(lambda u, v, d: around(u, v, d + .005), box_of(u0, u1, v0, v1), m, .008, 6, 8))
    parts += both(right)


def bumper(front, level=None):
    """A slim beam with a groove for the bright strip, above an apron that tucks under."""
    n = 3 if not level else 0
    if front:
        half = [(.772, 1.500), (.783, 1.600), (.776, 1.705), (.745, 1.782), (.660, 1.834), (.420, 1.872), (0, 1.888)]
        prof = [(.590, .100), (.592, .022), (.586, .004), (.572, .0), (.533, .0), (.529, .005), (.519, .005), (.515, .0), (.480, .004), (.466, .018),
                (.462, .040), (.440, .044), (.390, .090), (.350, .128), (.322, .138), (.322, .200)]
    else:
        half = [(.772, -1.482), (.783, -1.590), (.776, -1.690), (.745, -1.752), (.660, -1.796), (.420, -1.822), (0, -1.832)]
        prof = [(.588, .100), (.590, .022), (.584, .004), (.570, .0), (.533, .0), (.529, .005), (.519, .005), (.515, .0), (.482, .004), (.470, .018),
                (.466, .036), (.440, .040), (.385, .078), (.345, .110), (.326, .124), (.326, .190)]
    if level:
        half = [half[i] for i in ((0, 2, 3, 4, 6) if level == "far" else (0, 2, 4, 6))]
        prof = [prof[i] for i in (0, 1, 3, 8, 11, 14, 15)]
    path = plan(half, n)
    s = 1 if front else -1
    o = wrap(path, prof, PLASTIC, bands=None if level else {5: RIM})
    foot = Curve((.30, .02), (.40, .005), (.46, .0), (.60, -.010))
    for v in o.data.vertices:
        k = smooth(abs(half[0][1]) + .12, abs(half[0][1]), abs(v.co.y))
        v.co.y += s * foot(v.co.z) * k
        # The apron does not pull in sideways as much as it does in front.
        if v.co.z < .462 and abs(v.co.x) > .5:
            v.co.x += math.copysign(min(.030, max(0, .770 - abs(v.co.x))) * k, v.co.x)
    return o, path


def bumpers(parts):
    for front in (True, False):
        o, path = bumper(front)
        parts.append(o)
        skin, s = Skin(o), 1 if front else -1
        f = on(skin, FROM_FRONT if front else FROM_BACK)
        if front:
            parts += number_plate(f(0, .462, .012) + Vector((0, 0, -.052)), False, TRIM, PLATE, (.48, .100), label="5826 QA 75")
            for k in SIDES:
                slot = [(k * a, z) for a, z in ((.30, .372), (.56, .372), (.56, .412), (.30, .412))]
                parts.append(patch("slot", skin, FROM_FRONT, rounded(slot, .008), CABIN, .002, .06))
        else:
            parts += number_plate(f(0, .462, .012) + Vector((0, 0, -.052)), True, TRIM, PLATE, (.48, .100), label="5826 QA 75")
            for k in SIDES:
                parts.append(box(f(k * .345, .425, .006), (.115, .030, .042), TRIM, .006, 1))
                parts.append(box(f(k * .345, .425, .018), (.100, .016, .030), TAIL, .004, 1))
    parts.append(tube([(-.43, -1.52, .255), (-.46, -1.68, .285), (-.46, -1.76, .278)], .017, PLASTIC, 12))


def interior(parts):
    seating(parts, .321, -.125, .447, -.880, False)
    parts += [box((0, .560, .770), (1.30, .40, .20), CABIN, .050, 3), box((-.315, .420, .855), (.46, .24, .11), TRIM, .034, 3),
              box((0, .430, .620), (.20, .14, .26), CABIN, .020, 2), box((0, -.36, .262), (1.32, 1.9, .02), CABIN),
              box((0, -1.32, .872), (1.24, .34, .025), CABIN, .008, 1), box((0, .185, 1.268), (.21, .032, .066), TRIM, .014, 3),
              tube([(0, .19, 1.29), (0, .215, 1.33)], .009, TRIM), tube([(0, .02, 1.355), (0, .0, 1.375), (0, -.44, 1.56)], .0026, TRIM, 5)]


def mirrors():
    return both([tube([(.722, .487, .915), (.772, .470, .925)], .020, TRIM, 7), box((.822, .462, .943), (.158, .070, .104), TRIM, .022, 3, rot=(0, 0, -.18)),
                 box((.815, .425, .943), (.136, .008, .084), REFLECTOR, .004, 1, rot=(0, 0, -.18))])


def wheel():
    w = .0725
    tire = [(.050, .176), (.066, .190), (w, .214), (w - .002, .238), (.066, .260), (.055, .272), (.048, .278), (.033, RADIUS), (.031, .273), (.025, .273), (.023, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in reversed(tire)])], 24),
             spin([(.060, 0, None), (.060, .030, TRIM), (.054, .034, TRIM), (.046, .036, RIM), (.046, .066, RIM), (.058, .078, RIM), (.060, .096, RIM), (.046, .110, RIM)], 24),
             vents(.046, .110, .148, 8, .50, RIM, .52),
             spin([(.046, .148, None), (.050, .156, RIM), (.058, .163, RIM), (.063, .171, RIM), (.058, .179, CHROME), (-.06, .176, TRIM), (-.06, 0, TRIM)], 24)]
    for i in range(4):
        _, y, z = polar(0, .051, i * math.pi / 2 + .785)
        parts.append(spin([(.056, 0, None), (.056, .009, CHROME), (.046, .011, RIM)], 6, (y, z)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def traffic(level):
    if level == "far":
        stations = [REAR, -1.77, -1.70, -1.42, -1.125, -1.06, -.70, -.15, .16, .26, .55, .862, .93, 1.20, 1.50, 1.74, FRONT]
    else:
        stations = [REAR, -1.70, -1.12, -1.05, -.2, .20, .862, .93, 1.45, FRONT]
    parts, hull = light(COACH, level, stations, (ARCH_F, ARCH_B), SIDE_GLASS, ((FROM_FRONT, SCREEN), (FROM_BACK, BACKLIGHT)), .47)
    parts.append(decal(hull, FROM_FRONT, [(-.398, .604), (.398, .604), (.424, .728), (-.424, .728)], TRIM))
    parts.append(decal(hull, FROM_BACK, box_of(-.612, .612, .598, .728), PLASTIC))
    for z in (.622, .651, .680, .709) if level == "far" else (.636, .690):
        h = .008 if level == "far" else .011
        parts.append(decal(hull, FROM_FRONT, [(-.40, z - h), (.40, z - h), (.41, z + h), (-.41, z + h)], PAINT, .008))
    right = [decal(hull, FROM_FRONT, HEADLAMP, LAMP, .006),
             decal(hull, CORNER_F, [(-.066, .604), (.048, .604), (.041, .736), (-.036, .734)], AMBER, .005),
             decal(hull, CORNER_B, box_of(-.112, .008, .598, .730), TAIL, .006), decal(hull, CORNER_B, box_of(.008, .112, .598, .730), AMBER, .006)]
    if level == "far":
        right += [decal(hull, SIDE_R, [(-.918, .567), (.922, .564), (.922, .590), (-.918, .593)], TRIM), box((.822, .462, .943), (.158, .070, .104), TRIM)]
    parts += both(right)
    for front in (True, False):
        parts.append(bumper(front, level)[0])
    return parts + [box((0, 1.893, .415), (.48, .012, .100), TRIM), box((0, -1.837, .415), (.48, .012, .100), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += mirrors()
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("hatch205", AXLE, RADIUS, .145, TRACK, .174, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False), build)
