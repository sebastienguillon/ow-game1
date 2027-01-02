"""Mid-engined V8 two-seater with a lift-out roof: a European four-valve car of 1984. Run as in carkit.py.

Measured in eleven photos of one car, through cameras solved together (both sides, front, rear, four quarters, and from above at both ends and in the
middle). What makes the shape: a sharp low nose, level from one side to the other, over a mouth that a black bumper bar closes from above; a spoiler
pressed out of the body below it; wings as high as the bonnet; a black line all along the waist and a duct pressed into the door; a domed screen between
straight painted pillars; a flat black roof and a painted hoop with a black wing on it; sail panels with one straight crest each, almost upright towards
the engine lid; four round lamps that stand out of a hollow tail; star-shaped wheels.

`targa_open.py` exports the same car with the roof taken off (`lifted`): the panel stands behind the seats under a black cover, and the windows are wound down.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from coachwork import *
from grand_touring import cockpit, loft
from popup import PopUp, sheet_of

AXLE, TRACK, RADIUS, TIRE_W, LIP = 1.17, .73, .316, .215, .21
SEAT_AT = (.351, -.080, .252)
FRONT, REAR = 2.166, -1.966
SILL, WAIST = .262, .476
PLATE_TEXT = "592 FVX 75"
WING = True     # the black wing on the hoop, an extra that most of these cars have
# The middle of the car: hoop, roof, header and screen, which goes on below the bonnet.
OVER = Curve((-.700, 1.085), (-.660, 1.101), (-.60, 1.113), (-.51, 1.122), (-.44, 1.120), (-.30, 1.129), (-.10, 1.131), (.05, 1.127), (.122, 1.1195), (.150, 1.126), (.185, 1.114), (.208, 1.1035),
             (.375, 1.029), (.578, .945), (.765, .868), (.867, .832), (.971, .801), (1.10, .765))
# The bonnet in the middle, and the top of the wings on either side of it.
HOOD = Curve((.80, .780), (.90, .795), (.971, .808), (1.03, .826), (1.10, .829), (1.20, .823), (1.30, .808), (1.44, .781), (1.60, .738), (1.776, .690), (1.88, .656), (1.977, .627), (2.06, .599), (2.10, .584),
             (2.150, .560), (FRONT, .551))
WINGS = Curve((.62, .745), (.66, .760), (.71, .775), (.76, .781), (.824, .786), (.90, .795), (1.00, .803), (1.09, .806), (1.20, .799), (1.30, .786), (1.485, .749), (1.60, .724), (1.776, .682), (1.977, .622),
              (2.06, .595), (2.15, .556), (FRONT, .548))
# How far the screen has fallen at the distance x from the middle: FALL * x².
FALL = Curve((.15, .10), (.208, .17), (.30, .20), (.45, .22), (.60, .235), (.71, .243), (.76, .205), (.824, .187), (.89, .156), (.971, .150))
# The crest of the sail panels falls in a straight line, seen from the side as well as from above. The engine lid between them is domed.
SAIL = Curve((REAR, .809), (-1.85, .821), (-1.75, .846), (-1.55, .896), (-1.35, .945), (-1.15, .992), (-.95, 1.037), (-.75, 1.072), (-.60, 1.092), (-.50, 1.100))
RAIL = Curve((REAR, .612), (-1.78, .597), (-1.65, .587), (-1.45, .571), (-1.20, .549), (-.94, .532), (-.75, .516), (-.60, .509), (-.50, .506))
DECK = Curve((REAR, .842), (-1.93, .846), (-1.80, .853), (-1.60, .869), (-1.42, .891), (-1.39, .899), (-1.20, .902), (-1.00, .899), (-.80, .893), (-.715, .890), (-.700, .897), (-.688, 1.000), (-.676, 1.075),
             (-.655, 1.101), (-.60, 1.113), (-.51, 1.122), (-.44, 1.120))
# The shoulder: where the flank turns inwards, and where the windows and the sail panels start.
BELT = Curve((REAR, .765), (-1.9, .772), (-1.6, .786), (-1.2, .795), (-.8, .786), (-.43, .774), (.2, .750), (.65, .738), (.85, .748), (1.1, .752), (1.3, .737), (1.5, .698), (1.7, .650), (1.9, .597), (2.06, .548), (FRONT, .524))
BELT_X = Curve((REAR, .745), (-1.9, .757), (-1.6, .768), (-1.2, .769), (-.8, .768), (-.43, .765), (.2, .758), (.65, .748), (.85, .765), (1.1, .778), (1.3, .776), (1.5, .768), (1.7, .752), (1.9, .728), (2.06, .700), (FRONT, .680))
BASE = Curve((REAR, .806), (-1.63, .820), (-1.236, .829), (-.97, .825), (-.47, .807), (0, .786), (.31, .768), (.65, .757), (.80, .770), (1.0, .775), (1.1, .775), (1.3, .760), (1.5, .722), (1.7, .673), (1.9, .618), (2.06, .567),
             (FRONT, .538))
BASE_X = Curve((REAR, .634), (-1.63, .652), (-1.236, .685), (-.97, .701), (-.47, .711), (0, .713), (.31, .717), (.65, .716), (.80, .742), (1.1, .758), (1.3, .757), (1.5, .750), (1.7, .734), (1.9, .710), (2.06, .682), (FRONT, .662))
WIDTH = Curve((REAR, .800), (-1.90, .818), (-1.60, .838), (-1.17, .846), (-.60, .853), (-.35, .857), (.20, .855), (.72, .852), (1.17, .846), (1.45, .832), (1.68, .815), (1.90, .798), (2.04, .782), (2.10, .770), (FRONT, .750))
BOTTOM = Curve((REAR, .335), (-1.86, .335), (-1.766, .325), (-1.575, .272), (-1.52, .240), (-1.46, .168), (1.46, .168), (1.54, .180), (1.65, .184), (FRONT, .172))


def side(y, z):
    """The plane of doors, hoop and sail panels, which leans in by 7 cm on 10 and narrows a little towards the front."""
    return .711 - .70 * (z - .807) - .028 * max(y + .45, 0)


def pillar(y):
    """The lower edge of the painted pillar beside the screen: a straight line from the front corner of the door up to the header."""
    return .765 + (.647 - y) * .6288


def peak(y):
    """The height at which the side of the cabin ends: the crest of the sail panels, the edge of the roof, the pillar."""
    if y < -.50:
        return SAIL(y)
    return max(min(1.10, pillar(y)), BASE(y) + .025)


def peak_x(y):
    if y < -.50:
        return RAIL(y)
    return side(y, peak(y)) + (BASE_X(y) - .020 - side(y, peak(y))) * smooth(.60, .72, y)


BULGE = Curve((-1.9, 0), (-1.4, .010), (-.9, .018), (-.5, .012), (.1, .012), (.6, 0))


def cabin(t):
    """A line between the foot of the cabin (0) and its upper edge (1). The sides bulge a little."""
    return (lambda y: BASE(y) + (peak(y) - BASE(y)) * t), (lambda y: BASE_X(y) + (peak_x(y) - BASE_X(y)) * t + BULGE(y) * 4 * t * (1 - t))


def low(front, middle, rear):
    """A height or an inset that differs before, between and behind the wheels. The steps lie in the wheel arches."""
    return lambda y: (front if not callable(front) else front(y)) * smooth(1.45, 1.52, y) + (rear if not callable(rear) else rear(y)) * smooth(-1.45, -1.52, y) + middle * (1 - smooth(1.45, 1.52, y) - smooth(-1.45, -1.52, y))


def w(front, middle=None, rear=None):
    inset = low(front, front if middle is None else middle, front if rear is None else rear)
    return lambda y: WIDTH(y) - inset(y)


def over(d):
    return lambda y: BOTTOM(y) + d


LINES = [Line(BOTTOM, w(.085, .120, .075), 1), Line(over(.011), w(.064, .075, .062), 1, fine=True), Line(low(.206, SILL - .004, over(.022)), w(.056, .060, .055), 2, True),
         Line(low(.250, SILL, over(.034)), w(.062, .046, .050), 2), Line(low(.288, .300, over(.050)), w(.072, .036, .042), 2), Line(low(.335, .340, over(.070)), w(.052, .030, .034), 2, fine=True), Line(low(.400, .400, .425), w(.026, .018, .022), 2),
         Line(WAIST - .009, w(.003), 1, True, True), Line(WAIST + .009, w(0), 3, True), Line(lambda y: .485 + (BELT(y) - .485) * .38, w(.008), 3),
         Line(lambda y: .485 + (BELT(y) - .485) * .74, lambda y: WIDTH(y) - .034 - .010 * smooth(-.6, -1.2, y), 2), Line(BELT, BELT_X, 2), Line(BASE, BASE_X, 1, True),
         Line(*cabin(.25), 1, fine=True), Line(*cabin(.50), 1, fine=True), Line(*cabin(.75), 1, fine=True), Line(peak, peak_x, 1, True), Line(lambda y: peak(y) + .10, lambda y: peak_x(y) - (.112 if y > .114 else .075), 1)]


def bonnet(x, y):
    return WINGS(y) + (HOOD(y) - WINGS(y)) * (1 - min(abs(x) / .54, 1) ** 1.6)


def top(x, y):
    a = abs(x)
    if y < -.50:
        edge = RAIL(y)
        lid = lambda u: DECK(y) - (.050 * u * u + .15 * u ** 4 if y > -.665 else (.045 + .017 * smooth(-1.9, -1.4, y)) * u * u)
        wide = .034 + .026 * smooth(-.80, -1.30, y)
        return lid(a) + max(SAIL(y) - lid(edge), 0) * smooth(edge - wide, edge - .008, a)
    if y > 1.08:
        return bonnet(x, y)
    k = smooth(.13, .22, y)
    roof = OVER(y) - (.050 * x * x + .15 * x ** 4) * (1 - k) - FALL(y) * x * x * k
    return roof if y < .62 else max(roof, bonnet(x, y))


def corner(y):
    return .016 + .020 * smooth(-.68, -.60, y) + .009 * smooth(-.50, -.44, y) - .036 * smooth(.06, .14, y) + .036 * smooth(.68, .86, y) - .030 * smooth(1.6, 2.12, y)


# How far the front lies behind its upper lip, by height: around the mouth, in below it, and out again to the tip of the spoiler.
TUCK = Curve((.172, .150), (.182, .138), (.200, .134), (.217, .137), (.247, .158), (.270, .182), (.288, .200), (.302, .194), (.318, .176), (.336, .146), (.353, .120), (.384, .092), (.428, .073), (.459, .055), (.478, .050),
             (.518, .028), (.540, .006), (.552, 0))
# The tail is upright down to the bumper and then turns in.
BUCK = Curve((.330, .105), (.342, .100), (.368, .077), (.419, .050), (.459, .038), (.491, .031), (.546, .014), (.600, .003), (.640, 0))


def warp(x, y, z):
    f, b, a = smooth(1.52, FRONT, y), smooth(-1.60, REAR, y), abs(x)
    # The wings stand out a little around the wheels.
    for wheel in (1.190, -1.174):
        away = math.hypot(y - wheel, z - .316) - .405
        x += math.copysign(.020, x) * smooth(.150, .015, away) * smooth(.60, .72, a) * smooth(.20, .32, z)
    if f:
        # The notch above the spoiler is shallower in the middle, and the spoiler's edge rises towards the corners.
        deep = TUCK(z) - .035 * smooth(.240, .290, z) * smooth(.400, .330, z) * smooth(.60, .15, a)
        y -= f * (.075 * a * a + .105 * smooth(.60, .77, a) ** 2 + deep)
        z += .022 * f * smooth(.35, .70, a) * smooth(.300, .200, z)
    if b:
        y += b * (.040 * a * a + .036 * min(a / .80, 1.05) ** 12 + BUCK(z))
    return x, y, z


STATIONS = [*np.linspace(REAR, -1.86, 7), *np.linspace(-1.80, -.79, 14), -.755, -.730, -.712, -.700, -.692, -.684, -.676, -.666, -.652, -.630, -.600, -.565, -.53, -.507, -.493, -.47, -.44, *np.linspace(-.38, .06, 7), .108, .124,
            .138, .152, .166, .180, .195, .212, *np.linspace(.24, .64, 11), *np.linspace(.662, 1.06, 21), *np.linspace(1.10, 1.90, 14), *np.linspace(1.94, FRONT, 11)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .035, .060, .085, .11, .14, .165, .19, .22, .27, .35, .48, .70, 1], warp, .010, .016)
COACH.few = {"far": [0, .11, .55, 1], "tiny": [0, .12, .22, 1]}
COACH.cols = {None: ([.22, .44, .64, .78, .88, .95, 1], [.18, .36, .54, .68, .78, .86, .93, 1]), "far": 0, "tiny": 0}

ARCH_F = smooth_line([(1.600, .170), (1.580, .272), (1.545, .389), (1.511, .502), (1.471, .575), (1.401, .647), (1.303, .702), (1.184, .719), (1.065, .702), (.966, .643),
                      (.887, .556), (.847, .487), (.818, .370), (.806, .260), (.802, .150)], 3)
ARCH_B = smooth_line([(-.782, .150), (-.787, .272), (-.801, .389), (-.826, .497), (-.876, .575), (-.955, .653), (-1.054, .702), (-1.174, .717), (-1.292, .702), (-1.381, .653),
                      (-1.460, .575), (-1.510, .487), (-1.539, .389), (-1.560, .285), (-1.570, .200)], 3)
SIDE_GLASS = [[(-.419, .799, .012), (-.465, 1.040, .014), (-.16, 1.049, .3), (.115, 1.043, .014), (.282, .766, .010)],
              [(.340, .764, .010), (.206, .998, .012), (.618, .764, .010)]]
# Seen from above: the foot of the screen is a bow that ends far back at the pillars.
SCREEN = mirror_x([(0, .210, .5), (.25, .207, .3), (.497, .212, .035), (.673, .712, .020), (.588, .824, .2), (.50, .881, .2), (.40, .912, .3), (.20, .947, .4), (0, .962, .5)])
BACKLIGHT = mirror_x([(0, 1.066, .5), (.25, 1.063, .3), (.428, 1.054, .030), (.462, .926, .020), (.25, .932, .5), (0, .936, .5)])
MOUTH = mirror_x([(0, .539, .5), (.688, .539, .014), (.688, .450, .05), (.665, .392, .05), (.615, .370, .06), (.385, .356, .3), (0, .349, .5)])
LOUVRE = [(-.983, .830, .008), (-.468, .803, .008), (-.513, 1.060, .010), (-.545, 1.058, .020), (-.753, .993, .5), (-.925, .906, .050), (-.978, .872, .012)]
# What is open without the roof and with the windows down: from the doors up, between the hoop and the black post behind the quarter light.
OPENING = [(-.419, .799), (-.465, 1.043), (-.465, 1.25), (.112, 1.25), (.112, 1.043), (.276, .766)]
SCOOP = [(-.692, .764, .020), (-.440, .764, .1), (-.130, .735, .3), (.185, .703, .012), (.205, .692, .008), (.180, .682, .012), (-.090, .648, .3), (-.424, .628, .2), (-.645, .628, .025),
         (-.680, .690, .1)]
# The tail is a hollow with a rim around it, deepest under the lip of the engine lid, and another one in it for the number plate.
HOLLOW = mirror_x([(0, .823, .5), (.40, .815, .3), (.640, .793, .020), (.700, .766, .030), (.732, .725, .040), (.739, .690, .050), (.722, .645, .050), (.655, .614, .050), (0, .614, .5)])
PLATE_BED = mirror_x([(0, .779, .5), (.265, .775, .008), (.265, .636, .008), (0, .636, .5)])
# The rear edge of the bonnet from above, from the right to the left: it reaches back towards the screen between the pivots of the two wipers.
COWL = [(.425, .940), (.34, .957), (.26, .973), (.18, .984), (.105, .993), (.058, 1.024), (.015, 1.032), (-.012, 1.022), (-.040, 1.006), (-.098, .994), (-.212, .978), (-.247, .981), (-.284, 1.001), (-.341, 1.004), (-.372, .996),
        (-.398, .976), (-.425, .941)]
FOOT = Curve((0, .966), (.1, .961), (.2, .951), (.3, .936), (.4, .916), (.425, .909))
VENTS = [(.355, 1.686, 1.783, 4), (None, 1.485, 1.776, 11)]     # in the bonnet (half its width) and behind the lamps: from, to, slats


def dish(z):
    return .003 + .031 * smooth(.625, .785, z)


def duct(skin):
    """The hollow in the door: nothing at the mirror, a hand deep where the air goes in."""
    tool = pocket(skin, SIDE_R, rounded(SCOOP, .02), .11, PAINT, .025, .04)
    for v in tool.data.vertices:
        hit = SIDE_R.shoot(skin, (v.co.y, v.co.z))
        if hit and v.co.x < hit[0].x - .02:
            # Shallow along the door, whose inner panel is close behind.
            v.co.x = hit[0].x - .003 - .078 * (1 - smooth(-.66, -.50, v.co.y)) - .030 * (1 - smooth(-.46, .20, v.co.y))
    return tool


def attic():
    """Room inside the hoop, between the opening and the rear window: pale lining over a black shelf."""
    o = COACH.room(-.640, -.490, .840, wall=.050, lid=.030)
    o.data.materials.append(mat(ENAMEL))
    for f in o.data.polygons:
        f.material_index = 0 if f.normal.z < -.7 else 1
    return o


def shell(parts, panes, lifted):
    hull = COACH.hull()
    skin = Skin(hull)
    whole = hull.copy()
    whole.data = hull.data.copy()
    # Black sills, and the lift-out panel between the header and the hoop.
    blacken(hull, lambda c, n, z: z < SILL + .002 and -.82 < c.y < .84)
    blacken(hull, lambda c, n, z: (c.z > 1.052 or c.z > 1.03 and n.z > .45) and -.472 < c.y < .125, TIRE)
    cuts = [COACH.room(-.50, .74, .185, wall=.045, lid=.028)] + tub(ARCH_F, .48) + tub(ARCH_B, .48)
    if lifted:
        cuts.append(attic())
    for line in SIDE_GLASS[1 if lifted else 0:]:
        cuts += hole(rounded(line, .02))
    if lifted:
        cuts.append(prism(OPENING, "x", -1.2, 1.2, TRIM))
    cuts += [pocket(skin, FROM_TOP, rounded(SCREEN, .05), .10, TRIM, .09), pocket(skin, FROM_BACK, rounded(BACKLIGHT, .05), .16, TRIM, .09), pocket(skin, FROM_FRONT, rounded(MOUTH, .040), .13, TRIM, .05),
             pocket(skin, FROM_BACK, rounded(HOLLOW, .04), lambda p: dish(p[1]), PAINT, .05), pocket(skin, FROM_BACK, rounded(PLATE_BED, .04), lambda p: dish(p[1]) + .012, PAINT, .05),
             pocket(skin, FROM_BACK, rounded(box_of(-.268, .268, .363, .399), .017), .05, CABIN, .06)]
    cuts += both([duct(skin), pocket(skin, SIDE_R, rounded(LOUVRE, .012), .011, CABIN, .04, .03, False)])
    # Room for the tail pipes in the apron.
    pipes = rounded([(.283, .20, .001), (.289, .335, .010), (.316, .406, .030), (.446, .406, .030), (.473, .345, .010), (.480, .20, .001)], .02)
    cuts += both([prism(pipes, "y", -2.2, -1.72, CABIN)])
    lids(parts, cuts, skin)
    cuts += both([lamps(parts, whole, skin)])
    # The hollow between mouth and spoiler looks down, but is painted.
    carve(hull, cuts, under=-.9)
    # It is dark where the duct turns into the engine bay.
    blacken(hull, lambda c, n, z: n.y > .45 and -.72 < c.y < -.60 and .62 < c.z < .775 and abs(c.x) > .6)
    parts.append(hull)
    skin.cut = Skin(hull)
    right, clear = [], []
    for line in SIDE_GLASS[1 if lifted else 0:]:
        g, seal = glaze(skin, SIDE_R, rounded(line, .02), .022, sunk=.007)
        clear.append(g)
        right += seal
    g, seal = glaze(skin, FROM_TOP, rounded(SCREEN, .05), .018, None, .10, rubber=TIRE)
    panes.append(g)
    parts += seal
    g, seal = glaze(skin, FROM_BACK, rounded(BACKLIGHT, .05), .016, None, .10)
    panes.append(g)
    parts += seal
    panes += both(clear)
    flank(right, skin, lifted)
    parts += both(right)
    if lifted:
        parts += [rim(skin, lambda x, z, line=line: float(np.interp(z, [p[1] for p in line], [p[0] for p in line])), (.700, line[0][1])) for line in (OPENING[:3], OPENING[:2:-1])]
    # The rubber between the roof and its two neighbours.
    for y in () if lifted else (.120, -.462):
        parts.append(ribbon(skin, FROM_TOP, [(x, y) for x in np.linspace(-.475, .475, 21)], .014, TIRE, .0025, step=.06))
    # The door of the right-hand side has no maker's plate behind it. The left one has: "disegno di" and the name of the design house.
    left = badges.spot(skin, SIDE_L, (-.530, .416), out=Vector((-1, 0, .03)))
    parts += badges.label(left, .130, .023, "pininfarina", TRIM, RIM, .0115, .096, None, .003, slant=.3)
    # Aerial, pushed in.
    foot = FROM_TOP.shoot(skin, (.682, -1.660))[0]
    parts += [turned([(-.004, .020), (.005, .019), (.013, .012), (.014, 0)], 12, TIRE, foot, (.15, 0, 1)), turned([(.012, .0095), (.022, .0095), (.025, .007), (.034, .0065), (.037, 0)], 10, CHROME, foot, (.15, 0, 1))]
    cowl(parts, skin)
    return skin


def flank(right, skin, lifted):
    on_side = on(skin, SIDE_R)
    # The grille in the sail panels: a black panel, thin bright blades that lean and follow the bulge of the skin, and a round lock.
    for k in range(17):
        t = k / 16
        (y1, z1), (y0, z0) = ((-.549 - .375 * t, 0), (-.512 - .406 * t, .818 + .020 * t))
        z1 = float(np.interp(y1, [-.925, -.753, -.549], [.884, .970, 1.034]))
        rows = [[on_side(y0 + (y1 - y0) * s + h, z0 + (z1 - z0) * s, d) for h, d in ((-.0044, -.022), (-.0030, .0010), (.0030, .0010), (.0044, -.022))] for s in (0, .33, .67, 1)]
        right.append(sheet(rows, RIM, (-1, 0, 0)))
    at, nor, _ = SIDE_R.shoot(skin, (-.941, .850))
    right += [turned([(-.010, .013), (.001, .013), (.003, .011), (.003, 0)], 16, CHROME, at, nor), turned([(.003, .006), (.0036, 0)], 8, TRIM, at, nor)]
    right.append(ribbon(skin, SIDE_R, rounded(LOUVRE, .012), .014, TRIM, .002, True, .025, .002))
    right += [lip(skin, ARCH_F[4:-5], rise=.008, width=.040), lip(skin, ARCH_B[5:-4], rise=.008, width=.040)]
    # Rolled edge of the duct.
    right.append(ribbon(skin, SIDE_R, rounded(SCOOP, .02), .010, PAINT, .0010, True, .016, .003))
    front = [(.650, .760), (.690, .716), (.716, .640), (.728, .560), (.729, .487), (.716, .390), (.702, SILL)]
    rear = [(-.436, .796), (-.440, .740), (-.434, .624), (-.401, .487), (-.352, .395), (-.290, .320), (-.232, SILL)]
    # The engine lid takes the rear of the sail panels along: its edge runs down their face to the shoulder, and along that from the grille to the tail.
    lid = [(-.728, 1.085), (-.760, 1.062), (-.841, 1.026), (-.951, .977), (-1.053, .927), (-1.137, .882), (-1.222, .835)]
    right += [seam(skin, SIDE_R, line) for line in (front, rear)] + [ribbon(skin, SIDE_R, smooth_line(lid, 5), .005, TIRE, .002, step=.012)]
    right.append(ribbon(skin, FROM_TOP, smooth_line([(.702, -.984), (.686, -1.236), (.652, -1.631), (.637, -1.925), (.637, -1.944)], 5), .005, TIRE, .002, step=.03))
    # The black line along the waist.
    for a, b in ((2.045, 1.516), (.846, -.826), (-1.514, -1.900)):
        right.append(ribbon(skin, SIDE_R, [(a, WAIST), (b, WAIST)], .017, TRIM, .0022, step=.06, crown=.002))
    at, nor, _ = SIDE_R.shoot(skin, (-.330, .554))
    right += [turned([(-.002, .0145), (.003, .014), (.004, .010), (.003, .009), (.003, 0)], 14, CHROME, at, nor), turned([(.0032, .004), (.0036, 0)], 6, TRIM, at, nor)]
    # Side marker in front of the wheel. European cars have none at the rear.
    right.append(patch("markbed", skin, SIDE_R, rounded([(1.731, .534), (1.617, .534), (1.617, .562), (1.731, .562)], .004), TRIM, .002, .04))
    right.append(quad_lens(on_side, [(1.726, .537), (1.622, .537), (1.622, .559), (1.726, .559)], AMBER, .010, 0, 4))
    # The thick black frame of the window under the painted pillar, and the black post between the two windows: the paint ends in one straight line.
    right.append(ribbon(skin, SIDE_R, [(.160, pillar(.160) - .015), (.625, pillar(.625) - .013)], .028, TRIM, .0012, step=.05, crown=.003))
    right.append(patch("post", skin, SIDE_R, [(.108, 1.040), (.130, 1.064), (.145, 1.0657), (.40, .9053), (.40, .892), (.214, 1.000), (.346, .760), (.276, .760)], TRIM, .0018, .04))
    # Seal of the roof over the door, and the lever that opens it, at the foot of the hoop.
    if not lifted:
        right.append(ribbon(skin, SIDE_R, [(-.470, 1.058), (-.16, 1.066), (.125, 1.060)], .014, TRIM, .003, step=.04, crown=.003))
    right.append(strip(skin, SIDE_R, [(-.4395, .858), (-.4165, .772)], .030, .017, TRIM, .02))


def lids(parts, cuts, skin):
    """Bonnet, lamp covers and engine lid with their louvres."""
    parts += both([ribbon(skin, FROM_TOP, [(.4614, 1.768), (.4650, 1.482), (.6835, 1.482), (.6781, 1.768)], .0060, TIRE, .002, False, .02),
                   ribbon(skin, FROM_TOP, [(.425, .945), (.410, 1.950), (.405, 1.974), (.391, 1.986), (.36, 1.990), (0, 1.997)], .0050, TIRE, .002, False, .022)])
    lamp = lambda y: ((.4650 - .0037 * (y - 1.482) / .2905, .6835 - .0055 * (y - 1.482) / .2905))       # as wide as the opening for the lamps ahead of them
    engine = lambda y: (.214, float(np.interp(-y, [.70, .946, 1.386], [.432, .453, .500])))
    vents = [(lambda y: (-VENTS[0][0], VENTS[0][0]), *VENTS[0][1:], 0)]
    for k in SIDES:
        flip = lambda f, k=k: (lambda y: tuple(sorted(k * v for v in f(y))))
        vents += [(flip(lamp), *VENTS[1][1:], 0), (flip(engine), -1.386, -.712, 18, 1)]
    for wide, lo, hi, n, high in vents:
        (a0, b0), (a1, b1) = wide(lo), wide(hi)
        line = rounded([(a0, lo), (b0, lo), (b1, hi), (a1, hi)], .004, 2)
        cuts.append(pocket(skin, FROM_TOP, line, .020, CABIN, .066))
        # In front the sheet behind the slats stands proud of them, and shows its folded edge. On the engine lid the slats stand proud.
        a, b = wide(lo)
        shoot = lambda x, y: FROM_TOP.shoot(skin, (x, y))[0]
        if not high:
            parts.append(sheet([[shoot(x, lo + d) + Vector((0, 0, h)) for d, h in ((-.016, .0008), (-.003, .0045), (.0005, .0040), (.0015, -.014))] for x in np.linspace(a, b, 9)], PAINT, (0, 0, -1)))
        pitch, out = (hi - lo) / n, .005 if high else -.001
        for y in np.linspace(lo, hi, n, False):
            a, b = wide(y)
            slat = [[shoot(x, y + pitch * t) + Vector((0, 0, dz + (.012 if high else -.002))) for x in np.linspace(a - out, b + out, 4 if high else 5)] for t, dz in ((.08, -.004), (.12, .0055), (.26, .0060), (.95, -.010))]
            blade = sheet(slat, TRIM, (0, 0, -1))
            finish(blade, 14)
            parts.append(blade)
    # Between its louvres the engine lid is raised, with a step at the rear.
    rows = []
    for y, h in ((-1.412, -.002), (-1.400, .013), (-1.388, .019), *[(y, .020) for y in np.linspace(-1.30, -.75, 6)], (-.712, .012), (-.704, -.004)):
        rows.append([FROM_TOP.shoot(skin, (x, y))[0] + Vector((0, 0, min(h, g))) for x, g in ((-.2145, -.004), (-.2085, .014), (-.198, .020), (-.10, .020), (0, .021), (.10, .020), (.198, .020), (.2085, .014), (.2145, -.004))])
    raised = sheet(rows, PAINT, (0, 0, -1))
    finish(raised, 30)
    parts.append(raised)


# --- The lamps that rise ---------------------------------------------------------------------------
# Measured in a photo of a car with its lamps up, taken from its front corner, and compared with two of a second one. All of it as it stands there, raised.
HINGE = (1.733, .643, 52.4)
LID = [(.4613, 1.7725), (.4545, 1.9905), (.6715, 1.9870), (.6780, 1.7725)]        # the opening, from above: rear inner, front inner, front outer and rear outer corner
FACE = (.4650, .6680, 1.9130)                              # the plate around the lamp: from, to, and its place along the car at the height of the lamp's middle
LEANING = math.radians(5)
EYE = (.5675, .7185)
APRON = 1.9800                                             # a painted plate goes on before the lamp and fills the opening
UP = []


def lamps(parts, whole, skin):
    """Lids, housings and lamps. Returns the solid that makes room for them."""
    up = PopUp(*HINGE, skin)
    UP[:] = [up]
    a, b, c, d = LID
    round_ = lambda t, reach, r=.022: r - math.sqrt(max(r * r - max(r - min(t, 1 - t) * reach, 0) ** 2, 0))       # how far a rounded corner stands back
    cut_ = up.well(rounded([(*a, .001), (*b, .022), (*c, .022), (*d, .001)], .02, 5))
    k = [0, .012, .035, .07, .115, .25, .42, .58, .75, .885, .93, .965, .988, 1]
    gap = .0046
    line = lambda p, q, e, corner=0: [(p[0] + gap + (q[0] - p[0] - 2 * gap) * t, p[1] + e + (q[1] - p[1]) * t - corner * round_(t, q[0] - p[0])) for t in k]
    # Flush with the bonnet, and rolled down in front.
    fold = Curve((0, 0), (.84, 0), (.90, -.0008), (.95, -.0026), (1, -.0062))
    right = up.lid(whole, line(a, d, .0040), line(b, c, -.0018, 1), 6, lambda x, y, t: fold(t), (.88, .92, .96), lambda t: .010 if t < .97 else .003)
    x0, x1, y0 = FACE
    x, z = EYE
    r, tall = .012, math.tan(LEANING)
    turn = lambda x, a0, a1: [(x + r * math.cos(t), y0 - r + r * math.sin(t)) for t in np.linspace(a0, a1, 5)]
    ground = lambda x_, y: up.on(x_, y).z
    # Behind, the cheeks end in the air: one looks below the lid from there, against a dark wall.
    foot = lambda x_, y: .560 if y > 1.784 else up.above(x_, y) - .006 - .030 * smooth(1.744, 1.784, y)
    lean = dict(lean=LEANING, middle=z)
    house = [up.cheek([*turn(x0 + r, math.pi / 2, math.pi), (x0, 1.7835), (x0, 1.742)], foot, step=.02, **lean), up.cheek([(x1, 1.742), (x1, 1.7835), *turn(x1 - r, 0, math.pi / 2)], foot, step=.02, **lean)]
    rear = [Vector((x_, 1.752, up.above(x_, 1.752, .004))) for x_ in (x0, x1)]
    house.append(sheet_of([*rear, Vector((x1, 1.790, .580)), Vector((x0, 1.790, .580))], (0, 1, 0), TIRE))
    level = ground(x, y0) - .009       # of the apron, where it leaves the plate
    house.append(up.front(x0 + r, x1 - r, y0, y0, lambda x_: level - .012, [(x, z, .0890)], lean=LEANING))
    house += up.lamp((x, y0, z), .0765, True, RIM, .0050, TIRE, .0075, .014, .0125, 15, 0, LEANING, plain=True)
    # The apron, a sheet with a folded edge.
    front = [(b[0] + .005 + (c[0] - b[0] - .010) * t, APRON - round_(t, c[0] - b[0] - .010, .020)) for t in k]
    back = [(b[0] + .007 + (c[0] - b[0] - .013) * t, 1.840) for t in k]
    rows = [[Vector((*Vector(p).lerp(Vector(q), t), 0)) for p, q in zip(back, front)] for t in (0, .5, .75, .9, 1)]
    for row in rows:
        for p in row:
            p.z = ground(p.x, p.y) - .0025 - .0065 * smooth(1.950, 1.925, p.y)
    house.append(sheet(rows, PAINT, (0, 0, -1), "apron"))
    finish(house[-1], 30)
    edge = [*[row[0] for row in rows], *rows[-1][1:-1], *[row[-1] for row in rows[::-1]]]
    house.append(sheet([edge, [p - Vector((0, 0, .012)) for p in edge]], PAINT, (0, 0, -1), "skirt"))
    mid = sum(edge, Vector()) / len(edge)
    if sum((p.center - mid).xy.dot(p.normal.xy) * p.area for p in house[-1].data.polygons) < 0:
        house[-1].data.flip_normals()
    finish(house[-1], 50)
    # Two screws on the outer cheek.
    for h in (.753, .664):
        house.append(turned([(0, .0045), (.0015, .0040), (.0018, 0)], 8, TRIM, (x1, 1.885, h), (1, 0, 0)))
    right += up.stow(up.under(house, .002))
    parts += both(right)
    return cut_


def cowl(parts, skin):
    """The black gap between the bonnet and the screen, the edge of the bonnet over it, and the wipers, which start in two notches of that edge."""
    foot = [(x, FOOT(abs(x))) for x in np.linspace(-.425, .425, 15)]
    parts.append(patch("cowl", skin, FROM_TOP, COWL + foot, TIRE, .0022, .04))
    edge = [Vector(p) for p in smooth_line(COWL, 3)]
    shoot = lambda p: FROM_TOP.shoot(skin, (p.x, p.y))[0]
    parts.append(sheet([[shoot(p + Vector((0, d))) + Vector((0, 0, h)) for d, h in ((.030, .0006), (.008, .0050), (.001, .0058), (-.001, .0040), (0, -.004))] for p in edge], PAINT, (0, 0, -1)))
    glass = on(skin, FROM_TOP)
    for (x, y), tip, blade in (((.015, 1.010), (.300, .775), ((.215, .860), (.625, .665))), ((-.362, .984), (.020, .795), ((.215, .790), (-.215, .795)))):
        # A black boss and a tapering arm, bent over the edge of the bonnet, with the blade across its end.
        a, b = Vector((x, y)), Vector(tip)
        parts.append(turned([(-.012, .013), (.008, .012), (.012, .008), (.012, 0)], 10, TRIM, glass(x, y, 0), (0, 0, 1)))
        line = [a.lerp(b, t) for t in (0, .14, .30, .60, 1)]
        parts.append(tube([glass(p.x, p.y, h) for p, h in zip(line, (.010, .020, .022, .022, .016))], .0050, TRIM, 5))
        c, d = Vector(blade[0]), Vector(blade[1])
        parts.append(tube([glass(*c.lerp(d, t), .008) for t in np.linspace(0, 1, 9)], .0045, TIRE, 5))
        parts.append(tube([glass(*c.lerp(d, t), .017) for t in np.linspace(.22, .78, 5)], .0035, TRIM, 4))


def along(path, x):
    """How far a path from the side to the middle has come at the half width x."""
    return float(np.interp(-x, [-p[0] for p in path], [p[1] for p in path]))


NOSE_BAR = [(.674, 2.086), (.672, 2.118), (.658, 2.142), (.632, 2.153), (.560, 2.161), (.500, 2.167), (.440, 2.172), (.395, 2.176), (.345, 2.180), (.200, 2.190), (0, 2.196)]
TAIL_BAR = [(.781, -1.890), (.790, -1.930), (.788, -1.978), (.768, -2.010), (.735, -2.027), (.500, -2.037), (.250, -2.042), (0, -2.045)]


def bumper(front, level=None):
    """In front a flat bar that closes the mouth from above, deeper where the indicators sit in it. At the rear a thicker one with slanted faces."""
    def nose(p, i, n):
        a = abs(p.x)
        foot, k = .486 - .033 * smooth(.340, .392, a), 1 - .5 * smooth(.58, .66, a)
        prof = [(.5345, .050), (.5330, .028), (.5210, .004), (.5130, 0), (foot + .014, 0), (foot + .003, .005), (foot, .014), (foot, .080)]
        return [(z, d * k) for z, d in ([prof[j] for j in (0, 2, 4, 7)] if level else prof)]
    tail = [(.544, .090), (.544, .045), (.535, .022), (.518, 0), (.480, .006), (.456, .014), (.434, .050), (.430, .100)]
    if level:
        tail = [tail[j] for j in ((0, 1, 3, 5, 7) if level == "far" else (0, 3, 5, 7))]
    half = NOSE_BAR if front else TAIL_BAR
    if level:
        half = [half[j] for j in (((0, 2, 5, 7, 8, 10) if level == "far" else (0, 3, 10)) if front else ((0, 2, 4, 7) if level == "far" else (0, 3, 7)))]
    return wrap(plan(half, 0 if level else 3), nose if front else tail, TRIM)


def face(parts, skin):
    blade = bumper(True)
    parts.append(blade)
    # Bright wires set back in the dark mouth, four across and seven upright, with the horse in front of them. A lamp at either end, all below the bumper.
    y0 = 2.052
    for z, x in ((.4545, .372), (.4275, .448), (.4010, .448), (.3750, .446)):
        rows = [[Vector((u, y0 - .10 * u * u + d, z + h)) for d, h in ((-.034, .008), (0, .0024), (.0014, 0), (0, -.0024), (-.034, .003))] for u in np.linspace(-x, x, 7)]
        parts.append(sheet(rows, RIM, (0, -1, 0)))
    for x in np.linspace(-.363, .363, 7):
        y = y0 - .10 * x * x + .005
        parts.append(sheet([[Vector((x + h, y + d, z)) for h, d in ((-.0022, -.012), (0, .0015), (.0022, -.012))] for z in (.352 + .02 * x * x, .492)], RIM, (0, -1, 0)))
    parts += badges.horse(badges.Place((0, y0 + .014, .400), (0, 1, 0)), .086, RIM, 0, .006)
    right = []
    # The driving lamps: a clear glass with round lower corners, a round reflector behind it.
    lamp = Matrix.Translation((.5365, 2.036, .412)) @ Matrix.Rotation(-.11, 4, "Z")
    shape = rounded([(-.077, -.038, .020), (.077, -.038, .020), (.077, .045, .008), (-.077, .045, .008)], .02, 4)
    ring = lambda k, y: [lamp @ Vector((x * k, y, z * k)) for x, z in shape]
    bowl = loft([ring(.80, -.050), ring(1.0, -.020), ring(1.045, .004), ring(1.0, .010)], TRIM)
    right.append(bowl)
    lens = quad_lens(lambda u, v, d: lamp @ Vector((u, .006 + d, v)), [(-.071, -.033), (.071, -.033), (.071, .042), (-.071, .042)], LAMP, .007, 9)
    frost(lens, 6)
    right.append(lens)
    # Indicator and side light in one glass at the end of the bumper.
    b = on(Skin(blade), FROM_FRONT)
    right.append(patch("lampbed", Skin(blade), FROM_FRONT, rounded(box_of(.434, .640, .4715, .5325), .006), TIRE, .0016, .05))
    right += [quad_lens(lambda u, v, d: b(u, v, d + .002), box_of(.5085, .636, .4745, .5300), AMBER, .006, 9, 5),
              quad_lens(lambda u, v, d: b(u, v, d + .002), box_of(.438, .5065, .4745, .5300), REFLECTOR, .006, 5, 5)]
    parts += both(right)
    # Three long slots under the mouth.
    for a, c, z in ((-.418, -.180, .3175), (-.117, .117, .3165), (.180, .418, .3175)):
        parts.append(patch("slot", skin, FROM_FRONT, rounded(box_of(a, c, z - .0095, z + .0095), .009), TRIM, .0015, .04))
    parts += straps(parts, (0, 2.052, .246)) + plate(Vector((0, 2.052, .246)), False, (.400, .084), RIM)
    # The yellow shield at the tip of the nose, with a small painted hood over it.
    place = badges.spot(skin, FROM_TOP, (0, 2.090))
    parts += badges.ferrari_shield(place, .066, wide=.53)
    parts.append(badges.plate(place, badges.slab_of(.040, .006, y=.0365), PAINT, -.002, .006))


def plate(at, back, size, edge):
    """A number plate. Its characters count as lettering: from 16 m on a lone X was left of them."""
    out = number_plate(at, back, TRIM, PLATE, size, edge, PLATE_TEXT)
    return out[:-1] + badges.marked(2)(lambda: out[-1:])()


def rear(parts, skin):
    parts.append(bumper(False))
    right = []
    for x, z, m, eye in ((.494, .704, TAIL, TAIL), (.654, .702, AMBER, REFLECTOR)):
        # Each lamp is a drum in a rubber ring, and stands out of the hollow as far as the rim.
        at = FROM_BACK.shoot(skin, (x, z))[0] + Vector((0, dish(z), 0))
        put = lambda prof, n, mat_: turned(prof, n, mat_, at, (0, -1, 0))
        right += [put([(-.012, .0800), (.008, .0800), (.012, .0770), (.008, .0715)], 24, TRIM), put([(.002, .0735), (.031, .0735), (.0365, .0705), (.0385, .0640), (.0385, .0335)], 24, m),
                  put([(.0380, .0350), (.0410, .0335), (.0410, .0310), (.0385, .0305)], 18, RIM if m == AMBER else TAIL), put([(.0380, .0315), (.0405, .0290), (.0415, .0150), (.0415, 0)], 18, eye)]
        right += badges.marked(6)(lambda: [put([(.0370, r + .0020), (.0398, r), (.0370, r - .0020)], 22, m) for r in (.045, .057)])()       # nobody sees them from 16 m on
    # Paired pipes, cut off at a slant.
    for x in (.347, .417):
        pipe = [turned(prof, 16, m, (x, -2.018, .353), (0, -1, 0)) for prof, m in (([(-.250, .0315), (0, .0315), (.002, .0300), (-.002, .0280), (-.070, .0280)], CHROME), ([(-.068, .0285), (-.066, 0)], CABIN))]
        for o in pipe:
            for v in o.data.vertices:
                if v.co.y < -1.90:
                    v.co.y -= (v.co.z - .353) * .45
        right += pipe
    # A thin pad lies on each end of the bumper.
    right.append(box((.520, -1.970, .5495), (.470, .046, .022), TRIM, .008, 2))
    parts += both(right)
    # It is black under the lip of the engine lid.
    lip_z = lambda x: .8225 - .043 * x * x
    line = [(x, lip_z(x)) for x in np.linspace(-.632, .632, 13)] + [(x, lip_z(x) - .016) for x in np.linspace(.632, -.632, 13)]
    parts.append(patch("shadow", skin, FROM_BACK, line, TIRE, -.031, .08))
    floor = lambda x, z: badges.spot(skin.cut, FROM_BACK, (x, z))
    parts += badges.horse(floor(-.337, .684), .074, CHROME, 0, .004)
    parts += badges.shadowed(floor(.327, .6880), "308", .030, .084, PLATE, bold=.03)
    parts += badges.shadowed(floor(.343, .6560), "quattrovalvole", .0135, .156, RIM, bold=.01, slant=.15, fine=1)
    parts += badges.ferrari_word(badges.spot(skin, FROM_TOP, (0, -1.797), True), .204, CHROME, 0, .003, .76)
    at = FROM_BACK.shoot(skin, (0, .705))[0]
    parts += plate(at + Vector((0, dish(.705) - .004, 0)), True, (.500, .106), TRIM)
    # The silencer below, and what else is dark there.
    parts += [tube([(-.40, -1.76, .300), (-.36, -1.76, .300), (.36, -1.76, .300), (.40, -1.76, .300)], .066, PLASTIC, 12), box((0, -1.700, .330), (1.20, .16, .110), TRIM, .030, 2)]


def wing():
    """The black wing on the hoop. It rests on the two sail panels, with a gap under its front edge."""
    half = [(0, -.749, 1.137, -.897, 1.118), (.16, -.749, 1.1365, -.899, 1.1175), (.30, -.750, 1.134, -.906, 1.114), (.40, -.753, 1.128, -.915, 1.107), (.452, -.751, 1.120, -.923, 1.096), (.490, -.754, 1.102, -.932, 1.079),
            (.514, -.757, 1.080, -.939, 1.058), (.530, -.760, 1.058, -.945, 1.036)]
    rows = []
    for x, y0, z0, y1, z1 in [(-r[0], *r[1:]) for r in half[:0:-1]] + half:
        a, b = Vector((x, y0, z0)), Vector((x, y1, z1))
        inward = Vector((-math.copysign(smooth(.38, .50, abs(x)), x), 0, -1)).normalized()
        rows.append([a + inward * .010, a + inward * .002, a.lerp(b, .06), a.lerp(b, .5) + Vector((0, 0, .004)), a.lerp(b, .95), b + inward * .003, b + inward * .013, a.lerp(b, .5) + inward * .020])
    m = len(rows[0])
    faces = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(len(rows) - 1) for k in range(m)]
    o = solid(make("wing", [v for r in rows for v in r], faces + [list(range(m)), list(range((len(rows) - 1) * m, len(rows) * m))], TIRE))
    finish(o, 40)
    return o


def mirrors():
    """Round black housings on a ribbed neck, with a small yellow shield."""
    shell_ = box((0, 0, 0), (.160, .108, .106), TRIM, .040, 4)
    for v in shell_.data.vertices:
        k = 1 - .42 * smooth(-.015, -.080, v.co.x)
        v.co.y, v.co.z = v.co.y * k, v.co.z * k - .010 * smooth(-.015, -.080, v.co.x)
    glass = box((.006, -.0535, 0), (.128, .006, .080), REFLECTOR, .003, 1)
    place = Matrix.Translation((.868, .490, .792)) @ Matrix.Rotation(-.22, 4, "Z")
    for o in (shell_, glass):
        o.data.transform(place)
    neck = turned([(-.010, .031), (.004, .031), (.008, .024), (.014, .029), (.020, .022), (.026, .027), (.032, .020), (.038, .025), (.044, .018), (.070, .018)], 14, TRIM, (.744, .520, .752), (.86, -.16, .42))
    badge = badges.Place(place @ Vector((-.006, .0538, -.012)), place.to_3x3() @ Vector((0, 1, 0)))
    horse = badges.horse(badge, .013, TRIM, .0008, .0013)
    for o in horse:
        for m in o.data.attributes["badge"].data:
            m.value = 2      # as small as a letter: from 16 m on it is left out like one
    return both([shell_, glass, neck, badges.plate(badge, badges.slab_of(.013, .024), YELLOW, 0, .001), *horse])


def open_cabin():
    """What one looks into without the roof: the doors' pale trim and black arm rests, and the roof under its cover behind the seats."""
    ledge = lambda y: float(np.interp(y, [-.419, .276], [.799, .766]))
    inner = lambda y, z, d: Vector(COACH.warp(COACH.flank(y)(z) - .045 - d, y, z))
    rows = []
    for y in np.linspace(-.425, .325, 8):
        z = ledge(y)
        lip = inner(y, z - .012, .012)
        rows.append([inner(y, h, .006) for h in (.40, .56, .68)] + [inner(y, z - .035, .012), lip + Vector((.002, 0, .012)), lip + Vector((.008, 0, .0165)), lip + Vector((.032, 0, .0165)), lip + Vector((.034, 0, .006))])
    rows = [[r[3]] * 8 for r in rows[:1]] + rows + [[r[3]] * 8 for r in rows[-1:]]      # closed at both ends
    trim = sheet(rows, ENAMEL, (1, 0, -.5))
    arm = tube([inner(y, z, .030) for y, z in ((.340, .715), (.22, .660), (.02, .565), (-.16, .492))], .027, TRIM, 8)
    # On the console a black panel with its switches, and two gauges ahead of the gear lever. The horse on the steering wheel.
    parts = [box((0, -.045, .350), (.118, .190, .006), TRIM, .002, 1)] + [box((x, y, .355), (.014, .030, .008), RIM, .002, 1) for x in (-.036, 0, .036) for y in (-.090, -.010)]
    for x in (-.038, .038):
        parts += [turned([(-.004, .034), (.006, .034), (.008, .030), (.005, .028)], 16, RIM, (x, .240, .350), (0, -.25, 1)), turned([(.004, .029), (.0055, 0)], 16, TRIM, (x, .240, .350), (0, -.25, 1))]
    tilt = Vector((0, -math.sin(1.121), math.cos(1.121)))
    parts += badges.ferrari_cap(badges.Place(Vector((-SEAT_AT[0], SEAT_AT[1] + .303, SEAT_AT[2] + .379)) + tilt * .0265, tilt), .026)
    return parts + both([trim, arm]) + [box((0, -.425, .520), (1.16, .046, .560), TRIM, .018, 2, rot=(.10, 0, 0)), tube([(0, .176, 1.100), (0, .164, 1.040)], .006, TRIM, 6)]


def interior(parts, lifted):
    seats = []
    cockpit(seats, *SEAT_AT, True, spokes=TRIM, console=ENAMEL)
    for o in seats:
        for v in o.data.vertices:       # the cushions rest on the floor
            v.co.z = max(v.co.z, .196)
    parts += seats
    parts += [box((0, .02, .190), (1.36, 1.2, .02), CABIN), box((0, -.470, .600), (1.24, .02, .50), CABIN), box((0, .160 if lifted else .100, 1.030), (.18, .026, .050), TRIM, .012, 3)]
    if lifted:
        parts += open_cabin()
    for x in (-.032, 0, .032):
        parts.append(box((x, .122, .362), (.008, .099, .003), TRIM, .001, 1))


def star_wheel():
    """A silver disc behind a stepped rim, with five windows between broad spokes. Each spoke has a sunken pad, and five nuts stand in a scalloped hub."""
    tire = [(.087, .205), (.103, .222), (.108, .256), (.105, .282), (.089, .306), (.067, .316), (.036, .316), (.033, .310), (.030, .316)]
    face_at, deep = .070, .058
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.030, 0, None), (.030, .100, CABIN), (.022, .140, TRIM), (deep, .1485, TRIM), (face_at, .149, PLATE), (face_at + .002, .160, PLATE), (.084, .1665, PLATE), (.086, .1835, PLATE), (.092, .1865, PLATE),
                   (.096, .2060, PLATE), (.093, .2115, PLATE), (-.088, .2115, TRIM), (-.088, 0, TRIM)], 24)]
    out = badges.Place((face_at, 0, 0), (1, 0, 0))
    turn = lambda line, a: [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in line]
    r = .1365
    window = [tuple(p) for p in rounded([(.0885, 0, .006), (r * math.cos(.375), r * math.sin(.375), .008), (r * 1.035, 0, .06), (r * math.cos(.375), -r * math.sin(.375), .008)], .006, 1)]
    pad = [tuple(p) for p in rounded([(.0735, -.036, .005), (.0815, 0, .030), (.0735, .036, .005), (.137, .0215, .009), (.137, -.0215, .009)], .006, 1)]
    five = [math.tau * k / 5 for k in range(5)]
    disc = badges.plate(out, [badges.circle(.1495, 30)] + [turn(window, a + math.pi / 5) for a in five] + [turn(pad, a) for a in five], PLATE, -.012, .0)
    floors = [badges.plate(out, [tuple(p) for p in turn([(x * 1.0 + (x - .105) * .06, y * 1.06) for x, y in pad], a)], PLATE, -.0030, -.0030) for a in five]
    scallop = [((.0655 + .0045 * math.cos(5 * a)) * math.cos(a), (.0655 + .0045 * math.cos(5 * a)) * math.sin(a)) for a in np.linspace(0, math.tau, 30, False)]
    parts += [disc, *floors, badges.plate(out, scallop, PLATE, -.001, .0045)]
    parts.append(spin([(face_at + .0125, 0, None), (face_at + .0125, .0275, PLATE), (face_at + .0135, .0290, PLATE), (face_at + .0125, .0320, PLATE), (face_at + .004, .0350, PLATE)], 18))
    for a in five:
        c = (.0555 * math.cos(a), .0555 * math.sin(a))
        parts += [spin([(face_at + .0052, 0, None), (face_at + .0052, .0180, TRIM)], 10, c), spin([(face_at + .0165, 0, None), (face_at + .0165, .0080, CHROME), (face_at + .0135, .0125, CHROME), (face_at + .005, .0130, RIM)], 6, c)]
    parts += badges.ferrari_cap(badges.Place((face_at + .0128, 0, 0), (1, 0, 0)), .0270)
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def traffic(level, lifted):
    if level == "far":
        stations = [REAR, -1.86, -1.50, -1.10, -.72, -.665, -.60, -.47, .125, .20, .66, .92, 1.13, 1.45, 1.80, 2.06, FRONT]
    else:
        stations = [REAR, -1.70, -1.10, -.72, -.66, -.47, .125, .20, .66, .96, 1.25, 1.75, FRONT]
    if lifted:      # the faces of the opening take the place of these
        stations = [y for y in stations if y not in ((-.60,) if level == "far" else (-1.70, .20))]
    parts, hull = light(COACH, level, stations, (ARCH_F, ARCH_B), [], [], .48)
    if lifted:
        cut(hull, [prism(OPENING, "x", -1.2, 1.2, CABIN)])
        if level == "tiny":     # open down to the floor: it casts the shadow of the near car too, and would keep the sun off its seats
            cut(hull, [prism(box_of(-.640, .640, .188, .802), "y", -.415, .245, CABIN)])
    else:
        blacken(hull, lambda c, n, z: c.z > 1.06 and -.46 < c.y < .125, TIRE)
    k = 2 if level == "far" else 1
    parts += [decal(hull, FROM_TOP, rounded(SCREEN, .05, k), GLASS, .008), decal(hull, FROM_BACK, rounded(BACKLIGHT, .05, k), GLASS, .008), decal(hull, FROM_FRONT, box_of(-.680, .680, .355, .535), TRIM),
              *both([decal(hull, FROM_TOP, [(.214, -1.386), (.500, -1.386), (.440, -.80), (.214, -.80)], TIRE)]), decal(hull, FROM_TOP, box_of(-.355, .355, 1.686, 1.783), TIRE), decal(hull, FROM_BACK, box_of(-.25, .25, .652, .758), TRIM)]
    window = [(.310, .768), (.150, 1.030), (.612, .766)] if lifted else [(-.419, .800), (-.465, 1.045), (.135, 1.045), (.612, .766)]
    right = [decal(hull, SIDE_R, window, GLASS), decal(hull, SIDE_R, [p[:2] for p in LOUVRE], TRIM), decal(hull, FROM_TOP, box_of(.462, .678, 1.485, 1.776), TIRE)]
    right += [decal(hull, SIDE_R, [p[:2] for p in (SCOOP[0], (-.500, .764), (-.540, .628), SCOOP[8])], TRIM), decal(hull, SIDE_R, [(-.82, .180), (.84, .180), (.84, SILL), (-.82, SILL)], TRIM)]
    n = 8 if level == "far" else 6
    for x, m in ((.494, TAIL), (.654, AMBER)):
        right.append(decal(hull, FROM_BACK, [(x + .077 * math.cos(b), .703 + .077 * math.sin(b)) for b in np.linspace(0, math.tau, n, False)], m, .008))
    front, tail = bumper(True, level), bumper(False, level)
    right.append(decal(front, FROM_FRONT, box_of(.438, .636, .468, .532), AMBER, .005))
    right.append(decal(hull, FROM_FRONT, box_of(.462, .612, .378, .450), LAMP, .012))
    if level == "far":
        on_side = on(Skin(hull), SIDE_R)
        right += [sheet([[on_side(y, WAIST + h, .010) for h in (-.010, .010)] for y in ys], TRIM, (-1, 0, 0)) for ys in ((1.96, 1.80, 1.53), (.84, .20, -.60, -.82), (-1.53, -1.85))]
        right += [box((.866, .490, .792), (.156, .090, .100), TRIM)]
        if not lifted:
            right.append(box((.351, -.380, .880), (.280, .110, .140), ENAMEL))
    if lifted:
        # The seats stand a little behind the real ones, whose front they would shade.
        right += [box((.351, -.355, .815), (.440, .100, .110), ENAMEL), box((.351, -.380, .880), (.280, .110, .140), ENAMEL)] if level == "far" else [box((.351, -.370, .600), (.380, .070, .640), ENAMEL)]
    right += UP[0].light([(.460, 1.778), (.674, 1.778), (.668, 1.975), (.460, 1.975)], .56, 1.915, [(*EYE, .077, True)], level)
    if WING:
        parts.append(loft([[Vector((x, y, z)) for y, z in ((-.750, h), (-.900, h - .022), (-.880, h - .040))] for x, h in ((-.525, 1.062), (-.42, 1.128), (.42, 1.128), (.525, 1.062))], TIRE))
    return parts + both(right) + [front, tail, box((0, -1.720, .320), (1.10, .16, .11), TRIM), box((0, 2.052, .246), (.40, .012, .084), TRIM)]


def build(lifted):
    parts, panes = [], []
    skin = shell(parts, panes, lifted)
    face(parts, skin)
    rear(parts, skin)
    interior(parts, lifted)
    parts += mirrors()
    if WING:
        parts.append(wing())
    return done(parts, panes, star_wheel())


def export(name, lifted=False):
    global PLATE_TEXT
    PLATE_TEXT = "594 FVY 75" if lifted else "592 FVX 75"
    def bright(p):
        # Painted hollows: the tail, and the fold between mouth and spoiler.
        if p.y < -1.80 and .60 < p.z < .83:
            return .55
        if p.y > 1.80 and .26 < p.z < .348:
            return .45
        # Without the roof the sky lights the seats. Their corners lie inside each other and know nothing of it.
        return .60 + .25 * smooth(.20, .80, p.z) if lifted and abs(p.x) < .66 and -.47 < p.y < .34 and p.z < .82 else 0

    run(Spec(name, AXLE, RADIUS, TIRE_W, TRACK, LIP, lambda p: True, lift=.020, bright=bright, far_only=lambda level: traffic(level, lifted), disc=PLATE, far_glass=False,
             popup=(*HINGE, (EYE[0], FACE[2], EYE[1]))), lambda: build(lifted))


if __name__ == "__main__":
    export("targa")
