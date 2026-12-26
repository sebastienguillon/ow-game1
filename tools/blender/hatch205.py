"""First-series five-door 1.1 GL. Run as in carkit.py.

Traced from side, front and rear photos. What makes the shape: a taut wedge from the low bonnet to the high tail, a broad
rear pillar, trapezoid lamps joined by a grille of thin body-coloured bars, wrap-around tail lamps with a ribbed panel
between them, and slim grey bumpers over a lower apron that tucks in.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from coachwork import *
from seats import seating

AXLE, TRACK, RADIUS = 1.21, .6625, .281
FRONT, REAR = 1.838, -1.755
CENTRE = Curve((REAR, .728), (-1.735, .752), (-1.70, .788), (-1.655, .834), (-1.590, .899), (-1.51, .973), (-1.307, 1.160), (-1.145, 1.302),
               (-1.108, 1.328), (-1.07, 1.343), (-.94, 1.357), (-.69, 1.364), (-.43, 1.366), (-.20, 1.362), (.07, 1.351), (.19, 1.338), (.245, 1.319),
               (.335, 1.258), (.506, 1.153), (.677, 1.046), (.805, .964), (.862, .928), (.90, .921), (1.0, .911), (1.19, .888),
               (1.40, .856), (1.60, .826), (1.72, .806), (1.79, .790), (FRONT, .770))
WIDTH = Curve((REAR, .716), (-1.65, .724), (-1.55, .733), (-1.39, .750), (-1.20, .772), (-1.0, .780), (.2, .781), (1.1, .779), (1.45, .771), (1.65, .760),
              (FRONT, .744))


def w(inward, tail=0.0, nose=0.0):
    return lambda y: WIDTH(y) - inward - tail * smooth(-.92, -1.35, y) - nose * smooth(.9, FRONT, y)


BOTTOM = Curve((REAR, .47), (-1.60, .44), (-1.48, .238), (1.42, .238), (1.56, .42), (FRONT, .47))
LINES = [Line(BOTTOM, w(.095), 1), Line(lambda y: BOTTOM(y) + .024, w(.062), 2), Line(lambda y: max(BOTTOM(y) + .06, .345), w(.029), 2),
         Line(.45, w(.010), 2), Line(.572, w(0), 2, True), Line(.62, w(.003), 3), Line(.73, w(.010), 3), Line(.815, w(.022, .014), 2),
         Line(.868, w(.036, .026), 2), Line(.900, w(.047, .030), 3), Line(1.10, w(.113, .036), 4), Line(1.36, w(.215, .036), 1)]


def tail(y):
    """0 above the rear window, 1 at the rear panel: how far the corners are swept forward (see warp). Evenly along the car, or the skin turns hollow."""
    return min(max((-1.42 - y) / (-1.42 - REAR), 0), 1)


def top(x, y):
    bow = (.13 + .17 * smooth(.25, .75, y) * smooth(1.35, .92, y)) * smooth(.10, .28, y) - .10 * smooth(-.85, -1.15, y) * (1 - tail(y))
    z = CENTRE(y + bow * x * x)
    hood = smooth(.80, .92, y)
    a = abs(x)
    # The bonnet's middle stands a little proud, between two soft folds that run from the lamps to the screen.
    fold = (.009 * smooth(.50, .585, a) + .030 * x * x + .014 * smooth(.60, .76, a)) * (1 - .45 * smooth(1.3, 1.8, y))
    # The rear window is much flatter from side to side than the roof, and the lip of the tailgate is almost level
    # (quite level, the rows of the rear panel fall into one line).
    crown = .015 + (.060 - .045 * smooth(-1.10, -1.35, y)) * (1 - tail(y))
    return z - (1 - hood) * crown * x * x - hood * fold


def corner(y):
    return .040 - .008 * smooth(.6, .9, y) + .014 * smooth(-1.0, -1.2, y)


def warp(x, y, z):
    f, b = smooth(1.42, FRONT, y), tail(y)
    a = abs(x)
    y -= f * (.090 * x * x + .060 * (a / .745) ** 10 + .30 * max(z - .60, 0) + .10 * smooth(.50, .36, z))
    y += b * (.12 * x * x + .078 * (a / .71) ** 18 + .05 * smooth(.56, .40, z))
    return x, y, z


STATIONS = [*np.linspace(REAR, -1.04, 38), *np.linspace(-.97, .10, 16), *np.linspace(.16, .94, 40), *np.linspace(.99, FRONT, 25)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .06, .10, .15, .20, .25, .30, .45, .65, .85, 1], warp, .024, .012)
# The rear panel turns around the corner within a hand's breadth.
COACH.cols = {None: ([.2, .4, .6, .74, .82, .87, .905, .935, .96, .98, 1], 7), "far": ([.86, .945, 1], 0), "tiny": ([.89, 1], 0)}

ARCH_F = smooth_line([(1.512, .30), (1.500, .355), (1.482, .446), (1.440, .528), (1.366, .597), (1.265, .643), (1.164, .652), (1.060, .627),
                      (.955, .558), (.884, .462), (.838, .357), (.806, .264), (.798, .23)], 3)
ARCH_B = smooth_line([(-.852, .23), (-.866, .304), (-.888, .420), (-.938, .520), (-1.035, .588), (-1.177, .613), (-1.300, .605), (-1.366, .584),
                      (-1.394, .562), (-1.436, .510), (-1.480, .450), (-1.520, .312), (-1.530, .23)], 3)
SIDE_GLASS = [[(.560, .888, .010), (.330, 1.042, .3), (.140, 1.216, .06), (.035, 1.262, .15), (-.13, 1.277, .3), (-.332, 1.286, .018), (-.262, 1.03, .3), (-.198, .888, .014)],
              [(-.287, .891, .014), (-.346, 1.09, .3), (-.386, 1.280, .018), (-.62, 1.284, .3), (-.880, 1.274, .05), (-.955, 1.236, .05), (-1.066, 1.072, .3), (-1.152, .928, .016), (-1.128, .893, .016)]]
SCREEN = mirror_x([(0, 1.310, .5), (.34, 1.300, .3), (.500, 1.280, .045), (.672, .966, .045), (.42, .945, .3), (0, .938, .5)])
BACKLIGHT = mirror_x([(0, 1.319, .5), (.25, 1.315, .3), (.482, 1.301, .022), (.597, .907, .045), (.30, .900, .3), (0, .898, .5)])
# These two look at the rounded corners, where the lamps turn into the sides.
CORNER_F = Frame((.70, 1.72, 0), (-1, 1, 0), (-1, -1, 0))
CORNER_B = Frame((.70, -1.72, 0), (1, 1, 0), (-1, 1, 0))
LAMP_Z = (.586, .7175)    # the tail lamps and the ribbed panel between them
HEADLAMP = [(.404, .602), (.690, .602), (.676, .738), (.432, .730)]


def shell(parts, panes):
    hull = COACH.hull()
    skin = Skin(hull)
    cuts = [COACH.room(-1.38, .74, .27, shelf=(-.80, .67))] + tub(ARCH_F, .455) + tub(ARCH_B, .455)
    for line in SIDE_GLASS:
        cuts += hole(rounded(line, .02))
    cuts += [pocket(skin, FROM_FRONT, rounded(SCREEN, .05), .20, TRIM, .09), pocket(skin, FROM_BACK, rounded(BACKLIGHT, .05), .20, TRIM, .09),
             pocket(skin, FROM_FRONT, rounded(mirror_x([(0, .728), (.420, .724, .008), (.396, .606, .008), (0, .606)]), .01), .034, TRIM, .06),
             pocket(skin, FROM_BACK, rounded(mirror_x([(0, LAMP_Z[1] + .001), (.548, LAMP_Z[1] + .001), (.548, LAMP_Z[0] - .004), (0, LAMP_Z[0] - .004)]), .004), .022, TRIM, .08)]  # behind the ribbed panel
    blacken(hull, lambda c, n, z: c.y < -1.40 and z < .475)    # what shows of the underside below the apron
    carve(hull, cuts)
    parts.append(hull)
    right, clear = [], []
    for line in SIDE_GLASS:
        g, seal = glaze(skin, SIDE_R, rounded(line, .02), .020)
        clear.append(g)
        right += seal
    for frame, line, wide, rubber in ((FROM_FRONT, SCREEN, .026, TRIM), (FROM_BACK, BACKLIGHT, .015, TIRE)):
        g, seal = glaze(skin, frame, rounded(line, .05), wide, None, .12, crown=.002, rubber=rubber)
        panes.append(g)
        parts += seal
    panes += both(clear)
    # Post of the fixed rear quarter light, and the black sail that carries the mirror.
    right.append(ribbon(skin, SIDE_R, [(-.848, .894), (-.868, 1.276)], .030, TRIM, -.001, crown=.004))
    right.append(patch("sail", skin, SIDE_R, rounded([(.558, .892), (.422, .984), (.416, .892)], .006), TRIM, .001, .05))
    right += [lip(skin, ARCH_F, rise=.006, width=.032), lip(skin, [p for p in ARCH_B if p[1] > .50 or p[0] > -1.2], rise=.006, width=.032)]
    front = [(.734, .345), (.748, .405), (.762, .567), (.754, .728), (.714, .846), (.655, .912), (.560, .970), (.350, 1.139), (.205, 1.258),
             (.130, 1.290), (.03, 1.304), (-.13, 1.313), (-.36, 1.318)]
    rear = [(-.36, 1.318), (-.62, 1.318), (-.84, 1.312), (-.90, 1.301), (-.955, 1.276), (-1.012, 1.226), (-1.078, 1.133), (-1.120, 1.065), (-1.182, .950),
            (-1.197, .908), (-1.190, .866), (-1.158, .780), (-1.125, .700), (-1.088, .636), (-.996, .594), (-.916, .506), (-.882, .405), (-.868, .345)]
    post = [(-.360, 1.316), (-.340, 1.24), (-.284, 1.03), (-.240, .87), (-.216, .73), (-.205, .607), (-.208, .47), (-.217, .345)]
    right += [seam(skin, SIDE_R, line) for line in (front, rear, post)]
    right.append(seam(skin, SIDE_R, [(.734, .345), (-.868, .345)], n=0))
    # Drip moulding along the roof.
    drip = [(.700, .930), (.480, 1.080), (.250, 1.262), (.160, 1.305), (.03, 1.321), (-.4, 1.332), (-.86, 1.327), (-1.00, 1.313)]
    right.append(ribbon(skin, SIDE_R, smooth_line(drip, 5), .007, TRIM, .0035, step=.018))
    # Rubbing strip.
    for a, b in ((.922, .768), (.754, -.199), (-.212, -.918)):
        right.append(strip(skin, SIDE_R, [(a, .5720 - .003 * (a - .9)), (b, .5720 - .003 * (b - .9))], .026, .008, TRIM, .08))
    # Handles: black flaps in a shallow recess.
    for y, z in ((-.088, .767), (-.999, .780)):
        cup = rounded([(y - .076, z - .025), (y + .076, z - .025), (y + .076, z + .025), (y - .076, z + .025)], .008)
        right.append(patch("cup", skin, SIDE_R, cup, TRIM, .002, .04))
        at, nor = SIDE_R.shoot(skin, (y, z + .006))[:2]
        right.append(box(at + nor * .006, (.012, .140, .030), TRIM, .005, 2, rot=(0, -.10, 0)))
        right.append(ribbon(skin, SIDE_R, [(y - .070, z - .016), (y + .070, z - .016)], .005, SEAT, .009))
    at, nor, _ = SIDE_R.shoot(skin, (-.143, .698))
    right.append(turned([(-.002, .013), (.004, .012), (.006, 0)], 14, CHROME, at, nor))
    parts += both(right)
    # Bonnet, tailgate, and the air inlet in front of the screen.
    parts += both([seam(skin, FROM_TOP, [(.700, .868), (.700, 1.10), (.694, 1.40), (.678, 1.62), (.655, 1.735)])])
    parts.append(seam(skin, FROM_TOP, [(-.700, .868), (-.38, .902), (0, .914), (.38, .902), (.700, .868)]))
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
    parts += badges.lion(badges.Place(ahead(0, .667, .009), (0, 1, .12)), .102, None, RIM, .005)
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
        half = [(.772, 1.500), (.783, 1.600), (.776, 1.705), (.745, 1.782), (.660, 1.834), (.420, 1.872), (0, 1.888)]
        prof = [(.590, .100), (.592, .022), (.586, .004), (.572, .0), (.533, .0), (.529, .005), (.519, .005), (.515, .0), (.480, .004), (.466, .018),
                (.462, .040), (.440, .044), (.390, .090), (.350, .128), (.322, .138), (.322, .200)]
        inner = None
    else:
        # Traced from the side (the corner), from both rear quarters and from behind. The second path keeps the deep ledge from folding in the corners.
        half = [(.763, -1.390), (.754, -1.520), (.735, -1.630), (.703, -1.696), (.655, -1.740), (.595, -1.763), (.500, -1.782), (.300, -1.803), (0, -1.815)]
        inner = [(.660, -1.390), (.657, -1.520), (.645, -1.600), (.628, -1.636), (.600, -1.656), (.562, -1.670), (.475, -1.685), (.290, -1.704), (0, -1.715)]
        prof = [(.586, .100), (.588, .046), (.581, .022), (.567, .007), (.552, .001), (.535, .0), (.5325, .005), (.5195, .005), (.517, .0), (.486, .003), (.474, .012),
                (.463, .018), (.459, .034), (.440, .036), (.412, .046), (.362, .086), (.322, .140), (.316, .190)]
    if level:
        keep = ((0, 2, 3, 4, 6) if level == "far" else (0, 2, 4, 6)) if front else ((0, 2, 3, 4, 6, 8) if level == "far" else (0, 2, 4, 8))
        half, inner = [half[i] for i in keep], inner and [inner[i] for i in keep]
        prof = [prof[i] for i in ((0, 1, 3, 8, 11, 14, 15) if front else (0, 1, 4, 9, 12, 15, 17))]
    path = plan(half, n)
    s = 1 if front else -1
    o = wrap(path, prof, PLASTIC, bands=None if level else {5: RIM} if front else {6: TRIM}, inner=inner and plan(inner, n))
    if front:
        foot = Curve((.30, .02), (.40, .005), (.46, .0), (.60, -.010))
        for v in o.data.vertices:
            k = smooth(abs(half[0][1]) + .12, abs(half[0][1]), abs(v.co.y))
            v.co.y += s * foot(v.co.z) * k
            # The apron does not pull in sideways as much as it does in front.
            if v.co.z < .462 and abs(v.co.x) > .5:
                v.co.x += math.copysign(min(.030, max(0, .770 - abs(v.co.x))) * k, v.co.x)
    else:
        # Its ends are cut off on a slant and carry on the line of the wheel arch.
        foot = Curve((.312, -1.517), (.360, -1.503), (.453, -1.475), (.510, -1.432), (.562, -1.392), (.590, -1.386))
        for v in o.data.vertices:
            if v.co.y > -1.64:
                v.co.y = -1.64 + (v.co.y + 1.64) * (foot(v.co.z) + 1.64) / (half[0][1] + 1.64)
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
            parts.append(patch("niche", skin, FROM_BACK, rounded(box_of(-.285, .285, .350, .456), .012), TRIM, .0015, .06))
            parts += number_plate(f(0, .474, .008) + Vector((0, 0, -.055)), True, TRIM, PLATE, (.50, .100), label="5826 QA 75")
            right = [patch("fogbed", skin, FROM_BACK, rounded([(.330, .404), (.462, .404), (.447, .458), (.296, .458)], .006), TRIM, .0015, .05),
                     quad_lens(lambda u, v, d: f(u, v, d + .003), [(.337, .410), (.454, .410), (.441, .452), (.304, .452)], RED, .004, 10, 4)]    # fog lamps: they do not light up with the brakes
            parts += both(right)
    parts.append(tube([(-.43, -1.45, .262), (-.465, -1.60, .300), (-.478, -1.70, .292)], .018, PLASTIC, 12))
    # Towing eye below the right-hand end of the apron.
    parts.append(tube([(.509, -1.660 + .021 * math.cos(t), .330 + .021 * math.sin(t)) for t in np.linspace(0, math.tau, 12, endpoint=False)], .0050, TRIM, 5, True))


def interior(parts):
    seating(parts, .321, -.125, .447, -.880)
    parts += [box((0, .560, .770), (1.30, .40, .20), CABIN, .050, 3), box((-.315, .420, .855), (.46, .24, .11), TRIM, .034, 3),
              box((0, .430, .620), (.20, .14, .26), CABIN, .020, 2), box((0, -.36, .262), (1.32, 1.9, .02), CABIN),
              box((0, -1.33, .862), (1.16, .36, .025), CABIN, .008, 1), box((0, .185, 1.256), (.21, .032, .066), TRIM, .014, 3),
              tube([(0, .19, 1.278), (0, .215, 1.318)], .009, TRIM), tube([(0, .02, 1.342), (0, .0, 1.362), (0, -.44, 1.547)], .0026, TRIM, 5)]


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
        stations = [REAR, -1.74, -1.66, -1.42, -1.145, -1.07, -.70, -.15, .16, .26, .55, .862, .93, 1.20, 1.50, 1.74, FRONT]
    else:
        stations = [REAR, -1.68, -1.145, -1.07, -.2, .20, .862, .93, 1.45, FRONT]
    parts, hull = light(COACH, level, stations, (ARCH_F, ARCH_B), SIDE_GLASS, ((FROM_FRONT, SCREEN), (FROM_BACK, BACKLIGHT)), .47)
    parts.append(decal(hull, FROM_FRONT, [(-.398, .604), (.398, .604), (.424, .728), (-.424, .728)], TRIM))
    parts.append(decal(hull, FROM_BACK, box_of(-.545, .545, LAMP_Z[0] - .002, LAMP_Z[1] + .002), TRIM))
    for z in (.622, .651, .680, .709) if level == "far" else (.636, .690):
        h = .008 if level == "far" else .011
        parts.append(decal(hull, FROM_FRONT, [(-.40, z - h), (.40, z - h), (.41, z + h), (-.41, z + h)], PAINT, .008))
    right = [decal(hull, FROM_FRONT, HEADLAMP, LAMP, .006),
             decal(hull, CORNER_F, [(-.066, .604), (.048, .604), (.041, .736), (-.036, .734)], AMBER, .005),
             decal(hull, CORNER_B, box_of(-.114, -.030, *LAMP_Z), TAIL, .006), decal(hull, CORNER_B, box_of(-.030, .076, *LAMP_Z), AMBER, .006)]
    if level == "far":
        right += [decal(hull, SIDE_R, [(-.918, .567), (.922, .564), (.922, .590), (-.918, .593)], TRIM), box((.822, .462, .943), (.158, .070, .104), TRIM)]
    parts += both(right)
    for front in (True, False):
        parts.append(bumper(front, level)[0])
    return parts + [box((0, 1.893, .415), (.48, .012, .100), TRIM), box((0, -1.809, .418), (.50, .012, .100), TRIM)]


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
