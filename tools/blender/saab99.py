"""Swedish two-door saloon of the 1970s. Run as in carkit.py.

Traced from front and rear three-quarter photos and one from straight behind. What makes the shape: a windscreen bent like the
visor of a helmet, a long bonnet that rolls down over the lamps, a tall cabin with a broad rear pillar and a rear window that wraps
around, and a short tail. One straight moulding runs along the whole flank, and the bonnet opens along it.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, TRACK, RADIUS = 1.2365, .706, .312
SEAT_AT = (.345, -.124, .470)
FRONT, REAR = 2.005, -2.150
PLATE_TEXT = "4552 LV 78"
CENTRE = Curve((REAR, .775), (-2.142, .803), (-2.120, .826), (-2.07, .845), (-1.90, .880), (-1.70, .925), (-1.62, .944), (-1.585, .970), (-1.50, 1.045), (-1.40, 1.130), (-1.30, 1.203),
               (-1.20, 1.257), (-1.12, 1.289), (-1.0, 1.320), (-.80, 1.353), (-.40, 1.376), (0, 1.374), (.22, 1.356), (.36, 1.329), (.47, 1.286), (.60, 1.178), (.75, 1.043), (.85, .948),
               (.89, .924), (.94, .915), (1.05, .893), (1.20, .868), (1.50, .815), (1.72, .767), (1.86, .728), (1.94, .697), (1.98, .674), (FRONT, .640))
WIDTH = Curve((REAR, .706), (-2.0, .744), (-1.80, .780), (-1.55, .815), (-1.24, .835), (-.90, .815), (-.40, .800), (.40, .800), (.90, .815), (1.24, .828), (1.50, .812), (1.75, .778), (FRONT, .728))
STRIP = Curve((REAR, .745), (-1.90, .727), (-1.2, .722), (1.30, .720), (1.55, .712), (1.75, .698), (1.90, .676), (FRONT, .652))
CREST = Curve((REAR, .800), (-1.90, .845), (-1.60, .895), (-1.30, .905), (.60, .903), (.90, .892), (1.10, .875), (1.60, .806), (1.80, .765), (1.92, .728), (FRONT, .690))


def w(inward, tail=0.0, nose=0.0, front=0.0):
    return lambda y: WIDTH(y) - inward - tail * smooth(-1.2, REAR, y) - nose * smooth(1.0, FRONT, y) - front * smooth(-.30, .55, y)


def soft(a, b):
    """The step below the windows melts into the broad rear pillar: how far in, at the doors and behind them."""
    return lambda y: WIDTH(y) - a + (a - b) * smooth(-.98, -1.36, y) - .016 * smooth(-1.2, REAR, y)


def up(k):
    """Between the moulding (0) and the shoulder below the windows (1)."""
    return lambda y: STRIP(y) + k * (CREST(y) - STRIP(y))


BOTTOM = Curve((REAR, .47), (-2.05, .43), (-1.90, .352), (-1.70, .318), (-1.55, .290), (1.48, .290), (1.60, .33), (1.75, .40), (FRONT, .46))
LINES = [Line(BOTTOM, w(.100), 1), Line(lambda y: BOTTOM(y) + .012, w(.066), 1, fine=True), Line(lambda y: max(BOTTOM(y) + .025, .330), w(.046), 2),
         Line(lambda y: max(BOTTOM(y) + .04, .440), w(.020), 2), Line(lambda y: max(BOTTOM(y) + .06, .570), w(.003), 3), Line(STRIP, w(0), 2), Line(up(.43), soft(.013, .010), 2),
         Line(up(.76), soft(.040, .027), 2), Line(up(.93), soft(.070, .047), 1, fine=True), Line(CREST, lambda y: soft(.100, .062)(y) - .024 * smooth(-.30, .55, y), 1, True),
         Line(lambda y: CREST(y) + .018, lambda y: soft(.113, .072)(y) - .032 * smooth(-.30, .55, y), 1, fine=True),
         Line(1.02, w(.133, .018, 0, .036), 2), Line(1.11, w(.156, .018, 0, .038), 2), Line(1.20, w(.182, .018, 0, .040), 2), Line(1.40, w(.244, .018, 0, .042), 1)]


def top(x, y):
    a = abs(x)
    bow = float(np.interp(y, [-1.95, -1.62, -1.45, -1.30, -1.18, -1.0, .10, .36, .60, .82, 1.15], [0, -.20, -.26, -.30, -.10, 0, 0, .40, .66, .66, 0]))
    z = CENTRE(y + bow * x * x)
    hood, boot = smooth(.80, .98, y), smooth(-1.50, -1.75, y)
    nose = smooth(1.60, FRONT, y)
    lid = .045 * x * x * (1 - nose) + .020 * smooth(.45, .75, a) * (1 - .4 * nose) - .034 * nose * smooth(.25, .60, a)
    return z - (1 - max(hood, boot)) * .085 * x * x - hood * lid - boot * (.030 * x * x + .016 * smooth(.45, .72, a))


def corner(y):
    return .052 + .040 * smooth(.70, 1.0, y) - .040 * smooth(1.70, FRONT, y) + .015 * smooth(-1.45, -1.8, y)


def warp(x, y, z):
    f, b = smooth(1.36, FRONT, y), smooth(-1.75, REAR, y)
    a = min(abs(x), .735)   # the corners are drawn back: any wider part must not overtake what lies ahead of it
    y -= f * (.085 * x * x + .190 * (a / .725) ** 10 + .10 * max(.58 - z, 0))
    y += b * (.030 * x * x + .105 * (a / .716) ** 12 + .30 * max(.70 - z, 0))
    return x, y, z


STATIONS = [*np.linspace(REAR, -2.0, 10), *np.linspace(-1.94, -1.70, 6), *np.linspace(-1.66, -.98, 36), *np.linspace(-.90, .02, 13), *np.linspace(.08, .98, 44), *np.linspace(1.04, 1.68, 12),
            *np.linspace(1.73, FRONT, 18)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .05, .10, .15, .21, .28, .36, .45, .55, .66, .77, .89, 1], warp, .018, .022)

ARCH_F = smooth_line([(1.645, .27), (1.628, .340), (1.566, .480), (1.470, .588), (1.350, .650), (1.225, .672), (1.075, .667), (.945, .612), (.845, .505), (.795, .390), (.778, .27)], 3)
ARCH_B = smooth_line([(-.815, .27), (-.835, .325), (-.875, .420), (-.950, .530), (-1.085, .627), (-1.235, .664), (-1.373, .652), (-1.486, .590), (-1.592, .477), (-1.665, .370), (-1.700, .27)], 3)
DOOR_GLASS = [(.548, .924, .014), (.185, 1.249, .035), (-.12, 1.258, .3), (-.420, 1.255, .020), (-.283, .924, .018)]
REAR_GLASS = [(-.382, .924, .018), (-.528, 1.247, .020), (-.76, 1.251, .3), (-.975, 1.244, .06), (-1.052, 1.195, .07), (-1.100, 1.075, .06), (-1.066, .995, .06), (-.965, .934, .08), (-.72, .924, .3)]
SCREEN = mirror_x([(0, 1.274, .5), (.28, 1.272, .3), (.520, 1.254, .050), (.630, .917, .050), (.36, .932, .3), (0, .942, .5)])
BACKLIGHT = mirror_x([(0, 1.283, .5), (.26, 1.276, .3), (.505, 1.240, .11), (.608, 1.085, .3), (.645, .976, .070), (.36, .966, .3), (0, .968, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [DOOR_GLASS, REAR_GLASS], SCREEN, BACKLIGHT, (-1.40, .66, .26, (-.80, .60)), .45, None, (.020, .026), (.009, .009), .02, .05, (.010, .032))
CORNER_F = Frame((.66, 1.86, 0), (-1, 1, 0), (-1, -1, 0))
PANEL = mirror_x([(0, .4985, .5), (.30, .508, .3), (.520, .524, .060), (.590, .668, .026), (.30, .657, .3), (0, .651, .5)])
SHIELD = [(.124, .512, .016), (.142, .590, .3), (.146, .648, .016), (-.146, .648, .016), (-.142, .590, .3), (-.124, .512, .016)]
LAMP_EDGE = [(.346, .534), (.548, .534), (.556, .648), (.346, .645)]
TURN = [(-.122, .572), (.075, .572), (.086, .674), (-.122, .674)]


def shell(parts, panes):
    skin = CAR.shell(parts, panes, lambda s: [pocket(s, FROM_BACK, rounded([(-.300, .534), (.300, .534), (.306, .698), (-.306, .698)], .014), .022, TRIM, .05)])
    right = []
    post = [(-.418, 1.290), (-.372, 1.10), (-.330, .930), (-.372, .900), (-.418, .800), (-.420, .720), (-.392, .540), (-.380, .330)]
    front = [(.592, .895), (.618, .820), (.628, .720), (.622, .520), (.608, .330)]
    right += lines(skin, SIDE_R, post, front, [(.608, .330), (-.380, .330)])
    drip = [(.640, .912), (.480, 1.080), (.300, 1.262), (.200, 1.297), (.0, 1.309), (-.45, 1.313), (-.88, 1.303), (-1.08, 1.280)]
    right.append(ribbon(skin, SIDE_R, eaves(COACH, smooth_line(drip, 6), .036), .009, PAINT, .006, step=.018, crown=.004))
    right.append(ribbon(skin, SIDE_R, [(.590, .908), (.30, .910), (-.33, .911), (-.95, .914)], .008, CHROME, .003, step=.04, crown=.002))
    # The moulding, and just above it the shut line of the bonnet.
    for a, b in ((1.755, .636), (.620, -.412), (-.428, -1.985)):
        path = [(y, STRIP(y)) for y in np.linspace(a, b, 8)]
        right += [strip(skin, SIDE_R, path, .017, .006, TRIM, .08), ribbon(skin, SIDE_R, path, .007, CHROME, .0065, step=.08, crown=.002)]
    right.append(seam(skin, SIDE_R, [(y, STRIP(y) + .016) for y in np.linspace(1.90, .632, 12)], n=0))
    right.append(strip(skin, SIDE_R, [(.770, .318), (-.800, .318)], .012, .004, TRIM, .2))
    right += pull(skin, -.300, .836, .165, .030, inlay=None)
    right.append(lock(skin, -.365, .795))
    # Louvres in the rear pillar: the cabin breathes out through them.
    vent = [(-1.150, .800), (-1.234, .876), (-1.492, .880), (-1.404, .800)]
    right += [patch("vent", skin, SIDE_R, rounded(vent, .004), TRIM, .0015, .04), ribbon(skin, SIDE_R, rounded(vent, .006), .0055, RIM, .003, True, .03, .002)]
    for i in range(1, 8):
        t = i / 8
        a, b = Vector(vent[0]).lerp(Vector(vent[3]), t), Vector(vent[1]).lerp(Vector(vent[2]), t)
        right.append(ribbon(skin, SIDE_R, [a, b], .014, PAINT, .003, step=.02, crown=.003))
    parts += both(right)
    parts += cap(skin, SIDE_L, (-1.632, .842), .052, TRIM, RIM)
    # Rear edge of the bonnet, the raised inlet in front of the screen, and the boot lid.
    parts.append(seam(skin, FROM_TOP, [(-.735, .640), (-.50, .820), (-.25, .930), (0, .965), (.25, .930), (.50, .820), (.735, .640)]))
    cowl = mirror_x([(0, 1.030, .3), (.20, 1.022, .3), (.375, .985, .020), (.360, .935, .020), (.20, .968, .3), (0, .976, .3)])
    parts.append(ribbon(skin, FROM_TOP, rounded(cowl, .02), .013, PAINT, .010, True, .03, .008))
    for i in range(13):
        x = -.168 + i * .028
        parts.append(ribbon(skin, FROM_TOP, [(x - .008, .985 - x * x * .5), (x + .008, 1.018 - x * x * .5)], .012, TRIM, .002))
    lid = [(.602, -1.560), (.622, -1.70), (.632, -1.90), (.632, -2.08)]
    parts += both(lines(skin, FROM_TOP, lid) + lines(skin, FROM_BACK, [(.632, .820), (.630, .760), (.624, .733)]))
    parts.append(seam(skin, FROM_BACK, [(x, .727) for x in np.linspace(-.624, .624, 21)], n=0))
    parts += wiper(skin, ((-.10, .950, -.52, .975), (.40, .938, .0, 1.000)), size=.0060)
    return skin


def face(parts, skin):
    ahead, around = on(skin, FROM_FRONT), on(skin, CORNER_F)
    edge = rounded(PANEL, .02)
    parts += [patch("panel", skin, FROM_FRONT, edge, TRIM, .002, .05), ribbon(skin, FROM_FRONT, edge, .012, RIM, .005, True, .03, .005)]
    for z in np.linspace(.522, .640, 9):
        for s in SIDES:
            parts.append(strip(skin, FROM_FRONT, [(s * x, z) for x in (.150, .24, .325)], .0060, .010, TRIM, .1))
        parts.append(strip(skin, FROM_FRONT, [(x, z) for x in np.linspace(-.125, .125, 7)], .0060, .012, TRIM, .1))
    # The middle of the grille stands in a frame shaped like a shield, as on every car of this make.
    parts.append(ribbon(skin, FROM_FRONT, rounded(SHIELD, .02), .012, RIM, .012, True, .02, .005))
    parts.append(badges.word(badges.Place(ahead(0, .583, .010), (0, 1, .1)), "SAAB", .021, PLATE, .090, z1=.007, bold=.045, spacing=1.12))
    right = [strip(skin, FROM_FRONT, [(x, .585) for x in (.152, .24, .325)], .0075, .014, RIM, .1)]
    right.append(patch("bed", skin, FROM_FRONT, rounded([(.330, .516), (.505, .524), (.580, .655), (.330, .656)], .014), RIM, .004, .05))
    right.append(ribbon(skin, FROM_FRONT, rounded(LAMP_EDGE, .020), .010, CHROME, .008, True, .03, .004))
    lens = quad_lens(lambda u, v, d: ahead(u, v, d + .008), LAMP_EDGE, LAMP, .014, 15)
    frost(lens, 6)
    right.append(lens)
    # Flashers around the corner: amber above, a clear strip below.
    right.append(patch("turnbed", skin, CORNER_F, rounded(TURN, .008), TRIM, .002, .03))
    right.append(quad_lens(lambda u, v, d: around(u, v, d + .004), [(-.116, .604), (.074, .604), (.080, .669), (-.116, .669)], AMBER, .010, 12, 5))
    right.append(quad_lens(lambda u, v, d: around(u, v, d + .004), [(-.116, .577), (.070, .577), (.074, .600), (-.116, .600)], REFLECTOR, .008, 12, 4))
    parts += both(right)


def rear(parts, skin):
    back = on(skin, FROM_BACK)
    right = [area(back, [(.309, .532), (.652, .532), (.654, .708), (.309, .708)], TRIM, .002, 14, 8), ribbon(skin, FROM_BACK, rounded([(.311, .533), (.651, .533), (.653, .707), (.311, .707)], .008), .0055, RIM, .003, True, .03, .003)]
    for x0, x1, z0, z1, m in ((.318, .455, .615, .701, REFLECTOR), (.459, .647, .615, .701, AMBER), (.318, .647, .539, .609, TAIL)):
        right.append(quad_lens(lambda u, v, d: back(u, v, d + .004), box_of(x0, x1, z0, z1), m, .010, max(5, int((x1 - x0) * 44)), 6))
    right.append(quad_lens(lambda u, v, d: back(u, v, d + .015), box_of(.420, .520, .550, .592), REFLECTOR if False else TAIL, .003, 8, 3))
    parts += both(right)
    parts += number_plate(Vector((0, back(0, .640, 0).y - .012, .612)), True, TRIM, PLATE, (.500, .110), label=PLATE_TEXT)
    at = back(0, .772, .004)
    parts += [box(at, (.034, .018, .056), TRIM, .006, 2), turned([(0, .010), (.004, .009), (.005, 0)], 12, CHROME, at + Vector((0, -.009, .008)), (0, -1, 0))]
    for x, text, wide in ((-.505, "SAAB", .135), (.520, "99 GL", .125)):
        parts += badges.shadowed(badges.spot(skin, FROM_BACK, (x, .752), True), text, .027, wide, spacing=1.12)
    parts.append(tube([(-.42, -1.75, .27), (-.44, -2.02, .285), (-.44, -2.17, .262)], .021, PLASTIC, 12))


def bumper(front, level=None):
    """Thick rubber beams with one bright line."""
    if front:
        half = [(.768, 1.720), (.772, 1.800), (.762, 1.890), (.720, 1.990), (.625, 2.060), (.360, 2.104), (0, 2.120)]
        prof = [(.532, .110), (.536, .040), (.530, .012), (.515, .001), (.455, 0), (.451, .004), (.433, .004), (.429, .001), (.405, .006), (.390, .022), (.388, .060), (.392, .110)]
        flat = 5
    else:
        half = [(.794, -1.870), (.794, -1.970), (.776, -2.080), (.728, -2.160), (.630, -2.204), (.370, -2.232), (0, -2.242)]
        prof = [(.552, .110), (.556, .040), (.550, .012), (.535, .001), (.486, 0), (.482, .004), (.464, .004), (.460, .001), (.420, .006), (.404, .022), (.400, .060), (.404, .110)]
        flat = 5
    if level:
        half = [half[i] for i in ((0, 2, 3, 4, 6) if level == "far" else (0, 3, 4, 6))]
        prof = [prof[i] for i in (0, 1, 3, 8, 10, 11)]
    return wrap(plan(half, 0 if level else 4), prof, PLASTIC, bands=None if level else {flat: RIM})


def bumpers(parts):
    parts += [bumper(True), bumper(False)]
    parts += number_plate(Vector((0, 2.124, .372)), False, TRIM, PLATE, (.500, .106), label=PLATE_TEXT)
    parts += [box((0, 1.78, .375), (1.10, .30, .06), TRIM, .012, 1), box((0, -1.93, .385), (1.20, .26, .05), TRIM, .012, 1)]


def wheel():
    """Pressed steel with round holes, a bright trim ring and a wide hub cap."""
    t = .083
    tire = [(.062, .205), (.076, .222), (t, .243), (t, .262), (.077, .285), (.066, .302), (.050, .309), (.032, RADIUS), (.029, .304), (.024, .304), (.021, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.086, 0, None), (.085, .030, TRIM), (.088, .034, RIM), (.082, .062, RIM), (.080, .066, TRIM), (.081, .070, RIM), (.070, .096, RIM), (.050, .104, RIM), (.046, .108, TRIM), (.050, .118, RIM)], 30),
             vents(.050, .118, .166, 10, .58, RIM, .72),
             spin([(.050, .166, None), (.044, .176, RIM), (.050, .184, RIM), (.064, .190, CHROME), (.070, .198, CHROME), (.066, .206, CHROME), (-.062, .203, TRIM), (-.062, 0, TRIM)], 30)]
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts):
    cabin(parts, SEAT_AT, [math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6], .30, .900, .64, shelf=(-1.28, .910, .30))
    parts += looking_glass(.205, 1.225, (0, 1.285))


def traffic(level):
    if level == "far":
        stations = [REAR, -2.09, -1.90, -1.62, -1.46, -1.30, -1.16, -.95, -.30, .16, .34, .50, .70, .88, 1.0, 1.40, 1.70, 1.88, 1.965, FRONT]
    else:
        stations = [REAR, -2.05, -1.60, -1.40, -1.14, -.30, .20, .42, .85, 1.45, 1.86, FRONT]
    parts, hull = CAR.light(level, stations)
    parts.append(decal(hull, FROM_FRONT, [p[:2] for p in PANEL], TRIM, .004))
    parts.append(decal(hull, FROM_BACK, box_of(-.306, .306, .534, .698), TRIM, .004))
    right = [decal(hull, FROM_FRONT, LAMP_EDGE, LAMP, .008), decal(hull, CORNER_F, TURN, AMBER, .005), decal(hull, FROM_BACK, box_of(.311, .651, .533, .612), TAIL, .005),
             decal(hull, FROM_BACK, box_of(.311, .457, .612, .706), REFLECTOR, .005), decal(hull, FROM_BACK, box_of(.457, .651, .612, .706), AMBER, .005)]
    if level == "far":
        right += [decal(hull, SIDE_R, [(b, .713), (a, .713), (a, .731), (b, .731)], TRIM, .004) for a, b in ((1.40, -.40), (-.40, -1.96))]
        right += [decal(hull, SIDE_R, [(-1.150, .800), (-1.404, .800), (-1.492, .880), (-1.234, .876)], TRIM, .004)]
        parts.append(decal(hull, FROM_FRONT, [p[:2] for p in SHIELD if abs(p[1] - .59) > .01], PLASTIC, .009))
    parts += both(right)
    parts += [box((s * .815, .470, .955), (.150, .060, .110), TRIM) for s in SIDES] if level == "far" else []
    return parts + [bumper(True, level), bumper(False, level), box((0, 2.124, .372), (.50, .012, .106), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += door_mirror((.815, .470, .955), (.160, .062, .112), TRIM, (.705, .480, .905), bevel=.012)
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("saab99", AXLE, RADIUS, .166, TRACK, .205, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False), build)
