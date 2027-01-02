"""Alfa Romeo Alfasud Super 1.3, the four-door saloon of 1977 to 1979. Run as in carkit.py.

Measured in photos of several cars at once. What makes the shape: a low, short bonnet that rounds down to lamps turning around the corners, with
the shield between them; one line along the flank, broken by the flared arches; six side windows under a bright rail that runs down to a black
vent; and a rear window lying in a long slope that ends in a sharp edge high above the bumper.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from classic_wheels import mesh
from family import *

AXLE, TRACK, RADIUS = 1.2275, (.692, .680), .281
FRONT, REAR = 1.885, -1.900
SEAT_AT = (.330, -.120, .435)
PLATE_TEXT = "436 CRN 75"
BOW_F, BOW_B = .14, .06   # how far both ends bend towards the middle, times the square of the distance from it

CENTRE = Curve((REAR, .908), (-1.893, .922), (-1.875, .936), (-1.80, .979), (-1.70, 1.034), (-1.60, 1.080), (-1.40, 1.168), (-1.20, 1.253), (-1.08, 1.300), (-1.03, 1.316), (-.97, 1.332), (-.88, 1.347), (-.72, 1.361), (-.50, 1.369), (-.30, 1.368), (-.10, 1.357),
               (.05, 1.341), (.20, 1.318), (.34, 1.292), (.90, .890))
HOOD = Curve((.80, .890), (.93, .886), (1.10, .880), (1.30, .869), (1.50, .843), (1.60, .823), (1.70, .797), (1.76, .778), (1.80, .762), (1.84, .741), (1.862, .722), (1.875, .704), (FRONT, .680))
FALL = Curve((.80, .022), (1.10, .026), (1.30, .032), (1.50, .034), (1.70, .031), (1.80, .028), (1.86, .027), (FRONT, .020))
# Half widths over the stations. Both ends are round in plan: the flank, the shoulder below the windows, and the rail over the doors.
WIDTH = Curve((REAR, .645), (-1.893, .679), (-1.88, .693), (-1.86, .699), (-1.83, .712), (-1.79, .726), (-1.74, .740), (-1.68, .752), (-1.50, .765), (-1.20, .771), (-1.00, .774), (-.60, .780), (-.20, .783), (.30, .783), (.74, .779), (1.10, .777), (1.40, .774),
              (1.50, .770), (1.60, .761), (1.68, .749), (1.74, .737), (1.79, .722), (1.83, .705), (1.86, .683), (1.877, .662), (FRONT, .636))
STEP = Curve((REAR, .733), (-1.50, .726), (-1.25, .720), (-1.00, .716), (-.20, .698), (.74, .676), (1.08, .666), (1.40, .650), (1.60, .638), (1.77, .624), (1.83, .618))
BOTTOM = Curve((REAR, .370), (-1.70, .365), (-1.56, .360), (-1.50, .262), (-.90, .262), (.90, .240), (1.45, .240), (1.54, .305), (1.70, .296), (1.83, .286))
# The flank above that line: the shoulder below the windows, the bright rail over the doors, and the edge where roof and rear window begin.
BELT = Curve((REAR, .850), (-1.80, .876), (-1.70, .895), (-1.50, .912), (-1.07, .915), (-.17, .893), (.70, .877), (.90, .852), (1.10, .827), (1.30, .806), (1.50, .778), (1.70, .735), (1.80, .700), (1.83, .682))
BELT_X = Curve((REAR, .600), (-1.88, .613), (-1.80, .641), (-1.70, .656), (-1.60, .674), (-1.50, .691), (-1.30, .702), (-1.07, .699), (-.60, .7055), (-.20, .7065), (.30, .703), (.70, .690), (.90, .7005), (1.10, .705), (1.30, .706), (1.50, .701), (1.65, .691), (1.75, .679), (1.82, .664), (1.86, .647), (FRONT, .622))
RAIL = Curve((REAR, .888), (-1.80, .922), (-1.70, .955), (-1.50, 1.003), (-1.30, 1.060), (-1.20, 1.108), (-1.095, 1.165), (-.98, 1.210), (-.85, 1.262), (-.73, 1.293), (-.54, 1.305), (-.26, 1.310), (0, 1.304), (.18, 1.292), (.28, 1.275), (.34, 1.250), (.70, 1.250))
EDGE = Curve((REAR, .914), (-1.87, .926), (-1.80, .960), (-1.70, 1.012), (-1.60, 1.063), (-1.50, 1.111), (-1.40, 1.156), (-1.30, 1.199), (-1.20, 1.240), (-1.08, 1.289), (-.98, 1.318), (-.85, 1.336), (-.50, 1.348), (-.10, 1.349), (.20, 1.333), (.34, 1.312), (.70, 1.312))
EDGE_X = Curve((REAR, .578), (-1.80, .568), (-1.60, .562), (-1.40, .553), (-1.30, .542), (-1.20, .529), (-1.08, .514), (-.90, .526), (-.60, .537), (0, .547), (.70, .545))
RAIL_X = Curve((REAR, .588), (-1.80, .594), (-1.70, .614), (-1.60, .631), (-1.50, .643), (-1.30, .646), (-1.20, .634), (-1.095, .607))
LEAN_F = Curve((.24, .055), (.285, .032), (.33, .018), (.42, .006), (.50, 0), (.90, 0))
LEAN_B = Curve((.34, .172), (.355, .148), (.375, .112), (.40, .083), (.42, .066), (.445, .052), (.48, .045), (.56, .040), (.64, .035), (.80, .014), (.912, 0), (.95, 0))


def forward(s):
    return smooth(1.30, FRONT, s)


def aft(s):
    return smooth(-1.70, REAR, s)


def true(s):
    """Where the flank of a station lies along the car: both ends bend towards the middle."""
    return s - .55 * BOW_F * forward(s) + .50 * BOW_B * aft(s)


def pane(z, y):
    """Half width in the plane of the side windows, which bulges between its ends."""
    return .705 - (z - .89) * .3333 - (.008 if y < -.25 else .030) * (abs(y + .25) / .94) ** (2 if y < -.25 else 1.5)


def wall(s):
    return WIDTH(s)


def w(inward, nose=0.0):
    return lambda s: wall(s) - inward - nose * smooth(1.50, FRONT, s)


def belt_x(s):
    return BELT_X(s)


def wing(s):
    """0 beside the cabin, 1 along the bonnet, where the shoulder rolls over into the top."""
    return smooth(.80, .98, s)


def rail_z(s):
    y = true(s)
    return RAIL(y) * (1 - wing(s)) + (BELT(y) + .030) * wing(s)


def rail_x(s):
    y = true(s)
    x = RAIL_X(s) if s < -1.095 else pane(RAIL(y), y)
    return x * (1 - wing(s)) + (belt_x(s) - .040) * wing(s)


def edge_z(s):
    y = true(s)
    return EDGE(y) * (1 - wing(s)) + (BELT(y) + .110) * wing(s)


def edge_x(s):
    return EDGE_X(true(s)) * (1 - wing(s)) + (belt_x(s) - .170) * wing(s)


def bulge(t, d):
    """A point of the round flank above the line: at the share t of the way up to the shoulder, and d of the way in."""
    def x(s):
        k = d + .17 * (forward(s + .10) + aft(s - .10))  # flatter towards both ends
        return wall(s) * (1 - k) + belt_x(s) * k
    return Line(lambda s: STEP(true(s)) * (1 - t) + BELT(true(s)) * t, x, 2)


def halfway(t):
    return Line(lambda s: BELT(true(s)) * (1 - t) + rail_z(s) * t, lambda s: belt_x(s) * (1 - t) + rail_x(s) * t + .004, 2)


low = lambda s: BOTTOM(true(s))
step = lambda d: lambda s: STEP(true(s)) + d
LINES = [Line(low, w(.066, .030), 1), Line(lambda s: low(s) + .012, w(.054, .026), 1, fine=True), Line(lambda s: max(low(s) + .050, .335), w(.040, .018), 2), Line(lambda s: max(low(s) + .10, .450), w(.022, .006), 2),
         Line(lambda s: max(low(s) + .16, .560), w(.009), 2), Line(step(-.007), w(.0022), 1, True, fine=True), Line(step(0), w(0), 1, True), Line(step(.010), w(.0036), 1, fine=True), bulge(.40, .28), bulge(.72, .60),
         Line(lambda s: BELT(true(s)), belt_x, 2), halfway(.5), Line(rail_z, rail_x, 2), Line(edge_z, edge_x, 1), Line(lambda s: edge_z(s) + .15, lambda s: edge_x(s) - .10, 1)]

# The screen between two bowed edges, and behind the bonnet's straight rear edge a painted scuttle with the wipers.
class Screen(Windscreen):
    """The pillar keeps its straight edge, but only close to the screen: further down lies the door, which knows nothing of it."""

    def flank(self, x, y):
        straight, (_, _, zh, _, _), (_, _, zf, _, _) = super().flank(x, y), *self.lines[:2]
        if straight is x:
            return x
        z0 = zh + (zf - zh) * min(max((y - self.head) / (self.foot - self.head), 0), 1)
        return lambda z: x(z) + (straight(z) - x(z)) * smooth(z0 - .17, z0 - .04, z)


GLASS_AT = Screen((.538, .2945, 1.277, .015, .0235), (.667, .718, .872, .135, .0025), (.645, .868, .115), ((.677, .885), (.561, 1.285)), .036, (.050, .045), reach=1.05)
RIDGE = .405   # two soft lines along the bonnet


def top(x, s):
    a = min(abs(x), .80)
    if s > .80:
        raised_ = .0045 * smooth(RIDGE + .008, RIDGE - .008, a) * smooth(1.86, 1.78, s) * smooth(1.00, 1.14, s)
        return HOOD(s) - FALL(s) * (a / .645) ** 2.2 + raised_
    crown = float(np.interp(s, [REAR, -1.66, -1.10, -.90, .15, .30, .80], [.030, .050, .055, .075, .085, .075, .050]))
    return CENTRE(s) - crown * a * a


def corner(s):
    front = smooth(.90, 1.10, s) * (1 - .5 * smooth(1.70, FRONT, s))
    roof = smooth(.45, .10, s) * smooth(-1.12, -.92, s)
    return .022 + .034 * front + .028 * roof, .018 + .022 * front + .008 * roof


def warp(x, y, z):
    f, b = forward(y), aft(y)
    return x, y - f * BOW_F * x * x - smooth(1.62, FRONT, y) * LEAN_F(z) + b * BOW_B * x * x + smooth(REAR + .20, REAR, y) * LEAN_B(z), z


def across(s):
    """Columns of the top, two of them close to the ridge of the bonnet."""
    base = [0, .06, .13, .21, .29, .36, .39, .48, .59, .72, .86, 1]
    if s < 1.0:
        return base
    x = COACH.flank(s)
    half = x(COACH.edge(s, x)) - corner(s)[0]
    r = min(max(1 - RIDGE / half, .20), .60)
    return [0, r * .25, r * .50, r * .75, r - .024, r - .008, r + .010, r + .06, r + .16, .70, .85, 1]


arc = np.sin(np.linspace(0, math.pi / 2, 10))
STATIONS = [*(REAR + .130 * (1 - arc)), *np.linspace(-1.74, -1.66, 4), *np.linspace(-1.62, -1.12, 15), *np.linspace(-1.09, -.98, 9), *np.linspace(-.93, .08, 12), *np.linspace(.13, .99, 26), *np.linspace(1.03, 1.70, 14), *(FRONT - .150 * (1 - np.sin(np.linspace(0, math.pi / 2, 16))))]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .010, .010, screen=GLASS_AT)
COACH.valley = "flat"
COACH.cols = {None: 8, "far": 0, "tiny": 0}

ARCH_F = smooth_line([(1.552, .235), (1.543, .349), (1.534, .403), (1.515, .465), (1.483, .521), (1.438, .568), (1.378, .607), (1.312, .629), (1.240, .639), (1.170, .637), (1.097, .623), (1.034, .598), (.978, .556), (.937, .511), (.907, .455), (.885, .391), (.867, .333), (.849, .275), (.838, .235)], 2)
ARCH_B = smooth_line([(-.905, .235), (-.908, .359), (-.915, .414), (-.931, .470), (-.955, .526), (-.989, .571), (-1.029, .607), (-1.073, .634), (-1.125, .652), (-1.185, .661), (-1.246, .662), (-1.306, .655), (-1.372, .636), (-1.440, .600), (-1.487, .558), (-1.519, .518), (-1.544, .470), (-1.564, .416), (-1.577, .367), (-1.590, .235)], 2)
FRONT_GLASS = [(.655, .888, .010), (.378, 1.157, .20), (.318, 1.208, .06), (.268, 1.238, .06), (.185, 1.258, .10), (.02, 1.268, .3), (-.234, 1.280, .012), (-.170, .907, .010)]
REAR_GLASS = [(-.264, .909, .010), (-.325, 1.281, .012), (-.50, 1.280, .3), (-.655, 1.272, .15), (-.765, 1.252, .15), (-.922, 1.201, .2), (-1.075, 1.134, .05), (-1.112, 1.112, .02), (-1.120, 1.085, .02), (-1.106, 1.050, .06), (-1.044, .932, .012)]
BACKLIGHT = mirror_x([(0, 1.314, .5), (.25, 1.3125, .3), (.478, 1.304, .035), (.523, 1.0335, .016), (.25, 1.044, .3), (0, 1.0455, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [FRONT_GLASS, REAR_GLASS], GLASS_AT.outline(), BACKLIGHT, (-1.58, .64, .235, (-.875, .72)), .45, .258, (.010, .036, .030), (None, None), .020, .045, lips=(None, None), rubber=(TIRE, TIRE))

FRONT_DOOR = [(.717, .868), (.728, .852), (.734, .816), (.738, .761), (.739, .700), (.740, .610), (.740, .507), (.737, .423), (.729, .372), (.721, .330)]
MIDDLE = [(-.213, .886), (-.211, .843), (-.212, .757), (-.210, .700), (-.208, .635), (-.204, .524), (-.198, .424), (-.199, .342)]
REAR_DOOR = [(-1.099, 1.156), (-1.118, 1.143), (-1.138, 1.118), (-1.147, 1.088), (-1.140, 1.053), (-1.112, .995), (-1.084, .942), (-1.071, .922), (-1.078, .905), (-1.076, .886), (-1.061, .824), (-1.034, .767), (-1.008, .720), (-.964, .652), (-.924, .583), (-.896, .521), (-.874, .453), (-.862, .379), (-.861, .348)]
GUTTER = [(.708, .879), (.594, .991), (.469, 1.114), (.345, 1.230), (.308, 1.259), (.281, 1.273), (.248, 1.283), (.179, 1.292), (.076, 1.300), (-.060, 1.306), (-.264, 1.310), (-.464, 1.309), (-.542, 1.306), (-.635, 1.301), (-.729, 1.292), (-.791, 1.280), (-.854, 1.261), (-.917, 1.236), (-1.042, 1.185), (-1.095, 1.164)]
VENT = [(-1.151, 1.121), (-1.201, 1.101), (-1.254, 1.071), (-1.282, 1.046), (-1.284, 1.031), (-1.269, .995), (-1.254, .964), (-1.237, .952), (-1.195, .942), (-1.098, .929), (-1.128, .992), (-1.146, 1.047), (-1.153, 1.095)]


class Bend:
    """A drawing board bent around a corner of the car: (angle in degrees around an upright axis, height). 0 looks along the car, 90 sideways."""

    def __init__(self, x, y, side):
        self.x, self.y, self.side = x, y, side

    def look(self, a):
        a = math.radians(a)
        return Vector((math.sin(a), self.side * math.cos(a), 0))

    def of(self, p):
        return Vector((math.degrees(math.atan2(p[0] - self.x, self.side * (p[1] - self.y))), p[2]))

    def on(self, skin):
        def point(a, z, d=0.0):
            v = self.look(a)
            h = skin.hit(Vector((self.x, self.y, z)) + v * .5, -v)
            return h[0] + h[1] * d
        return point


BEND_F, BEND_B = Bend(.560, 1.740, 1), Bend(.620, -1.740, -1)
LAMP_F = [(.372, .517), (.45, .513), (.545, .511), (.615, .515), (.650, .526), (.669, .543), (.680, .570), (.6835, .600), (.679, .630), (.666, .650), (.645, .6605), (.60, .6625), (.50, .6625), (.420, .659), (.398, .650), (.385, .630), (.375, .585), (.370, .540)]
LAMP_B_REAR = [(.5385, .675), (.5375, .657), (.541, .6465), (.550, .6415), (.600, .640), (.661, .640)]
LAMP_B_SIDE = [(-1.846, .643), (-1.812, .647), (-1.782, .655), (-1.762, .674), (-1.757, .704), (-1.757, .738), (-1.763, .765), (-1.778, .783), (-1.808, .791), (-1.848, .792)]
LAMP_B_TOP = [(.667, .789), (.632, .7885), (.560, .787), (.5505, .783), (.5455, .773), (.5425, .745)]


def bounds(outline, a):
    zs = [p.y + (q.y - p.y) * (a - p.x) / (q.x - p.x) for p, q in zip(outline, outline[1:] + outline[:1]) if abs(q.x - p.x) > 1e-6 and min(p.x, q.x) - 1e-6 <= a <= max(p.x, q.x) + 1e-6]
    return min(zs), max(zs)


def lens(point, outline, a0, a1, z0, z1, material, lift=.004, dome=.006, flutes=0, rows=6, cols=0, milky=False):
    """Glass between two angles and two heights, as far as the outline goes. Flutes: as in `quad_lens`."""
    lo, hi = min(p.x for p in outline), max(p.x for p in outline)
    ends = max(a0, lo + .05), min(a1, hi - .05)
    n = cols or max(8, flutes * 2)
    grid = []
    for i in range(n + 1):
        t = i / n
        a = ends[0] + (ends[1] - ends[0]) * t
        b, c = bounds(outline, a)
        b, c = max(b, z0(a) if callable(z0) else z0), min(c, z1(a) if callable(z1) else z1)
        c = max(c, b + .0005)
        grid.append([point(a, b + (c - b) * k / rows, lift + dome * (1 - abs(2 * t - 1) ** 6) * (1 - abs(2 * k / rows - 1) ** 6) + (.0011 * (i % 2) if flutes and 0 < k < rows else 0)) for k in range(rows + 1)])
    mid = point((ends[0] + ends[1]) / 2, sum(bounds(outline, (ends[0] + ends[1]) / 2)) / 2, 0)
    o = sheet(grid, material, Vector((BEND_F.x, 0, mid.z)) - mid if abs(mid.x) < .1 else Vector((mid.x * .8, mid.y * .8, mid.z)) - mid)
    finish(o, 6 if flutes else 50)
    if milky:
        frost(o, rows, 0)
        for i, p in enumerate(o.data.polygons):
            if i % rows == 0:
                p.material_index = 1
    return o


def swollen(outline, d, around=.16):
    """An outline on a bent board, d metres wider. around: how far the skin lies from the axis."""
    k = math.radians(1) * around
    return [Vector((x / k, z)) for x, z in badges.grown([(p.x * k, p.y) for p in outline], d)]


def bed(point, outline, material, d, cols=40, rows=4):
    lo, hi = min(p.x for p in outline), max(p.x for p in outline)
    o = lens(point, outline, lo, hi, 0, 9, material, d, 0, 0, rows, cols)
    return o


def wider(path, d=.026):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the flare."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


def flare(skin, path, wide=.066):
    """The broad rolled edge of a wheel arch, which stands out from the flank and breaks the line along it."""
    rows, pts = [], resample(path, .034, False)
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        row = []
        for u, h in ((-.0015, -.060), (-.0015, .008), (.0015, .0120), (.006, .0135), (.018, .0130), (.032, .0098), (.046, .0050), (.057, .0016), (wide, -.0008)):
            hit = SIDE_R.shoot(skin, p + out * max(u, .002))
            if hit:
                back = min(u - .002, 0)
                row.append(hit[0] + Vector((h, out.x * back, out.y * back)))
        if len(row) == 9:
            rows.append(row)
    return sheet(rows, PAINT, SIDE_R.d)


def shell(parts, panes):
    """As `Family.shell`, but the foot of the screen lies lower than the bonnet before it: rays from the front would lay its rubber and glass on the bonnet."""
    hull = COACH.hull()
    skin, screen = Skin(hull), behind(hull, lambda x: GLASS_AT.y(1, x) + .015)
    front, rear = rounded(CAR.screen, CAR.round_screen), rounded(CAR.backlight, CAR.round_screen)
    sides_ = [rounded(line, CAR.round_glass) for line in CAR.glass]
    cuts = [CAR.space(wider(ARCH_B))] + tub(wider(ARCH_F), CAR.inner) + tub(wider(ARCH_B), CAR.inner)
    for line in sides_:
        cuts += hole(line)
    cuts += [pocket(screen, FROM_FRONT, front, .20, TRIM, .09), pocket(skin, FROM_BACK, rear, .20, TRIM, .09)]
    cuts += [pocket(skin, FROM_FRONT, rounded(box_of(-.363, .363, .516, .640), .004), .045, TRIM, .05)]
    cuts += [pocket(skin, f, rounded(VENT, .004, 2), .014, TRIM, .04) for f in (SIDE_R, SIDE_L)]
    carve(hull, cuts, CAR.sill, under=-.9)
    parts.append(hull)
    right = [flare(skin, [p for p in a if p[1] > .262]) for a in (ARCH_F, ARCH_B)]
    for line in sides_:
        g, seal = glaze(skin, SIDE_R, line, CAR.seal[0])
        panes += both([g])
        right += seal
    for s, f, line, wide in ((screen, FROM_FRONT, front, CAR.seal[1]), (skin, FROM_BACK, rear, CAR.seal[2])):
        g, seal = glaze(s, f, line, wide, None, .12, rubber=TIRE)
        panes.append(g)
        parts += seal
    parts += both(right)
    return skin


def gap(skin, line, width=.0060, frame=FROM_TOP):
    """A joint across rounded metal: a little proud and in short steps, or it sinks into the facets."""
    return ribbon(skin, frame, line, width, TIRE, .0018, step=.015)


def sides(skin):
    out = lines(skin, SIDE_R, FRONT_DOOR, MIDDLE, REAR_DOOR[7:], [(.721, .331), (0, .335), (-.861, .349)])
    out.append(seam(skin, SIDE_R, REAR_DOOR[:8], .008, TIRE))
    # Two dark gaps beside the painted post between the doors, and one below the rail.
    out += [seam(skin, SIDE_R, p, .009, TIRE, n=3) for p in ([(-.264, 1.294), (-.233, 1.09), (-.202, .892)], [(-.303, 1.294), (-.270, 1.09), (-.238, .894)])]
    rail = eaves(COACH, smooth_line(GUTTER, 5), .010)
    under = [p + Vector((-.004, -.012)) for p in rail if p.y > .905]
    out.append(ribbon(skin, SIDE_R, under, .009, TIRE, .0012, step=.035))
    out.append(ribbon(skin, SIDE_R, rail, .015, RIM, .0065, step=.030, crown=.004))
    # Bright strips at the foot of the windows, and the posts of the quarter lights.
    for a, b in (((.668, .879), (-.176, .898)), ((-.258, .900), (-1.052, .924))):
        out.append(strip(skin, SIDE_R, [Vector(a).lerp(Vector(b), t) for t in np.linspace(0, 1, 12)], .014, .007, RIM, .08))
    for post, wide in (([(.364, .886), (.314, 1.209)], .026), ([(-.850, .918), (-.837, 1.232)], .022)):
        out.append(ribbon(skin, SIDE_R, post, wide, TIRE, -.0010, step=.04, crown=.0015))
        out.append(ribbon(skin, SIDE_R, post, wide * .52, RIM, .0010, step=.04, crown=.0035))
    # The vent behind them: ribs in a black hollow, and the pressing that runs on from the rail around it.
    front, back = (Vector((-1.108, .934)), Vector((-1.158, 1.112))), (Vector((-1.246, .958)), Vector((-1.279, 1.040)))
    for t in np.linspace(.07, .93, 8):
        a, b = front[0].lerp(back[0], t), front[1].lerp(back[1], t)
        a.y -= .010 * math.sin(math.pi * t) * .3
        out.append(sheet([[SIDE_R.shoot(skin, a.lerp(b, s) + Vector((u, 0)))[0] - Vector((d, 0, 0)) for u, d in ((-.0062, .013), (-.0040, .0030), (.0010, .0022), (.0050, .013))] for s in np.linspace(.03, .97, 6)], PLASTIC, SIDE_R.d))
    around_ = [(-1.100, 1.168), (-1.160, 1.142), (-1.235, 1.104), (-1.283, 1.073), (-1.303, 1.045), (-1.306, 1.015), (-1.292, .970), (-1.262, .935), (-1.205, .918), (-1.120, .910)]
    out.append(ribbon(skin, SIDE_R, smooth_line(around_, 5), .020, PAINT, -.0006, step=.02, crown=.0036))
    # Handles: a slim bright bar across a cup pressed into the door, and the button below its rear end.
    for a, b in (((-.011, .831), (-.183, .833)), ((-.842, .846), (-1.021, .850))):
        a, b = Vector(a), Vector(b)
        mid = a.lerp(b, .40)
        oval = [mid + Vector((.047 * math.copysign(abs(math.cos(t)) ** .7, math.cos(t)), -.002 + .024 * math.copysign(abs(math.sin(t)) ** .8, math.sin(t)))) for t in np.linspace(0, math.tau, 22, False)]
        out.append(patch("cup", skin, SIDE_R, oval, PAINT, .0008, .02))
        out.append(ribbon(skin, SIDE_R, oval, .0035, TRIM, .0016, True, .012))
        out.append(patch("shade", skin, SIDE_R, [mid + (p - mid) * .86 for p in oval if p.y > mid.y - .004], TRIM, .0016, .02))
        p, q = (SIDE_R.shoot(skin, v) for v in (a, b))
        out.append(sheet([[p[0].lerp(q[0], t) + p[1] * (d * (1 if .02 < t < .98 else .35)) + Vector((0, 0, h)) for h, d in ((-.0075, .004), (-.0085, .016), (-.0055, .021), (.0055, .022), (.0080, .017), (.0070, .004))] for t in (0, .015, .05, .3, .6, .95, .985, 1)], RIM, SIDE_R.d))
        out.append(sheet([[p[0].lerp(q[0], t) + p[1] * .0232 + Vector((0, 0, h)) for h in (-.0032, .0032)] for t in (.09, .92)], TRIM, SIDE_R.d))
        at, nor = SIDE_R.shoot(skin, b + Vector((.028, -.0235)))[:2]
        out += [box(at + nor * .002, (.012, .054, .028), TRIM, .005, 2), box(at + nor * .009, (.014, .044, .021), RIM, .004, 2)]
    # The trim of the sills: a bright edge on a dark strip.
    line = [Vector((.838, .3085)).lerp(Vector((-.872, .3285)), t) for t in np.linspace(0, 1, 16)]
    out += [strip(skin, SIDE_R, line, .024, .010, TRIM, .10), strip(skin, SIDE_R, [p + Vector((0, .0045)) for p in line[1:-1]], .009, .0135, RIM, .10)]
    at, nor, _ = SIDE_R.shoot(skin, (1.617, .679))
    out += [turned([(-.002, .0165), (.005, .0165), (.006, .014)], 16, TRIM, at, nor), turned([(.004, .0140), (.013, .0125), (.016, .008), (.0165, 0)], 16, AMBER, at, nor)]
    return out


def lid(skin):
    """The bonnet: its joint runs in one curve from the lamp to the screen. The black intake, the wipers with their nozzles."""
    g = GLASS_AT
    side = [(.608, 1.842), (.617, 1.825), (.621, 1.790), (.6235, 1.750), (.6255, 1.70), (.628, 1.60), (.632, 1.45), (.639, 1.25), (.646, 1.05), (.649, .93), (.646, .885)]
    out = both([gap(skin, smooth_line(side, 5), .0070)])
    out.append(gap(skin, [g.between(1, x) for x in np.linspace(-.640, .640, 31)], .0050))
    p = on(skin, FROM_TOP)
    # The intake lies a little to the right: two groups of ribs below a raised hood, with a bridge between them.
    for x0, x1 in ((-.300, -.022), (.084, .362)):
        out.append(patch("slots", skin, FROM_TOP, [(x0, 1.142), (x1, 1.142), (x1, 1.066), (x0, 1.066)], TIRE, .0010, .04))
        for x in np.linspace(x0 + .006, x1 - .006, int((x1 - x0) / .0135)):
            out.append(sheet([[p(x + u, y, d) for u, d in ((-.0030, .0012), (0, .0020), (.0030, .0012))] for y in (1.139, 1.105, 1.070)], PAINT, (0, 0, -1)))
    rows = []
    for x in [*np.linspace(-.330, -.296, 4), *np.linspace(-.27, -.05, 6), -.024, -.010, .030, .072, .086, *np.linspace(.11, .33, 6), *np.linspace(.358, .392, 4)]:
        end = min(x + .330, .392 - x)
        bridge = smooth(.058, .044, abs(x - .031))
        front = 1.120 if end < .020 else 1.080 + .078 * bridge
        high = .013 * smooth(-.004, .030, end)
        rows.append([p(x, 1.032, .0005), p(x, 1.037, high * .7 + .002), p(x, 1.050, high + .002), p(x, front - .008, high * (1 - .5 * bridge) + .003), p(x, front, high * (1 - .5 * bridge) - .002), p(x, front - .002, .0005)])
    out.append(sheet(rows, TIRE, (0, 0, -1)))
    for x in (.190, -.290):
        at, nor, _ = FROM_TOP.shoot(skin, (x, .918))
        out.append(turned([(-.002, .010), (.004, .009), (.009, .006), (.010, 0)], 12, TRIM, at, nor))
    # Wipers that lie towards the right of the car.
    q = on(skin, FROM_FRONT)
    z = lambda x: .8725 + .036 + .020 * (1 - (x / .65) ** 2)
    for foot, tip, blade in (((.030, .862), .400, (.205, .585)), ((-.455, .862), -.075, (-.270, .110))):
        at, nor, _ = FROM_TOP.shoot(skin, foot)
        top_ = at + Vector((0, -.004, .024))
        out += [turned([(-.004, .015), (.012, .013), (.020, .010), (.024, 0)], 12, TIRE, at, (0, .15, 1)),
                tube([top_, top_.lerp(q(tip, z(tip) + .012, .022), .35) + Vector((0, .004, .006)), q(tip, z(tip) + .012, .020)], .0062, TIRE, 6),
                tube([q(x, z(x) + .004 * math.sin(3 * x), .010) for x in np.linspace(*blade, 9)], .0062, TIRE, 5),
                tube([q(x, z(x) + .010, .017) for x in np.linspace(tip - .09, tip + .09, 4)], .0035, TIRE, 4)]
    return out


def face(parts, skin):
    around = BEND_F.on(skin)
    line = [BEND_F.of(FROM_FRONT.shoot(skin, p)[0]) for p in smooth_line(LAMP_F + LAMP_F[:1], 3)[:-1]]
    cut_ = BEND_F.of(FROM_FRONT.shoot(skin, (.602, .59))[0]).x
    lo, hi = min(p.x for p in line), max(p.x for p in line)
    right = [bed(around, swollen(line, .010), TIRE, .0016)]
    right += [lens(around, line, lo, cut_ - .4, 0, 9, LAMP, .0045, .010, 26, 6, milky=True), lens(around, line, cut_ + .4, hi, 0, 9, AMBER, .0045, .008, 12, 8)]
    parts += both(right)
    grille(parts, skin)


def grille(parts, skin):
    front = on(front_panel(), FROM_FRONT)
    right = []
    for z in [*np.linspace(.528, .561, 5), *np.linspace(.583, .628, 6)]:
        right.append(sheet([[front(u, z + dz, d) for dz, d in ((-.0024, -.022), (-.0022, -.0065), (.0016, -.0055), (.0030, -.022))] for u in np.linspace(.03, .358, 12)], PLASTIC, (0, -1, 0)))
    for u in np.linspace(.115, .345, 8):
        right.append(box(front(u, .577, -.013), (.0040, .012, .112), PLASTIC))
    for dz in (-.0048, .0048):
        right.append(sheet([[front(u, .5715 + dz + e, d) for e, d in ((-.0034, -.012), (-.0030, .0020), (0, .0034), (.0030, .0020), (.0034, -.012))] for u in np.linspace(.05, .352, 12)], RIM, (0, -1, 0)))
    frame = [(.352, .518), (.362, .518), (.368, .577), (.362, .638), (.352, .638)]
    right.append(ribbon(skin, FROM_FRONT, [(0, .5205), (.355, .5205)], .010, TRIM, .004, step=.05))
    right.append(ribbon(skin, FROM_FRONT, [(.358, .520), (.364, .577), (.360, .642)], .014, TRIM, .004, step=.03))
    parts += both(right)
    parts += badges.alfa_shield(badges.Place(front(0, .551, .012), (0, 1, .02)), .196)
    parts += badges.alfa(badges.Place(front(0, .604, .023), (0, 1, .02)), .0262)
    # The wing's front joint runs on below the lamp. Two slots in the painted panel.
    parts += both([gap(skin, [(.622, .511), (.619, .44), (.607, .37), (.594, .305)], .0045, FROM_FRONT)])
    for s in SIDES:
        parts.append(patch("slot", skin, FROM_FRONT, rounded([(s * .042, .461), (s * .212, .461), (s * .212, .489), (s * .062, .489)][::s], .006, 2), TRIM, .0015, .04))


def front_panel():
    """The even face that grille and shield belong to, without the hollow behind them."""
    xs = np.linspace(-.42, .42, 25)
    o = sheet([[(x, FRONT - BOW_F * x * x, z) for z in (.42, .55, .70)] for x in xs], TRIM, (0, -1, 0))
    panel = Skin(o)
    bpy.data.objects.remove(o)
    return panel


def tail_outline(skin):
    rear, side = (lambda p: BEND_B.of(FROM_BACK.shoot(skin, p)[0])), (lambda p: BEND_B.of(SIDE_R.shoot(skin, p)[0]))
    line = [rear(p) for p in LAMP_B_REAR] + [side(p) for p in LAMP_B_SIDE] + [rear(p) for p in LAMP_B_TOP]
    return smooth_line(line + line[:1], 3)[:-1]


def tail(parts, skin):
    around, line = BEND_B.on(skin), tail_outline(skin)
    lo, hi = min(p.x for p in line), max(p.x for p in line)
    split = lambda a: .7095 + .018 * (a - lo) / (hi - lo)
    white = BEND_B.of(FROM_BACK.shoot(skin, (.612, .68))[0]).x
    right = [bed(around, swollen(line, .006, .14), TIRE, .0016)]
    right += [lens(around, line, lo, hi, lambda a: split(a) + .001, 9, TAIL, .0045, .006, 22, 5), lens(around, line, lo, white - .4, 0, lambda a: split(a) - .001, REFLECTOR, .0045, .005, 6, 6, milky=True),
              lens(around, line, white + .4, hi, 0, lambda a: split(a) - .001, AMBER, .0045, .006, 16, 5)]
    parts += both(right)
    back = on(skin, FROM_BACK)
    # A bright strip on the sharp edge of the lid, and one down each corner to the lamp.
    parts.append(ribbon(skin, FROM_BACK, [(x, .9065) for x in np.linspace(-.533, .533, 29)], .017, RIM, .0050, step=.04, crown=.003))
    fall = smooth_line([(.545, .9065), (.572, .9045), (.588, .888), (.603, .866), (.618, .841), (.630, .816), (.638, .798)], 3)
    parts += both([ribbon(skin, FROM_BACK, fall, .018, RIM, .0050, step=.012, crown=.003)])
    # The lid: its joint, a line pressed into it above the plate and a soft fold below, the grip, the hinges at the foot of the window.
    parts += both([gap(skin, [(.516, -1.690), (.524, -1.76), (.531, -1.83), (.537, -1.874)], .0060), gap(skin, [(.539, .914), (.536, .805), (.531, .650), (.526, .578)], .0055, FROM_BACK), gap(skin, [(.6605, .634), (.6595, .560)], .0045, FROM_BACK)])
    parts.append(gap(skin, [(x, .577) for x in np.linspace(-.526, .526, 21)], .0050, FROM_BACK))
    parts.append(gap(skin, [(x, .805) for x in np.linspace(-.534, .534, 21)], .0026, FROM_BACK))
    parts.append(ribbon(skin, FROM_BACK, [(x, .643) for x in np.linspace(-.528, .528, 21)], .016, PAINT, -.0004, step=.05, crown=.0030))
    parts.append(sheet([[back(x, .617, .0005), back(x, .615, .007), back(x, .586, .012), back(x, .577, .011), back(x, .578, .002)] for x in (-.051, -.046, -.02, .02, .046, .051)], PAINT, (0, 1, 0)))
    for s in SIDES:
        at, nor, _ = FROM_BACK.shoot(skin, (s * .416, 1.0405))
        parts.append(tube([at + nor * .009 + Vector((d, 0, 0)) for d in (-.0225, .0225)], .0058, PAINT, 8))
        parts.append(box(at + nor * .003, (.024, .022, .006), PAINT, .001, 1))
    us, vs = (.548, .5495, .553, .582, .615, .645, .6485, .650), (.586, .5875, .591, .623, .6265, .628)
    parts += both([sheet([[back(u, v, -.045 if i in (0, 7) or j in (0, 5) else .0075 if i in (1, 6) or j in (1, 4) else .0100) for j, v in enumerate(vs)] for i, u in enumerate(us)], RED, (0, 1, 0))])
    parts += number_plate(back(0, .709, .010), True, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    # The badges: the emblem in its rubber ring on the lid, the name below on the left.
    at, nor, _ = FROM_TOP.shoot(skin, (0, -1.796))
    parts.append(turned([(-.030, .036), (.004, .0355), (.0075, .032), (.0070, .0275), (.004, .0270), (.004, 0)], 32, TIRE, at, nor))
    parts += badges.alfa(badges.Place(at + nor * .004, nor, (0, .5, 1)), .0272)
    parts += badges.alfasud_script(badges.spot(skin, FROM_BACK, (-.390, .840)), .186)


def chrome_f(p, i, n):
    return [(.436, .075), (.436, .018), (.440, .014), (.458, .013), (.468, .018), (.473, .029), (.4755, .048), (.4755, .080)]


def black_f(p, i, n):
    return [(.372, .085), (.372, .030), (.378, .018), (.388, .014), (.428, .012), (.438, .016), (.438, .075)]


def pad_f(p, i, n):
    """The thick ends of the bumpers grow out of its thin middle over a slanted cut."""
    t = smooth(PAD, PAD + .045, p.x)
    thin = [(.372, .085), (.372, .030), (.378, .019), (.386, .0142), (.412, .0118), (.428, .0118), (.437, .015), (.439, .022), (.439, .075)]
    full = [(.362, .085), (.362, .030), (.367, .010), (.378, .002), (.408, 0), (.430, .003), (.438, .010), (.440, .020), (.440, .075)]
    return [(a + (c - a) * t, b + (d - b) * t) for (a, b), (c, d) in zip(thin, full)]


PAD = .372
BEAM_F = [(.758, 1.672), (.765, 1.720), (.759, 1.765), (.739, 1.820), (.704, 1.866), (.640, 1.904), (.520, 1.933), (.300, 1.954), (0, 1.963)]
BEAM_B = [(.758, -1.668), (.763, -1.738), (.755, -1.795), (.732, -1.843), (.690, -1.882), (.620, -1.912), (.480, -1.933), (.250, -1.945), (0, -1.949)]
UP_B = .088   # how much higher the rear bumper stands


def inside(line, ends):
    a, b = ends
    return [Vector((p.x - math.copysign(INNER * min(1, abs(p.x) / .70), p.x), p.y - math.copysign(INNER * smooth(a, b, abs(p.y)), p.y))) for p in line]


def bumper(front, level=None):
    """A bright upper half and a black lower one, which stands out further from the lamps outwards."""
    half, ends, up = (BEAM_F, (1.72, 1.95), 0) if front else (BEAM_B, (1.74, 1.93), UP_B)
    raise_ = lambda prof: (lambda p, i, n: [(z + up + (.10 if front else .16) * max(.438 - z, 0), d) for z, d in prof(p, i, n)])
    if level:
        half = [half[i] for i in ((0, 2, 4, 6, 8) if level == "far" else (0, 3, 5, 8))]
        line = plan(half, 0)
        prof = lambda p, i, n: [(.364 + up, .08), (.364 + up, .004), (.436 + up, .004), (.439 + up, .014), (.467 + up, .018), (.4755 + up, .08)]
        return [wrap(line, prof, RIM, inner=inside(line, ends), bands={0: TIRE, 1: TIRE, 2: TIRE, 5: TIRE})]
    line = plan(half, 3)
    within_ = inside(line, ends)
    out = [wrap(line, raise_(chrome_f), CHROME, inner=within_), wrap(line, raise_(black_f), TIRE, inner=within_)]
    ends_ = [p for p in line if p.x > PAD + .046]
    cross = lambda x: next(a.lerp(b, (x - a.x) / (b.x - a.x)) for a, b in zip(line, line[1:]) if min(a.x, b.x) <= x <= max(a.x, b.x) and abs(a.x - b.x) > 1e-6 and max(a.x, b.x) < .60)
    ends_ += [cross(x) for x in (PAD + .045, PAD + .030, PAD + .015, PAD)]
    pads = wrap(ends_, raise_(pad_f), TIRE, inner=inside(ends_, ends))
    finish(pads, 35)
    at = Vector((BEAM_F[1][0], 1.722, .4235)) if front else Vector((BEAM_B[1][0], -1.739, .4245 + up))
    oval = [Vector((.0012, .029 * math.cos(a), .0125 * math.sin(a))) for a in np.linspace(0, math.tau, 16, False)]
    bolt = [sheet([[at + v, at + v * .8 + Vector((-.0004, 0, 0))] for v in oval + oval[:1]], TRIM, (-1, 0, 0)), turned([(-.004, .0085), (.0035, .0080), (.0045, .0045), (.0030, .0040), (.0030, 0)], 10, PLASTIC, at, (1, 0, 0))]
    return out + both([pads] + bolt)


def bumpers(parts):
    parts += bumper(True) + bumper(False)
    parts += [box((0, 1.72, .40), (1.10, .26, .06), TRIM, .012, 1), box((0, -1.74, .500), (1.16, .20, .05), TRIM, .012, 1)]
    parts += straps(parts, (0, 1.948, .306)) + number_plate(Vector((0, 1.948, .306)), False, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    # The lamp for the rear plate sits on the bumper in a black housing.
    parts += [box((0, -1.918, .578), (.194, .062, .030), TIRE, .009, 2), box((0, -1.901, .593), (.150, .022, .004), REFLECTOR, .001, 1)]
    parts.append(tube([(.420, -1.36, .302), (.500, -1.45, .300), (.533, -1.69, .292), (.546, -1.78, .276), (.551, -1.855, .250)], .0185, TIRE, 12))


def holes(x, inner, outer, count, material):
    """A band with round holes: like `vents`, for neighbours with two divisions in each sector."""
    verts, faces, materials = [], [], []
    half, mid, span = math.pi / count, (inner + outer) / 2, (outer - inner) / 2
    for k in range(count):
        a, start = (2 * k + 1) * half, len(verts)
        for dr, da in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)):
            verts.append(polar(x, mid + span * dr, a + half * da))
        for depth, size in ((0, .0116), (-.010, .0104)):
            for i in range(8):
                t = math.radians(225 - 45 * i)
                verts.append(polar(x + depth, mid + size * math.sin(t), a + size * math.cos(t) / mid))
        for i in range(8):
            u, v = start + i, start + (i + 1) % 8
            faces += [(u, v, v + 8, u + 8), (u + 8, v + 8, v + 16, u + 16)]
            materials += [material, TRIM]
        faces.append(list(range(start + 16, start + 24)))
        materials.append(TIRE)
    return mesh(verts, faces, materials)


def wheel():
    """A pressed steel wheel: sixteen holes outside a round shoulder, and a bright bowl with the emblem on a knob in its middle."""
    t = .077
    tire = [(.060, .176), (.072, .194), (t, .216), (.076, .240), (.070, .262), (.059, .275), (.046, .2795), (.031, RADIUS), (.028, .276), (.022, .276), (.019, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.013, .026, None), (.0125, .050, CHROME), (.018, .066, CHROME), (.031, .076, RIM), (.037, .088, RIM), (.034, .106, RIM), (.026, .115, RIM)], 32),
             holes(.026, .115, .147, 16, RIM),
             spin([(.026, .147, None), (.024, .153, RIM), (.034, .160, RIM), (.052, .165, RIM), (.066, .172, RIM), (.0715, .181, RIM), (.066, .183, RIM), (-.060, .180, TRIM), (-.060, 0, TRIM)], 32),
             spin([(.0475, 0, None), (.0475, .017, RIM), (.0505, .0195, CHROME), (.0500, .0235, CHROME), (.046, .0265, CHROME), (.030, .0275, CHROME), (.012, .0320, CHROME)], 16)]
    for a in np.linspace(math.pi / 4, math.pi / 4 + math.tau, 4, False):
        parts.append(turned([(-.002, .0118), (.009, .0095), (.0115, 0)], 8, TRIM, (.0125, .044 * math.cos(a), .044 * math.sin(a)), (1, 0, 0)))
    for o in parts:
        finish(o, 34)
        o.data.transform(Matrix.Rotation(.07, 4, "X"))   # or the baked shade gets a dark line where the rings are closed
    return join("wheel", parts)


def interior(parts):
    cabin(parts, SEAT_AT, [math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6], .290, .845, .640, shelf=(-1.36, .930, .40))
    CAR.beside_wheels(parts, wider(ARCH_B))
    parts += looking_glass(.180, 1.222, (0, 1.290))


def traffic(level):
    far = level == "far"
    stations = [REAR, -1.85, -1.78, -1.60, -1.30, -1.10, -.95, -.10, .15, .56, .90, 1.15, 1.45, 1.70, 1.82, FRONT] if far else [REAR, -1.80, -1.45, -1.08, -.90, .10, .85, 1.40, 1.76, FRONT]
    parts, hull = CAR.light(level, stations)
    parts += [decal(hull, FROM_FRONT, box_of(-.362, .362, .518, .640), TRIM, .004), decal(hull, FROM_FRONT, [(-.05, .485), (.05, .485), (.095, .635), (-.095, .635)], RIM, .007), decal(hull, FROM_BACK, box_of(-.24, .24, .650, .750), TRIM, .004)]
    right = [decal(hull, FROM_FRONT, [(.372, .515), (.600, .512), (.600, .662), (.395, .660)], LAMP, .005), decal(hull, FROM_FRONT, box_of(.600, .660, .518, .660), AMBER, .005), decal(hull, SIDE_R, [(1.880, .522), (1.812, .528), (1.795, .550), (1.788, .590), (1.795, .632), (1.812, .656), (1.880, .660)], AMBER, .004),
             decal(hull, FROM_BACK, box_of(.537, .700, .712, .787), TAIL, .005), decal(hull, FROM_BACK, box_of(.537, .612, .640, .710), REFLECTOR, .005), decal(hull, FROM_BACK, box_of(.612, .700, .640, .710), AMBER, .005),
             decal(hull, SIDE_R, [(-1.880, .712), (-1.757, .712), (-1.763, .765), (-1.785, .787), (-1.880, .787)], TAIL, .004), decal(hull, SIDE_R, [(-1.880, .641), (-1.795, .648), (-1.763, .678), (-1.757, .710), (-1.880, .710)], AMBER, .004)]
    if far:
        right += [decal(hull, SIDE_R, VENT, TRIM, .004), decal(hull, SIDE_R, [(-.176, .905), (-.240, 1.282), (-.320, 1.282), (-.258, .908)], PAINT, .008)]
    parts += both(right)
    return [o for o in parts if o] + bumper(True, level) + bumper(False, level) + [box((0, 1.950, .306), (.47, .012, .100), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    parts += both(sides(skin)) + lid(skin)
    for f in (SIDE_R, SIDE_L):
        place = badges.spot(skin, f, (-1.099, 1.216), out=f.shoot(skin, (-1.099, 1.216))[1])
        parts += badges.alfa_side(badges.Place(place.at, place.out, (0, -.047, .094)), .044, .108)
    flap_ = rounded([(-1.111, .895), (-1.257, .902), (-1.271, .795), (-1.124, .794)], .012, 3)
    parts.append(gap(skin, flap_ + flap_[:1], .0045, SIDE_L))
    # One opens it with a finger in the notch at its rear edge.
    parts.append(patch("notch", skin, SIDE_L, [(-1.262 + .017 * math.sin(a), .851 + .013 * math.cos(a)) for a in np.linspace(0, math.pi, 9)], TRIM, .0012, .02))
    face(parts, skin)
    tail(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += door_mirror((.772, .410, .950), (.120, .042, .070), CHROME, (.722, .440, .872), sides=(-1,), bevel=.013)
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("alfasud", AXLE, RADIUS, .160, TRACK, .182, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False), build)
