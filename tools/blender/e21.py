"""Compact German two-door saloon of 1975, in the version with four lamps. Run as in carkit.py.

Traced from side, front, rear and three-quarter photos. What makes the shape: a nose that leans forward over a black grille with two
upright chrome frames in the middle, a bonnet with a raised middle that widens towards the screen and closes along the crease
in the flank, that crease from the flashers to the tail lamps, a rear side window with a kink at its foot, and a flat boot with an upright tail.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, TRACK, RADIUS = 1.2815, .702, .287
SEAT_AT = (.339, -.133, .438)
FRONT, REAR = 1.992, -2.236
PLATE_TEXT = "294 DNT 75"
CENTRE = Curve((REAR, .878), (-2.228, .890), (-2.21, .900), (-2.18, .910), (-2.08, .930), (-1.95, .951), (-1.80, .969), (-1.70, .980), (-1.66, .988), (-1.614, 1.012), (-1.488, 1.112),
               (-1.362, 1.216), (-1.262, 1.300), (-1.21, 1.334), (-1.15, 1.352), (-.98, 1.377), (-.68, 1.394), (-.33, 1.396), (.013, 1.388), (.19, 1.376), (.30, 1.354),
               (.38, 1.335), (.60, .945), (.78, .936), (.92, .928), (1.0, .922), (1.25, .908), (1.50, .887), (1.70, .861), (1.85, .835),
               (1.93, .815), (1.97, .802), (FRONT, .790))
WIDTH = Curve((REAR, .742), (-2.10, .752), (-1.95, .766), (-1.62, .788), (-1.26, .800), (-.60, .803), (.30, .803), (1.0, .799), (1.4, .789), (1.70, .770), (1.90, .753), (FRONT, .745))
CREASE = Curve((REAR, .820), (-1.78, .814), (-1.28, .804), (-.79, .796), (-.41, .788), (-.04, .777), (.70, .762), (.96, .749), (1.34, .738), (1.72, .715), (1.86, .711), (FRONT, .708))
STRIP = Curve((-1.02, .546), (0, .530), (1.0, .517))
# The black part of the sill, which rises to the rear.
SILL = Curve((REAR, .372), (-1.66, .352), (-.92, .344), (.90, .306), (1.60, .306), (FRONT, .306))


def w(inward, tail=0.0, nose=0.0):
    return lambda y: WIDTH(y) - inward - tail * smooth(-1.3, REAR, y) - nose * smooth(.75, 1.45, y)


def fold(d):
    return lambda y: CREASE(y) + d


BOTTOM = Curve((REAR, .372), (-1.70, .366), (-1.60, .215), (1.52, .205), (1.62, .322), (FRONT, .322))
LINES = [Line(BOTTOM, w(.120), 1), Line(lambda y: BOTTOM(y) + .012, w(.082), 1, fine=True), Line(lambda y: max(SILL(y), BOTTOM(y) + .024), w(.054), 1),
         Line(lambda y: max(SILL(y), BOTTOM(y) + .024) + .012, w(.047), 2, fine=True), Line(.430, w(.024), 2), Line(.520, w(.011), 2), Line(.620, w(.004), 3), Line(fold(-.012), w(.0015), 1),
         Line(fold(-.003), w(.0045), 1, True, True), Line(fold(.0), w(0), 1, True), Line(fold(.030), w(.010, 0, .008), 2), Line(fold(.070), w(.026, 0, .018), 2),
         Line(lambda y: CREASE(y) * .4 + .575, w(.044, .004, .026), 1, fine=True), Line(lambda y: CREASE(y) * .2 + .755, w(.064, .012, .026), 1, True), Line(lambda y: CREASE(y) * .1 + .848, w(.074, .012, .026), 2),
         Line(1.02, w(.110, .012, .024), 2), Line(1.12, w(.150, .012, .022), 2), Line(1.22, w(.191, .012, .020), 2), Line(1.33, w(.240, .012, .018), 1)]


def top(x, y):
    a = abs(x)
    bow = float(np.interp(y, [-1.95, -1.68, -1.20, -1.0], [0, -.30, -.30, 0]))
    z = CENTRE(y + bow * x * x)
    hood, boot = smooth(.45, .60, y), smooth(-1.62, -1.80, y)
    # Bonnet: a raised middle between two folds that spread towards the screen, over a nearly flat lid.
    ridge = .108 + .042 * smooth(FRONT, .95, y)
    lid = .015 * smooth(ridge, ridge + .032, a) + .026 * x * x + .030 * smooth(1.75, FRONT, y) * x * x
    return z - (1 - max(hood, boot)) * .058 * x * x - hood * lid - boot * (.026 * x * x + .016 * smooth(.50, .72, a))


# The screen and the rear edge of the bonnet, measured in a side view and two quarter photos.
GLASS_AT = Windscreen((.537, .263, 1.328, .033, .015), (.708, .668, .905, .110, .030), (.655, .716, .905, .105, .020), ((.734, .900), (.566, 1.325)), .028, (.050, .045))


def gap(a):
    """Height of the lower edge of the bonnet, `a` metres from the middle: it rises over the two frames."""
    return .743 - .038 * a * a + .021 * (1 - smooth(.090, .135, a))


def corner(y):
    return .055 + .055 * smooth(.75, 1.05, y) - .075 * smooth(1.55, FRONT, y) - .008 * smooth(-1.55, -1.85, y)


def warp(x, y, z):
    f, b = smooth(1.60, FRONT, y), smooth(-1.98, REAR, y)
    a = abs(x)
    # The face lies well behind the edge of the bonnet and leans back; the apron comes forward again.
    g = gap(a)
    y -= f * (.20 * x * x + .030 * (a / .75) ** 14 + .045 * smooth(g + .002, g - .020, z) + .26 * max(g - z, 0) - .42 * max(.545 - z, 0) + .80 * max(.39 - z, 0))
    y += b * (.075 * x * x + .040 * (a / .74) ** 12 + .16 * max(z - .66, 0) + .28 * max(z - .82, 0) + .32 * max(.58 - z, 0))
    return x, y, z


STATIONS = [*np.linspace(REAR, -2.10, 12), *np.linspace(-2.04, -1.74, 6), *np.linspace(-1.70, -1.10, 24), *np.linspace(-1.0, .05, 14), *np.linspace(.10, 1.02, 28), *np.linspace(1.08, 1.64, 11),
            *np.linspace(1.70, FRONT, 17)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .06, .12, .19, .28, .38, .48, .58, .66, .71, .74, .765, .79, .815, .84, .865, .90, 1], warp, .020, .022, screen=GLASS_AT)

ARCH_F = smooth_line([(1.606, .20), (1.602, .322), (1.566, .446), (1.487, .568), (1.385, .634), (1.275, .652), (1.156, .637), (1.040, .568), (.966, .455), (.912, .315), (.898, .20)], 3)
ARCH_B = smooth_line([(-.925, .20), (-.938, .347), (-.985, .474), (-1.058, .581), (-1.160, .634), (-1.270, .650), (-1.385, .638), (-1.510, .579), (-1.600, .468), (-1.650, .362), (-1.662, .20)], 3)
DOOR_GLASS = [(.590, .911, .018), (.222, 1.292, .045), (.10, 1.302, .3), (-.360, 1.306, .012), (-.346, .926, .012)]
REAR_GLASS = [(-.440, .932, .012), (-.452, 1.306, .012), (-.880, 1.306, .10), (-1.005, 1.256, .07), (-1.160, 1.085, .08), (-1.162, 1.015, .05), (-1.105, .950, .035)]
SCREEN = GLASS_AT.outline()
BACKLIGHT = mirror_x([(0, 1.328, .5), (.28, 1.325, .3), (.490, 1.306, .050), (.648, .972, .030), (.34, .980, .3), (0, .986, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [DOOR_GLASS, REAR_GLASS], SCREEN, BACKLIGHT, (-1.52, .74, .27, (-.82, .60)), .45, None, (.018, .028, .026), (None, .010, .013), .02, .05, (.010, .052), foot=.325)
CORNER_F = Frame((.80, 1.95, 0), (-1, 1, 0), (-1, -1, 0))
CORNER_B = Frame((.80, -2.40, 0), (1, 1, 0), (-1, 1, 0))
KIDNEY = [(.004, .536, .018), (.050, .533, .3), (.090, .541, .026), (.100, .640, .3), (.105, .738, .026), (.060, .757, .3), (.004, .752, .016)]
OPENING = [(.012, .556, .010), (.050, .552, .3), (.075, .558, .014), (.084, .640, .3), (.089, .724, .014), (.055, .732, .3), (.012, .729, .010)]
LAMPS = (.549, .377)
RED = [(-.152, .682), (.050, .682), (.052, .804), (-.152, .804)]


def shell(parts, panes):
    black = [(TRIM, lambda c, n, z: z < SILL(c.y) + .004 and -1.66 < c.y < 1.60),
             (TRIM, lambda c, n, z: c.y > 1.70 and .535 < c.z < gap(abs(c.x)) + .001 and abs(c.x) < .725 and (n.y > .5 or n.z < -.35))]
    skin = CAR.shell(parts, panes, dark=black)
    right = []
    # Bright frames of the door and of the rear side window, whose foot kinks forward.
    door = smooth_line([(.640, .896), (.600, .930), (.236, 1.309), (.12, 1.320), (-.376, 1.324)], 4)
    rear = smooth_line([(-.437, 1.324), (-.885, 1.324), (-1.018, 1.270), (-1.178, 1.092), (-1.183, 1.012), (-1.118, .936)], 4)
    right += [ribbon(skin, SIDE_R, p, .015, CHROME, .003, step=.02, crown=.004) for p in (eaves(COACH, door, .042), rear, [(-.377, 1.330), (-.363, .912)], [(-.436, 1.330), (-.424, .918)])]
    right.append(ribbon(skin, SIDE_R, [(.640, .897), (.24, .907), (-.361, .914)], .013, CHROME, .003, step=.03, crown=.004))
    right.append(ribbon(skin, SIDE_R, [(-.424, .919), (-.80, .928), (-1.118, .936)], .013, CHROME, .003, step=.03, crown=.004))
    right += lines(skin, SIDE_R, [(-.4065, 1.332), (-.400, 1.12), (-.394, .930), (-.412, .869), (-.424, .783), (-.432, .56), (-.435, .345)])
    # Gutter from the foot of the windscreen over the roof to the foot of the rear side window.
    rail_ = [*COACH.post(.026, .06, .94, 6), (.170, 1.338), (-.30, 1.346), (-.780, 1.346), (-.960, 1.332), (-1.075, 1.268), (-1.212, 1.110), (-1.222, 1.010), (-1.175, .938)]
    path = eaves(COACH, smooth_line(rail_, 6), .026)
    right += [ribbon(skin, SIDE_R, path, .013, TRIM, .004, step=.018, crown=.005), ribbon(skin, SIDE_R, path, .0045, CHROME, .0085, step=.018, crown=.002)]
    # Doors, and the shut line of the bonnet, which runs along the crease to the flashers.
    right += lines(skin, SIDE_R, [(.640, .897), (.690, .815), (.706, .743), (.700, .56), (.684, .312)], [(.684, .309), (-.435, .336)])
    right.append(ribbon(skin, SIDE_R, [(y, CREASE(y) - .002) for y in np.linspace(.706, 1.800, 24)], .008, TRIM, .0012, step=.02))
    right.append(ribbon(skin, SIDE_R, [(y, CREASE(y) - .0025) for y in np.linspace(.700, -2.10, 50)], .0036, TRIM, .0012, step=.03))
    # Rubber strip with a bright edge between the wheels.
    for a, b in ((.988, .712), (.700, -.424), (-.438, -.994)):
        path = [(y, STRIP(y)) for y in np.linspace(a, b, 5)]
        right += [strip(skin, SIDE_R, path, .036, .011, TRIM, .10), ribbon(skin, SIDE_R, [(y, z + .015) for y, z in path], .006, CHROME, .0112, step=.10, crown=.002)]
    # Handles: a black flap in a cup that narrows downwards.
    cup = rounded([(-.348, .796), (-.222, .796), (-.200, .856), (-.368, .856)], .010)
    at, nor = SIDE_R.shoot(skin, (-.284, .840))[:2]
    right += [patch("cup", skin, SIDE_R, cup, TRIM, .0015, .03), box(at + nor * .012, (.022, .160, .026), TRIM, .008, 3), box(at + nor * .0235, (.003, .120, .005), CHROME, .001, 1),
              lock(skin, -.341, .749)]
    parts += both(right)
    parts.append(ribbon(skin, SIDE_R, rounded([(-1.826, .667), (-1.654, .663), (-1.653, .798), (-1.825, .801)], .022), .0045, TRIM, .0012, True))
    # Rear edge of the bonnet, the air inlets behind it, and the boot lid.
    parts.append(seam(skin, FROM_TOP, GLASS_AT.across(1, .655), n=0))
    parts += both([ribbon(skin, FROM_TOP, [(x, GLASS_AT.y(2, x) + .018), (x, GLASS_AT.y(2, x) + .072)], .008, TIRE, .0015, step=.03) for x in np.linspace(.20, .50, 15)])
    lid = [(.652, -1.60), (.656, -1.80), (.655, -2.13)]
    parts += both(lines(skin, FROM_TOP, lid) + lines(skin, FROM_BACK, [(.655, .910), (.655, .812)]))
    parts.append(seam(skin, FROM_TOP, [(-.652, -1.600), (-.33, -1.665), (0, -1.690), (.33, -1.665), (.652, -1.600)]))
    parts += wiper(skin, ((.010, .955, .42, .990), (-.560, .935, -.10, .995)), size=.0058)
    return skin


def face(parts, skin):
    ahead, around = on(skin, FROM_FRONT), on(skin, CORNER_F)
    right = []
    for z in np.arange(.5555, .730, .0137):
        # The slats end at the lamps.
        spans = [.095]
        for x in sorted(LAMPS):
            h = math.sqrt(max(.081 ** 2 - (z - .633) ** 2, 0))
            spans += [x - h, x + h] if h else []
        spans.append(.684)
        for u0, u1 in zip(spans[::2], spans[1::2]):
            if u1 - u0 > .004:
                right.append(strip(skin, FROM_FRONT, [(x, z) for x in np.linspace(u0, u1, max(3, int((u1 - u0) / .05)))], .0052, .012, TRIM, .1))
    for x in (.205, .280):
        right.append(strip(skin, FROM_FRONT, [(x, z) for z in np.linspace(.550, .724, 4)], .004, .010, TRIM, .1))
    # Lamps that stand upright in the leaning grille, each in a black tube.
    for x in LAMPS:
        at = ahead(x, .633, 0) + Vector((0, .022, 0))
        right += round_lamp(at, .0635, bulge=.014, flutes=13, rim=.0095)
        right.append(turned([(-.060, .079), (-.004, .079), (-.001, .074), (-.012, .071)], 32, TRIM, at, (0, 1, 0)))
    # Flashers around the corner, leaning with the face.
    lens = [(-.163, .546), (-.024, .546), (.002, .702), (-.091, .702)]
    right.append(area(around, [(-.170, .541), (-.018, .541), (.008, .707), (-.095, .707)], TRIM, .002, 26, 6))
    right.append(quad_lens(lambda u, v, d: around(u, v, d + .004), lens, AMBER, .008, 14, 6, 12))
    parts += both(right)
    # The two upright frames in the middle, pinched together at top and bottom.
    lean = lambda k: lambda p: 1.990 + k - .25 * (.757 - p.y)
    outer, inner = rounded(KIDNEY, .01, 6), rounded(OPENING, .01, 6)
    new = [ring(outer, inner, CHROME, [(0, 1.90), (0, lean(-.010)), (.18, lean(-.002)), (.55, lean(0)), (.88, lean(-.003)), (1, lean(-.010)), (1, lean(-.045))])]
    new.append(sheet([[Vector((x, lean(-.040)(Vector((x, z))), z)) for z in (.548, .640, .738)] for x in (.006, .050, .095)], TRIM, (0, -1, 0)))
    for x in np.linspace(.0215, .0775, 6):
        new.append(tube([Vector((x + .10 * (x - .012) * (z - .64), lean(-.022)(Vector((x, z))), z)) for z in (.553, .640, .732)], .0032, TRIM, 6))
    parts += both(new)
    # The roundel on the nose, the model's number in the grille, and a thin bright line under it.
    parts += badges.roundel(badges.spot(skin, FROM_TOP, (0, 1.900)), .039)
    parts.append(badges.word(badges.Place(ahead(-.197, .652, .010), (0, 1, -.25)), "320", .026, CHROME, .082, z1=.005, slant=.12))
    parts.append(ribbon(skin, FROM_FRONT, [(x, .5395) for x in np.linspace(-.70, .70, 25)], .006, RIM, .004, step=.05, crown=.002))
    # Apron with two air slots on either side of the plate, and a black lip.
    slots = [rounded([(.205, .388), (.574, .388), (.588, .414), (.205, .414)], .004), rounded([(.205, .349), (.558, .349), (.570, .372), (.205, .372)], .004)]
    parts += both([patch("slot", skin, FROM_FRONT, s, TRIM, .0015, .05) for s in slots])
    lip_ = []
    for x in np.linspace(-.725, .725, 31):
        y = 1.880 - .20 * x * x - .045 * (abs(x) / .75) ** 14
        low = .240 + .040 * (abs(x) / .72) ** 4
        lip_.append([Vector((x, y - .060, .335)), Vector((x, y + .002, .326)), Vector((x, y + .004, .300)), Vector((x, y - .012, low + .008)), Vector((x, y - .024, low)), Vector((x, y - .070, low + .010))])
    parts.append(sheet(lip_, TRIM, (0, -1, 0)))


def rear(parts, skin):
    back, around = on(skin, FROM_BACK), on(skin, CORNER_B)
    # Ribbed black panel between the lamps, with the lock.
    parts.append(patch("panel", skin, FROM_BACK, rounded([(-.322, .681), (.322, .681), (.322, .805), (-.322, .805)], .004), SATIN, .002, .05))
    for z in np.linspace(.690, .797, 12):
        parts.append(strip(skin, FROM_BACK, [(x, z) for x in np.linspace(-.318, .318, 9)], .0050, .005, SATIN, .1))
    at, nor, _ = FROM_BACK.shoot(skin, (0, .776))
    parts += [turned([(-.002, .016), (.008, .016), (.010, .012), (.007, .008), (.007, 0)], 18, CHROME, at, nor)]
    parts += badges.roundel(badges.spot(skin, FROM_BACK, (0, .862)), .038)
    parts += badges.shadowed(badges.spot(skin, FROM_BACK, (.560, .866), True), "320", .028, .088, slant=.12)
    # Lamps: clear, red with a reflector, amber around the corner.
    right = [area(around, [(-.208, .678), (.196, .678), (.202, .808), (-.208, .808)], TRIM, .002, 34, 6)]
    for u0, u1, v1, m, f in ((-.203, -.156, 0, REFLECTOR, 5), (-.152, -.055, 0, TAIL, 9), (-.053, .048, 0, TAIL, 9), (.052, .188, .006, AMBER, 11)):
        right.append(quad_lens(lambda u, v, d: around(u, v, d + .004), [(u0, .682), (u1, .682), (u1 + v1, .804), (u0, .804)], m, .008, f, 6, 12))
    parts += both(right)
    parts += number_plate(Vector((0, -2.246, .436)), True, TRIM, PLATE, (.470, .105), label=PLATE_TEXT)
    parts += [box((x, -2.262, .494), (.060, .040, .018), PLASTIC, .005, 2) for x in (-.13, .13)]
    parts.append(turned([(-.36, .050), (-.02, .058), (0, .054), (.002, .040), (0, .024)], 20, RIM, (-.500, -2.10, .325), (0, -1, 0)))
    parts.append(tube([(-.500, -2.05, .325), (-.500, -2.215, .322)], .024, CHROME, 14))
    parts.append(turned([(0, .020), (.002, 0)], 14, CABIN, (-.500, -2.216, .322), (0, -1, 0)))
    parts.append(box((0, -1.90, .350), (1.10, .24, .05), TRIM, .012, 1))


def bumper(front, level=None):
    """A chrome beam with a broad rubber strip, drawn around the corners to the wheel arches."""
    s, z = (1, .481) if front else (-1, .533)
    if front:
        half = [(.794, 1.590), (.794, 1.720), (.784, 1.830), (.760, 1.900), (.704, 1.948), (.600, 1.980), (.360, 2.010), (0, 2.024)]
    else:
        half = [(.803, -1.590), (.803, -1.900), (.792, -2.090), (.766, -2.185), (.706, -2.248), (.600, -2.284), (.360, -2.314), (0, -2.326)]
    prof = [(z + .046, .090), (z + .048, .040), (z + .044, .014), (z + .036, .006), (z + .020, .004), (z - .018, .004), (z - .026, .008), (z - .042, .022), (z - .048, .046), (z - .046, .090)]
    strip_ = [(z + .034, .012), (z + .034, -.004), (z + .028, -.010), (z + .016, -.011), (z + .004, -.007), (z - .008, -.011), (z - .015, -.009), (z - .018, -.002), (z - .018, .012)]
    if level:
        half = [half[i] for i in ((0, 2, 3, 4, 7) if level == "far" else (0, 3, 4, 7))]
        prof = [prof[i] for i in (0, 1, 3, 7, 9)]
    path = plan(half, 0 if level else 4)
    out = [wrap(path, prof, CHROME)]
    if level:
        out.append(sheet([[Vector((p.x * 1.006, p.y + s * .010, h)) for h in (z - .018, z + .034)] for p in path], TRIM, (0, -s, 0)))
        return out
    return out + [wrap(path, strip_, TRIM)]


def bumpers(parts):
    for front in (True, False):
        parts += bumper(front)
    parts += number_plate(Vector((0, 1.952, .404)), False, TRIM, PLATE, (.450, .104), label=PLATE_TEXT)
    parts += [box((x, 1.920, .404), (.030, .060, .090), TRIM, .004, 1) for x in (-.16, .16)]


def wheel():
    """Steel wheel with eight slots around a dished middle, and a plain cap."""
    t = .088
    tire = [(.068, .178), (.080, .194), (t, .214), (t, .238), (.083, .260), (.072, .276), (.056, .284), (.032, RADIUS), (.029, .279), (.024, .279), (.021, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.074, 0, None), (.074, .020, CHROME), (.069, .028, CHROME), (.056, .031, TRIM), (.056, .052, RIM), (.060, .060, RIM), (.061, .078, RIM), (.052, .096, RIM)], 32),
             vents(.052, .096, .142, 8, .60, RIM, .62),
             spin([(.052, .142, None), (.060, .149, RIM), (.066, .160, RIM), (.074, .166, RIM), (.079, .174, RIM), (.076, .180, RIM), (.062, .180, RIM), (-.066, .176, TRIM), (-.066, 0, TRIM)], 32)]
    parts += [spin([(.066, 0, None), (.065, .007, CHROME), (.055, .009, CHROME)], 6, (.042 * math.cos(a), .042 * math.sin(a))) for a in np.linspace(0, math.tau, 4, False)]
    parts += badges.roundel(badges.Place((.0745, 0, 0), (1, 0, 0)), .0195, .001, False)
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts):
    cabin(parts, SEAT_AT, [-math.pi / 2, .16, math.pi - .16], .30, .880, .63, shelf=(-1.36, .915, .40), pod=.225, pleats=5)
    CAR.beside_wheels(parts)
    parts += looking_glass(.145, 1.225, (0, 1.315))


def traffic(level):
    if level == "far":
        stations = [REAR, -2.18, -1.95, -1.64, -1.28, -1.14, -.50, .20, .34, .56, .82, .95, 1.30, 1.66, 1.86, FRONT]
    else:
        stations = [REAR, -2.14, -1.64, -1.20, -.8, .20, .38, .84, 1.45, 1.80, FRONT]
    CAR.sill = .36
    parts, hull = CAR.light(level, stations)
    face_ = [(-.690, .540), (.690, .540), (.690, .712), (-.690, .712)]
    right = [decal(hull, CORNER_F, [(-.165, .546), (-.022, .546), (.004, .704), (-.093, .704)], AMBER, .006), decal(hull, CORNER_B, RED, TAIL, .006),
             decal(hull, CORNER_B, [(.050, .682), (.190, .682), (.196, .804), (.052, .804)], AMBER, .006), decal(hull, CORNER_B, [(-.203, .682), (-.156, .682), (-.156, .804), (-.203, .804)], REFLECTOR, .006)]
    n = 9 if level == "far" else 5
    for x in LAMPS:
        right.append(turned([(0, .072), (.012, .050), (.014, 0)], n, LAMP, (x, FRONT - .20 * x * x - .045 - .26 * .10 + .014, .633), (0, 1, 0)))
    if level == "far":
        right += [decal(hull, SIDE_R, [(.99, STRIP(.99) - .018), (-.99, STRIP(-.99) - .018), (-.99, STRIP(-.99) + .018), (.99, STRIP(.99) + .018)], TRIM, .005),
                  decal(hull, SIDE_R, [(1.79, CREASE(1.79) - .006), (.70, CREASE(.7) - .006), (.70, CREASE(.7) + .004), (1.79, CREASE(1.79) + .004)], TRIM, .004)]
    lean = lambda z: 1.990 - .25 * (.757 - z)
    out, inn = rounded(KIDNEY, .01, 1), rounded(OPENING, .01, 1)
    right += [sheet([[Vector((p[0], lean(p[1]) - d, p[1])) for p in q + q[:1]] for q, d in ((out, .05), (out, 0), (inn, 0))], CHROME, (0, -1, 0)),
              sheet([[Vector((x, lean(z) - .012, z)) for z in (.550, .735)] for x in (.008, .088)], TRIM, (0, -1, 0))]
    parts += both(right)
    parts += [decal(hull, FROM_FRONT, face_, TRIM, .005), decal(hull, FROM_BACK, [(-.322, .682), (.322, .682), (.322, .804), (-.322, .804)], TRIM, .006),
              decal(hull, FROM_FRONT, [(-.57, .350), (.57, .350), (.58, .414), (-.58, .414)], TRIM, .006)]
    for front in (True, False):
        parts += bumper(front, level)
    parts += [box((0, 1.935, .404), (.45, .012, .104), TRIM), box((0, -2.255, .436), (.47, .012, .105), TRIM), box((0, 1.785, .290), (1.24, .05, .080), TRIM)]
    if level == "far":
        parts.append(box((-.800, .560, 1.000), (.150, .080, .105), TRIM))
    return parts


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += door_mirror((.800, .560, 1.000), (.160, .085, .105), TRIM, (.690, .560, .965), bevel=.024, sides=(-1,))
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("e21", AXLE, RADIUS, .175, TRACK, .180, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False), build)
