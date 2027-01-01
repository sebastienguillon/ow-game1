"""Fiat Panda 45 of 1980 to 1984, the first one: three doors, flat glass and a grille of painted steel. Run as in carkit.py.

Measured in eight photos of five cars at once (three of them are Italdesign's own studio pictures). What makes the shape: a plain box in which every pane is flat, a clamshell bonnet whose sides come down
to the crease along the car, a tailgate that stands proud of the body like a lid, one dark grey band of bumpers and lower flanks all around, and a nose with slots on the driver's side only.
Widths, lengths and heights below are those of the photos' common frame. `placed` turns them into the published ones at the end.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from audi80 import Way, laid
from classic_wheels import mesh, polar, spin
from family import *
from talbot1308 import hair, reflector, swab

AXLE, TRACK, RADIUS = 1.080, (.627, .6245), .271
NARROWER, RIDE = .987, .035      # the frame of the photos is 1.3% wider than the published 1,460 mm, and the body stands this much higher on its wheels than it is drawn
FRONT, REAR = 1.640, -1.608
SEAT_AT = (.315, -.130, .475)
PLATE_TEXT = "3516 RK 75"
BAND, SOFT = SLATE, .70      # bumpers and lower flanks: dark grey plastic paint, and how much light it gets (the catalogue's #4f5256 lies between two materials of the kit)

# --- Lines along the car -----------------------------------------------------------------------

# Along the middle: the tail and the gate in one plane each, the roof, and the bonnet where it really lies.
CENTRE = Curve((REAR, .9452), (-1.589, .9667), (-1.270, 1.3236), (-1.245, 1.3515), (-1.232, 1.3625), (-1.215, 1.3710), (-1.19, 1.3775), (-1.10, 1.3885), (-.9, 1.3945), (-.6, 1.3970), (-.3, 1.3945), (-.1, 1.3860), (.05, 1.3745), (.15, 1.3620), (.20, 1.3530), (.25, 1.3390))
HOOD = Curve((.68, .9300), (.76, .9262), (.823, .9250), (.886, .9200), (.948, .9115), (1.01, .9045), (1.072, .8965), (1.134, .8870), (1.196, .8785), (1.257, .8690), (1.319, .8595), (1.380, .8485), (1.441, .8370), (1.502, .8240), (1.533, .8160), (1.564, .8070), (1.592, .7980), (1.607, .7925), (1.620, .7860), (1.630, .7785), (1.637, .7705), (FRONT, .7640))
# Height of the crease along the side and of the bend right below the windows.
WAIST = Curve((-1.62, .8610), (-.8, .8580), (-.4, .8550), (0, .8470), (.2, .8420), (.4, .8370), (.62, .8290), (.80, .8290), (.9, .8220), (1.0, .8170), (1.1, .8090), (1.2, .8020), (1.3, .7940), (1.4, .7850), (1.5, .7740), (1.56, .7670), (1.64, .7560))
KINK = Curve((-1.62, .9540), (-1.29, .9500), (-.45, .9390), (.54, .9140), (.70, .9080))
# Half width over the height at the rear edge of the door. Along the crease the lower panel ends in a ledge of half a centimetre, which catches the light as a fine line.
SECTION = Curve((.262, .6620), (.268, .6760), (.285, .6860), (.35, .6980), (.40, .7130), (.45, .7260), (.50, .7370), (.54, .7400), (.57, .7395))
UPPER = Curve((.585, .7265), (.63, .7260), (.66, .7250), (.70, .7230), (.74, .7180), (.78, .7112), (.82, .7045), (.84, .7015), (.8525, .6995), (.90, .690))
# How much further in the flank stands towards both ends.
INWARD = Curve((-1.62, .0640), (-1.5620, .0640), (-1.5590, .0605), (-1.5530, .0550), (-1.5440, .0490), (-1.5300, .0430), (-1.5000, .0350), (-1.45, .0280), (-1.29, .0170), (-1.0, .0060), (-.70, .0010), (-.45, 0), (.30, 0), (.61, .0050), (.8, .0150), (1.0, .0285), (1.2, .0425), (1.4, .0555),
               (1.50, .0615), (1.53, .0655), (1.555, .0735), (1.572, .0845), (1.585, .1010), (1.595, .1230), (1.602, .1460), (1.606, .1660), (1.609, .1850))
BOW = Curve((0, 0), (.20, .0010), (.30, .0040), (.375, .0090), (.45, .0150), (.55, .0235), (.62, .0300), (.80, .0300))      # how far the face stands back towards its corners
LEAN = Curve((.26, .0900), (.40, .0780), (.54, .0600), (.580, .0480), (.592, .0300), (.598, .0060), (.606, .0005), (.68, .0040), (.775, .0140), (.80, .0140))      # and over the height: the bumper hides the foot


def nosing(s):
    return smooth(1.34, FRONT, s)


def pulled(s):
    return smooth(1.48, FRONT, s)


def true(s):
    """Where the flank of a station lies along the car: in front both the bow and the lean of the face bend it back."""
    return s - nosing(s) * .0245 - pulled(s) * .0060


def w(x):
    return lambda s: x - INWARD(true(s))


def on_hood(s):
    return smooth(.66, .80, s)


def under_bumper(s):
    """Behind the bumpers, which are parts of their own, the skin stands back."""
    t = true(s)
    return .060 * (smooth(1.262, 1.290, t) + smooth(-1.232, -1.262, t))


# The front arch stands out: a sloping facet 4 cm wide, and below it, down to the opening, an upright lip. This is where the facet leaves the flank, in side view (measured on studio_fl, laid flat).
FLARE = [Vector(p) for p in ((.735, .235), (.735, .325), (.737, .415), (.750, .475), (.775, .535), (.800, .585), (.830, .618), (.860, .650), (.900, .673), (1.000, .684), (1.100, .688), (1.200, .685), (1.270, .679), (1.310, .655), (1.340, .620), (1.345, .585), (1.400, .400))]
RISE = Curve((.700, .6450), (.830, .6450), (.860, .6515), (.900, .6735), (1.000, .6840), (1.100, .6880), (1.200, .6850), (1.265, .6790), (1.310, .6560), (1.340, .6450), (1.360, .6450))
LIP = Curve((.700, .6235), (.880, .6235), (.950, .6380), (1.080, .6450), (1.200, .6410), (1.270, .6300), (1.300, .6235))      # where the facet ends above that lip


def swell(y, z):
    """How far the facet stands out at a point of the side view."""
    if not .70 < y < 1.40 or z > .701:
        return 0
    p = Vector((y, z))
    far = []
    for a, b in zip(FLARE, FLARE[1:]):
        t = min(max((p - a).dot(b - a) / (b - a).length_squared, 0), 1)
        far.append(((p - a.lerp(b, t)).length, (b - a).cross(p - a)))
    d, side = min(far, key=lambda f: f[0])
    return .015 * min(d / .040, 1) if side < 0 else 0


def raised_floor(s):
    """How much higher the shell ends behind the wheels than between them: nothing of it may show below the bumpers."""
    return .105 * smooth(-1.405, -1.440, s) + .050 * smooth(1.450, 1.500, s)


def low(z, n=1, fine=False, crease=False):
    """A line of the grey band."""
    return Line(lambda s: z + raised_floor(s) * (.572 - z) / .310, lambda s: SECTION(z) - INWARD(true(s)) - under_bumper(s) + swell(true(s), z), n, crease, fine)


def panel(z, n=1, fine=False):
    """A line between the band and the crease: it gives way where the crease comes down to the nose."""
    share = (z - .63) / (.8525 - .63)
    height = lambda s: .63 + (WAIST(s) - .0025 - .63) * share
    return Line(height, lambda s: UPPER(height(s)) - INWARD(true(s)), n, fine=fine)


def ridge(d, n=1, line=RISE):
    """A line along an edge of that facet, d above it."""
    def height(s):
        return line(true(s)) + d

    def half(s):
        return UPPER(height(s)) - INWARD(true(s)) + swell(true(s), height(s))
    return Line(height, half, n)


def over(z, x, n=1, fine=False):
    """A line above the crease, at the height z where the door ends. At the bonnet the side is steeper and goes up no further than its edge."""
    def height(s):
        h = WAIST(s) + .0025 + (KINK(s) - WAIST(s) - .0025) * (z - .8575) / (.9390 - .8575) if z < .9391 else KINK(s) + (z - .9390) * (1.50 - KINK(s)) / (1.50 - .9390)
        return h

    def half(s):
        if s < -1.10:
            return pillar(s, height(s), x)
        k = on_hood(s)
        return (x + (UPPER(WAIST(s) - .0025) - .0035 - .22 * (height(s) - WAIST(s)) - x) * k) - INWARD(true(s))
    return Line(height, half, n, fine=fine)


def pillar(s, z, x):
    """The flank above the crease behind the rear window. There it has no bend below the windows but is one plane from the crease to the roof. Behind the joint of the gate (`JOINT`) its edge comes in to the face of the gate."""
    x += (.6920 - .2530 * (z - .8575) - x) * smooth(-1.18, -1.42, s)
    k = smooth(-1.500, -1.530, s)
    x -= INWARD(s) * (1 - k) + (.0400 + .18 * min(max(-1.530 - s, 0), .036)) * k
    return x + (.6060 - x) * min(max((JOINT - s) / .036, 0), 1) ** 1.2


LINES = [low(.262), low(.268, 1, True), low(.285, 1, True), low(.35), low(.40, 1, True), low(.45, 1, True), low(.50, 1, True), low(.54), Line(.572, lambda s: .7392 - INWARD(true(s)) - under_bumper(s) + swell(true(s), .572), 1, True),
         Line(lambda s: .5865 + .0100 * under_bumper(s) / .060, lambda s: .7268 - INWARD(true(s)) - under_bumper(s) + swell(true(s), .5865), 1, True),
         Line(.6060, lambda s: .7262 - INWARD(true(s)) + swell(true(s), .6060), 1, True), ridge(-.002, 1, LIP), ridge(.002, 1, LIP), ridge(-.003), ridge(.005, 2), panel(.74, 1, True), panel(.78, 1), panel(.82, 1, True), panel(.84, 1), panel(.8525, 1, True),
         over(.8575, .6920, 1), over(.880, .6830, 1, True), over(.900, .6755, 1), over(.920, .6680, 1, True), over(.9390, .6590, 1, True), over(.950, .6558, 1), over(1.05, .6360, 2), over(1.15, .6150, 1, True), over(1.25, .5925, 2), over(1.50, .5400, 1)]

# The gate wraps around the corners of the tail: between the edge of its face (here over the length of the car) and the joint on the flank lies a broad bevel, whose foot is 2 cm lower.
EDGE_X = Curve((-1.60, .6030), (-1.557, .6010), (-1.53, .5860), (-1.50, .5760), (-1.46, .5670), (-1.40, .5570), (-1.32, .5480), (-1.25, .5390), (-1.21, .5300))
JOINT = -1.569      # where that joint runs upright, above the lamps
_flanks = {}


def flank_at(s):
    if s not in _flanks:
        _flanks[s] = COACH.flank(s)
    return _flanks[s]


def bevel(a, s):
    """How much lower the gate lies on that bevel."""
    k = smooth(-1.205, -1.235, s)
    if not k:
        return 0
    e = EDGE_X(s)
    v = a - e
    return k * .020 / max(flank_at(s)(CENTRE(s) - .038) - e, .010) * .5 * (v + math.sqrt(v * v + .003 ** 2))


def bonnet(a, s):
    """Flat in the middle between two soft folds, which begin at the ends of the cowl grilles and run out towards the nose."""
    fold = .41 - .10 * smooth(.75, 1.25, s)
    k = smooth(1.45, .80, s)
    fall = Curve((.80, .0350), (1.0, .0300), (1.2, .0240), (1.4, .0160), (1.5, .0120), (1.60, .0060), (FRONT, .0035))(s)
    u = a / .65
    soft = lambda v: .5 * (v + math.sqrt(v * v + .0016))
    bent = (soft(a - fold) - soft(-fold)) / (soft(.65 - fold) - soft(-fold))
    return HOOD(s) - fall * (bent * k + u * u * (1 - k))


def top(x, s):
    a = abs(x)
    if s > .69:
        return bonnet(a, s)
    z = CENTRE(s) - .050 * a * a * smooth(-1.245, -1.12, s)
    z -= smooth(-1.235, -1.20, s) * .46 * max(a - .515, 0)      # outside the black strips the roof falls to its edge
    return z - bevel(a, s)


def corner(s):
    if s > .5:
        return (.009, .008) if s < 1.56 else (.009 + .012 * smooth(1.56, FRONT, s),) * 2
    if s < -1.5610:
        return .005, .006
    if s < -1.20:
        k = smooth(-1.235, -1.20, s)
        return .0040 * (1 - k) + .022 * k, .0045 * (1 - k) + .017 * k
    return .022, .017


def across(s):
    """Columns of the top. Beside the rear window two of them follow the edge of the gate."""
    if s > .30 or s < -1.5610 or s > -1.205:
        return [0, .012, .03, .055, .10, .18, .28, .38, .50, .66, .83, 1]
    x = COACH.flank(s)
    half = x(COACH.edge(s, x)) - corner(s)[0]
    e = EDGE_X(s)
    at_ = [half, e + .0100, e + .0035, e - .0005, e - .0045, e - .030, .44, .36, .27, .18, .09, 0]
    return [max(0, 1 - v / half) for v in at_]


def warp(x, y, z):
    # Below the lock the tailgate bends in towards the bumper, and what the bumper hides stands further back.
    return x, y - nosing(y) * BOW(abs(x)) - pulled(y) * LEAN(z) + smooth(-1.50, REAR, y) * (.25 * min(max(.648 - z, 0), .050) + .018 * smooth(.598, .56, z)), z


SCREEN = Windscreen((.542, .230, 1.341, 0, .004), (.639, .686, .952, 0, 0), (.655, .742, -.014), None, .030, (.050, .075), tight=.010, back=.20, ahead=.16, reach=1.03)
STATIONS = [REAR, -1.6065, -1.604, -1.600, -1.590, -1.577, -1.566, -1.5625, -1.5592, -1.5565, -1.552, -1.546, -1.538, -1.526, -1.510, -1.488, *np.linspace(-1.455, -1.265, 7), -1.250, -1.243, -1.236, -1.230, -1.223, -1.215, -1.208, -1.200, -1.190, -1.170, -1.13, -1.05, -.90, -.80, -.775, -.70, -.50, -.25, 0, .10, .16, .20,
            .77, .80, .83, .86, .90, .95, 1.01, 1.08, 1.15, 1.21, 1.26, 1.30, 1.34, 1.38, 1.42, 1.46, 1.50, 1.53, 1.552, 1.570, 1.584, 1.595, 1.604, 1.612, 1.619, 1.625, 1.630, 1.634, 1.637, FRONT]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .006, .005, floor=lambda s: .256 + raised_floor(s), screen=SCREEN)
COACH.valley = "flat"
COACH.cols = {None: ([.25, .50, .75, .90, 1], [.20, .40, .58, .70, .82, .92, 1]), "far": 0, "tiny": 0}

ARCH_F = [(1.445, .235), (1.432, .335), (1.395, .405), (1.360, .465), (1.322, .530), (1.290, .580), (1.272, .605), (1.240, .616), (1.160, .6215), (1.070, .6240), (.985, .6215), (.910, .6160), (.870, .607), (.840, .580), (.812, .535), (.788, .475), (.774, .415), (.768, .355), (.770, .295), (.776, .235)]
ARCH_B = [(-.822, .235), (-.810, .275), (-.803, .305), (-.800, .335), (-.801, .375), (-.804, .415), (-.812, .455), (-.825, .495), (-.842, .530), (-.862, .565), (-.880, .585), (-.902, .603), (-.932, .6145), (-1.000, .616), (-1.100, .617), (-1.200, .616), (-1.248, .611), (-1.268, .592), (-1.300, .548), (-1.335, .488), (-1.362, .428), (-1.382, .380), (-1.397, .330), (-1.405, .235)]
DOOR_GLASS = [(.522, .9245, .014), (-.3820, .9470, .014), (-.3910, 1.3070, .030), (.1830, 1.2890, .035)]
REAR_GLASS = [(-.4890, .9490, .020), (-1.2730, .9640, .075), (-1.0620, 1.2990, .040), (-.4890, 1.3070, .025)]
BACKLIGHT = mirror_x([(0, 1.3125, .5), (.4745, 1.3125, .045), (.5375, .9785, .060), (0, .9785, .5)])


def wider(path, d=.010):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


CAR = Family(COACH, (wider(ARCH_F), ARCH_B), [DOOR_GLASS, REAR_GLASS], SCREEN.outline(), BACKLIGHT, (-1.400, .640, .300, (-.690, .600)), .48, None, (.022, .030, .027), (None, None), .02, .05, lips=(None, None), rubber=(TIRE, TIRE), under=-.95, bowed=True)


# --- The pressing ----------------------------------------------------------------------------

def nose(u, v, d=0.0):
    """A point on the face, d ahead of it."""
    return Vector((u, FRONT - BOW(abs(u)) - LEAN(v) + d, v))


MOUTH = mirror_x([(0, .7755, .5), (.5865, .7755, .004), (.5865, .5970, .004), (0, .5970, .5)])
RECESS = mirror_x([(0, .8360, .5), (.2770, .8360, .014), (.2770, .7090, .014), (0, .7090, .5)])      # around the number plate
GRIP = [(-.4625, .8460), (-.4800, .8360), (-.4920, .8120), (-.4930, .7870), (-.4810, .7680), (-.4625, .7560)]


def paint(hull):
    """The grey band, and black behind the lamps."""
    for f in (SIDE_R, SIDE_L):
        painted(hull, f, [(1.5300, .7735), (1.66, .7735), (1.66, .5980), (1.5290, .5980)], TIRE)
        painted(hull, f, [(-1.5560, .8690), (-1.66, .8690), (-1.66, .6150), (-1.5540, .6150)], TIRE)
    for s in SIDES:
        painted(hull, FROM_FRONT, box_of(.5800, .7200, .5980, .7735, s), TIRE)
        painted(hull, FROM_BACK, [(s * .5600, .8690), (s * .7200, .8690), (s * .7200, .6150), (s * .5420, .6150)], TIRE)
    # The boards in front and behind also see the flanks, which face them a little: those stay painted.
    names = [m.name for m in hull.data.materials]
    for p in hull.data.polygons:
        if names[p.material_index] == mat(TIRE).name and -1.5555 < p.center.y < 1.5295 and p.center.z > .5980:
            p.material_index = names.index(mat(PAINT).name)
    for f in (SIDE_R, SIDE_L):
        painted(hull, f, [(-1.27, .6175), (1.29, .6175), (1.29, .2640), (-1.27, .2640)], BAND)
        # Between wing and bumper there is a dark gap.
        painted(hull, f, [(1.29, .6085), (1.66, .6085), (1.66, .5600), (1.29, .5600)], TIRE)
        painted(hull, f, [(-1.27, .6175), (-1.5560, .6175), (-1.5560, .5600), (-1.27, .5600)], TIRE)
        # Edges for the marks that `shell` gives the corners of the lamps.
        painted(hull, f, [(1.5300, .7735), (1.66, .7735), (1.66, .8200), (1.5300, .8200)], PAINT)
        painted(hull, f, [(-1.5555, .8690), (-1.66, .8690), (-1.66, .9200), (-1.5555, .9200)], PAINT)


def shell(parts, panes):
    def more(skin):
        return [pocket(skin, FROM_FRONT, rounded(MOUTH, .004, 2), .085, TIRE, .05)] + both([pocket(skin, SIDE_R, rounded(GRIP, .008, 3), .014, PAINT, .03, draft=.006, lift=.003)]) + [pocket(skin, FROM_BACK, rounded(RECESS, .012, 3), .0045, PAINT, .03, draft=.004, lift=.003)]
    dark = [(TIRE, lambda c, n, z: (c.y > 1.292 or c.y < -1.272) and c.z < .600)]
    skin = CAR.shell(parts, panes, more, dark, paint)
    # The wheel wells are black inside: satin metal mirrors the sky in there. Only the edge of the metal around them is grey, folded in by 14 mm.
    names = [m.name for m in parts[0].data.materials]
    for p in parts[0].data.polygons:
        if names[p.material_index] == mat(TRIM).name and p.center.z < .68 and abs(p.center.x) > .40:
            p.material_index = names.index(mat(TIRE).name)
    # From 16 m on the simplifier dragged the corners of the black behind the lamps 10 cm along the wing. It has to keep a point where three marks meet.
    marks = parts[0].data.attributes.get("badge") or parts[0].data.attributes.new("badge", "INT", "FACE")
    for p, m in zip(parts[0].data.polygons, marks.data):
        if abs(p.normal.x) > .7 and p.center.z > .6130 and (p.center.y > 1.5297 or p.center.y < -1.5552):
            m.value = 3
    for path, a, b, foot in ((wider(ARCH_F), .750, 1.285, (.7640, .2660)), (ARCH_B, -1.240, -.795, (-.8130, .2660))):
        line = [Vector(q) for q in path if a <= q[0] <= b and q[1] > .270]
        line = line + [Vector(foot)] if path is not ARCH_B else [Vector(foot)] + line
        c, rows = Vector((sum(q.x for q in line) / len(line), .35)), []
        for q in line:
            p = SIDE_R.shoot(skin, tuple(q + (q - c).normalized() * .006))[0]
            rows.append([Vector((p.x - d, *(q + (c - q).normalized() * .0012))) for d in (.0005, .0050, .0140)])
        parts += both([dimmed(badges.marked(6)(sheet)(rows, BAND, (0, *(line[len(line) // 2] - c))), .62)])
    for o in parts[1:]:      # the rubber of the side windows is as black as that of the screens
        for i, m in enumerate(o.data.materials):
            if m.name == mat(TRIM).name:
                o.data.materials[i] = mat(TIRE)
    return skin


def placed(*objs):
    """From the frame of the photos to the published size, and up to where the body stands on its wheels."""
    for o in objs:
        o.data.transform(o.matrix_world.inverted() @ Matrix.Translation((0, 0, RIDE)) @ Matrix.Diagonal((NARROWER, 1, 1, 1)) @ o.matrix_world)
    return objs


def solid_of(rows, material, angle=40):
    """A closed body from rings of points."""
    n = len(rows[0])
    vs = [tuple(v) for row in rows for v in row]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)] + [tuple(range(n)), tuple((len(rows) - 1) * n + j for j in range(n))]
    o = solid(mesh(vs, fs, [material] * len(fs)))
    finish(o, angle)
    return o


def boss(skin, frame, foot, head, low_, high_, material, angle=30):
    """A solid on the skin: its outline at the foot, and a smaller one at the height `high_`. low_: how high the walls stand before they lean in."""
    hits = [[frame.shoot(skin, p)[:2] for p in line] for line in (foot, head)]
    return solid_of([[a - n * .006 for a, n in hits[0]], [a + n * low_ for a, n in hits[0]], [a + n * high_ for a, n in hits[1]]], material, angle)


# --- Nose ------------------------------------------------------------------------------------

class Ahead:
    """The face as a drawing board for badges: x to the right as one sees it from in front, y up, z towards the viewer."""
    skin = None

    def __init__(self, x=0.0, z=0.0, d=0.0):
        self.x, self.z, self.d = x, z, d

    def __call__(self, x, y, z=0.0):
        return nose(-(self.x + x), self.z + y, self.d + z)

    def moved(self, x=0.0, y=0.0, z=0.0, turn=0.0):
        return Ahead(self.x + x, self.z + y, self.d + z)


def flat(place, loops, extra, material, z0, z1):
    """A plate with holes: loops[0] is its outline. extra: points in it, so that it follows the bow of the face."""
    edges, vs = [], []
    for loop in loops:
        n = len(vs)
        vs += [Vector(p[:2]) for p in loop]
        edges += [(n + i, n + (i + 1) % len(loop)) for i in range(len(loop))]
    vs += [Vector(p) for p in extra]
    v, _, f, *_ = badges.delaunay_2d_cdt(vs, edges, [], 1, 1e-7)
    keep = []
    for t in f:
        mid = sum((v[i] for i in t), Vector((0, 0))) / 3
        if badges.within(loops[0], mid) and not any(badges.within(loop, mid) for loop in loops[1:]):
            keep.append(t)
    return badges.raised(place, [tuple(p) for p in v], keep, material, z0, z1)


def slot(x, z0, z1, w, n=3):
    """An upright slot with round ends."""
    r = w / 2
    return [(x + r * math.cos(a), z1 - r + r * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)] + [(x - r * math.cos(a), z0 + r - r * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)]


def grille():
    """The painted panel between the lamps: nineteen slots before the radiator, on the driver's side only."""
    line = [Vector(p) for p in rounded(box_of(-.3700, .3700, .6090, .7700), .012, 4)]
    less = [Vector(p) for p in badges.grown(line, -.0028)]
    slots = [slot(-.0240 + .02056 * i, .6250, .7520, .0092) for i in range(19)]
    # Close to the slots the sheet needs no more points, on the smooth side it does.
    extra = [(x, z) for x in np.linspace(-.3300, -.0600, 6) for z in (.6400, .6900, .7400)]
    sheet_ = flat(Ahead(), [[tuple(p) for p in less]] + slots, extra, PAINT, -.0045, 0)
    edge = sheet([[nose(-a.x, a.y, -.0200), nose(-a.x, a.y, -.0028), nose(-b.x, b.y, 0)] for a, b in zip(line + line[:1], less + less[:1])], PAINT, (0, -1, 0))
    finish(edge, 30)
    # Behind it the black frame that carries the lamps.
    return [sheet_, edge]


@badges.emblem
def fiat_plate(place, w, h, lean=.29, z=.0042):
    """FIAT as on the cars of 1980: four black fields in a bright frame, all leaning forwards."""
    skew = lambda loop: [(x + y * lean, y) for x, y in loop]
    out = [badges.plate(place, skew(badges.slab_of(w, h)), STEEL, 0, z), badges.plate(place, skew(badges.slab_of(w - h * .18, h * .82)), TIRE, z - .0010, z + .0004)]
    u = (w - h * .18) / 4
    for i in range(4):
        x = (i - 1.5) * u
        if i:
            out.append(badges.stroke(place, skew([(x - u / 2, -h * .41), (x - u / 2, h * .41)]), h * .060, RIM, z, z + .0010))
        if "FIAT"[i] == "I":
            out.append(badges.stroke(place, skew([(x, -h * .27), (x, h * .27)]), h * .130, RIM, z + .0002, z + .0012))
        else:
            out.append(badges.word(place.moved(x, 0), "FIAT"[i], h * .54, RIM, u * (.66 if i == 2 else .56), z + .0002, z + .0012, .030, 1.0, lean, fine=1))
    return out


BULB = Vector((.4755, .6870))
LAMP_BOX = (.3745, .5845, .6095, .7655)


def headlamp(panes):
    """One large pane, fluted all around, in a thin black frame: a milky field with a round bowl in its middle that is cut off level above and below, and a grey strip beside the flasher."""
    x0, x1, z0, z1 = LAMP_BOX
    frame = [Vector(p) for p in rounded(box_of(x0, x1, z0, z1), .008, 3)]
    edge = [Vector(p) for p in badges.grown(frame, -.0055)]
    out = [sheet([[nose(*a, -.0400), nose(*a, .0000), nose(*a.lerp(b, .25), .0012), nose(*a.lerp(b, .8), .0008), nose(*b, -.0070)] for a, b in zip(frame + frame[:1], edge + edge[:1])], PLASTIC, (0, -1, 0))]
    finish(out[0], 40)
    deep = lambda u, z, d=0.0: nose(u, z, d - .0065)
    ring_ = []
    for a in np.linspace(0, math.tau, 48, endpoint=False):
        p = Vector((math.cos(a), math.sin(a))) * .0820
        ring_.append(Vector((BULB.x + p.x, BULB.y + min(max(p.y, -.0640), .0625))))

    class Deep(Ahead):
        def __call__(self, x, y, z=0.0):
            return deep(x, y, z)
    # The milky field is white glass. Its flutes are darker threads on it, those before the bowl paler ones: both only close by, or they shimmer.
    field = flat(Deep(), [[tuple(p) for p in edge], [tuple(p) for p in ring_]], [], PLATE, 0, 0)
    if sum(p.normal.y for p in field.data.polygons) < 0:
        field.data.flip_normals()
    out.append(badges.marked(1)(lambda: dimmed(field, .82))())
    strip_ = sheet([[deep(x, z, .0006) for z in (z0 + .0075, .6870, z1 - .0075)] for x in (.5675, .5790)], STEEL, (0, -1, 0))
    out.append(dimmed(strip_, .55))
    out += reflector(deep, ring_, BULB, (.1020, .0840))
    at_ = deep(*BULB, -.0300)
    out += [turned([(-.0200, .0200), (.0060, .0195), (.0085, .0150), (.0090, .0060), (.0070, 0)], 18, STEEL, at_, (0, 1, 0))]
    dimmed(out[-1], .45)
    glass = lambda u, z, e: nose(u, z, e - .0022)

    def flute(points, width, material, light_):
        h = hair(glass, points, width)
        h.data.materials[0] = mat(material)
        h.data.attributes["badge"].data.foreach_set("value", [6] * len(h.data.polygons))
        out.append(dimmed(h, light_))
    for i, x in enumerate(np.linspace(.3920, .5610, 21)):
        in_bowl = abs(x - BULB.x) < .0760
        if in_bowl:
            flute([(x, .6960), (x, .7260), (x, .7480)], .0024, LAMP, .70)
        else:
            flute([(x, .6220), (x, .6900), (x, .7500)], .0016, PRESSED, .70)
    for line in ([(BULB.x, .6170), (BULB.x, .6640)], [(BULB.x, .7100), (BULB.x, .7560)]):
        flute(line, .0024, PRESSED, .75)
    for line in ([(.3860, .6175), (.3860, .7560)], [(.5655, .6175), (.5655, .7560)], [(.3860, .6175), (.5655, .6175)], [(.3860, .7560), (.5655, .7560)]):
        flute(line, .0020, PRESSED, .75)
    middle = Vector(((x0 + x1) / 2, (z0 + z1) / 2))
    rings = [(0, -.0060), (0, -.0010), (.030, .0006), (.12, .0014), (.50, .0026), (.97, .0030)]
    pane = badges.marked(7)(sheet)([[nose(*p.lerp(middle, k), e) for k, e in rings] for p in edge + edge[:1]], GLASS, (0, -1, 0))
    finish(pane, 50)
    panes += both([pane])
    return out


class Corner:
    """The right corner of the nose in plan, asked of the finished skin: a share t of the way from the face at half width `a` around to the flank at y = `b`, at any height."""

    def __init__(self, skin, a, b, eye=(.500, 1.500)):
        self.skin, self.a, self.b, self.eye, self.rows = skin, a, b, eye, {}

    def line(self, z):
        key = round(z, 4)
        if key not in self.rows:
            e, pts = Vector((*self.eye, z)), []
            for w_ in np.linspace(.15, 2.0, 90):
                d = Vector((math.sin(w_), math.cos(w_), 0))
                h = self.skin.hit(e + d * .40, -d)
                if h:
                    pts.append(Vector((h[0].x, h[0].y)))
            way = [0.0]
            for p, q in zip(pts, pts[1:]):
                way.append(way[-1] + (q - p).length)
            xs, ys = [p.x for p in pts], [p.y for p in pts]
            s0 = float(np.interp(self.a, xs, way)) if xs[0] < self.a else 0.0
            s1 = float(np.interp(-self.b, [-y for y in ys], way))
            self.rows[key] = way, xs, ys, s0, s1
        return self.rows[key]

    def __call__(self, t, z, d=0.0):
        way, xs, ys, s0, s1 = self.line(z)
        s = s0 + (s1 - s0) * t
        p = lambda k: Vector((float(np.interp(k, way, xs)), float(np.interp(k, way, ys))))
        n = p(s + .006) - p(s - .006)
        n = Vector((-n.y, n.x)).normalized()
        n = n if n.dot(p(s) - Vector(self.eye)) > 0 else -n
        q = p(s) + n * d
        return Vector((q.x, q.y, z))


def flasher(skin):
    """The amber glass around the corner: a raised window in front, a smooth flank, and two screws."""
    way, look, out = Corner(skin, .5885, 1.5310), (-.6, -.8, 0), []
    z0, z1 = .6020, .7700
    us = np.linspace(0, 1, 13)
    lift = lambda t: .0035 + .0050 * max(0, 1 - abs(t - .56) / .30)
    rows = [[way(t, z0, -.006), way(t, z0, lift(t) - .0012), *(way(t, z, lift(t)) for z in (z0 + .0022, .6120, .6220, .6310, .6450, .6800, .7300, z1 - .0022)), way(t, z1, lift(t) - .0012), way(t, z1, -.006)] for t in us]
    rows = [[way(0, p.z, -.006) for p in rows[0]]] + rows + [[way(1, p.z, -.006) for p in rows[-1]]]
    o = sheet(rows, AMBER, look)
    finish(o, 40)
    out.append(dimmed(o, .80))

    def thread(points, width, light_, kind=6):
        h = hair(lambda u, z, d: way(u, z, lift(u) + .0006), points, width)
        h.data.materials[0] = mat(AMBER)
        h.data.attributes["badge"].data.foreach_set("value", [kind] * len(h.data.polygons))
        out.append(dimmed(h, light_))
    # The frame of the window, and the prisms in it.
    k = .0016 / .085      # threads are drawn in shares of the way around
    for u in np.linspace(.10, .46, 9):
        thread([(u, .6250), (u, .6310), (u, .6900), (u, .7450)], k * .7, .66)
    for z in (.6230, .7500):
        out.append(dimmed(sheet([[way(u, z + e, lift(u) + .0008) for e in (-.0010, .0010)] for u in np.linspace(.06, .50, 5)], AMBER, look), .45))
    for u in (.060, .500):
        out.append(dimmed(sheet([[way(u + e, z, lift(u) + .0008) for z in (.6230, .6900, .7500)] for e in (-k * .7, k * .7)], AMBER, look), .45))
    for z in (.6125, .7595):
        at_, out_ = way(.27, z, lift(.27)), (way(.27, z, .02) - way(.27, z, 0)).normalized()
        out += [turned([(-.001, .0058), (.0004, .0055), (.0004, .0045)], 10, TIRE, at_, out_), turned([(.0004, .0045), (.0016, .0038), (.0018, 0)], 8, RIM, at_, out_)]
    return out


def face(parts, skin, panes):
    parts += grille() + fiat_plate(Ahead(-.2045, .6890, .0002), .1160, .0320)
    parts += both(headlamp(panes) + flasher(skin))
    # The black edge under the bonnet's lip and the one between lamp and panel.
    x0, x1, z0, z1 = LAMP_BOX
    for a, b, c, d in ((.3600, x0 + .004, .5980, .7740), (x1 - .004, .5860, .5980, .7740), (x0, x1, .5980, z0 + .004), (x0, x1, z1 - .004, .7740)):
        parts += both([sheet([[nose(x, z, -.0120) for z in (c, d)] for x in (a, b)], TIRE, (0, -1, 0))])


# --- Bonnet, screen and roof -----------------------------------------------------------------

def lid(skin):
    """The bonnet's joint along the crease, the vent, the grilles beside the screen, the single wiper and the jet."""
    joint = badges.marked(1)(laid)
    side = [(y, WAIST(y) + .0008) for y in np.linspace(.8080, 1.5280, 13)]
    out = both([joint(skin, SIDE_R, side, .0065, TIRE, .0030)])
    out.append(joint(skin, FROM_TOP, [Vector(SCREEN.between(1, x)) + Vector((0, .0045)) for x in np.linspace(-.4480, .4480, 41)], .0055, TIRE, .0030, step=.012, tol=.0002))
    vent = badges.marked(1)(patch)
    for x in np.linspace(-.0420, .1830, 12):
        line = lambda w_, a, b: rounded([(x - w_, a), (x + w_, a), (x + w_, b), (x - w_, b)], .003, 1)
        out += [vent("slot", skin, FROM_TOP, line(.0080, .8680, 1.0480), PAINT, .0016, .07), vent("slot", skin, FROM_TOP, line(.0052, .8710, 1.0450), TIRE, .0024, .07)]
    # The corner grilles of grey plastic.
    frame = rounded([(.4500, .6880, .004), (.4460, .7480, .006), (.6100, .7350, .006), (.6200, .6520, .004), (.6080, .6500, .002), (.5900, .6830, .010)], .005, 2)
    right = [badges.marked(1)(patch)("cowl", skin, FROM_TOP, frame, TIRE, .0065, .016)]      # black: satin plastic mirrors the sky up there
    for x in np.linspace(.4680, .5750, 9):
        y = .7300 - .0630 * (x - .4440)
        right.append(dimmed(vent("slot", skin, FROM_TOP, [(x - .0036, y - .0340), (x + .0036, y - .0340), (x + .0036, y), (x - .0036, y)], TIRE, .0083, .016), .3))
    out += both(right)
    out += swab(skin, skin, (-.0620, .7250), .3000, (.5050, 1.0280), (.1050, .9740))
    at_, nor, _ = FROM_TOP.shoot(skin, (.0620, .7120))
    out.append(box(at_ + nor * .003, (.0130, .0120, .0090), TIRE, .002, 1))
    return [o for o in out if o]


def bars(skin):
    """The black plastic strips along the roof. In front their ends bend down to the corner of the screen."""
    way = [(.5180, .2380), (.5130, .2200), (.5085, .1900), (.5060, .1400), (.5050, .0500), (.5050, -.2000), (.5050, -.5000), (.5050, -.8000), (.5050, -1.0500), (.5050, -1.1700), (.5050, -1.1920)]
    rows = []
    for i, (x, y) in enumerate(way):
        at_, _, _ = FROM_TOP.shoot(skin, (x, y))
        h = .0190 * (.45 if i in (0, len(way) - 1) else .75 if i == 1 else 1)
        rows.append([at_ + Vector((u, 0, v)) for u, v in ((-.0080, -.006), (-.0080, h * .70), (-.0050, h), (.0050, h), (.0080, h * .70), (.0080, -.010))])
    return [solid_of(rows, TIRE, 40)]


# --- Sides -----------------------------------------------------------------------------------

DOOR_TOP = [(-.4300, 1.3550), (-.1280, 1.3480), (.1230, 1.3390), (.1690, 1.3290), (.2150, 1.3030), (.3310, 1.2120), (.4880, 1.0840), (.5800, .9960), (.6160, .9560), (.6200, .9350), (.6180, .9000)]
DOOR_REAR = [(-.4300, 1.3550), (-.4380, 1.0500), (-.4370, .9700), (-.4420, .9200), (-.4490, .9000), (-.4560, .8800), (-.4620, .8600), (-.4660, .8200), (-.4680, .7800), (-.4650, .7400), (-.4630, .7000), (-.4560, .6300), (-.4530, .5700), (-.4460, .5000), (-.4420, .4500), (-.4370, .4000), (-.4310, .3370)]
DOOR_FRONT = [(.6135, .8360), (.6150, .6010), (.6040, .3370)]
FIELDS = (((-.4150, -.4230), (.5330, .5450)), ((-.7650, -.7420), (-.4620, -.4720)), ((.6280, .6340), (.7230, .7420)))      # the ribbed fields of the band: where each begins and ends, at its foot and at its head


def ribbed(skin, field, z0=.3500, z1=.4750, n=7):
    """Fine ribs in the band: a saw-tooth sheet on the skin that sinks into it at both ends."""
    (a0, a1), (b0, b1) = field
    zs = [(z0 + (z1 - z0) * (i + t) / n, d) for i in range(n) for t, d in ((0, .0004), (.26, .0020), (.50, .0027), (.74, .0020))] + [(z1, .0004)]
    p, rows = on(skin, SIDE_R), []
    shares = [0, .012, *np.linspace(0, 1, 7)[1:-1], .988, 1]
    for t in shares:
        row = []
        for z, d in zs:
            k = (z - z0) / (z1 - z0)
            row.append(p((a0 + (a1 - a0) * k) * (1 - t) + (b0 + (b1 - b0) * k) * t, z, -.0015 if t in (0, 1) else d))
        rows.append(row)
    o = sheet(rows, BAND, SIDE_R.d)
    finish(o, 50)
    return dimmed(o, SOFT)


def sides(skin):
    joint = badges.marked(1)(laid)
    out = [joint(skin, SIDE_R, smooth_line([Vector(p) for p in line], 2), w_, TIRE, .0026) for line, w_ in ((DOOR_TOP, .0070), (DOOR_REAR, .0060), (DOOR_FRONT, .0060))]
    out.append(joint(skin, SIDE_R, [(.6040, .3370), (-.4310, .3370)], .0055, TIRE, .0026))
    # Behind the door the edge of the roof goes on as a gutter.
    out.append(joint(skin, SIDE_R, [(-.4330, 1.3550), (-.8130, 1.3520), (-1.1500, 1.3430)], .0050, TIRE, .0024))
    # Where the wing is welded to the body.
    out.append(joint(skin, SIDE_R, [(.8000, .8260), (.8480, .7250), (.9000, .6200)], .0030, TIRE, .0016))
    out += [ribbed(skin, f) for f in FIELDS]
    # The cover of the door's hinge: a black box whose outer side stands upright while the body leans in behind it. So it is 3 cm thick at the top and 1 cm at the foot, and its front slants.
    foot = [(.6140, .9020), (.7060, .9030), (.7640, .8340), (.7600, .8270), (.6140, .8260)]
    face_ = [(.6140, .8980), (.6720, .8980), (.7400, .8330), (.7370, .8290), (.6140, .8280)]
    middle = sum((Vector(p) for p in face_), Vector((0, 0))) / 5
    rings = [[SIDE_R.shoot(skin, p)[0] - SIDE_R.shoot(skin, p)[1] * .006 for p in foot], [Vector((.7060, *p)) for p in face_], [Vector((.7080, *Vector(p).lerp(middle, .05))) for p in face_]]
    out.append(badges.marked(1)(solid_of)(rings, SATIN, 30))
    # The repeater, the plug for the jack, the lock.
    at_, nor, _ = SIDE_R.shoot(skin, (.8210, .6950))
    out += [turned([(-.002, .0195), (.0030, .0190), (.0040, .0170)], 14, TIRE, at_, nor), dimmed(turned([(.0030, .0172), (.0090, .0150), (.0125, .0085), (.0135, 0)], 14, AMBER, at_, nor), .8)]
    oval = [(.6815 + .0165 * max(-1, min(1, 1.5 * math.cos(a))) + .0200 * math.cos(a), .5335 + .0205 * math.sin(a)) for a in np.linspace(0, math.tau, 18, endpoint=False)]
    out.append(badges.plate(badges.spot(skin, SIDE_R, (.6815, .5335)), [(-(y - .6815), z - .5335) for y, z in oval], TRIM, -.002, .0040))
    block = rounded([(-.4310, .8140), (-.3770, .8140), (-.3770, .8490), (-.4310, .8490)], .006, 2)
    inner_ = rounded([(-.4290, .8160), (-.3790, .8160), (-.3790, .8470), (-.4290, .8470)], .005, 2)
    out.append(boss(skin, SIDE_R, block, inner_, .0060, .0080, TRIM))
    at_, nor, _ = SIDE_R.shoot(skin, (-.3950, .8310))
    out += [turned([(.0078, .0110), (.0100, .0105), (.0104, .0060)], 14, RIM, at_, nor), turned([(.0104, .0060), (.0098, 0)], 8, STEEL, at_, nor)]
    return [o for o in out if o]


def quarter_light(skin):
    """The bar that parts the small window at the front of the door from the large one, with its catch."""
    out, p = [], on(skin, SIDE_R)
    rows = []
    for z in (.9200, 1.0300, 1.1400, 1.2360):
        y = .2370 - .0060 * (z - .92) / .32
        rows.append([p(y + u, z, d) for u, d in ((-.0140, -.0300), (-.0140, .0010), (-.0110, .0030), (.0110, .0030), (.0140, .0010), (.0140, -.0300))])
    out.append(solid_of(rows, TIRE, 35))
    # A second, narrower rubber around the small window.
    line = [(.2550, .9330), (.5020, .9330), (.2550, 1.2040)]
    out.append(laid(skin, SIDE_R, rounded(line, .012, 2), .0120, TIRE, .0005, closed=True))
    at_ = p(.2620, 1.0450, -.0100)
    out.append(box(at_ + Vector((-.020, 0, 0)), (.016, .030, .018), TRIM, .004, 1))
    return [o for o in out if o]


@badges.marked(1)
def cap(skin):
    """The black lid of the filler, on the right only: it stands three fingers proud, in a shallow hollow."""
    at_, nor, _ = SIDE_R.shoot(skin, (-.8290, .6830))
    out = [turned([(-.004, .0520), (.0018, .0500), (.0022, .0440)], 24, TIRE, at_, nor), turned([(.000, .0390), (.0120, .0390), (.0130, .0440), (.0240, .0440), (.0275, .0405), (.0285, .0300), (.0255, .0270), (.0250, 0)], 24, TRIM, at_, nor)]
    return out + [box(at_ + nor * .0270, (.0070, .0480, .0130), TRIM, .003, 1)]


@badges.marked(1)
def mirror(skin):
    """A single black mirror, high at its inner end and low at the outer one, on a thin stalk in the front corner of the driver's window."""
    rows, glass = [], []
    for x, y, z0, z1, d in ((.6770, .4640, .9880, 1.0280, .0340), (.6820, .4630, .9760, 1.0380, .0480), (.6920, .4610, .9620, 1.0450, .0600), (.7060, .4580, .9500, 1.0490, .0660), (.7220, .4550, .9470, 1.0500, .0680), (.7450, .4500, .9550, 1.0495, .0660), (.7850, .4420, .9680, 1.0470, .0580), (.8120, .4360, .9770, 1.0430, .0480), (.8220, .4330, .9840, 1.0380, .0360), (.8260, .4320, .9930, 1.0300, .0240)):
        r = min(.014, (z1 - z0) * .30, d * .30)
        rows.append([Vector((-x, y + p.x, p.y)) for p in rounded([(-d / 2, z0), (d / 2, z0 + .006), (d / 2, z1 - .010), (-d / 2, z1)], r, 2)])
        if .6900 < x < .8150:
            glass.append([Vector((-x, y - d / 2 - .0012, z)) for z in (z0 + .0090, z1 - .0090)])
    foot = boss(skin, SIDE_L, [(.5060, .9180), (.4300, .9180), (.4360, .9420), (.4860, .9440)], [(.4960, .9220), (.4400, .9220), (.4450, .9380), (.4820, .9390)], .0080, .0260, TRIM)
    return [solid_of(rows, TRIM, 50), sheet(glass, REFLECTOR, (0, -1, 0)), foot, tube([(-.6640, .4680, .9300), (-.6920, .4660, .9310), (-.7060, .4620, .9380), (-.7120, .4590, .9520)], .0085, TRIM, 8)]


# --- Tail ------------------------------------------------------------------------------------

LAMP_IN = Curve((.615, .5500), (.868, .5690))      # the inner edge of the rear lamps over the height
LAMP_Z = (.6180, .8650)
BEND = .62      # the share of the glass that faces backwards


def rear_corner(skin):
    """A place on a rear lamp: a share t of the way from its inner edge around the corner, and how far it stands out."""
    def at_(t, z, d=0.0):
        side_ = SIDE_R.shoot(skin, (-1.5800, z))[0].x
        back = REAR
        if t <= BEND:
            k = t / BEND
            return Vector((LAMP_IN(z) + (side_ + d - LAMP_IN(z)) * k, back - d, z))
        k = (t - BEND) / (1 - BEND)
        return Vector((side_ + d, back - d + (-1.5570 - back + d) * k, z))
    return at_


def rear_lamp(skin, white):
    """A flat box around the corner: red above, amber, and below it the reversing lamp on the right, one more red field on the left."""
    way, look, out = rear_corner(skin), (-.55, .83, 0), []
    z0, z1 = LAMP_Z
    us = [0, .004, .15, .30, .45, BEND - .035, BEND - .010, BEND, BEND + .012, BEND + .05, .75, .88, .994, 1]
    high_ = lambda t: .0015 if t in (0, 1) else .0090 - (.0016 if t == BEND else 0)
    for a, b, m, light_ in ((.7655, z1, TAIL, .80), (.7035, .7625, AMBER, .75), (z0, .7005, PRESSED if white else TAIL, .86 if white else .80)):
        o = badges.marked(1)(sheet)([[way(u, a, .001), *(way(u, z, high_(u)) for z in (a + .0015, (a + b) / 2, b - .0015)), way(u, b, .001)] for u in us], m, look)
        finish(o, 40)
        out.append(dimmed(o, light_))
        for z in np.linspace(a + .008, b - .008, round((b - a) / .0085)):      # the ribs of the glass lie level
            for u0, u1 in ((.02, BEND - .03), (BEND + .04, .98)):
                h = badges.marked(6)(sheet)([[way(u, z + e, .0097) for e in (-.0009, .0009)] for u in (u0, (u0 + u1) / 2, u1)], m, look)
                out.append(dimmed(h, light_ * .72))
        if m == PRESSED:      # the bright bowls behind the clear glass
            for u0, u1 in ((.10, BEND - .10), (BEND + .09, .90)):
                out.append(dimmed(badges.marked(6)(sheet)([[way(u, z, .0093) for z in (a + .012, b - .012)] for u in np.linspace(u0, u1, 4)], PLATE, look), .74))
            out.append(sheet([[way(u, z, .0070) for z in (a, b)] for u in us], REFLECTOR, look))
    bed = [[way(u, z, d) for z, d in ((z0 - .0070, -.020), (z0 - .0050, .0060), (.7020, .0066), (.7640, .0066), (z1 + .0060, .0060), (z1 + .0080, -.020))] for u in [-.09] + us[1:-1] + [1.02]]
    bed = [[Vector((p.x, p.y + .030, p.z)) for p in bed[0]]] + bed + [[Vector((p.x - .030, p.y, p.z)) for p in bed[-1]]]
    o = sheet(bed, TIRE, look)
    finish(o, 30)
    return out + [o]


def gate(skin):
    """The joint around the tailgate, the soft crease across it, lock, name and emblem."""
    joint = badges.marked(1)(laid)
    edge = [(s, COACH.edge(s, flank_at(s)) - .0060) for s in (-1.2150, -1.2500, -1.2900, -1.3400, -1.4000, -1.4600, -1.5150, -1.5400)] + [(-1.5560, .9640), (-1.5650, .9480), (JOINT, .9300), (JOINT, .9000), (JOINT, .8740)]
    out = both([joint(skin, SIDE_R, smooth_line([Vector(p) for p in edge], 3), .0065, TIRE, .0024, step=.012, tol=.0002)])
    out.append(joint(skin, FROM_TOP, [Vector((x, -1.2080)) for x in np.linspace(-.5330, .5330, 17)], .0050, TIRE, .0024, step=.012, tol=.0002))
    crease = laid(skin, FROM_BACK, [(x, .8610) for x in np.linspace(-.5980, .5980, 9)], .0160, PAINT, .0002, crown=.0026)
    finish(crease, 60)
    out.append(crease)
    at_ = FROM_BACK.shoot(skin, (0, .6920))[0]
    out += [turned([(-.002, .0150), (.0060, .0145), (.0080, .0120), (.0080, .0080)], 16, TIRE, at_, (0, -1, 0)), turned([(.0080, .0080), (.0090, .0070), (.0084, 0)], 12, RIM, at_, (0, -1, 0))]
    out.append(box(FROM_BACK.shoot(skin, (-.1050, .9700))[0] + Vector((0, -.004, 0)), (.010, .010, .016), TIRE, .002, 1))
    return [o for o in out if o]


def rear(parts, skin):
    parts += rear_lamp(skin, True)
    left = rear_lamp(skin, False)
    parts += mirrored(left)
    for o in left:
        bpy.data.objects.remove(o)
    parts += gate(skin)
    *board, text = number_plate(Vector((0, REAR - .0060, .7710)), True, TRIM, PLATE, (.5000, .1000), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])() + [box((0, REAR - .000, .7710), (.44, .016, .080), TIRE, .002, 1)]
    spot_ = lambda x, z: badges.Place((x, REAR, z), (0, -1, 0))
    parts += fiat_plate(spot_(-.4050, .7640), .1080, .0320, z=.0034)
    # "Fiat Panda" and, below its end, "45": bright letters on a dark edge, leaning forwards.
    for text, x, z, wide, tall in (("Fiat Panda", .4150, .7665, .2220, .0310), ("45", .4930, .7340, .0560, .0290)):
        p = spot_(x, z)
        parts += [badges.word(p, text, tall, TIRE, wide + .0050, 0, .0026, .100, .96, .26, fine=1), badges.word(p, text, tall, RIM, wide, .0024, .0040, .045, .96, .26, fine=2)]


# --- Bumpers ---------------------------------------------------------------------------------

BEAM_F = [(.7130, 1.2700), (.7083, 1.3260), (.7076, 1.3330), (.7054, 1.3600), (.6980, 1.4500), (.6905, 1.5300), (.6830, 1.5800), (.6690, 1.6220), (.6450, 1.6530), (.6090, 1.6730), (.5600, 1.6810), (.4500, 1.6840), (.2640, 1.6855), (.2560, 1.6856), (0, 1.6860)]
CORE_F = [(.6130, 1.2700), (.6090, 1.3200), (.6080, 1.3300), (.6060, 1.3500), (.5980, 1.4300), (.5900, 1.4900), (.5840, 1.5250), (.5740, 1.5480), (.5580, 1.5640), (.5360, 1.5750), (.5050, 1.5820), (.4200, 1.5845), (.2500, 1.5858), (.2420, 1.5858), (0, 1.5860)]
BEAM_B = [(.7190, -1.2500), (.7168, -1.3130), (.7165, -1.3200), (.7120, -1.4300), (.7030, -1.5300), (.6920, -1.5980), (.6750, -1.6420), (.6450, -1.6700), (.5980, -1.6850), (.5000, -1.6895), (.2500, -1.6900), (0, -1.6900)]
CORE_B = [(.6190, -1.2500), (.6168, -1.3130), (.6165, -1.3200), (.6120, -1.4200), (.6040, -1.5000), (.5940, -1.5350), (.5830, -1.5550), (.5650, -1.5720), (.5370, -1.5830), (.4500, -1.5890), (.2350, -1.5900), (0, -1.5900)]


def ribs(z0, d0, z1, d1, n):
    """Soft flutes in the lower half of a bumper: points of its section between two others, and how far each stands out from the line between them. The first and the last one sink in."""
    line = [(i + t, h) for i in range(n) for t, h in ((0, .0004), (.26, .0012), (.52, .0032), (.78, .0016))] + [(n, .0004)]
    line = [(0, -.0030), *line, (n, -.0030)]
    return [(z0 + (z1 - z0) * t / n, d0 + (d1 - d0) * t / n, h) for t, h in line]


# (height, how far inside the plan)
# In front the upper half stands 3 cm proud of the lower one (solved in red45_fr, above_fr_white and studio_fl: they agree to 5 mm). The slots lie in the slope between them, which one only sees from low down, and the lower half ends in a lip.
SECTION_F = [(.5890, .1200), (.5890, .0860), (.5880, .0820), (.5675, .0050), (.5655, .0014), (.5620, 0), (.5250, .0050), (.4890, .0100), (.4862, .0112), (.4846, .0134), (.4545, .0378), (.4515, .0398), (.4440, .0415), (.3560, .0815), (.3510, .0760), (.3440, .0780), (.3385, .0850), (.3350, .0960), (.3340, .1200), (.3340, .1500)]
SECTION_B = [(.5940, .1300), (.5940, .0900), (.5930, .0860), (.5780, .0050), (.5758, .0012), (.5725, 0), (.5380, .0045), (.4960, .0120), (.4880, .0150), (.3600, .0900), (.3520, .0950), (.3450, .1020), (.3420, .1120), (.3415, .1500)]
RIBS_F, RIBS_B = ribs(.4440, .0415, .3560, .0815, 6), ribs(.4880, .0150, .3600, .0900, 7)
FLANK_F = Curve((.3440, .0323), (.3480, .0312), (.4000, .0215), (.4440, .0172), (.4520, .0161), (.4860, .0113), (.5250, .0050))      # how far the same heights lean in beside the wheels: there the two halves are one surface
FIELD = .2570      # slope of the smooth field behind the number plate, which comes forward from the flutes towards its foot
END_F = Curve((.334, 1.4360), (.350, 1.4230), (.405, 1.3930), (.455, 1.3660), (.515, 1.3330), (.586, 1.2930))      # where the front bumper ends before the wheel, over the height
END_B = Curve((.325, -1.3840), (.350, -1.3700), (.400, -1.3500), (.452, -1.3300), (.513, -1.3000), (.590, -1.2560), (.602, -1.2500))      # and the rear one behind it


FOOT_B = Curve((.3000, .0900), (.3600, .0900), (.4880, .0150), (.4960, .0120), (.5380, .0045), (.5725, 0), (.6000, 0))      # how far the back of the rear one leans in


def bumper(front, level=None):
    """A smooth skin. Close by its flutes lie on it as a sheet of their own, which is left out from 16 m on: simplified with the skin, they became torn triangles around the corners."""
    half, core, prof = (BEAM_F, CORE_F, SECTION_F) if front else (BEAM_B, CORE_B, SECTION_B)
    if level:
        keep = ((0, 5, 7, 8, 9, 11, 14) if front else (0, 4, 6, 7, 8, 11)) if level == "far" else ((0, 6, 9, 14) if front else (0, 5, 8, 11))
        half, core = [half[i] for i in keep], [core[i] for i in keep]
        k = len(prof)
        pick = ((1, 5, 8, 11, 15, 19) if front else (1, 5, 7, k - 4, k - 1)) if level == "far" else (1, 5, 15 if front else k - 4, k - 1)
        prof = [prof[i] for i in pick]
    n = 0 if level else 2

    def shape(p, i, count):
        """On the sides the foot leans in less, and the rear one goes down further towards the wheel. In the middle of the front one the field for the plate is smooth and a little proud."""
        k, out = smooth(.5400, .6800, abs(p.x)), []
        # The flutes end before the wheels and beside that field, and around the rear corners they die out.
        full = smooth(1.322, 1.338, p.y) * smooth(.256, .270, abs(p.x)) if front else smooth(1.309, 1.325, -p.y) * smooth(.022, .075, math.hypot(abs(p.x) - .668, p.y + 1.650))
        end = smooth(-1.60, -1.30, p.y) * k
        for z, d, *rib in rows:
            if not front:
                d -= FOOT_B(z)
            elif abs(p.x) < .26:
                if z < .4515:
                    d = .0398 + FIELD * (.4515 - z) if z > .3430 else d - .0780 + .0398 + FIELD * .1075
            elif z < .5250:
                beside = FLANK_F(z) if z > .3430 else d - .0780 + FLANK_F(.3440)
                d = beside + (d - beside) * smooth(1.46, 1.60, p.y)
            high_ = (rib[0] + .0014) * full - .0014 if rib else 0
            out.append((z if front else z - (.003 * k + .018 * end) * smooth(.44, .36, z) + .006 * end * smooth(.50, .58, z), d + .0004 - high_))
        return out

    def bent(o):
        if not front:      # back and sides are two planes each: the whole back comes forward towards its foot and takes the corners along, and the sides get shorter by as much
            for v in o.data.vertices:
                d, side_ = FOOT_B(v.co.z), smooth(.30, .60, abs(v.co.x))
                v.co.x -= math.copysign(d * .20 * side_, v.co.x)
                v.co.y += d * min(max((-1.33 - v.co.y) / .25, 0), 1)
        for v in o.data.vertices:      # the ends lean away from the wheel towards their feet
            if front and v.co.y < 1.60:
                v.co.y = 1.60 - (1.60 - v.co.y) * (1.60 - END_F(v.co.z)) / .33
            elif not front and v.co.y > -1.60:
                v.co.y = -1.60 + (v.co.y + 1.60) * (END_B(v.co.z) + 1.60) / .35
        return o
    rows = prof
    o = bent(wrap(plan(half, n), shape, BAND, inner=plan(core, n)))
    if level:
        return dimmed(o, SOFT)
    rows = RIBS_F if front else RIBS_B
    flutes = bent(badges.marked(6)(wrap)(plan(half, n), shape, BAND, False, inner=plan(core, n)))
    bm = bmesh.new()      # only what faces outwards
    bm.from_mesh(flutes.data)
    m = len(rows)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if {v.index % m for v in f.verts} == {0, m - 1}], context="FACES")
    bm.to_mesh(flutes.data)
    bm.free()
    finish(flutes, 50)
    # Where three marks meet the simplifier keeps the point: bands over the height, which change along the bumper, hold its edges from 16 m on. Without them it turned into a round bolster.
    m, edges = len(prof), (5, 8, 11, 13) if front else (5, 8, 9, 20)
    places = (.262, .500, .640) if front else (.300, .590, .665)

    def band(q):
        row, c = min(v % m for v in q.vertices), q.center
        level_ = sum(row >= e for e in edges)
        along = sum(abs(c.x) > a for a in places) + (abs(c.y) < (1.6000 if front else 1.6200)) + (abs(c.y) < 1.4500) + (c.x > 0)
        return 3 + along % 2 if level_ % 2 else 0
    o.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [band(q) for q in o.data.polygons])
    tools = []
    if front:
        for a, b in ((.0210, .1850), (.2140, .3780), (.4040, .5680)):
            m = (a + b) / 2
            left = [(a, .4550), (m - .0022, .4550), (m - .0022, .4830), (a, .4830)]
            for s in SIDES:
                for pts, r in ((left, (.013, 0, 0, .013)), ([(2 * m - x, z) for x, z in left[::-1]], (0, .013, .013, 0))):
                    line = rounded([(s * x, z, max(q, .0003)) for (x, z), q in zip(pts, r if pts is left else (.013, 0, 0, .013))], .001, 3)
                    tools.append(prism(line, "y", 1.6120, 1.7300, TIRE))
                    # Top, bottom and ends of a slot have marks of their own: where three meet the simplifier has to keep the point, and the slot stays a slot from 16 m on.
                    tools[-1].data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [0 if abs(q.normal.y) > .7 else 3 if q.normal.z > .7 else 4 if q.normal.z < -.7 else 5 for q in tools[-1].data.polygons])
    else:
        tools.append(prism(mirror_x([(0, .3650), (.0360, .3650), (.0460, .3300), (0, .3300)]), "y", -1.7300, -1.5400, TIRE))
    cut(o, tools)
    finish(o, 42)
    return [dimmed(o, lambda p: .12 if front and .450 < p.z < .488 and abs(p.x) < .575 and p.y < 1.6290 + .85 * (p.z - .452) else SOFT), dimmed(flutes, SOFT)]


def screws(skin):
    out = []
    for (u, v), frame in (((.4490, .5290), FROM_FRONT), ((.4470, .4210), FROM_FRONT), ((1.4440, .5240), SIDE_R), ((.5510, .5380), FROM_BACK), ((.5500, .4530), FROM_BACK), ((-1.4330, .5380), SIDE_R)):
        at_, nor, _ = frame.shoot(skin, (u, v))
        out += [turned([(-.002, .0115), (.0014, .0110), (.0014, .0070)], 12, TIRE, at_, nor), turned([(.0010, .0070), (.0036, .0060), (.0042, .0030), (.0034, 0)], 10, TRIM, at_, nor)]
    return out


def bumpers(parts):
    front, back = bumper(True), bumper(False)
    parts += front + back + both(screws(Skin(*front, *back)))
    tilt = math.atan(FIELD)
    board = number_plate(Vector((0, 0, 0)), False, TRIM, PLATE, (.5000, .1000), label=PLATE_TEXT)
    board = board[:-1] + badges.marked(2)(lambda: [board[-1]])()
    for o in board:
        o.data.transform(Matrix.Translation((0, 1.6470, .4060)) @ Matrix.Rotation(tilt, 4, "X") @ o.matrix_world)
        o.matrix_world = Matrix.Identity(4)
    parts += board
    # The lamp for the rear plate stands on the bumper.
    parts += [box((0, -1.6500, .5930), (.074, .050, .012), TIRE, .003, 1), turned([(-.014, .0235), (.006, .0235), (.016, .0190), (.022, .0100), (.0235, 0)], 14, TRIM, (0, -1.6420, .5950), (0, 0, 1)), box((0, -1.6290, .6030), (.030, .006, .012), LAMP)]
    # The apron under the front bumper, narrower and further back.
    line = [(.5750, 1.4200), (.5680, 1.5000), (.5480, 1.5350), (.5100, 1.5560), (.4500, 1.5650), (.2500, 1.5690), (0, 1.5700)]
    less = [(.4750, 1.4200), (.4700, 1.4650), (.4600, 1.4720), (.4400, 1.4760), (.4100, 1.4740), (.2400, 1.4700), (0, 1.4700)]

    def apron(p, i, count):
        k = smooth(.44, .575, abs(p.x))
        # Its lip lies at 1.58 m ahead and .286 m up (red45_fr and studio_front together), below a groove.
        return [(.3450, .0300), (.3450, .0020), (.3330, -.0010 + .008 * k), (.3130, -.0030 + .024 * k), (.3070, .0010 + .030 * k), (.3020, -.0060 + .034 * k), (.2880, -.0050 + .052 * k), (.2790 + .002 * k, .0040 + .060 * k), (.2740 + .004 * k, .0220 + .062 * k), (.2740 + .004 * k, .1000)]
    o = wrap(plan(line, 2), apron, BAND, inner=plan(less, 2))
    finish(o, 35)
    parts.append(dimmed(o, SOFT))
    # What closes the view below: engine and front axle, the rear axle on its leaf springs, the tank, the silencer and its pipe, which comes out on the left.
    parts += [box((.05, 1.16, .290), (.62, .56, .13), TIRE, .03, 1), box((0, 1.10, .250), (1.12, .05, .035), TIRE, .01, 1), box((0, .55, .270), (.16, .90, .05), TIRE, .02, 1), box((0, -1.080, .270), (1.10, .07, .07), TIRE, .02, 1), box((.155, -1.30, .4500), (.67, .26, .14), TIRE, .03, 1)]
    for s in SIDES:
        parts += [box((s * .470, -.96, .280), (.055, .66, .014), TIRE, .004, 1), box((s * .500, 1.36, .300), (.06, .26, .05), TIRE, .01, 1)]
    parts.append(box((-.3700, -1.3300, .3150), (.1700, .3000, .0900), TIRE, .035, 3))
    pipe = [Vector(q) for q in ((-.3000, -1.4600, .3060), (-.3200, -1.5400, .3000), (-.3700, -1.5900, .2960), (-.4600, -1.6250, .2940), (-.6050, -1.6720, .2930))]
    parts += [badges.marked(1)(tube)(smooth_line(pipe, 3), .0175, TRIM, 12), turned([(-.0060, .0180), (-.0050, .0205), (.0010, .0205), (.0014, .0165), (.0008, 0)], 14, TIRE, pipe[-1], (pipe[-1] - pipe[-2]).normalized())]


# --- Cabin -----------------------------------------------------------------------------------

CLOTH = CREAM      # the beige tweed of the launch


def sling(line, thick, x0, x1, pleats=(), material=CLOTH, n=3):
    """Cloth hung over a frame of tubes, as all seats of this car are: a padded strip along a line in side view, soft at both edges, with piping around it. pleats: places along it (0 to 1) where it is stitched down."""
    pts = smooth_line([Vector(p) for p in line], n)
    way = [0.0]
    for a, b in zip(pts, pts[1:]):
        way.append(way[-1] + (b - a).length)
    more = sorted({*way, *(p * way[-1] + e for p in pleats for e in (-.014, 0, .014))})
    at_ = [Vector((float(np.interp(s, way, [p.x for p in pts])), float(np.interp(s, way, [p.y for p in pts])))) for s in more]
    rows, wide = [], x1 - x0
    edges = []
    for k, full in ((0, .30), (.018, .72), (.07, .95), (.22, 1), (.5, 1.05), (.78, 1), (.93, .95), (.982, .72), (1, .30)):
        up, down = [], []
        for i, (s, p) in enumerate(zip(more, at_)):
            t = (at_[min(i + 1, len(at_) - 1)] - at_[max(i - 1, 0)]).normalized()
            nor = Vector((-t.y, t.x))
            h = thick / 2 * full
            dip = .013 * full if any(abs(s - p_ * way[-1]) < .001 for p_ in pleats) else 0
            up.append(Vector((x0 + wide * k, *(p + nor * (h - dip)))))
            down.append(Vector((x0 + wide * k, *(p - nor * h))))
        rows.append(up + down[::-1])
        if k in (.018, .982):
            edges.append([(a + Vector((0, 0, 0))) for a in up])
    o = solid_of(rows, material, 60)
    out = [dimmed(o, .85)]
    for e in edges:
        out.append(dimmed(tube(e[::2] + ([e[-1]] if len(e) % 2 == 0 else []), .0065, WALNUT, 5), .8))
    return out


def interior(parts, skin):
    """Seats and dashboard like hammocks: cloth over steel tubes, with a box for the instruments before the driver."""
    x, y, z = SEAT_AT
    # From the top of the back down, forwards and over the front tube.
    line = [(-.300, .560), (-.290, .515), (-.250, .380), (-.205, .230), (-.160, .100), (-.120, .020), (-.060, -.030), (.050, -.042), (.160, -.028), (.270, -.012), (.330, -.016), (.362, -.045), (.356, -.085)]
    for u in (-x, x):
        parts += sling([(y + a, z + b) for a, b in line], .066, u - .245, u + .245, (.20, .32, .44))
        # The headrests are cushions, thin along the seam around them and sharp at the corners.
        pillow = solid_of([[Vector((u + .284 * k * a, y - .290 + d, z + .600 + .212 * k * b)) for a, b in badges.slab_of(1, 1, r, 2)] for k, d, r in ((.40, -.056, .20), (.72, -.049, .12), (.90, -.030, .06), (.985, -.010, .035), (1, 0, .03), (.985, .010, .035), (.90, .030, .06), (.72, .049, .12), (.40, .056, .20))], CLOTH, 70)
        parts.append(dimmed(pillow, .85))
        for dx in (-.060, .060):
            parts.append(tube([(u + dx, y - .290, z + .480), (u + dx, y - .292, z + .560)], .006, TRIM, 6))
        for dx in (-.215, .215):      # the frame under the cushion
            parts.append(tube([(u + dx, y - .200, z + .120), (u + dx, y - .120, .300), (u + dx, y + .300, .300), (u + dx, y + .350, z - .070)], .012, TRIM, 6))
    # The bench behind them: a back from wall to wall, and below it a seat that fits between the wheel wells.
    parts += sling([(-1.085, .930), (-1.070, .880), (-1.035, .760), (-1.008, .668)], .066, -.600, .600, (.45, .80)) + sling([(-1.006, .672), (-.995, .640), (-.960, .560), (-.910, .505), (-.820, .480), (-.700, .488), (-.620, .496), (-.580, .480), (-.575, .440)], .066, -.448, .448)
    parts.append(box((0, -1.270, .9150), (1.140, .340, .018), TRIM, .006, 1))      # the black shelf behind it
    parts += [box((0, -.20, .3000), (1.300, 1.66, .020), CABIN), box((0, -1.220, .6060), (.940, .36, .020), CABIN)]
    # The dashboard: a painted ledge, cloth hanging from it, and a padded bar that holds its lower edge.
    def across_(points, material, half=.640, look=(0, 1, -.3)):
        o = sheet([[Vector((u * half, *p)) for p in points] for u in np.linspace(-1, 1, 7)], material, look)
        finish(o, 40)
        return o
    parts += [across_([(.640, .9350), (.560, .9280), (.480, .9180), (.462, .9100), (.460, .8950)], TRIM), dimmed(across_([(.462, .8980), (.474, .8200), (.474, .7300), (.455, .6500), (.420, .6000), (.375, .5800), (.335, .5900)], CLOTH), .55)]
    parts.append(dimmed(tube([(u, .3250, .6180) for u in np.linspace(-.640, .640, 7)], .036, CLOTH, 12), .60))
    parts += [box((.060, .3100, .6280), (.170, .100, .105), TRIM, .018, 2), box((-x + .005, .4020, .8650), (.420, .160, .170), TRIM, .022, 3, rot=(-.10, 0, 0))]
    parts += [box((-x - .075, .3205, .8700), (.190, .004, .112), INK, .002, 1, rot=(-.10, 0, 0)), box((-x + .125, .3205, .8700), (.130, .004, .112), TIRE, .002, 1, rot=(-.10, 0, 0))]
    for i in range(3):
        parts += [box((-x + .085 + .034 * i, .3170, .8430), (.024, .006, .030), SLATE, .002, 1, rot=(-.10, 0, 0)), box((-x + .085 + .034 * i, .3155, .8970), (.024, .006, .030), SLATE, .002, 1, rot=(-.10, 0, 0))]
    for a in np.linspace(-.3, 1.9, 7):
        c, s = math.cos(a), math.sin(a)
        parts.append(tube([(-x - .100 + .028 * c * k, .3170, .8600 + .030 * s * k) for k in (.85, 1.05)], .0012, PLATE, 3))
    # Steering wheel: a black rim and two broad spokes that hang down from the hub.
    wheel_ = Matrix.Translation((-x, y + .312, z + .338)) @ Matrix.Rotation(1.16, 4, "X")
    new = [tube([(.183 * math.cos(a), .183 * math.sin(a), 0) for a in np.linspace(0, math.tau, 32, False)], .0145, TRIM, 8, True), tube([(0, 0, -.010), (0, 0, -.220)], .034, TRIM, 10), box((0, -.006, .012), (.098, .086, .034), TRIM, .012, 2)]
    for s in SIDES:
        loop = [Vector(p) for p in ((s * .030, .034), (s * .030, -.040), (s * .140, -.116), (s * .176, -.030))]
        new.append(solid_of([[Vector((p.x, p.y, d - .10 * abs(p.x) * k)) for p in loop] for d, k in ((-.012, .1), (.012, .1))], TRIM, 30))
    for o in new:
        o.data.transform(wheel_ @ o.matrix_world)
        o.matrix_world = Matrix.Identity(4)
    parts += new
    parts += [tube([(0, .150, .310), (0, .100, .560)], .008, TRIM, 6), turned([(-.030, .014), (-.016, .022), (.020, .020), (.026, 0)], 12, TRIM, (0, .100, .565), (0, -.2, 1))]
    for s in SIDES:      # a deep pocket in each door
        parts.append(box((s * .640, .180, .520), (.070, .560, .170), TRIM, .020, 2))
    parts += [box((0, .1700, 1.2650), (.196, .026, .060), TRIM, .012, 2), box((0, .1555, 1.2650), (.176, .003, .044), REFLECTOR, .002, 1), tube([(0, .176, 1.285), (0, .200, 1.345)], .007, TRIM, 6)]


# --- Wheels ----------------------------------------------------------------------------------

def wheel():
    """The silver steel wheel: eight slots in four pairs near the rim, a raised plate between every two pairs, a ring around a sunken middle with four bolts and a black cap."""
    tire = [(.0560, .1770), (.0655, .1950), (.0685, .2200), (.0655, .2420), (.0570, .2560), (.0480, .2650), (.0340, RADIUS)]
    line = tire + [(-x, r) for x, r in tire[::-1]] + [(-.0560, .1760)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(line)], 32)]
    # Marks that change from piece to piece around the tyre, the rim and the slots: a point where three of them meet stays from 16 m on, and the wheel stays round.
    def marked_(o, values):
        o.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", values)
    marked_(parts[0], [3 if 5 <= q <= 8 else 4 + i // 2 % 2 for q in range(len(line) - 1) for i in range(32)])
    # The disc, as a net of rings and spokes. Within a quarter: a pair of slots around its middle, a raised plate beside them.
    deg = [-16.8, -14.8, -6.4, -4.4, 4.4, 6.4, 14.8, 16.8, 24.5, 28.5, 61.5, 65.5]
    angles = [math.radians(q * 90 + a) for q in range(4) for a in deg]
    rs, xs = (.0660, .0750, .0930, .1010, .1060, .1090, .1380, .1415, .1500), (.0330, .0500, .0520, .0430, .0400, .0395, .0370, .0365, .0330)
    verts, faces, mats, m, n = [], [], [], len(rs), len(angles)
    for i, a in enumerate(angles):
        k = i % 12
        for q, (r, x) in enumerate(zip(rs, xs)):
            if k in (0, 3, 4, 7) and q in (4, 7):      # round corners of the slots
                r += .0022 if q == 4 else -.0022
            if k in (9, 10) and q in (4, 5, 6, 7):
                x += .0060
            verts.append(polar(x, r, a))
    for i in range(n):
        j, k = (i + 1) % n, i % 12
        for q in range(m - 1):
            hole_ = k in (0, 1, 2, 4, 5, 6) and q in (4, 5, 6)
            if hole_:
                continue
            faces.append((i * m + q, i * m + q + 1, j * m + q + 1, j * m + q))
            mats.append(RIM)
    for c in range(4):      # the slots: folded walls and a dark floor
        for k in (0, 4):
            i = c * 12 + k
            loop = [(i, 4), (i, 5), (i, 6), (i, 7), (i + 1, 7), (i + 2, 7), (i + 3, 7), (i + 3, 6), (i + 3, 5), (i + 3, 4), (i + 2, 4), (i + 1, 4)]
            base = len(verts)
            top_ = [(a % n) * m + q for a, q in loop]
            verts += [(verts[t][0] - .0120, verts[t][1], verts[t][2]) for t in top_]
            faces += [(top_[u], top_[(u + 1) % 12], base + (u + 1) % 12, base + u) for u in range(12)] + [tuple(range(base, base + 12))]
            mats += [TIRE] * 13
    parts.append(mesh(verts, faces, mats))
    marked_(parts[-1], [0] * (len(faces) - 8 * 13) + ([4, 4, 4, 5, 5, 5] * 2 + [3]) * 8)
    bm = bmesh.new()
    bm.from_mesh(parts[-1].data)
    bm.normal_update()
    bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.x < -.05])
    bm.to_mesh(parts[-1].data)
    bm.free()
    parts.append(spin([(.0290, 0, None), (.0290, .0580, RIM), (.0330, .0660, RIM)], 24))
    # The ring that it begins with lies behind the edge of the disc, whose corners are so far apart at the raised plates that one saw the road between the two.
    parts.append(spin([(.0312, .1425, None), (.0328, .1500, RIM), (.0350, .1540, RIM), (.0470, .1590, RIM), (.0560, .1640, RIM), (.0605, .1700, RIM), (.0600, .1760, RIM), (.0555, .1790, RIM), (-.0560, .1780, TRIM), (-.0560, 0, TRIM)], 28))
    marked_(parts[-1], [(4 + i // 2 % 2 if 4 <= q <= 6 else 3) for q in range(9) for i in range(28)])
    for i in range(4):
        a = math.tau * (i + .5) / 4
        at_ = (.0290, .0500 * math.cos(a), .0500 * math.sin(a))
        parts.append(turned([(0, .0120), (.0110, .0105), (.0130, .0070), (.0130, 0)], 6, STEEL, at_, (1, 0, 0)))
        a += math.pi / 4
        parts.append(turned([(.0006, .0060), (.0006, 0)], 6, TIRE, (.0290, .0500 * math.cos(a), .0500 * math.sin(a)), (1, 0, 0)))
    parts.append(spin([(.0620, 0, None), (.0630, .0220, TIRE), (.0620, .0330, TIRE), (.0580, .0375, TIRE), (.0280, .0392, TIRE)], 18))
    parts.append(turned([(0, .0045), (.018, .0040), (.019, 0)], 6, TIRE, (.0420, .1510 * math.sin(.55), .1510 * math.cos(.55)), (1, 0, 0)))
    for o in parts:
        finish(o, 30)
    return join("wheel", parts)


# --- From afar -------------------------------------------------------------------------------

def traffic(level):
    far = level == "far"
    parts, hull = CAR.light(level, [REAR, -1.555, -1.24, -1.05, 0, .92, 1.30, 1.55, FRONT] if far else [REAR, -1.24, -1.05, .92, 1.50, FRONT])
    dark = lambda c, n, z: c.z < .600 and (c.y > 1.29 or c.y < -1.27)
    blacken(hull, dark, TIRE)
    band = [(-1.10, .6140), (1.10, .6140), (1.10, .2700), (-1.10, .2700)]
    right = [decal(hull, SIDE_R, [(-.960, .6150), (.930, .6150), (.840, .500), (.810, .2700), (-.845, .2700), (-.855, .470)], BAND, .007)]
    dimmed(right[0], SOFT)
    # On the nose the shell has many small facets: plain sheets before it do with a tenth of the triangles.
    board = lambda a, b, c, d, out_, m, n=2: sheet([[nose(x, z, out_) for z in (c, d)] for x in np.linspace(a, b, n)], m, (0, -1, 0))
    right.append(board(.386, .566, .612, .760, .014, LAMP))
    right.append(board(.588, .640, .603, .768, .014, AMBER))
    right.append(decal(hull, SIDE_R, [(1.535, .603), (1.590, .603), (1.590, .765), (1.535, .765)], AMBER, .010))
    skin = Skin(hull)
    for a, b, m in ((.765, .865, TAIL), (.703, .763, AMBER), (.618, .701, TAIL)):
        # A sheet around the corner: laid on the coarse skin it ran along the flank as a red spike.
        out_ = max(SIDE_R.shoot(skin, (y, z))[0].x for y in (-1.560, -1.590) for z in (a, b)) + .010
        for s, m_ in ((1, PRESSED if m == TAIL and a < .65 else m), (-1, m)):
            parts.append(dimmed(sheet([[Vector((s * x, y, z)) for z in (a, b)] for x, y in ((.556, REAR - .012), (out_, REAR - .012), (out_ - .002, -1.557))], m_, (-.5 * s, .8, 0)), .55 if m_ != PRESSED else .86))
    parts += both(right)
    parts += [board(-.586, .586, .597, .775, .008, TIRE, 7), board(-.368, .368, .611, .768, .012, PAINT, 4)]
    if far:
        for x in np.linspace(.0100, -.3320, 6):
            parts.append(board(x - .009, x + .009, .628, .750, .015, TIRE))
        parts.append(box((-.752, .446, .988), (.140, .060, .115), TRIM))
        parts += both([box((.505, -.480, 1.392), (.016, 1.38, .022), TIRE, rot=(-.012, 0, 0))])

    parts += [bumper(True, level), bumper(False, level), box((0, 1.646, .400), (.52, .012, .112), TRIM, rot=(.25, 0, 0)), box((0, REAR - .012, .777), (.52, .012, .112), TRIM)]
    return list(placed(*[o for o in parts if o]))


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    hull = parts[0]
    inside = sum(p.area for o in parts for p in o.data.polygons if o.data.materials[p.material_index].name == mat(CABIN).name)
    print("CABIN", round(inside, 2))
    face(parts, skin, panes)
    # The band on the lower flanks gets the same light as the bumpers.
    dimmed(hull, lambda p: SOFT if p.z < .6165 and -1.27 < p.y < 1.29 and abs(p.x) > .60 else 1)
    parts += lid(skin) + both(bars(skin)) + both(sides(skin) + quarter_light(skin)) + cap(skin) + mirror(skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts, skin)
    body, glass, wheels = done(parts, panes, wheel())
    return *placed(body, glass), wheels


def bright(p):
    """The least light at a point of the finished car: what one sees through glass is not as dark as in a closed box, and the bumpers leave no dark blots on the paint above their ends."""
    a = abs(p.x)
    if p.y > 1.50 and .36 < a < .58 and .64 < p.z < .805:      # the bowls of the headlamps
        return .92
    if p.y > 1.50 and a < .36 and .64 < p.z < .81:      # the panel between them
        return .75
    if a > .60 and p.z > .632 and (p.y > 1.38 or p.y < -1.36):
        return .70
    if a < .605 and .34 < p.z < 1.25 and -1.16 < p.y < .48:      # seats and dashboard
        return .66
    return 0


if __name__ == "__main__":
    run(Spec("panda", AXLE, RADIUS, .137, TRACK, .180, lambda p: True, lift=.014, far_only=traffic, disc=STEEL, far_glass=False, bright=bright), build)
