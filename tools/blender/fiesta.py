"""Ford Fiesta 1.1 L of 1980, the first series. Run as in carkit.py.

Measured in nine photos at once (both sides, straight from behind, and all four quarters). What makes the shape: a short wedge of a bonnet with two folds
at its front edge and two raised lines, square lamps with their indicators in one band with a grille of five broad slats, a flat windscreen in black
rubber, a sharp fold along the side with a second one above it, a long quarter window, a sloping tailgate with an overhanging lip,
upright tail lamps, and chrome bumpers with a black band.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, TRACK, RADIUS = 1.143, .664, .262
SEAT_AT = (.322, -.078, .431)
FRONT, REAR = 1.7475, -1.797
PLATE_TEXT = "291 DPH 75"
# Four lines across the car: the outer edges of the seals of both screens, at the middle of the car. The stations bend with them (see `swept`).
HEAD, FOOT, CROWN, SHELF = .225, .806, -1.222, -1.712
NOSE, STERN = 1.36, -1.52    # from here on the stations are swept back (or forward) towards the ends
ROOF = Curve((CROWN, 1.288), (-1.195, 1.300), (-1.165, 1.3125), (-1.131, 1.3250), (-1.105, 1.3370), (-1.08, 1.3455), (-1.05, 1.3515), (-1.0, 1.3560), (-.90, 1.3605), (-.71, 1.3640), (-.57, 1.3650), (-.44, 1.3655), (-.30, 1.3650), (-.17, 1.3625),
             (-.05, 1.3565), (.02, 1.351), (.087, 1.3435), (.150, 1.333), (.190, 1.322), (HEAD, 1.304))
HOOD = Curve((.70, .934), (.80, .9245), (.90, .9135), (1.0, .9025), (1.1, .8915), (1.2, .8800), (1.3, .8680), (1.4, .8555), (1.5, .8425), (1.6, .8280), (1.68, .8125), (1.7125, .8050), (1.7165, .8032), (1.7195, .8003), (1.732, .7885), (FRONT, .7725))
BOOT = Curve((REAR, .826), (-1.782, .840), (-1.75, .8665), (SHELF, .899), (-1.65, .945))
# Half width at the sharp fold along the side, and its height; the same for the fold above it.
WIDTH = Curve((-1.80, .705), (-1.75, .711), (-1.7, .719), (-1.6, .731), (-1.5, .741), (-1.4, .750), (-1.2, .762), (-1.0, .769), (-.8, .7745), (-.5, .779), (-.2, .782), (.2, .782), (.66, .778), (.9, .768), (1.1, .760), (1.3, .752),
              (1.4, .747), (1.5, .741), (1.58, .7345), (1.62, .7285), (1.645, .7225), (1.662, .7145), (1.674, .7045), (1.684, .693))    # turns around the corner of the nose
FOLD = Curve((REAR, .656), (-.8, .658), (0, .656), (1.2, .649), (FRONT, .643))
UPPER = Curve((-1.80, .694), (-1.7, .707), (-1.6, .7205), (-1.5, .728), (-1.4, .733), (-1.2, .7425), (-1.0, .749), (-.8, .7530), (-.5, .7605), (0, .7635), (.65, .761), (.9, .7545), (1.1, .7465), (1.3, .7335), (1.4, .7248), (1.5, .7160),
              (1.58, .7088), (1.63, .7040), (1.655, .7005), (1.675, .6955), (1.690, .6885), (1.74, .660))
SECOND = Curve((REAR, .6965), (-1.4, .699), (-.5, .704), (.2, .703), (.7, .697), (1.0, .690), (1.2, .684), (1.4, .677), (1.6, .669), (FRONT, .664))
SHOULDER = Curve((-1.80, .658), (-1.7, .667), (-1.6, .673), (-1.44, .6805), (-1.0, .6855), (-.5, .6885), (.65, .6885), (.9, .682), (1.74, .612))    # at the foot of the windows
BOTTOM = Curve((REAR, .328), (-1.55, .334), (-1.44, .330), (-1.36, .246), (1.38, .246), (1.46, .270), (FRONT, .272))
SILL = Curve((REAR, .352), (-1.55, .356), (-1.44, .350), (-1.36, .302), (1.38, .302), (1.46, .300), (FRONT, .300))    # black below it between the wheels
# How far the flank lies inside the sharp fold below it, and inside the upper one above it.
BELOW = Curve((.24, .105), (.262, .080), (.300, .078), (.355, .0530), (.40, .0405), (.44, .0295), (.48, .0195), (.52, .0115), (.56, .005), (.60, .0005), (.63, -.0005), (.66, 0))
ABOVE = Curve((0, 0), (.04, .011), (.08, .024), (.12, .041), (.16, .059), (.186, .0725), (.22, .086))
FACE = Curve((.272, .130), (.288, .117), (.308, .1155), (.335, .124), (.36, .132), (.46, .080), (.50, .055), (.53, .030), (.56, .0205), (.60, .0185), (.713, .0065), (.760, .0008), (.80, 0))
STEP = Curve((.328, .064), (.352, .050), (.395, .022), (.46, .012), (.54, .006), (.586, .006), (.600, .027), (.66, .028), (.780, .022), (.790, .001), (.83, 0))


def true(curve):
    """Half width at a station for the line x(y) that a view from above shows: the ends of the skin are swept towards the middle of the car (see `ends`),
    and without this the line would bend where the sweep begins."""
    def x(y, z):
        w = curve(y, z)
        if y < STERN or y > NOSE:
            for _ in range(14):
                w = curve(ends(w, y, z), z)
        return w
    return x


LOW = true(lambda y, z: WIDTH(y) - BELOW(z))
HIGH = true(lambda y, z: UPPER(y) - ABOVE(z - SECOND(y)) * (1 - .55 * smooth(-1.30, -1.74, y) - .25 * smooth(1.30, 1.68, y)))    # more upright beside the lamps at both ends
WAIST = true(lambda y, z: SHOULDER(y))
BELT = .888


def side(z):
    """Half width beside the windows: a plane that leans in."""
    return lambda y: WAIST(y, BELT) - .334 * (z - BELT)


def rows():
    out = []
    for z, n, crease, fine in ((BOTTOM, 1, False, False), (lambda y: BOTTOM(y) + .016, 1, False, False), (SILL, 1, True, False), (Curve((REAR, .395), (-1.4, .355), (1.3, .355), (FRONT, .355)), 1, True, False),
                               (Curve((REAR, .476), (-1.4, .42), (1.3, .42), (FRONT, .476)), 1, False, False), (Curve((REAR, .53), (-1.4, .49), (1.3, .49), (FRONT, .53)), 1, False, True),
                               (Curve((REAR, .586), (-1.4, .56), (1.3, .56), (FRONT, .56)), 1, False, False), (Curve((REAR, .601), (-1.4, .61), (FRONT, .61)), 1, False, True), (lambda y: FOLD(y) - .006, 1, False, True)):
        out.append(Line(z, (lambda z: lambda y: LOW(y, at(z, y)))(z), n, crease, fine))
    out.append(Line(FOLD, lambda y: LOW(y, FOLD(y)), 1, True))
    out.append(Line(SECOND, lambda y: HIGH(y, SECOND(y)), 1, True, True))
    for z, n, fine in ((Curve((REAR, .7805), (-1.45, .74), (FRONT, .74)), 1, False), (Curve((REAR, .7905), (-1.45, .78), (FRONT, .78)), 1, True), (.822, 1, False), (.858, 1, True)):
        out.append(Line(z, (lambda z: lambda y: HIGH(y, at(z, y)))(z), n, False, fine))
    return out + [Line(BELT, side(BELT), 3), Line(1.08, side(1.08), 3), Line(1.24, side(1.24), 2), Line(1.40, side(1.40), 1)]


def swept(x, y):
    """How far the skin lies behind its station."""
    a = min(abs(x), .68) ** 2
    head, foot, crown, shelf = .200 * a, .370 * a, -.170 * a, .010 * a
    if y > FOOT:
        return foot * (1 - smooth(FOOT, 1.30, y))
    if y > HEAD:
        return head + (foot - head) * (y - HEAD) / (FOOT - HEAD)
    if y > CROWN:
        return head * smooth(-.35, HEAD, y) + crown * smooth(-.75, CROWN, y)
    if y > SHELF:
        return crown + (shelf - crown) * (y - CROWN) / (SHELF - CROWN)
    return shelf


def soft(t, r):
    """max(t, 0) with a rounded corner."""
    return 0 if t < -r else t if t > r else (t + r) ** 2 / (4 * r)


def lean(x, z):
    """How far the face lies behind the fold at the edge of the bonnet."""
    a = abs(x)
    return FACE(z) + .080 * a * a + .22 * soft(a - .625, .012) + .9 * soft(a - .650, .020) * smooth(.47, .40, z)


def tilt(x, z):
    """The same for the tail: an overhanging lip, lamps and number plate set back below it, and another ledge above the bumper."""
    a = abs(x)
    return STEP(z) * (1 - smooth(.664, .700, a) * smooth(.61, .70, z)) + .045 * a * a + .8 * soft(a - .690, .010) + 1.3 * soft(a - .630, .030) * smooth(.46, .34, z)


def ends(x, y, z):
    """Where a station lies once nose and tail are swept."""
    if y > NOSE:
        return y - (y - NOSE) / (FRONT - NOSE) * lean(x, z)
    return y + (STERN - y) / (STERN - REAR) * tilt(x, z) if y < STERN else y


def warp(x, y, z):
    return x, ends(x, y, z) - swept(x, y) * smooth(.77, .885, z), z


CREASE = Curve((.70, .248), (.90, .253), (1.1, .260), (1.3, .269), (1.5, .281), (1.70, .294))
JOINT = Curve((.60, .613), (.70, .626), (.80, .638), (.90, .647), (1.0, .653), (1.1, .6565), (1.2, .6585), (1.3, .6580), (1.4, .6555), (1.5, .6505), (1.6, .6450), (1.67, .6415))
FALL = Curve((.70, .049), (.80, .0445), (.90, .0375), (1.0, .0320), (1.1, .0285), (1.2, .0260), (1.3, .0245), (1.4, .0245), (1.5, .0275), (1.6, .0300), (1.7, .0310))    # from the middle to the joint with the wings


def bonnet(x, y):
    """Flat between its two raised lines, and sloping from there to the wings."""
    a, c = abs(x), CREASE(y)
    flat = .035 * a * a
    slope = (FALL(y) - .035 * .44) / (.66 - c)
    return HOOD(y) - flat - slope * soft(a - c, .008) - .40 * soft(a - .672, .012) * smooth(1.0, 1.3, y)


def crowned(x):
    a = abs(x)
    return .107 * a * a + 1.25 * max(a - .38, 0) ** 2


# How far the front edge of the roof has taken over from its crown: just as much as keeps the edge over the doors level up to the windscreen.
BROW = Curve((-.30, 0), (-.17, .02), (-.05, .12), (0, .187), (.087, .337), (.150, .514), (.190, .69), (HEAD, 1))


def top(x, y):
    a = x * x
    if y < SHELF:
        return BOOT(y) - .022 * a
    if y < CROWN:
        t = (y - SHELF) / (CROWN - SHELF)
        return .899 + (1.288 - .899) * t + .055 * t * (1 - t) * (.6 + .8 * t) - (.022 + .030 * t) * a
    if y <= HEAD:
        flat = max(smooth(-.98, CROWN, y), 0)
        front = BROW(y) if y > -.30 else 0
        return ROOF(y) - crowned(x) * (1 - flat) * (1 - front) - .052 * a * flat - .032 * a * front
    if y < FOOT:
        t = (y - FOOT) / (HEAD - FOOT)
        return .9265 + (1.304 - .9265) * t - (.072 + (.032 - .072) * t) * a
    foot = FOOT - swept(x, FOOT)
    return bonnet(x, y - swept(x, y)) + (.9265 - .072 * a - bonnet(x, foot)) * (1 - smooth(FOOT, .90, y))


CORNER = Curve((REAR, .020), (-1.70, .030), (-1.3, .034), (CROWN, .030), (-1.0, .026), (0, .026), (.12, .020), (HEAD, .015), (.40, .014), (FOOT, .014), (.88, .024), (1.0, .026), (1.2, .018), (1.4, .012), (FRONT, .010))


def across(y):
    """Columns of the top. On the bonnet some of them follow the raised line and the joint."""
    if y <= FOOT:
        return [0, .03, .06, .10, .15, .20, .26, .33, .42, .53, .66, .82, 1]
    x = COACH.flank(y)
    wide = x(COACH.edge(y, x)) - CORNER(y)
    c, j = CREASE(y), JOINT(y)
    return [0, *(max(1 - a / wide, .012 * (i + 1)) for i, a in enumerate((j + .006, j - .006, .60, .52, .42, c + .035, c + .008, c - .008, c - .035, .17, .08))), 1]


STATIONS = [*np.linspace(REAR, -1.755, 5), -1.735, SHELF, *np.linspace(-1.68, -1.25, 15), CROWN, -1.208, -1.19, -1.17, -1.15, -1.131, -1.11, -1.08, -1.04, *np.linspace(-.99, 0, 17), .05, .09, .125, .155, .18, .205, HEAD,
            *np.linspace(.262, .77, 14), FOOT, .825, .85, .875, .90, *np.linspace(.94, 1.36, 11), *np.linspace(1.40, 1.66, 9), 1.685, 1.704, 1.7125, 1.7148, 1.7170, 1.7195, 1.725, 1.732, 1.7395, FRONT]
COACH = Coach(STATIONS, rows(), top, CORNER, across, warp, .007, .008)
COACH.valley = "flat"
COACH.cols = {None: ([.2, .4, .6, .75, .85, .91, .94, .96, .98, 1], [.2, .4, .6, .75, .84, .88, .92, .955, .98, 1]), "far": ([.93, 1], [.85, .97, 1]), "tiny": ([.93, 1], [.93, 1])}

ARCH_F = smooth_line([(1.452, .20), (1.450, .30), (1.447, .35), (1.443, .405), (1.428, .455), (1.395, .505), (1.345, .548), (1.29, .573), (1.23, .585), (1.145, .589), (1.075, .578), (1.005, .553), (.94, .515), (.885, .465), (.842, .41),
                      (.815, .355), (.797, .318), (.785, .28), (.775, .20)], 3)
ARCH_B = smooth_line([(-.80, .20), (-.808, .28), (-.820, .335), (-.832, .375), (-.858, .43), (-.893, .485), (-.94, .53), (-1.005, .565), (-1.07, .580), (-1.15, .585), (-1.23, .573), (-1.30, .545), (-1.36, .505), (-1.405, .46), (-1.438, .415),
                      (-1.462, .355), (-1.475, .30), (-1.48, .20)], 3)
# The middle of the black seals.
DOOR = [(.532, .908, .012), (.121, 1.262, .030), (-.478, 1.274, .020), (-.444, .901, .012)]
QUARTER = [(-.512, .901, .012), (-.549, 1.272, .020), (-1.037, 1.264, .055), (-1.428, .950, .035), (-1.38, .930, .06), (-1.10, .912, .3)]
SIDE_GLASS = [DOOR, QUARTER]
SCREEN = mirror_x([(0, 1.294, .5), (.30, 1.291, .3), (.513, 1.2855, .050), (.642, .918, .055), (.35, .932, .3), (0, .940, .5)])
BACKLIGHT = mirror_x([(0, 1.279, .5), (.28, 1.2755, .3), (.462, 1.268, .045), (.572, .916, .060), (.30, .916, .3), (0, .916, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), SIDE_GLASS, SCREEN, BACKLIGHT, (-1.50, .70, .255, (-.76, .56)), .455, None, (.022, .026), (None, None), .02, .05, (.007, .034), foot=.325, rubber=(TIRE, TIRE))
LIP = [(0, .7085), (.20, .7080), (.449, .7045)]     # lower edge of the bonnet, over the grille
OPENING = LIP + [(.462, .716), (.468, .735), (.482, .7455), (.6300, .7440), (.6430, .7385), (.6565, .7245), (.6655, .705), (.6745, .6735), (.6775, .642), (.6755, .6105), (.6735, .556), (.463, .5630), (.460, .5740), (.30, .5830), (0, .5865)]
HEADLAMP = [(.4665, .6125), (.6725, .6105), (.6465, .7365), (.4740, .7265)]
FLASHER = [(.4655, .5640), (.6705, .5580), (.6720, .6065), (.4660, .6085)]
SLATS = 5
# Tail lamps are boxes that stand proud of the panel and turn around the corner: at each height the inner edge, the outer edge of the rear face and
# where the outer side meets the body, each as (x, y).
LAMP_AT = [(.587, (.6120, -1.7700), (.6780, -1.7600), (.6830, -1.7300)), (.594, (.6090, -1.7745), (.6920, -1.7665), (.6985, -1.7270)), (.606, (.6075, -1.7780), (.6970, -1.7720), (.7050, -1.7330)),
           (.654, (.6065, -1.7850), (.7030, -1.7835), (.7120, -1.7440)), (.720, (.6060, -1.7850), (.6960, -1.7830), (.7030, -1.7500)), (.778, (.6060, -1.7820), (.6885, -1.7790), (.6935, -1.7600))]
AMBER_TOP = .654
TAIL_LAMP = [(.6075, .588), (.6980, .588), (.6890, .778), (.6060, .778)]


def shell(parts, panes):
    dark = [(TRIM, lambda c, n, z: z < SILL(0) + .002 and abs(c.y) < 1.42), (TRIM, lambda c, n, z: c.y > 1.55 and z < .535 and c.z > .46), (TRIM, lambda c, n, z: c.y < -1.60 and .46 < c.z and z < .54)]

    def more(skin):
        return [pocket(skin, FROM_FRONT, mirror_x(OPENING), .048, TRIM, .05)]
    skin = CAR.shell(parts, panes, more, dark)
    # The recess of the lamps is painted on the outer side, where one looks into it.
    blacken(parts[0], lambda c, n, z: c.y > 1.60 and n.x * (1 if c.x > 0 else -1) < -.4 and abs(c.x) > .63 and .552 < c.z < .748, PAINT)
    # The painted fold along the side, with its fine dark line.
    right = [ribbon(skin, SIDE_R, [(y, FOLD(y) - .009) for y in np.linspace(1.640, -1.735, 60)], .0050, TRIM, .0012, step=.03)]
    # Doors, and the gutter above the side windows.
    front = [(.147, 1.291), (.215, 1.237), (.40, 1.075), (.560, .930), (.591, .890), (.606, .860), (.622, .820), (.635, .780), (.649, .720), (.656, .650), (.654, .560), (.645, .480), (.632, .400), (.617, .306)]
    rear = [(-.514, 1.284), (-.474, .905), (-.475, .890), (-.489, .860), (-.501, .820), (-.508, .780), (-.514, .700), (-.514, .600), (-.511, .480), (-.505, .400), (-.488, .306)]
    right += lines(skin, SIDE_R, front, rear, width=.0048)
    gutter = eaves(COACH, [(y, 1.295 - .0070 * smooth(-.30, -1.10, y)) for y in np.linspace(.150, -1.100, 40)], .004)
    right += [ribbon(skin, SIDE_R, gutter, .010, TIRE, .0016, step=.04), ribbon(skin, SIDE_R, eaves(COACH, [(y, z + .0065) for y, z in gutter], .0015), .0055, PAINT, .0040, step=.04, crown=.003)]
    # Bright strips under the windows; the one of the long quarter window turns up around its corner. The post of the vent window.
    right += [strip(skin, SIDE_R, line, .0085, .0065, RIM, .03) for line in ([(.566, .8975), (.10, .8935), (-.451, .8905)], smooth_line([(-.500, .8900), (-.80, .8945), (-1.10, .9040), (-1.32, .9170), (-1.398, .9270), (-1.436, .9430), (-1.449, .9600)], 4))]
    right.append(ribbon(skin, SIDE_R, [(.214, .902), (.176, 1.078), (.158, 1.235)], .021, TIRE, .0005, step=.05, crown=.004))
    right.append(ribbon(skin, SIDE_R, [(-1.090, 1.268), (-1.462, .966)], .0150, PAINT, .0002, step=.02, crown=.0016))
    right += handle(skin, -.362, .811)
    right.append(lock(skin, -.470, .779, .0125))
    right += joints(skin)
    # The raised lines of the bonnet.
    right.append(ribbon(skin, FROM_TOP, [(CREASE(y), y) for y in np.linspace(.93, 1.700, 24)], .022, PAINT, .0002, step=.03, crown=.0020))
    # Louvres before the windscreen.
    for x0, x1, n in ((.076, .240, 12), (.312, .432, 9)):
        for x in np.linspace(x0, x1, n):
            y = FOOT - .370 * x * x
            right.append(ribbon(skin, FROM_TOP, [(x + .008, y + .016 + .10 * x), (x - .006, .848 + .055 * min(x, .33))], .0052, TIRE, .0010, step=.1))
    # Indicator on the front wing.
    right.append(patch("turnbed", skin, SIDE_R, rounded(box_of(1.5135, 1.5645, .5655, .6045), .008), TRIM, .003, .03))
    side = on(skin, SIDE_R)
    right.append(quad_lens(lambda u, v, d: side(u, v, d + .004), box_of(1.516, 1.562, .568, .602), AMBER, .005, 0, 4, 6))
    parts += both(right)
    at_, nor, _ = FROM_TOP.shoot(skin, (0, .846))
    parts.append(turned([(-.002, .010), (.006, .009), (.010, .005), (.010, 0)], 10, TRIM, at_, nor))
    at_, nor, _ = FROM_TOP.shoot(skin, (.212, -1.112))
    parts.append(turned([(-.002, .010), (.008, .008), (.014, .004), (.014, 0)], 10, TRIM, at_, nor))
    # Black filler cap with its lock, on the left.
    at_, nor, _ = SIDE_L.shoot(skin, (-.667, .5655))
    parts += [turned([(-.003, .0455), (.0025, .0455), (.0035, .043)], 28, PAINT, at_, nor), turned([(.0005, .0435), (.0045, .041), (.0060, .034), (.0025, .031), (.0025, 0)], 28, TRIM, at_, nor),
              box(at_ + nor * .006, (.012, .016, .058), TRIM, .004, 2), turned([(.010, .0085), (.0135, .0075), (.0135, 0)], 12, CHROME, at_, nor)]
    parts += wipers(skin)
    return skin


def joints(skin):
    """Bonnet, scuttle panel and tailgate."""
    end = Vector((.644, .866))
    lid = [(0, .868), (.10, .870), (.180, .873), (.246, .880), (.274, .892), (.298, .897), (.41, .889), (.53, .879), tuple(end)]
    seams = [ribbon(skin, FROM_TOP, lid, .0042, TIRE, .0016, step=.014), ribbon(skin, FROM_TOP, [tuple(end), (.636, .747), (.643, .672), (.6425, .655)], .0040, TIRE, .0016, step=.014),
             ribbon(skin, FROM_TOP, [(.6425, .655), (.668, .625), (.684, .606)], .0036, TIRE, .0014, step=.012),
             ribbon(skin, FROM_TOP, [tuple(end), *((JOINT(y), y) for y in np.linspace(.90, 1.660, 25)), (.6415, 1.671), (.6385, 1.697)], .0050, TIRE, .0020, step=.012)]
    seams.append(ribbon(skin, FROM_FRONT, [(.6383, .7600), (.6390, .7520), (.6408, .7435)], .0046, TIRE, .0016, step=.006))
    down = [(.506, 1.259), (.536, 1.190), (.563, 1.119), (.587, 1.044), (.608, .968), (.625, .888), (.6335, .840), (.6340, .815), (.6260, .796)]
    corner = FROM_BACK.shoot(skin, down[0])[0]
    seams += [ribbon(skin, FROM_TOP, smooth_line([(0, -1.131), (.25, -1.131), (.42, -1.133), (.472, -1.143), (.495, -1.162), (corner.x, corner.y)], 4), .0050, TRIM, .0016, step=.012), seam(skin, FROM_BACK, down, .0055)]
    seams += [seam(skin, FROM_BACK, [(0, .5715), (.578, .5715), (.590, .5760), (.5955, .588)], .0055, n=0)]
    return seams


def handle(skin, y, z):
    """A bright bar over a hollow in the colour of the car."""
    at_, nor = SIDE_R.shoot(skin, (y, z))[:2]
    cup = rounded([(y - .070, z - .045), (y + .066, z - .045), (y + .074, z + .010), (y - .078, z + .010)], .012)
    tip = (0, .36, 0)     # the bar leans with the flank
    return [ribbon(skin, SIDE_R, cup, .005, PAINT, .0006, True, .02, .0022), patch("cup", skin, SIDE_R, rounded([(y - .058, z - .034), (y + .054, z - .034), (y + .060, z), (y - .064, z)], .012), TRIM, .0010, .03),
            box(at_ + nor * .0125, (.020, .146, .027), RIM, .006, 2, rot=tip), box(at_ + nor * .0232, (.003, .118, .009), CHROME, .001, 1, rot=tip)]


def wipers(skin):
    """Both turn before the foot of the windscreen and rest on the same side of the glass."""
    p, out = on(skin, FROM_FRONT), []
    for x, y, elbow, blade in ((.040, .822, .190, (.590, .390, .150)), (-.500, .742, -.340, (.060, -.140, -.375))):
        foot = FROM_TOP.shoot(skin, (x, y))[0]
        a, b, c = blade
        out += [turned([(-.004, .017), (.012, .016), (.021, .011), (.023, 0)], 12, TRIM, foot, (0, .25, 1)),
                tube([foot + Vector((0, 0, .017)), p(x + .05, .955, .024), p(elbow, .966, .030), p(b, .990, .026)], .0065, TRIM, 6),
                tube([p(a, .965, .011), p((a + b) / 2, .986, .017), p(b, .991, .019), p((b + c) / 2, .986, .017), p(c, .972, .012)], .0055, TRIM, 5)]
    return out


def face(parts, skin):
    ahead = lambda x, z, d: Vector((x, FRONT - FACE(z) - .080 * x * x + d, z))
    # Five broad slats that lean back, their lower edges in front.
    pitch = (.7080 - .5870) / SLATS
    xs = np.linspace(-.4560, .4560, 17)
    for i in range(SLATS):
        z = .5870 + pitch * i
        parts.append(sheet([[ahead(x, z + h - (.004 * x * x / .2 if i == SLATS - 1 and h > .012 else 0), d) for x in xs] for h, d in ((pitch - .0008, -.030), (pitch - .0014, -.0215), (.0085, -.0085), (.0055, -.0065), (.0030, -.0080), (.0022, -.030))], TRIM, (0, -1, 0)))
    # The lowest one reaches down behind the edge of the body, so that nobody looks onto the floor of the recess.
    parts.append(sheet([[ahead(x, z, -.0065) for x in xs] for z in (.5905, .5660)], TRIM, (0, -1, 0)))
    parts += badges.ford(badges.Place(ahead(0, .6225, -.0045), (0, 1, .10)), .114)
    # Square headlamps set back under the bonnet, with the indicator in the same frame below.
    plane = lambda x, z, d: Vector((x, 1.6950 - .055 * (abs(x) - .47) - .050 * (.73 - z) + d, z))

    def glass(x, z, d):
        """The outer edge of the lamp is bent."""
        t = min(max((z - .6105) / .126, 0), 1)
        return plane(x + .048 * t * (1 - t) * max((x - .4665) / .206, 0) ** 3, z, d - .010)
    right = square_lamp(glass, HEADLAMP, .010, .006, .010, .008, 24, RIM)
    right += [area(plane, [(.4645, .5585), (.6780, .5530), (.6560, .7405), (.4700, .7300)], TRIM, -.010, 6, 4), quad_lens(lambda u, v, d: plane(u, v, d - .008 + .20 * (.6085 - v)), FLASHER, AMBER, .006, 0, 8, 10)]
    parts += both(right)


def rear(parts, skin):
    back = on(skin, FROM_BACK)
    # Tail lamps: red above, amber below, with a reflector between them.
    def lens(z0, z1, material):
        edges = [Curve(*[(row[0], row[i][k]) for row in LAMP_AT]) for i in (1, 2, 3) for k in (0, 1)]
        levels = sorted({z0, z1, *(row[0] for row in LAMP_AT if z0 < row[0] < z1)})
        grid = []
        for z in levels:
            ix, iy, ax, ay, bx, by = [e(z) for e in edges]
            line = [(ix + .004, -1.735), (ix, iy + .003), (ix + .003, iy), *((ix + (ax - ix) * t, iy + (ay - iy) * t - .0015 * math.sin(math.pi * t)) for t in (.2, .4, .6, .8)), (ax - .002, ay), (ax + .0015, ay + .003), (bx, by), (bx - .012, by + .012)]
            grid.append([Vector((x, y, z)) for x, y in line])
        shut = lambda row: [Vector((.65, -1.735, row[0].z))] * len(row)
        o = sheet([shut(grid[0]), *grid, shut(grid[-1])], material, (0, 1, 0))
        finish(o, 25)
        return o
    lamp = [lens(.587, AMBER_TOP - .001, AMBER), lens(AMBER_TOP + .001, .778, TAIL)]
    lamp.append(sheet([[Vector((x, -1.7850 - .0024 + .0018 * (x - .61) / .09, z)) for x in (.6115, .6530, .6965)] for z in (.660, .688)], RED, (0, 1, 0)))
    parts += both(lamp)
    # Lock in the lip of the tailgate.
    at_, nor, _ = FROM_BACK.shoot(skin, (0, .810))
    parts += [turned([(-.002, .0165), (.009, .0160), (.011, .012), (.008, .0095)], 18, CHROME, at_, nor), turned([(.008, .0100), (.0105, .008), (.0105, 0)], 14, RIM, at_, nor)]
    # Wiper: it turns to the left of the middle and rests along the foot of the glass.
    at_, nor, _ = FROM_BACK.shoot(skin, (-.100, .866))
    parts += [turned([(-.004, .015), (.014, .014), (.022, .009), (.022, 0)], 12, TRIM, at_, nor), tube([back(-.100, .866, .018), back(-.045, .892, .024), back(.16, .946, .026), back(.33, .960, .020)], .0065, TRIM, 6),
              tube([back(x, .963 - .10 * (x - .33) ** 2, .013) for x in np.linspace(.135, .520, 8)], .0052, TRIM, 5)]
    parts += badges.shadowed(badges.spot(skin, FROM_BACK, (-.503, .6905), True), "FIESTA", .0170, .150, bold=.05, metal=RIM)
    big = badges.spot(skin, FROM_BACK, (-.381, .6965), True)
    ell = [(-.030, .0170), (-.018, .0170), (-.018, -.0105), (.030, -.0105), (.030, -.0165), (-.030, -.0165)]
    parts += badges.marked(2)(lambda: [badges.plate(big, badges.grown(ell, .0016), TRIM, 0, .0018), badges.plate(big, ell, RIM, .0016, .0034)])()
    parts += badges.ford(badges.spot(skin, FROM_BACK, (.4865, .6890), True), .114)
    parts += number_plate(Vector((0, back(0, .679, 0).y - .012, .679)), True, TRIM, PLATE, (.520, .108), label=PLATE_TEXT)


def path_of(front):
    """The outer edge of a bumper from above, and the same line further inside (see `wrap`)."""
    if front:
        return ([(.7480, 1.503), (.7460, 1.600), (.7390, 1.655), (.7220, 1.690), (.6940, 1.713), (.6500, 1.734), (.550, 1.770), (.300, 1.790), (0, 1.797)],
                [(.6480, 1.503), (.6465, 1.575), (.6420, 1.600), (.6340, 1.614), (.6200, 1.625), (.5980, 1.638), (.520, 1.668), (.290, 1.690), (0, 1.697)])
    return ([(.7600, -1.496), (.7560, -1.630), (.7480, -1.715), (.7300, -1.765), (.6960, -1.793), (.6480, -1.812), (.550, -1.828), (.300, -1.845), (0, -1.850)],
            [(.6600, -1.496), (.6565, -1.620), (.6520, -1.665), (.6400, -1.690), (.6220, -1.705), (.5980, -1.716), (.520, -1.730), (.290, -1.745), (0, -1.750)])


def bumper(front, level=None):
    """Chrome with a black band in the middle; its ends stop short of the wheel arches. In front a black cover closes the gap to the body."""
    half, inner = path_of(front)
    if level:
        keep = (0, 2, 4, 6, 8) if level == "far" else (0, 3, 5, 8)
        half, inner = [half[i] for i in keep], [inner[i] for i in keep]
    n = 0 if level else 3
    prof = [(.5430, .075), (.5435, .016), (.5415, .0060), (.5350, .0005), (.5270, .0008), (.5255, .0045), (.5240, .0040), (.5080, .0012), (.4910, .0040), (.4895, .0045), (.4880, .0008), (.4800, .0005), (.4725, .0050), (.4690, .0140), (.4695, .075)]
    bands = {5: TRIM, 6: TRIM, 7: TRIM, 8: TRIM, 13: TRIM, 14: TRIM}
    if front:
        bands[0] = TRIM
    if level:
        prof, bands = [prof[i] for i in (0, 2, 5, 9, 12, 14)], {2: TRIM, 4: TRIM, 5: TRIM}
    return wrap(plan(half, n), prof, RIM, bands=bands, inner=plan(inner, n))


def bumpers(parts, skin):
    for front in (True, False):
        parts.append(bumper(front))
        k = 1 if front else -1
        # Rubber overriders.
        at_x = .407 if front else .366
        y = Curve(*[(x, abs(v)) for x, v in reversed(path_of(front)[0])])(at_x)
        rows_ = [((.027, .018), .447), ((.029, .026), .455), ((.029, .028), .480), ((.029, .028), .545), ((.026, .020), .572), ((.020, .002), .584)]
        for x in (-at_x, at_x):
            grid = [[Vector((x + a * w, k * (y + b * out + (1 - b) * -.055), z)) for a, b in ((-1, 0), (-1, .82), (-.62, 1), (.62, 1), (1, .82), (1, 0))] for (w, out), z in rows_]
            parts += [sheet(grid, TRIM, (0, -k, 0)), sheet([grid[-1], [Vector((v.x, k * (y - .055), v.z)) for v in grid[-1]]], TRIM, (0, 0, -1)), sheet([grid[0], [Vector((v.x, k * (y - .055), v.z)) for v in grid[0]]], TRIM, (0, 0, 1))]
    parts += [box((x, -1.812, .5500), (.066, .044, .024), TRIM, .006, 2) for x in (-.125, .125)]
    parts += number_plate(Vector((0, 1.668, .389)), False, TRIM, PLATE, (.500, .100), label=PLATE_TEXT)
    parts += [box((x, 1.640, .400), (.030, .060, .050), TRIM, .004, 1) for x in (-.17, .17)]
    # Reversing lamp and rear fog lamp below the bumper, the exhaust on the right.
    back = on(skin, FROM_BACK)
    clear = quad_lens(lambda u, v, d: back(u, v, d + .024), box_of(-.060, .084, .397, .447), PLATE, .005, 14, 6, 10)
    frost(clear, 6, 0)
    parts += [box((.012, back(.012, .422, 0).y - .004, .422), (.152, .036, .058), TRIM, .004, 1), clear]
    parts += [box((.492, -1.784, .412), (.128, .044, .070), TRIM, .006, 2), quad_lens(lambda u, v, d: Vector((u, -1.806 - d, v)), box_of(.434, .550, .381, .443), RED, .005, 0, 6, 8), box((.492, -1.765, .448), (.050, .040, .030), TRIM, .003, 1)]
    parts += [tube([(.40, -1.28, .278), (.40, -1.42, .235), (.52, -1.52, .245), (.572, -1.62, .275), (.575, -1.765, .285)], .0190, RIM, 14), turned([(0, .0165), (.002, 0)], 14, CABIN, (.575, -1.766, .285), (0, -1, 0))]


def wheel():
    """Pressed steel with a ring of eight windows, four bolts and a black cap."""
    t = .071
    tire = [(.052, .160), (.064, .176), (t, .205), (.069, .232), (.060, .249), (.050, .2575), (.034, RADIUS), (.030, .2555), (.025, .2555), (.022, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.0640, 0, None), (.0640, .026, TRIM), (.0600, .0305, TRIM), (.046, .0315, TRIM), (.046, .034, RIM), (.0400, .040, RIM), (.0400, .068, RIM), (.0420, .076, RIM), (.0515, .090, RIM)], 32),
             vents(.0515, .090, .1205, 8, .42, RIM, .60),
             spin([(.0515, .1205, None), (.0500, .1270, RIM), (.0360, .1330, RIM), (.0340, .1440, RIM), (.0480, .1500, RIM), (.0560, .1540, RIM), (.0580, .1600, RIM), (.0560, .1640, RIM), (.0480, .1640, RIM), (-.050, .160, TRIM), (-.050, 0, TRIM)], 32)]
    for k in range(4):
        a = math.tau * k / 4 + .35
        parts.append(turned([(-.002, .0105), (.0100, .0100), (.0125, .0070), (.0125, 0)], 8, CHROME, (.0400, .054 * math.cos(a), .054 * math.sin(a)), (1, 0, 0)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts):
    cabin(parts, SEAT_AT, [-math.pi / 2 - .35, -math.pi / 2 + .35 + math.pi], .29, .905, .60, shelf=(-1.40, .86, .42), pod=.20, pleats=6)
    CAR.beside_wheels(parts)
    parts += looking_glass(.045, 1.225, (0, 1.295))


def traffic(level):
    if level == "far":
        stations = [REAR, -1.74, SHELF, CROWN, -1.09, -.90, -.40, 0, HEAD, FOOT, .95, 1.25, 1.50, 1.62, 1.7125, FRONT]
    else:
        stations = [REAR, SHELF, CROWN, -.80, -.30, HEAD, FOOT, 1.40, 1.7125, FRONT]
    parts, hull = CAR.light(level, stations)
    blacken(hull, lambda c, n, z: z < SILL(0) + .002 and abs(c.y) < 1.42)
    grille = mirror_x([(0, .7080), (.455, .7050), (.455, .5870), (0, .5870)])
    c = TAIL_LAMP
    t = (AMBER_TOP - .585) / (.779 - .585)
    m0, m1 = [tuple(Vector(c[i]).lerp(Vector(c[j]), t)) for i, j in ((0, 3), (1, 2))]
    right = [decal(hull, FROM_FRONT, HEADLAMP, LAMP, .006), decal(hull, FROM_FRONT, FLASHER, AMBER, .006), decal(hull, FROM_BACK, [m0, m1, c[2], c[3]], TAIL, .010), decal(hull, FROM_BACK, [c[0], c[1], m1, m0], AMBER, .010)]
    if level == "far":
        right.append(decal(hull, SIDE_R, [(.566, .893), (-1.27, .893), (-1.27, .905), (.566, .903)], RIM, .006))
    parts += both(right) + [decal(hull, FROM_FRONT, grille, TRIM, .005)]
    parts += [bumper(front, level) for front in (True, False)]
    parts += [box((0, 1.668, .389), (.50, .012, .100), TRIM), decal(hull, FROM_BACK, box_of(-.26, .26, .625, .733), TRIM, .010)]
    if level == "far":
        parts.append(box((-.768, .500, .945), (.108, .058, .090), RIM))
    return parts


def recess(p):
    """The least light on the walls beside the lamps, which the baked sky leaves black: painted ones in front, the sides of the lenses behind."""
    x = abs(p.x)
    return .62 if p.y > 1.60 and x > .63 and .552 < p.z < .748 else .5 if p.y < -1.72 and .59 < x < .72 and .58 < p.z < .785 else 0


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts, skin)
    interior(parts)
    parts += door_mirror((.768, .500, .945), (.108, .056, .092), CHROME, (.690, .545, .905), turn=-.20, bevel=.016, sides=(-1,))
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("fiesta", AXLE, RADIUS, .142, TRACK, .164, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False, bright=recess), build)
