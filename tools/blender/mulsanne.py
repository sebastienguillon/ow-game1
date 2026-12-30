"""Bentley Mulsanne as it was sold in France in 1984. Run as in carkit.py.

Measured in seven photos of one car and two side views of others. What makes the shape: an upright radiator shell with a pointed front that stands ahead of a flat nose, a broad bonnet with two
sharp creases that run to the corners of that shell, long flanks without a line in them, one soft shoulder from lamp to lamp, a steep and broad rear pillar, and wide lips over the wheels.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from functools import lru_cache
from audi80 import Screen, Way, gap, laid, leaning, pressed, swept
from classic_wheels import spin, vents
from family import *
from renault20 import frame_of, headlamp

AXLE, TRACK, RADIUS = 1.5305, (.775, .7775), .338
FRONT, REAR = 2.300, -2.692
SEAT_AT = (.375, -.090, .570)
PLATE_TEXT = "623 EWB 75"

# How far both ends bend back towards the sides, and how far the face and the tail lean.
BOW_F = Curve((0, 0), (.20, 0), (.36, .001), (.45, .009), (.55, .022), (.65, .035), (.74, .049), (.80, .063), (.83, .077), (.86, .102))
BOW_B = Curve((0, 0), (.31, .005), (.50, .016), (.70, .032), (.80, .041), (.85, .047), (.88, .060))
LEAN_F = Curve((.24, .17), (.285, .125), (.31, .095), (.35, .055), (.42, .015), (.50, 0), (.80, 0), (.82, .004), (.845, .016), (.865, .035), (.885, .070), (.91, .110), (1.0, .160))
LEAN_B = Curve((.24, .30), (.30, .20), (.345, .125), (.40, .055), (.46, .010), (.52, 0), (.80, 0), (.83, .008), (.86, .018), (.886, .028), (.91, .045), (.93, .070), (.96, .100))

# Heights: roof, bonnet and boot in the middle, bonnet and boot beside their side joints, and the crease of the bonnet: how far from the middle it runs, and how high.
ROOF = Curve((-1.55, 1.437), (-1.40, 1.461), (-1.25, 1.482), (-1.06, 1.501), (-.87, 1.512), (-.50, 1.519), (-.31, 1.519), (-.04, 1.513), (.10, 1.505), (.20, 1.496), (.28, 1.482), (.34, 1.465), (.40, 1.441), (.60, 1.330))
HOOD = Curve((.70, 1.062), (1.02, 1.042), (1.20, 1.033), (1.47, 1.016), (1.74, .997), (2.00, .975), (2.20, .952), (2.250, .9445), (2.262, .926), (FRONT, .900))       # its last centimetres lie under the radiator shell
HOOD_SIDE = Curve((.70, .995), (.95, .988), (1.25, .979), (1.40, .966), (1.55, .950), (1.69, .932), (1.86, .915), (2.01, .899), (2.125, .881), (2.21, .863), (2.28, .845), (FRONT, .832))
JOINT = Curve((.95, .795), (1.38, .765), (1.64, .758), (1.85, .738), (2.03, .713), (2.18, .691), (FRONT, .674))
CREASE = Curve((.95, .677), (1.07, .643), (1.20, .608), (1.35, .572), (1.50, .535), (1.65, .496), (1.80, .457), (1.95, .418), (2.10, .378), (2.20, .351), (2.25, .336), (FRONT, .322)), Curve((.95, 1.008), (1.07, 1.002), (1.20, .993), (1.35, .984), (1.50, .972), (1.65, .959), (1.80, .946), (1.95, .934), (2.10, .919), (2.20, .904), (2.250, .896), (2.262, .880), (FRONT, .862))
# Beside the crease the metal drops by a steep little step: how wide it is, and how high its foot lies. A shallow hollow follows.
STEP = Curve((.95, .003), (1.07, .003), (1.20, .007), (1.50, .008), (1.65, .009), (1.80, .011), (2.25, .013), (FRONT, .013)), Curve((.95, 1.007), (1.07, 1.0012), (1.20, .992), (1.35, .980), (1.50, .966), (1.65, .951), (1.80, .934), (1.95, .910), (2.10, .887), (2.20, .873), (2.25, .866), (FRONT, .858))
FOLD = .090     # how wide that hollow is
BOOT = Curve((REAR, .862), (-2.675, .882), (-2.645, .903), (-2.60, .918), (-2.52, .938), (-2.40, .963), (-2.20, .995), (-2.0, 1.015), (-1.86, 1.028), (-1.70, 1.045))
BOOT_SIDE = Curve((REAR, .848), (-2.675, .867), (-2.645, .887), (-2.60, .903), (-2.52, .918), (-2.37, .937), (-2.25, .952), (-2.12, .965), (-2.0, .975), (-1.85, .985), (-1.70, .995))

# The flank along the car: half width at its widest (0.75 m up), the shoulder, the foot of the windows, the edge of the roof, the lower edge.
WIDTH = Curve((-2.655, .848), (-2.64, .853), (-2.62, .856), (-2.55, .862), (-2.45, .872), (-2.10, .897), (-1.70, .914), (-1.30, .925), (-.90, .930), (-.34, .931), (.30, .928), (.76, .923), (1.0, .917), (1.30, .906), (1.53, .894), (1.70, .884), (1.85, .874),
              (2.0, .864), (2.085, .858), (2.15, .848), (2.20, .838), (2.215, .832), (2.23, .820))
SHOULDER = Curve((-2.655, .866), (-2.60, .884), (-2.45, .908), (-2.20, .932), (-1.90, .955), (-1.60, .966), (-1.30, .970), (-.60, .972), (0, .970), (.50, .967), (.80, .962), (1.0, .955), (1.25, .945), (1.40, .936), (1.55, .926), (1.70, .912), (1.83, .899), (1.97, .884), (2.09, .866), (2.14, .855), (2.20, .838), (2.23, .822))
EDGE = Curve((-2.0, .975), (-1.89, .985), (-1.845, 1.010), (-1.77, 1.068), (-1.68, 1.130), (-1.60, 1.200), (-1.50, 1.290), (-1.43, 1.350), (-1.38, 1.385), (-1.30, 1.405), (-1.10, 1.425), (-.90, 1.436), (-.35, 1.444), (0, 1.439), (.15, 1.431), (.30, 1.412), (.33, 1.405), (.70, 1.405))
BOTTOM = Curve((-2.66, .352), (-2.50, .340), (-2.17, .303), (-1.95, .287), (-1.90, .260), (-1.86, .235), (1.86, .235), (1.90, .270), (1.95, .296), (2.09, .300), (2.15, .310), (2.23, .320))


def pane(y, z):
    """Half width in the plane of the side windows, which narrows towards both ends."""
    y = min(max(y, -1.95), .75)
    return .8565 - (z - 1.0) * .366 - (.035 * ((y + .2) / .85) ** 2 if y > -.2 else .006 * ((y + .2) / 1.1) ** 2) - .016 * smooth(-1.35, -1.90, y)


def forward(s):
    return smooth(1.45, FRONT, s)


def aft(s):
    return smooth(-1.95, REAR, s)


@lru_cache(None)
def true(s):
    """Where the flank of a station lies along the car: both ends bend towards the middle."""
    lo, hi = -2.9, 2.5
    for _ in range(40):
        y = (lo + hi) / 2
        x = WIDTH(y)
        if y + forward(s) * BOW_F(x) - aft(s) * BOW_B(x) < s:
            lo = y
        else:
            hi = y
    return lo


def wing(s):
    """0 beside the cabin, 1 along the bonnet."""
    return smooth(.72, .95, s)


def boot(s):
    return smooth(-1.83, -1.96, s)


def w(inward):
    return lambda s: WIDTH(true(s)) - inward


# How far inside the widest line the flank lies at three heights below its shoulder: it turns in sooner beside the cabin than beside the lamps.
TURN = [Curve((-2.6, .010), (-1.8, .012), (1.0, .012), (1.55, .008), (1.97, .004), (2.2, .003)), Curve((-2.6, .032), (-1.8, .032), (1.0, .032), (1.55, .022), (1.97, .013), (2.2, .010)), Curve((-2.6, .058), (-1.8, .056), (1.0, .056), (1.55, .046), (1.97, .035), (2.2, .028))]


def turned_in(k, share):
    return lambda s: .75 + (SHOULDER(true(s)) - .75) * share, lambda s: WIDTH(true(s)) - TURN[k](true(s))


def belt_z(s):
    return SHOULDER(true(s)) + .013


def belt_x(s):
    y = true(s)
    t = max(wing(s), boot(s))
    return (pane(y, belt_z(s)) + .004) * (1 - t) + (WIDTH(y) - TURN[2](y) - .022) * t


def up(share):
    """Lines in the plane of the windows, or beside bonnet and boot simply further in."""
    def z(s):
        y, t = true(s), max(wing(s), boot(s))
        return belt_z(s) + (EDGE(y) - belt_z(s)) * share * (1 - t) + .034 * share * t

    def x(s):
        y, t = true(s), max(wing(s), boot(s))
        return (pane(y, z(s)) + .004 * (1 - share)) * (1 - t) + (belt_x(s) - .060 * share) * t
    return z, x


low = lambda s: BOTTOM(true(s))
least = lambda d, z: lambda s: max(low(s) + d, z)
EDGE_Z, EDGE_X = up(1)
LINES = [Line(low, w(.100), 1), Line(lambda s: low(s) + .012, w(.082), 1, fine=True), Line(least(.040, .300), w(.054), 1, fine=True), Line(least(.055, .338), w(.034), 1), Line(least(.080, .375), w(.025), 1, fine=True), Line(least(.130, .450), w(.015), 2),
         Line(least(.180, .520), w(.0085), 2, fine=True), Line(.600, w(.0040), 2), Line(.680, w(.0010), 1, fine=True), Line(.750, w(0), 2), Line(*turned_in(0, .64), 2), Line(*turned_in(1, .85), 2, fine=True), Line(*turned_in(2, 1), 1),
         Line(belt_z, belt_x, 2), Line(*up(.45), 2), Line(*up(.88), 1), Line(EDGE_Z, EDGE_X, 1), Line(lambda s: EDGE_Z(s) + .15, lambda s: EDGE_X(s) - .07, 1)]
GLASS_AT = Screen((.672, .308, 1.408, .097, .032), (.815, .757, 1.005, .118, .052), (.795, .950, .070), ((.838, .988), (.694, 1.405)), .034, (.012, .045), .013, reach=1.04)
WINDOW_AT, WINDOW_SLOPE, WINDOW_BOW = (-1.440, 1.425), 1.115, Curve((.90, .100), (1.04, .114), (1.20, .165), (1.39, .218), (1.50, .230))


def window_y(a, z):
    """The rear window is bent like a part of a cone: more so at its head."""
    return WINDOW_AT[0] - (WINDOW_AT[1] - z) * WINDOW_SLOPE + WINDOW_BOW(z) * a * a


def window(a, y):
    z = 1.20
    for _ in range(14):
        z = min(max(z + (y - window_y(a, z)) / WINDOW_SLOPE, .80), 1.70)
    return z


def blend(a, b, r, higher):
    """The higher or the lower of two surfaces with a small round between them."""
    d = max(r - abs(a - b), 0) / r
    return max(a, b) + d * d * r * .25 if higher else min(a, b) - d * d * r * .25


def top(x, s):
    a = min(abs(x), .90)
    if s > .62:
        c, zc, xj, foot, low_ = CREASE[0](s), CREASE[1](s), JOINT(s), STEP[0](s), STEP[1](s)
        side = lambda v: HOOD_SIDE(s) + (.06 * (xj - v) if v < xj else -.21 * (v - xj))
        if a < c:
            return HOOD(s) - (HOOD(s) - zc) * (a / c) ** 1.5
        if a < c + foot:
            return zc + (low_ - zc) * (a - c) / foot
        return side(a) + (low_ - side(c + foot)) * max(1 - (a - c - foot) / FOLD, 0) ** 2
    y = s + aft(s) * BOW_B(a)
    lid = BOOT(s) + (BOOT_SIDE(s) - BOOT(s)) * (a / .78) ** 2 - .22 * max(a - .80, 0)
    roof = ROOF(y) - .020 * a * a - .245 * a ** 4
    if s < -1.1:
        return blend(blend(roof, window(a, y), .035, False), lid, .012, True)
    return roof


def corner(s):
    front, back = smooth(.86, 1.02, s), smooth(-1.80, -1.98, s)
    pillar = smooth(-1.15, -1.35, s) * (1 - back)
    return .024 + .010 * front + .010 * back + .014 * pillar, .019 + .002 * front + .003 * back + .012 * pillar


def warp(x, y, z):
    a, f, b = abs(x), forward(y), aft(y)
    k = smooth(.46, .33, z)     # the aprons are evenly round, or their underside folds
    lean = LEAN_F(z) * (smooth(.34, .44, a) if z > .7 else 1)     # behind the radiator shell the bonnet goes on to its very edge
    return x, y - f * (BOW_F(a) * (1 - k) + .140 * a * a * k) - smooth(1.85, FRONT, y) * lean + b * BOW_B(a) + smooth(REAR + .18 + .34 * smooth(.56, .42, z), REAR, y) * LEAN_B(z), z


def across(s):
    """Columns of the top from the edge to the middle; along the bonnet they follow its crease."""
    if s < 1.0:
        return [0, .03, .07, .12, .18, .25, .33, .42, .50, .56, .62, .68, .74, .80, .87, .94, 1]
    x = COACH.flank(s)
    half = x(COACH.edge(s, x)) - corner(s)[0]
    c = CREASE[0](s)
    d, f = half - c, STEP[0](s)
    xs = [half, half - .05 * d, half - .11 * d, half - .20 * d, half - .33 * d, half - .48 * d, half - .64 * d, half - .79 * d, c + f + (.21 * d - f) * .45, c + f + .002, c + f - .0005, c + .0005, c - .006, c * .80, c * .54, c * .27, 0]
    return [1 - v / half for v in xs]


arc = 1 - np.sin(np.linspace(0, math.pi / 2, 11))
STATIONS = [*(REAR + .120 * arc), *np.linspace(-2.54, -2.03, 9), *np.linspace(-1.98, -1.81, 8), *np.linspace(-1.78, -1.36, 16), *np.linspace(-1.31, -1.11, 5), *np.linspace(-1.0, .02, 10), *np.linspace(.08, .28, 5), *np.linspace(1.08, 2.05, 14), *(FRONT - .200 * (1 - np.sin(np.linspace(0, math.pi / 2, 15))))]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .006, .008, screen=GLASS_AT)
COACH.valley = "flat"
COACH.cols = {None: ([.18, .40, .62, .78, .88, .95, 1], [.18, .35, .43, .53, .64, .75, .86, .93, .97, 1]), "far": 0, "tiny": 0}

# Side view (ahead, up).
ARCH_F = [(1.876, .225), (1.870, .300), (1.864, .395), (1.855, .511), (1.788, .626), (1.692, .708), (1.578, .749), (1.465, .755), (1.330, .718), (1.227, .645), (1.153, .541), (1.112, .422), (1.100, .346), (1.092, .225)]
ARCH_B = [(-1.096, .225), (-1.108, .366), (-1.162, .515), (-1.232, .630), (-1.334, .705), (-1.458, .745), (-1.565, .748), (-1.666, .723), (-1.764, .650), (-1.842, .532), (-1.884, .379), (-1.898, .225)]
ARCH_F, ARCH_B = (smooth_line(a, 2) for a in (ARCH_F, ARCH_B))
# The outer edges of the bright window frames.
FRAME_F = [(.643, .988), (.546, 1.082), (.467, 1.164), (.388, 1.245), (.327, 1.308), (.271, 1.361), (.243, 1.381), (.205, 1.394), (.131, 1.402), (-.040, 1.409), (-.207, 1.414), (-.299, 1.414), (-.290, .988)]
FRAME_B = [(-.350, .988), (-.350, 1.412), (-.556, 1.404), (-.824, 1.393), (-.942, 1.388), (-1.007, 1.374), (-1.054, 1.352), (-1.102, 1.308), (-1.176, 1.222), (-1.250, 1.127), (-1.304, 1.050), (-1.315, 1.028), (-1.304, 1.010), (-1.272, .997), (-1.213, .990)]
inside = lambda line, d, r=.006: [(*p, r) for p in badges.grown(line, -d)]
# The bright frame of the rear window: its outer and its inner edge, point for point, from the middle of the roof to the middle of the boot.
REAR_OUT = [(0, 1.4480), (.200, 1.4425), (.342, 1.4350), (.480, 1.4240), (.585, 1.4110), (.628, 1.4000), (.655, 1.3800), (.680, 1.3300), (.712, 1.2400), (.745, 1.1450), (.772, 1.0700), (.780, 1.0500), (.770, 1.0430), (.740, 1.0450), (.482, 1.0705), (.250, 1.0850), (0, 1.0920)]
REAR_IN = [(0, 1.4240), (.200, 1.4185), (.344, 1.4080), (.475, 1.3970), (.565, 1.3855), (.602, 1.3750), (.630, 1.3550), (.654, 1.3100), (.686, 1.2250), (.719, 1.1320), (.745, 1.0700), (.7515, 1.0625), (.745, 1.0585), (.725, 1.0590), (.481, 1.0810), (.250, 1.0940), (0, 1.0985)]
BACKLIGHT = mirror_x([(*p, .5 if p[0] == 0 else .004) for p in REAR_IN])
CAR = Family(COACH, (ARCH_F, ARCH_B), [inside(FRAME_F, .015), inside(FRAME_B, .015)], GLASS_AT.outline(), BACKLIGHT, (-1.80, .77, .250, (-1.06, .82)), .47, .300, (.016, .024, .022), (None, None), .012, .045, lips=(None, None), rubber=(TIRE, TIRE), under=-.85, bowed=True)

# The bright frame of the windscreen in front view, from the foot of the pillar to the middle of the roof: outer and inner edge.
SCREEN_OUT = [(.8245, .985), (.798, 1.058), (.772, 1.130), (.725, 1.249), (.694, 1.340), (.683, 1.375), (.668, 1.398), (.640, 1.411), (.560, 1.419), (.434, 1.4285), (.215, 1.4365), (0, 1.4400)]
SCREEN_IN = [(.7880, .990), (.762, 1.062), (.737, 1.130), (.702, 1.241), (.664, 1.332), (.652, 1.360), (.633, 1.381), (.605, 1.392), (.540, 1.400), (.433, 1.4095), (.215, 1.4175), (0, 1.4210)]
GAP = [(.668, .985), (.558, 1.096), (.478, 1.178), (.399, 1.258), (.337, 1.322), (.281, 1.374), (.249, 1.393), (.206, 1.404), (.131, 1.411), (-.040, 1.418), (-.207, 1.423), (-.350, 1.422), (-.556, 1.413), (-.824, 1.402), (-.944, 1.397), (-1.011, 1.383), (-1.060, 1.359), (-1.110, 1.314),
       (-1.184, 1.227), (-1.258, 1.132), (-1.313, 1.055), (-1.326, 1.030)]
FRONT_DOOR = [(.735, .978), (.746, .955), (.757, .920), (.760, .840), (.760, .720), (.759, .600), (.758, .358)]
MIDDLE = [(-.318, 1.415), (-.319, 1.0), (-.325, .975), (-.331, .830), (-.336, .755), (-.343, .608), (-.351, .358)]
REAR_DOOR = [(-1.262, .992), (-1.295, .954), (-1.318, .889), (-1.328, .824), (-1.329, .758), (-1.297, .717), (-1.215, .646), (-1.150, .547), (-1.116, .448), (-1.106, .358)]


def wider(path, d=.018):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, high = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, high, p[1]))) for p in path]


def flare(skin, path, foot, high):
    """The lip over a wheel: a flat band four centimetres wide that stands off the flank and falls to it in a soft hollow. high: how far it stands out above the wheel."""
    pts, rows = [p for p in resample(smooth_line(path, 2), .050, False) if p[1] > foot], []
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        k = high * (.45 + .55 * smooth(.36, .60, p[1]))
        row = []
        for u, h in ((0, -.050), (0, .10), (0, .55), (.0025, .88), (.008, 1.0), (.020, .97), (.031, .72), (.041, .34), (.050, .10), (.060, -.03)):
            hit = SIDE_R.shoot(skin, p + out * max(u, .016 + u * .05))
            if hit:
                back = min(u - .016, 0)
                row.append(hit[0] + Vector((h * k if h > -.05 else h, out.x * back, out.y * back)))
        if len(row) == 10:
            rows.append(row)
    o = sheet(rows, PAINT, SIDE_R.d)
    o.data.materials.append(mat(TIRE))
    for i, f in enumerate(o.data.polygons):
        if i % 9 == 0:     # the metal is folded in by a finger's breadth, and behind that it is black
            f.material_index = 1
    finish(o, 60)
    return o


# The faces that carry the lamps, seen from above.
FACE = Way([(0, 2.300), (.360, 2.299), (.450, 2.291), (.550, 2.278), (.650, 2.265), (.740, 2.251), (.790, 2.239), (.820, 2.224), (.840, 2.199), (.850, 2.165), (.856, 2.130), (.861, 2.085), (.866, 2.040), (.871, 1.990), (.876, 1.930)], 1)
TAILWAY = Way([(0, -2.692), (.310, -2.687), (.500, -2.676), (.700, -2.660), (.800, -2.651), (.838, -2.647), (.851, -2.640), (.857, -2.626), (.860, -2.600), (.863, -2.570), (.867, -2.530), (.872, -2.480), (.878, -2.400)], -1)
LAMP_Z, SIDE_END = (.570, .791), 2.080      # the common frame of the front lamps, and where it ends on the wing
TAIL_END = -2.560


def plate_at(centre, back):
    *board, text = number_plate(centre, back, TRIM, PLATE, (.520, .110), RIM, PLATE_TEXT)
    return board + badges.marked(2)(lambda: [text])()


def shell(parts, panes):
    """As `Family.shell`, but all lamps are cut out of the corners."""
    hull = COACH.hull()
    skin, screen = Skin(hull), behind(hull, lambda x: GLASS_AT.y(1, x) + .010)
    front, rear = rounded(CAR.screen, CAR.round_screen), rounded(CAR.backlight, CAR.round_screen)
    sides_ = [rounded(line, CAR.round_glass) for line in CAR.glass]
    cuts = [CAR.space(wider(ARCH_B))]
    for arch in (wider(ARCH_F), wider(ARCH_B)):
        cuts += [prism([(arch[0][0], .05), *arch, (arch[-1][0], .05)], "x", s * CAR.inner, s * 1.2, TIRE) for s in SIDES]     # black rubber and not `tub`: its plastic shines pale in the sun
    for line in sides_:
        cuts += hole(line)
    cuts += [pocket(screen, FROM_FRONT, front, .20, TRIM, .09), pocket(skin, FROM_BACK, rear, .20, TRIM, .09)]
    for s in SIDES:
        line = [(s * x, y) for x, y in ((.3640, 2.50), (1.02, 2.50), (1.02, SIDE_END + .003), (.822, SIDE_END + .003), (.780, 2.150), (.3640, 2.205))]
        cuts.append(leaning(line, line, LAMP_Z[0] + .002, LAMP_Z[1] - .002, TIRE))
        line = [(s * x, y) for x, y in ((.3040, -2.90), (1.02, -2.90), (1.02, TAIL_END - .004), (.815, TAIL_END - .004), (.780, -2.600), (.3040, -2.635))]
        cuts.append(leaning(line, line, .6080, .8080, TIRE))
    cuts.append(pocket(skin, FROM_BACK, box_of(-.3000, .3000, .6080, .8080), .022, TIRE, .05))
    blacken(hull, lambda c, n, z: (abs(c.y) < 1.13 and z < .336) or (n.y > .45 and z < .50) or (n.y < -.55 and z < .53), TIRE)
    carve(hull, cuts, CAR.sill, CAR.under)
    parts.append(hull)
    right = [flare(skin, ARCH_F, .300, .043), flare(skin, ARCH_B, .300, .026)]
    for line in sides_:
        g, seal = glaze(skin, SIDE_R, line, CAR.seal[0], rubber=TIRE)
        panes += both([g])
        right += seal
    for s, f, line in ((screen, FROM_FRONT, front), (skin, FROM_BACK, rear)):
        g, seal = glaze(s, f, line, .016, None, .12, rubber=TIRE)
        panes.append(g)
        parts += seal
    parts += both(right)
    return skin, screen


def screen_frame(screen):
    """The bright frame beside and above the windscreen: broad along the pillars, narrow along the roof."""
    a, b = ([Vector(p) for p in smooth_line(line, 2)] for line in (SCREEN_OUT, SCREEN_IN))
    rows = []
    for p, q in zip(a, b):
        hits = [FROM_FRONT.shoot(screen, p.lerp(q, t)) for t in (.02, .10, .45, .80, 1)]
        if all(hits):
            rows.append([h[0] + h[1] * d for h, d in zip(hits, (-.003, .0055, .0080, .0060, -.004))])
    o = sheet(rows, RIM, FROM_FRONT.d)
    finish(o, 60)
    return both([o])


def rear_frame():
    """The frame of the rear window follows the plane of the glass and not the skin."""
    def at(x, z, d):
        f = lambda u, v: Vector((u, window_y(abs(u), v), v))
        n = (f(x + .01, z) - f(x - .01, z)).cross(f(x, z + .01) - f(x, z - .01)).normalized()
        return f(x, z) + n * (d if n.y < 0 else -d)
    a, b = ([Vector(p) for p in smooth_line(line, 2)] for line in (REAR_OUT, REAR_IN))
    rows = [[at(*p.lerp(q, t), d) for t, d in ((0, -.004), (.06, .0080), (.35, .0110), (.70, .0085), (1.03, -.004))] for p, q in zip(a, b)]
    half = sheet(rows, RIM, FROM_BACK.d)
    finish(half, 50)
    return both([half])


def bar(foot, head, wide, material, out=(.0, .010)):
    """An upright bar in the plane of the windows. foot, head: (y, z) of its middle. out: how far its back and its face lie outside that plane."""
    vs = [Vector((pane(y, z) + d, y + e * wide / 2, z)) for y, z in (foot, head) for d, e in ((out[0], -1), (out[0], 1), (out[1], 1), (out[1], -1))]
    return solid(make("bar", vs, [[0, 1, 2, 3], [4, 5, 6, 7], *[[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)]], material))


def handle(skin, y, z, s=1):
    """The door handle: shaped like a boat, straight above and round below, with a dark hollow under its bar. s: -1 turns its thick end to the rear."""
    p = on(skin, SIDE_R)
    boat = [(-.110, .0125), (-.060, .0160), (0, .0170), (.060, .0160), (.108, .0120), (.112, .0020), (.104, -.0060), (.070, -.0150), (.030, -.0195), (-.015, -.0195), (-.060, -.0150), (-.100, -.0060), (-.112, .0030)]
    dark = [(-.070, .0010), (.070, .0010), (.060, -.0085), (.030, -.0145), (-.015, -.0145), (-.055, -.0090)]
    out = [patch("cup", skin, SIDE_R, [(y + s * a, z + b) for a, b in boat], RIM, .0020, .03), patch("cup", skin, SIDE_R, [(y + s * a, z + b) for a, b in dark], TIRE, .0034, .03)]
    rows = []
    for a, h, o in ((.112, .0060, .006), (.104, .0085, .015), (.080, .0085, .020), (.035, .0080, .026), (-.020, .0080, .027), (-.070, .0085, .024), (-.098, .0095, .020), (-.112, .0070, .006)):
        rows.append([p(y + s * a, z + .0060 + h * u, 0) + Vector((o * k, 0, 0)) for u, k in ((-1, .20), (-1, .80), (-.70, 1), (.60, 1), (1, .75), (1, .20))])
    grip = sheet(rows, CHROME, SIDE_R.d)
    finish(grip, 40)
    return out + [grip]


def sides(skin):
    out = [laid(skin, SIDE_R, smooth_line(p, 4), .0050, TIRE) for p in (FRONT_DOOR, REAR_DOOR, [(.758, .3580), (0, .3580), (-1.106, .3580)])]
    out += [laid(skin, SIDE_R, MIDDLE[1:], .0050, TIRE), laid(skin, SIDE_R, smooth_line(GAP, 3), .0060, TIRE, .0016)]
    # The frames of the windows, and the broad strip at their foot.
    for line in (FRAME_F, FRAME_B):
        out.append(laid(skin, SIDE_R, rounded(inside(line, .0080, .010), .010, 2), .0150, RIM, .0030, True, .035, .0030))
    for a, b in ((.6400, -.2950), (-.3440, -1.2650)):
        out.append(strip(skin, SIDE_R, [(y, .9970) for y in np.linspace(a, b, 12)], .0230, .0085, RIM, .10))
    # The posts beside the small panes, and the bright one between the doors with the winged letter's B on it.
    for foot, head, wide in (((.372, 1.000), (.3195, 1.298), .0360), ((-1.027, .998), (-.954, 1.382), .0300)):
        out.append(bar(foot, head, wide, TIRE, (-.008, .0020)))
        for e in (-1, 1):
            shift = e * (wide / 2 - .0050)
            out.append(bar((foot[0] + shift, foot[1]), (head[0] + shift, head[1]), .0110, RIM, (-.004, .0075)))
    out += [bar((-.3215, .975), (-.3215, 1.4180), .0700, TIRE, (-.004, .0030)), bar((-.3290, .975), (-.3290, 1.4180), .0420, RIM, (-.004, .0090)), bar((-.2990, .990), (-.3040, 1.4140), .0100, RIM, (-.004, .0080))]
    place = badges.Place(Vector((pane(-.329, 1.157) + .0090, -.329, 1.157)), (1, 0, .366))
    out += badges.marked(1)(lambda: [badges.word(place, "B", .0200, TRIM, None, 0, .0010, bold=.03)])()
    # Two fine lines along the whole flank, and the bright sill.
    line = [(2.045, .7815), (1.830, .8000), (1.580, .8090), (1.330, .8150), (1.050, .8220), (.740, .8265), (-.150, .8330), (-.400, .8360), (-1.000, .8375), (-1.640, .8380), (-1.920, .8315), (-2.420, .8230), (-2.555, .8195)]
    for d, wide in ((0, .0032), (-.0062, .0016)):
        out.append(badges.marked(2)(laid)(skin, SIDE_R, [Vector((y, z + d)) for y, z in smooth_line(line, 4)], wide, YELLOW, .0010))
    out.append(strip(skin, SIDE_R, [(y, .3425) for y in np.linspace(1.066, -1.096, 14)], .0190, .0085, RIM, .20))
    out += handle(skin, -.165, .8800) + handle(skin, -1.155, .8800, -1)
    at_, nor, _ = SIDE_R.shoot(skin, (-.241, .7890))
    out += [turned([(-.004, .0135), (.0030, .0132), (.0050, .0110), (.0050, 0)], 16, RIM, at_, nor), turned([(.0046, .0060), (.0058, .0055), (.0058, 0)], 10, TRIM, at_, nor)]
    # The repeater on the wing.
    out += [patch("repeater", skin, SIDE_R, rounded(box_of(.868, .952, .8595, .8935), .008, 3), RIM, .0025, .03), patch("repeater", skin, SIDE_R, rounded(box_of(.873, .947, .8640, .8890), .006, 3), AMBER, .0060, .03)]
    return both(out)


def lid(skin, screen):
    """The bonnet with its joints and its bright strip, the two grilles before the screen, and the wipers."""
    g = GLASS_AT
    side = [(.7950, .954), (.7750, 1.200), (.7650, 1.380), (.7580, 1.640), (.7380, 1.845), (.7130, 2.026), (.6930, 2.165), (.6830, 2.200), (.6600, 2.222), (.6280, 2.234), (.5350, 2.252), (.4400, 2.268), (.4000, 2.274)]
    out = both([gap(skin, smooth_line(side, 4), .0055)])
    out.append(gap(skin, [(x, g.y(2, x)) for x in np.linspace(-.795, .795, 37)], .0055))
    out.append(laid(skin, FROM_TOP, [(0, y) for y in np.linspace(1.012, 2.249, 30)], .0140, RIM, .0015, step=.05, crown=.0030))
    at = lambda x, t: Vector((x, g.y(1, x) + (g.y(2, x) - g.y(1, x)) * t))
    for s in SIDES:
        a, b = s * .070, s * .572
        near, far_ = (lambda x: .225 + .34 * (abs(x) - .07)), (lambda x: .866 + .04 * (abs(x) - .07))
        share = lambda x, k: near(x) + (far_(x) - near(x)) * k
        frame = lambda x0, x1, t0, t1, n=9: [at(x, share(x, t0)) for x in np.linspace(x0, x1, n)] + [at(x, share(x, t1)) for x in np.linspace(x1, x0, n)]
        out += [patch("vent", skin, FROM_TOP, frame(a, b, 0, 1), RIM, .0020, .05), patch("vent", skin, FROM_TOP, frame(a + s * .008, b - s * .008, .08, .92), TIRE, .0034, .05)]
        for i in range(27):
            x = a + s * (.020 + .0180 * i)
            out.append(badges.marked(2)(patch)("bar", skin, FROM_TOP, [at(x - .0020, share(x, .10)), at(x + .0020, share(x, .10)), at(x + .0020, share(x, .90)), at(x - .0020, share(x, .90))], STEEL, .0044, .05))
        out.append(badges.marked(2)(patch)("bar", skin, FROM_TOP, frame(a + s * .010, b - s * .010, .47, .53), STEEL, .0046, .05))
    # Both wipers lie towards the right of the car.
    q = on(screen, FROM_FRONT)
    for foot, x0, x1 in (((.108, .934), .300, .735), ((-.500, .884), -.285, .130)):
        blade = [(x, g.z(1, x) + .022 + .010 * (x - x0) / (x1 - x0)) for x in np.linspace(x0, x1, 7)]
        at_, nor, _ = FROM_TOP.shoot(skin, foot)
        out.append(turned([(-.004, .0140), (.022, .0135), (.027, .0110), (.029, 0)], 12, TIRE, at_, (0, -.12, 1)))
        start, end = at_ + Vector((0, -.004, .020)), q(blade[3][0], blade[3][1] + .004, .022)
        rows = []
        for t, wide, thick in ((0, .0125, .009), (.12, .0125, .009), (.45, .0085, .007), (.60, .0050, .005), (1, .0035, .004)):
            m, back = start.lerp(end, t) + Vector((0, .010 * math.sin(math.pi * t), .012 * math.sin(math.pi * t))), Vector((0, -.62, .78))
            rows.append([m + back * a * wide + Vector((0, .78, .62)) * b * thick for a, b in ((-1, -.6), (-1, .6), (-.6, 1), (.6, 1), (1, .6), (1, -.6))])
        out.append(sheet(rows, TIRE, (0, -.78, -.62)))
        out += [tube([q(x, z, .007) for x, z in blade], .0040, TIRE, 5), tube([q(x, z + .003, .015) for x, z in blade[1:6]], .0050, TIRE, 5)]
    return out + screen_frame(screen) + rear_frame()


# The radiator shell. How far ahead its front edge stands over the distance from the middle: it is pointed. Then its outline in 16 places from the middle of the upper side around
# the corner to the middle of the foot, as measured in two photos: (x, z, y) where it leaves the bonnet and the face of the car, (x, z, how far behind the front) of the edge where
# it turns down to its front, (x, z) of the outer edge of that front, and of the opening.
def prow(x):
    a = math.hypot(x, .010) - .010
    return 2.4030 - .085 * a - .36 * a * a


SHELL = [((0, .9450, 2.249), (0, .8990, -.027), (0, .8830), (0, .8750)), ((.100, .9380, 2.249), (.100, .8930, -.026), (.100, .8795), (.100, .8710)), ((.200, .9210, 2.247), (.200, .8820, -.022), (.200, .8705), (.200, .8640)),
         ((.280, .9030, 2.246), (.262, .8715, -.020), (.256, .8610), (.240, .8595)), ((.322, .8945, 2.247), (.302, .8620, -.018), (.2870, .8500), (.268, .8520)), ((.3345, .8890, 2.248), (.3165, .8545, -.016), (.3040, .8350), (.2845, .8390)),
         ((.3375, .8760, 2.250), (.3195, .8380, -.013), (.3110, .8150), (.2925, .8170)), ((.3350, .8520, 2.254), (.3185, .8150, -.010), (.3135, .7900), (.2945, .7900)), ((.3180, .8250, 2.260), (.3175, .7900, -.008), (.3140, .7500), (.2938, .7600)),
         ((.3170, .7070, 2.262), (.3170, .7070, -.008), (.3138, .7070), (.2918, .7100)), ((.3145, .6200, 2.262), (.3145, .6200, -.008), (.3113, .6200), (.2872, .6160)), ((.3115, .5650, 2.262), (.3115, .5650, -.008), (.3085, .5650), (.2840, .5720)),
         ((.3020, .5360, 2.262), (.3020, .5370, -.008), (.2990, .5410), (.2750, .5590)), ((.2720, .5210, 2.262), (.2720, .5215, -.008), (.2700, .5265), (.2590, .5520)), ((.1400, .5150, 2.262), (.1400, .5155, -.008), (.1400, .5205), (.1400, .5460)),
         ((0, .5130, 2.262), (0, .5135, -.008), (0, .5185), (0, .5440))]
SHELL_OPEN = [row[3] for row in SHELL]
BLADES = [.0330, .0630, .0915, .1200, .1485, .1765, .2045, .2320, .2595]


def shell_front(x, z):
    """Its face leans back a little towards the foot."""
    return prow(abs(x)) - .007 * (.90 - z) / .375


def shell_row(back, edge, front, opening):
    """One section of the shell: over the crowned upper side, down the round edge, across the front with its fine groove, and into the opening."""
    p0, p2 = Vector((back[0], back[2], back[1])), Vector((edge[0], shell_front(front[0], front[1]) + edge[2], edge[1]))
    k = smooth(.800, .850, edge[1])
    p1 = p0.lerp(p2, .5) * (1 - k) + Vector((p0.x + (p2.x - p0.x) * .6, p0.y + (p2.y - p0.y) * .694, p0.z + (p2.z - p0.z) * .27)) * k
    f, o = Vector((front[0], shell_front(*front), front[1])), Vector((opening[0], shell_front(*opening), opening[1]))
    m = Vector((p2.x * .35 + f.x * .65, f.y - (f.y - p2.y) * .30, p2.z * .45 + f.z * .55))
    across_ = lambda t, d: f.lerp(o, t) + Vector((0, d, 0))
    return [p0 - Vector((0, .025, 0))] + [p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t for t in (0, .25, .5, .75, 1)] + [m, f, across_(.12, .0012), across_(.58, .0014), across_(.66, -.0012), across_(.76, .0012), o, o - Vector((0, .050, 0))]


def hood_at(x, t):
    """A point on the upper side of the shell: t = 0 at the bonnet, 1 at the front edge."""
    rows = [shell_row(*row)[1:6] for row in SHELL[:5]]
    pts = [Vector([float(np.interp(abs(x), [r[i].x for r in rows], [r[i][k] for r in rows])) for k in range(3)]) for i in range(5)]
    i = min(int(t * 4), 3)
    p = pts[i].lerp(pts[i + 1], t * 4 - i)
    return Vector((x, p.y, p.z))


def grille(parts):
    rows = [shell_row(*row) for row in SHELL]
    half = sheet(rows, CHROME, (0, -1, -.3))
    finish(half, 40)
    parts += both([half])
    # The blades, each with a flat bright front, before a black sheet, and the bar in the middle, which forms the point.
    out = []
    for x in BLADES:
        z1 = float(np.interp(x, [p[0] for p in SHELL_OPEN[:6]], [p[1] for p in SHELL_OPEN[:6]])) + .004
        out.append(badges.marked(1)(sheet)([[Vector((x + dx, shell_front(x, z) - .0110 + dy, z)) for dx, dy in ((-.0052, -.030), (-.0048, -.0030), (-.0028, 0), (.0028, 0), (.0048, -.0030), (.0052, -.030))] for z in (.546, .710, z1)], RIM, (0, -1, 0)))
    parts += both(out)
    parts.append(sheet([[Vector((dx, shell_front(0, z) - .0030 + dy, z)) for dx, dy in ((-.0085, -.030), (-.0075, -.0040), (0, 0), (.0075, -.0040), (.0085, -.030))] for z in (.544, .710, .876)], RIM, (0, -1, 0)))
    parts.append(badges.marked(1)(sheet)([[Vector((x, 2.3060, z)) for z in (.545, .880)] for x in (-.297, 0, .297)], TIRE, (0, -1, 0)))
    # The winged letter lies on the slope above the opening, and the mascot stands behind it.
    a, b = hood_at(0, .42), hood_at(0, .78)
    out_ = Vector((0, (a - b).z, (b - a).y))
    parts += badges.winged_b(badges.Place(hood_at(0, .60) + out_.normalized() * .0012, out_, (0, -1, 0)), .164, .0030)
    parts += badges.flying_b(hood_at(0, .30) - Vector((0, 0, .002)), .072)


def cell(at, line, middle, frame, material):
    """The plate around a lamp: from its edge out to a frame (x0, x1, z0, z1)."""
    c, pts = Vector(middle), [Vector(p) for p in line]
    x0, x1, z0, z1 = frame
    corners = [math.atan2(z - c.y, x - c.x) for x in (x0, x1) for z in (z0, z1)]
    rows = []
    for a in sorted({*(round(math.atan2(p.y - c.y, p.x - c.x), 5) for p in pts), *(round(v, 5) for v in corners)}):
        e = Vector((math.cos(a), math.sin(a)))
        far = min([(v - o) / d for v, o, d in ((x0, c.x, e.x), (x1, c.x, e.x), (z0, c.y, e.y), (z1, c.y, e.y)) if abs(d) > 1e-9 and (v - o) / d > 0])
        near = 0
        for p, q in zip(pts, pts[1:] + pts[:1]):
            p, q = p - c, q - c
            k = e.cross(q - p)
            if abs(k) > 1e-12 and p.cross(q - p) / k > 0 and -1e-5 <= p.cross(e) / k <= 1 + 1e-5:
                near = p.cross(q - p) / k
        rows.append([at(*(c + e * near), -.0010), at(*(c + e * far), -.0010)])
    return sheet(rows + rows[:1], material, (0, -1, 0))


HIGH, MAIN = (.4415, .6930), (.6160, .6910)
MAIN_AT = rounded([(.5260, .6260), (.7160, .6260), (.7250, .6910), (.7160, .7560), (.5260, .7560), (.5080, .6910)], .014, 3)


def fluted(way, places, z0, z1, n, material, lift, depth=.00030, light=None):
    """A lamp's glass between two places on such a board: a smooth sheet, and over it upright flutes that only the car close by has."""
    a, b = (lambda z: places[0]), (lambda z: places[-1])
    cross = [(u - places[0]) / (places[-1] - places[0]) for u in places]
    out = [pressed(way, a, b, z0, z1, 1, material, cross, ((0, 0), (.06, .0008), (.94, .0008)), False, lift, .0006), badges.marked(6)(pressed)(way, a, b, z0, z1, n, material, (0, .06, .94, 1), ((0, .0011), (.5, .0011 + depth)), True, lift, .0006)]
    return [dimmed(o, light) for o in out] if light else out


def face(parts, skin):
    way = FACE
    at = lambda x, z, d: way(math.copysign(way.of_x(abs(x)), x), z, d)
    z0, z1 = LAMP_Z
    u0, u1 = way.of_x(.3615), way.of_y(SIDE_END)
    # One bright frame around everything, which turns the corner.
    line = [Vector(p) for p in resample(rounded([(u0, z0), (u1, z0), (u1, z1), (u0, z1)], .024, 4), .045, True)]
    right = [frame_of(lambda u, z, d: way(u, z, d), line, ((0, -.022), (0, .0030), (.0022, .0060), (.0062, .0055), (.0082, .0010), (.0085, -.020)), RIM)]
    # The two lamps behind one glass: the round one for the main beam inside, the broad one outside.
    circle_ = [Vector((HIGH[0] + .0590 * math.cos(a), HIGH[1] + .0590 * math.sin(a))) for a in np.linspace(0, math.tau, 28, False)]
    right += headlamp(at, circle_, HIGH, .0040) + headlamp(at, MAIN_AT, MAIN, .0040)
    edge = .3765, .7490, .6060, .7760
    right += [cell(at, circle_, HIGH, (edge[0], .5030, edge[2], edge[3]), REFLECTOR), cell(at, MAIN_AT, MAIN, (.5030, edge[1], edge[2], edge[3]), REFLECTOR)]
    outer = [Vector(p) for p in resample(rounded(box_of(edge[0] - .0010, edge[1] + .0010, edge[2] - .0010, edge[3] + .0010), .010, 3), .06, True)]
    right.append(badges.marked(1)(frame_of)(at, outer, ((0, -.014), (0, .0050), (.0016, .0062), (.0075, .0060), (.0090, .0010)), PRESSED))
    # The indicator turns the corner, with a clear field below it.
    a, b = way.of_x(.7565), way.of_y(SIDE_END + .0085)
    places = np.linspace(0, 1, 13)
    right += fluted(way, [a + (b - a) * t for t in places], .6535, .7800, 44, AMBER, .0030, light=.75) + fluted(way, [a + (b - a) * t for t in places], .6060, .6515, 44, PRESSED, .0030, .00012)
    right.append(swept(way, [a + (b - a) * t for t in places], [(.600, -.004), (.784, -.004)], RIM))
    # Below the glass a bright panel with the little wiper on it.
    right.append(swept(way, [*np.linspace(u0 + .004, a, 6), *(a + (b - a) * t for t in places[1:])], [(.5760, -.002), (.5790, .0015), (.6010, .0015), (.6050, -.004)], RIM))
    pivot = at(.655, .5850, .002)
    right += [turned([(0, .0075), (.0100, .0070), (.0125, .0050), (.0125, 0)], 10, RIM, pivot, (0, 1, 0)), tube([at(.655, .5865, .0100), at(.615, .5845, .0140), at(.578, .5850, .0120)], .0042, RIM, 6), turned([(-.004, .0072), (.006, .0066), (.008, 0)], 10, RIM, at(.578, .5850, .0110), (0, 1, 0)),
              tube([at(.590, .5945, .0075), at(.700, .5960, .0085), at(.790, .5975, .0075)], .0034, TIRE, 5), tube([at(.655, .5880, .0100), at(.700, .5985, .0130), at(.760, .5990, .0110)], .0026, RIM, 5)]
    # Two painted steps lead from there down to the bumper.
    us = [*np.linspace(way.of_x(.330), way.of_x(.790), 9), *np.linspace(way.of_x(.806), way.of_y(2.120), 6)]
    steps = sheet([[way(u, z, d * (1 - .55 * smooth(way.of_x(.76), way.of_y(2.12), u))) for z, d in ((.5720, -.010), (.5720, .0060), (.5690, .0095), (.5555, .0110), (.5530, .0140), (.5510, .0230), (.5480, .0265), (.5345, .0280), (.5315, .0310), (.5295, .0440), (.5265, .0490), (.5080, .0500), (.5050, 0))] for u in us], PAINT, (0, -1, 0))
    finish(steps, 40)
    right.append(steps)
    parts += both(right)
    grille(parts)


def tail(parts, skin):
    way, x = TAILWAY, TAILWAY.of_x
    end = way.of_y(TAIL_END - .006)
    right = []
    # Outside: red over amber, around the corner. Inside: red over red, with a clear lamp in it.
    outer = [x(.7060) + (end - x(.7060)) * t for t in (0, .25, .5, .74, .80, .85, .90, .95, 1)]
    inner = [x(v) for v in (.3110, .4300, .5600, .6810)]
    right += fluted(way, outer, .7120, .7995, 40, TAIL, .0050, light=.40) + fluted(way, outer, .6205, .6910, 40, AMBER, .0050, light=.62) + fluted(way, inner, .7120, .8015, 60, TAIL, .0050, light=.40)
    right.append(dimmed(sheet([[way(u, z, .0040) for z in (.6205, .6910)] for u in inner], TAIL, (0, 1, 0)), .40))
    ring_ = [Vector(p) for p in resample(rounded(box_of(x(.3110), x(.6810), .6205, .6910), .003, 2), .08, True)]
    right.append(dimmed(frame_of(lambda u, z, d: way(u, z, d), ring_, ((0, -.004), (0, .0058), (.0020, .0068), (.0040, .0062), (.0044, .0040)), TAIL), .40))
    right += fluted(way, [x(v) for v in (.3405, .4400, .5500, .6515)], .6310, .6805, 60, PRESSED, .0058, .00012)
    right.append(sheet([[way(u, z, -.002) for z in (.606, .810)] for u in np.linspace(x(.306), end, 12)], TIRE, (0, 1, 0)))
    # Black bars between the glasses, bright lines above and below them.
    right.append(swept(way, [*np.linspace(x(.306), x(.800), 6), *np.linspace(x(.815), end, 6)], [(.6925, .001), (.6925, .0070), (.7105, .0070), (.7105, .001)], TIRE))
    for a, b in ((x(.3080), x(.6830)), (x(.7040), end + .003)):
        us = np.linspace(a, b, 5 if a < .5 else 9)
        for z in (.8040, .6135):
            right.append(swept(way, us, [(z - .0032, .000), (z - .0030, .0075), (z, .0092), (z + .0030, .0075), (z + .0032, .000)], RIM))
    right.append(swept(way, [x(.6830), x(.7040)], [(.607, .0055), (.809, .0055)], TIRE))
    # Bright edge where the lamps end on the wing.
    right.append(sheet([[way(end + d, z, h) for d, h in ((-.001, .000), (0, .0070), (.0035, .0070), (.0050, -.004))] for z in (.6090, .8070)], RIM, SIDE_R.d))
    # The painted ledge between lamps and bumper, in two steps.
    us = [*np.linspace(0, x(.800), 7), *np.linspace(x(.825), way.of_y(-2.540), 8)]
    ledge = sheet([[way(u, z, d * (1 - .60 * smooth(x(.80), way.of_y(-2.56), u))) for z, d in ((.6055, -.012), (.6040, .0030), (.6000, .0055), (.5880, .0060), (.5850, .0080), (.5830, .0125), (.5800, .0145), (.5660, .0150), (.5630, .0170), (.5610, .0215), (.5580, .0235), (.5400, .0240), (.5360, 0))] for u in us], PAINT, (0, 1, 0))
    finish(ledge, 40)
    right.append(ledge)
    parts += both(right)
    # The joints of the lid.
    side = [(.8130, -1.770), (.8000, -2.000), (.7860, -2.170), (.7760, -2.390), (.7690, -2.500), (.7600, -2.570), (.7550, -2.595)]
    parts += both([gap(skin, smooth_line(side, 4), .0055, FROM_TOP), gap(skin, [(.7560, .9120), (.7420, .8850), (.7270, .8500), (.7120, .8120)], .0055, FROM_BACK)])
    parts.append(gap(skin, [(u, -1.8620 + .0920 * (abs(u) / .813) ** 2) for u in np.linspace(-.813, .813, 25)], .0055, FROM_TOP))
    # The recess for the number plate, with a bright line above and one below.
    ends = np.linspace(-.299, .299, 7)
    for z in (.8040, .6130):
        parts.append(sheet([[Vector((u, way.line[0].y + BOW_B(abs(u)) - d, z + h)) for h, d in ((-.0036, -.004), (-.0034, .0090), (0, .0108), (.0034, .0090), (.0036, -.004))] for u in ends], RIM, (0, 1, 0)))
    parts += plate_at(Vector((0, -2.6760, .7060)), True)
    # The lock behind its bright plate.
    place = badges.Place(FROM_BACK.shoot(skin, (0, .8860))[0], FROM_BACK.shoot(skin, (0, .8860))[1])
    parts += badges.marked(1)(lambda: [badges.plate(place, badges.slab_of(.0420, .0680, .003, 2), RIM, -.004, .0045), badges.plate(place, badges.circle(.0140, 20, .0, -.0130), TRIM, .0040, .0060), badges.word(place.moved(0, -.0130), "B", .0165, RIM, None, .0055, .0068, bold=.03)])()


# The bumpers seen from above, from the side of the car to its middle, and their sections: (height, how far inside).
BUMP_F = [(.8980, 1.952), (.8975, 2.000), (.8950, 2.100), (.8890, 2.200), (.8760, 2.272), (.8580, 2.306), (.8220, 2.338), (.7200, 2.387), (.5400, 2.438), (.3750, 2.471), (.1900, 2.488), (0, 2.492)]
BUMP_B = [(.9330, -1.945), (.9310, -2.100), (.9270, -2.300), (.9230, -2.480), (.9170, -2.610), (.8980, -2.672), (.8600, -2.710), (.8200, -2.728), (.7250, -2.750), (.5000, -2.768), (.3000, -2.776), (0, -2.780)]
BUMPS = {"f": (BUMP_F, [(.4020, .085), (.4020, .018), (.4090, .006), (.4230, 0), (.4780, 0), (.4920, .003), (.4985, .010), (.5000, .085)], [(.3950, .075), (.3950, .018), (.4030, .006), (.4200, 0), (.4720, 0), (.4890, .005), (.5040, .020), (.5090, .040), (.5090, .075)], (.4410, .4700), .786, 2.026),
         "b": (BUMP_B, [(.4180, .100), (.4180, .018), (.4260, .006), (.4400, 0), (.4900, 0), (.5030, .008), (.5150, .030), (.5185, .040), (.5190, .100)], [(.4120, .075), (.4120, .018), (.4200, .006), (.4360, 0), (.4900, 0), (.5060, .007), (.5210, .026), (.5270, .048), (.5270, .075)], (.4720, .4920), .812, -2.053)}


def inwards(line):
    """The same path INNER further inside, without folds in the corners."""
    s = math.copysign(1, line[-1].y)
    a = [q for q in line if abs(q.x) > .5]
    y0, y1 = min(abs(q.y) for q in a) + .10, min(abs(q.y) for q in line if abs(q.x) < .76)
    return [Vector((p.x - math.copysign(INNER * smooth(.45, .84, abs(p.x)), p.x) if p.x else p.x, p.y - s * INNER * smooth(y0, y1, abs(p.y)))) for p in line]


def bumper(name, level=None):
    """A black beam with a separate piece around each corner, and a satin strip along all of it."""
    half, section, end, (r0, r1), split, stop = BUMPS[name]
    s = math.copysign(1, half[-1][1])
    if level:
        half, section = [half[i] for i in ((0, 3, 5, 7, 9, -1) if level == "far" else (0, 5, 7, -1))], [section[i] for i in (0, 2, 4, -1)]
        line = [Vector(p) for p in mirror_x(half)]
        inner = inwards(line)
        out = [wrap(line, section, TIRE, True, None, inner)]
        keep = [(p, q) for p, q in zip(line, inner) if abs(p.y) > 2.0]
        return out + [sheet([[Vector((p.x + (q.x - p.x) / INNER * -.004, p.y + (q.y - p.y) / INNER * -.004, z)) for z in (r0, r1)] for p, q in keep], RIM, (0, -s, 0))]
    line = [Vector(p) for p in smooth_line(half, 3)]
    cut_ = Vector((split, float(np.interp(split, [p.x for p in line[::-1]], [p.y for p in line[::-1]]))))
    side, middle = [p for p in line if p.x > split + .004] + [cut_], [cut_] + [p for p in line if p.x < split - .004]
    out = []
    a, b = inwards(line), dict()
    lookup = {(round(p.x, 6), round(p.y, 6)): q for p, q in zip(line, a)}
    near = min(range(len(line)), key=lambda i: (line[i] - cut_).length)
    lookup[(round(cut_.x, 6), round(cut_.y, 6))] = cut_ + (a[near] - line[near])
    of = lambda pts: [lookup[(round(p.x, 6), round(p.y, 6))] for p in pts]
    # The middle piece goes from one corner to the other.
    whole = [*middle, *[Vector((-p.x, p.y)) for p in middle[-2::-1]]]
    inner = of(middle)
    inner = [*inner, *[Vector((-p.x, p.y)) for p in inner[-2::-1]]]
    out.append(wrap(whole, section, TIRE, True, None, inner))
    finish(out[0], 40)
    o = wrap(side, [(z, d - .0030 if d < .07 else d) for z, d in end], TIRE, True, None, of(side))
    finish(o, 40)
    for v in o.data.vertices:         # the free end is cut at a slant
        v.co.y += s * (.5060 - v.co.z) * .24 * smooth(abs(half[0][1]) + .10, abs(half[0][1]), abs(v.co.y))
    out += both([o])
    m = (r0 + r1) / 2
    prof = ((r0, .002), (r0 + .0025, -.0018), (m, -.0028), (r1 - .0025, -.0018), (r1, .002))
    for pts, more, mirror in ((whole, 0, False), ([p for p in side if abs(p.y) > abs(stop)], .0030, True)):
        ins = inner if pts is whole else of(pts)
        o = sheet([[Vector((p.x + (q.x - p.x) / INNER * (d - more), p.y + (q.y - p.y) / INNER * (d - more), z)) for z, d in prof] for p, q in zip(pts, ins)], RIM, (0, -s, 0) if pts is whole else (-1, -s, 0))
        finish(o, 60)
        out += both([o]) if mirror else [o]
    return out


def level_plate(name):
    """The bright metal on top of a bumper, between the rubber and the body."""
    if name == "f":
        out_, in_, z = [(0, 2.4860), (.185, 2.4820), (.363, 2.4620), (.583, 2.4180), (.690, 2.3870), (.784, 2.3480)], [(0, 2.3500), (.185, 2.3500), (.330, 2.3450), (.640, 2.3050), (.720, 2.2900), (.784, 2.2680)], (.5010, .5200)
    else:
        out_, in_, z = [(0, -2.7420), (.300, -2.7380), (.500, -2.7300), (.725, -2.7130), (.810, -2.6930)], [(0, -2.6700), (.300, -2.6700), (.500, -2.6600), (.725, -2.6350), (.810, -2.6250)], (.5200, .5360)
    rows = []
    for x_ in np.linspace(-out_[-1][0], out_[-1][0], 21):
        a, b = (float(np.interp(abs(x_), [p[0] for p in line], [p[1] for p in line])) for line in (out_, in_))
        rows.append([Vector((x_, a + (b - a) * t, z[0] + (z[1] - z[0]) * u)) for t, u in ((0, -.55), (0, 0), (.05, .30), (.40, .80), (1, 1))])
    o = sheet(rows, CHROME, (0, 0, -1))
    finish(o, 40)
    return [o]


APRON_F = [(0, 2.4250, .2390), (.271, 2.4130, .2420), (.420, 2.3920, .2470), (.578, 2.3560, .2530), (.683, 2.3080, .2690), (.727, 2.2780, .2850), (.765, 2.2430, .2990), (.792, 2.2080, .3340), (.812, 2.1700, .3720), (.826, 2.1300, .3900)]
APRON_B = [(0, -2.6400, .2620), (.300, -2.6350, .2570), (.519, -2.6250, .2540), (.671, -2.6050, .2610), (.754, -2.5850, .2820), (.800, -2.5600, .3140), (.841, -2.5250, .3490), (.868, -2.4900, .3900), (.880, -2.4600, .4060)]


def aprons(parts):
    """The black sheets below both bumpers, the fog lamps under their covers, and the plate."""
    for line, s in ((APRON_F, 1), (APRON_B, -1)):
        curve = [Curve(*[(p[0], p[i]) for p in line]) for i in (1, 2)]
        rows = []
        for x_ in np.linspace(-line[-1][0], line[-1][0], 33):
            y, foot = (c(abs(x_)) for c in curve)
            wide = max(.420 - foot, .012)
            if s > 0:       # a flat sheet, and below it a lip that stands ahead of it
                prof = [(.424, 0), (foot + wide * .52, -.012), (foot + wide * .48, .006), (foot + wide * .43, .0110), (foot + wide * .20, .0060), (foot + .004, -.0050), (foot, -.012), (foot + .003, -.080)]
            else:
                prof = [(.424, 0), (foot + wide * .55, -.006), (foot + wide * .20, -.024), (foot + .003, -.040), (foot, -.050), (foot + .003, -.120)]
            rows.append([Vector((x_, y + s * d, z)) for z, d in prof])
        o = sheet(rows, TIRE, (0, -s, .1))
        finish(o, 35)
        parts.append(o)
    parts += plate_at(Vector((0, 2.4520, .3240)), False)
    cover = rounded([(.4200, .3080), (.4420, .2830), (.5720, .2830), (.5940, .3080), (.5940, .3540), (.5720, .3790), (.4420, .3790), (.4200, .3540)], .008, 2)
    y = 2.4080
    flat = lambda x_, z, d: Vector((x_, y - .16 * (x_ - .507) + d, z))
    right = [frame_of(flat, [Vector(p) for p in cover], ((0, -.055), (0, -.0020), (.0010, 0), (.0032, 0), (.0040, -.0020)), RIM), frame_of(flat, [Vector(p) for p in badges.grown(cover, -.0040)], ((0, -.004), (0, .0060), (.0040, .0100), (.0120, .0110)), TRIM)]
    right.append(make("cover", [flat(*p, .0110) for p in badges.grown(cover, -.0160)], [list(range(len(cover)))], TRIM))
    if right[-1].data.polygons[0].normal.y < 0:
        right[-1].data.flip_normals()
    right.append(badges.marked(2)(lambda: [badges.word(badges.Place(flat(.548, .325, .0112), (.16, 1, 0)), "LUCAS", .0080, PLATE, .030, 0, .0006, bold=.03)])()[0])
    parts += both(right)
    # A pipe on each side, open at its end, and what one sees of the car's underside.
    a, b = Vector((.690, -2.300, .318)), Vector((.727, -2.688, .300))
    out = (b - a).normalized()
    parts += both(badges.marked(1)(lambda: [tube([a, b - out * .003], .0275, TIRE, 10), turned([(-.004, .0284), (0, .0284), (.0010, .0268), (0, .0252), (-.010, .0250)], 16, RIM, b, out), turned([(-.008, .0252), (-.050, .0252), (-.050, 0)], 14, TIRE, b, out)])())       # simplified apart, or black flaps are left of them from 16 m on
    parts += [box((0, -2.16, .335), (1.02, .60, .12), TIRE, .03, 1), box((0, 1.74, .290), (.88, .62, .10), TIRE, .03, 1), box((0, 2.12, .300), (1.04, .30, .09), TIRE, .02, 1)]


def mirror():
    """A bright housing shaped like a drop, small ahead and open towards the driver, on a foot at the corner of the front window."""
    out, rows = [], []
    for y, cx, cz, a, b, r in ((.4140, .872, 1.0960, .020, .014, .012), (.4100, .874, 1.0970, .036, .024, .018), (.3950, .878, 1.0985, .053, .036, .022), (.3600, .884, 1.1010, .067, .046, .024), (.3100, .888, 1.1025, .075, .0505, .022), (.2560, .890, 1.1030, .078, .0520, .018), (.2470, .890, 1.1030, .0775, .0515, .018), (.2460, .890, 1.1030, .0735, .0475, .014), (.2600, .890, 1.1030, .0725, .0465, .014)):
        rows.append([Vector((p[0], y - .10 * (p[0] - .890), p[1])) for p in rounded([(cx - a, cz - b), (cx + a, cz - b * .94), (cx + a * .97, cz + b * .92), (cx - a, cz + b)], r, 3)])
    n = len(rows[0])
    vs, fs = [v for r in rows for v in r], [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(rows) - 1) for k in range(n)]
    o = solid(make("mirror", vs, fs + [list(range(n)), list(range((len(rows) - 1) * n, len(rows) * n))], CHROME))
    finish(o, 40)
    glass = make("glass", [v + Vector((0, -.0085, 0)) for v in rows[-1]], [list(range(n))], REFLECTOR)
    if glass.data.polygons[0].normal.y > 0:
        glass.data.flip_normals()
    out += [o, glass]
    foot = [Vector((pane(y, .990) + d, y, z)) for y, d, z in ((.402, -.004, .974), (.402, .024, .974), (.286, .024, .974), (.286, -.004, .974), (.392, -.006, 1.014), (.392, .016, 1.010), (.300, .016, 1.010), (.300, -.006, 1.014))]
    o = solid(make("foot", foot, [[0, 1, 2, 3], [4, 5, 6, 7], *[[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)]], CHROME))
    stem = [Vector((x_, y, z)) for x_, y, z in ((.842, .382, 1.008), (.862, .382, 1.006), (.862, .322, 1.006), (.842, .322, 1.008), (.850, .376, 1.062), (.884, .376, 1.060), (.884, .310, 1.060), (.850, .310, 1.062))]
    return out + [o, solid(make("stem", stem, [[0, 1, 2, 3], [4, 5, 6, 7], *[[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)]], CHROME))]


def aerial(skin):
    """It stands on the right front wing, pulled in."""
    at_, _, _ = FROM_TOP.shoot(skin, (.832, .935))
    return [turned([(-.004, .0150), (.004, .0145), (.012, .0100), (.030, .0055), (.060, .0050), (.064, 0)], 12, TIRE, at_, Vector((.12, -.35, 1)))]


def wheel():
    """A deep polished cover with ten slots, a ring in the colour of the car, and a hub cap with six corners. The tyre has a white band."""
    t = .1175
    tire = [(.080, .203, TIRE), (.102, .2160, TIRE), (.1085, .2275, TIRE), (.1140, .2425, IVORY), (t, .2650, TIRE), (.1165, .2850, TIRE), (.1080, .3060, TIRE), (.0920, .3230, TIRE), (.0700, .3335, TIRE), (.0480, RADIUS, TIRE), (.0440, .3340, TIRE), (.0360, .3340, TIRE), (.0320, RADIUS, TIRE), (-.0320, RADIUS, TIRE), (-.0360, .3340, TIRE), (-.0440, .3340, TIRE), (-.0480, RADIUS, TIRE), (-.0920, .3230, TIRE), (-t, .2700, TIRE), (-.085, .203, TIRE)]
    tire[0] = (*tire[0][:2], None)
    parts = [spin(tire, 24), spin([(.0640, .1805, None), (.0700, .1870, RIM), (.0860, .1985, RIM), (.0980, .2060, RIM), (.1030, .2130, RIM), (.1010, .2180, RIM), (.0900, .2200, RIM), (.0760, .2060, TIRE)], 30), vents(.0640, .1450, .1805, 10, .53, RIM, .55),
             spin([(.0840, .0730, None), (.0860, .1000, RIM), (.0820, .1075, RIM), (.0800, .1090, TRIM), (.0770, .1260, PAINT), (.0700, .1405, PAINT), (.0690, .1425, RIM), (.0640, .1450, RIM)], 30),
             spin([(.0980, .0560, None), (.0960, .0640, RIM), (.0860, .0700, RIM), (.0840, .0730, RIM)], 30), spin([(.1200, 0, None), (.1200, .0360, RIM), (.1180, .0400, RIM), (.1120, .0520, RIM), (.0960, .0560, RIM)], 6), spin([(-.085, .205, None), (-.080, 0, TRIM)], 12)]
    for o in parts:
        finish(o, 34)
    return join("wheel", parts + badges.marked(2)(lambda: [badges.word(badges.Place((.1202, 0, 0), (1, 0, 0)), "BENTLEY", .0095, TRIM, .052, 0, .0008, bold=.04, fine=1)])())


def cone(pts, radii, material, n=8):
    rows = [[Vector(p) + Vector((math.cos(a) * r, 0, math.sin(a) * r)) for a in np.linspace(0, math.tau, n + 1)] for p, r in zip(pts, radii)]
    return sheet(rows, material, (0, 1, 0))


def interior(parts):
    """Pale leather with large head restraints before and behind, a two-spoke wheel with the selector on its column, and a dashboard with a broad face from door to door."""
    new, face_ = [], .400
    seats(new, SEAT_AT, 5, -.270)
    for o in new[-3:]:     # the gear lever on the floor of the other cars
        bpy.data.objects.remove(o)
    del new[-3:]
    for x_ in (-.36, .36):
        new += [box((x_, -1.385, 1.085), (.400, .110, .170), SEAT, .050, 3, rot=(.20, 0, 0))]
    leather = mat(SEAT), mat(CREAM)
    for o in new:
        for i, m in enumerate(o.data.materials):
            if m == leather[0]:
                o.data.materials[i] = leather[1]
    steering(new, SEAT_AT, [math.pi * 7 / 6, math.pi * 11 / 6])
    new += [box((0, face_ + .165, .965), (1.500, .400, .062), CABIN, .026, 2), box((0, face_ + .080, .872), (1.480, .160, .132), CLARET, .010, 1), box((0, face_ + .075, .772), (1.480, .200, .080), CABIN, .030, 1),
            box((0, face_ + .030, .655), (.270, .190, .190), CABIN, .024, 1), box((.030, face_ - .002, .882), (.190, .012, .042), TRIM, .003, 1), box((.440, face_ - .002, .836), (.420, .006, .006), RIM, .001, 1),
            box((0, -.32, .300), (1.420, 2.1, .02), CABIN), box((0, -1.560, .965), (1.340, .300, .024), CABIN, .008, 1)]
    for x_, r in ((-.640, .036), (-.505, .046), (-.375, .046), (-.225, .036), (.190, .034)):
        new += [turned([(0, r + .004), (.005, r + .003), (.006, r - .003), (.001, r - .006)], 12, RIM, (x_, face_, .876), (0, -1, 0)), turned([(.0015, r - .004), (.0015, 0)], 12, TRIM, (x_, face_, .876), (0, -1, 0))]
    CAR.beside_wheels(new, wider(ARCH_B))
    parts += new + looking_glass(.270, 1.350, (0, 1.440))


ROUGH_F = [(1.876, .225), (1.852, .520), (1.740, .690), (1.575, .768), (1.400, .762), (1.225, .665), (1.120, .480), (1.092, .225)]
ROUGH_B = [(-1.096, .225), (-1.170, .530), (-1.290, .690), (-1.458, .762), (-1.620, .754), (-1.764, .665), (-1.862, .500), (-1.898, .225)]


def traffic(level):
    far = level == "far"
    stations = [REAR, -2.64, -2.45, -1.93, -1.84, -1.42, -1.10, -.30, .12, 1.06, 2.03, 2.18, FRONT] if far else [REAR, -2.58, -1.92, -1.82, -1.42, -1.05, .12, 1.06, 1.96, 2.16, FRONT]
    k, arches = 3 if far else 6, [ROUGH_F, ROUGH_B] if far else [a[:1] + a[2:6] + a[7:] for a in (ROUGH_F, ROUGH_B)]
    arches = [[p for p in a[:-1] for _ in range(k)] + a[-1:] for a in arches]
    glass = [[(.608, 1.003), (.262, 1.349), (.200, 1.379), (-.284, 1.398), (-.276, 1.003)], [(-.365, 1.003), (-.365, 1.396), (-.940, 1.373), (-1.043, 1.338), (-1.292, 1.030), (-1.250, 1.007)]]
    rear = mirror_x([(0, 1.424), (.565, 1.3855), (.630, 1.355), (.7515, 1.0625), (0, 1.0985)])
    parts, hull = light(COACH, level, stations, arches, glass, ((FROM_FRONT, CAR.screen), (FROM_BACK, rear)), CAR.inner + .01, CAR.sill)
    parts += [decal(hull, FROM_BACK, box_of(-.265, .265, .648, .764), TRIM, .008)]
    right = [decal(hull, FROM_FRONT, box_of(.380, .748, .605, .776), LAMP, .006), decal(hull, FROM_FRONT, box_of(.757, .815, .652, .780), AMBER, .006), decal(hull, SIDE_R, box_of(2.090, 2.190, .652, .780), AMBER, .006),
             dimmed(decal(hull, FROM_BACK, box_of(.311, .845, .712, .801), TAIL, .007), .40), decal(hull, FROM_BACK, box_of(.345, .650, .628, .684), PRESSED, .007), dimmed(decal(hull, FROM_BACK, box_of(.706, .845, .620, .691), AMBER, .007), .62), dimmed(decal(hull, SIDE_R, box_of(-2.625, -2.565, .712, .801), TAIL, .006), .40),
             dimmed(decal(hull, FROM_BACK, box_of(.311, .690, .620, .691), TAIL, .005), .40)]
    if far:
        right += [decal(hull, SIDE_R, [(1.066, .333), (-1.096, .333), (-1.096, .352), (1.066, .352)], RIM, .007), bar((-.322, .985), (-.322, 1.405), .060, RIM, (-.004, .009)), box((.890, .330, 1.102), (.150, .150, .100), REFLECTOR), decal(hull, FROM_FRONT, box_of(.362, .752, .574, .601), RIM, .006),
                  decal(hull, FROM_FRONT, box_of(.757, .815, .606, .650), PRESSED, .006)]
    parts += both(right)
    # The radiator shell as a block with a black front and a few bright bars.
    front = [Vector((x_, prow(abs(x_)) - .006, z)) for x_, z in ((.313, .520), (.313, .840), (.256, .865), (0, .888), (-.256, .865), (-.313, .840), (-.313, .520), (0, .518))]
    back = [Vector((x_, 2.249, z)) for x_, z in ((.316, .514), (.337, .888), (.270, .906), (0, .947), (-.270, .906), (-.337, .888), (-.316, .514), (0, .512))]
    n = len(front)
    parts.append(solid(make("shell", front + back, [[0, 1, 2, 3, 7], [7, 3, 4, 5, 6], *[[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]], CHROME)))
    parts += both([make("grille", [Vector((x_, prow(x_) - .002, z)) for x_, z in ((.006, .552), (.288, .556), (.292, .835), (.240, .862), (.006, .874))], [[4, 3, 2, 1, 0]], TIRE)])
    for o in parts[-2:]:
        if o.data.polygons[0].normal.y < 0:
            o.data.flip_normals()
    if far:
        parts += both([make("bar", [Vector((x_ + d, prow(x_) + .001, z)) for d, z in ((-.006, .556), (.006, .556), (.006, .858), (-.006, .858))], [[0, 1, 2, 3]], RIM) for x_ in (.065, .130, .195, .250)])
        for o in parts[-8:]:
            if o.data.polygons[0].normal.y < 0:
                o.data.flip_normals()
    for name in BUMPS:
        parts += bumper(name, level)
    plate_ = make("plate", [Vector(p) for p in ((-.784, 2.345, .503), (0, 2.484, .503), (.784, 2.345, .503), (.784, 2.270, .520), (0, 2.350, .520), (-.784, 2.270, .520))], [[0, 1, 4, 5], [1, 2, 3, 4]], RIM)
    if plate_.data.polygons[0].normal.z < 0:
        plate_.data.flip_normals()
    return [o for o in parts if o] + [plate_, box((0, 2.450, .324), (.52, .012, .110), TRIM), box((0, 2.33, .335), (1.42, .10, .15), TIRE)]


def build():
    parts, panes = [], []
    skin, screen = shell(parts, panes)
    parts += sides(skin) + lid(skin, screen)
    # The flap over the tank is on the left side only. The seams of the roof run beside its middle.
    flap_ = rounded([(-1.425, 1.0080), (-1.421, .9240), (-1.452, .8640), (-1.657, .8630), (-1.660, .9120), (-1.640, 1.0040)], .020, 3)
    parts.append(gap(skin, flap_ + flap_[:1], .0045, SIDE_L))
    parts += both([badges.marked(2)(laid)(skin, FROM_TOP, [(.434, y) for y in np.linspace(.300, -1.360, 20)], .0040, TRIM, .0010)])
    face(parts, skin)
    tail(parts, skin)
    for name in BUMPS:
        parts += bumper(name) + level_plate(name)
    aprons(parts)
    interior(parts)
    parts += both(mirror()) + aerial(skin)
    return done([o for o in parts if o], panes, wheel())


if __name__ == "__main__":
    run(Spec("mulsanne", AXLE, RADIUS, .235, TRACK, .2180, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False, bright=lambda p: .62 if abs(p.x) < .70 and -1.62 < p.y < .28 and .35 < p.z < 1.32 else 0), build)
