"""Peugeot 305 GL, the saloon of 1983 and 1984. Run as in carkit.py.

Measured in five photos of two cars at once. What makes the shape: a sloping nose with big flush lamps that turn around the
corners, a crisp line along the flank and a soft fold below the windows, a ledge on which the glass stands, black window
frames that end in a broad slanting band, and a tail that leans in above and below a ridge.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, TRACK, RADIUS = 1.310, .672, .287
SEAT_AT = (.345, -.125, .470)
FRONT, REAR = 1.990, -2.147
PLATE_TEXT = "3052 PT 75"
CENTRE = Curve((REAR, .886), (-2.09, .898), (-2.00, .914), (-1.88, .934), (-1.70, .962), (-1.61, .976), (-1.57, .986), (-1.535, 1.006), (-1.45, 1.076), (-1.30, 1.204), (-1.18, 1.306),
               (-1.13, 1.338), (-1.08, 1.352), (-1.00, 1.362), (-.85, 1.376), (-.60, 1.386), (-.30, 1.388), (-.10, 1.383), (.10, 1.371), (.22, 1.357), (.31, 1.343), (.42, 1.325), (.60, .972),
               (.70, .953), (.80, .947), (.865, .945), (.95, .943), (1.05, .938), (1.17, .927), (1.30, .911), (1.43, .892), (1.56, .872), (1.70, .847), (1.80, .824), (1.89, .796), (1.94, .777), (1.97, .757), (FRONT, .736))
WIDTH = Curve((REAR, .752), (-2.03, .766), (-1.70, .780), (-1.30, .790), (-.60, .795), (0, .795), (.80, .786), (1.30, .772), (1.60, .757), (1.80, .742), (FRONT, .722))
# The flank: the crisp line, the soft fold, and the edge of the ledge below the glass. It goes on as the edge of the wings.
STEP = Curve((REAR, .664), (-1.48, .657), (-1.12, .654), (-.66, .650), (.45, .637), (1.08, .629), (1.57, .622), (FRONT, .617))
FOLD = Curve((REAR, .860), (-2.07, .866), (-1.84, .877), (-1.36, .872), (-.89, .864), (-.24, .848), (.45, .836), (.90, .820), (1.24, .811), (1.57, .792), (1.80, .764), (1.90, .742), (FRONT, .700))
BELT = Curve((REAR, .874), (-2.07, .884), (-1.90, .892), (-1.50, .906), (-1.20, .908), (.70, .903), (.90, .886), (1.35, .864), (1.60, .842), (1.74, .822), (1.85, .798), (1.92, .776), (1.97, .750), (FRONT, .728))
BOTTOM = Curve((REAR, .440), (-1.88, .388), (-1.68, .346), (-1.62, .302), (-.94, .300), (.90, .278), (1.66, .296), (1.76, .310), (FRONT, .335))
STRIP = Curve((-1.10, .516), (-.15, .503), (1.00, .492))


def w(inward, tail=0.0, front=0.0):
    """Half width, `inward` less than at the crisp line. tail: how much less the ledge is cut in where the windows end."""
    return lambda y: WIDTH(y) - inward + tail * smooth(-.88, -1.20, y) + front * smooth(1.45, 1.85, y)


def share(t):
    return lambda y: STEP(y) + (FOLD(y) - STEP(y)) * t


LINES = [Line(BOTTOM, w(.112), 1), Line(lambda y: BOTTOM(y) + .012, w(.084), 1, fine=True), Line(lambda y: max(BOTTOM(y) + .03, .360), w(.071), 2), Line(lambda y: max(BOTTOM(y) + .06, .430), w(.044), 2),
         Line(lambda y: max(BOTTOM(y) + .09, .515), w(.018), 2), Line(lambda y: STEP(y) - .007, w(.0035), 1, True, fine=True), Line(STEP, w(0), 1, True), Line(lambda y: STEP(y) + .010, w(.0030), 1, fine=True),
         Line(share(.40), w(.009), 2), Line(share(.60), w(.015), 2), Line(FOLD, w(.037, 0, .006), 2), Line(lambda y: (FOLD(y) + BELT(y)) / 2, w(.055, .004, .010), 2), Line(BELT, w(.078, .010, .014), 1, True),
         Line(lambda y: BELT(y) + .014, lambda y: w(.114, .034, .014)(y) + .012 * smooth(.40, .70, y), 1, True), Line(1.05, w(.152, .022), 2), Line(1.18, w(.192, .008), 2), Line(1.30, w(.232), 1), Line(1.44, w(.280), 1)]


def top(x, y):
    a = abs(x)
    bow = float(np.interp(y, [-1.75, -1.60, -1.02, -.85], [0, -.16, -.16, 0]))
    z = CENTRE(y + bow * x * x)
    hood, boot = smooth(.55, .68, y), smooth(-1.46, -1.62, y)
    crown = float(np.interp(y, [-1.55, -1.10, -.90, .20, .30, .36, .85], [.045, .075, .110, .110, .075, .020, .020]))
    # The bonnet folds down along two lines that run out towards the nose.
    fold = (.010 * (a / .42) ** 2 if a < .42 else .010 + .140 * (a - .42)) * (1 - .85 * smooth(1.45, 1.92, y))
    return z - (1 - max(hood, boot)) * crown * x * x - hood * fold - boot * (.045 * x * x + .012 * smooth(.55, .72, a))


# The screen and the rear edge of the bonnet, measured in a side view and two quarter photos.
GLASS_AT = Windscreen((.526, .325, 1.312, .040, .012), (.664, .752, .944, .120, .020), (.640, .802, .118), ((.702, .944), (.566, 1.312)), .024, (.026, .034))


def corner(y):
    return .022 + .006 * smooth(.75, 1.0, y) - .018 * smooth(1.55, 1.90, y) - .008 * smooth(-1.9, -2.08, y)


LEAN_B = Curve((.38, .115), (.55, .075), (.61, .054), (.735, .034), (.760, .024), (.787, 0), (.800, .001), (.835, .008), (.888, .044))


def warp(x, y, z):
    f, b = smooth(1.55, FRONT, y), smooth(-1.78, -2.12, y)
    a = abs(x)
    y -= f * (.155 * x * x + .050 * (min(a, .73) / .73) ** 16 + .20 * max(z - .570, 0) + .28 * max(.500 - z, 0))
    y += b * (.012 * x * x + .040 * (min(a, .755) / .755) ** 22 + LEAN_B(z))
    return x, y, z


STATIONS = [*np.linspace(REAR, -2.02, 11), *np.linspace(-1.97, -1.64, 8), *np.linspace(-1.60, -1.02, 27), *np.linspace(-.95, .10, 14), *np.linspace(.15, .92, 34), *np.linspace(.98, 1.62, 13), *np.linspace(1.66, FRONT, 19)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .05, .10, .17, .25, .33, .385, .405, .44, .55, .70, .85, 1], warp, .012, .012, screen=GLASS_AT)

ARCH_F = smooth_line([(1.700, .235), (1.682, .393), (1.661, .470), (1.620, .546), (1.566, .602), (1.496, .646), (1.418, .668), (1.339, .673), (1.261, .666), (1.183, .642), (1.106, .595), (1.040, .540), (.986, .471), (.949, .400), (.929, .334), (.910, .235)], 2)
ARCH_B = smooth_line([(-.945, .235), (-.954, .311), (-.967, .384), (-.999, .464), (-1.046, .523), (-1.100, .565), (-1.168, .594), (-1.238, .605), (-1.320, .605), (-1.405, .593), (-1.467, .568), (-1.532, .528), (-1.577, .476), (-1.602, .417), (-1.610, .363), (-1.606, .235)], 2)
DOOR_GLASS = [(.600, .925, .008), (.600, .998, .010), (.305, 1.249, .045), (.235, 1.288, .040), (-.230, 1.297, .010), (-.168, .923, .010)]
REAR_GLASS = [(-.254, .923, .010), (-.317, 1.299, .010), (-.795, 1.302, .012), (-1.140, .930, .014)]
SCREEN = GLASS_AT.outline()
BACKLIGHT = mirror_x([(0, 1.320, .5), (.26, 1.316, .3), (.494, 1.302, .035), (.632, .990, .030), (.34, 1.004, .3), (0, 1.008, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [DOOR_GLASS, REAR_GLASS], SCREEN, BACKLIGHT, (-1.38, .66, .235, (-.85, .60)), .45, .300, (.016, .024, .026), (None, None, None), .012, .030, (.010, .044))
CORNER_F = Frame((.68, 1.86, 0), (-1, 1, 0), (-1, -1, 0))
CORNER_B = Frame((.72, -2.06, 0), (-1, -1, 0), (-1, 1, 0))


def across(frame, *points):
    """Points of the car as they lie on a drawing board."""
    return [((Vector(p) - frame.o).dot(frame.u), (Vector(p) - frame.o).dot(frame.v)) for p in points]


TURN = across(CORNER_F, (.757, 1.785, .586), (.680, 1.922, .582), (.675, 1.893, .720), (.692, 1.868, .720))
TAIL_TIP = across(CORNER_B, (.700, -2.090, .611), (.768, -2.036, .612), (.768, -2.026, .640), (.755, -2.050, .672), (.700, -2.100, .672))
TAIL_TOP = across(CORNER_B, (.700, -2.100, .672), (.755, -2.050, .672), (.742, -2.092, .752), (.700, -2.105, .752))


def frames(skin):
    """The black round the windows: a band that follows the pillar, the head, the middle post and the broad band behind."""
    bands = [[(.598, .916), (.598, .998), (.303, 1.249), (.235, 1.288), (.150, 1.290), (.150, 1.325), (.200, 1.321), (.246, 1.311), (.278, 1.297), (.300, 1.279), (.350, 1.238), (.464, 1.150), (.582, 1.047), (.690, .944), (.720, .912)],
             [(.215, 1.288), (-.230, 1.296), (-.795, 1.300), (-.850, 1.317), (-.300, 1.325), (.150, 1.325)],
             [(-.166, .916), (-.231, 1.300), (-.317, 1.300), (-.253, .916)],
             [(-1.140, .916), (-1.142, .930), (-.795, 1.302), (-.850, 1.317), (-1.036, 1.134), (-1.182, .981), (-1.222, .930), (-1.214, .913)]]
    out = [patch("frame", skin, SIDE_R, [(y, min(z, COACH.rim(y) - .020)) for y, z in b], TRIM, .0024, .018) for b in bands]
    out.append(seam(skin, SIDE_R, [(-.202, .916), (-.269, 1.323)], .004, CABIN, n=4))
    out.append(ribbon(skin, SIDE_R, [(-.799, 1.297), (-.800, .925)], .026, TRIM, .0, step=.04, crown=.004))
    return out


def doors(skin):
    front = [(.718, .908), (.755, .853), (.783, .799), (.799, .731), (.804, .652), (.801, .567), (.786, .466), (.766, .357)]
    post = [(-.202, .912), (-.187, .854), (-.170, .787), (-.154, .696), (-.147, .615), (-.147, .527), (-.152, .449), (-.162, .362)]
    back = [(-1.190, .910), (-1.203, .870), (-1.193, .821), (-1.171, .765), (-1.143, .707), (-1.114, .650), (-1.072, .606), (-1.019, .549), (-.979, .484), (-.957, .417), (-.943, .362)]
    out = lines(skin, SIDE_R, front, post, back, [(.900, .356), (0, .360), (-.946, .362)])
    # A flap in the front half of a black recess, and the lock behind it.
    for y, z in ((-.014, .799), (-1.002, .805)):
        out.append(patch("cup", skin, SIDE_R, rounded([(y - .065, z - .029), (y + .065, z - .029), (y + .065, z + .029), (y - .065, z + .029)], .009), TRIM, .0025, .03))
        at, nor = SIDE_R.shoot(skin, (y + .027, z))[:2]
        out.append(box(at + nor * .003, (.008, .058, .044), RIM, .004, 2))
    out.append(lock(skin, -.074, .727))
    return out


def moulding(skin, *spans):
    out = []
    for a, b in spans:
        path = [(y, STRIP(y)) for y in np.linspace(a, b, 6)]
        out.append(strip(skin, SIDE_R, path, .046, .009, TRIM, .08))
    return out


def bonnet(skin):
    side = [GLASS_AT.between(1, .612), (.619, .900), (.621, 1.10), (.621, 1.40), (.622, 1.70), (.622, 1.880)]
    out = both([seam(skin, FROM_TOP, side)])
    # The black grille below the screen, and its wipers.
    out.append(patch("cowl", skin, FROM_TOP, GLASS_AT.band(-.10, 1, .646), TIRE, .0012, .03))
    out += [ribbon(skin, FROM_TOP, GLASS_AT.across(t, .630, n=30), .005, PLASTIC, .0032, step=.04) for t in (.42, .62, .82)]
    return out + wiper(skin, ((-.150, .964, .360, 1.000), (-.590, .957, -.110, 1.004)), size=.0060)


def shell(parts, panes):
    # Hollow behind the grille, or the paint breaks through its bars in the simpler versions.
    skin = CAR.shell(parts, panes, lambda skin: [pocket(skin, FROM_FRONT, box_of(-.330, .330, .590, .706), .030, TRIM)], [(TIRE, GLASS_AT.scuttle(.58))])
    right = frames(skin) + doors(skin) + moulding(skin, (.975, .812), (.792, -.140), (-.156, -1.004))
    right.append(ribbon(skin, SIDE_R, [(.600, .9095), (-.20, .9105), (-1.148, .9155)], .012, RIM, .0035, step=.05, crown=.003))
    right.append(ribbon(skin, SIDE_R, eaves(COACH, smooth_line([(.302, 1.284), (.264, 1.312), (.178, 1.336), (-.008, 1.348), (-.475, 1.352), (-.900, 1.338), (-1.080, 1.318)], 6), .012), .012, PAINT, .006, step=.018, crown=.004))
    parts += both(right) + bonnet(skin)
    # Boot lid: its gaps run back along the edges and down to the lamps.
    lid = lines(skin, FROM_TOP, [(.636, -1.560), (.662, -1.640), (.668, -1.80), (.668, -2.085)]) + lines(skin, FROM_BACK, [(.668, .880), (.670, .840), (.672, .796)], n=0)
    parts += both(lid) + [seam(skin, FROM_BACK, [(x, .784) for x in np.linspace(-.700, .700, 23)], .006, n=0)]
    parts += cap(skin, SIDE_R, (-1.655, .803), .047, TRIM, RIM)
    parts += [tube([(0, .322, 1.334), (0, .300, 1.358), (0, .262, 1.366), (0, -.420, 1.462)], .0030, TRIM, 5)]
    return skin


def lens(point, corners, material, bulge=.006, flutes=12, lift=.004, milky=False):
    rows = 10 if milky else 6
    o = quad_lens(lambda u, v, d: point(u, v, d + lift), corners, material, bulge, flutes, rows)
    if milky:
        frost(o, rows, 0)
        for i, p in enumerate(o.data.polygons):
            if i % rows == 0:
                p.material_index = 1   # leaning down, it would mirror the dark road
    return o


def face(parts, skin):
    """Flush lamps that turn around the corners, the grille with its outlined lion, and the painted lip below them."""
    ahead, around = on(skin, FROM_FRONT), on(skin, CORNER_F)
    parts.append(patch("panel", skin, FROM_FRONT, rounded(box_of(-.343, .343, .584, .714), .005), TRIM, .002, .05))
    for z in np.linspace(.600, .700, 6):
        parts.append(strip(skin, FROM_FRONT, [(x, z) for x in np.linspace(-.330, .330, 11)], .0050, .013, PLASTIC, .08))
    for x in np.linspace(-.264, .264, 5):
        if abs(x) > .02:
            parts.append(strip(skin, FROM_FRONT, [(x, .598), (x, .702)], .0040, .012, PLASTIC, .08))
    parts += badges.lion(badges.Place(ahead(0, .650, .013), (0, 1, .18)), .098, TRIM, RIM, .005)
    right = [area(ahead, box_of(.345, .676, .579, .720), TRIM, .0015, 10, 4), lens(ahead, box_of(.350, .646, .585, .715), LAMP, .008, 18, milky=True), lens(ahead, box_of(.649, .674, .584, .716), LAMP, .003, 4)]
    right.append(quad_lens(lambda u, v, d: around(u, v, d + .004), TURN, AMBER, .007, 12, 6))
    parts += both(right)
    for z, h, t in ((.566, .018, .016), (.543, .012, .010)):
        parts.append(strip(skin, FROM_FRONT, [(x, z) for x in np.linspace(-.690, .690, 25)], h, t, PAINT, .05))
    parts.append(patch("slot", skin, FROM_FRONT, box_of(-.330, .330, .549, .557), TRIM, .003, .05))


def rear(parts, skin):
    back, around = on(skin, FROM_BACK), on(skin, CORNER_B)
    right = [area(back, box_of(.314, .712, .606, .757), TRIM, .0015, 14, 6)]
    for x0, x1, z0, z1, m in ((.319, .428, .675, .753, REFLECTOR), (.431, .708, .675, .753, AMBER), (.319, .708, .610, .672, TAIL)):
        right.append(lens(back, box_of(x0, x1, z0, z1), m, .008, max(5, int((x1 - x0) * 40)), milky=m == REFLECTOR))
    # They reach around the corner and end in a slant.
    right += [lens(around, [TAIL_TIP[0], TAIL_TIP[1], TAIL_TIP[3], TAIL_TIP[4]], TAIL, .005, 5), lens(around, TAIL_TOP, AMBER, .005, 5)]
    parts += both(right)
    parts += number_plate(Vector((0, back(0, .682, 0).y - .008, .682)), True, TRIM, PLATE, (.470, .104), label=PLATE_TEXT)
    at, nor, _ = FROM_BACK.shoot(skin, (0, .834))
    parts.append(turned([(-.004, .019), (.004, .019), (.009, .013), (.012, 0)], 20, CHROME, at, nor))
    for x, text, wide, high in ((-.545, "PEUGEOT", .210, .0235), (.480, "305 GL", .258, .0270)):
        parts += badges.shadowed(badges.spot(skin, FROM_BACK, (x, .822), True), text, high, wide, RIM, .03, spacing=1.06)
    parts.append(tube([(-.50, -1.80, .350), (-.565, -2.04, .392), (-.580, -2.165, .394)], .021, PLASTIC, 12))


def front_beam(p, i, n):
    """A flat face between rounded edges, with a bright line just above its middle. Its ends are cut at a slant."""
    k = smooth(1.75, 1.99, p.y)
    return [(.532, .085), (.537, .030), (.531, .010), (.518, .001), (.481, 0), (.479, -.002), (.469, -.002), (.467, 0), (.428, .004), (.407, .012), (.398, .030), (.404, .085 + .02 * k)]


def rear_beam(p, i, n):
    k = smooth(-1.80, -2.10, p.y)
    return [(.564, .085), (.569, .030), (.564, .010), (.552, .001), (.533, 0), (.531, -.002), (.519, -.002), (.517, 0), (.480, .003), (.459, .012), (.447, .030), (.453, .085 + .02 * k)]


BEAM_F = [(.802, 1.668), (.801, 1.770), (.788, 1.862), (.752, 1.922), (.688, 1.962), (.545, 2.000), (.300, 2.032), (0, 2.043)]
BEAM_B = [(.808, -1.728), (.808, -1.900), (.803, -2.045), (.785, -2.115), (.735, -2.155), (.560, -2.170), (.300, -2.178), (0, -2.181)]


def bumper(front, level=None):
    half, prof = (BEAM_F if front else BEAM_B), (front_beam if front else rear_beam)
    if level:
        half = [half[i] for i in ((0, 2, 4, 5, 7) if level == "far" else (0, 3, 5, 7))]
        full, keep = prof, (0, 1, 3, 9, 11) if level == "far" else (0, 2, 9, 11)
        prof = lambda p, i, n: [full(p, i, n)[j] for j in keep]
    o = wrap(plan(half, 0 if level else 4), prof, PLASTIC, bands=None if level else {5: RIM})
    # The ends lean: what is lower starts later.
    for v in o.data.vertices:
        v.co.y += (1 if front else -1) * .35 * max((.537 if front else .569) - v.co.z, 0) * (1 - smooth(1.74, 1.95, abs(v.co.y)))
    return o


def bumpers(parts):
    parts += [bumper(True), bumper(False)]
    parts += [box((0, 1.68, .33), (1.10, .34, .08), TRIM, .012, 1), box((0, -1.88, .412), (1.20, .30, .05), TRIM, .012, 1)]
    parts += number_plate(Vector((0, 2.054, .455)), False, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)


def wheel():
    """A pressed steel wheel: eight slots along the edge, a round step, four nuts and a black cap."""
    t = .073
    tire = [(.058, .176), (.070, .194), (t, .216), (t, .240), (.069, .262), (.059, .277), (.045, .285), (.031, RADIUS), (.028, .280), (.023, .280), (.020, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.047, 0, None), (.047, .036, TRIM), (.041, .038, TRIM), (.041, .066, RIM), (.052, .074, RIM), (.054, .100, RIM), (.046, .118, RIM), (.045, .121, RIM)], 32),
             vents(.045, .121, .149, 8, .40, RIM, .70),
             spin([(.045, .149, None), (.043, .156, RIM), (.050, .164, RIM), (.060, .170, RIM), (.063, .183, RIM), (.056, .184, RIM), (-.056, .180, TRIM), (-.056, 0, TRIM)], 32)]
    for a in np.linspace(math.pi / 4, math.pi / 4 + math.tau, 4, False):
        parts.append(turned([(0, .0085), (.012, .0085), (.014, .006), (.014, 0)], 8, CHROME, (.041, .052 * math.cos(a), .052 * math.sin(a)), (1, 0, 0)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts + badges.lion(badges.Place((.0475, 0, 0), (1, 0, 0)), .046, None, RIM, .0015))


def interior(parts):
    cabin(parts, SEAT_AT, [math.pi * 7 / 6, math.pi * 11 / 6], .335, .895, .66, shelf=(-1.28, .915, .34))
    CAR.beside_wheels(parts)
    parts += looking_glass(.215, 1.228, (0, 1.300))


def traffic(level):
    if level == "far":
        stations = [REAR, -2.10, -1.85, -1.60, -1.53, -1.14, -1.05, -.10, .25, .34, .56, .80, .90, 1.30, 1.62, 1.84, FRONT]
    else:
        stations = [REAR, -2.08, -1.58, -1.12, -.95, .10, .32, .82, 1.35, 1.80, FRONT]
    parts, hull = CAR.light(level, stations)
    parts += [decal(hull, FROM_FRONT, box_of(-.343, .343, .586, .712), TRIM, .004), decal(hull, FROM_BACK, box_of(-.24, .24, .630, .734), TRIM, .004)]
    right = [decal(hull, FROM_FRONT, box_of(.348, .672, .588, .716), LAMP, .005), decal(hull, CORNER_F, TURN, AMBER, .005), decal(hull, FROM_BACK, box_of(.318, .745, .608, .674), TAIL, .005),
             decal(hull, FROM_BACK, box_of(.318, .430, .674, .754), REFLECTOR, .005), decal(hull, FROM_BACK, box_of(.430, .735, .674, .754), AMBER, .005)]
    if level == "far":
        right += [decal(hull, SIDE_R, [(b, STRIP(b) - .022), (a, STRIP(a) - .022), (a, STRIP(a) + .022), (b, STRIP(b) + .022)], TRIM, .004) for a, b in ((.95, -.10), (-.10, -1.00))]
        right += [decal(hull, SIDE_R, [(-.170, .918), (-.236, 1.300), (-.315, 1.300), (-.252, .918)], TRIM, .004), decal(hull, SIDE_R, [(-1.142, .918), (-.800, 1.304), (-.850, 1.316), (-1.220, .930)], TRIM, .004),
                  box((.800, .610, .970), (.138, .060, .100), TRIM)]
    parts += both(right)
    return parts + [bumper(True, level), bumper(False, level), box((0, 2.056, .455), (.47, .012, .100), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += door_mirror((.800, .610, .970), (.136, .062, .104), TRIM, (.700, .640, .925), bevel=.012)
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("peugeot305", AXLE, RADIUS, .146, TRACK, .183, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False), build)
