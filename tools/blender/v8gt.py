"""Late seventies 5.3-litre V8 grand tourer. Run as in carkit.py.

Measured in eight photos at once, with their cameras solved together. What makes the shape: a long low bonnet with a wide closed
power bulge; round lamps deep in bowls under the crests of the wings; between them a nose that comes forward, parted from the
wings by a valley on either side and with a blank panel in a bright stepped frame where others have a grille; a one-piece
apron below a slim bumper; and one unbroken surface from the roof past the rear window into the haunches, that ends in a
turned-up lip.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from coachwork import *
from grand_touring import alloy, cockpit

AXLE, TRACK, RADIUS, TIRE_W, LIP = 1.305, .750, .342, .235, .207
FRONT, REAR = 2.180, -2.392
PLATE_TEXT = "2468 RK 75"
CENTRE = Curve((REAR, .916), (-2.36, .911), (-2.31, .902), (-2.25, .899), (-2.18, .905), (-2.07, .930), (-1.96, .970), (-1.856, 1.018), (-1.743, 1.062), (-1.50, 1.141), (-1.30, 1.204),
               (-1.155, 1.249), (-1.05, 1.270), (-.90, 1.293), (-.70, 1.311), (-.40, 1.322), (-.16, 1.315), (-.07, 1.303), (.01, 1.277), (.17, 1.200), (.46, 1.024), (.585, .944),
               (.625, .927), (.70, .919), (.945, .917), (1.13, .912), (1.32, .902), (1.45, .890), (1.585, .867), (1.69, .844), (1.81, .817), (1.906, .797), (2.007, .772), (2.06, .757),
               (2.10, .744), (2.15, .725), (FRONT, .711))
WIDTH = Curve((REAR, .742), (-2.32, .768), (-2.20, .800), (-2.00, .836), (-1.80, .864), (-1.60, .882), (-1.305, .895), (-.90, .882), (-.50, .874), (0, .871), (.40, .873), (.70, .881),
              (1.00, .889), (1.305, .893), (1.60, .876), (1.85, .840), (1.98, .816), (2.08, .790), (FRONT, .756))
BOTTOM = Curve((REAR, .528), (-2.20, .474), (-1.90, .398), (-1.76, .360), (-1.62, .225), (1.60, .215), (1.80, .207), (2.05, .201), (FRONT, .188))


def sill(y):
    """Upper edge of the bright sill. It rises a little towards the rear, like the belt."""
    return .357 - .0135 * y


def w(inward, tail=0.0, nose=0.0):
    return lambda y: WIDTH(y) - inward - tail * smooth(-.95, -2.1, y) - nose * smooth(.9, FRONT, y)


def low(inward):
    """Below the doors the sides turn under; the apron in front and the tail go straight down."""
    return lambda y: WIDTH(y) - inward * (1 - smooth(1.50, 1.74, y)) * (1 - .8 * smooth(-1.74, -1.96, y))


def tuck(z):
    return lambda y: max(BOTTOM(y) + (z - .215) * .5, z + sill(y) - .357)


# Behind the doors the narrow shelf below the windows widens into a level shoulder. The sail panel comes down on it from a crisp ridge beside the rear window
# and leaves a soft hollow at its foot. Hollow and shoulder start at the corner of the quarter window and fan out: one meets the lid, the other the corner of the tail.
SHELF_Z = Curve((REAR, .899), (-2.36, .894), (-2.31, .886), (-2.25, .884), (-2.20, .892), (-2.12, .909), (-2.07, .920), (-1.96, .933), (-1.815, .942), (-1.60, .946), (-1.40, .945), (-1.20, .938), (-.85, .931), (.38, .905))
SHELF_X = Curve((-1.60, .786), (-1.10, .790), (-.85, .792), (.38, .818), (.70, .806))
HOLLOW = Curve((REAR, .622), (-2.20, .628), (-2.12, .642), (-2.05, .664), (-1.85, .708), (-1.60, .748), (-1.30, .765), (-1.00, .770))
RIDGE = Curve((REAR, .604), (-2.05, .611), (-1.85, .623), (-1.60, .633), (-1.35, .639), (-1.05, .632), (-.90, .616))


def behind_doors(front, back):
    """A curve that changes over from one to the other along the quarter window."""
    def f(y):
        k = smooth(-1.00, -1.45, y)
        return at(front, y) * (1 - k) + (at(back, y) * k if k else 0)
    return f


def shoulder(inset):
    """Half width of the round shoulder over the rear wheels, which gets sharper towards the tail."""
    return lambda y: WIDTH(y) - inset * (1 - .75 * smooth(-1.90, -2.33, y))


def shelf(rise):
    return lambda y: SHELF_Z(y) + rise


def sail(t, z, x, dip=0.0):
    """A line at the side of the cabin: (z, x) beside the windows, the share t of the way from the hollow up to the ridge behind them."""
    foot = .012

    def back_z(y):
        return SHELF_Z(y) + foot + t * max(top(RIDGE(y), y) - SHELF_Z(y) - foot, .012)

    # The cabin tapers from the windscreen back.
    return (behind_doors(z, back_z),
            behind_doors(lambda y: x + .030 * (1 - t) * smooth(-.50, .30, y), lambda y: HOLLOW(y) + t * (RIDGE(y) - HOLLOW(y)) - dip))


LINES = [Line(BOTTOM, low(.125), 1), Line(tuck(.256), low(.095), 2, fine=True), Line(tuck(.351), low(.075), 1, True), Line(tuck(.360), low(.060), 1), Line(tuck(.380), low(.051), 2, fine=True),
         Line(lambda y: max(BOTTOM(y) + .10, .455), low(.016), 3), Line(lambda y: max(BOTTOM(y) + .118, .605), w(0), 3), Line(.720, w(.004, 0, .010), 2),
         Line(.800, behind_doors(w(.020, 0, .026), shoulder(.012)), 2), Line(shelf(-.070), behind_doors(lambda y: SHELF_X(y) + .046, shoulder(.022)), 2),
         Line(shelf(-.030), behind_doors(lambda y: SHELF_X(y) + .021, shoulder(.042)), 2), Line(shelf(-.012), behind_doors(lambda y: SHELF_X(y) + .008, shoulder(.062)), 1, fine=True),
         Line(SHELF_Z, behind_doors(SHELF_X, shoulder(.088)), 1, True), Line(shelf(.003), behind_doors(lambda y: .778 + .030 * smooth(-.50, .30, y), lambda y: HOLLOW(y) + .017), 1, fine=True),
         Line(*sail(0, .943, .760), 3), Line(*sail(.5, 1.100, .694, .007), 4), Line(*sail(.92, 1.240, .636), 2), Line(*sail(1.06, 1.300, .614), 1), Line(*sail(1.4, 1.370, .585), 1)]


def bulge(x, y):
    """The power bulge: a closed step in front, soft sides that spread towards the screen, where it has almost sunk into the bonnet."""
    back = smooth(1.5, .7, y)
    return (.046 - .034 * smooth(1.35, .74, y)) * smooth(1.815, 1.762, y) * (1 - smooth(.200 + .06 * back, .268 + .15 * back, abs(x)))


def valley(a, y):
    """Between the nose and the crest of each wing, from the bonnet's joint down to the step in the grille's frame."""
    k = smooth(1.80, 2.10, y)
    mid = .555 - .090 * smooth(1.87, 2.12, y)
    return .046 * k * smooth(mid - .125, mid - .005, a) * smooth(mid + .165, mid + .015, a)


def top(x, y):
    bow = (.20 + .11 * smooth(.0, .55, y) * smooth(1.2, .8, y)) * smooth(-.18, .02, y) * smooth(1.6, 1.2, y)
    z = CENTRE(y + bow * x * x)
    hood = smooth(.56, .66, y + bow * x * x)
    a = abs(x)
    crown = .070 - .055 * smooth(-.75, -1.45, y) + .020 * smooth(-2.0, -2.3, y)
    wing = (.030 + .008 * smooth(1.1, 1.75, y)) * x * x
    return z - (1 - hood) * crown * x * x - hood * (wing - bulge(x, y) + valley(a, y))


CORNER_R = Curve((REAR, .030), (-2.10, .034), (-1.80, .028), (-1.45, .028), (-1.10, .036), (-.60, .045), (-.10, .030), (.36, .028), (.48, .045), (.75, .075), (1.20, .080), (1.80, .085), (FRONT, .070))
CORNER_H = Curve((REAR, .004), (-2.10, .005), (-1.95, .010), (-1.80, .016), (-1.45, .022), (-1.10, .030), (-.60, .034), (-.10, .022), (.36, .020), (.48, .040), (.75, .065), (1.20, .075), (1.80, .080), (FRONT, .060))


def corner(y):
    return CORNER_R(y), CORNER_H(y)


def warp(x, y, z):
    # An even start in front, or the skin turns hollow just behind the corner of the nose.
    f, b = max((y - 1.78) / (FRONT - 1.78), 0) ** 1.25, smooth(-2.05, REAR, y)
    a = abs(x)
    # The nose stands ahead of the wings and leans forward; the apron turns out at its foot.
    y -= f * (.135 * x * x + .020 * smooth(.35, .48, a) + .066 * smooth(.71, .49, z) - .026 * smooth(.460, .180, z) + .070 * smooth(.52, .82, a) ** 2 * smooth(.500, .420, z))
    x *= 1 + .018 * smooth(1.80, 1.98, y) * smooth(.460, .180, z)
    # The lip of the tail is bowed and hangs over the panel with the lamps.
    y += b * (.062 * x * x + .034 * smooth(.900, .825, z) + .034 * smooth(.700, .560, z))
    return x, y, z


STATIONS = [REAR, -2.382, -2.37, -2.355, -2.34, -2.32, -2.30, *np.linspace(-2.27, -1.02, 34), *np.linspace(-.95, -.22, 9), *np.linspace(-.17, .70, 36), *np.linspace(.78, 1.70, 13),
            1.745, 1.760, 1.770, 1.778, 1.786, 1.794, 1.802, 1.812, 1.822, *np.linspace(1.85, FRONT, 19)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .04, .08, .12, .16, .20, .24, .28, .32, .37, .42, .48, .53, .58, .63, .68, .73, .78, .88, 1], warp, .026, .010)
COACH.cols.update({None: 12, "far": (0, 2), "tiny": (0, 1)})
COACH.valley = True
COACH.few["far"] = [0, .17, .37, .64, 1]

ARCH_F = smooth_line([(1.800, .160), (1.738, .270), (1.691, .456), (1.649, .533), (1.576, .616), (1.472, .690), (1.368, .720), (1.264, .720), (1.160, .692), (1.055, .631),
                      (.982, .554), (.930, .480), (.895, .398), (.868, .310), (.850, .180)], 3)
ARCH_B = smooth_line([(-.905, .180), (-.910, .340), (-.924, .440), (-.963, .548), (-1.033, .637), (-1.154, .716), (-1.293, .746), (-1.432, .718), (-1.554, .637), (-1.641, .531),
                      (-1.702, .418), (-1.740, .300)], 3)
SIDE_GLASS = [[(.245, .938, .012), (-.120, 1.236, .012), (-.098, .940, .010)],
              [(-.134, .941, .010), (-.172, 1.250, .012), (-.47, 1.262, .3), (-.816, 1.234, .012), (-.780, .950, .010)],
              [(-.836, .956, .012), (-.872, 1.222, .014), (-1.03, 1.184, .2), (-1.184, 1.130, .05), (-1.234, 1.058, .05), (-1.184, .966, .05)]]
SCREEN = mirror_x([(0, 1.293, .5), (.32, 1.286, .3), (.568, 1.266, .035), (.770, .922, .040), (.47, .946, .3), (0, .956, .5)])
BACKLIGHT = mirror_x([(0, 1.240, .5), (.30, 1.237, .3), (.584, 1.232, .002), (.584, 1.066, .002), (.30, 1.073, .3), (0, 1.075, .5)])
GRILLE = mirror_x([(0, .700), (.350, .694, .05), (.418, .663, .04), (.472, .659, .03), (.506, .636, .03), (.506, .548, .02), (.480, .521, .03), (0, .519)])
VENT = [(.962, .738), (.630, .743), (.594, .668), (.921, .664)]
LAMP_AT, LAMP_R = (.655, .619), .087
SPOT_AT, SPOT_R = (.303, .607), .079
BOWL = [(.656 + .107 * math.cos(b), .616 + .101 * math.sin(b)) for b in np.linspace(0, math.tau, 48, False)]
FLASHER = box_of(.590, .729, .361, .413)
# The tail lamps from their outer edge to the inner one: two red panes, amber, clear.
TAIL_X, TAIL_Z = (.733, .664, .593, .516, .450), (.706, .820)


def bowl_light(p):
    """The white of a lamp's bowl is lit by its own walls."""
    return .72 if p.y > 1.90 and math.hypot(abs(p.x) - .656, p.z - .616) < .112 else 0


def shell(parts, panes):
    hull = COACH.hull()
    skin, screen = Skin(hull), behind(hull, .72)
    # The lamps sit at the bottom of a painted bowl.
    floor = lambda p: max(FROM_FRONT.shoot(skin, p)[0].y - 2.006, .01)
    cuts = both([pocket(skin, FROM_FRONT, BOWL, floor, PAINT, .03, draft=.010, lift=.002), pocket(skin, SIDE_R, rounded(VENT, .012), .030, TRIM, .04, .02),
                 pocket(skin, FROM_FRONT, rounded(box_of(.398, .566, .322, .416), .018), .06, TRIM, .04)])
    # The screens come before the room: the other way round Blender loses the whole body.
    cuts += [pocket(screen, FROM_FRONT, rounded(SCREEN, .05), .20, TRIM, .09), pocket(skin, FROM_BACK, rounded(BACKLIGHT, .05), .20, TRIM, .09)]
    room = COACH.room(-1.62, .52, .215, wall=.045, shelf=(-.90, .74))
    cut(room, wheel_houses(ARCH_B, .50, CABIN))
    cuts += [room] + tub(ARCH_F, .50) + tub(ARCH_B, .50)
    for line in SIDE_GLASS:
        cuts += hole(rounded(line, .02))
    cuts += [pocket(skin, FROM_FRONT, rounded(box_of(-.338, .338, .300, .440), .018), .07, TRIM, .06),
             pocket(skin, FROM_FRONT, [p + (Vector((0, .608)) - p).normalized() * .006 for p in rounded(GRILLE, .02)], .030, PAINT, .05, draft=.008, lift=.002),
             pocket(skin, FROM_BACK, rounded(box_of(-.434, .434, .712, .806), .010), .012, PAINT, .05, draft=.006, lift=.002)]
    blacken(hull, lambda c, n, z: z < sill(c.y) - .094 and -1.0 < c.y < .95)
    carve(hull, cuts)
    parts.append(hull)
    right, clear = [], []
    for line in SIDE_GLASS:
        g, seal = glaze(skin, SIDE_R, rounded(line, .02), .034, .022, sunk=.006)
        clear.append(g)
        right += seal
    g, seal = glaze(screen, FROM_FRONT, rounded(SCREEN, .05), .030, .013, .10)
    panes += [g, glaze(skin, FROM_BACK, rounded(BACKLIGHT, .05), 0, step=.10)[0]]
    parts += seal
    # The bright frame of the rear window is square: four strips that cross at the corners.
    corners = [Vector(p[:2]) for p in BACKLIGHT if p[2] < .01]
    for width, material, rise in ((.028, TRIM, .0015), (.020, RIM, .004)):
        for a, b in zip(corners, corners[1:] + corners[:1]):
            # Seen from behind the sides are much shorter than along the slope of the glass.
            end = (b - a) * width * .5 / (FROM_BACK.shoot(skin, b)[0] - FROM_BACK.shoot(skin, a)[0]).length
            sag = Vector((0, .008)) if abs(end.x) > abs(end.y) else Vector((0, 0))
            parts.append(ribbon(skin, FROM_BACK, [a - end, a, a.lerp(b, .25) + sag * .75, a.lerp(b, .5) + sag, a.lerp(b, .75) + sag * .75, b, b + end], width, material, rise, crown=.003))
    panes += both(clear)
    right += [lip(skin, ARCH_F[4:-4], rise=.007, width=.036), lip(skin, ARCH_B[3:-3], rise=.007, width=.036)]
    front = [(.374, .364), (.388, .470), (.398, .600), (.400, .740), (.393, .850), (.384, .905)]
    rear = [(-.850, .934), (-.838, .850), (-.824, .708), (-.799, .534), (-.774, .372)]
    right += [seam(skin, SIDE_R, line) for line in (front, rear)]
    # Bright sill with a raised edge.
    along = np.linspace(.862, -.908, 12)
    right.append(ribbon(skin, SIDE_R, [(y, sill(y) - .050) for y in along], .086, RIM, .0025, step=.08, crown=.004))
    right.append(strip(skin, SIDE_R, [(y, sill(y)) for y in along], .013, .009, CHROME, .08))
    # Bright bar through the vent.
    right.append(strip(skin, SIDE_R, [(1.005, .705), (.544, .704)], .009, .006, CHROME, .04))
    right.append(ribbon(skin, SIDE_R, rounded(VENT, .012), .006, PAINT, .003, True, .03, .002))
    # Lever handles on an oval plate, and the lock.
    right.append(patch("cup", skin, SIDE_R, rounded([(-.675, .806), (-.765, .806), (-.765, .846), (-.675, .846)], .019), TRIM, .002, .03))
    right.append(strip(skin, SIDE_R, [(-.637, .828), (-.800, .828)], .013, .022, CHROME, .03))
    right.append(patch("plate", skin, SIDE_R, rounded([(-.757, .813), (-.807, .813), (-.807, .843), (-.757, .843)], .013), CHROME, .006, .03))
    at, nor, _ = SIDE_R.shoot(skin, (-.775, .750))
    right.append(turned([(-.002, .013), (.004, .012), (.006, 0)], 14, CHROME, at, nor))
    # Side marker on the wing.
    right.append(quad_lens(on(skin, SIDE_R), [(1.883, .669), (1.803, .669), (1.803, .691), (1.883, .691)], AMBER, .010, 0, 4))
    # Bonnet, boot lid, air inlet in front of the screen.
    right.append(seam(skin, FROM_TOP, [(.652, .52), (.655, .646), (.652, 1.0), (.641, 1.40), (.624, 1.70), (.612, 1.80), (.584, 1.866), (.52, 1.888), (.30, 1.908), (0, 1.918)]))
    right.append(seam(skin, FROM_TOP, [(.592, -1.752), (.584, -1.858), (.580, -2.05), (.578, -2.247), (.570, -2.31), (.556, -2.386)]))
    right.append(seam(skin, FROM_TOP, [(0, -1.868), (.30, -1.866), (.584, -1.858)], n=0))
    right.append(ribbon(skin, FROM_TOP, [(0, .640), (.30, .612), (.55, .545), (.70, .470)], .022, TRIM, .0025, step=.03))
    parts += both(right)
    parts.append(ribbon(skin, FROM_TOP, [(-.36, -1.822), (.36, -1.822)], .010, TRIM, .002, step=.05))
    # Fuel filler on the haunch.
    at, nor, _ = FROM_TOP.shoot(skin, (.764, -1.815))
    parts += [turned([(-.004, .024), (.006, .023), (.012, .017), (.030, .010), (.034, 0)], 18, CHROME, at, nor), box(at + nor * .028, (.052, .010, .008), CHROME, .003, 2)]
    parts += wiper(screen, ((-.06, .968, -.52, .998), (.36, .960, -.02, 1.010)), size=.0055)
    return skin


def round_lamp(at, r, depth=.03):
    """A round lamp in a bright ring, facing forwards."""
    lens = turned([(.002, r * .95), (.010, r * .80), (.015, r * .50), (.018, r * .20), (.0185, 0)], 28, LAMP, at, (0, 1, 0))
    ring = turned([(-depth, r * 1.02), (-.006, r * 1.06), (.003, r * 1.06), (.007, r * 1.02), (.002, r * .945)], 28, CHROME, at, (0, 1, 0))
    ribs = [box(Vector(at) + Vector((r * t, .012 - .010 * t * t, 0)), (.0018, .010, 2 * r * math.sqrt(1 - t * t) * .80), HEAD) for t in (-.5, -.17, .17, .5)]
    return [lens, ring] + ribs


def face(parts, skin):
    ahead = on(skin, FROM_FRONT)
    parts.append(ribbon(skin, FROM_FRONT, rounded(GRILLE, .02), .010, CHROME, .003, True, .02, .004))
    parts += badges.wings(badges.spot(skin, FROM_FRONT, (0, .759)), .112)
    right = [ribbon(skin, FROM_FRONT, [Vector((.656, .616)) + (Vector(p) - Vector((.656, .616))) * 1.03 for p in BOWL], .010, PAINT, .0006, True, .02, .003)]
    right += round_lamp(Vector((LAMP_AT[0], 2.020, LAMP_AT[1])), LAMP_R, .03)
    y = ahead(*SPOT_AT, 0).y
    right += round_lamp(Vector((SPOT_AT[0], y + .002, SPOT_AT[1])), SPOT_R, .05)
    # Flashers beside the outer intakes: clear on the outside, amber on the inside.
    right.append(patch("turnbed", skin, FROM_FRONT, rounded(FLASHER, .010), CHROME, .003, .03))
    right += [quad_lens(lambda u, v, d: ahead(u, v, d + .005), box_of(.596, .674, .367, .407), AMBER, .010, 6, 5),
              quad_lens(lambda u, v, d: ahead(u, v, d + .005), box_of(.678, .723, .367, .407), REFLECTOR, .010, 5, 5)]
    parts += both(right)
    for z in np.linspace(.312, .422, 6):
        parts.append(box((0, ahead(0, z, 0).y - .035, z), (.68, .012, .006), CABIN, .002, 1))
    parts += number_plate(ahead(0, .358, .016), False, TRIM, PLATE, (.500, .106), label=PLATE_TEXT)


def rear(parts, skin):
    back = on(skin, FROM_BACK)
    lo, hi = TAIL_Z
    right = [area(back, box_of(TAIL_X[-1] - .006, TAIL_X[0] + .004, lo - .006, hi + .006), CHROME, .002, 16, 5)]
    for a, b, m in zip(TAIL_X, TAIL_X[1:], (TAIL, TAIL, AMBER, REFLECTOR)):
        right.append(quad_lens(lambda u, v, d: back(u, v, d + .004), box_of(b + .002, a - .002, lo, hi), m, .008, 6, 5))
    right.append(seam(skin, FROM_BACK, [(.556, .898), (.556, .834), (.546, .828), (0, .828)], n=0))
    parts += both(right)
    at = back(0, .769, .0)
    parts.append(turned([(-.014, .020), (.006, .020), (.010, .014), (.010, 0)], 18, CHROME, at, (0, -1, 0)))
    parts += badges.wings(badges.spot(skin, FROM_BACK, (0, .862)), .116)
    parts += badges.shadowed(badges.spot(skin, FROM_BACK, (.430, .860), True), "V8 VANTAGE", .0165, .172, spacing=1.1)


def bumper(front, level=None):
    """A slim bright blade wrapped around the corners."""
    if front:
        half, z = [(.882, 1.752), (.892, 1.860), (.874, 1.956), (.822, 2.046), (.696, 2.114), (.400, 2.174), (0, 2.198)], .482
    else:
        half, z = [(.876, -1.968), (.890, -2.085), (.874, -2.206), (.820, -2.312), (.690, -2.376), (.400, -2.414), (0, -2.428)], .558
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
    # Rear valance.
    valance = wrap(plan([(.720, -1.780), (.726, -2.000), (.706, -2.190), (.646, -2.262), (.400, -2.298), (0, -2.306)], 3),
                   [(.560, .02), (.545, 0), (.420, .010), (.352, .040), (.340, .12), (.560, .12)], TRIM)
    parts.append(valance)
    b = on(Skin(valance), FROM_BACK)
    parts += number_plate(b(0, .430, .012), True, TRIM, PLATE, (.500, .106), label=PLATE_TEXT)
    right = [quad_lens(lambda u, v, d: b(u, v, d + .004), box_of(.340, .462, .396, .462), TAIL, .010, 8, 5),
             tube([(.50, -1.80, .330), (.51, -2.10, .345), (.51, -2.315, .345)], .030, RIM, 16), tube([(.51, -2.318, .345), (.51, -2.30, .345)], .025, TRIM, 12)]
    # Overriders with a rubber face.
    right += [box((.668, -2.398, .526), (.050, .070, .190), CHROME, .020, 3, rot=(.06, 0, 0)), box((.668, -2.435, .521), (.030, .016, .140), TRIM, .006, 2, rot=(.06, 0, 0))]
    parts += both(right)


def mirrors():
    return both([tube([(.795, .300, .905), (.840, .285, .925), (.862, .280, .950)], .010, CHROME, 8), box((.890, .274, .992), (.150, .075, .092), PAINT, .026, 4, rot=(0, 0, -.14)),
                 box((.884, .236, .992), (.128, .010, .074), REFLECTOR, .004, 1, rot=(0, 0, -.14))])


def interior(parts):
    cockpit(parts, .374, -.196, .426, False, .55)
    parts += [box((0, -1.122, .451), (1.20, .462, .137), SEAT, .062, 3), box((0, -1.340, .700), (1.18, .16, .40), SEAT, .060, 3, rot=(.36, 0, 0)),
              box((0, -.40, .210), (1.40, 1.9, .02), CABIN), box((0, -.045, 1.180), (.19, .028, .056), TRIM, .012, 3)]


def traffic(level):
    if level == "far":
        stations = [REAR, -2.33, -2.24, -2.06, -1.80, -1.10, -.13, .20, .57, .67, 1.20, 1.78, 2.02, FRONT]
    else:
        stations = [REAR, -2.22, -1.90, -1.50, -1.10, -.12, .10, .58, .68, 1.40, 1.86, FRONT]
    parts, hull = light(COACH, level, stations, (ARCH_F, ARCH_B), [], [], .50)
    # Bright frames show as an edge around every pane.
    grown = [(.310, .922), (-.138, 1.262), (-.47, 1.278), (-.86, 1.246), (-1.196, 1.142), (-1.246, 1.060), (-1.186, .952), (-.80, .930)]
    right = [decal(hull, SIDE_R, grown, CHROME, .004)] if level == "far" else []
    right += [decal(hull, SIDE_R, rounded(p, .02, 1), GLASS, .008) for p in (SIDE_GLASS if level == "far" else [grown])]
    for f, p in ((FROM_FRONT, SCREEN), (FROM_BACK, BACKLIGHT)):
        parts.append(decal(hull, f, rounded(p, .05, 1), GLASS, .008))
    parts += [decal(hull, FROM_FRONT, [(p.x * 1.03, .608 + (p.y - .608) * 1.10) for p in rounded(GRILLE, .02, 1)], CHROME, .004),
              decal(hull, FROM_FRONT, rounded(GRILLE, .02, 1), PAINT, .007), decal(hull, FROM_FRONT, box_of(-.345, .345, .295, .438), TRIM)]
    sides = 8 if level == "far" else 6
    for (x, z), r in ((LAMP_AT, LAMP_R), (SPOT_AT, SPOT_R)):
        right.append(decal(hull, FROM_FRONT, [(x + r * math.cos(b), z + r * math.sin(b)) for b in np.linspace(0, math.tau, sides, False)], LAMP, .011))
    right += [decal(hull, FROM_BACK, box_of(TAIL_X[2], TAIL_X[0], *TAIL_Z), TAIL), decal(hull, FROM_BACK, box_of(TAIL_X[4], TAIL_X[2], *TAIL_Z), AMBER),
              decal(hull, SIDE_R, [(-.905, .270), (.862, .250), (.862, .350), (-.905, .372)], RIM), decal(hull, SIDE_R, VENT, TRIM)]
    if level == "far":
        right += [box((.890, .274, .992), (.150, .075, .092), PAINT), decal(hull, FROM_FRONT, FLASHER, AMBER)]
    parts += both(right) + [bumper(True, level), bumper(False, level)]
    parts.append(wrap(plan([(.724, -1.80), (.686, -2.21), (0, -2.306)], 0), [(.535, 0), (.345, .03), (.345, .12)], TRIM))
    parts += [box((0, -2.314, .430), (.50, .012, .106), TRIM), box((0, 2.130, .358), (.50, .012, .106), TRIM)]
    return parts


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    beside_wheels(parts, ARCH_B, .50)
    parts += mirrors()
    return done(parts, panes, alloy(RADIUS, TIRE_W, LIP, False))


if __name__ == "__main__":
    run(Spec("v8gt", AXLE, RADIUS, TIRE_W, TRACK, LIP, lambda p: True, lift=.016, far_only=traffic, far_glass=False, bright=bowl_light), build)
