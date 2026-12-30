"""Talbot Horizon GL of 1982, the five-door hatchback with the engine of 1,442 cc. Run as in carkit.py.

Measured in fourteen photos at once (both sides, straight from the front and from behind, and all four quarters). What makes the shape: a short,
raked nose with big square lamps and their indicators around the corner; one dark line along the whole flank; a tall cabin whose rear windows end
in a point; a long, straight tailgate with a level lip over upright lamps; flared wheel arches, and chrome bumpers with black ends.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from classic_wheels import spin
from family import *

AXLE, TRACK, RADIUS = 1.260, (.706, .699), .277
SEAT_AT = (.335, -.060, .455)
RIDE = -.015    # the measured cars were new and unladen: on the street the body stands this much lower on its wheels than it is drawn
FRONT, REAR = 1.918, -1.936
NOSE, STERN = 1.50, -1.60    # from here on the stations are swept back (or forward) towards the ends
PLATE_TEXT = "3146 TB 75"

# --- Lines along the car: (y, z) or (y, x), as measured ---------------------------------------------------------------------------------
GLASS_AT = Windscreen((.517, .212, 1.357, .070, .004), (.657, .701, .963, .085, .012), (.655, .835, .100), ((.692, .963), (.558, 1.360)), .026, (.040, .034), ahead=.30)
# Behind the roof the middle of the tailgate comes down in a nearly straight slope (it runs on under the window) and turns into the upright tail over a soft edge.
OVER = (-1.250, 1.3555), (-1.220, 1.3765), (-1.190, 1.398), (-1.155, 1.417), (-1.10, 1.430), (-1.0, 1.438), (-.80, 1.444), (-.50, 1.446), (-.20, 1.443), (0, 1.436), (.10, 1.428), (.20, 1.412), (.25, 1.392), (.30, 1.365)
SHEET = Curve((-2.0, .820), (-1.892, .902), (-1.84, .9446), (-1.70, 1.0422), (-1.50, 1.1816), (-1.30, 1.3210), *OVER)
ROOF = Curve((-1.936, .838), (-1.933, .849), (-1.926, .8615), (-1.916, .8745), (-1.904, .8880), (-1.892, .9005), (-1.878, .9135), (-1.84, .9446), (-1.70, 1.0422), (-1.50, 1.1816), (-1.30, 1.3210), *OVER)
CROWN = Curve((-1.93, .043), (-1.84, .038), (-1.70, .029), (-1.50, .017), (-1.40, .012), (-1.30, .010), (-1.20, .010), (-1.15, .012))    # how much lower it lies .575 m beside the middle
HOOD = Curve((.70, .984), (.82, .985), (.95, .981), (1.05, .976), (1.25, .960), (1.40, .941), (1.56, .915), (1.69, .889), (1.78, .866), (1.822, .852))
CREASE = Curve((-1.85, .803), (-1.2, .810), (0, .814), (.40, .813), (.75, .808), (1.0, .803), (1.40, .792), (1.74, .778))
# Half width at the fullest line of the flank, a hand below the crease.
WIDTH = Curve((-1.90, .722), (-1.85, .734), (-1.75, .7475), (-1.6, .760), (-1.3, .775), (-1.0, .783), (-.5, .787), (0, .787), (.4, .784), (.754, .777), (1.0, .768), (1.3, .754), (1.5, .739), (1.6, .729), (1.7, .714), (1.76, .704), (1.80, .694))
BELOW = Curve((.30, .062), (.355, .043), (.45, .020), (.54, .009), (.61, .003), (.70, 0))    # how far the flank lies inside that line, by height
ABOVE = Curve((0, .010), (.044, .021), (.094, .037), (.134, .053), (.20, .076))              # and above the crease, by the height over it
WAIST = Curve((-1.90, .715), (-1.6, .722), (-1.45, .726), (-1.25, .718), (-1.13, .709), (-.6, .716), (-.3, .717), (.2, .713), (.5, .705), (.7, .698), (.9, .692))   # half width at the foot of the windows
EAVES = Curve((-1.25, .553), (-1.15, .557), (-.9, .572), (-.5, .580), (0, .577), (.2, .563))    # and under the gutter
FOOT_Z, EAVES_Z = .955, 1.360
BOTTOM = Curve((REAR, .335), (-1.60, .330), (-1.50, .300), (1.50, .300), (1.60, .315), (FRONT, .302))
# How far the face lies behind its foot below the lamps, by height, and the tail behind the lip.
FACE = Curve((.29, .070), (.33, .052), (.42, .040), (.46, .030), (.50, .012), (.56, .004), (.60, 0), (.69, .020), (.770, .041), (.780, .043), (.80, .049), (.825, .059), (.845, .076), (.853, .090))
STEP = Curve((.33, .150), (.36, .115), (.42, .085), (.50, .050), (.545, .016), (.560, .010), (.602, .009), (.610, .019), (.772, .019), (.781, .012), (.787, .003), (.800, 0), (.840, 0), (.862, .004))


def soft(t, r):
    """max(t, 0) with a rounded corner."""
    return 0 if t < -r else t if t > r else (t + r) ** 2 / (4 * r)


def lean(x, z):
    """How far the nose lies behind FRONT: raked, bowed, and cut off at the corners where the indicators are."""
    a = abs(x)
    return FACE(z) + .125 * a * a + 1.12 * soft(a - .632, .014)


BOW = .068    # the tail lies further forward at its sides, by this much times x squared


def tilt(x, z):
    """The same for the tail."""
    a = abs(x)
    return STEP(z) + BOW * a * a + .62 * soft(a - .664, .016 + .016 * smooth(.785, .825, z))


def ends(x, y, z):
    """Where a station lies once nose and tail are swept."""
    if y > NOSE:
        return y - ((y - NOSE) / (FRONT - NOSE)) ** 1.5 * lean(x, z)
    return y + ((STERN - y) / (STERN - REAR)) ** 1.5 * tilt(x, z) if y < STERN else y


def warp(x, y, z):
    return x, ends(x, y, z), z


def station(y, z, x=0.0):
    """The station of a measured point."""
    s = y
    for _ in range(30):
        s = min(s + (y - ends(x, s, z)) * .7, FRONT) if y > 0 else max(s + (y - ends(x, s, z)) * .7, REAR)
    return s


def true(curve):
    """Half width at a station for the line x(y) that a view from above shows."""
    def x(y, z):
        w = curve(y, z)
        if y < STERN or y > NOSE:
            for _ in range(14):
                w = curve(ends(w, y, z), z)
        return w
    return x


LOW = true(lambda y, z: WIDTH(y) - BELOW(z))
HIGH = true(lambda y, z: WIDTH(y) - ABOVE(z - CREASE(y)))


def ledge(y):
    """How much of the narrow shelf below the windows there is: behind the rear doors and on the wings the skin runs on evenly."""
    return smooth(-1.36, -1.16, y) * (1 - smooth(.62, .80, y))


def pane(z):
    """Half width beside the windows: a plane that leans in, hardly bulged."""
    def x(y):
        t = (z - FOOT_Z) / (EAVES_Z - FOOT_Z)
        return WAIST(y) + (EAVES(y) - WAIST(y)) * t + .020 * t * (1 - t)
    return x


HATCH = [(-1.160, 1.366), (-1.40, 1.183), (-1.60, 1.030), (-1.80, .878), (-1.848, .829)]    # the joint beside the hatch, from the side
ALONG = Curve(*HATCH[::-1])
INWARD = Curve((-1.90, .712), (-1.845, .7235), (-1.72, .7045), (-1.65, .685), (-1.54, .654), (-1.39, .612), (-1.16, .5435))    # and how far from the middle it lies
KNOWN = {}


def joint_at(y):
    """(x, z) of the joint beside the hatch at a station."""
    if ("joint", y) not in KNOWN:
        z = .95
        for _ in range(14):
            t = ends(INWARD(y), y, z)
            for _ in range(3):
                t = ends(INWARD(t), y, z)
            z = ALONG(t)
        KNOWN["joint", y] = INWARD(t), z
    return KNOWN["joint", y]


def beside_hatch(y):
    """Half width of the flank above its crease, for any height. Behind the rear door the skin turns in more and more, up to the joint of the hatch."""
    t = smooth(-1.15, -1.30, y)
    foot, ledge_ = HIGH(y, .895), HIGH(y, .9435) * ledge(y) + pane(.9435)(y) * (1 - ledge(y))
    door = lambda z: HIGH(y, z) if z < .895 else pane(z)(y) if z > .9435 else foot + (ledge_ - foot) * (z - .895) / .0485
    if not t:
        return door
    (x, end), low = joint_at(y), CREASE(y)
    wide = HIGH(y, low)
    x, p = min(x, wide - .001), 1.25 + .55 * smooth(-1.20, -1.46, y)

    def quarter(z):
        u = max((z - low) / (end - low), 0)
        return wide - (wide - x) * (u ** p if u < 1 else 1 + p * (u - 1))
    return quarter if t >= 1 else lambda z: door(z) + (quarter(z) - door(z)) * t


def brink(y):
    """The height of the edge between flank and top at a station, and where the side ends below it: at the joint of the hatch, which has a facet of its own from there on."""
    if y not in KNOWN:
        x, lo, hi = beside_hatch(y), .78, 1.6
        for _ in range(26):
            z = (lo + hi) / 2
            lo, hi = (z, hi) if top(x(z), y) > z else (lo, z)
        KNOWN[y] = lo, lo - min(max(lo - joint_at(y)[1], .012), .085)
    return KNOWN[y]


def shelf_of(z, share=None):
    """Height of a row above the crease. Behind the doors the rows share the room below the joint of the hatch, so that none runs into it.
    share: how far up between the shelf and the joint."""
    def h(y):
        t = smooth(-.85, -1.02, y)
        if not t:
            return z
        c, end = CREASE(y), brink(y)[1] - .009
        room = min(1, max((end - c) / (.953 - c), .3))
        low = c + (min(z, .953) - c) * room
        return z + ((low if share is None else max(low + (end - low) * share, low + .004)) - z) * t
    return h


def rows():
    out = []
    for z, n, fine in ((BOTTOM, 1, False), (lambda y: BOTTOM(y) + .018, 1, True), (.36, 1, False), (.42, 1, True), (.48, 1, False), (.545, 1, False), (.575, 1, True), (.606, 1, False), (.66, 1, True), (.715, 1, False)):
        out.append(Line(z, (lambda z: lambda y: LOW(y, at(z, y)))(z), n, False, fine))
    for h, d, crease, fine in ((-.034, .0010, False, False), (-.018, .0022, False, True), (-.006, .0055, False, True), (-.0015, .0100, True, False)):
        out.append(Line(lambda y, h=h: CREASE(y) + h, lambda y, h=h, d=d: LOW(y, .70) - d, 1, crease, fine))
    for z, share, n, crease, fine in ((.850, None, 2, False, False), (.895, None, 2, False, True), (.9435, None, 1, True, False), (.9530, None, 3, True, False), (1.09, .36, 3, False, False), (1.24, .74, 2, False, False),
                                      (1.335, 1, 1, False, True)):
        h = shelf_of(z, share)
        out.append(Line(h, (lambda h: lambda y: beside_hatch(y)(h(y)))(h), n, crease, fine))
    return out + [Line(1.44, pane(1.44), 1)]


# --- Seen from above -------------------------------------------------------------------------------------------------------------------
FOLD = Curve((.80, .582), (1.05, .570), (1.2, .561), (1.35, .551), (1.5, .542), (1.65, .535), (1.84, .530))      # the raised lines of the bonnet
JOINT = Curve((.80, .656), (.90, .666), (1.1, .662), (1.3, .652), (1.5, .647), (1.69, .633), (1.84, .619))       # its joint with the wings
SAG = Curve((.80, .034), (1.05, .038), (1.25, .046), (1.5, .042), (1.65, .034), (1.75, .024), (1.84, .012))      # how far it falls from the middle to the line
FALL = Curve((.80, .062), (.90, .066), (1.3, .068), (1.5, .061), (1.69, .049), (1.80, .032), (1.84, .020))       # and to the joint


def hood(a, y):
    """Height of bonnet and wings at a place seen from above."""
    c, j, s, f = FOLD(y), JOINT(y), SAG(y), FALL(y)
    inner, outer = s * (a / c) ** 2, s + (f - s) * (a - c) / (j - c)
    t = smooth(c - .012, c + .012, a)
    return HOOD(y) - (inner + (outer - inner) * t) - (.10 + .34 * smooth(1.60, 1.75, y)) * soft(a - j, .008)


def top(x, y):
    a = abs(x)
    if y > .55:
        at_ = y
        for _ in range(8 if y > NOSE else 0):
            at_ = ends(a, y, hood(a, at_))
        return hood(a, at_)
    drop = .030 * (a / .5) ** 2 + .9 * max(a - .46, 0) ** 2
    t = smooth(-1.08, -1.24, y)
    if not t:
        return ROOF(y) - drop
    # One even sheet, though its stations bow forward with the tail. The edge above the lamps is softest in the middle.
    c = rear_y(y)
    q = c + BOW * a * a * max((STERN - y) / (STERN - REAR), 0) ** 1.5
    return SHEET(q) - drop * (1 - t) - CROWN(q) * (a / .575) ** 2 * t - (SHEET(c) - ROOF(c)) * max(1 - .75 * (a / .66) ** 2, .2)


def slope(x, y):
    """Height of the tailgate's sheet at a place seen from above."""
    return SHEET(y) - CROWN(y) * (x / .575) ** 2


def rear_y(s):
    if s > STERN:
        return s
    y = s
    for _ in range(12):
        y = ends(0, s, ROOF(y))
    return y


CORNER_W = Curve((REAR, .034), (-1.90, .044), (-1.80, .056), (-1.60, .058), (-1.28, .056), (-1.16, .046), (-.9, .046), (.10, .046), (.30, .030), (.8, .030), (1.4, .026), (1.75, .020), (FRONT, .012))
CORNER_Z = Curve((-1.16, .040), (.10, .040), (.30, .028), (.8, .028), (1.4, .024), (1.75, .018), (FRONT, .012))
BESIDE = Curve((-1.905, .686), (-1.86, .655), (-1.80, .622), (-1.744, .608), (-1.625, .600), (-1.495, .583), (-1.35, .561), (-1.277, .541), (-1.232, .513), (-1.18, .500))    # where the facet beside the hatch begins, just outside the window's hollow
BEVEL = Curve((-1.92, .55), (-1.82, .75), (-1.28, .75), (-1.12, 0))


def corner(y):
    """Width and height of the rounding between flank and top; at the hatch it is the facet beside its joint."""
    if y > -1.06:
        return CORNER_W(y), CORNER_Z(y)
    edge, end = brink(y)
    t = smooth(-1.06, -1.18, y)
    x = beside_hatch(y)(edge)
    wide = min(max(x - BESIDE(ends(x, y, edge)), .020), .090)
    return CORNER_W(y) + (wide - CORNER_W(y)) * smooth(-1.17, -1.24, y), CORNER_Z(y) + (edge - end - CORNER_Z(y)) * t


def across(y):
    """Columns of the top. On the bonnet some of them follow the raised line and the joint."""
    if y <= GLASS_AT.sill:
        return [0, .03, .06, .10, .15, .20, .26, .34, .44, .56, .70, .85, 1]
    x = COACH.flank(y)
    wide = x(COACH.edge(y, x)) - CORNER_W(y)
    c, j = FOLD(y), JOINT(y)
    return [0, *(max(1 - a / wide, .010 * (i + 1)) for i, a in enumerate((j + .008, j - .008, (c + j) / 2, c + .014, c, c - .014, c - .06, .38, .26, .13))), 1][:12] + [1]


STATIONS = [*np.linspace(REAR, -1.90, 6), -1.885, -1.865, *np.linspace(-1.84, -1.30, 19), *np.linspace(-1.28, -1.08, 9), *np.linspace(-1.02, .10, 17), .15, .19, .22, .25, .272,
            .80, .83, .86, .90, *np.linspace(.95, 1.45, 11), *np.linspace(1.50, 1.80, 11), 1.825, 1.845, 1.862, 1.876, 1.888, 1.898, 1.906, 1.912, FRONT]
COACH = Coach(STATIONS, rows(), top, corner, across, warp, .006, .008, bevel=BEVEL, screen=GLASS_AT)
COACH.valley = "flat"


def under_lip():
    """Columns of the tail's end panel right below those of the tailgate: where they lay beside each other, the lip above the lamps looked rippled."""
    half = COACH.half(REAR, .008)
    lid = half[-len(COACH.columns(REAR)) - 4:]    # and the rounded corner beside them
    return [p.x / half[-len(lid) - 1].x for p in lid[::-1] if p.x > 1e-6] + [1]


COACH.cols = {None: (under_lip(), [.2, .4, .6, .75, .84, .88, .91, .94, .97, 1]), "far": ([.90, 1], [.89, 1]), "tiny": ([.92, 1], [.89, 1])}

# --- Openings, from the side ---------------------------------------------------------------------------------------------------------
ARCH_F = smooth_line([(1.602, .20), (1.602, .33), (1.594, .41), (1.576, .48), (1.542, .545), (1.490, .597), (1.420, .637), (1.340, .661), (1.240, .667), (1.140, .656), (1.070, .626), (1.010, .581), (.965, .526), (.935, .460), (.915, .380), (.905, .305), (.903, .20)], 3)
# The rear one is a single even arc. Behind LIP_END a pressed lip stands on the wing and ends there in a step. Ahead of it the door ends in a painted strip as wide
# as a finger, and a black filler as thick as the lip closes the rest down to the sill: three lines from the sill to the step, traced on photos laid flat on the car's side.
LIP_END = -1.130
OPENING = [(-.889, .20), (-.889, .30), (-.890, .333), (-.894, .375), (-.905, .419), (-.923, .466), (-.945, .505), (-.974, .543), (-1.010, .577), (-1.052, .608), (-1.093, .632), (LIP_END, .648)]
FILLER = [(-.884, .30), (-.886, .333), (-.888, .375), (-.898, .423), (-.914, .472), (-.932, .521), (-.959, .569), (-.991, .610), (-1.020, .639), (-1.055, .664), (-1.087, .682)]
DOOR_EDGE = [(-.870, .3575), (-.871, .379), (-.882, .429), (-.895, .481), (-.914, .530), (-.939, .577), (-.968, .621), (-1.000, .656), (-1.034, .681), (-1.067, .701)]
ARCH_B = smooth_line(OPENING + [(-1.170, .6535), (-1.215, .6565), (-1.270, .657), (-1.360, .650), (-1.440, .625), (-1.500, .585), (-1.546, .533), (-1.578, .478), (-1.595, .42), (-1.602, .33), (-1.602, .20)], 3)
FLARE_F = smooth_line([(1.622, .33), (1.624, .46), (1.606, .565), (1.555, .645), (1.470, .702), (1.365, .737), (1.255, .749), (1.150, .738), (1.055, .700), (.978, .635), (.928, .550), (.904, .455), (.892, .33)], 4)
FLARE_B = smooth_line([DOOR_EDGE[-1], (-1.120, .716), (-1.200, .731), (-1.300, .737), (-1.400, .727), (-1.480, .702), (-1.545, .655), (-1.590, .590), (-1.612, .500), (-1.618, .42), (-1.618, .33)], 4)
# The middle of the black seals.
DOOR_GLASS = [(-.190, .965, .010), (.560, .965, .010), (.150, 1.330, .025), (-.256, 1.342, .010)]
REAR_GLASS = [(-1.130, .965, .012), (-.342, .965, .010), (-.364, 1.342, .010), (-.882, 1.332, .022), (-1.150, 1.082, .050), (-1.158, 1.040, .040)]
SIDE_GLASS = [DOOR_GLASS, REAR_GLASS]
SCREEN = GLASS_AT.outline()
# The rear window lies in a hollow of the tailgate, with a painted frame that slopes down to its seal. Both lines are seen from above: where the slope begins, and the middle of the seal.
CREST = smooth_line([(0, -1.195), (.30, -1.199), (.443, -1.208), (.505, -1.232), (.535, -1.277), (.554, -1.35), (.576, -1.495), (.593, -1.625), (.600, -1.690), (.598, -1.744), (.580, -1.787), (.540, -1.808), (.445, -1.822), (.20, -1.838), (0, -1.842)], 3)
SEAL, WIDE = rounded(mirror_x([(0, -1.204, .5), (.28, -1.2065, .3), (.489, -1.216, .045), (.5405, -1.473, .6), (.5855, -1.741, .055), (.40, -1.770, .3), (.20, -1.788, .3), (0, -1.794, .5)]), .05, 5), .019


def bed(x, y, d=0.0):
    """A point on the surface of the rear window, d above it. It lies flatter than the sheet around it: 4 cm deep in the upper corners, 1.5 at the foot."""
    return Vector((x, y, .966 + .671 * (y + 1.79) - .112 * x * x + d))


def from_behind(line, height=slope):
    """An outline seen from above as a surface shows it from behind."""
    return [Vector((p[0], height(p[0], p[1]))) for p in line]


BACKLIGHT = from_behind(SEAL)


def wider(line, grown):
    """The opening behind the pressed lip of an arch: a little larger than the lip, or its paint shows below it in the simplified versions. grown(y): by how much."""
    pts = [Vector(p[:2]) for p in line]
    out = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        out.append(tuple(p + Vector((t.y, -t.x)) * grown(p.x)))
    return out


def behind_filler(y):
    """How much larger the hole is at the rear: up to the painted strip, so that no paint lies under the black filler."""
    return .017 + (float(np.interp(-y, (.890, .894, .923, .974, 1.052, -LIP_END), (.003, .010, .024, .044, .058, .058))) - .017) * smooth(-1.175, LIP_END, y)


HOLES = wider(ARCH_F, lambda y: .017), wider(ARCH_B, behind_filler)
CAR = Family(COACH, HOLES, SIDE_GLASS, SCREEN, BACKLIGHT, (-1.66, .62, .270, (-.86, .60)), .455, None, (.018, .026, .024), (None, None), .02, .05, lips=(None, None), rubber=(TIRE, TIRE), sunken=lambda skin: hollow(skin))
FRONT_DOOR = [(.196, 1.352), (.400, 1.172), (.500, 1.083), (.620, .966), (.676, .915), (.715, .870), (.740, .820), (.753, .760), (.757, .66), (.754, .56), (.742, .46), (.720, .365), (.707, .312)]
MIDDLE = [(-.272, .955), (-.270, .900), (-.264, .806), (-.262, .60), (-.266, .45), (-.272, .358)]
POST = [(-.324, 1.352), (-.306, .960), (-.224, .960), (-.294, 1.352)]
REAR_DOOR = [(-.897, 1.352), (-1.00, 1.268), (-1.10, 1.176), (-1.160, 1.112), (-1.188, 1.075), (-1.198, 1.042), (-1.194, 1.008), (-1.180, .970), (-1.163, .935), (-1.112, .812), (-1.089, .752), DOOR_EDGE[-1]]
GUTTER = [(-1.150, 1.354), (-1.00, 1.362), (-.60, 1.372), (-.30, 1.374), (0, 1.370), (.120, 1.365), (.200, 1.358)]

# --- Openings, from the front and from behind -------------------------------------------------------------------------------------------
HEADLAMP = [(.367, .608), (.6225, .610), (.6175, .7735), (.367, .7715)]
GRILLE = [(0, .7745), (.3625, .7745), (.3625, .606), (0, .606)]
FLASHER_Z, LAMP_Z = (.609, .772), (.6135, .777)
PLATE_BAY = [(-.286, .632), (.286, .632), (.286, .777), (-.286, .777)]


def shell(parts, panes):
    dark = [(TRIM, lambda c, n, z: c.y > 1.78 and .545 < c.z and z < .611), (TIRE, GLASS_AT.scuttle(.30))]

    def more(skin):
        return [pocket(skin, FROM_FRONT, rounded(mirror_x([(0, .7760), (.6275, .7760), (.6275, .6060), (0, .6060)]), .006), .045, TRIM, .05), pocket(skin, FROM_BACK, rounded(PLATE_BAY, .010), .013, PAINT, .05)]
    skin = CAR.shell(parts, panes, more, dark[:1])
    window_frame(parts[0], skin)
    parts += both(sides(skin))
    # The size of the engine on both wings, not mirrored, or the left one reads backwards.
    for f in (SIDE_R, SIDE_L):
        parts += badges.label(badges.spot(skin, f, (.850, .612), True), .042, .042, "1.5", RIM, TRIM, .020, .029, rim=RIM, lift=.0022, bold=.03)
    parts += fuel_flap(skin) + bonnet(skin) + tailgate(skin) + wipers(skin) + heating()
    return skin


def kept(o, mark=None):
    """Marks the faces of a part (UV.y, 3 to 5, which the game doesn't read) for the version from 16 to 68 m: the simplifier follows the border between two marks and
    can't remove a point where three meet. So handles, mirror and lamps keep their corners, and the arches stay round. mark(face): without it a box is marked by the way its faces look."""
    if mark is None:
        turn = o.matrix_world.to_3x3()

        def mark(p):
            n = turn @ p.normal
            return 3 + max(range(3), key=lambda i: abs(n[i]))
    o.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [mark(p) for p in o.data.polygons])
    return o


def beside(skin, p):
    """Half width of the skin at a point of the side view, or right above it if the body ends higher."""
    for k in range(30):
        hit = SIDE_R.shoot(skin, (p[0], p[1] + .004 * k))
        if hit and hit[0].x > .62:
            return hit[0].x
    return .75


def evenly(line, k):
    """k points along a line, at even distances."""
    pts = [Vector(p[:2]) for p in line]
    d = np.concatenate([[0], np.cumsum([(q - p).length for p, q in zip(pts, pts[1:])])])
    return [Vector((np.interp(v, d, [p.x for p in pts]), np.interp(v, d, [p.y for p in pts]))) for v in np.linspace(0, d[-1], k)]


def flare(skin, inner, outer, rise, n=26, fade=(0, 0), reach=.030, ease=.16):
    """The pressed lip of a wheel arch: it leans out evenly from a clear line on the flank to its edge and turns into the well there.
    fade: how much of it is left at the first and the last point. If nothing is lost at the first one (1), it ends there in a step."""
    def body(p, q):
        """Half width of the body from the lip's edge (0) to its foot (1): the opening is larger than the lip."""
        known = [(s, h[0].x) for s in np.linspace(0, 1, 11) for h in (SIDE_R.shoot(skin, p.lerp(q, s)),) if h and h[0].x > .62]
        return (lambda s: float(np.interp(s, [k[0] for k in known[1:]], [k[1] for k in known[1:]]))) if len(known) > 2 else lambda s: beside(skin, p.lerp(q, s))
    rows_ = []
    for i, (p, q) in enumerate(zip(evenly(inner, n), evenly(outer, n))):
        half = body(p, q)
        t = i / (n - 1)
        h = rise * (fade[0] + (1 - fade[0]) * smooth(0, ease, t)) * (fade[1] + (1 - fade[1]) * smooth(1, .84, t))
        row = []
        for s, up in ((0, -reach), (0, h * .80), (.060, h), (.35, h * .68), (.68, h * .29), (.94, h * .035 + .0006), (1.0, -.0010)):
            w = p.lerp(q, s)
            row.append(Vector((half(s) + up, w.x, w.y)))
        rows_.append(row)
    o = sheet(rows_, PAINT, SIDE_R.d)
    o.data.materials.append(mat(TIRE))    # what turns into the well lies in its shade
    for i, f in enumerate(o.data.polygons):
        f.material_index = 0 if i % (len(rows_[0]) - 1) else 1
    finish(o, 40)
    out = [kept(o, lambda f: 3 + f.index // (len(rows_[0]) - 1) // 4 % 2)]
    if fade[0] == 1:
        front = rows_[0][1:]
        o = sheet([front, [p - Vector((.012, 0, 0)) for p in front]], PAINT, Vector((0, -1, 0)))
        finish(o, 30)
        out.append(o)
    return out


def door_end(skin, rise, n=18):
    """What closes the arch between the sill and the step of its lip: the painted strip along the edge of the door, and the black filler, a little lower."""
    paint, black = [], []
    for i, (p, q) in enumerate(zip(evenly(smooth_line(DOOR_EDGE, 3), n), evenly(smooth_line([(-.887, .3575)] + FILLER[2:], 3), n))):
        up = .0022 + (rise * .30 - .0022) * i / (n - 1)
        row = []
        for s, h in ((.10, -.0010), (.15, .0008), (.55, up * .55), (1, up), (1, up - .012)):
            w = p.lerp(q, s)
            row.append(Vector((beside(skin, w) + h, w.x, w.y)))
        paint.append(row)
    for i, (p, q) in enumerate(zip(evenly(smooth_line(FILLER, 3), n), evenly(smooth_line(OPENING[1:], 3), n))):
        t = i / (n - 1)
        low = max(.0010, .0022 + (rise * .30 - .0022) * t - .0036)
        high = .0060 + (rise * .84 - .0060) * t
        row = []
        for s, h in ((-.02, low - .006), (0, low), (.5, low + (high - low) * .55), (.93, high), (1, high * .8), (1, -.032)):
            w = p.lerp(q, s)
            row.append(Vector((beside(skin, w) + h, w.x, w.y)))
        black.append(row)
    out = []
    for rows_, material in ((paint, PAINT), (black, TIRE)):
        o = sheet(rows_, material, SIDE_R.d)
        finish(o, 45)
        across = len(rows_[0]) - 1
        out.append(kept(o, lambda f: 3 + f.index // across // 3 % 2))
    return out


def part_of(line, y0, y1):
    return [p for p in line if min(y0, y1) <= p[0] <= max(y0, y1)]


def sides(skin):
    """Everything on the right flank that the left one has too."""
    p = on(skin, SIDE_R)
    out = flare(skin, [q for q in ARCH_F if q[1] >= .328], FLARE_F, .026, 30, (.35, .35))
    out += flare(skin, [q for q in ARCH_B if q[0] <= LIP_END + .0005 and q[1] >= .328], FLARE_B, .026, 26, (1, .35)) + door_end(skin, .026)
    # The crease, the joints of the doors and the painted wedge between them.
    out.append(ribbon(skin, SIDE_R, [(y, CREASE(y) - .0012) for y in np.linspace(1.742, -1.842, 70)], .0048, TRIM, .0014, step=.05))
    out += [seam(skin, SIDE_R, line, .0048, step=.035) for line in (FRONT_DOOR, MIDDLE, REAR_DOOR)]
    out += [seam(skin, SIDE_R, POST[:2], .0060, n=0), seam(skin, SIDE_R, POST[2:], .0060, n=0), seam(skin, SIDE_R, POST[1:3], .0070, n=0), seam(skin, SIDE_R, smooth_line(DOOR_EDGE, 4), .0040, n=0, step=.03)]
    out.append(seam(skin, SIDE_R, [(.722, .3575), DOOR_EDGE[0]], .0036, n=0, step=.05))
    # The post of the quarter light, and the black gutter.
    out.append(ribbon(skin, SIDE_R, [(-.868, .972), (-.881, 1.330)], .024, TRIM, .0006, step=.06, crown=.004))
    out.append(strip(skin, SIDE_R, eaves(COACH, GUTTER, .010), .015, .008, TRIM, .05))
    out.append(ribbon(skin, SIDE_R, COACH.post(.016, .04, .95, 9), .0065, TIRE, .0020, step=.05))
    # Handles: a black flap over a hollow in the paint. The lock stands above the front one.
    out += handle(skin, -.085) + handle(skin, -.968)
    out.append(lock(skin, -.148, .853, .0105))
    # Rubbing strips: on each door, and a short piece on the wing.
    for y0, y1 in ((.930, .764), (.748, -.256), (-.270, -.904)):
        out.append(strip(skin, SIDE_R, [(y0 + (y1 - y0) * t, STRIP(y0 + (y1 - y0) * t)) for t in np.linspace(0, 1, max(2, int(abs(y1 - y0) / .12)))], .034, .011, TRIM, .10))
        for y, s in ((y0, -1), (y1, 1)):
            at_, nor, _ = SIDE_R.shoot(skin, (y + s * .0015, STRIP(y)))
            out.append(box(at_ + nor * .004, (.012, .0030, .033), TRIM, .001, 1))
    return out


STRIP = Curve((-.95, .5190), (0, .5270), (.95, .5300))


def handle(skin, y):
    z = CREASE(y) - .0010
    at_, nor = SIDE_R.shoot(skin, (y, z - .004))[:2]
    cup = rounded([(y - .050, z - .062), (y + .046, z - .062), (y + .060, z - .012), (y - .064, z - .012)], .016)
    tip = (0, .10, 0)
    return [patch("cup", skin, SIDE_R, cup, PAINT, .0012, .02), ribbon(skin, SIDE_R, cup, .005, PAINT, .0006, True, .02, .0024),
            patch("cup", skin, SIDE_R, rounded([(y - .050, z - .040), (y + .046, z - .040), (y + .058, z - .010), (y - .062, z - .010)], .010), TIRE, .0022, .02),
            kept(box(at_ + nor * .0125, (.024, .158, .029), TRIM, .005, 1, rot=tip))]


def fuel_flap(skin):
    """On the right only."""
    line = rounded([(-1.452, .861), (-1.309, .863), (-1.316, .990), (-1.457, .989)], .026)
    return [ribbon(skin, SIDE_R, line, .0046, TRIM, .0014, True, .016), patch("notch", skin, SIDE_R, rounded([(-1.474, .921), (-1.452, .921), (-1.452, .935), (-1.474, .935)], .005), TRIM, .0018, .02)]


def bonnet(skin):
    """Joints, raised lines, louvres and the aerial."""
    side = [GLASS_AT.between(1, .652), (.664, .90), *((JOINT(y), y) for y in np.linspace(1.0, 1.72, 13)), (.6240, 1.768), (.6215, 1.800)]
    out = both([seam(skin, FROM_TOP, side, .0052, step=.035), ribbon(skin, FROM_TOP, [(FOLD(y), y) for y in np.linspace(.95, 1.77, 18)], .016, PAINT, .0002, step=.04, crown=.0014)])
    out.append(seam(skin, FROM_TOP, GLASS_AT.across(1, .652), .0052, n=0, step=.05))
    out += both([seam(skin, FROM_FRONT, [(.6215, FROM_TOP.shoot(skin, (.6215, 1.803))[0].z + .002), (.6215, .815), (.6225, .7765)], .0052, n=0)])
    for k in SIDES:
        for i in range(15):
            x = k * (.072 + .0170 * i)
            y = GLASS_AT.y(2, x)
            out.append(ribbon(skin, FROM_TOP, [(x, y + .012), (x, y + .046)], .0085, TIRE, .0012, step=.1))
    at_, nor, _ = FROM_TOP.shoot(skin, (0, .195))
    return out + [turned([(-.004, .017), (.006, .015), (.020, .010), (.026, .006), (.026, 0)], 12, TRIM, at_, (0, .25, 1)), tube([at_ + Vector((0, 0, .015)), at_ + Vector((0, -.52, .40))], .0024, TRIM, 5)]


def tailgate(skin):
    """The joint beside the outline of the tail, up and over the roof."""
    out = both([seam(skin, SIDE_R, [(y, ALONG(y)) for y in np.linspace(HATCH[0][0], HATCH[-1][0], 32)] + [(-1.8515, .822), (-1.8530, .812), (-1.8530, .800)], .0054, n=0)])
    a = SIDE_R.shoot(skin, HATCH[0])[0]
    out.append(seam(skin, FROM_TOP, [(-a.x, a.y), (-.50, -1.158), (-.40, -1.156), (0, -1.155), (.40, -1.156), (.50, -1.158), (a.x, a.y)], .0054, n=3))
    return out


def crest():
    return [Vector(p) for p in mirror_x([tuple(p) for p in CREST])]


def on_metal(skin, x, y):
    """Height of the finished skin, which lies a little lower between its points than the sheet it was made from."""
    return FROM_TOP.shoot(skin, (x, y))[0].z


def hollow(skin):
    """What `Family.shell` needs for a sunken rear window: the outline of the hollow from behind, the middle of the seal, and the surface that glass and seal lie on."""
    glass = sheet([[bed(x, y) for y in np.linspace(-1.15, -1.86, 26)] for x in np.linspace(-.64, .64, 27)], GLASS, (0, .7, -.7))
    out = from_behind(crest(), lambda x, y: on_metal(skin, x, y)), from_behind(SEAL, lambda x, y: bed(x, y).z), Skin(glass)
    bpy.data.objects.remove(glass)
    return out


def window_frame(hull, skin):
    """The painted slope between the tailgate's sheet and the seal, welded to the edge of the hollow. As a piece of its own it tore away from that edge in the version from 16 m on.
    The walls of the hollow stay behind it as a dark lining."""
    ring = [Vector((p[0], p[1])) for p in SEAL]
    edges, rows, line = list(zip(ring, ring[1:] + ring[:1])), [], crest()

    def nearest(p):
        return min((a + (b - a) * max(0, min(1, (p - a).dot(b - a) / (b - a).length_squared)) for a, b in edges), key=lambda q: (q - p).length)
    for p in line:
        q = nearest(p)
        foot = q + (p - q) * min(.42 * WIDE / (p - q).length, .8)    # just under the outer edge of the rubber
        up = on_metal(skin, p.x, p.y) - slope(p.x, p.y)
        low = slope(foot.x, foot.y) + up - bed(foot.x, foot.y).z

        def at_(t, d):
            r = p.lerp(foot, t)
            return Vector((r.x, r.y, slope(r.x, r.y) + up - d))
        rows.append([at_(.18, low * .08), at_(.42, low * .35), at_(1, low + .0005), bed(q.x, q.y, -.003)])
    # Where along the outline a point of the hull lies: the number of the corner before it and the share of the way to the next.
    behind = from_behind(line, lambda x, y: on_metal(skin, x, y))

    def place(p):
        best = 1, 0
        for k, (a, b) in enumerate(zip(behind, behind[1:] + behind[:1])):
            t = max(0, min(1, (p - a).dot(b - a) / (b - a).length_squared))
            best = min(best, ((a + (b - a) * t - p).length, k + t))
        return best
    bm = bmesh.new()
    bm.from_mesh(hull.data)
    names = [m.name for m in hull.data.materials]
    paint, lining = names.index(mat(PAINT).name), names.index(mat(CABIN).name)
    on_edge = lambda e: all(place(Vector((v.co.x, v.co.z)))[0] < .0015 for v in e.verts)
    cut_ = [e for e in bm.edges if sorted(f.material_index for f in e.link_faces) == sorted((paint, lining)) and -1.9 < e.verts[0].co.y < -1.1 and on_edge(e)]
    bmesh.ops.split_edges(bm, edges=cut_)
    rim = sorted({v for e in bm.edges if e.is_boundary and e.link_faces[0].material_index == paint and -1.9 < e.verts[0].co.y < -1.1 and on_edge(e) for v in e.verts},
                 key=lambda v: place(Vector((v.co.x, v.co.z)))[1])
    assert len(rim) >= len(line), "the edge of the rear window's hollow was not found"
    # The lining keeps 2 cm behind the edge: in the simplified version it came out beside it.
    for v in {v for e in bm.edges if e.is_boundary and e.link_faces[0].material_index == lining and -1.9 < e.verts[0].co.y < -1.1 and on_edge(e) for v in e.verts if v not in rim}:
        v.co.y += .02
    n, grid = len(line), [[bm.verts.new(p) for p in row] for row in rows]
    faces, a, b, spots = [], 0, 0, [place(Vector((v.co.x, v.co.z)))[1] for v in rim]
    while a < len(rim) or b < n:
        if b == n or (a < len(rim) and (spots[a + 1] if a + 1 < len(rim) else n + spots[0]) <= b + 1):
            faces.append((rim[a], rim[(a + 1) % len(rim)], grid[b % n][0]))
            a += 1
        else:
            faces.append((rim[a % len(rim)], grid[(b + 1) % n][0], grid[b][0]))
            b += 1
    faces += [(grid[k][c], grid[(k + 1) % n][c], grid[(k + 1) % n][c + 1], grid[k][c + 1]) for k in range(n) for c in range(len(rows[0]) - 1)]
    new = [bm.faces.new(f) for f in faces]
    bm.normal_update()
    if sum(f.normal.dot(Vector((0, -.7, .7))) * f.calc_area() for f in new) < 0:
        bmesh.ops.reverse_faces(bm, faces=new)
    for f in new:
        f.material_index, f.smooth = paint, True
    bm.to_mesh(hull.data)
    bm.free()


def heating():
    """The two bright bars that feed the wires of the heated rear window."""
    return both([sheet([[bed(.4620 + .185 * (-1.262 - y) + dx, y, -.0075) for dx in (.004, .0115)] for y in np.linspace(-1.268, -1.600, 9)], YELLOW, (0, .7, -.7))])


def wipers(skin):
    p, out = on(skin, FROM_FRONT), []
    for x, reach in ((.560, -1), (-.030, -1)):
        foot = FROM_TOP.shoot(skin, GLASS_AT.between(.42, x))[0]
        a, b, c = x + reach * .29, x + reach * .455, x + reach * .620
        out += [turned([(-.004, .016), (.012, .015), (.020, .010), (.022, 0)], 12, TRIM, foot, (0, .25, 1)),
                tube([foot + Vector((0, 0, .016)), p(x + reach * .14, 1.000, .024), p(b, 1.030, .024)], .0062, TRIM, 6),
                tube([p(a, 1.000, .010), p((a + b) / 2, 1.026, .016), p(b, 1.031, .018), p((b + c) / 2, 1.028, .016), p(c, 1.004, .010)], .0052, TRIM, 5)]
    # The one at the back turns left of the middle.

    def q(x, z, d):
        lo, hi = -1.85, -1.15
        for _ in range(24):
            y = (lo + hi) / 2
            lo, hi = (y, hi) if bed(x, y).z < z else (lo, y)
        return bed(x, lo) + Vector((0, -.7, .7)) * d
    back = on(skin, FROM_BACK)
    at_, nor, _ = FROM_BACK.shoot(skin, (-.197, .911))
    out += [turned([(-.004, .015), (.014, .014), (.022, .009), (.022, 0)], 12, TRIM, at_, nor), tube([at_ + nor * .018, back(-.150, .936, .026), q(.08, 1.003, .022), q(.235, 1.020, .018)], .0060, TRIM, 6),
            tube([q(x, 1.018 - .10 * (x - .235) ** 2, .010) for x in np.linspace(.03, .44, 8)], .0052, TRIM, 5)]
    return out


# --- Nose --------------------------------------------------------------------------------------------------------------------------------
def ahead(x, z, d=0.0):
    """The even, raked face that lamps and grille lie in."""
    return Vector((x, FRONT - FACE(z) - .125 * x * x + d, z))


def around(front):
    """point(s, z, d) for a lamp that turns the corner of the nose or the tail: s metres along the outline from the plane through x = 0."""
    out, k = (lean, 1) if front else (tilt, -1)
    xs = np.linspace(.55, .735, 260)

    def table(z):
        ys = [(FRONT if front else -REAR) - out(x, z) for x in xs]
        return ys, np.concatenate([[0], np.cumsum([math.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i]) for i in range(len(xs) - 1)])]) + .55
    tables = {}

    def point(s, z, d=0.0):
        key = round(z, 4)
        if key not in tables:
            tables[key] = table(z)
        ys, long = tables[key]
        if s < .55:
            x, y, n = s, (FRONT if front else -REAR) - out(s, z), Vector((.25 * s if front else .09 * s, 1, 0))
        else:
            x, y = float(np.interp(s, long, xs)), float(np.interp(s, long, ys))
            i = min(max(int(np.searchsorted(long, s)), 3), len(xs) - 4)
            n = Vector((ys[i - 3] - ys[i + 3], xs[i + 3] - xs[i - 3], 0))
        n.normalize()
        return Vector((x + n.x * d, k * (y + n.y * d), z))
    return point


def field(point, s0, s1, z0, z1, material, lift=.004, flutes=6, rim=.0016):
    """One coloured field of a pressed lens, flat with a small edge all around, on a lamp that turns around a corner."""
    ss, zs = [s0, *np.linspace(s0 + rim, s1 - rim, flutes * 2 + 1), s1], [z0, z0 + rim, (z0 + z1) / 2, z1 - rim, z1]
    grid = [[point(s, z, 0 if i in (0, len(ss) - 1) or k in (0, 4) else lift + .0008 * (i % 2)) for k, z in enumerate(zs)] for i, s in enumerate(ss)]
    mid = (s0 + s1) / 2
    o = sheet(grid, material, point(mid, z0, 0) - point(mid, z0, .05))
    finish(o, 8)
    return kept(o, lambda f: 3 if f.index // 4 in (0, len(ss) - 2) else 4 if f.index % 4 in (0, 3) else 5)


def raised_frame(point, s0, s1, z0, z1, material):
    """The even edge of the inner part of a pressed lens."""
    line = [(s0, z0), *((s, z0) for s in np.linspace(s0, s1, 9)[1:]), (s1, (z0 + z1) / 2), *((s, z1) for s in np.linspace(s1, s0, 9)), (s0, (z0 + z1) / 2)]
    m = Vector(((s0 + s1) / 2, (z0 + z1) / 2))
    rows_ = []
    for s, z in line + line[:1]:
        q = Vector((s, z)) - m
        rows_.append([point(m.x + q.x * (1 + k / (s1 - s0)), z + math.copysign(k * .5, q.y) * (abs(q.y) > .01), d) for k, d in ((.008, .0040), (.005, .0066), (0, .0066), (-.004, .0040))])
    o = sheet(rows_, material, point(m.x, z0, 0) - point(m.x, z0, .05))
    finish(o, 30)
    return o


def face(parts, skin):
    # Grille: a flat black band above and nine thin slats, their upper edges catching the light.
    xs = np.linspace(-.3625, .3625, 9)
    parts.append(sheet([[ahead(x, z, d) for x in xs] for z, d in ((.7755, -.020), (.7750, -.006), (.7470, -.006), (.7462, -.020))], TRIM, (0, -1, 0)))
    pitch = (.7450 - .6110) / 9
    for i in range(9):
        z = .6110 + pitch * i
        slat = sheet([[ahead(x, z + h, d) for x in xs] for h, d in ((pitch - .0044, -.026), (pitch - .0046, -.0098), (pitch - .0066, -.0082), (.0012, -.0062), (.0004, -.026))], TIRE, (0, -1, 0))
        slat.data.materials.append(mat(TRIM))
        for k, f in enumerate(slat.data.polygons):
            f.material_index = 1 if k // (len(xs) - 1) == 1 else 0
        parts.append(slat)
    parts.append(sheet([[ahead(x, z, -.026) for x in xs] for z in (.6070, .7760)], TIRE, (0, -1, 0)))
    parts += badges.talbot(badges.Place(ahead(0, .6920, -.0050), (0, 1, .24)), .060, .009, RIM, TIRE)
    # Headlamps: a big clear glass with the bowl behind its middle.
    plane = lambda x, z, d: ahead(x, z, d - .0045)
    right = [area(plane, [(.360, .600), (.632, .602), (.627, .7765), (.360, .7765)], TIRE, -.016, 8, 4)]
    right += headlamp(plane)
    # The indicator turns around the corner.
    p = around(True)
    low, high = FLASHER_Z
    s0, s1 = .6320, .7585
    right += [sheet([[p(s, z, -.004) for z in (low - .004, (low + high) / 2, high + .003)] for s in np.linspace(s0 - .006, s1 + .003, 16)], TIRE, p(.7, .7, 0) - p(.7, .7, .05)), field(p, s0, s1, low, high, AMBER, .0035, 12), raised_frame(p, s0 + .012, s1 - .014, low + .010, high - .010, AMBER)]
    for z in (low + .012, high - .012):
        q, n = p(.688, z, .0050), p(.688, z, .05) - p(.688, z, 0)
        right.append(turned([(0, .0042), (.0012, .0036), (.0012, 0)], 8, RIM, q, n))
    # The black strip below both ends level with the indicator.
    ss = [0, .15, .30, .45, .58, *np.linspace(.62, s1, 11)]
    right.append(sheet([[p(s, z, d) for z, d in ((.5480, -.004), (.5480, .0050), (.5720, .0062), (.5745, .0040), (.5770, .0062), (.6030, .0050), (.6055, -.004))] for s in ss] + [[p(s1 + .001, z, -.012) for z in (.5480, .5480, .5720, .5745, .5770, .6030, .6055)]], TRIM,
                       p(.5, .58, 0) - p(.5, .58, .05)))
    right.append(turned([(0, .0060), (.0020, .0050), (.0020, 0)], 8, RIM, p(s1 - .016, .590, .0055), p(s1 - .016, .590, .05) - p(s1 - .016, .590, 0)))
    parts += both(right)
    parts += badges.shadowed(badges.spot(skin, FROM_TOP, (-.418, 1.812), True), "TALBOT", .024, .128, slant=.16, bold=.05, metal=RIM)


def headlamp(plane):
    """A clear, finely ribbed glass: a pale border, wider towards the grille, and the bowl behind the rest."""
    a, b, c, d = [Vector(p) for p in HEADLAMP]
    bowl = [a + Vector((.026, .011)), b + Vector((-.013, .011)), c + Vector((-.013, -.013)), d + Vector((.026, -.013))]
    lens = quad_lens(lambda u, v, h: plane(u, v, h + .0030), bowl, LAMP, .004, 26, 8, 10)
    frost(lens, 8, 0)
    return [quad_lens(lambda u, v, h: plane(u, v, h - .0005), HEADLAMP, PRESSED, .0020, 30, 3, 12), lens]


# --- Tail --------------------------------------------------------------------------------------------------------------------------------
def rear(parts, skin):
    back, p = on(skin, FROM_BACK), around(False)
    low, high = LAMP_Z
    mid, foot = .7135, .6370
    end = .7415    # where the lamp ends at the corner, along the outline
    look = p(.5, .7, 0) - p(.5, .7, .05)
    right = [sheet([[p(s, z, d) for z, d in ((low - .001, -.004), (low - .001, .0030), (high + .0005, .0030), (high + .0005, -.004))] for s in [.2935, .44, .58, .635, .650, .665, .680, .705, end + .001]], CLARET, look)]
    f = lambda s0, s1, z0, z1, m, n: field(p, s0, s1, z0, z1, m, .0095, n, .0022)
    right += [f(.2950, .3435, mid + .001, high, TAIL, 3), f(.2950, .3435, foot + .001, mid - .001, TAIL, 3), f(.3445, .4305, mid + .001, high, TAIL, 5), f(.4315, .5330, mid + .001, high, PRESSED, 6), f(.5340, end, mid + .001, high, AMBER, 12),
              f(.3445, .4305, foot + .001, mid - .001, TAIL, 5), f(.4315, .5330, foot + .001, mid - .001, RED, 6), f(.5340, end, foot + .001, mid - .001, TAIL, 12), f(.2950, end, low, foot - .001, RED, 14)]
    # Plain sheets behind the two fields that are no lamps for the game: from 16 m on their flutes collapse, and the dark red below came through.
    # They share points with each other and with the dark red sheet: the simplifier leaves out loose pieces of this size.
    right += [kept(sheet([[p(s, z, d) for z, d in line] for s in (.4320, .4820, .5325)], m, look), lambda f: 3 + f.index % 3) for line, m in (
        (((mid, .0035), (mid + .0020, .0072), (high - .0005, .0072)), PRESSED), (((mid, .0035), (mid - .0020, .0072), (foot + .0015, .0072), (low - .001, .0030)), RED))]
    # Its inner side beside the number plate.
    a, b = back(.2925, .70, 0), p(.2935, .70, .008)
    right.append(sheet([[Vector((.2935, a.y - .008 if k == 0 else p(.2935, z, .009).y, z)) if k else Vector((.2905, a.y + .022, z)) for k in (0, 1)] for z in (low, mid, high)], PLASTIC, (1, 0, 0)))
    parts += both(right)
    parts += number_plate(Vector((0, back(0, .705, 0).y - .012, .706)), True, TRIM, PLATE, (.500, .108), label=PLATE_TEXT)
    # Lock in the middle, the lettering beside it.
    at_, nor, _ = FROM_BACK.shoot(skin, (0, .8970))
    parts += [turned([(-.002, .0180), (.006, .0175), (.009, .0135), (.006, .0105)], 18, CHROME, at_, nor), turned([(.006, .0110), (.009, .009), (.009, 0)], 14, RIM, at_, nor)]
    parts += badges.shadowed(badges.spot(skin, FROM_BACK, (-.543, .8845), True), "TALBOT", .0285, .156, slant=.16, bold=.05, metal=RIM)
    parts += badges.shadowed(badges.spot(skin, FROM_BACK, (.4535, .8845), True), "Horizon", .031, .206, slant=.16, bold=.035, metal=RIM)
    parts += badges.label(badges.spot(skin, FROM_BACK, (.5965, .8845), True), .062, .031, "GL", RIM, TRIM, .019, .036, rim=RIM, lift=.0028, bold=.05, slant=.10)
    parts.append(seam(skin, FROM_BACK, [(-.292, .6290), (.292, .6290)], .0036, n=0))


# --- Bumpers -----------------------------------------------------------------------------------------------------------------------------
def path_of(front):
    """The outer edge of a bumper from above, and the same line further inside (see `wrap`)."""
    if front:
        return ([(.783, 1.600), (.779, 1.690), (.768, 1.770), (.746, 1.826), (.705, 1.864), (.640, 1.894), (.500, 1.922), (.250, 1.944), (0, 1.950)],
                [(.683, 1.600), (.680, 1.680), (.673, 1.732), (.659, 1.762), (.638, 1.780), (.600, 1.800), (.475, 1.824), (.240, 1.844), (0, 1.850)])
    return ([(.793, -1.592), (.791, -1.700), (.782, -1.810), (.762, -1.872), (.722, -1.918), (.650, -1.948), (.500, -1.962), (.250, -1.976), (0, -1.982)],
            [(.693, -1.592), (.691, -1.690), (.685, -1.775), (.672, -1.806), (.650, -1.830), (.615, -1.846), (.480, -1.862), (.240, -1.876), (0, -1.882)])


PROFILE = [(.5600, .080), (.5620, .0200), (.5600, .0120), (.5500, .0045), (.5400, .0010), (.5340, .0000), (.5322, .0040), (.5285, .0040), (.5268, .0002), (.5200, .0004), (.4960, .0022), (.4700, .0060), (.4460, .0130), (.4380, .0200), (.4380, .080)]
BLACK_AT = 5    # the point of the path where chrome gives way to the black end


def bumper(front, level=None):
    """Chrome with a groove along its upper edge, and black ends that are drawn over it. They follow the wheel arches."""
    dz = 0 if front else -.006
    half, inner = path_of(front)
    prof = [(z + dz, d) for z, d in PROFILE]
    end = Curve((.43, 1.640), (.50, 1.612), (.57, 1.596)) if front else Curve((.42, -1.630), (.48, -1.606), (.56, -1.590))
    y0 = half[0][1]

    def cut_off(o):
        for v in o.data.vertices:
            t = max(0, 1 - abs(v.co.y - y0) / .12)
            v.co.y += (end(v.co.z) - y0) * t
        return o
    if level:
        keep = (0, 2, 4, 5, 8) if level == "far" else (0, 3, 5, 8)
        prof = [prof[i] for i in (0, 2, 5, 11, 13)]
        out = cut_off(wrap(plan([half[i] for i in keep], 0), prof, TRIM, inner=plan([inner[i] for i in keep], 0)))
        out.data.materials.append(mat(RIM))
        for f in out.data.polygons:
            if abs(f.center.x) < .55 and abs(f.normal.y) > .4:
                f.material_index = 1
        return [out]
    # Twice as fine as they need to be: the surplus is what the version from 16 m on leaves out first, and so it keeps the door handles and the mirror.
    n = 4
    line, back = plan(half, n), plan(inner, n)
    k = BLACK_AT * n
    out = [wrap(line[k:-k], prof, CHROME, bands={6: TRIM, 13: TRIM, 14: TRIM}, inner=back[k:-k])]
    fat = [(z + (.0020 if i < 6 else -.0020 if i > 10 else 0), d - (.0035 if 0 < i < 14 else 0)) for i, (z, d) in enumerate(prof)]
    fat[6:9] = [(.5310 + dz, -.0010), (.5290 + dz, -.0010), (.5270 + dz, -.0034)]
    # The black ends reach over the chrome by 5 mm only: where they overlapped by more, the chrome came out through them from 16 m on.
    def ending(path):
        return [*path[:k + 1], path[k] + (path[k + 1] - path[k]).normalized() * .005]
    for a, b in ((ending(line), ending(back)), (ending(line[::-1])[::-1], ending(back[::-1])[::-1])):
        out.append(cut_off(wrap(a, fat, TRIM, inner=b)))
    return out


def bumpers(parts, skin):
    for front in (True, False):
        new = bumper(front)
        parts += new
        f = FROM_FRONT if front else FROM_BACK
        for x in (-.470, .470):
            at_, nor, _ = f.shoot(Skin(new[0]), (x, .505))
            parts.append(turned([(-.002, .0085), (.0030, .0070), (.0040, 0)], 10, RIM, at_, nor))
    parts += number_plate(Vector((0, 1.900, .378)), False, TRIM, PLATE, (.500, .100), label=PLATE_TEXT)
    parts += [box((x, 1.868, .385), (.030, .060, .050), TRIM, .004, 1) for x in (-.17, .17)]
    # Exhaust on the left, a towing eye on the other side.
    parts += [tube([(-.400, -1.58, .262), (-.405, -1.74, .312), (-.408, -1.840, .334), (-.410, -1.905, .326)], .0200, RIM, 14), turned([(0, .0175), (.002, 0)], 14, CABIN, (-.410, -1.9055, .326), (0, -1, -.14))]
    parts.append(tube([(.530, -1.80 + .022 * math.cos(t), .334 + .022 * math.sin(t)) for t in np.linspace(0, math.tau, 12, False)], .0055, TRIM, 5, True))


# --- Wheel, cabin, light versions ---------------------------------------------------------------------------------------------------------
def wheel():
    """Pressed steel, painted silver: ten small windows in a wavy ring near the edge, four bolts and a black cap in the middle."""
    t = .0745
    tire = [(.056, .176), (.068, .190), (t, .216), (.0725, .244), (.064, .2635), (.053, .2725), (.034, RADIUS), (.030, .2705), (.025, .2705), (.022, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.0580, 0, None), (.0580, .017, TRIM), (.0540, .0230, TRIM), (.0400, .0245, TRIM), (.0400, .034, STEEL), (.0345, .040, STEEL), (.0345, .072, STEEL), (.0410, .083, STEEL), (.0530, .094, STEEL), (.0535, .101, STEEL), (.0400, .1050, STEEL)], 30),
             windows(.0480, (.1010, .1130, .1315, .1430), 10),
             spin([(.0470, .1415, None), (.0330, .1500, STEEL), (.0310, .1590, STEEL), (.0480, .1660, STEEL), (.0590, .1700, STEEL), (.0625, .1765, STEEL), (.0600, .1815, STEEL), (.0500, .1810, STEEL), (-.056, .176, TRIM), (-.056, 0, TRIM)], 30)]
    for k in range(4):
        a = math.tau * k / 4 + .45
        parts.append(turned([(-.002, .0115), (.0105, .0105), (.0130, .0075), (.0130, 0)], 6, TRIM, (.0345, .055 * math.cos(a), .055 * math.sin(a)), (1, 0, 0)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def windows(x, radii, count, half=.0175, valley=.0045):
    """A ring with wide windows, each in a pad of its own; the ring dips between them. radii: inner edge, both edges of a window, outer edge."""
    vs, fs, ms = [], [], []

    def put(points, material):
        n = len(vs)
        vs.extend(points)
        fs.append(tuple(range(n, n + len(points))))
        ms.append(material)
    at_ = lambda r, a, d=0.0: (x + d, r * math.cos(a), r * math.sin(a))
    for k in range(count):
        mid, turn = math.tau * k / count, math.pi / count
        col = [[at_(r, mid - turn, -valley) for r in radii], [at_(r, mid - half / r) for r in radii], [at_(r, mid + half / r) for r in radii], [at_(r, mid + turn, -valley) for r in radii]]
        for c in range(3):
            for i in range(3):
                if (c, i) != (1, 1):
                    put([col[c][i], col[c][i + 1], col[c + 1][i + 1], col[c + 1][i]], STEEL)
        hole = [col[1][1], col[1][2], col[2][2], col[2][1]]
        deep = [(p[0] - .012, p[1], p[2]) for p in hole]
        for i in range(4):
            put([hole[i], hole[(i + 1) % 4], deep[(i + 1) % 4], deep[i]], TRIM)
        put(deep, TIRE)
    from classic_wheels import mesh
    o = mesh(vs, fs, ms)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    if sum(p.normal.x * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def interior(parts):
    cabin(parts, SEAT_AT, [-math.pi / 2, math.pi / 6, math.pi * 5 / 6], .330, .930, .640, shelf=(-1.480, .934, .560), pod=.22, pleats=6)
    CAR.beside_wheels(parts)
    parts += looking_glass(.205, 1.275, (0, 1.345))


def lowered(*objs):
    """Sets what is finished to the height at which it stands on its wheels."""
    for o in objs:
        o.data.transform(o.matrix_world.inverted() @ Matrix.Translation((0, 0, RIDE)) @ o.matrix_world)
    return objs


def traffic(level):
    far = level == "far"
    if far:
        stations = [REAR, -1.90, -1.70, -1.28, -1.14, -.80, .19, .95, 1.25, 1.55, 1.76, 1.86, FRONT]
    else:
        stations = [REAR, -1.86, -1.26, -1.10, -.30, .15, 1.30, 1.80, FRONT]
    parts, hull = CAR.light(level, stations)
    grille = mirror_x([(0, .7745), (.360, .7745), (.360, .606), (0, .606)])
    c = around(False)
    right = [decal(hull, FROM_FRONT, HEADLAMP, LAMP, .006), decal(hull, FROM_FRONT, box_of(.630, .705, *FLASHER_Z), AMBER, .006),
             decal(hull, FROM_BACK, box_of(.295, .728, LAMP_Z[0], .7135), TAIL, .006), decal(hull, FROM_BACK, box_of(.295, .432, .7135, LAMP_Z[1]), TAIL, .006), decal(hull, FROM_BACK, box_of(.534, .728, .7135, LAMP_Z[1]), AMBER, .006),
             decal(hull, FROM_BACK, box_of(.432, .534, .7135, LAMP_Z[1]), PLATE, .006)]
    if far:
        right += [decal(hull, SIDE_R, [(.930, .512), (-.900, .502), (-.900, .536), (.930, .546)], TRIM, .006), decal(hull, SIDE_R, [(-.224, .965), (-.306, .965), (-.324, 1.340), (-.294, 1.340)], PAINT, .009)]
    parts += both(right) + [decal(hull, FROM_FRONT, grille, TRIM, .005), decal(hull, FROM_FRONT, box_of(-.70, .70, .562, .606), TRIM, .004)]
    parts += [o for front in (True, False) for o in bumper(front, level)]
    parts += [box((0, 1.900, .378), (.50, .012, .100), TRIM), decal(hull, FROM_BACK, box_of(-.25, .25, .652, .760), TRIM, .010)]
    if far:
        parts.append(box(MIRROR, (.140, .070, .100), TRIM))
    return list(lowered(*parts))


MIRROR = (-.835, .545, 1.010)


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts, skin)
    interior(parts)
    parts += [kept(o) for o in door_mirror((.835, .545, 1.010), (.142, .070, .102), TRIM, (.700, .560, .975), turn=-.18, bevel=.0125, sides=(-1,))]
    body, glass, wheels = done(parts, panes, wheel())
    return *lowered(body, glass), wheels


if __name__ == "__main__":
    run(Spec("horizon", AXLE, RADIUS, .149, TRACK, .181, lambda p: True, lift=.016, far_only=traffic, disc=STEEL, far_glass=False), build)
