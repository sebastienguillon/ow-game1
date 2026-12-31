"""Mid-engined V12 wedge with doors that swing up: a European car of 1984, without the wing on its tail. Run as in carkit.py.

Measured in nine photos through cameras solved together (docs/vehicles/countach.md). What makes the shape: one straight line from the nose over a flat screen
to the roof; side windows that lean in as far as they are high; wide shoulders behind them with a box for the air on each; a sunken engine lid between two
long ridges; a tail that is cut back below its six-cornered lamps; and arches of their own around all four wheels, with a black joint around each of them.
The pressing is one skin. Arches, bumper, spoiler and the air boxes are parts of their own that stand on it, as on the real car.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from coachwork import *
from grand_touring import cockpit, loft
from popup import PopUp, sheet_of

AXLE, TRACK, RADIUS = 1.225, (.766, .803), .292
SEAT_AT = (.335, .050, .252)
AHEAD = .075            # the wheel and the dash are that much further from the hips than in other cars
FRONT, REAR = 2.100, -1.972
# The photos were measured with the hubs at these heights, in front and at the rear. In the game both stand at RADIUS: `settled` lowers the body onto its wheels.
HUBS = (.2985, .314)
PLATE_TEXT = "7384 ZA 75"

# --- The shape ---------------------------------------------------------------------------------
# From above, the foot of the screen runs straight across and then back to the pillars. The stations bend along it: LAG is how far.
BEND, CORNER_X, LAG, FOOT = .441, .736, .184, 1.243


def lag(x):
    return LAG * min(max((abs(x) - BEND) / (CORNER_X - BEND), 0), 1)


def bent(y):
    """How much of their bend the stations have at y."""
    return smooth(.46, FOOT, y) if y < FOOT else 1 - smooth(FOOT, 1.72, y)


def beside(y):
    """Where the station y lies at the side of the car."""
    return y - LAG * bent(y)


ROOF = Curve((-.700, 1.032), (-.545, 1.041), (-.40, 1.050), (-.20, 1.058), (-.04, 1.060), (.12, 1.056), (.25, 1.049), (.33, 1.040), (.40, 1.029))
# The bonnet in the middle, and the top of the wings on either side of it.
HOOD = Curve((1.00, .738), (1.245, .738), (1.30, .724), (1.363, .702), (1.50, .650), (1.631, .601), (1.766, .546), (1.90, .490), (1.974, .456), (2.04, .422), (2.08, .399), (FRONT, .386))
WING = Curve((1.00, .780), (1.08, .779), (1.204, .775), (1.304, .751), (1.433, .709), (1.564, .658), (1.704, .595), (1.814, .543), (1.954, .472), (2.044, .427), (2.080, .404), (FRONT, .390))
RISE_FROM = Curve((1.06, .44), (1.24, .42), (1.363, .330), (1.50, .345), (FRONT, .440))
RISE_TO = Curve((1.06, .74), (1.24, .735), (1.363, .68), (1.60, .62), (FRONT, .62))
# Behind the roof: the floor between the two ridges, the crest of the ridges, where their inner wall stands, and the long joint outside of them.
DECK = Curve((-.700, .908), (-.618, .914), (-.612, .925), (-.572, 1.020), (-.560, 1.034), (-.545, 1.041))
LID = Curve((REAR, .782), (-1.93, .790), (-1.80, .802), (-1.36, .857), (-.700, .908))
CREST = Curve((REAR, .820), (-1.945, .827), (-1.73, .866), (-1.37, .934), (-1.23, .950), (-1.09, .970), (-.933, .990), (-.645, 1.028), (-.585, 1.036), (-.545, 1.041))
CREST_X = Curve((REAR, .452), (-1.80, .458), (-1.351, .418), (-1.291, .399), (-.933, .366), (-.645, .336), (-.545, .333))
FOOT_X = Curve((REAR, .372), (-1.42, .369), (-1.352, .366), (-1.310, .330), (-.616, .285), (-.545, .280))
JOINT = Curve((REAR, .815), (-1.95, .820), (-1.75, .862), (-1.50, .913), (-1.36, .936), (-1.10, .947), (-.90, .968), (-.66, 1.000), (-.545, 1.0165))
JOINT_X = Curve((REAR, .494), (-1.50, .491), (-1.0, .486), (-.62, .485), (-.30, .537), (.344, .520), (1.005, .789 - .012))
# The edge between flank and shoulder, which is the foot of the windows too.
BELT = Curve((REAR, .752), (-1.94, .765), (-1.75, .818), (-1.60, .856), (-1.36, .893), (-1.10, .909), (-.90, .897), (-.66, .871), (-.293, .836), (-.222, .829), (.40, .802), (1.005, .780), (1.08, .779), (1.204, .7745), (1.304, .7505),
             (1.433, .7085), (1.564, .6575), (1.704, .5945), (1.814, .5425), (1.954, .4715), (2.044, .4265), (2.080, .4035), (FRONT, .3895))
BELT_X = Curve((REAR, .795), (-1.60, .807), (-1.10, .821), (-.69, .828), (-.222, .828), (1.005, .789), (1.12, .803), (1.30, .822), (1.50, .820), (1.65, .812), (1.776, .797), (1.83, .787), (1.98, .753), (2.05, .738), (FRONT, .724))
WIDTH = Curve((REAR, .824), (-1.90, .836), (-1.68, .860), (-1.60, .869), (-1.44, .885), (-1.20, .905), (-.90, .914), (-.69, .914), (-.26, .912), (.50, .909), (1.00, .905), (1.24, .895), (1.35, .882), (1.50, .861), (1.71, .838), (1.85, .806),
              (2.00, .764), (FRONT, .734))


def bottom(y):
    mid = .127 + .015 * min(max((.69 - y) / 1.51, 0), 1)
    return mid + (.268 - mid) * smooth(1.48, 1.58, y) + (.262 - mid) * smooth(-1.46, -1.56, y)


def part(middle, front, rear):
    """A height that is measured from the road between the wheels, and as a share of the flank's height ahead of and behind them."""
    def z(y):
        f, b = smooth(1.12, 1.56, y), smooth(-1.10, -1.60, y)
        share = lambda k, low: low + (BELT(beside(y)) - low) * k
        return middle * (1 - f - b) + share(front, .268) * f + share(rear, .262) * b
    return z


def inset(front, middle, rear, high=False):
    """How far a line lies inside the widest place."""
    def x(y):
        f, b, s = smooth(1.12, 1.56, y), smooth(-.75, -1.60, y), beside(y) if high else y
        return WIDTH(s) - front * f - middle * (1 - f - b) - rear * b
    return x


def below(d_mid, d_end, share):
    """A height below the edge of the shoulder, or a share of the low nose."""
    def z(y):
        s = beside(y)
        return BELT(s) - min(d_mid + (d_end - d_mid) * max(smooth(1.0, 1.5, s), smooth(-.4, -1.5, s)), (BELT(s) - .262) * share)
    return z


def peak(y):
    s = beside(y)
    if y < -.545:
        return JOINT(y)
    if y < .46:
        return ROOF(y) - .10 * JOINT_X(y) ** 2
    return max(1.0125 - (s - .344) * (.2375 / .661), BELT(s) + .004)


def peak_x(y):
    s = beside(y)
    return JOINT_X(s) if s < 1.005 else min(BELT_X(s) - .012, JOINT_X(1.005) + (s - 1.005) * .2)


def slope(t):
    """A line between the foot of the windows (0) and the edge of the roof (1)."""
    return (lambda y: BELT(beside(y)) + (peak(y) - BELT(beside(y))) * t), (lambda y: BELT_X(beside(y)) + (peak_x(y) - BELT_X(beside(y))) * t)


def over(d):
    return lambda y: bottom(y) + d * (1 - .75 * max(smooth(1.40, 1.56, y), smooth(-1.44, -1.56, y)))


LINES = [Line(bottom, inset(.040, .210, .060), 1), Line(over(.030), inset(.033, .165, .046), 1, True), Line(over(.112), inset(.026, .114, .036), 1), Line(part(.355, .28, .30), inset(.014, .054, .026), 2, fine=True), Line(part(.460, .46, .46), inset(.005, .027, .018), 2),
         Line(part(.570, .62, .60), inset(0, .004, .008), 2, fine=True), Line(part(.665, .76, .76), inset(.001, 0, 0), 2), Line(below(.066, .046, .16), inset(.007, .002, .010, True), 2), Line(below(.021, .016, .06), inset(.018, .027, .024, True), 1, fine=True),
         Line(lambda y: BELT(beside(y)), lambda y: BELT_X(beside(y)), 1, True), Line(*slope(.33), 1, fine=True), Line(*slope(.67), 1), Line(peak, peak_x, 1, True),
         Line(lambda y: peak(y) + .10, lambda y: peak_x(y) - .07, 1)]


def screen(a, y):
    return 1.030 - (y - .371) * .3341 - .0415 * a * a - max(y - FOOT, 0)


def bonnet(a, y):
    return HOOD(y) + (WING(y) - HOOD(y)) * smooth(RISE_FROM(y) - .01, RISE_TO(y), a)


def top(x, y):
    a = abs(x)
    y = y - lag(a) * bent(y)
    if y < -.545:
        if a > JOINT_X(y) - .0005:
            return JOINT(y) + .30
        floor = DECK(y) if y > -.700 else LID(y)
        foot, wall, crest = FOOT_X(y), CREST_X(y), CREST(y)
        if a < foot:
            return floor
        edge = crest - .004
        if a < wall:
            return floor + (edge - floor) * (a - foot) / (wall - foot)
        ridge = wall + .022
        if a < ridge:
            return edge + (crest - edge) * (a - wall) / .022
        return crest + (JOINT(y) - crest) * (a - ridge) / max(JOINT_X(y) - ridge, .01)
    low = min(ROOF(y) - .10 * a * a, screen(a, y)) if y > .20 else ROOF(y) - .10 * a * a
    return low if y < 1.0 else max(low, bonnet(a, y))


def corner(y):
    if y < -.545:
        return .005
    return .012 + .024 * smooth(1.26, 1.44, y) - .016 * smooth(1.90, 2.09, y)


def columns(y):
    """Where the columns of the top lie: along the ridges behind the roof, along the edges of the bonnet in front."""
    s = y - lag(.80) * bent(y)
    xt = (peak_x(y) if y < FOOT else BELT_X(s)) - corner(y)
    even = [xt * k for k in (1, .97, .92, .85, .77, .68, .59, .49, .37, .25, .12, 0)]
    if y < -.30:
        foot, wall = FOOT_X(y), CREST_X(y)
        own = [xt, (xt * 2 + wall + .022) / 3, (xt + 2 * wall + .044) / 3, wall + .022, wall, wall - (wall - foot) * .33, wall - (wall - foot) * .67, foot, foot * .75, foot * .5, foot * .25, 0]
        k = smooth(-.32, -.52, y)
    else:
        b = min(RISE_TO(y), xt - .05)
        a = min(RISE_FROM(y) - .01, b - .12)
        own = [xt, xt - (xt - b) * .3, xt - (xt - b) * .65, b, b - (b - a) * .2, b - (b - a) * .4, b - (b - a) * .6, b - (b - a) * .8, a, a * .66, a * .33, 0]
        k = smooth(.50, 1.15, y)
    return [1 - (e + (o - e) * k) / xt for e, o in zip(even, own)]


def warp(x, y, z):
    a = abs(x)
    if .46 < y < 1.72:
        y -= lag(a) * bent(y) * smooth(.58, .72, z)
    if y > 1.50:
        # The nose ends in a slanted line behind the bumper, a little rounder towards the corners.
        f = smooth(1.60, FRONT, y)
        y -= f * (.92 * max(.386 - z, 0) + .020 * smooth(.60, .74, a) ** 2 + .008 * a * a)
    if y < -1.30:
        # Cut back below the lamps, along an edge that rises towards the sides.
        t = (-1.30 - y) / (-1.30 - REAR)
        inward = t ** 6 * np.interp(z, [.27, .60, .755], [0, 1, 0])
        y += t * max(.600 - max(z, .262), 0) / (.80 - .16 * smooth(.45, .82, a)) + .020 * smooth(-1.80, REAR, y) * smooth(.70, .83, a) ** 2
        z += float(inward) * .178 * min(a - .82, 0)
    return x, y, z


STATIONS = [*np.linspace(REAR, -1.32, 16), -1.29, *np.linspace(-1.25, -.72, 10), -.680, -.650, -.630, -.618, -.606, -.594, -.582, -.571, -.560, -.545, -.530, -.50, -.45, -.40, -.35, *np.linspace(-.30, .30, 9), .335, .36, .376, .39, .41, .44,
            *np.linspace(.48, 1.18, 15), 1.205, 1.225, FOOT, 1.258, 1.275, 1.30, 1.33, 1.363, *np.linspace(1.41, 1.95, 12), 1.99, 2.03, 2.06, 2.08, 2.092, FRONT]
COACH = Coach(STATIONS, LINES, top, corner, columns, warp, .008, .010)
COACH.few = {"far": [0, .11, .55, 1], "tiny": [0, .12, .22, 1]}
COACH.cols = {None: ([.12, .25, .38, .45, .50, .56, .68, .80, .92, 1], [.2, .4, .6, .75, .86, .94, 1]), "far": 0, "tiny": 0}
COACH.valley = "deep"

# --- Outlines ----------------------------------------------------------------------------------
ARCH_F = [(1.604, .100), (1.604, .167), (1.589, .197), (1.573, .261), (1.553, .335), (1.527, .404), (1.502, .463), (1.477, .508), (1.442, .540), (1.393, .557), (1.323, .570), (1.254, .579), (1.180, .582), (1.106, .574), (1.047, .547), (.998, .499), (.949, .420),
          (.911, .340), (.877, .266), (.848, .202), (.818, .152), (.812, .100)]
SEAM_F = [(1.676, .271), (1.647, .334), (1.617, .413), (1.571, .492), (1.526, .557), (1.491, .592), (1.426, .622), (1.317, .650), (1.198, .664), (1.119, .666), (1.060, .656), (1.005, .628), (.951, .576), (.873, .472), (.780, .350), (.726, .238), (.682, .148)]
ARCH_B = [(-.855, .100), (-.857, .179), (-.868, .224), (-.871, .293), (-.878, .365), (-.897, .410), (-.928, .451), (-.987, .512), (-1.063, .567), (-1.139, .597), (-1.214, .605), (-1.305, .606), (-1.365, .603), (-1.426, .580), (-1.471, .546), (-1.516, .496),
          (-1.561, .435), (-1.591, .378), (-1.604, .333), (-1.606, .100)]
SEAM_B = [(-.810, .171), (-.763, .236), (-.726, .290), (-.705, .328), (-.696, .366), (-.700, .404), (-.719, .438), (-.765, .491), (-.864, .585), (-.948, .646), (-1.040, .691), (-1.131, .711), (-1.223, .722), (-1.314, .726), (-1.375, .724), (-1.435, .712),
          (-1.496, .691), (-1.541, .660), (-1.602, .595), (-1.647, .530), (-1.677, .469), (-1.690, .435)]
# Behind the wheel the arch turns under the tail: its seam (x, z) in the cut-back face, and its lower edge.
SEAM_LOW = [(.822, .443), (.785, .409), (.689, .361), (.604, .332), (.451, .297)]
EDGE_LOW = [(.946, -1.592, .322), (.909, -1.580, .314), (.796, -1.560, .293), (.612, -1.550, .268), (.454, -1.550, .262)]
SIDE_GLASS = [[(.985, .787, .006), (.344, 1.002, .010), (-.226, 1.018, .010), (-.214, .841, .010)], [(-.300, .848, .008), (-.312, 1.017, .008), (-.640, .990, .010), (-.640, .884, .010)]]
SCREEN = mirror_x([(0, .391, .5), (.452, .377, .012), (.716, 1.058, .016), (.437, 1.226, .030), (0, 1.230, .5)])
BACKLIGHT = mirror_x([(0, 1.016, .5), (.302, 1.012, .012), (.278, .922, .010), (0, .922, .5)])
DUCT = [(.064, .667, .008), (.012, .681, .1), (-.123, .704, .1), (-.283, .744, .1), (-.383, .763, .060), (-.462, .764, .016), (-.463, .660, .3), (-.462, .567, .016), (-.370, .565, .060), (-.282, .588, .1), (-.163, .618, .1), (.058, .649, .010)]
VENT = [(.540, -1.361), (.803, -1.359), (.788, -1.749), (.540, -1.745)]
LAMPS = [(.396, .601, .006), (.462, .555, .010), (.790, .620, .012), (.798, .743, .010), (.478, .799, .008), (.438, .759, .006), (.400, .759, .006)]
CAVITY = [(.390, .545), (.390, .472), (.449, .411), (.430, .323), (.437, .10)]


def shell(parts, panes):
    hull = COACH.hull()
    skin = Skin(hull)
    whole = hull.copy()
    whole.data = hull.data.copy()
    # Black along the lower edge of the sills, and behind the bumper.
    blacken(hull, lambda c, n, z: z < .1735 and -.90 < c.y < .90)
    blacken(hull, lambda c, n, z: n.y > .5 and c.y > 1.9 and c.z < .388, TIRE)
    room = COACH.room(-.50, 1.075, .150, wall=.078, lid=.026, bowed=True)
    cut(room, wheel_houses(ARCH_F, .60, CABIN))
    cuts = [pocket(skin, FROM_TOP, rounded(SCREEN, .02), .10, TRIM, .09)] + tub(ARCH_F[1:-1], .60) + tub(ARCH_B[1:-1], .585)
    for line in SIDE_GLASS:
        cuts += hole(rounded(line, .01), depth=.40)
    cuts.append(room)
    cuts.append(pocket(skin, FROM_BACK, rounded(BACKLIGHT, .01), .16, TRIM, .09))
    # The hollow under the tail: the walls beside it are painted, the rest is dark.
    ring = [(-x, z) for x, z in CAVITY[::-1]] + CAVITY
    cuts.append(prism(ring, "y", -2.3, -1.40, CABIN))
    cuts += both([pocket(skin, SIDE_R, rounded(DUCT, .02), lambda p: .004 + .062 * smooth(.02, -.36, p[0]), SATIN, .03, .04), pocket(skin, FROM_TOP, VENT, .022, CABIN, .06),
                  pocket(skin, FROM_BACK, rounded(LAMPS, .008), .012, TRIM, .06)])
    cuts += both([lamps(parts, whole, skin)])
    carve(hull, cuts, under=-.93)
    blacken(hull, lambda m, n, top: n.y < -.4 and top < .36 and -1.75 < m.y < -.9 and abs(m.x) < .70)    # the wall ahead of the hollow
    parts.append(hull)
    right, clear = [], []
    for line, clean in zip(SIDE_GLASS, (SIDE_GLASS[0], [(-.300, .848, .008), (-.312, 1.017, .008), (-.470, .936, .006), (-.470, .855, .008)])):
        g = glaze(skin, SIDE_R, rounded(clean, .01), .014, sunk=.006, grow=.004)[0]
        clear.append(g)
        right += glaze(skin, SIDE_R, rounded(line, .01), .014, sunk=.006, grow=.004, rubber=SATIN)[1]
    g, seal = glaze(skin, FROM_TOP, rounded(SCREEN, .02), .020, None, .09, rubber=TIRE)
    panes.append(g)
    parts += seal
    g, seal = glaze(skin, FROM_BACK, rounded(BACKLIGHT, .01), .012, None, .10)
    panes.append(g)
    parts += seal
    panes += both(clear)
    parts += both(right)
    return skin


# --- The lamps that rise ---------------------------------------------------------------------------
# Measured in a photo of a car with its lamps up, taken from straight ahead, and compared with two others. All of it as it stands there, raised.
HINGE = (1.571, .597, 47.7)
OPENING = [(.441, 1.629), (.799, 1.6425), (.783, 1.7775), (.437, 1.768)]             # from above: rear inner, rear outer, front outer and front inner corner
FACE = ((.4465, 1.7235), (.7765, 1.7390))                  # the black plate around the lamps, from above, at the height of their middle
LEANING = math.radians(2)
EYES = ((.7030, .642, True), (.5320, .642, False))         # the dipped lamp is the outer one, the main beam stays dark in town
UP = []


def lamps(parts, whole, skin):
    """Lids, housings and lamps. Returns the solid that makes room for them."""
    up = PopUp(*HINGE, skin)
    UP[:] = [up]
    a, b, c, d = OPENING
    gap = .0042
    k = [0, .02, .25, .5, .75, .98, 1]
    line = lambda p, q, e: [(p[0] + gap + (q[0] - p[0] - 2 * gap) * t, p[1] + (q[1] - p[1]) * t + e) for t in k]
    right = up.lid(whole, line(a, b, gap), line(d, c, -gap), 5, rim=.0080)
    (x0, y0), (x1, y1) = FACE
    middle, slope = EYES[0][1], (y1 - y0) / (x1 - x0)
    lean = dict(lean=LEANING, middle=middle)
    # Behind, the lid stands clear of the bonnet: the cheeks end in the air there, before a dark wall.
    rear, bend, notch = 1.616, 1.640, 1.6425
    foot = lambda x, y: .535 if y > bend + .001 else up.above(x, y) - .010 - .026 * (y - rear) / (bend - rear)
    out = lambda y: x1 + .0155 * (y1 - y) / (y1 - rear)        # the outer edge of the lid runs askew
    house = [up.cheek([(x0, y0), (x0, notch), (x0, bend), (x0, rear)], foot, step=.012, **lean), up.cheek([(out(y), y) for y in (rear, bend, notch, y1)], foot, step=.012, **lean)]
    wall = [Vector((x, 1.632, up.above(x, 1.632, .004))) for x in (x0, out(1.632))]
    house.append(sheet_of([*wall, Vector((out(1.660), 1.660, .535)), Vector((x0, 1.660, .535))], (0, 1, 0), TIRE))
    house.append(up.front(x0, x1, y0, y1, .535, [(x, z, .0705) for x, z, lit in EYES], SATIN, lean=LEANING))
    for x, z, lit in EYES:
        house += up.lamp((x, y0 + slope * (x - x0) - math.tan(LEANING) * (z - middle), z), .0625, lit, RIM, .0005, SATIN, .0075, .013, -.0045, 13, slope, LEANING)
    right += up.stow(up.under(house, .002))
    parts += both(right)
    return up.well(rounded(OPENING, .004), .10)


def turning_lamps():
    """What the game must know to raise them, on the body as it stands on its wheels."""
    y, z, degrees = HINGE
    (x0, y0), (x1, y1) = FACE
    x, height, _ = EYES[0]
    ahead = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return y, z + lowered(y), degrees, (x, ahead, height + lowered(ahead))


# --- What stands on the pressing -----------------------------------------------------------------
def along(line, t):
    """The point at the share t of the way along a line."""
    pts = [Vector(p) for p in line]
    far = [0]
    for a, b in zip(pts, pts[1:]):
        far.append(far[-1] + (b - a).length)
    s = t * far[-1]
    i = min(max(int(np.searchsorted(far, s)) - 1, 0), len(pts) - 2)
    return pts[i].lerp(pts[i + 1], (s - far[i]) / (far[i + 1] - far[i]))


def turned_to(line, middle, n, ends=None):
    """n points of a line around a wheel, evenly by the angle at which one sees them from `middle`."""
    fine = resample(line, .004, False)
    angle = np.unwrap([math.atan2(p.y - middle[1], p.x - middle[0]) for p in fine])
    order = np.argsort(angle)
    ys, zs = (np.interp(np.linspace(angle[0], angle[-1], n), angle[order], np.array([p[k] for p in fine])[order]) for k in (0, 1))
    return [Vector((y, z)) for y, z in zip(ys, zs)]


def feet(skin, frame, line):
    """A line laid on the skin. On the coarse skin of the light versions a point can miss it: that one takes the depth of its neighbour."""
    hits = [frame.shoot(skin, p) for p in line]
    found = [h[0] for h in hits if h is not None]
    depth, out = found[0], []
    for p, h in zip(line, hits):
        depth = h[0] if h is not None else depth
        out.append(h[0] if h is not None else Vector((depth.x, p[0], p[1])) if frame is SIDE_R else Vector((p[0], depth.y, p[1])))
    return out


def flare(skin, front, n=44, us=(0, .10, .24, .40, .54, .64, .74, .86, .93, .975, 1), step=.06):
    """An arch from its seam on the skin out to a soft shoulder, and from there a little inwards to the opening, with the edge folded in.
    Behind the rear wheel it goes on under the tail."""
    seam, arch = (SEAM_F, [ARCH_F[3]] + ARCH_F[4:-1]) if front else (SEAM_B, ARCH_B[1:-1])
    middle = (1.18, .22) if front else (-1.21, .24)
    outer, inner = turned_to(seam, middle, n), turned_to(arch, middle, n)
    ahead, after = Curve((.15, .840), (.27, .852), (.374, .870), (.455, .891), (.535, .915), (.582, .930)), Curve((.15, .772), (.18, .812), (.22, .850), (.27, .884), (.33, .906), (.40, .920), (.46, .928), (.582, .936))
    wide = (lambda p: ahead(p.y) + (after(p.y) - ahead(p.y)) * smooth(1.32, 1.05, p.x)) if front else (lambda p: Curve((.17, .808), (.20, .852), (.24, .900), (.29, .940), (.37, .972), (.43, .982), (.53, .987), (.606, .988))(p.y))
    foot = feet(skin, SIDE_R, outer)
    edge = [Vector((wide(p), p.x, p.y)) for p in inner]
    if not front:
        foot += feet(skin, FROM_BACK, resample(SEAM_LOW, step, False))
        m = len(foot) - n
        edge += [along(EDGE_LOW, k / (m - 1)) for k in range(m)]
    rows = []
    for i, (s, a) in enumerate(zip(foot, edge)):
        low = max(0, i - n + 1) / max(len(foot) - n, 1)
        tuck = .014 * (1 - min(1, low * 3))
        row = [s + Vector((-.004, 0, 0)) + (a - s).normalized() * .002]
        for u in us:
            p = s.lerp(a, u)
            rise = 1 - (1 - min(u / .70, 1)) ** 1.45
            p.x = s.x + (a.x - s.x) * rise - tuck * max((u - .84) / .16, 0) ** 1.8 + .0035 * (1 - u)
            if low:
                p += Vector((0, -.55, -.83)) * .020 * 4 * u * (1 - u) * min(1, low * 3)
            row.append(p)
        # The edge itself: a small round, and a hand's breadth of the inside.
        a = row[-1]
        back = Vector((-1, 0, 0)) if not low else Vector((-1, 0, 0)).lerp(Vector((0, 1, .25)), min(1, low * 2)).normalized()
        row += [a + back * .005 + (a - s).normalized() * .003, a + back * .016 + (a - s).normalized() * .003]
        rows.append(row)
    o = sheet(rows, PAINT, (-1, 0, 0), "flare")
    finish(o, 40)
    # What one sees behind the edge is black, and so is the lower end at the sill.
    dark = [sheet([[row[-1], Vector((row[-1].x - .14, row[-1].y, row[-1].z))] for row in rows[:n]], TIRE, (-1, 0, 0))]
    foot = rows[-1] if front else rows[0]
    dark.append(sheet([foot, [Vector((min(q.x, .80) - .06, q.y, q.z + .004)) for q in foot]], TIRE, (0, 0, 1)))
    return o, dark


def seams_of_flares(skin):
    out = [ribbon(skin, SIDE_R, smooth_line(line, 3), .008, TIRE, .0016, step=.02) for line in (SEAM_F, SEAM_B)]
    out.append(ribbon(skin, FROM_BACK, [(.838, .470)] + SEAM_LOW, .008, TIRE, .0016, step=.02))
    return out


def splits_of_flares(front, rear):
    """The arches are in two pieces on the side of the sill: a thin joint runs out to the opening."""
    return [ribbon(Skin(o), SIDE_R, line, .004, TIRE, .0018, step=.012) for o, line in ((front, [(.782, .350), (.915, .350)]), (rear, [(-.700, .366), (-.875, .366)]))]


BUMPER = [(.750, 1.985), (.745, 2.050), (.740, 2.105), (.724, 2.140), (.698, 2.156), (.660, 2.160), (.550, 2.168), (.430, 2.1745), (.405, 2.176), (.300, 2.182), (.150, 2.188), (0, 2.190)]
BUMPER_IN = [(.650, 1.985), (.650, 2.030), (.650, 2.045), (.648, 2.052), (.640, 2.057), (.620, 2.061), (.545, 2.068), (.430, 2.0745), (.405, 2.076), (.300, 2.082), (.150, 2.088), (0, 2.090)]


def bumper(points=None):
    """A painted beam whose face leans back a little. In the middle, between the driving lamps, it reaches lower than over the ducts for the brakes."""
    def profile(p, i, n):
        low = .277 - .022 * smooth(.432, .404, abs(p.x))
        side = smooth(.735, .745, abs(p.x))
        return [(.385, .085 - .030 * side), (.386, .012), (.383, .003), (.375, 0), (low + .014, .014), (low + .004, .018), (low, .028), (low, .100 - .045 * side)]
    pick = lambda line: [line[i] for i in points] if points else line
    o = wrap(plan(pick(BUMPER), 0), (lambda p, i, n: [profile(p, i, n)[k] for k in (0, 1, 3, 5, 7)]) if points else profile, PAINT, inner=plan(pick(BUMPER_IN), 0))
    for v in o.data.vertices:       # its ends are cut off along the slanted line of the body
        if v.co.y < 2.100 and abs(v.co.x) > .68:
            end = 2.096 - 1.00 * (.386 - v.co.z)
            v.co.y = end + (v.co.y - 1.985) / .115 * (2.100 - end)
    return o


LIP = [(.848, 1.600), (.838, 1.645), (.827, 1.697), (.792, 1.860), (.766, 1.974), (.753, 2.030), (.737, 2.075), (.712, 2.112), (.684, 2.136), (.664, 2.142), (.660, 2.143), (.550, 2.156), (.440, 2.169), (.436, 2.170), (.300, 2.180), (.150, 2.187), (0, 2.190)]
LIP_IN = [(.755, 1.600), (.745, 1.645), (.732, 1.690), (.700, 1.840), (.678, 1.935), (.668, 1.975), (.658, 2.005), (.645, 2.028), (.634, 2.040), (.628, 2.043), (.625, 2.044), (.540, 2.056), (.435, 2.069), (.432, 2.070), (.300, 2.080), (.150, 2.087), (0, 2.090)]


def spoiler(points=None):
    """The spoiler under it, from wheel to wheel. Left and right of the middle it falls back into a ramp up to the ducts."""
    def profile(p, i, n):
        a = abs(p.x)
        side = smooth(.70, .80, a)
        if .438 < a < .662:
            up = [(.272, .175), (.250, .160), (.232, .150), (.224, .140), (.196, .020)]
        else:
            up = [(.286 - .014 * (1 - side), .062 + .016 * side), (.268, .061 - .005 * side), (.240, .050 - .016 * side), (.215, .034 - .016 * side), (.196, .014 - .006 * side)]
        # At the wheel it meets the edge of the arch: upright there, and rounded off below.
        end = smooth(1.70, 1.605, p.y)
        return [(z, d * (1 - .9 * end)) for z, d in up] + [(.186, .003), (.176, 0), (.168, .003), (.162, .012), (.158, .195)]
    pick = lambda line: [line[i] for i in points] if points else line
    o = wrap(plan(pick(LIP), 0), (lambda p, i, n: [profile(p, i, n)[k] for k in (0, 2, 4, 6, 9)]) if points else profile, PAINT, inner=plan(pick(LIP_IN), 0))
    for v in o.data.vertices:
        if v.co.y < 1.68:
            v.co.z += .050 * ((1.68 - v.co.y) / .08) ** 2 * min(max((.262 - v.co.z) / .10, 0), 1)
    return o


def nose(parts, skin):
    blade, chin = bumper(), spoiler()
    face_ = Skin(blade)
    bar = on(face_, FROM_FRONT)
    slots = [pocket(face_, FROM_FRONT, rounded(box_of(.427, .699, .290, .3505), .006), .040, TIRE, .06, .05)]
    slots.append(pocket(face_, FROM_FRONT, rounded(box_of(.250, .404, .268, .349), .006), .030, TIRE, .06, .05))
    cut(blade, both(slots))
    finish(blade, 32)
    low = Skin(chin)
    cut(chin, both([pocket(low, FROM_FRONT, rounded(box_of(.188, .390, .199, .245), .021), .050, TIRE, .05, .06)]))
    finish(chin, 32)
    parts += [blade, chin]
    right = [box((.562, 2.128 - .02, z), (.262, .030, .0035), TRIM) for z in (.305, .320, .335)]
    # The duct behind the ramp.
    right.append(box((.549, 2.02, .245), (.200, .02, .060), TIRE))
    # Driving lamps: clear pressed glass in a black frame.
    glass = lambda u, v, d: bar(u, v, d - .004)
    lens = quad_lens(glass, box_of(.257, .397, .275, .342), LAMP, .004, 14, 6)
    frost(lens, 6)
    right.append(lens)
    parts += both(right)
    parts += number_plate(Vector((0, 2.1855, .3165)), False, TRIM, PLATE, (.440, .092), label=PLATE_TEXT)


def boxes(skin):
    """The box on the shoulder that takes in air: open and black in front, running out into the shoulder behind."""
    def ring(y, inside, edge, low):
        """One cross-section: up from the shoulder on the inner side, over to the upper outer edge, which is rounded, and down again."""
        (xi, zi), (xe, ze), (xl, zl) = inside, edge, low
        e, out = Vector((xe, ze)), []
        a, b = (Vector((xi, zi)) - e).normalized(), (Vector((xl, zl)) - e).normalized()
        for k in (1, .5, .15):
            out.append(e + a * .022 * k + b * .003 * (1 - k))
        for k in (.15, .5, 1):
            out.append(e + b * .022 * k + a * .003 * (1 - k))
        return [Vector((x, y, z)) for x, z in ((xi, zi - .16), (xi, zi), *out, (xl + (xl - xe) * .25, zl - (ze - zl) * .25))]

    rows = [ring(-.655, (.536, 1.050), (.852, .962), (.840, .871)), ring(-.662, (.535, 1.053), (.853, .964), (.841, .871)), ring(-.86, (.535, 1.047), (.840, .966), (.836, .888)),
            ring(-1.030, (.535, 1.036), (.822, .963), (.827, .903)), ring(-1.046, (.535, 1.026), (.820, .957), (.825, .905)), ring(-1.106, (.535, .930), (.806, .900), (.812, .885))]
    o = loft(rows, PAINT)
    finish(o, 30)
    # The opening: black behind a thin painted edge, with bars across.
    inside = [Vector((x, -.6535, z)) for x, z in ((.560, 1.028), (.832, .952), (.822, .885), (.545, .885))]
    out = [o, sheet([[inside[0], inside[3]], [inside[1], inside[2]]], TIRE, (0, -1, 0))]
    for t in (.2, .4, .6, .8):
        a, b = inside[0].lerp(inside[3], t), inside[1].lerp(inside[2], t)
        out.append(tube([a + Vector((0, .004, 0)), b + Vector((0, .004, 0))], .0022, TRIM, 4))
    return out


def funnel(skin):
    """Ahead of the box the side turns inwards behind the quarter light: a black dish with ribs that leads the air into it."""
    p = on(skin, SIDE_R)
    front, back = [(-.314, 1.013), (-.392, .975), (-.468, .934), (-.468, .893), (-.468, .853)], [(-.642, .995), (-.642, .970), (-.642, .945), (-.642, .915), (-.642, .878)]
    rows = [[p(*Vector(a).lerp(Vector(b), t), -.010 - .075 * t ** 1.3) for t in np.linspace(0, 1, 6)] for a, b in zip(front, back)]
    out = [sheet(rows, SATIN, (-1, 0, 0))]
    for t in np.linspace(.12, .92, 6):
        i = min(int(t * 4), 3)
        a, b = Vector(front[i]).lerp(Vector(front[i + 1]), t * 4 - i), Vector(back[i]).lerp(Vector(back[i + 1]), t * 4 - i)
        out.append(tube([p(*a.lerp(b, u), -.004 - .075 * u ** 1.3) for u in (.04, .35, .68, .98)], .0030, TRIM, 4))
    return out


def details(parts, skin):
    (front, dark), (rear, dark_) = flare(skin, True), flare(skin, False)
    right = [front, rear] + dark + dark_ + splits_of_flares(front, rear) + seams_of_flares(skin) + boxes(skin) + funnel(skin)
    # Door, sill and the long joint beside the roof.
    ahead = [(1.073, .778), (1.000, .701), (.911, .606), (.823, .509), (.735, .411), (.685, .358)]
    behind_ = [(.041, .364), (-.034, .456), (-.096, .519), (-.131, .567), (-.163, .610)]
    up = [(-.222, .728), (-.244, .766), (-.258, .800), (-.265, .830), (-.270, .95), (-.276, 1.026)]
    right += [seam(skin, SIDE_R, line, n=0) for line in (ahead, [(.685, .358), (.041, .364)], behind_, up, [(.041, .364), (-.695, .366)])]
    joint = [(.456, .36), (.468, -.47), (.485, -.62), (.486, -1.0), (.491, -1.50), (.494, -1.955)]
    right.append(ribbon(skin, FROM_TOP, joint, .006, TIRE, .0016, step=.05))
    # The door's joint goes on through the duct, whose rear half is deeper. In front, above it, is the lock.
    skin_ = on(skin, SIDE_R)
    deep = lambda y: -(.002 + .062 * smooth(.02, -.36, y))
    right.append(tube([skin_(y, z, deep(y)) for y, z in ((-.163, .614), (-.185, .650), (-.206, .690), (-.221, .724))], .0025, CABIN, 4))
    right.append(patch("lock", skin, SIDE_R, rounded(box_of(-.086, -.056, .676, .690), .002), RIM, .0015, .02))
    # A bar across the side window, and the post in front of which the glass stands still.
    right.append(ribbon(skin, SIDE_R, [(.455, .8965), (.10, .9135), (-.212, .9290)], .019, SATIN, -.002, step=.06))
    right.append(ribbon(skin, SIDE_R, [(.572, .800), (.342, 1.006)], .024, SATIN, -.0015, step=.04))
    # The bonnet.
    right.append(ribbon(skin, FROM_TOP, [(.330, 1.363), (.440, 2.088)], .005, TIRE, .0014, step=.04))
    # Lamps for turning and parking: fluted glass, amber in the middle, in a black frame.
    right.append(patch("lampbed", skin, FROM_TOP, INDICATOR, TIRE, .0018, .016))
    glass, a = on(skin, FROM_TOP), [Vector(p) for p in INDICATOR]
    inner = [Vector(((p.x - .612) * .952 + .612, (p.y - 1.902) * .87 + 1.902)) for p in a]     # rear outer, rear inner, front inner, front outer
    for t0, t1, m, n in ((0, .30, PRESSED, 7), (.30, .62, AMBER, 8), (.62, .76, PLATE, 3), (.76, 1, PRESSED, 6)):
        o_, i_ = (lambda t: inner[3].lerp(inner[2], t)), (lambda t: inner[0].lerp(inner[1], t))
        right.append(dimmed(quad_lens(lambda u, v, d: glass(u, v, d + .0030), [o_(t1), o_(t0), i_(t0), i_(t1)], m, .0012, n, 3), .42))
    # Side marker, and the coachbuilder's plate behind the door.
    right.append(quad_lens(lambda u, v, d: skin_(u, v, d + .003), box_of(1.697, 1.734, .433, .470), AMBER, .004, 0, 3))
    for side, frame in ((1, SIDE_R), (-1, SIDE_L)):
        at = frame.shoot(skin, (-.425, .3885))[0]
        parts += badges.bertone(badges.Place(at, (side, 0, .02), (0, .08, 1)), .080, .0185)
    parts += both(right)
    joint = [(.722, 2.040), (.712, 2.072), (.690, 2.088), (.550, 2.0915), (.300, 2.0925), (0, 2.093)]
    parts.append(ribbon(skin, FROM_TOP, joint + [(-x, y) for x, y in joint[-2::-1]], .008, TIRE, .0018, step=.03))
    parts.append(ribbon(skin, FROM_TOP, [(-.330, 1.363), (.330, 1.363)], .005, TIRE, .0014, step=.05))
    parts.append(ribbon(skin, FROM_TOP, [(-.47, -.475), (-.42, -.475), (-.42, -.516), (.42, -.516), (.42, -.475), (.47, -.475)], .005, TIRE, .0014, step=.05))
    parts += badges.lamborghini_shield(badges.spot(skin, FROM_TOP, (0, 2.008)), .056)
    wipers(parts, skin)
    parts += mirrors()


INDICATOR = [(.771, 1.822), (.437, 1.818), (.438, 1.982), (.735, 1.986)]     # from above


def wipers(parts, skin):
    """Both start beside each other in front of the driver and lie across each other. The jets stand next to them."""
    p = on(skin, FROM_TOP)
    for (x, y), tip, blade in (((-.322, 1.268), (.115, 1.155), ((-.070, 1.215), (.435, 1.085))), ((-.300, 1.262), (.010, 1.090), ((-.215, 1.180), (.250, 1.035)))):
        a, b, c, d = Vector((x, y)), Vector(tip), Vector(blade[0]), Vector(blade[1])
        parts.append(turned([(-.010, .013), (.012, .012), (.018, .008), (.018, 0)], 8, TRIM, p(x, y, 0), (0, 0, 1)))
        parts.append(tube([p(*a.lerp(b, t), h) for t, h in ((0, .016), (.15, .028), (.40, .034), (.75, .028), (1, .018))], .0048, TRIM, 5))
        parts.append(tube([p(*c.lerp(d, t), .010) for t in np.linspace(0, 1, 8)], .0045, TIRE, 4))
        parts.append(tube([p(*c.lerp(d, t), .019) for t in np.linspace(.2, .8, 4)], .0032, TRIM, 4))
    for x in (-.352, -.268):
        parts.append(box(tuple(p(x, 1.276, .008)), (.012, .014, .018), TRIM, .003, 1))


def mirrors():
    """A painted, flat egg on a black bellows, ahead of the side window."""
    shell_ = box((0, 0, 0), (.208, .078, .096), PAINT, .036, 4)
    for v in shell_.data.vertices:
        k = smooth(.02, -.105, v.co.x)
        v.co.z *= 1 - .30 * k
        v.co.y *= 1 - .20 * k
    glass = box((.004, -.0378, 0), (.170, .006, .070), REFLECTOR, .003, 1)
    place = Matrix.Translation((.992, .800, .795)) @ Matrix.Rotation(-.36, 4, "Z")
    for o in (shell_, glass):
        o.data.transform(place)
        finish(o, 50)
    # Marks that the game doesn't read (UV.y): the simplifier can't take a point away where three of them meet, and the mirrors keep their width.
    side = place.to_3x3().col[0]
    faces = [5 if abs(p.normal.dot(side)) > .97 else 4 if abs(p.normal.y) > abs(p.normal.z) else 3 for p in shell_.data.polygons]
    shell_.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", faces)
    neck = turned([(-.012, .030), (.006, .030), (.010, .024), (.016, .028), (.022, .021), (.028, .026), (.034, .019), (.040, .023), (.046, .017), (.090, .016)], 12, TRIM, (.846, .826, .770), (.92, -.10, .26))
    return both([shell_, glass, neck])


# --- The rear ------------------------------------------------------------------------------------
def engine_lid(parts, skin):
    """Four slats between the two ridges, each rising towards a black slit behind it, and black slots in the ridges beside them."""
    ends = [-.626, -.682, -.908, -1.137, -1.367]
    for i, (a, b) in enumerate(zip(ends, ends[1:])):
        a -= .018 if i else 0
        w, z0, z1, h = .296 + .010 * i, DECK(a) if a > -.70 else LID(a), LID(b), .030 if i else .024
        line = [(a, z0 - .003), (a - .004, z0 + .0015), (b + .035, z1 + h * .93), (b + .004, z1 + h), (b, z1 + h - .002), (b, z1 + h - .010)]
        rows = [[Vector((x, y, z)) for y, z in line] for x in (-w, w)]
        o = sheet(rows, PAINT, (0, .2, -1))
        finish(o, 25)
        parts.append(o)
        parts.append(sheet([[Vector((x, b + .012, z1 + h - .006)), Vector((x, b + .004, z1 - .004))] for x in (-w, w)], TIRE, (0, 1, 0)))
        parts.append(sheet([[Vector((x, b + .004, z1 + .0012)), Vector((x, b - .012, z1 + .0012))] for x in (-w, w)], TIRE, (0, 0, -1)))
        parts += both([sheet([[Vector((w, a - .004, z0)), Vector((w, a - .004, z0 + .0015))], [Vector((w, b + .035, z1 - .004)), Vector((w, b + .035, z1 + h * .93))], [Vector((w, b, z1 - .004)), Vector((w, b, z1 + h))]], PAINT, (-1, 0, 0))])
    wall = lambda y, t, d=.0022: Vector((FOOT_X(y) + (CREST_X(y) - FOOT_X(y)) * t - d * .8, y, LID(y) + (CREST(y) - .004 - LID(y)) * t + d * .5))
    right = [sheet([[wall(y, t) for t in (.60, .97)] for y in np.linspace(a, b, n)], TIRE, (1, 0, -.4)) for a, b, n in ((-.655, -.925, 7), (-.985, -1.275, 8))]
    right.append(sheet([[wall(-1.315, .62), wall(-1.315, .97)], [wall(-1.350, .30), wall(-1.350, .95)], [wall(-1.408, .10), wall(-1.408, .16)]], TIRE, (1, 0, -.4)))
    # The joint across, behind the last slat.
    right.append(ribbon(skin, FROM_TOP, [(.372, -1.452), (.430, -1.440), (.487, -1.434)], .004, TIRE, .0014, step=.02))
    # The vents of the radiators: black blades in a black frame.
    n = 7
    for k in range(n):
        y = -1.385 - (k + .5) * (1.720 - 1.385) / n
        x0, x1 = .546, .800 - .012 * (k + .5) / n
        rows = [[(lambda q: q + Vector((0, 0, h)))(FROM_TOP.shoot(skin, (x, y + d))[0]) for d, h in ((.020, -.017), (-.012, -.0015), (-.017, -.0040))] for x in np.linspace(x0, x1, 5)]
        right.append(dimmed(sheet(rows, SATIN, (0, 0, -1)), .7))
    parts += both(right)


def tail(parts, skin):
    """Lamps, the panel with the names between them, the number plate and the exhausts in a dark hollow."""
    p = on(skin, FROM_BACK)
    # The edge of the lid, and the gaps around the panel.
    parts.append(ribbon(skin, FROM_BACK, [(-.482, .815), (-.459, .787), (-.446, .7595), (.446, .7595), (.459, .787), (.482, .815)], .006, TIRE, .0016, step=.04))
    line = [(-1.955, .754), (-1.978, .7535), (-1.981, .750), (-1.984, .612), (-1.991, .600), (-1.992, .566), (-1.988, .561), (-1.938, .557), (-1.934, .552), (-1.932, .478), (-1.926, .473), (-1.80, .470)]
    o = sheet([[Vector((x, y + .012 * (x / .39) ** 2, z)) for y, z in line] for x in np.linspace(-.392, .392, 13)], PAINT, (0, 1, 0))
    finish(o, 25)
    parts.append(o)
    right = [sheet([[Vector((.392, y + .012, z)), Vector((.392, -1.86, z))] for y, z in line], PAINT, (-1, 0, 0))]
    # Red glass over the whole panel, and three lamps in it.
    bed = [Vector((q[0], q[1])) for q in LAMPS]
    centre = sum(bed, Vector((0, 0))) / len(bed)
    # Deep glass: a plain sheet of it under the open sky would be pink.
    right.append(dimmed(patch("glass", skin, FROM_BACK, [q + (centre - q).normalized() * .006 for q in bed], CLARET, -.0035, .04), .24))
    lens = lambda corners, m, d=.0, flutes=0, bulge=.004, light=.45: dimmed(quad_lens(lambda u, v, h: p(u, v, h - .001 + d), corners, m, bulge, flutes, 5), light)
    for x0, x1, m in ((.668, .775, AMBER), (.542, .651, TAIL)):
        right += [dimmed(patch("rim", skin, FROM_BACK, rounded(box_of(x0 - .003, x1 + .003, .637, .727), .003), CLARET, -.0010, .04), .18), lens(box_of(x0 + .002, x1 - .002, .642, .722), m, light=.55 if m == AMBER else .40)]
    right += [patch("rim", skin, FROM_BACK, rounded(box_of(.419, .529, .638, .726), .003), RIM, -.0010, .04), lens(box_of(.426, .521, .6935, .717), RED, .0015), lens(box_of(.426, .521, .6430, .6900), PRESSED, .002, 14, .003, .8)]
    right.append(dimmed(sheet([[p(x, z, .0005) for z in (.641, .692)] for x in (.424, .4735, .523)], PLATE, (0, 1, 0)), .7))    # in the version for 16 m the red bed showed between the flutes
    right.append(lens(box_of(.559, .635, .596, .626), RED, .0005, 0, .002))
    # Four pipes, black but for their edges.
    for x in (.243, .314):
        right += [turned([(-.32, .0360), (-.004, .0360), (0, .0350), (-.001, .0325), (-.035, .0320), (-.036, 0)], 12, TRIM, (x, -1.905, .331), (0, -1, 0)), turned([(-.002, .0365), (.0015, .0355), (.0015, .0330), (-.004, .0322)], 12, RIM, (x, -1.905, .331), (0, -1, 0))]
    parts += both(right)
    parts += [tube([(-.215, -1.80, .395), (-.17, -1.80, .395), (.17, -1.80, .395), (.215, -1.80, .395)], .070, TIRE, 12), box((0, -1.560, .390), (.80, .02, .20), CABIN)]
    parts += number_plate(Vector((0, -1.947, .5000)), True, TRIM, PLATE, (.490, .094), RIM, label=PLATE_TEXT)
    at = lambda x, z: badges.Place((x, -1.9835, z), (0, -1, .02))
    parts += [badges.word(at(-.273, .7105), "lamborghini", .0165, TRIM, .133, 0, .003, .06, slant=.28)] + badges.marked(1)(badges.bull)(at(-.281, .6485), .070, TRIM, 0, .003)
    parts += badges.countach(at(.195, .6690), .152, .0270) + badges.countach_5000(at(.195, .6295), .152, .0185) + badges.countach_s(at(.3185, .6585), .068)


# --- Inside --------------------------------------------------------------------------------------
def interior(parts):
    """Pale leather with a black dash: low seats that lie back, a wide tunnel between them, and a flat shelf that runs forward to the foot of the screen."""
    inside = []
    cockpit(inside, SEAT_AT[0], SEAT_AT[1], SEAT_AT[2], True, dash_end=.60, spokes=TRIM, console=CREAM, leather=CREAM, ahead=AHEAD, lean=.30)
    for o in inside:
        for v in o.data.vertices:
            v.co.z = max(v.co.z, .156)
    parts += inside
    parts += [box((0, .03, .152), (1.40, 1.10, .008), CABIN), box((0, -.05, .290), (.190, .86, .250), CREAM, .030, 2), box((0, -.482, .495), (1.46, .02, .61), CREAM, .006, 1), box((0, -.482, .860), (1.16, .02, .14), CREAM, .006, 1), box((0, .250, .985), (.190, .022, .048), TRIM, .010, 2)]
    # A pale panel behind the instruments, and the pale glove box.
    face, h = SEAT_AT[1] + AHEAD + .414, SEAT_AT[2] + .38
    parts += [box((-.336, face - .002, h + .040), (.385, .005, .112), STEEL, .002, 1), box((.420, face - .008, h - .052), (.470, .022, .100), CREAM, .008, 2), box((-.560, face - .006, h - .075), (.190, .018, .070), CREAM, .006, 1)]
    shelf = [[Vector((x, y, z - .012 * (x / .7) ** 2)) for x in np.linspace(-w, w, 9)] for y, z, w in ((.640, .694, .695), (.86, .705, .695), (1.080, .706, .680))]
    parts.append(sheet(shelf, CABIN, (0, 0, -1)))
    for x in (-.30, 0, .30):
        parts.append(turned([(0, .040), (.004, .040), (.005, .034)], 14, TRIM, (x, .90, .703), (0, 0, 1)))
    parts += badges.lamborghini_cap(badges.Place(Vector((-SEAT_AT[0], SEAT_AT[1] + AHEAD + .303, SEAT_AT[2] + .379)) + Vector((0, -math.sin(1.121), math.cos(1.121))) * .0265, (0, -math.sin(1.121), math.cos(1.121))), .024)
    flank = lambda y, z, d: Vector(COACH.warp(COACH.flank(y)(z) - .079 - d, y, z))
    door = sheet([[flank(y, z, .003) for z in (.20, .36, .52, .66, .745)] for y in np.linspace(-.44, .70, 7)], CREAM, (1, 0, 0))
    parts += both([door])


# --- Wheels --------------------------------------------------------------------------------------
def wheel(rear=False):
    """Five round holes in a silver dish, five nuts in cups around the hub. Behind, the same face lies a hand's breadth deeper in a much wider rim."""
    out, inner, r = (.146, -.160, .300) if rear else (.100, -.100, .290)
    face, flange, name = (.007, .153, "wheel_rear") if rear else (.035, .106, "wheel")
    rim = .2045
    corners = 28 if rear else 32      # with another number the version from 16 m on goes one step coarser, and the holes are gone
    tire = lambda x, k: [(x - k * .001, .218), (x + k * .002, .240), (x, .262), (x - k * .010, r - .012), (x - k * .024, r - .001), (x * .42, r), (x * .38, r - .006), (x * .34, r)]
    parts = [spin([(x, d, TIRE if i else None) for i, (x, d) in enumerate([(flange - .004, rim - .002)] + tire(out, 1) + tire(inner, -1)[::-1] + [(inner + .02, rim)])], corners)]
    dish = [(face + .001, 0, None), (face + .001, .155, ENAMEL), (face + .010, .176, ENAMEL), (flange - .018, .1885, ENAMEL), (flange - .010, .191, ENAMEL), (flange - .006, .2005, ENAMEL), (flange, rim, ENAMEL), (flange - .006, rim + .003, ENAMEL), (inner + .02, .208, TRIM), (inner + .02, 0, TRIM)]
    holes = [[(.102 * math.cos(a) + .0365 * math.cos(b), .102 * math.sin(a) + .0365 * math.sin(b)) for b in np.linspace(0, math.tau, 14, False)] for a in np.arange(5) * math.tau / 5 + math.pi / 2]
    parts.append(spin(dish, corners))
    front = badges.Place((face, 0, 0), (1, 0, 0))
    for h in holes:
        parts.append(badges.plate(front, h, TIRE, .0016, .0022))
    parts.append(spin([(face + .012, 0, None), (face + .012, .026, ENAMEL), (face + .016, .029, ENAMEL), (face + .016, .038, ENAMEL), (face + .002, .045, ENAMEL)], 18))
    parts += badges.lamborghini_cap(badges.Place((face + .0122, 0, 0), (1, 0, 0)), .0245)
    for a in np.arange(5) * math.tau / 5 - math.pi / 2:
        c = (.060 * math.cos(a), .060 * math.sin(a))
        parts += [spin([(face + .012, 0, None), (face + .010, .0075, CHROME), (face + .002, .0105, CHROME)], 6, c), spin([(face + .0026, .0105, None), (face + .0022, .0165, TRIM)], 10, c)]
    for o in parts:
        finish(o, 34)
    return join(name, parts)


def lowered(y):
    """How far the body comes down at y onto wheels whose hubs are at the same height in front and at the rear. With --flat it stays as measured, to be laid over the photos."""
    return 0 if "--flat" in ARGS else RADIUS - HUBS[1] + (HUBS[1] - HUBS[0]) * (y + AXLE) / (2 * AXLE)


def settled(*objs):
    """Lowers a finished body onto its wheels."""
    for o in objs:
        for v in o.data.vertices:
            v.co.z += lowered(v.co.y)
    return objs


def traffic(level):
    """The car from 68 m on ("far") and from 105 m on ("tiny", which casts the shadow of the near car too): the same curves with few points."""
    far = level == "far"
    stations = [REAR, -1.62, -1.36, -1.10, -.70, -.612, -.545, .33, .41, FOOT, 1.42, 1.70, 1.98, FRONT] if far else [REAR, -1.50, -.90, -.612, -.545, .33, .41, FOOT, 1.70, FRONT]
    parts, hull = light(COACH, level, stations, (ARCH_F, ARCH_B), [], [], .56)
    k = 2 if far else 1
    here = Skin(COACH.hull(level, stations))
    decals = [decal(hull, FROM_TOP, rounded(SCREEN, .03, k), GLASS, .008), decal(hull, FROM_BACK, rounded(BACKLIGHT, .02, k), GLASS, .008), decal(hull, FROM_BACK, box_of(-.40, .40, .27, .465), TIRE, .006)]
    right = [decal(hull, SIDE_R, [(.930, .796), (.344, .998), (-.216, 1.012), (-.206, .846)], GLASS), decal(hull, SIDE_R, [(-.306, .852), (-.316, 1.010), (-.470, .950), (-.470, .858)], GLASS),
             decal(hull, SIDE_R, [(-.470, .858), (-.470, .950), (-.316, 1.010), (-.640, .990), (-.640, .884)][::-1], SATIN), decal(hull, SIDE_R, [(.064, .658), (-.37, .565), (-.462, .567), (-.462, .764), (-.383, .763)], SATIN, .014),
             decal(hull, FROM_TOP, VENT, SATIN, .014), decal(hull, FROM_BACK, [q[:2] for q in LAMPS], CLARET, .004)]
    for x0, x1, m in ((.668, .775, AMBER), (.542, .651, TAIL), (.426, .521, PLATE)):
        right.append(decal(hull, FROM_BACK, box_of(x0, x1, .642, .722), m, .009))
    right.append(decal(hull, FROM_TOP, INDICATOR, PLATE, .005))
    right += UP[0].light(OPENING, .535, 1.735, [(x, z, .063, lit) for x, z, lit in EYES], level, material=TRIM)
    right.append(decal(hull, FROM_TOP, [(.694, 1.822), (.583, 1.820), (.577, 1.982), (.656, 1.984)], AMBER, .009))
    for front in (True, False):
        o, _ = flare(here, front, 9 if far else 6, (0, .38, .70, 1) if far else (0, .62, 1), .15 if far else .3)
        right.append(o)
    box_ = [[Vector(q) for q in ring] for ring in (((.536, -.655, .89), (.536, -.655, 1.050), (.850, -.655, .960), (.838, -.655, .86)), ((.535, -1.035, .87), (.535, -1.035, 1.034), (.822, -1.035, .960), (.827, -1.035, .87)), ((.535, -1.106, .85), (.535, -1.106, .935), (.806, -1.106, .905), (.812, -1.106, .86)))]
    right += [loft(box_, PAINT), sheet([[Vector((.560, -.651, 1.026)), Vector((.545, -.651, .885))], [Vector((.834, -.651, .950)), Vector((.824, -.651, .885))]], TIRE, (0, -1, 0))]
    if far:
        for y in (-.682, -.908, -1.137, -1.367):
            z = LID(y)
            decals.append(sheet([[Vector((x, y + .10, z + .004)), Vector((x, y, z + .028)), Vector((x, y, z - .004))] for x in (-.31, .31)], PAINT, (0, .2, -1)))
            decals.append(sheet([[Vector((x, y - .003, z + .016)), Vector((x, y - .010, z + .003))] for x in (-.31, .31)], TIRE, (0, 1, -.5)))
        right.append(box((.992, .800, .795), (.200, .072, .090), PAINT, rot=(0, 0, -.36)))
        right.append(turned([(-.30, .036), (0, .036), (.001, 0)], 5, TRIM, (.279, -1.905, .331), (0, -1, 0)))
    blade, chin = (bumper([0, 2, 4, 6, 8, 11]), spoiler([0, 3, 5, 8, 10, 12, 16])) if far else (bumper([0, 3, 5, 11]), spoiler([0, 4, 8, 16]))
    right += [decal(blade, FROM_FRONT, box_of(.427, .699, .290, .3505), TIRE, .005), decal(blade, FROM_FRONT, box_of(.257, .397, .275, .342), LAMP, .005)]
    if far:
        right.append(decal(chin, FROM_FRONT, box_of(.188, .390, .199, .245), TIRE, .006))
    plates = [sheet([[Vector((x, y, z)) for x in (-w, w)] for z in (z0, z1)], TRIM, (0, y, 0)) for y, w, z0, z1 in ((2.191, .225, .267, .367), (-1.955, .250, .448, .552))]
    floor = [[Vector((x, y, z)) for x in (-.70, .70)] for y, z in ((2.05, .17), (1.62, .17), (-1.62, .20), (-1.80, .28))]
    parts += decals + both([o for o in right if o]) + [blade, chin, *plates, sheet(floor, TIRE, (0, 0, 1))]
    settled(*[o for o in parts if o])
    return [o for o in parts if o]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    details(parts, skin)
    engine_lid(parts, skin)
    tail(parts, skin)
    interior(parts)
    nose(parts, skin)
    body, glass, w = done(parts, panes, wheel())
    settled(body, glass)
    return body, glass, w


def export(name):
    # The cut-back tail and the ramps of the spoiler get light from the road and from their own walls.
    # The wheels are baked standing half in the floor, and lie deep in their rims.
    inside_ = lambda p: abs(p.x) < .70 and -.475 < p.y < .74 and .15 < p.z < .97
    bright = lambda p: .42 if inside_(p) else .74 if abs(p.x) < .17 and p.y ** 2 + p.z ** 2 < .044 else .42 if p.y < -1.42 and .24 < p.z < .60 and abs(p.x) > .40 else .45 if p.y > 1.9 and .16 < p.z < .40 else 0
    run(Spec(name, AXLE, RADIUS, .250, TRACK, .2045, lambda p: True, lift=.020, disc=ENAMEL, bright=bright, far_only=traffic, far_glass=False, extra=lambda: [wheel(True)], popup=turning_lamps()), build)


if __name__ == "__main__":
    export("countach")
