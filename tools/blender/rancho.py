"""Matra Rancho of 1981 to 1984: the front of a Simca 1100 (simca1100.py) with a tall plastic body behind the doors. Run as in carkit.py.

Measured in nine photos of four cars at once and in the FIA's form 5708. What makes the shape: the low bonnet of the Simca with its round lamps, a roof that climbs
up a slanted step behind the doors, side windows as large as a shop front with a bar across them, a flat tail that leans forward, and black plastic all around:
bumpers, arches and panels along the sills, a lip over the windscreen with a rack behind it, and lamps wherever there is room for one.

Everything is drawn at the height of the Simca. `raised` lifts the finished body, which stands 4.5 cm higher and a little lower in front.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
import simca1100 as base
from audi80 import laid
from classic_wheels import spin, vents
from family import *

AXLE, RADIUS, TRACK = 1.260, .300, (.705, .676)
RIDE, RAKE = .0459, -.006
SEAT_AT = (.335, -.130, .455)
FRONT, REAR = base.FRONT, -2.254
JOINT = -.4085                  # behind the doors: here the body of the Simca ends and the plastic one begins
PLATE_TEXT = "5312 TS 41"

nose, STEP, SCREEN = base.nose, base.STEP, base.SCREEN

# The plastic body: half width at the crease, half width above it over the height, the middle of the roof, and how far the tail leans forward.
SIDE = Curve((REAR, .716), (-2.10, .747), (-1.95, .762), (-1.75, .775), (-1.50, .782), (-1.0, .784), (JOINT, .7815))
UPPER = Curve((.757, .770), (.885, .743), (.967, .717), (1.19, .667), (1.418, .614), (1.595, .565), (1.70, .533))
ROOF = Curve((-2.02, 1.664), (-1.90, 1.6715), (-1.60, 1.6795), (-1.10, 1.6845), (-.74, 1.6810), (-.67, 1.6740), (-.62, 1.6560), (-.55, 1.6220), (-.44, 1.5680), (JOINT, 1.5530))
LEAN = Curve((.40, .085), (.50, .062), (.62, .036), (.75, .020), (.90, .006), (1.00, 0), (1.03, .001), (1.219, .061), (1.412, .131), (1.561, .200), (1.70, .264))
BOW = .050


def raised(objs):
    """Lifts what is finished to the height at which it stands on its wheels."""
    m = Matrix(((1, 0, 0, 0), (0, 1, 0, 0), (0, RAKE, 1, RIDE), (0, 0, 0, 1)))
    for o in objs:
        o.data.transform(o.matrix_world.inverted() @ m @ o.matrix_world)
    return objs


# --- The skin --------------------------------------------------------------------------------

def leaning(s):
    """How much of the tail's lean a station has taken up."""
    return smooth(-1.68, REAR, s)


def turn(s):
    """The flank turns around the corner of the tail."""
    q = min(max((REAR + .030 - s) / .030, 0), 1)
    return .024 * (1 - math.sqrt(1 - q * q))


def either(front, rear):
    return lambda s: front(s) if s > JOINT else rear(s)


def w(inward, ends=0.0):
    return either(base.w(inward, ends), lambda s: SIDE(s) - turn(s) - inward - ends * smooth(-1.75, -2.10, s))


def crease(s):
    """Half width at the edge below the windows, behind the doors: it draws in towards the tail with the flank below it."""
    return .743 - .023 * smooth(-1.80, -2.13, s)


def share(t, d, fine=False):
    """A point between the crease and the edge below the windows: a soft roll on the doors, almost straight behind them."""
    def front(s):
        y = base.true(s)
        return (base.WIDTH(y) - base.turn(s, t) - .0100) * (1 - d) + (base.SHOULDER(y) - base.turn(s, 1)) * d

    def rear(s):
        a = SIDE(s) - .0115
        return a + (crease(s) - a) * t - turn(s) + .0035 * math.sin(math.pi * t)
    return Line(either(lambda s: (STEP(base.true(s)) + .018) * (1 - t) + base.BELT(base.true(s)) * t, lambda s: (STEP(s) + .018) * (1 - t) + .885 * t), either(front, rear), 1, fine=fine)


def up(zf, zr, fine=False):
    """The sides of the cabin, which lean in."""
    k = Curve((.96, .013), (1.05, .013), (1.16, .035), (1.27, .059), (1.36, .078), (1.46, .104))
    return Line(either(lambda s: zf, lambda s: zr), either(lambda s: base.WIDE(base.true(s)) - base.turn(s, 1) - k(zf), lambda s: UPPER(zr) - turn(s)), 2, fine=fine)


low, high = base.low, base.high
LINES = [Line(low, w(.072, .055), 1), Line(lambda s: low(s) + .012, w(.058, .050), 1, fine=True), Line(high(.030, base.STRIP), w(.045, .040), 1, fine=True), Line(high(.055, .385), w(.027, .030), 2), Line(high(.080, .470), w(.015, .014), 2, fine=True),
         Line(high(.110, .565), w(.0035), 1), Line(lambda s: STEP(base.true(s)) - .040, w(.0004), 1, fine=True), Line(lambda s: STEP(base.true(s)), w(0), 1, True), Line(lambda s: STEP(base.true(s)) + .018, w(.0105), 1, True),
         share(.24, .050, True), share(.46, .150), share(.64, .295, True), share(.79, .490), share(.91, .735, True),
         Line(either(lambda s: base.BELT(base.true(s)), lambda s: .885), either(lambda s: base.SHOULDER(base.true(s)) - base.turn(s, 1), lambda s: crease(s) - turn(s)), 1, True),
         Line(either(lambda s: base.BELT(base.true(s)) + .012, lambda s: .900), either(lambda s: base.WIDE(base.true(s)) - base.turn(s, 1), lambda s: UPPER(.900) - .743 + crease(s) - turn(s)), 1),
         up(1.05, 1.05, True), up(1.12, 1.19, True), up(1.20, 1.32, True), up(1.27, 1.42), up(1.32, 1.51, True), up(1.36, 1.60), up(1.46, 1.70)]


def top(x, s):
    if s > JOINT:
        return base.top(x, s)
    a = min(abs(x), .60)
    return ROOF(s + leaning(s) * LEAN(1.65)) - .040 * a * a


def corner(s):
    return base.corner(s) if s > JOINT else .040


def warp(x, y, z):
    if y > JOINT:
        return base.warp(x, y, z)
    return x, y + leaning(y) * LEAN(z) + BOW * smooth(-1.95, REAR, y) * x * x, z


class Body(Coach):
    """The room inside follows both sides of the step behind the doors."""

    def room(self, *a, **k):
        keep = self.stations
        self.stations = [s for s in (-2.05, -1.95, -1.85, -1.75, -1.5, -1.0, -.72, -.66, -.60, -.52, -.445, -.4130, -.345, -.20, 0, .15, .25, *[t for t in keep if t > .30]) for _ in (0, 1)][1:]
        out = super().room(*a, **k)
        self.stations = keep
        return out


STATIONS = [*np.linspace(REAR, REAR + .05, 7), *np.linspace(-2.170, -1.700, 11), *np.linspace(-1.655, -.880, 17), -.800, -.720, -.675, -.650, -.622, -.590, -.545, -.490, -.445, -.430, JOINT - .003, JOINT + .003, -.360, -.250, -.120, .020, .120, .160,
            *np.linspace(1.03, 1.50, 9), *np.linspace(1.545, FRONT - .045, 12), *np.linspace(FRONT - .036, FRONT, 6)]
COACH = Body(STATIONS, LINES, top, corner, [0, .05, .12, .22, .36, .52, .68, .84, 1], warp, .018, .012, screen=SCREEN)
COACH.valley = "flat"

ARCH_F = smooth_line([(1.672, .225), (1.668, .400), (1.655, .470), (1.612, .520), (1.570, .552), (1.527, .600), (1.466, .640), (1.396, .659), (1.261, .663), (1.135, .661), (1.062, .640), (1.017, .596), (.989, .549), (.930, .410), (.880, .225)], 2)
ARCH_B = smooth_line([(-.880, .225), (-.898, .351), (-.923, .460), (-.950, .588), (-.976, .641), (-1.012, .677), (-1.061, .692), (-1.253, .697), (-1.446, .696), (-1.495, .674), (-1.531, .633), (-1.556, .588), (-1.655, .490), (-1.700, .430), (-1.706, .225)], 2)
DOOR_GLASS = [(.541, .962, .026), (-.330, .957, .034), (-.346, 1.326, .040), (.090, 1.329, .3), (.262, 1.324, .06), (.312, 1.307, .04), (.546, 1.014, .045)]
GREAT_GLASS = [(-.532, .950, .045), (-.510, 1.440, .020), (-.692, 1.594, .045), (-1.808, 1.604, .040), (-1.846, 1.572, .030), (-1.897, .957, .045)]
BACKLIGHT = mirror_x([(0, 1.521, .5), (.482, 1.518, .022), (.570, 1.046, .022), (0, 1.045, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [DOOR_GLASS, GREAT_GLASS], SCREEN.outline(), BACKLIGHT, (-2.10, .62, .235, (-.93, .545)), .45, .564, (.017, .030, .011), (None, None), .02, .03, (.007, .034), (None, None), rubber=(TIRE, TIRE))

FRONT_DOOR = [(.667, .930), (.680, .902), (.691, .867), (.694, .805), (.692, .721), (.690, .573), (.684, .466), (.676, .330)]
GUTTER = [p for p in base.GUTTER if p[0] > -.38] + [(-.392, 1.398)]
CUP = (-.300, .815)
CAP = (-1.697, .691)
VENT = (-1.953, 1.496)


def shell(parts, panes):
    def more(skin):
        cuts = [pocket(skin, FROM_FRONT, mirror_x(base.opening()), .10, TIRE, .06, lift=.03)]
        y, z = CUP
        cuts += [pocket(skin, f, rounded([(y - .040, z - .030, .016), (y + .052, z - .030, .016), (y + .052, z + .022, .004), (y - .040, z + .022, .004)], .01, 3), .020, PAINT, .05, draft=.006, lift=.03) for f in (SIDE_R, SIDE_L)]
        cuts.append(pocket(skin, SIDE_R, rounded(box_of(CAP[0] - .041, CAP[0] + .041, CAP[1] - .041, CAP[1] + .041), .014, 4), .024, PAINT, .05, draft=.005, lift=.03))
        return cuts
    dark = [(TIRE, lambda c, n, z: c.y > 1.60 and c.z < .600 and abs(c.x) < .655)]
    return CAR.shell(parts, panes, more, dark)


def dish(outline, frame, skin, width=.030, crown=.0040, offset=-.0008):
    """The soft edge of a shallow pressing."""
    return ribbon(skin, frame, outline, width, PAINT, offset, step=.03, crown=crown)


# --- Plastic along the flanks ------------------------------------------------------------------

def slab(profile, x, a, b, n, material=TRIM):
    """A strip along the flank. profile: a closed outline as (height, how far it stands out from x(y)). a(z), b(z): where its ends lie, for they are cut at a slant."""
    m, vs = len(profile), []
    for i in range(n + 1):
        for z, d in profile:
            y = a(z) + (b(z) - a(z)) * i / n
            vs.append((x(y) + d, y, z))
    fs = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n) for k in range(m)]
    o = solid(make("slab", vs, fs + [list(range(m)), list(range(n * m, (n + 1) * m))], material))
    finish(o, 32)
    return o


# The panels of the sills: an upper face, a groove, a lower face that turns in.
PANEL = [(.5790, -.030), (.5790, .0040), (.5740, .0125), (.5600, .0165), (.4790, .0200), (.4730, .0130), (.4350, .0130), (.4290, .0215), (.3560, .0190), (.3450, .0100), (.3380, -.050)]


def flank_at(y):
    return SIDE(y) if y < JOINT else base.WIDTH(y)


def panels():
    """The cladding between the wheels, for the right side, and the black sill below it."""
    fore, aft = Curve((.322, .899), (.546, 1.001), (.60, 1.004)), Curve((.33, -.897), (.351, -.900), (.440, -.923), (.494, -.931), (.577, -.968))
    out = [slab(PANEL, flank_at, fore, lambda z: .6985 - .055 * max(0, .44 - z), 3), slab(PANEL, flank_at, lambda z: .6845 - .055 * max(0, .44 - z), lambda z: -.4025, 6), slab(PANEL, flank_at, lambda z: -.4145, aft, 4)]
    # A second, lower step in the upper face of the door, and the rivets.
    for a, b in ((.955, .735), (.625, -.385), (-.435, -.900)):
        out.append(slab([(.5250, .0150), (.5250, .0195), (.5190, .0225), (.4860, .0232), (.4800, .0190), (.4800, .0150)], flank_at, lambda z, a=a: a, lambda z, b=b: b, 1 if a - b < .5 else 5))
    for y, z in ((.885, .452), (.755, .452), (.590, .452), (.060, .452), (-.345, .452), (-.470, .452), (-.840, .452)):
        out.append(turned([(-.002, .0085), (.003, .0080), (.006, .0045), (.0065, 0)], 8, TRIM, (flank_at(y) + .0135, y, z), (1, 0, 0)))
    return out


def arch(skin, outer, inner, reach):
    """A wide lip over a wheel, for the right side. reach: how far out from the middle of the car its edge lies."""
    n = 26
    a, b = (resample([Vector(p) for p in smooth_line(line, 3)], sum((Vector(q) - Vector(p)).length for p, q in zip(line, line[1:])) / 400, False) for line in (outer, inner))
    a, b = ([line[round(i * (len(line) - 1) / n)] for i in range(n + 1)] for line in (a, b))
    p = on(skin, SIDE_R)
    rows = []
    for u, v in zip(a, b):
        out, foot = v - u, p(u.x, u.y, 0)
        at = lambda t, x: Vector((x, u.x + out.x * t, u.y + out.y * t))
        rows.append([at(-.02, foot.x - .006), at(0, foot.x + .004), at(.07, foot.x + .012), at(.42, (foot.x + .012) * .30 + reach * .70), at(.74, reach - .0015), at(.96, reach), at(1.0, reach - .005), at(1.0, reach - .055)])
    o = sheet(rows, TRIM, SIDE_R.d)
    finish(o, 38)
    ends = [make("end", r[1:], [list(range(7))], TRIM) for r in (rows[0], rows[-1])]
    return [o] + ends


OUT_F = [(1.618, .536), (1.569, .626), (1.512, .696), (1.458, .728), (1.404, .738), (1.264, .741), (1.115, .740), (1.061, .728), (1.005, .682), (.964, .608), (.942, .556)]
IN_F = [(1.560, .536), (1.522, .592), (1.463, .633), (1.394, .652), (1.261, .656), (1.137, .654), (1.066, .633), (1.023, .590), (.999, .556)]
OUT_B = [(-.911, .588), (-.947, .651), (-.994, .724), (-1.048, .764), (-1.117, .779), (-1.253, .783), (-1.389, .782), (-1.457, .767), (-1.519, .720), (-1.560, .656), (-1.590, .590)]
IN_B = [(-.957, .588), (-.981, .636), (-1.015, .670), (-1.063, .685), (-1.253, .690), (-1.444, .689), (-1.491, .667), (-1.526, .627), (-1.544, .590)]

REACH_F, REACH_B = .812, .8325


def flaps():
    """The rubber sheets behind the wheels. Each hangs down out of its arch, before the front end of the sill or of the bumper, and leans back towards its foot. The maker's name
    stands on those behind, the car's on those in front."""
    out = []
    # What it is made of from top to foot: height, inner and outer edge. y, z0, lean: where along the car it hangs straight down as far as the height z0, and how far it leans back per metre below that.
    for y, z0, lean, text, long, rows in ((.966, .470, .16, "RANCHO", .066, [(.500, .630, .800), (.330, .630, .800), (.150, .652, .800), (.105, .668, .794), (.086, .688, .782)]),
                                          (-1.597, .430, .13, "TALBOT", .062, [(.560, .602, .782), (.430, .602, .782), (.300, .606, .782), (.135, .630, .782), (.090, .646, .776), (.071, .666, .764)])):
        back = lambda z: y - lean * max(0, z0 - z)
        n = len(rows)
        points = [p for z, a, b in rows for p in ((a, back(z) + .0035, z), (b, back(z) + .0035, z), (b, back(z) - .0035, z), (a, back(z) - .0035, z))]
        faces = [[i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k] for i in range(n - 1) for k in range(4)] + [[0, 1, 2, 3], [n * 4 - 4 + k for k in range(4)]]
        for s in (1, -1):
            o = make("flap", [(s * x, v, z) for x, v, z in points], faces, TIRE)
            solid(o)
            finish(o, 30)
            z = rows[-3][0] - .012
            place = badges.Place((s * (rows[-3][2] - .048), back(z) - .0035, z), (0, -1, -lean))
            out += [o, badges.word(place, text, .0125, PLATE, long, 0, .0012, .05, fine=1)]
    return out


# --- Bumpers -----------------------------------------------------------------------------------

EDGE_F = Curve((0, 1.970), (.20, 1.967), (.40, 1.953), (.55, 1.934), (.66, 1.913), (.74, 1.889), (.785, 1.848), (.806, 1.800), (.812, 1.740))
BEAM_F = [(.808, 1.590), (.811, 1.660), (.812, 1.740), (.8075, 1.795), (.792, 1.840), (.760, 1.878), (.700, 1.903), (.630, 1.919), (.545, 1.935), (.515, 1.939), (.480, 1.944), (.400, 1.953), (.330, 1.959), (.300, 1.961), (.260, 1.963), (.130, 1.969), (0, 1.970)]
BACK_F = [(.700, 1.590), (.700, 1.655), (.695, 1.700), (.680, 1.735), (.655, 1.760), (.620, 1.775), (.580, 1.782), (.540, 1.788), (.500, 1.793), (.480, 1.795), (.455, 1.797), (.390, 1.801), (.325, 1.804), (.297, 1.805), (.258, 1.806), (.129, 1.808), (0, 1.808)]
BEAM_B = [(.808, -1.603), (.808, -1.700), (.807, -1.850), (.802, -1.990), (.793, -2.080), (.780, -2.140), (.760, -2.186), (.744, -2.210), (.738, -2.216), (.664, -2.243), (.658, -2.245), (.640, -2.250), (.612, -2.256), (.500, -2.268), (.300, -2.277), (0, -2.279)]
BACK_B = [(.700, -1.603), (.700, -1.695), (.700, -1.830), (.695, -1.930), (.688, -1.985), (.676, -2.015), (.660, -2.040), (.647, -2.051), (.642, -2.055), (.586, -2.082), (.581, -2.085), (.570, -2.089), (.550, -2.096), (.450, -2.108), (.270, -2.114), (0, -2.115)]


def beam(outer, inner, profile, material=TRIM):
    """A wide shell of plastic between two paths seen from above. profile(p): a closed outline as (height, share of the way from the outer to the inner path)."""
    a, b = plan(outer, 0), plan(inner, 0)
    rows = [[Vector((*p.lerp(q, t), z)) for z, t in profile(p)] for p, q in zip(a, b)]
    m, n = len(rows[0]), len(rows)
    o = make("beam", [v for r in rows for v in r], [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)] + [list(range(m)), list(range((n - 1) * m, n * m))], material)
    solid(o)
    finish(o, 34)
    return o


def notch(x):
    """The bumper dips where the auxiliary lamps stand."""
    return smooth(.290, .335, abs(x)) * (1 - smooth(.500, .545, abs(x)))


def receding(p, z):
    """How far the front bumper's face lies behind its upper band, as a share of its depth: it leans back towards its foot, less so beside the wheels."""
    return (.10 * smooth(.478, .462, z) + .34 * min(1, max(0, (.470 - z) / .145))) * (.36 + .64 * smooth(1.70, 1.84, p.y))


def front_beam(p, level=None):
    n, a = notch(p.x), smooth(.60, .80, abs(p.x))
    foot = .318 - .004 * a
    z = .530 - .078 * n - .006 * a
    low = min(.476, z - .030)
    full = [(foot + .004, 1), (foot, .56), (foot + .010, receding(p, foot + .010)), (.385, receding(p, .385)), (.440 - .010 * n, receding(p, .440)), (low - .016, receding(p, low - .016)), (low, 0), (z - .020, 0), (z - .006, .040), (z, .115), (z + .010 * (1 - n), .60), (z + .012 * (1 - n), 1)]
    return full if not level else [full[i] for i in (0, 2, 5, 6, 9, 11)]


def rear_beam(p, level=None):
    """The rear one: a ledge, a face that steps back between two raised ribs, and a foot drawn in under the car."""
    x, behind = abs(p.x), p.y < -2.10
    k = smooth(-1.95, -2.20, p.y)
    rib = smooth(.655, .666, x) * (1 - smooth(.736, .746, x)) * behind
    deep = (1 - smooth(.610, .642, x)) * behind
    full = [(.392, .95), (.386, .30 + .50 * k), (.392, .22 + (.46 - .26 * rib) * k), (.446, .055 + (.27 - .20 * rib) * k), (.4640, .015 + (.20 - .17 * rib) * k), (.4720, .035 + (.18 - .15 * rib) * k), (.4800, .015 + (.12 - .11 * rib + .10 * deep) * k),
            (.5480, .012 + .14 * deep - .055 * rib), (.5600, -.060 * rib), (.5920, .010 - .060 * rib), (.6010, .055 - .045 * rib), (.6060, .30), (.6060, 1)]
    return full if not level else [full[i] for i in (0, 1, 3, 8, 10, 12)]


def bumper(front, level=None):
    outer, inner, profile = (BEAM_F, BACK_F, front_beam) if front else (BEAM_B, BACK_B, rear_beam)
    if level:
        pick = ((0, 2, 4, 6, 8, 11, 13, 16) if level == "far" else (0, 3, 6, 16)) if front else ((0, 3, 5, 8, 13, 15) if level == "far" else (0, 6, 15))
        outer, inner = [outer[i] for i in pick], [inner[i] for i in pick]
    return beam(outer, inner, lambda p: profile(p, level))


def face_at(u, v, d):
    """A point on the front bumper, d ahead of it."""
    y = EDGE_F(abs(u))
    return Vector((u, y - .160 * receding(Vector((u, y, v)), v) + d, v))


def grid_lamp(at, r, deep, look=(0, 1, 0), lines=5, foot=None):
    """A round lamp in a black housing behind a grid."""
    at, look = Vector(at), Vector(look).normalized()
    side = look.cross(Vector((0, 0, 1))).normalized()
    v = side.cross(look)
    out = [turned([(-deep, 0), (-deep, r * .55), (-deep * .60, r * .92), (-.012, r), (.010, r), (.014, r * .955), (.010, r * .905), (-.004, r * .885)], 24, TIRE, at, look),
           turned([(-.004, r * .890), (.003, r * .60), (.006, 0)], 20, REFLECTOR, at, look)]
    for k in range(lines):
        t = (k + 1) / (lines + 1) * 2 - 1
        h = math.sqrt(1 - t * t) * .92
        for p, q in ((side, v), (v, side)):
            c = [at + p * (t * r * .92) + q * (s * h * r) + look * (.0125 + .004 * (1 - s * s)) for s in (-1, 0, 1)]
            out.append(sheet([[a - p * .0021, a + look * .0026, a + p * .0021] for a in c], TIRE, -look))
    return out


def bumpers(parts):
    parts += [bumper(True), bumper(False)]
    right = []
    # The auxiliary lamps, their guard, the signals.
    right += grid_lamp((.415, 1.930, .546), .089, .100)
    right.append(box((.415, 1.850, .455), (.060, .060, .030), TIRE, .006, 1))
    lens = lambda u, v, d: face_at(u, v, d)
    low, up_ = .4370, .4790
    for a, b, m in ((.588, .636, PRESSED), (.638, .746, AMBER)):
        right.append(base.ribbed(lambda u, v, d: lens(u, v, d + .0095), box_of(a, b, low, up_), m, .004, .010))
        if m == PRESSED:
            right.append(base.backing(lens, box_of(a, b, low, up_), REFLECTOR, .0092))
    right.append(base.block(lens, rounded(box_of(.580, .754, low - .007, up_ + .004), .006, 2), TIRE, -.030, .0070))
    parts += both(right)
    guard = [(.522, 1.842, .520), (.519, 1.860, .575), (.506, 1.884, .635), (.478, 1.901, .676), (.436, 1.910, .692), (.376, 1.915, .696), (.190, 1.920, .697), (0, 1.922, .697)]
    parts.append(tube(guard + [(-x, y, z) for x, y, z in guard[-2::-1]], .0135, TRIM, 8))
    parts += number_plate(Vector((0, 1.947, .384)), False, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    # Behind: the reflectors under the bumper. Like the exhaust they are marked as emblems are, or the version for 16 to 68 m loses one of them and squashes the pipe into a wedge.
    kept = badges.marked(1)
    parts += both([kept(box)((.465, -2.182, .408), (.086, .020, .028), RED, .003, 1)])
    # The exhaust comes out of the floor before the axle, runs along below it and bends down behind the bumper, open at its end.
    a, b = Vector((-.434, -2.088, .318)), Vector((-.440, -2.146, .258))
    out = (b - a).normalized()
    parts += [kept(tube)([(-.400, -1.240, .345), (-.402, -1.400, .306), (-.408, -1.560, .312), (-.420, -1.800, .345), (-.428, -1.980, .352), (-.431, -2.050, .340), a, b - out * .030], .0205, STEEL, 10),
              kept(turned)([(-.034, .0208), (0, .0208), (0, .0180)], 10, STEEL, b, out), kept(turned)([(0, .0182), (-.028, .0180), (-.028, 0)], 10, TIRE, b, out)]


# --- Nose --------------------------------------------------------------------------------------

def face(parts):
    """Lamps in black rings and a coarse black grille between them."""
    lx, lz = base.LAMP_AT
    at = nose(lx, lz, .002)
    lamp = round_lamp(at, .0885, LAMP, TRIM, .019, 16, .0085, (.045, 1, 0), frosted=False)
    lamp[-1].data.materials.append(mat(HEAD))
    for q in lamp[-1].data.polygons:
        q.material_index = int(q.index // 8 % 2 == 1 and 0 < q.index % 8 < 7)
    lamp += [turned([(-.055, .1040), (-.004, .1060), (.006, .1030), (.008, .0975)], 28, TIRE, at, (.045, 1, 0)), turned([(-.0030, .0870), (.0070, .0600), (.0132, .0300), (.0152, 0)], 20, LAMP, at, (.045, 1, 0))]
    parts += both(lamp)
    for z in (.7060, .6720, .6380, .6040):
        dz = abs(z - lz)
        reach = lx - math.sqrt(max((base.LAMP_R + .001) ** 2 - dz * dz, 0))
        parts.append(sheet([[nose(u, z - .0035, -.022), nose(u, z, -.012), nose(u, z + .0035, -.022)] for u in np.linspace(-reach, reach, 13)], TRIM, (0, -1, 0)))
    for k in range(-5, 6):
        x = k * .081
        parts.append(sheet([[nose(x - .0050, z, -.030), nose(x - .0045, z, -.0075), nose(x + .0045, z, -.0075), nose(x + .0050, z, -.030)] for z in (.574, .650, .7255)], TRIM, (0, -1, 0)))


def lid(skin):
    """The bonnet with its joints, creases and lettering, the slots before the screen, the wipers."""
    out = []
    side = smooth_line([(.676, .866), (.6795, 1.05), (.6805, 1.30), (.6785, 1.50), (.670, 1.64), (.660, 1.715), (.652, 1.760)], 4)
    right = [base.gap(skin, side, .0070), base.gap(skin, [(.678, .870), (.690, .800), (.696, .738)], .0050), base.gap(skin, [(.653, .840), (.6505, .815), (.648, .785)], .0070, FROM_FRONT)]
    right.append(ribbon(skin, FROM_TOP, [(.4730, 1.715), (.4880, 1.560), (.5030, 1.400), (.5160, 1.200), (.5240, 1.020), (.5270, .945)], .034, PAINT, -.0006, step=.03, crown=.0052))
    right.append(ribbon(skin, FROM_TOP, [(.231, 1.690), (.236, 1.500), (.246, 1.300), (.258, 1.020), (.262, .985)], .016, PAINT, -.0003, step=.03, crown=.0026))
    out += both(right)
    out.append(base.gap(skin, [SCREEN.between(1, x) for x in np.linspace(-.676, .676, 27)], .0055))
    for x in np.linspace(-.322, .322, 33):
        y = SCREEN.y(2, x) - .031
        out.append(patch("slot", skin, FROM_TOP, [(x - .0045, y - .0125), (x + .0045, y - .0125), (x + .0045, y + .0125), (x - .0045, y + .0125)], TIRE, .0010, .05))
    for x in (-.345, .345):
        at, nor, _ = FROM_TOP.shoot(skin, (x, SCREEN.y(2, x) - .033))
        out.append(turned([(-.002, .010), (.005, .009), (.009, .006), (.010, 0)], 10, TRIM, at, nor))
    p = on(skin, FROM_FRONT)
    for x0, x1, x2, z1, z2 in ((.098, .595, .280, 1.004, 1.027), (-.405, .092, -.238, 1.038, 1.044)):
        mx, mz = (x1 + x2) / 2, (z1 + z2) / 2 + .008
        at, nor, _ = FROM_TOP.shoot(skin, (x0, SCREEN.y(1, x0) + .040))
        out += [turned([(-.004, .013), (.014, .012), (.020, .008), (.021, 0)], 12, TIRE, at, nor), tube([at + nor * .016, p(x0 + (mx - x0) * .16, .985, .016), p((x0 + mx) / 2, (.975 + mz) / 2 + .006, .024), p(mx, mz, .020)], .0052, TIRE, 6),
                tube([p(x1 + (x2 - x1) * t, z1 + (z2 - z1) * t + .004 * math.sin(math.pi * t), .012) for t in np.linspace(0, 1, 7)], .0048, TIRE, 5)]
    return out + title(skin)


@badges.emblem
def title(skin):
    """TALBOT·MATRA in single black letters along the front edge of the bonnet."""
    out, pitch = [], .0815
    for k, c in enumerate("TALBOT·MATRA"):
        x = -(k - 5.5) * pitch if k < 6 else -(k - 5.5) * pitch
        at, nor, _ = FROM_FRONT.shoot(skin, (x, .7710))
        place = badges.Place(at + nor * .0004, nor)
        if c == "·":
            out.append(badges.plate(place, [badges.circle(.0068, 10)], TIRE, 0, .0024))
        else:
            out.append(badges.word(place, c, .0320, TIRE, .0500 if c in "MO" else .0440, 0, .0024, .07))
    return out


def searchlights(skin):
    """A round lamp on a foot beside the windscreen, right side."""
    at, nor, _ = FROM_TOP.shoot(skin, (.585, .925))
    c = Vector((.587, .928, 1.026))
    return grid_lamp(c, .0720, .070, (0, 1, .02), 4) + [tube([at, at + Vector((0, 0, .04)), c + Vector((0, -.030, -.060))], .011, TIRE, 8), turned([(-.004, .024), (.006, .022), (.012, .012)], 12, TIRE, at, nor),
            tube([c + Vector((x, -.022, z)) for x, z in ((-.046, .052), (-.044, .092), (-.030, .102), (.030, .102), (.044, .092), (.046, .052))], .0055, TIRE, 6)]


# --- Roof --------------------------------------------------------------------------------------

CAP_Y = (.205, .100, -.050, -.200, JOINT + .001)


def roof_cap():
    """The painted cap on the roof of the cab, flush with the foot of the slanted step behind it."""
    rows = []
    for k, y in enumerate(CAP_Y):
        t = (CAP_Y[0] - y) / (CAP_Y[0] - CAP_Y[-1])
        z = 1.4900 + .0360 * t
        cut_ = .050 if k == 0 else 0     # its front edge is cut at a slant, under the lip
        half = [(.5920, 1.3800), (.5900, 1.3900), (.5380 - .004 * t, z - .030), (.5270 - .004 * t, z - .011), (.5060 - .004 * t, z), (.35, z + .0100), (.15, z + .0165), (0, z + .0180)]
        rows.append([(x, y - cut_ * min(1, max(0, (h - 1.39) / .09)), h) for x, h in half] + [(-x, y - cut_ * min(1, max(0, (h - 1.39) / .09)), h) for x, h in half[-2::-1]])
    o = sheet(rows, PAINT, (0, 0, -1))
    finish(o, 38)
    return o


def lip_over_screen():
    """The black deflector over the windscreen."""
    rows = []
    for u in np.linspace(-1, 1, 25):
        b, x = 1 - u * u, lambda k: u * k
        rows.append([Vector((x(.548), .140, 1.4905 + .0190 * b)), Vector((x(.548), .150, 1.4955 + .0190 * b)), Vector((x(.545), .285 + .022 * b, 1.4830 + .0170 * b)), Vector((x(.552), .312 + .030 * b, 1.4700 + .0180 * b)), Vector((x(.572), .4180 + .100 * b, 1.3640 + .038 * b)),
                     Vector((x(.572), .4160 + .100 * b, 1.3570 + .038 * b)), Vector((x(.578), .3500 + .080 * b, 1.3400 + .052 * b)), Vector((x(.580), .300 + .075 * b, 1.3700 + .048 * b))])
    o = sheet(rows, TIRE, (0, 0, -1))
    finish(o, 30)
    ends = []
    for r, s in ((rows[-1], 1), (rows[0], -1)):
        foot = [Vector((s * .594, .205, 1.380)), Vector((s * .592, .300, 1.352))]
        line = [r[1], r[2], r[3], r[4], r[5], r[6]]
        ends.append(sheet([line, [p.lerp(foot[0], .5) if i < 2 else p.lerp(foot[1], .5) for i, p in enumerate(line)], [foot[0], foot[0].lerp(foot[1], .3), foot[0].lerp(foot[1], .6), foot[1], foot[1], foot[1]]], TIRE, (-s, 0, 0)))
    return [o] + ends


def rack():
    """The rack between the lip and the step of the roof, right side, and its bar across."""
    side = [(.545, .105, 1.577), (.545, .080, 1.5830), (.545, -.360, 1.6010), (.540, -.560, 1.6100)]
    out = [tube([(.548, .238, 1.468), (.547, .150, 1.548), *side], .0110, TIRE, 8), tube([(.546, .098, 1.578), (.546, .070, 1.550), (.546, .060, 1.500)], .0105, TIRE, 6), box((.546, .150, 1.500), (.046, .215, .014), TIRE, .005, 1)]
    # The plate at its rear foot.
    rows = [[(.606, -.361, 1.372), (.606, -.403, 1.372)], [(.594, -.361, 1.400), (.594, -.403, 1.400)], [(.566, -.361, 1.492), (.566, -.403, 1.492)], [(.558, -.366, 1.520), (.558, -.400, 1.520)], [(.550, -.366, 1.606), (.550, -.397, 1.606)]]
    vs = [Vector(p) + Vector((d, 0, 0)) for d in (0, -.026) for r in rows for p in r]
    n = len(rows) * 2
    fs = [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(rows) - 1)] + [[n + 2 * i, n + 2 * i + 2, n + 2 * i + 3, n + 2 * i + 1] for i in range(len(rows) - 1)]
    fs += [[2 * i + k, 2 * i + 2 + k, n + 2 * i + 2 + k, n + 2 * i + k] for i in range(len(rows) - 1) for k in (0, 1)] + [[0, 1, n + 1, n], [n - 2, n - 1, 2 * n - 1, 2 * n - 2]]
    o = solid(make("foot", vs, fs, TIRE))
    finish(o, 40)
    return out + [o, turned([(-.002, .013), (.004, .012), (.005, 0)], 10, TRIM, (.583, -.382, 1.446), (1, 0, .3))]


def roof(parts, skin):
    parts.append(roof_cap())
    parts += lip_over_screen() + both(rack())
    parts.append(tube([(.545, .100, 1.578), (.30, .108, 1.590), (0, .110, 1.594), (-.30, .108, 1.590), (-.545, .100, 1.578)], .0110, TIRE, 8))
    # Three strips of rubber run from the lip up the step.
    for x in (-.30, 0, .30):
        z = lambda y: 1.4900 + .0360 * (CAP_Y[0] - y) / (CAP_Y[0] - CAP_Y[-1]) + .0180 * (1 - (x / .5) ** 2 * .6) + .0035
        a = [(x, y, z(y)) for y in (.120, -.100, -.300, -.395)]
        b = [Vector(FROM_TOP.shoot(skin, (x, y))[0]) + Vector((0, 0, .0035)) for y in (-.440, -.520, -.600, -.650, -.700, -.780)]
        line = [Vector(p) for p in a] + b
        parts.append(sheet([[p + Vector((-.011, 0, -.004)), p + Vector((-.009, 0, .003)), p + Vector((.009, 0, .003)), p + Vector((.011, 0, -.004))] for p in line], TIRE, (0, 0, -1)))
    parts.append(tube([(0, -.700, 1.683), (0, -.708, 1.700), (0, -.900, 1.880), (0, -1.180, 2.100)], .0028, TIRE, 5))


# --- Sides -------------------------------------------------------------------------------------

def sides(skin):
    """Joints, gutter, windows, handle and outlet, for the right side."""
    out = [seam(skin, SIDE_R, FRONT_DOOR, step=.030), laid(skin, SIDE_R, [(JOINT + .0085, z) for z in (1.372, 1.20, .97, .80, .575)], .0070, TIRE, .0016)]
    frame = [(.640, .940), (.592, 1.004), (.494, 1.137), (.404, 1.260), (.350, 1.318), (.300, 1.343), (.240, 1.354), (.100, 1.359), (-.392, 1.363)]
    out.append(seam(skin, SIDE_R, eaves(COACH, smooth_line(frame, 4), .020), .0060, TIRE, n=0, step=.035))
    rail = [p for p in eaves(COACH, smooth_line(GUTTER, 6), .009) if p[0] < .400]
    out.append(ribbon(skin, SIDE_R, rail, .0150, TIRE, .0070, step=.035, crown=.004))
    out.append(ribbon(skin, SIDE_R, COACH.post(.010, .0, .92), .0170, TIRE, .0060, step=.02, crown=.004))
    # The bar across the great window, the post in its lower half and the bright frame of the sliding panes.
    p = on(skin, SIDE_R)
    bar = sheet([[p(y, 1.386 - .0055 * (y + .51) + dz, d) for dz, d in ((-.037, -.004), (-.036, .010), (-.006, .013), (-.003, .007), (.003, .007), (.006, .013), (.034, .010), (.036, -.004))] for y in np.linspace(-.511, -1.864, 12)], TIRE, SIDE_R.d)
    finish(bar, 40)
    out.append(bar)
    out += [ribbon(skin, SIDE_R, [(-1.236, .966), (-1.236, 1.352)], .026, TIRE, .0008, step=.06, crown=.004), ribbon(skin, SIDE_R, rounded([(-.549, .966, .032), (-.534, 1.343, .012), (-1.855, 1.349, .012), (-1.880, .973, .034)], .02, 4), .0070, RIM, .0010, True, .05, .002)]
    # The panel around it lies a little deeper than the pillars.
    out.append(dish(smooth_line([(-.440, .8850), (-1.20, .8860), (-1.840, .8900), (-1.905, .9080), (-1.938, .9600), (-1.938, 1.080), (-1.915, 1.330), (-1.888, 1.560)], 4), SIDE_R, skin, .034, .0042))
    # Handle: a black flap over a painted hollow, and the lock.
    (a, n, _), (b, _, _) = (SIDE_R.shoot(skin, (y, .8390)) for y in (-.222, -.374))
    mid, t = (a + b) / 2, (b - a).normalized()
    rot = (0, -math.atan2(n.z, n.x), math.atan2(t.x, -t.y))
    out += [box(mid + n * .010, (.022, .152, .0350), TIRE, .006, 2, rot=rot), box(mid + n * .0215, (.0022, .122, .0130), TRIM, .0008, 1, rot=rot), lock(skin, -.349, .7520, .0110)]
    # The outlet on the rear pillar: a painted disc in a black ring.
    out += [patch("disc", skin, SIDE_R, [(VENT[0] + .040 * math.cos(q), VENT[1] + .040 * math.sin(q)) for q in np.linspace(0, math.tau, 20, False)], PAINT, .0045, .05),
            ribbon(skin, SIDE_R, [(VENT[0] + .0440 * math.cos(q), VENT[1] + .0440 * math.sin(q)) for q in np.linspace(0, math.tau, 24, False)], .0100, TIRE, .0040, True, .02, .002)]
    # A small amber repeater on the front wing.
    at, nor, _ = SIDE_R.shoot(skin, (.928, .790))
    out += [box(at + nor * .003, (.010, .046, .024), TIRE, .003, 1), box(at + nor * .010, (.012, .040, .018), AMBER, .004, 1)]
    return out + panels() + arch(skin, OUT_F, IN_F, REACH_F) + arch(skin, OUT_B, IN_B, REACH_B)


def filler(skin):
    """The black cap in its square hollow, on the right rear flank."""
    at, nor, _ = SIDE_R.shoot(skin, CAP)
    at = at - nor * .022
    return [turned([(-.004, .031), (.016, .030), (.020, .026), (.021, .012), (.023, .010), (.023, 0)], 20, TIRE, at, nor), turned([(.0232, .0070), (.0240, 0)], 10, RIM, at, nor)]


def mirrors(skin):
    """Large square black mirrors on both doors."""
    foot = SIDE_R.shoot(skin, (.500, .8740))
    out = [box(foot[0] + foot[1] * .010, (.022, .142, .026), TIRE, .006, 2, rot=(0, -math.atan2(foot[1].z, foot[1].x), 0)), tube([foot[0] + Vector((.010, .010, .004)), foot[0] + Vector((.040, .008, .030)), (.808, .500, .940)], .0140, TIRE, 8)]
    return both(out) + door_mirror((.838, .497, .965), (.176, .062, .104), TIRE, turn=-.14, bevel=.014, seg=2)


# --- Tail --------------------------------------------------------------------------------------

LAMP_LINES = ((1.0090, .9130, TAIL), (.9110, .8660, AMBER), (.8640, .8320, PRESSED), (.8300, .7540, TAIL))


def lamp_edge(z):
    """Half widths of the lamp at a height: its inner and its outer edge, seen from behind."""
    t = (1.009 - z) / .255
    return .5965 - .0200 * t, .7130 + .0170 * t


def tail_lamps(skin):
    """Large lamps that turn around the corner, right side: one sheet per colour through inner side, rear face, corner and flank."""
    out = []

    def ring(z, d, grow=0.0):
        a, b = lamp_edge(z)
        back = lambda u: FROM_BACK.shoot(skin, (u, z))[0]
        ys = back(a).y, back(.660).y
        ahead = -2.115 + .020 * (1.009 - z) / .255 + grow
        side = SIDE_R.shoot(skin, (ahead, z))[0]
        c = .016
        y0, y1 = ys[0] - d, ys[1] - d - .002
        far = max(b + .0010, SIDE_R.shoot(skin, (ys[1] - .002, z))[0].x + .005) - (.026 - d)
        xs = side.x + .010 - (.026 - d)
        return [Vector((a - grow, ys[0] + .010, z)), Vector((a - grow, y0 + .004, z)), Vector((a - grow + .005, y0, z)), Vector((a * .5 + (far - c) * .5, (y0 + y1) / 2, z)), Vector((far - c, y1, z)), Vector((far - c * .3, y1 + c * .30, z)), Vector((far, y1 + c, z)),
                Vector(((far + xs) / 2 + .001, (y1 + c + ahead) / 2, z)), Vector((xs, ahead - .004, z)), Vector((xs - .004, ahead, z)), Vector((side.x - .008, ahead, z))]
    # (from the upper to the lower edge of every field, with fine ribs across)
    for a, b, m in LAMP_LINES:
        n = 1 if m == TAIL else 5 if m == AMBER else 4
        o = sheet([ring(a + (b - a) * t, .026) for t in np.linspace(0, 1, n + 1)], m, (-.5, 1, 0))
        finish(o, 30)
        out.append(o)
        if m == PRESSED:
            out.append(sheet([ring(z, .0255) for z in (a, b)], REFLECTOR, (-.5, 1, 0)))
    core = sheet([ring(z, .0225, .0015) for z in (1.0115, *[a for a, b, m in LAMP_LINES[1:]], .7515)], TIRE, (-.5, 1, 0))
    finish(core, 30)
    out.append(core)
    for z, look in ((1.0115, (0, 0, -1)), (.7515, (0, 0, 1))):
        r = ring(z, .0260)
        o = make("lid", r, [list(range(len(r)))], CLARET)
        if o.data.polygons[0].normal.dot(Vector(look)) > 0:
            o.data.flip_normals()
        out.append(o)
    return out


def rear(parts, skin):
    p = on(skin, FROM_BACK)
    # The joint of the upper gate, that of the lower one, and the rubber between the two.
    gate = [(0, 1.6480), (.420, 1.6440), (.4600, 1.6360), (.4730, 1.590), (.5010, 1.450), (.5865, 1.030)]
    parts += both([laid(skin, FROM_BACK, gate, .0085, TIRE, .0016), laid(skin, FROM_BACK, [(.5865, 1.000), (.5800, .900), (.5570, .640)], .0085, TIRE, .0016)])
    band = sheet([[p(u, z, d) for z, d in ((.9985, -.004), (1.0000, .012), (1.0120, .0165), (1.0300, .0150), (1.0420, .0080), (1.0440, -.004))] for u in np.linspace(-.578, .578, 17)], TIRE, (0, 1, 0))
    finish(band, 40)
    parts.append(band)
    parts += both([box(p(.586, 1.0200, .008), (.020, .018, .046), RIM, .003, 1)])
    parts += both(tail_lamps(skin))
    # The plate in a pressed field between two black boxes, whose lamps shine on it from both sides.
    parts.append(ribbon(skin, FROM_BACK, rounded(mirror_x([(0, .9130), (.415, .9130, .014), (.405, .7700, .014), (0, .7700)]), .014, 3), .022, PAINT, -.0006, True, .03, .0036))
    parts += number_plate(p(0, .8390, .010), True, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    at = p(.337, .8430, 0)
    parts += both([box(at + Vector((0, -.010, 0)), (.104, .034, .083), TIRE, .007, 2), box(at + Vector((-.0525, -.014, 0)), (.003, .018, .056), LAMP)])
    parts += [lock(skin, .135, .9510, .0165, FROM_BACK), box(p(.135, .9330, .008), (.010, .006, .026), CHROME, .002, 1)]
    # Wiper: its pivot sits in a bulge of the upper panel.
    parts.append(ribbon(skin, FROM_BACK, [(-.350, 1.5350), (-.262, 1.6220), (-.170, 1.6220), (-.020, 1.5350)], .016, PAINT, -.0004, step=.03, crown=.0040))
    hub = FROM_BACK.shoot(skin, (-.214, 1.5980))
    parts += [turned([(-.004, .0190), (.018, .0180), (.026, .0120), (.027, 0)], 14, TIRE, hub[0], hub[1]), tube([hub[0] + hub[1] * .022, p(-.060, 1.5480, .030), p(.105, 1.5040, .018)], .0062, TIRE, 6),
              tube([p(u, 1.4990 + .0030 * math.sin(math.pi * (u + .086) / .397), .013) for u in np.linspace(-.086, .311, 7)], .0065, TIRE, 5)]
    parts += name_behind(skin)


@badges.emblem
def name_behind(skin):
    at, nor, _ = FROM_BACK.shoot(skin, (.2280, 1.5880))
    return [badges.word(badges.Place(at + nor * .0004, nor), "RANCHO", .0310, TIRE, .4400, 0, .0024, .07, 1.25)]


# --- Wheels and cabin ------------------------------------------------------------------------------

def wheel():
    """A silver steel wheel with five wide slots, a bright ring around it and a black cap."""
    t = .0925
    tire = [(.070, .188), (.083, .203), (t, .226), (t, .252), (.087, .272), (.075, .287), (.057, .2955), (.042, RADIUS), (.038, .292), (.014, .292), (.011, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.0640, 0, None), (.0625, .0270, TIRE), (.0560, .0335, TIRE), (.0440, .0345, TIRE), (.0440, .0400, STEEL), (.0500, .0440, RIM), (.0510, .0700, RIM), (.0440, .0800, RIM), (.0380, .0900, RIM), (.0360, .1020, RIM), (.0352, .1055, RIM)], 25), vents(.0360, .1020, .1440, 5, .42, RIM, .74),
             spin([(.0352, .1406, None), (.0352, .1440, RIM), (.0330, .1540, RIM), (.0400, .1610, RIM), (.0560, .1660, RIM), (.0600, .1770, RIM), (.0740, .1840, RIM), (.0740, .1940, RIM), (.0670, .1970, RIM), (-.0700, .1960, TRIM), (-.0700, 0, TRIM)], 25)]
    for q in np.linspace(math.pi / 4, math.pi / 4 + math.tau, 4, False):
        parts.append(turned([(-.002, .0100), (.012, .0092), (.013, 0)], 6, STEEL, (.0505, .0550 * math.cos(q), .0550 * math.sin(q)), (1, 0, 0)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts):
    before = len(parts)
    cabin(parts, SEAT_AT, [math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6], .290, .918, .635)
    # The floor of the shared cabin ends before the wheels. Only what the line above has added: this pulled a corner of each mud flap 75 cm forward, right through the wheel.
    for o in parts[before:]:
        for v in o.data.vertices:
            q = o.matrix_world @ v.co
            if q.y < -.915 and q.z < .335 and abs(q.x) < .640 and len(o.data.polygons) < 12:
                v.co = o.matrix_world.inverted() @ Vector((q.x, -.915, q.z))
    CAR.beside_wheels(parts)
    parts += looking_glass(.180, 1.265, (0, 1.365))


# --- Light versions ------------------------------------------------------------------------------

def traffic(level):
    far = level == "far"
    stations = [REAR, -2.14, -1.92, -1.60, -1.00, -.66, JOINT - .004, JOINT + .004, .10, .97, 1.55, 1.76, FRONT] if far else [REAR, -1.95, -1.60, -1.00, -.66, JOINT - .004, JOINT + .004, .10, .97, 1.55, FRONT]
    parts, hull = CAR.light(level, stations)
    skin = Skin(hull)
    parts.append(decal(hull, FROM_FRONT, mirror_x([(0, .727), (.488, .727), (.520, .775), (.603, .804), (.690, .762), (.708, .690), (.690, .590), (.640, .555), (0, .555)]), TIRE, .004))
    lx, lz = base.LAMP_AT
    right = [decal(hull, FROM_FRONT, [(lx + .092 * math.cos(a), lz + .092 * math.sin(a)) for a in np.linspace(0, math.tau, 10 if far else 6, False)], LAMP, .012)]
    # Plastic along the flank and over the wheels.
    right.append(sheet([[(flank_at(y) - .03, y, .578), (flank_at(y) + .018, y, .572), (flank_at(y) + .018, y, .345)] for y in (.955, .35, -.35, -.925)], TRIM, (-1, 0, 0)))
    for a, b, reach in ((OUT_F, IN_F, REACH_F), (OUT_B, IN_B, REACH_B)):
        pick = (0, 2, 4, 6, 8, 10) if far else (0, 3, 7, 10)
        right.append(sheet([[(SIDE_R.shoot(skin, a[i])[0].x + .004, *a[i]), (reach, *b[min(8, max(0, round(i * .8)))])] for i in pick], TRIM, (-1, 0, 0)))
    for a, b, m in LAMP_LINES:
        if m == PRESSED and not far:
            continue
        a, b = a + .002, b - .002
        right += [decal(hull, FROM_BACK, [(lamp_edge(a)[0], a), (lamp_edge(a)[1] - .012, a), (lamp_edge(b)[1] - .012, b), (lamp_edge(b)[0], b)], REFLECTOR if m == PRESSED else m, .010)]
        right += [decal(hull, SIDE_R, [(-2.115, a), (-2.205, a), (-2.195, b), (-2.100, b)], REFLECTOR if m == PRESSED else m, .008)] if far else []
    if far:
        right += [decal(hull, SIDE_R, [(-.505, 1.350), (-1.866, 1.357), (-1.862, 1.425), (-.509, 1.418)], TIRE, .009), box((.835, .497, .965), (.170, .050, .100), TIRE)]
        right += [box((.415, 1.893, .546), (.150, .070, .160), TIRE), box((.415, 1.932, .546), (.126, .012, .126), REFLECTOR), tube([(.548, .235, 1.468), (.546, .105, 1.577), (.545, -.360, 1.601), (.540, -.560, 1.610)], .011, TIRE, 3)]
    parts += both(right)
    parts += [decal(hull, FROM_BACK, box_of(-.24, .24, .790, .890), TRIM, .004), decal(hull, FROM_BACK, box_of(-.578, .578, .996, 1.046), TIRE, .006)]
    # The cap of the roof and the lip over the screen.
    cap = []
    for y, z in ((.150, 1.490), (JOINT + .002, 1.526)):
        cap.append([(.592, y, 1.380), (.530, y, z - .010), (0, y, z + .016), (-.530, y, z - .010), (-.592, y, 1.380)])
    parts.append(sheet(cap, PAINT, (0, 0, -1)))
    lip_ = []
    for u in ((-1, 0, 1) if not far else (-1, -.5, 0, .5, 1)):
        b = 1 - u * u
        lip_.append([(u * .55, .150, 1.4935 + .019 * b), (u * .55, .305 + .025 * b, 1.4750 + .018 * b), (u * .575, .418 + .100 * b, 1.360 + .038 * b), (u * .585, .300 + .08 * b, 1.355 + .05 * b)])
    parts.append(sheet(lip_, TIRE, (0, 0, -1)))
    if far:
        parts.append(tube([(.545, .100, 1.578), (-.545, .100, 1.578)], .011, TIRE, 3))
    parts += [bumper(True, level), bumper(False, level), box((0, 1.947, .384), (.47, .012, .100), TRIM)]
    return raised([o for o in parts if o])


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    parts += both(sides(skin)) + filler(skin) + lid(skin) + both(searchlights(skin))
    face(parts)
    roof(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    parts += flaps()
    interior(parts)
    parts += mirrors(skin)
    parts = [o for o in parts if o]
    return done(raised(parts), raised(panes), wheel())


def bright(p):
    """The hollows behind handle and filler are painted, and the sides of the roof's cap lie open. No smudges beside the lamps."""
    if p.y < -2.02 and p.z > .70 and abs(p.x) > .45:
        return .86          # beside the tail lamps, which stand proud of the corners
    if abs(p.x) > .68 and p.z > .66:
        return .42
    return 0


if __name__ == "__main__":
    run(Spec("rancho", AXLE, RADIUS, .185, TRACK, .196, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False, bright=bright), build)
