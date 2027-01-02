"""First-series five-door 1.1 GL. Run as in carkit.py.

Traced from side, front and rear photos, the front measured in six of them at once. What makes the shape: a taut wedge from the low
bonnet to the high tail, slim straight windscreen pillars, a broad rear pillar, large slanted lamps joined by three bars in the colour
of the car, wrap-around tail lamps with a ribbed panel between them, and slim grey bumpers over a lower apron.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from coachwork import *
from seats import seating

AXLE, TRACK, RADIUS = 1.21, .6625, .281
FRONT, REAR = 1.833, -1.755
# Lines across the car: the upper and the lower edge of the windscreen's seal, and the rear edge of the bonnet. Between the last two lies a flat
# black strip with the wipers. The stations bend with these lines (see `swept`), so that the screen runs straight from edge to edge.
HEAD, FOOT, LIP, SILL = .2296, .836, .930, .935
NOSE = 1.40     # from here on the stations are swept back and lean like the face
CENTRE = Curve((REAR, .728), (-1.735, .752), (-1.70, .788), (-1.655, .834), (-1.590, .899), (-1.51, .973), (-1.307, 1.160), (-1.145, 1.301),
               (-1.108, 1.3255), (-1.07, 1.339), (-.94, 1.351), (-.69, 1.357), (-.43, 1.358), (-.20, 1.354), (.03, 1.345), (.12, 1.335), (.19, 1.3200), (HEAD, 1.3096))
# The bonnet along its middle, and how much lower it lies at its joint with the wings.
HOOD = Curve((.62, .918), (.80, .9035), (.909, .892), (1.0, .879), (1.185, .852), (1.307, .8325), (1.378, .8195), (1.46, .8022), (1.541, .7845), (1.592, .773), (1.643, .7595),
             (1.694, .7415), (1.735, .7185), (1.762, .697), (1.80, .688))
FALL = Curve((.70, .0245), (.80, .0285), (.95, .030), (1.1, .0285), (1.25, .025), (1.4, .0195), (1.5, .0165), (1.6, .0185), (1.7, .026), (1.76, .027))
JOINT = Curve((.664, .638), (.70, .649), (.75, .659), (.80, .663), (.90, .661), (1.0, .658), (1.2, .650), (1.4, .641), (1.5, .636), (1.6, .630), (1.7, .624), (1.75, .622))
CREASE = Curve((1.2, .425), (1.38, .415), (1.53, .400), (1.65, .385), (1.75, .375))
WIDTH = Curve((REAR, .716), (-1.65, .724), (-1.55, .733), (-1.39, .750), (-1.20, .772), (-1.0, .780), (.2, .781), (1.1, .779), (1.25, .771), (1.35, .761), (1.45, .749),
              (1.53, .7435), (1.62, .735), (1.70, .7225), (1.76, .7145), (1.80, .711), (FRONT, .7075))


def w(inward, tail=0.0, nose=0.0, cabin=0.0, pillar=0.0):
    """Half width at a line that lies `inward` of the widest point. cabin, pillar: how much further inside it lies along the doors and beside the windscreen."""
    return lambda y: (WIDTH(y) - inward - tail * smooth(-.92, -1.35, y) - nose * smooth(.9, FRONT, y) - cabin * smooth(-1.42, -.95, y) - pillar * smooth(-.30, .45, y))


def groove(y):
    """Height of the pressed groove along the doors."""
    return .5657 - .0124 * y


def pressed(inward, share):
    """A line of the groove, which is 5 mm deep between the wheel arches."""
    return lambda y: WIDTH(y) - inward - .005 * share * smooth(-.920, -.900, y) * smooth(.918, .900, y)


BOTTOM = Curve((REAR, .47), (-1.60, .44), (-1.48, .238), (1.42, .238), (1.56, .42), (FRONT, .44))
LINES = [Line(BOTTOM, w(.095), 1), Line(lambda y: BOTTOM(y) + .024, w(.062), 2), Line(lambda y: max(BOTTOM(y) + .06, .345), w(.029), 2),
         Line(lambda y: max(.45, BOTTOM(y) + .066), w(.010), 2), Line(lambda y: groove(y) - .0190, w(.0018), 1, True, True),
         Line(lambda y: groove(y) - .0060, pressed(.0008, .85), 1, True, True), Line(lambda y: groove(y) + .0175, pressed(.0004, 1), 1, True, True),
         Line(lambda y: groove(y) + .0195, w(.0006), 1, True), Line(.62, w(.003, 0, .003), 3, False, True), Line(.73, w(.010, 0, .010, .004, .010), 3), Line(.815, w(.022, .014, 0, .014, .022), 2),
         Line(.868, w(.036, .026, 0, .016, .025), 2), Line(.900, w(.047, .030, 0, .019, .025), 3), Line(1.10, w(.113, .036, 0, .025, .017), 4),
         Line(1.36, w(.215, .036, 0, .030, .010), 1)]


def tail(y):
    """0 above the rear window, 1 at the rear panel: how far the corners are swept forward (see warp). Evenly along the car, or the skin turns hollow."""
    return min(max((-1.42 - y) / (-1.42 - REAR), 0), 1)


def lines(x):
    """How far the three lines lie behind their middle, and their heights, at the distance x from it."""
    b = min(abs(x), .655)
    a = b * b
    return (.137 * a, .279 * a + .307 * a * a, .199 * a + .560 * a * a + .0700 * smooth(.42, .60, b)), (1.3096 - .0741 * a, .900 - .033 * a, .893 - .016 * a)


def swept(x, y):
    """How far the skin lies behind its station."""
    head, foot, sill = lines(x)[0]
    if y < HEAD:
        return head * smooth(-.40, HEAD, y)
    if y < FOOT:
        return head + (foot - head) * (y - HEAD) / (FOOT - HEAD)
    if y < SILL:
        return foot + (sill - foot) * (y - FOOT) / (SILL - FOOT)
    return sill * (1 - smooth(SILL, 1.27, y))


def bonnet(x, y):
    """Almost flat between two soft creases, and falling away outside them. x and y are true places on the car."""
    a, c = abs(x), CREASE(y)
    j = JOINT(y)
    steep = max(.012, (FALL(y) - .025 * j * j) / (j - c))
    s, r = a - c, .014
    return HOOD(y) - .025 * a * a - steep * (0 if s < -r else s if s > r else (s + r) ** 2 / (4 * r))


def top(x, y):
    if y < HEAD:
        bow = -.10 * smooth(-.85, -1.15, y) * (1 - tail(y))
        # The rear window is much flatter from side to side than the roof, and the lip of the tailgate is almost level
        # (quite level, the rows of the rear panel fall into one line).
        crown = .015 + (.060 - .045 * smooth(-1.10, -1.35, y)) * (1 - tail(y))
        return CENTRE(y + bow * x * x) - crown * x * x
    head, foot, sill = lines(x)[1]
    if y < FOOT:
        return head + (foot - head) * (y - HEAD) / (FOOT - HEAD)
    if y < SILL:
        low = sill - .005 * smooth(.655, .60, abs(x))
        return foot + (low - foot) * (y - FOOT) / (LIP - FOOT) if y < LIP else low + (sill - low) * (y - LIP) / (SILL - LIP)
    z = HOOD(y)
    for _ in range(20):
        old, z = z, bonnet(x, warp(x, y, z)[1])
        if abs(z - old) < 2e-5:
            break
    if y < 1.05:
        z += (sill - bonnet(x, SILL - lines(x)[0][2])) * (1 - smooth(SILL, 1.05, y))
    return z


BEVEL = Curve((-.10, .040), (.10, .038), (.18, .026), (HEAD, .017), (.32, .013), (SILL, .013), (.98, .024), (1.07, .045), (1.45, .040), (1.60, .030), (1.75, .026), (FRONT, .024))


def corner(y):
    r = BEVEL(y) + .014 * smooth(-1.0, -1.2, y)
    # At the very front the flank ends below the edge of the bonnet, or the end panel cuts through it (see valley).
    return r, r + .022 * smooth(1.76, 1.81, y)


def lean(x, z):
    """How far the face lies behind the middle of the bumper's upper edge: bowed, turning around the corners, and raked."""
    return .176 * x * x + .047 * min(abs(x) / .70, 1) ** 22 + .36 * max(z - .56, 0) + .10 * smooth(.50, .36, z)


def warp(x, y, z):
    f, b = min(max((y - NOSE) / (FRONT - NOSE), 0), 1), tail(y)
    y -= swept(x, y) * smooth(.74, .86, z) + f * lean(x, z)
    y += b * (.12 * x * x + .078 * (abs(x) / .71) ** 18 + .05 * smooth(.56, .40, z))
    return x, y, z


def across(y):
    """Columns of the top: close together at the edge of the roof behind, and at the crease of the bonnet in front."""
    t = smooth(-.6, .1, y)
    return [a + (b - a) * t for a, b in zip([0, .06, .10, .15, .20, .25, .30, .37, .45, .55, .65, .85, 1], [0, .05, .10, .15, .195, .24, .285, .345, .40, .43, .52, .72, 1])]


STATIONS = [*np.linspace(REAR, -1.04, 38), *np.linspace(-.97, .10, 16), -.920, -.910, .14, .17, .20, HEAD, *np.linspace(.27, .80, 14), FOOT, .900, .909, .918, LIP, SILL, .95, .97, *np.linspace(1.0, 1.40, 13), *np.linspace(1.43, 1.60, 6),
            *np.linspace(1.62, FRONT, 14)]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .024, .012)
COACH.valley = True     # the edge of the bonnet stands higher above the lamps than between them
# Both end panels turn around the corner within a hand's breadth.
COACH.cols = {None: ([.2, .4, .6, .74, .82, .87, .905, .935, .96, .98, 1], [.2, .4, .6, .75, .85, .91, .94, .97, 1]), "far": ([.86, .945, 1], [.60, .94, 1]), "tiny": ([.89, 1], [.60, 1])}

ARCH_F = smooth_line([(1.512, .30), (1.500, .355), (1.486, .446), (1.452, .535), (1.400, .592), (1.330, .625), (1.250, .647), (1.170, .652), (1.060, .627),
                      (.955, .558), (.884, .462), (.838, .357), (.806, .264), (.798, .23)], 3)
ARCH_B = smooth_line([(-.852, .23), (-.866, .304), (-.888, .420), (-.938, .520), (-1.035, .588), (-1.177, .613), (-1.300, .605), (-1.366, .584),
                      (-1.394, .562), (-1.436, .510), (-1.480, .450), (-1.520, .312), (-1.530, .23)], 3)
SIDE_GLASS = [[(.584, .874, .012), (.441, 1.003, .3), (.388, 1.049, .3), (.270, 1.153, .3), (.188, 1.216, .05), (.122, 1.250, .05), (.037, 1.268, .15), (-.138, 1.281, .3), (-.338, 1.286, .018), (-.270, 1.03, .3), (-.204, .876, .014)],
              [(-.297, .882, .014), (-.355, 1.09, .3), (-.401, 1.282, .018), (-.62, 1.284, .3), (-.880, 1.274, .05), (-.955, 1.236, .05), (-1.066, 1.072, .3), (-1.152, .932, .016), (-1.128, .900, .016)]]
SCREEN = mirror_x([(0, 1.297, .5), (.30, 1.290, .3), (.519, 1.277, .045), (.602, 1.066, .5), (.655, .897, .036), (.42, .901, .3), (0, .906, .5)])    # the middle of its seal
BACKLIGHT = mirror_x([(0, 1.319, .5), (.25, 1.315, .3), (.482, 1.301, .022), (.597, .907, .045), (.30, .900, .3), (0, .898, .5)])
# These two look at the rounded corners, where the lamps turn into the sides.
CORNER_F = Frame((.70, 1.72, 0), (-1, 1, 0), (-1, -1, 0))
CORNER_B = Frame((.70, -1.72, 0), (1, 1, 0), (-1, 1, 0))
LAMP_Z = (.586, .7175)    # the tail lamps and the ribbed panel between them
# The front, all of it on the leaning face: clear lamp, amber lamp (seen by CORNER_F), the plate for the lion, and the three bars (lower and upper edge).
HEADLAMP = [(.362, .564), (.630, .564), (.629, .7015), (.401, .6965)]
FLASHER = [(-.0205, .562), (.0755, .564), (.0400, .7025), (-.0325, .705)]
SHIELD = [(-.041, .574), (.041, .574), (.053, .668), (-.053, .668)]
BARS = ((.576, .600), (.611, .634), (.646, .668))


def shell(parts, panes):
    hull = COACH.hull()
    skin = Skin(hull)
    room = COACH.room(-1.38, .76, .27, shelf=(-.80, .67))
    cut(room, wheel_houses(ARCH_B, .455, CABIN))
    cuts = [room] + tub(ARCH_F, .455) + tub(ARCH_B, .455)
    for line in SIDE_GLASS:
        cuts += hole(rounded(line, .02))
    cuts += [pocket(skin, FROM_FRONT, rounded(SCREEN, .05), .20, TRIM, .09), pocket(skin, FROM_BACK, rounded(BACKLIGHT, .05), .20, TRIM, .09),
             # One dark hollow for lamps and grille. The bonnet reaches further down between the lamps than above them.
             pocket(front_panel(), FROM_FRONT, rounded(mirror_x([(0, .673), (.352, .674, .010), (.408, .7065, .010), (.6345, .7085, .003), (.6345, .5565, .003), (0, .5565)]), .01), .036, TRIM, .05),
             pocket(skin, FROM_BACK, rounded(mirror_x([(0, LAMP_Z[1] + .001), (.548, LAMP_Z[1] + .001), (.548, LAMP_Z[0] - .004), (0, LAMP_Z[0] - .004)]), .004), .022, TRIM, .08)]  # behind the ribbed panel
    scuttle(hull)
    blacken(hull, lambda c, n, z: (c.y < -1.45 or c.y > 1.52) and z < .550 and abs(c.x) < .76)     # behind the bumpers, in case the medium version pokes through
    blacken(hull, lambda c, n, z: c.y < -1.40 and z < .475)    # what shows of the underside below the apron
    carve(hull, cuts)
    parts.append(hull)
    right, clear = [], []
    for line in SIDE_GLASS:
        g, seal = glaze(skin, SIDE_R, rounded(line, .02), .020)
        clear.append(g)
        right += seal
    for frame, line, wide, rubber in ((FROM_FRONT, SCREEN, .021, TIRE), (FROM_BACK, BACKLIGHT, .015, TIRE)):
        g, seal = glaze(skin, frame, rounded(line, .05), wide, None, .12, crown=.002, rubber=rubber)
        panes.append(g)
        parts += seal
    panes += both(clear)
    # Post of the fixed rear quarter light, and the black sail that carries the mirror.
    right.append(ribbon(skin, SIDE_R, [(-.848, .894), (-.868, 1.276)], .030, TRIM, -.001, crown=.004))
    right.append(patch("sail", skin, SIDE_R, rounded([(.584, .876), (.430, 1.012), (.404, .994), (.420, .876)], .012), TRIM, .001, .05))
    right += [lip(skin, ARCH_F, rise=.006, width=.032), lip(skin, [p for p in ARCH_B if p[1] > .50 or p[0] > -1.2], rise=.006, width=.032)]
    front = [(.723, .345), (.735, .442), (.744, .565), (.735, .698), (.717, .778), (.699, .835), (.653, .886), (.571, .958), (.453, 1.060), (.335, 1.161), (.275, 1.213), (.216, 1.259),
             (.133, 1.291), (.038, 1.308), (-.138, 1.314), (-.36, 1.318)]
    rear = [(-.36, 1.318), (-.62, 1.318), (-.84, 1.312), (-.90, 1.301), (-.955, 1.276), (-1.012, 1.226), (-1.078, 1.133), (-1.120, 1.065), (-1.182, .950),
            (-1.197, .908), (-1.190, .866), (-1.158, .780), (-1.125, .700), (-1.088, .636), (-.996, .594), (-.916, .506), (-.882, .405), (-.868, .345)]
    post = [(-.360, 1.316), (-.340, 1.24), (-.284, 1.03), (-.240, .87), (-.216, .73), (-.205, .607), (-.208, .47), (-.217, .345)]
    right += [seam(skin, SIDE_R, line) for line in (rear, post)]
    # On the pillar the joint runs along the edge towards the screen, a finger's breadth behind the painted strip.
    right.append(ribbon(skin, SIDE_R, [on_edge(skin, *p) for p in smooth_line(front, 6)], .0055, TRIM, .0016, step=.014))
    right.append(seam(skin, SIDE_R, [(.723, .345), (-.868, .345)], n=0))
    # Handles: black flaps in a shallow recess.
    for y, z in ((-.093, .780), (-.999, .780)):
        cup = rounded([(y - .076, z - .025), (y + .076, z - .025), (y + .076, z + .025), (y - .076, z + .025)], .008)
        right.append(patch("cup", skin, SIDE_R, cup, TRIM, .002, .04))
        at, nor = SIDE_R.shoot(skin, (y, z + .006))[:2]
        right.append(box(at + nor * .006, (.012, .140, .030), TRIM, .005, 2, rot=(0, -.10, 0)))
        right.append(ribbon(skin, SIDE_R, [(y - .070, z - .016), (y + .070, z - .016)], .005, SEAT, .009))
    at, nor, _ = SIDE_R.shoot(skin, (-.142, .697))
    right.append(turned([(-.002, .013), (.004, .012), (.006, 0)], 14, CHROME, at, nor))
    parts += both(right)
    # Bonnet: its joint runs from the corner of the screen to the gap between the two front lamps.
    lid = [(JOINT(y), y) for y in (*np.linspace(.668, .80, 8), *np.linspace(.86, 1.722, 30))]
    parts += both([ribbon(skin, FROM_TOP, lid, .0052, TRIM, .002, step=.012), ribbon(skin, FROM_TOP, [(.640, .668), (.668, .657), (.688, .651)], .0035, TRIM, .0016, step=.012)])
    for x in (-.149, .149):
        at, nor, _ = FROM_TOP.shoot(skin, (x, .958))
        parts.append(turned([(-.002, .0085), (.004, .0075), (.007, .0045), (.007, 0)], 10, TRIM, at, nor))
    parts += wipers(skin) + engine_badge(skin)
    # The gap of the tailgate: down the flank behind the corner to the lamp, then above lamps and ribbed panel. On top it follows the edge of the roof.
    down = [(.3575, 1.314), (.3525, 1.300), (.3069, 1.200), (.2397, 1.080), (.1711, .950), (.1209, .860), (.0891, .800), (.0771, .760), (.0742, LAMP_Z[1] + .0045)]
    lip_z = LAMP_Z[1] + .0045
    parts += both([seam(skin, CORNER_B, down), seam(skin, CORNER_B, [(.0742, lip_z), (-.110, lip_z)], n=0)])
    parts.append(seam(skin, FROM_BACK, [(-.545, lip_z), (.545, lip_z)], n=0))
    end = CORNER_B.shoot(skin, down[0])[0]
    parts += both([seam(skin, FROM_TOP, [(0, -1.082), (.22, -1.077), (.40, -1.064), (end.x - .022, end.y - .012), (end.x, end.y)])])
    # Wiper with its foot in the tailgate, the nozzle beside it.
    back = on(skin, FROM_BACK)
    for x, z, r, h in ((-.092, .852, .015, .022), (.058, .890, .010, .014)):
        at, nor, _ = FROM_BACK.shoot(skin, (x, z))
        parts.append(turned([(-.004, r), (h * .6, r), (h, r * .6), (h, 0)], 12, TRIM, at, nor))
    parts += [tube([back(-.092, .852, .020), back(-.040, .884, .026), back(.075, .934, .024), back(.13, .938, .018)], .0075, TRIM, 6),
              tube([back(x, .934 - .012 * (x / .5) ** 2, .013) for x in np.linspace(.070, .500, 8)], .0052, TRIM, 5)]
    # The filler cap sits high in the right rear pillar: a disc in the colour of the car with two hollows to grip.
    at, nor, _ = SIDE_R.shoot(skin, (-1.345, .888))
    parts += [turned([(-.004, .047), (.003, .047), (.004, .0415), (.001, .041)], 24, TRIM, at, nor), turned([(.001, .0415), (.0045, .039), (.006, 0)], 24, PAINT, at, nor),
              turned([(.004, .0105), (.0085, .0095), (.0085, 0)], 12, CHROME, at, nor)]
    side = nor.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(nor)
    for a in (0, math.pi):
        parts.append(tube([at + nor * .0052 + (side * math.cos(t + a) + up * math.sin(t + a)) * .026 for t in np.linspace(.35, 2.8, 9)], .0030, TRIM, 4))
    return skin


def engine_badge(skin):
    """The size of the engine, on both front wings behind the wheel."""
    one, out = [(0, .62), (.20, 1), (.50, 1), (.50, 0), (.20, 0), (.20, .60), (.09, .52)], []
    for frame in (SIDE_R, SIDE_L):
        place = badges.spot(skin, frame, (.797, .494), True)
        for x in (-.72, .10):
            shape = badges.scaled([(a + x, b - .5) for a, b in one], .032)
            out += [badges.plate(place, badges.grown(shape, .0022), TRIM, 0, .0018), badges.plate(place, shape, RIM, .0016, .0032)]
        dot = badges.scaled([(-.16, -.5), (.04, -.5), (.04, -.30), (-.16, -.30)], .032)
        out += [badges.plate(place, badges.grown(dot, .0022), TRIM, 0, .0018), badges.plate(place, dot, RIM, .0016, .0032)]
    return out


def scuttle(hull):
    """Blackens the strip between the windscreen and the bonnet. It faces the sky, which the satin of TRIM would mirror."""
    hull.data.materials.append(mat(TIRE))
    dark = []
    for v in hull.data.vertices:
        _, foot, sill = lines(v.co.x)[0]
        dark.append(abs(v.co.x) < .67 and v.co.z > .86 and FOOT - foot - .001 < v.co.y < SILL - sill + .001)
    for f in hull.data.polygons:
        if all(dark[i] for i in f.vertices):
            f.material_index = len(hull.data.materials) - 1


def on_edge(skin, y, z):
    """The point of the side view, moved back where it would miss the pillar."""
    while True:
        hit = SIDE_R.shoot(skin, (y, z))
        if hit and hit[1].x > .45:
            return y, z
        y -= .002


def wipers(skin):
    """Both turn in the black strip and rest across the foot of the glass, on the same side."""
    p, out = on(skin, FROM_FRONT), []
    for x, y, blade in ((.030, .868, (.640, .425, .200)), (-.510, .742, (.155, -.070, -.290))):
        at = FROM_TOP.shoot(skin, (x, y))[0]
        a, b, c = blade
        out += [turned([(-.004, .015), (.012, .014), (.020, .010), (.022, 0)], 12, TRIM, at, (0, .25, 1)),
                tube([at + Vector((0, 0, .016)), p(x + .055, .922, .020), p(x + .215, .951, .030), p(b, .974, .028)], .0062, TRIM, 6),
                tube([p(a, .945, .012), p((a + b) / 2, .963, .016), p(b, .969, .018), p((b + c) / 2, .962, .016), p(c, .950, .012)], .0052, TRIM, 5)]
    return out


def front_panel():
    """The even, leaning face that lamps and grille lie in: the skin itself is rounded towards the bonnet and has a hollow here."""
    xs, zs = [*np.linspace(0, .60, 13), .63, .66, .69], np.linspace(.53, .74, 8)
    o = sheet([[(k * x, FRONT - lean(x, z), z) for z in zs] for k, x in [(-1, x) for x in xs[:0:-1]] + [(1, x) for x in xs]], TRIM, (0, -1, 0))
    panel = Skin(o)
    bpy.data.objects.remove(o)
    return panel


def face(parts, skin):
    panel = front_panel()
    ahead, around = on(panel, FROM_FRONT), on(skin, CORNER_F)
    # Three bars in the colour of the car on each side of the lion, bevelled above and cut off along the lamp.
    right = []
    for low, high in BARS:
        rows = []
        for z, d in ((high, -.024), (high, -.012), (low + .0125, .0015), (low + .010, .0030), (low + .001, .0030), (low, .0010), (low, -.024)):
            a, b = .0445 + (z - .576) * .13, .3560 + (z - .564) * .285
            rows.append([ahead(a, z, -.024), *[ahead(x, z, d) for x in np.linspace(a, b, 9)], ahead(b, z, -.024)])
        right.append(sheet(rows, PAINT, (0, -1, 0)))
    parts.append(prism_on(ahead, rounded(SHIELD, .006), .004, TRIM))
    parts += badges.lion(badges.Place(ahead(0, .621, .0045), (0, 1, .36)), .092, TRIM, RIM, .004, .034)
    # The lamps lie flush: a clear, finely fluted glass with a plain edge, a dark gap all around it.
    lens = quad_lens(lambda u, v, d: ahead(u, v, d - .003), HEADLAMP, LAMP, .005, 30, 8, 8)
    frost(lens, 8, 1)
    right.append(area(ahead, inset(HEADLAMP, .0040), LAMP, -.0055, 8, 2))    # behind the milky flutes, which are gone from 16 m on
    right += [lens, ribbon(panel, FROM_FRONT, rounded(inset(HEADLAMP, .0030), .005), .0060, RIM, .0022, True, .03, .0010)]
    right += [patch("turnbed", skin, CORNER_F, rounded(inset(FLASHER, -.0035), .004), TRIM, .0018, .02),
              quad_lens(lambda u, v, d: around(u, v, d + .0035), FLASHER, AMBER, .005, 16, 8, 10)]
    parts += both(right)


def inset(corners, d):
    """Four corners, moved inwards."""
    c = [Vector(p) for p in corners]
    return [tuple(p + ((c[i - 1] - p).normalized() + (c[(i + 1) % 4] - p).normalized()) * d) for i, p in enumerate(c)]


def prism_on(point, outline, depth, material):
    """A flat plate with the given outline standing on the skin."""
    v, f, n = fill(outline, .2)
    m = len(v)
    vs = [point(p[0], p[1], depth) for p in v] + [point(p[0], p[1], -.03) for p in v]
    fs = [list(t) for t in f] + [[i + m for i in reversed(t)] for t in f] + [[i, (i + 1) % n, (i + 1) % n + m, i + m] for i in range(n)]
    return solid(make("plate", vs, fs, material))


def around_corner(skin):
    """point(s, z, d) for a tail lamp: s metres around the corner from its inner edge, d ahead of the skin. Looking at the corner from one side only
    crowds one end of the lamp together. Also returns the length of the lamp."""
    axis = Vector((.575, -1.600, 0))

    def ray(a, z):
        out = Vector((math.sin(a), -math.cos(a), 0))
        return skin.hit(axis + out * .6 + Vector((0, 0, z)), -out)[0], out

    turn = np.linspace(-.45, 1.60, 83)
    spots = [ray(a, sum(LAMP_Z) / 2)[0] for a in turn]
    along = np.concatenate([[0], np.cumsum([(q - p).length for p, q in zip(spots, spots[1:])])])
    first, last = np.interp([math.atan2(.545 - axis.x, axis.y + 1.713), math.atan2(.707 - axis.x, axis.y + 1.621)], turn, along)

    def point(s, z, d):
        p, out = ray(float(np.interp(s + first, along, turn)), z)
        return p + out * d
    return point, float(last - first)


def pane(point, s0, s1, z0, z1, material, lift=.0045, flutes=9):
    """One coloured field of a pressed lens, flat and with an edge all around, on a lamp that turns around the corner."""
    rim = .0014
    ss, zs = [s0, *np.linspace(s0 + rim, s1 - rim, flutes * 2 - 1), s1], [z0, z0 + rim, z1 - rim, z1]
    grid = []
    for i, s in enumerate(ss):
        # The glass is straight from top to bottom, so it has to clear the body where that bulges in between.
        low, high, out = point(s, z0, 0), point(s, z1, 0), point(s, z0, 1) - point(s, z0, 0)
        proud = max(0, max((point(s, z0 + (z1 - z0) * t, 0) - low.lerp(high, t)).dot(out) for t in (.2, .4, .6, .75, .9))) + lift + .0010 * (i % 2)
        grid.append([point(s, z, 0) if i in (0, len(ss) - 1) or k in (0, 3) else low.lerp(high, (z - z0) / (z1 - z0)) + out * proud for k, z in enumerate(zs)])
    mid = (s0 + s1) / 2
    o = sheet(grid, material, point(mid, z0, 0) - point(mid, z0, .05))
    finish(o, 6)
    return o


def rear(parts, skin):
    back = on(skin, FROM_BACK)
    low, high = LAMP_Z
    # Ribbed panel: eight slats before a dark hollow, which also shows as a wedge beside the lamps.
    pitch = (high - .001 - low) / 8
    for i in range(8):
        z = low + i * pitch
        rows = []
        for h, d in ((.0014, -.010), (.0018, .0010), (.0060, .0045), (pitch - .0022, .0035), (pitch - .0010, -.010)):
            half = .520 + .015 * (z + h - low) / (high - low) - (.008 * smooth(.6, 1, h / pitch) if i == 7 else 0)
            rows.append([back(-half, z + h, -.018)] + [back(x, z + h, d) for x in np.linspace(-half, half, 23)] + [back(half, z + h, -.018)])
        parts.append(sheet(rows, PLASTIC, (0, 1, 0)))
    # Lock in a black oval, and the badges on small black plates.
    oval = [(.0225 * math.cos(t), .648 + .031 * math.sin(t)) for t in np.linspace(0, math.tau, 20, endpoint=False)]
    parts.append(prism_on(back, oval, .011, TRIM))
    at = back(0, .655, .010)
    parts += [turned([(0, .0165), (.004, .0155), (.001, .0110)], 16, PLASTIC, at, (0, -1, 0)), turned([(.0005, .0110), (.002, .0095), (.002, 0)], 12, RIM, at, (0, -1, 0))]
    for x, wide, tall, capitals, long, text in ((-.362, .222, .0290, .0205, .208, "PEUGEOT"), (.271, .150, .0310, .0245, .138, "205"), (.452, .096, .0290, .0205, .070, "GL")):
        parts += badges.label(badges.spot(skin, FROM_BACK, (x, .6765), True, .0030), wide, tall, text, PLATE, TRIM, capitals, long, lift=.0045, bold=.035)
    # Tail lamps: amber around the corner, red inside, and the clear glass of the reversing lamp let into the red.
    point, long = around_corner(skin)
    red = .094
    right = [area(point, [(-.0035, low - .002), (long + .0040, low - .002), (long + .0040, high + .0030), (-.0035, high + .0030)], TRIM, .0012, 22, 4)]
    right += [pane(point, red + .0004, long, low, high, AMBER), pane(point, 0, red - .0004, low, high, TAIL)]
    clear = pane(point, .0035, .0475, low + .008, .6515, REFLECTOR, .0068, 6)
    frost(clear, 3)
    parts += both(right + [clear])


def bumper(front, level=None):
    """A slim beam with a dark groove, above an apron that tucks under."""
    n = 3 if not level else 0
    if front:
        # Measured in two front quarter photos. The upper half leans back like the face above it; below a fine joint the apron reaches far down.
        half = [(.760, 1.450), (.749, 1.550), (.731, 1.655), (.711, 1.743), (.676, 1.797), (.610, 1.829), (.460, 1.853), (.250, 1.868), (0, 1.873)]
        inner = [(.660, 1.450), (.650, 1.550), (.634, 1.632), (.616, 1.676), (.588, 1.706), (.545, 1.727), (.430, 1.753), (.240, 1.768), (0, 1.773)]
        prof = [(.552, .100), (.5605, .038), (.558, .031), (.546, .024), (.513, .004), (.510, .009), (.497, .009), (.494, .002), (.488, 0), (.450, .002), (.4465, .006), (.4435, .006),
                (.4405, .003), (.400, .009), (.372, .022), (.345, .042), (.318, .064), (.298, .086), (.290, .110), (.292, .170)]
    else:
        # Traced from the side (the corner), from both rear quarters and from behind. The second path keeps the deep ledge from folding in the corners.
        half = [(.763, -1.390), (.754, -1.520), (.735, -1.630), (.703, -1.696), (.655, -1.740), (.595, -1.763), (.500, -1.782), (.300, -1.803), (0, -1.815)]
        inner = [(.660, -1.390), (.657, -1.520), (.645, -1.600), (.628, -1.636), (.600, -1.656), (.562, -1.670), (.475, -1.685), (.290, -1.704), (0, -1.715)]
        prof = [(.586, .100), (.588, .046), (.581, .022), (.567, .007), (.552, .001), (.535, .0), (.5325, .005), (.5195, .005), (.517, .0), (.486, .003), (.474, .012),
                (.463, .018), (.459, .034), (.440, .036), (.412, .046), (.362, .086), (.322, .140), (.316, .190)]
    if level:
        keep = ((0, 2, 3, 5, 8) if level == "far" else (0, 2, 4, 8)) if front else ((0, 2, 3, 4, 6, 8) if level == "far" else (0, 2, 4, 8))
        half, inner = [half[i] for i in keep], inner and [inner[i] for i in keep]
        prof = [prof[i] for i in ((0, 1, 4, 9, 14, 17) if front and level == "far" else (0, 1, 4, 14, 17) if front else (0, 1, 4, 9, 12, 15, 17))]
    path = plan(half, n)
    s = 1 if front else -1
    if front:
        # Along the wings the beam stands upright, outside the paint.
        even = prof
        prof = lambda q, i, n: [(z, d - .026 * smooth(1.76, 1.66, q.y) if .52 < z < .562 and d < .05 else d) for z, d in even]
    o = wrap(path, prof, PLASTIC, bands=None if level else {5: TRIM} if front else {6: TRIM}, inner=inner and plan(inner, n))
    # Its ends are cut off on a slant and carry on the line of the wheel arch.
    if front:
        foot, y0 = Curve((.285, 1.566), (.31, 1.554), (.446, 1.512), (.554, 1.453)), 1.66
    else:
        foot, y0 = Curve((.312, -1.517), (.360, -1.503), (.453, -1.475), (.510, -1.432), (.562, -1.392), (.590, -1.386)), -1.64
    for v in o.data.vertices:
        if v.co.y * s < y0 * s:
            v.co.y = y0 + (v.co.y - y0) * (foot(v.co.z) - y0) / (half[0][1] - y0)
    return o, path


def bumpers(parts):
    for front in (True, False):
        o, path = bumper(front)
        parts.append(o)
        skin, s = Skin(o), 1 if front else -1
        f = on(skin, FROM_FRONT if front else FROM_BACK)
        if front:
            parts += number_plate(Vector((0, 1.882, .4435)), False, TRIM, PLATE, (.48, .100), label="582 FQA 75")
            # Air slots on both sides of the number plate.
            for k in SIDES:
                parts.append(patch("slot", skin, FROM_FRONT, rounded([(k * a, z) for a, z in ((.20, .366), (.402, .366), (.366, .424), (.20, .424))], .004), TIRE, .0040, .03))
                for z, a in ((.381, .388), (.396, .379), (.411, .370)):
                    parts.append(ribbon(skin, FROM_FRONT, [(k * .20, z), (k * a, z)], .0050, PLASTIC, .0070, step=.05))
        else:
            parts.append(patch("niche", skin, FROM_BACK, rounded(box_of(-.285, .285, .350, .456), .012), TRIM, .0015, .06))
            parts += number_plate(f(0, .474, .008) + Vector((0, 0, -.055)), True, TRIM, PLATE, (.50, .100), label="582 FQA 75")
            right = [patch("fogbed", skin, FROM_BACK, rounded([(.330, .404), (.462, .404), (.447, .458), (.296, .458)], .006), TRIM, .0015, .05),
                     quad_lens(lambda u, v, d: f(u, v, d + .003), [(.337, .410), (.454, .410), (.441, .452), (.304, .452)], RED, .004, 10, 4)]    # fog lamps: they do not light up with the brakes
            parts += both(right)
    parts.append(tube([(-.43, -1.45, .262), (-.465, -1.60, .300), (-.478, -1.70, .292)], .018, PLASTIC, 12))
    # Towing eye below the right-hand end of the apron.
    parts.append(tube([(.509, -1.660 + .021 * math.cos(t), .330 + .021 * math.sin(t)) for t in np.linspace(0, math.tau, 12, endpoint=False)], .0050, TRIM, 5, True))


def interior(parts):
    seating(parts, .321, -.125, .447, -.880)
    beside_wheels(parts, ARCH_B, .455)
    parts += [box((0, .560, .770), (1.30, .40, .20), CABIN, .050, 3), box((-.315, .420, .855), (.46, .24, .11), TRIM, .034, 3),
              box((0, .430, .620), (.20, .14, .26), CABIN, .020, 2), box((0, -.36, .262), (1.32, 1.9, .02), CABIN),
              box((0, -1.33, .862), (1.16, .36, .025), CABIN, .008, 1), box((0, .165, 1.246), (.21, .032, .066), TRIM, .014, 3),
              tube([(0, .170, 1.268), (0, .195, 1.308)], .009, TRIM), turned([(-.006, .020), (.004, .018), (.012, .011), (.013, 0)], 12, TRIM, (0, .195, 1.320), (0, .35, 1)), tube([(0, .200, 1.326), (0, .180, 1.342), (0, -.330, 1.640)], .0026, TRIM, 5)]


def mirrors():
    return both([tube([(.672, .497, .912), (.735, .474, .925)], .020, TRIM, 7), box((.792, .464, .943), (.158, .070, .104), TRIM, .022, 3, rot=(0, 0, -.18)),
                 box((.785, .427, .943), (.136, .008, .084), REFLECTOR, .004, 1, rot=(0, 0, -.18))])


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
        stations = [REAR, -1.74, -1.66, -1.42, -1.145, -1.07, -.65, .06, HEAD, FOOT, SILL, 1.12, 1.42, 1.70, FRONT]
    else:
        stations = [REAR, -1.68, -1.145, -1.07, -.2, HEAD, FOOT, SILL, 1.45, 1.75, FRONT]
    parts, hull = light(COACH, level, stations, (ARCH_F, ARCH_B), SIDE_GLASS, ((FROM_FRONT, SCREEN), (FROM_BACK, BACKLIGHT)), .47)
    scuttle(hull)
    parts.append(decal(hull, FROM_FRONT, [(-.352, .553), (.352, .553), (.372, .673), (-.372, .673)], TRIM))
    parts.append(decal(hull, FROM_BACK, box_of(-.545, .545, LAMP_Z[0] - .002, LAMP_Z[1] + .002), TRIM))
    right = [decal(hull, FROM_FRONT, HEADLAMP, LAMP, .006), decal(hull, CORNER_F, FLASHER, AMBER, .005),
             decal(hull, CORNER_B, box_of(-.114, -.030, *LAMP_Z), TAIL, .006), decal(hull, CORNER_B, box_of(-.030, .076, *LAMP_Z), AMBER, .006)]
    for low, high in BARS if level == "far" else ((.582, .610), (.634, .662)):
        right.append(decal(hull, FROM_FRONT, [(.046, low), (.350, low), (.356, high), (.052, high)], PAINT, .008))
    if level == "far":
        right += [box((.792, .464, .943), (.158, .070, .104), TRIM)]
    parts += both(right)
    for front in (True, False):
        parts.append(bumper(front, level)[0])
    return parts + [box((0, 1.882, .4435), (.48, .012, .100), TRIM), box((0, -1.809, .418), (.50, .012, .100), TRIM)]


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
