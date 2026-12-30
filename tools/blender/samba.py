"""Talbot Samba GLS of 1983, the three-door hatchback with 72 hp. Run as in carkit.py.

Measured in twelve photos of three cars at once. What makes the shape: a short, square body with a hatch that falls away flat from the roof to a tail
without a lip, a V-shaped groove pressed along the flank just below the handles, a shoulder under the windows that runs on as a small step over the
front wings, black window frames, a dark grille with four broad slats between rectangular lamps, and deep black bumpers that wrap around both ends.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, RADIUS = 1.170, .280
SEAT_AT = (.325, -.140, .430)
FRONT, REAR = 1.720, -1.617
PLATE_TEXT = "417 DWB 75"
BOW_F, BOW_B = .061, .055   # how far the ends bend back, times the square of the distance from the middle

# Along the middle of the car: the hatch, the roof, the screen and the bonnet.
CENTRE = Curve((REAR, .700), (-1.613, .712), (-1.604, .730), (-1.588, .756), (-1.521, .840), (-1.442, .930), (-1.317, 1.073), (-1.178, 1.240), (-1.125, 1.302), (-1.100, 1.322), (-1.070, 1.337), (-1.020, 1.348), (-.967, 1.353), (-.816, 1.360),
               (-.546, 1.366), (-.365, 1.366), (-.200, 1.365), (-.034, 1.361), (.131, 1.350), (.215, 1.341), (.260, 1.332), (.305, 1.315),
               (.858, .934), (.950, .927), (1.050, .918), (1.190, .898), (1.335, .871), (1.451, .844), (1.562, .811), (1.614, .787), (1.664, .757), (1.686, .738), (1.697, .726))
CROWN = Curve((-1.60, 0), (-1.45, .012), (-1.22, .050), (-1.10, .080), (-1.0, .088), (.36, .088))   # how much lower the roof is towards the sides, times x squared
FOLD = Curve((-1.24, 0), (-1.10, .008), (-1.0, .012), (.36, .012))

WIDTH = Curve((-1.70, .690), (-1.575, .697), (-1.50, .712), (-1.38, .731), (-1.10, .747), (-.90, .755), (-.45, .763), (0, .766), (.66, .765), (.90, .763), (1.0, .760), (1.2, .749), (1.35, .735), (1.466, .7205), (1.55, .704), (1.64, .681), (1.70, .665))
INWARD = Curve((.77, 0), (.80, .008), (.839, .025), (.868, .0405), (.888, .051), (.939, .073), (1.003, .093), (1.081, .120), (1.162, .149), (1.224, .173), (1.30, .200), (1.40, .236))   # how far the flank leans in, by the height
# The groove along the flank: its upper edge, its bottom and its lower edge.
GROOVE = (Curve((-1.467, .799), (-1.185, .799), (-.846, .794), (-.45, .786), (.118, .775), (.615, .767), (.898, .762), (1.255, .755), (1.605, .745)),
          Curve((-1.469, .764), (-1.267, .761), (-.929, .757), (-.45, .747), (.118, .741), (.616, .733), (1.61, .719)),
          Curve((-1.499, .742), (-1.352, .741), (-.929, .736), (-.45, .729), (.118, .723), (.617, .714), (1.608, .701)))
# The joint between bonnet and wing. Beyond it the wing is flat for 4 cm and then drops in a small step (STEP: how much of it there is).
JOINT_X = Curve((.650, .651), (.78, .650), (.89, .648), (1.05, .647), (1.19, .645), (1.33, .645), (1.441, .643), (1.541, .637), (1.59, .630), (1.64, .628), (1.70, .622))
JOINT_Z = Curve((.650, .894), (.78, .890), (.89, .881), (1.05, .869), (1.19, .855), (1.33, .839), (1.441, .821), (1.541, .798), (1.59, .781), (1.64, .755), (1.662, .738), (1.685, .718))
STEP = Curve((.680, 0), (.780, 1), (.80, 1), (1.0, .75), (1.2, .50), (1.35, .25), (1.45, 0), (1.80, 0))
BOTTOM = Curve((-1.62, .372), (-1.45, .366), (-1.36, .330), (-.863, .306), (.836, .285), (1.40, .300), (1.50, .335), (1.72, .345))
SILL = Curve((-1.62, .410), (-1.45, .400), (-1.30, .362), (-.863, .351), (.836, .320), (1.40, .345), (1.50, .372), (1.72, .385))   # the crease above the sill
LEAN_F = Curve((.300, .060), (.400, .022), (.480, .004), (.521, 0), (.620, .015), (.727, .0312), (.760, .036))
LEAN_B = Curve((.360, .045), (.430, .015), (.500, 0), (.700, 0))


def ahead(s):
    return smooth(1.30, FRONT, s)


def behind(s):
    return smooth(-1.02, -1.36, s)


def middle(s):
    """Where the station s lies along the car in its middle, at the height of the bonnet's edge."""
    return s - .0305 * smooth(1.60, FRONT, s)


def true(s):
    """Where the flank of a station lies: both ends bend towards the middle."""
    return s - BOW_F * .46 * ahead(s) - .022 * smooth(1.60, FRONT, s) + BOW_B * .47 * behind(s)


def upper(s):
    """The same just below the windows, where the stations beside the windscreen are bent."""
    return true(s) - SCREEN.swept(.69, s)


def turn(s):
    """The flank turns around the corners of nose and tail: how much narrower the last stations are."""
    t, q = min(max((s - FRONT + .030) / .030, 0), 1), min(max((REAR + .016 - s) / .016, 0), 1)
    return .012 * (1 - math.sqrt(1 - t * t)) + .003 * (1 - math.sqrt(1 - q * q))


def w(inward, ends=0.0):
    """ends: how much further in the flank runs below the bumpers."""
    return lambda s: WIDTH(true(s)) - turn(s) - (inward(s) if callable(inward) else inward) - ends * (smooth(-1.42, -1.52, true(s)) + smooth(1.46, 1.56, true(s)))


def low(s):
    return BOTTOM(true(s))


def high(d, z):
    return lambda s: max(low(s) + d, z(true(s)) if callable(z) else z)


def cap_(s):
    """Nothing on the flank rises above the hatch where that comes down to the tail."""
    return CENTRE(s) if s < -1.2 else 9


def groove(k):
    """The heights keep their order over the nose and below the falling hatch."""
    def z(s):
        v = min(GROOVE[0](true(s)), foot(s)[1] - .010)
        if k > 0:
            v = min(GROOVE[1](true(s)), v - .014)
        if k > 1:
            v = min(GROOVE[2](true(s)), v - .012)
        return v
    return z


def depth(s):
    """The groove ends short of the tail lamps with a slanted wall."""
    return .0135 * min(max((true(s) + 1.487) / .0195, 0), 1)


def on_wing(s):
    return smooth(.66, .80, upper(s))


def crest(s):
    """(x, z) of the shoulder under the windows, which runs on as the edge of the wing."""
    y, k = upper(s) if s < 1.2 else true(s), on_wing(s)
    z = min(.888, cap_(s) - .012)
    a = Vector((WIDTH(true(s)) - turn(s) - INWARD(z), z))
    return a if not k else a.lerp(Vector((JOINT_X(y) + .038 - turn(s), JOINT_Z(y) - .008)), k)


def foot(s):
    """(x, z) of the foot of the small step below it."""
    y, k = upper(s) if s < 1.2 else true(s), on_wing(s)
    z = min(.868, cap_(s) - .024)
    a = Vector((WIDTH(true(s)) - turn(s) - INWARD(z), z))
    c, e = crest(s), STEP(y)
    return a if not k else a.lerp(Vector((c.x + .005 + .002 * e, c.y - .004 - .016 * e)), k)


def share(t, d):
    """A point of the soft roll between groove and shoulder: at the share t of the way up, and d of the way in."""
    return Line(lambda s: groove(0)(s) * (1 - t) + foot(s).y * t, lambda s: w(0)(s) * (1 - d) + foot(s).x * d, 1, fine=t != .50)


def up(z, n=2, fine=False):
    """The sides of the cabin lean in from the shoulder."""
    def x(s):
        k, c = on_wing(s), crest(s)
        return (WIDTH(true(s)) - turn(s) - INWARD(z)) * (1 - k) + (c.x - .25 * (z - c.y)) * k
    return Line(lambda s: z, x, n, fine=fine)


LINES = [Line(low, w(.066, .060), 1), Line(lambda s: low(s) + .012, w(.057, .058), 1, fine=True), Line(high(.026, SILL), w(.0355, .052), 2, True), Line(high(.050, .420), w(.015, .034), 2), Line(high(.080, .500), w(.004), 2),
         Line(high(.110, .600), w(0), 3), Line(groove(2), w(0), 1, True, True), Line(groove(1), w(depth), 1, True, True), Line(groove(0), w(0), 1, True), share(.25, .18), share(.50, .42), share(.75, .69),
         Line(lambda s: foot(s).y, lambda s: foot(s).x, 1, True), Line(lambda s: crest(s).y, lambda s: crest(s).x, 1, True), up(.939, 1), up(1.003, 2, True), up(1.081), up(1.162, 1, True), up(1.224, 1), up(1.30, 1), up(1.40, 1)]

SCREEN = Windscreen((.515, .250, 1.290, .055, .026), (.634, .640, .922, .135, .036), (.655, .790, .892, .068, .042), ((.686, .945), (.560, 1.280)), .030, (.045, .050), tight=.014, reach=1.05)


def top(x, s):
    a = abs(x)
    if s > .6:   # the bonnet falls away towards its joints, and the wing beside it lies flat
        c, y = CENTRE(middle(s)), middle(s) - BOW_F * .40 * ahead(s)
        jx, jz = JOINT_X(y), JOINT_Z(y)
        return c - (c - jz) * (a / jx) ** 2.2 if a < jx else jz - .008 * min((a - jx) / .038, 1.3)
    a = min(a, .58)
    return CENTRE(s) - CROWN(s) * a * a - FOLD(s) * (a / .50) ** 8


def corner(s):
    return .045 - .017 * smooth(-1.02, -1.16, s) - .012 * smooth(-1.42, -1.60, s) - .038 * smooth(.60, .90, s)


def warp(x, y, z):
    return x, y - ahead(y) * BOW_F * x * x - smooth(1.60, FRONT, y) * LEAN_F(z) + behind(y) * BOW_B * x * x + smooth(-1.50, REAR, y) * LEAN_B(z), z


STATIONS = [*np.linspace(REAR, -1.588, 5), -1.572, -1.553, -1.533, -1.513, -1.493, -1.462, *np.linspace(-1.425, -1.205, 6), *np.linspace(-1.178, -1.020, 10), -.985, *np.linspace(-.900, .060, 9), .135, .200,
            *np.linspace(.93, 1.44, 9), *np.linspace(1.485, FRONT - .040, 9), *np.linspace(FRONT - .031, FRONT, 5)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .025, .055, .10, .16, .25, .36, .48, .62, .80, 1], warp, .018, .008, screen=SCREEN)
COACH.valley = "flat"

ARCH_F = smooth_line([(1.487, .235), (1.485, .276), (1.475, .367), (1.464, .416), (1.444, .479), (1.420, .525), (1.391, .559), (1.345, .593), (1.293, .611), (1.234, .620), (1.155, .622), (1.083, .617), (1.026, .598), (.978, .567), (.937, .525),
                      (.904, .477), (.879, .423), (.860, .367), (.846, .319), (.826, .284), (.812, .235)], 2)
ARCH_B = smooth_line([(-.850, .235), (-.866, .325), (-.877, .394), (-.902, .459), (-.937, .505), (-.979, .536), (-1.037, .556), (-1.105, .564), (-1.191, .566), (-1.259, .559), (-1.312, .543), (-1.347, .522), (-1.379, .491), (-1.400, .453),
                      (-1.418, .406), (-1.424, .376), (-1.425, .300), (-1.425, .235)], 2)
DOOR_GLASS = [(.420, .913, .014), (.413, 1.041, .010), (.333, 1.122, .2), (.250, 1.201, .06), (.186, 1.250, .05), (.103, 1.266, .06), (-.242, 1.273, .2), (-.473, 1.276, .012), (-.412, .914, .014), (0, .913, .2)]
QUARTER_GLASS = [(-.472, .927, .014), (-.531, 1.269, .012), (-.760, 1.264, .2), (-.990, 1.257, .038), (-1.044, 1.100, .2), (-1.088, .990, .030), (-1.058, .953, .034), (-.775, .940, .2)]
BACKLIGHT = mirror_x([(0, 1.271, .5), (.250, 1.267, .3), (.476, 1.250, .045), (.571, .914, .050), (.260, .914, .3), (0, .914, .5)])
# The black frames around the side windows, and the dark band below the rear window. They are painted on the pressing.
FRAMES = [(.577, .885), (.509, .951), (.439, 1.020), (.369, 1.089), (.298, 1.160), (.248, 1.208), (.204, 1.243), (.168, 1.264), (.118, 1.279), (.046, 1.286), (-.099, 1.293), (-.243, 1.297), (-.524, 1.297), (-.795, 1.292), (-.970, 1.286),
          (-.991, 1.281), (-1.008, 1.269), (-1.042, 1.193), (-1.078, 1.091), (-1.107, 1.016), (-1.113, .999), (-1.106, .978), (-1.089, .954), (-1.070, .937), (-1.048, .930), (-.859, .919), (-.687, .909), (-.438, .896), (.118, .8895)]
BAND = [(-.627, .847), (.627, .847), (.603, .914), (.574, .935), (-.574, .935), (-.603, .914)]


def wider(path, d=.012):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the flare."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


CAR = Family(COACH, (wider(ARCH_F), wider(ARCH_B)), [DOOR_GLASS, QUARTER_GLASS], SCREEN.outline(), BACKLIGHT, (-1.40, .60, .235, (-.78, .550)), .43, None, (.010, .030, .030), (None, None), .012, .03, lips=(None, None), rubber=(TIRE, TIRE))

FRONT_DOOR = [(.598, .876), (.606, .868), (.624, .826), (.640, .780), (.652, .710), (.660, .617), (.660, .529), (.656, .439), (.646, .327)]
REAR_DOOR = [(-.434, .896), (-.449, .878), (-.457, .842), (-.460, .803), (-.459, .754), (-.457, .684), (-.448, .614), (-.434, .534), (-.419, .471), (-.401, .342)]
HATCH = [(.521, 1.240), (.579, 1.071), (.632, .927), (.663, .837), (.682, .754), (.6845, .709), (.6845, .692)]   # seen from behind
RECESS = [(0, .6835), (.350, .6835), (.348, .671), (.330, .622), (.317, .563), (.303, .528), (.296, .490), (0, .490)]   # between the tail lamps


def nose(u, v, d):
    """A point on the face, d ahead of it."""
    return Vector((u, FRONT - BOW_F * u * u - LEAN_F(v) + d, v))


def tail(u, v, d):
    """A point on the rear panel, d behind it."""
    return Vector((u, REAR + BOW_B * u * u + LEAN_B(v) - d, v))


def flare(skin, path):
    """The rolled edge of a wheel arch: broad at the top, narrow at its feet."""
    rows, pts, high_ = [], resample(path, .048, False), max(p[1] for p in path)
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        k = smooth(.30, high_ - .03, p[1])
        broad = .62 + .38 * k
        row = []
        for u, h in ((0, -.050), (0, .0095), (.0025, .0150), (.008, .0170), (.020, .0145), (.034, .0080), (.045, .0025), (.056, -.0008)):
            hit = SIDE_R.shoot(skin, p + out * max(u * broad, .014))
            if hit:
                back = min(u * broad - .014, 0)
                row.append(hit[0] + Vector((h * (.45 + .55 * k) if h > 0 else h, out.x * back, out.y * back)))
        if len(row) == 8:
            rows.append(row)
    o = sheet(rows, PAINT, SIDE_R.d)
    finish(o, 45)
    return o


def crisp(hull):
    """The groove has sharp edges, but its walls lie so flat that they would be shaded as one soft hollow. Each wall gets the light of its own faces only, and so does
    the flank beside it."""
    me = hull.data
    normals = [Vector(n.vector) for n in me.corner_normals]

    def wall(p):
        """0 beside the groove, 1 its upper wall, 2 the lower one, 3 the slanted end."""
        c = p.center
        if abs(c.x) < .60 or not .690 < c.z < .800 or c.y < -1.499 or p.material_index != 0:
            return 0
        top_, mid, low_ = (g(c.y) for g in GROOVE)
        if c.y < -1.4675:
            return 3 if abs(c.x) < WIDTH(c.y) - .0012 else 0
        return 0 if c.z > top_ or c.z < low_ else 1 if c.z > mid else 2
    kind = [wall(p) for p in me.polygons]
    near = {v for p, k in zip(me.polygons, kind) if k for v in p.vertices}
    around = {}
    for p, k in zip(me.polygons, kind):
        for v in p.vertices:
            if v in near:
                around.setdefault((v, k), []).append(p)
    for p, k in zip(me.polygons, kind):
        for li, v in zip(p.loop_indices, p.vertices):
            if v in near:
                normals[li] = sum((q.normal * q.area for q in around[v, k] if q.normal.dot(p.normal) > .85), Vector()).normalized()
    me.normals_split_custom_set([tuple(n) for n in normals])


def shell(parts, panes):
    def more(skin):
        return [pocket(skin, FROM_FRONT, mirror_x([(0, .7035), (.5785, .7035), (.5785, .5390), (.3550, .5390), (.3530, .5315), (0, .5315)]), .075, TIRE, .05, lift=.03),
                pocket(skin, FROM_BACK, mirror_x(RECESS), .050, PAINT, .05, lift=.03, draft=.004)]

    def paint(hull):
        for f in (SIDE_R, SIDE_L):
            painted(hull, f, FRAMES, TRIM)
        painted(hull, FROM_BACK, BAND, TIRE)
    # What lies in the shade of the bumpers, under the strip along the bonnet's edge, under the signals and the tail lamps.
    dark = [(TIRE, lambda c, n, z: c.y > 1.54 and c.z < .512 or c.y < -1.47 and c.z < .505 or c.y > 1.640 and .530 < c.z < .7265 and (n.y > .5 or c.y > 1.645 and abs(c.x) > .655) or c.y < -1.560 and c.z < .688 and .345 < abs(c.x) < .684 and n.y < -.9)]
    skin = CAR.shell(parts, panes, more, dark, paint)
    crisp(parts[0])
    parts += both([flare(skin, [p for p in a if p[1] > .290]) for a in (ARCH_F, ARCH_B)])
    return skin


def loft(loops, material, look):
    """A surface through closed loops with equally many points, facing against `look`."""
    return sheet([line + line[:1] for line in loops], material, look)


def block(point, outline, material, d0, d1, edge=0.0, back=None):
    """A solid on a panel given by point(u, v, d); `edge`: a chamfer around its face. back: the outline at its foot, if its sides are not upright."""
    ring = [Vector(p[:2]) for p in outline]
    small = [Vector(p) for p in badges.grown(ring, -edge)] if edge else ring
    foot_ = [Vector(p[:2]) for p in back] if back else ring
    n = len(ring)
    pts = [point(p.x, p.y, d) for line, d in (((foot_, d0), (ring, d1 - edge), (small, d1)) if edge else ((foot_, d0), (ring, d1))) for p in line]
    k = len(pts) // n
    fs = [[i + j * n, (i + 1) % n + j * n, (i + 1) % n + (j + 1) * n, i + (j + 1) * n] for j in range(k - 1) for i in range(n)] + [[i + (k - 1) * n for i in range(n)]]
    o = solid(make("block", pts, fs, material))
    finish(o, 25)
    return o


def hollow_frame(point, outer, inner, material, d0, d1):
    """A frame between two outlines with as many points each, standing on a panel."""
    outer, inner = ([Vector(p[:2]) for p in o] for o in (outer, inner))
    o = loft([[point(p.x, p.y, d) for p in line] for line, d in ((outer, d0), (outer, d1 - .002), ([a.lerp(b, .25) for a, b in zip(outer, inner)], d1), ([a.lerp(b, .75) for a, b in zip(outer, inner)], d1), (inner, d1 - .003), (inner, d0))],
             material, point(0, .65, 0) - point(0, .65, .05))
    finish(o, 35)
    return o


def ribbed(point, corners, material, bulge, pitch=.0060, rows=(0, .07, .5, .93, 1), milky=None):
    """A lens over four corners, from the lower left against the clock, with fine upright ribs. milky: the material of every second one in the middle of the glass."""
    a, b, c, d = [Vector(p) for p in corners]
    cols = 2 * max(3, round((b - a).length / pitch))
    grid = []
    for i in range(cols + 1):
        t = i / cols
        row = []
        for s in rows:
            p = a.lerp(b, t).lerp(d.lerp(c, t), s)
            dome = (1 - abs(2 * t - 1) ** 14) * (1 - abs(2 * s - 1) ** 14)
            row.append(point(p.x, p.y, bulge * dome + (.0005 * (i % 2) if 0 < s < 1 else 0)))
        grid.append(row)
    o = sheet(grid, material, point(a.x, a.y, 0) - point(a.x, a.y, .05))
    finish(o, 60)   # (with hard edges between the ribs nothing could be simplified)
    if milky is not None:
        m = len(rows) - 1
        o.data.materials.append(mat(milky))
        for q in o.data.polygons:
            i, k = divmod(q.index, m)
            q.material_index = int(i % 2 == 1 and .10 < i / cols < .90 and 1 < k < m - 2)
    return o


def backing(point, corners, material, d):
    """A plain sheet in the glass of a lamp behind clear ribs: from 16 m on these are gone, and the dark hollow would show."""
    a, b, c, e = [Vector(p) for p in corners]
    return sheet([[point(*a.lerp(b, t).lerp(e.lerp(c, t), v), d) for v in (0, 1)] for t in np.linspace(0, 1, 4)], material, point(a.x, a.y, 0) - point(a.x, a.y, .05))


def signal(z0, z1, lift, inset=0.0):
    """The plan of the lens that turns around the corner beside a headlamp, as rows from its foot to its top."""
    rows = []
    for z in (z0, z0 + .004, (z0 + z1) / 2, z1 - .004, z1):
        d, e = lift - (.004 if z in (z0, z1) else 0), (.7025 - z) * .10
        y = lambda x: nose(x, z, 0).y
        path = [(.5805, y(.5805) - .012), (.5810, y(.581) + d - .002), (.5840, y(.584) + d), (.612, y(.612) + d), (.638, y(.638) + d), (.652, y(.652) + d - .0010), (.6630, y(.663) + d - .0045), (.6710 + d * .5, y(.670) + d - .013),
                (.6750 + d * .7, 1.667 + e), (.6780 + d * .7, 1.655 + e), (.6795 + d * .7, 1.6440 + e), (.6790, 1.6430 + e)]
        rows.append([Vector((a, b, z)) for a, b in path])
    return [list(r) for r in zip(*rows)]


def face(parts):
    """Lamps, grille, signals and the black strip along the edge of the bonnet."""
    right = [hollow_frame(nose, rounded([(.3565, .5395, .008), (.5780, .5395, .008), (.5780, .7030, .008), (.3565, .7030, .008)], .01, 3), rounded([(.3650, .5475, .006), (.5715, .5475, .006), (.5715, .6975, .006), (.3650, .6975, .006)], .01, 3), RIM, -.030, .0045)]
    glass = box_of(.3645, .5720, .5470, .6980)
    right += [ribbed(nose, glass, LAMP, .0025, .0070, (0, .05, .17, .5, .85, .95, 1), HEAD), backing(nose, glass, LAMP, -.0065)]
    lens = sheet(signal(.5365, .7025, .0050), AMBER, (-.5, -1, 0))
    finish(lens, 40)
    # A strip of level ribs beside the headlamp, and a raised field of upright ones.
    right += [lens, ribbed(lambda v, u, d: nose(u, v, d + .0050), [(.5460, .5985), (.5460, .5850), (.6920, .5850), (.6920, .5985)], AMBER, .0008, .0060), ribbed(lambda u, v, d: nose(u, v, d + .0050), box_of(.604, .650, .547, .691), AMBER, .0024, .0052)]
    parts += both(right)
    # Four broad slats, each with a lit edge above and a face that leans back below it, before a black hollow.
    us = np.linspace(-.341, .341, 23)
    for z0, z1 in ((.6795, .7010), (.6320, .6640), (.5870, .6150), (.5450, .5720)):
        rows = [(z1 - .001, -.030), (z1, -.006), (z1 - .003, -.0025), (z0 + .004, -.0060), (z0, -.0095), (z0 + .001, -.030)]
        slat = sheet([[nose(u, z, d) for z, d in rows] for u in us], TRIM, (0, -1, 0))
        finish(slat, 30)
        parts.append(slat)
    parts += both([block(nose, box_of(.3400, .3555, .5400, .7020), TRIM, -.030, -.0020, .002)])
    parts.append(sheet([[nose(u, z, d) for z, d in ((.5330, -.030), (.5330, -.0040), (.5420, -.0040), (.5420, -.030))] for u in us], TRIM, (0, -1, 0)))
    parts += badges.talbot(badges.Place(nose(0, .622, -.0010), (0, 1, .15)), .068, metal=RIM, field=TIRE)
    # The strip turns around the corners as a cap over each signal.
    rows = []
    for u in np.linspace(-.652, .652, 33):
        rows.append([nose(u, z, d) for z, d in ((.7035, -.012), (.7035, .0050), (.7060, .0068), (.7220, .0062), (.7270, .0030), (.7285, -.010))])
    strip_ = sheet(rows, TRIM, (0, -1, 0))
    finish(strip_, 40)
    parts.append(strip_)
    caps = []
    for z, d in ((.7030, -.010), (.7030, .0052), (.7060, .0068), (.7220, .0064), (.7275, .0030), (.7290, -.010)):
        y = lambda x: nose(x, z, 0).y
        caps.append([Vector((a, b, z)) for a, b in ((.6500, y(.650) + d), (.6600, y(.660) + d - .0025), (.6680 + max(d, 0) * .5, y(.668) + d - .010), (.6735 + max(d, 0) * .7, 1.660), (.6785 + max(d, 0) * .8, 1.6480), (.6800 + max(d, 0) * .8, 1.6375), (.6780, 1.6365))])
    o = sheet([list(r) for r in zip(*caps)], TRIM, (-.7, -1, 0))
    finish(o, 40)
    parts += both([o])


# Bumpers: seen from above from the wheel arch to the middle, with the way inwards at each point, and the section (height, how far inside) in the middle and at the ends.
FRONT_BAR = ([(.738, 1.466), (.735, 1.550), (.727, 1.620), (.708, 1.678), (.675, 1.722), (.620, 1.752), (.500, 1.775), (.334, 1.800), (0, 1.815)],
             [(-1, 0), (-1, 0), (-.97, -.25), (-.85, -.53), (-.60, -.80), (-.35, -.94), (-.18, -.98), (-.07, -1), (0, -1)])
REAR_BAR = ([(.750, -1.420), (.748, -1.520), (.730, -1.600), (.700, -1.625), (.650, -1.645), (.580, -1.665), (.400, -1.680), (0, -1.690)],
            [(-1, 0), (-1, .05), (-.80, .60), (-.55, .84), (-.30, .95), (-.15, .99), (-.05, 1), (0, 1)])
FRONT_MID = [(.5260, .120), (.5265, .040), (.5210, .014), (.5100, .003), (.4950, 0), (.4780, .001), (.4695, .0035), (.4560, .0140), (.4300, .0400), (.3450, .0420), (.3050, .0430), (.2830, .0520), (.2830, .120)]
FRONT_END = [(.5260, .085), (.5265, .030), (.5210, .012), (.5100, .003), (.4950, 0), (.4780, .001), (.4695, .0020), (.4570, .0050), (.4140, .0270), (.3510, .0680), (.3140, .0850), (.2770, .0930), (.2770, .130)]
REAR_MID = [(.5270, .110), (.5280, .030), (.5220, .010), (.5120, .002), (.4950, 0), (.4800, .001), (.4730, .003), (.4500, .0120), (.4000, .0200), (.3450, .0300), (.3350, .0450), (.3350, .110)]
REAR_END = [(.5270, .075), (.5280, .025), (.5220, .009), (.5120, .002), (.4950, 0), (.4800, .001), (.4730, .002), (.4450, .0120), (.4320, .0350), (.3980, .0500), (.3590, .0730), (.3450, .110)]
FRONT_CUT = Curve((.276, 1.515), (.365, 1.504), (.462, 1.481), (.533, 1.454))   # where their ends stand beside the arch, by the height
REAR_CUT = Curve((.335, -1.478), (.354, -1.473), (.499, -1.419), (.544, -1.401))


def bumper(front, level=None):
    (half, ways), mid, end = (FRONT_BAR, FRONT_MID, FRONT_END) if front else (REAR_BAR, REAR_MID, REAR_END)
    if level:
        keep = ((0, 2, 4, 6, -1) if level == "far" else (0, 3, -1))
        half, ways = [half[i] for i in keep], [ways[i] for i in keep]
        some = [0, 1, 4, 6, 8, 10, -1] if level == "far" else [0, 4, 8, -1]
        mid, end = [mid[i] for i in some], [end[i] for i in some]
    n = 0 if level else 3
    path = plan(half, n)
    inner = plan([(x + a * INNER, y + b * INNER) for (x, y), (a, b) in zip(half, ways)], n)

    def profile(p, i, m):
        k = smooth(.44, .70, abs(p.x))
        return [(a + (c - a) * k, b + (d - b) * k) for (a, b), (c, d) in zip(mid, end)]
    o = wrap(path, profile, TRIM, inner=inner)
    # The ends run along the edge of the wheel arch.
    cut_, y0, y1 = (FRONT_CUT, 1.466, 1.600) if front else (REAR_CUT, -1.420, -1.560)
    for v in o.data.vertices:
        t = min(max((y1 - v.co.y) / (y1 - y0), 0), 1)
        if t and abs(v.co.x) > .5:
            v.co.y += (cut_(v.co.z) - y0) * t
    finish(o, 32)
    return o


def plate(centre, back):
    """The number plate, white on black. Its characters count as lettering: the version from 16 m on would keep a single one of them."""
    *board, text = number_plate(centre, back, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    return board + badges.marked(2)(lambda: [text])()


def bumpers(parts):
    parts += [bumper(True), bumper(False)]
    # Screws in the rear one.
    for x in (-.58, 0, .58):
        y = -1.690 + .072 * x * x
        parts.append(turned([(-.004, .0125), (.0015, .0120), (.0020, .0085), (-.0015, .0075), (-.0015, 0)], 12, TIRE, (x, y + .0115, .4505), (0, -1, 0)))
    parts += plate(Vector((0, 1.7740, .3880)), False) + plate(Vector((0, -1.5760, .6030)), True)
    parts.append(tube([(-.34, -1.20, .250), (-.385, -1.47, .312), (-.460, -1.580, .320), (-.545, -1.615, .314), (-.608, -1.634, .299)], .0165, STEEL, 9))
    parts.append(turned([(0, .0140), (.002, 0)], 10, CABIN, (-.6092, -1.6345, .2987), (-.94, -.25, -.22)))


def moulding(skin, y0, y1, slant0=0.0, slant1=0.0):
    """One piece of the rubber strip along the flank, with a crease in its lower third. slant: how much further forward its upper corner stands at either end."""
    level = Curve((-.875, .4985), (-.436, .485), (.670, .470), (.860, .4725))
    prof = [(-.0300, -.002), (-.0300, .0050), (-.0270, .0075), (-.0105, .0108), (.0260, .0092), (.0300, .0060), (.0300, -.002)]
    n = max(4, round(abs(y0 - y1) / .08))
    rows = []
    for i in [0, *range(n + 1), n]:
        t = i / n
        row = []
        for dz, d in prof:
            y = (y0 + slant0 * (dz / .06 + .5)) * (1 - t) + (y1 + slant1 * (dz / .06 + .5)) * t
            z = level(y) + dz
            row.append(SIDE_R.shoot(skin, (y, z))[0] + Vector((d if 0 < len(rows) < n + 2 else -.002, 0, 0)))
        rows.append(row)
    o = sheet(rows, TRIM, SIDE_R.d)
    finish(o, 25)
    return o


def handle(skin):
    """A black flap in a black surround, with the lock at its rear end."""
    plate_ = patch("plate", skin, SIDE_R, rounded([(-.203, .7835), (-.400, .7835), (-.400, .8250), (-.203, .8250)], .008, 3), TRIM, .0050, .05)
    edge = ribbon(skin, SIDE_R, rounded([(-.203, .7835), (-.400, .7835), (-.400, .8250), (-.203, .8250)], .008, 3), .0060, TRIM, .0030, True, .03, .003)
    a, n, _ = SIDE_R.shoot(skin, (-.280, .808))
    lean = math.atan2(n.z, n.x)
    out = [plate_, edge, box(a + n * .0095, (.0110, .142, .0270), TRIM, .0040, 2, rot=(0, -lean, 0)), patch("gap", skin, SIDE_R, box_of(-.350, -.212, .7865, .7945), TIRE, .0060, .05)]
    at, nor, _ = SIDE_R.shoot(skin, (-.375, .806))
    return out + [turned([(.002, .0080), (.0085, .0076), (.0095, .0050), (.0085, 0)], 14, RIM, at, nor)]


def sides(skin):
    """Joints, gutter, mouldings and handle, for the right side."""
    # (In steps no shorter than needed: the simplified version hardly gets rid of any piece of such a line.)
    out = [seam(skin, SIDE_R, line, .0055, step=.030, n=4) for line in (FRONT_DOOR, REAR_DOOR)]
    out.append(seam(skin, SIDE_R, [(.646, .327), (.30, .333), (-.10, .3395), (-.401, .342)], .0055, step=.09))
    # The gap around the frame of the door, and between it and the window behind.
    out.append(seam(skin, SIDE_R, [(-.4315, .897), (-.5135, 1.296)], .0070, TIRE, n=0, step=.08))
    out.append(seam(skin, SIDE_R, eaves(COACH, [(y, z + .0005) for y, z in FRAMES[:12]] + [(-.5135, 1.2975)], .010), .0060, TIRE, n=0, step=.035))
    # The gutter: a painted rail from the foot of the pillar over the windows to the rear pillar, with a dark line under its free end.
    rail = eaves(COACH, smooth_line([(.205, 1.268), (.165, 1.287), (.115, 1.2990), (.046, 1.3065), (-.099, 1.3135), (-.243, 1.3175), (-.504, 1.3180), (-.795, 1.3110), (-.970, 1.3020), (-1.075, 1.2905), (-1.139, 1.2810)], 3), .004)
    out.append(ribbon(skin, SIDE_R, rail, .0130, PAINT, .0060, step=.035, crown=.0045))
    out.append(ribbon(skin, SIDE_R, [p - Vector((0, .0085)) for p in rail if p.x < -.90], .0045, TIRE, .0008, step=.04))
    out.append(ribbon(skin, SIDE_R, COACH.post(.0085, .02, .96), .0115, PAINT, .0050, step=.025, crown=.0045))
    out += [moulding(skin, .852, .673, -.024), moulding(skin, .655, -.420), moulding(skin, -.4365, -.868, 0, -.028)]
    return out + handle(skin)


def gap(skin, line, width=.0055, frame=FROM_TOP):
    """A joint across rounded metal: a little proud and in short steps, or it sinks into the facets and looks dashed."""
    return ribbon(skin, frame, line, width, TIRE, .0022, step=.018)


def lid(skin):
    """The bonnet with its joints, the slots before the screen, the wipers."""
    side = smooth_line([(JOINT_X(y), y) for y in (.782, .89, 1.05, 1.19, 1.33, 1.441, 1.541, 1.59, 1.640, 1.664)], 3)
    out = both([gap(skin, side, .0060), gap(skin, [(.782, .8885), (.780, .8715), (.690, .8740), (.600, .8770)], .0050, SIDE_R)])
    out.append(gap(skin, [SCREEN.between(1, x) for x in np.linspace(-.650, .650, 27)]))
    for a, b in ((.177, .336), (-.318, .104)):
        for x in np.linspace(a, b, round((b - a) / .0145) + 1):
            y0, y1 = (SCREEN.between(t, x)[1] for t in (.30, .88))
            out.append(patch("slot", skin, FROM_TOP, [(x - .0044, y0), (x + .0044, y0), (x + .0044, y1), (x - .0044, y1)], TIRE, .0010, .06))
    for x, y in ((.089, .880), (-.306, .862)):
        at, nor, _ = FROM_TOP.shoot(skin, (x, y + .010))
        out.append(turned([(-.002, .009), (.005, .008), (.009, .005), (.010, 0)], 10, TRIM, at, nor))
    p = on(skin, FROM_FRONT)
    for (px, py), (ax, az), blade in (((.140, .836), (.412, 1.005), [(.610, .953), (.540, .980), (.467, .998), (.360, .998), (.249, .986)]), ((-.478, .772), (-.178, 1.018), [(.052, .989), (-.035, 1.007), (-.125, 1.017), (-.240, 1.008), (-.353, .991)])):
        at, nor, _ = FROM_TOP.shoot(skin, (px, py))
        out += [turned([(-.004, .012), (.014, .011), (.019, .007), (.020, 0)], 12, TRIM, at, nor),
                tube([at + nor * .015, p(px + (ax - px) * .20, .958 if px > 0 else .950, .018), p((px + ax) / 2, (.965 + az) / 2, .023), p(ax, az - .003, .019)], .0050, TRIM, 6), tube([p(x, z, .012) for x, z in blade], .0048, TRIM, 5)]
    at, nor, _ = FROM_TOP.shoot(skin, (-.504, 1.627))
    out += badges.shadowed(badges.Place(at + nor * .0008, nor, (0, -1, 0)), "TALBOT", .0235, .130, RIM, bold=.06, slant=.12)
    return out


AMBER_CELL, CLEAR_CELL = box_of(.5715, .6860, .6060, .6840), box_of(.4700, .5695, .6060, .6840)
RED_CELL = [(.3580, .6060), (.4680, .6060), (.4680, .6840), (.3760, .6840), (.3650, .6720)]
LOW_CELL = [(.3370, .5255), (.6860, .5255), (.6860, .6040), (.3575, .6040)]


def rear(parts, skin):
    """Joints of the hatch, lamps, lettering and wiper."""
    parts += both([gap(skin, smooth_line(HATCH, 4), .0060, FROM_BACK)])
    # Its upper edge lies in the roof and turns into the pillar in a round corner.
    parts.append(gap(skin, smooth_line(mirror_x([(.5225, -1.156), (.5135, -1.137), (.499, -1.118), (.478, -1.104), (.450, -1.095), (.400, -1.085), (.300, -1.077), (.150, -1.074), (0, -1.073)]), 3), .0055))
    parts.append(ribbon(skin, FROM_BACK, [(u, .6905) for u in np.linspace(-.6845, .6845, 27)], .0060, TIRE, .0015, step=.04))
    # One moulded lamp per side. Its inner wall reaches back to the floor of the painted hollow between the lamps.
    right = [block(tail, [(.3370, .5255), (.6875, .5255), (.6875, .6845), (.3760, .6845), (.3640, .6720), (.3580, .6050)], RED, -.052, .0040, .0015, [(.3030, .5255), (.6875, .5255), (.6875, .6845), (.3520, .6845), (.3480, .6710), (.3240, .6050)])]
    for line, m in ((AMBER_CELL, AMBER), (CLEAR_CELL, PRESSED), (RED_CELL, TAIL), (LOW_CELL, TAIL)):
        four = line if len(line) == 4 else [line[0], line[1], line[2], (line[4][0], line[3][1])]
        if len(line) == 5:
            right.append(block(tail, line, m, .002, .0075, .0015))
            four = [(.3700, .6100), (.4650, .6100), (.4650, .6810), (.3800, .6810)]
            right.append(ribbed(lambda u, v, d: tail(u, v, d + .0076), four, m, .0010))
        else:
            right.append(ribbed(lambda u, v, d: tail(u, v, d + .0045), badges.grown([Vector(q) for q in four], -.0006), m, .0035))
        if m == PRESSED:
            right.append(backing(tail, badges.grown([Vector(q) for q in four], -.0010), REFLECTOR, .0043))
    right.append(block(tail, box_of(.4830, .5580, .5430, .5850), RED, .004, .0095, .0012))
    parts += both(right)
    p = on(skin, FROM_BACK)
    # Lock of the hatch above the plate.
    parts.append(turned([(-.004, .0150), (.006, .0145), (.010, .0100), (.009, 0)], 14, RIM, tail(0, .673, -.048), (0, -1, 0)))
    # The lettering stands white on the dark band, over a thin line.
    parts.append(ribbon(skin, FROM_BACK, [(x, .8555) for x in np.linspace(-.618, .618, 21)], .0055, PLATE, .0008, step=.07))
    for x, z, text, height, wide_, how in ((-.507, .8715, "TALBOT", .0310, .146, {"bold": .06}), (.3985, .8712, "Samba", .0300, .187, {"bold": .022}), (.548, .8708, "GLS", .0270, .066, {"bold": .015})):
        at, nor, _ = FROM_BACK.shoot(skin, (x, z))
        parts.append(badges.word(badges.Place(at, nor, skin=skin), text, height, PLATE, wide_, 0, .0011, **how))
    at, nor, _ = FROM_BACK.shoot(skin, (-.017, .871))
    parts += [turned([(-.004, .0160), (.012, .0150), (.020, .0110), (.022, 0)], 14, TRIM, at, nor), tube([at + nor * .016, p(.060, .925, .026), p(.210, 1.003, .021)], .0052, TRIM, 6),
              tube([p(x, z, .014) for x, z in ((.170, .990), (.250, 1.003), (.340, 1.015), (.434, 1.023))], .0048, TRIM, 5)]


def filler(skin):
    """The round black cap on the right rear wing."""
    at, nor, _ = SIDE_R.shoot(skin, (-1.382, .642))
    return [turned([(-.004, .0450), (.007, .0445), (.0105, .0410), (.0110, .0300), (.0100, 0)], 26, TRIM, at, nor), box(at + nor * .0125, (.0060, .058, .0130), TRIM, .0025, 1), turned([(.0150, .0080), (.0165, .0070), (.0160, 0)], 10, RIM, at, nor)]


def wheel():
    """A silver steel wheel with eight slots, a raised ring inside them, and a black cap in a dark well."""
    t = .0725
    tire = [(.0600, .178), (.0690, .192), (t, .212), (t, .236), (.0660, .255), (.0560, .268), (.0420, .2765), (.0300, RADIUS), (.0270, .274), (.0210, .274), (.0180, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 28),
             spin([(.0785, 0, None), (.0785, .0330, TRIM), (.0755, .0385, TRIM), (.0560, .0480, TRIM), (.0470, .0590, TRIM), (.0535, .0650, STEEL), (.0620, .0760, STEEL), (.0640, .0860, STEEL), (.0590, .0980, STEEL), (.0440, .1090, STEEL), (.0410, .1135, STEEL)], 24),
             vents(.0410, .1135, .1485, 8, .36, STEEL, .60),
             spin([(.0410, .1485, None), (.0370, .1520, STEEL), (.0390, .1550, STEEL), (.0560, .1590, STEEL), (.0600, .1655, STEEL), (.0655, .1690, STEEL), (.0690, .1755, STEEL), (.0675, .1800, STEEL), (.0600, .1810, STEEL), (-.0550, .1800, TRIM), (-.0550, 0, TRIM)], 24)]
    for o in parts:
        finish(o, 34)
    parts.append(badges.word(badges.Place((.0787, 0, 0), (1, 0, 0)), "TALBOT", .0125, PLATE, .056, 0, .0006, bold=.02, fine=1))
    return join("wheel", parts)


def interior(parts):
    cabin(parts, SEAT_AT, [math.pi * 7 / 6, math.pi * 11 / 6], .275, .895, .615, shelf=(-1.16, .880, .40))
    CAR.beside_wheels(parts)
    parts += looking_glass(.170, 1.215, (0, 1.320))


def mirror(skin):
    """One black mirror, on the driver's door."""
    right = door_mirror((.765, .472, .9385), (.160, .050, .107), TRIM, sides=(1,), bevel=.014)
    foot_ = SIDE_R.shoot(skin, (.470, .840))
    right += [box(foot_[0] + foot_[1] * .007, (.020, .088, .034), TRIM, .007, 2, rot=(0, -math.atan2(foot_[1].z, foot_[1].x), 0)), tube([foot_[0] + Vector((.004, 0, .006)), (.752, .472, .895)], .0150, TRIM, 8)]
    out = mirrored(right)
    for o in right:
        bpy.data.objects.remove(o)
    return out


def traffic(level):
    far = level == "far"
    stations = [REAR, -1.55, -1.40, -1.20, -1.10, -.98, -.10, .97, 1.25, 1.50, 1.64, FRONT] if far else [REAR, -1.50, -1.18, -1.0, .97, 1.45, FRONT]
    parts, hull = CAR.light(level, stations)
    right = []
    if far:
        right.append(decal(hull, SIDE_R, [FRAMES[i] for i in (0, 4, 6, 8, 11, 14, 17, 20, 23, -1)], TRIM, .003))
        right.append(decal(hull, SIDE_R, [(.85, .442), (.84, .502), (-.42, .515), (-.90, .528), (-.87, .469), (-.42, .455)], TRIM, .005))
    right += [decal(hull, FROM_FRONT, box_of(.360, .576, .542, .702), LAMP, .008), decal(hull, FROM_FRONT, box_of(.580, .672, .537, .702), AMBER, .007)]
    right += [decal(hull, FROM_BACK, [(.345, .526), (.686, .526), (.686, .605), (.358, .605)], TAIL, .008), decal(hull, FROM_BACK, box_of(.571, .686, .605, .684), AMBER, .008), decal(hull, FROM_BACK, box_of(.469, .571, .605, .684), REFLECTOR, .008),
              decal(hull, FROM_BACK, [(.358, .605), (.469, .605), (.469, .684), (.372, .684)], TAIL, .008)]
    parts += both(right)
    parts += [decal(hull, FROM_FRONT, box_of(-.357, .357, .532, .704), TIRE, .004), decal(hull, FROM_FRONT, box_of(-.665, .665, .704, .728), TRIM, .005), decal(hull, FROM_BACK, BAND, TIRE, .003), decal(hull, FROM_BACK, box_of(-.24, .24, .552, .652), TRIM, .004)]
    if far:
        parts += [decal(hull, FROM_FRONT, box_of(-.340, .340, a, b), TRIM, .007) for a, b in ((.633, .663), (.588, .614))]
        parts.append(box((-.765, .472, .9385), (.150, .045, .100), TRIM))
    return [o for o in parts if o] + [bumper(True, level), bumper(False, level), box((0, 1.776, .388), (.47, .012, .100), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    parts += both(sides(skin)) + filler(skin) + lid(skin)
    face(parts)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += mirror(skin)
    # The aerial lies back almost flat over the roof.
    parts += [turned([(-.010, .0125), (.004, .0115), (.010, .0070), (.011, 0)], 10, RIM, (0, .246, 1.346), (0, -.35, 1)), tube([(0, .246, 1.350), (0, .228, 1.361), (0, -.560, 1.567)], .0024, TRIM, 5)]
    inside = sum(p.area for o in parts for p in o.data.polygons if o.data.materials[p.material_index].name == mat(CABIN).name)
    print("CABIN", round(inside, 2))
    return done(parts, panes, wheel())


def bright(p):
    """The hollow between the tail lamps is painted, and the bumpers' ends leave no dark blots on the flanks."""
    if p.y < -1.52 and .53 < p.z < .69 and abs(p.x) < .36:
        return .55
    if abs(p.x) > .66 and p.z > .52 and (p.y > 1.46 or p.y < -1.40):
        return .75
    if abs(p.x) > .64 and p.z > .72:
        return .42
    return 0


if __name__ == "__main__":
    run(Spec("samba", AXLE, RADIUS, .145, (.646, .621), .180, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False, bright=bright), build)
