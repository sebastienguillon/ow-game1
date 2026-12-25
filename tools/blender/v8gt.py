"""Late seventies 5.3-litre V8 grand tourer. Run as in carkit.py.

Traced from two side photos, front and rear. What makes the shape: a long bonnet with a wide power bulge, a crowned
grille in a bright frame between round lamps, one unbroken line from the roof down to the lip of the tail, haunches that
stand out beside it, window frames, slim bumpers and sills in bright metal, and a vent with a bright bar behind the
front wheel.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coachwork import *
from grand_touring import alloy, cockpit

AXLE, TRACK, RADIUS, TIRE_W, LIP = 1.305, .76, .342, .235, .207
FRONT, REAR = 2.130, -2.415
SILL = .312
PLATE_TEXT = "2468 RK 75"
CENTRE = Curve((REAR, .884), (-2.385, .902), (-2.30, .920), (-2.114, .952), (-1.96, .985), (-1.73, 1.056), (-1.50, 1.134), (-1.30, 1.198), (-1.09, 1.254), (-.90, 1.284),
               (-.70, 1.300), (-.40, 1.309), (-.16, 1.303), (-.07, 1.291), (.01, 1.266), (.17, 1.192), (.46, 1.024), (.585, .948), (.625, .934), (.70, .934),
               (1.0, .934), (1.24, .926), (1.45, .906), (1.625, .872), (1.806, .818), (2.0, .742), (2.09, .698), (FRONT, .668))
WIDTH = Curve((REAR, .842), (-2.25, .872), (-1.90, .896), (-1.31, .910), (-.70, .898), (.10, .892), (.80, .898), (1.31, .906), (1.75, .892), (2.0, .862), (FRONT, .826))
BOTTOM = Curve((REAR, .540), (-2.20, .488), (-1.90, .390), (-1.76, .352), (-1.62, .215), (1.60, .205), (1.80, .190), (FRONT, .190))


def w(inward, tail=0.0, nose=0.0):
    return lambda y: WIDTH(y) - inward - tail * smooth(-.95, -2.1, y) - nose * smooth(.9, FRONT, y)


LINES = [Line(BOTTOM, w(.115), 1), Line(lambda y: BOTTOM(y) + .012, w(.072), 1, fine=True), Line(lambda y: max(BOTTOM(y) + .05, SILL - .006), w(.054), 1, True),
         Line(lambda y: max(BOTTOM(y) + .056, SILL), w(.040), 1), Line(lambda y: max(BOTTOM(y) + .065, SILL + .018), w(.034), 2, fine=True),
         Line(lambda y: max(BOTTOM(y) + .09, .455), w(.012), 3), Line(.605, w(0), 3), Line(.720, w(.005), 2), Line(.800, w(.021), 2), Line(.846, w(.042, .006), 2),
         Line(.878, w(.076, .020), 1, True), Line(.894, w(.096, .105), 3), Line(1.05, w(.172, .165), 4), Line(1.25, w(.262, .200), 2), Line(1.34, w(.310, .200), 1)]


def bulge(x, y):
    """The power bulge: a sharp step with an opening in front, soft sides that spread towards the screen."""
    back = smooth(1.5, .7, y)
    return .046 * smooth(1.618, 1.592, y) * (1 - smooth(.205 + .05 * back, .300 + .13 * back, abs(x)))


def top(x, y):
    bow = (.20 + .11 * smooth(.0, .55, y) * smooth(1.2, .8, y)) * smooth(-.18, .02, y) * smooth(1.6, 1.2, y) - .05 * smooth(-1.0, -1.3, y)
    z = CENTRE(y + bow * x * x)
    hood = smooth(.56, .66, y + bow * x * x)
    a = abs(x)
    # The lid is domed between level haunches.
    crown = .085 + .10 * smooth(-1.6, -2.05, y) - .14 * smooth(-2.10, -2.40, y)
    lid = min(a, 1 - .38 * smooth(-1.7, -2.0, y))
    wing = .030 * x * x - .014 * smooth(.50, .66, a) * smooth(2.0, 1.6, y)
    return z - (1 - hood) * crown * lid * lid - hood * (wing - bulge(x, y))


def corner(y):
    return .075 - .015 * smooth(.45, .75, y) - .022 * smooth(1.6, 2.0, y) - .035 * smooth(-1.7, -2.2, y)


def warp(x, y, z):
    f, b = smooth(1.66, FRONT, y), smooth(-1.75, REAR, y)
    a = abs(x)
    y -= f * (.085 * x * x + .050 * (a / .83) ** 10 + .085 * smooth(.700, .43, z) - .060 * smooth(.300, .200, z))
    y += b * (.120 * x * x + .035 * (a / .84) ** 12 + .035 * smooth(.88, .70, z) + .06 * smooth(.70, .52, z))
    return x, y, z


STATIONS = [*np.linspace(REAR, -2.05, 14), *np.linspace(-1.98, -.98, 19), *np.linspace(-.90, -.22, 9), *np.linspace(-.17, .70, 36), *np.linspace(.78, 1.54, 11),
            1.585, 1.592, 1.599, 1.605, 1.612, 1.618, 1.625, *np.linspace(1.67, FRONT, 18)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .05, .10, .16, .23, .31, .40, .47, .53, .58, .63, .68, .73, .78, .88, 1], warp, .030, .016)

ARCH_F = smooth_line([(1.800, .160), (1.738, .262), (1.691, .446), (1.649, .523), (1.576, .606), (1.472, .679), (1.368, .708), (1.264, .708), (1.160, .681), (1.055, .621),
                      (.982, .544), (.930, .471), (.895, .390), (.868, .310), (.850, .180)], 3)
ARCH_B = smooth_line([(-.905, .180), (-.910, .340), (-.924, .436), (-.963, .540), (-1.033, .627), (-1.154, .704), (-1.293, .733), (-1.432, .706), (-1.554, .627), (-1.641, .523),
                      (-1.702, .410), (-1.740, .300)], 3)
SIDE_GLASS = [[(.258, .902, .012), (-.112, 1.196, .012), (-.090, .902, .010)],
              [(-.126, .902, .010), (-.166, 1.214, .012), (-.45, 1.216, .3), (-.812, 1.192, .012), (-.774, .906, .010)],
              [(-.830, .914, .012), (-.868, 1.186, .014), (-1.02, 1.148, .2), (-1.172, 1.098, .05), (-1.220, 1.030, .05), (-1.176, .940, .05)]]
SCREEN = mirror_x([(0, 1.268, .5), (.30, 1.259, .3), (.565, 1.234, .035), (.752, .905, .040), (.45, .940, .3), (0, .956, .5)])
BACKLIGHT = mirror_x([(0, 1.240, .5), (.30, 1.234, .3), (.528, 1.212, .035), (.578, 1.074, .035), (.30, 1.088, .3), (0, 1.093, .5)])
GRILLE = mirror_x([(0, .657), (.378, .657, .03), (.428, .634, .03), (.500, .630, .03), (.552, .606, .02), (.548, .472, .02), (0, .472)])
VENT = [(.965, .712), (.624, .716), (.580, .636), (.920, .630)]
# This one looks at the rounded rear corner, where the lamps turn into the side.
CORNER_B = Frame((.76, -2.27, 0), (1, .38, 0), (-.38, 1, 0))
LAMPS = [(.715, .572, .087)]
SPOTS = [(.332, .562, .083)]


def shell(parts, panes):
    hull = COACH.hull()
    skin, screen = Skin(hull), behind(hull, .72)
    cuts = [COACH.room(-1.62, .52, .215, wall=.045, shelf=(-.90, .74))] + tub(ARCH_F, .50) + tub(ARCH_B, .50)
    for line in SIDE_GLASS:
        cuts += hole(rounded(line, .02))
    cuts += [pocket(screen, FROM_FRONT, rounded(SCREEN, .05), .20, TRIM, .09), pocket(skin, FROM_BACK, rounded(BACKLIGHT, .05), .20, TRIM, .09),
             pocket(skin, FROM_FRONT, rounded(GRILLE, .02), .045, TRIM, .06),
             pocket(skin, FROM_FRONT, rounded(box_of(-.375, .375, .215, .372), .018), .07, TRIM, .06),
             pocket(skin, FROM_BACK, rounded(box_of(-.478, .478, .700, .792), .012), .010, PAINT, .05)]
    cuts += both([pocket(skin, SIDE_R, rounded(VENT, .012), .030, TRIM, .04, .02), pocket(skin, FROM_FRONT, rounded(box_of(.450, .612, .240, .338), .018), .06, TRIM, .04)])
    carve(hull, cuts)
    parts.append(hull)
    right, clear = [], []
    for line in SIDE_GLASS:
        g, seal = glaze(skin, SIDE_R, rounded(line, .02), .034, .022, sunk=.006)
        clear.append(g)
        right += seal
    for frame, line in ((FROM_FRONT, SCREEN), (FROM_BACK, BACKLIGHT)):
        g, seal = glaze(screen if frame is FROM_FRONT else skin, frame, rounded(line, .05), .030, .013, .10)
        panes.append(g)
        parts += seal
    panes += both(clear)
    right += [lip(skin, ARCH_F[4:-4], rise=.007, width=.036), lip(skin, ARCH_B[3:-3], rise=.007, width=.036)]
    front = [(.372, SILL + .012), (.392, .450), (.399, .575), (.397, .720), (.384, .850), (.352, .884)]
    rear = [(-.808, .894), (-.842, .860), (-.821, .679), (-.790, .470), (-.769, SILL + .012)]
    right += [seam(skin, SIDE_R, line) for line in (front, rear)]
    # Bright sill with a raised edge.
    right.append(ribbon(skin, SIDE_R, [(.862, .262), (-.908, .262)], .078, RIM, .0025, step=.08, crown=.004))
    right.append(strip(skin, SIDE_R, [(.862, SILL), (-.908, SILL)], .014, .009, CHROME, .08))
    # Bright bar through the vent.
    right.append(strip(skin, SIDE_R, [(1.002, .670), (.546, .674)], .009, .006, CHROME, .04))
    right.append(ribbon(skin, SIDE_R, rounded(VENT, .012), .006, PAINT, .003, True, .03, .002))
    # Lever handles on an oval plate, and the lock.
    right.append(patch("cup", skin, SIDE_R, rounded([(-.655, .786), (-.745, .786), (-.745, .826), (-.655, .826)], .019), TRIM, .002, .03))
    right.append(strip(skin, SIDE_R, [(-.612, .806), (-.775, .808)], .013, .022, CHROME, .03))
    right.append(patch("plate", skin, SIDE_R, rounded([(-.735, .793), (-.785, .793), (-.785, .823), (-.735, .823)], .013), CHROME, .006, .03))
    at, nor, _ = SIDE_R.shoot(skin, (-.768, .740))
    right.append(turned([(-.002, .013), (.004, .012), (.006, 0)], 14, CHROME, at, nor))
    # Side marker on the wing.
    right.append(quad_lens(on(skin, SIDE_R), [(1.900, .652), (1.820, .652), (1.820, .674), (1.900, .674)], AMBER, .010, 0, 4))
    # Bonnet, boot lid, air inlet in front of the screen.
    right.append(seam(skin, FROM_TOP, [(.700, .480), (.700, .90), (.694, 1.40), (.676, 1.70), (.640, 1.790), (.560, 1.830), (.30, 1.872), (0, 1.884)]))
    right.append(seam(skin, FROM_TOP, [(0, -1.745), (.560, -1.735), (.596, -1.760), (.612, -2.0), (.622, -2.330)]))
    right.append(ribbon(skin, FROM_TOP, [(0, .640), (.30, .612), (.55, .545), (.70, .470)], .030, TRIM, .0025, step=.03))
    parts += both(right)
    parts.append(ribbon(skin, FROM_TOP, [(-.42, -1.695), (.42, -1.695)], .012, TRIM, .002, step=.05))
    # Opening of the bulge.
    parts.append(area(on(skin, FROM_FRONT), [(-.225, .884), (.225, .884), (.205, .912), (-.205, .912)], TRIM, .003, 20, 2))
    parts += wiper(screen, ((-.06, .968, -.52, .998), (.36, .960, -.02, 1.010)), size=.0055)
    return skin


def round_lamp(at, r, depth=.03):
    """A round lamp in a bright ring, facing forwards."""
    lens = turned([(.004, r * .95), (.014, r * .80), (.020, r * .50), (.023, r * .20), (.0235, 0)], 28, LAMP, at, (0, 1, 0))
    ring = turned([(-depth, r * 1.06), (.000, r * 1.08), (.008, r * 1.06), (.011, r * 1.00), (.004, r * .945)], 28, CHROME, at, (0, 1, 0))
    ribs = [box(Vector(at) + Vector((r * t, .017 - .012 * t * t, 0)), (.0022, .012, 2 * r * math.sqrt(1 - t * t) * .80), HEAD) for t in (-.5, -.17, .17, .5)]
    return [lens, ring] + ribs


def crest(x):
    """Upper edge of the mesh behind the bright frame."""
    return float(np.interp(abs(x), [0, .378, .428, .500, .552], [.657, .657, .634, .630, .606])) - .004


def face(parts, skin):
    ahead = on(skin, FROM_FRONT)
    for i in range(1, 15):
        z = .472 + i * .0128
        half = next((h for h in np.linspace(.545, .36, 60) if crest(h) > z), None)
        if half:
            parts.append(sheet([[ahead(x, z + h, d) for h, d in ((-.0022, -.026), (0, -.022), (.0022, -.026))] for x in np.linspace(-half, half, 17)], PLASTIC, (0, -1, 0)))
    for x in np.linspace(-.528, .528, 45):
        parts.append(sheet([[ahead(x + h, z, d) for h, d in ((-.0020, -.024), (0, -.020), (.0020, -.024))] for z in np.linspace(.474, crest(x), 4)], PLASTIC, (0, -1, 0)))
    parts.append(ribbon(skin, FROM_FRONT, rounded(GRILLE, .02), .015, CHROME, .004, True, .02, .006))
    # An invented mark: a slim bright spindle.
    parts.append(tube([ahead(x, .694, .002 + .004 * (1 - (x / .05) ** 2)) for x in np.linspace(-.05, .05, 7)], .0045, CHROME, 6))
    right = []
    for x, z, r in LAMPS:
        # A dark well in a painted eyebrow around the main lamp.
        ring = [(x + (r + .014) * math.cos(b), z + (r + .014) * math.sin(b)) for b in np.linspace(0, math.tau, 32, False)]
        right.append(patch("well", skin, FROM_FRONT, ring, TRIM, .003, .03))
        right.append(ribbon(skin, FROM_FRONT, ring, .012, PAINT, .006, True, .02, .005))
        right += round_lamp(ahead(x, z, 0) + Vector((0, .016, 0)), r, .05)
    for x, z, r in SPOTS:
        right += round_lamp(ahead(x, z, 0) + Vector((0, .016, 0)), r, .05)
    # Flashers beside the outer intakes.
    right.append(patch("turnbed", skin, FROM_FRONT, rounded(box_of(.640, .782, .262, .326), .006), CHROME, .003, .03))
    right += [quad_lens(lambda u, v, d: ahead(u, v, d + .005), box_of(.646, .716, .268, .320), AMBER, .010, 6, 5),
              quad_lens(lambda u, v, d: ahead(u, v, d + .005), box_of(.720, .776, .268, .320), REFLECTOR, .010, 5, 5)]
    parts += both(right)
    for z in np.linspace(.232, .356, 6):
        parts.append(box((0, ahead(0, z, 0).y - .035, z), (.74, .012, .006), CABIN, .002, 1))
    parts += number_plate(ahead(0, .292, .012), False, TRIM, PLATE, (.500, .106), label=PLATE_TEXT)


def rear(parts, skin):
    back, around = on(skin, FROM_BACK), on(skin, CORNER_B)
    right = []
    # From the inside out: clear, amber and two red lenses in a bright frame.
    edges = [-.270, -.198, -.120, -.022, .076]
    right.append(area(around, box_of(-.280, .086, .690, .802), CHROME, .003, 26, 5))
    for k, m in enumerate((REFLECTOR, AMBER, TAIL, TAIL)):
        right.append(quad_lens(lambda u, v, d: around(u, v, d + .006), box_of(edges[k] + .002, edges[k + 1] - .002, .698, .794), m, .010, 6, 5))
    right.append(seam(skin, FROM_BACK, [(.622, .866), (.622, .812), (.612, .806), (0, .806)], n=0))
    parts += both(right)
    at = back(0, .752, .0)
    parts += [turned([(-.012, .020), (.006, .020), (.010, .014), (.010, 0)], 18, CHROME, at, (0, -1, 0)),
              tube([back(x, .838, .003 + .003 * (1 - (x / .05) ** 2)) for x in np.linspace(-.05, .05, 7)], .0045, CHROME, 6)]


def bumper(front, level=None):
    """A slim bright blade wrapped around the corners."""
    if front:
        half, z = [(.906, 1.722), (.920, 1.860), (.902, 1.985), (.842, 2.075), (.700, 2.135), (.400, 2.182), (0, 2.198)], .428
    else:
        half, z = [(.900, -1.965), (.918, -2.110), (.904, -2.245), (.848, -2.345), (.700, -2.402), (.400, -2.440), (0, -2.452)], .552
    if level:
        half = [half[i] for i in ((0, 2, 3, 4, 6) if level == "far" else (0, 3, 6))]
    prof = [(z + a, d) for a, d in ((.026, .050), (.028, .018), (.022, .006), (.010, 0), (-.010, 0), (-.022, .006), (-.028, .018), (-.026, .050))]
    if level:
        prof = [prof[i] for i in (0, 3, 4, 7)]
    end = abs(half[0][1])

    def shape(p, i, n):
        # The ends run out to a rounded tip.
        k = .45 + .55 * math.sqrt(smooth(end - .01, end + .10, abs(p.y)))
        return [(z + (a - z) * k, d) for a, d in prof]
    return wrap(plan(half, 0 if level else 5), shape, CHROME)


def bumpers(parts):
    parts += [bumper(True), bumper(False)]
    # Dark shelf between the blade and the body, chin lip, rear valance.
    parts.append(wrap(plan([(.860, 1.800), (.870, 1.900), (.850, 1.985), (.780, 2.065), (.600, 2.125), (0, 2.180)], 3), [(.436, 0), (.436, .16), (.424, .16), (.424, 0)], TRIM))
    parts.append(wrap(plan([(.850, 1.790), (.858, 1.880), (.838, 1.970), (.770, 2.052), (.600, 2.100), (0, 2.140)], 4), [(.222, .10), (.212, .022), (.198, 0), (.184, .004), (.180, .10)], PAINT))
    valance = wrap(plan([(.735, -1.780), (.742, -2.000), (.722, -2.190), (.660, -2.270), (.400, -2.312), (0, -2.322)], 3),
                   [(.560, .02), (.545, 0), (.420, .010), (.352, .040), (.340, .12), (.560, .12)], TRIM)
    parts.append(valance)
    b = on(Skin(valance), FROM_BACK)
    parts += number_plate(b(0, .430, .012), True, TRIM, PLATE, (.500, .106), label=PLATE_TEXT)
    right = [quad_lens(lambda u, v, d: b(u, v, d + .004), box_of(.340, .462, .396, .462), TAIL, .010, 8, 5),
             tube([(.50, -1.80, .330), (.51, -2.10, .345), (.51, -2.315, .345)], .030, RIM, 16), tube([(.51, -2.318, .345), (.51, -2.30, .345)], .025, INK, 12)]
    # Overriders with a rubber face.
    right += [box((.668, -2.425, .520), (.050, .070, .190), CHROME, .020, 3, rot=(.06, 0, 0)), box((.668, -2.462, .515), (.030, .016, .140), TRIM, .006, 2, rot=(.06, 0, 0))]
    parts += both(right)


def mirrors():
    return both([tube([(.795, .330, .905), (.850, .312, .925), (.872, .306, .948)], .010, CHROME, 8), box((.900, .300, .985), (.150, .075, .092), PAINT, .026, 4, rot=(0, 0, -.14)),
                 box((.894, .262, .985), (.128, .010, .074), REFLECTOR, .004, 1, rot=(0, 0, -.14))])


def interior(parts):
    cockpit(parts, .374, -.196, .426, False)
    parts += [box((0, -1.122, .451), (1.20, .462, .137), SEAT, .062, 3), box((0, -1.340, .700), (1.18, .16, .40), SEAT, .060, 3, rot=(.36, 0, 0)),
              box((0, -.40, .210), (1.40, 1.9, .02), CABIN), box((0, -.045, 1.180), (.19, .028, .056), TRIM, .012, 3)]


def traffic(level):
    if level == "far":
        stations = [REAR, -2.36, -2.10, -1.80, -1.45, -1.10, -.70, -.16, .0, .20, .56, .66, 1.10, 1.50, 1.80, 2.02, FRONT]
    else:
        stations = [REAR, -2.05, -1.55, -1.05, -.12, .10, .58, .68, 1.40, 1.90, FRONT]
    parts, hull = light(COACH, level, stations, (ARCH_F, ARCH_B), [], [], .50)
    k = 2 if level == "far" else 1
    # Bright frames show as an edge around every pane.
    grown = [(.330, .884), (-.135, 1.224), (-.45, 1.232), (-.86, 1.206), (-1.190, 1.112), (-1.244, 1.030), (-1.185, .922), (-.80, .892)]
    right = [decal(hull, SIDE_R, grown, CHROME, .004)] if level == "far" else []
    right += [decal(hull, SIDE_R, rounded(p, .02, 1), GLASS, .008) for p in (SIDE_GLASS if level == "far" else [grown])]
    for f, p in ((FROM_FRONT, SCREEN), (FROM_BACK, BACKLIGHT)):
        parts.append(decal(hull, f, rounded(p, .05, k), GLASS, .008))
    parts += [decal(hull, FROM_FRONT, [(p.x * 1.03, .565 + (p.y - .565) * 1.10) for p in rounded(GRILLE, .02, 1)], CHROME, .004),
              decal(hull, FROM_FRONT, rounded(GRILLE, .02, 1), TRIM, .007), decal(hull, FROM_FRONT, box_of(-.375, .375, .215, .372), TRIM)]
    sides = 10 if level == "far" else 6
    for x, z, r in LAMPS + SPOTS:
        right.append(decal(hull, FROM_FRONT, [(x + r * math.cos(b), z + r * math.sin(b)) for b in np.linspace(0, math.tau, sides, False)], LAMP, .011))
    right += [decal(hull, CORNER_B, box_of(-.120, .080, .692, .800), TAIL), decal(hull, CORNER_B, box_of(-.270, -.120, .692, .800), AMBER),
              decal(hull, SIDE_R, [(-.905, .240), (.862, .240), (.862, .322), (-.905, .322)], RIM), decal(hull, SIDE_R, VENT, TRIM)]
    if level == "far":
        right += [box((.900, .300, .985), (.150, .075, .092), PAINT), decal(hull, FROM_FRONT, box_of(.646, .776, .268, .320), AMBER)]
    parts += both(right) + [bumper(True, level), bumper(False, level)]
    parts.append(wrap(plan([(.740, -1.80), (.700, -2.22), (0, -2.322)], 0), [(.560, 0), (.345, .03), (.345, .12), (.560, .12)], TRIM))
    parts += [box((0, -2.330, .430), (.50, .012, .106), TRIM), box((0, 2.100, .292), (.50, .012, .106), TRIM)]
    return parts


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += mirrors()
    return done(parts, panes, alloy(RADIUS, TIRE_W, LIP, False))


if __name__ == "__main__":
    run(Spec("v8gt", AXLE, RADIUS, TIRE_W, TRACK, LIP, lambda p: True, lift=.016, far_only=traffic, far_glass=False), build)
