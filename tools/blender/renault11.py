"""French five-door hatchback of the early 1980s, the sister of `renault9.py`. Run as in carkit.py.

It shares everything ahead of the rear doors with the saloon. Its own: two pairs of square lamps in a black panel, flashers in the
bumper, a glass hatch that wraps around the tail in a dark frame, a black lip below it, and charcoal lower flanks.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from renault9 import *
from renault9 import top as saloon_top, warp as saloon_warp, corner as saloon_corner

AXLE = 1.2415
REAR = -1.930
PLATE_TEXT = "8027 RE 75"
# Behind the doors everything is measured in seven photos at once. The rear window is a bubble: almost straight across the middle, then sharply around the
# corners, and its lower edge lies just ahead of the lip.
CENTRE = Curve((-2.10, .840), (-1.95, .915), (-1.862, .960), (-1.837, .9727), (-1.70, 1.0315), (-1.55, 1.111), (-1.40, 1.183), (-1.25, 1.2535), (-1.105, 1.2964), (-1.04, 1.3125), (-.96, 1.3265), (-.80, 1.3375), *NOSE)
LAST = Curve((REAR, .830), (-1.923, .868), (-1.913, .905), (-1.900, .938), (-1.880, .965), (-1.845, 1.02), (-1.70, 1.40))   # the rounded upper edge of the tailgate, before `warp`
BOW = Curve((-1.84, .09), (-1.74, .165), (-1.634, .182), (-1.55, .225), (-1.46, .266), (-1.40, .283), (-1.33, .316), (-1.25, .346), (-1.135, .378), (-1.05, .392), (-1.0, .385), (-.72, 0))
FOLD = Curve((REAR, .828), (-1.1, .827), (-.60, .818), (0, .808), *drawn(*GAP))


def warp(x, y, z):
    """The tail is almost straight across, leans forward towards the top and tucks in below the lamps."""
    if y > 0:
        return saloon_warp(x, y, z)
    return x, y + smooth(-1.55, -1.92, y) * (.11 * x * x + (.12 + .07 * x * x) * max(z - .62, 0) + .32 * max(.63 - z, 0)), z


def placed(z, *pts):
    """A half width over y, measured on the finished car: `warp` moves the stations near the tail, so solve for the one that ends up in the right place."""
    c = Curve(*pts)

    def x(y):
        v = c(y)
        for _ in range(12 if y < -1.5 else 0):
            v = c(warp(v, y, at(z, y))[1])
        return v
    return x


# The body turns the corner beside the lamps within a hand's breadth, from y = -1.88 to -1.78. Every line of the flank does so in its own place.
WIDTH = placed(.715, (-1.879, .640), (-1.8745, .668), (-1.865, .693), (-1.848, .717), (-1.831, .732), (-1.811, .7425), (-1.786, .748), (-1.770, .7505), (-1.74, .7540), (-1.70, .758), (-1.65, .7615), (-1.584, .766), (-1.50, .769),
               (-1.24, .770), (-.60, .784), (0, .787), (.80, .784), (1.24, .770), (1.53, .750), (1.74, .728), (1.86, .714), (FRONT, .708))
LINES = flank(WIDTH, FOLD, (.012, .038, .064, .060, .050, .045), -1.05)


def leaning(n, *pts, ahead=.12):
    """A line of the flank or the cabin: as in the saloon as far back as y = `ahead`, behind it through measured points."""
    line = LINES[n]
    c = placed(line.z, *pts, (ahead, at(line.x, ahead)))
    LINES[n] = Line(line.z, lambda y: at(line.x, y) if y > ahead else c(y), line.n, line.crease, line.fine)


leaning(4, (-1.872, .640), (-1.865, .668), (-1.851, .698), (-1.832, .726), (-1.808, .743), (-1.78, .751), (-1.74, .756), (-1.70, .759), (-1.60, .765), ahead=-1.50)
leaning(7, (-1.864, .640), (-1.860, .670), (-1.850, .697), (-1.829, .714), (-1.804, .7230), (-1.775, .729), (-1.70, .7385), (-1.60, .748), ahead=-1.50)
leaning(8, (-1.855, .640), (-1.852, .672), (-1.843, .694), (-1.829, .706), (-1.806, .7165), (-1.775, .722), (-1.70, .731), (-1.60, .741), ahead=-1.50)
leaning(-6, (-1.848, .645), (-1.840, .674), (-1.825, .692), (-1.805, .702), (-1.78, .709), (-1.75, .713), (-1.70, .716), (-1.60, .720), (-1.48, .723), (-1.10, .727), (-.80, .729), (-.20, .728))
leaning(-5, (-1.86, .630), (-1.83, .665), (-1.80, .680), (-1.75, .696), (-1.56, .708), (-1.42, .698), (-1.28, .692), (-1.10, .688), (-.80, .690), (-.30, .694), (0, .690))
leaning(-4, (REAR, .640), (-1.40, .664), (-1.28, .657), (-1.10, .647), (-.80, .648), (-.30, .655), (0, .656))
leaning(-3, (REAR, .600), (-1.40, .620), (-1.15, .607), (-.80, .602), (-.30, .609), (0, .614))
leaning(-2, (REAR, .550), (-1.40, .570), (-1.02, .543), (-.80, .551), (-.30, .565), (0, .575))
leaning(-1, (REAR, .480), (-1.40, .500), (-1.02, .465), (-.80, .475), (-.30, .489), (0, .505))


def bubble(x, y):
    """The skin behind the doors, seen from above: towards the sides it lies further forward."""
    a = abs(x) / .65
    b = min(a, .94)
    turn = .37 * b * b + .63 * b ** 9.7 + (a - b) * 4.27
    z = CENTRE(max(y - BOW(y) * turn, -2.10)) - .058 * x * x * smooth(-1.05, -.80, y)
    # Outside the lower corners of the glass the frame of the hatch falls to the shoulder.
    return z - max(z - .910, 0) * smooth(0, .045, (abs(x) - .705) * .809 - (y + 1.660) * .588)


def top(x, y):
    if y > -.45:
        return saloon_top(x, y)
    behind = warp(x, y, bubble(x, y))[1]   # `warp` still moves the tail: measured is where it ends up
    return min(bubble(x, behind), LAST(y))


def corner(y):
    return saloon_corner(y) if y > -.95 else .042 - .022 * smooth(-1.02, -1.16, y)


STATIONS = [*np.linspace(REAR, -1.86, 12), *np.linspace(-1.84, -1.02, 42), *AHEAD]
COACH = Coach(STATIONS, LINES, top, corner, [0, .025, .05, .075, .10, .125, .15, .18, .21, .28, .36, .45, .55, .66, .77, .89, 1], warp, .010, .020)
COACH.valley = "flat"   # both ends are almost level along their upper edge: rows of the end panels through its columns would cross each other
BACKLIGHT = mirror_x([(0, 1.3015, .5), (.26, 1.2965, .3), (.506, 1.273, .035), (.566, 1.185, .3), (.658, 1.020, .3), (.692, .973, .045), (.60, .957, .12), (.40, .966, .3), (0, .969, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [DOOR_GLASS, REAR_GLASS], SCREEN, BACKLIGHT, (-1.74, .64, .235, (-.80, .60)), .44, .310, (.030, .020, .030), (None, None, None), .012, .025, (.016, .046), (None, None), rubber=TIRE, even=4)
LAMPS, LAMP_Z = ((.328, .490), (.517, .672)), (.559, .670)
FLASHER = (.428, .553, .4255, .467)
# The hatch has a dark frame all around its rubber, in every photo and in every colour of paint. Its outer edge: across the roof (x, y), down the pillar and
# along the shoulder (y, z), and in under the lip (x, z).
FRAME_TOP = [(0, -1.008), (.22, -1.006), (.37, -1.009), (.47, -1.008), (.515, -1.009), (.543, -1.019), (.558, -1.045), (.574, -1.085)]
FRAME_SIDE = [(-1.150, 1.195), (-1.249, 1.120), (-1.346, 1.046), (-1.428, .980), (-1.474, .935), (-1.514, .907), (-1.550, .899), (-1.616, .898), (-1.675, .8965), (-1.730, .895)]
FRAME_FOOT = [(.600, .9030), (.550, .9065), (.450, .915), (.360, .928), (.180, .940)]
FRAME_Z = Curve((-2.0, .897), *FRAME_SIDE, (-1.085, 1.243), (-1.046, 1.268), (-1.024, 1.279), (-1.008, 1.285))
# The lamps: the joint between the outer and the inner one, the inner end of that, and the heights of the red, amber and clear fields.
JOINT, INNER_END, LAMP_ROWS = .572, .302, (.636, .7095, .7745, .833)
ANCHORS = (.634, .7165, .7745, .834)   # the glass is straight between these heights
LAMP_END = Curve((.634, -1.776), (.834, -1.763))   # y of its edge on the flank
BEAM_B = [(.785, -1.500), (.7845, -1.525), (.7840, -1.543), (.7835, -1.559), (.779, -1.700), (.768, -1.850), (.735, -1.932), (.640, -1.966), (.360, -1.984), (0, -1.990)]
BEAM_IN = [(.685, -1.500), (.6845, -1.525), (.6840, -1.543), (.6835, -1.559), (.679, -1.695), (.672, -1.795), (.655, -1.845), (.600, -1.870), (.345, -1.885), (0, -1.890)]
LEDGE = Curve((-1.990, .090), (-1.966, .096), (-1.932, .083), (-1.850, .044), (-1.700, .022), (-1.500, .019))   # how far the body lies inside the bumper
BEAM_END = Curve((.300, -1.536), (.348, -1.529), (.387, -1.519), (.436, -1.490), (.474, -1.442), (.517, -1.470), (.560, -1.498))   # its front end is pointed like an arrow
# The moulding over the rear arch: points on the arch, and its outer edge beside them, level behind the door.
FLARE = [((-.903, .322), (-.868, .325)), ((-.906, .345), (-.871, .352)), ((-.930, .392), (-.897, .410)), ((-.962, .422), (-.935, .448)), ((-.998, .446), (-.982, .483)), ((-1.045, .4615), (-1.036, .507)),
         ((-1.075, .469), (-1.081, .520)), ((-1.10, .474), (-1.090, .558)), ((-1.17, .480), (-1.160, .558)), ((-1.242, .483), (-1.242, .558)), ((-1.30, .4805), (-1.310, .558)), ((-1.360, .476), (-1.385, .558)),
         ((-1.400, .467), (-1.437, .558)), ((-1.432, .459), (-1.480, .558))]


def tail_beam(p, i, n):
    """Upright along the wing; behind the car a broad ledge slopes down to it. A groove runs around it and stops short of the front end."""
    k, j, e = smooth(-1.66, -1.92, p.y), LEDGE(p.y), .006 * smooth(-1.545, -1.557, p.y)
    t, g = .560 + .008 * smooth(-1.60, -1.90, p.y), .4835 + .0195 * smooth(-1.52, -1.92, p.y)
    ledge = [(t - .004, j + .030), (t, j + .004), (t - .003, j * .78), (t - .013, j * .45), (t - .027, j * .17), (t - .040, j * .04), (t - .049, 0)]
    return ledge + [(g + .0105, 0), (g + .008, e), (g - .008, e), (g - .0105, 0), (.460, .003 + .004 * k), (.440, .010 + .022 * k), (.390, .012 + .060 * k), (.360, .020 + .080 * k), (.352, .07 + .08 * k), (.362, .10 + .08 * k)]


def tail_bumper(level=None):
    half, inner, prof = BEAM_B, BEAM_IN, tail_beam
    if level:
        half, inner = [[line[i] for i in (0, 5, 7, 9)] for line in (half, inner)]
        keep = (0, 1, 4, 6, 11, 14, 15) if level == "far" else (0, 1, 6, 12, 15)
        prof = lambda p, i, n: [tail_beam(p, i, n)[j] for j in keep]
    o = wrap(plan(half, 0 if level else 3), prof, PLASTIC, bands=None if level else {8: TRIM}, inner=plan(inner, 0 if level else 3))
    for v in o.data.vertices:
        if v.co.y > -1.62:
            v.co.y = -1.62 + (v.co.y + 1.62) / .12 * (BEAM_END(v.co.z) + 1.62)
    return o


def lower(c, n, z):
    return -1.09 < c.y < 1.04 and z < STRIP(c.y) + .003


def framed(c, n, z):
    """What lies under the dark frame, the glass and the lip: no paint can break through them in the simpler versions."""
    return c.y < -1.022 and c.z > FRAME_Z(c.y) + .016


def behind_arch(c, n, z):
    """The slit between the moulding over the arch and the end of the bumper."""
    return -1.55 < c.y < -1.41 and z < STRIP(c.y) + .003 and abs(c.x) > .6


def around_corner(skin):
    """point(u, z, d) on an outer tail lamp: from its joint with the inner one (u = 0) around the corner to its edge on the flank (1), always the same share of
    the way at every height, d ahead of the body. Straight up and down between the ANCHORS, or the glass would follow the folds of the flank."""
    axis, rows = Vector((.560, -1.700, 0)), []
    for z in ANCHORS:
        spots = []
        for a in np.linspace(-.10, 1.50, 96):
            out = Vector((math.sin(a), -math.cos(a), 0))
            spots.append(skin.hit(axis + out * .6 + Vector((0, 0, z)), -out)[0])
        for _ in range(6):
            spots = [spots[0]] + [(a + b * 2 + c) / 4 for a, b, c in zip(spots, spots[1:], spots[2:])] + [spots[-1]]
        along = np.concatenate([[0], np.cumsum([(q - p).length for p, q in zip(spots, spots[1:])])])
        first = float(np.interp(JOINT, [p.x for p in spots[:48]], along[:48]))
        rows.append((spots, along, first, float(np.interp(LAMP_END(z), [p.y for p in spots[40:]], along[40:])) - first))

    def on_row(row, u):
        spots, along, first, long = row
        s = first + u * long
        i = min(max(int(np.searchsorted(along, s)) - 1, 0), len(spots) - 2)
        way = spots[i + 1] - spots[i]
        return spots[i] + way * ((s - along[i]) / (along[i + 1] - along[i])), Vector((way.y, -way.x, 0)).normalized()

    def point(u, z, d):
        k = min(max(int(np.searchsorted(ANCHORS, z)) - 1, 0), len(ANCHORS) - 2)
        t = (z - ANCHORS[k]) / (ANCHORS[k + 1] - ANCHORS[k])
        (p, out), (q, out2) = on_row(rows[k], u), on_row(rows[k + 1], u)
        return p.lerp(q, t) + out.lerp(out2, t).normalized() * d
    return point


def across_back(skin):
    """point(u, z, d) on the inner red lamp, from the plate (0) to the joint (1)."""
    back = on(skin, FROM_BACK)

    def point(u, z, d):
        x = INNER_END + .0025 + (JOINT - .0055 - INNER_END - .0025) * u
        return back(x, ANCHORS[0], d).lerp(back(x, ANCHORS[1], d), (z - ANCHORS[0]) / (ANCHORS[1] - ANCHORS[0]))
    return point


def reach(z, grow=0.0, wide=.25):
    """How far an outer lamp goes around the corner at the height z: its two outer corners are round. grow: the same for its bed, that much larger."""
    r = .020 + grow if grow else .016
    h = min(max(LAMP_ROWS[0] - grow + r - z, z - LAMP_ROWS[-1] - grow + r, 0), r)
    return 1 + (grow - r + math.sqrt(r * r - h * h)) / wide


def bite(point, grow, depth):
    """A solid that cuts the bed of an outer lamp into the body, larger than the lamp by `grow` all around."""
    z0, z1 = LAMP_ROWS[0] - grow, LAMP_ROWS[-1] + grow
    near = (0, .0010, .0045, .011, .024)
    ts, zs = np.linspace(0, 1, 17), [*(z0 + h for h in near), *np.linspace(z0 + .050, z1 - .050, 3), *(z1 - h for h in near[::-1])]
    n, m, vs = len(ts), len(zs), []
    for d in (.03, -depth):
        vs += [point(-.018 + (reach(z, grow) + .018) * t, z, d) for t in ts for z in zs]
    k = n * m
    fs = [[i * m + j + a, i * m + j + 1 + a, (i + 1) * m + j + 1 + a, (i + 1) * m + j + a] for a in (0, k) for i in range(n - 1) for j in range(m - 1)]
    ring = [i * m for i in range(n)] + [(n - 1) * m + j for j in range(1, m)] + [i * m + m - 1 for i in range(n - 2, -1, -1)] + [j for j in range(m - 2, 0, -1)]
    fs += [[a, b, b + k, a + k] for a, b in zip(ring, ring[1:] + ring[:1])]
    return solid(make("cut", vs, fs, TRIM))


def hollow(skin):
    """The body is hollow behind the black panel, or its paint breaks through the grille in the simpler versions. So it is behind the tail lamps and around the number plate."""
    front = [pocket(skin, FROM_FRONT, box_of(-.650, .650, .552, .682), .025, TRIM)] + both([pocket(skin, CORNER_F, box_of(-.060, .040, .552, .682), .025, TRIM, .03)])
    x = INNER_END - .001
    bed = mirror_x([(0, .7125), (x, .7125), (JOINT, .7125), (JOINT, .632), (x, .632), (x, .554), (0, .554)])
    return front + [frame_bed(skin)] + both([bite(around_corner(skin), .0025, .012)]) + [pocket(skin, FROM_BACK, bed, lambda p: .030 if abs(p[0]) < x - .003 else .012, TRIM)]


def frame_lines(skin):
    """The outer and the inner edge of the dark frame of the hatch, point by point on the right-hand side, and which way it faces there."""
    top, side, back = on(skin, FROM_TOP), on(skin, SIDE_R), on(skin, FROM_BACK)
    # The body turns sharply below the lip: there the line is laid on it from around the corner, with points close together.
    turn = []
    for a in np.linspace(1.18, .40, 9):
        out = Vector((math.sin(a), -math.cos(a), 0))
        turn.append(skin.hit(Vector((.560, -1.700, .895 + .008 * (1.18 - a) / .78)) + out * .6, -out)[0])
    outer = [top(*p, 0) for p in FRAME_TOP] + [side(*p, 0) for p in FRAME_SIDE] + turn + [back(*p, 0) for p in FRAME_FOOT] + [back(0, .946, 0)]
    outer = resample(smooth_line(outer, 5), .008, False)
    glass = [back(*p[:2], 0) for p in resample(rounded(BACKLIGHT, .05), .006) if p[0] > -.03]
    inner, looks = [], []
    for p in outer:
        q = min(glass, key=lambda g: (g - p).length_squared)
        inner.append(q + (p - q).normalized() * min(.010, (p - q).length * .5))
    tree = skin.trees[0]
    for p, q in zip(outer, inner):
        looks.append((tree.find_nearest(p)[1] + tree.find_nearest(p.lerp(q, .5))[1] + tree.find_nearest(q)[1]).normalized())
    for _ in range(30):
        inner, looks = [[line[0]] + [(a + b * 2 + c) / 4 for a, b, c in zip(line, line[1:], line[2:])] + [line[-1]] for line in (inner, looks)]
    for line in (outer, inner, looks):
        line[0].x = line[-1].x = 0
    # Points close together only where a line bends: this strip alone had 5,800 triangles, and pushed the car over the limit of its simpler version.
    keep = [0]
    for i in range(2, len(outer)):
        a = keep[-1]
        if any((line[i] - line[a]).length > .045 or max((line[k] - line[a]).cross(line[i] - line[a]).length / (line[i] - line[a]).length for k in range(a + 1, i)) > .0005 for line in (outer, inner)):
            keep.append(i - 1)
    keep.append(len(outer) - 1)
    return [outer[i] for i in keep], [inner[i] for i in keep], [looks[i].normalized() for i in keep]


def ring_of(rows):
    """Rows of points of the right-hand side, carried on around the left-hand one to where they began."""
    return rows + [[Vector((-p.x, p.y, p.z)) for p in r] for r in rows[-2:0:-1]] + rows[:1]


def frame_bed(skin):
    """The hollow in which the frame lies: no lump of the body and no paint can come through it."""
    rows = []
    for p, q, n in zip(*frame_lines(skin)):
        way = (q - p).normalized()
        a, b = p + way * .002, q + way * .022
        rows.append([a + n * .03, b + n * .03, b - n * .012, a - n * .012])
    rows = ring_of(rows)[:-1]
    k = len(rows)
    return solid(make("cut", [p for r in rows for p in r], [[i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) % k * 4 + (j + 1) % 4, (i + 1) % k * 4 + j] for i in range(k) for j in range(4)], TRIM))


def hatch_frame(skin):
    """The dark frame of the hatch: one flat strip from its outer gap to the rubber of the glass, all around without a joint."""
    rows = []
    for p, q, n in zip(*frame_lines(skin)):
        wide = max((q - p).length, .025)
        rows.append([p.lerp(q, min(d / wide, 1)) + n * h for d, h in ((.0040, -.010), (.0045, .0005), (.0085, .0036), (wide * .5, .0058), (wide - .0065, .0045), (wide - .005, -.004))])
    return [sheet(ring_of(rows), TRIM, Vector((0, .4, -1)))]


def frame_gap(skin):
    """The dark gap below the frame, from the foot of the pillar around the corner and in under the lip: one even line between paint and frame."""
    near = skin.trees[0].find_nearest
    line = [p for p in frame_lines(skin)[0] if p.y < -1.40 and p.x > .52]
    looks = [near(p)[1] for p in line]
    for _ in range(4):
        looks = [looks[0]] + [(a + b * 2 + c) / 4 for a, b, c in zip(looks, looks[1:], looks[2:])] + [looks[-1]]
    rows = []
    for i, p in enumerate(line):
        side = looks[i].cross(line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()   # away from the frame
        wide = -.0045 + .0083 * min((line[0] - p).length / .15, 1)
        # Every point goes back onto the skin, which bends sharply below the lip.
        rows.append([q + n * h for (q, n), h in ((near(p + side * k)[:2], h) for k, h in ((-.0055, -.001), (-.0055, .0016), (wide * .5 - .0027, .0024), (wide, .0014), (wide, -.001)))])
    return sheet(rows, TIRE, Vector((-1, .5, -.5)))


def flare(skin):
    """The charcoal moulding over the rear arch, in line with the doors in front of it and the bumper behind."""
    side, rows = on(skin, SIDE_R), []
    low, high = [[q for part in (FLARE[:7], FLARE[7:]) for q in smooth_line([pair[k] for pair in part], 3)] for k in (0, 1)]
    arch = resample(ARCH_B, .003, False)
    low = [min(arch, key=lambda q: (q - a).length_squared) for a in low]
    for a, b in zip(low, high):
        rows.append([side(*a.lerp(b, t), h) for t, h in ((-.03, -.020), (-.03, .013), (.05, .016), (.5, .014), (.92, .010), (1, .0075), (1, -.003))])
    rows.append([side(*low[-1].lerp(high[-1], t), -.003) for t in (0, 0, .07, .5, .92, 1, 1)])
    return [sheet(rows, PLASTIC, SIDE_R.d), patch("slit", skin, SIDE_R, [(-1.474, .5555), (-1.500, .5555), (-1.450, .462), (-1.420, .462)], TIRE, .002, .02)]


def soft(points, r, n=5):
    """An open line with rounded corners."""
    p = [Vector(q) for q in points]
    out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        a, c = b + (a - b).normalized() * r, b + (c - b).normalized() * r
        out += [a.lerp(b, k / n).lerp(b.lerp(c, k / n), k / n) for k in range(n + 1)]
    return out + p[-1:]


def shell(parts, panes):
    skin = CAR.shell(parts, panes, hollow, dark=((PLASTIC, lower), (TRIM, lambda *face: framed(*face) or behind_arch(*face))))
    right = doors(skin, [(-1.166, .876), (-1.152, .774), (-1.133, .695), (-1.082, .520)])
    right += flare(skin) + [frame_gap(skin)]
    parts += hatch_frame(skin)
    # A black wedge closes the row of windows.
    right.append(patch("wedge", skin, SIDE_R, [(-1.066, .878), (-1.182, .878), (-.892, 1.284), (-.836, 1.262)], TRIM, .002, .04))
    right += [shade(skin, -1.76), front_lip(skin, .53), lip(skin, [p for p in ARCH_F if p[0] < 1.10 and p[1] < .535], rise=.016, width=.046, material=PLASTIC)]
    right.append(edges(COACH, skin, [(.300, 1.276), (.225, 1.308), (0, 1.322), (-.40, 1.324), (-.80, 1.312), (-1.020, 1.292)]))
    for a, b in ((.990, .790), (.770, -.156), (-.172, -1.088)):
        right += [strip(skin, SIDE_R, [(y, STRIP(y) - .010) for y in np.linspace(a, b, 5)], .030, .007, PLASTIC, .08), strip(skin, SIDE_R, [(y, STRIP(y) - .029) for y in np.linspace(a, b, 5)], .006, .002, TRIM, .08)]
    right.append(ribbon(skin, SIDE_R, [(.890, .318), (-.880, .318)], .008, CHROME, .004, step=.2, crown=.002))
    parts += both(right)
    # The flap of the fuel filler, on the right only: its sides run down behind the bumper.
    parts += [ribbon(skin, SIDE_R, soft([(-1.682, .556), (-1.682, .692), (-1.488, .692), (-1.488, .556)], .018), .0055, TRIM, .002, step=.012)] + bonnet(skin)
    # Tailgate: a broad gap runs down beside the outer lamps to the inner ones, on which it closes. A fine pressing crosses it level with the top of the lamps.
    parts += both([ribbon(skin, FROM_BACK, soft([(.5675, .712), (.5675, .901), (.620, .9065)], .018), .0085, TRIM, .002, step=.012)])
    parts.append(ribbon(skin, FROM_BACK, [(x, .8355) for x in np.linspace(-.5635, .5635, 25)], .012, PAINT, .0008, crown=.0022))
    # The lip grows out of the frame.
    half = [(.700, -1.712), (.707, -1.745), (.706, -1.785), (.692, -1.826), (.660, -1.853), (.605, -1.870), (.360, -1.900), (0, -1.916)]
    inner = [(.600, -1.712), (.605, -1.732), (.603, -1.748), (.598, -1.760), (.585, -1.768), (.560, -1.775), (.350, -1.800), (0, -1.816)]

    def spoiler(p, i, n):
        deep, grown = .070 + .130 * smooth(.70, .55, abs(p.x)), smooth(-1.712, -1.835, p.y)
        rise, sunk = .25 + .75 * grown, .014 * (1 - grown)
        return [(.900 + (z - .900) * rise, d + sunk) for z, d in ((.901, .034), (.920, .004), (.944, -.006), (.958, .006), (.957, .030), (.950, deep), (.903, deep))]
    parts.append(wrap(plan(half, 3), spoiler, TRIM, inner=plan(inner, 3)))
    # The wiper turns behind the lip on the left and rests along the foot of the glass.
    p = on(skin, FROM_BACK)
    parts += [turned([(-.004, .017), (.012, .016), (.021, .011), (.023, 0)], 12, TRIM, p(-.305, .961, .002), (0, -.6, .8)),
              tube([p(-.305, .961, .018), p(-.190, .979, .023), p(.040, 1.001, .025), p(.170, 1.008, .021)], .0062, TRIM, 6),
              tube([p(-.085, .990, .010), p(.050, .999, .014), p(.175, 1.005, .016), p(.310, 1.004, .014), p(.445, .998, .010)], .0055, TRIM, 5)]
    return skin


def face(parts, skin):
    ahead = on(skin, FROM_FRONT)
    parts.append(patch("panel", skin, FROM_FRONT, rounded(box_of(-.665, .665, *PANEL), .004), TRIM, .002, .05))
    parts.append(under_bonnet(skin))
    for z in np.linspace(.556, .677, 10):
        parts.append(strip(skin, FROM_FRONT, [(x, z) for x in np.linspace(-.303, .303, 9)], .0055, .012, PLASTIC, .1))
    parts += badges.lozenge(badges.Place(ahead(0, .619, .012), (0, 1, .08)), .060)
    # Ribbed black corners, and a frame with a slim post between the lamps. A thin bright line runs around the lamps and their corner.
    right = [patch("corner", skin, CORNER_F, rounded(box_of(-.069, .040, *PANEL), .004), TRIM, .0035, .02)]
    right += [strip(skin, CORNER_F, [(-.060, z), (.010, z)], .0055, .006, PLASTIC, .03) for z in np.linspace(.560, .672, 9)]
    right.append(strip(skin, FROM_FRONT, [(.5035, .557), (.5035, .672)], .016, .011, PLASTIC, .03))
    for z in (PANEL[0] + .004, PANEL[1] - .005):
        right += [ribbon(skin, FROM_FRONT, [(x, z) for x in np.linspace(.312, .640, 9)], .0050, RIM, .0055, step=.05), ribbon(skin, CORNER_F, [(.006, z), (-.030, z), (-.067, z)], .0050, RIM, .0055, step=.02)]
    right.append(ribbon(skin, CORNER_F, [(-.067, z) for z in np.linspace(PANEL[0] + .004, PANEL[1] - .005, 5)], .0045, RIM, .0055, step=.04))
    for x0, x1 in LAMPS:
        # The pale plate behind the glass keeps the black panel from showing between its ribs in the simpler version.
        right += [area(ahead, box_of(x0 + .006, x1 - .006, LAMP_Z[0] + .006, LAMP_Z[1] - .006), PLATE, .0035, 5, 1), *square_lamp(ahead, box_of(x0, x1, *LAMP_Z), .012, .0045, .010, .004, 13)]
    parts += both(right)


def field(point, z0, z1, material, low, high, flutes=20, end=lambda z: 1, line=None, lift=.004):
    """One coloured field of a lamp: fine upright flutes from its joint to its outer edge. low, high: True where it ends in the bed of the lamp, False where the next
    field begins. line: (height, how far it stands out) of a fine moulding across the glass."""
    rows = [(z0, -.008 if low else lift - .002), (z0 + .0018, lift)] + ([(z0 + h, lift) for h in (.0045, .008, .0125, .020)] if low else [])
    if line:
        rows += [(line[0] - .0025, lift), (line[0], lift + line[1]), (line[0] + .0025, lift)]
    rows += ([(z1 - h, lift) for h in (.020, .0125, .008, .0045)] if high else []) + [(z1 - .0018, lift), (z1, -.008 if high else lift - .002)]
    rows.sort(key=lambda r: r[0])
    us, grid = [0, .006, *np.linspace(.02, .98, flutes * 2 - 1), .994, 1], []
    for i, u in enumerate(us):
        side = i in (0, len(us) - 1)
        # Only the last piece gives way to the round corner, so that the flutes stay upright.
        grid.append([point(u if u < .85 else .85 + (u - .85) / .15 * (end(z) - .85), z, min(d, -.008) if side else d + (.0010 * (i % 2) if d == lift else 0)) for z, d in rows])
    mid = (z0 + z1) / 2
    o = sheet(grid, material, point(.3, mid, 0) - point(.3, mid, .05))
    finish(o, 6)
    if material == REFLECTOR:
        # Pressed glass scatters the light: milky but for a few prisms at the bend, or it is a mirror with black stripes.
        o.data.materials.append(mat(PLATE))
        for p in o.data.polygons:
            i, k = divmod(p.index, len(rows) - 1)
            p.material_index = 0 if i % 2 and .30 < us[i] < .64 and rows[k + 1][0] - rows[k][0] > .012 else 1
    return o


def rear(parts, skin):
    back, point = on(skin, FROM_BACK), around_corner(skin)
    foot, red, amber, top = LAMP_ROWS
    parts += both([field(point, foot, red, TAIL, True, False, end=reach), field(point, red, amber, AMBER, False, False, end=reach, line=(red + .0125, .0018)),
                   field(point, amber, top, REFLECTOR, False, True, end=reach, line=(top - .0160, .0014)), field(across_back(skin), foot, red - .001, TAIL, True, True, 16)])
    parts += number_plate(Vector((0, back(0, .650, 0).y + .010, .650)), True, TRIM, PLATE, (.505, .104), label=PLATE_TEXT)
    p = back(0, .868, 0)
    parts += [box(p, (.058, .010, .044), TRIM, .004, 1), turned([(.004, .012), (.008, .011), (.009, 0)], 18, CHROME, p, (0, -1, 0))]
    parts += badges.label(badges.spot(skin, FROM_BACK, (-.405, .748), True), .250, .031, "RENAULT 11 GTL", PLATE, TRIM, .0172, .228)
    parts.append(badges.marked(1)(tube)([(-.38, -1.50, .285), (-.46, -1.66, .285), (-.48, -1.84, .305), (-.495, -1.955, .312)], .019, PLASTIC, 12))


def bumpers(parts):
    beam = bumper(True, line=TRIM)
    parts += [beam, tail_bumper()] + intake(beam) + nose_parts() + [box((0, -1.72, .385), (1.20, .26, .05), TRIM, .012, 1)]
    parts += number_plate(Vector((0, 1.972, .417)), False, TRIM, PLATE, (.480, .100), label=PLATE_TEXT)
    # The flashers sit in the groove, in place of its strip, and stand more upright than it does.
    on_beam = on(Skin(beam), FROM_FRONT)
    x0, x1, z0, z1 = FLASHER

    def upright(u, v, d):
        return on_beam(u, v, d + .003).lerp(on_beam(u, z1, d + .003), .7) * Vector((1, 1, 0)) + Vector((0, 0, v))
    edge = [(x0, z1), (x0, z0), *((x, z0) for x in np.linspace(x0, x1, 7)[1:]), (x1, z1)]
    parts += both([quad_lens(upright, box_of(*FLASHER), AMBER, .006, 9, 4), sheet([[upright(u, v, 0), on_beam(u, v, -.003)] for u, v in edge], TRIM, (0, 0, 1))])


def wheel():
    """A flat cover with four holes and small slots along its edge."""
    t = .078
    tire = [(.058, .182), (.071, .198), (t, .218), (t, .238), (.072, .262), (.061, .276), (.047, .283), (.032, RADIUS), (.029, .278), (.024, .278), (.021, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.076, 0, None), (.077, .040, RIM), (.075, .100, RIM), (.070, .136, RIM)], 30), vents(.070, .136, .160, 10, .40, RIM, .72),
             spin([(.070, .160, None), (.066, .172, RIM), (.060, .182, RIM), (.052, .187, RIM), (-.058, .184, TRIM), (-.058, 0, TRIM)], 30)]
    for i in range(4):
        _, y, z = polar(0, .062, i * math.pi / 2)
        parts.append(spin([(.0785, 0, None), (.0785, .015, TRIM), (.074, .017, TRIM)], 12, (y, z)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def traffic(level):
    if level == "far":
        stations = [REAR, -1.90, -1.72, -1.38, -1.12, -1.03, -.90, -.10, .20, .30, .50, .74, .84, 1.24, 1.62, 1.82, FRONT]
    else:
        stations = [REAR, -1.72, -1.50, -1.10, -1.0, .10, .28, .80, 1.30, 1.80, FRONT]
    parts, hull = CAR.light(level, stations)
    blacken(parts[0], lambda c, n, z: c.y < -1.45 and z < .56, PLASTIC)   # behind the bumper, whose few corners it touches
    right, middle = light_front(hull, "tiny")
    for o in right + middle:
        bpy.data.objects.remove(o)
    parts += both([decal(hull, CORNER_F, box_of(-.069, .040, .546, .687), TRIM, .004)])
    parts += [decal(hull, FROM_FRONT, box_of(-.665, .665, .546, .687), TRIM, .004), decal(hull, FROM_BACK, box_of(-.301, .301, .560, .711), TRIM, .004)]
    right = [decal(hull, FROM_FRONT, box_of(x0, x1, *LAMP_Z), LAMP, .008) for x0, x1 in (LAMPS if level == "far" else ((LAMPS[0][0], LAMPS[1][1]),))]
    foot, red, amber, head = LAMP_ROWS
    right += [decal(hull, FROM_BACK, box_of(INNER_END, .742, foot, red), TAIL, .005), decal(hull, FROM_BACK, box_of(JOINT, .740, red, amber), AMBER, .005), decal(hull, FROM_BACK, box_of(JOINT, .712, amber, head), PLATE, .005)]
    # The dark frame around the glass, below the pane.
    parts.append(decal(hull, FROM_BACK, mirror_x([(0, 1.320), (.50, 1.300), (.550, 1.262), (.667, 1.046), (.715, .930), (.690, .908), (0, .940)]), TRIM, .003))
    if level == "far":
        right.append(decal(hull, SIDE_R, [(-1.470, .490), (-1.085, .490), (-.900, .490), (-.900, .535), (-1.085, .558), (-1.470, .558)], PLASTIC, .006))
        right += [decal(hull, SIDE_R, [(b, .330), (a, .330), (a, .535), (b, .538)], PLASTIC, .004) for a, b in ((.90, -.160), (-.160, -.900))]
        right += [decal(hull, SIDE_R, [(-.160, .880), (-.250, 1.268), (-.290, 1.268), (-.200, .880)], TRIM, .004), decal(hull, SIDE_R, [(-1.060, .880), (-.850, 1.262), (-.890, 1.262), (-1.175, .880)], TRIM, .004),
                  mirror_box()]
    parts += both(right)
    return list(raised(*parts, bumper(True, level), tail_bumper(level), box((0, 1.972, .417), (.48, .012, .100), TRIM), box((0, -1.830, .922), (1.28, .130, .050), TRIM)))


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts, (-1.36, .872, .44))
    CAR.beside_wheels(parts)
    parts += mirrors()
    body, glass, wheels = done(parts, panes, wheel())
    return *raised(body, glass), wheels


if __name__ == "__main__":
    run(Spec("renault11", AXLE, RADIUS, .156, TRACK, .187, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False), build)
