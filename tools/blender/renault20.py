"""Renault 20 TS of 1981: the big five-door hatchback of the Régie, whose body the Renault 30 shares (renault30.py). Run as in carkit.py.

Measured in photos of one car from seven sides at once. What makes the shape: a long bonnet with four pressed creases whose front edge overhangs a flat face,
a strip along a flank that bulges out to it and falls back to the windows, wide lips over the wheels, six side windows that end in a point,
and a long straight hatch whose window lies in a shallow dish between two bright strips.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from audi80 import laid
from classic_wheels import mesh, polar, spin
from family import *

AXLE, TRACK, RADIUS = 1.3325, (.722, .718), .285
FRONT, REAR = 2.198, -2.138      # both at the middle of the car: the front edge of the bonnet and the lower edge of the hatch
ROOF_END, SILL = -1.170, -2.068  # the bright strips across the car: above the rear window and at the foot of the hatch
SEAT_AT = (.360, -.115, .470)
PLATE_TEXT = "4186 RT 31"

# Heights along the middle of the car: roof and bonnet. The hatch between them follows its bright strips.
ROOF = Curve((-1.170, 1.3830), (-1.150, 1.3900), (-1.120, 1.3955), (-1.06, 1.4030), (-.969, 1.4130), (-.74, 1.4245), (-.315, 1.4310), (.095, 1.4250), (.234, 1.4150), (.346, 1.4040), (.60, 1.36))
BONNET = Curve((.70, 1.000), (.90, .9710), (1.09, .9500), (1.355, .9260), (1.61, .8980), (1.74, .8840), (1.87, .8670), (2.00, .8450), (2.085, .8310), (2.115, .8235), (2.138, .8160), (2.156, .8075), (2.176, .7950), (2.198, .7770))
# How far the bonnet has fallen beside its joint, and where its two creases run on either side.
FALL = Curve((.70, .008), (.95, .012), (1.10, .017), (1.40, .026), (1.75, .027), (1.97, .022), (2.105, .013), (2.155, .006), (2.198, .001))
CREASES = Curve((1.0, .120), (2.15, .093)), Curve((1.0, .490), (2.15, .440))
# The bright strips beside the hatch: how far out and how high.
STRIP_X = Curve((-2.068, .7010), (-1.862, .680), (-1.727, .660), (-1.590, .640), (-1.465, .620), (-1.350, .600), (-1.250, .580), (-1.170, .5630))
STRIP_Z = Curve((-2.068, .9280), (-1.862, 1.0360), (-1.727, 1.1090), (-1.590, 1.1810), (-1.465, 1.2440), (-1.350, 1.3000), (-1.250, 1.3440), (-1.170, 1.3740))
DISH = .0240                     # how deep the rear window lies below the plane between them

WIDTH = Curve((-2.080, .7700), (-2.063, .7850), (-2.035, .8000), (-1.97, .8200), (-1.80, .8360), (-1.50, .8500), (-1.07, .8620), (-.14, .8660), (.86, .8620), (1.24, .8500), (1.44, .8420), (1.70, .8260), (1.90, .8135), (2.00, .8030), (2.048, .7940), (2.074, .7820), (2.096, .7570))
STRIP = Curve((-2.06, .7490), (-1.07, .7460), (-.14, .7460), (.855, .7410), (1.24, .7390), (1.44, .7320), (2.075, .7030), (2.13, .7010))
# Where the round flank ends: at the windows, along the edge of the wing, and below the edge of the tail.
BELT = Curve((-2.080, .8950), (-1.97, .9290), (-1.80, .9490), (-1.60, .9550), (.86, .9550), (1.00, .9450), (1.10, .9300), (1.24, .9120), (1.40, .8930), (1.60, .8700), (1.80, .8440), (1.97, .8190), (2.025, .8060), (2.058, .7940), (2.096, .7680))
BOTTOM = Curve((-2.15, .457), (-1.995, .456), (-1.880, .403), (-1.828, .353), (-1.640, .349), (-1.612, .300), (-1.55, .258), (1.52, .258), (1.602, .300), (1.630, .345), (1.91, .385), (2.015, .437), (2.15, .450))
# The flank between strip (0) and belt (1): how far it has fallen back, at the doors and at the tail. Below the strip by the height, in the middle and beside the bumpers.
OVER = Curve((0, 0), (.25, .0040), (.50, .0130), (.75, .0310), (.90, .0540), (1, .0810))
OVER_TAIL = Curve((0, 0), (.27, .0140), (.54, .0360), (.82, .0570), (1, .0790))

BOW_F = lambda x: .044 * x * x + .0480 * (abs(x) / .70) ** 6
BOW_B = lambda x: .020 * x * x + .0310 * (abs(x) / .745) ** 12
LEAN_F = Curve((.36, .205), (.42, .152), (.48, .102), (.53, .072), (.56, .053), (.587, .041), (.601, .037), (.664, .023), (.72, .0115), (.755, .0050), (.775, 0), (.90, 0))
LEAN_B = Curve((.36, .150), (.42, .080), (.48, .020), (.53, -.014), (.56, -.019), (.613, -.019), (.70, -.008), (.758, 0), (.800, .0030), (.835, .0110), (.870, .0260), (.922, .0700), (1.40, .0700))


def forward(s):
    return smooth(1.45, FRONT, s)


def aft(s):
    return smooth(-1.70, REAR, s)


@lru_cache(None)
def true(s):
    """Where the flank of a station lies along the car: both ends bend towards the middle."""
    lo, hi = -2.3, 2.3
    for _ in range(40):
        y = (lo + hi) / 2
        x = WIDTH(y)
        if y + forward(s) * BOW_F(x) - aft(s) * BOW_B(x) < s:
            lo = y
        else:
            hi = y
    return lo


def slope(s):
    """Where a station meets the hatch, whose lower edge leans forward."""
    return s + .070 * smooth(REAR + .30, REAR, s)


def wall(s):
    return WIDTH(true(s))


def ends(s):
    """0 between the wheels, 1 beside the bumpers, where the body is drawn in below a ledge."""
    y = true(s)
    return smooth(1.30, 1.70, y) + smooth(-1.36, -1.70, y)


def low(s):
    return BOTTOM(true(s))


def under(z0, z1, d0, d1, n=2, crease=False, fine=False):
    """A line below the strip: height and how far in, between the wheels and beside the bumpers."""
    return Line(lambda s: max(low(s) + .02 * z0 / .345, z0 + (z1 - z0) * ends(s)), lambda s: wall(s) - d0 - (d1 - d0) * ends(s), n, crease, fine)


def over(t, fine=False):
    """A line at the share t of the way from the strip up to the belt."""
    def x(s):
        y = true(s)
        k = smooth(-1.45, -1.95, y)
        d = OVER(t) * (1 - k) + OVER_TAIL(t) * k
        return wall(s) - d * (1 - .45 * smooth(2.01, 2.096, y))
    return Line(lambda s: STRIP(true(s)) * (1 - t) + BELT(true(s)) * t, x, 2, t == 1, fine)


def upper(dz, out=0.0, fine=False):
    """The plane of the windows; at the rear quarter it bulges a little."""
    base = over(1)
    return Line(lambda s: base.z(s) + dz, lambda s: base.x(s) - .445 * dz + out * smooth(-1.10, -1.40, s) * smooth(-2.0, -1.75, s), 2, False, fine)


LINES = [Line(low, lambda s: wall(s) - .088 - .030 * ends(s), 1), under(.330, .430, .062, .092, 1, True, True), under(.346, .450, .044, .076, 2, True), under(.440, .500, .0225, .045), under(.540, .533, .0112, .0185, 1, True, True),
         under(.600, .600, .0055, .0150, 2, False, True), under(.660, .660, .0016, .0055, 2, False, True), Line(lambda s: STRIP(true(s)), wall, 2), over(.25, True), over(.5), over(.75), over(.9, True), over(1),
         upper(.09, .008, True), upper(.20, .012, True), upper(.32), upper(.46)]

GLASS_AT = Windscreen((.552, .367, 1.3700, .044, .014), (.725, .730, .9600, .169, .015), (.735, 1.100, .070), ((.790, .975), (.612, 1.372)), .034, (.022, .030), reach=1.05)


def dish(a, y):
    """How much of the hollow around the rear window there is: 0 at the bright strips, 1 on the glass."""
    if not SILL < y < ROOF_END:
        return 0
    edge = STRIP_X(y)
    side = smooth(edge - .004, edge - .016 - .030 * smooth(-1.35, -1.75, y), a)
    return side * smooth(ROOF_END - .003, ROOF_END - .025, y) * smooth(SILL + .002, -1.825, y)


def top(x, s):
    a = abs(x)
    if s > .62:
        inner, outer = (c(s) for c in CREASES)
        fall = FALL(s)
        z = BONNET(s) + .0035 * smooth(inner + .010, inner - .002, a) * smooth(2.19, 2.145, s)
        if a > outer:
            return z - fall * (.12 + .88 * ((a - outer) / (.75 - outer)) ** 1.25)
        return z - fall * .12 * (a / outer) ** 2
    y = slope(s)
    roof = ROOF(y) - .028 * a * a if y > -1.38 else 0
    if y >= ROOF_END:
        return roof
    edge = STRIP_X(y)
    z = STRIP_Z(y) + .010 * (1 - min(a / edge, 1) ** 2) * smooth(-1.66, ROOF_END, y)
    d = max(a - edge, 0)
    z -= .25 * d + 1.4 * d * d + DISH * dish(a, y)
    k = smooth(ROOF_END - .03, ROOF_END, y) * .35
    return z + (roof - z) * k * smooth(edge - .01, edge + .02, a)


def corner(s):
    wing = smooth(.95, 1.20, s)
    roof = smooth(.40, .10, s) * smooth(-1.31, -1.06, s)
    return .018 + .010 * wing * (1 - .6 * smooth(2.0, FRONT, s)) + .024 * roof, .016 + .008 * wing * (1 - .6 * smooth(2.0, FRONT, s)) + .026 * roof


def warp(x, y, z):
    f, b = forward(y), aft(y)
    return x, y - f * BOW_F(x) - smooth(1.80, FRONT, y) * LEAN_F(z) + b * BOW_B(x) + smooth(REAR + .30, REAR, y) * LEAN_B(z), z


def across(s):
    """Columns of the top, from the edge (0) to the middle (1): close together at the creases of the bonnet and at the strips of the hatch."""
    x = COACH.flank(s)
    half = x(COACH.edge(s, x)) - COACH.corner(s)[0]
    if s > .95:
        a, b = (1 - c(s) / half for c in CREASES)
        return sorted([0, b * .30, b * .60, b * .85, b, b + .05, b + .14, (a + b) / 2 + .05, a - .06, a - .010, a + .008, (1 + a) / 2, 1])
    y = slope(s)
    if y < -1.06:
        e = min(max(1 - STRIP_X(max(y, SILL)) / half, .02), .40)
        w = (.004, .010, .016, .030, .046) if y < -1.41 else (.004, .008, .012, .016, .026)
        return sorted([0, e * .5, e, *[e + v / half for v in w], .30 + e * .6, .52 + e * .3, .70, .85, 1])
    return [0, .05, .10, .15, .20, .26, .33, .42, .53, .65, .77, .89, 1]


arc = np.sin(np.linspace(0, math.pi / 2, 12))
STATIONS = sorted([*(REAR + .110 * (1 - arc)), *np.linspace(-1.965, -1.265, 22), *[ROOF_END + v for v in (-.075, -.0645, -.045, -.030, -.021, -.013, -.005, .003, .011, .025, .050, .095)], *np.linspace(-.95, .10, 11), *np.linspace(.15, 1.02, 22), *np.linspace(1.07, 1.90, 17), *(FRONT - .225 * (1 - np.sin(np.linspace(0, math.pi / 2, 24))))])
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .006, .008, screen=GLASS_AT)
COACH.valley, COACH.hollow = "flat", True
COACH.cols = {None: 9, "far": 0, "tiny": 0}

ARCH_F = smooth_line([(.950, .200), (.952, .290), (.964, .331), (.996, .402), (1.036, .472), (1.075, .530), (1.127, .581), (1.191, .620), (1.255, .643), (1.319, .649), (1.396, .645), (1.459, .629), (1.522, .600), (1.573, .561), (1.610, .510), (1.628, .452), (1.629, .400), (1.629, .200)], 2)
ARCH_B = smooth_line([(-.955, .200), (-.956, .345), (-.983, .417), (-1.017, .476), (-1.056, .515), (-1.109, .548), (-1.175, .576), (-1.255, .590), (-1.334, .591), (-1.413, .587), (-1.479, .572), (-1.545, .535), (-1.598, .490), (-1.630, .444), (-1.650, .385), (-1.655, .200)], 2)
# The glass of the side windows, and the outer edge of the rubber around the rear window, on a board that lies on it.
WINDOWS = [[(.700, .983, .012), (.352, 1.288, .040), (.300, 1.309, .02), (-.125, 1.322, .012), (-.096, .960, .012)],
           [(-.195, .961, .012), (-.229, 1.326, .012), (-.772, 1.319, .012), (-.934, .963, .012)],
           [(-.993, .962, .010), (-.851, 1.311, .012), (-.979, 1.317, .06), (-1.117, 1.268, .06), (-1.256, 1.206, .3), (-1.535, 1.085, .06), (-1.591, 1.055, .014), (-1.584, 1.007, .030), (-1.553, .978, .030)]]
HATCH = Frame((0, -1.842, 1.022), (1, 0, 0), (0, .4566, -.8897), (0, .8897, .4566))
BACKLIGHT = [(0, 0, .5), (.30, .001, .4), (.609, .011, .040), (.609, .070, .06), (.601, .180, .3), (.579, .400, .3), (.527, .714, .025), (.30, .7185, .4), (0, .7200, .5)]
BACKLIGHT = mirror_x(BACKLIGHT)
FAR_BACK = mirror_x([(0, 1.022, .5), (.604, 1.028, .03), (.606, 1.055, .03), (.527, 1.346, .02), (0, 1.349, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), WINDOWS, GLASS_AT.outline(), FAR_BACK, (-1.87, .715, .265, (-.955, .72)), .46, None, (.016, .034, .028), (None, None), .012, .026, lips=(None, None), rubber=(TIRE, TIRE), under=-.9)


# --- Shell -----------------------------------------------------------------------------------

def flare(skin, path, rise=.013, width=.078):
    """The wide pressed lip over a wheel: it runs out softly into the flank, and at both feet into the sill and the ledge."""
    rows, pts = [], resample(path, .032, False)
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out, k = Vector((t.y, -t.x)).normalized(), smooth(.30, .50, p.y)
        row = []
        for u, h in ((-.0016, -.022), (-.0016, rise * .65 * k + .001), (.0035, rise * k + .0015), (.026, rise * .94 * k + .001), (.046, rise * .62 * k + .0005), (width * .84, rise * .20 * k), (width, -.0010)):
            hit = SIDE_R.shoot(skin, p + out * u * (1 if u < .01 else .45 + .55 * k))
            if hit:
                row.append(hit[0] + Vector((h, 0, 0)))
        if len(row) == 7:
            rows.append(row)
    o = sheet(rows, PAINT, SIDE_R.d)
    finish(o, 60)
    return o


def shell(parts, panes, more=None, wide_seal=.017, sill=None):
    """As `Family.shell`, but the rear window is laid out on a board of its own: it lies too flat to be seen from behind."""
    hull = COACH.hull()
    skin = Skin(hull)
    front, rear = rounded(CAR.screen, CAR.round_screen), rounded(BACKLIGHT, .02, 4)
    screen = behind(hull, lambda x: GLASS_AT.y(1, x) + .06)
    sides_ = [rounded(line, .012, 4) for line in WINDOWS]
    cuts = [pocket(screen, FROM_FRONT, front, .20, TRIM, .09), pocket(skin, HATCH, rear, .16, TRIM, .09), CAR.space()] + [t for a in CAR.arches for t in tub(a, CAR.inner)]
    for line in sides_:
        cuts += hole(line)
    cuts += more(skin) if more else []
    carve(hull, cuts, sill, CAR.under)
    parts.append(hull)
    right = []
    for line in sides_:
        g, seal = glaze(skin, SIDE_R, line, wide_seal, None, rubber=TIRE)
        panes += both([g])
        right += seal
    for board, base, line, wide in ((FROM_FRONT, screen, front, .030), (HATCH, skin, rear, .026)):
        g, seal = glaze(base, board, line, wide, None, .12, rubber=TIRE)
        panes.append(g)
        parts += seal
    # The bright line in the rubber around the windscreen: satin, because chrome mirrors the street there and turns black.
    parts.append(laid(screen, FROM_FRONT, [Vector(p) for p in badges.grown(front, .0195)] + [Vector(badges.grown(front, .0195)[0])], .0100, RIM, .0085, crown=.0020))
    parts += both(right + [flare(skin, a) for a in CAR.arches])
    return skin, screen


# --- Flank and roof --------------------------------------------------------------------------

FRONT_DOOR = [(.735, .964), (.759, .955), (.810, .879), (.842, .788), (.854, .711), (.859, .556), (.842, .352)]
MIDDLE = [(-.178, 1.352), (-.146, .935), (-.146, .70), (-.146, .350)]
REAR_DOOR = [(-.812, 1.352), (-.965, .950), (-.990, .940), (-1.049, .848), (-1.082, .769), (-1.081, .737), (-1.034, .638), (-.912, .465), (-.828, .348)]
FLAP = rounded([(-1.137, .830), (-1.276, .836), (-1.335, .950), (-1.206, .942)], .018, 4)
# The bright foot of the windows, one piece per door, and the last one round the point of the rear window.
FEET = [[(.722, .964), (.30, .9455), (-.136, .9385)], [(-.156, .9385), (-.60, .9395), (-.957, .941)], [(-.975, .941), (-1.30, .949), (-1.548, .9565), (-1.580, .969), (-1.604, .998), (-1.611, 1.052), (-1.596, 1.080)]]
HANDLES = .032, -.847
DITCH = Curve((-1.17, .5530), (-.60, .5450), (0, .5350), (.33, .5180))


def handle(skin, y):
    """A bright flap over a hollow for the fingers. y: its front end."""
    a, b = (SIDE_R.shoot(skin, (v, .848))[0] for v in (y - .002, y - .150))
    prof = [(-.004, .0165), (.0090, .0165), (.0125, .0130), (.0190, -.0135), (.0165, -.0175), (.0030, -.0140)]
    vs, m = [], len(prof)
    for t, k in ((0, .86), (.025, 1), (.975, 1), (1, .86)):
        vs += [a.lerp(b, t) + Vector((d * k, 0, v * k)) for d, v in prof]
    o = solid(make("flap", vs, [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(3) for k in range(m)] + [list(range(m)), list(range(3 * m, 4 * m))], CHROME))
    finish(o, 28)
    return o


def cup(y):
    """Outline of the hollow below a handle."""
    return rounded([(y - .012, .846, .004), (y - .024, .795, .014), (y - .118, .792, .014), (y - .138, .846, .004)], .01, 4)


def sides(skin, tx=False):
    """Joints, the strip along the flank, the bright foot of the windows and the handles: right side."""
    joint = lambda line, wide=.0048: laid(skin, SIDE_R, line, wide, TIRE)
    out = [joint(smooth_line(p, 5)) for p in (FRONT_DOOR, [(.842, .352), (.40, .349), (0, .348), (-.50, .348), (-.828, .349)])]
    out += [joint(MIDDLE), joint(REAR_DOOR[:2]), joint(smooth_line(REAR_DOOR[1:], 5))]
    if not tx:
        out += [laid(skin, SIDE_R, smooth_line(p, 4), .0115, RIM, .0022, crown=.0028) for p in FEET]
    # The strip: black with a bright line. It leaves out the lip over the front wheel.
    for y0, y1 in ((2.062, 1.443), (1.244, .8625), (.8455, -.1400), (-.1520, -1.0740), (-1.0895, -2.046)):
        line = [(y, STRIP(y)) for y in np.linspace(y0, y1, max(2, round((y0 - y1) / .12)))]
        out += [laid(skin, SIDE_R, line, .0215, TIRE, .0034, crown=.0020), laid(skin, SIDE_R, line, .0062, RIM, .0066, crown=.0012)]
    out += [handle(skin, y) for y in HANDLES] + [lock(skin, -.062, STRIP(-.062) - .002, .0105)]
    # The ditch between the roof and its frame.
    out.append(laid(skin, FROM_TOP, [(DITCH(y), y) for y in np.linspace(.330, -1.158, 26)], .0105, TIRE, .0026, crown=.0016))
    return out


def lid(skin, screen):
    """Joints of the bonnet, the wipers and the aerial."""
    gap = lambda line, wide=.0050, frame=FROM_TOP: laid(skin, frame, line, wide, TIRE, .0014, step=.02)
    out = both([gap(smooth_line([(.697, 2.128), (.700, 2.105), (.722, 2.074), (.748, 2.020), (.771, 1.945), (.777, 1.850), (.778, 1.721), (.770, 1.580), (.760, 1.436), (.741, 1.250), (.727, 1.112)], 4))])
    out.append(gap(smooth_line([(x, .985 + .105 * (abs(x) / .727) ** 3.2) for x in np.linspace(-.727, .727, 15)], 2)))
    q = on(screen, FROM_FRONT)
    # Each wiper: its foot, where arm and blade meet, and both ends of the blade, on the board that looks from the front.
    for foot, joint, a, b in (((.103, .952), .470, (.694, 1.014), (.261, 1.034)), ((-.515, .905), -.090, (.150, 1.022), (-.303, 1.022))):
        a, b = Vector(a), Vector(b)
        at_, _, _ = FROM_TOP.shoot(skin, foot)
        out.append(turned([(-.004, .0140), (.018, .0135), (.023, .0110), (.025, 0)], 12, TIRE, at_, (0, -.10, 1)))
        m = a.lerp(b, (a.x - joint) / (a.x - b.x))
        start, end = at_ + Vector((0, -.004, .018)), q(m.x, m.y + .004, .020)
        rows = []
        for t, wide, thick in ((0, .0110, .008), (.14, .0110, .008), (.32, .0070, .006), (.44, .0045, .005), (1, .0034, .004)):
            c, back = start.lerp(end, t) + Vector((0, .008 * math.sin(math.pi * t), .010 * math.sin(math.pi * t))), Vector((0, -.62, .78))
            rows.append([c + back * u * wide + Vector((0, .78, .62)) * v * thick for u, v in ((-1, -.6), (-1, .6), (-.6, 1), (.6, 1), (1, .6), (1, -.6))])
        out.append(sheet(rows, TIRE, (0, -.78, -.62)))
        blade = [a.lerp(b, t) for t in np.linspace(0, 1, 7)]
        out += [tube([q(p.x, p.y, .007) for p in blade], .0042, TIRE, 5), tube([q(p.x, p.y + .004, .015) for p in blade[1:6]], .0050, TIRE, 5)]
    at_, _, _ = FROM_TOP.shoot(skin, (0, .325))
    lean = Vector((0, -.72, .694))
    return out + [turned([(-.004, .0150), (.004, .0145), (.013, .0095), (.024, .0050), (.026, 0)], 12, CHROME, at_, (0, -.35, 1)), tube([at_ + lean * .014, at_ + lean * .62], .0017, RIM, 4)]


def mirror():
    """The black mirror on the driver's door, on a foot that widens downwards."""
    out = door_mirror((-.888, .648, .985), (.172, .066, .096), TIRE, None, .16, (1,), .017, 3)
    rows = []
    for (x, y, z), w, d in (((-.834, .712, .874), .012, .058), ((-.842, .700, .905), .014, .046), ((-.862, .668, .950), .030, .034)):
        rows.append([Vector((x + u * w, y + v * d, z)) for u, v in ((-1, -1), (-1, 1), (1, 1), (1, -1))])
    n = 4
    return out + [solid(make("foot", [v for r in rows for v in r], [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(2) for k in range(n)] + [list(range(n)), list(range(2 * n, 3 * n))], TIRE))]


# --- Nose ------------------------------------------------------------------------------------

LAMP_AT = [(.4475, .6020, .010), (.7430, .6295, .020), (.7385, .7640, .034), (.4475, .7715, .010)]
BARS = np.linspace(.6085, .7585, 12)
EMBLEM = .673


def limits(line, x):
    """Lowest and highest place of an outline at x."""
    zs = [p.y + (q.y - p.y) * (x - p.x) / (q.x - p.x) for p, q in zip(line, line[1:] + line[:1]) if min(p.x, q.x) <= x <= max(p.x, q.x) and abs(q.x - p.x) > 1e-9]
    return min(zs), max(zs)


def glass_in(point, line, material, flutes, bulge=.004, rows=8, low=1, milky=True):
    """Fluted glass that fills an outline with round corners. point(x, z, d) puts it on the car."""
    x0, x1 = min(p.x for p in line) + 1e-4, max(p.x for p in line) - 1e-4
    grid, n = [], flutes * 2
    for i in range(n + 1):
        t = i / n
        a, b = limits(line, x0 + (x1 - x0) * t)
        grid.append([point(x0 + (x1 - x0) * t, a + (b - a) * k / rows, bulge * (1 - abs(2 * t - 1) ** 6) * (1 - abs(2 * k / rows - 1) ** 6) + (.0009 * (i % 2) if 0 < k < rows else 0)) for k in range(rows + 1)])
    o = sheet(grid, material, Vector(point(0, .7, 0)) - Vector(point(0, .7, .05)))
    finish(o, 6)
    if milky:
        frost(o, rows, low)
    return o


def headlamp(at, line, bulb, border=.0062):
    """A pale border, a deep bowl that mirrors by day and shines at night, and in front of it a few lines of the pressed glass. bulb: (x, z)."""
    bulb = Vector(bulb)
    edge = [Vector(p) for p in badges.grown(line, -border)]
    rows = [[at(*a, -.026), at(*a, -.0010), at(*a.lerp(b, .25), .0016), at(*a.lerp(b, .80), .0014), at(*b, -.0010)] for a, b in zip(line, edge)]
    out = [badges.marked(1)(sheet)(rows + rows[:1], PRESSED, (0, -1, 0))]
    finish(out[0], 30)
    angles = sorted({round(math.atan2(p.y - bulb.y, p.x - bulb.x), 5) for p in edge} | {round(math.pi * (k / 18 - 1), 5) for k in range(36)})
    wide, high = (max(abs(p[i] - bulb[i]) for p in edge) for i in (0, 1))

    def bowl(x, z):
        return min(-.051 + .040 * (((x - bulb.x) / wide) ** 2 + ((z - bulb.y) / high) ** 2), -.013)

    def ring_(depth, share=1.0, less=0.0):
        row = []
        for a in angles:
            e, best = Vector((math.cos(a), math.sin(a))), []
            for p, q in zip(edge, edge[1:] + edge[:1]):
                p, q = p - bulb, q - bulb
                k = e.cross(q - p)
                if abs(k) > 1e-12 and p.cross(q - p) / k > 0 and -1e-5 <= p.cross(e) / k <= 1 + 1e-5:
                    best.append(p.cross(q - p) / k)
            p = bulb + e * (min(best) * share - less)
            row.append(at(p.x, p.y, depth(p.x, p.y)))
        return row + row[:1]
    wall_ = sheet([ring_(lambda x, z: -.0010), ring_(lambda x, z: min(-.0080, bowl(x, z) / 2), 1, .0016), ring_(bowl, 1, .0026)], LAMP, (0, -1, 0))
    deep = sheet([ring_(bowl, r, .0026 * r) for r in (1, .93, .85, .76, .66, .55, .43, .30, .16, .05)], LAMP, (0, -1, 0))
    wall_.data.materials.append(mat(STEEL))       # the floor of the bowl is the darker band that one sees below
    for p in wall_.data.polygons:
        if p.normal.z > .6:
            p.material_index = len(wall_.data.materials) - 1
    finish(wall_, 30)
    finish(deep, 80)
    out += [wall_, deep, turned([(-.006, .0110), (.016, .0105), (.022, .0072), (.0240, 0)], 12, LAMP, at(*bulb, -.0500), (0, 1, 0))]
    x0, x1 = min(p.x for p in edge), max(p.x for p in edge)
    middle = lambda x: bulb.y - .012 + .006 * ((x - bulb.x) / wide) ** 2

    def hair(points, width):
        return badges.marked(2)(sheet)([[at(x - width / 2, z, -.0016), at(x + width / 2, z, -.0016)] for x, z in points], PRESSED, (0, -1, 0))
    for i, x in enumerate(np.arange(x0 + .006, x1 - .004, .0068)):
        lo, hi = limits(edge, x)
        out.append(hair([(x, lo), (x, hi)] if i % 3 == 0 else [(x, lo), (x, middle(x))], .0013))
    return out


def frame_of(point, outer, steps, material):
    """A frame along an outline. steps: (how far inside, how far out)."""
    rings = [([Vector(p) for p in badges.grown(outer, -m)] if m else outer, d) for m, d in steps]
    rows = [[point(*r[i], d) for r, d in rings] for i in range(len(outer))]
    o = sheet(rows + rows[:1], material, Vector(point(0, .7, 0)) - Vector(point(0, .7, .05)))
    finish(o, 35)
    return o


def loop(at, z0, z1, x1, wide=.0034, deep=.016, material=TRIM, n=7):
    """A pair of thin bars that meet in a round bend at both ends."""
    r, mid = (z1 - z0) / 2, (z0 + z1) / 2
    path = [Vector((x, z1)) for x in np.linspace(-x1 + r, x1 - r, n)] + [Vector((x1 - r + r * math.sin(a), mid + r * math.cos(a))) for a in np.linspace(0, math.pi, 7)[1:-1]]
    path += [Vector((-p.x, z0 + z1 - p.y)) for p in path]
    rows = []
    for i, p in enumerate(path):
        t = (path[(i + 1) % len(path)] - path[i - 1]).normalized()
        out = Vector((-t.y, t.x))
        rows.append([at(*(p + out * u), 0) - Vector((0, d, 0)) for u, d in ((-wide / 2, deep), (-wide / 2, .0012), (0, 0), (wide / 2, .0012), (wide / 2, deep))])
    o = sheet(rows + rows[:1], material, (0, -1, 0))
    finish(o, 50)
    return o


FACE = mirror_x([(0, .5985, .5), (.440, .5985, .01), (.7475, .6262, .022), (.7430, .7680, .036), (.440, .7755, .01), (0, .7760, .5)])


def face(parts, skin):
    at = on(skin, FROM_FRONT)
    line = [Vector(p) for p in resample(rounded(LAMP_AT, .01, 5), .035, True)]
    ahead = lambda x, z, d: at(x, z, d - .0050)
    parts += both([frame_of(ahead, line, ((0, -.018), (0, .0010), (.0020, .0024), (.0040, .0014)), TRIM), *headlamp(ahead, line, (.596, .690))])
    bars = lambda x, z, d: Vector((x, 2.1440 + .150 * (z - EMBLEM) + d, z))       # the grille is flat, and lies deeper in its middle than beside the lamps
    parts += [loop(bars, BARS[k], BARS[k + 1], .4370) for k in range(0, 12, 2)]
    place = badges.Place(bars(0, EMBLEM, .0010), (0, 1, -.15))
    parts += badges.lozenge(place, .088)
    parts += badges.label(badges.Place(bars(.314, .637, .0010), (0, 1, -.15)), .100, .0265, "2 litres", RIM, TRIM, .0170, .088, slant=.10, bold=.03)
    # The slats and the apron below the bumper, the indicators and the number plate.
    lower(parts)
    *board, text = number_plate(Vector((0, 2.158, .356)), False, TRIM, PLATE, (.505, .104), label=PLATE_TEXT)
    parts += straps(parts, (0, 2.158, .356)) + board + badges.marked(2)(lambda: [text])()


def lower(parts, ahead=2.128, drop=0.0):
    """What lies below the front bumper on both cars: dark slats, an apron and the indicators. ahead, drop: where these stand."""
    bow = lambda x: -.075 * x * x - .030 * (abs(x) / .70) ** 6
    xs = np.linspace(-.700, .700, 15)
    parts.append(sheet([[Vector((x, y + bow(x), z)) for y, z in ((2.150, .505), (2.125, .497), (2.112, .420))] for x in xs], TIRE, (0, -1, 0)))
    parts += [sheet([[Vector((x, y + bow(x), z + h)) for y, h in ((2.112, .006), (2.128, .003), (2.128, -.003), (2.112, -.006))] for x in np.linspace(-.425, .425, 7)], TRIM, (0, -1, 0)) for z in (.440, .458, .476)]
    apron = sheet([[Vector((x, y + bow(x), z)) for y, z in ((2.100, .428), (2.122, .424), (2.108, .372), (2.050, .335), (1.90, .330))] for x in xs], PAINT, (0, -1, .2))
    finish(apron, 35)
    parts.append(apron)
    at = lambda x, z, d: Vector((x, ahead - .200 * (x - .572) - .10 * (.457 - z) + d, z + drop))
    line = rounded([(.572, .3900), (.754, .3900), (.754, .4570), (.572, .4570)], .008, 3)
    out = [frame_of(at, line, ((0, 2.073 - ahead), (0, -.0010), (.0012, 0), (.0022, 0)), TRIM)]
    for x0, x1, material in ((.5742, .6545, PRESSED), (.6545, .7518, AMBER)):
        out.append(quad_lens(at, [(x0, .3922), (x1, .3922), (x1, .4548), (x0, .4548)], material, .0040, 9, 3))
    out.append(sheet([[at(.7518, z, .0004), at(.7546, z, -.0030), at(.7552, z, -.050)] for z in (.3930, .4540)], AMBER, (-1, 0, 0)))
    parts += both(out)


# --- Tail ------------------------------------------------------------------------------------

BED = .6120, .7570      # the recess below the hatch, with the lamps and the number plate


def tail_lamp(tx=False):
    """Amber and clear above, red below with a brighter reflector: a block that stands a little proud. Right side."""
    y = lambda x, z: -2.102 - .015 * (z - .613) / .134 + .0255 * (max(x - .378, 0) / .392) ** 1.6
    at = lambda x, z, d: Vector((x, y(x, z) - d, z))
    x0, x1, z0, z1, m = .3720, .7710, .6135, .7465, .688
    out = []
    if tx:
        line = [Vector(p) for p in rounded([(x0 - .004, z0 - .004), (x1 + .001, z0 - .004), (x1 + .001, z1 + .004), (x0 - .004, z1 + .004)], .008, 3)]
        out.append(frame_of(at, line, ((0, -.030), (0, .0040), (.0014, .0056), (.0090, .0056), (.0104, .0020)), RIM))
        x0, x1, z0, z1 = x0 + .006, x1 - .009, z0 + .006, z1 - .006
    else:
        out.append(sheet([[at(x, z0 - .003, -.03), at(x, z0 - .003, -.004), at(x, z0 + .001, -.004)] for x in (x0, .57, x1)], TIRE, (0, 1, 0)))
    side = lambda za, zb, material: sheet([[at(x1, z, 0), at(x1 + .0022, z, -.0040), at(x1 + .0028, z, -.030)] for z in (za, zb)], material, (-1, 0, 0))
    # The clear pane keeps a rim of plain glass; the grooves of all three run downwards.
    for xa, xb, za, zb, material, n in ((.5520, x1, m + .0012, z1, AMBER, 22), (x0, .5505, m + .0012, z1, PRESSED, 24), (x0, .5190, z0, m - .0008, TAIL, 10), (.6100, x1, z0, m - .0008, TAIL, 12)):
        out.append(quad_lens(at, [(xa, za), (xb, za), (xb, zb), (xa, zb)], material, .0020, n, 3))
    out += [quad_lens(at, [(.5190, za), (.6100, za), (.6100, zb), (.5190, zb)], TAIL, 0, 0, 1) for za, zb in ((z0, .6330), (.6750, m - .0008))]
    out.append(quad_lens(lambda x, z, d: at(x, z, d + .0012), [(.5200, .6340), (.6090, .6340), (.6090, .6740), (.5200, .6740)], RED, .0004, 8, 2))
    out += [side(z0, m - .0008, TAIL), side(m + .0012, z1, AMBER), sheet([[at(x, z1, 0), at(x, z1 + .001, -.030)] for x in (x0, .5510)], PRESSED, (0, 0, -1)), sheet([[at(x, z1, 0), at(x, z1 + .001, -.030)] for x in (.5510, x1)], AMBER, (0, 0, -1)),
            sheet([[at(x0, z, 0), at(x0, z, -.030)] for z in (z0, m)], TAIL, (1, 0, 0)), sheet([[at(x0, z, 0), at(x0, z, -.030)] for z in (m, z1)], PRESSED, (1, 0, 0))]
    # A plain sheet behind all of it keeps the lamp whole from afar.
    out.append(sheet([[at(x, z, -.0060) for z in (z0 + .002, z1 - .002)] for x in (x0 + .002, .57, x1 - .002)], TAIL, (0, 1, 0)))
    return out


def tail(parts, skin, tx=False):
    parts += both(tail_lamp(tx))
    back = on(skin, FROM_BACK)
    # The bright strips along the hatch, across its foot and across the end of the roof, each beside its black joint.
    bright = lambda frame, line, wide=.0115: laid(skin, frame, line, wide, RIM, .0026, crown=.0034)
    dark = lambda frame, line, wide=.0055: laid(skin, frame, line, wide, TIRE, .0014)
    edge = lambda d: [(STRIP_X(y) + d, y) for y in np.linspace(-1.176, SILL + .003, 22)]
    corner_ = [(.7050, .9130), (.7090, .8750), (.7100, .8350), (.7050, .7950), (.6930, .7660)]
    parts += both([bright(FROM_TOP, edge(0)), dark(FROM_TOP, edge(.0095)), dark(FROM_BACK, smooth_line(corner_, 4))])
    parts.append(dark(FROM_BACK, [(x, BED[1] + .0035) for x in np.linspace(-.690, .690, 15)], .0060))
    z = STRIP_Z(SILL) + .0005
    parts += [bright(FROM_BACK, [(x, z) for x in np.linspace(-.700, .700, 15)]), dark(FROM_BACK, [(x, z - .0085) for x in np.linspace(-.703, .703, 15)]),
              bright(FROM_TOP, [(x, ROOF_END - .006) for x in np.linspace(-.558, .558, 15)], .0095)]
    at_, nor, _ = FROM_BACK.shoot(skin, (-.004, .8065))
    parts += [turned([(-.002, .0170), (.005, .0165), (.0085, .0140), (.0070, .0110), (.0100, .0085), (.0105, 0)], 18, CHROME, at_, nor), box(at_ + nor * .006 + Vector((0, 0, -.0175)), (.0150, .010, .018), CHROME, .003, 1), box(at_ + nor * .0108, (.0020, .0012, .0080), TRIM)]
    *board, text = number_plate(Vector((0, -2.114, .687)), True, TRIM, PLATE, (.505, .104), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()


# --- Bumpers ---------------------------------------------------------------------------------

BEAM_F = [(.866, 1.895), (.8655, 1.93), (.8630, 1.97), (.8560, 2.015), (.8400, 2.070), (.8120, 2.122), (.7700, 2.162), (.7200, 2.190), (.650, 2.212), (.55, 2.231), (.40, 2.247), (.20, 2.258), (0, 2.262)]
BEAM_B = [(.866, -1.765), (.8655, -1.80), (.8640, -1.86), (.8560, -1.945), (.8400, -2.013), (.8120, -2.069), (.7700, -2.113), (.7200, -2.148), (.650, -2.184), (.55, -2.215), (.40, -2.239), (.20, -2.253), (0, -2.258)]
# (height, how far inside the plan, material of the strip that begins here): a bright shelf that falls forward, a rubber with a groove, a bright lip below.
SECTION = [(.590, .110, CHROME), (.586, .062, CHROME), (.572, .028, CHROME), (.552, .0110, CHROME), (.5385, .0070, TIRE), (.5370, .0030, TIRE), (.5330, 0, TIRE), (.5200, .0004, TIRE), (.5165, .0026, TIRE), (.5130, .0004, TIRE), (.5040, .0008, TIRE), (.4990, .0050, TIRE),
           (.4985, .0085, RIM), (.4885, .0120, RIM), (.4850, .0200, TIRE), (.4800, .050, TIRE), (.4800, .110, TIRE)]


def beam(half, section, drop=0.0, tip=.095, n=3):
    """A bumper swept along its plan; towards both ends it sinks and closes. drop: how much lower than the section."""
    line = plan(half, n)
    end = abs(half[0][1])
    prof = [(z, d) for z, d, _ in section]
    mid = .519

    def at(p, i, _):
        k = min(1.0, (abs(p.y) - end) / tip)
        k = math.sqrt(max(1 - (1 - k) ** 2, 0)) if abs(p.x) > .5 else 1
        low = drop * (1 + .35 * smooth(2.10, 1.75, abs(p.y)))
        return [(mid + (z - mid) * (.45 + .55 * k if z > mid else 1) - low, d + (1 - k) * (.016 if d < .03 else 0)) for z, d in prof]
    far_in = [Vector((p.x * (1 - INNER / .87), p.y - math.copysign(INNER * smooth(abs(half[4][1]) - .06, abs(half[8][1]), abs(p.y)), p.y))) for p in line]
    o = wrap(line, at, TIRE, True, {k: m for k, (_, _, m) in enumerate(section) if m != TIRE}, far_in)
    finish(o, 40)
    return o


def horn(front):
    """A rubber block on the bumper that tapers away below it. Right side."""
    s, x0, x1, y, drop = (1, .440, .520, 2.246, 0) if front else (-1, .352, .428, 2.240, .022)
    rows = []
    for z, a, b, out, back in ((.5480, .006, .010, -.004, .030), (.5420, .002, .006, .012, .045), (.5200, 0, .002, .024, .050), (.4800, 0, 0, .026, .055), (.4400, .002, 0, .016, .060), (.4000, .006, .004, -.006, .062), (.3850, .012, .010, -.022, .062)):
        x, w = (x0 + a + x1 - b) / 2, (x1 - b - x0 - a) / 2
        lean = -.055 * (x - x0) / .08
        rows.append([Vector((x + u * w, s * (y + (out if v > 0 else -back) - .010 * (abs(u) > .8 and v > 0) + lean * 0), z - drop)) for u, v in ((-1, -1), (-1, 1), (-.72, 2), (.72, 2), (1, 1), (1, -1))])
    n = 6
    o = solid(make("horn", [v for r in rows for v in r], [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(rows) - 1) for k in range(n)] + [list(range(n)), list(range((len(rows) - 1) * n, len(rows) * n))], TIRE))
    finish(o, 38)
    return o


def bumpers(parts):
    parts += [beam(BEAM_F, SECTION), beam(BEAM_B, SECTION, .022)] + both([horn(True), horn(False)])
    parts += plate_light(.5520)
    pipe = [Vector(p) for p in ((-.480, -1.700, .300), (-.520, -1.900, .345), (-.545, -2.010, .392), (-.552, -2.070, .388), (-.556, -2.150, .350))]
    parts += [tube(smooth_line(pipe, 3), .0205, STEEL, 12), turned([(.0010, .0200), (.0014, .0180), (.0008, 0)], 14, TIRE, pipe[-1], (pipe[-1] - pipe[-2]).normalized())]


def plate_light(z):
    """The lamp of the number plate on the shelf of the bumper."""
    return [box((0, -2.196, z + .012), (.128, .056, .024), CHROME, .004, 2, rot=(-.22, 0, 0), taper=(.94, .80)), box((0, -2.172, z + .020), (.110, .006, .012), PLATE)]


def floor(parts):
    """What closes the view below: tank, engine and the rear apron."""
    parts += [box((0, 1.78, .440), (1.20, .30, .16), TIRE, .012, 1), box((0, -1.86, .450), (1.16, .30, .15), TIRE, .012, 1), box((0, -1.72, .335), (.84, .40, .13), TIRE, .03, 1), box((0, 1.36, .285), (.76, .46, .10), TIRE, .03, 1)]
    bow = lambda x: .060 * x * x + .040 * (abs(x) / .72) ** 6
    apron = sheet([[Vector((x, y + bow(x), z)) for y, z in ((-2.150, .505), (-2.146, .425), (-2.120, .398), (-1.96, .385))] for x in np.linspace(-.72, .72, 15)], PAINT, (0, 1, .2))
    finish(apron, 35)
    parts.append(apron)


# --- Wheel and cabin -------------------------------------------------------------------------

def plate_cross():
    """The silver plate of the wheel: a disc with four slots, each arm forked by a notch at its edge."""
    r, w, quarter = .1410, .0200, []
    a = math.sqrt(r * r - w * w)
    for u, v in ((.0430, 0), (.0470, -.0140), (.0560, -w), (.1000, -w), (a - .006, -w)):
        quarter.append((u, v))
    d = math.pi / 4
    line = []
    for k in range(4):
        turn = lambda p, t: (p[0] * math.cos(t) - p[1] * math.sin(t), p[0] * math.sin(t) + p[1] * math.cos(t))
        slot = [turn((u, -v), 2 * k * d + d) for u, v in quarter]                       # the side of the slot towards the next arm
        arm = [(r * math.cos(t), r * math.sin(t)) for t in (.60, .42, .275)] + [(.1160, .0215)]
        arm = arm[::-1]
        next_ = [turn((x, -y), 2 * (k + 1) * d) for x, y in arm[::-1]] + [turn((x, y), 2 * (k + 1) * d) for x, y in arm]
        back = [turn((u, v), 2 * (k + 1) * d + d) for u, v in quarter][:0:-1]
        line += slot + next_ + back
    high = lambda x, y, s=0.0: .0520 - .55 * (x * x + y * y) - s
    v, f, n = fill([Vector(p) for p in line], .05)
    verts = [Vector((high(*p), p[0], p[1])) for p in v]
    small = [Vector((high(*p) + .0030, *(Vector(p) - (Vector(p)) * 0))) for p in v]
    inner = badges.grown([Vector(p) for p in line], -.0030)
    top = [Vector((high(*p) + .0030, p[0], p[1])) for p in inner] + [Vector((high(*p) + .0030, p[0], p[1])) for p in v[n:]]
    base, rim, low = len(top), [Vector((high(*p), p[0], p[1])) for p in line], [Vector((high(*p) - .0160, p[0], p[1])) for p in line]
    m = len(line)
    faces = [list(t) for t in f] + [[i, (i + 1) % m, base + (i + 1) % m, base + i] for i in range(m)] + [[base + i, base + (i + 1) % m, base + m + (i + 1) % m, base + m + i] for i in range(m)]
    o = make("plate", top + rim + low, faces, RIM)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(x.normal.x * x.calc_area() for x in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    o.data.materials.append(mat(TIRE))          # the walls of the slots are in the dark
    for p in o.data.polygons:
        if abs(p.normal.x) < .3:
            p.material_index = 1
    return o


TIRE_LINE = [(.066, .172), (.077, .190), (.0825, .222), (.078, .255), (.062, .277), (.032, RADIUS), (.028, .279), (.022, RADIUS)]


def tire(line=TIRE_LINE):
    return spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(line + [(-x, r) for x, r in line[::-1]])], 26)


def wheel():
    """A silver plate like a cross with four slots before a dark disc, within a bright ring."""
    parts = [tire(), plate_cross(), spin([(.0260, 0, None), (.0260, .1000, TIRE), (.0220, .1440, TIRE), (.0300, .1470, TIRE), (.0330, .1500, RIM), (.0600, .1585, RIM), (.0700, .1640, RIM), (.0735, .1710, RIM), (.0700, .1770, RIM), (-.062, .176, TRIM), (-.062, 0, TRIM)], 28)]
    for k in range(4):
        parts.append(turned([(-.004, .0085), (.0080, .0080), (.0096, .0050), (.0096, 0)], 6, RIM, polar(.0290, .0580, math.tau * (k + .5) / 4), (1, 0, 0)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts):
    """Beige velours and a beige dashboard, whatever the colour outside."""
    start = len(parts)
    cabin(parts, SEAT_AT, [-.42, math.pi + .42], .350, .930, .690, shelf=(-1.42, .930, .66), pod=.245, pleats=5)
    CAR.beside_wheels(parts)
    for o in parts[start:]:
        if o.dimensions.y > 2:                    # the floor of the cabin ends before the wells of the rear wheels
            for v in o.data.vertices:
                v.co.y = max(v.co.y, -.930)
    dash = max((o for o in parts[start:] if o.data.materials[0] == mat(CABIN) and min(v.co.y for v in o.data.vertices) > .2), key=lambda o: o.dimensions.x)
    for o in parts[start:]:
        for i, m in enumerate(o.data.materials):
            if m == mat(SEAT) or o == dash:
                o.data.materials[i] = mat(CREAM)
    parts += looking_glass(.205, 1.290, (0, 1.372))


# --- From afar -------------------------------------------------------------------------------

ROUGH_F = [(.952, .200), (.990, .392), (1.120, .575), (1.300, .648), (1.440, .636), (1.575, .559), (1.628, .430), (1.629, .200)]
ROUGH_B = [(-.955, .200), (-.990, .430), (-1.110, .549), (-1.270, .591), (-1.420, .586), (-1.560, .525), (-1.645, .400), (-1.655, .200)]


def traffic(level, tx=False):
    far = level == "far"
    stations = [REAR, -2.10, -1.98, -1.70, -1.38, -1.172, -.95, -.20, .35, .96, 1.62, 2.03, FRONT] if far else [REAR, -2.09, -1.62, -1.172, -.60, .20, .96, 1.62, 2.05, FRONT]
    k, arches = 3 if far else 6, [ROUGH_F, ROUGH_B] if far else [a[:1] + a[2:6] + a[7:] for a in (ROUGH_F, ROUGH_B)]
    arches = [[p for p in a[:-1] for _ in range(k)] + a[-1:] for a in arches]
    quarter = [(-.993, .962), (-.851, 1.311), (-1.117, 1.268), (-1.591, 1.055), (-1.553, .978)] if far else [(-.993, .962), (-.851, 1.311), (-1.117, 1.268), (-1.555, 1.035), (-1.500, .972)]
    panes = [[p[:2] for p in WINDOWS[0] if p[:2] != (.300, 1.309)], [p[:2] for p in WINDOWS[1]], quarter]
    parts, hull = light(COACH, level, stations, arches, panes, ((FROM_FRONT, GLASS_AT.outline(.030)), (FROM_BACK, FAR_BACK)), CAR.inner + .01, CAR.sill)
    parts += [decal(hull, FROM_BACK, box_of(-.250, .250, .636, .738), TRIM, .006), decal(hull, FROM_BACK, box_of(-.690, .690, .917, .929), RIM, .006)]
    right = [decal(hull, FROM_BACK, box_of(.374, .551, .688, .746), PRESSED, .006), decal(hull, FROM_BACK, box_of(.551, .755, .688, .746), AMBER, .006), decal(hull, FROM_BACK, box_of(.374, .755, .614, .688), TAIL, .006), decal(hull, SIDE_R, box_of(-2.20, -2.080, .640, .740), AMBER, .004)]
    if tx:
        parts.append(decal(hull, FROM_FRONT, mirror_x([(0, .600), (.740, .628), (.736, .766), (0, .774)]), RIM, .004))
        parts.append(decal(hull, FROM_FRONT, box_of(-.428, .428, .612, .764), TRIM, .008))
        n = 6
        right += [decal(hull, FROM_FRONT, [(x + r * math.cos(math.tau * i / n), z + r * math.sin(math.tau * i / n)) for i in range(n)], LAMP, .009) for x, z, r in ((.519, .690, .064), (.664, .697, .064))]
    else:
        parts.append(decal(hull, FROM_FRONT, box_of(-.442, .442, .600, .773), TRIM, .004))
        right.append(decal(hull, FROM_FRONT, [(.448, .604), (.738, .630), (.734, .763), (.448, .770)], LAMP, .005))
    if far:
        right += [decal(hull, SIDE_R, [(1.24, .728), (-2.03, .738), (-2.03, .757), (1.24, .748)], TIRE, .006), box((.665, 2.140, .424), (.170, .02, .062), AMBER, 0, rot=(0, 0, -.2))]
    parts += both(right)
    ends = (0, 3, 5, 7, 9, 12) if far else (0, 5, 8, 12)
    for half, drop in (LIGHT_TX if tx else ((BEAM_F, 0), (BEAM_B, .022))):
        rows = []
        for p in plan([half[i] for i in ends], 0):
            s, e = math.copysign(1, p.y), smooth(1.95, 2.20, abs(p.y))
            inwards = Vector((-math.copysign(1 - .6 * e, p.x) if abs(p.x) > .01 else 0, -s * e, 0))
            rows.append([Vector((p.x, p.y, z - drop)) + inwards * d for z, d in (((.588, .10), (.548, .010), (.500, 0), (.440, .012), (.440, .10)) if tx else ((.588, .10), (.550, .010), (.536, .001), (.487, .004), (.485, .10)))])
        m = 5
        parts.append(solid(make("bumper", [v for r in rows for v in r], [[i * m + q, i * m + (q + 1) % m, (i + 1) * m + (q + 1) % m, (i + 1) * m + q] for i in range(len(rows) - 1) for q in range(m)] + [list(range(m)), list(range((len(rows) - 1) * m, len(rows) * m))], TIRE)))
        parts[-1].data.materials.append(mat(CHROME))
        for i in range(len(rows) - 1):
            for q in (0, 1):
                parts[-1].data.polygons[i * m + q].material_index = 1
    return [o for o in parts if o] + [box((0, 2.158, .356), (.505, .012, .104), TRIM)]


LIGHT_TX = ()


def openings(tx):
    """What is cut out of the body besides windows and wheels."""
    def more(skin):
        cuts = [pocket(skin, FROM_FRONT, rounded(FACE, .01, 4), .100 if tx else .062, TRIM, .06)]
        y = lambda x: -2.100 + .024 * (max(abs(x) - .378, 0) / .392) ** 1.6
        floor_ = [(x, y(x)) for x in (.790, .74, .66, .56, .46, .378, 0, -.378, -.46, -.56, -.66, -.74, -.790)]
        cuts.append(prism([(.95, -2.4), (.95, -2.066), *floor_, (-.95, -2.066), (-.95, -2.4)], "z", *BED, PAINT))
        for line in map(cup, HANDLES):
            cuts += both([pocket(skin, SIDE_R, line, .016, PAINT, .03, draft=.007, lift=.002)])
        return cuts
    return more


def build():
    parts, panes = [], []
    skin, screen = shell(parts, panes, openings(False))
    parts += both(sides(skin)) + lid(skin, screen) + mirror()
    parts.append(laid(skin, SIDE_R, FLAP + FLAP[:1], .0042, TIRE))
    face(parts, skin)
    tail(parts, skin)
    parts += badges.label(badges.spot(skin, FROM_BACK, (-.5695, .7890), True), .226, .0310, "RENAULT 20 TS", RIM, TRIM, .0170, .208, bold=.02)
    parts += badges.label(badges.spot(skin, FROM_BACK, (.600, .7900), True), .136, .0285, "2 litres", TRIM, RIM, .0190, .112, slant=.10, bold=.03)
    bumpers(parts)
    floor(parts)
    interior(parts)
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("renault20", AXLE, RADIUS, .165, TRACK, .177, lambda p: True, lift=.016, far_only=traffic, disc=STEEL), build)
