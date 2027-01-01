"""Range Rover 3.5 V8 with two doors, model year 1984. Run as in carkit.py.

Measured in twelve photos of five cars at once (see `Measuring` in the research folder). What makes the shape: flat sides with a deep shoulder under the windows, a
bonnet that folds over the wings like a shell and stands up at its two front corners, an upright face with a black grille of sixteen slots between round
lamps, a tall glasshouse whose posts are all black, a thin roof that seems to float on it, and two live axles that hang in full view below the body.
All heights are those of a car on its works springs: the one in most of the photos stood 5.5 cm too high.
"""
import functools
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from classic_wheels import mesh, polar, spin
from family import *

AXLE, TRACK, RADIUS = 1.270, .743, .360
FRONT, REAR = 1.934, -2.391
SEAT_AT = (.380, -.110, .860)
PLATE_TEXT = "3518 TA 75"

# --- The drawing ------------------------------------------------------------------------------
# A `station` s is where a cross-section begins; `true` says where a point of it ends up: the ends are bowed from side to side and lean.

BOW_F = Curve((0, 0), (.20, .005), (.40, .013), (.60, .028), (.70, .035), (.78, .044), (.824, .058), (.85, .068), (.89, .080))
LEAN_F = Curve((.45, .175), (.511, .140), (.530, .092), (.583, .042), (.655, .008), (.668, .007))      # below the lamps
DEEP_F = .045   # how far the body lies behind the lamps and the grille
LEAN_B = Curve((.50, .130), (.558, .105), (.583, .078), (.703, .034), (.714, .030))
FALL = Curve((.970, 0), (1.044, .014), (1.089, .030), (1.150, .066), (1.160, .072), (1.25, .126), (1.62, .351), (1.655, .3725))
# How wide the body is along the swage line, where it is widest.
WIDTH = Curve((-2.372, .842), (-2.366, .852), (-2.352, .861), (-2.30, .870), (-2.25, .876), (-2.16, .884), (-2.00, .8875), (-1.80, .888), (-.60, .888), (.10, .887), (.54, .8865), (.90, .888), (1.20, .886), (1.45, .881),
              (1.57, .876), (1.66, .869), (1.74, .859), (1.81, .846), (1.834, .840), (1.860, .829), (1.876, .815))
SWAGE = Curve((-2.376, .972), (-1.90, .969), (-.60, .969), (.10, .955), (.53, .950), (.90, .948), (1.80, .9395), (1.93, .938))
CREASE = Curve((-2.35, .703), (-.90, .703), (.10, .697), (.55, .692), (1.65, .681), (1.90, .668))
BOTTOM = Curve((-2.30, .572), (-2.134, .545), (-1.945, .518), (-1.818, .498), (-1.742, .490), (-1.70, .458), (1.60, .458), (1.68, .500), (1.733, .511), (1.806, .528), (1.90, .535))
BELT = Curve((-2.30, 1.151), (-.60, 1.150), (.10, 1.143), (.50, 1.142))
ROOF = Curve((-2.06, 1.712), (-2.035, 1.730), (-2.00, 1.740), (-1.92, 1.752), (-1.76, 1.767), (-1.50, 1.780), (-1.00, 1.786), (-.40, 1.784), (-.14, 1.779), (.07, 1.768), (.18, 1.751), (.235, 1.736), (.28, 1.717), (.30, 1.700), (.34, 1.66))
EAVE = Curve((-2.02, 1.663), (-1.70, 1.675), (-1.00, 1.685), (-.40, 1.684), (.14, 1.676), (.24, 1.660))      # the lower edge of the painted roof
HOUSE = Curve((1.155, .8265), (1.20, .823), (1.27, .8135), (1.46, .778), (1.62, .7385), (1.68, .7235))      # the posts lean in, a little more with every bit of height
HOOD = Curve((.62, 1.216), (.745, 1.196), (.80, 1.184), (.89, 1.165), (1.10, 1.143), (1.35, 1.115), (1.60, 1.073), (1.76, 1.038), (1.86, 1.0165), (1.896, 1.007), (1.95, .992))
SHOULDER = Curve((.50, 1.150), (.62, 1.152), (.75, 1.146), (.90, 1.136), (1.20, 1.116), (1.35, 1.105), (1.45, 1.096), (1.60, 1.083), (1.763, 1.061), (1.83, 1.053), (1.90, 1.046))
FOLD = .428      # where the raised middle of the bonnet ends
HORN = Curve((1.30, .765), (1.45, .752), (1.60, .735), (1.80, .692), (1.84, .680))      # the foot of the raised front corners, on their inner side


def fore(s):
    return smooth(1.40, 1.92, s)


def nose(s):
    """How much of its rake a station at the front has."""
    return smooth(1.74, FRONT, s)


def rake(s):
    """The same at the tail: over a long way, because the rear window leans by 37 cm."""
    return 1 - smooth(REAR, -1.25, s)


def lean_front(z):
    if z > .936:
        return max(z - .940, 0) * .57
    return LEAN_F(z) if z < .6725 else DEEP_F if z < .9265 else DEEP_F * .9


def lean_back(z):
    if z > .9665:
        return FALL(z) if z < 1.6565 else .360 + max(z - 1.690, 0) * .50
    return LEAN_B(z) if z < .7155 else .040 - .019 * (z - .719) / .232


def warp(x, y, z):
    return x, y - BOW_F(abs(x)) * fore(y) - nose(y) * lean_front(z) + (.030 * x * x) * (1 - smooth(-2.2, -1.6, y)) + rake(y) * lean_back(z), z


def true(x, s, z):
    return warp(x, s, z)[1]


def turn(s):
    """The flank turns softly around the corners of the tail."""
    b = min(max((-2.366 - s) / (-2.366 - REAR), 0), 1)
    return .010 * (1 - math.sqrt(1 - b * b))


def wing(s):
    """0 beside the cabin, 1 along the bonnet, where the shoulder rolls over into the top."""
    return smooth(.60, .92, s)


def wide(s, z, inward):
    """Half width at a station, `inward` of the widest line."""
    x = .85
    for _ in range(3):
        x = WIDTH(true(x, s, z)) - inward - turn(s)
    return x


def over(share, inward, extra=0.0):
    """A line between the swage and the edge of the top: below the windows that is the belt, along the bonnet its shoulder."""
    def height(s):
        z = 1.1
        for _ in range(2):
            y = true(.84, s, z)
            a, b = SWAGE(y), BELT(y) * (1 - wing(s)) + SHOULDER(y) * wing(s)
            z = a + (b - a) * share + extra * wing(s)
        return z

    def thin(s):
        return 1 - .28 * (1 - smooth(-2.25, -1.90, s))
    return height, lambda s: wide(s, height(s), inward * thin(s))


def under(d, inward):
    """A line `d` below the swage."""
    def height(s):
        return SWAGE(true(.87, s, .95)) - d
    return height, lambda s: wide(s, height(s), inward)


def crease(d, inward):
    """A line `d` above the crease that runs around the wheels."""
    def height(s):
        return CREASE(true(.87, s, .69)) + d
    return height, lambda s: wide(s, height(s), inward)


def skirt(t, inward):
    """A line between the lower edge and the crease."""
    def height(s):
        y = true(.86, s, .56)
        return BOTTOM(y) + (CREASE(y) - BOTTOM(y)) * t
    return height, lambda s: wide(s, height(s), inward)


THIN = Curve((-2.31, .018), (-2.15, .010), (-1.95, .003), (-1.80, 0))      # how much narrower the glasshouse gets towards the tail


def house(z, more=0.0):
    """A line of the glasshouse. Along the bonnet it lies above the top and plays no part."""
    def height(s):
        return z * (1 - wing(s)) + (SHOULDER(s) + .03 + .2 * (z - 1.14)) * wing(s)
    return height, lambda s: (HOUSE(z) - THIN(true(.8, s, z)) - turn(s) - more) * (1 - wing(s)) + wide(s, SHOULDER(s), .060 + (z - 1.14) * .1) * wing(s)


def eave(d, x):
    height, _ = house(1.67)

    def up(s):
        return (EAVE(true(.72, s, 1.67)) + d) * (1 - wing(s)) + (height(s) + d) * wing(s)
    return up, lambda s: (x - .004 * (1 - smooth(-2.0, -1.7, true(.72, s, 1.67))) - .014 * (1 - smooth(-2.03, -1.91, true(.72, s, 1.67))) - turn(s)) * (1 - wing(s)) + wide(s, SHOULDER(s), .12) * wing(s)


LINES = [Line(*skirt(0, .052), 1), Line(*skirt(.10, .045), 1, fine=True), Line(*skirt(.22, .0335), 1, fine=True), Line(*skirt(.44, .0185), 2), Line(*skirt(.74, .0065), 2, fine=True), Line(*crease(0, .0040), 1, True),
         Line(*crease(.0085, .0115), 1, True, fine=True), Line(*crease(.014, .0115), 2, fine=True), Line(*under(.140, .0095), 2, fine=True), Line(*under(.024, .0095), 1, True, fine=True), Line(*under(.0115, .0150), 1, True), Line(*under(.0035, .0005), 1, True, fine=True),
         Line(*under(-.003, 0), 2), Line(*over(.29, .0040), 2, fine=True), Line(*over(.62, .0155), 2), Line(*over(.85, .0300), 1, fine=True), Line(*over(1, .0430, .030), 1, True),
         Line(*house(1.157), 2, True), Line(*house(1.24), 2, fine=True), Line(*house(1.36), 2, fine=True), Line(*house(1.50), 2), Line(*house(1.62), 1, fine=True), Line(*eave(-.0015, .7245), 1, True), Line(*eave(0, .7370), 1, True), Line(*eave(.026, .7350), 1, True, fine=True),
         Line(*eave(.030, .7230), 1, True), Line(*eave(.110, .700), 1)]


class Screen(Windscreen):
    """The pillar keeps its straight edge, but only close to the screen: further down lies the door, which knows nothing of it."""

    def flank(self, x, y):
        straight, (_, _, zh, _, _), (_, _, zf, _, _) = super().flank(x, y), *self.lines[:2]
        if straight is x:
            return x
        z0 = zh + (zf - zh) * min(max((y - self.head) / (self.foot - self.head), 0), 1)
        return lambda z: x(z) + (straight(z) - x(z)) * smooth(z0 - .17, z0 - .04, z)


GLASS_AT = Screen((.700, .212, 1.668, .083, .021), (.776, .618, 1.168, .096, .050), (.776, .640, 1.160, .100, .047), ((.800, 1.165), (.7235, 1.665)), .026, (.030, .026), reach=1.06, tight=.011, back=.20, ahead=.16)


def ribs(x, y):
    """Three flat ribs along the roof, 6 mm high. They end on a slant, a little ahead of the doors' rear edge and before the tail."""
    a = min(abs(x), abs(abs(x) - .410))
    return .006 * (1 - smooth(.034, .046, a)) * smooth(-1.870, -1.835, y) * (1 - smooth(.02, .06, y))


def step(y):
    """How far the middle of the bonnet stands above the part beside it: most at the screen, nothing behind the letters."""
    return .0150 * smooth(.66, .86, y) * (1 - smooth(1.30, 1.74, y))


def bonnet(a, y):
    """The bonnet's height: a raised middle with a sharp slope on each side of it, a level part beside it, and the two raised corners at the front."""
    near = min(y, 1.38)
    k = smooth(1.20, 1.38, y)
    fall = (HOOD(near) - step(near) - SHOULDER(near)) * (1 - k) + .0095 * k
    z = HOOD(y) - .003 * min(a / FOLD, 1) ** 2 - step(y) * min(max((a - FOLD) / .034, 0), 1) - max(fall - .003, 0) * max((a - FOLD) / (.80 - FOLD), 0) ** 1.6
    foot = HORN(y)
    return z + max(SHOULDER(y) - z, 0) * smooth(1.24, 1.42, y) * smooth(foot - .004, foot + .044, a)


def top(x, s):
    a = min(abs(x), .86)
    if s > .55:
        z = 1.02
        for _ in range(4):
            z = bonnet(a, s - BOW_F(a) * fore(s) - nose(s) * lean_front(z))
        return z
    y = s + .385 * rake(s) + .030 * a * a * (1 - smooth(-2.2, -1.6, s))
    return ROOF(y + .06 * a * a * smooth(-.1, .2, y)) - .100 * a * a + ribs(x, y)


def corner(s):
    f = smooth(.62, .95, s)
    sharp = smooth(1.35, 1.70, s)
    return .030 * (1 - f) + (.055 - .037 * sharp) * f, .022 * (1 - f) + (.020 - .006 * sharp) * f


@functools.lru_cache(None)
def reach(s):
    """How far out the top begins at a station."""
    x = COACH.flank(s)
    return x(COACH.edge(s, x)) - COACH.corner(s)[0]


def across(s):
    """Columns of the top: along the edges of the ribs on the roof, and of the fold and the raised corners on the bonnet."""
    e, c = reach(s), HORN(s)
    roof = [e, .60, .55, .50, .457, .444, .376, .363, .28, .20, .12, .047, .033, 0]
    hood = [e, min(c + .046, e - .006), min(c + .020, e - .012), min(c - .006, e - .018), .655, .57, FOLD + .048, FOLD + .034, FOLD + .017, FOLD, .32, .21, .10, 0]
    t = smooth(.50, .85, s)
    return [1 - (a + (b - a) * t) / e for a, b in zip(roof, hood)]


arc = np.sin(np.linspace(0, math.pi / 2, 6))
STATIONS = [*(REAR + .026 * (1 - arc)), -2.345, -2.32, -2.29, -2.25, -2.20, -2.15, -2.09, *np.linspace(-2.02, -1.10, 10), *np.linspace(-.98, -.04, 8), .0, .03, .06, .10, .15, .20, .24, *np.linspace(.84, .96, 4), *np.linspace(1.04, 1.64, 9),
            1.69, 1.725, 1.755, 1.785, 1.81, 1.835, 1.86, 1.88, 1.90, 1.915, 1.925, FRONT]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .010, .006, screen=GLASS_AT)
COACH.valley = "level"
COACH.cols = {None: 9, "far": 0, "tiny": 0}

# --- Outlines, all seen square from the side, from the front or from behind -----------------------

ARCH_F = smooth_line([(1.700, .300), (1.690, .470), (1.668, .537), (1.647, .570), (1.616, .622), (1.574, .686), (1.521, .740), (1.468, .774), (1.416, .795), (1.310, .814), (1.205, .814), (1.100, .795), (1.047, .772), (.995, .732), (.942, .669), (.905, .611), (.879, .553), (.850, .479), (.830, .300)], 2)
ARCH_B = smooth_line([(-.816, .300), (-.836, .469), (-.861, .521), (-.892, .590), (-.934, .663), (-.976, .716), (-1.029, .761), (-1.082, .790), (-1.134, .809), (-1.187, .816), (-1.292, .816), (-1.397, .805), (-1.450, .792), (-1.503, .769), (-1.555, .735), (-1.608, .679), (-1.660, .605), (-1.713, .537), (-1.742, .470), (-1.760, .300)], 2)

FRAME_D = [(-.640, 1.668, .010), (.150, 1.662, .03), (.300, 1.445, .2), (.492, 1.195, .03), (.505, 1.150, .006), (-.572, 1.158, .006)]      # the black frame of the door
GLASS_D = [(-.622, 1.652, .016), (.062, 1.642, .010), (.140, 1.176, .010), (-.566, 1.179, .014)]
GLASS_V = [(.113, 1.628, .012), (.398, 1.262, .012), (.354, 1.180, .030), (.181, 1.177, .012)]
GLASS_S = [(-1.676, 1.632, .020), (-.724, 1.650, .020), (-.662, 1.183, .016), (-1.928, 1.186, .020)]
BACKLIGHT = mirror_x([(0, 1.602, .5), (.598, 1.597, .016), (.648, 1.210, .016), (0, 1.207, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [GLASS_D, GLASS_V, GLASS_S], GLASS_AT.outline(), BACKLIGHT, (-2.330, .560, .585, (-1.02, .745)), .46, .472, (.016, .026, .013), (None, None), .016, .030, lips=(None, None), rubber=(TIRE, TIRE), bowed=True)




# --- The pressing -----------------------------------------------------------------------------------

def wider(path, d=.017):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.35, top_, p[1]))) for p in path]


def black(c, n, z):
    """The glasshouse below the painted edge of the roof. Ahead of the screen the cowl is painted."""
    return c.z > 1.1545 and c.z < EAVE(max(c.y, -2.02)) - .0005 and c.y < GLASS_AT.y(1, c.x) + .004 and not (abs(c.x) < .68 and n.z > .8)


def behind_(c, n, z):
    """The black covering goes around the rear posts to the window of the tailgate. It is dull, the other posts are painted."""
    return black(c, n, z) and c.y < -1.90 and n.y < -.35


def face_hole(c, n, z):
    """What lies behind the grille and the lamps, and behind the bumper."""
    return (c.y > 1.80 and .673 < c.z < .9365 and n.y > .5) or (c.y > 1.80 and abs(c.x) < .665 and c.z < .9365) or (c.y < -2.20 and abs(c.x) < .69 and c.z < .7045)


# The hollow for the filler cap, on the right only: deep at its rear edge, from where a ramp leads out again towards the front. (y, x), and its heights.
POCKET, POCKET_Z = [(-2.095, .930), (-2.095, .8855), (-2.086, .8290), (-2.066, .8240), (-1.945, .8855), (-1.945, .930)], (.727, .954)
COVER = [(-1.716, 1.650), (-1.980, 1.1550), (-2.600, 1.1550), (-2.600, 1.640), (-2.02, 1.6605), (-1.716, 1.6720)]


def dusk(p):
    """Black paint and vinyl come out too pale under an open sky."""
    return .55 if 1.166 < p.z < EAVE(max(p.y, -2.02)) - .004 and (abs(p.x) > HOUSE(p.z) - .024 or p.y < -1.95 or p.y > GLASS_AT.y(1, p.x) - .06) else 1


def held(tool, frame, corners):
    """Keeps the corners of an opening where they are in the version for 16 to 68 m: the simplifier dragged those of the rear window 15 cm along its edge. It can't take away a point where three
    marks meet (see `cornered` in trafic.py), so the walls get another one on every side."""
    mid = sum((Vector(p[:2]) for p in corners), Vector((0, 0))) / len(corners)
    turns = [math.atan2(p[1] - mid.y, p[0] - mid.x) for p in corners]

    def mark(p):
        if abs(p.normal.dot(frame.d)) > .9:
            return 0
        a = math.atan2((p.center - frame.o).dot(frame.v) - mid.y, (p.center - frame.o).dot(frame.u) - mid.x)
        return 3 + sum(a > t for t in turns) % 2
    tool.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [mark(p) for p in tool.data.polygons])
    return tool


def shell(parts, panes):
    """As `Family.shell`, with the glasshouse in black and a hollow below the floor, where the frame and the axles hang."""
    hull = COACH.hull()
    skin, screen = Skin(hull), behind(hull, lambda x: GLASS_AT.y(1, x) + .012)
    front, rear = rounded(CAR.screen, CAR.round_screen), rounded(CAR.backlight, CAR.round_screen)
    sides_ = [rounded(line, CAR.round_glass) for line in CAR.glass]
    blacken(hull, black, SATIN)
    blacken(hull, behind_, TIRE)
    blacken(hull, face_hole, TIRE)
    blacken(hull, lambda c, n, z: n.z < -.70 and c.z < .60, TIRE)
    for f in (SIDE_R, SIDE_L):
        painted(hull, f, COVER, TIRE)
    # The screens come first: after the room they delete the whole body.
    cuts = [pocket(screen, FROM_FRONT, front, .16, TRIM, .09), held(pocket(skin, FROM_BACK, rear, .16, TRIM, .09), FROM_BACK, [p for p in CAR.backlight if abs(p[0]) > .1]), CAR.space(wider(ARCH_B))]
    # The wheel wells are matt: those of `tub` mirrored the sky, and one looks far into them.
    for arch in (ARCH_F, ARCH_B):
        line = wider(arch)
        cuts += [prism([(line[0].x, .05), *map(tuple, line), (line[-1].x, .05)], "x", s * CAR.inner, s * 1.2, TIRE) for s in SIDES]
    for line in sides_:
        cuts += hole(line)
    cuts.append(prism([(-.740, -2.31), (.740, -2.31), (.740, 1.84), (-.740, 1.84)], "z", .20, .560, TRIM))
    cuts.append(prism([(x, y) for y, x in POCKET], "z", *POCKET_Z, TIRE))
    hull.data.attributes.new("badge", "INT", "FACE")
    carve(hull, cuts, CAR.sill, under=-.9)
    parts.append(dimmed(hull, dusk))
    right = [*flare(skin, ARCH_F, ARC_F), *flare(skin, ARCH_B, ARC_B)]
    for line in sides_:
        g, seal = glaze(skin, SIDE_R, line, CAR.seal[0], rubber=TIRE)
        panes += both([g])
        right += [dimmed(o, .45) for o in seal]
    for s, f, line, width in ((screen, FROM_FRONT, front, CAR.seal[1]), (skin, FROM_BACK, rear, CAR.seal[2])):
        g, seal = glaze(s, f, line, width, None, .12, rubber=TIRE)
        panes.append(g)
        parts += [dimmed(o, .45) for o in seal]
    parts += both(right)
    return skin, screen


# Where the crease runs around the arches.
ARC_F = [(.910, .687), (.942, .727), (.995, .779), (1.047, .813), (1.100, .834), (1.153, .848), (1.205, .856), (1.310, .858), (1.416, .842), (1.468, .823), (1.521, .793), (1.574, .748), (1.616, .705), (1.640, .681)]
ARC_B = [(-1.639, .703), (-1.608, .737), (-1.555, .784), (-1.503, .814), (-1.450, .834), (-1.397, .848), (-1.292, .860), (-1.187, .860), (-1.082, .837), (-1.029, .814), (-.976, .779), (-.934, .737), (-.903, .703)]


def flare(skin, arch, arc):
    """The lower panel goes on around the arch as a raised band, 6 mm outside the panel above it. It ends where the crease runs around the arch; below that there is only a folded edge."""
    mid = Vector(((arc[0][0] + arc[-1][0]) / 2, .42))
    turn_ = lambda p: math.atan2(p[1] - mid.y, p[0] - mid.x)

    def meet(line, a):
        e = Vector((math.cos(a), math.sin(a)))
        for p, q in zip(line, line[1:]):
            p, q = Vector(p[:2]) - mid, Vector(q[:2]) - mid
            k = e.x * (q - p).y - e.y * (q - p).x
            if abs(k) > 1e-9:
                t, u = (p.x * (q - p).y - p.y * (q - p).x) / k, (p.x * e.y - p.y * e.x) / k
                if t > 0 and -1e-6 <= u <= 1 + 1e-6:
                    return mid + e * t
    a0, a1 = sorted((turn_(arc[0]), turn_(arc[-1])))
    soft, rows = smooth_line(arc, 3), []
    x = lambda v: SIDE_R.shoot(skin, v)[0].x
    out = lambda v: max(WIDTH(v.x) - .0036, x(v) + .0012)
    for a in np.linspace(a0 + .002, a1 - .002, 27):
        p, q = meet(arch, a), meet(soft, a)
        d = (q - p).normalized()
        rows.append([Vector((out(p) - .030, *(p - d * .001))), Vector((out(p) - .0020, *(p - d * .001))), Vector((out(p), *(p + d * .0025))), Vector((out(q - d * .009), *(q - d * .009))), Vector((x(q) - .0010, *q))])

    def down(line):
        """The edge ends with the panel: what hung below it was a loose scrap of paint."""
        ends_, out_ = [p[1] - BOTTOM(p[0]) for p in line], []
        for i, p in enumerate(line):
            if i and ends_[i - 1] * ends_[i] < 0:
                out_.append(Vector(line[i - 1]).lerp(Vector(p), ends_[i - 1] / (ends_[i - 1] - ends_[i])))
            if ends_[i] > 0:
                out_.append(p)
        return out_
    flat = [Vector(p[:2]) for p in arch]
    low, high = down([p for p in flat if p.x > mid.x and turn_(p) < a0] + [meet(arch, a0 + .03)]), down([meet(arch, a1 - .03)] + [p for p in flat if p.x < mid.x and turn_(p) % math.tau > a1])
    # The fold that looks into the well is dark, or it mirrors the bright street as a thin white line.
    return [dimmed(sheet(rows, PAINT, (-1, 0, 0)), [.15, .30, 1, 1, 1] * len(rows))] + [dimmed(o, [.15, .30, 1, 1, 1, 1] * (len(o.data.vertices) // 6)) for o in (lip(skin, line, rise=.0016, width=.026, inner=.022) for line in (low, high))]


def filler(parts, skin):
    """The hollow with the black lock-up cap that stands in it, in a small panel of its own. Its walls are `VINYL`, paint without gloss: they mirrored the bright street, which a hollow does not."""
    (z0, z1), d = POCKET_Z, .0015
    line = [(y, x + d) for y, x in POCKET[1:5]]
    shade = lambda p: .78 + .20 * smooth(.826, .884, p.x)
    walls = sheet([[Vector((x, y, z)) for y, x in line] for z in np.linspace(z0, z1, 5)], VINYL, (-1, 0, 0))
    finish(walls, 15)
    parts.append(dimmed(walls, shade))
    for z, k in ((z0 + d, 1), (z1 - d, -1)):
        parts.append(dimmed(sheet([[Vector((x, y, z)) for y, x in line], [Vector((.8855, y, z)) for y, x in line]], VINYL, (0, 0, -k)), lambda p: shade(p) * (1 if k > 0 else .6)))
    # Behind it, towards the cabin, the same again.
    parts.append(sheet([[Vector((x - .006, y, z)) for y, x in line] for z in (z0 - .003, z1 + .003)], CABIN, (1, 0, 0)))
    parts.append(gap(skin, [(-2.1265, .9400), (-2.1250, .7215), (-1.9150, .7215), (-1.9140, .9400)], .0040, SIDE_R, .0010, .04, material=PAINT, light=.30))
    # The cap: an upright foot, a lip above it, and a lid that leans back into the hollow, with the flap over the lock.
    rows = []
    for z, a, b, x in ((.7240, -2.0790, -1.9630, .8700), (.7500, -2.0830, -1.9590, .8780), (.7520, -2.0840, -1.9580, .8860), (.7575, -2.0830, -1.9590, .8875), (.7950, -2.0740, -1.9670, .8690), (.8180, -2.0530, -1.9760, .8560), (.8250, -2.0450, -1.9820, .8480)):
        rows.append([Vector(p) for p in ((.815, a, z), (x - .009, a, z), (x, a + .010, z), (x, b - .010, z), (x - .009, b, z), (.815, b, z))])
    cap_ = sheet(rows + [[Vector((.815 + (p.x - .815) * .2, p.y, .8290)) for p in rows[-1]]], TRIM, (-1, 0, 0))
    finish(cap_, 24)
    face_ = lambda y, t, d: Vector((.8875 + (.8690 - .8875) * t + d, y, .7575 + (.7950 - .7575) * t + d * .5))
    parts += [cap_, sheet([[face_(y, t, d) for t, d in ((-.12, -.002), (-.12, .0022), (.62, .0022), (.62, -.001))] for y in (-2.037, -2.006)], TRIM, (-1, 0, 0))]
    parts += [sheet([[face_(y + k, t, .0006) for t in (-.02, .66)] for k in (-.0015, .0015)], TIRE, (-1, 0, 0)) for y in (-2.039, -2.004)]


# --- The sides -----------------------------------------------------------------------------------

def gap(skin, line, width=.0060, frame=FROM_TOP, proud=.0018, step=.015, off=.0006, material=TIRE, light=.25):
    """A joint across rounded metal: a little proud and in short steps, or it sinks into the facets. Where it runs straight on for `off` it needs
    no points: the version for 16 to 68 m keeps every point of an open strip.
    A joint that is hardly open is a strip of dark paint: a black line of 2 mm looked dashed from a few metres away."""
    hits = [h for h in (frame.shoot(skin, p) for p in resample(line, step, False)) if h]

    def thin(a, b):
        p, along = hits[a][0], (hits[b][0] - hits[a][0]).normalized()
        k = max(range(a, b + 1), key=lambda i: (hits[i][0] - p).cross(along).length)
        return [a, b] if (hits[k][0] - p).cross(along).length < off and (hits[b][0] - p).length < .25 else thin(a, k)[:-1] + thin(k, b) if a < k < b else thin(a, (a + b) // 2)[:-1] + thin((a + b) // 2, b)

    m = len(hits) // 2
    keep = [hits[i] for i in thin(0, m)[:-1] + thin(m, len(hits) - 1)]
    rows = []
    for i, (p, nor, _) in enumerate(keep):
        side = (keep[min(i + 1, len(keep) - 1)][0] - keep[max(i - 1, 0)][0]).cross(nor).normalized() * width / 2
        rows.append([p - side + nor * proud, p + side + nor * proud])
    return dimmed(sheet(rows, material, frame.d), light)


class Board:
    """A `Place` of badges.py on a surface that is not flat: x to the right as one looks at it, y up, z towards oneself. turn: -1 where the car's own x runs the other way."""
    skin = None

    def __init__(self, point, turn=1):
        self.point, self.turn = point, turn

    def __call__(self, x, y, z=0.0):
        return self.point(x * self.turn, y, z)


def sides(skin):
    """Everything on the right side that the left one has too."""
    out = [gap(skin, line, .0055, SIDE_R, .0016) for line in (
        [(.529, 1.152), (.5345, .96), (.5335, .69), (.521, .462)], [(-.6140, 1.152), (-.6150, .96), (-.6165, .70), (-.6190, .462)],
        [(1.866, .9325), *[(y, SWAGE(y) - .0068) for y in np.linspace(1.82, .8975, 20)]],
        )]
    out += [gap(skin, [(.8975, .945), (.8930, 1.04), (.884, 1.128)], .0070, SIDE_R, .0017)]
    # The corner of the tail is a piece of its own. Below the crease its joint is hardly open.
    out += [gap(skin, [(-2.149, 1.154), (-2.166, 1.089), (-2.166, .967)], .0045, SIDE_R, .0014), gap(skin, [(-2.166, .955), (-2.156, .84), (-2.152, .70), (-2.126, .548)], .0045, SIDE_R, .0012, material=PAINT, light=.30)]
    # The door's black frame stands a little proud of the black posts.
    out += [gap(skin, line, .0050, SIDE_R, .0010, .03) for line in ([(.492, 1.190), (.300, 1.445), (.168, 1.655)], [(-.648, 1.662), (-.573, 1.158)])]
    # The strip under the windows, rounded at its front end.
    for a, b in ((.476, -.590), (-.640, -1.985)):
        out.append(dimmed(strip(skin, SIDE_R, [(a, 1.1635), (a - .006, 1.1650), *[(y, 1.1655) for y in np.linspace(a - .05, b, 12)]], .0165, .0075, TRIM, .12), .5))
    # The window behind the door has two panes that slide past each other.
    out += [dimmed(ribbon(skin, SIDE_R, [(-1.194, 1.640), (-1.244, 1.172)], .0095, TIRE, -.0030, step=.12), .5)]
    at, nor, _ = SIDE_R.shoot(skin, (-1.236, 1.205))
    out.append(box(at + nor * .001, (.014, .022, .030), TRIM, .003, 1))
    at, nor, _ = SIDE_R.shoot(skin, (.160, 1.272))
    out.append(box(at + nor * .002, (.014, .018, .026), TIRE, .003, 1))
    # The rear post is covered with black vinyl, with the outlet of the ventilation at its foot.
    out.append(ribbon(skin, SIDE_R, [(-1.713, 1.658), (-1.979, 1.1600)], .0060, TIRE, .0030, step=.10))
    frame = [Vector(p) for p in ((-2.258, 1.1885), (-1.998, 1.1855), (-1.955, 1.2735), (-2.220, 1.2735))]
    put, mid = on(skin, SIDE_R), frame[0].lerp(frame[2], .5)
    inner = [mid + Vector(((p - mid).x * .915, (p - mid).y * .800)) for p in frame]
    for a, b, c, e in zip(frame, frame[1:] + frame[:1], inner, inner[1:] + inner[:1]):
        out.append(sheet([[put(*a.lerp(b, t), .0025), put(*a.lerp(b, t).lerp(c.lerp(e, t), .15), .0085), put(*a.lerp(b, t).lerp(c.lerp(e, t), .85), .0085), put(*c.lerp(e, t), .0038)] for t in np.linspace(0, 1, 4)], TIRE, (-1, 0, 0)))
        dimmed(out[-1], .6)
    for t in np.linspace(.07, .93, 7):
        a, b = inner[0].lerp(inner[3], t), inner[1].lerp(inner[2], t)
        out.append(sheet([[put(p.x, p.y + dz, d) for dz, d in ((-.0038, .0078), (.0024, .0078), (.0040, .0040))] for p in (a, a.lerp(b, .33), a.lerp(b, .67), b)], TIRE, (-1, 0, 0)))
        dimmed(out[-1], .6)
    # Hinges in the colour of the body, half of each on the wing.
    for z0, z1 in ((.976, 1.040), (.592, .660)):
        at, nor, _ = SIDE_R.shoot(skin, (.5495, (z0 + z1) / 2))
        out += [box(at + nor * .004, (.016, .024, z1 - z0), PAINT, .004, 2), turned([(-.006, .0062), (.012, .0060), (.0135, 0)], 8, PAINT, at + Vector((.006, -.0125, (z1 - z0) / 2 - .008)), (0, 0, 1))]
    # The handle is the front part of a black hollow beside the door's rear edge.
    grip = [(-.6120, .0005), (-.6095, .0045), (-.5960, .0060), (-.5900, .0030), (-.5690, .0030), (-.5645, -.0002)]
    out.append(sheet([[put(y, z, d * k) for y, d in grip] for z, k in ((.7085, 0), (.7120, 1), (.780, 1), (.850, 1), (.920, 1), (.9580, 1), (.9615, 0))], SATIN, (-1, 0, 0)))
    at = SIDE_R.shoot(skin, (-.518, 1.018))[0]
    out += [lock(skin, -.518, 1.018, .0150, material=RIM), turned([(.004, .0060), (.0056, .0055), (.0056, 0)], 8, TRIM, at, (1, 0, .05))]
    # The side repeater: a small orange glass on a dark foot.
    out.append(badges.plate(Board(put), slab_of(.1070, .0370, .0080, 3, 1.5700, .8800), TIRE, -.002, .0045))
    out.append(dimmed(quad_lens(lambda u, v, d: put(u, v, d + .0050), [(1.5185, .8630), (1.6215, .8630), (1.6215, .8970), (1.5185, .8970)], AMBER, .0100, 8, 4), .85))
    # The dark bar below the door.
    out.append(box((.8290, .010, .4560), (.0360, 1.700, .0340), TRIM, .010, 2))
    return out


def mirrors():
    """Black boxes on a bent foot that is screwed to the upper front corner of the door."""
    foot = [(.852, .487, 1.1010), (.874, .470, 1.1050), (.886, .452, 1.1200), (.890, .440, 1.1500)]
    return door_mirror((.9500, .4300, 1.2040), (.1700, .0620, .1200), SATIN, None, turn=-.10, bevel=.020, seg=3) + both([tube(foot, .0110, SATIN, 7), box((.8440, .492, 1.0980), (.020, .058, .024), SATIN, .004, 1, rot=(0, -.35, 0))])


slab_of = badges.slab_of


# --- Bonnet, screen and the face --------------------------------------------------------------------

VENT_F = Curve((0, .893), (.15, .897), (.30, .914), (.42, .932))      # the foot of the slatted face
VENT_R = Curve((0, .861), (.15, .856), (.30, .851), (.42, .846))      # the edge above it
VENT_Z = Curve((0, 1.2170), (.30, 1.2110), (.42, 1.2050))


def vent(skin):
    """The air intake before the screen: a low painted hump whose front is a black grille that looks ahead, parted in three. Its ends are cut off on a slant."""
    ground = lambda x, y: FROM_TOP.shoot(skin, (x, y))[0].z
    half = (.1475, .20, .26, .33, .392, .401, .412, .424, .436, .448)
    xs = [-x for x in half[::-1]] + [-.10, -.05, 0, .05, .10] + list(half)
    rows = []
    for x in xs:
        a = abs(x)
        out_ = max(a - .392, 0) / .056      # from the corner of the grille to where the cheek meets the bonnet
        k = 1 - out_
        z = lambda y, h: ground(x, y) * (1 - k) + h * k - .002 * out_
        y0, h, y1 = VENT_R(a) + .100 * min(out_ * 1.2, 1), VENT_Z(a), .818 - .25 * a * a
        rows.append([Vector((x, y, z(y, h + d * k))) for y, d in ((y0 + .0045 * k, -.0110), (y0 + .0060 * k, -.0045), (y0 + .0010 * k, 0), (y0 - .010, .0010), (y1, -.0015), (y1 - .010, -.0060))] + [Vector((x, y1 - .020, ground(x, y1 - .020) - .004))])
    hump = sheet(rows, PAINT, (0, -.4, -1))
    finish(hump, 28)
    out = [hump]

    def at(x, t, d=0.0):
        a = abs(x)
        low, up = Vector((x, VENT_F(a), ground(x, VENT_F(a)) + .0005)), Vector((x * .937, VENT_R(a) + .0045, VENT_Z(a) - .0100))
        return low.lerp(up, t) + Vector((0, d * .8, d * .6))
    inner = [x for x in xs if abs(x) < .395]
    inner = [-.417] + inner + [.417]
    out.append(dimmed(sheet([[at(x, 0, -.010), at(x, 1, -.010)] for x in inner], TIRE, (0, -1, -.5)), .2))
    for t in np.linspace(.10, .90, 6):
        out.append(sheet([[at(x, t - .060, -.009), at(x, t - .020, .0010), at(x, t + .035, .0015), at(x, t + .055, -.009)] for x in inner], TRIM, (0, -1, -.5)))
    # Painted ends and posts.
    for x in (-.4150, -.1475, .1475, .4150):
        out.append(sheet([[at(x + u, t, d) for u, d in ((-.006, -.010), (-.006, .0025), (.006, .0025), (.006, -.010))] for t in (-.02, .5, 1.02)], PAINT, (0, -1, -.5)))
    return out


def lid(skin, screen):
    """The joint behind the bonnet, its hinges, the washer jets, and two wipers that lie towards the right of the car."""
    out = vent(skin)
    out += both([gap(skin, [(.430, .944), (.56, .934), (.70, .919), (.80, .905), (.832, .8985)], .0070)])
    for s in SIDES:
        at, nor, _ = FROM_TOP.shoot(skin, (s * .577, .928))
        out.append(box(at + nor * .004, (.046, .028, .012), PAINT, .003, 1, rot=(.10, 0, -s * .09)))
        at, nor, _ = FROM_TOP.shoot(skin, (s * .262, .972))
        out.append(turned([(-.002, .0085), (.004, .0080), (.0075, .0050), (.0080, 0)], 9, RIM, at, nor))
    q = on(screen, FROM_FRONT)
    for foot, mid, blade in (((.112, .800, 1.205), (.512, 1.294), ((.318, 1.290), (.512, 1.300), (.690, 1.276))), ((-.540, .735, 1.186), (-.150, 1.304), ((.065, 1.326), (-.150, 1.310), (-.385, 1.275)))):
        at = Vector(foot)
        top_, end = at + Vector((0, .004, .021)), q(*mid, .024)
        out += [turned([(-.012, .0165), (.000, .0155), (.005, .012), (.015, .0115), (.021, .0070), (.022, 0)], 12, TIRE, at, (0, .25, 1)), tube([top_ + Vector((-.014, 0, 0)), top_, top_.lerp(end, .30) + Vector((0, .005, .012)), end], .0062, TIRE, 6)]
        rubber = smooth_line([(*p, 0) for p in blade], 4)
        out += [tube([q(p.x, p.y, .010) for p in rubber], .0062, TIRE, 5), tube([q(p.x, p.y + .003, .019) for p in rubber[2:-2]], .0042, TIRE, 4)]
    # The aerial is pushed down into the left corner of the cowl.
    at, nor, _ = FROM_TOP.shoot(skin, (-.826, .803))
    out += [turned([(-.004, .0170), (.0030, .0165), (.0050, .0120), (.0055, .0085), (.0130, .0075), (.0150, .0040), (.0155, 0)], 12, RIM, at, (-.15, .1, 1)), turned([(.0130, .0050), (.0230, .0062), (.0270, .0040), (.0275, 0)], 9, TIRE, at, (-.15, .1, 1))]
    return out


def face(x, z, d=0.0):
    """A point on the upright plane of grille and lamps, d ahead of it. It is bowed like the bonnet's edge."""
    return Vector((x, FRONT + .002 - BOW_F(abs(x)) + d, z))


class Corner:
    """The glass of a lamp that turns around a corner of the car: a line seen from above, given at its lower and at its upper edge. t counts the points of that line:
    1.5 lies halfway between the second and the third. side: 1 if the line runs clockwise as one looks down on it, or -1."""
    skin = None

    def __init__(self, low, high, z0, z1, side=1):
        self.low, self.high, self.z0, self.z1, self.side = [Vector(p) for p in low], [Vector(p) for p in high], z0, z1, side

    def __call__(self, t, z, d=0.0):
        i = min(max(int(t), 0), len(self.low) - 2)
        k = (z - self.z0) / (self.z1 - self.z0)
        p = self.low[i] + (self.low[i + 1] - self.low[i]) * (t - i)
        p = p.lerp(self.high[i] + (self.high[i + 1] - self.high[i]) * (t - i), k)

        def out(j):
            e = (self.low[j + 1] - self.low[j]).normalized()
            return Vector((-e.y, e.x)) * self.side
        n = out(i)
        if abs(t - i) < 1e-6 and i:
            n = (n + out(i - 1)).normalized()
        elif abs(t - i - 1) < 1e-6 and i < len(self.low) - 2:
            n = (n + out(i + 1)).normalized()
        return Vector((p.x + n.x * d, p.y + n.y * d, z))


def backing(board, ts, zs, materials, d, light):
    """The smooth glass of a whole lamp in one sheet, its fields in their colours (materials: a row for each field of `zs` from below, one for each of `ts`). The flutes of `pressed` lie
    over it, close by only. In one sheet, because the version for 16 to 68 m drops small loose pieces: the white field was gone."""
    look = board((ts[0] + ts[1]) / 2, zs[0], 0) - board((ts[0] + ts[1]) / 2, zs[0], .05)
    o = sheet([[board(t, z, d) for z in zs] for t in ts], materials[0][0], look)
    kinds = [materials[0][0]] + sorted({m for row in materials for m in row} - {materials[0][0]})
    for m in kinds[1:]:
        o.data.materials.append(mat(m))
    for p in o.data.polygons:
        i, k = divmod(p.index, len(zs) - 1)
        p.material_index = kinds.index(materials[k][i])
    finish(o, 30)
    return dimmed(o, light)


def pressed(board, ts, z0, z1, material, d=.006, flutes=40, relief=.00016, light=.5):
    """One field of a lamp: glass over the points `ts` of a `Corner`, with fine upright flutes where it is flat. light: how much sky reaches it (see `dimmed`)."""
    us = []
    for a, b in zip(ts, ts[1:]):
        n = max(1, round(flutes * (b - a))) if b - a > .3 else 1
        us += [a + (b - a) * k / n for k in range(n)]
    us.append(ts[-1])
    look = board((ts[0] + ts[1]) / 2, z0, 0) - board((ts[0] + ts[1]) / 2, z0, .05)
    glass = badges.marked(6)(sheet)([[board(t, z, d + relief * (1 if i % 2 else -1)) for z in np.linspace(z0, z1, 5)] for i, t in enumerate(us)], material, look)
    finish(glass, 1.5)
    return [dimmed(glass, light)]


def around(board, ts, z0, z1, material, d, deep):
    """The edge of a lamp, from its face back into the body."""
    out = [sheet([[board(t, z, d), board(t, z, -deep)] for t in ts], material, (0, 0, k)) for z, k in ((z0, 1), (z1, -1))]
    for t, k in ((ts[0], 1), (ts[-1], -1)):
        near = board(t + k * .2, z0, d) - board(t, z0, d)
        out.append(sheet([[board(t, z, d), board(t, z, -deep)] for z in (z0, z1)], material, near))
    return out


LAMP_F = Corner([(.6720, 1.9030), (.7980, 1.8905), (.8110, 1.8840), (.8330, 1.8370)], [(.6720, 1.9050), (.7960, 1.8925), (.8085, 1.8855), (.8310, 1.8345)], .697, .928)
HEAD_AT, LAMP_Z = (.5480, .8120), (.7065, .8060, .9140)


def front(parts, skin):
    board = Board(face, -1)
    edge = lambda *b: [tuple(p[:2]) for p in resample([Vector(p) for p in box_of(*b)], .0515)]
    # The grille: sixteen slots between flat bars. Behind it is nothing but darkness.
    slots = [slab_of(.0340, .2060, .0120, 3, (k + .5) * .0512, .8085) for k in range(-8, 8)]
    parts.append(badges.plate(board, [edge(-.4210, .4210, .6960, .9250), *slots], SATIN, -.016, 0))
    parts.append(dimmed(sheet([[face(u, z_, -.034) for z_ in (.690, .930)] for u in np.linspace(-.44, .44, 7)], TIRE, (0, -1, 0)), .08))
    right = []
    x, z = HEAD_AT
    tilt, at = Vector((.055, 1, 0)), face(x, z)
    # Panel, bowl and glass of a headlamp are marked like emblems, or the version for 16 to 68 m pulls the black ones across the glass.
    keep = badges.marked(1)
    right.append(keep(badges.plate)(board, [edge(-.6690, -.4240, .6960, .9250), badges.circle(.1060, 30, -x, z)], SATIN, -.012, 0))
    right.append(keep(turned)([(-.030, .0900), (-.0200, .0985), (-.0120, .1030), (-.0030, .1062), (.0004, .1068)], 30, SATIN, at, tilt))
    # Its flutes lie over a smooth glass.
    mid = at + Vector((0, -.0125, 0))
    rim_, glass = round_lamp(mid, .0870, LAMP, RIM, .0170, 23, .0036, tilt)
    right += [rim_, keep(turned)([(.0168 * (1 - t * t), .0868 * t) for t in (1, .82, .55, .25, 0)], 24, LAMP, mid, tilt)] + badges.marked(6)(lambda: [glass])()
    glass.data.transform(Matrix.Translation(tilt.normalized() * .0006))
    for a in (150, 268, 322):
        a = math.radians(a)
        right.append(turned([(0, .0042), (.0030, .0038), (.0032, 0)], 7, RIM, at + Vector((math.cos(a) * .0985, -.0190, math.sin(a) * .0985)), tilt))
    # The corner lamps: orange above, clear below, in a black frame.
    z0, zm, z1 = LAMP_Z
    ts = (.06, 1, 2, 2.90)
    right.append(dimmed(sheet([[LAMP_F(t, z_, 0) for z_ in (.6985, .9310)] for t in (0, 1, 2, 3)], TIRE, (0, -1, 0)), .4))
    right += [dimmed(o, .3) for o in around(LAMP_F, (0, 1, 2, 3), .6985, .9310, TIRE, 0, .060)]
    right.append(backing(LAMP_F, ts, (z0, zm, z1), [[REFLECTOR] * 3, [AMBER] * 3], .0070, .8))
    right += pressed(LAMP_F, ts, zm + .0012, z1, AMBER, .0080, 44, light=1) + pressed(LAMP_F, ts, z0, zm - .0012, PRESSED, .0080, 44, light=lambda p: .85 if p.z > .775 else .50 if p.z < .715 else .36)
    right += [dimmed(o, .4) for o in around(LAMP_F, ts, zm, z1, AMBER, .0078, .001) + around(LAMP_F, ts, z0, zm, PRESSED, .0078, .001)]
    for t, z_ in ((.16, .902), (.84, .902), (.16, .719), (.84, .719)):
        right.append(turned([(0, .0045), (.0022, .0040), (.0022, 0)], 7, RIM, LAMP_F(t, z_, .0078), (.1, 1, 0)))
    # The folded edge below: painted under the corner lamps, black from there on.
    shelf = [(.6990, -.045), (.6985, -.0050), (.6930, -.0005), (.6850, -.0020), (.6800, -.0090), (.6740, -.0105), (.6700, -.0060), (.6660, -.0090), (.6600, -.030)]
    # It runs on around the corner and ends as the crease of the wing.
    way = [(Vector((x_, FRONT + .002 - BOW_F(x_))), 0) for x_ in np.linspace(.670, .792, 6)] + [(Vector(p), dz) for p, dz in (((.8120, 1.8770), .002), ((.8220, 1.8660), .005), ((.8290, 1.8500), .009), ((.8360, 1.8280), .014), ((.8425, 1.8050), .018))]
    rows = []
    for i, (p, dz) in enumerate(way):
        t = (way[min(i + 1, len(way) - 1)][0] - way[max(i - 1, 0)][0]).normalized()
        back = .006 if i == len(way) - 1 else 0
        rows.append([Vector((p.x - t.y * (d - back), p.y + t.x * (d - back), z_ - dz)) for z_, d in shelf])
    right.append(sheet(rows, PAINT, (-.3, -1, 0)))
    right.append(dimmed(sheet([[Vector((x_, FRONT - BOW_F(x_) - DEEP_F + .0020, z_)) for z_ in (.694, .9300)] for x_ in (.800, .822, .838)], TIRE, (0, -1, 0)), .3))
    parts += both(right)
    for a, b in ((-.6660, -.4240), (-.4210, .4210), (.4240, .6660)):
        parts.append(sheet([[face(x_, z_, d) for z_, d in shelf] for x_ in np.linspace(a, b, max(4, round((b - a) / .07)))], SATIN, (0, -1, 0)))
        for x_ in ((a + .04, b - .04) if abs(a + b) > .1 else (-.36, .36)):
            parts.append(turned([(0, .0060), (.0030, .0055), (.0032, 0)], 7, TIRE, face(x_, .6895, 0), (0, 1, 0)))
    parts += letters(Board(on(skin, FROM_FRONT), -1), [-.402, -.318, -.233, -.142, -.057, .075, .157, .238, .318, .400], .9690, .0350)


# The maker's wide capitals, drawn with one pen in a box 1 high: lines of its middle, and how wide each is.
PEN = .205
GLYPHS = {"R": ([[(0, -.5), (0, .4), (.90, .4), (.98, .31), (.98, .03), (.90, -.06), (.10, -.06)], [(.66, -.06), (.90, -.13), (.98, -.26), (.98, -.5)]], .98),
          "A": ([[(-.03, -.5), (.42, .41), (.60, .41), (1.05, -.5)], [(.22, -.24), (.80, -.24)]], 1.02), "N": ([[(0, -.5), (0, .38), (.16, .38), (.86, -.38), (1.02, -.38), (1.02, .5)]], 1.02),
          "G": ([[(.98, .22), (.98, .32), (.90, .4), (.08, .4), (0, .32), (0, -.32), (.08, -.4), (.90, -.4), (.98, -.32), (.98, .0), (.52, .0)]], .98), "E": ([[(.96, .4), (0, .4), (0, -.4), (.96, -.4)], [(.10, 0), (.88, 0)]], .96),
          "O": ([[(.10, .4), (0, .30), (0, -.30), (.10, -.4), (.92, -.4), (1.02, -.30), (1.02, .30), (.92, .4)]], 1.02), "V": ([[(-.03, .5), (.43, -.40), (.61, -.40), (1.07, .5)]], 1.04)}


@badges.emblem
def letters(place, xs, y, h=.0400, material=PLATE, text="RANGEROVER", z0=-.0010, z1=.0016):
    """The name, letter by letter with wide gaps, as it stands on the bonnet and on the tail. The letters are white on dark paint; pale cars had black ones, which one model for all paints
    can't know, so each has a dark edge 2.8 mm wide that shows on pale paint only."""
    out = []
    for c, x in zip(text, xs):
        lines_, w = GLYPHS[c]
        for k, line in enumerate(lines_):
            path = [(x + (u - w / 2) * h, y + v * h) for u, v in line]
            out += [badges.stroke(place, path, PEN * h, material, z0, z1 + k * .0001, c == "O"), badges.stroke(place, path, PEN * h + .0056, TIRE, z0, z1 - .0008, c == "O")]
    return out


# --- Bumpers --------------------------------------------------------------------------------------

def ends(profile, x0, tip, lean, k=1):
    """A moulded cap on the end of a bumper: the section `profile` (y, z) from x0 outwards to a flat end that slants back by `lean`, with narrow bevels. k: 1 at the front, -1 behind."""
    far = max(y * k for y, _ in profile)
    mid = Vector((sum(y for y, _ in profile) / len(profile), sum(z for _, z in profile) / len(profile)))
    tip_ = lambda y: tip + (far - y * k) * lean

    def ring_(x, inset):
        out = []
        for y, z in profile:
            p = Vector((y, z))
            p = p + (mid - p).normalized() * inset
            out.append(Vector((x(y) if callable(x) else x, p.x, p.y)))
        return out
    rows = [ring_(x0, .012), ring_(x0 + .004, .002), ring_(x0 + .012, 0), ring_(lambda y: tip_(y) - .012, 0), ring_(lambda y: tip_(y) - .003, .004), ring_(lambda y: tip_(y), .012)]
    o = make("cap", [p for r in rows for p in r], [[i * len(profile) + j, i * len(profile) + (j + 1) % len(profile), (i + 1) * len(profile) + (j + 1) % len(profile), (i + 1) * len(profile) + j] for i in range(len(rows) - 1) for j in range(len(profile))]
             + [list(range(len(profile))), list(range((len(rows) - 1) * len(profile), len(rows) * len(profile)))], TIRE)
    solid(o)
    finish(o, 15)
    return o


CAP_F = [(1.888, .6790), (1.9610, .6740), (1.9970, .6480), (2.0010, .6020), (1.9490, .5350), (1.8560, .5265), (1.8510, .5450)]
CAP_B = [(-2.328, .694), (-2.386, .694), (-2.424, .690), (-2.4350, .680), (-2.4370, .630), (-2.4300, .608), (-2.408, .583), (-2.383, .567), (-2.328, .557)]
BEAM_F = [(.670, 1.9890), (.56, 2.0020), (.40, 2.0115), (.20, 2.0180), (0, 2.0200)]
BEAM_B = [(.715, -2.4290), (.35, -2.4410), (0, -2.4450)]


def bumpers(parts, level=None):
    """Two beams of pressed steel in satin black with caps of black plastic: the front one is flat on top and drawn in below its edge, the rear one is rounded."""
    fore_ = [(.6530, .110), (.6600, .066), (.6605, .020), (.6560, .0070), (.6440, .0010), (.6300, 0), (.6180, .0030), (.5400, .0560), (.5330, .0640), (.5330, .110)]
    aft = [(.6540, .090), (.6560, .040), (.6500, .0160), (.6360, .0030), (.6180, 0), (.5980, .0030), (.5780, .0170), (.5660, .0400), (.5660, .090)]
    if level:
        k = 2 if level == "far" else 3
        return [wrap(plan([BEAM_F[i] for i in (0, 2, 4)], 0), [fore_[i] for i in (0, 2, 5, 9)], SATIN), wrap(plan([BEAM_B[i] for i in (0, 2)], 0), [aft[i] for i in (0, 2, 5, 8)], SATIN)] + \
            both([ends([CAP_F[i] for i in (0, 2, 3, 4, 5)], .655, .7970, .25), ends([CAP_B[i] for i in (0, 2, 4, 6, 8)], .698, .8480, .12, -1)])
    for o in (wrap(plan(BEAM_F, 2), fore_, SATIN), wrap(plan(BEAM_B, 2), aft, SATIN)):
        finish(o, 40)
        parts.append(o)
    right = [ends(CAP_F, .655, .7970, .25), ends(CAP_B, .698, .8480, .12, -1)]
    right.append(turned([(-.002, .0110), (.004, .0105), (.007, .0060), (.0072, 0)], 8, RIM, (.772, -2.405, .6910), (0, -.15, 1)))
    # Holes for the jack in the front beam, rings to tie the car down.
    right.append(turned([(0, .0085), (.0006, .0080), (.0006, 0)], 9, TIRE, (.155, 1.9880, .6608), (0, 0, 1)))
    for at, w, h in (((.285, 1.948, .505), .024, .027), ((.515, -2.290, .450), .018, .032)):
        ring_ = [Vector(at) + Vector((math.cos(a) * w, 0, math.sin(a) * h)) for a in np.linspace(0, math.tau, 13)[:-1]]
        right.append(badges.marked(6)(tube)(ring_, .0062, TIRE, 6, True))
    # The rear ones hang on a small arm of the frame, which goes with them from 16 m on.
    right.append(badges.marked(6)(box)((.470, -2.285, .4850), (.120, .030, .012), TIRE, 0))
    parts += both(right)
    parts.append(turned([(0, .0100), (.0006, .0095), (.0006, 0)], 9, TIRE, (-.037, 2.0195, .6250), (0, 1, 0)))
    at = Vector((0, 1.9900, .4700))
    parts += number_plate(at, False, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    for s in SIDES:
        parts.append(box((s * .130, 1.9760, .5150), (.026, .006, .070), TIRE, 0))


# --- The tail --------------------------------------------------------------------------------------

LAMP_B = Corner([(.7080, -2.3450), (.8450, -2.3300), (.8530, -2.3210), (.8620, -2.2240)], [(.7090, -2.3625), (.8480, -2.3490), (.8565, -2.3390), (.8640, -2.2370)], .7250, .9510, -1)


def tail(parts, skin):
    put = on(skin, FROM_BACK)
    board = Board(put)
    # The lamps, in the order of the last two-door cars: red all around, orange outside, white inside.
    right = [sheet([[LAMP_B(t, z, 0) for z in (.7250, .9510)] for t in (0, 1, 2, 3)], TIRE, (0, 1, 0))] + [dimmed(o, .35) for o in around(LAMP_B, (0, 1, 2, 3), .7250, .9510, TAIL, .0060, .055)]
    a, m, b = .03, .590, 2.96
    right.append(backing(LAMP_B, (a, m, 1, 2, b), (.7280, .7890, .8440, .8935, .9480), [[TAIL] * 4, [TAIL, AMBER, TAIL, TAIL], [REFLECTOR, AMBER, TAIL, TAIL], [TAIL] * 4], .0074, lambda p: .45 if p.y < -2.335 else .85))
    for ts, z0, z1, material in (((a, 1), .8940, .9480, TAIL), ((a, m - .012), .8445, .8930, PRESSED), ((m, 1), .7895, .8930, AMBER), ((a, m - .012), .7895, .8435, TAIL), ((a, 1), .7280, .7885, TAIL), ((1, 2, b), .7280, .9480, TAIL)):
        right += pressed(LAMP_B, ts, z0, z1, material, .0085, light=.60 if material == PRESSED else .45 if material == AMBER else .85 if len(ts) > 2 else .38)
    right.append(sheet([[LAMP_B(t, z, d) for z, d in ((.7250, .0050), (.7280, .0066), (.9480, .0066), (.9510, .0050))] for t in (0, 1, 2, 3)], RED, (0, 1, 0)))
    dimmed(right[-1], .3)
    for t, z in ((.10, .938), (.90, .938), (.10, .738), (.90, .738), (.22, .738)):
        right.append(turned([(0, .0042), (.0022, .0038), (.0022, 0)], 7, RIM, LAMP_B(t, z, .0084), (.1, -1, 0)))
    # The joints of the lower tailgate, and the painted ledge under the lamps.
    right.append(gap(skin, [(.7020, 1.1540), (.7030, 1.06), (.7010, .9740)], .0060, FROM_BACK))
    right.append(gap(skin, [(.7000, .9580), (.7000, .7100)], .0060, FROM_BACK))
    # The hinges of the upper one, each with two screws.
    right.append(badges.plate(board, [(.6270, 1.5330), (.6590, 1.5330), (.6475, 1.6430), (.6155, 1.6430)], TIRE, -.001, .0070))
    dimmed(right[-1], .5)
    for z, x in ((1.5560, .6395), (1.6160, .6335)):
        at, nor, _ = FROM_BACK.shoot(skin, (x, z))
        right.append(turned([(.006, .0062), (.0095, .0055), (.0100, 0)], 7, TIRE, at, nor))
    at = FROM_BACK.shoot(skin, (.627, 1.6480))[0]
    right.append(tube([at + Vector((-.022, -.006, .003)), at + Vector((.022, -.005, 0))], .0070, SATIN, 7))
    right.append(gap(skin, [(.702, 1.168), (.6495, 1.652)], .0060, FROM_BACK, .0012, .04))
    parts += both(right)
    parts.append(gap(skin, [(x, 1.6500) for x in np.linspace(-.650, .650, 13)], .0070, FROM_BACK, .0012, .06))
    parts.append(gap(skin, [(x, 1.1660) for x in np.linspace(-.700, .700, 15)], .0120, FROM_BACK, .0016, .06))
    # The handle stands on the foot of the window like a small bridge, with the lock in its middle.
    place = badges.spot(skin, FROM_BACK, (0, 1.1990))
    parts.append(badges.plate(place, [[(-.136, -.0200), (.136, -.0200), (.128, -.0060), (.094, .0230), (-.094, .0230), (-.128, -.0060)], [(-.100, -.0150), (-.030, -.0150), (-.030, .0060), (-.078, .0060)], [(.030, -.0150), (.100, -.0150), (.078, .0060), (.030, .0060)]], SATIN, 0, .0300))
    parts.append(badges.plate(place, [(-.104, -.0160), (.104, -.0160), (.080, .0070), (-.080, .0070)], TIRE, 0, .0035))
    parts.append(turned([(.029, .0125), (.0315, .0115), (.0320, 0)], 12, RIM, place(0, .0090), place.out))
    # Its wiper hangs from the edge of the roof and rests along the top of the glass.
    foot, _, _ = FROM_BACK.shoot(skin, (.100, 1.6600))
    top_ = foot + Vector((0, -.030, .024))
    p = lambda x, z, d: put(x, z, d) + Vector((0, 0, d * .5))
    parts += [turned([(-.010, .0140), (.030, .0130), (.036, .008), (.037, 0)], 10, TIRE, foot, (0, -1, .5)), tube([top_ + Vector((.012, 0, .003)), top_, top_.lerp(p(-.150, 1.5980, .024), .4) + Vector((0, -.006, .004)), p(-.150, 1.5980, .024)], .0062, TIRE, 6),
              tube([p(x, z, .011) for x, z in ((-.390, 1.5500), (-.27, 1.5740), (-.150, 1.5910), (-.05, 1.6000), (.030, 1.6020))], .0062, TIRE, 5), tube([p(x, z, .019) for x, z in ((-.300, 1.5720), (-.150, 1.5940), (-.030, 1.6040))], .0042, TIRE, 4)]
    # The plate, two small lamps under the lip above it, and the name.
    at = put(0, .8350, .0110)
    parts += number_plate(at, True, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    for s in SIDES:
        at = put(s * .135, .9450, 0)
        parts += [box(at + Vector((0, -.012, .006)), (.076, .030, .018), TIRE, .004, 1), box(at + Vector((0, -.012, -.004)), (.052, .016, .005), PLATE, .0015, 1)]
    parts += letters(board, [-.395, -.313, -.227, -.137, -.050, .078, .160, .246, .320, .405], 1.0700, .0365)


# --- Below the floor ---------------------------------------------------------------------------------

def spring(at, r, high, turns=5):
    """A coil spring."""
    return tube([Vector(at) + Vector((math.cos(a) * r, math.sin(a) * r, high * a / (math.tau * turns))) for a in np.linspace(0, math.tau * turns, turns * 9 + 1)], .0070, PLASTIC, 5)


def axle_(y, k):
    """A live axle: a tube from wheel to wheel, the round housing of the differential on the right of the middle with its nose towards the gearbox (k: 1 if that lies ahead), and a coil spring on each side."""
    z, x = RADIUS, .205
    out = [tube([(-.640, y, z), (.640, y, z)], .0430, PLASTIC, 10), turned([(-.125, .030), (-.110, .085), (-.060, .140), (0, .156), (.050, .146), (.085, .110), (.105, .045), (.106, 0)], 14, PLASTIC, (x, y, z), (0, -k, 0)),
           turned([(.060, .100), (.120, .070), (.210, .048), (.215, .052), (.228, .052), (.228, 0)], 12, PLASTIC, (x, y, z), (0, k, .10))]
    for s in SIDES:
        out += [turned([(-.060, .045), (-.040, .078), (.000, .088), (.030, .088), (.034, .145), (.046, .145), (.046, 0)], 14, PLASTIC, (s * .570, y, z), (s, 0, 0)), spring((s * .445, y, z + .040), .062, .170),
                box((s * .445, y, z + .036), (.140, .150, .012), PLASTIC, .003, 1), tube([(s * .500, y + k * .090, z + .010), (s * .480, y + k * .130, .575)], .0220, PLASTIC, 7)]
    return out


def underneath(parts):
    """What one sees below a car that stands this high: the frame, both axles on coil springs, gearbox and propeller shafts, all on the car's right, the tank behind the rear axle, and the exhaust on the left."""
    for s in SIDES:
        x = s * .395
        # The side members rise over both axles.
        line = [(1.830, .525), (1.560, .535), (1.420, .548), (1.120, .548), (.940, .500), (-.880, .500), (-1.080, .548), (-1.440, .548), (-1.640, .520), (-2.300, .520)]
        rows = [[Vector((x + dx, y, max(z + dz, z - .050))) for dx, dz in ((-.034, .055), (-.034, -.048), (.034, -.048), (.034, .055), (-.034, .055))] for y, z in line]
        rail_ = sheet(rows, TIRE, (0, 0, 1))
        solid(rail_)
        finish(rail_, 30)
        parts.append(rail_)
        # Arms that lead the axles: forwards from the gearbox to the front one, back to the rear one.
        parts += [tube([(s * .470, 1.330, .335), (s * .440, 1.000, .350), (s * .400, .430, .445)], .0230, PLASTIC, 7), tube([(s * .455, -1.250, .325), (s * .420, -.480, .450)], .0220, PLASTIC, 7)]
        # The black sheet ahead of the front wheel hangs a hand's breadth below the wing.
        edge = lambda y: WIDTH(y) - .080      # behind the lower edge of the wing
        parts.append(sheet([[Vector(((u or edge(y)) * s, y, z)) for y, z in ((1.690, .560), (1.694, .500), (1.716, .474), (1.760, .470), (1.810, .492), (1.850, .540))] for u in (.470, .640, 0)], TIRE, (0, 0, 1)))
        parts.append(sheet([[Vector((edge(y) * s, y, z)) for y, z in ((1.690, .560), (1.694, .500), (1.716, .474), (1.760, .470), (1.810, .492), (1.850, .540))], [Vector((edge(y) * s, y, .560)) for y in (1.690, 1.694, 1.716, 1.760, 1.810, 1.850)]], TIRE, (-s, 0, 0)))
    for y, z, h in ((1.800, .520, .080), (.420, .480, .070), (-.560, .480, .070), (-1.680, .520, .070), (-2.250, .520, .090)):
        parts.append(box((0, y, z), (.760, .070, h), TIRE, 0))
    parts += axle_(AXLE, -1) + axle_(-AXLE, 1)
    # The steering: one rod behind the front axle and one ahead of it.
    parts += [tube([(-.590, 1.135, .345), (.590, 1.135, .345)], .0150, PLASTIC, 7), tube([(-.400, 1.440, .430), (.560, 1.420, .375), (.590, 1.290, .372)], .0150, PLASTIC, 7), box((-.400, 1.450, .475), (.090, .130, .100), PLASTIC, .012, 1)]
    # Sump, gearbox and the transfer box between the shafts.
    parts += [box((.000, 1.080, .480), (.280, .560, .170), SLATE, .030, 2), box((.000, .480, .500), (.300, .700, .170), SLATE, .050, 2), box((.060, -.060, .470), (.420, .400, .230), SLATE, .050, 2)]
    for a, b in (((.190, .150, .430), (.205, 1.050, .375)), ((.110, -.280, .440), (.205, -1.030, .375))):
        a, b = Vector(a), Vector(b)
        parts.append(tube([a, b], .0270, PLASTIC, 9))
        for p in (a, b):
            parts.append(turned([(-.038, .030), (-.030, .046), (.030, .046), (.038, .030)], 9, PLASTIC, p, b - a))
    # The tank, and a shield with holes for the hooks of the jack.
    parts.append(box((.145, -1.965, .530), (.900, .500, .110), TIRE, .030, 2))
    parts += both([box((.690, -1.838, .355), (.290, .008, .300), TIRE, .002, 1, rot=(-.03, 0, 0)), box((.690, -1.810, .505), (.280, .060, .020), TIRE, 0)])
    parts += exhaust()


@badges.marked(1)
def exhaust():
    """Down the left side, over the rear axle, and out through two short pipes behind the left wheel. Marked like an emblem, or the version for 16 to 68 m flattens it."""
    out = [tube([(-.215, 1.150, .480), (-.260, .850, .440), (-.290, .300, .420), (-.300, -.200, .420)], .0270, STEEL, 8), tube([(-.300, -.780, .420), (-.300, -1.020, .440), (-.300, -1.160, .505), (-.300, -1.400, .510), (-.335, -1.620, .480), (-.380, -1.860, .490), (-.450, -2.010, .503)], .0250, STEEL, 8)]
    oval = lambda c, u, a, b, k, n=16: [Vector(c) + Vector((0, math.cos(t) * a * k, math.sin(t) * b * k)) + Vector((u, 0, 0)) for t in np.linspace(0, math.tau, n + 1)]
    body = sheet([[Vector((-.300 + math.cos(t) * .095, y, .420 + math.sin(t) * .062)) * 1 if k else Vector((-.300, y, .420)) for t in np.linspace(0, math.tau, 13)] for y, k in ((-.170, 0), (-.180, 1), (-.790, 1), (-.800, 0))], STEEL, (0, 0, 1))
    # The last silencer is a flat oval that lies aslant behind the left wheel, and its two pipes point outwards and back (traced in two photos from behind).
    along, over_ = Vector((-.765, -.644, 0)), Vector((.644, -.765, 0))
    c = Vector((-.672, -2.196, .5030))
    rows = []
    for d, k in ((.006, .02), (.002, .80), (-.002, .88), (.012, .90), (.014, 1.03), (.002, 1.06), (-.006, 1), (-.270, 1), (-.300, .86), (-.310, .40)):
        rows.append([c + along * d + over_ * math.cos(t) * .112 * k + Vector((0, 0, math.sin(t) * .047 * k)) for t in np.linspace(0, math.tau, 19)])
    rear = sheet(rows, STEEL, (0, 0, 1))
    for o in (body, rear):
        solid(o)
        finish(o, 40)
        out.append(dimmed(o, .8))
    for d, far in ((.046, .225), (-.046, .196)):
        at = c + over_ * d + Vector((0, 0, .004))
        out += [dimmed(turned([(0, .0250), (far, .0250), (far + .001, .0236), (far, .0222)], 14, STEEL, at, along), .7), turned([(far, .0222), (.060, .0220), (.060, 0)], 14, TIRE, at, along)]
    return out


# --- The wheel -----------------------------------------------------------------------------------

def rostyle():
    """The pressed disc: five ridges that run out from the hub like a flower's petals, and between them deep pockets, each with a nut and a slot."""
    ridge = Curve((.034, .0905), (.050, .0895), (.072, .0835), (.100, .0700), (.125, .0565), (.145, .0470), (.160, .0405), (.170, .0365), (.179, .0320))
    floor = Curve((.050, .0895), (.058, .0800), (.066, .0520), (.073, .0425), (.090, .0390), (.157, .0385))
    half = Curve((.050, .0040), (.060, .0120), (.073, .0205), (.088, .0275), (.106, .0325), (.126, .0365), (.143, .0365), (.157, .0300), (.166, .0220))
    rs = [.034, .050, .059, .067, .076, .090, .108, .127, .145, .157, .164, .179]
    vs, fs, light_, n = [], [], [], 7 * 5
    for r in rs:
        deep = .058 < r < .160
        for s in range(5):
            w = half(r) / r
            for i, (a, low) in enumerate(((-math.pi / 5, 0), (-w - .0085 / r, 0), (-w, 1), (-w * .36, 1), (w * .36, 1), (w, 1), (w + .0085 / r, 0))):
                a += (math.tau / 35 * (i - 3.5) - a) * smooth(.157, .172, r)      # an even rim, or its outline looks dented
                light_.append(.10 + .34 * smooth(.070, .150, r) if low and deep else 1)
                x = floor(r) if low and deep else ridge(r) - (.0022 if not low and a != -math.pi / 5 and deep else 0)
                vs.append(polar(x, r, a + math.tau * s / 5))
    for j in range(len(rs) - 1):
        fs += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    o = mesh(vs, fs, [STEEL] * len(fs))
    if sum(f.normal.x * f.area for f in o.data.polygons) < 0:
        o.data.flip_normals()
    # The pockets are in shade where the nuts sit.
    out = [dimmed(o, light_)]
    for s in range(5):
        a = math.tau * s / 5
        out.append(sheet([[polar(.0393, r, a + u / .145) for r in (.1385, .1520)] for u in (-.0225, -.0075, .0075, .0225)], TIRE, (-1, 0, 0)))
        out.append(turned([(-.002, .0140), (.0120, .0135), (.0165, .0080), (.0170, 0)], 6, STEEL, polar(.0390, .0826, a), (1, 0, 0)))
    return out


def wheel():
    """The Rostyle wheel, sprayed silver, with a 205 R 16 tyre."""
    tyre = [(.0790, .2130), (.0905, .2270), (.1010, .2500), (.1030, .2790), (.0985, .3080), (.0905, .3320), (.0800, .3495), (.0620, .3570), (.0430, .3592), (.0415, .3520), (.0345, .3520), (.0330, .3598), (-.0330, .3598), (-.0345, .3520), (-.0415, .3520), (-.0430, .3592), (-.0800, .3495), (-.1030, .2790), (-.0790, .2090)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tyre)], 26),
             spin([(.0190, .1730, None), (.0265, .1825, STEEL), (.0680, .1930, STEEL), (.0710, .2000, STEEL), (.0800, .2050, STEEL), (.0870, .2130, STEEL), (.0885, .2215, STEEL), (.0860, .2250, STEEL), (.0780, .2200, STEEL)], 30),
             spin([(.1005, 0, None), (.1005, .0310, STEEL), (.0975, .0330, STEEL), (.0900, .0335, STEEL)], 20), spin([(.0918, .0330, None), (.0912, .0358, TRIM)], 20), spin([(-.0800, .2130, None), (-.0600, .1950, TIRE), (-.0600, 0, TIRE)], 26)] + rostyle()
    for o in parts:
        finish(o, 42)
    return join("wheel", parts)


# --- Inside ----------------------------------------------------------------------------------------

def interior(parts):
    """A plain, upright cabin: high seats in beige corduroy, a grey dashboard like a shelf with the instruments in a box on top of it, a wheel with four spokes, a black box between the seats, and two levers."""
    before, (x, y, z) = len(parts), SEAT_AT
    seats(parts, SEAT_AT, 4)
    # The bench, the tunnel and the gear lever that come with these seats belong to a low car.
    for o in parts[before + 10:]:
        bpy.data.objects.remove(o)
    del parts[before + 10:]
    for o in parts[before:]:
        for i, m in enumerate(o.data.materials):
            if m == mat(SEAT):
                o.data.materials[i] = mat(CREAM)
    for s in SIDES:
        parts.append(box((s * x, y + .030, .690), (.440, .440, .150), TIRE, .020, 1))
    steering(parts, SEAT_AT, [.20, math.pi - .20, -1.02, math.pi + 1.02])
    wheel_ = Matrix.Translation((-x, y + .312, z + .338)) @ Matrix.Rotation(1.16, 4, "X")
    pad = box((0, -.010, .020), (.150, .118, .030), SLATE, .010, 2)
    pad.data.transform(wheel_)
    parts.append(pad)
    # The dashboard.
    rows = [[Vector((u, yy, zz)) for yy, zz in ((.700, 1.110), (.560, 1.142), (.440, 1.146), (.398, 1.134), (.385, 1.108), (.395, 1.060), (.440, 1.000), (.470, .940), (.600, .900))] for u in (-.800, -.27, .27, .800)]
    dash = sheet(rows, SLATE, (0, 1, -1))
    finish(dash, 35)
    parts.append(dash)
    parts += [box((-x, .470, 1.196), (.365, .170, .128), SLATE, .018, 2, rot=(.14, 0, 0)), box((-x, .3835, 1.190), (.318, .006, .098), INK, .003, 1, rot=(.14, 0, 0)), box((.000, .440, .860), (.270, .150, .330), SLATE, .020, 2), box((.000, .384, 1.066), (.300, .024, .056), TRIM, .004, 1),
              box((.480, .385, 1.060), (.380, .016, .060), TRIM, .006, 1), box((0, .220, .620), (.330, .900, .090), TIRE, .030, 2)]
    for u in (-.082, .082):
        parts.append(turned([(0, .0440), (.0030, .0440), (.0040, .0370), (.0015, 0)], 18, TRIM, (-x + u, .3800, 1.1910), (0, -1, .14)))
    # The box with the arm rest, a hand brake beside it, the two levers with their gaiters.
    parts += [box((0, -.250, .770), (.214, .460, .300), TIRE, .012, 1), box((0, -.250, .934), (.218, .466, .032), TRIM, .012, 2),
              tube([(-.005, .215, .660), (.000, .190, .790), (.000, .120, .960)], .0085, TRIM, 7), turned([(-.022, .012), (-.010, .022), (.012, .022), (.022, 0)], 12, TIRE, (.000, .113, .972), (0, -.3, 1)), box((0, .215, .690), (.150, .180, .070), TIRE, .030, 2, taper=(.55, .55)),
              tube([(.075, .110, .660), (.078, .095, .785)], .0070, TRIM, 6), turned([(-.016, .012), (-.008, .019), (.008, .019), (.014, 0)], 10, TIRE, (.078, .093, .795), (0, -.2, 1))]
    # The bench stands higher than the front seats.
    parts += [box((0, -.935, .845), (1.300, .480, .170), CREAM, .050, 3), box((0, -1.195, 1.115), (1.290, .130, .500), CREAM, .050, 3, rot=(.20, 0, 0)), box((0, -1.262, 1.105), (1.240, .014, .460), TIRE, .006, 1, rot=(.20, 0, 0))]
    CAR.beside_wheels(parts, wider(ARCH_B))
    parts += looking_glass(.185, 1.585, (0, 1.578)) + [tube([(0, .195, 1.600), (0, .175, 1.630), (0, .152, 1.718)], .0070, TRIM, 6)]
    for s in SIDES:
        parts.append(box((s * .350, .090, 1.678), (.420, .140, .014), SLATE, .005, 1, rot=(-.16, 0, 0)))


# --- From afar -----------------------------------------------------------------------------------

def traffic(level):
    """The bodies for 68 m and more: the same lines with few points, the glasshouse in black, and everything that makes the face as colours on them."""
    far = level == "far"
    stations = [REAR, -2.345, -2.10, -1.20, .18, .62, .92, 1.45, 1.80, 1.90, FRONT] if far else [REAR, -2.10, -1.20, .18, .75, 1.55, 1.86, FRONT]
    parts, hull = light(COACH, level, stations, CAR.arches, [], (), CAR.inner + .01, CAR.sill)
    blacken(hull, black, SATIN)
    flat = lambda frame, outline, material, d=.005: parts.append(decal(hull, frame, outline, material, d))
    flat(FROM_FRONT, CAR.screen, GLASS, .006)
    flat(FROM_BACK, CAR.backlight, GLASS, .006)
    flat(FROM_FRONT, box_of(-.668, .668, .690, .934), TIRE, .004)
    # The facets of the left side are not those of the right one mirrored, so each side gets patches of its own.
    for s, f in ((1, SIDE_R), (-1, SIDE_L)):
        for line in ([(-.618, 1.646), (.170, 1.632), (.385, 1.262), (.345, 1.183), (-.562, 1.183)], [(-1.680, 1.628), (-.728, 1.646), (-.666, 1.187), (-1.922, 1.190)]):
            flat(f, line, GLASS, .006)
        over_ = lambda frame, outline, material, d=.006: flat(frame, [(p[0] * s, p[1]) for p in outline], material, d)
        n = 10 if far else 6
        over_(FROM_FRONT, [(HEAD_AT[0] + .092 * math.cos(a), HEAD_AT[1] + .092 * math.sin(a)) for a in np.linspace(0, math.tau, n, False)], LAMP, .010)
        over_(FROM_FRONT, box_of(.676, .822, .809, .926), AMBER)
        over_(FROM_FRONT, box_of(.676, .822, .700, .809), REFLECTOR)
        for x0, x1, z0, z1, m in ((.706, .852, .893, .951, TAIL), (.706, .790, .843, .893, REFLECTOR), (.790, .852, .790, .893, AMBER), (.706, .790, .790, .843, TAIL), (.706, .852, .725, .790, TAIL)) if far else ((.706, .852, .725, .795, TAIL), (.706, .790, .795, .951, TAIL), (.790, .852, .795, .951, AMBER)):
            over_(FROM_BACK, box_of(x0, x1, z0, z1), m)
        if far:
            flat(f, [(-2.40, .725), (-2.255, .725), (-2.262, .951), (-2.40, .951)], TAIL, .005)
            parts += [box((s * .950, .430, 1.204), (.170, .060, .120), SATIN), box((s * .690, -1.838, .355), (.290, .010, .300), TIRE)]
    parts += [box((0, 1.990, .470), (.470, .012, .100), TRIM), decal(hull, FROM_BACK, box_of(-.235, .235, .785, .885), TRIM, .006)]
    if far:
        parts += [box((0, s * AXLE, .360), (1.28, .086, .086), TIRE) for s in (1, -1)] + [box((.205, s * AXLE, .360), (.22, .26, .26), TIRE) for s in (1, -1)]
    # The kit's light wheels are open towards the middle of the car, and one looks under this one.
    parts += [turned([(0, .315), (.0005, 0)], 10 if far else 8, TIRE, (s * .665, k * AXLE, RADIUS), (-s, 0, 0)) for s in SIDES for k in (1, -1)]
    return [o for o in parts if o] + bumpers([], level)


def build():
    parts, panes = [], []
    skin, screen = shell(parts, panes)
    parts += both(sides(skin)) + lid(skin, screen) + mirrors()
    filler(parts, skin)
    front(parts, skin)
    tail(parts, skin)
    bumpers(parts)
    underneath(parts)
    interior(parts)
    # A silver plate on each side of the cowl.
    for f in (SIDE_R, SIDE_L):
        parts += badges.label(badges.spot(skin, f, (.7100, 1.0055)), .2160, .0250, "RANGE ROVER", TRIM, RIM, .0135, .176, lift=.0030, spacing=1.25)
    for o in parts:
        if len(o.data.polygons) > 3 and not any(p.use_smooth for p in o.data.polygons):
            finish(o, 40)
    return done(parts, panes, wheel())


def bright(p):
    """The least light of the sky: the hollow of the filler is a wide one, and the small painted hinges of doors and bonnet came out black."""
    if p.x > .80 and -2.10 < p.y < -1.94 and .722 < p.z < .956:
        return .78
    # The wheel is shaded as if the street lay at the height of its hub, which left a dark band across it that turned with it. Nothing of the body is there.
    if abs(p.x) < .106 and p.y * p.y + min(p.z, .36) ** 2 < .1314 and p.z < .3615:
        r = math.hypot(p.y, p.z)
        return 0 if p.x < 0 else .54 if r > .215 or p.x > .090 or r < .181 and p.x > .030 else .06 + .46 * smooth(.02, .085, p.x)
    door = abs(p.x) > .80 and .525 < p.y < .575 and (.965 < p.z < 1.050 or .580 < p.z < .670)
    return .85 if door or (.540 < abs(p.x) < .615 and .905 < p.y < .950 and p.z > 1.0) else 0


if __name__ == "__main__":
    run(Spec("rangerover", AXLE, RADIUS, .206, TRACK, .221, lambda p: True, lift=.016, far_only=traffic, disc=STEEL, far_glass=False, bright=bright), build)
