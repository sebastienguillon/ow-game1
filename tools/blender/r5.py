"""First series short hatch: three-door TL, and the later five-door (laureate.py). Run as in carkit.py.

Every outline below was traced from side, front and rear photos and turned into metres. What makes the shape: one smooth
pressing from sill to roof, a long flat roof, a tail in one plane with lamps and air vents on its bevelled corners, and
plastic bumpers that wrap around to the wheel arches.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from coachwork import *
from seats import seating

AXLE, TRACK, RADIUS = 1.2095, .6415, .279
FRONT, REAR = 1.672, -1.732
# The middle of the car in side view: bonnet, windscreen, roof, tailgate.
CENTRE = Curve((REAR, .728), (-1.715, .762), (-1.60, .925), (-1.268, 1.292), (-1.245, 1.322), (-1.21, 1.341), (-1.07, 1.357), (-.85, 1.367),
               (-.5, 1.372), (-.17, 1.369), (.04, 1.361), (.17, 1.350), (.235, 1.333), (.285, 1.302), (.38, 1.215), (.509, 1.098),
               (.637, .984), (.722, .912), (.76, .904), (.92, .894), (1.1, .878), (1.28, .857), (1.42, .836), (1.54, .818),
               (1.61, .803), (FRONT, .786))
WIDTH = Curve((REAR, .722), (-1.62, .737), (-1.4, .750), (-1.1, .7575), (-.3, .762), (.6, .762), (1.2, .757), (1.45, .748), (1.58, .737), (FRONT, .722))


def w(inward, tail=0.0, nose=0.0):
    return lambda y: WIDTH(y) - inward - tail * smooth(-1.05, REAR, y) - nose * smooth(1.2, FRONT, y)


BOTTOM = Curve((REAR, .43), (-1.55, .40), (-1.45, .275), (1.40, .275), (1.52, .36), (FRONT, .40))
LINES = [Line(BOTTOM, w(.090), 2), Line(lambda y: max(BOTTOM(y) + .055, .384), w(.034), 1, True),
         Line(lambda y: max(BOTTOM(y) + .075, .398), w(.020), 3), Line(.52, w(.001), 2), Line(.60, w(0), 3),
         Line(.72, w(.004), 3), Line(.81, w(.013), 2), Line(.870, w(.029, .004, .012), 2), Line(.925, w(.050, .012, .02), 3),
         Line(1.10, w(.106, .028, .03), 4), Line(1.36, w(.192, .040, .03), 1)]


def top(x, y):
    bow = (.10 + .20 * smooth(.25, .68, y) * smooth(1.25, .80, y)) * smooth(.12, .3, y) - .11 * smooth(-.95, -1.25, y)
    z = CENTRE(y + bow * x * x)
    a = abs(x)
    # A broad bonnet, one step above the wings; a gently domed roof.
    hood = smooth(.70, .80, y)
    return z - .085 * x * x * (1 - hood) - hood * (.030 * x * x + .010 * smooth(.56, .64, a))


def corner(y):
    return .046 + .026 * smooth(-1.12, -1.25, y) - .004 * smooth(.6, .8, y)


def bevel(y):
    return .85 * smooth(-1.10, -1.24, y)


def warp(x, y, z):
    f, b = smooth(1.30, FRONT, y), smooth(-1.45, REAR, y)
    a = abs(x)
    # The face leans back above the bumper; both ends are bowed in plan.
    y -= f * (.075 * x * x + .040 * (a / .72) ** 9 + .26 * max(z - .66, 0) + .05 * smooth(.52, .38, z))
    y += b * (.085 * x * x + .040 * smooth(.56, .42, z))
    return x, y, z


STATIONS = [*np.linspace(REAR, -1.12, 38), *np.linspace(-1.06, .12, 17), *np.linspace(.17, .80, 38), *np.linspace(.84, FRONT, 24)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .07, .12, .16, .22, .34, .5, .7, .85, 1], warp, .034, .016, bevel=bevel)

ARCH_F = smooth_line([(1.500, .30), (1.484, .379), (1.455, .481), (1.413, .562), (1.348, .614), (1.262, .640), (1.133, .643), (1.052, .624),
                      (.987, .575), (.941, .500), (.906, .420), (.876, .345), (.858, .28)], 3)
ARCH_B = smooth_line([(-.882, .28), (-.892, .335), (-.905, .405), (-.938, .480), (-1.006, .528), (-1.101, .549), (-1.214, .553), (-1.347, .546),
                      (-1.435, .531), (-1.500, .494), (-1.546, .432), (-1.572, .37), (-1.585, .31)], 3)

FRONT_GLASS = [(.447, .934, .012), (.300, 1.094, .3), (.158, 1.250, .05), (.070, 1.287, .12), (-.12, 1.293, .3), (-.268, 1.297, .022), (-.284, 1.235, .1), (-.227, .926, .012)]
FIVE = [FRONT_GLASS, [(-.337, .930, .012), (-.396, 1.268, .04), (-.440, 1.299, .03), (-.62, 1.301, .3), (-.815, 1.297, .06), (-.945, 1.130, .3), (-1.076, .932, .012)]]
THREE = [[(.447, .934, .012), (.300, 1.094, .3), (.158, 1.250, .05), (.070, 1.287, .12), (-.12, 1.293, .3), (-.385, 1.297, .022), (-.392, 1.2, .1), (-.375, .926, .012)],
         [(-.468, .926, .012), (-.470, 1.297, .022), (-.65, 1.301, .3), (-.870, 1.293, .05), (-.955, 1.19, .3), (-1.196, .930, .020)]]
SCREEN = mirror_x([(0, 1.312, .5), (.36, 1.303, .3), (.515, 1.286, .055), (.632, .962, .05), (.40, .938, .3), (0, .930, .5)])
BACKLIGHT = mirror_x([(0, 1.268, .5), (.30, 1.266, .3), (.478, 1.256, .055), (.548, .958, .055), (.30, .946, .3), (0, .944, .5)])
# Looks at the bevelled rear corner, which carries the air vent and the lamp.
CORNER = Frame((.6, -1.6, 0), (1, 1, 0), (-1, 1, 0))
VENT = [(.088, .957), (.150, .957), (.292, 1.262), (.236, 1.262)]
LAMP_OUT = [(-.062, .700), (.050, .700), (.140, .920), (.040, .920)]
HEADLAMP = [(.424, .619), (.668, .619), (.661, .781), (.431, .781)]


def on_corner(shape):
    """A piece of the rear corner's outline between two heights, given as shares of the lamp."""
    a, b, c, d = [Vector(p) for p in LAMP_OUT]
    return [tuple(a.lerp(d, v).lerp(b.lerp(c, v), u)) for u, v in shape]


def shell(parts, panes, five):
    hull = COACH.hull()
    skin = Skin(hull)
    glass = FIVE if five else THREE
    cuts = [COACH.room(-1.30, .62, .30, shelf=(-.80, .62))] + tub(ARCH_F, .44) + tub(ARCH_B, .44)
    for line in glass:
        cuts += hole(rounded(line, .02))
    cuts += [pocket(skin, FROM_FRONT, rounded(SCREEN, .05), .16, TRIM, .09), pocket(skin, FROM_BACK, rounded(BACKLIGHT, .05), .16, TRIM, .09)]
    # Openings of the lamps and the dark grille between and below them.
    cuts.append(pocket(skin, FROM_FRONT, rounded(mirror_x([(0, .668), (.388, .668, .012), (.421, .616, .008), (0, .616)]), .01), .030, TRIM, .06))
    carve(hull, cuts)
    parts.append(hull)
    right, clear = [], []
    for line in glass:
        g, seal = glaze(skin, SIDE_R, rounded(line, .02), .013)
        clear.append(g)
        right += seal
    for frame, line, bright in ((FROM_FRONT, SCREEN, None), (FROM_BACK, BACKLIGHT, None)):
        g, seal = glaze(skin, frame, rounded(line, .05), .024, bright, .12)
        panes.append(g)
        parts += seal
    panes += both(clear)
    right += [lip(skin, ARCH_F, rise=.007, width=.030), lip(skin, ARCH_B, rise=.007, width=.030)]

    post = -.300 if five else -.428
    gap = [(.655, .398), (.672, .48), (.677, .593), (.665, .744), (.632, .855), (.588, .908), (.515, .938)]
    right.append(seam(skin, SIDE_R, gap + [(.380, 1.078), (.228, 1.240), (.170, 1.284), (.070, 1.311), (-.12, 1.317), (post, 1.320)]))
    if five:
        middle = [(-.307, 1.316), (-.312, 1.22), (-.283, .99), (-.272, .90), (-.253, .798), (-.234, .646), (-.230, .514), (-.232, .398)]
        right.append(seam(skin, SIDE_R, [(-.307, 1.320), (-.62, 1.323), (-.835, 1.318), (-.885, 1.276), (-1.030, 1.062), (-1.098, .945), (-1.103, .875),
                                         (-1.066, .757), (-.982, .625), (-.894, .512), (-.836, .414), (-.826, .398)]))
        right.append(seam(skin, SIDE_R, [(.655, .398), (-.826, .398)], n=0))
    else:
        middle = [(-.428, 1.318), (-.433, 1.2), (-.424, .99), (-.431, .80), (-.452, .64), (-.468, .50), (-.470, .398)]
        right.append(seam(skin, SIDE_R, [(.655, .398), (-.470, .398)], n=0))
    right.append(seam(skin, SIDE_R, middle))
    # Roof joint: the roof panel ends in a fine gutter above the doors.
    gutter = [(.560, .982), (.400, 1.122), (.262, 1.262), (.190, 1.306), (.08, 1.327), (-.12, 1.332), (-.6, 1.334), (-1.02, 1.328), (-1.19, 1.312)]
    right.append(ribbon(skin, SIDE_R, smooth_line(gutter, 5), .007, TRIM, .0035, step=.018))

    # Sill below the doors.
    right.append(strip(skin, SIDE_R, [(.862, .383), (-.878, .383)], .012, .006, RIM if five else TRIM))
    if five:
        right.append(strip(skin, SIDE_R, [(.852, .330), (-.872, .330)], .072, .004, ENAMEL))
        # A thin coachline, and handles in a recessed cup.
        for a, b in ((1.42, .690), (.662, -.246), (-.264, -1.088), (-1.112, -1.42)):
            n = max(2, int(abs(a - b) / .15))
            right.append(ribbon(skin, SIDE_R, [(a + (b - a) * t, coachline(a + (b - a) * t)) for t in np.linspace(0, 1, n + 1)], .0055, TAIL, .002))
    else:
        right.append(ribbon(skin, SIDE_R, [(.856, .330), (-.876, .330)], .092, TRIM, .002))
    for y in ((-.135, -.985) if five else (-.335,)):
        z = coachline(y) + .002 if five else .846
        if five:
            right += handle(skin, y, z)
        else:
            # The first series has an upright lever at the edge of the door.
            line = rounded([(y - .062, z - .055), (y - .018, z - .055), (y - .018, z + .046), (y - .062, z + .046)], .014)
            right.append(patch("cup", skin, SIDE_R, line, TRIM, .003, .03))
            x = SIDE_R.shoot(skin, (y - .04, z))[0].x
            right.append(box((x + .010, y - .040, z - .004), (.018, .020, .086), TRIM, .007, 2))
        if y > -.5:
            p, nor, _ = SIDE_R.shoot(skin, (y - .035, z - .072))
            right.append(turned([(-.002, .013), (.004, .012), (.006, 0)], 14, CHROME, p, nor))
    parts += both(right)

    # Bonnet: the shut line runs from the lamps to the screen pillars.
    lid = [(.655, .748), (.660, .95), (.655, 1.25), (.640, 1.46), (.622, 1.575)]
    parts += both([seam(skin, FROM_TOP, lid)])
    parts.append(seam(skin, FROM_TOP, [(-.655, .748), (-.35, .768), (0, .776), (.35, .768), (.655, .748)]))
    for x in np.linspace(.09, .27, 8):
        parts += both([ribbon(skin, FROM_TOP, [(x, .815), (x, .905)], .009, TRIM, .0015)])
    # Tailgate.
    gate = mirror_x([(0, 1.306), (.38, 1.302), (.522, 1.288), (.553, 1.24), (.612, .955), (.606, .72), (.60, .622), (.57, .603), (0, .603)])
    parts.append(ribbon(skin, FROM_BACK, rounded(gate, .02), .0045, TRIM, .0012, True, .02))
    p, nor, _ = SIDE_R.shoot(skin, (-1.478, .640))
    parts += [turned([(-.004, .043), (.007, .043), (.011, .037), (.012, 0)], 24, TRIM, p, nor),
              turned([(.011, .012), (.015, .010), (.015, 0)], 12, RIM, p, nor)]
    return skin


def coachline(y):
    """Height of the painted line under the windows, at the level of the handles."""
    return Curve((-1.45, .862), (-.65, .861), (.3, .846), (.87, .836), (1.25, .822), (1.52, .796))(y)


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
    # Clear rectangular lamps with a thin frame, flush with the bonnet.
    edge = rounded(HEADLAMP, .014)
    right.append(patch("lampbed", skin, FROM_FRONT, edge, TRIM, .002, .05))
    a = [(.432, .626), (.661, .626), (.654, .774), (.438, .774)]
    lens = quad_lens(lambda u, v, d: ahead(u, v, d + .005), a, LAMP, .010, 14)
    frost(lens, 6)
    right.append(lens)
    right.append(ribbon(skin, FROM_FRONT, edge, .008, RIM, .006, True, .03, .004))
    # Dark ribbed band under lamps and bonnet, with a bright line on top.
    band = rounded([(-.692, .560), (.692, .560), (.684, .611), (-.684, .611)], .008)
    parts.append(patch("band", skin, FROM_FRONT, band, TRIM, .003, .05))
    for z in (.584, .594, .604):
        parts.append(strip(skin, FROM_FRONT, [(x, z) for x in np.linspace(-.684, .684, 15)], .006, .008, TRIM, .1))
    parts.append(strip(skin, FROM_FRONT, [(x, .613) for x in np.linspace(-.684, .684, 15)], .007, .008, RIM, .1))
    for z in (.626, .638, .650, .660):
        half = .416 - (z - .616) * .55
        parts.append(tube([ahead(x, z, -.012) for x in np.linspace(-half, half, 9)], .0035, CABIN, 4))
    parts += badges.lozenge(badges.spot(skin, FROM_FRONT, (0, .716)), .076)
    parts += both(right)
    parts += wiper(skin, ((-.12, .932, -.56, .975), (.42, .938, .03, .985)))


def tail(parts, skin, five):
    back, side = on(skin, FROM_BACK), on(skin, CORNER)
    right = [patch("lampbed", skin, CORNER, rounded(LAMP_OUT, .008), TRIM, .002, .04)]
    for v0, v1, m in ((.03, .655, TAIL), (.675, .97, AMBER)):
        c = on_corner([(.05, v0), (.95, v0), (.95, v1), (.05, v1)])
        right.append(quad_lens(lambda u, v, d: side(u, v, d + .004), c, m, .010, 0, 5))
        for t in (.25, .5, .75):
            q = on_corner([(.08, v0 + (v1 - v0) * t), (.92, v0 + (v1 - v0) * t)])
            right.append(tube([side(*q[0], .0145), side(*[(a + b) / 2 for a, b in zip(*q)], .0165), side(*q[1], .0145)], .0016, m, 4))
    # Air outlet above the lamp: a slim louvred panel.
    right.append(patch("vent", skin, CORNER, rounded(VENT, .010), RIM if five else TRIM, .003, .05))
    a, b, c, d = [Vector(p) for p in VENT]
    for t in np.linspace(.05, .95, 20):
        p, q = a.lerp(d, t), b.lerp(c, t)
        right.append(tube([side(*p.lerp(q, .10), .005), side(*p.lerp(q, .90), .005)], .0030, SEAT if five else CABIN, 4))
    parts += both(right)
    # Number plate between its two lamps, lock, wiper and plain lettering.
    lean = math.atan2(.332, .367)
    c = FROM_BACK.shoot(skin, (0, .800))[0] + Vector((0, -.010, 0))
    plate = number_plate(Vector((0, 0, 0)), True, TRIM, PLATE, (.46, .108), label="2586 JV 92" if five else "5623 NB 75")
    for o in plate:
        o.data.transform(Matrix.Translation(c) @ Matrix.Rotation(-(math.pi / 2 - lean) * .62, 4, "X"))
    parts += plate
    for s in SIDES:
        q = FROM_BACK.shoot(skin, (s * .275, .806))[0]
        parts.append(box(q + Vector((0, -.012, 0)), (.066, .050, .078), TRIM, .012, 2, rot=(-.5, 0, 0)))
        parts.append(box(q + Vector((-s * .020, -.030, 0)), (.022, .026, .060), REFLECTOR, .005, 1, rot=(-.5, 0, 0)))
    q, nor, _ = FROM_BACK.shoot(skin, (0, .672))
    parts += [turned([(-.004, .020), (.010, .019), (.013, .013), (.013, 0)], 18, CHROME, q, nor), box(q + nor * .013, (.003, .004, .014), TRIM)]
    if five:
        parts += badges.label(badges.spot(skin, FROM_BACK, (-.400, .690), True), .118, .022, "RENAULT 5", PLATE, TRIM, .0125, .098)
        parts += badges.shadowed(badges.spot(skin, FROM_BACK, (.400, .694), True), "Lauréate", .024, .125, bold=.0, slant=.35)
        for s, frame in ((1, SIDE_R), (-1, SIDE_R.mirrored())):
            parts.append(badges.word(badges.spot(skin, frame, (-1.290, coachline(-1.290) - .030), True), "TL", .032, TAIL, slant=.3, z1=.003))
    else:
        parts += badges.label(badges.spot(skin, FROM_BACK, (-.395, .690), True), .128, .025, "RENAULT 5", PLATE, BLUE, .0140, .108)
        parts += badges.label(badges.spot(skin, FROM_BACK, (.415, .690), True), .048, .025, "TL", PLATE, TRIM, .0140)
    q = [back(x, z, .012) for x, z in ((.045, .962), (.115, 1.00), (.30, 1.035))]
    parts += [tube([back(.03, .940, .002), back(.045, .962, .016), back(.16, 1.012, .018)], .0045, TRIM, 5),
              tube(q, .005, TRIM, 5), turned([(0, .016), (.016, .013), (.018, 0)], 12, TRIM, back(.03, .938, 0), (0, -.7, .7))]


def bumper(front, five, level=None):
    """A thick plastic skin from arch to arch. Its ends are cut to the curve of the arch, the lower edge tucks in."""
    n = 3 if not level else 0
    if front:
        half = [(.760, 1.470), (.763, 1.560), (.752, 1.625), (.715, 1.668), (.600, 1.697), (.350, 1.722), (0, 1.732)]
        prof = [(.584, .110), (.586, .012), (.578, .0), (.470, .002), (.405, .010), (.352, .026), (.334, .026), (.316, .018), (.306, .024), (.306, .110)]
    else:
        half = [(.760, -1.452), (.764, -1.580), (.752, -1.668), (.712, -1.718), (.600, -1.752), (.350, -1.782), (0, -1.794)]
        prof = [(.590, .120), (.592, .012), (.584, .0), (.500, .004), (.440, .022), (.385, .060), (.368, .078), (.366, .130)]
    if level:
        half = half if level == "far" else [half[i] for i in (0, 2, 3, 4, 6)]
        prof = [prof[i] for i in ((0, 1, 3, 5, 8, 9) if front else (0, 1, 3, 5, 7))]
    path = plan(half, n)
    end = (ARCH_F if front else ARCH_B)
    s = 1 if front else -1

    def shape(p, i, count):
        return prof

    o = wrap(path, shape, PAINT if five else PLASTIC)
    # Follow the wheel arch: the lower the point, the further forward (or back) the end of the bumper lies.
    top_y = 1.470 if front else -1.452
    foot = Curve((.30, .055), (.38, .040), (.48, .012), (.56, -.012), (.60, -.020)) if front else Curve((.36, .125), (.43, .092), (.50, .045), (.56, .0), (.60, .0))
    for v in o.data.vertices:
        k = smooth(top_y + s * .13, top_y, v.co.y) if front else smooth(top_y - .16, top_y, v.co.y)
        v.co.y += s * foot(v.co.z) * k
    return o, path


def bumpers(parts, five):
    for front in (True, False):
        o, path = bumper(front, five)
        skin = Skin(o)
        parts.append(o)
        s = 1 if front else -1
        # Fine ribs around the corners.
        for z in np.linspace(.478, .562, 6):
            for k in SIDES:
                line = [p for p in path if p.x * k > .36]
                pts = []
                for p in line:
                    d = Vector((-p.x * .9, -(p.y - s * .9), 0)).normalized() if abs(p.x) > .70 else Vector((0, -s, 0))
                    h = skin.hit(Vector((p.x, p.y, z)) - d * .3, d)
                    if h:
                        pts.append(h[0] + h[1] * .0005)
                if len(pts) > 2:
                    parts.append(tube(pts, .0030, RIM if five else TRIM, 4))
        f = on(skin, FROM_FRONT if front else FROM_BACK)
        if front:
            for k in SIDES:
                a = [(.455, .418), (.600, .418), (.600, .487), (.455, .487)]
                a = [(k * x, z) for x, z in a]
                if k < 0:
                    a = [a[1], a[0], a[3], a[2]]
                parts.append(patch("turn", skin, FROM_FRONT, rounded(a, .008), TRIM, .002, .06))
                for x0, x1, m in ((.462, .497, REFLECTOR), (.502, .593, AMBER)):
                    b = [(k * x, z) for x, z in ((x0, .425), (x1, .425), (x1, .480), (x0, .480))]
                    b = b if k > 0 else [b[1], b[0], b[3], b[2]]
                    parts.append(quad_lens(lambda u, v, d: f(u, v, d + .003), b, m, .007, 0, 3))
            slot = rounded([(-.330, .440), (.330, .440), (.330, .492), (-.330, .492)], .010)
            parts.append(patch("slot", skin, FROM_FRONT, slot, TRIM if five else CABIN, .002, .08))
            for x in np.linspace(-.30, .30, 11):
                parts.append(box(f(x, .466, .003), (.008, .010, .050), PAINT if five else PLASTIC, .002, 1))
            parts += number_plate(f(0, .365, .022), False, TRIM, PLATE, (.46, .100), label="2586 JV 92" if five else "5623 NB 75")
        else:
            for k in SIDES:
                b = [(k * x, z) for x, z in ((.40, .468), (.475, .468), (.475, .500), (.40, .500))]
                b = b if k > 0 else [b[1], b[0], b[3], b[2]]
                parts.append(quad_lens(lambda u, v, d: f(u, v, d + .003), b, TAIL, .006, 0, 3))


def mirrors(parts, five):
    """Black door mirrors on a short foot in the corner of the window."""
    one = [box((.708, .432, .952), (.030, .070, .040), TRIM, .010, 2), tube([(.712, .430, .952), (.752, .425, .962)], .014, TRIM, 7),
           box((.800, .428, .985), (.150, .062, .108), TRIM, .022, 3, rot=(0, 0, -.12)),
           box((.797, .394, .985), (.128, .008, .086), REFLECTOR, .004, 1, rot=(0, 0, -.12))]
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
        # Pressed steel: a raised ring around the hub, rounded slots near the rim.
        parts += [spin([(.050, 0, None), (.050, .030, TRIM), (.056, .034, RIM), (.058, .060, RIM), (.050, .078, RIM), (.034, .092, RIM)], 24),
                  vents(.034, .092, .150, 8, .62, RIM, .62),
                  spin([(.034, .150, None), (.040, .158, RIM), (.058, .164, RIM), (.063, .171, RIM), (.058, .179, CHROME), (-.06, .176, TRIM), (-.06, 0, TRIM)], 24)]
        bolts, far = 3, .046
        face_x = .052
    for i in range(bolts):
        _, y, z = polar(0, far, math.tau * i / bolts + .5)
        parts.append(spin([(face_x + .012, 0, None), (face_x + .012, .009, CHROME), (face_x, .011, RIM)], 6, (y, z)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def traffic(level, five):
    """The light versions, from the same lines and outlines."""
    if level == "far":
        stations = [REAR, -1.69, -1.60, -1.44, -1.265, -1.21, -.95, -.40, .10, .235, .30, .50, .72, .80, 1.10, 1.40, 1.58, FRONT]
    else:
        stations = [REAR, -1.60, -1.265, -1.20, -.40, .20, .30, .72, .80, 1.35, FRONT]
    parts, hull = light(COACH, level, stations, (ARCH_F, ARCH_B), FIVE if five else THREE, ((FROM_FRONT, SCREEN), (FROM_BACK, BACKLIGHT)))
    right = [decal(hull, FROM_FRONT, HEADLAMP, LAMP, .006)]
    for v0, v1, m in ((0, .66, TAIL), (.66, 1, AMBER)):
        right.append(decal(hull, CORNER, on_corner([(0, v0), (1, v0), (1, v1), (0, v1)]), m, .005))
    if level == "far":
        right += [decal(hull, CORNER, VENT, PLASTIC if five else TRIM), box((.800, .428, .985), (.150, .062, .108), TRIM),
                  decal(hull, SIDE_R, [(-.876, .290), (.856, .290), (.856, .374), (-.876, .374)], ENAMEL if five else TRIM)]
    parts += both(right)
    parts.append(decal(hull, FROM_FRONT, [(-.69, .545), (.69, .545), (.69, .600), (.42, .604), (.39, .650), (-.39, .650), (-.42, .604), (-.69, .600)], TRIM, .005))
    for front in (True, False):
        o, _ = bumper(front, five, level)
        parts.append(o)
    parts += [box((0, 1.738, .365), (.46, .012, .100), TRIM), box((0, -1.690, .800), (.46, .030, .105), TRIM, rot=(-.45, 0, 0))]
    for s in SIDES:
        parts.append(box((s * .530, 1.706, .452), (.13, .012, .060), AMBER, rot=(0, 0, -s * .12)))
    return parts


def build(five):
    parts, panes = [], []
    skin = shell(parts, panes, five)
    face(parts, skin, five)
    tail(parts, skin, five)
    bumpers(parts, five)
    mirrors(parts, five)
    seating(parts, .311, -.150, .468, -.960)
    parts += [box((0, .470, .800), (1.26, .34, .17), CABIN, .045, 3), box((-.311, .350, .862), (.40, .20, .08), TRIM, .025, 3),
              box((0, -.45, .292), (1.30, 1.80, .02), CABIN), tube([(-.351, -1.29, .25), (-.351, -1.66, .285)], .017, PLASTIC, 10),
              tube([(0, -.02, 1.352), (0, -.03, 1.368), (0, .30, 1.66)], .0028, TRIM, 5), box((0, .185, 1.262), (.20, .030, .060), TRIM, .012, 2)]
    return done(parts, panes, wheel(five))


def export(five=False):
    run(Spec("laureate" if five else "renault5", AXLE, RADIUS, .148, TRACK, .173, lambda p: True, lift=.016,
             far_only=lambda level: traffic(level, five), disc=RIM, far_glass=False), lambda: build(five))


if __name__ == "__main__":
    export()
