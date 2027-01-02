"""Renault 16 TL of 1978: the first large hatchback, with 66 hp. Run as in carkit.py.

Measured in seven photos of four cars at once. What makes the shape: roof edges that stand up like rails, carry a bright strip and run down beside the hatch to the tail; a roof that sinks
between them; one crease along the whole flank; a bonnet with a raised band that dips into the bright frame of the black face; square lamps; a black strip across the tail.
The wheelbase of the real car is 2.72 m on the left and 2.65 m on the right, because its rear springs lie one behind the other. Both sides have the left one here.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from audi80 import laid
from classic_wheels import mesh, spin
from family import *
from talbot1308 import hair, reflector, swab

AXLE, TRACK, RADIUS = 1.360, (.670, .645), .290
FRONT, REAR = 2.012, -2.085
SEAT_AT = (.350, -.060, .470)
PLATE_TEXT = "214 AZK 75"

# Along the middle: tail, hatch, roof, screen, bonnet.
CENTRE = Curve((REAR, .806), (-2.0835, .8150), (-2.076, .8280), (-2.062, .8450), (-2.045, .8590), (-1.964, .9100), (-1.862, .9750), (-1.757, 1.0360), (-1.60, 1.1420), (-1.44, 1.2460), (-1.32, 1.3140), (-1.25, 1.3530), (-1.20, 1.3840), (-1.172, 1.4010), (-1.150, 1.4140), (-1.12, 1.4290), (-1.08, 1.4410), (-1.03, 1.4475),
               (-.95, 1.4505), (-.85, 1.4520), (-.60, 1.4520), (-.30, 1.4508), (0, 1.4485), (.20, 1.4430), (.35, 1.4365), (.42, 1.4325),
               (.86, .9720), (.95, .9610), (1.05, .9490), (1.20, .9310), (1.35, .9115), (1.50, .8890), (1.65, .8635), (1.78, .8370), (1.88, .8110), (1.94, .7905), (1.975, .7750), (1.995, .7625), (2.007, .7500), (FRONT, .7400))
# The rails: the upper edges of the sides, which stand above the roof. Their height and their distance from the middle.
RAIL = Curve((REAR, .800), (-2.040, .8365), (-1.9641, .8900), (-1.8393, .9800), (-1.6393, 1.1265), (-1.4637, 1.2425), (-1.3129, 1.3330), (-1.1852, 1.4010), (-1.120, 1.4210), (-1.0555, 1.4325), (-.9132, 1.4425), (-.641, 1.4480), (-.3019, 1.4470), (-.0129, 1.4435),
             (.1000, 1.4390), (.1723, 1.4325), (.2300, 1.4215), (.2793, 1.4070), (.3269, 1.3850), (.36, 1.383), (2.1, 1.383))
RAIL_X = Curve((REAR, .666), (-2.00, .664), (-1.90, .658), (-1.70, .648), (-1.50, .631), (-1.35, .615), (-1.25, .607), (-1.10, .602), (-1.00, .604), (-.85, .613), (-.60, .626), (-.30, .622), (0, .614), (.17, .608), (.33, .604), (.40, .604))
RIB = Curve((-1.75, .004), (-1.45, .008), (-1.24, .016), (-1.16, .028), (-1.05, .036), (-.60, .040), (0, .038), (.20, .033), (.30, .020), (.36, 0))      # how far they stand above the metal beside them

WIDTH = Curve((REAR, .690), (-2.055, .7020), (-2.036, .7090), (-2.018, .7150), (-1.950, .7330), (-1.85, .7530), (-1.75, .7690), (-1.60, .7840), (-1.40, .7940), (-1.10, .8035), (-.70, .8125), (-.22, .8160), (.76, .8170), (1.10, .8155), (1.30, .8120), (1.50, .8050), (1.65, .7960), (1.75, .7860), (1.83, .7720), (1.875, .7600), (1.900, .7500), (1.918, .7390))
CREASE = Curve((-2.06, .7650), (-1.10, .7640), (-.23, .7600), (.34, .7562), (.77, .7520), (1.07, .7490), (1.30, .7430), (1.53, .7370), (1.77, .7265), (1.90, .7160))
JOINT_X = Curve((.70, .687), (.846, .6880), (.95, .6790), (1.05, .677), (1.35, .677), (1.50, .677), (1.65, .675), (1.75, .672), (1.85, .669), (1.92, .667), (2.02, .666))
JOINT_Z = Curve((.65, .972), (.75, .960), (.846, .9450), (.95, .9320), (1.05, .9205), (1.20, .9050), (1.35, .8870), (1.50, .8650), (1.65, .8370), (1.75, .8120), (1.85, .7830), (1.90, .7680), (1.925, .7590), (1.937, .7500))
BOTTOM = Curve((REAR, .372), (-1.90, .3705), (-1.69, .3700), (-1.40, .345), (-1.02, .3340), (-.79, .3140), (.34, .3000), (.95, .2920), (1.35, .295), (1.69, .3020), (1.76, .3130), (1.83, .3220), (1.92, .3240))
LEAN_F = Curve((.30, .150), (.322, .100), (.336, .084), (.373, .062), (.4845, .0600), (.526, .0490), (.5725, .0300), (.610, .0090), (.650, .003), (.700, 0), (.80, 0))
LEAN_B = Curve((.36, .160), (.372, .140), (.400, .085), (.4512, .0480), (.5532, .0350), (.6551, .0240), (.735, .0140), (.748, .0110), (.757, .0010), (.765, 0), (.90, 0))
BOW_B = .22
BOW_F = .172      # how far the face bends back, times the square of the distance from the middle

SCREEN = Windscreen((.607, .338, 1.384, .080, .048), (.687, .690, .995, .126, .011), (.680, .812, .070), ((.709, 1.000), (.627, 1.380)), .027, (.056, .050), tight=.014, curl=.7, reach=1.05)
CREST_Z, BASE_Z = .930, .966


def nosing(s):
    return smooth(1.15, FRONT, s)


def true(s):
    """Where the flank of a station lies: the front bends back towards its corners."""
    return s - BOW_F * .5476 * nosing(s) + tailing(s) * BOW_B * .254


def tailing(s):
    return smooth(-1.80, REAR, s)


def upper(s):
    """The same just below the windows, where the stations beside the windscreen are bent."""
    return true(s) - SCREEN.swept(.70, s)


def low(s):
    return BOTTOM(true(s))


def on_wing(s):
    return smooth(.66, .86, upper(s))


def crest(s):
    """(x, z) of the shoulder below the windows, which runs on as the edge of the wing beside the bonnet's joint. Behind the windows it sinks into the side of the hatch."""
    y, k = upper(s) if s < 1.2 else true(s), on_wing(s)
    c = CREASE(true(s))
    z = min(CREST_Z, RAIL(true(s)) - .030)
    a = Vector((WIDTH(true(s)) - .067 * min((z - c) / (CREST_Z - .760), 1), z))
    return a if not k else a.lerp(Vector((JOINT_X(y) + .013, JOINT_Z(y) - .0045)), k)


INWARD = {.25: .0045, .52: .0140, .77: .0300, .91: .0480}


def share(t, fine=False):
    """A point of the round shoulder at the share t of the way up from the crease."""
    def x(s):
        d = WIDTH(true(s)) - crest(s).x
        return WIDTH(true(s)) - min(INWARD[t], d * (INWARD[t] / .067) ** .8)
    return Line(lambda s: CREASE(true(s)) * (1 - t) + crest(s).y * t, x, 1, fine=fine)


HOLLOW = [Vector(p) for p in ((-1.0500, 1.4300), (-1.0823, 1.3660), (-1.1829, 1.2920), (-1.2828, 1.2060), (-1.3953, 1.1250), (-1.4949, 1.0400), (-1.5562, .9820), (-1.5760, .9550), (-1.5760, .9000))]


def behind(y, z):
    """How far a place lies behind the edge of the hollow around the rear quarter window."""
    if y > -1.0:
        return -1
    best, side = 9, 1
    p = Vector((y, z))
    for a, b in zip(HOLLOW, HOLLOW[1:]):
        d = b - a
        t = min(max((p - a).dot(d) / d.dot(d), 0), 1)
        r = p - (a + d * t)
        if r.length < best:
            best, side = r.length, -1 if d.x * r.y - d.y * r.x > 0 else 1
    return best * side


def up(q, e, fine=False, n=1):
    """The side of the cabin between the shoulder and the rail: at the share q of the way up, e of the way in."""
    def z(s):
        return crest(s).y + (max(RAIL(true(s)), crest(s).y + .01) - crest(s).y) * q

    def x(s):
        k, c, y = on_wing(s), crest(s), true(s)
        a = c.x + (RAIL_X(min(y, .40)) - c.x) * e
        a += .0110 * smooth(-.012, .050, behind(y, z(s))) * smooth(.93, 1.00, z(s)) * (1 - smooth(.80, 1.0, q)) * smooth(-2.0, -1.8, y)
        return a * (1 - k) + (c.x - .25 * (z(s) - c.y)) * k
    return Line(z, x, n, fine=fine)


def w(inward, ends=0.0):
    """ends: how much further in the flank runs below the bumpers."""
    return lambda s: WIDTH(true(s)) - inward - ends * (smooth(-1.80, -1.95, true(s)) + smooth(1.78, 1.90, true(s)))


LINES = [Line(low, w(.066, .040), 1), Line(lambda s: low(s) + .012, w(.050, .034), 1, fine=True), Line(lambda s: low(s) + .034, w(.0330, .026), 1), Line(lambda s: max(low(s) + .055, .372), w(.0285, .018), 2), Line(lambda s: max(low(s) + .090, .455), w(.0165, .008), 2),
         Line(lambda s: max(low(s) + .150, .600), w(.0060), 2), Line(lambda s: CREASE(true(s)) - .020, w(.0010), 1, fine=True), Line(lambda s: CREASE(true(s)), w(0), 1, True), share(.25), share(.52), share(.77), share(.91, True), Line(lambda s: crest(s).y, lambda s: crest(s).x, 1, True),
         up(.070, .30), up(.217, .445), up(.335, .505, True), up(.454, .580), up(.572, .690, True), up(.690, .800), up(.790, .880, True), up(.888, .945, True), up(1.0, 1.0), up(1.15, 1.07)]


DIP_MID = Curve((-1.862, 0), (-1.800, .0230), (-1.757, .0300), (-1.70, .0320), (-1.60, .0290), (-1.44, .0230), (-1.32, .0110), (-1.25, .0020), (-1.20, 0))
DIP_SIDE = Curve((-1.862, 0), (-1.800, .0300), (-1.740, .0520), (-1.70, .0590), (-1.60, .0530), (-1.50, .0460), (-1.30, .0300), (-1.22, .0120), (-1.18, 0))


def dip(a, s):
    """The hatch sinks around its window, deeper towards the sides."""
    if s < -1.862 or s > -1.18:
        return 0
    m = DIP_MID(s)
    return (m + (DIP_SIDE(s) - m) * min(a / .55, 1) ** 2) * (1 - smooth(.572, .610, a))


def top(x, s):
    a = abs(x)
    if s > .70:      # the bonnet: nearly flat, with a raised band in the middle, down to its joints; the wing beside it goes on over a round edge
        y = s - BOW_F * nosing(s) * min(a, .74) ** 2
        c, jx, jz = CENTRE(s), JOINT_X(y), JOINT_Z(y)
        band = .0040 + .0050 * smooth(1.0, 1.8, s)
        if a >= jx:
            return jz - .0045 * min((a - jx) / .013, 1.6) ** 1.5
        t = a / jx
        return c - band * smooth(.074, .088, a) - (c - jz - band) * (.62 * t ** 2.2 + .38 * t ** 8)
    y = s
    r, c = RAIL(y), CENTRE(s)
    e = RAIL_X(min(y, .40))
    foot = r - RIB(y)       # the metal beside the rail
    t = min(a / (e - .050), 1)
    z = c + (foot - c) * t ** 2.4 + .0050 * (1 - smooth(.086, .098, a)) * smooth(-1.18, -1.14, s) * (1 - smooth(.10, .30, s))
    return z - dip(a, s) + (r - foot) * smooth(e - .050, e - .012, a)


def corner(s):
    return .012 + .030 * smooth(.60, .85, s)


def warp(x, y, z):
    return x, y - BOW_F * nosing(y) * x * x - smooth(1.80, FRONT, y) * LEAN_F(z) + tailing(y) * (BOW_B * x ** 4 + LEAN_B(z)), z


STATIONS = [REAR, -2.0835, -2.080, -2.074, -2.064, -2.050, -2.025, -1.990, -1.945, -1.900, *np.linspace(-1.866, -1.812, 5), *np.linspace(-1.76, -1.30, 13), *np.linspace(-1.265, -1.115, 9), *np.linspace(-1.09, -.98, 4), *np.linspace(-.88, .02, 9), .10, .165, .225, .275, .315, .345,
            *np.linspace(.92, 1.62, 11), *np.linspace(1.67, 1.88, 6), 1.915, 1.942, 1.962, 1.978, 1.990, 1.999, 2.0055, 2.010, FRONT]
COACH = Coach(STATIONS, LINES, top, corner, [0, .012, .024, .036, .048, .060, .074, .092, .12, .17, .25, .36, .50, .66, .82, .868, .885, 1], warp, .006, .006, screen=SCREEN)
COACH.valley, COACH.hollow = "flat", "ribs"

ARCH_F = smooth_line([(1.6985, .235), (1.6942, .3200), (1.6891, .3935), (1.6746, .4670), (1.6555, .5313), (1.6225, .5864), (1.5755, .6231), (1.5007, .6433), (1.4214, .6489), (1.3051, .6462), (1.2123, .6344), (1.1568, .6144), (1.1014, .5780), (1.0646, .5324),
                      (1.0280, .4687), (.9914, .3959), (.9549, .3140), (.9300, .235)], 2)
ARCH_B = smooth_line([(-1.0200, .235), (-1.0258, .3341), (-1.0348, .3787), (-1.0538, .4170), (-1.0791, .4553), (-1.1169, .4808), (-1.1673, .4937), (-1.3181, .4966), (-1.4683, .4969), (-1.5682, .4883), (-1.6304, .4569), (-1.6677, .4127), (-1.6826, .3650), (-1.6880, .235)], 2)
DOOR_GLASS = [(.5019, .9680, .012), (.3992, 1.1277), (.3235, 1.2476), (.2878, 1.2980, .05), (.2404, 1.3480, .05), (.1742, 1.3575, .05), (-.1826, 1.3605, .012), (-.1816, 1.2263), (-.1678, .9680, .012)]
REAR_GLASS = [(-.2899, .9660, .012), (-.2878, 1.3570, .012), (-.5600, 1.3525), (-.8740, 1.3400, .014), (-.9640, 1.1550), (-1.0546, .9670, .010)]
QUARTER_GLASS = [(-1.1148, .9750, .008), (-1.0263, 1.1826), (-.9526, 1.3420, .010), (-1.0490, 1.3237, .06), (-1.1188, 1.2891, .06), (-1.2065, 1.2141), (-1.3185, 1.0972), (-1.4130, .9950, .012), (-1.4145, .9750, .010)]
BACKLIGHT = mirror_x([(0, 1.3670, .5), (.200, 1.3635, .5), (.400, 1.3530, .4), (.5240, 1.3420, .050), (.5410, 1.2000, .5), (.5615, 1.0100, .050), (.300, 1.0180, .4), (0, 1.0205, .5)])


def wider(path, d=.013):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


CAR = Family(COACH, (wider(ARCH_F), wider(ARCH_B)), [DOOR_GLASS, REAR_GLASS, QUARTER_GLASS], SCREEN.outline(), BACKLIGHT, (-1.700, .720, .250, (-1.060, .640)), .43, None, (.010, .027, .027), (None, .0110, None), .012, .05, lips=(None, None), rubber=(TIRE, TIRE), under=-.95)

FRONT_JOINT = [(.6440, .9560), (.6420, .9380), (.6520, .9270), (.6812, .9110), (.7180, .8990), (.7300, .8930), (.7380, .8730), (.7490, .8403), (.7594, .7880), (.7626, .7546), (.7606, .6974), (.7581, .5974), (.7510, .4879), (.7361, .3637), (.7290, .3150)]
MID_JOINT = [(-.2381, .9600), (-.2390, .9250), (-.2377, .8386), (-.2290, .7623), (-.2266, .3891)]
REAR_JOINT = [(-1.0926, .9620), (-1.1079, .9253), (-1.1004, .8123), (-1.0922, .7366), (-1.0709, .6605), (-1.0145, .5842), (-.9518, .4946), (-.9141, .4369), (-.8763, .4109), (-.8004, .3977), (-.2265, .3826), (.3420, .3713), (.7361, .3637)]
SILL_LINE = Curve((-1.0028, .3870), (-.60, .3765), (-.30, .3680), (0, .3600), (.40, .3475), (.80, .3360), (.9403, .3320))


def gap(skin, line, width=.0055, frame=FROM_TOP):
    """A joint across rounded metal: well proud and in short steps, or it sinks into the facets."""
    return laid(skin, frame, line, width, TIRE, .0028, step=.012, tol=.0002)


def ahead(x):
    return FRONT - BOW_F * x * x


def nose(u, v, d):
    """A point on the face, d ahead of it."""
    return Vector((u, ahead(u) - LEAN_F(v) + d, v))


def tail(u, v, d):
    """A point on the rear panel, d behind it."""
    return Vector((u, REAR + BOW_B * u ** 4 + LEAN_B(v) - d, v))


# The bright frame around the black face, from the middle of its V over the lamps and back below.
FRAME = [(.0830, .7045), (.0920, .7115), (.1080, .7215), (.1290, .7320), (.1560, .7405), (.1900, .7465), (.2350, .7500), (.3000, .7520), (.4000, .7520), (.5200, .7510), (.6300, .7490), (.6860, .7455), (.7130, .7390), (.7290, .7270), (.7365, .7090), (.7380, .6900), (.7360, .6550),
         (.7310, .6250), (.7220, .5970), (.7080, .5790), (.6880, .5690), (.6600, .5640), (.5200, .5595), (.3850, .5570), (.2000, .5530), (0, .5510)]


def crisp(hull):
    """The crease along the flank bends by no more than 10 degrees, which smooth shading hides. The panels above and below it each get the light of their own faces there."""
    me = hull.data
    normals = [Vector(n.vector) for n in me.corner_normals]
    on_it = {v.index for v in me.vertices if abs(v.co.x) > .70 and v.co.y > -2.03 and abs(v.co.z - CREASE(v.co.y)) < .0012}
    around_ = {}
    for p in me.polygons:
        for v in p.vertices:
            if v in on_it:
                around_.setdefault((v, p.center.z > CREASE(p.center.y)), []).append(p)
    for p in me.polygons:
        for li, v in zip(p.loop_indices, p.vertices):
            if v in on_it:
                normals[li] = sum((q.normal * q.area for q in around_[v, p.center.z > CREASE(p.center.y)] if q.normal.dot(p.normal) > .85), Vector()).normalized()
    me.normals_split_custom_set([tuple(n) for n in normals])


def shell(parts, panes):
    face_ = [Vector(p) for p in FRAME]
    inner = [Vector(p) for p in badges.grown([*face_, *[Vector((-p.x, p.y)) for p in reversed(face_[:-1])]], -.0035)]

    def more(skin):
        niche = [(-.3270, .7230, .016), (.3270, .7230, .016), (.3160, .5450, .012), (-.3160, .5450, .012)]
        grille = [(-.2560, .5405, .006), (.2560, .5405, .006), (.2660, .5170, .006), (.2650, .4700, .010), (-.2650, .4700, .010), (-.2660, .5170, .006)]
        return [pocket(skin, FROM_FRONT, inner, .095, TIRE, .05, lift=.03), pocket(skin, FROM_FRONT, rounded(grille, .006, 3), .060, TIRE, .05, lift=.03), pocket(skin, FROM_BACK, rounded(niche, .012, 4), .030, PAINT, .05, lift=.03)]

    def paint(hull):
        painted(hull, FROM_BACK, [(-.7040, .7640), (.7040, .7640), (.7010, .7750), (.6820, .7980), (.6600, .8150), (-.6600, .8150), (-.6820, .7980), (-.7010, .7750)], SATIN)
    skin = CAR.shell(parts, panes, more, paint=paint)
    crisp(parts[0])
    parts += both([flare(skin, [p for p in a if p[1] > .300], k) for a, k in ((ARCH_F, 1.25), (ARCH_B, .8))])
    return skin


def flare(skin, path, much):
    """The pressed edge of a wheel arch: a soft roll that stands out a little, broad at the top and narrow at its feet."""
    rows, pts, high_ = [], resample(path, .045, False), max(p[1] for p in path)
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        k = smooth(.30, high_ - .03, p[1])
        broad = (.55 + .45 * k) * much
        row = []
        for u, h in ((0, -.045), (0, .0050), (.0020, .0085), (.006, .0100), (.013, .0098), (.022, .0072), (.032, .0030), (.040, -.0008)):
            hit = SIDE_R.shoot(skin, p + out * max(u * broad, .015))
            if hit:
                back = min(u * broad - .015, 0)
                row.append(hit[0] + Vector((h * (.45 + .55 * k) if h > 0 else h, out.x * back, out.y * back)))
        if len(row) == 8:
            rows.append(row)
    o = sheet(rows, PAINT, SIDE_R.d)
    finish(o, 45)
    return o


# --- Sides -----------------------------------------------------------------------------------

def rails():
    """The bright strip on the edge of the roof, from the corner of the windscreen down to the tail."""
    ys = [.3230, .3060, .2850, .2600, .2300, .1950, .1500, .0900, 0, -.15, -.35, -.60, -.80, -.95, -1.05, -1.12, -1.18, -1.24, -1.32, -1.45, -1.64, -1.84, -1.97, -2.0370]
    rows = []
    for i, y in enumerate(ys):
        a, b = ys[max(i - 1, 0)], ys[min(i + 1, len(ys) - 1)]
        t = Vector((0, a - b, RAIL(a) - RAIL(b))).normalized()
        up_, out = Vector((0, -t.z, t.y)), Vector((1, 0, 0))
        m = Vector((RAIL_X(y), y, RAIL(y)))
        thin = min(1, (i + 1.2) / 4)
        rows.append([m + out * u * thin + up_ * v * thin for u, v in ((.0040, -.0170), (.0068, -.0150), (.0072, -.0030), (.0030, .0036), (-.0060, .0044), (-.0110, .0026), (-.0118, -.0030))])
    o = sheet(rows, RIM, (-.3, 0, -1))
    finish(o, 40)
    return [o]


def handle(skin, y0, lock):
    """A flat bright paddle over a hollow for the fingers, with the lock apart below it."""
    at = on(skin, SIDE_R)
    face_x = max(at(y0 + d, .905, 0).x for d in (-.03, -.10, -.17))
    top_x = at(y0 - .10, .9270, 0).x
    ys = np.linspace(y0, y0 - .1950, 6)
    rows = []
    for i, y in enumerate(ys):
        k = .0215 if i in (0, 5) else 0
        s = 1 if i == 0 else -1
        rows.append([Vector((top_x - .012, y, .9285)), Vector((face_x + .0100, y, .9275)), Vector((face_x + .0165, y, .9240)), Vector((face_x + .0165, y - s * k * .5, .9185)), Vector((face_x + .0120, y - s * k, .9120)), Vector((face_x - .0060, y - s * k, .9110))])
    flap_ = sheet(rows, RIM, SIDE_R.d)
    finish(flap_, 35)
    cup = [(y0 - .030, .9120), (y0 - .046, .9010), (y0 - .066, .8925), (y0 - .100, .8900), (y0 - .118, .8925), (y0 - .136, .9010), (y0 - .148, .9120)]
    hollow = laid(skin, SIDE_R, [(y0 - .032, .9090), (y0 - .100, .9085), (y0 - .146, .9090)], .0075, TIRE, .0018)
    edge_ = laid(skin, SIDE_R, smooth_line([Vector(p) for p in cup], 3), .0050, PAINT, .0010, crown=.0020)
    where, nor, _ = SIDE_R.shoot(skin, lock)
    return [flap_, hollow, edge_, turned([(-.002, .0125), (.0040, .0120), (.0090, .0098), (.0095, .0060)], 16, TIRE, where, nor), turned([(.0085, .0095), (.0125, .0088), (.0130, 0)], 12, RIM, where, nor)]


def frame_strip(skin, line, width=.0185):
    """The bright frame of a door's window, which lies flat on the metal beside the rubber."""
    return laid(skin, SIDE_R, line, width, RIM, .0026, crown=.0016)


def sides(skin):
    joint_ = badges.marked(1)(laid)
    out = [joint_(skin, SIDE_R, smooth_line([Vector(p) for p in line], 3), .0055, TIRE, .0026) for line in (FRONT_JOINT, MID_JOINT, REAR_JOINT)]
    # The gaps around the frames of the doors, then the frames themselves.
    out += [laid(skin, SIDE_R, [Vector(p) for p in line], .0055, TIRE, .0022) for line in
            ([(.5330, .9640), (.5100, 1.0440), (.4490, 1.1480), (.3590, 1.2800), (.3080, 1.3340), (.2700, 1.3620), (.1760, 1.3840), (.0500, 1.3855), (-.2260, 1.3865), (-.2215, 1.1605), (-.2010, .9640)],
             [(-.2580, .9640), (-.2560, 1.3865), (-.5600, 1.3800), (-.8950, 1.3655), (-.9040, 1.3600), (-1.0180, 1.0920), (-1.0790, .9640)])]
    out.append(frame_strip(skin, smooth_line([Vector(p) for p in ((.5170, .9700), (.4150, 1.1330), (.3385, 1.2560), (.2980, 1.3090), (.2480, 1.3620), (.1750, 1.3725))], 3), .0150))
    out += [frame_strip(skin, line, wide) for line, wide in (([(.1760, 1.3725), (-.2080, 1.3745)], .0150), ([(-.2030, 1.3790), (-.2020, 1.1900), (-.1860, .9700)], .0220),
                                                         ([(-.2735, .9700), (-.2725, 1.3790)], .0200), ([(-.2680, 1.3720), (-.5600, 1.3670), (-.8900, 1.3530)], .0150), ([(-.8870, 1.3580), (-.9820, 1.1490), (-1.0660, .9700)], .0190))]
    quarter = [(-.9560, 1.3545), (-1.0510, 1.3370), (-1.1250, 1.3010), (-1.2155, 1.2235), (-1.3280, 1.1060), (-1.4260, 1.0010), (-1.4310, .9800), (-1.4180, .9640)]
    out.append(frame_strip(skin, smooth_line([Vector(p) for p in quarter], 3), .0150))
    # The dark line at the foot of the windows.
    out += [laid(skin, SIDE_R, [(a, .9570), (b, .9570)], .0050, TIRE, .0016) for a, b in ((.5200, -.1900), (-.2700, -1.0700), (-1.1120, -1.4100))]
    ys = np.linspace(.9400, -1.0000, 18)
    out.append(strip(skin, SIDE_R, [(y, SILL_LINE(y)) for y in ys], .0110, .0080, RIM, .2))
    # The edge that runs on from the rear arch to the tail.
    out.append(laid(skin, SIDE_R, [(-1.1296, .5130), (-1.1925, .5180), (-1.4300, .5265), (-1.6679, .5345), (-1.8600, .5385), (-1.9700, .5400)], .0240, PAINT, .0002, crown=.0042))
    return [o for o in out if o] + handle(skin, -.0273, (-.1992, .8884)) + handle(skin, -.8710, (-1.0449, .8930)) + rails()


def mirror(skin):
    """One chrome mirror with round corners, on the driver's door."""
    at, nor, _ = SIDE_L.shoot(skin, (.6050, .9130))
    head = Vector((-.8350, .5000, .9930))
    out = [box(head, (.1380, .0400, .0930), CHROME, .0180, 4, rot=(0, .05, .10)), box(head + Vector((.002, -.0205, 0)), (.1180, .0030, .0740), REFLECTOR, .001, 1, rot=(0, .05, .10)), box(head, (.1150, .0280, .0740), REFLECTOR, 0, rot=(0, .05, .10))]
    arm = smooth_line([at + nor * .010, Vector((-.7850, .5700, .9400)), Vector((-.8150, .5350, .9680)), Vector((-.8250, .5180, .9820))], 3)
    return out + [tube(arm, .0062, CHROME, 8), box(at + nor * .005 + Vector((0, .008, 0)), (.0200, .0820, .0150), CHROME, .0050, 2, rot=(0, .9, 0))]


# --- Bonnet ----------------------------------------------------------------------------------

def lid(skin, screen):
    """The bonnet with its joints and creases, the air slot before the screen, the wipers."""
    side = smooth_line([(JOINT_X(y), y) for y in (.8000, .846, .95, 1.05, 1.20, 1.35, 1.50, 1.65, 1.75, 1.85, 1.9270)], 3)
    out = both([gap(skin, side, .0062)])
    out.append(badges.marked(1)(gap)(skin, [SCREEN.between(1, x) for x in np.linspace(-.6780, .6780, 27)], .0055))
    out.append(patch("slot", skin, FROM_TOP, [(.2900, SCREEN.between(.60, .29)[1]), (.6050, SCREEN.between(.60, .605)[1]), (.6050, SCREEN.between(.24, .605)[1]), (.2900, SCREEN.between(.24, .29)[1])], TIRE, .0014, .04))
    for x in (-.1030, .1030):
        at, nor, _ = FROM_TOP.shoot(skin, (x, .9200))
        out.append(turned([(-.002, .0075), (.006, .0070), (.010, .0050), (.011, 0)], 8, TIRE, at, nor))
    for how in (((.2080, .8430), .4600, (.6300, 1.1050), (.3400, 1.0800)), ((-.4560, .8250), -.2100, (.0200, 1.1200), (-.3200, 1.0800))):
        out += swab(skin, screen, *how)
    return out


# --- Nose ------------------------------------------------------------------------------------

LAMP_EDGE = [(.4335, .7205, .022), (.6765, .7215, .026), (.6690, .5985, .030), (.4400, .5990, .028)]
BULB = Vector((.5550, .6600))


def panel(x, z, d):
    """The black panel around the lamps, which goes straighter across the car than the frame."""
    t = min(max((x - .385) / .335, 0), 1)
    return Vector((x, 1.9620 - .0560 * t - .0150 * t * t - LEAN_F(z) * .25 + d, z))


def headlamp():
    """Square glass with round corners in a pale edge, fluted from top to bottom."""
    frame = rounded(LAMP_EDGE, .02, 5)
    edge = [Vector(p) for p in badges.grown(frame, -.0070)]
    rows = [[panel(*a, -.004), panel(*a, .0060), panel(*a.lerp(b, .30), .0098), panel(*a.lerp(b, .80), .0094), panel(*b, .0055)] for a, b in zip(frame, edge)]
    border = badges.marked(1)(sheet)(rows + rows[:1], RIM, (0, -1, 0))
    finish(border, 30)
    out = [border] + reflector(lambda x, z, d: panel(x, z, d + .004), edge, BULB, (.120, .078))
    ribs = [hair(lambda x, z, d: panel(x, z, d + .0070), [(x, .6160), (x, .7060)], .0016) for x in np.arange(.4560, .6600, .0085)]
    ribs += [hair(lambda x, z, d: panel(x, z, d + .0072), [(.4460, z), (.6640, z)], .0016) for z in (.6420, .6830)]
    return out + ribs


def band_of(line, width, at, material, relief=.0045, closed=False):
    """A half-round moulding along a line on the face."""
    rows, n = [], len(line)
    for i, p in enumerate(line):
        a, b = (line[i - 1], line[(i + 1) % n]) if closed else (line[max(i - 1, 0)], line[min(i + 1, n - 1)])
        t = (b - a).normalized()
        o = Vector((-t.y, t.x))
        rows.append([at(*(p + o * u * width), d) for u, d in ((-.5, -.012), (-.48, relief * .35), (-.25, relief), (.18, relief), (.46, relief * .4), (.5, -.012))])
    out = sheet(rows + (rows[:1] if closed else []), material, (0, -1, 0))
    finish(out, 40)
    return out


def face(parts, skin):
    line = [Vector(p) for p in FRAME]
    whole = smooth_line(line, 2)
    parts += both([badges.marked(1)(band_of)(whole, .0105, nose, RIM, .0060)])
    # The black panel around each lamp. Its edge follows the frame.
    out_ = [p for p in line if p.x > .385]
    lamp = rounded(LAMP_EDGE, .02, 5)
    ring_ = [*[Vector((.3870, z)) for z in (.5600, .6550, .7480)], *[p * 1.0 for p in out_]]
    rows = []
    mid = Vector((.5550, .6600))
    for a in np.linspace(-math.pi, math.pi, 49):
        way = Vector((math.cos(a), math.sin(a)))
        rows.append([panel(*reach(ring_, mid, way), -.001), panel(*reach(lamp, mid, way), -.001)])
    parts += both([sheet(rows, TRIM, (0, -1, 0))] + headlamp())
    parts += both([sheet([[Vector((.3870, y, z)) for z in (.5550, .7500)] for y in (1.880, 1.9610)], TRIM, (1, 0, 0))])
    # Nine thin bars from panel to panel; between them, in the middle, six broad ones with a bright edge around the rhomb.
    bars = []
    for z in (.7330, .7120, .6950, .6805, .6620, .6450, .6280, .6110, .5925):
        a = .1450 if z > .725 else .0700
        us = np.linspace(a, .3870, 5)
        o = sheet([[nose(u, z + dz, d + LEAN_F(z)) for dz, d in ((.0030, -.050), (.0020, -.0270), (.0004, -.0235), (-.0030, -.0240), (-.0045, -.050))] for u in us], TRIM, (0, -1, 0))
        finish(o, 25)
        bars.append(o)
    bars.append(sheet([[nose(u, z, -.030) for z in (.5650, .7330)] for u in (.1890, .1945)], TRIM, (0, -1, 0)))
    parts += both(bars)
    for i, z in enumerate((.6865, .6655, .6445, .6230, .5995, .5795)):
        half_ = .0745 - .0022 * i
        o = sheet([[nose(u, z + dz, d + LEAN_F(z)) for dz, d in ((.0050, -.050), (.0045, -.0060), (.0032, -.0020), (-.0014, -.0020), (-.0070, -.0060), (-.0080, -.050))] for u in np.linspace(-half_, half_, 5)], TRIM, (0, -1, 0))
        o.data.materials.append(mat(RIM))
        for k, f in enumerate(o.data.polygons):
            if k % 5 == 2:
                f.material_index = 1
        finish(o, 25)
        parts.append(o)
    parts += rhomb(badges.Place(Vector((0, 2.0110, .6360)), (0, 1, 0), (0, 0, 1)))
    parts.append(turned([(-.012, .0100), (.0030, .0095), (.0050, .0070), (.0045, 0)], 14, RIM, nose(.3530, .7190, -.0220), (0, -1, 0)))
    # The grille below, in the colour of the body.
    grid = [[(-.2645, z), (.2645, z)] for z in (.5215, .4965)] + [[(x, .4690), (x * .985, .5410)] for x in (-.1930, -.0670, .0670, .1930)]
    for (a, b) in grid:
        level = abs(a[1] - b[1]) < .001
        n = 7 if level else 3
        pts = [Vector(a).lerp(Vector(b), i / n) for i in range(n + 1)]
        o = sheet([[nose(p.x + (0 if level else e * .0032), p.y + (e * .0032 if level else 0), d) for e, d in ((-1, -.030), (-1, -.0045), (0, -.0030), (1, -.0045), (1, -.030))] for p in pts], PAINT, (0, -1, 0))
        finish(o, 35)
        parts.append(o)
    parts += both(flasher())
    # Two pairs of slots low in the apron.
    for s in SIDES:
        for a, b, z in ((.3570, .4480, .3680), (.3700, .4260, .3520)):
            parts.append(patch("slot", skin, FROM_FRONT, [(s * a, z - .0038), (s * b, z - .0038), (s * b, z + .0038), (s * a, z + .0038)][::int(s)], TIRE, .0016, .04))


def reach(line, mid, way):
    """Where a ray from the middle leaves an outline."""
    best = None
    for a, b in zip(line, line[1:] + line[:1]):
        d = b - a
        det = way.x * d.y - way.y * d.x
        if abs(det) < 1e-9:
            continue
        q = a - mid
        t, u = (q.x * d.y - q.y * d.x) / det, (q.x * way.y - q.y * way.x) / det
        if t > 0 and -1e-6 <= u <= 1 + 1e-6 and (best is None or t > best):
            best = t
    return mid + way * best


@badges.emblem
def rhomb(place):
    """The Renault rhomb of 1972: two nested ribbons around a dark middle."""
    shape = lambda k: [(-.0272 * k, 0), (0, .0325 * k), (.0272 * k, 0), (0, -.0325 * k)]
    out = [badges.plate(place, [shape(1.0)], TRIM, -.006, .0010)]
    return out + [badges.plate(place, [shape(a), shape(b)[::-1]], RIM, .0008, .0036) for a, b in ((1.0, .80), (.74, .54))]


def flasher():
    """The clear indicator below the lamp, with its amber bulb showing through, on a dark base."""
    line = rounded([(.5040, .4740, .008), (.6520, .4800, .010), (.6590, .5430, .010), (.5040, .5410, .008)], .008, 3)
    small = [Vector(p) for p in badges.grown(line, -.0050)]
    less = [Vector(p) for p in badges.grown(line, -.0085)]
    base = sheet([[nose(*a, -.006), nose(*a, .0080), nose(*b, .0105)] for a, b in zip(line + line[:1], small + small[:1])], TRIM, (0, -1, 0))
    finish(base, 25)
    rim_ = sheet([[nose(*a, .0100), nose(*a, .0190), nose(*b, .0225)] for a, b in zip(small + small[:1], less + less[:1])], PRESSED, (0, -1, 0))
    finish(rim_, 25)
    z0, z1 = (lambda x: .4825 + .0060 * (x - .504) / .150), .5325
    glass = lambda a, b, m, n: sheet([[nose(x, z0(x) + (z1 - z0(x)) * t, .0222) for t in (0, .5, 1)] for x in np.linspace(a, b, n)], m, (0, -1, 0))
    out = [base, rim_, glass(.5125, .5420, PRESSED, 3), dimmed(glass(.5420, .5860, AMBER, 4), .75), glass(.5860, .6460, PRESSED, 4)]
    out += [sheet([[nose(x, z, .0190) for z in (.4860, z1)] for x in (a, b)], REFLECTOR, (0, -1, 0)) for a, b in ((.5125, .5420), (.5860, .6460))]
    return out


# --- Tail ------------------------------------------------------------------------------------

def rear_lamp():
    """Amber, red and clear in one pale frame."""
    corners = [(.3700, .6385, .006), (.6730, .6380, .020), (.7060, .7200, .5), (.7075, .7455, .008), (.3700, .7455, .006)]
    outer = rounded(corners, .006, 3)
    inner = [Vector(p) for p in badges.grown(outer, -.0065)]
    rows = [[tail(*a, -.006), tail(*a, .0200), tail(*a.lerp(b, .5), .0245), tail(*b, .0220)] for a, b in zip(outer, inner)]
    frame = sheet(rows + rows[:1], RIM, (0, 1, 0))
    finish(frame, 25)
    out = [frame]
    side = lambda z: .6975 - .0300 * smooth(.7050, .6440, z)

    def cell(a, b, material, light_, step, relief=.0009, slanted=False):
        zs = np.linspace(.6455, .7385, 6)
        right = (lambda z: side(z)) if slanted else (lambda z: b)
        n = max(2, round((b - a) / step))
        plain = sheet([[tail(a + (right(z) - a) * t, z, .0215) for z in zs] for t in (0, .5, 1)], material, (0, 1, 0))
        ribs = badges.marked(6)(sheet)([[tail(a + (right(z) - a) * i / (2 * n), z, .0223 + (relief if i % 2 else 0)) for z in zs] for i in range(2 * n + 1)], material, (0, 1, 0))
        finish(ribs, 10)
        return [dimmed(plain, light_), dimmed(ribs, light_)]
    out += cell(.5385, .6120, AMBER, .45, .0060) + cell(.6125, .6975, AMBER, .50, .0140, .0007, True) + cell(.4500, .5230, TAIL, .55, .0060) + cell(.3780, .4340, PRESSED, .92, .0056)
    out.append(sheet([[tail(x, z, .0200) for z in (.6455, .7385)] for x in (.3780, .4340)], REFLECTOR, (0, 1, 0)))
    for a, b in ((.4340, .4500), (.5230, .5385)):
        o = sheet([[tail(x, z, d) for z in (.6400, .7440)] for x, d in ((a, .0215), (a + .003, .0245), (b - .003, .0245), (b, .0215))], RIM, (0, 1, 0))
        finish(o, 25)
        out.append(o)
    # The small passive red reflector below.
    line = rounded([(.5455, .5755, .007), (.6190, .5755, .007), (.6190, .6235, .007), (.5455, .6235, .007)], .007, 3)
    small = [Vector(p) for p in badges.grown(line, -.0060)]
    o = sheet([[tail(*a, -.006), tail(*a, .0130), tail(*b, .0165)] for a, b in zip(line + line[:1], small + small[:1])], RIM, (0, 1, 0))
    finish(o, 25)
    return out + [o, dimmed(sheet([[tail(x, z, .0155) for z in np.linspace(.5815, .6175, 3)] for x in np.linspace(.5515, .6130, 4)], RED, (0, 1, 0)), .6)]


def rear(parts, skin):
    parts += both(rear_lamp())
    p = on(skin, FROM_BACK)
    # The bright strips above and below the black one. The upper one ends at the rails; from there a short piece leads down around the corner.
    parts.append(strip(skin, FROM_BACK, [(x, .8185) for x in np.linspace(-.6560, .6560, 11)], .0125, .0075, RIM, .3))
    parts.append(strip(skin, FROM_BACK, [(x, .7545) for x in np.linspace(-.4030, .4030, 7)], .0095, .0070, RIM, .3))
    parts += both([band_of([Vector(q) for q in ((.4180, .7625), (.5200, .7625), (.6200, .7625), (.6860, .7625))], .0090, lambda u, v, d: tail(u, v, d), RIM, .0050)] if False else
                  [strip(skin, FROM_BACK, [(x, .7620) for x in np.linspace(.4180, .7010, 5)], .0090, .0070, RIM, .2)])
    corner_ = smooth_line([Vector(q) for q in ((.6600, .8190), (.6720, .8110), (.6860, .7980), (.7000, .7780), (.7070, .7640))], 2)
    parts += both([laid(skin, FROM_BACK, corner_, .0090, RIM, .0030, crown=.0020)])
    # The joints of the hatch: beside the rails, and across the black strip.
    side = [(RAIL_X(y) - .0220, y) for y in np.linspace(-1.180, -2.040, 15)]
    parts += both([gap(skin, side, .0060), gap(skin, [(.6440, .8060), (.4470, .7940), (.4080, .7600)], .0050, FROM_BACK)])
    joint_ = smooth_line([Vector(q) for q in ((0, -1.1720), (.2000, -1.1735), (.4000, -1.1780), (.5000, -1.1700), (.5460, -1.1580), (.5790, -1.1740))], 3)
    parts += both([gap(skin, joint_, .0055), laid(skin, FROM_TOP, [(.0950, -1.1700), (.2000, -1.1715), (.3500, -1.1750), (.4480, -1.1760)], .0110, TIRE, .0030)])
    # The lock in the middle of the hatch.
    at_, nor, _ = FROM_TOP.shoot(skin, (0, -2.0490))
    knob = badges.marked(1)(turned)
    parts += [knob([(-.002, .0190), (.0040, .0180), (.0050, .0120)], 18, TIRE, at_, nor), knob([(.0040, .0110), (.0180, .0105), (.0215, .0080), (.0215, 0)], 14, CHROME, at_, nor)]
    # Rhomb, name and type stand on the black strip.
    z = .7880
    place = badges.spot(skin, FROM_BACK, (-.3180, z))
    parts.append(badges.word(place, "RENAULT", .0250, RIM, .1040, 0, .0040, bold=.05))
    parts.append(badges.word(badges.spot(skin, FROM_BACK, (-.2280, z)), "16", .0250, RIM, .0380, 0, .0040, bold=.05))
    parts.append(badges.word(badges.spot(skin, FROM_BACK, (-.1830, z)), "TL", .0250, RIM, .0230, 0, .0040, bold=.05))
    parts += small_rhomb(badges.spot(skin, FROM_BACK, (-.3890, z)))
    # Filler cap and number plate in their niche.
    hole = tail(.2690, .6350, -.0290)
    parts += [turned([(.0006, .0520), (.0010, 0)], 24, INK, hole, (0, -1, 0)), knob([(.0005, .0450), (.0200, .0440), (.0260, .0400), (.0265, .0150)], 24, TIRE, hole, (0, -1, 0)), knob([(.0260, .0155), (.0285, .0140), (.0285, 0)], 16, RIM, hole, (0, -1, 0))]
    *board, text = number_plate(tail(-.0480, .6170, -.0060), True, TRIM, PLATE, (.5200, .1080), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    for x in (-.1700, .0750):
        parts += [box(tail(x, .7120, -.0120), (.0560, .0200, .0140), TIRE, .003, 1), box(tail(x, .7040, -.0110), (.0400, .0120, .0030), LAMP)]


@badges.emblem
def small_rhomb(place):
    shape = lambda k: [(-.0085 * k, 0), (0, .0150 * k), (.0085 * k, 0), (0, -.0150 * k)]
    return [badges.plate(place, [shape(1.0), shape(.55)[::-1]], RIM, .0004, .0040)]


# --- Bumpers ---------------------------------------------------------------------------------

BEAM_F = [(.8050, 1.7000), (.8130, 1.7700), (.8140, 1.8400), (.8020, 1.9000), (.7720, 1.9500), (.7200, 1.9880), (.6400, 2.0150), (.5400, 2.0350), (.4000, 2.0520), (.2000, 2.0640), (0, 2.0680)]
BEAM_B = [(.8050, -1.6640), (.8160, -1.7600), (.8160, -1.8600), (.8020, -1.9500), (.7700, -2.0160), (.7200, -2.0560), (.6400, -2.0800), (.5000, -2.0980), (.2500, -2.1080), (0, -2.1100)]
SECTION_F = [(.4900, .0900), (.4880, .0560), (.4790, .0300), (.4620, .0080), (.4540, .0015), (.4480, 0), (.4420, .0015), (.4260, .0045), (.4130, .0100), (.4030, .0220), (.3980, .0400), (.4000, .0900)]
SECTION_B = [(.5290, .0900), (.5270, .0500), (.5200, .0220), (.5110, .0050), (.5060, 0), (.5000, .0010), (.4920, .0070), (.4840, .0070), (.4780, .0020), (.4720, .0030), (.4640, .0140), (.4600, .0380), (.4620, .0900)]


def bumper(front, level=None):
    """Chrome with an edge along it, that ends in a point at the wheel arches."""
    half, prof = (BEAM_F, SECTION_F) if front else (BEAM_B, SECTION_B)
    end, mid = abs(half[0][1]), .444 if front else .496
    if level:
        half = [half[i] for i in ((0, 2, 4, 6, 8, len(half) - 1) if level == "far" else (0, 3, 6, len(half) - 1))]
        prof = [prof[i] for i in ((0, 2, 5, 8, len(prof) - 1) if level == "far" else (0, 4, len(prof) - 1))]
        line = plan(half, 0)
    else:
        line = plan(half, 2)

    def shape(p, i, n):
        t = 1 - smooth(end - .002, end + .050, abs(p.y))
        return [(z + (mid - z) * t * (.35 if z < mid else .10), d + t * .012) for z, d in prof]
    o = wrap(line, shape, CHROME)
    if not level:
        finish(o, 32)
    return o


def overrider(front, level=None):
    """An upright black rubber block, broad and square."""
    if front:
        x0, x1, rows = .2835, .3355, [(.3225, 2.0640, .060), (.3520, 2.0760, .070), (.4400, 2.0930, .080), (.5250, 2.0965, .084), (.5480, 2.0880, .076), (.5600, 2.0560, .044)]
    else:
        x0, x1, rows = .4650, .5190, [(.3800, -2.1080, .060), (.4000, -2.1165, .068), (.4700, -2.1230, .076), (.5450, -2.1190, .078), (.5780, -2.1060, .066), (.5920, -2.0760, .036)]
    s = 1 if front else -1
    if level:
        rows = rows[::5] if level == "tiny" else rows[::2] + rows[-1:]
    b = 0 if level else .007
    shape = []
    for z, y, deep in rows:
        ring_ = [(x0, y - s * deep), (x0, y - s * b), (x0 + b, y), (x1 - b, y), (x1, y - s * b), (x1, y - s * deep)] if b else [(x0, y - s * deep), (x0, y), (x1, y), (x1, y - s * deep)]
        shape.append([Vector((x, q, z)) for x, q in ring_])
    n = len(shape[0])
    verts = [v for r in shape for v in r]
    faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(shape) - 1) for j in range(n)]
    faces += [tuple(range(n))[::-1], tuple((len(shape) - 1) * n + j for j in range(n))]
    if front:
        faces = [f[::-1] for f in faces]
    o = mesh([tuple(v) for v in verts], faces, [TRIM] * len(faces))
    finish(o, 35)
    return o


def bumpers(parts):
    parts += [bumper(True), bumper(False)] + both([overrider(True), overrider(False)])
    *board, text = number_plate(Vector((0, 2.0760, .3860)), False, TRIM, PLATE, (.5180, .1080), RIM, label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    # What closes the view below: engine and gearbox, the arms of both axles, the tank, the silencer and its pipe on the left.
    parts += [box((0, 1.40, .300), (.62, .70, .12), TIRE, .03, 1), box((0, 1.36, .290), (1.10, .10, .07), TIRE, .02, 1), box((0, -1.36, .300), (1.08, .10, .07), TIRE, .02, 1), box((.16, -1.62, .345), (.62, .42, .12), TIRE, .03, 1)]
    parts += both([box((.655, -.02, .2720), (.070, 1.72, .065), TIRE, .010, 1)])
    parts.append(tube([(-.5200, -1.2000, .2950), (-.5200, -1.4200, .3200)], .0220, STEEL, 10))
    parts.append(tube([(-.5000, -1.4200, .3350), (-.5400, -1.7560, .3350)], .0440, STEEL, 14))
    pipe = [Vector(q) for q in ((-.5400, -1.7400, .3420), (-.5550, -1.8900, .3500), (-.5900, -1.9800, .3420), (-.6300, -2.0250, .3230), (-.6830, -2.1050, .2990))]
    parts += [badges.marked(1)(tube)(smooth_line(pipe, 2), .0200, STEEL, 12), turned([(.0010, .0195), (.0014, .0170), (.0008, 0)], 12, TIRE, pipe[-1], (pipe[-1] - pipe[-2]).normalized())]


def interior(parts):
    cabin(parts, SEAT_AT, [math.pi / 2 + a for a in (-.75, .75, math.pi)], .400, .960, .690, rear=-.95, shelf=(-1.440, .930, .48), pleats=7, bench=-.10)
    CAR.beside_wheels(parts)
    parts += looking_glass(.300, 1.320, (0, 1.425))


def wheel():
    """The silver steel wheel: ten slots near the rim and a broad chrome cap with a nut in its middle."""
    t, n = .0775, 40
    tire = [(.0640, .184), (t, .212), (t, .244), (.0700, .264), (.0520, .2835), (.0320, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[:0:-1]] + [(.003 - tire[0][0], tire[0][1] - .006)])], 30)]
    parts.append(spin([(.0560, 0, None), (.0550, .0125, RIM), (.0450, .0135, RIM), (.0430, .0450, CHROME), (.0350, .0820, CHROME), (.0240, .1000, CHROME), (.0150, .1045, CHROME)], 24))
    # The disc around the cap: a raised ring, whose flank carries the slots.
    rs = (.1030, .1160, .1350, .1510, .1590)
    verts, faces, mats = [], [], []
    for i in range(n):
        a = math.tau * (i + .5) / n
        for r, x in zip(rs, (.0160, .0300, .0290, .0180, .0120)):
            verts.append((x, r * math.cos(a), r * math.sin(a)))
    m = len(rs)
    for i in range(n):
        j = (i + 1) % n
        for q in range(m - 1):
            faces.append((i * m + q, i * m + q + 1, j * m + q + 1, j * m + q))
            mats.append(TIRE if q == 2 and i % 4 == 0 else STEEL)
    parts.append(mesh(verts, faces, mats))
    parts.append(spin([(.0120, .1590, None), (.0400, .1640, STEEL), (.0480, .1730, STEEL), (.0640, .1790, STEEL), (.0680, .1870, STEEL), (-.0600, .1860, TRIM), (-.0600, 0, TRIM)], 34))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


# --- From afar -------------------------------------------------------------------------------

def traffic(level):
    far = level == "far"
    stations = [REAR, -2.00, -1.84, -1.60, -1.24, -1.08, -.60, .10, 1.10, 1.50, 1.80, 1.95, FRONT] if far else [REAR, -1.84, -1.24, -1.05, .10, 1.10, 1.75, 1.95, FRONT]
    parts, hull = CAR.light(level, stations)
    right = []
    if far:
        right += [decal(hull, SIDE_R, [(.930, .325), (.930, .340), (-1.00, .395), (-1.00, .379)], RIM, .010)]
    right += [decal(hull, FROM_FRONT, [(.440, .602), (.666, .602), (.672, .718), (.436, .718)], LAMP, .012), decal(hull, FROM_BACK, [(.536, .642), (.675, .642), (.690, .742), (.536, .742)], AMBER, .012),
              decal(hull, FROM_BACK, box_of(.448, .534, .642, .742), TAIL, .012), decal(hull, FROM_BACK, box_of(.374, .446, .642, .742), REFLECTOR, .012)]
    if far:
        right += [decal(hull, FROM_BACK, box_of(.546, .618, .576, .623), RED, .012), decal(hull, FROM_FRONT, box_of(.506, .650, .480, .540), REFLECTOR, .010)]
    parts += both(right)
    parts.append(decal(hull, FROM_FRONT, [(-.728, .560), (.728, .560), (.732, .700), (.700, .744), (.200, .744), (.080, .704), (-.080, .704), (-.200, .744), (-.700, .744), (-.732, .700)], TIRE, .006))
    parts.append(decal(hull, FROM_BACK, box_of(-.690, .690, .764, .812), TIRE, .006))
    if far:
        parts += [decal(hull, FROM_BACK, box_of(-.655, .655, .812, .826), RIM, .012), decal(hull, FROM_FRONT, box_of(-.070, .070, .600, .672), RIM, .010), box((-.835, .500, .993), (.130, .040, .085), CHROME)]
    return [o for o in parts if o] + [bumper(True, level), bumper(False, level)] + both([overrider(True, level), overrider(False, level)]) + [box((0, 2.080, .386), (.51, .012, .104), TRIM), box((-.048, REAR + .012, .617), (.51, .012, .105), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    body = Skin(parts[0])
    parts += both(sides(skin)) + mirror(skin) + lid(skin, skin)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    inside = sum(p.area for o in parts for p in o.data.polygons if o.data.materials[p.material_index].name == mat(CABIN).name)
    print("CABIN", round(inside, 2))
    return done(parts, panes, wheel())


def bright(p):
    """The bumpers' ends leave no dark blots on the flanks, and the edge beside the rails stays light."""
    if abs(p.x) > .68 and p.z > .51 and (p.y > 1.66 or p.y < -1.64):
        return .70
    if abs(p.x) > .62 and p.z > .86:
        return .45
    if abs(p.x) < .34 and p.y < -2.02 and .54 < p.z < .73:
        return .55
    return 0


if __name__ == "__main__":
    run(Spec("renault16", AXLE, RADIUS, .155, TRACK, .190, lambda p: True, lift=.014, far_only=traffic, disc=STEEL, far_glass=False, bright=bright), build)
