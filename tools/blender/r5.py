"""First series short hatch: three-door TL, and the later five-door (laureate.py). Run as in carkit.py.

Every outline below was measured in ten photos at once, with their cameras solved together. What makes the shape: one smooth
pressing from sill to roof, a long flat roof, a tail in one plane with lamps and air vents on its bevelled corners, a crisp
raked face with the lamps flush in it, and thin plastic bumpers that wrap around to a point at the wheel arches.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from coachwork import *
from seats import seating

AXLE, TRACK, RADIUS = 1.2095, .6335, .279
FRONT, REAR = 1.652, -1.727
# Three lines across the car, measured in nine photos: the seal's upper and lower edge, and the rear edge of the bonnet. Between them lie the
# screen and a painted band. The stations bend with them (see `swept`), so that every surface runs straight from line to line.
HEAD, FOOT, SILL = .276, .747, .774
# The middle of the car in side view: tailgate, roof, windscreen, bonnet.
CENTRE = Curve((REAR, .672), (-1.70, .708), (-1.66, .764), (-1.558, .906), (-1.395, 1.087), (-1.232, 1.266), (-1.205, 1.295), (-1.185, 1.311), (-1.15, 1.327),
               (-1.07, 1.351), (-.95, 1.369), (-.8, 1.378), (-.5, 1.383), (-.17, 1.382), (.04, 1.377), (.15, 1.370), (.23, 1.3605), (HEAD, 1.3525))
HOOD = Curve((.65, .950), (SILL, .935), (.95, .9131), (1.1, .8981), (1.25, .8823), (1.38, .8600), (1.46, .8485), (1.54, .8384), (1.60, .8285), (FRONT, .8154))
CROWN = Curve((.65, .090), (SILL, .082), (.95, .069), (1.1, .061), (1.25, .053), (1.46, .045), (1.58, .055), (FRONT, .070))
WIDTH = Curve((REAR, .567), (-1.70, .607), (-1.672, .640), (-1.64, .656), (-1.60, .668), (-1.555, .679), (-1.50, .692), (-1.43, .708), (-1.32, .728), (-1.2, .742),
              (-1.05, .752), (-.8, .759), (-.3, .762), (.6, .760), (.9, .752), (1.1, .740), (1.25, .728), (1.38, .713), (1.46, .702), (1.53, .688), (1.59, .670), (1.63, .648), (FRONT, .626))


def w(inward, tail=0.0, nose=0.0):
    return lambda y: WIDTH(y) - inward - tail * smooth(-1.05, REAR, y) - nose * smooth(1.2, FRONT, y)


def shoulder(cabin, tail, nose):
    """How far a line lies inside the widest point: along the doors, at the tail and at the nose. The sides step in under the windows, but not at the tail."""
    return lambda y: WIDTH(y) - cabin - (tail - cabin) * smooth(-1.16, -1.50, y) - (nose - cabin) * smooth(.70, 1.20, y)


def flare(inward):
    """The wing stands out below the crease that runs from the arch to the nose."""
    return lambda y: WIDTH(y) - inward + .021 * smooth(1.12, 1.44, y)


BOTTOM = Curve((REAR, .43), (-1.55, .42), (-1.25, .40), (-.95, .275), (1.40, .275), (1.52, .36), (FRONT, .40))
LINES = [Line(BOTTOM, w(.090), 2), Line(lambda y: max(BOTTOM(y) + .055, .384), w(.034), 1, True),
         Line(lambda y: max(BOTTOM(y) + .075, .398), w(.020), 3), Line(.52, flare(.001), 2), Line(.60, flare(0), 2), Line(.650, flare(.001), 1, True, True),
         Line(.672, w(.0025), 1, True, True), Line(.72, shoulder(.008, .004, .010), 3), Line(.81, shoulder(.030, .014, .040), 3), Line(.870, shoulder(.054, .036, .075), 3),
         Line(.925, shoulder(.092, .060, .105), 3), Line(1.10, shoulder(.136, .124, .13), 4), Line(1.36, shoulder(.192, .222, .22), 1)]


def lines(x):
    """How far the three lines lie behind their middle, and their heights, at the distance x from it."""
    a = min(abs(x), .676) ** 2
    return (.285 * a, .2021 * a + .6305 * a ** 2, .049 * a + 1.759 * a ** 3), (1.3525 - .0959 * a, .962 - .059 * a, .935 - .0303 * a - .273 * a ** 3)


def swept(x, y):
    """How far the skin lies behind its station."""
    head, foot, sill = lines(x)[0]
    if y < HEAD:
        return head * smooth(-.40, HEAD, y)
    if y < FOOT:
        return head + (foot - head) * (y - HEAD) / (FOOT - HEAD)
    if y < SILL:
        return foot + (sill - foot) * (y - FOOT) / (SILL - FOOT)
    return sill * (1 - smooth(SILL, 1.05, y))


def bonnet(x, y):
    """A broad lid, one step above the wings, which round off to the sides."""
    a = abs(x)
    return HOOD(y) - CROWN(y) * x * x - .006 * smooth(.582, .612, a)


def top(x, y):
    if y < HEAD:
        return CENTRE(y) - (.085 - .045 * smooth(-1.10, -1.25, y) + .011 * smooth(-.1, HEAD, y)) * x * x
    head, foot, sill = lines(x)[1]
    if y < FOOT:
        return head + (foot - head) * (y - HEAD) / (FOOT - HEAD)
    if y < SILL:
        return foot + (sill - foot) * (y - FOOT) / (SILL - FOOT)
    z = bonnet(x, y - swept(x, y))
    if y < .98:
        z += (sill - bonnet(x, SILL - swept(x, SILL))) * (1 - smooth(SILL, .98, y))
    return z


BEVEL_W = Curve((REAR, .012), (-1.70, .045), (-1.672, .085), (-1.64, .100), (-1.50, .100), (-1.38, .090), (-1.25, .080), (-1.20, .068), (-1.10, .046), (.05, .046), (.24, .022), (.32, .013), (.70, .013), (.80, .050), (.90, .085), (1.05, .108), (1.30, .112), (1.37, .108), (1.45, .096), (1.51, .076), (1.57, .044), (FRONT, .028))
BEVEL_H = Curve((REAR, .010), (-1.70, .036), (-1.672, .080), (-1.64, .092), (-1.50, .085), (-1.38, .078), (-1.25, .066), (-1.20, .052), (-1.10, .046), (.05, .046), (.24, .022), (.32, .015), (.70, .015), (.80, .045), (.90, .075), (1.05, .095), (1.30, .100), (1.37, .097), (1.45, .087), (1.51, .070), (1.57, .042), (FRONT, .028))


def corner(y):
    return BEVEL_W(y), BEVEL_H(y)


def bevel(y):
    return .85 * smooth(-1.10, -1.24, y) * smooth(REAR, -1.68, y)


def warp(x, y, z):
    f, b = smooth(1.30, FRONT, y), smooth(-1.06, -1.26, y)
    low = smooth(-1.62, REAR, y)
    # The windscreen and the edge of the bonnet are bowed, the body below them is not.
    y -= swept(x, y) * smooth(.74, .86, z)
    # The face leans back above the bumper; both ends are bowed in plan. The tailgate drops steeply behind the bumper.
    y += b * (.10 + .03 * low) * x * x - low * .15 * min(max(.672 - z, 0), .10) - f * (.15 * x * x + .22 * max(z - .57, 0) + .05 * smooth(.52, .40, z))
    return x, y, z


STATIONS = [REAR, -1.716, -1.70, -1.686, -1.672, -1.656, *np.linspace(-1.64, -1.12, 33), *np.linspace(-1.06, .12, 17), .17, .20, .23, .255, HEAD, *np.linspace(.30, .72, 12), FOOT, .760, SILL, .79, .81, *np.linspace(.84, 1.50, 18),
            *np.linspace(1.53, FRONT, 8)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .07, .12, .16, .22, .34, .5, .7, .85, 1], warp, .012, .010, bevel=bevel)

ARCH_F = smooth_line([(1.566, .28), (1.552, .35), (1.530, .42), (1.497, .485), (1.455, .540), (1.400, .588), (1.330, .624), (1.240, .643), (1.120, .643), (1.020, .628),
                      (.955, .594), (.905, .540), (.868, .470), (.840, .40), (.820, .335), (.805, .28)], 3)
ARCH_B = smooth_line([(-.900, .28), (-.914, .34), (-.930, .40), (-.958, .460), (-1.000, .505), (-1.065, .531), (-1.160, .540), (-1.280, .538), (-1.375, .526),
                      (-1.432, .500), (-1.478, .455), (-1.515, .395), (-1.545, .31)], 3)

FRONT_GLASS = [(.440, .934, .012), (.300, 1.094, .3), (.158, 1.250, .05), (.070, 1.287, .12), (-.12, 1.293, .3)]
FIVE = [FRONT_GLASS + [(-.268, 1.297, .022), (-.284, 1.235, .1), (-.227, .926, .012)],
        [(-.337, .930, .012), (-.396, 1.268, .04), (-.440, 1.299, .03), (-.62, 1.301, .3), (-.815, 1.297, .06), (-.945, 1.130, .3), (-1.076, .932, .012)]]
THREE = [FRONT_GLASS + [(-.451, 1.299, .035), (-.453, 1.2, .1), (-.455, .926, .015)],
         [(-.524, .926, .020), (-.521, 1.299, .035), (-.70, 1.302, .3), (-.950, 1.297, .06), (-1.090, 1.160, .3), (-1.234, .926, .036)]]
SCREEN = mirror_x([(0, 1.343, .5), (.30, 1.334, .3), (.549, 1.314, .10), (.596, 1.130, .5), (.633, .948, .037), (.30, .966, .3), (0, .9715, .5)])    # the middle of its seal
BACKLIGHT = mirror_x([(0, 1.262, .5), (.28, 1.260, .3), (.446, 1.252, .055), (.496, .916, .055), (.30, .905, .3), (0, .902, .5)])
# The shut line of the tailgate, straight down to the bumper on both sides.
GATE = [(-.557, .560), (-.553, .680), (-.540, .890), (-.512, 1.100), (-.488, 1.240), (-.470, 1.278), (-.430, 1.292), (-.25, 1.299), (0, 1.301)]
# Looks at the bevelled rear corner, which carries the air vent and the lamp.
CORNER = Frame((.6, -1.6, 0), (1, 1, 0), (-1, 1, 0))
VENT = [(.041, .908), (.1145, .905), (.268, 1.236), (.222, 1.238)]
LAMP_OUT = [(-.088, .679), (.0205, .676), (.106, .888), (.0035, .891)]
HEADLAMP = [(.374, .637), (.614, .637), (.600, .774), (.378, .778)]
GRILLE, STRIP, LOW = .703, .628, .562     # top of the grille between the lamps, the bright strip below them, end of the lower grille

# The bumpers seen from above, from the tip at the wheel arch to the middle, and where their ends lie at each height.
PLAN_F = [(.718, 1.400), (.720, 1.48), (.710, 1.555), (.687, 1.607), (.643, 1.643), (.58, 1.665), (.45, 1.683), (.25, 1.702), (0, 1.710)]
PLAN_B = [(.720, -1.380), (.725, -1.48), (.719, -1.575), (.698, -1.648), (.650, -1.700), (.58, -1.732), (.45, -1.752), (.25, -1.770), (0, -1.778)]
END_F = Curve((.29, 1.548), (.34, 1.538), (.40, 1.520), (.46, 1.490), (.52, 1.450), (.545, 1.428), (.56, 1.436))
END_B = Curve((.36, 1.530), (.38, 1.512), (.42, 1.485), (.485, 1.440), (.525, 1.402), (.55, 1.415), (.575, 1.440))


def on_corner(shape):
    """A piece of the rear corner's outline between two heights, given as shares of the lamp."""
    a, b, c, d = [Vector(p) for p in LAMP_OUT]
    return [tuple(a.lerp(d, v).lerp(b.lerp(c, v), u)) for u, v in shape]


def grown(corners, d):
    """Four corners, moved outwards."""
    c = [Vector(p) for p in corners]
    return [tuple(p - ((c[i - 1] - p).normalized() + (c[(i + 1) % 4] - p).normalized()) * d) for i, p in enumerate(c)]


def shell(parts, panes, five):
    hull = COACH.hull()
    skin = Skin(hull)
    glass = FIVE if five else THREE
    room = COACH.room(-1.26, .70, .30, shelf=(-.80, .62))
    cut(room, wheel_houses(ARCH_B, .44, CABIN))
    cuts = [room] + tub(ARCH_F, .44) + tub(ARCH_B, .44)
    for line in glass:
        cuts += hole(rounded(line, .02))
    cuts += [pocket(skin, FROM_FRONT, rounded(SCREEN, .05), .16, TRIM, .09), pocket(skin, FROM_BACK, rounded(BACKLIGHT, .05), .16, TRIM, .09)]
    # One dark hollow for the lamps and the grille between and below them.
    a, b, c, d = grown(HEADLAMP, .002)
    mouth = mirror_x([(0, GRILLE), (.368, GRILLE, .004), (*d, .012), (*c, .016), (*b, .008), (.612, LOW, .004), (0, LOW)])
    cuts.append(pocket(skin, FROM_FRONT, rounded(mouth, .01), .030, TRIM, .05))
    # Behind the rear bumper the body ends higher up.
    cuts.append(box((0, -1.76, .28), (1.60, .44, .42), TRIM))
    # The number plate stands upright in a hollow of the sloping tailgate, deep at its foot.
    plate = rounded(mirror_x([(0, .838), (.312, .838, .018), (.326, .688, .024), (0, .688)]), .02)
    cuts.append(pocket(skin, FROM_BACK, plate, lambda p: .007 + .036 * (.838 - p[1]) / .15, PAINT, .05, draft=.012, lift=.002))
    if not five:
        cuts += both([pocket(skin, SIDE_R, rounded([(-.548, .795), (-.578, .800), (-.594, .838), (-.580, .872), (-.548, .876)], .012), .012, PAINT, .02, draft=.008, lift=.002)])
    carve(hull, cuts)
    parts.append(hull)
    right, clear = [], []
    for line in glass:
        g, seal = glaze(skin, SIDE_R, rounded(line, .02), .013)
        clear.append(g)
        right += seal
    for frame, line, seal, bright in ((FROM_FRONT, SCREEN, .030, .006), (FROM_BACK, BACKLIGHT, .024, None)):
        g, seal = glaze(skin, frame, rounded(line, .05), seal, bright, .12)
        panes.append(g)
        parts += seal
    panes += both(clear)
    right += [lip(skin, ARCH_F, rise=.010, width=.040), lip(skin, ARCH_B, rise=.010, width=.038)]

    post = -.300 if five else -.487
    gap = [(.646, .398), (.648, .48), (.648, .593), (.640, .700), (.617, .800), (.586, .855), (.535, .908), (.455, .958)]
    right.append(seam(skin, SIDE_R, gap + [(.370, 1.078), (.228, 1.240), (.170, 1.284), (.070, 1.311), (-.12, 1.317), (post, 1.320)]))
    if five:
        middle = [(-.307, 1.316), (-.312, 1.22), (-.283, .99), (-.272, .90), (-.253, .798), (-.234, .646), (-.230, .514), (-.232, .398)]
        right.append(seam(skin, SIDE_R, [(-.307, 1.320), (-.62, 1.323), (-.835, 1.318), (-.885, 1.276), (-1.030, 1.062), (-1.098, .945), (-1.103, .875),
                                         (-1.066, .757), (-.982, .625), (-.894, .512), (-.836, .414), (-.826, .398)]))
        right.append(seam(skin, SIDE_R, [(.646, .398), (-.826, .398)], n=0))
    else:
        middle = [(-.487, 1.318), (-.487, 1.2), (-.489, 1.0), (-.496, .93), (-.515, .87), (-.536, .80), (-.545, .70), (-.546, .55), (-.543, .398)]
        right.append(seam(skin, SIDE_R, [(.646, .398), (-.543, .398)], n=0))
    right.append(seam(skin, SIDE_R, middle))
    # The roof panel ends in a fine gutter above the doors.
    pillar = []
    for z, door in ((.965, .449), (1.03, .403), (1.10, .352), (1.17, .292), (1.235, .232)):
        edge = .549 - (z - .937) * .943
        pillar.append((door + .4 * (edge - door), z))
    gutter = pillar + [(.165, 1.300), (.08, 1.327), (-.12, 1.332), (-.6, 1.334), (-1.00, 1.326), (-1.165, 1.300)]
    gutter = resample(smooth_line(gutter, 5), .035, False)
    right += [ribbon(skin, SIDE_R, [p - Vector((0, .006)) for p in gutter], .008, TRIM, .0015, step=.02), tube([on(skin, SIDE_R)(*p, .003) for p in gutter], .0058, PAINT, 5)]

    # Sill below the doors.
    right.append(strip(skin, SIDE_R, [(.828, .383), (-.902, .383)], .012, .006, RIM if five else TRIM))
    if five:
        right.append(strip(skin, SIDE_R, [(.815, .330), (-.896, .330)], .072, .004, ENAMEL))
        # A thin red coachline.
        for a, b in ((1.50, .604), (.578, -.246), (-.264, -1.088), (-1.112, -1.42)):
            n = max(2, int(abs(a - b) / .15))
            right.append(ribbon(skin, SIDE_R, [(a + (b - a) * t, coachline(a + (b - a) * t)) for t in np.linspace(0, 1, n + 1)], .0055, RED, .002))
        for y in (-.135, -.985):
            right += handle(skin, y, coachline(y) + .002)
        right += lock(skin, -.170, .776)
    else:
        right.append(ribbon(skin, SIDE_R, [(.820, .330), (-.900, .330)], .092, TRIM, .002))
        # Rubbing strips with a bright insert.
        for a, b in ((.895, .667), (.630, -.532), (-.562, -1.385)):
            right += [strip(skin, SIDE_R, [(a, .583), (b, .583)], .026, .008, TRIM, .1), strip(skin, SIDE_R, [(a - .012, .583), (b + .012, .583)], .008, .0095, RIM, .1)]
        # The door has a push button, and a hollow in the side behind it for the fingers.
        right.append(ribbon(skin, SIDE_R, [(-.543, .800), (-.532, .838), (-.519, .872)], .012, TRIM, .0016))
        right += lock(skin, -.478, .845, .015) + lock(skin, -.452, .787)
    parts += both(right)

    # Bonnet: the shut lines run straight back from the lamps, 59 cm from the middle. The one along its rear edge goes on as a fine groove to the pillars.
    lamp = FROM_FRONT.shoot(skin, (.577, .784))[0].y
    lid = smooth_line([(.591, .684), (.591, .80), (.590, .95), (.588, 1.10), (.585, 1.25), (.582, 1.40), (.579, 1.50), (.577, lamp)], 5)
    edge = lambda x: (x, SILL - lines(x)[0][2])
    parts += both([ribbon(skin, FROM_TOP, lid, .005, TRIM, .002, step=.012), ribbon(skin, FROM_TOP, [edge(x) for x in np.linspace(.591, .668, 6)], .003, TRIM, .0018, step=.012)])
    parts.append(ribbon(skin, FROM_TOP, [edge(x) for x in np.linspace(-.591, .591, 41)], .005, TRIM, .002, step=.012))
    parts += pressed_slots(skin) if five else vent(skin)
    # Air slots in the painted band, on the passenger's side only.
    for a, b in ((.372, .442), (.452, .521)):
        for t in (.36, .70):
            line = [(x, lines(x)[1][1] + (lines(x)[1][2] - lines(x)[1][1]) * t) for x in (a, (a + b) / 2, b)]
            parts.append(ribbon(skin, FROM_FRONT, line, .0045, TRIM, .0015))
    # Tailgate.
    gate = smooth_line(GATE, 5)
    parts.append(ribbon(skin, FROM_BACK, gate + [Vector((-p.x, p.y)) for p in gate[-2::-1]], .0060, TRIM, .0012, step=.02))
    parts.append(ribbon(skin, FROM_BACK, [(-.557, .572), (.557, .572)], .012, TRIM, .0012, step=.05))
    # A pressed grip in the middle of its lower edge.
    grid = []
    for x in np.linspace(-.088, .088, 23):
        side = smooth(.088, .058, abs(x))
        grid.append([Vector(on(skin, FROM_BACK)(x, z, .0004 + .015 * side * smooth(.612, .590, z))) for z in (.612, .608, .604, .600, .596, .592, .588, .582, .577)])
    grip = sheet(grid, PAINT, (0, 1, 0))
    finish(grip, 60)
    parts.append(grip)
    # Filler cap in a black dish.
    p, nor, _ = SIDE_R.shoot(skin, (-1.497, .643))
    parts += [turned([(-.004, .043), (.005, .043), (.007, .039), (.003, .034), (.003, 0)], 24, TRIM, p, nor), box(p + nor * .007, (.010, .012, .054), PLASTIC, .004, 1, rot=(.5, 0, 0)),
              turned([(.003, .013), (.012, .011), (.013, 0)], 12, RIM, p, nor)]
    return skin


def pressed_slots(skin):
    """Air slots pressed into the bonnet before the driver, in two groups."""
    out = []
    for a, b in ((-.128, -.262), (-.280, -.414)):
        for y in np.linspace(.804, .880, 6):
            line = [(a + (b - a) * t, y) for t in np.linspace(0, 1, 5)]
            out += [ribbon(skin, FROM_TOP, line, .0058, TRIM, .0016), ribbon(skin, FROM_TOP, [(x, y - .0052) for x, _ in line], .0050, PAINT, .0014, crown=.0022)]
    return out


def vent(skin):
    """A raised scoop of black plastic on the bonnet before the driver: closed at the back, a grid of blades sloping down to its front edge."""
    f = on(skin, FROM_TOP)
    back, lip, high = .786, .892, .021
    side = lambda t, y: (-.139 + .028 * (y - back) / (lip - back)) * (1 - t) + (-.392 - .044 * (y - back) / (lip - back)) * t
    at = lambda t, y, h: Vector(f(side(t, y), y, h))
    ends = lambda t: smooth(0, .035, t) * smooth(1, .965, t)
    ts = [0, .010, .022, .035, .07, *np.linspace(.12, .88, 9), .93, .965, .978, .990, 1]
    cover = sheet([[at(t, y, -.002 + (h + .002) * ends(t)) for t in ts] for y, h in ((back, -.002), (back + .003, .010), (back + .009, .0175), (back + .020, high), (.838, high + .001), (.841, high - .001), (.841, high - .005))],
                  PLASTIC, (0, 0, -1), "vent")
    finish(cover, 40)
    slope = lambda y: high - (high - .005) * (y - .841) / (lip - .841)
    out = [cover]
    # Both cheeks and the front edge, as one frame.
    for a, b in ((0, .075), (1, .925)):
        ys = np.linspace(.834, lip, 5)
        out.append(sheet([[at(t, y, h * slope(max(y, .841)) - (0 if h else .002)) for y in ys] for t, h in ((a, 0), (a + (b - a) * .30, .85), (a + (b - a) * .5, 1), (b, 1), (b, 0))], PLASTIC, (0, 0, -1), "cheek"))
    rim = [(lip - .010, -.002), (lip - .010, .0072), (lip - .006, .0082), (lip - .001, .0066), (lip + .002, -.002)]
    out.append(sheet([[at(t, y, h) for t in np.linspace(0, 1, 13)] for y, h in rim], PLASTIC, (0, 0, -1), "rim"))
    # Under the cover it is dark; further ahead one sees the paint of the bonnet through the blades.
    out.append(sheet([[at(t, y, .0022) for t in np.linspace(.05, .95, 9)] for y in (.830, .858)], TRIM, (0, 0, -1), "dark"))
    for t in np.linspace(.075, .925, 12)[1:-1]:
        out.append(tube([at(t, y, slope(y) - .002) for y in (.838, lip - .006)], .0016, PLASTIC, 4))
    out.append(tube([at(t, .865, slope(.865) - .003) for t in np.linspace(.06, .94, 7)], .0014, PLASTIC, 4))
    return out


def lock(skin, y, z, r=.011):
    """A push button or lock cylinder in the door."""
    p, nor, _ = SIDE_R.shoot(skin, (y, z))
    return [turned([(-.002, r * 1.2), (.002, r * 1.2), (.003, r), (.006, r * .92), (.007, 0)], 16, CHROME, p, nor)]


def coachline(y):
    """Height of the painted line under the windows, at the level of the handles."""
    return Curve((-1.45, .862), (-.65, .861), (.3, .846), (.87, .834), (1.25, .817), (1.42, .800), (1.52, .786))(y)


def handle(skin, y, z):
    """A pull handle in front of a shallow cup."""
    cup = rounded([(y - .062, z - .032), (y + .058, z - .032), (y + .062, z + .034), (y - .060, z + .034)], .022)
    x, nor = SIDE_R.shoot(skin, (y, z))[:2]
    return [patch("cup", skin, SIDE_R, cup, TRIM, .0025, .03), ribbon(skin, SIDE_R, cup, .006, PAINT, .002, True, .03, .003),
            box(x + Vector((.015, .012, .004)), (.018, .190, .026), TRIM, .008, 2),
            box(x + Vector((.006, -.070, .004)), (.024, .030, .032), TRIM, .008, 2)]


def face(parts, skin, five):
    ahead = on(skin, FROM_FRONT)
    right = []
    # Clear lamps, flush in the raked face: glass just below the skin in a thin frame that hardly stands above it.
    edge = rounded(HEADLAMP, .016)
    lens = quad_lens(lambda u, v, d: ahead(u, v, d - .0045), grown(HEADLAMP, -.002), LAMP, .004, 28, 8, 8)
    frost(lens, 8, 1)
    right += [lens, ribbon(skin, FROM_FRONT, edge, .010, TRIM, .0004, True, .02), ribbon(skin, FROM_FRONT, rounded(grown(HEADLAMP, -.006), .012), .0045, RIM, .0006, True, .02, .0012)]
    parts += both(right)
    # Black blades lie deep in both parts of the grille.
    for z in np.linspace(STRIP + .022, GRILLE - .008, 5):
        parts.append(tube([ahead(x, z, -.012) for x in np.linspace(-.366, .366, 13)], .0036, PLASTIC, 4))
    for z in np.linspace(LOW + .010, STRIP - .016, 4):
        parts.append(tube([ahead(x, z, -.010) for x in np.linspace(-.608, .608, 19)], .0036, PLASTIC, 4))
    for x in np.linspace(.06, .54, 5):
        parts += both([tube([ahead(x, z, -.014) for z in ((LOW + .004, STRIP) if x > .36 else (LOW + .004, STRIP, GRILLE - .002))], .0030, PLASTIC, 4)])
    # A bright strip right across under the lamps, and a fine line above the bumper.
    for z, h, thick in ((STRIP, .017, .010), (LOW + .002, .006, .005)):
        parts.append(strip(skin, FROM_FRONT, [(x, z) for x in np.linspace(-.613, .613, 19)], h, thick, RIM, .1))
    parts += badges.lozenge(badges.spot(skin, FROM_FRONT, (0, .745)), .070)
    parts += wiper(skin, ((.150, .958, .460, 1.035), (-.310, .954, .040, 1.035)))


def tail(parts, skin, five):
    back, side = on(skin, FROM_BACK), on(skin, CORNER)
    right = [patch("lampbed", skin, CORNER, rounded(LAMP_OUT, .008), TRIM, .002, .04)]
    for v0, v1, m in ((.02, .553, TAIL), (.559, .98, AMBER)):
        c = on_corner([(.04, v0), (.96, v0), (.96, v1), (.04, v1)])
        right.append(quad_lens(lambda u, v, d: side(u, v, d + .003), c, m, .006, 0, 6, 10))
        for t in (.2, .4, .6, .8):
            # The ribs lie on the glass, which falls away at both ends.
            rib = ((.08, .0052), (.155, .0086), (.33, .0092), (.5, .0092), (.67, .0092), (.845, .0086), (.92, .0052))
            right.append(tube([side(*on_corner([(u, v0 + (v1 - v0) * t)])[0], d) for u, d in rib], .0013, m, 4))
    for v in (.10, .64, .90):
        q = on_corner([(.52, v)])[0]
        p, nor, _ = CORNER.shoot(skin, q)
        right.append(turned([(.007, .0055), (.0105, .0050), (.0105, 0)], 8, TRIM, p, nor))
    # Air outlet above the lamp: louvres pressed into a painted panel, or black mesh in a frame.
    right += [patch("vent", skin, CORNER, rounded(VENT, .010), PAINT if five else TRIM, .003, .05), ribbon(skin, CORNER, rounded(VENT, .010), .006, PAINT if five else TRIM, .003, True, .03, .003)]
    a, b, c, d = [Vector(p) for p in VENT]
    for t in np.linspace(.04, .96, 26 if five else 17):
        p, q = a.lerp(d, t), b.lerp(c, t)
        right.append(ribbon(skin, CORNER, [p.lerp(q, .16), p.lerp(q, .5), p.lerp(q, .84)], .0062 if five else .0022, TRIM if five else PLASTIC, .0042, step=.03))
    if not five:
        for u in (.33, .5, .67):
            right.append(ribbon(skin, CORNER, [a.lerp(b, u).lerp(d.lerp(c, u), t) for t in np.linspace(.04, .96, 9)], .0022, PLASTIC, .0044, step=.05))
    parts += both(right)

    # Number plate between its two lamps, each half black, half clear.
    lean = -.43
    c = FROM_BACK.shoot(skin, (0, .765))[0] + Vector((0, .014, 0))
    plate = number_plate(Vector((0, 0, 0)), True, TRIM, PLATE, (.500, .106), label="2586 HV 92" if five else "562 ANB 75")
    for o in plate:
        o.data.transform(Matrix.Translation(c) @ Matrix.Rotation(lean, 4, "X"))
    parts += plate
    for s in SIDES:
        q, nor, _ = FROM_BACK.shoot(skin, (s * .361, .776))
        out = Vector((0, nor.y, nor.z)).normalized()
        tilt = -math.atan2(out.z, -out.y)
        turn = lambda dx, d: q + Vector((dx * s, 0, 0)) + out * d
        part = badges.marked(1)(box)     # the clear half counts as an emblem, or it goes dark from 16 m on
        parts += [box(turn(0, .003), (.150, .012, .094), TRIM, .005, 1, rot=(tilt, 0, 0)), box(turn(-.043, .020), (.058, .040, .086), TRIM, .007, 2, rot=(tilt, 0, 0)),
                  part(turn(.029, .017), (.084, .034, .084), PLATE, .007, 2, rot=(tilt, 0, 0))]
        parts += [part(turn(x, .0345), (.0050, .002, .072), REFLECTOR, 0, 1, rot=(tilt, 0, 0)) for x in (.003, .016, .029, .042, .055)]
    q, nor, _ = FROM_BACK.shoot(skin, (0, .650))
    parts += [turned([(-.004, .021), (.004, .020), (.005, .014), (.016, .013), (.018, .010), (.018, 0)], 18, CHROME, q, nor), box(q + nor * .018, (.003, .003, .014), TRIM)]
    if five:
        parts += badges.label(badges.spot(skin, FROM_BACK, (-.436, .702), True), .132, .024, "RENAULT 5", PLATE, TRIM, .0135, .112)
        parts += badges.shadowed(badges.spot(skin, FROM_BACK, (.440, .700), True), "Lauréate", .025, .130, bold=.0, slant=.35)
        for s, frame in ((1, SIDE_R), (-1, SIDE_R.mirrored())):
            parts.append(badges.word(badges.spot(skin, frame, (-1.290, coachline(-1.290) - .030), True), "TL", .032, RED, slant=.3, z1=.003))
    else:
        parts += badges.label(badges.spot(skin, FROM_BACK, (-.420, .702), True), .176, .026, "RENAULT 5 TL", PLATE, TRIM, .0145, .156)
    # The wiper turns in the middle of the tailgate and rests across the foot of the glass.
    parts += [tube([back(0, .862, .002), back(0, .876, .020), back(.05, .905, .022), back(.17, .955, .018)], .0048, TRIM, 5),
              tube([back(x, z, .013) for x, z in ((.10, .944), (.20, .957), (.32, .967), (.43, .973))], .0048, TRIM, 5),
              turned([(0, .019), (.018, .016), (.022, 0)], 12, TRIM, back(0, .868, 0), (0, -.7, .5)), turned([(0, .008), (.012, .007), (.013, 0)], 8, TRIM, back(.055, .870, 0), (0, -.7, .5))]


class Bumper:
    """A thin plastic skin from arch to arch, laid over a grid: along it, and from its flat ledge down to where it turns under.
    A band of fine ribs runs all the way around; lamps and air inlets lie in hollows of that band."""

    def __init__(self, front, five):
        self.front, self.five, self.s = front, five, 1 if front else -1
        line = smooth_line([Vector(p) for p in (PLAN_F if front else PLAN_B)], 10)
        long = [0]
        for a, b in zip(line, line[1:]):
            long.append(long[-1] + (b - a).length)
        self.line, self.long = line, np.array(long)
        self.end = END_F if front else END_B
        self.band = (.508, .449) if front else (.507, .446)
        if front:
            self.body = [(.558, .080), (.5575, .026), (.552, .008), (.542, .001), (.525, 0), (.508, .001)]
            self.foot = [(.449, .003), (.436, .004), (.400, .013), (.368, .026), (.350, .030), (.338, .024), (.326, .012), (.312, .009), (.300, .014), (.293, .026), (.296, .075)]
            self.slope = lambda z: .001 + .002 * (.508 - z) / .059
        else:
            self.body = [(.574, .080), (.573, .032), (.568, .014), (.558, .004), (.545, .001), (.528, .002), (.507, .006)]
            self.foot = [(.446, .040), (.434, .056), (.416, .083), (.396, .108), (.378, .130), (.366, .146), (.362, .160), (.385, .200)]
            self.slope = lambda z: .006 + .034 * ((.507 - z) / .061) ** 1.35

    def hollow(self, x):
        """What lies in the ribbed band at x: (depth, material), or None for ribs."""
        a = abs(x)
        if not self.front:
            return (.017, TRIM) if .386 < a < .507 else None
        if .424 < a < .597:
            return .007, TRIM
        if a < .284:
            for i in range(4):
                if abs(x - (.2115 - .141 * i)) < .0605:
                    return (.014, None) if i == 0 else (.034, TRIM)
            return .003, None
        return None

    def spots(self, level):
        """Where the columns of the front part stand."""
        if level:
            return [.60, .30, 0] if level == "far" else [.60, 0]
        marks = [.386, .507] if not self.front else [.424, .597, .284] + [abs(.2115 - .141 * i + k * .0605) for i in range(2) for k in SIDES]
        out = [x for x in np.linspace(.62, 0, 14) if min(abs(x - m) for m in marks) > .010]
        for m in marks:
            out += [m + .0012, m - .0012]
        return sorted(out, reverse=True)

    def rows(self, level):
        """(height, how far inside the outline, is it a groove) from the ledge down to the foot."""
        if level:
            keep = ((0, 3, 5), (1, 4, 7, 10)) if self.front else ((1, 3, 6), (0, 2, 4, 6))
            if level == "tiny":
                keep = ((0, 3), (3, 10)) if self.front else ((1, 3), (0, 5))
            return [(*self.body[i], 0) for i in keep[0]] + [(*self.foot[i], 0) for i in keep[1]]
        out = [(*p, 0) for p in self.body]
        z, low = self.band
        pitch = (z - low) / 6
        for i in range(6):
            t = z - pitch * i
            out += [(q, self.slope(q) + d, g) for q, d, g in ((t - .0004, 0, 1), (t - pitch * .22, .0034, 1), (t - pitch * .42, .0034, 1), (t - pitch * .60, 0, 2))]
        return out + [(*p, 0) for p in self.foot]

    def at(self, t, inside):
        """The point at the length t along the outline, moved inwards. Around the corners the foot turns in less."""
        i = min(max(int(np.searchsorted(self.long, t)) - 1, 0), len(self.line) - 2)
        a, b = self.line[i], self.line[i + 1]
        p = a.lerp(b, (t - self.long[i]) / (self.long[i + 1] - self.long[i]))
        i0, i1 = max(i - 3, 0), min(i + 4, len(self.line) - 1)
        e = (self.line[i1] - self.line[i0]).normalized()
        n = Vector((e.y, -e.x))
        n = -n if n.dot(p) > 0 else n
        less = 1 - .45 * smooth(.35, .95, abs(n.x)) if inside > .02 else 1
        return p + n * (min(inside, .02) + max(inside - .02, 0) * less)

    def build(self, level=None):
        xs = np.array([p.x for p in self.line])
        turn = int(np.argmax(xs))
        along = lambda x: float(np.interp(-x, -xs[turn:], self.long[turn:]))
        ends = np.array([self.s * p.y for p in self.line])
        spots, sides = self.spots(level), 14 if not level else 4 if level == "far" else 2
        base = PAINT if self.five else PLASTIC
        rows = self.rows(level)
        grid, what = [], []
        for z, inside, groove in rows:
            t0 = float(np.interp(self.end(z), ends[:turn + 40], self.long[:turn + 40]))
            ts = [(t0 + (along(spots[0]) - t0) * k / sides, None) for k in range(sides)] + [(along(x), x) for x in spots]
            half = [] if level == "tiny" else [(self.at(ts[0][0], inside + .030), None, 0)]
            for t, x in ts:
                h = self.hollow(x) if x is not None and groove and not level else None
                half.append((self.at(t, self.slope(z) + h[0] if h else inside), x, groove))
            left = [(Vector((-p.x, p.y)), None if x is None else -x, g) for p, x, g in half[-2::-1]]
            if self.front and groove and not level:        # the openings are not the same on both sides
                left = []
                for (p, x, g), (t, _) in zip(half[-2:0:-1], ts[-2::-1]):
                    h = self.hollow(-x) if x is not None else None
                    q = self.at(t, self.slope(z) + h[0]) if h else p
                    left.append((Vector((-q.x, q.y)), None if x is None else -x, g))
                q = half[0][0]
                left.append((Vector((-q.x, q.y)), None, 0))
            grid.append([Vector((p.x, p.y, z)) for p, _, _ in half + left])
            what.append([x for _, x, _ in half + left])
        o = sheet(grid, base, (0, -self.s, 0), "bumper")
        slots = {}
        m = len(grid[0])
        for k in range(len(grid) - 1):
            for i in range(m - 1):
                a, b = what[k][i], what[k][i + 1]
                x = None if a is None or b is None else (a + b) / 2
                h = self.hollow(x) if x is not None and not level else None
                kind = None
                if rows[k][2] and rows[k + 1][2]:
                    kind = h[1] if h else (TRIM if not self.five else RIM) if rows[k][1] - self.slope(rows[k][0]) > .002 and rows[k + 1][1] - self.slope(rows[k + 1][0]) > .002 else None
                if kind is not None:
                    if kind not in slots:
                        o.data.materials.append(mat(kind))
                        slots[kind] = len(o.data.materials) - 1
                    o.data.polygons[k * (m - 1) + i].material_index = slots[kind]
        finish(o, 32)
        return o


def bumpers(parts, five):
    for front in (True, False):
        o = Bumper(front, five).build()
        skin = Skin(o)
        parts.append(o)
        frame = FROM_FRONT if front else FROM_BACK
        f = on(skin, frame)
        lamps = ((.432, .479, REFLECTOR), (.483, .589, AMBER)) if front else ((.408, .497, RED),)
        for k in SIDES:
            for x0, x1, m in lamps:
                b = [(k * x, z) for x, z in ((x0, .456 if front else .455), (x1, .456 if front else .455), (x1, .502 if front else .494), (x0, .502 if front else .494))]
                b = b if k > 0 else [b[1], b[0], b[3], b[2]]
                mid = f((b[0][0] + b[1][0]) / 2, .48, 0)
                slip = (Vector(f(b[1][0], .48, 0)) - Vector(f(b[0][0], .48, 0))) / (b[1][0] - b[0][0])
                rise = (Vector(f(b[0][0], .50, 0)) - Vector(f(b[0][0], .458, 0))) / .042
                flat = lambda u, v, d: Vector(mid) + slip * (u - (b[0][0] + b[1][0]) / 2) + rise * (v - .48) + Vector((0, (d + .004) * (1 if front else -1), 0))
                parts.append(quad_lens(flat, b, m, .004 if front else .006, 0, 3, 8))
            # Screws near the ends.
            for x, z in (((.648, .492), (.655, .392)) if front else ((.610, .492),)):
                h = frame.shoot(skin, (k * x, z))
                if h:
                    parts.append(turned([(-.002, .0075), (.002, .0070), (.0025, .004), (.001, .003), (.001, 0)], 10, PLASTIC if five else TRIM, h[0], h[1]))
        if front:
            parts += number_plate(f(0, .352, 0) + Vector((0, .013, 0)), False, TRIM, PLATE, (.500, .106), label="2586 HV 92" if five else "562 ANB 75")


def mirrors(parts, skin, five):
    """Black door mirrors on a pad just below the window."""
    pad = rounded([(.398, .858), (.480, .858), (.474, .900), (.404, .900)], .012)
    p, out, _ = SIDE_R.shoot(skin, (.438, .880))
    one = [patch("pad", skin, SIDE_R, pad, TRIM, .010, .02), ribbon(skin, SIDE_R, pad, .010, TRIM, .010, True, .02, .008),
           tube([p + out * .004, p + out * .026 + Vector((0, 0, .008)), Vector((.752, .420, .925))], .015, TRIM, 8),
           box((.782, .408, .962), (.134, .062, .112), TRIM, .022, 3, rot=(0, 0, -.12)),
           box((.779, .374, .962), (.112, .008, .090), REFLECTOR, .004, 1, rot=(0, 0, -.12))]
    parts += both(one) if five else mirrored(one)


def wheel(five):
    w = .074
    tire = [(.050, .176), (.068, .190), (w, .214), (w - .002, .236), (.066, .258), (.056, .270), (.050, .276), (.034, RADIUS), (.032, .271), (.026, .271), (.024, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in reversed(tire)])], 24)]
    if five:
        # A cast look: eight narrow spokes between rounded windows, a dished middle.
        parts += [spin([(.046, 0, None), (.046, .018, TRIM), (.050, .022, RIM), (.050, .050, RIM), (.040, .062, RIM), (.036, .070, RIM)], 24),
                  vents(.036, .070, .152, 8, .76, RIM, .80),
                  spin([(.036, .152, None), (.042, .158, TRIM), (.058, .163, RIM), (.063, .171, RIM), (.058, .179, CHROME), (-.06, .176, TRIM), (-.06, 0, TRIM)], 24)]
        bolts, far = 3, .038
        face_x = .050
    else:
        # Pressed steel: a black cap, a dished ring around the three bolts, and ten small slots near the rim.
        parts += [spin([(.056, 0, None), (.056, .026, TRIM), (.050, .031, TRIM), (.046, .034, RIM), (.044, .062, RIM), (.054, .076, RIM), (.052, .092, RIM), (.040, .108, RIM), (.036, .124, RIM)], 30),
                  vents(.036, .124, .153, 10, .46, RIM, .45),
                  spin([(.036, .153, None), (.040, .158, RIM), (.058, .164, RIM), (.063, .171, RIM), (.058, .179, CHROME), (-.06, .176, TRIM), (-.06, 0, TRIM)], 30)]
        bolts, far = 3, .050
        face_x = .044
    for i in range(bolts):
        _, y, z = polar(0, far, math.tau * i / bolts + .5)
        parts.append(spin([(face_x + .012, 0, None), (face_x + .012, .009, CHROME), (face_x, .011, RIM)], 6, (y, z)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def traffic(level, five):
    """The light versions, from the same lines and outlines."""
    if level == "far":
        stations = [REAR, -1.672, -1.60, -1.43, -1.25, -1.19, -.95, -.40, .10, .235, .30, .50, .72, .80, 1.10, 1.40, 1.57, FRONT]
    else:
        stations = [REAR, -1.66, -1.25, -1.18, -.40, .20, .30, .72, .80, 1.35, 1.58, FRONT]
    parts, hull = light(COACH, level, stations, (ARCH_F, ARCH_B), FIVE if five else THREE, ((FROM_FRONT, SCREEN), (FROM_BACK, BACKLIGHT)))
    cut(hull, [box((0, -1.76, .28), (1.60, .44, .42), TRIM)])
    right = [decal(hull, FROM_FRONT, HEADLAMP, LAMP, .003)]
    for v0, v1, m in ((0, .553, TAIL), (.553, 1, AMBER)):
        right.append(decal(hull, CORNER, on_corner([(0, v0), (1, v0), (1, v1), (0, v1)]), m, .005))
    if level == "far":
        right += [decal(hull, CORNER, VENT, PLASTIC if five else TRIM),
                  decal(hull, SIDE_R, [(-.900, .290), (.820, .290), (.820, .374), (-.900, .374)], ENAMEL if five else TRIM)]
        if five:
            right.append(box((.782, .408, .962), (.134, .062, .112), TRIM))
        else:
            parts.append(box((-.782, .408, .962), (.134, .062, .112), TRIM))
    parts += both(right)
    parts.append(decal(hull, FROM_FRONT, [(-.612, LOW - .015), (.612, LOW - .015), (.612, STRIP - .008), (.366, STRIP - .008), (.366, GRILLE), (-.366, GRILLE), (-.366, STRIP - .008), (-.612, STRIP - .008)], TRIM, .003))
    if level == "far":
        parts.append(decal(hull, FROM_FRONT, box_of(-.612, .612, STRIP - .008, STRIP + .009), RIM, .005))
    parts += [Bumper(front, five).build(level) for front in (True, False)]
    parts += [box((0, 1.714, .352), (.50, .012, .106), TRIM), box((0, -1.654, .768), (.50, .040, .106), TRIM, rot=(-.50, 0, 0))]
    for s in SIDES:
        parts.append(box((s * .530, 1.672, .480), (.13, .012, .050), AMBER, rot=(0, 0, -s * .16)))
    return parts


def build(five):
    parts, panes = [], []
    skin = shell(parts, panes, five)
    face(parts, skin, five)
    tail(parts, skin, five)
    bumpers(parts, five)
    mirrors(parts, skin, five)
    seating(parts, .311, -.150, .468, -.960)
    beside_wheels(parts, ARCH_B, .44)
    parts += [box((0, .470, .800), (1.26, .34, .17), CABIN, .045, 3), box((0, .600, .850), (.96, .20, .05), CABIN, .015, 1), box((-.311, .350, .862), (.40, .20, .08), TRIM, .025, 3),
              box((0, -.45, .292), (1.30, 1.80, .02), TRIM), box((0, -1.46, .400), (1.02, .30, .10), TRIM, .03, 1),
              badges.marked(1)(tube)([(-.351, -1.17, .308), (-.351, -1.29, .25), (-.351, -1.60, .290), (-.372, -1.70, .278)], .019, PLASTIC, 10),
              box((0, .235, 1.270), (.20, .030, .060), TRIM, .012, 2)]
    # The aerial stands at the front edge of the roof, right above the mirror, and leans back 35 degrees.
    foot, back = Vector((0, .222, 1.360)), Vector((0, -.574, .819))
    parts += [turned([(-.006, .015), (.010, .013), (.018, .008), (.019, 0)], 12, TRIM, foot, back), tube([foot + back * .012, foot + back * .085], .0052, TRIM, 6),
              tube([foot + back * .080, foot + back * .42], .0026, TRIM, 5)]
    return done(parts, panes, wheel(five))


def export(five=False):
    run(Spec("laureate" if five else "renault5", AXLE, RADIUS, .148, TRACK, .173, lambda p: True, lift=.016,
             far_only=lambda level: traffic(level, five), disc=RIM, far_glass=False), lambda: build(five))


if __name__ == "__main__":
    export()
