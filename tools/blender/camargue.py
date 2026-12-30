"""Rolls-Royce Camargue as it was sold in Europe in 1984. Run as in carkit.py.

Measured in thirteen photos: an American car of 1984 from all sides, a black European one of 1983, a blue one of 1984, and a yellow one from above. What makes the shape: a tall
radiator shell between two square lamp frames, a bonnet with a crease from each corner of that shell, a flank without a line in it that bulges below the windows, wide
lips over the wheels, a broad flat rear pillar, and a boot that falls away in a straight line between two sharp ridges.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from functools import lru_cache
from audi80 import Screen, Way, gap, laid, pressed, swept
from classic_wheels import spin
from corniche import headlamp
from family import *
from renault20 import frame_of

AXLE, TRACK, RADIUS = 1.5275, (.762, .757), .342
FRONT, REAR = 2.225, -2.752
SEAT_AT = (.375, -.120, .480)
PLATE_TEXT = "417 FGK 75"

# How far both ends bend back towards the sides, and how far the face and the tail lean.
BOW_F = Curve((0, 0), (.340, .006), (.440, .015), (.533, .020), (.650, .030), (.727, .040), (.785, .050), (.825, .075), (.845, .107), (.856, .165), (.870, .230))
BOW_B = Curve((0, 0), (.405, .010), (.650, .022), (.780, .031), (.805, .034), (.830, .044), (.845, .058), (.855, .072), (.865, .110))
LEAN_F = Curve((.30, .140), (.36, .090), (.42, .045), (.47, .012), (.505, 0), (.800, 0), (.829, .003), (.843, .010), (.855, .018), (.862, .024), (.900, .028), (.970, .036))
LEAN_B = Curve((.30, .160), (.36, .100), (.42, .060), (.455, .041), (.515, .026), (.613, .009), (.720, 0), (.790, 0), (.815, .003), (.830, .008), (.850, .030), (1.0, .060))

# Heights: roof, bonnet and boot in the middle, the wing beside the bonnet, and the crease of the bonnet: how far from the middle it runs, and how high.
ROOF = Curve((-1.55, 1.262), (-1.45, 1.295), (-1.336, 1.332), (-1.252, 1.351), (-1.161, 1.366), (-1.061, 1.379), (-.878, 1.392), (-.711, 1.401), (-.456, 1.413), (-.280, 1.417), (-.148, 1.418), (-.015, 1.416), (.073, 1.411), (.126, 1.403), (.180, 1.389), (.260, 1.355), (.60, 1.190))
HOOD = Curve((.62, 1.038), (.83, 1.024), (.94, 1.014), (1.046, 1.007), (1.200, 1.003), (1.344, .999), (1.493, .996), (1.642, .991), (1.792, .982), (1.941, .972), (2.045, .964), (2.150, .958), (FRONT, .953))
CREASE = Curve((.62, .600), (.94, .575), (1.20, .539), (1.45, .504), (1.70, .463), (1.95, .418), (2.10, .386), (2.21, .361), (FRONT, .357)), Curve((.62, 1.015), (.94, 1.0055), (1.20, .997), (1.45, .985), (1.70, .966), (1.95, .944), (2.10, .927), (2.21, .912), (FRONT, .909))
STEP = Curve((1.15, 0), (1.35, .0015), (1.60, .005), (1.85, .008), (2.10, .010))     # how far the metal drops right beside the crease
WING = Curve((.62, .975), (.845, .962), (.987, .954), (1.182, .950), (1.347, .944), (1.491, .937), (1.636, .929), (1.78, .920), (1.91, .909), (2.047, .895), (2.126, .885), (2.170, .877), (2.200, .869), (FRONT, .861))     # 0.78 m from the middle
BOOT = Curve((REAR, .814), (-2.735, .8290), (-2.637, .8430), (-2.50, .8650), (-2.386, .8860), (-2.26, .9110), (-2.15, .9350), (-2.05, .9530), (-1.985, .962), (-1.90, .974), (-1.75, .990))
RIDGE = Curve((REAR, .804), (-2.709, .8180), (-2.680, .8230), (-2.547, .8425), (-2.351, .8785), (-2.154, .9130), (-2.05, .9330), (-1.958, .9510), (-1.86, .966), (-1.75, .980))     # the sharp edge of the boot, and how far from the middle it runs
RIDGE_X = Curve((-2.70, .801), (-2.40, .806), (-2.15, .811), (-1.95, .815), (-1.75, .816))

# The flank along the car: half width at its widest (0.62 m up), the shoulder and how far it lies further in at five heights around it, the edge of the roof, sill and lower edge.
WIDTH = Curve((-2.70, .853), (-2.68, .855), (-2.46, .868), (-2.26, .885), (-2.0, .900), (-1.7, .907), (-1.1, .921), (-.6, .927), (0, .926), (.70, .922), (1.20, .907), (1.50, .897), (1.93, .874), (1.98, .865), (2.05, .856), (2.11, .846), (2.135, .838), (2.155, .823))
SHOULDER = Curve((-2.68, .780), (-2.40, .815), (-2.10, .835), (-1.80, .855), (-1.50, .862), (.70, .862), (1.20, .860), (1.50, .850), (1.80, .835), (2.0, .815), (2.15, .790))
AROUND = -.120, -.050, 0, .027, .060
TURN = [Curve((-2.68, .003), (-2.30, .005), (-1.70, .006), (-.60, .0075), (.70, .006), (1.20, .007), (2.10, .004)), Curve((-2.68, .005), (-2.30, .013), (-1.70, .019), (-.60, .0165), (.70, .0145), (1.20, .011), (2.10, .008)),
        Curve((-2.68, .011), (-2.30, .023), (-1.70, .029), (-.60, .030), (.70, .029), (1.20, .019), (2.10, .013)), Curve((-2.68, .021), (-2.30, .036), (-1.70, .044), (-.60, .046), (.70, .043), (1.20, .027), (2.10, .021)),
        Curve((-2.68, .046), (-2.30, .058), (-1.70, .068), (-.60, .070), (.70, .063), (1.20, .047), (2.10, .040))]
EDGE = Curve((-1.97, .957), (-1.92, .990), (-1.803, 1.060), (-1.673, 1.136), (-1.526, 1.219), (-1.44, 1.268), (-1.37, 1.303), (-1.28, 1.326), (-1.16, 1.342), (-1.06, 1.354), (-.878, 1.369), (-.60, 1.383), (-.15, 1.394), (0, 1.393), (.08, 1.388), (.15, 1.380), (.30, 1.372), (.70, 1.372))
SILL = Curve((-1.11, .354), (-.40, .3625), (.36, .3745), (1.10, .3865))
BOTTOM = Curve((-2.70, .360), (-1.98, .360), (-1.90, .240), (-1.10, .190), (1.10, .200), (1.86, .240), (1.92, .360), (2.16, .360))


def pane(y, z):
    """Half width in the plane of the side windows, which narrows towards both ends."""
    return PLANE(y) - (z - 1.0) * .42


PLANE = Curve((-1.95, .782), (-1.80, .784), (-1.50, .788), (-1.10, .795), (-.60, .803), (-.10, .809), (.18, .812), (.40, .820), (.60, .825), (.75, .828))


def forward(s):
    return smooth(1.45, FRONT, s)


def aft(s):
    return smooth(-2.05, REAR, s)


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
    return smooth(.68, .92, s)


def boot(s):
    return smooth(-1.84, -1.98, s)


def w(inward):
    return lambda s: WIDTH(true(s)) - inward


def turned_in(k):
    return lambda s: SHOULDER(true(s)) + AROUND[k], lambda s: WIDTH(true(s)) - TURN[k](true(s))


def overhang(d):
    """Two rows just below the shoulder: at the tail the edge of the boot's lid stands out over the panel with the lamps."""
    def x(s):
        y = true(s)
        a, b = TURN[1](y), TURN[2](y)
        return WIDTH(y) - a - (b - a) * (d + .050) / .050 * .8
    return lambda s: SHOULDER(true(s)) + d, x


def belt_z(s):
    """The foot of the windows; behind it the ridge of the boot, ahead of it the wing's upper side."""
    y = true(s)
    base = .9445 - .012 * smooth(-.2, -1.6, y)
    front, back = max(WING(y) - .006, SHOULDER(y) + .068), max(RIDGE(y), SHOULDER(y) + .040)
    return base + (front - base) * wing(s) + (back - base) * boot(s)


def belt_x(s):
    y = true(s)
    front, back = WIDTH(y) - TURN[4](y) - .024, RIDGE_X(y)
    x = pane(y, belt_z(s)) + .010
    return x + (front - x) * wing(s) + (back - x) * boot(s)


def up(share):
    """Lines in the plane of the windows, or beside bonnet and boot simply further in."""
    def z(s):
        y, t = true(s), max(wing(s), boot(s))
        return belt_z(s) + (EDGE(y) - belt_z(s)) * share * (1 - t) + .034 * share * t

    def x(s):
        y, t = true(s), max(wing(s), boot(s))
        return (pane(y, z(s)) + .010 - .002 * share) * (1 - t) + (belt_x(s) - .070 * share) * t
    return z, x


low = lambda s: BOTTOM(true(s))
least = lambda d, z: lambda s: max(low(s) + d, z)
sill = lambda s: max(low(s) + .060, SILL(true(s)))
EDGE_Z, EDGE_X = up(1)
LINES = [Line(low, w(.080), 1), Line(lambda s: low(s) + .015, w(.060), 1, fine=True), Line(lambda s: low(s) + .035, w(.044), 1, fine=True), Line(sill, w(.021), 1), Line(least(.080, .420), w(.0125), 1, fine=True), Line(least(.110, .480), w(.0060), 1), Line(least(.130, .545), w(.0020), 1, fine=True),
         Line(.620, w(0), 2), Line(*turned_in(0), 2), Line(*turned_in(1), 1, fine=True), Line(*overhang(-.040), 1, fine=True), Line(*overhang(-.030), 1, fine=True), Line(*turned_in(2), 1), Line(*turned_in(3), 1, fine=True), Line(*turned_in(4), 1), Line(belt_z, belt_x, 2), Line(*up(.45), 2), Line(*up(.88), 1), Line(EDGE_Z, EDGE_X, 1), Line(lambda s: EDGE_Z(s) + .15, lambda s: EDGE_X(s) - .07, 1)]
GLASS_AT = Screen((.640, .150, 1.362, .030, .025), (.808, .685, .983, .140, .050), (.795, .830, .110), ((.821, .984), (.655, 1.358)), .030, (.012, .040), .012, reach=1.05)
WINDOW_AT, WINDOW_SLOPE, WINDOW_BOW = (-1.385, 1.315), 1.66, Curve((.90, .125), (.976, .100), (1.14, .048), (1.30, .006), (1.40, 0))


def window_y(a, z):
    """The rear window: flat at its head and bowed at its foot."""
    return WINDOW_AT[0] - (WINDOW_AT[1] - z) * WINDOW_SLOPE + WINDOW_BOW(z) * a * a


def window(a, y):
    z = 1.15
    for _ in range(14):
        z = min(max(z + (y - window_y(a, z)) / WINDOW_SLOPE, .75), 1.70)
    return z


def blend(a, b, r, higher):
    """The higher or the lower of two surfaces with a small round between them."""
    d = max(r - abs(a - b), 0) / r
    return max(a, b) + d * d * r * .25 if higher else min(a, b) - d * d * r * .25


def top(x, s):
    a = min(abs(x), .90)
    if s > .55:
        c, zc, drop = CREASE[0](s), CREASE[1](s), STEP(s)
        if a < c:
            return HOOD(s) - (HOOD(s) - zc) * (a / c) ** (1.9 - .8 * smooth(1.2, 2.2, s))
        foot, side = zc - drop, WING(s)
        if a < c + .010:
            return zc - drop * smooth(0, .010, a - c)
        t = (a - c - .010) / (.78 - c - .010)
        return foot + (side - foot) * (t ** .92 if t < 1 else 1 + .92 * (t - 1)) if t > 0 else foot
    y = s + aft(s) * BOW_B(a)
    lid = BOOT(s) + (RIDGE(y) - BOOT(s)) * min(a / RIDGE_X(y), 1.15) ** 2.4
    roof = ROOF(y) - .037 * a * a
    if s < -1.1:
        return blend(blend(roof, window(a, y), .035, False), lid, .010, True)
    return roof


def corner(s):
    front, back = smooth(.80, .98, s), smooth(-1.86, -1.98, s)
    pillar = smooth(-1.15, -1.35, s) * (1 - back)
    return .046 - .024 * front - .040 * back - .018 * pillar, .034 - .018 * front - .030 * back - .010 * pillar


def warp(x, y, z):
    a, f, b = abs(x), forward(y), aft(y)
    lean = LEAN_F(z) * (smooth(.33, .42, a) if z > .70 else 1)     # behind the radiator shell the bonnet goes on to its very edge
    below = .0090 * smooth(.7430, .7350, z) * smooth(.803, .788, a) * smooth(REAR + .030, REAR + .004, y)
    return x, y - f * BOW_F(a) - smooth(1.95, FRONT, y) * lean + b * BOW_B(a) + smooth(REAR + .30, REAR, y) * LEAN_B(z) + below, z


def across(s):
    """Columns of the top from the edge to the middle; along the bonnet they follow its crease."""
    if s < .90:
        return [0, .03, .07, .12, .18, .25, .33, .42, .50, .56, .62, .68, .74, .80, .87, .94, 1]
    x = COACH.flank(s)
    half = x(COACH.edge(s, x)) - corner(s)[0]
    c = CREASE[0](s)
    d = half - c
    xs = [half, half - .06 * d, half - .13 * d, half - .23 * d, half - .36 * d, half - .50 * d, half - .65 * d, half - .80 * d, c + .035, c + .010, c + .0005, c - .008, c - .035, c * .80, c * .54, c * .27, 0]
    return [1 - v / half for v in xs]


arc = 1 - np.sin(np.linspace(0, math.pi / 2, 11))
STATIONS = [*(REAR + .130 * arc), *np.linspace(-2.54, -2.06, 8), *np.linspace(-2.01, -1.84, 8), *np.linspace(-1.79, -1.30, 14), *np.linspace(-1.24, -1.04, 4), *np.linspace(-.92, -.06, 8), *np.linspace(0, .15, 5), *np.linspace(1.06, 2.00, 14), *(FRONT - .190 * (1 - np.sin(np.linspace(0, math.pi / 2, 14))))]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .008, .006, screen=GLASS_AT)
COACH.valley = "level"
COACH.cols = {None: ([.18, .40, .62, .78, .86, .91, .95, .98, 1], [.18, .35, .43, .53, .64, .75, .84, .90, .94, .97, 1]), "far": 0, "tiny": 0}

# Side view (ahead, up): the lower edges of the lips over the wheels.
ARCH_F = [(1.893, .225), (1.893, .440), (1.883, .515), (1.867, .549), (1.845, .581), (1.823, .617), (1.780, .660), (1.722, .694), (1.657, .710), (1.571, .7155), (1.485, .713), (1.407, .703), (1.335, .689), (1.271, .665), (1.221, .629), (1.179, .583), (1.136, .522), (1.108, .447), (1.091, .382), (1.084, .225)]
ARCH_B = [(-1.075, .225), (-1.090, .336), (-1.113, .380), (-1.142, .439), (-1.182, .502), (-1.226, .546), (-1.275, .581), (-1.334, .608), (-1.392, .621), (-1.481, .628), (-1.559, .627), (-1.647, .622), (-1.715, .611), (-1.774, .591), (-1.823, .564), (-1.867, .525), (-1.901, .476), (-1.925, .420), (-1.930, .225)]
ARCH_F, ARCH_B = (smooth_line(a, 2) for a in (ARCH_F, ARCH_B))
# The outer edges of the bright window frames.
FRAME_F = [(.6330, .9535), (.559, 1.008), (.475, 1.070), (.390, 1.132), (.306, 1.195), (.221, 1.257), (.162, 1.303), (.111, 1.329), (.051, 1.341), (-.035, 1.346), (-.206, 1.350), (-.378, 1.348), (-.643, 1.341), (-.604, .9450)]
FRAME_B = [(-.624, .9450), (-.663, 1.341), (-.792, 1.334), (-.954, 1.317), (-1.035, 1.305), (-1.100, 1.285), (-1.148, 1.259), (-1.236, 1.189), (-1.316, 1.123), (-1.396, 1.056), (-1.475, .990), (-1.541, .9340)]
inside = lambda line, d, r=.006: [(*p, r) for p in badges.grown(line, -d)]
# The bright frame of the rear window: its outer and its inner edge, point for point, from the middle of the roof to the middle of the boot.
REAR_OUT = [(0, 1.3160), (.200, 1.3140), (.385, 1.3100), (.542, 1.3040), (.605, 1.3000), (.637, 1.2840), (.660, 1.2480), (.699, 1.1580), (.742, 1.0550), (.7680, .9960), (.7660, .9870), (.7500, .9850), (.480, .9860), (.240, .9870), (0, .9870)]
REAR_IN = [(0, 1.3040), (.200, 1.3020), (.383, 1.2990), (.540, 1.2935), (.594, 1.2895), (.623, 1.2720), (.645, 1.2400), (.684, 1.1520), (.725, 1.0500), (.7470, 1.0040), (.7455, .9980), (.7370, .9965), (.480, .9975), (.240, .9985), (0, .9985)]
BACKLIGHT = mirror_x([(*p, .5 if p[0] == 0 else .004) for p in REAR_IN])
CAR = Family(COACH, (ARCH_F, ARCH_B), [inside(FRAME_F, .015), inside(FRAME_B, .015)], GLASS_AT.outline(), BACKLIGHT, (-1.86, .78, .230, (-1.06, .780)), .47, None, (.016, .024, .022), (None, None), .012, .045, lips=(None, None), rubber=(TIRE, TIRE), under=-.85, bowed=True)

# The bright frame of the windscreen in front view, from the foot of the pillar to the middle of the roof: outer and inner edge.
SCREEN_OUT = [(.8190, .984), (.784, 1.071), (.736, 1.185), (.696, 1.277), (.6680, 1.329), (.6480, 1.350), (.599, 1.363), (.487, 1.3755), (.327, 1.3860), (.167, 1.3920), (0, 1.3950)]
SCREEN_IN = [(.7950, .994), (.764, 1.080), (.720, 1.185), (.684, 1.269), (.6550, 1.321), (.6350, 1.3420), (.591, 1.352), (.487, 1.364), (.327, 1.3745), (.167, 1.3805), (0, 1.3835)]
FOOT_OUT = [(.8190, .984), (.700, .9985), (.560, 1.0110), (.400, 1.0220), (.200, 1.0310), (0, 1.0340)]


def wider(path, d=.018):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, high = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, high, p[1]))) for p in path]


def flare(skin, path, foot, high):
    """The lip over a wheel: a flat band that stands off the flank and falls to it in a soft hollow. foot: heights where it ends (ahead, behind). high: how far it stands out above the wheel."""
    mid = max(path, key=lambda p: p[1])[0]
    pts, rows, most = [p for p in resample(smooth_line(path, 2), .050, False) if p[1] > foot[0 if p[0] > mid else 1]], [], max(p[1] for p in path)
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        k = high * (.40 + .60 * smooth(most - .26, most - .03, p[1]))
        row = []
        for u, h in ((0, -.050), (0, .16), (0, .60), (.0025, .90), (.008, 1.0), (.018, .97), (.028, .74), (.038, .38), (.048, .12), (.060, -.03)):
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


def dark_wells(hull):
    """Hardly any light gets into the wheel wells."""
    bare = {i for f in hull.data.polygons if hull.data.materials[f.material_index] != mat(TIRE) for i in f.vertices}
    deep = [any(min(p[0] for p in a) - .05 < v.co.y < max(p[0] for p in a) + .05 for a in (ARCH_F, ARCH_B)) and abs(v.co.x) > .44 and v.index not in bare for v in hull.data.vertices]
    dimmed(hull, [.08 if d else 1 for d in deep])


def shell(parts, panes):
    """As `Family.shell`, but the sills follow a slope, and everything behind the bumpers is black."""
    hull = COACH.hull()
    skin, screen = Skin(hull), behind(hull, lambda x: GLASS_AT.y(1, x) + .010)
    front, rear = rounded(CAR.screen, CAR.round_screen), rounded(CAR.backlight, CAR.round_screen)
    sides_ = [rounded(line, CAR.round_glass) for line in CAR.glass]
    cuts = [CAR.space(wider(ARCH_B))]
    for arch in (wider(ARCH_F), wider(ARCH_B)):     # black rubber and not `tub`: its plastic shines pale in the sun between tyre and lip
        cuts += [prism([(arch[0][0], .05), *arch, (arch[-1][0], .05)], "x", s * CAR.inner, s * 1.2, TIRE) for s in (1, -1)]
    for line in sides_:
        cuts += hole(line)
    cuts += [pocket(screen, FROM_FRONT, front, .20, TRIM, .09), pocket(skin, FROM_BACK, rear, .20, TRIM, .09)]
    # The lamps stand in a hollow, and the number plate in a trough that gets deeper towards the edge of the lid.
    cuts += both([pocket(skin, FROM_FRONT, badges.grown([Vector(p) for p in LAMP_LINE], -.0050), .088, TIRE, .05)])
    cuts.append(pocket(skin, FROM_BACK, rounded(TROUGH, .010, 3), trough, PAINT, .06, draft=.014, lift=.002))
    blacken(hull, lambda c, n, z: (abs(c.y) < 1.13 and z < SILL(c.y) + .003) or (c.y > 1.5 and z < .485) or (c.y < -1.5 and z < .4625), TIRE)
    carve(hull, cuts, None, CAR.under)
    dark_wells(hull)
    parts.append(hull)
    right = [flare(skin, ARCH_F, (.500, .380), .042), flare(skin, ARCH_B, (.350, .4620), .031)]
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
    """The bright frame around the windscreen, broad along the pillars and narrow along the roof, and the painted pillar between it and the drip rail.
    Its outer edge would lie on the bend of the skin: it goes straight on from where the skin is still flat."""
    a, b = ([Vector(p) for p in smooth_line(line, 2)] for line in (SCREEN_OUT, SCREEN_IN))
    rows = []
    for p, q in zip(a, b):
        hits = [FROM_FRONT.shoot(screen, p.lerp(q, t)) for t in (.55, 1)]
        if all(hits):
            (m, nor, *_), (e, *_) = hits
            at = lambda t: e + (m - e) * ((1 - t) / .45)
            rows.append([at(t) + nor * d for t, d in ((.02, -.004), (.06, .0040), (.45, .0070), (.85, .0050), (1, -.004))])
    o = sheet(rows, RIM, FROM_FRONT.d)
    finish(o, 60)
    edge = [row[1] for row in rows if row[1].z < 1.351]
    rail = [Vector(p) for p in smooth_line(GUTTER, 4) if p[1] < 1.352 and p[0] > 0]
    zs, strip_ = [p.z for p in edge], []
    for z in np.linspace(max(zs[0], rail[0].y) + .0005, min(zs[-1], rail[-1].y), 13):
        g = rail_at(float(np.interp(z, [p.y for p in rail], [p.x for p in rail])), z, .0100)
        f = Vector([float(np.interp(z, zs, [p[k] for p in edge])) for k in range(3)])
        out = (g - f).cross(Vector((0, -.60, .55))).normalized()
        out = out if out.x > 0 else -out
        strip_.append([f - out * .0005, *[f.lerp(g, t) + out * d for t, d in ((.22, .0055), (.5, .0080), (.8, .0055))], g])
    pillar = sheet(strip_, PAINT, Vector((-1, -1, 0)))
    finish(pillar, 70)
    return both([o, pillar])


def rear_frame():
    """The frame of the rear window follows the plane of the glass and not the skin."""
    def at(x, z, d):
        f = lambda u, v: Vector((u, window_y(abs(u), v), v))
        n = (f(x + .01, z) - f(x - .01, z)).cross(f(x, z + .01) - f(x, z - .01)).normalized()
        return f(x, z) + n * (d if n.y < 0 else -d)
    a, b = ([Vector(p) for p in smooth_line(line, 2)] for line in (REAR_OUT, REAR_IN))
    rows = [[at(*p.lerp(q, t), d) for t, d in ((0, -.004), (.06, .0070), (.35, .0095), (.70, .0075), (1.03, -.004))] for p, q in zip(a, b)]
    half = sheet(rows, RIM, FROM_BACK.d)
    finish(half, 50)
    return both([half])


# --- The sides --------------------------------------------------------------------------------

FRONT_DOOR = [(.636, .953), (.655, .935), (.679, .907), (.708, .850), (.726, .779), (.735, .664), (.738, .564), (.732, .478), (.725, .381)]
REAR_DOOR = [(-.606, .936), (-.617, .889), (-.627, .846), (-.627, .732), (-.616, .617), (-.597, .517), (-.572, .431), (-.550, .362)]
GUTTER = [(.642, .962), (.558, 1.026), (.474, 1.088), (.389, 1.150), (.305, 1.215), (.220, 1.280), (.169, 1.317), (.118, 1.345), (.050, 1.364), (-.036, 1.371), (-.207, 1.3745), (-.378, 1.3740), (-.549, 1.371), (-.671, 1.366), (-.792, 1.358), (-.914, 1.346), (-1.035, 1.330), (-1.099, 1.314), (-1.148, 1.289), (-1.196, 1.257), (-1.276, 1.197), (-1.356, 1.134), (-1.436, 1.070), (-1.515, 1.002), (-1.594, .935), (-1.622, .9110)]
BELT = [(.630, .9670), (.450, .9640), (.200, .9605), (0, .9570), (-.300, .9525), (-.600, .9475), (-.800, .9420), (-1.000, .9350), (-1.200, .9290), (-1.400, .9225), (-1.610, .9120)]
COACHLINE = [(2.105, .8430), (2.000, .8530), (1.860, .8615), (1.700, .8685), (1.400, .8785), (1.150, .8830), (.700, .8790), (.360, .8705), (0, .8620), (-.400, .8550), (-.930, .8480), (-1.480, .8390), (-1.900, .8280), (-2.200, .8170), (-2.450, .8060), (-2.660, .7920)]


def bar(foot, head, wide, material, out=(.0, .010)):
    """An upright bar in the plane of the windows. foot, head: (y, z) of its middle. out: how far its back and its face lie outside that plane."""
    n = 5     # the windows are bent from top to bottom, and the bar with them
    at = [(foot[0] + (head[0] - foot[0]) * t, foot[1] + (head[1] - foot[1]) * t) for t in np.linspace(0, 1, n + 1)]
    vs = [Vector((pane(y, z) + .010 + d, y + e * wide / 2, z)) for y, z in at for d, e in ((out[0], -1), (out[0], 1), (out[1], 1), (out[1], -1))]
    return solid(make("bar", vs, [[0, 1, 2, 3], [4 * n + i for i in range(4)], *[[4 * k + i, 4 * k + (i + 1) % 4, 4 * k + 4 + (i + 1) % 4, 4 * k + 4 + i] for k in range(n) for i in range(4)]], material))


def rail_at(y, z, d):
    """A point of the drip rail's line, d outside the plane of the windows."""
    return Vector((pane(y, z) + .010 + d, y, z))


def gutter():
    """The bright drip rail over both windows, from the foot of the screen to the end of the belt line. It follows the plane of the windows and not the rounded edge of the roof."""
    line, rows = smooth_line(GUTTER, 2), []
    for i, p in enumerate(line):
        t = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        up_ = Vector((-t.y, t.x)) if t.x < 0 else Vector((t.y, -t.x))
        up_ = up_ if up_.y > 0 or abs(up_.y) < 1e-6 else -up_
        far = .0165 * min(1, .45 + i / 6, .45 + (len(line) - 1 - i) / 6)
        rows.append([Vector((pane(p.x, p.y) + .010 + d, p.x + up_.x * h, p.y + up_.y * h)) for h, d in ((-.0062, -.012), (-.0062, far * .75), (-.0040, far), (.0040, far), (.0062, far * .75), (.0070, -.012))])
    o = sheet(rows, RIM, SIDE_R.d)
    finish(o, 50)
    return o


def below_rail(skin):
    """The paint between the drip rail and the frames of the windows lies in the shade of the rail: a strip of its own, because the points of the body are too far apart to show it."""
    line, rows = [p for p in smooth_line(GUTTER, 2) if p.y > .975], []
    for i, p in enumerate(line):
        t = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        out = Vector((t.y, -t.x))
        out = out if out.y < 0 else -out
        hits = [SIDE_R.shoot(skin, p + out * d) for d in (.0050, .0130, .0210)]
        if all(hits):
            rows.append([h[0] + h[1] * .0012 for h in hits])
    return dimmed(badges.marked(2)(sheet)(rows, PAINT, SIDE_R.d), [(.10, .30, .85)[i % 3] for i in range(3 * len(rows))])


def handle(skin):
    """A flat bright plate with a hollow behind a straight pull, and the lock at its rear end."""
    p = on(skin, SIDE_R)
    plate = rounded(box_of(-.5680, -.3330, .8925, .9310), .006, 3)
    out = [frame_of(lambda y, z, d: p(y, z, d), [Vector(q) for q in resample(plate, .05, True)], ((0, -.003), (0, .0035), (.0014, .0050), (.0040, .0050), (.0052, .0030)), RIM),
           patch("cup", skin, SIDE_R, rounded(box_of(-.5650, -.3360, .8955, .9280), .005, 2), RIM, .0026, .04), patch("cup", skin, SIDE_R, rounded(box_of(-.5080, -.3480, .8970, .9130), .005, 2), TIRE, .0040, .04)]
    rows = []
    for y, h, o in ((-.3420, .0060, .003), (-.3520, .0068, .014), (-.3700, .0070, .0185), (-.4900, .0070, .0185), (-.5080, .0085, .0165), (-.5230, .0100, .010), (-.5300, .0100, .003)):
        rows.append([p(y, .9165 + h * u, o * k) for u, k in ((-1, .10), (-1, .80), (-.6, 1), (.6, 1), (1, .75), (1, .10))])
    grip = sheet(rows, CHROME, SIDE_R.d)
    finish(grip, 40)
    at_, nor, _ = SIDE_R.shoot(skin, (-.5480, .9120))
    return out + [grip, turned([(.002, .0095), (.0075, .0090), (.0085, .0070), (.0085, 0)], 14, CHROME, at_, nor), turned([(.0080, .0040), (.0092, .0036), (.0092, 0)], 8, TRIM, at_, nor)]


def mirror():
    """A bright housing, small ahead and open towards the driver, on a stem and a foot shaped like a boat below the belt line."""
    out, rows = [], []
    for y, cx, cz, a, b, r in ((.4650, .902, 1.0270, .022, .014, .012), (.4600, .906, 1.0275, .040, .027, .018), (.4450, .911, 1.0280, .055, .039, .022), (.4150, .914, 1.0285, .064, .0465, .024), (.3800, .915, 1.0290, .0665, .0500, .022), (.3640, .915, 1.0290, .0675, .0510, .018), (.3560, .915, 1.0290, .0670, .0505, .018), (.3550, .915, 1.0290, .0630, .0465, .014), (.3670, .915, 1.0290, .0620, .0455, .014)):
        rows.append([Vector((p[0], y - .10 * (p[0] - .915), p[1])) for p in rounded([(cx - a, cz - b), (cx + a, cz - b * .94), (cx + a * .97, cz + b * .92), (cx - a, cz + b)], r, 3)])
    n = len(rows[0])
    vs, fs = [v for r in rows for v in r], [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(rows) - 1) for k in range(n)]
    o = solid(make("mirror", vs, fs + [list(range(n)), list(range((len(rows) - 1) * n, len(rows) * n))], CHROME))
    finish(o, 40)
    edge = frame_of(lambda x, z, d: Vector((x, .3585 - .10 * (x - .915) - d, z)), [Vector((v.x, v.z)) for v in rows[6]], ((.0012, -.0050), (.0014, .0006), (-.0010, .0026), (-.0045, .0024), (-.0050, -.004)), TRIM)
    glass = make("glass", [v + Vector((0, -.0085, 0)) for v in rows[-1]], [list(range(n))], REFLECTOR)
    if glass.data.polygons[0].normal.y > 0:
        glass.data.flip_normals()
    foot = []
    for y, zl, zh, wide in ((.5400, .936, .950, .004), (.5330, .925, .960, .014), (.5120, .917, .964, .023), (.4860, .915, .965, .026), (.4600, .917, .964, .023), (.4400, .924, .960, .014), (.4330, .934, .950, .004)):
        x0, x1 = pane(y, zl) + .022 + (.945 - zl) * .55, pane(y, zh) + .006
        foot.append([Vector((x0 - .012, y, zl)), Vector((x0 + wide * .75, y, zl + (zh - zl) * .16)), Vector((x0 + wide, y, zl + (zh - zl) * .45)), Vector((x1 + wide * 1.05, y, zl + (zh - zl) * .75)), Vector((x1 + wide * .7, y, zh)), Vector((x1 - .012, y, zh))])
    base = sheet(foot, CHROME, (-1, 0, -.4))
    finish(base, 45)
    leg = sheet([[c + Vector((a * math.cos(t), b * math.sin(t), 0)) for t in np.linspace(0, math.tau, 11)] for c, a, b in ((Vector((.8560, .4840, .9520)), .0150, .0240), (Vector((.8600, .4740, .9720)), .0120, .0180), (Vector((.8700, .4580, .9900)), .0130, .0180), (Vector((.8800, .4460, 1.0080)), .0160, .0200))], RIM, (-1, 0, 0))
    return [o, glass, base, leg, edge]


def sides(skin):
    out = [laid(skin, SIDE_R, smooth_line(p, 4), .0050, TIRE) for p in (FRONT_DOOR, REAR_DOOR)]
    # The frames of the windows, the strip at their foot, and the rail above them.
    for line in (FRAME_F, FRAME_B):
        out.append(laid(skin, SIDE_R, rounded(inside(line, .0080, .010), .010, 2), .0150, RIM, .0030, True, .035, .0030))
    out += [gutter(), below_rail(skin)]
    # Behind the last pane the strip runs away from the frame: bright metal fills the wedge.
    belt = lambda y: float(np.interp(-y, [-q[0] for q in BELT], [q[1] for q in BELT]))
    ys = np.linspace(-.640, -1.560, 12)
    out.append(patch("wedge", skin, SIDE_R, [(y, belt(y)) for y in ys] + [(-1.5450, .9420)] + [(y, .9500) for y in ys[::-1] if y > -1.52], RIM, .0024, .05))
    for a, b in ((.6300, -.6010), (-.6100, -1.6180)):
        out.append(strip(skin, SIDE_R, [(y, float(np.interp(-y, [-q[0] for q in BELT], [q[1] for q in BELT]))) for y in np.linspace(a, b, 14)], .0190, .0090, RIM, .10))
    # The bar beside the small pane, and the two posts between door and rear window with the dark joint between them.
    foot, head = (.1880, .966), (.0530, 1.3330)
    out.append(bar(foot, head, .0300, TIRE, (-.016, -.004)))
    for e in (-1, 1):
        out.append(bar((foot[0] + e * .0072, foot[1]), (head[0] + e * .0100, head[1]), .0125, RIM, (-.012, .0035)))
    a, b = (-.6050, .940), (-.6530, 1.3500)
    out.append(bar(a, b, .0560, TIRE, (-.008, .0024)))
    out += [bar((a[0] + .0165, a[1] + .010), (b[0] + .0200, b[1] - .008), .0230, RIM, (-.004, .0078)), bar((a[0] - .0155, a[1] + .010), (b[0] - .0170, b[1] - .008), .0220, RIM, (-.004, .0078))]
    # The fine line along the whole flank, and the bright edge of the sill, which falls a little towards the rear.
    out.append(badges.marked(2)(laid)(skin, SIDE_R, smooth_line(COACHLINE, 4), .0036, ENAMEL, .0010))
    out.append(strip(skin, SIDE_R, [(y, SILL(y)) for y in np.linspace(1.092, -1.112, 14)], .0110, .0070, RIM, .20))
    return both(out + handle(skin) + mirror())


# --- Bonnet and boot --------------------------------------------------------------------------

def lid(skin, screen):
    """The bonnet with its joints, the slots before the screen with the jets, and the wipers."""
    g = GLASS_AT
    side = [(.7600, .836), (.7420, .900), (.7320, .970), (.7370, 1.160), (.7430, 1.550), (.7470, 1.800), (.7440, 1.950), (.7350, 2.040), (.7220, 2.085), (.7000, 2.1130), (.6600, 2.1290), (.5700, 2.1450), (.4700, 2.1620), (.3850, 2.1800)]
    out = both([gap(skin, smooth_line(side, 4), .0055)])
    out.append(gap(skin, [(x, g.y(2, x)) for x in np.linspace(-.760, .760, 37)], .0055))
    at = lambda x, t: Vector((x, g.y(1, x) + (g.y(2, x) - g.y(1, x)) * t))
    for x0, x1 in ((.045, .590), (-.450, -.130)):
        for x in np.arange(x0, x1, .0150):
            out.append(badges.marked(2)(patch)("slot", skin, FROM_TOP, [at(x - .0033, .50), at(x + .0033, .50), at(x + .0033, .74), at(x - .0033, .74)], TIRE, .0016, .05))
    for x in (-.287, .287):
        at_, nor, _ = FROM_TOP.shoot(skin, at(x, .52))
        out += [box(at_ + Vector((0, 0, .0060)), (.016, .020, .014), RIM, .003, 1)]
    # Both wipers lie towards the right of the car.
    q = on(screen, FROM_FRONT)
    for foot, x0, x1 in ((at(.030, .30), .185, .650), (at(-.360, .30), -.230, .185)):
        blade = [(x, g.z(1, x) + .020 + .020 * (x - x0) / (x1 - x0)) for x in np.linspace(x0, x1, 7)]
        at_, nor, _ = FROM_TOP.shoot(skin, foot)
        out.append(turned([(-.004, .0150), (.022, .0140), (.027, .0110), (.029, 0)], 12, TIRE, at_, (0, -.12, 1)))
        start, end = at_ + Vector((0, -.004, .020)), q(blade[3][0], blade[3][1] + .004, .022)
        rows = []
        for t, wide, thick in ((0, .0125, .009), (.12, .0125, .009), (.45, .0085, .007), (.60, .0050, .005), (1, .0035, .004)):
            m, back = start.lerp(end, t) + Vector((0, .010 * math.sin(math.pi * t), .012 * math.sin(math.pi * t))), Vector((0, -.62, .78))
            rows.append([m + back * a * wide + Vector((0, .78, .62)) * b * thick for a, b in ((-1, -.6), (-1, .6), (-.6, 1), (.6, 1), (1, .6), (1, -.6))])
        out.append(sheet(rows, TIRE, (0, -.78, -.62)))
        out += [tube([q(x, z, .007) for x, z in blade], .0040, TIRE, 5), tube([q(x, z + .003, .015) for x, z in blade[1:6]], .0050, TIRE, 5)]
    # The bright line at the foot of the screen.
    rows = [[q(x, g.z(1, x) + h, d) for h, d in ((.0005, -.003), (.0020, .0050), (.0070, .0062), (.0115, .0045), (.0135, -.004))] for x in np.linspace(-.795, .795, 33)]
    out.append(sheet(rows, RIM, FROM_FRONT.d))
    finish(out[-1], 60)
    return out + screen_frame(screen) + rear_frame()


# --- The face ---------------------------------------------------------------------------------

def around(skin, z, xs, ys, ahead):
    """The line of the body around a corner at the height z, as it really is: from the middle to `xs` as seen from the end, then along the side at `ys`."""
    frame = FROM_FRONT if ahead > 0 else FROM_BACK
    line = [frame.shoot(skin, (x, z))[0] for x in xs] + [SIDE_R.shoot(skin, (y, z))[0] for y in ys]
    return Way([(p.x, p.y) for p in line], ahead)


NOSE_X, NOSE_Y = (0, .200, .340, .440, .540, .650, .727, .770, .800), (2.140, 2.125, 2.100, 2.050, 1.980, 1.930)
LAMP_LINE = [tuple(p) for p in rounded([(.8270, .6515, .044), (.8200, .8365, .040), (.4330, .8365, .040), (.4360, .6505, .036)], .04, 5)]
LAMPS, LAMP_R = ((.7270, .7400), (.5350, .7440)), .0690


def ribbed(at, us, z0, z1, n, material, light, look, swing=.35, depth=.00030):
    """Pressed glass over the points at(u, z, how far out): a smooth sheet, and over it upright ribs that only the car close by has. Every other line across them gets less light, which shows them where the depth alone does not."""
    ends = lambda z: (us[0], us[1](z) if callable(us[1]) else us[1])
    flat = dimmed(sheet([[at(ends(z)[0] + (ends(z)[1] - ends(z)[0]) * t, z, 0) for z in (z0, (z0 + z1) / 2, z1)] for t in np.linspace(0, 1, 9)], material, look), light * (1 - swing / 2))
    rows = [[at(ends(z)[0] + (ends(z)[1] - ends(z)[0]) * t, z, .0005 + depth * (i % 2)) for z in (z0 + .0025, z1 - .0025)] for i, t in enumerate(np.linspace(.006, .994, 2 * n + 1))]
    o = badges.marked(6)(sheet)(rows, material, look)
    finish(o, 14)
    return [flat, dimmed(o, [light * (1 if i % 2 else 1 - swing) for i in range(len(rows)) for _ in rows[0]])]


def panel(at, line, holes, material):
    """The black plate behind the bright frame, with round openings for the lamps. line: its outline, holes: (x, z, radius)."""
    from mathutils.geometry import delaunay_2d_cdt
    co, edges = [], []
    for ring in [[Vector(p) for p in resample(line, .025, True)]] + [[Vector((x + r * math.cos(a), z + r * math.sin(a))) for a in np.linspace(0, math.tau, 28, False)] for x, z, r in holes]:
        n = len(co)
        co += ring
        edges += [(n + i, n + (i + 1) % len(ring)) for i in range(len(ring))]
    v, _, f, *_ = delaunay_2d_cdt(co, edges, [], 1, 1e-6)
    f = [t for t in f if all((sum((v[i] for i in t), Vector((0, 0))) / len(t) - Vector((x, z))).length > r * .98 for x, z, r in holes)]
    o = make("panel", [at(*p) for p in v], f, material)
    if sum(p.normal.y * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def face(parts, skin):
    way = around(skin, .745, NOSE_X, NOSE_Y, 1)
    at = lambda x, z, d: way(math.copysign(way.of_x(abs(x)), x), z, d)
    line = [Vector(p) for p in LAMP_LINE]
    n = len(line)
    line = [q for i, p in enumerate(line) for q in ([p, p.lerp(line[(i + 1) % n], .33), p.lerp(line[(i + 1) % n], .67)] if (p - line[(i + 1) % n]).length > .08 else [p])]
    # One bright frame around a black panel, in which the two lamps stand in shallow cones.
    right = [frame_of(at, line, ((-.0015, -.006), (-.0010, .0020), (.0010, .0072), (.0045, .0090), (.0085, .0062), (.0108, .0004), (.0112, -.030)), CHROME)]
    plane = lambda x: at(x, .745, 0).y - .012
    flat = lambda x, z: Vector((x, plane(x), z))
    right.append(panel(flat, badges.grown([Vector(p) for p in LAMP_LINE], -.0095), [(x, z, .0830) for x, z in LAMPS], TRIM))
    for x, z in LAMPS:
        mid = Vector((x, plane(x) + .0015, z))
        right += headlamp(mid, LAMP_R)
        right.append(sheet([[Vector((x + r * math.cos(a), plane(x + r * math.cos(a)) + d, z + r * math.sin(a))) for r, d in ((.0832, 0), (.0815, -.0020), (.0745, -.0220), (.0700, -.0240))] for a in np.linspace(0, math.tau, 29)], TRIM, (0, -1, 0)))
    # The little arms of the lamps' wipers, each turning at its inner end.
    ys = lambda x, z, d: Vector((x, plane(x) + d, z))
    for x0, x1 in ((.6560, .7990), (.4720, .6180)):
        right += [turned([(-.010, .0080), (.010, .0076), (.0140, .0052), (.0150, 0)], 10, CHROME, ys(x0, .8145, .002), (0, 1, 0)), tube([ys(x0, .8145, .013), ys((x0 + x1) / 2, .8170, .018), ys(x1, .8190, .015)], .0032, CHROME, 5),
                  tube([ys(x0 + .030, .8120, .015), ys(x1, .8145, .012)], .0026, TIRE, 4)]
    # The indicator turns the corner: amber, clear, and amber again on the wing.
    low_ = around(skin, .583, NOSE_X, NOSE_Y, 1)
    u0, u1, z0, z1 = low_.of_x(.4380), low_.of_y(1.9260), .5450, .6200
    slant = .032     # its end is cut at a slant
    of = lambda u, z, d: low_(u - (slant * (z1 - z) / (z1 - z0) if u > u1 - .10 else 0) * smooth(u1 - .10, u1, u), z, d)
    edge = [Vector(p) for p in resample(rounded(box_of(u0, u1, z0, z1), .004, 2), .035, True)]
    right.append(frame_of(of, edge, ((-.0010, -.004), (-.0008, .0030), (.0008, .0060), (.0036, .0062), (.0048, .0030), (.0050, -.004)), CHROME))
    a, b, c = low_.of_x(.7350), low_.of_y(2.0330), u1 - .0045
    right += ribbed(lambda u, z, d: low_(u, z, .0016 + d), (low_.of_x(.4425), a - .0010), z0 + .0045, z1 - .0045, 54, AMBER, 1.0, (0, -1, 0)) + ribbed(lambda u, z, d: low_(u, z, .0016 + d), (a, b), z0 + .0045, z1 - .0045, 40, PRESSED, 1.0, (0, -1, 0), .30, .00012)
    right += ribbed(lambda u, z, d: of(u, z, .0024 + d), (b + .0010, c), z0 + .0045, z1 - .0045, 14, AMBER, 1.0, (-1, 0, 0))
    right.append(turned([(-.004, .0085), (.0040, .0080), (.0105, .0062), (.0120, .0040), (.0120, 0)], 10, CHROME, FROM_TOP.shoot(skin, (.7750, 2.0920))[0], (0, .25, 1)))     # the jet that washes the lamps
    right.append(sheet([[of(u, z, .0008) for z in (z0 + .003, z1 - .003)] for u in np.linspace(u0 + .003, u1 - .003, 26)], TIRE, (0, -1, 0)))
    parts += both(right)
    grille(parts)


# The radiator shell: the height of its front edge over the distance from the middle, and how its front stands: a little pointed, and leaning back towards the foot.
GABLE = Curve((0, .9650), (.0380, .9630), (.1730, .9440), (.3230, .9200), (.3330, .9160), (.3400, .9050))
LEAN_G = Curve((.500, .0245), (.650, .0150), (.800, .0080), (.900, .0010), (.930, 0), (1.0, 0))
SHELL_X = Curve((.500, .3390), (.744, .3390), (.886, .3425), (.910, .3425))
OPENING = .3300, .5250, .8860
BLADES, FIRST, PITCH = 13, .0065, .0252


def grille_y(x, z=.93):
    return 2.3210 - .0190 * min(abs(x) / .340, 1) ** 1.6 - LEAN_G(z)


def grille(parts):
    """The radiator: a chrome temple with upright blades between its sides. Seen from above it widens a little towards the bonnet."""
    out, rows = [], []
    for u in (-1, -.985, -.95, -.80, -.55, -.30, -.12, -.05, 0, .05, .12, .30, .55, .80, .95, .985, 1):
        a = abs(u)
        xf, xr = .3425 * u, .3610 * u
        zf, yf, yr = GABLE(.3400 * a), grille_y(xf), 2.2050 - .0080 * a
        zr = HOOD(2.20) - (HOOD(2.20) - CREASE[1](2.20)) * a ** 1.1 + .0055
        rows.append([Vector(p) for p in ((xr, yr - .004, zr - .020), (xr, yr, zr), ((xr + xf) / 2, (yr + yf) / 2, (zr + zf) / 2 + .0010), (xf, yf - .0065, zf), (xf, yf - .0018, zf - .0016), (xf, yf, zf - .0060), (xf, grille_y(xf, .8895), .8895), (xf, grille_y(xf, .886) - .0012, OPENING[2]), (xf, grille_y(xf, .886) - .055, OPENING[2]))])
    out.append(sheet(rows, STEEL, (0, -1, -.6)))
    for s in SIDES:
        rows = []
        for z in (.9050, .8860, .7440, .6200, .5090):
            x, yf = SHELL_X(z), grille_y(.340, z)
            back = x + .0185 * smooth(.60, .90, z) + .003
            rows.append([Vector((s * a, y, z)) for a, y in ((back, 2.190), (back, 2.197), (x + .0010, yf - .0060), (x - .0003, yf - .0016), (x - .0030, yf), (x - .0070, yf), (OPENING[0], yf - .0012), (OPENING[0], yf - .055))])
        out.append(sheet(rows, STEEL, (-s, -1, 0)))
    z0, z1 = OPENING[1:]
    out.append(sheet([[Vector((x, grille_y(x, z0) + d, z)) for d, z in ((-.055, z0), (-.0015, z0), (0, z0 - .002), (0, .5115), (-.002, .5090), (-.055, .5090))] for x in np.linspace(-.339, .339, 9)], STEEL, (0, -1, 0)))
    # Each blade has a narrow bright nose and a bright side that runs back and outwards; the side towards the middle is dark.
    for s in SIDES:
        for k in range(BLADES):
            x = FIRST + PITCH * k
            for prof, material, look in (((( .0002, -.0190), (-.0002, -.0012)), TIRE, (s, 0, 0)), (((-.0002, -.0012), (.0008, 0), (.0034, 0), (.0041, -.0012)), RIM, (-s * .3, -1, 0)), (((.0041, -.0012), (.0064, -.0062), (.0094, -.0150)), STEEL, (-s, -.5, 0))):
                out.append(badges.marked(2 if material == TIRE else 1)(sheet)([[Vector((s * (x + a), grille_y(x, z) - .0095 + d - back, z)) for a, d in prof] for z, back in ((z0 + .001, .016), (z0 + .010, .003), (.700, 0), (z1 + .001, 0))], material, look))
    out.append(badges.marked(1)(sheet)([[Vector((x, grille_y(x, z) - .046, z)) for z in (.510, .700, .892)] for x in np.linspace(-.336, .336, 5)], TIRE, (0, -1, 0)))
    out += badges.rolls(badges.Place((0, grille_y(0, .925) + .0002, .9255), (0, 1, 0)), .0700)
    parts += out + badges.spirit((0, 2.2660, .9665), .122)


# --- The tail ---------------------------------------------------------------------------------

TROUGH = [(-.2760, .5880), (.2760, .5880), (.3000, .7340), (-.3000, .7340)]


def trough(p):
    return .0050 + .0150 * smooth(.590, .735, p[1])


TAIL_LINE = [(.7880, .7180), (.6000, .7205), (.4040, .7230), (.4010, .6040), (.6000, .6015), (.8040, .5990)]


def tail(parts, skin):
    # The lamps are flat glasses in deep bright frames, which stand out of the panel at their inner ends.
    plane = lambda x: -2.7405 + .0560 * max(abs(x) - .400, -.1) + .02 * smooth(.76, .81, abs(x)) * (abs(x) - .76)
    at = lambda x, z, d: Vector((x, plane(x) - d, z))
    line = [Vector(p) for p in resample(rounded(TAIL_LINE, .009, 3), .05, True)]
    right = [frame_of(at, line, ((-.0060, -.030), (-.0010, .0010), (.0008, .0030), (.0040, .0030), (.0062, .0008), (.0066, -.004)), CHROME)]
    split, mid = .6490, .6570
    outer = lambda z: .7980 - .0160 * (z - .604) / .114
    for x0, x1, za, zb, material, light, n in ((.4080, split - .0012, .6055, .7155, TAIL, .95, 26), (split + .0012, outer, mid + .0010, .7130, AMBER, 1.0, 18), (split + .0012, outer, .6045, mid - .0010, TAIL, .95, 18)):
        right += ribbed(lambda x, z, d: at(x, z, .0008 + d), (x0, x1), za, zb, n, material, light, (0, 1, 0), .45)
    right.append(sheet([[at(x, z, -.0020) for z in (.600, .722)] for x in (.402, .60, .799)], TIRE, (0, 1, 0)))
    parts += both(right)
    # The joints of the lid.
    side = [(.7750, -2.1500), (.7720, -2.2600), (.7670, -2.4000), (.7620, -2.6000), (.7607, -2.6900), (.7604, -2.7230)]
    parts += both([gap(skin, smooth_line(side, 4), .0050, FROM_TOP), gap(skin, [(.7604, .8230), (.7600, .8130), (.7590, .7800), (.7580, .7460)], .0050, FROM_BACK)])
    q = on(skin, FROM_BACK)
    shade = [[q(x, z, .0008) for z in (.7385, .7345, .7285)] for x in np.linspace(-.784, .784, 25)]
    parts += badges.marked(2)(lambda: [dimmed(sheet(shade, PAINT, (0, 1, 0)), [(.12, .45, 1)[i % 3] for i in range(3 * len(shade))])])()
    parts.append(gap(skin, [(u, -2.1780 + .0280 * (abs(u) / .775) ** 2) for u in np.linspace(-.775, .775, 25)], .0050, FROM_TOP))
    # The number plate in its hollow, the reversing lamp behind five bright bars, and the badge that bends over the edge of the lid.
    # The plate stands level with the panel around the trough, or the paint would come through it from 16 m on.
    y0 = min(FROM_BACK.shoot(skin, (x, z))[0].y for x in (0, .2) for z in (.602, .660, .720))
    *board, text = number_plate(Vector((0, y0 - .0045, .6620)), True, TRIM, PLATE, (.520, .110), RIM, PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    p = on(skin, FROM_BACK)
    lamp = [Vector(q) for q in resample(rounded(box_of(-.1080, .1080, .4990, .5710), .006, 2), .07, True)]
    parts += [frame_of(p, lamp, ((-.0010, -.003), (-.0005, .0030), (.0012, .0040), (.0030, .0036), (.0036, -.001)), RIM), dimmed(patch("lamp", skin, FROM_BACK, rounded(box_of(-.1060, .1060, .5010, .5690), .005, 2), PRESSED, .0016, .06), .7)]
    for z in np.linspace(.5050, .5650, 5):
        h = .0024
        rows = [[p(x, z + a * h * k, d * q) for a, d in ((-1, .0060), (-1, .0118), (0, .0132), (1, .0118), (1, .0060))] for x, k, q in ((-.1400, .4, .70), (-.1370, 1, 1), (0, 1, 1), (.1370, 1, 1), (.1400, .4, .70))]
        parts.append(badges.marked(1)(sheet)(rows, RIM, (0, 1, 0)))
    parts += [box(p(x, .5350, .0035), (.0060, .0090, .0720), RIM) for x in (-.1160, .1160)]
    top_ = FROM_TOP.shoot(skin, (0, -2.7370))[0]
    parts += badges.rolls(badges.Place((0, REAR - .0012, .7930), (0, -1, 0)), .0660)
    parts.append(box(top_ + Vector((0, -.004, .0008)), (.0310, .0240, .0060), CHROME, .002, 1, rot=(.35, 0, 0)))


# --- Bumpers, and what hangs below them ----------------------------------------------------------

# Seen from above, from the side of the car to its middle; then the section: (height, how far inside), the bright upper part, the black rubber, and a bright lower edge.
BUMP_F = [(.9180, 1.930), (.9155, 1.985), (.9100, 2.075), (.9030, 2.170), (.8920, 2.215), (.8740, 2.240), (.8210, 2.258), (.7550, 2.272), (.6650, 2.289), (.5120, 2.311), (.3580, 2.330), (.1800, 2.345), (0, 2.352)]
BUMP_B = [(.9610, -1.955), (.9600, -2.094), (.9500, -2.361), (.9390, -2.566), (.9270, -2.680), (.9120, -2.728), (.8880, -2.755), (.8380, -2.770), (.7460, -2.786), (.5440, -2.806), (.2700, -2.815), (0, -2.817)]
BUMPS = {"f": (BUMP_F, [(.4850, .085), (.5060, .062), (.5060, .040), (.5020, .020), (.4920, .007), (.4815, .003), (.4785, .0035), (.4745, 0), (.4400, .0010), (.4150, .0080), (.4060, .0130), (.4040, .0150), (.3930, .0200), (.3925, .085)], (.7620, 2.0), 1.955, .55),
         "b": (BUMP_B, [(.4430, .085), (.4640, .062), (.4640, .040), (.4600, .020), (.4500, .007), (.4395, .003), (.4365, .0035), (.4325, 0), (.3950, .0010), (.3700, .0090), (.3550, .0190), (.3530, .0210), (.3420, .0260), (.3415, .085)], (.7580, -2.2), -1.990, 1.10)}
CHROME_ROWS, EDGE_ROWS = (0, 1, 2, 3, 4), (11,)


def inwards(line):
    """The same path INNER further inside, without folds in the corners."""
    s = math.copysign(1, line[-1].y)
    a = [q for q in line if abs(q.x) > .5]
    y0, y1 = min(abs(q.y) for q in a) + .10, min(abs(q.y) for q in line if abs(q.x) < .76)
    return [Vector((p.x - math.copysign(INNER * smooth(.45, .86, abs(p.x)), p.x) if p.x else p.x, p.y - s * INNER * smooth(y0, y1, abs(p.y)))) for p in line]


def bumper(name, level=None):
    """A black beam around each corner, bright above and with a fine bright edge below."""
    half, section, split, _, slant = BUMPS[name]
    s = math.copysign(1, half[-1][1])
    if level:
        half, section = [half[i] for i in ((0, 3, 5, 8, -1) if level == "far" else (0, 4, 6, -1))], [section[i] for i in ((1, 3, 6, 8, -1) if level == "far" else (1, 6, -1))]
        line = [Vector(p) for p in mirror_x(half)]
        return [wrap(line, section, TIRE, True, {k: RIM for k in ((0, 1) if level == "far" else (0,))}, inwards(line))]
    line = [Vector(p) for p in mirror_x([tuple(p) for p in smooth_line(half, 3)])]
    inner = inwards(line)
    o = wrap(line, section, TIRE, True, {**{k: CHROME for k in CHROME_ROWS}, **{k: RIM for k in EDGE_ROWS}}, inner)
    finish(o, 40)
    top_z = section[1][0]
    for v in o.data.vertices:         # both ends are cut at a slant
        v.co.y += s * (top_z - v.co.z) * slant * smooth(abs(half[0][1]) + .14, abs(half[0][1]), abs(v.co.y))
    # The joints beside the pieces that go around the corners.
    out = [o]
    for x in (split[0], -split[0]):
        i = min(range(len(line) - 1), key=lambda k: abs((line[k].x + line[k + 1].x) / 2 - x) + (9 if abs(line[k].y) < 2.2 else 0))
        t = (line[i + 1] - line[i]).normalized() * .0014
        m, q = (line[i] + line[i + 1]) / 2, (inner[i] - line[i] + inner[i + 1] - line[i + 1]) / 2 / INNER
        out.append(sheet([[Vector((m.x + e * t.x + q.x * (d - .0008), m.y + e * t.y + q.y * (d - .0008), z)) for z, d in section[6:11]] for e in (-1, 1)], INK, (0, -s, 0)))
    return out


LEDGE_F = [(.8640, 1.945), (.8520, 2.035), (.8420, 2.115), (.8300, 2.155), (.8080, 2.178), (.7700, 2.192), (.7000, 2.203), (.6180, 2.211), (.4620, 2.226), (.3000, 2.236), (0, 2.242)]
LEDGE_B = [(.9140, -1.965), (.9120, -2.080), (.9010, -2.294), (.8820, -2.492), (.8700, -2.620), (.8600, -2.662), (.8390, -2.688), (.7660, -2.704), (.6610, -2.714), (.4390, -2.727), (0, -2.735)]


def ledges():
    """The painted ledge between body and bumper."""
    out = []
    for half, z, ahead in ((LEDGE_F, .5060, 1), (LEDGE_B, .4600, -1)):
        line = [Vector(p) for p in mirror_x([tuple(p) for p in smooth_line(half, 3)])]
        o = wrap(line, [(z + .0230, .040), (z + .0200, .0240), (z + .0130, .0100), (z + .0110, .0030), (z + .0080, 0), (z + .0020, 0), (z - .0010, .0040), (z - .0030, .040)], PAINT, True, None, inwards(line))
        finish(o, 40)
        out.append(o)
    return out


APRON_F = [(0, 2.2650, .2540), (.350, 2.2560, .2540), (.560, 2.2300, .2550), (.690, 2.1850, .2580), (.7300, 2.1500, .2700), (.7600, 2.1000, .3050), (.7900, 2.0400, .3500), (.8050, 1.9900, .3800)]
APRON_B = [(0, -2.6600, .2620), (.300, -2.6550, .2600), (.560, -2.6400, .2600), (.700, -2.6150, .2700), (.780, -2.5600, .2900), (.830, -2.4800, .3250), (.850, -2.4000, .3350)]


def aprons(parts):
    """The black sheets below both bumpers, the driving lamps under their covers, and the plate."""
    for line, s, high in ((APRON_F, 1, .3960), (APRON_B, -1, .3470)):
        curve = [Curve(*[(p[0], p[i]) for p in line]) for i in (1, 2)]
        rows = []
        for x_ in np.linspace(-line[-1][0], line[-1][0], 33):
            y, foot = (c(abs(x_)) for c in curve)
            wide = max(high - foot, .008)
            rows.append([Vector((x_, y + s * d, z)) for z, d in ((high, .010), (foot + wide * .55, 0), (foot + wide * .16, -.008), (foot + .003, -.022), (foot, -.034), (foot + .003, -.120))])
        o = sheet(rows, TIRE, (0, -s, .1))
        finish(o, 35)
        parts.append(o)
    *board, text = number_plate(Vector((0, 2.3180, .3320)), False, TRIM, PLATE, (.520, .110), RIM, PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    cover = rounded([(.3940, .3110, .045), (.4190, .2600, .020), (.5530, .2600, .020), (.5790, .3110, .045), (.5530, .3620, .020), (.4190, .3620, .020)], .02, 3)
    flat = lambda x_, z, d: Vector((x_, 2.2950 - .28 * (x_ - .486) + d, z))
    right = [frame_of(flat, [Vector(p) for p in cover], ((0, -.0140), (0, -.0020), (.0010, 0), (.0034, 0), (.0042, -.0020)), RIM), frame_of(flat, [Vector(p) for p in badges.grown(cover, -.0010)], ((-.0080, -.060), (-.0060, -.045), (.0010, -.0120), (.0020, -.0080)), TRIM), frame_of(flat, [Vector(p) for p in badges.grown(cover, -.0042)], ((0, -.004), (0, .0060), (.0040, .0100), (.0120, .0110)), TRIM)]
    right.append(make("cover", [flat(*p, .0110) for p in badges.grown(cover, -.0162)], [list(range(len(cover)))], TRIM))
    if right[-1].data.polygons[0].normal.y < 0:
        right[-1].data.flip_normals()
    parts += both(right) + both([make("back", [flat(*p, -.050) for p in cover], [list(range(len(cover)))], TIRE)])
    for x_ in (.5400, -.4330):     # the maker's name reads the same way on both
        k = math.copysign(1, x_)
        parts += badges.marked(2)(lambda: [badges.word(badges.Place((x_, flat(abs(x_), 0, .0112).y, .3010), (k * .28, 1, 0)), "LUCAS", .0090, PLATE, .034, 0, .0006, bold=.03)])()
    # Two red fog lamps, the pipes, and what one sees of the car's underside.
    right = [box((.4850, -2.7350, .2780), (.1420, .0400, .0700), TIRE, .006, 1), box((.4850, -2.7560, .2780), (.1350, .0120, .0640), RED, .005, 2)]
    for e in (-1, 1):
        right.append(badges.marked(2)(turned)([(0, .0040), (.0012, .0034), (.0016, 0)], 8, RIM, (.4850 + e * .0600, -2.7618, .2780), (0, -1, 0)))
    a, b, c = Vector((.6400, -2.260, .290)), Vector((.6750, -2.480, .300)), Vector((.6890, -2.7560, .2620))
    out = (c - b).normalized()
    right += badges.marked(1)(lambda: [tube([a, b, c - out * .055], .0290, STEEL, 10), turned([(-.060, .0286), (-.056, .0296), (-.004, .0298), (0, .0298), (.0010, .0284), (0, .0266), (-.010, .0264)], 16, RIM, c, out), turned([(-.008, .0266), (-.050, .0266), (-.050, 0)], 14, TIRE, c, out)])()
    right.append(box((.4850, -2.690, .3200), (.030, .080, .020), TIRE))
    parts += both(right) + [box((0, -2.22, .315), (1.02, .68, .13), TIRE, .03, 1), box((0, 1.76, .290), (.88, .62, .10), TIRE, .03, 1), box((0, 2.06, .320), (1.10, .26, .09), TIRE, .02, 1)]


# --- Wheel and cabin ----------------------------------------------------------------------------

def wheel():
    """A deep satin rim, a dark gap, and a domed cover of brushed steel whose rolled edge stands proud; in its middle a black disc in a bright ring."""
    tire = [(.0880, .2215, TIRE), (.0935, .2265, TIRE), (.0985, .2450, TIRE), (.1005, .2660, TIRE), (.0995, .2900, TIRE), (.0910, .3130, TIRE), (.0770, .3310, TIRE), (.0610, .3405, TIRE), (.0330, RADIUS, TIRE), (.0285, .3380, TIRE), (.0240, RADIUS, TIRE), (-.0620, .3405, TIRE), (-.0800, .2070, TIRE)]
    cover = [(.0975, .0500, BLACK), (.1015, .0535, CHROME), (.1008, .0590, CHROME), (.0948, .0672, CHROME), (.0885, .0990, RIM), (.0808, .1310, RIM), (.0822, .1345, CHROME), (.0808, .1382, CHROME), (.0755, .1398, CHROME), (.0480, .1400, RIM), (.0300, .1440, TIRE), (.0280, .1680, TIRE)]
    rim_ = [(.0310, .1735, RIM), (.0705, .1835, RIM), (.0780, .1910, CHROME), (.0790, .1990, CHROME), (.0755, .2070, CHROME), (.0720, .2078, TIRE)]
    parts = [spin([(.0975, 0, None), *cover, *rim_, *tire], 24), spin([(-.070, .219, None), (-.064, 0, TIRE)], 10)]   # closes the inner side: one looks at it from behind and from below
    parts += badges.rolls_hub(badges.Place((.0976, 0, 0), (1, 0, 0)), .0500)
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def linings(hull):
    """Leather on the doors and beside the rear seats, with a strip of walnut below the windows."""
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new()
    bm.from_mesh(hull.data)
    tree, out = BVHTree.FromBMesh(bm), []
    bm.free()
    wall = lambda y, z, d: Vector((tree.ray_cast(Vector((.35, y, z)), Vector((1, 0, 0)))[0].x - d, y, z))
    for y0, y1 in ((.500, -.575), (-.640, -1.000)):
        ys = np.linspace(y0, y1, 7)
        for z0, z1, material, d in ((.400, .800, CREAM, .012), (.802, .846, WALNUT, .017), (.848, .905, CREAM, .014)):
            rows = [[wall(y, z0, 0), wall(y, z0, d), wall(y, (z0 + z1) / 2, d), wall(y, z1, d), wall(y, z1, 0)] for y in ys]
            o = sheet(rows, material, (1, 0, 0))
            finish(o, 30)
            out.append(o)
        if y0 > 0:
            out.append(box(wall(-.05, .660, .035), (.050, .420, .050), CREAM, .018, 2))
    return both(out)


def interior(parts):
    """Pale leather with high backs, two seats behind that are shaped like those in front, a two-spoke wheel, and a broad band of walnut under a padded hood."""
    new, face_ = [], .385
    seats(new, SEAT_AT, 5, -.250)
    for o in new[-3:]:     # the gear lever on the floor of the other cars
        bpy.data.objects.remove(o)
    del new[-3:]
    leather = mat(SEAT), mat(CREAM)
    for o in new:
        for i, m in enumerate(o.data.materials):
            if m == leather[0]:
                o.data.materials[i] = leather[1]
    steering(new, SEAT_AT, [math.pi * 7 / 6, math.pi * 11 / 6])
    new += [box((0, face_ + .150, .9060), (1.440, .380, .052), CABIN, .024, 2), box((0, face_ + .070, .8180), (1.420, .150, .1300), WALNUT, .010, 1), box((0, face_ + .055, .7330), (1.440, .190, .0600), CABIN, .026, 1), box((0, face_ + .010, .6350), (.400, .190, .1700), CABIN, .024, 1),
            box((.060, face_ - .008, .8200), (.340, .012, .1100), TRIM, .003, 1), box((-.590, face_ - .008, .8200), (.150, .012, .1050), TRIM, .003, 1), box((0, -.120, .4050), (.190, .820, .0900), CREAM, .016, 2), box((0, .120, .4530), (.120, .200, .0100), RIM, .003, 1),
            box((0, -.32, .280), (1.400, 2.1, .02), CABIN), box((0, -1.640, .8800), (1.300, .460, .024), CREAM, .008, 1), box((0, -1.130, .6700), (.210, .160, .3600), CREAM, .040, 2)]
    for x_, z, r in ((-.425, .8250, .048), (-.300, .8420, .030), (-.225, .8420, .030), (.005, .8350, .024), (.170, .8350, .024), (.300, .8250, .036)):
        new += [turned([(0, r + .004), (.005, r + .003), (.006, r - .003), (.001, r - .006)], 12, RIM, (x_, face_ - .013, z), (0, -1, 0)), turned([(.0015, r - .004), (.0015, 0)], 12, TRIM, (x_, face_ - .013, z), (0, -1, 0))]
    CAR.beside_wheels(new, wider(ARCH_B))
    new += linings(parts[0])
    parts += new + looking_glass(.235, 1.255, (0, 1.350))


# --- The light versions -------------------------------------------------------------------------

ROUGH_F = [(1.893, .225), (1.886, .510), (1.800, .660), (1.660, .728), (1.571, .738), (1.440, .728), (1.290, .690), (1.170, .590), (1.100, .440), (1.084, .225)]
ROUGH_B = [(-1.075, .225), (-1.105, .400), (-1.190, .530), (-1.310, .620), (-1.440, .645), (-1.559, .647), (-1.690, .635), (-1.820, .585), (-1.900, .490), (-1.930, .225)]


def traffic(level):
    far = level == "far"
    stations = [REAR, -2.70, -2.45, -2.06, -1.96, -1.45, -1.10, -.30, .06, 1.08, 2.00, 2.17, FRONT] if far else [REAR, -2.66, -2.02, -1.92, -1.42, -1.05, .06, 1.08, 1.94, 2.15, FRONT]
    k, arches = 3 if far else 6, [ROUGH_F, ROUGH_B] if far else [a[:1] + a[2:3] + a[4:5] + a[6:7] + a[8:] for a in (ROUGH_F, ROUGH_B)]
    arches = [[p for p in a[:-1] for _ in range(k)] + a[-1:] for a in arches]
    glass = [[(.580, .985), (.185, 1.270), (.110, 1.318), (-.030, 1.334), (-.622, 1.330), (-.590, .960)], [(-.638, .960), (-.676, 1.328), (-.950, 1.306), (-1.090, 1.272), (-1.500, .950)]]
    rear = mirror_x([(0, 1.304), (.594, 1.2895), (.645, 1.2400), (.747, 1.0000), (0, .9985)])
    keep, COACH.valley = COACH.valley, True     # the sills are painted below, along their slope
    parts, hull = light(COACH, level, stations, arches, glass, ((FROM_FRONT, CAR.screen), (FROM_BACK, rear)), CAR.inner + .01, .330)
    COACH.valley = keep
    blacken(hull, lambda c, n, z: abs(c.x) > .5 and c.z < SILL(c.y) and z < .420, TIRE)
    parts += [decal(hull, FROM_BACK, box_of(-.265, .265, .605, .719), TRIM, .008), decal(hull, FROM_BACK, box_of(-.134, .134, .502, .568), PRESSED, .007)]
    lamp = [(.4080, .7160), (.4080, .6060), (.7960, .6060), (.7820, .7120)]
    right = [decal(hull, FROM_FRONT, box_of(.443, .814, .660, .827), TRIM, .005), decal(hull, FROM_FRONT, box_of(.445, .734, .549, .616), AMBER, .006), decal(hull, FROM_FRONT, box_of(.737, .815, .549, .616), PRESSED, .006), decal(hull, SIDE_R, box_of(1.945, 2.030, .549, .616), AMBER, .006),
             dimmed(decal(hull, FROM_BACK, lamp, TAIL, .006), .42), dimmed(decal(hull, FROM_BACK, [(.651, .713), (.651, .659), (.789, .659), (.782, .713)], AMBER, .009), .70)]
    for x, z in LAMPS:
        right.append(turned([(0, LAMP_R), (.010, 0)], 9 if far else 6, LAMP, (x, FRONT - BOW_F(x) + .010, z), (.10, 1, 0)))
    if far:
        frame = [(x, z) for x, z in LAMP_LINE[::2]]
        right += [decal(hull, SIDE_R, [(1.080, .378), (-1.100, .346), (-1.100, .361), (1.080, .393)], RIM, .007), decal(hull, SIDE_R, [(.600, .958), (-1.560, .905), (-1.560, .924), (.600, .977)], RIM, .009), bar((-.605, .955), (-.650, 1.338), .046, RIM, (-.004, .010)), box((.915, .405, 1.029), (.128, .085, .096), CHROME)]
        right.append(sheet([[Vector((p[0], FRONT - BOW_F(p[0]) + .008, p[1])), Vector((.629 + (p[0] - .629) * .95, FRONT - BOW_F(p[0]) + .009, .744 + (p[1] - .744) * .89))] for p in frame + frame[:1]], RIM, (0, -1, 0)))
    parts += both(right)
    # The radiator as a block with a black front and some bright bars.
    outline = [(.341, .509), (.341, .906), (.323, .920), (0, .965), (-.323, .920), (-.341, .906), (-.341, .509)]
    front = [Vector((x, grille_y(x, z), z)) for x, z in outline]
    back = [Vector((x * 1.055, 2.200, z - .004 * (abs(x) < .3))) for x, z in outline]
    n = len(front)
    parts.append(solid(make("shell", front + back, [[0, 1, 2, 3], [0, 3, 6], [3, 4, 5, 6], *[[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]], CHROME)))
    quad = lambda a, b, z0, z1, d, material: sheet([[Vector((x, grille_y(x, z) + d, z)) for z in (z0, z1)] for x in (a, b)], material, (0, -1, 0))
    parts += [quad(-.328, 0, .527, .884, .004, TIRE), quad(0, .328, .527, .884, .004, TIRE)]
    count_ = 13 if far else 7
    for i in range(count_):
        x, h = -.328 + .656 * (i + .5) / count_, .0085 if far else .015
        parts.append(quad(x - h, x + h, .530, .882, .008, RIM))
    if far:
        parts.append(sheet([[Vector((r * math.cos(a), 2.266 + r * math.sin(a) + dy, z)) for a in np.linspace(0, math.tau, 6)] for r, z, dy in ((.022, .962, 0), (.010, .984, 0), (.007, 1.010, 0), (.009, 1.046, .012), (.004, 1.054, .030))], CHROME, (0, -1, 0)))
        for s in SIDES:
            for look in ((-s, 0, 0), (s, 0, 0)):
                parts.append(sheet([[Vector((0, 2.278, 1.040)), Vector((s * .029, 2.240, 1.084))], [Vector((0, 2.262, 1.026)), Vector((s * .020, 2.240, 1.056))]], CHROME, look))
    else:
        parts.append(sheet([[Vector((r * math.cos(a), 2.266 + r * math.sin(a), z)) for a in np.linspace(0, math.tau, 4)] for r, z in ((.016, .962), (.008, 1.075))], CHROME, (0, -1, 0)))
    for name in BUMPS:
        parts += bumper(name, level)
    return [o for o in parts if o] + [box((0, 2.318, .332), (.52, .012, .110), TRIM), box((0, 2.160, .325), (1.38, .10, .15), TIRE)]


def least(p):
    """The least sky at a point. The pale cabin has more light than its small corners would get, and points of the flank that lie half under the lip of an arch drew dark patches beside it."""
    x = abs(p.x)
    if x < .70 and -1.55 < p.y < .30 and .33 < p.z < 1.30:
        return .62
    if x < .845 and -1.05 < p.y < .55 and .38 < p.z < .92:     # the inner side of the doors
        return .55
    if x > .840 and .42 < p.y < .51 and .950 < p.z < 1.02:
        return .55
    if x > .800 and .38 < p.z < .86:
        for path, opening in ((ARCH_F, OPEN_F), (ARCH_B, OPEN_B)):
            if min((q[0] - p.y) ** 2 + (q[1] - p.z) ** 2 for q in opening) < .10 ** 2 and not within((p.y, p.z), opening):
                h = min(1, p.z / 1.2)
                return .5 + (h * math.sqrt(1 - h * h) + math.asin(h)) / math.pi     # what an upright wall sees that has nothing but the road before it
    return 0


def within(p, line):
    """Whether a point lies inside an outline (y, z)."""
    odd = False
    for a, b in zip(line, line[1:] + line[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]):
            odd = not odd
    return odd


OPEN_F, OPEN_B = ([tuple(p) for p in wider(path, .010)] for path in (ARCH_F, ARCH_B))


def build():
    parts, panes = [], []
    skin, screen = shell(parts, panes)
    parts += sides(skin) + lid(skin, screen)
    face(parts, skin)
    tail(parts, skin)
    for name in BUMPS:
        parts += bumper(name)
    parts += ledges()
    aprons(parts)
    interior(parts)
    return done([o for o in parts if o], panes, wheel())


if __name__ == "__main__":
    run(Spec("camargue", AXLE, RADIUS, .235, TRACK, .207, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False,
             bright=least), build)
