"""First-series five-door with louvred sail panels. Run as in carkit.py.

Traced from side, front and rear photos. What makes the shape: straight lines and flat panels, one black moulding at the
height where the bumpers begin, bumpers in the colour of the car that recede below like the bow of a boat, black sills
and window frames, rear wheels half covered, and a broad blank sail with louvres below it between the rear door and the tailgate.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from coachwork import *
from seats import seats, steering

AXLE, TRACK, RADIUS = 1.3275, .691, .293
SEAT_AT = (.346, -.081, .438)
FRONT, REAR = 2.048, -2.040
SILL, BREAK = .300, .576
BEND = .026   # radius of the rear bumper's corners
LEAN = .20    # of the tailgate's upright panel, above the lamps
PLATE_TEXT = "8162 PE 92"
CENTRE = Curve((REAR, .925), (-1.92, .976), (-1.80, 1.029), (-1.669, 1.087), (-1.429, 1.190), (-1.245, 1.264), (-1.18, 1.283),
               (-1.05, 1.294), (-.78, 1.316), (-.42, 1.338), (-.10, 1.351), (.13, 1.353), (.225, 1.343), (.300, 1.318), (.375, 1.277), (.591, 1.158),
               (.80, 1.037), (.955, .946), (1.005, .922), (1.05, .914), (1.333, .878), (1.585, .838), (1.855, .789), (1.960, .772), (FRONT, .763))
WIDTH = Curve((REAR, .806), (-1.90, .819), (-1.60, .826), (-1.0, .829), (.6, .829), (1.3, .828), (1.75, .822), (1.95, .814), (FRONT, .800))
FOLD = Curve((REAR, .792), (0, .786), (1.0, .770), (1.5, .737), (1.9, .692), (FRONT, .676))


def w(inward, tail=0.0, nose=0.0):
    return lambda y: WIDTH(y) - inward - tail * smooth(-1.0, REAR, y) - nose * smooth(.9, FRONT, y)


BOTTOM = Curve((REAR, .44), (-1.72, .42), (-1.625, .340), (-1.56, .300), (-1.45, .202), (1.50, .202), (1.62, .40), (1.72, .43), (FRONT, .44))
LINES = [Line(BOTTOM, w(.120), 1), Line(lambda y: BOTTOM(y) + .012, w(.082), 1, fine=True), Line(lambda y: max(BOTTOM(y) + .03, SILL - .004), w(.062), 1, True, True),
         Line(lambda y: max(BOTTOM(y) + .034, SILL), w(.044), 1), Line(lambda y: max(BOTTOM(y) + .040, SILL + .012), w(.037), 2, fine=True),
         Line(lambda y: max(BOTTOM(y) + .06, .430), w(.012), 2), Line(.542, w(.003), 1, True), Line(BREAK, w(0), 1, True), Line(.625, w(.0005), 3, fine=True),
         Line(FOLD, w(.006), 1, True), Line(lambda y: FOLD(y) + .055, w(.030, .006), 1, True, True), Line(lambda y: FOLD(y) + .075, w(.044, .012), 2),
         Line(1.10, w(.158, .030), 5), Line(1.36, w(.278, .040), 1)]


def top(x, y):
    # The tail is straight across: the roof's crown runs out evenly down the rear window, and the edge below it bows by 1 cm (measured in the photos).
    tail = min(max((-1.22 - y) / .74, 0), 1)
    bow = .13 * smooth(.10, .30, y) - .07 * smooth(-.95, -1.25, y) * (1 - tail)
    z = CENTRE(y + bow * x * x)
    hood = smooth(.90, 1.02, y)
    a = abs(x)
    # Ahead the bonnet ends in a straight edge across the car.
    fold = (.006 * smooth(.44, .52, a) + .040 * x * x + .012 * smooth(.62, .79, a)) * (1 - .8 * smooth(1.55, 2.0, y))
    return z - (1 - hood) * ((.075 - .068 * tail) * x * x) - hood * fold


# The screen and the edge of the bonnet, measured in three photos.
GLASS_AT = Windscreen((.540, .278, 1.300, .036, .018), (.748, .866, .894, .090, .046), (.712, .985, .112), ((.786, .888), (.572, 1.285)), .034, (.030, .030))


def corner(y):
    return .042 - .020 * smooth(.8, 1.1, y) - .012 * smooth(-1.0, -1.3, y)


def warp(x, y, z):
    f, b = smooth(1.62, FRONT, y), smooth(-1.62, REAR, y)
    a = abs(x)
    y -= f * (.060 * x * x + .065 * (a / .80) ** 12 + .32 * max(z - .59, 0))
    y += b * (.022 * x * x + LEAN * max(z - .78, 0))
    return x, y, z


STATIONS = [*np.linspace(REAR, -1.95, 8), *np.linspace(-1.90, -1.66, 6), -1.622, *np.linspace(-1.58, -1.32, 7), *np.linspace(-1.27, -1.12, 8), *np.linspace(-1.05, .06, 15), *np.linspace(.11, 1.06, 42),
            *np.linspace(1.13, 1.58, 11), 1.62, *np.linspace(1.66, FRONT, 12)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .05, .10, .15, .20, .27, .34, .41, .48, .66, .84, 1], warp, .012, .024, screen=GLASS_AT)

ARCH_F = [*smooth_line([(1.690, .225), (1.686, .330), (1.668, .424), (1.628, .510), (1.567, .585), (1.488, .636), (1.387, .655), (1.228, .655), (1.138, .632), (1.081, .582),
                        (1.024, .470), (.978, .350), (.962, .270), (.958, .190)], 3)]
ARCH_B = [*smooth_line([(-.930, .190), (-.944, .262), (-.985, .312), (-1.059, .358), (-1.127, .398), (-1.218, .413)], 3), Vector((-1.40, .414)), Vector((-1.622, .414))]
WELL_B = [(-AXLE + .365 * math.cos(b), RADIUS + .365 * math.sin(b)) for b in np.linspace(.0, math.pi, 13)]
FRAME = [(.858, .848, .02), (.700, .956, .3), (.470, 1.110, .3), (.285, 1.234, .05), (.150, 1.250, .1), (-.319, 1.254), (-.765, 1.254, .035), (-.880, 1.186, .2), (-1.087, 1.070, .1),
         (-1.205, .942, .03), (-1.205, .848, .008)]
SIDE_GLASS = [[(.600, .876, .010), (.590, 1.004, .030), (.450, 1.098, .3), (.272, 1.217, .030), (-.02, 1.221, .3), (-.254, 1.222, .015), (-.196, .876, .012)],
              [(-.276, .876, .012), (-.330, 1.222, .015), (-.690, 1.222, .035), (-.806, 1.128, .025), (-.780, .876, .012)],
              [(-.846, .878, .010), (-.868, 1.096, .012), (-1.138, .944, .020), (-1.138, .878, .010)]]
SCREEN = GLASS_AT.outline()
BACKLIGHT = mirror_x([(0, 1.258, .5), (.30, 1.254, .3), (.506, 1.240, .035), (.655, .969, .020), (0, .970, .5)])
LOUVRE = [(-1.246, .846), (-1.246, .921), (-1.782, .921), (-1.735, .846)]
# These two look at the rounded corners, where the lamps turn into the sides.
CORNER_F = Frame((.78, 1.95, 0), (-1, 1, 0), (-1, -1, 0))
CORNER_B = Frame((.78, -1.95, 0), (1, 1, 0), (-1, 1, 0))
# The headlamps are nearly half as high as they are wide and lie on the raked nose right up to the edge of the bonnet; the flashers are lower.
HEADLAMP = [(.368, .590), (.724, .590), (.709, .742), (.362, .742)]
TURN = [(-.076, .591), (.064, .591), (.046, .689), (-.052, .686)]


def shell(parts, panes):
    hull = COACH.hull()
    skin = Skin(hull)
    cuts = [COACH.room(-1.72, .84, .235, shelf=(-.88, .68))] + tub(ARCH_F, .47) + tub(ARCH_B, .47)
    # The rear wheel turns in a taller well behind the skirt.
    cuts += [prism(WELL_B, "x", s * .47, s * .795, TRIM) for s in SIDES]
    cuts += both([pocket(skin, SIDE_R, rounded(FRAME, .02), .004, TRIM, .04, .02), pocket(skin, SIDE_R, rounded(LOUVRE, .006), .012, TRIM, .04, .02)])
    for line in SIDE_GLASS:
        cuts += hole(rounded(line, .02))
    cuts += [pocket(skin, FROM_FRONT, rounded(SCREEN, .05), .20, TRIM, .09), pocket(skin, FROM_BACK, rounded(BACKLIGHT, .05), .20, TRIM, .09)]
    # Behind the headlamps and under the black lip the body is hollow, or its paint breaks through them in the simpler versions.
    cuts += both([pocket(skin, FROM_FRONT, HEADLAMP, .025, TRIM)])
    cuts.append(pocket(skin, FROM_BACK, [(-.712, .890), (.712, .890), (.670, .957), (-.670, .957)], .022, SATIN))
    # Behind the bumpers and their open ends it is dark.
    blacken(hull, lambda c, n, z: z < BREAK + .002 and not -1.622 < c.y < 1.62)
    carve(hull, cuts, SILL)
    parts.append(hull)
    right, clear = [], []
    for line in SIDE_GLASS:
        g, seal = glaze(skin, SIDE_R, rounded(line, .02), 0, sunk=.010)
        clear.append(g)
    for frame, line in ((FROM_FRONT, SCREEN), (FROM_BACK, BACKLIGHT)):
        g, seal = glaze(skin, frame, rounded(line, .05), .034 if frame is FROM_FRONT else .024, None, .12)
        panes.append(g)
        parts += seal
    panes += both(clear)
    # Louvres in the sail behind the rear door, in the colour of the car.
    for i in range(5):
        z = .8535 + i * .0150
        right.append(strip(skin, SIDE_R, [(-1.252, z), (-1.738 - (z - .846) * .62, z)], .0082, .0015, PAINT, .06))
    right += [lip(skin, [p for p in ARCH_F if p.y > .30 and (p.x < 1.4 or p.y > BREAK)], rise=.009, width=.034), lip(skin, ARCH_B[4:], rise=.010, width=.036)]
    front = [(.888, SILL), (.905, .426), (.909, .582), (.901, .694), (.884, .795), (.858, .846)]
    post = [(-.206, .846), (-.185, .70), (-.163, .557), (-.160, .421), (-.173, SILL)]
    rear = [(-1.229, .846), (-1.215, .698), (-1.193, .590), (-1.171, .552), (-1.05, .428), (-.955, .330), (-.941, SILL)]
    right += [seam(skin, SIDE_R, line) for line in (front, post, rear)]
    right.append(ribbon(skin, SIDE_R, [(-.224, .848), (-.292, 1.254)], .0050, CABIN, -.0025))
    # A fine groove edges the roof over the doors, from the corner of the windscreen to the tailgate. The pillar below is plain paint.
    groove = [(.296, 1.279), (.268, 1.290), (.225, 1.298), (.15, 1.303), (-.05, 1.306), (-.45, 1.300), (-.85, 1.281), (-1.15, 1.256)]
    right.append(ribbon(skin, SIDE_R, smooth_line(groove, 5), .006, TRIM, .002, step=.012))
    # The black moulding, in the break of the flank.
    for a, b in ((1.905, 1.566), (1.080, .912), (.904, -.160), (-.168, -1.186), (-1.196, -1.905)):
        right.append(strip(skin, SIDE_R, [(a, BREAK), (b, BREAK)], .024, .007, TRIM, .08))
    # The tailgate reaches around the corner: its joint comes down beside the rear window and drops to the lamp.
    right.append(seam(skin, SIDE_R, [(-1.112, 1.250), (-1.717, .960), (-1.900, .866), (-1.9045, .8475), (-1.907, .7925), (-1.912, .590)], n=0))
    for y, z in ((-.020, .735), (-1.020, .735)):
        cup = rounded([(y - .076, z - .038), (y + .076, z - .038), (y + .076, z + .038), (y - .076, z + .038)], .007)
        right.append(patch("cup", skin, SIDE_R, cup, TRIM, .002, .04))
        at, nor = SIDE_R.shoot(skin, (y, z + .012))[:2]
        right.append(box(at + nor * .006, (.012, .140, .040), TRIM, .005, 2, rot=(0, -.04, 0)))
        right.append(ribbon(skin, SIDE_R, [(y - .072, z - .024), (y + .072, z - .024)], .018, PAINT, .004, crown=.002))
    at, nor, _ = SIDE_R.shoot(skin, (-.062, .662))
    right.append(turned([(-.002, .012), (.004, .011), (.006, 0)], 14, CHROME, at, nor))
    parts += both(right)
    parts.append(ribbon(skin, SIDE_R, rounded([(-1.50, .655), (-1.50, .775), (-1.65, .775), (-1.65, .655)], .012), .0045, TRIM, .0012, True))
    # Between the bonnet and the screen lie four louvres in the colour of the car, all parallel to the glass. The joint of the bonnet starts at their ends.
    parts += both([seam(skin, FROM_TOP, [GLASS_AT.between(1, .706), (.728, 1.10), (.742, 1.30), (.746, 1.50), (.742, 1.78), (.732, 1.87), (.718, 1.940)])])
    parts.append(patch("inlet", skin, FROM_TOP, [Vector(p) for p in GLASS_AT.across(.22, .690) + GLASS_AT.across(1.02, .706)[::-1]], SATIN, .0012, .04))
    for i in range(4):
        parts.append(ribbon(skin, FROM_TOP, GLASS_AT.across(.29 + .20 * i, .688 + .004 * i), .0165, PAINT, .0050, step=.03, crown=.0015))
    parts.append(seam(skin, FROM_TOP, [(-.600, -1.105), (-.40, -1.150), (0, -1.180), (.40, -1.150), (.600, -1.105)]))
    parts.append(spoiler(skin))
    parts += wiper(skin, ((.05, .968, .60, .990),), size=.0062)
    parts += wiper(skin, ((0, .952, -.36, 1.010),), FROM_BACK, .0055)
    return skin


def spoiler(skin):
    """The black lip from the rear window to the edge of the tailgate: a crisp bar, straight across the car."""
    back, rows = on(skin, FROM_BACK), []
    for t in np.linspace(-1, 1, 25):
        low = back(t * .728, .884, 0)
        edge = Vector((t * .706, low.y - .006 + LEAN * .044, .930))
        rows.append([back(t * .668, .966, -.004), back(t * .668, .966, .005), edge, Vector((low.x, low.y - .007, low.z + .004)), Vector((low.x, low.y - .004, low.z)), low + Vector((0, .006, 0))])
    n = len(rows[0])
    faces = [[i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k] for i in range(len(rows) - 1) for k in range(n - 1)]
    faces += [list(range(n))[::-1], list(range((len(rows) - 1) * n, len(rows) * n))]
    bar = solid(make("lip", [p for row in rows for p in row], faces, SATIN))
    finish(bar, 20)
    return bar


def grown(outline, by):
    """The outline of a dark bed that shows as a gap around a lamp."""
    mid = sum((Vector(p) for p in outline), Vector((0, 0))) / len(outline)
    return [(p[0] + math.copysign(by, p[0] - mid.x), p[1] + math.copysign(by, p[1] - mid.y)) for p in outline]


def face(parts, skin):
    ahead, around = on(skin, FROM_FRONT), on(skin, CORNER_F)
    # A black gap runs between the nose and the bumper, from one moulding to the other.
    parts += [area(ahead, box_of(-.360, .360, .574, .598), TRIM, .002, 16, 1), area(ahead, box_of(-.735, .735, .556, .588), TRIM, .0045, 60, 1)]
    # The chevrons stand beside the left lamp, not in the middle.
    parts += badges.chevrons(badges.spot(skin, FROM_FRONT, (-.222, .694)), .080, .52, .36, z=.005)
    bed, base = grown(HEADLAMP, .006), grown(TURN, .004)
    right = [patch("lampbed", skin, FROM_FRONT, rounded(bed, .008), TRIM, .002, .04), patch("turnbed", skin, CORNER_F, rounded(base, .005), TRIM, .002, .02)]
    right.append(area(around, box_of(-.110, .078, .556, .589), TRIM, .0035, 20, 1))
    right += square_lamp(ahead, HEADLAMP, .010, .007, .010, .004, 26, low=4)
    right.append(quad_lens(lambda u, v, d: around(u, v, d + .005), TURN, AMBER, .007, 9, 5))
    parts += both(right)


def rear(parts, skin):
    back, around = on(skin, FROM_BACK), on(skin, CORNER_B)
    right = [area(around, [(-.262, .584), (.051, .584), (.051, .784), (-.262, .784)], TRIM, .003, 26, 6), area(around, box_of(-.262, .072, .554, .587), TRIM, .002, 26, 1)]
    for u0, u1, v0, v1, m in ((-.257, -.180, .686, .778, TAIL), (-.176, -.100, .686, .778, REFLECTOR), (-.096, .043, .686, .778, AMBER), (-.257, .043, .590, .681, TAIL)):
        right.append(quad_lens(lambda u, v, d: around(u, v, d + .006), box_of(u0, u1, v0, v1), m, .008, 10, 4))
    right.append(seam(skin, FROM_BACK, [(.495, .585), (.495, .784)], n=0))
    parts += both(right)
    # The dark gap above the bumper runs on from the moulding.
    parts.append(area(back, box_of(-.50, .50, .554, .583), TRIM, .002, 24, 1))
    parts += number_plate(back(0, .672, .006), True, TRIM, PLATE, (.520, .110), label=PLATE_TEXT)
    parts.append(box(back(0, .826, .006), (.062, .016, .066), TRIM, .006, 2))
    # Stiff little plates over the lamps, where the skin bends away under them.
    for x, wide in ((-.592, .150), (.580, .180)):
        name = badges.spot(skin, FROM_BACK, (x, .806), lift=.003)
        parts.append(badges.plate(name, badges.slab_of(wide, .028, .003), TRIM, -.012, .002))
        if x < 0:
            parts.append(badges.word(name, "BX 14 RE", .0165, PLATE, .130, .0018, .0030))
        else:
            parts.append(badges.word(name.moved(-.018), "CITROËN", .0165, PLATE, .124, .0018, .0030))
            parts += badges.chevrons(name.moved(.068, 0, .001), .021, .60, .40, PLATE, .003)


def around_tail(prof, level):
    """The rear bumper: straight sides, crisp corners and a face that bows by less than 2 cm. Every row has corners of its own,
    the sharper the further inside it lies: moved inwards from one path (`wrap`), rows deeper than the radius would fold over."""
    side = [(.828, -1.625), (.831, -1.700), (.831, -1.800), (.829, -1.860), (.827, -1.920), (.825, -1.980), (.823, -2.040)]
    turn, face = np.linspace(0, math.pi / 2, 6), (.70, .55, .40, .20, 0)
    if level:
        side, turn, face = (side[::2], turn[[1, 4]], (0,)) if level == "far" else (side[:1], turn[[3]], (0,))
    x1, y1 = .821, -2.094   # where side and face would meet

    def column(at_y, place):
        k = smooth(1.80, 2.04, at_y)
        # Behind the wheel the lower edge climbs towards the tail.
        low = float(np.interp(at_y, [1.68, 1.95, 2.01], [.262, .387, .405]))
        out = []
        for za, zb, da, db in prof:
            z, d = za + (zb - za) * k, da + (db - da) * k
            out.append(Vector((*place(d, max(BEND - d, 0)), z if z > .488 else .489 - (.489 - z) * (.489 - low) / .227)))
        return out
    cols = [column(-y, lambda d, r: (x - d, max(y, y1 + d + r))) for x, y in side]
    cols += [column(-y1, lambda d, r: (x1 - d - r + r * math.cos(a), y1 + d + r - r * math.sin(a))) for a in turn]
    cols += [column(-y1, lambda d, r: (x, y1 - .018 + .027 * x * x + d)) for x in face]
    cols += [[Vector((-p.x, p.y, p.z)) for p in c] for c in cols[-2::-1]]
    n, m = len(cols), len(prof)
    faces = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)]
    return solid(make("tail", [p for c in cols for p in c], faces + [list(range(m)), list(range((n - 1) * m, n * m))], PAINT))


def bumper(front, level=None):
    """In the colour of the car. Its top edge meets the moulding, and it recedes below like a bow."""
    if front:
        half = [(.828, 1.600), (.831, 1.740), (.826, 1.880), (.796, 1.985), (.715, 2.052), (.420, 2.100), (0, 2.118)]
        #         height at the side, in front, how far inside at the side, in front
        prof = [(.560, .560, .100, .110), (.567, .567, .020, .022), (.565, .565, .005, .006), (.558, .556, 0, 0), (.530, .526, 0, 0), (.480, .478, .002, .004), (.395, .394, .008, .010),
                (.388, .386, .013, .016), (.320, .306, .026, .028), (.290, .290, .034, .036), (.262, .274, .042, .046), (.256, .270, .060, .070)]
        foot = Curve((.25, .092), (.33, .086), (.42, .066), (.51, .026), (.57, 0))
        rake = Curve((.256, .118), (.290, .098), (.306, .092), (.386, .038), (.394, .034), (.478, .010), (.526, 0), (.57, 0))
    else:
        prof = [(.560, .560, .100, .110), (.567, .567, .020, .022), (.566, .566, .003, .003), (.561, .561, 0, 0), (.550, .550, 0, 0), (.505, .505, 0, 0), (.501, .501, .005, .005), (.493, .493, .005, .005),
                (.489, .489, .001, .001), (.450, .450, .003, .010), (.416, .416, .006, .020), (.400, .400, .008, .025), (.370, .370, .011, .034), (.325, .325, .016, .044),
                (.268, .268, .026, .056), (.262, .262, .046, .080)]
        # Upright behind the wheel down to the corner of the arch, and hollowed out below it.
        foot = Curve((.25, .057), (.325, .057), (.370, .050), (.400, .028), (.416, 0), (.57, 0))
        rake = Curve((.25, 0), (.57, 0))
    if level:
        prof = [prof[i] for i in ((0, 3, 4, 6, 9, 11) if front else (0, 3, 10, 12, 14, 15))]

    def shape(p, i, n):
        t = smooth(1.80, 2.04, abs(p.y))
        return [(a + (b - a) * t, c + (d - c) * t) for a, b, c, d in prof]
    if front:
        if level:
            half = [half[i] for i in ((0, 2, 3, 4, 6) if level == "far" else (0, 3, 4, 6))]
        o = wrap(plan(half, 0 if level else 4), shape, PAINT)
    else:
        o = around_tail(prof, level)
    s, end = 1 if front else -1, 1.600 if front else 1.625
    for v in o.data.vertices:
        v.co.y += s * (foot(v.co.z) * smooth(end + (.19 if front else .11), end, abs(v.co.y)) - rake(v.co.z) * smooth(1.80, 2.04, abs(v.co.y)))
    return o


def bumpers(parts):
    for front in (True, False):
        o = bumper(front)
        parts.append(o)
        whole = Skin(o)
        f = on(whole, FROM_FRONT if front else FROM_BACK)
        if front:
            cut(o, [pocket(whole, FROM_FRONT, [(-.552, .310), (.552, .310), (.588, .378), (-.588, .378)], .020, TRIM)])
            # Air intake with thin bars, and the number plate above it.
            parts.append(area(f, [(-.560, .304), (.560, .304), (.600, .384), (-.600, .384)], CABIN, .003, 30, 4))
            for z in (.318, .336, .354, .372):
                half = .553 + (z - .304) * .5
                parts.append(sheet([[f(x, z - .004, .004), f(x, z - .003, .012), f(x, z + .003, .012), f(x, z + .004, .004)] for x in np.linspace(-half, half, 25)], TRIM, (0, -1, 0)))
            parts += number_plate(f(0, .462, .010), False, TRIM, PLATE, (.500, .108), label=PLATE_TEXT)
        else:
            # A dark valance below, and the end of the exhaust.
            parts.append(sheet([[Vector((x, -2.045 + .027 * x * x + .12 * (abs(x) / .77) ** 16 + d, z + max(.370 - z, 0) * smooth(.58, .76, abs(x)))) for z, d in ((.430, .0), (.32, .03), (.262, .10))] for x in np.linspace(-.77, .77, 25)], TRIM, (0, 1, 0)))
            parts.append(tube([(-.30, -1.70, .275), (-.32, -1.92, .290), (-.33, -2.03, .272)], .019, PLASTIC, 12))
    parts.append(box((0, 1.86, .250), (.84, .20, .03), TRIM, .008, 1))


def interior(parts):
    seats(parts, SEAT_AT, 3)
    steering(parts, SEAT_AT, [-1.956])
    # Satellite switch pods either side of the rolling speedometer.
    brow = rounded([(-.625, .706), (-.603, .868), (-.129, .868), (-.032, .705)], .023, 3)
    display = rounded([(-.532, .753), (-.523, .842), (-.198, .842), (-.173, .753)], .014, 3)
    parts += [box((0, .565, .719), (1.40, .40, .197), CABIN, .034), prism(brow, "y", .34, .619, CABIN), prism(display, "y", .333, .343, TRIM),
              box((-.422, .33, .801), (.112, .009, .041), ENAMEL, .003), box((.253, .351, .731), (.522, .014, .078), TRIM, .006),
              tube([(0, .240, 1.310), (0, .222, 1.225)], .008, TRIM), box((0, .215, 1.228), (.216, .026, .064), TRIM, .010), box((0, .202, 1.228), (.194, .006, .052), RIM, .002),
              box((0, -.45, .230), (1.36, 2.4, .02), CABIN), box((0, -1.47, .850), (1.30, .60, .022), CABIN, .008, 1),
              tube([(0, .165, 1.350), (0, .150, 1.368), (0, -.16, 1.60)], .0026, TRIM, 5), box((0, .165, 1.354), (.032, .05, .016), TRIM, .006, 2)]
    for x in (-.589, -.131):
        parts.append(box((x, .311, .798), (.068, .103, .120), TRIM, .011))
        for i in range(4):
            parts.append(box((x, .256, .755 + .024 * i), (.052, .014, .017), CABIN, .004))


def mirrors():
    return both([tube([(.752, .640, .905), (.800, .628, .915)], .022, TRIM, 7), box((.868, .612, .940), (.180, .080, .108), TRIM, .020, 3, rot=(0, 0, -.16)),
                 box((.861, .571, .940), (.156, .008, .088), REFLECTOR, .004, 1, rot=(0, 0, -.16))])


def wheel():
    """Pale trims with twelve oval slots and a second ring of recessed fixings."""
    tire = [(.064, .179), (.074, .195), (.079, .207), (.082, .222), (.0825, .239), (.074, .269), (.067, .287), (.049, .293), (.029, .293), (.025, .286), (.021, .293)]
    out = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
           spin([(.085, 0, None), (.085, .022, RIM), (.082, .026, TRIM), (.085, .030, RIM), (.086, .070, RIM), (.082, .092, RIM), (.082, .106, RIM)], 24),
           vents(.082, .106, .157, 12, .46, RIM, .50),
           spin([(.082, .157, None), (.080, .168, RIM), (.075, .172, RIM), (.072, .173, TRIM), (.071, .176, RIM), (.070, .182, RIM), (.063, .188, RIM), (-.064, .188, TRIM),
                 (-.064, 0, TRIM)], 24)]
    for a in np.linspace(0, math.tau, 4, False):
        out.append(spin([(.0865, 0, None), (.0865, .011, TRIM), (.083, .013, RIM)], 8, (.060 * math.cos(a), .060 * math.sin(a))))
    for o in out:
        finish(o, 34)
    return join("wheel", out)


def traffic(level):
    if level == "far":
        stations = [REAR, -2.01, -1.93, -1.60, -1.25, -1.17, -.80, -.20, .10, .225, .33, .62, .99, 1.05, 1.40, 1.75, 1.97, FRONT]
    else:
        stations = [REAR, -1.95, -1.23, -1.16, -.20, .19, .32, .99, 1.06, 1.60, FRONT]
    parts, hull = light(COACH, level, stations, (ARCH_F, ARCH_B), [], ((FROM_FRONT, SCREEN), (FROM_BACK, BACKLIGHT)), .47, SILL)
    right = [decal(hull, SIDE_R, [p[:2] for p in FRAME], TRIM, .004)]
    right += [decal(hull, SIDE_R, rounded(p, .02, 1) if level == "far" else [q[:2] for q in p], GLASS, .009) for p in SIDE_GLASS[:3 if level == "far" else 2]]
    right += [decal(hull, FROM_FRONT, HEADLAMP, LAMP, .004), decal(hull, CORNER_F, TURN, AMBER, .005),
              decal(hull, CORNER_B, [(-.262, .584), (.048, .584), (.048, .682), (-.262, .682)], TAIL, .005),
              decal(hull, CORNER_B, [(-.262, .682), (-.18, .682), (-.18, .784), (-.262, .784)], TAIL, .005),
              decal(hull, CORNER_B, [(-.18, .682), (-.10, .682), (-.10, .784), (-.18, .784)], REFLECTOR, .005),
              decal(hull, CORNER_B, [(-.10, .682), (.048, .682), (.048, .784), (-.10, .784)], AMBER, .005),
              decal(hull, SIDE_R, [(-1.905, .564), (1.905, .564), (1.905, .588), (-1.905, .588)], TRIM, .005)]
    if level == "far":
        right += [decal(hull, SIDE_R, [(-1.25, z), (-1.735, z), (-1.74, z + .013), (-1.25, z + .013)], TRIM, .004) for z in (.856, .888)]
        right.append(box((.868, .612, .940), (.180, .080, .108), TRIM))
    parts += both(right)
    parts.append(decal(hull, FROM_BACK, [(-.728, .886), (.728, .886), (.668, .966), (-.668, .966)], SATIN, .005))
    parts.append(decal(hull, FROM_BACK, box_of(-.262, .262, .616, .728), TRIM, .005))
    for front in (True, False):
        o = bumper(front, level)
        parts.append(o)
        if front:
            parts += [decal(o, FROM_FRONT, [(-.560, .300), (.560, .300), (.600, .386), (-.600, .386)], TRIM, .004), decal(o, FROM_FRONT, box_of(-.25, .25, .408, .516), TRIM, .006)]
    return parts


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
    run(Spec("bx", AXLE, RADIUS, .165, TRACK, .187, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False), build)
