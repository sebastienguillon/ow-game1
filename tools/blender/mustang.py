"""1967 Ford Mustang Hardtop Coupé (289 V8) — stock customer car and Belmondo's Le Marginal (1983) 9 TL 75 cameo. Run as in carkit.py.

Measured in eight photos of six 1967 hardtops at once, with the wheels as a scale. What makes the shape:
a long low bonnet leaning forward at the nose over deeply recessed round headlamps and a wide trapezoidal
corral grille, clean 1967 flanks with no side markers and twin stacked side-scoop louvers ahead of the rear
wheels, a crisp pillarless notchback cabin with wide sloping C-pillars, and a deeply concave rear tail panel
carrying three separated curved vertical tail lamps per side around a central pop-open fuel cap.

`export(marginal=True)` builds the modified 1967 car from Le Marginal (plate 9 TL 75, chassis 7T01A120268):
lowered ride, flared wheel-arch extensions, twin hood air scoops, deeper side scoops, two large round Cibié
Oscar auxiliary lamps inside the grille, and wide deep-dish alloy wheels.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from classic_wheels import mesh, spin
from family import *

AXLE = 1.3715
STOCK_TRACK, MARGINAL_TRACK = (.7365, .7365), (.782, .792)
STOCK_R, MARGINAL_R = .314, .310
FRONT, REAR = 2.310, -2.230
SEAT_AT = (.380, -.320, .395)

# Active build mode (set by export())
MARGINAL = False
DROP = 0.0  # lowered suspension offset on marginal

# Heights along the middle: roof, rear deck, and long bonnet.
ROOF = Curve((-1.25, 1.180), (-1.15, 1.245), (-1.06, 1.268), (-.92, 1.286), (-.74, 1.300),
             (-.52, 1.308), (-.30, 1.312), (-.10, 1.312), (.04, 1.308), (.10, 1.300), (.20, 1.275), (.70, .950))
BOOT = Curve((REAR, .796), (-2.21, .804), (-2.16, .814), (-2.05, .834), (-1.90, .860),
             (-1.75, .886), (-1.60, .910), (-1.45, .930), (-1.34, .942), (-1.20, .948))
BOOT_Z = Curve((REAR, .804), (-2.20, .812), (-2.05, .832), (-1.90, .856), (-1.75, .878),
               (-1.60, .900), (-1.45, .920), (-1.34, .932), (-1.20, .938))
BOOT_X = Curve((REAR, .650), (-2.00, .655), (-1.75, .664), (-1.50, .672), (-1.30, .676))
HOOD = Curve((.50, .960), (.62, .955), (.85, .942), (1.10, .926), (1.35, .908), (1.60, .888),
             (1.85, .864), (2.05, .842), (2.18, .824), (2.26, .812), (FRONT, .802))
WING = Curve((.50, .935), (.70, .928), (.95, .918), (1.25, .902), (1.55, .882), (1.80, .860),
             (2.02, .838), (2.16, .820), (2.24, .806), (FRONT, .794))
JOINT_X = Curve((.55, .690), (.90, .682), (1.30, .672), (1.70, .656), (2.05, .636), (FRONT, .616))
RIDGE_X = Curve((.55, .360), (1.00, .340), (1.45, .318), (1.90, .295), (FRONT, .275))

# Body half-width along the length (measured from solved cameras: max flank 0.865 m, full rounded fender corners around headlamps).
WIDTH = Curve((REAR, .765), (-2.22, .792), (-2.18, .816), (-2.12, .834), (-2.02, .848), (-1.85, .858),
              (-1.60, .864), (-1.20, .865), (-.60, .862), (0.0, .858), (.60, .856), (1.05, .858),
              (1.40, .858), (1.70, .856), (1.92, .852), (2.06, .848), (2.16, .842), (2.23, .830),
              (2.27, .810), (2.295, .785), (FRONT, .756))
# Cross-section tumblehome & lower tuck-under across height z.
INWARD = Curve((.22, .110), (.26, .082), (.30, .056), (.35, .034), (.42, .016), (.50, .005),
               (.56, .000), (.64, .004), (.72, .014), (.78, .024), (.83, .038), (.88, .054),
               (.92, .072), (.98, .106), (1.08, .152), (1.18, .195), (1.26, .232), (1.36, .285))
CREASE = Curve((REAR, .825), (-2.15, .842), (-1.90, .870), (-1.50, .894), (-1.10, .902),
               (-.60, .892), (.00, .886), (.55, .895), (1.00, .888), (1.45, .870),
               (1.85, .844), (2.12, .818), (FRONT, .795))
BELT = Curve((-1.50, .930), (-1.20, .932), (-.95, .932), (-.55, .922), (.00, .918), (.45, .926), (.60, .932))
BOTTOM = Curve((REAR, .348), (-2.05, .332), (-1.80, .308), (-1.65, .286), (-1.55, .244),
               (-.95, .242), (.00, .240), (.95, .242), (1.55, .248), (1.72, .282), (1.95, .295), (FRONT, .288))

# Shark-nose front lean: top brow overhangs forward over the recessed grille and headlamps, tucking back below bumper.
LEAN_F = Curve((.25, .175), (.29, .155), (.35, .118), (.42, .086), (.48, .062), (.54, .052),
               (.60, .048), (.68, .034), (.74, .016), (.775, .004), (.805, 0.0), (.90, 0.0))
BOW_F = Curve((0.0, 0.0), (.25, .003), (.45, .014), (.58, .030), (.68, .054), (.76, .088), (.82, .135), (.88, .200))

# Iconic 1967 deeply concave tail panel: recedes ~3.8 cm inward between the upper trunk lip and lower bumper ledge!
LEAN_B = Curve((.28, .120), (.34, .095), (.40, .062), (.47, .034), (.52, .022), (.56, .028),
               (.62, .044), (.67, .048), (.72, .040), (.765, .020), (.795, .004), (.82, 0.0), (.92, 0.0))
BOW_B = Curve((0.0, 0.0), (.35, .003), (.55, .010), (.68, .026), (.75, .048), (.80, .078), (.85, .130))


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


def side_cove(s, z):
    """Sculpted 1967 Mustang C-scoop cove along the lower-mid flank (-0.90 < y < +0.10, 0.44 < z < 0.72)."""
    if not (-.94 < s < .15 and .38 < z < .78):
        return 0.0
    # Deepest just ahead of the rear wheel arch (-0.82..-0.64), tapering smoothly forward across the door
    along = smooth(.12, -.62, s) * (1.0 - smooth(-.84, -.92, s))
    vert = smooth(.40, .48, z) * (1.0 - smooth(.68, .76, z))
    return .028 * along * vert


def side_x(s, z):
    return WIDTH(at_true(s)) - INWARD(z) - side_cove(at_true(s), z)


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
        lift = .042 * smooth(-1.55, REAR, y)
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
    level_at(.310, 1), level_at(.360, 1), level_at(.420, 1), level_at(.480, 1),
    level_at(.540, 1), level_at(.600, 1), level_at(.660, 1), level_at(.720, 1),
    level_at(.765, 1, below=.024), level_at(.800, 1, fine=True, below=.012),
    Line(crease, lambda s: side_x(s, crease(s)), 1),
    share(.25, .14, True), share(.55, .36), share(.82, .68, True),
    Line(lambda s: crest(s).y, lambda s: crest(s).x, 1, True),
    up(.945, 1), up(1.02, 2, True), up(1.12), up(1.22, 1), up(1.29, 1, True), up(1.38, 1),
]

STATIONS = [
    REAR, -2.222, -2.205, -2.180, -2.140, -2.085, -2.010, -1.910, -1.800, -1.680, -1.560,
    -1.460, -1.390, -1.320, -1.240, -1.160, -1.080, -1.000, -.920, -.820, -.700, -.560,
    -.400, -.220, -.040, .060,
    *np.linspace(.72, 1.50, 8), *np.linspace(1.62, 2.04, 6),
    2.120, 2.185, 2.235, 2.270, 2.292, 2.304, FRONT,
]

COACH = Coach(STATIONS, LINES, top, corner, across, warp, .009, .008, screen=SCREEN)
COACH.valley = "flat"
COACH.cols = {None: ([.18, .36, .54, .70, .82, .91, .96, 1], [.16, .32, .48, .62, .74, .84, .92, .97, 1]), "far": (0, 1), "tiny": (0, 1)}

# Wheel arches (wide, rounded 1967 Mustang cutouts centred on AXLE = +/-1.3715)
ARCH_F = smooth_line([
    (1.785, .240), (1.778, .320), (1.755, .420), (1.705, .520), (1.620, .608),
    (1.505, .668), (1.372, .688), (1.238, .668), (1.122, .608), (1.035, .520),
    (.985, .420), (.965, .320), (.958, .240),
], 2)
ARCH_B = smooth_line([
    (-.960, .240), (-.968, .320), (-.992, .420), (-1.045, .520), (-1.130, .608),
    (-1.242, .668), (-1.372, .688), (-1.502, .668), (-1.615, .608), (-1.700, .520),
    (-1.752, .420), (-1.775, .320), (-1.785, .240),
], 2)

# Pillarless hardtop side glazing: ONE continuous frameless cutout from A-pillar to C-pillar,
# with thin chrome mullions for the front wing vent glass and rear quarter glass!
SIDE_WIN = [
    (.385, .936, .010), (.115, 1.248, .018), (-.180, 1.256), (-.520, 1.246),
    (-.745, 1.228, .018), (-.970, .942, .014), (-.400, .934), (.000, .934),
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
    .48, None, (.012, .024, .024), (.010, .014, .014),
    .010, .04, lip=(.007, .028), lips=(CHROME, CHROME), foot=.240,
    rubber=(TRIM, TRIM), under=-.95, bowed=True,
)


def front_at(x, z, d=0.0):
    a = abs(x)
    return Vector((x, FRONT - BOW_F(a) - LEAN_F(z) + d, z))


def back_at(x, z, d=0.0):
    a = abs(x)
    return Vector((x, REAR + BOW_B(a) + LEAN_B(z) - d, z))


# --- Custom Mustang running pony emblem ------------------------------------------------------

@badges.emblem
def running_pony(place, scale=1.0, material=CHROME, z0=0.0, z1=.005, flip=False):
    """Galloping Mustang horse silhouette (gallops to viewer's left on the front grille, matching the real car)."""
    # Place.right goes viewer's left-to-right when facing the badge; negative x is viewer's left
    pts = [
        (-.084, .016), (-.072, .026), (-.056, .028), (-.048, .034), (-.044, .026),   # head & ears
        (-.024, .026), (-.002, .024), (.028, .022), (.054, .016), (.072, .020),      # neck, back & tail top
        (.086, .026), (.082, .014), (.064, .008), (.046, .004), (.030, -.004),       # tail & hindquarters
        (.018, -.020), (.002, -.032), (-.006, -.026), (.006, -.010), (-.008, -.006), # rear legs
        (-.028, -.014), (-.044, -.028), (-.052, -.022), (-.038, -.006),              # front legs
        (-.046, .006), (-.064, .006), (-.080, .008),                                 # chest & muzzle
    ]
    sx = -scale if flip else scale
    loop = [(x * sx, y * scale) for x, y in pts]
    if flip:
        loop = list(reversed(loop))
    return [badges.plate(place, loop, material, z0, z1)]


@badges.emblem
def tribar_pony(place, scale=1.0, z0=0.0, z1=.0035, flip=False):
    """Classic red-white-blue vertical tri-bar with chrome running pony superimposed (fender & fuel cap)."""
    w, h = .028 * scale, .085 * scale
    out = []
    for dx, m in ((-w / 3, RED), (0.0, PLATE), (w / 3, BLUE)):
        out.append(badges.plate(place, badges.slab_of(w / 3.2, h, .001 * scale, x=dx), m, z0, z0 + .0018))
    out.append(badges.stroke(place, badges.slab_of(w + .002 * scale, h + .002 * scale, .002 * scale), .0022 * scale, CHROME, z0, z0 + .0024, True))
    out += running_pony(place, scale * .55, CHROME, z0 + .0015, z1, flip=flip)
    return out


# --- Body shell + openings -------------------------------------------------------------------

GRILLE_OUT = mirror_x([(0.0, .752, .5), (.536, .750, .016), (.520, .556, .018), (0.0, .554, .5)])
GRILLE_IN = mirror_x([(0.0, .736, .5), (.516, .734, .012), (.502, .572, .014), (0.0, .570, .5)])
SCOOP_TOP = [(-.655, .588, .008), (-.835, .592, .008), (-.830, .690, .008), (-.650, .684, .008)]
SCOOP_BOT = [(-.655, .445, .008), (-.835, .450, .008), (-.835, .548, .008), (-.655, .542, .008)]


def shell(parts, panes):
    def more(skin):
        # Cut the wide recessed front grille pocket and twin round headlamp pockets cleanly inside the fender width
        cuts = [pocket(skin, FROM_FRONT, rounded(GRILLE_OUT, .014), .12, TRIM, .04)]
        for s in SIDES:
            hl = [(s * .722 + .087 * math.cos(a), .648 + .087 * math.sin(a)) for a in np.linspace(0, math.tau, 20, endpoint=False)]
            cuts.append(pocket(skin, FROM_FRONT, hl, .075, TRIM, .025))
        return cuts

    skin = CAR.shell(parts, panes, more=more)
    return skin


# --- Front face (corral grille, recessed 7-inch headlamps, F O R D letters, Cibié Oscars) ---

def face(parts, skin):
    # Chrome outer surround frame around the recessed trapezoidal grille
    outer = rounded(GRILLE_OUT, .014)
    inner = rounded(GRILLE_IN, .010)
    # Use a crisp chrome bezel ring around the grille opening
    frame = []
    for a, b in zip(outer, outer[1:] + outer[:1]):
        p0, p1 = front_at(a[0], a[1], .006), front_at(b[0], b[1], .006)
        frame.append(tube([p0, p1], .011, CHROME, 8))
    parts.append(join("grille_frame", frame))

    # Recessed black square-grid grille mesh
    gy = lambda x, z: front_at(x, z, -.058).y
    bars = []
    for z in np.linspace(.582, .722, 6):
        pts = [Vector((x, gy(x, z), z)) for x in np.linspace(-.505, .505, 11)]
        bars.append(tube(pts, .0035, TRIM, 4))
    for x in np.linspace(-.48, .48, 25):
        bars.append(tube([Vector((x, gy(x, .572), .572)), Vector((x, gy(x, .732), .732))], .0028, TRIM, 4))
    parts.append(join("grille_mesh", bars))

    # 1967-signature horizontal chrome bar extending left & right from the central pony corral
    for s in SIDES:
        x0, x1 = s * .118, s * .510
        pts = [Vector((x, front_at(x, .652, -.026).y, .652)) for x in np.linspace(x0, x1, 6)]
        parts.append(tube(pts, .0075, CHROME, 8))

    # Central chrome corral rectangle + black interior backing + 3D running pony!
    cy = front_at(0, .652, -.016).y
    corral_place = badges.Place((0, cy, .652), (0, 1, 0), (0, 0, 1))
    parts.append(badges.plate(corral_place, badges.slab_of(.218, .086, .016), TRIM, -.018, -.002))
    parts.append(badges.stroke(corral_place, badges.slab_of(.218, .086, .016), .010, CHROME, -.018, .006, True))
    # Tiny top & bottom centering tabs of the 1967 corral
    for dz in (-.050, .050):
        parts.append(box((0, cy - .008, .652 + dz), (.012, .016, .018), CHROME, .002, 1))
    parts += running_pony(corral_place.moved(z=.001), 1.0, CHROME, 0.0, .007, flip=True)

    # Le Marginal twin round Cibié Oscar auxiliary lamps inside the grille!
    if MARGINAL:
        for s in SIDES:
            cx = s * .310
            cy_aux = front_at(cx, .650, -.008).y
            parts += round_lamp((cx, cy_aux, .650), .084, LAMP, CHROME, bulge=.022, flutes=11, rim=.010, look=(0, 1, 0))
            parts.append(turned([(-.075, .062), (-.055, .086), (-.010, .092), (.002, .088)], 24, BLACK, (cx, cy_aux, .650), (0, 1, 0)))

    # Deeply recessed 7-inch round headlamps inside painted fender buckets + thin chrome bezels
    for s in SIDES:
        hx, hz = s * .722, .648
        hy = front_at(hx, hz, -.032).y
        # Slanted painted bucket tunnel from nose brow back to lamp bezel (stays cleanly inside fender flank)
        parts.append(turned([(-.036, .086), (.012, .088), (.042, .092)], 24, PAINT, (hx, hy, hz), (0, 1, 0)))
        parts += round_lamp((hx, hy, hz), .084, LAMP, CHROME, bulge=.018, flutes=11, rim=.009, look=(0, 1, 0))

    # Spaced chrome F O R D block letters across the painted leading edge of the hood
    # Note: facing the front (+Y), viewer's left is +X and viewer's right is -X!
    for ch, lx in zip("FORD", (.33, .11, -.11, -.33)):
        lp = badges.Place(front_at(lx, .784, .008), (0, .92, .38), (0, -.38, .92))
        parts.append(badges.word(lp, ch, .026, CHROME, z0=0.0, z1=.0045, bold=.038))

    # Two small round recessed amber parking/turn-signal lamps in the lower front valance below the bumper
    for s in SIDES:
        tx, tz = s * .655, .362
        ty = front_at(tx, tz, .002).y
        parts += round_lamp((tx, ty, tz), .034, AMBER, CHROME, bulge=.008, flutes=7, rim=.006, look=(0, 1, 0), frosted=False)

    # Lower radiator intake slot in front valance
    parts.append(box((0, front_at(0, .355, -.004).y, .355), (.68, .03, .062), TRIM, .006, 1))

    # Le Marginal bold twin hood air scoops sculpted smoothly on top of the long bonnet!
    if MARGINAL:
        for s in SIDES:
            sx = s * .175
            rows = []
            for y, h, w in ((.88, .004, .150), (1.06, .038, .158), (1.38, .054, .152), (1.70, .060, .142), (1.78, .055, .136)):
                bz = bonnet(sx, y) - .006
                rows.append([
                    Vector((sx - w / 2, y, bz)),
                    Vector((sx - w * .38, y, bz + h)),
                    Vector((sx + w * .38, y, bz + h)),
                    Vector((sx + w / 2, y, bz)),
                ])
            parts.append(_curved_prism(rows, PAINT, 35))
            # Dark recessed forward intake mouth on each hood scoop
            mz = bonnet(sx, 1.78)
            parts.append(box((sx, 1.775, mz + .026), (.106, .020, .038), TRIM, .003, 1))


# --- Rear face (concave panel, 3x2 separated curved vertical tail lamps, pop-open fuel cap, M U S T A N G) ---

def _curved_prism(rows, material, angle=25):
    """Closed solid loft through rows of 4-point cross-sections."""
    n, m = len(rows), len(rows[0])
    vs = [p for r in rows for p in r]
    fs = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)]
    fs += [list(range(m)), list(range((n - 1) * m, n * m))[::-1]]
    o = solid(make("tail_seg", vs, fs, material))
    finish(o, angle)
    return o


def rear(parts, skin):
    # Three separated vertical red tail-lamp lenses per side, each framed by a true hollow 4-bar chrome bezel
    # (no chrome backing behind the lens, so mid-LOD simplification can never poke chrome through the concave red glass)
    for s in SIDES:
        for cx in (.525, .622, .718):
            x = s * cx
            z0, z1 = .582, .748
            zs = np.linspace(z0, z1, 5)
            hw_b, hw_l = .034, .025
            l_rows, left_rows, right_rows = [], [], []
            for z in zs:
                py = back_at(x, z, 0.0).y
                l_rows.append([
                    Vector((x - hw_l, py + .018, z)),
                    Vector((x - hw_l, py - .022, z)),
                    Vector((x - hw_l * .72, py - .030, z)),
                    Vector((x + hw_l * .72, py - .030, z)),
                    Vector((x + hw_l, py - .022, z)),
                    Vector((x + hw_l, py + .018, z)),
                ])
                left_rows.append([
                    Vector((x - hw_b, py + .018, z)),
                    Vector((x - hw_b, py - .024, z)),
                    Vector((x - hw_l + .001, py - .024, z)),
                    Vector((x - hw_l + .001, py + .018, z)),
                ])
                right_rows.append([
                    Vector((x + hw_l - .001, py + .018, z)),
                    Vector((x + hw_l - .001, py - .024, z)),
                    Vector((x + hw_b, py - .024, z)),
                    Vector((x + hw_b, py + .018, z)),
                ])
            parts += [
                dimmed(_curved_prism(l_rows, TAIL, 25), .42),
                _curved_prism(left_rows, CHROME, 25),
                _curved_prism(right_rows, CHROME, 25),
            ]
            for zb0, zb1 in ((z0 - .005, z0 + .004), (z1 - .004, z1 + .005)):
                cap_rows = []
                for z in (zb0, zb1):
                    py = back_at(x, z, 0.0).y
                    cap_rows.append([
                        Vector((x - hw_b, py + .018, z)),
                        Vector((x - hw_b, py - .024, z)),
                        Vector((x + hw_b, py - .024, z)),
                        Vector((x + hw_b, py + .018, z)),
                    ])
                parts.append(_curved_prism(cap_rows, CHROME, 25))

    # Central round chrome pop-open fuel cap with tri-bar & running pony + trunk lock right above it
    fc = back_at(0.0, .664, .004)
    parts.append(turned([(-.010, .072), (.008, .072), (.016, .064), (.014, .054)], 28, CHROME, fc, (0, -1, 0)))
    parts.append(turned([(.010, .056), (.015, .052), (.016, 0.0)], 28, TRIM, fc, (0, -1, 0)))
    fc_place = badges.Place(fc + Vector((0, -.016, 0)), (0, -1, 0), (0, 0, 1))
    parts += tribar_pony(fc_place, .62, 0.0, .003)
    # Small round chrome trunk key cylinder directly above the fuel cap
    lk = back_at(0.0, .752, .004)
    parts.append(turned([(-.006, .016), (.006, .015), (.008, .008), (.007, 0.0)], 14, CHROME, lk, (0, -1, 0)))

    # Spaced chrome M U S T A N G block letters across the painted trailing edge of the trunk lid
    for ch, lx in zip("MUSTANG", (-.45, -.30, -.15, 0.0, .15, .30, .45)):
        mp = badges.Place(back_at(lx, .792, .009), (0, -.95, .28), (0, .28, .95))
        parts.append(badges.word(mp, ch, .025, CHROME, z0=0.0, z1=.005, bold=.038))

    # Two small round chrome-bezel white reversing lamps in the lower rear valance flanking the rear plate
    for s in SIDES:
        rx, rz = s * .615, .412
        ry = back_at(rx, rz, .004).y
        parts += round_lamp((rx, ry, rz), .036, PRESSED, CHROME, bulge=.008, flutes=7, rim=.007, look=(0, -1, 0), frosted=False)

    # Rear license plate in central recessed lower valance pocket, cleanly below the chrome bumper
    plate_txt = "9 TL 75" if MARGINAL else "4827 TH 75"
    p_at = back_at(0.0, .392, .014)
    board = number_plate(p_at, True, TRIM, PLATE, (.340 if MARGINAL else .460, .108), label=plate_txt)
    parts += board[:-1] + badges.marked(2)(lambda: [board[-1]])()


# --- Side trim, twin-louver side scoops, handles, mirror, aerial, fender badges, flares ------

def sides(skin):
    right = []
    # Full-length bright chrome lower rocker panel molding between front and rear wheel arches
    rocker_y = np.linspace(-.94, .93, 10)
    rocker = [SIDE_R.shoot(skin, (y, .265))[0] + Vector((.012, 0, 0)) for y in rocker_y]
    right.append(tube(rocker, .016, CHROME, 6))

    # Iconic 1967 twin stacked body-coloured louvered side-scoop vents ahead of the rear wheel arch!
    scoop_depth = .036 if MARGINAL else .014
    for z0, z1 in ((.465, .555), (.595, .685)):
        # Subtle narrow dark shadow recessed cleanly inside the louver housing
        p_back = patch("scoop_back", skin, SIDE_R, rounded([(-.665, z0 + .008), (-.820, z0 + .012), (-.818, z1 - .008), (-.663, z1 - .012)], .006), TRIM, .002, .025)
        right.append(p_back)
        # Broad sculpted body-coloured louver frame & 3 slanted painted horizontal slats
        for vz in (z0, z0 + (z1 - z0) * .33, z0 + (z1 - z0) * .67, z1):
            pts = [SIDE_R.shoot(skin, (y, vz))[0] + Vector((scoop_depth if y < -.72 else .008, 0, 0)) for y in (-.655, -.715, -.775, -.828)]
            right.append(tube(pts, .011, PAINT, 6))
        for vy in (-.655, -.828):
            pts = [SIDE_R.shoot(skin, (vy, vz))[0] + Vector((scoop_depth if vy < -.72 else .008, 0, 0)) for vz in (z0, z1)]
            right.append(tube(pts, .010, PAINT, 6))

    # Chrome pull-lever door handle with rear push-button + round chrome key lock directly below
    right += pull(skin, -.495, .860, length=.165, height=.028, grip=CHROME, cup=None, inlay=None)
    right.append(lock(skin, -.565, .820, r=.012, frame=SIDE_R, material=CHROME))

    # Thin chrome vertical mullions on the pillarless side glazing (front wing vent bar & rear quarter glass seam)
    for y0, z0, y1, z1 in ((.210, .936, .125, 1.246), (-.570, .934, -.570, 1.242)):
        pts = [SIDE_R.shoot(skin, (y0 + (y1 - y0) * t, z0 + (z1 - z0) * t))[0] + Vector((.004, 0, 0)) for t in np.linspace(0, 1, 5)]
        right.append(tube(pts, .006, CHROME, 6))

    # Chrome drip rail over A-pillar, roof edge and C-pillar
    drip_pts = eaves(COACH, [(.44, .940), (.11, 1.268), (-.20, 1.280), (-.56, 1.272), (-.76, 1.246), (-.99, .958)], .016)
    right.append(strip(skin, SIDE_R, smooth_line(drip_pts, 4), .012, .009, CHROME))

    # Panel seams: door outline, hood side joint, trunk lid joint
    right += lines(skin, SIDE_R,
                   [(.420, .920), (.420, .620), (.415, .285)],
                   [(-.625, .925), (-.630, .600), (-.625, .285)],
                   [(-.625, .285), (.415, .285)])

    # Le Marginal bold riveted/flared wheel-arch extensions (élargisseurs d'ailes) at all 4 corners!
    if MARGINAL:
        for arch in (ARCH_F, ARCH_B):
            pts = [p for p in arch if p[1] >= .250]
            rows = []
            for p in pts:
                hit = SIDE_R.shoot(skin, (p[0], p[1] + .035))
                if not hit:
                    continue
                at = hit[0]
                # Closed solid flare projecting +6.2 cm outward cleanly over the wide muscle tyres
                rows.append([
                    at + Vector((-.012, 0, .062)),
                    at + Vector((.036, 0, .048)),
                    at + Vector((.062, 0, .016)),
                    at + Vector((.058, 0, -.022)),
                    at + Vector((-.010, 0, -.026)),
                ])
            if len(rows) > 3:
                right.append(_curved_prism(rows, PAINT, 40))

    out = both(right)

    # Front fender 289 tri-bar pony + MUSTANG emblem built separately on each side so lettering is never mirrored!
    for f, s in ((SIDE_R, 1), (SIDE_L, -1)):
        fp = badges.spot(skin, f, (.760, .480), True, lift=.003)
        out += tribar_pony(fp.moved(x=s * .078, y=.018), .66, 0.0, .003, flip=(s > 0))
        out.append(badges.word(fp.moved(x=-s * .022, y=-.010), "MUSTANG", .022, CHROME, .135, 0.0, .0025, bold=.025))

    # Driver-side (left, x < 0) rectangular chrome wing mirror on swept stalk
    mh = SIDE_L.shoot(skin, (.265, .902))
    if mh:
        at = mh[0]
        out.append(tube([at, at + Vector((-.055, -.010, .048)), at + Vector((-.105, -.018, .062))], .009, CHROME, 8))
        out.append(box(at + Vector((-.118, -.022, .066)), (.125, .038, .068), CHROME, .008, 2))
        out.append(box(at + Vector((-.118, -.042, .066)), (.112, .004, .056), REFLECTOR))

    # Right-side (passenger, x > 0) vertical chrome whip radio aerial on rear of right front fender!
    ah = FROM_TOP.shoot(skin, (.755, .640))
    if ah:
        base = ah[0]
        out.append(turned([(-.004, .016), (.012, .012), (.020, .005)], 12, CHROME, base, (0, 0, 1)))
        out.append(tube([base + Vector((0, 0, .018)), base + Vector((0, -.015, .580))], .0028, CHROME, 6))

    # Hood & trunk panel seams from above + slotted cowl air intake ahead of windscreen
    for s in SIDES:
        out.append(seam(skin, FROM_TOP, [(s * JOINT_X(y), y) for y in np.linspace(.62, 2.26, 12)], .004, n=4))
        out.append(seam(skin, FROM_TOP, [(s * BOOT_X(y), y) for y in np.linspace(-2.20, -1.42, 9)], .004, n=4))
    for lx in np.linspace(-.52, .52, 9):
        ch = FROM_TOP.shoot(skin, (lx, .555))
        if ch:
            out.append(box(ch[0] + Vector((0, 0, .002)), (.095, .048, .003), TRIM))

    # Twin silver windscreen wipers parked toward the left/driver side
    for wx in (-.04, .34):
        p0 = FROM_TOP.shoot(skin, (wx, .525))
        p1 = FROM_TOP.shoot(skin, (wx - .40, .485))
        if p0 and p1:
            out.append(tube([p0[0] + Vector((0, 0, .010)), p1[0] + Vector((0, 0, .012))], .0055, CHROME, 6))

    return out


# --- Slim wrap-around chrome bumpers + underside + dual exhausts -----------------------------

BEAM_F = [(.885, 1.985), (.882, 2.060), (.868, 2.135), (.835, 2.205), (.775, 2.255),
          (.670, 2.292), (.490, 2.322), (.260, 2.340), (0.0, 2.346)]
CORE_F = [(.820, 1.985), (.818, 2.055), (.805, 2.118), (.775, 2.172), (.720, 2.215),
          (.630, 2.248), (.465, 2.272), (.245, 2.288), (0.0, 2.292)]
BEAM_B = [(.848, -2.145), (.845, -2.195), (.828, -2.238), (.792, -2.270), (.720, -2.292),
          (.560, -2.306), (.320, -2.312), (0.0, -2.314)]
CORE_B = [(.782, -2.145), (.780, -2.190), (.766, -2.222), (.732, -2.248), (.670, -2.266),
          (.525, -2.278), (.300, -2.282), (0.0, -2.284)]

BAR = [(.038, .058), (.040, .026), (.032, .008), (.014, .000), (-.014, .000), (-.032, .008), (-.040, .026), (-.038, .058)]
LEVEL_F, LEVEL_B = .462, .518


def bumper(front, level=None):
    half, core = (BEAM_F, CORE_F) if front else (BEAM_B, CORE_B)
    middle = LEVEL_F if front else LEVEL_B
    if level:
        keep = (0, 2, 4, 6, len(half) - 1) if level == "far" else (0, 3, len(half) - 1)
        half, core = [half[i] for i in keep], [core[i] for i in keep]
    prof = [BAR[i] for i in (0, 2, 4, 7)] if level else BAR
    o = wrap(plan(half, 0 if level else 2), [(middle + z, d) for z, d in prof], CHROME, inner=plan(core, 0 if level else 2))
    if not level:
        finish(o, 25)
    return [o]


def bumpers(parts):
    parts += bumper(True) + bumper(False)
    # Steel mounting irons connecting front and rear chrome bumpers into the body aprons (zero floating bumpers!)
    for s in SIDES:
        parts.append(box((s * .48, 2.20, LEVEL_F), (.045, .28, .032), TRIM, .005, 1))
        parts.append(box((s * .48, -2.18, LEVEL_B), (.045, .26, .032), TRIM, .005, 1))
    # Front French black plate mounted with a steel bracket right onto the front lower valance
    plate_txt = "9 TL 75" if MARGINAL else "4827 TH 75"
    py = front_at(0.0, .362, .018).y
    parts.append(box((0.0, py - .045, .362), (.18, .09, .055), TRIM, .005, 1))
    *board, text = number_plate(Vector((0.0, py, .362)), False, TRIM, PLATE, (.340 if MARGINAL else .460, .106), label=plate_txt)
    parts += board + badges.marked(2)(lambda: [text])()
    # Underside mechanicals: V8 sump, front crossmember, live rear axle & differential, fuel tank, dual exhausts!
    parts += [
        box((0, 1.37, .280), (.78, .72, .11), TIRE, .03, 1),
        box((0, 1.37, .270), (1.28, .12, .08), TIRE, .02, 1),
        box((0, -AXLE, .300), (1.28, .10, .10), TIRE, .03, 1),
        turned([(-.12, .07), (-.09, .115), (.09, .115), (.12, .07), (.12, 0)], 12, TIRE, (0, -AXLE, .300), (0, 1, 0)),
        box((0, -1.86, .355), (.88, .48, .11), TIRE, .03, 1),
    ]
    # Dual exhaust tailpipes tucked neatly under the lower rear valance
    for s in SIDES:
        ex = s * .50
        parts.append(tube([(ex, -1.72, .320), (ex, -2.02, .312)], .046, STEEL, 10))
        pipe = [Vector((ex, -2.00, .312)), Vector((ex, -2.10, .308)), Vector((ex, -2.195, .305))]
        parts += [
            badges.marked(1)(tube)(pipe, .020, STEEL, 10),
            turned([(.001, .018), (.0015, .015), (.001, 0)], 10, TIRE, pipe[-1], (0, -1, 0)),
        ]


# --- Cabin (symmetrical twin-brow dash, 3-spoke wheel, low-back Mustang buckets, console) ---

def interior(parts):
    cabin(parts, SEAT_AT, [.35, math.pi - .35, math.pi + .35, -.35], .360, .860, .620,
          shelf=(-1.280, .915, .28), pleats=6, bench=0)
    CAR.beside_wheels(parts)
    # 1967 symmetrical twin-brow padded dash top + centre floor console
    parts += [
        box((-.36, .36, .910), (.56, .24, .065), CABIN, .025, 2),
        box((.36, .36, .910), (.56, .24, .065), CABIN, .025, 2),
        box((0.0, -.05, .440), (.20, .86, .16), TRIM, .02, 1),
        box((0.0, .06, .525), (.16, .48, .012), STEEL, .004, 1),
    ]
    parts += looking_glass(.065, 1.200, (0, 1.295))


# --- Wheels (stock 1967 spoked turbine covers vs Le Marginal wide deep-dish 5-spoke alloys) --

def wheel():
    if MARGINAL:
        # Wide deep-dish 5-spoke muscle alloy wheel (235 mm chunky radial tyre!)
        t, r_out = .118, MARGINAL_R
        tire = [(.088, .184), (t, .212), (t, .265), (.106, .292), (.076, r_out)]
        parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[:0:-1]] + [(.003 - tire[0][0], tire[0][1] - .006)])], 28)]
        # Closed outward-facing barrel: dark satin recessed face -> deep polished outer rim lip -> solid inner backing plate
        parts.append(spin([
            (.018, 0, None), (.018, .162, TRIM), (.024, .168, RIM),
            (.068, .170, CHROME), (.088, .182, CHROME), (.092, .188, CHROME),
            (.086, .188, CHROME), (-.085, .182, TRIM), (-.085, 0, TRIM),
        ], 28))
        for i in range(5):
            a = math.tau * i / 5.0
            ca, sa = math.cos(a), math.sin(a)
            pts = [(.038, .042 * ca, .042 * sa), (.028, .156 * ca, .156 * sa)]
            parts.append(tube([Vector(p) for p in pts], .024, RIM, 8))
            a2 = a + math.tau / 10.0
            parts.append(turned([(.001, .010), (.016, .009), (.018, 0)], 6, CHROME, (.024, .054 * math.cos(a2), .054 * math.sin(a2)), (1, 0, 0)))
        parts.append(spin([(.060, 0, None), (.060, .028, CHROME), (.048, .036, CHROME), (.022, .040, CHROME)], 16))
        for o in parts:
            finish(o, 34)
        return join("wheel", parts)

    # Stock 1967 Styled Steel / finned turbine wheel cover with crisp single-skin thin whitewall tyre
    t, r_out = .090, STOCK_R
    tire_prof = [
        (.066, .182, None), (.084, .200, TIRE), (.089, .212, TIRE),
        (.090, .214, PLATE), (.090, .228, PLATE), (.089, .230, TIRE),
        (t, .258, TIRE), (.080, .288, TIRE), (.054, r_out, TIRE),
        (-.054, r_out, TIRE), (-.080, .288, TIRE), (-t, .258, TIRE),
        (-t, .210, TIRE), (-.066, .182, TIRE), (-.063, .176, TIRE),
    ]
    parts = [spin(tire_prof, 28)]
    # Bright polished outer trim ring + finned dish hubcap + dark red/chrome center cap
    parts.append(spin([
        (.074, 0, None), (.074, .024, RED), (.070, .034, CHROME), (.056, .046, CHROME),
        (.044, .115, RIM), (.054, .148, RIM), (.064, .168, CHROME), (.070, .180, CHROME),
        (.066, .185, CHROME), (-.060, .180, TRIM), (-.060, 0, TRIM),
    ], 28))
    # Radial turbine fins on the wheel cover (16 clean crisp ribs)
    for i in range(16):
        a = math.tau * i / 16.0
        ca, sa = math.cos(a), math.sin(a)
        parts.append(tube([Vector((.056, .048 * ca, .048 * sa)), Vector((.058, .156 * ca, .156 * sa))], .0055, CHROME, 4))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


# --- Distant traffic LODs (`far` <= 3000 tris, `tiny` <= 1800 tris) --------------------------

def traffic(level):
    far = level == "far"
    stations = [REAR, -2.18, -1.65, -1.40, -1.08, -.78, .55, 1.45, 2.05, FRONT] if far else [REAR, -2.15, -1.45, -1.05, .55, 1.85, FRONT]
    parts, hull = CAR.light(level, stations)
    # Front grille black recess + chrome surround + headlamps (+ Cibié lamps on marginal)
    parts.append(decal(hull, FROM_FRONT, mirror_x([(0.0, .748), (.530, .746), (.516, .558), (0.0, .556)]), TRIM, .010))
    parts.append(decal(hull, FROM_FRONT, mirror_x([(0.0, .664), (.512, .664), (.512, .640), (0.0, .640)]), CHROME, .014))
    parts.append(decal(hull, FROM_FRONT, mirror_x([(0.0, .692), (.110, .692), (.110, .612), (0.0, .612)]), CHROME, .016))
    for s in SIDES:
        parts.append(decal(hull, FROM_FRONT, [(s * .722 + .084 * math.cos(a), .648 + .084 * math.sin(a)) for a in np.linspace(0, math.tau, 10, endpoint=False)], LAMP, .012))
        if MARGINAL:
            parts.append(decal(hull, FROM_FRONT, [(s * .310 + .082 * math.cos(a), .650 + .082 * math.sin(a)) for a in np.linspace(0, math.tau, 8, endpoint=False)], LAMP, .016))
        # Rear triple tail lamps + reverse lamps
        for cx in (.525, .622, .718):
            parts.append(decal(hull, FROM_BACK, [(s * (cx - .030), .582), (s * (cx + .030), .582), (s * (cx + .030), .746), (s * (cx - .030), .746)], TAIL, .014))
        if far:
            parts.append(decal(hull, FROM_BACK, [(s * .615 + .034 * math.cos(a), .412 + .034 * math.sin(a)) for a in np.linspace(0, math.tau, 6, endpoint=False)], PRESSED, .012))
            parts.append(decal(hull, SIDE_R if s > 0 else SIDE_L, [(-.93, .250), (.92, .250), (.92, .282), (-.93, .282)], CHROME, .012))
            parts.append(decal(hull, SIDE_R if s > 0 else SIDE_L, [(-.66, .45), (-.83, .45), (-.83, .69), (-.66, .69)], TRIM, .010))
    # Central fuel cap + front & rear plates
    parts.append(decal(hull, FROM_BACK, [(.065 * math.cos(a), .664 + .065 * math.sin(a)) for a in np.linspace(0, math.tau, 8, endpoint=False)], CHROME, .014))
    plate_ = lambda y, z, h, w: sheet([[Vector((x, y, z + q)) for q in (-h, h)] for x in (-w, w)], TRIM, (0, 1 if y < 0 else -1, 0))
    out = [o for o in parts if o] + bumper(True, level) + bumper(False, level) + [plate_(2.275, .362, .052, .20), plate_(-2.225, .405, .054, .20)]
    if DROP:
        for o in out:
            for v in o.data.vertices:
                v.co.z -= DROP
    return out


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    parts += sides(skin)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    if DROP:
        for o in parts + panes:
            for v in o.data.vertices:
                v.co.z -= DROP
    return done(parts, panes, wheel())


def bright(p):
    if abs(p.x) > .55 and p.z > .42 and (p.y > 1.90 or p.y < -2.05):
        return .60
    if p.y > 2.10 and .54 < p.z < .78:
        return .55
    if p.y < -2.12 and .54 < p.z < .80:
        return .55
    if abs(p.x) < .12 and .140 < math.hypot(p.y, p.z) < .188:
        return .35
    return 0


def export(marginal=False):
    global MARGINAL, DROP
    MARGINAL = marginal
    DROP = .032 if marginal else 0.0
    name = "mustang_marginal" if marginal else "mustang"
    track = MARGINAL_TRACK if marginal else STOCK_TRACK
    rad = MARGINAL_R if marginal else STOCK_R
    tyre_w = .235 if marginal else .180
    CAR.lips = (None, None) if marginal else (CHROME, CHROME)
    run(Spec(name, AXLE, rad, tyre_w, track, .184, lambda p: True, lift=.014,
             far_only=traffic, disc=RIM if marginal else CHROME, far_glass=False, bright=bright), build)


if __name__ == "__main__":
    export(marginal=False)
