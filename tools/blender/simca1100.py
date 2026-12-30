"""Simca 1100 GLS, the five-door hatchback of the late 1970s. Run as in carkit.py.

Measured in nine photos of seven cars at once. What makes the shape: a long cabin with three side windows' worth of glass in two doors, a broad rear
pillar with a slanted outlet for the air, a tail that falls away in one sweep from the roof to a lip with a bright moulding, flanks that roll in
softly below the windows, and round lamps that bite into the front edge of the bonnet, with a grille of thin bright bars between and below them.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, RADIUS = 1.260, .283
SEAT_AT = (.335, -.120, .455)
FRONT, REAR = 1.829, -1.966
PLATE_TEXT = "7043 SJ 75"
BOW_F, BOW_B = .155, .090   # how far the ends bend back, times the square of the distance from the middle

# Along the middle of the car: the hatch, the roof, the screen and the bonnet.
CENTRE = Curve((REAR, .754), (-1.961, .768), (-1.950, .784), (-1.930, .810), (-1.900, .842), (-1.853, .884), (-1.785, .934), (-1.727, .972), (-1.668, 1.008), (-1.581, 1.071), (-1.493, 1.139), (-1.376, 1.232), (-1.298, 1.291), (-1.240, 1.335),
               (-1.191, 1.380), (-1.150, 1.412), (-1.113, 1.430), (-1.060, 1.442), (-.960, 1.450), (-.739, 1.456), (-.462, 1.458), (-.183, 1.455), (.096, 1.448), (.266, 1.434), (.345, 1.420), (.420, 1.396),
               (.760, .985), (.900, .949), (1.060, .932), (1.190, .917), (1.320, .902), (1.520, .881), (1.670, .861), (1.760, .845), (1.800, .834), (FRONT, .820))
# How much lower the skin is towards the sides: evenly (times x squared), and in a fold beside the joint of the hatch or the gutter.
CROWN = Curve((-1.966, .030), (-1.925, .033), (-1.855, .044), (-1.775, .082), (-1.680, .118), (-1.600, .195), (-1.550, .208), (-1.404, .205), (-1.260, .190), (-1.170, .130), (-1.080, .095), (-.80, .085), (.10, .085), (.36, .075))
FOLD = Curve((-1.966, .010), (-1.775, .012), (-1.680, .014), (-1.586, .020), (-1.550, .026), (-1.495, .046), (-1.404, .048), (-1.250, .064), (-1.129, .068), (-1.000, .052), (-.47, .046), (.36, .046))

WIDTH = Curve((-2.0, .686), (-1.92, .698), (-1.80, .717), (-1.60, .736), (-1.40, .750), (-1.03, .764), (-.60, .777), (-.20, .783), (.30, .787), (.71, .787), (.94, .784), (1.30, .779), (1.60, .771), (1.78, .764))
STEP = Curve((-1.97, .753), (-1.488, .747), (-1.03, .741), (-.20, .735), (.712, .721), (1.425, .707), (1.747, .694), (1.83, .691))   # the moulding
BELT = Curve((-1.97, .762), (-1.90, .784), (-1.835, .838), (-1.763, .880), (-1.675, .926), (-1.60, .946), (-1.545, .960), (-1.48, .966), (-1.10, .965), (-.756, .962), (-.21, .956), (.25, .950), (.47, .945), (.674, .925), (.75, .923), (.85, .914),
             (.957, .905), (1.117, .895), (1.332, .887), (1.515, .879), (1.65, .866), (1.70, .855), (1.73, .840), (1.76, .818))   # below the windows, and on as the crest of the wings
SHOULDER = Curve((-1.95, .640), (-1.80, .645), (-1.50, .645), (-1.10, .663), (-.21, .682), (.30, .693), (.67, .706), (.80, .702), (1.0, .698), (1.5, .695), (1.78, .690))
WIDE = Curve((-1.95, .643), (-1.60, .642), (-1.40, .642), (-1.20, .650), (-1.0, .661), (-.20, .675), (.50, .686), (.67, .698), (.80, .694), (1.78, .682))
BOTTOM = Curve((-1.97, .430), (-1.88, .428), (-1.763, .407), (-1.658, .384), (-1.60, .350), (-.95, .292), (.90, .288), (1.55, .330), (1.62, .352), (1.80, .356))
STRIP = Curve((-1.30, .372), (-.904, .360), (-.377, .346), (.254, .331), (.856, .321), (1.30, .315))   # the bright strip above the black sill
LEAN_F = Curve((.350, .104), (.397, .088), (.450, .060), (.500, .036), (.540, .032), (.570, .025), (.628, .014), (.690, .004), (.724, 0), (.770, .001), (.800, .004))
LEAN_B = Curve((.420, .066), (.450, .050), (.500, .036), (.560, .030), (.715, .027), (.728, .016), (.742, .002), (.750, 0))


def behind(s):
    return smooth(-1.55, REAR, s)


def true(s):
    """Where the flank of a station lies along the car: both ends bend towards the middle."""
    return s - BOW_F * .52 * smooth(1.30, FRONT, s) + BOW_B * .44 * behind(s)


def turn(s, soft=0.0):
    """The flank turns around the corners of nose and tail: how much narrower the last stations are. soft: how much softer the corner of the tail is, above the lamps."""
    t = min(max((s - FRONT + .040) / .040, 0), 1)
    a, r = .020 + .040 * soft, .022 + .048 * soft
    q = min(max((REAR + r - s) / r, 0), 1)
    return .022 * (1 - math.sqrt(1 - t * t)) + a * (1 - math.sqrt(1 - q * q))


def w(inward, ends=0.0, soft=0.0):
    """ends: how much further in the flank runs below the bumpers."""
    return lambda s: WIDTH(true(s)) - turn(s, soft) - inward - ends * (smooth(-1.60, -1.92, true(s)) + .5 * smooth(1.60, 1.76, true(s)))


def share(t, d, n=1):
    """A point of the soft roll above the moulding: at the share t of the way up to the edge below the windows, and d of the way in."""
    return Line(lambda s: STEP(true(s)) * (1 - t) + BELT(true(s)) * t, lambda s: w(0, soft=t)(s) * (1 - d) + (SHOULDER(true(s)) - turn(s, 1)) * d, n)


def up(z, inward):
    """The sides of the cabin lean in from the edge below the windows."""
    return Line(lambda s: z, lambda s: WIDE(true(s)) - turn(s, 1) - inward, 2)


def low(s):
    return BOTTOM(true(s))


def high(d, z):
    return lambda s: max(low(s) + d, z(true(s)) if callable(z) else z)


LINES = [Line(low, w(.072, .055), 1), Line(lambda s: low(s) + .012, w(.058, .050), 1, fine=True), Line(high(.030, STRIP), w(.045, .040), 1), Line(high(.055, .385), w(.027, .030), 2), Line(high(.080, .470), w(.015, .014), 2),
         Line(high(.150, .600), w(.0035), 2), Line(lambda s: STEP(true(s)) - .040, w(.0004), 1, fine=True), Line(lambda s: STEP(true(s)) - .012, w(0), 1, fine=True), Line(lambda s: STEP(true(s)), w(0), 1),
         share(.24, .050), share(.46, .150), share(.64, .295), share(.79, .490), share(.91, .735), Line(lambda s: BELT(true(s)), lambda s: SHOULDER(true(s)) - turn(s, 1), 1, True),
         Line(lambda s: BELT(true(s)) + .012, lambda s: WIDE(true(s)) - turn(s, 1), 1), up(1.05, .013), up(1.16, .035), up(1.27, .059), up(1.36, .078), up(1.46, .104)]

SCREEN = Windscreen((.553, .345, 1.374, .076, .012), (.677, .700, .962, .080, .014), (.675, .865, .912, .115, .030), ((.697, .935), (.604, 1.360)), .030, (.060, .070), tight=.014, reach=1.05)


def top(x, s):
    a = min(abs(x), .80)
    if s > .6:   # the bonnet falls away towards the crests of the wings
        c = CENTRE(s)
        return c - (c - BELT(true(s)) - .004) * (a / .690) ** 2.2
    # Not beyond the edge over the wings: the fold falls so steeply there that it would cut off their shoulder.
    a = min(a, .648)
    return CENTRE(s) - CROWN(s) * a * a - FOLD(s) * (a / .604) ** 8


def corner(s):
    r = .030 - .012 * smooth(-1.05, -1.25, s) - .008 * smooth(1.62, 1.80, s)
    return r


def warp(x, y, z):
    f, b = smooth(1.30, FRONT, y), behind(y)
    return x, y - f * BOW_F * x * x - smooth(1.72, FRONT, y) * LEAN_F(z) + b * BOW_B * x * x + smooth(REAR + .10, REAR, y) * LEAN_B(z), z


STATIONS = [*np.linspace(REAR, -1.900, 8), *np.linspace(-1.870, -1.600, 9), *np.linspace(-1.570, -1.100, 22), *np.linspace(-1.060, -.900, 4), *np.linspace(-.780, .060, 9), *np.linspace(.120, .160, 2),
            *np.linspace(1.03, 1.50, 9), *np.linspace(1.545, FRONT - .045, 12), *np.linspace(FRONT - .036, FRONT, 6)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .04, .08, .13, .19, .27, .36, .48, .62, .80, 1], warp, .018, .010, screen=SCREEN)
COACH.valley = "flat"

ARCH_F = smooth_line([(1.606, .225), (1.604, .359), (1.598, .386), (1.586, .446), (1.565, .521), (1.535, .578), (1.486, .617), (1.426, .640), (1.351, .653), (1.266, .656), (1.181, .648), (1.107, .627), (1.054, .592), (1.013, .549), (.983, .505),
                      (.953, .456), (.923, .402), (.898, .350), (.884, .300), (.874, .225)], 2)
ARCH_B = smooth_line([(-.892, .225), (-.905, .290), (-.924, .356), (-.944, .417), (-.975, .480), (-1.021, .540), (-1.067, .575), (-1.141, .597), (-1.232, .606), (-1.324, .607), (-1.397, .602), (-1.452, .589), (-1.497, .568), (-1.534, .537), (-1.562, .497),
                      (-1.585, .455), (-1.606, .410), (-1.620, .350), (-1.626, .225)], 2)
FRONT_GLASS = [(.541, .964, .026), (-.156, .967, .034), (-.184, 1.337, .034), (.090, 1.331, .3), (.262, 1.324, .06), (.312, 1.307, .04), (.546, 1.014, .045)]
REAR_GLASS = [(-.260, .973, .036), (-.273, 1.346, .032), (-.862, 1.348, .055), (-1.046, .972, .045)]
BACKLIGHT = mirror_x([(0, 1.379, .5), (.25, 1.372, .3), (.480, 1.352, .062), (.524, 1.032, .032), (.26, 1.037, .3), (0, 1.039, .5)])
# The folded edges of the arches end behind the bumpers at one side and above the sill at the other.
LIPS = [[p for p in ARCH_F if p[1] > (.405 if p[0] > 1.3 else .325)], [p for p in ARCH_B if p[1] > (.425 if p[0] < -1.3 else .325)]]
CAR = Family(COACH, (ARCH_F, ARCH_B), [FRONT_GLASS, REAR_GLASS], SCREEN.outline(), BACKLIGHT, (-1.50, .62, .235, (-.80, .560)), .45, .318, (.013, .030, .030), (None, None), .02, .03, (.007, .034), (None, None), rubber=(TIRE, TIRE))

LAMP_AT, LAMP_R = Vector((.603, .696)), .108
FRONT_DOOR = [(.669, .930), (.683, .902), (.697, .867), (.707, .805), (.712, .721), (.715, .573), (.708, .466), (.698, .362)]
MIDDLE = [(-.228, 1.376), (-.217, 1.087), (-.209, .944), (-.202, .863), (-.196, .760), (-.197, .571), (-.207, .374)]
REAR_DOOR = [(-.888, 1.382), (-.935, 1.292), (-1.007, 1.145), (-1.088, .985), (-1.097, .957), (-1.077, .870), (-1.045, .788), (-1.014, .716), (-.951, .580), (-.864, .388)]
GUTTER = [(.665, .926), (.612, 1.005), (.513, 1.140), (.422, 1.268), (.363, 1.334), (.325, 1.359), (.274, 1.373), (.197, 1.381), (.069, 1.387), (-.058, 1.392), (-.249, 1.397), (-.389, 1.398), (-.579, 1.398), (-.769, 1.396), (-.895, 1.393),
          (-1.015, 1.387)]
VENT = [(-1.010, 1.258, .010), (-1.083, 1.258, .008), (-1.224, 1.030, .010), (-1.128, 1.026, .012)]
HATCH = [(.500, -1.131), (.534, -1.150), (.552, -1.194), (.569, -1.269), (.585, -1.380), (.599, -1.500), (.6075, -1.620), (.6130, -1.768), (.6165, -1.888)]   # seen from above
CUPS = ((-.0875, .8215), (-.9315, .8335))   # the hollows below the handles, where the fingers go


def nose(u, v, d):
    """A point on the face, d ahead of it."""
    return Vector((u, FRONT - BOW_F * u * u - LEAN_F(v) + d, v))


def tail(u, v, d):
    """A point on the rear panel, d behind it."""
    return Vector((u, REAR + BOW_B * u * u + LEAN_B(v) - d, v))


def opening():
    """The dark hollow around lamps and grille, the right half from the middle of the lip around the lamp to the bottom."""
    start, end = math.atan2(.727 - LAMP_AT.y, -math.sqrt(LAMP_R ** 2 - (.727 - LAMP_AT.y) ** 2)), math.radians(-28)
    arc = [(LAMP_AT.x + LAMP_R * math.cos(a), LAMP_AT.y + LAMP_R * math.sin(a)) for a in np.linspace(start, end, 22)]
    return [(0, .727), (.25, .727), *arc, (.696, .610), (.684, .586), (.664, .572), (.45, .570), (.22, .570), (0, .570)]


def shell(parts, panes):
    def more(skin):
        cuts = [pocket(skin, FROM_FRONT, mirror_x(opening()), .10, TIRE, .06, lift=.03)]
        for y, z in CUPS:
            line = rounded([(y - .051, z - .021, .016), (y + .051, z - .021, .016), (y + .051, z + .030, .004), (y - .051, z + .030, .004)], .01, 3)
            cuts += [pocket(skin, f, line, .020, PAINT, .05, draft=.006, lift=.03) for f in (SIDE_R, SIDE_L)]
        return cuts
    # The black sill, and what lies in the shade below the bumpers.
    dark = [(TIRE, lambda c, n, z: -.96 < c.y < .92 and c.z < STRIP(c.y) - .006 or c.y > 1.57 and c.z < .400 or c.y < -1.57 and c.z < .420)]
    skin = CAR.shell(parts, panes, more, dark)
    parts += both([lip(skin, line, rise=.007, width=.034) for line in LIPS])
    return skin


def loft(loops, material, look):
    """A surface through closed loops with equally many points, facing against `look`."""
    return sheet([line + line[:1] for line in loops], material, look)


def block(point, outline, material, d0, d1, edge=0.0):
    """A solid with upright sides on a panel given by point(u, v, d); `edge`: a chamfer around its face."""
    ring = [Vector(p[:2]) for p in outline]
    small = [Vector(p) for p in badges.grown(ring, -edge)] if edge else ring
    n = len(ring)
    pts = [point(p.x, p.y, d) for line, d in (((ring, d0), (ring, d1 - edge), (small, d1)) if edge else ((ring, d0), (ring, d1))) for p in line]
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


def ribbed(point, corners, material, bulge, pitch=.0060):
    """A lens over four corners, from the lower left against the clock, with fine upright ribs."""
    a, b, c, d = [Vector(p) for p in corners]
    cols = 2 * max(3, round((b - a).length / pitch))
    grid = []
    for i in range(cols + 1):
        t = i / cols
        row = []
        for s in (0, .07, .5, .93, 1):
            p = a.lerp(b, t).lerp(d.lerp(c, t), s)
            dome = (1 - abs(2 * t - 1) ** 14) * (1 - abs(2 * s - 1) ** 14)
            row.append(point(p.x, p.y, bulge * dome + (.0005 * (i % 2) if 0 < s < 1 else 0)))
        grid.append(row)
    o = sheet(grid, material, point(a.x, a.y, 0) - point(a.x, a.y, .05))
    finish(o, 60)   # (with hard edges between the ribs nothing could be simplified)
    return o


def backing(point, corners, material, d):
    """A plain sheet in the glass of a lamp behind clear ribs: from 16 m on these are gone, and the dark hollow would show."""
    a, b, c, e = [Vector(p) for p in corners]
    return sheet([[point(*a.lerp(b, t).lerp(e.lerp(c, t), v), d) for v in (0, 1)] for t in np.linspace(0, 1, 4)], material, point(a.x, a.y, 0) - point(a.x, a.y, .05))


def bar(z, x0, x1, n):
    """The bright front edge of one bar of the grille, from x0 to x1. What lies behind it is as black as the hollow."""
    return sheet([[nose(u, z - .0027, -.0145), nose(u, z + .0002, -.011), nose(u, z + .0027, -.0145)] for u in np.linspace(x0, x1, n)], RIM, (0, -1, 0))


def face(parts):
    """Lamps, grille, signals and the painted roll below them."""
    lx, lz = LAMP_AT
    at = nose(lx, lz, .002)
    lamp = round_lamp(at, .0885, LAMP, CHROME, .019, 16, .0085, (.045, 1, 0), frosted=False)
    # Every second flute is milky, in the glass of a lamp: PLATE counts as part of the body, and its strips kept the simplified version too fine.
    lamp[-1].data.materials.append(mat(HEAD))
    for q in lamp[-1].data.polygons:
        q.material_index = int(q.index // 8 % 2 == 1 and 0 < q.index % 8 < 7)
    # The rim is a bright ring in front of a black one.
    lamp += [turned([(-.012, .0985), (-.003, .0990), (.003, .0965)], 32, CHROME, at, (.045, 1, 0)), turned([(-.055, .0940), (-.012, .0980)], 24, TIRE, at, (.045, 1, 0)),
             turned([(-.0030, .0870), (.0070, .0600), (.0132, .0300), (.0152, 0)], 20, LAMP, at, (.045, 1, 0))]   # a plain bowl: from 16 m on the hollow showed between the flutes
    parts += both(lamp)
    for z in np.linspace(.7165, .5815, 10):
        dz = abs(z - lz)
        reach = lx - math.sqrt(max((LAMP_R + .001) ** 2 - dz * dz, 0)) if dz < LAMP_R else None
        if reach is None:
            parts.append(bar(z, -.664, .664, 25))
        else:
            parts.append(bar(z, -reach, reach, 19))
            out = 2 * lx - reach
            if z < .640 and out < .688:
                parts += both([bar(z, out, .690 - .5 * max(0, .612 - z), 3)])
    for s in SIDES:
        parts.append(sheet([[nose(s * .190 + e, .5735, d), nose(s * .190 + e, .7245, d)] for e, d in ((-.005, -.030), (-.0045, -.0135), (.0045, -.0135), (.005, -.030))], TIRE, (0, -1, 0)))
    # A painted roll between the signals.
    rows = [(.5690, .002), (.5670, .0075), (.5600, .0115), (.5480, .0125), (.5360, .0105), (.5280, .0050), (.5250, -.004)]
    roll = sheet([[nose(u, z, d) for z, d in rows] for u in np.linspace(-.470, .470, 25)], PAINT, (0, -1, 0))
    finish(roll, 60)
    parts.append(roll)
    right = [block(nose, rounded(box_of(.457, .6655, .5085, .5595), .006, 2), TRIM, -.030, .0070),
             block(nose, [(.4570, .5090), (.4680, .5090), (.4740, .5340), (.4680, .5590), (.4570, .5590)], CHROME, 0, .0165, .003), block(nose, [(.6560, .5590), (.6500, .5340), (.6560, .5090), (.6660, .5090), (.6660, .5590)], CHROME, 0, .0165, .003)]
    for a, b, m in ((.4715, .5580, PRESSED), (.5600, .6525, AMBER)):
        right.append(ribbed(lambda u, v, d: nose(u, v, d + .0090), box_of(a, b, .5105, .5575), m, .0085))
        if m == PRESSED:
            right.append(backing(nose, box_of(a, b, .5105, .5575), REFLECTOR, .0085))
    parts += both(right)


def front_beam(p, i, n):
    """A shelf that slopes down to a crisp edge, and an upright face below it; both run out into the points at the ends."""
    a = max(0, 1 - abs(2 * i / (n - 1) - 1)) * (n - 1) / 2
    e = smooth(0, 9, a)
    return [(.451 - .016 * e, .030), (.4515 - .0195 * e, .010), (.4535 - .0175 * e, .0035), (.4585 - .0045 * e, .0005), (.4615 + .0050 * e, 0), (.4640 + .0050 * e, .0015), (.4720 + .0210 * e, .018 + .026 * e), (.4720 + .0190 * e, .030 + .024 * e)]


def rear_beam(p, i, n):
    a = max(0, 1 - abs(2 * i / (n - 1) - 1)) * (n - 1) / 2
    e = smooth(0, 9, a)
    return [(.482 - .026 * e, .030), (.4825 - .0295 * e, .010), (.4845 - .0275 * e, .0035), (.4910 - .0100 * e, .0005), (.4950 + .0090 * e, 0), (.4980 + .0085 * e, .0015), (.5040 + .0230 * e, .018 + .026 * e), (.5040 + .0210 * e, .030 + .024 * e)]


BEAM_F = [(.767, 1.622), (.7745, 1.665), (.772, 1.715), (.748, 1.768), (.700, 1.804), (.585, 1.840), (.430, 1.869), (.220, 1.889), (0, 1.895)]
BEAM_B = [(.742, -1.618), (.750, -1.720), (.7515, -1.820), (.738, -1.905), (.700, -1.958), (.620, -1.992), (.500, -2.012), (.260, -2.026), (0, -2.032)]


def bumper(front, level=None):
    half, prof = (BEAM_F, front_beam) if front else (BEAM_B, rear_beam)
    if level:
        half = [half[i] for i in ((0, 2, 4, 6, -1) if level == "far" else (0, 3, -1))]
        full = prof
        prof = lambda p, i, n: [full(p, 9, 19)[j] for j in (0, 1, 4, 6, 7)]
    line = plan(half, 0 if level else 7)   # (finer than it needs to be: what simplifies for nothing leaves room for lamps and handles from 16 m on)
    end, start = (1.66, 1.83) if front else (1.75, 1.98)
    inner = [Vector((p.x - math.copysign(INNER * min(1, abs(p.x) / .68), p.x), p.y - math.copysign(INNER * smooth(end, start, abs(p.y)), p.y))) for p in line]
    return wrap(line, prof, RIM if level else CHROME, inner=inner)


def rubber_block(x, y, rows, s):
    """An upright rubber buffer: rows of (height, half width, how far it stands out)."""
    vs, fs = [], []
    for z, h, d in rows:
        vs += [(x - h, y - s * .055, z), (x - h, y + s * (d - .010), z), (x - h * .72, y + s * d, z), (x + h * .72, y + s * d, z), (x + h, y + s * (d - .010), z), (x + h, y - s * .055, z)]
    m = len(rows)
    fs = [[j * 6 + i, j * 6 + (i + 1) % 6, (j + 1) * 6 + (i + 1) % 6, (j + 1) * 6 + i] for j in range(m - 1) for i in range(6)] + [list(range(6)), [(m - 1) * 6 + i for i in range(6)]]
    o = solid(make("buffer", vs, fs, TRIM))
    finish(o, 40)
    return o


def bumpers(parts):
    parts += [bumper(True), bumper(False)]
    parts += [box((0, 1.70, .46), (1.16, .22, .05), TRIM, .012, 1), box((0, -1.80, .455), (1.16, .30, .05), TRIM, .012, 1)]
    right = [rubber_block(.409, 1.866, [(.362, .020, -.012), (.374, .0265, .010), (.430, .0285, .019), (.490, .0285, .019), (.524, .0265, .010), (.540, .021, -.016)], 1),
             rubber_block(.512, -2.010, [(.405, .022, -.004), (.418, .029, .018), (.470, .0345, .030), (.520, .0385, .032), (.556, .026, .024), (.574, .020, .004)], -1)]
    parts += both(right)
    parts += straps(parts, (0, 1.882, .358)) + number_plate(Vector((0, 1.882, .358)), False, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    # The lamp of the rear plate sits on the shelf of the bumper, a bright dome that lights upwards.
    parts.append(turned([(-.004, .050), (.004, .049), (.008, .040), (.020, .036), (.030, .024), (.034, 0)], 20, CHROME, (0, -2.000, .524), (0, -.25, 1)))


def handle(skin, y0, y1, z0, z1):
    """A bright flap over a painted hollow, thicker at its rear end."""
    (a, n, _), (b, _, _) = (SIDE_R.shoot(skin, (y, (z0 + z1) / 2)) for y in (y0, y1))
    mid, t = (a + b) / 2, (b - a).normalized()
    turn_ = math.atan2(t.x, -t.y)
    lean = math.atan2(n.z, n.x)
    long, tall = abs(y0 - y1), z1 - z0
    # With a plain core, because the rounded shell may collapse in the simplified version.
    out = [box(mid + n * .008, (.016, long, tall), CHROME, .0045, 2, rot=(0, -lean, turn_)), box(mid + n * .0075, (.0145, long * .94, tall * .86), RIM, rot=(0, -lean, turn_)), box(mid + n * .0168 + t * -.006, (.0022, long * .80, tall * .52), RIM, .0008, 1, rot=(0, -lean, turn_))]
    return out


def sides(skin):
    """Joints, frames, gutter, mouldings, handles and the outlet in the rear pillar, for the right side."""
    # (In steps no shorter than needed: the simplified version hardly gets rid of any piece of such a line.)
    out = [seam(skin, SIDE_R, line, step=s) for line, s in ((FRONT_DOOR, .030), (MIDDLE, .035), (REAR_DOOR, .032), ([(.698, .362), (.25, .350), (-.35, .366), (-.864, .388)], .080))]
    # The gap around the frames of the doors, just inside the gutter.
    frame = [(.640, .940), (.592, 1.004), (.494, 1.137), (.404, 1.260), (.350, 1.318), (.300, 1.343), (.240, 1.354), (.100, 1.359), (-.228, 1.363), (-.60, 1.364), (-.880, 1.361)]
    out.append(seam(skin, SIDE_R, eaves(COACH, smooth_line(frame, 4), .020), .0060, TIRE, n=0, step=.035))
    rail = eaves(COACH, smooth_line(GUTTER, 6), .009)
    k = next(i for i, p in enumerate(rail) if p[0] < .400)
    out.append(ribbon(skin, SIDE_R, rail[k:], .0125, RIM, .0070, step=.035, crown=.004))
    out.append(ribbon(skin, SIDE_R, COACH.post(.010, .0, .92), .0115, RIM, .0060, step=.02, crown=.004))
    # The fixed pane in the rear door stands behind a bright post.
    out += [ribbon(skin, SIDE_R, [(-.799, .982), (-.799, 1.342)], .030, TIRE, -.0010, step=.06, crown=.002), ribbon(skin, SIDE_R, [(-.799, .980), (-.799, 1.344)], .0125, RIM, .0030, step=.06, crown=.003)]
    # One moulding from nose to tail with gaps at the joints, and a double one along the sill.
    for a, b in ((1.722, .722), (.704, -.190), (-.203, -1.017), (-1.031, -1.880)):
        n = max(4, round((a - b) / .05))
        out.append(strip(skin, SIDE_R, [(y, STEP(y)) for y in np.linspace(a, b, n)], .0185, .0075, RIM, .05))
    sill = [(y, STRIP(y)) for y in np.linspace(.858, -.904, 16)]
    out += [strip(skin, SIDE_R, [(y, z + d) for y, z in sill], .0080, .0080, RIM, .10) for d in (-.0050, .0055)]
    out += handle(skin, -.010, -.171, .8430, .8790) + handle(skin, -.854, -1.015, .8560, .8930)
    out += [lock(skin, -.137, .775, .0105)]
    # The outlet: a wide bright plate, leaning like the pillar, with five black slots cut by bright fins.
    out.append(ribbon(skin, SIDE_R, rounded(VENT, .01, 3), .0060, RIM, .0050, True, .03, .002))
    black = [(-1.053, 1.248), (-1.081, 1.250), (-1.216, 1.038), (-1.172, 1.037)]
    out.append(patch("plate", skin, SIDE_R, rounded([p[:2] for p in VENT], .009, 3), RIM, .0034, .03))
    out.append(patch("vent", skin, SIDE_R, rounded(black, .003, 2), TIRE, .0056, .03))
    for t in (.25, .50, .75):
        a, b = (Vector(black[i]).lerp(Vector(black[j]), t) for i, j in ((0, 3), (1, 2)))
        out.append(ribbon(skin, SIDE_R, [a, b], .0050, RIM, .0064, step=.02))
    # A small amber repeater on the front wing.
    at, nor, _ = SIDE_R.shoot(skin, (.936, .802))
    out += [box(at + nor * .003, (.010, .030, .021), CHROME, .003, 1), box(at + nor * .010, (.012, .024, .015), AMBER, .004, 1)]
    return out


def gap(skin, line, width=.0060, frame=FROM_TOP):
    """A joint across rounded metal: a little proud and in short steps, or it sinks into the facets and looks dashed."""
    return ribbon(skin, frame, line, width, TIRE, .0022, step=.018)


def lid(skin):
    """The bonnet with its joints and creases, the slots before the screen, the wipers."""
    out = []
    side = smooth_line([(.676, .866), (.6795, 1.05), (.6805, 1.30), (.6785, 1.50), (.670, 1.64), (.660, 1.715), (.652, 1.760)], 4)
    right = [gap(skin, side, .0070), gap(skin, [(.678, .870), (.690, .800), (.700, .738)], .0050), gap(skin, [(.653, .840), (.6505, .815), (.648, .785)], .0070, FROM_FRONT)]
    # Two soft creases run back from the lamps, two fine ones lie nearer the middle.
    right.append(ribbon(skin, FROM_TOP, [(.4730, 1.715), (.4880, 1.560), (.5030, 1.400), (.5160, 1.200), (.5240, 1.020), (.5270, .945)], .034, PAINT, -.0006, step=.03, crown=.0052))
    right.append(ribbon(skin, FROM_TOP, [(.231, 1.690), (.236, 1.500), (.246, 1.300), (.258, 1.020), (.262, .985)], .016, PAINT, -.0003, step=.03, crown=.0026))
    out += both(right)
    out.append(gap(skin, [SCREEN.between(1, x) for x in np.linspace(-.676, .676, 27)], .0055))
    for x in np.linspace(-.322, .322, 33):
        y = SCREEN.y(2, x) - .031
        out.append(patch("slot", skin, FROM_TOP, [(x - .0045, y - .0125), (x + .0045, y - .0125), (x + .0045, y + .0125), (x - .0045, y + .0125)], TIRE, .0010, .05))
    for x in (-.345, .345):
        at, nor, _ = FROM_TOP.shoot(skin, (x, SCREEN.y(2, x) - .033))
        out.append(turned([(-.002, .010), (.005, .009), (.009, .006), (.010, 0)], 10, TRIM, at, nor))
    # Both wipers park towards the right.
    p = on(skin, FROM_FRONT)
    for x0, x1, x2, z1, z2 in ((.098, .595, .280, 1.004, 1.027), (-.405, .092, -.238, 1.038, 1.044)):
        mx, mz = (x1 + x2) / 2, (z1 + z2) / 2 + .008
        at, nor, _ = FROM_TOP.shoot(skin, (x0, SCREEN.y(1, x0) + .040))
        out += [turned([(-.004, .013), (.014, .012), (.020, .008), (.021, 0)], 12, TRIM, at, nor), tube([at + nor * .016, p(x0 + (mx - x0) * .16, .985, .016), p((x0 + mx) / 2, (.975 + mz) / 2 + .006, .024), p(mx, mz, .020)], .0052, TRIM, 6),
                tube([p(x1 + (x2 - x1) * t, z1 + (z2 - z1) * t + .004 * math.sin(math.pi * t), .012) for t in np.linspace(0, 1, 7)], .0048, TRIM, 5)]
    # The badge on the bonnet's lip, left of the middle.
    place = badges.Place(nose(-.307, .790, .0005), (-2 * BOW_F * .307, 1, .10))
    out += badges.label(place, .131, .0225, "SIMCA", RIM, TRIM, .0135, .098, rim=RIM, lift=.0040, bold=.05)
    place = badges.Place(nose(-.307, .7660, .0005), (-2 * BOW_F * .307, 1, 0))
    out += badges.label(place, .131, .0190, "1100 GLS", PLATE, RED, .0110, .100, rim=RIM, lift=.0040, bold=.03)
    return out


LAMP_FRAME = [(.3495, .5665), (.6795, .5690), (.6820, .7010), (.3165, .7020)]
LAMP_GLASS = [(.3630, .5835), (.6670, .5855), (.6675, .6875), (.3370, .6865)]


def rear(parts, skin):
    """Joints of the hatch, the moulding across the tail, the lamps in bright frames, badge and handle."""
    parts += both([gap(skin, smooth_line(HATCH, 5), .0070)])
    back = [(x, -1.1345 + .085 * x * x + .035 * (abs(x) / .5) ** 8) for x in np.linspace(-.500, .500, 25)]
    parts.append(gap(skin, back, .0060))
    # The lower edge of the hatch lies just above the lip.
    low_ = [(u, .7760) for u in np.linspace(-.6165, .6165, 27)]
    parts.append(ribbon(skin, FROM_BACK, low_, .0075, TIRE, .0015, step=.03))
    parts.append(sheet([[tail(u, .7535 + dz, d) for dz, d in ((.0095, -.004), (.0085, .0050), (.0050, .0080), (-.0050, .0080), (-.0085, .0050), (-.0095, -.004))] for u in np.linspace(-.606, .606, 27)], RIM, (0, 1, 0)))
    # The moulding of the flank turns around the corner of the tail.
    bend_ = []
    for a in np.linspace(0, math.pi / 2, 12):
        look = Vector((-math.cos(a), math.sin(a), 0))
        spot = skin.hit(Vector((.600 + .5 * math.cos(a), -1.868 - .5 * math.sin(a), .7535)), look)
        if spot:
            bend_.append((spot[0], -look))
    bend_ = [(Vector(SIDE_R.shoot(skin, (y, STEP(y)))[0]), Vector((1, 0, 0))) for y in (-1.800, -1.835)] + bend_
    around = sheet([[p + q * d + Vector((0, 0, dz)) for dz, d in ((.0095, -.004), (.0085, .0050), (.0050, .0080), (-.0050, .0080), (-.0085, .0050), (-.0095, -.004))] for p, q in bend_], RIM, (-1, 1, 0))
    finish(around, 50)
    parts += both([around])
    outer, inner = (rounded([(x, z, r) for (x, z), r in zip(line, (r0, r0, r0, r0))], .01, 3) for line, r0 in ((LAMP_FRAME, .016), ([Vector(p) for p in badges.grown([Vector(q) for q in LAMP_FRAME], -.0085)], .012)))
    middle = rounded([(x, z, .008) for x, z in badges.grown([Vector(q) for q in LAMP_GLASS], .0015)], .01, 3)
    right = [block(tail, outer, TIRE, -.030, .012, .004), hollow_frame(tail, inner, middle, RIM, .006, .0215)]
    slant = lambda z: .3630 - .0260 * (z - .5835) / .103   # the inner edge of the lamps leans
    cells = [([(.5335, .5850), (.6675, .5855), (.6675, .6285), (.5335, .6285)], TAIL), ([(.5335, .6305), (.6675, .6305), (.6675, .6875), (.5335, .6875)], AMBER),
             ([(.4215, .6265), (.5315, .6265), (.5315, .6872), (.4215, .6870)], PRESSED), ([(.4215, .5845), (.5315, .5850), (.5315, .6245), (.4215, .6245)], TAIL),
             ([(slant(.5835), .5835), (.4195, .5842), (.4195, .6868), (slant(.6865), .6865)], TAIL)]
    for line, m in cells:
        right.append(block(tail, line, PLATE if m == PRESSED else m, 0, .0335, .003))
        right.append(ribbed(lambda u, v, d: tail(u, v, d + .0338), badges.grown([Vector(q) for q in line], -.0030), m, .0022))
        if m == PRESSED:
            right.append(backing(tail, badges.grown([Vector(q) for q in line], -.0030), REFLECTOR, .0337))
    parts += both(right)
    parts += number_plate(tail(0, .6300, .010), True, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    # Lock and handle of the hatch, badge.
    p = on(skin, FROM_BACK)
    top_ = FROM_BACK.shoot(skin, (0, .860))
    parts += [turned([(-.004, .0165), (.006, .0160), (.011, .0120), (.012, 0)], 16, CHROME, top_[0], top_[1]), box(top_[0] + top_[1] * .008 + Vector((0, -.012, -.018)), (.034, .012, .030), CHROME, .004, 2, rot=(-.75, 0, 0)),
              box(top_[0] + top_[1] * .016 + Vector((0, -.026, -.034)), (.036, .011, .026), CHROME, .004, 2, rot=(-.20, 0, 0))]
    n = FROM_BACK.shoot(skin, (.374, .823))[1]
    place = badges.Place(p(.374, .8345, .0010), n)
    parts += badges.label(place, .150, .0225, "SIMCA", RIM, TIRE, .0140, .118, rim=RIM, lift=.0035, bold=.05)
    place = badges.Place(p(.374, .8130, .0010), n)
    parts += badges.label(place, .150, .0205, "1100 GLS", TRIM, RIM, .0115, .110, rim=RIM, lift=.0035, bold=.02)
    parts.append(badges.marked(1)(tube)([(-.39, -1.38, .345), (-.40, -1.55, .300), (-.45, -1.75, .355), (-.48, -1.86, .365), (-.505, -1.965, .345)], .0190, PLASTIC, 8))


def flap_of(skin):
    """The square lid over the filler on the right rear wing."""
    line = rounded([(-1.604, .597, .020), (-1.762, .597, .020), (-1.762, .727, .020), (-1.604, .727, .020)], .02, 4)
    at, nor, _ = SIDE_R.shoot(skin, (-1.622, .664))
    return [ribbon(skin, SIDE_R, line, .0048, TRIM, .0014, True, .02), box(at + nor * .002, (.006, .018, .022), PAINT, .002, 1)]


def wheel():
    """A pressed steel wheel with fourteen slots, and a black cap with five bright spokes around a hexagon."""
    t = .0675
    tire = [(.052, .176), (.064, .195), (t, .217), (t, .241), (.063, .261), (.054, .274), (.040, .281), (.028, RADIUS), (.025, .277), (.020, .277), (.017, RADIUS)]
    # The cap is a black dome over the whole middle, and the disc with the slots lies deep behind it.
    dome = lambda r: .0545 - .0125 * (r / .100) ** 2
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(dome(0), 0, None), (dome(.060), .060, TRIM), (dome(.100), .100, TRIM), (.0360, .1055, TRIM), (.0270, .1065, TRIM), (.0270, .1130, STEEL)], 28), vents(.0270, .1130, .1430, 14, .44, STEEL, .62),
             spin([(.0270, .1430, None), (.0190, .1520, STEEL), (.0210, .1580, STEEL), (.0480, .1640, RIM), (.0590, .1720, RIM), (.0570, .1790, RIM), (.0500, .1800, RIM), (-.0520, .1800, TRIM), (-.0520, 0, TRIM)], 28)]
    hexagon = lambda r, x: [(x, r * math.cos(a), r * math.sin(a)) for a in np.linspace(math.pi / 6, math.pi / 6 + math.tau, 6, False)]
    rings = [hexagon(.0440, .0510), hexagon(.0425, .0570), hexagon(.0375, .0570), hexagon(.0360, .0530)]
    parts.append(sheet([r + r[:1] for r in rings], RIM, (-1, 0, 0)))
    parts.append(sheet([r + r[:1] for r in (hexagon(.0360, .0530), hexagon(.0310, .0570), hexagon(.0010, .0575))], TRIM, (-1, 0, 0)))
    for a in np.linspace(math.pi / 2, math.pi / 2 + math.tau, 5, False):
        c, s = math.cos(a), math.sin(a)
        row = lambda r, d=.0025: [(dome(r) + (d if k in (1, 2) else -.0010), r * c - e * s, r * s + e * c) for k, e in enumerate((-.0044, -.0030, .0030, .0044))]
        parts.append(sheet([row(.0400), row(.0700), row(.0960), row(.0985, -.0010)], RIM, (-1, 0, 0)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts):
    cabin(parts, SEAT_AT, [math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6], .290, .918, .635, shelf=(-1.29, .930, .44))
    CAR.beside_wheels(parts)
    parts += looking_glass(.180, 1.265, (0, 1.365))


def mirror(skin):
    """A bright mirror on a stalk, on the driver's door only."""
    x, y, z = .790, .500, .990
    foot = SIDE_R.shoot(skin, (.525, .9000))
    right = door_mirror((x, y, z), (.128, .040, .082), CHROME, sides=(1,), bevel=.0125) + [box((x, y + .001, z), (.119, .035, .075), RIM, 0, rot=(0, 0, -.16))]
    right += [box(foot[0] + foot[1] * .006, (.016, .128, .018), CHROME, .006, 2, rot=(0, -math.atan2(foot[1].z, foot[1].x), 0)), tube([foot[0] + Vector((.006, .042, .004)), foot[0] + Vector((.030, .010, .030)), (x - .040, y + .008, z - .030)], .0062, CHROME, 8)]
    out = mirrored(right)
    for o in right:
        bpy.data.objects.remove(o)
    return out


def traffic(level):
    far = level == "far"
    stations = [REAR, -1.88, -1.76, -1.60, -1.45, -1.28, -1.13, -1.00, .10, .97, 1.30, 1.62, 1.77, FRONT] if far else [REAR, -1.80, -1.57, -1.33, -1.12, -.90, .10, .97, 1.50, FRONT]
    parts, hull = CAR.light(level, stations)
    parts.append(decal(hull, FROM_FRONT, mirror_x([(0, .727), (.488, .727), (.520, .775), (.603, .804), (.690, .762), (.708, .690), (.690, .590), (.640, .570), (0, .570)]), TRIM, .004))
    if far:
        parts += [decal(hull, FROM_FRONT, box_of(-(.488 if z > .62 else .66), .488 if z > .62 else .66, z - .006, z + .006), RIM, .007) for z in (.702, .663, .624, .586)]
    right = [decal(hull, FROM_FRONT, [(LAMP_AT.x + r * math.cos(a), LAMP_AT.y + r * math.sin(a)) for a in np.linspace(0, math.tau, 10 if far else 6, False)], m, d) for r, m, d in (((.098, RIM, .009), (.084, LAMP, .012)) if far else ((.092, LAMP, .010),))]
    right += [decal(hull, FROM_FRONT, box_of(.560, .664, .510, .560), AMBER, .005), decal(hull, FROM_FRONT, box_of(.460, .560, .510, .560), REFLECTOR, .005)]
    right += [decal(hull, FROM_BACK, LAMP_FRAME, TIRE, .004), decal(hull, FROM_BACK, [(.345, .583), (.420, .583), (.420, .688), (.335, .688)], TAIL, .008), decal(hull, FROM_BACK, box_of(.420, .5325, .583, .688), REFLECTOR, .008),
              decal(hull, FROM_BACK, box_of(.5325, .668, .583, .630), TAIL, .008), decal(hull, FROM_BACK, box_of(.5325, .668, .630, .688), AMBER, .008)]
    if far:
        right += [decal(hull, SIDE_R, [p[:2] for p in VENT], TRIM, .004), decal(hull, SIDE_R, [(1.74, .686), (1.74, .702), (.70, .729), (-.20, .743), (-1.86, .760), (-1.86, .744), (-.20, .727), (.70, .713)], RIM, .004)]
    parts += [decal(hull, FROM_BACK, box_of(-.24, .24, .580, .680), TRIM, .004), decal(hull, FROM_BACK, box_of(-.62, .62, .746, .764), RIM, .004)]
    parts += both(right)
    if far:
        parts.append(box((-.790, .500, .990), (.120, .040, .078), RIM))
    return [o for o in parts if o] + [bumper(True, level), bumper(False, level), box((0, 1.884, .358), (.47, .012, .100), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    parts += both(sides(skin)) + flap_of(skin) + lid(skin)
    # A bright strip lies in the rubber around the screens. (In CHROME it would mirror the street and look black.)
    parts += [ribbon(skin, f, rounded(line, .030), .0055, RIM, .0042, True, .035, .002) for f, line in ((FROM_FRONT, SCREEN.outline()), (FROM_BACK, BACKLIGHT))]
    face(parts)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += mirror(skin)
    parts.append(tube([(0, .330, 1.415), (0, .318, 1.432), (0, .280, 1.442), (0, -.400, 1.610)], .0028, TRIM, 5))
    return done(parts, panes, wheel())


def bright(p):
    """The bumpers' ends leave no dark blots on the flanks, and the hollows behind the handles are painted."""
    if abs(p.x) > .70 and p.z > .52 and (p.y > 1.58 or p.y < -1.62):
        return .80
    if abs(p.x) > .68 and p.z > .78:
        return .42
    return 0


if __name__ == "__main__":
    run(Spec("simca1100", AXLE, RADIUS, .135, (.6825, .655), .180, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False, bright=bright), build)
