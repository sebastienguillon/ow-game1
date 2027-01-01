"""The 1967 hardtop in Le Marginal (1983), French registration 9 TL 75.

The underlying body follows the eight-photo hardtop survey. The garage departure
and the canal chase give the new wings, wheel openings, front and rear panels.
See Record mustang_marginal.md in the Ford Mustang (1967) research folder.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from classic_wheels import spin, vents
from family import *

AXLE = 1.3715
TRACK, RADIUS = (.816, .830), .338
FRONT, REAR = 2.310, -2.265
SEAT_AT = (.380, -.320, .395)

# Heights along the middle: roof, rear deck, and long bonnet.
ROOF = Curve((-1.25, 1.180), (-1.15, 1.245), (-1.06, 1.268), (-.92, 1.286), (-.74, 1.300),
             (-.52, 1.308), (-.30, 1.312), (-.10, 1.312), (.04, 1.308), (.10, 1.300), (.20, 1.275), (.70, .950))
BOOT = Curve((REAR, .854), (-2.21, .860), (-2.05, .872), (-1.80, .889), (-1.60, .913),
             (-1.45, .930), (-1.34, .942), (-1.20, .948))
BOOT_Z = Curve((REAR, .850), (-2.20, .854), (-2.05, .864), (-1.80, .884), (-1.60, .900),
               (-1.45, .920), (-1.34, .932), (-1.20, .938))
BOOT_X = Curve((REAR, .650), (-2.00, .655), (-1.75, .664), (-1.50, .672), (-1.30, .676))
HOOD = Curve((.50, .960), (.62, .955), (.85, .942), (1.10, .926), (1.35, .908), (1.60, .888),
             (1.85, .864), (2.05, .842), (2.18, .824), (2.26, .812), (FRONT, .802))
WING = Curve((.50, .935), (.70, .928), (.95, .918), (1.25, .902), (1.55, .882), (1.80, .860),
             (2.02, .838), (2.16, .820), (2.24, .806), (FRONT, .794))
JOINT_X = Curve((.55, .690), (.90, .682), (1.30, .672), (1.70, .656), (2.05, .636), (FRONT, .616))
RIDGE_X = Curve((.55, .360), (1.00, .340), (1.45, .318), (1.90, .295), (FRONT, .275))

# Body half-width along the length (measured from solved cameras: max flank 0.865 m, full rounded fender corners around headlamps).
WIDTH = Curve((REAR, .801), (-2.22, .823), (-2.18, .835), (-2.12, .842), (-2.02, .848), (-1.85, .858),
              (-1.60, .864), (-1.20, .865), (-.60, .862), (0.0, .858), (.60, .856), (1.05, .858),
              (1.40, .858), (1.70, .856), (1.92, .852), (2.06, .848), (2.16, .842), (2.23, .830),
              (2.27, .810), (2.295, .785), (FRONT, .756))
# Cross-section tumblehome & lower tuck-under across height z.
INWARD = Curve((.22, .110), (.26, .082), (.30, .056), (.35, .034), (.42, .016), (.50, .005),
               (.56, .000), (.64, .004), (.72, .014), (.78, .024), (.83, .038), (.88, .054),
               (.92, .072), (.98, .106), (1.08, .152), (1.18, .195), (1.26, .232), (1.36, .285))
CREASE = Curve((REAR, .851), (-2.15, .858), (-1.90, .874), (-1.50, .894), (-1.10, .902),
               (-.60, .892), (.00, .886), (.55, .895), (1.00, .888), (1.45, .870),
               (1.85, .844), (2.12, .818), (FRONT, .795))
BELT = Curve((-1.50, .930), (-1.20, .932), (-.97, .956), (-.855, .945), (-.72, .921), (-.55, .916), (.00, .918), (.45, .926), (.60, .932))
BOTTOM = Curve((REAR, .348), (-2.05, .332), (-1.80, .308), (-1.65, .286), (-1.55, .244),
               (-.95, .242), (.00, .240), (.95, .242), (1.55, .248), (1.72, .282), (1.95, .295), (FRONT, .288))

# Shark-nose front lean: top brow overhangs forward over the recessed grille and headlamps, tucking back below bumper.
LEAN_F = Curve((.25, .175), (.29, .155), (.35, .118), (.42, .086), (.48, .062), (.54, .052),
               (.60, .048), (.68, .034), (.74, .016), (.775, .004), (.805, 0.0), (.90, 0.0))
BOW_F = Curve((0.0, 0.0), (.25, .003), (.45, .014), (.58, .030), (.68, .054), (.76, .088), (.82, .135), (.88, .200))

# The tail is rolled under the plate. The upper and lower ledges stand
# proud of the lamp panel, whose recess is cut after the skin is made.
LEAN_B = Curve((.27, .188), (.32, .144), (.36, .092), (.40, .058), (.47, .028), (.505, .009),
               (.520, .004), (.535, .014), (.60, .022), (.72, .022), (.790, .014), (.85, 0))
BOW_B = Curve((0, 0), (.35, .002), (.60, .007), (.715, .016), (.77, .035), (.83, .080))


class Screen(Windscreen):
    """Keeps the A-pillar straight beside the windscreen while blending cleanly into the door below."""

    def flank(self, x, y):
        straight, (_, _, zh, _, _), (_, _, zf, _, _) = super().flank(x, y), *self.lines[:2]
        if straight is x:
            return x
        z0 = zh + (zf - zh) * min(max((y - self.head) / (self.foot - self.head), 0), 1)
        return lambda z: x(z) + (straight(z) - x(z)) * smooth(z0 - .14, z0 - .03, z)


SCREEN = Screen((.600, .088, 1.276, .055, .030), (.725, .448, .930, .095, .036),
                (.710, .595, .070), ((.748, .928), (.635, 1.278)), .024, (.028, .040), curl=.25, reach=1.06)


def pulled(s):
    return smooth(1.82, FRONT, s)


def nosing(s):
    return smooth(1.50, FRONT, s)


def aft(s):
    return smooth(-1.75, REAR, s)


def leaning(s):
    return smooth(-1.95, REAR, s)


TRUE = {}


def at_true(s):
    if s not in TRUE:
        TRUE[s] = s
        if s < -1.75 or s > 1.50:
            a, b = (s - .22, s) if s > 0 else (s, s + .22)
            for _ in range(36):
                y = (a + b) / 2
                x = WIDTH(y) - .01
                a, b = (y, b) if y + nosing(s) * BOW_F(x) + pulled(s) * .018 - aft(s) * BOW_B(x) < s else (a, y)
            TRUE[s] = a
    return TRUE[s]


def upper(s):
    return s - (SCREEN.swept(.72, s) if -.15 < s < 1.15 else 0)


def low(s):
    return BOTTOM(at_true(s))


def on_wing(s):
    return smooth(.55, .78, upper(s))


def on_boot(s):
    return smooth(-1.32, -1.52, s)


def crest(s):
    y, f, b = upper(s), on_wing(s), on_boot(s)
    t = at_true(s)
    z = BELT(y)
    p = Vector((WIDTH(t) - INWARD(z), z))
    limit = WIDTH(t) - .026
    if f:
        wf = WING(max(y, .55))
        p = p.lerp(Vector((min(JOINT_X(max(y, .55)) + .075, limit), wf - .004)), f)
    if b:
        p = p.lerp(Vector((min(BOOT_X(s) + .095, limit), BOOT_Z(s) + .018)), b)
    return p


def crease(s):
    return min(CREASE(at_true(s)), crest(s).y - .010)


# The light catches the rolled edge above the door hollow. Along the
# door the metal returns nearly flat at the front and deepens aft.
def side_x(s, z):
    y = at_true(s)
    waist = smooth(-1.04, -.77, y) * smooth(.94, .55, y)
    cove = waist * smooth(.445, .475, z) * smooth(.754, .730, z)
    depth = .012 + .027 * smooth(.45, -.60, y)
    return WIDTH(y) - INWARD(z) - cove * depth + .020 * waist * smooth(.725, .754, z) * smooth(.82, .765, z)


def level_at(z, n=1, sharp=False, below=.036, fine=False):
    h = lambda s: min(max(z, low(s) + .012 + (z - .240) * .20), crease(s) - below)
    return Line(h, lambda s: side_x(s, h(s)), n, sharp, fine=fine)


def share(t, d, fine=False):
    def x(s):
        a, c, k = side_x(s, crease(s)), crest(s), max(on_wing(s), on_boot(s))
        z = crease(s) + (c.y - crease(s)) * t
        return side_x(s, z) * (1 - k) + (a + (c.x - a) * d) * k
    return Line(lambda s: crease(s) + (crest(s).y - crease(s)) * t, x, 1, fine=fine)


def up(z, n=2, fine=False):
    def x(s):
        k, c = max(on_wing(s), on_boot(s)), crest(s)
        return (WIDTH(at_true(s)) - INWARD(z)) * (1 - k) + (c.x - .24 * (z - c.y)) * k
    return Line(lambda s: z, x, n, fine=fine)


# --- Top surface (roof, recessed notchback backlight, long bonnet, short rear deck) ----------

def bonnet(x, y):
    a = abs(x)
    h, w, jx, rx = HOOD(y), WING(y), JOINT_X(max(y, .55)), RIDGE_X(max(y, .55))
    if a >= jx:
        d = min(a - jx, .14)
        return w - .08 * d - 1.4 * d * d
    # Classic 1967 Mustang hood: subtle centre crown + two longitudinal raised ridges tapering toward nose
    crown = h - .012 * (a / jx) ** 2
    ridge = .011 * math.exp(-((a - rx) / .055) ** 2) * smooth(.65, .95, y) * (1 - smooth(2.15, FRONT, y))
    outer = w + (h - .010 - w) * (1 - smooth(rx + .05, jx, a))
    return crown * (1 - smooth(rx + .02, jx, a)) + outer * smooth(rx + .02, jx, a) + ridge


def rear_foot(a):
    q = min(a / .660, 1.15)
    return -1.410 + .065 * q * q, .946 - .018 * q * q


def rear_head(a):
    q = min(a / .580, 1.25)
    return -1.075 + .075 * q * q, 1.266 - .030 * q * q


def backlight_z(a, y):
    (y0, z0), (y1, z1) = rear_foot(a), rear_head(a)
    return z1 - (z1 - z0) * (y1 - y) / (y1 - y0) if y > y0 else z0 - .45 * (y0 - y)


def deck(x, y):
    a = min(abs(x), .84)
    bx, bz, b0 = BOOT_X(y), BOOT_Z(y), BOOT(y)
    if a > bx:
        # Rear quarter fender shoulders stand slightly proud of the trunk lid, especially near the concave tail
        lift = .022 * smooth(-1.55, REAR, y)
        return bz + lift * smooth(bx, bx + .08, a) - .012 * max(a - bx - .09, 0)
    return b0 + (bz - b0) * (a / bx) ** 1.8


def highest(a, b, r=.010):
    d = max(r - abs(a - b), 0) / r
    return max(a, b) + d * d * r * .25


def top(x, s):
    if s > .50:
        return bonnet(x, s)
    a = min(abs(x), .82)
    lid = deck(a, s) if s < -1.10 else 0.0
    if s < -1.58:
        return lid
    q = min(a / .600, 1.25)
    roof = ROOF(s - .070 * smooth(-.75, -1.08, s) * q * q) - .065 * a * a - .26 * a ** 6
    if s < -.92:
        glass, head = backlight_z(a, s), rear_head(a)[0]
        k = smooth(head + .065, head - .015, s)
        surf = roof * (1 - k) + glass * k if s > head - .015 else glass
        return highest(surf, lid)
    return roof


CORNER_W = Curve((REAR, .012), (-2.15, .018), (-1.55, .024), (-1.20, .036), (-.90, .048),
                 (.18, .048), (.52, .032), (.80, .020), (1.70, .018), (2.15, .014), (FRONT, .009))
CORNER_H = Curve((REAR, .010), (-2.15, .014), (-1.55, .016), (-1.20, .026), (-.90, .034),
                 (.18, .034), (.52, .022), (.80, .014), (1.70, .012), (2.15, .010), (FRONT, .007))


def corner(s):
    return CORNER_W(s), CORNER_H(s)


def warp(x, y, z):
    a = abs(x)
    if y > 1.50:
        # Extra brow overhang above headlamp pockets on the outer face
        y = y - nosing(y) * BOW_F(a) - pulled(y) * LEAN_F(z)
    elif y < -1.75:
        y = y + aft(y) * BOW_B(a) + leaning(y) * LEAN_B(z)
    return x, y, z


def across(s):
    if -1.45 < s < .52:
        return [0, .04, .10, .18, .28, .40, .54, .68, .82, 1]
    if s < 0:
        return [0, .03, .08, .15, .24, .36, .50, .66, .82, 1]
    return [0, .04, .10, .18, .28, .40, .52, .64, .78, 1]


LINES = [
    Line(low, lambda s: side_x(s, low(s)), 1),
    Line(lambda s: low(s) + .012, lambda s: side_x(s, low(s) + .012), 1, fine=True),
    level_at(.310, 1), level_at(.360, 1), level_at(.440), level_at(.453, sharp=True), level_at(.474),
    level_at(.540, 1), level_at(.600, 1), level_at(.660, 1), level_at(.725),
    level_at(.752, sharp=True, below=.030), level_at(.767, below=.024), level_at(.800, 1, fine=True, below=.012),
    Line(crease, lambda s: side_x(s, crease(s)), 1),
    share(.25, .14, True), share(.55, .36), share(.82, .68, True),
    Line(lambda s: crest(s).y, lambda s: crest(s).x, 1, True),
    up(.968, 1), up(1.02, 2, True), up(1.12), up(1.22, 1), up(1.29, 1, True), up(1.38, 1),
]

STATIONS = [
    REAR, -2.222, -2.205, -2.180, -2.140, -2.085, -2.010, -1.910, -1.800, -1.680, -1.560,
    -1.460, -1.390, -1.320, -1.240, -1.160, -1.080, -1.000, -.965, -.900, -.820, -.735, -.670, -.560,
    -.400, -.220, -.040, .060,
    *np.linspace(.72, 1.50, 8), *np.linspace(1.62, 2.04, 6),
    2.120, 2.185, 2.235, 2.270, 2.292, 2.304, FRONT,
]

COACH = Coach(STATIONS, LINES, top, corner, across, warp, .009, .008, screen=SCREEN)
COACH.valley = "flat"
COACH.cols = {None: ([.18, .36, .54, .70, .82, .91, .96, 1], [.16, .32, .48, .62, .74, .84, .92, .97, 1]), "far": (0, 1), "tiny": (0, 1)}

# Both arch lips run out into the sill. The front opening ends high
# at the apron, the rear one sweeps back up under the tail.
ARCH_F = smooth_line([
    (1.945, .323), (1.881, .348), (1.835, .418), (1.770, .550), (1.682, .656),
    (1.544, .732), (1.372, .758), (1.226, .736), (1.096, .676), (.999, .578),
    (.931, .441), (.861, .311), (.798, .243),
], 3)
ARCH_B = smooth_line([
    (-.815, .244), (-.893, .309), (-.965, .444), (-1.032, .576), (-1.118, .671),
    (-1.234, .731), (-1.372, .750), (-1.518, .730), (-1.649, .666), (-1.746, .559),
    (-1.828, .416), (-1.905, .335), (-1.971, .324),
], 3)

SIDE_WIN = [
    (.396, .937, .014), (.068, 1.218, .040), (-.080, 1.246, .050), (-.528, 1.242),
    (-.757, 1.225, .044), (-.993, .963, .018), (-.710, .935), (-.150, .931),
]
BACKLIGHT = mirror_x([
    (0.0, 1.254, .5), (.300, 1.246, .5), (.568, 1.220, .022),
    (.646, .966, .022), (.340, .976, .5), (0.0, .980, .5),
])


def wider(path, d=.014):
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


CAR = Family(
    COACH, (wider(ARCH_F), wider(ARCH_B)), [SIDE_WIN],
    SCREEN.outline(), BACKLIGHT, (-1.450, .580, .330, (-.980, .640)),
    .48, None, (.014, .022, .021), (None, None, None),
    .010, .04, lips=(None, None),
    rubber=(SATIN, SATIN), under=-.95, bowed=True,
)


def front_at(x, z, d=0.0):
    a = abs(x)
    return Vector((x, FRONT - BOW_F(a) - LEAN_F(z) + d, z))


# Nose of 9 TL 75. In the canal tracking shot the two driving lamps almost
# touch the ends of the grille. Its bars run vertically, with no centre badge.
GRILLE = mirror_x([(0, .772, .45), (.546, .765, .025), (.530, .544, .037), (0, .540, .45)])
CHIN = mirror_x([(0, .465), (.281, .465, .009), (.266, .356, .047), (0, .352)])
LIGHTS = [(.702, .656, .086), (.405, .656, .092), (.600, .559, .035)]


def nose_cuts(skin):
    cuts = [pocket(skin, FROM_FRONT, rounded(GRILLE, .018), .152, TIRE, .055),
            pocket(skin, FROM_FRONT, rounded(CHIN, .012), .098, TIRE, .040, draft=.010, lift=.006)]
    for s in SIDES:
        x, z, r = LIGHTS[0]
        bucket = [(s * x + .107 * math.cos(a), z + .111 * math.sin(a))
                  for a in np.linspace(0, math.tau, 32, endpoint=False)]
        cuts.append(pocket(skin, FROM_FRONT, bucket, .132, SATIN, .038, draft=.008, lift=.002))
    return cuts


def bonnet_fittings(parts, skin):
    # One low arched scoop between the two banks of transverse louvres.
    # Carry the top round the lip and darken the inside, back from the mouth.
    def section(y, half, rise):
        arch = [(0, 1), (.35, .97), (.68, .87), (.83, .77), (.90, .64),
                (.95, .41), (.98, .10), (1, -.20)]
        return [Vector((x * half, y, bonnet(x * half, y) + h * rise - .002))
                for x, h in mirror_x(arch[1:][::-1] + [arch[0]])]

    top_rows = [section(y, w, h) for y, w, h in [
        (.750, .119, -.009), (.870, .145, .009), (1.100, .157, .027),
        (1.380, .165, .047), (1.690, .168, .062), (1.739, .167, .061),
        (1.757, .166, .058), (1.759, .162, .052), (1.753, .159, .049)]]
    parts.append(sheet(top_rows, PAINT, (0, 0, -1)))
    inner = section(1.657, .155, .046)
    parts.append(sheet([top_rows[-1], inner], TIRE, (0, 0, 1)))
    parts.append(sheet([inner, [Vector((p.x, p.y, bonnet(p.x, p.y) - .010)) for p in inner]],
                       TIRE, (0, -1, 0)))

    for s in SIDES:
        vent = [(s * x, y) for x, y in ((.267, .922), (.460, .922), (.460, 1.475), (.267, 1.475))]
        parts.append(patch("vent", skin, FROM_TOP, vent, SATIN, .003, .046))
        for y in np.linspace(.924, 1.45, 21):
            rows = []
            for x in (.269, .322, .360, .400, .457):
                rows.append([FROM_TOP.shoot(skin, (s * x, y + dy))[0] + Vector((0, 0, h))
                             for dy, h in ((0, .001), (.005, .012), (.018, .003))])
            parts.append(sheet(rows, TRIM, (0, 0, -1)))

        # Two flush circular pin plates and their bent wire retainers.
        at, normal, _ = FROM_TOP.shoot(skin, (s * .467, 2.062))
        parts.append(turned([(-.006, .031), (.002, .030), (.003, .026),
                             (.003, .006), (.013, .005), (.014, 0)], 16, RIM, at, normal))
        parts.append(tube([at + Vector((s * x, y, .008 - .10 * y)) for x, y in
                           ((-.013, 0), (.020, 0), (.025, .009), (.017, .013),
                            (.009, .008), (.002, .006), (-.014, .009))], .0018, TRIM, 5))


def face(parts, skin):
    bonnet_fittings(parts, skin)
    # Two narrow supports behind the uprights, recessed well behind the spots.
    for z in (.568, .741):
        parts.append(box((0, 2.137, z), (1.022, .144, .010), TIRE))
    for x in np.linspace(-.48, .48, 49):
        parts.append(box((x, 2.173, .653), (.0045, .020, .195), TRIM))

    for s in SIDES:
        x, z, r = LIGHTS[0]
        at = (s * x, 2.172, z)
        parts.append(turned([(-.128, .061), (-.068, .089), (-.012, .092), (-.009, .089)],
                            24, TIRE, at, (0, 1, 0)))
        parts += round_headlamp(at, r + .005)
        x, z, r = LIGHTS[1]
        at = (s * x, 2.246, z)
        parts.append(turned([(-.120, .064), (-.076, .097), (-.006, .099), (-.004, .096)],
                            24, TRIM, at, (0, 1, 0)))
        parts += round_headlamp(at, r + .005)
        x, z, r = LIGHTS[2]
        at = (s * x, front_at(x, z, .029).y, z)
        parts += round_lamp(at, r, AMBER, TRIM, bulge=.019, rim=.004, flutes=7, frosted=False)

    # The upper roll and kicked-out lower lip are painted with the apron.
    roll = plan([(.827, 1.939), (.850, 2.055), (.832, 2.138), (.765, 2.205),
                 (.619, 2.258), (.442, 2.291), (.257, 2.309), (0, 2.316)], 3)
    parts.append(wrap(roll, [(.527, .096), (.516, .026), (.505, .006), (.496, 0),
                             (.477, 0), (.467, .011), (.446, .108)], PAINT))
    lip = plan([(.780, 1.898), (.778, 2.020), (.709, 2.121), (.521, 2.178),
                (.320, 2.204), (0, 2.211)], 3)
    parts.append(wrap(lip, [(.321, .088), (.299, .014), (.294, 0), (.278, 0),
                            (.274, .022), (.287, .083)], PAINT))
    parts.append(box((0, 2.310, .517), (.030, .018, .013), TRIM, .003, 1))
    at = Vector((0, 2.224, .309))
    parts.append(box((0, 2.182, .309), (.258, .074, .089), TRIM, .006, 1))
    parts.append(box(at, (.194, .011, .076), PLATE, .004, 1))
    parts.append(box(at + Vector((0, .005, 0)), (.186, .006, .068), TRIM, .002, 1))
    text = lettering("9 TL 75", at + Vector((0, .009, 0)), False, PLATE, .060)
    parts += badges.marked(2)(lambda: [text])()


def distant_nose(hull, level):
    far = level == "far"
    parts = [decal(hull, FROM_FRONT, GRILLE, TIRE, .012),
             decal(hull, FROM_FRONT, CHIN, TIRE, .012)]
    for s in SIDES:
        for x, z, r in LIGHTS[:3 if far else 2]:
            lens = [(s * x + r * math.cos(a), z + r * math.sin(a))
                    for a in np.linspace(0, math.tau, 10 if far else 6, endpoint=False)]
            parts.append(decal(hull, FROM_FRONT, lens, AMBER if r < .04 else LAMP, .022))
    if far:
        parts.append(sheet([[Vector((x, y, z + d)) for x, d in ((-.156, -.030), (0, 0), (.156, -.030))]
                            for y, z in ((.89, .935), (1.4, .947), (1.76, .936))], PAINT, (0, 0, -1)))
        parts.append(sheet([[Vector((x, 1.75, z)) for z in (.86, .930 - abs(x) * .084)]
                            for x in (-.150, 0, .150)], TIRE, (0, -1, 0)))
    return parts


# The garage pull-away shows the stepped top edge at each end of the
# shallow recess. The middle of this panel is completely plain.
PANEL = mirror_x([(0, .745), (.469, .746, .016), (.492, .766, .014), (.746, .766, .035),
                  (.783, .735, .027), (.784, .563, .033), (.741, .528, .042), (0, .527)])
REAR_LIGHTS = ((.409, TAIL), (.553, TAIL), (.696, AMBER))
ROOF_PANE = rounded([(-.495, -.607), (.495, -.607), (.495, -.076), (-.495, -.076)], .066)


def cuts(skin):
    return nose_cuts(skin) + [
        pocket(skin, FROM_BACK, rounded(PANEL, .012), .043, SATIN, .050, draft=.014, lift=.006),
        pocket(skin, FROM_TOP, ROOF_PANE, .150, TIRE, .085),
    ]


def rear(parts, skin):
    # A thin dark bezel and two concentric steps on each domed lens.
    for sign in SIDES:
        for x, material in REAR_LIGHTS:
            at = Vector((sign * x, REAR + BOW_B(x) + .050, .646))
            axis = (sign * .035, -1, 0)
            parts.append(turned([(-.030, .052), (-.012, .059), (-.004, .060), (.002, .058),
                                 (.003, .053), (-.003, .051)], 24, TRIM, at, axis))
            parts.append(turned([(-.009, .054), (.004, .054), (.009, .050),
                                 (.011, .039), (.010, .037), (.012, .034),
                                 (.013, .016), (.012, .014), (.013, 0)], 24, material, at, axis))
        parts.append(turned([(-.019, .008), (.002, .007), (.004, 0)], 10, STEEL,
                            (sign * .096, REAR + .050, .562), (0, -1, 0)))
    # The low ledge turns back around the corners, all in body colour.
    edge = plan([(.832, -2.135), (.819, -2.205), (.785, -2.246), (.724, -2.267),
                 (.515, -2.276), (.295, -2.280), (0, -2.282)], 3)
    parts.append(wrap(edge, [(.543, .070), (.532, .018), (.520, .003), (.512, 0),
                             (.499, .003), (.486, .026), (.472, .085)], PAINT))
    at = Vector((0, REAR + .009, .428))
    parts.append(box((0, REAR + .063, at.z), (.304, .108, .096), TRIM, .007, 2))
    parts.append(box(at, (.313, .012, .104), TIRE, .004, 1))
    text = lettering("9 TL 75", at + Vector((0, -.007, 0)), True, PLATE, .094)
    parts += badges.marked(2)(lambda: [text])()


def flare(skin, arch, reach, level=None):
    """The short rolled lip stands almost level with the tyre. Its wide
    return blends back into the wing and tapers away at the sill."""
    rows = []
    step = {None: 1, "far": 3, "tiny": 6}[level]
    for i in range(0, len(arch), step):
        p = Vector(arch[i])
        t = arch[min(i + 1, len(arch) - 1)] - arch[max(i - 1, 0)]
        normal = Vector((t.y, -t.x)).normalized()
        end = min(i, len(arch) - 1 - i)
        factor = smooth(-1, 7, end)
        def root(offset):
            y, z = p + normal * offset
            hit = SIDE_R.shoot(skin, (y, z))
            return Vector((hit[0].x if hit else side_x(y, z), y, z))
        foot = root(.0)
        x = foot.x + (reach - foot.x) * (.25 + .75 * factor)
        width = .048 + .038 * factor
        base = root(width)
        spread = x - base.x
        def point(offset, depth):
            y, z = p + normal * offset
            return Vector((x - spread * depth, y, z))
        if level:
            rows.append([Vector((foot.x - .058, p.x, p.y)), point(0, 0),
                         point(width * 1.18, 1.42)])
        else:
            rows.append([Vector((foot.x - .025, p.x, p.y)), point(.002, .085), point(.004, .018),
                         point(.010, 0), point(.022, .078), point(.036, .258),
                         point(width * .73, .829), base - Vector((.004, 0, 0))])
    lip = sheet(rows, PAINT, (-1, 0, 0))
    if not level:
        lip.data.materials.append(mat(TIRE))
        for face in lip.data.polygons:
            if face.index % 7 == 0:
                face.material_index = 1
        # Keep the outline rounded after the distance simplifier.
        lip.data.attributes.new("badge", "INT", "FACE").data.foreach_set(
            "value", [3 + face.index // 14 % 2 for face in lip.data.polygons])
    finish(lip, 47)
    return lip


def duct(skin, front):
    """Opposed scoops at the two ends of the door recess. A rolled
    upper return makes each throat dark even when viewed in profile."""
    mouth, end, extra = (.615, .908, .087) if front else (-.780, -.944, .072)
    rows = []
    for t, rise in ((0, 1), (.05, 1), (.32, .78), (.70, .29), (1, 0)):
        row = []
        for dz, f in ((.755, -.09), (.748, .26), (.730, .90), (.719, 1),
                      (.659, 1.06), (.533, 1), (.476, .84), (.453, .38), (.450, -.09)):
            z = dz + .009 * t
            reach = (1 if front else -1) * .155 * smooth(.48, .73, z)
            y = mouth + (end + reach - mouth) * t
            p = SIDE_R.shoot(skin, (y, z))[0]
            row.append(p + Vector((extra * f * rise - .004, 0, 0)))
        rows.append(row)
    shell = sheet(rows, PAINT, (-1, 0, 0))
    finish(shell, 38)
    sign = 1 if front else -1
    inside = [Vector((SIDE_R.shoot(skin, (p.y, p.z))[0].x - .012, p.y + sign * .026, p.z))
              for p in rows[0]]
    throat = sheet([rows[0], inside], TIRE, (0, sign, 0))
    return [shell, throat]


def sides(skin):
    right = [flare(skin, ARCH_F, .958), flare(skin, ARCH_B, .970)]
    right += duct(skin, True) + duct(skin, False)
    right += lines(skin, SIDE_R,
                   [(.501, .923), (.559, .755), (.558, .520), (.516, .333)],
                   [(-.704, .926), (-.727, .755), (-.713, .500), (-.699, .333)],
                   [(-.699, .333), (.516, .333)])
    right += pull(skin, -.593, .852, length=.178, height=.025, grip=TRIM, cup=None, inlay=None)
    right += [lock(skin, -.663, .832, .009, material=STEEL),
              lock(skin, -.634, .791, .014, material=TRIM)]
    for y0, z0, y1, z1 in ((.178, .937, .036, 1.230), (-.704, .935, -.681, 1.232)):
        pts = [SIDE_R.shoot(skin, (y0 + (y1 - y0) * t, z0 + (z1 - z0) * t))[0]
               for t in np.linspace(0, 1, 7)]
        right.append(tube(pts, .009, TRIM, 6))
    drip = eaves(COACH, [(.427, .945), (.077, 1.240), (.014, 1.263), (-.183, 1.268),
                         (-.53, 1.262), (-.746, 1.249), (-.794, 1.214), (-1.012, .978)], .016)
    right.append(strip(skin, SIDE_R, smooth_line(drip, 4), .012, .008, TRIM))
    parts = both(right)

    # One short-stemmed bullet mirror, on the driver’s door.
    base = SIDE_L.shoot(skin, (.203, .910))[0]
    axis = (.175, -1, .045)
    centre = base + Vector((-.083, -.040, .078))
    parts += [turned([(-.022, .027), (.010, .030), (.019, .017)], 16, TRIM, base, (-1, 0, 0)),
              tube([base, base + Vector((-.049, -.008, .016)), centre + Vector((0, .035, -.020))], .014, TRIM, 8),
              turned([(-.002, .051), (-.002, .055), (.008, .056), (.042, .049),
                      (.092, .035), (.121, .022), (.132, 0)], 24, PAINT, centre, -Vector(axis)),
              turned([(-.005, .054), (.004, .055), (.006, .049), (.003, .048)], 24, TRIM, centre, axis),
              turned([(.003, .051), (.005, .037), (.006, 0)], 24, REFLECTOR, centre, axis)]
    return parts


def top_trim(parts, panes, skin):
    glass, seal = glaze(skin, FROM_TOP, ROOF_PANE, .024, sunk=.003, rubber=TIRE)
    panes.append(glass)
    parts += seal
    for s in SIDES:
        parts.append(seam(skin, FROM_TOP, [(s * JOINT_X(y), y) for y in np.linspace(.606, 2.26, 12)]))
        parts.append(seam(skin, FROM_TOP, [(s * BOOT_X(y), y) for y in np.linspace(-2.240, -1.42, 9)]))
    parts.append(seam(skin, FROM_TOP, [(x, SCREEN.y(2, x)) for x in np.linspace(-.690, .690, 18)]))
    parts.append(seam(skin, FROM_TOP, [(x, -1.458 + .057 * (x / .677) ** 2) for x in np.linspace(-.67, .67, 16)]))
    # Narrow scuttle slots. Both wiper blades point to the passenger side.
    for x in np.linspace(-.413, .413, 36):
        y = SCREEN.y(2, x)
        parts.append(seam(skin, FROM_TOP, [(x, y - .086), (x, y - .038)], .009, TIRE, n=0))
    for x in (-.540, .032):
        base = FROM_TOP.shoot(skin, (x, SCREEN.y(1, x) + .040))[0]
        pts = []
        for u in np.linspace(x + .163, x + .533, 7):
            p = FROM_FRONT.shoot(skin, (u, SCREEN.z(1, u) + .035))[0]
            pts.append(p + Vector((0, .010, .010)))
        parts.extend([turned([(-.010, .013), (.016, .012), (.017, 0)], 12, TRIM, base, (0, 0, 1)),
                      tube([base, pts[2] + Vector((0, .015, .009)), pts[3]], .0065, TRIM, 6),
                      tube(pts, .008, TIRE, 6)])


def underside(parts):
    parts += [
        box((0, 1.37, .280), (.78, .72, .11), TIRE, .03, 1),
        box((0, 1.37, .270), (1.38, .12, .08), TIRE, .02, 1),
        box((0, -AXLE, .320), (1.45, .10, .10), TIRE, .03, 1),
        turned([(-.12, .07), (-.09, .115), (.09, .115), (.12, .07), (.12, 0)], 12, TIRE, (0, -AXLE, .310), (0, 1, 0)),
        box((0, -1.86, .355), (.88, .48, .11), TIRE, .03, 1),
    ]
    # The oval outlets show below the sill just ahead of the rear flares.
    for s in SIDES:
        parts.append(tube([(s * .28, 1.24, .258), (s * .34, .58, .204),
                           (s * .36, -.49, .204), (s * .65, -.725, .204)], .033, TRIM, 12))
        def oval(depth, radius):
            return [Vector((s * depth, -.755 + .061 * radius * math.cos(a), .203 + .036 * radius * math.sin(a)))
                    for a in np.linspace(0, math.tau, 17)]
        parts.append(sheet([oval(x, r) for x, r in ((.61, .87), (.866, 1), (.876, .97), (.876, .88))],
                           STEEL, (-s, 0, 0)))
        parts.append(sheet([oval(x, r) for x, r in ((.876, .88), (.817, .88), (.814, .001))],
                           TIRE, (-s, 0, 0)))


def interior(parts):
    cabin(parts, SEAT_AT, [.09, math.pi - .09, -math.pi / 2], .360, .860, .620,
          shelf=(-1.280, .915, .28), pleats=6, bench=0)
    CAR.beside_wheels(parts)
    # 1967 symmetrical twin-brow padded dash top + centre floor console
    parts += [
        tube([(-.38, .128, .674), (-.38, .258, .627), (-.38, .410, .605)], .032, CABIN, 12),
        box((-.38, .345, .648), (.13, .14, .088), CABIN, .015, 2),
        box((-.36, .36, .910), (.56, .24, .065), CABIN, .025, 2),
        box((.36, .36, .910), (.56, .24, .065), CABIN, .025, 2),
        box((0.0, -.05, .440), (.20, .86, .16), TRIM, .02, 1),
        box((0.0, .06, .525), (.16, .48, .012), STEEL, .004, 1),
    ]
    parts += looking_glass(.065, 1.200, (0, 1.295))


def wheel(rear=False):
    # Five radiused slots sit deep in a dark barrel. With three edges
    # per slot the stamped face has 15 sides. Tuck the leading edge
    # of the rounder barrel 5 mm under the face to close the join.
    w, dish = (.143, -.020) if rear else (.134, -.003)
    rubber = [(w - .014, .209, None), (w, .232, TIRE), (w, .276, TIRE),
              (w - .007, .309, TIRE), (w - .023, .330, TIRE), (w - .043, RADIUS, TIRE)]
    tread = [(w - .073, RADIUS, TIRE), (w - .078, RADIUS - .007, TIRE), (w - .083, RADIUS, TIRE)]
    profile = rubber + tread + [(-x, r, TIRE) for x, r, _ in reversed(rubber + tread)]
    parts = [spin(profile, 32), spin([
        (dish + .025, 0, None), (dish + .025, .026, TIRE), (dish + .032, .030, TRIM),
        (dish + .035, .036, BLACK), (dish + .030, .065, BLACK), (dish + .020, .084, BLACK),
        (dish, .103, BLACK)], 15),
        vents(dish, .103, .155, 5, .61, BLACK, .52),
        spin([(dish - .003, .150, None), (dish - .009, .167, BLACK), (dish, .182, TRIM),
              (dish + .018, .190, BLACK), (w - .022, .198, SATIN), (w - .012, .204, TRIM),
              (w - .009, .213, BLACK), (w - .014, .216, TRIM), (0, .212, TIRE),
              (-w + .014, .215, TRIM), (-w + .014, 0, TRIM)], 30),
        spin([(dish - .025, 0, None), (dish - .025, .180, TIRE)], 30)]
    for i in range(5):
        a = i * math.tau / 5
        hub = (dish + .030, .054 * math.cos(a), .054 * math.sin(a))
        parts.append(turned([(-.006, .011), (.012, .011), (.014, .008), (.014, 0)], 6, STEEL, hub, (1, 0, 0)))
    for o in parts:
        finish(o, 38)
    return join("wheel_rear" if rear else "wheel", parts)


def traffic(level):
    far = level == "far"
    stations = ([REAR, -2.13, -1.60, -1.40, -1.08, -.78, .55, 1.45, 2.05, FRONT] if far else
                [REAR, -2.10, -1.45, -1.05, .55, 1.85, FRONT])
    parts, hull = CAR.light(level, stations)
    parts += distant_nose(hull, level)
    skin = Skin(hull)
    parts += both([flare(skin, ARCH_F, .950, level), flare(skin, ARCH_B, .970, level)])
    parts.append(sheet([[Vector((x, REAR - .003, z)) for z in (.527, .757)]
                        for x in (-.776, .776)], SATIN, (0, 1, 0)))
    for s in SIDES:
        for x, material in REAR_LIGHTS:
            at = Vector((s * x, REAR - .010, .646))
            parts.append(turned([(0, .056), (.004, 0)], 8 if far else 6, material, at, (0, -1, 0)))
        if far:
            for y in (.607, -.771):
                parts.append(decal(hull, SIDE_R if s > 0 else SIDE_L,
                                   [(y, .477), (y + .053, .489), (y + .053, .72), (y, .731)], TIRE, .012))
            parts.append(box((s * .832, -.593, .852), (.040, .165, .023), TRIM))
    parts += [turned([(-.040, .059), (.03, .048), (.085, 0)], 8, TRIM, (-.870, .185, .989), (0, 1, 0)),
              box((0, REAR + .036, .428), (.316, .112, .099), TIRE),
              box((0, 2.185, .312), (.199, .098, .079), TRIM)]
    if far:
        parts.append(decal(hull, FROM_TOP, [(-.495, -.607), (.495, -.607), (.495, -.076), (-.495, -.076)], GLASS))
    return [p for p in parts if p]


def build():
    parts, panes = [], []
    skin = CAR.shell(parts, panes, more=cuts)
    parts += sides(skin)
    top_trim(parts, panes, skin)
    face(parts, skin)
    rear(parts, skin)
    underside(parts)
    interior(parts)
    return done(parts, panes, wheel())


def bright(p):
    if p.y > 2.08 and .49 < p.z < .78:
        return .60
    if p.y < -2.13 and .52 < p.z < .78:
        return .62
    if abs(p.x) < .14 and math.hypot(p.y, p.z) < .211:
        return .46
    return 0


if __name__ == "__main__":
    run(Spec("mustang_marginal", AXLE, RADIUS, .277, TRACK, .213, lambda p: True, lift=.014,
             far_only=traffic, disc=BLACK, far_glass=False, bright=bright, extra=lambda: [wheel(True)]), build)
