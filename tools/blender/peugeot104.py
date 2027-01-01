"""Peugeot 104 ZS of 1978: the short coupe with 66 hp and a hatch. Run as in carkit.py.

Measured in nine photos of six cars at once, three of them of the car from Paris that it is modelled on. What makes the shape: a very short body whose hatch falls away flat from the
roof to an upright tail, a flat bonnet between two square front corners, two creases along the flank with a shallow hollow between them, a bright drip rail that ends in the air, a black
panel behind the slanted quarter window, pale lamps beside thin bright bars, and black bumpers with a bright line.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from audi80 import laid
from classic_wheels import mesh, spin
from family import *
from talbot1308 import gap, hair, reflector, swab, web

AXLE, TRACK, RADIUS = 1.115, (.645, .620), .281
FRONT, REAR = 1.645, -1.545
SEAT_AT = (.325, -.190, .435)
PLATE_TEXT = "296 BHT 75"

# Along the middle: the hatch, the roof, the screen, the bonnet.
CENTRE = Curve((REAR, .702), (-1.541, .712), (-1.531, .724), (-1.505, .770), (-1.456, .839), (-1.402, .912), (-1.264, 1.083), (-1.122, 1.259), (-1.096, 1.290), (-1.080, 1.307), (-1.062, 1.321), (-1.035, 1.333), (-1.00, 1.342), (-.95, 1.3485),
               (-.80, 1.3575), (-.60, 1.3625), (-.41, 1.3645), (-.195, 1.361), (-.068, 1.3565), (.143, 1.346), (.22, 1.337), (.255, 1.327),
               (.80, .910), (.95, .900), (1.10, .8840), (1.25, .8690), (1.40, .8500), (1.50, .8320), (1.552, .8155), (1.59, .7985), (1.615, .7800), (1.632, .7600), (1.641, .7400), (1.645, .7200))
CROWN = Curve((-1.52, 0), (-1.35, .006), (-1.13, .030), (-1.06, .070), (-.98, .088), (.36, .088))      # how much lower the roof is towards the sides, times x squared
FOLD = Curve((-1.15, 0), (-1.05, .008), (-.95, .012), (.36, .012))

WIDTH = Curve((REAR, .699), (-1.50, .715), (-1.45, .727), (-1.40, .737), (-1.30, .748), (-1.10, .755), (-.70, .757), (0, .757), (.50, .754), (.90, .750), (1.20, .742), (1.30, .7345), (1.40, .7235), (1.50, .7085), (1.58, .692), (1.61, .682), (1.632, .668), (FRONT, .654))
INWARD = Curve((.786, 0), (.815, .0085), (.845, .0245), (.872, .0410), (.899, .0590), (.937, .0740), (.986, .0900), (1.084, .1250), (1.18, .1570), (1.23, .1750), (1.297, .1970), (1.40, .232))     # how far the flank leans in above the crease
# The hollow along the flank: the crease above it, and the lower one, over which the metal comes back out.
UPPER = Curve((-1.55, .776), (-1.40, .781), (-.50, .789), (0, .786), (.50, .778), (.90, .766), (1.30, .750), (1.45, .737), (1.60, .706), (FRONT, .680))
LOWER = Curve((-1.55, .717), (-1.30, .720), (-.90, .725), (-.50, .727), (0, .725), (.40, .721), (.70, .713), (.90, .707), (1.10, .701), (1.30, .690), (1.40, .680), (1.60, .650), (FRONT, .635))
JOINT_X = Curve((.70, .668), (.80, .665), (.90, .664), (1.05, .661), (1.20, .655), (1.30, .651), (1.40, .646), (1.48, .642), (1.54, .638), (1.58, .634), (1.60, .6335), (FRONT, .630))
JOINT_Z = Curve((.65, .898), (.78, .891), (.90, .883), (1.05, .871), (1.20, .856), (1.30, .8445), (1.40, .828), (1.48, .809), (1.54, .7925), (1.58, .779), (1.60, .770), (1.625, .753), (1.638, .737), (FRONT, .712))
BOTTOM = Curve((REAR, .3115), (-1.44, .3115), (-1.30, .300), (-.80, .277), (-.44, .272), (.35, .269), (.80, .262), (1.30, .280), (1.48, .306), (FRONT, .300))
LEAN_F = Curve((.28, .058), (.37, .046), (.48, .034), (.5455, .027), (.62, .013), (.70, .001), (.715, 0), (.80, 0))
# How far the panel below the rear bumper is drawn in: evenly down to a crease, and more steeply from there to its lower edge.
TUCK = Curve((.3115, .0850), (.340, .0460), (.357, .0320), (.395, .0100), (.430, 0), (.50, 0))
BOW_F = .030      # how far the face bends back, times the square of the distance from the middle

SCREEN = Windscreen((.5235, .200, 1.291, .055, .028), (.640, .605, .930, .062, .010), (.650, .788, -.012), ((.682, .940), (.571, 1.275)), .028, (.050, .045), tight=.014, curl=1.0, reach=1.04)


def nosing(s):
    return smooth(1.42, FRONT, s)


def true(s):
    """Where the flank of a station lies: the front bends back towards its corners."""
    return s - BOW_F * .45 * nosing(s)


def upper(s):
    """The same just below the windows, where the stations beside the windscreen are bent."""
    return true(s) - SCREEN.swept(.69, s)


def w(inward, ends=0.0, tail_=None):
    """ends: how much further in the flank runs below the bumpers. tail_: the same for the rear, where that is another."""
    return lambda s: WIDTH(true(s)) - (inward(s) if callable(inward) else inward) - (ends if tail_ is None else tail_) * smooth(-1.40, -1.50, true(s)) - ends * smooth(1.50, 1.60, true(s))


def low(s):
    return BOTTOM(true(s))


def high(d, z):
    return lambda s: max(low(s) + d, z(true(s)) if callable(z) else z)


def on_wing(s):
    return smooth(.62, .80, upper(s))


def crest(s):
    """(x, z) of the shoulder below the windows, which runs on as the edge of the wing beside the bonnet's joint. Nothing on the flank rises above the hatch where that comes down to the tail."""
    y, k = upper(s) if s < 1.2 else true(s), on_wing(s)
    z = min(.899, CENTRE(s) - .012 if s < -1.2 else 9)
    a = Vector((WIDTH(true(s)) - INWARD(z), z))
    return a if not k else a.lerp(Vector((JOINT_X(y) + .013, JOINT_Z(y) - .0055)), k)


def crease(k):
    """The heights keep their order over the nose and below the falling hatch."""
    def z(s):
        v = min(UPPER(true(s)), crest(s).y - .022)
        if k > 0:
            v = min(LOWER(true(s)), v - .016)
        if k > 1:
            v -= .010
        return v
    return z


def depth(s):
    """The hollow ends with a round wall ahead of the tail, and runs out softly behind the headlamp."""
    return .0090 * smooth(-1.432, -1.408, true(s)) * (1 - smooth(1.31, 1.42, true(s)))


def share(t, d):
    """A point of the soft roll between the upper crease and the shoulder: at the share t of the way up, and d of the way in."""
    return Line(lambda s: crease(0)(s) * (1 - t) + crest(s).y * t, lambda s: w(0)(s) * (1 - d) + crest(s).x * d, 1, fine=t not in (.35, .80))


def up(z, n=2, fine=False):
    """The sides of the cabin lean in from the shoulder."""
    def x(s):
        k, c = on_wing(s), crest(s)
        return (WIDTH(true(s)) - INWARD(z)) * (1 - k) + (c.x - .25 * (z - c.y)) * k
    return Line(lambda s: z, x, n, fine=fine)


LINES = [Line(low, w(.050, .050, .017), 1), Line(lambda s: low(s) + .012, w(.036, .046, .014), 1, fine=True), Line(high(.0285, .333), w(.0180, .038, .012), 1), Line(high(.045, .352), w(.0130, .030, .012), 2), Line(high(.080, .450), w(.0050, .012), 2),
         Line(high(.110, .560), w(.0010), 3), Line(crease(2), w(0), 1, True, True), Line(crease(1), w(depth), 1, True, True), Line(crease(0), w(0), 1, True), share(.18, .10), share(.35, .235), share(.58, .49), share(.80, .745),
         Line(lambda s: crest(s).y, lambda s: crest(s).x, 1, True), up(.937, 1), up(.986, 2, True), up(1.084), up(1.18, 1, True), up(1.23, 1), up(1.297, 1), up(1.40, 1)]


def top(x, s):
    a = abs(x)
    if s > .6:   # the bonnet is flat between two slight folds, falls away to its joints, and the wing beside it goes on over a round edge
        y = s - BOW_F * .42 * nosing(s) * min(a / .63, 1.1) ** 2
        c, jx, jz = CENTRE(s), JOINT_X(y), JOINT_Z(y)
        if a >= jx:
            return jz - .0055 * min((a - jx) / .013, 1.6) ** 1.5
        t, f = a / jx, .305 / jx
        flat = .0030 * smooth(.02, f, t) * (1 - smooth(1.50, 1.60, s))
        return c - flat - (c - jz - flat) * (.24 * max(t - f, 0) / (1 - f) + .76 * t ** 9)
    a = min(a, .58)
    return CENTRE(s) - CROWN(s) * a * a - FOLD(s) * (a / .50) ** 8


def corner(s):
    return .046 - .010 * smooth(-1.02, -1.16, s) - .016 * smooth(-1.40, -1.53, s) - .038 * smooth(.62, .85, s)


def drawn_in(x, z):
    """The panel below the rear bumper, and its corners, which are rounded a little."""
    return TUCK(z) + .020 * smooth(.590, .690, abs(x)) * smooth(.430, .380, z)


def warp(x, y, z):
    return x, y - nosing(y) * BOW_F * x * x - smooth(1.56, FRONT, y) * LEAN_F(z) + smooth(-1.33, REAR, y) * drawn_in(x, z), z


STATIONS = [REAR, -1.542, -1.537, -1.530, -1.518, -1.502, -1.485, -1.467, -1.450, *np.linspace(-1.436, -1.404, 5), *np.linspace(-1.375, -1.135, 7), *np.linspace(-1.112, -1.000, 9), -.970, *np.linspace(-.900, .040, 9), .100,
            *np.linspace(.85, 1.29, 8), *np.linspace(1.325, 1.43, 5), *np.linspace(1.465, 1.60, 6), 1.612, 1.622, 1.630, 1.636, 1.6405, 1.6435, FRONT]
COACH = Coach(STATIONS, LINES, top, corner, [0, .02, .045, .08, .13, .20, .30, .42, .535, .64, .82, 1], warp, .006, .008, screen=SCREEN)
COACH.valley = "flat"
COACH.cols = {None: ([.15, .30, .45, .60, .75, .89, .95, 1], 7), "far": 0, "tiny": 0}

ARCH_F = smooth_line([(1.512, .235), (1.507, .305), (1.496, .3378), (1.481, .3859), (1.466, .4202), (1.433, .4711), (1.390, .5152), (1.350, .5476), (1.300, .5887), (1.244, .6122), (1.178, .6269), (1.104, .6309), (1.030, .6269), (.955, .6093),
                      (.916, .5917), (.876, .5593), (.840, .5152), (.815, .4500), (.805, .3700), (.797, .3100), (.792, .235)], 2)
ARCH_B = smooth_line([(-.768, .235), (-.776, .2900), (-.796, .3535), (-.818, .4056), (-.846, .4456), (-.894, .4888), (-.972, .5280), (-1.052, .5436), (-1.138, .5485), (-1.219, .5417), (-1.300, .5123), (-1.351, .4711), (-1.380, .4329),
                      (-1.394, .3829), (-1.3985, .3550), (-1.4080, .3370), (-1.4240, .3240), (-1.4380, .3115), (-1.4410, .235)], 2)
DOOR_GLASS = [(.478, .911, .010), (.4171, .9805), (.3297, 1.0665), (.2384, 1.1531), (.166, 1.2185), (.1261, 1.2400, .04), (.0798, 1.2505), (.0296, 1.2580), (-.200, 1.2630), (-.5250, 1.2670, .008), (-.4936, 1.0873), (-.4610, .9080, .008), (0, .9080)]
QUARTER_GLASS = [(-.5050, .9080, .008), (-.5380, 1.0873), (-.5720, 1.2660, .008), (-.8070, 1.2600, .020), (-.8563, 1.1960), (-.9410, 1.0794), (-1.0258, .9609), (-1.0590, .9080, .008), (-.760, .9080)]
BACKLIGHT = mirror_x([(0, 1.2640, .5), (.250, 1.2620, .3), (.4710, 1.2500, .050), (.5660, .9260, .055), (.260, .9240, .3), (0, .9235, .5)])
# The black panel behind the quarter window, painted on the pressing.
PANEL = [(-.8262, 1.2772), (-.8838, 1.2759), (-.9631, 1.1758), (-1.0422, 1.0719), (-1.1131, .9754), (-1.1550, .9140), (-1.1610, .9020), (-1.1570, .8935), (-1.1420, .8900), (-1.0859, .8893), (-1.0813, .9053), (-.9511, 1.0905)]


def wider(path, d=.013):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


CAR = Family(COACH, (wider(ARCH_F), wider(ARCH_B)), [DOOR_GLASS, QUARTER_GLASS], SCREEN.outline(), BACKLIGHT, (-1.300, .550, .235, (-.740, .550)), .43, None, (.012, .028, .030), (None, .0055), .010, .05, lips=(None, None), rubber=(TIRE, TIRE), under=-.95)

FRONT_JOINT = [(.5539, .8709), (.5704, .8395), (.5885, .7902), (.6000, .7359), (.6079, .6647), (.6126, .5957), (.6120, .4722), (.6096, .3440)]
REAR_JOINT = [(-.4925, .8920), (-.5050, .8793), (-.5115, .8471), (-.5110, .8038), (-.5096, .7299), (-.5056, .6530), (-.4905, .5563), (-.4724, .4703), (-.4556, .4056), (-.4411, .3500)]
HATCH = [(.5100, 1.2950), (.5250, 1.2700), (.5360, 1.2400), (.5570, 1.1820), (.5840, 1.0840), (.6130, .9860), (.6330, .9070), (.6550, .8390), (.6720, .7700), (.6800, .7110), (.6810, .7000)]      # seen from behind
SILL_LINE = Curve((-.80, .3535), (-.4413, .3462), (.285, .3393), (.80, .3300))
RAIL = [(.5487, .8757), (.5097, .9093), (.4190, .9985), (.3363, 1.0788), (.2443, 1.1712), (.1935, 1.2184), (.1569, 1.2500), (.1090, 1.2768), (.0586, 1.2885), (-.0569, 1.2940), (-.300, 1.2960), (-.4719, 1.2950), (-.6320, 1.2922), (-.8681, 1.2855), (-1.0849, 1.2780)]


def nose(u, v, d):
    """A point on the face, d ahead of it."""
    return Vector((u, FRONT - BOW_F * u * u - LEAN_F(v) + d, v))


def tail(u, v, d):
    """A point on the rear panel, d behind it."""
    return Vector((u, REAR - d, v))


def crisp(hull):
    """The hollow has sharp edges, but its walls lie so flat that they would be shaded as one soft dent. Each wall gets the light of its own faces only, and so does the flank beside it."""
    me = hull.data
    normals = [Vector(n.vector) for n in me.corner_normals]

    def wall(p):
        """0 beside the hollow, 1 its wide wall, 2 the ledge below."""
        c = p.center
        if abs(c.x) < .60 or not -1.44 < c.y < 1.44 or p.material_index != 0:
            return 0
        a, b = UPPER(c.y), LOWER(c.y)
        return 1 if b < c.z < a else 2 if b - .0105 < c.z < b else 0
    kind = [wall(p) for p in me.polygons]
    near = {v for p, k in zip(me.polygons, kind) if k for v in p.vertices}
    around_ = {}
    for p, k in zip(me.polygons, kind):
        for v in p.vertices:
            if v in near:
                around_.setdefault((v, k), []).append(p)
    for p, k in zip(me.polygons, kind):
        for li, v in zip(p.loop_indices, p.vertices):
            if v in near:
                normals[li] = sum((q.normal * q.area for q in around_[v, k] if q.normal.dot(p.normal) > .85), Vector()).normalized()
    me.normals_split_custom_set([tuple(n) for n in normals])


FACE = [(0, .7135), (.6450, .7135), (.6500, .5385), (0, .5385)]
CUP = [(-.3560, .7850), (-.4340, .7850), (-.4330, .7700), (-.4200, .7570), (-.3950, .7520), (-.3700, .7570), (-.3570, .7700)]      # the hollow under the handle, for the fingers


# The notch in the panel below the rear bumper, on the left: the exhaust comes out through it. (across the car, height)
NOTCH = [(-.5000, .200), (-.5000, .3115), (-.4985, .3340), (-.4910, .3480), (-.4750, .3555), (-.4350, .3560), (-.4130, .3490), (-.3970, .3340), (-.3845, .3115), (-.3845, .200)]


def shell(parts, panes):
    def more(skin):
        """The hollow of the face, the notch, and the room for the silencer behind it."""
        return [pocket(skin, FROM_FRONT, mirror_x(FACE), .075, TIRE, .05, lift=.03), prism(NOTCH, "y", -1.80, -1.400, TIRE), prism([(-.4450, -1.4200), (-.2600, -1.4200), (-.2600, -1.1500), (-.4450, -1.1500)], "z", .200, .400, TIRE)]

    def paint(hull):
        for f in (SIDE_R, SIDE_L):
            painted(hull, f, PANEL, SATIN)
    # What lies in the shade of the bumpers, and the folded edge of the sills. The panel at the tail is painted down to its lower edge.
    dark = [(TIRE, lambda c, n, z: (c.y > 1.60 or c.y < -1.52) and .395 < c.z < .515 and abs(c.x) < .67), (TIRE, lambda c, n, z: n.z < -.6 and c.z < .45 and c.y > -1.37)]
    skin = CAR.shell(parts, panes, more, dark, paint)
    crisp(parts[0])
    parts += both([flare(skin, [p for p in a if p[1] > low_]) for a, low_ in ((ARCH_F, .285), (ARCH_B, .285))])
    return skin


def flare(skin, path):
    """The folded edge of a wheel arch: it stands out a little, broad at the top and narrow at its feet. The rear one runs out behind the bumper: the corner below it is plain."""
    rows, pts, high_ = [], resample(path, .045, False), max(p[1] for p in path)
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        k = smooth(.30, high_ - .03, p[1])
        left = smooth(.345, .430, p[1]) if p[0] < -1.30 else 1
        if left == 0:
            continue
        broad = (.55 + .45 * k) * (.4 + .6 * left)
        row = []
        for u, h in ((0, -.045), (0, .0060), (.0020, .0100), (.006, .0112), (.016, .0100), (.030, .0055), (.042, .0018), (.052, -.0008)):
            hit = SIDE_R.shoot(skin, p + out * max(u * broad, .015))
            if hit:
                back = min(u * broad - .015, 0)
                row.append(hit[0] + Vector((h * (.45 + .55 * k) * left - .0010 * (1 - left) if h > 0 else h, out.x * back, out.y * back)))
        if len(row) == 8:
            rows.append(row)
    o = sheet(rows, PAINT, SIDE_R.d)
    finish(o, 45)
    return o


# --- Sides -----------------------------------------------------------------------------------

def rail(skin):
    """The bright drip rail from the foot of the pillar over the windows. Its rear end stands in the air."""
    pts = smooth_line([Vector(p) for p in RAIL], 3)
    pts = [p for i, p in enumerate(pts) if i % 2 == 0 or p.y > 1.20 and p.x > .02]
    if pts[-1] != Vector(RAIL[-1]):
        pts.append(Vector(RAIL[-1]))
    rows = []
    x_at = lambda z: .757 - INWARD(z)
    for i, p in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        t = (a - b).normalized()
        up_ = Vector((0, -t.y, t.x)) if t.x > 0 else Vector((0, t.y, -t.x))
        m = Vector((x_at(p.y), p.x, p.y))
        out = .0110 + .0030 * smooth(1.20, 1.28, p.y)
        rows.append([m + up_ * u + Vector((v, 0, 0)) for u, v in ((.0085, -.020), (.0080, out - .004), (.0060, out), (-.0030, out), (-.0050, out - .0030), (-.0055, -.012))])
    o = sheet(rows, RIM, (-1, 0, -.2))
    finish(o, 40)
    dark = [p - Vector((0, .0095)) for p in pts if p.x < .10]
    return [o, laid(skin, SIDE_R, [p for p in dark if p.x > -.88], .0060, TIRE, .0014)]


def handle(skin):
    """A flat chrome flap in a chrome frame. The fingers reach under it from below, and the lock sits apart."""
    at = on(skin, SIDE_R)
    face_x = max(at(y, z, 0).x for y in (-.330, -.470) for z in (.786, .812))
    p = lambda y, z, d: Vector((face_x + d, y, z))
    outer = rounded([(-.3215, .8155, .004), (-.4760, .8155, .004), (-.4820, .7820, .004), (-.3180, .7820, .004)], .004, 2)
    inner = rounded([(-.3270, .8110, .002), (-.4715, .8110, .002), (-.4765, .7865, .002), (-.3235, .7865, .002)], .002, 2)
    rows = [[p(*a, -.012), p(*a, .0050), p(*a.lerp(b, .35), .0075), p(*b, .0065), p(*b, .0030)] for a, b in zip(outer, inner)]
    frame = sheet(rows + rows[:1], CHROME, SIDE_R.d)
    finish(frame, 30)
    flap_ = sheet([[p(y + (.0015 if z < .79 else 0) * k, z, d) for z, d in ((.8105, .0040), (.8060, .0095), (.7985, .0110), (.7900, .0085), (.7870, .0040))] for y, k in ((-.3265, 1), (-.3750, 0), (-.4250, 0), (-.4725, -1))], RIM, SIDE_R.d)
    finish(flap_, 40)
    where, nor, _ = SIDE_R.shoot(skin, (-.4281, .6979))
    return [frame, flap_, laid(skin, SIDE_R, [(-.3300, .7800), (-.4740, .7800)], .0050, TIRE, .0016),
            turned([(-.002, .0118), (.0030, .0112), (.0045, .0085), (.0040, .0050)], 16, CHROME, where, nor), turned([(.0040, .0050), (.0046, .0040), (.0042, 0)], 10, TIRE, where, nor)]


def sides(skin):
    fine = smooth_line([Vector(p) for p in FRONT_JOINT], 4)
    out = [badges.marked(1)(laid)(skin, SIDE_R, fine, .0055, TIRE, .0026), badges.marked(1)(laid)(skin, SIDE_R, smooth_line([Vector(p) for p in REAR_JOINT], 4), .0055, TIRE, .0026)]
    # The gap between the frame of the door and that of the window behind, and the one between frames and rail.
    out.append(laid(skin, SIDE_R, [(-.4805, .894), (-.5165, 1.0873), (-.5520, 1.2860)], .0060, TIRE, .0022))
    # The strips under the windows: bright above and dark below.
    for a, b in ((.5080, -.4760), (-.4900, -1.0855)):
        ys = np.linspace(a, b, 7)
        z = lambda y: .8985 + .0040 * smooth(.30, .51, y)
        out.append(strip(skin, SIDE_R, [(y, z(y) + .0010) for y in ys], .0105, .0075, RIM, .2))
        out.append(laid(skin, SIDE_R, [(y, z(y) - .0070) for y in ys], .0060, TIRE, .0016))
    ys = np.linspace(.7930, -.7860, 14)
    out.append(strip(skin, SIDE_R, [(y, SILL_LINE(y)) for y in ys], .0100, .0070, RIM, .2))
    # The joint between wing and scuttle.
    out.append(laid(skin, SIDE_R, [(.7400, .8770), (.7395, .8710), (.6900, .8720), (.6200, .8745), (.5560, .8765)], .0045, TIRE, .0022))
    return [o for o in out if o] + rail(skin) + handle(skin)


def mirror(skin):
    """One chrome mirror, on the driver's door."""
    at, nor, _ = SIDE_L.shoot(skin, (.4550, .8600))
    head = Vector((-.8150, .4550, .9500))
    out = [box(head, (.1350, .0420, .0900), CHROME, .0170, 4, rot=(0, .06, .14)), box(head + Vector((.002, -.0215, 0)), (.1160, .0030, .0720), REFLECTOR, .001, 1, rot=(0, .06, .14)), box(head, (.1150, .0300, .0720), REFLECTOR, 0, rot=(0, .06, .14))]
    arm = smooth_line([at + nor * .004, at + nor * .022 + Vector((0, 0, .004)), Vector((-.7750, .4600, .8950)), Vector((-.7950, .4580, .9200))], 3)
    return out + [tube(arm, .0068, CHROME, 8), turned([(-.004, .0170), (.0040, .0165), (.0090, .0110), (.0100, 0)], 16, CHROME, at, nor)]


def filler(skin):
    """The round cap over the filler, in the colour of the body, with a bar to turn it. On the right only."""
    at, nor, _ = SIDE_R.shoot(skin, (-1.3400, .6360))
    ring_ = laid(skin, SIDE_R, [(-1.3400 + .0480 * math.cos(a), .6360 + .0480 * math.sin(a)) for a in np.linspace(0, math.tau, 24, endpoint=False)], .0040, TIRE, .0016, closed=True)
    return [ring_, turned([(-.002, .0450), (.0030, .0440), (.0040, .0400), (.0038, 0)], 26, PAINT, at, nor), box(at + nor * .0060, (.0070, .0560, .0110), PAINT, .0028, 2), box(at + nor * .0100, (.0010, .0250, .0040), TIRE)]


# --- Bonnet ----------------------------------------------------------------------------------

def lid(skin, screen):
    """The bonnet with its joints, the slots before the screen, the wipers."""
    side = smooth_line([(JOINT_X(y), y - BOW_F * .42 * nosing(y)) for y in (.7760, .90, 1.05, 1.20, 1.30, 1.40, 1.48, 1.54, 1.58, 1.605, 1.6250)], 3)
    out = both([gap(skin, side, .0058), gap(skin, [(JOINT_X(.80), .8890), (JOINT_X(.80) + .010, .8800)], .0045, FROM_FRONT)])
    out.append(gap(skin, [SCREEN.between(1, x) for x in np.linspace(-.6640, .6640, 27)], .0055))
    slots = []
    for a, b in ((.1775, .3439), (-.3274, .1086)):
        for x in np.linspace(a, b, round((b - a) / .0143) + 1):
            y0, y1 = (SCREEN.between(t, x)[1] for t in (.22, .74))
            slots.append(patch("slot", skin, FROM_TOP, [(x - .0042, y0), (x + .0042, y0), (x + .0042, y1), (x - .0042, y1)], TIRE, .0012, .06))
    out += slots
    for x, y in ((.2550, .7640), (-.2100, .7620)):
        at, nor, _ = FROM_TOP.shoot(skin, (x, y))
        out.append(turned([(-.002, .0065), (.005, .0060), (.008, .0040), (.009, 0)], 8, TIRE, at, nor))
    for how in (((.1500, .7000), .4100, (.5720, 1.0170), (.2750, 1.0130)), ((-.4720, .6780), -.1400, (.0460, 1.0050), (-.2980, .9990))):
        out += swab(skin, screen, *how)
    # The number stands on the front of the bonnet.
    at, nor, _ = FROM_TOP.shoot(skin, (0, 1.5450))
    out += badges.shadowed(badges.Place(at + nor * .0008, nor, (0, -1, 0)), "104", .0260, .1080, RIM, bold=.05, slant=.16)
    return out


# --- Nose ------------------------------------------------------------------------------------

LAMP_EDGE = [(.3155, .7005, .010), (.6345, .7090, .012), (.6400, .5455, .012), (.3145, .5465, .010)]
BULB = Vector((.5130, .6260))


def headlamp(at):
    """A pale frame, a milky field on the inner side, and beside it the deep bowl behind upright ribs."""
    frame = rounded(LAMP_EDGE, .01, 3)
    edge = badges.grown(frame, -.0085)
    edge = [Vector(p) for p in edge]
    rows = [[at(*a, -.045), at(*a, .0040), at(*a.lerp(b, .20), .0068), at(*a.lerp(b, .80), .0062), at(*b, .0025)] for a, b in zip(frame, edge)]
    border = badges.marked(1)(sheet)(rows + rows[:1], RIM, (0, -1, 0))
    finish(border, 30)
    split = .4080
    bowl = [Vector((max(p.x, split), p.y)) for p in edge]
    bowl = [p for i, p in enumerate(bowl) if (p - bowl[i - 1]).length > .0012]
    z0, z1 = min(p.y for p in edge), max(p.y for p in edge)
    low_, high_ = (lambda x: z0 + .0002), (lambda x: z1 - .0085 * (.6260 - x) / .3030)
    field = sheet([[at(x, low_(x) + (high_(x) - low_(x)) * t, .0010) for t in (0, .5, 1)] for x in np.linspace(edge[0].x if edge[0].x < .35 else .3240, split + .001, 8)], PRESSED, (0, -1, 0))
    out = [border, field, sheet([[at(x, z, -.0040) for z in (z0 + .002, z1 - .010)] for x in (.3250, split)], REFLECTOR, (0, -1, 0))] + reflector(at, bowl, BULB, (.118, .086))
    ribs = [hair(lambda x, z, d: at(x, z, d + .0030), [(x, z0 + .006), (x, high_(x) - .006)], .0016) for x in np.arange(.4180, .6240, .0105)]
    ribs += [hair(lambda x, z, d: at(x, z, d + .0032), [(.4100, z), (.6260, z + .004)], .0016) for z in (.5950, .6620)]
    return out + ribs


def face(parts, skin):
    parts += both(headlamp(nose))
    # Four thin bright bars before a dark hollow. The lion interrupts the two in the middle.
    for k, z in enumerate((.6780, .6400, .6000, .5590)):
        spans = ((-.3070, -.0400), (.0400, .3070)) if k in (1, 2) else ((-.3070, .3070),)
        for a, b in spans:
            us = np.linspace(a, b, 5 if a * b > 0 else 9)
            bar = sheet([[nose(u, z + dz, d) for dz, d in ((.0100, -.034), (.0026, -.0100), (.0024, -.0060), (-.0024, -.0060), (-.0030, -.0110), (-.0060, -.034))] for u in us], TRIM, (0, -1, 0))
            bar.data.materials.append(mat(RIM))
            for i, f in enumerate(bar.data.polygons):
                if i % 5 == 2:
                    f.material_index = 1
            finish(bar, 25)
            parts.append(bar)
    parts += both([sheet([[nose(x, z, -.030) for z in (.5420, .7100)] for x in (.2300, .2360)], TRIM, (0, -1, 0))])
    parts += badges.lion_81(badges.Place(nose(-.0050, .6180, -.0080), (0, 1, .10)), .1040)


# --- Tail ------------------------------------------------------------------------------------

LAMP_B = (.3510, .6800, .5185, .6765)      # inner and outer edge, foot and head
SPLIT_Z = .6005


def rear_lamp():
    """One moulding per side, all in level ribs: amber, white and red above a grey bar, red below it."""
    x0, x1, z0, z1 = LAMP_B
    back_ = rounded([(x0, z0, .006), (x1, z0, .006), (x1, z1, .006), (x0, z1, .006)], .006, 2)
    small = [Vector(p) for p in badges.grown(back_, -.0030)]
    rows = [[tail(*a, -.006), tail(*a, .0100), tail(*b, .0140)] for a, b in zip(back_, small)]
    rim_ = sheet(rows + rows[:1], RED, (0, 1, 0))
    finish(rim_, 25)
    out = [rim_]

    def cell(a, b, za, zb, material, light_, relief=.0010):
        n = max(3, round((zb - za) / .0072))
        zs = [za + (zb - za) * i / (2 * n) for i in range(2 * n + 1)]
        plain = sheet([[tail(x, z, .0138) for z in np.linspace(za, zb, 3)] for x in (a, (a + b) / 2, b)], material, (0, 1, 0))
        ribs = badges.marked(6)(sheet)([[tail(x, z, .0146 + (relief if i % 2 else 0)) for i, z in enumerate(zs)] for x in (a, b)], material, (0, 1, 0))
        finish(ribs, 10)
        return [dimmed(plain, light_), dimmed(ribs, light_)]
    a, b, top_, foot_ = x0 + .0030, x1 - .0030, z1 - .0030, z0 + .0030
    out += cell(.5672, b, SPLIT_Z, top_, AMBER, .70) + cell(.4720, .5668, SPLIT_Z, top_, PRESSED, .90) + cell(a, .4716, SPLIT_Z, top_, TAIL, .55)
    out += [sheet([[tail(x, z, .0126) for z in (SPLIT_Z, top_)] for x in (.4720, .5668)], REFLECTOR, (0, 1, 0))]
    out += cell(.5672, b, foot_, SPLIT_Z, TAIL, .62) + cell(.4720, .5668, foot_, SPLIT_Z, TAIL, .80) + cell(a, .4716, foot_, SPLIT_Z, TAIL, .52)
    out.append(box(tail(.5320, SPLIT_Z, .0165), (.2900, .0060, .0075), RIM, .0015, 1))
    return out


def rear(parts, skin):
    parts += both(rear_lamp())
    parts += both([gap(skin, smooth_line([Vector(p) for p in HATCH], 4), .0060, FROM_BACK)])
    # Its upper edge lies in the roof and turns into the pillar in a round corner.
    parts.append(gap(skin, smooth_line(mirror_x([(.5085, -1.1000), (.5000, -1.0920), (.4850, -1.0870), (.4600, -1.0840), (.4000, -1.0815), (.300, -1.0795), (.150, -1.0780), (0, -1.0775)]), 3), .0055))
    # The bright moulding along its foot.
    parts.append(strip(skin, FROM_BACK, [(x, .6985) for x in np.linspace(-.6745, .6745, 9)], .0110, .0095, RIM, .3))
    p = on(skin, FROM_BACK)
    # The handle above it, the lock and two lamps for the plate below.
    parts += [box(p(-.0050, .7235, .0110), (.1400, .0220, .0200), CHROME, .0050, 3), box(p(-.0050, .7110, .0060), (.1300, .0140, .0060), TIRE)]
    parts += [turned([(-.004, .0175), (.0060, .0170), (.0080, .0140), (.0075, .0100)], 18, TIRE, tail(0, .6730, 0), (0, -1, 0)), turned([(.0070, .0100), (.0095, .0092), (.0100, 0)], 14, RIM, tail(0, .6730, 0), (0, -1, 0))]
    for s in SIDES:
        parts += [box(tail(s * .1250, .6840, .0090), (.0980, .0180, .0190), TIRE, .004, 2), box(tail(s * .1250, .6735, .0090), (.0700, .0110, .0030), LAMP)]
    # The type on the left, the name on a line on the right.
    place = badges.spot(skin, FROM_BACK, (-.5520, .7350))
    parts += badges.label(place, .1130, .0260, "ZS", TRIM, RIM, .0190, .0740, slant=.18, bold=.06)
    place = badges.spot(skin, FROM_BACK, (.4500, .7620))
    parts.append(badges.word(place, "PEUGEOT", .0135, RIM, .2160, 0, .0045, bold=.06, spacing=1.0))
    parts.append(badges.marked(2)(laid)(skin, FROM_BACK, [(.3300, .7510), (.5690, .7510)], .0035, RIM, .0030, crown=.0010))
    # The wiper lies along the foot of the glass.
    at_, nor, _ = FROM_BACK.shoot(skin, (-.0210, .8720))
    parts += [turned([(-.004, .0170), (.0120, .0160), (.0200, .0115), (.0220, 0)], 14, TIRE, at_, nor), tube([at_ + nor * .016, p(.0700, .9200, .026), p(.2450, .9560, .021)], .0052, TIRE, 6),
              tube([p(x, z, .012) for x, z in ((.0650, .9250), (.1700, .9430), (.3000, .9580), (.4300, .9680), (.4760, .9700))], .0046, TIRE, 5)]
    *board, text = number_plate(tail(0, .5885, .0040), True, TRIM, PLATE, (.5180, .1080), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()


# --- Bumpers ---------------------------------------------------------------------------------

BEAM_F = [(.7200, 1.4670), (.7300, 1.5400), (.7340, 1.6000), (.7240, 1.6380), (.6960, 1.6620), (.6400, 1.6790), (.5000, 1.6930), (.2500, 1.7020), (0, 1.7040)]
BEAM_B = [(.7380, -1.4000), (.7400, -1.4900), (.7370, -1.5550), (.7240, -1.5890), (.6900, -1.6100), (.6300, -1.6210), (.5000, -1.6300), (.2500, -1.6380), (0, -1.6400)]
SECTION_F = [(.5310, .0950), (.5300, .0400), (.5240, .0140), (.5130, .0020), (.5030, 0), (.4940, .0010), (.4920, .0045), (.4790, .0045), (.4770, .0010), (.4660, .0020), (.4600, .0065), (.3960, .0120), (.3840, .0210), (.3800, .0400), (.3820, .0950)]
SECTION_B = [(.5230, .0900), (.5235, .0420), (.5200, .0160), (.5130, .0030), (.5060, 0), (.4990, .0010), (.4970, .0040), (.4860, .0040), (.4840, .0010), (.4760, .0030), (.4700, .0070), (.4060, .0130), (.3950, .0210), (.3910, .0400), (.3930, .0900)]


def bumper(front, level=None):
    half, prof = (BEAM_F, SECTION_F) if front else (BEAM_B, SECTION_B)
    end, bright_ = abs(half[0][1]), {6: RIM}
    if level:
        half = [half[i] for i in ((0, 2, 4, 6, 8) if level == "far" else (0, 3, 5, 8))]
        prof = [prof[i] for i in ((0, 2, 4, 6, 7, 10, 12, 14) if level == "far" else (0, 3, 11, 14))]
        bright_ = {3: RIM} if level == "far" else None
        line = plan(half, 0)
    else:
        line = plan(half, 2)

    def shape(p, i, n):
        """The ends are rounded off below."""
        t = 1 - smooth(end, end + .060, abs(p.y))
        return [(z + t * .045 * smooth(.460, .375, z), d) for z, d in prof]
    o = wrap(line, shape, TRIM, bands=bright_)
    if not level:
        finish(o, 32)
    return o


def flasher(at):
    """Sidelight and indicator in one flat glass in the face of the bumper: clear on the inside, amber beyond, each with rings around its bulb."""
    x0, x1, z0, z1, split = .4270, .6440, .4020, .4690, .5030
    line = rounded([(x0, z0, .008), (x1 + .006, z0, .008), (x1 - .004, z1, .008), (x0 + .003, z1, .008)], .008, 3)
    small = [Vector(p) for p in badges.grown(line, -.0028)]
    rows = [[at(*a, -.010), at(*a, .0045), at(*b, .0070)] for a, b in zip(line, small)]
    rim_ = sheet(rows + rows[:1], PRESSED, (0, -1, 0))
    finish(rim_, 25)
    right = lambda z: x1 + .003 - .010 * (z - z0) / (z1 - z0)
    a, b = z0 + .0028, z1 - .0028
    clear = sheet([[at(x, z, .0068) for z in np.linspace(a, b, 3)] for x in (x0 + .003, (x0 + split) / 2, split - .001)], PRESSED, (0, -1, 0))
    amber = dimmed(sheet([[at(split + .001 + (right(z) - split) * t, z, .0068) for z in np.linspace(a, b, 3)] for t in np.linspace(0, 1, 5)], AMBER, (0, -1, 0)), .8)
    out = [rim_, clear, amber, sheet([[at(x, z, .0050) for z in (a, b)] for x in (x0 + .003, split - .001)], REFLECTOR, (0, -1, 0))]
    rings = []
    for (cx, cz), m, rs in (((.4660, .4360), PRESSED, (.008, .016, .024)), ((.5820, .4350), AMBER, (.008, .015, .022, .028))):
        for r in rs:
            pts = [Vector((cx + r * math.cos(t), cz + r * math.sin(t))) for t in np.linspace(0, math.tau, 17)]
            rings.append(dimmed(sheet([[at(*(Vector((cx, cz)) + (p - Vector((cx, cz))) * k), .0076) for k in (1, 1 - .0022 / r)] for p in pts], m, (0, -1, 0)), .55))
    return out + badges.marked(6)(lambda: rings)()


def bumpers(parts, skin):
    parts += [bumper(True), bumper(False)]
    path = Curve(*[(x, y) for x, y in BEAM_F[:3:-1]])
    parts += both(flasher(lambda x, z, d: Vector((x, path(x) - .0095 - (.4350 - z) * .08 + d, z))))
    *board, text = number_plate(Vector((0, 1.7070, .3880)), False, TRIM, PLATE, (.5180, .1040), RIM, label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    # What closes the view below: engine and front axle, the rear axle, the tank.
    parts += [box((0, 1.12, .290), (.62, .60, .10), TIRE, .03, 1), box((0, 1.10, .290), (1.06, .10, .07), TIRE, .02, 1), box((0, -1.115, .300), (1.02, .10, .07), TIRE, .02, 1), box((.150, -1.210, .290), (.70, .38, .11), TIRE, .03, 1)]
    parts += exhaust()
    # The crease along the panel, where it turns under. The notch interrupts it.
    parts += [o for o in (laid(skin, FROM_BACK, [(x, .3400) for x in np.linspace(*ends, n)], .0070, PAINT, .0002, crown=.0014) for ends, n in (((-.5850, -.5080), 3), ((-.3860, .5850), 15))) if o]


def exhaust():
    """A round silencer that lies along the car behind the left wheel, with a pale cap, and a pipe that turns outwards through the notch and ends below the bumper's corner."""
    middle, back = Vector((-.3500, -1.3900, .2780)), (0, -1, 0)
    out = [turned([(-.2200, 0), (-.2200, .0560), (-.2100, .0640), (.0000, .0640)], 24, TRIM, middle, back), turned([(-.0040, .0640), (-.0040, .0675), (.0040, .0675), (.0045, .0645), (-.0015, .0610), (-.0010, 0)], 24, STEEL, middle, back)]
    path = [Vector(p) for p in ((-.3750, -1.3850, .2620), (-.3780, -1.4250, .2610), (-.3880, -1.4520, .2620), (-.4140, -1.4730, .2670), (-.4870, -1.5160, .2830), (-.5450, -1.5490, .2880), (-.6050, -1.5830, .2810))]
    look = (path[-1] - path[-2]).normalized()
    # The open end: one looks 3 cm into it.
    mouth = lathe([(-.0330, 0), (-.0330, .0220), (0, .0220), (0, .0198), (-.0290, .0190), (-.0290, 0)], 14, lambda i: STEEL if i < 3 else TIRE)
    solid_normals(mouth)
    mouth.data.transform(Matrix.Translation(path[-1]) @ look.to_track_quat("X", "Z").to_matrix().to_4x4())
    finish(mouth, 40)
    pipe = [badges.marked(1)(tube)(smooth_line(path[:-1] + [path[-1] - look * .0320], 3), .0220, STEEL, 14), badges.marked(1)(lambda: mouth)()]
    return out + pipe + [box((-.3580, -1.3990, .3420), (.0180, .0040, .0560), STEEL)]


def interior(parts):
    cabin(parts, SEAT_AT, [math.pi * 3 / 2, math.pi * 7 / 6, math.pi * 11 / 6], .235, .895, .610, shelf=(-1.150, .880, .34), pleats=6)
    CAR.beside_wheels(parts)
    parts += looking_glass(.130, 1.225, (0, 1.318))


def wheel():
    """The silver steel wheel of the ZS: six broad windows between raised arms, and a chrome cap over the hub."""
    t, n = .0725, 36
    tire = [(.0600, .176), (t, .205), (t, .238), (.0660, .257), (.0480, .2760), (.0300, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[:0:-1]] + [(.003 - tire[0][0], tire[0][1] - .006)])], 28)]
    parts.append(spin([(.0560, 0, None), (.0560, .0120, RIM), (.0440, .0220, CHROME), (.0390, .0520, CHROME), (.0320, .0700, CHROME), (.0250, .0765, CHROME)], 18))
    # The disc: a raised ring around the cap, whose arms reach out between the windows to the rim.
    rs = (.0755, .0840, .1040, .1090, .1400, .1450)
    verts, faces, mats = [], [], []
    for i in range(n):
        a, k = math.tau * i / n, i % 6
        arm = 1 if k == 0 else .85 if k in (1, 5) else 0      # the arms lie at every sixth column, the windows between
        for r, base, more in zip(rs, (.0230, .0335, .0200, .0170, .0130, .0130), (0, 0, .0110, .0130, .0070, 0)):
            verts.append((base + more * arm, r * math.cos(a), r * math.sin(a)))
    m = len(rs)
    for i in range(n):
        j = (i + 1) % n
        for q in range(m - 1):
            faces.append((i * m + q, i * m + q + 1, j * m + q + 1, j * m + q))
            mats.append(TIRE if q == 3 and i % 6 in (1, 2, 3, 4) else STEEL)
    parts.append(mesh(verts, faces, mats))
    parts.append(spin([(.0130, .1450, None), (.0110, .1500, STEEL), (.0420, .1570, STEEL), (.0500, .1650, STEEL), (.0640, .1715, STEEL), (.0660, .1785, STEEL), (-.0560, .1780, TRIM), (-.0560, 0, TRIM)], 28))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


# --- From afar -------------------------------------------------------------------------------

def traffic(level):
    far = level == "far"
    stations = [REAR, -1.50, -1.40, -1.24, -1.085, -.98, -.10, .90, 1.25, 1.45, 1.58, 1.63, FRONT] if far else [REAR, -1.46, -1.12, -.98, .90, 1.45, 1.61, FRONT]
    parts, hull = CAR.light(level, stations)
    # The panel below the rear bumper leans so much that it counts as underside.
    for p in hull.data.polygons:
        if p.center.y < -1.40 and -.95 < p.normal.z < -.6 and p.center.z < .37:
            p.material_index = 0
    right = []
    if far:
        right += [decal(hull, SIDE_R, [PANEL[i] for i in (0, 1, 3, 5, 9, 11)], SATIN, .005), decal(hull, SIDE_R, [(.500, .893), (-1.085, .889), (-1.085, .901), (.500, .905)], RIM, .008)]
    right += [decal(hull, FROM_FRONT, [(.319, .551), (.635, .551), (.630, .703), (.320, .696)], LAMP, .010), decal(hull, FROM_BACK, box_of(.352, .679, .520, .600), TAIL, .010), decal(hull, FROM_BACK, box_of(.569, .679, .602, .675), AMBER, .010),
              decal(hull, FROM_BACK, box_of(.472, .567, .602, .675), REFLECTOR, .010), decal(hull, FROM_BACK, box_of(.352, .470, .602, .675), TAIL, .010)]
    parts += both(right)
    parts.append(decal(hull, FROM_FRONT, box_of(-.648, .648, .540, .712), TIRE, .005))
    if far:
        parts += [decal(hull, FROM_FRONT, box_of(-.300, .300, z - .004, z + .004), RIM, .009) for z in (.678, .640, .600, .559)]
        parts.append(box((-.815, .455, .950), (.130, .040, .085), CHROME))
    return [o for o in parts if o] + [bumper(True, level), bumper(False, level), box((0, 1.710, .388), (.51, .012, .100), TRIM), box((0, REAR - .006, .5885), (.51, .012, .105), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    parts += both(sides(skin)) + mirror(skin) + filler(skin) + lid(skin, skin)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts, skin)
    interior(parts)
    inside = sum(p.area for o in parts for p in o.data.polygons if o.data.materials[p.material_index].name == mat(CABIN).name)
    print("CABIN", round(inside, 2))
    return done(parts, panes, wheel())


def bright(p):
    """The bumpers' ends leave no dark blots on the flanks."""
    if abs(p.x) > .64 and p.z > .51 and (p.y > 1.42 or p.y < -1.36):
        return .70
    if abs(p.x) > .62 and p.z > .70:
        return .42
    return 0


if __name__ == "__main__":
    run(Spec("peugeot104", AXLE, RADIUS, .145, TRACK, .179, lambda p: True, lift=.014, far_only=traffic, disc=STEEL, far_glass=False, bright=bright), build)
