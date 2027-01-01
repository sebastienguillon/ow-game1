"""Ford Taunus 1.6 GL of 1976, the second series: the saloon with four doors. Run as in carkit.py.

Measured in nine photos of six cars at once, with the wheels as a scale; the Cortina Mk IV has the same body and lent three of them. What makes the shape: a flat bonnet with two folds and a sharp lip over a
face as broad as the car, flanks that turn out to a ridge from arch to arch, a light cabin whose rear window is bent far around, slots in the rear pillars, and a boot that falls towards an upright tail.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from audi80 import Way, laid
from classic_wheels import mesh, spin
from family import *
from j9 import weld
from talbot1308 import hair, reflector, swab

AXLE, TRACK, RADIUS = 1.289, (.711, .711), .292
FRONT, REAR = 2.0166, -2.205
SEAT_AT = (.362, -.125, .470)
PLATE_TEXT = "7206 RD 92"

# Heights along the middle: the roof, the boot and the bonnet, each as far as the next screen.
ROOF = Curve((-1.32, 1.246), (-1.26, 1.2850), (-1.216, 1.3068), (-1.155, 1.3205), (-1.068, 1.3335), (-.961, 1.3450), (-.885, 1.3510), (-.77, 1.3580), (-.561, 1.3630), (-.446, 1.3640), (-.294, 1.3625), (-.104, 1.3580), (.039, 1.3500), (.115, 1.3400), (.182, 1.3280), (.22, 1.3190), (.275, 1.3040), (.90, .950))
BOOT = Curve((REAR, .8400), (-2.2030, .8465), (-2.1970, .8530), (-2.1850, .8600), (-2.1600, .8670), (-2.1310, .8735), (-2.07, .8820), (-2.0, .8905), (-1.9, .9025), (-1.8, .9130), (-1.75, .9182), (-1.70, .9230), (-1.65, .9270), (-1.60, .9300), (-1.40, .9350))
BOOT_Z = Curve((REAR, .8325), (-2.2030, .8370), (-2.1970, .8400), (-2.1850, .8425), (-2.1310, .8485), (-2.07, .8540), (-2.0, .8610), (-1.9, .8745), (-1.8, .8875), (-1.7, .8975), (-1.6, .9063), (-1.52, .9110), (-1.47, .9160), (-1.40, .9200))      # at the joints of its lid
BOOT_X = Curve((REAR, .7185), (-2.0, .7215), (-1.8, .7332), (-1.6, .7385), (-1.40, .7385))
HOOD = Curve((.60, .950), (.86, .9385), (1.0, .9315), (1.1, .9260), (1.2, .9195), (1.35, .9090), (1.5, .8960), (1.6, .8860), (1.7, .8730), (1.8, .8555), (1.87, .8385), (1.93, .8200), (1.965, .8080), (1.990, .7975), (2.003, .7895), (2.012, .7805), (FRONT, .7715))
DROP = Curve((.75, .028), (1.0, .026), (1.25, .023), (1.515, .021), (1.735, .016), (1.90, .0100), (1.99, .0075), (FRONT, .0040))      # how much lower the bonnet is at its joints
FOLD_X = Curve((.80, .383), (1.1, .368), (1.35, .358), (1.6, .350), (1.8, .339), (FRONT, .328))      # the two folds along it
JOINT_X = Curve((.75, .7204), (1.0, .7019), (1.25, .6898), (1.515, .6863), (1.735, .6838), (1.90, .6817), (FRONT, .6790))

WIDTH = Curve((-2.197, .680), (-2.190, .722), (-2.176, .757), (-2.160, .782), (-2.145, .800), (-2.125, .8140), (-2.10, .8225), (-2.06, .8285), (-2.0, .8325), (-1.8, .8380), (-1.5, .8420), (-1.2, .8405), (-.94, .8380), (-.30, .8330), (.30, .8320), (.69, .8310), (1.0, .8290),
              (1.4, .8230), (1.6, .8160), (1.72, .8080), (1.79, .8000), (1.84, .7900), (1.875, .7780), (1.900, .7640), (1.918, .7460), (1.930, .7230), (1.938, .6950), (1.944, .6600))
INWARD = Curve((.235, .102), (.285, .086), (.325, .067), (.345, .058), (.40, .031), (.45, .0125), (.49, .0040), (.515, .0005), (.527, 0), (.534, .0025), (.565, .0115), (.60, .0125), (.70, .0115), (.76, .0135), (.80, .0170), (.83, .0225), (.858, .0335), (.875, .0430), (.89, .0510), (.905, .0570),
               (.918, .0625), (1.0, .0985), (1.1, .1465), (1.2, .1965), (1.285, .2440), (1.42, .3300))
CREASE = Curve((REAR, .822), (-2.14, .834), (-1.9, .858), (-1.53, .8740), (-1.19, .8780), (-1.0, .8730), (-.3, .8510), (0, .8520), (.66, .8680), (.85, .8680), (1.11, .8610), (1.37, .8510), (1.54, .8380), (1.717, .8160), (1.848, .7960), (1.930, .7790))      # the soft edge along the shoulder
BELT = Curve((-1.60, .9280), (-1.30, .9260), (-1.09, .9190), (-.33, .9015), (-.20, .9035), (.50, .9215), (.62, .9250))      # the foot of the side windows
BOTTOM = Curve((REAR, .338), (-2.10, .327), (-1.90, .313), (-1.72, .300), (-1.62, .288), (-1.50, .240), (1.50, .240), (1.64, .258), (1.72, .268), (1.85, .270), (FRONT, .262))
LEAN_S = Curve((.24, .150), (.262, .146), (.30, .114), (.36, .062), (.40, .036), (.425, .021), (.440, .0195), (.450, .024), (.470, .040), (.50, .048), (.56, .044), (.596, .037), (.70, .0240), (.752, .0165), (.762, .0070), (.7715, 0), (.90, 0))      # how far the face leans back over the height
BOW_F = Curve((0, 0), (.25, .0015), (.40, .0080), (.50, .0175), (.60, .0385), (.67, .0600), (.72, .0760), (.75, .0920), (.77, .1100), (.80, .1600))      # and how far it bends back towards the corners
BOW_B = Curve((0, 0), (.50, .0010), (.62, .0030), (.68, .0080), (.722, .0150), (.757, .0290), (.782, .0450), (.80, .0600), (.8140, .0800), (.8285, .1450))
LEAN_B = Curve((.30, .092), (.340, .092), (.352, .086), (.394, .055), (.455, .031), (.52, .013), (.575, .0025), (.60, 0), (.7685, 0), (.7760, .0010), (.80, .0115), (.835, .0270), (.850, .0330), (.90, .0360))      # the tail


class Screen(Windscreen):
    """The pillar keeps its straight edge, but only close to the screen: further down lies the door, which knows nothing of it."""

    def flank(self, x, y):
        straight, (_, _, zh, _, _), (_, _, zf, _, _) = super().flank(x, y), *self.lines[:2]
        if straight is x:
            return x
        z0 = zh + (zf - zh) * min(max((y - self.head) / (self.foot - self.head), 0), 1)
        return lambda z: x(z) + (straight(z) - x(z)) * smooth(z0 - .15, z0 - .04, z)


SCREEN = Screen((.540, .165, 1.2910, .110, .012), (.712, .600, .9400, .137, .0105), (.715, .765, .085), ((.748, .9365), (.597, 1.2914)), .026, (.030, .045), curl=.3, reach=1.05)


def pulled(s):
    """How much of the lean of the face a station has."""
    return smooth(1.72, FRONT, s)


def nosing(s):
    return smooth(1.35, FRONT, s)


def aft(s):
    return smooth(-1.75, REAR, s)


def leaning(s):
    return smooth(-1.98, REAR, s)


TRUE = {}


def at_true(s):
    """Where the flank of a station lies: both ends bend back towards their corners."""
    if s not in TRUE:
        TRUE[s] = s
        if s < -1.75 or s > 1.35:
            a, b = (s - .22, s) if s > 0 else (s, s + .22)
            for _ in range(40):
                y = (a + b) / 2
                x = WIDTH(y) - .01
                a, b = (y, b) if y + nosing(s) * BOW_F(x) + pulled(s) * .014 - aft(s) * BOW_B(x) < s else (a, y)
            TRUE[s] = a
    return TRUE[s]


def upper(s):
    """The same just below the windows, where the stations beside the windscreen are bent."""
    return s - (SCREEN.swept(.72, s) if -.2 < s < 1.3 else 0)


def w(inward):
    return lambda s: WIDTH(at_true(s)) - (inward(s) if callable(inward) else inward)


def low(s):
    return BOTTOM(at_true(s))


def on_wing(s):
    return smooth(.66, .86, upper(s))


def on_boot(s):
    return smooth(-1.36, -1.54, s)


def lid_at(s):
    return HOOD(s) - DROP(s)


def crest(s):
    """(x, z) of the edge below the windows, which runs on as the edge of the wings beside the joints of the bonnet and of the boot."""
    y, f, b = upper(s), on_wing(s), on_boot(s)
    z = BELT(y)
    p = Vector((WIDTH(at_true(s)) - INWARD(z), z))
    limit = WIDTH(at_true(s)) - .030
    if f:
        p = p.lerp(Vector((min(JOINT_X(max(y, .75)) + .016, limit), lid_at(max(y, .75)) - .0040)), f)
    if b:
        p = p.lerp(Vector((min(BOOT_X(s) + .014, limit), BOOT_Z(s) - .0035)), b)
    return p


def crease(s):
    return min(CREASE(at_true(s)), crest(s).y - .008)


def level_at(z, n=1, sharp=False, below=.036, fine=False):
    """A line at one height along the car, unless the bottom rises above it or the shoulder falls below it."""
    height = lambda s: min(max(z, low(s) + .012 + (z - .240) * .20), crease(s) - below)
    return Line(height, w(lambda s: INWARD(height(s))), n, sharp, fine=fine)


def share(t, d, fine=False):
    """A point between the shoulder and the edge below the windows: at the share t of the way up. On the wings the panel is a round roll, and it lies d of the way in; on the doors it follows their curve."""
    def x(s):
        a, c, k = w(lambda s: INWARD(crease(s)))(s), crest(s), max(on_wing(s), on_boot(s))
        z = crease(s) + (c.y - crease(s)) * t
        return (WIDTH(at_true(s)) - INWARD(z)) * (1 - k) + (a + (c.x - a) * d) * k
    return Line(lambda s: crease(s) + (crest(s).y - crease(s)) * t, x, 1, fine=fine)


def up(z, n=2, fine=False):
    """The sides of the cabin lean in from there."""
    def x(s):
        k, c = max(on_wing(s), on_boot(s)), crest(s)
        return (WIDTH(at_true(s)) - INWARD(z)) * (1 - k) + (c.x - .25 * (z - c.y)) * k
    return Line(lambda s: z, x, n, fine=fine)


LINES = [Line(low, w(lambda s: INWARD(low(s))), 1), Line(lambda s: low(s) + .010, w(lambda s: INWARD(low(s) + .012)), 1, fine=True), level_at(.3325, 1), level_at(.345, 1, fine=True), level_at(.400, 1), level_at(.437, 1), level_at(.470, 1), level_at(.500, 1, fine=True), level_at(.515, 1, fine=True), level_at(.527, 1, True),
         level_at(.536, 1, fine=True), level_at(.550, 1, fine=True), level_at(.566, 1, below=.150), level_at(.596, 1, fine=True, below=.125), level_at(.650, 2, below=.095), level_at(.710, 1, below=.062), level_at(.745, 1, fine=True, below=.042), level_at(.7700, 1, below=.024), level_at(.800, 1, fine=True, below=.014), level_at(.826, 1, fine=True, below=.007),
         Line(crease, w(lambda s: INWARD(crease(s))), 1), share(.20, .11, True), share(.42, .25), share(.656, .444, True), share(.84, .66), Line(lambda s: crest(s).y, lambda s: crest(s).x, 1, True), up(.950, 1), up(1.00, 2, True), up(1.10), up(1.20, 1), up(1.285, 1), up(1.32, 1, True), up(1.42, 1)]


BEND, CUT = .6570, .7385


def foot(a):
    """Where the plane of the rear window ends just below its rubber, seen from above: nearly straight in the middle, bent forward beside its corners."""
    return -1.6345 + .1485 * (a / .72) ** 3.58


def edge(a):
    """The front edge of the boot's lid: it follows the rubber as far as BEND, then it runs straight across to the corner of the lid."""
    return -1.6590 + .130 * (a / .72) ** 3.4 if a < BEND else -1.5655 + .0035 * min((a - BEND) / (CUT - BEND), 1)


def window(a, y):
    """Height in the plane of the rear window, and of the metal between its foot and the lid of the boot: a narrow strip that ends in a triangle on each side."""
    h, a = min(a / .57, 1.25) ** 2, min(a, .7625)
    y1, z1, y0, z0, e = -1.260 + .092 * h, 1.2860 - .020 * h, foot(a), .9378 - .0175 * (a / .72) ** 2, edge(a)
    if y > y0:
        return z1 - (z1 - z0) * (y1 - y) / (y1 - y0)
    return z0 - (z0 - boot(a, e) - .0025) * (y0 - y) / (y0 - e) if y > e else 0


def boot(a, s):
    """Height of the boot's lid and of the wing beside it."""
    jx, jz = BOOT_X(s), BOOT_Z(s)
    return jz - .0035 * min((a - jx) / .014, 1.6) ** 1.5 if a > jx else BOOT(s) + (jz - BOOT(s)) * (a / jx) ** (2.4 + .8 * smooth(-1.95, -1.60, s))


def highest(a, b, r=.008):
    """The higher of two surfaces with a small round between them."""
    d = max(r - abs(a - b), 0) / r
    return max(a, b) + d * d * r * .25


def top(x, s):
    a = abs(x)
    if s > .62:      # the bonnet: its middle is as good as flat, beyond the folds it falls to its joints
        c, jz, jx = HOOD(s), lid_at(s), JOINT_X(s)
        if a >= jx:
            return jz - .0040 * min((a - jx) / .016, 1.6) ** 1.5
        t, edge = a / jx, FOLD_X(s) / jx
        u = (t - edge) / (1 - edge)
        return c - (c - jz) * (.09 * (t / edge) ** 2 if t < edge else .09 + .91 * (.70 * u + .30 * u ** 3))
    a = min(a, .80)
    lid = boot(a, s) if s < -1.0 else BOOT(s)
    h = min(a / .57, 1.25) ** 2
    roof = ROOF(s - .092 * smooth(-.72, -1.12, s) * h) - .078 * a * a - .50 * a ** 6
    if s < -.98:
        glass, head = window(a, s), -1.260 + .092 * h
        k = smooth(head + .060, head - .012, s)
        roof = roof * (1 - k) + glass * k if s > head - .012 else glass
        return highest(roof, lid)
    return roof


CORNER_W = Curve((REAR, .008), (-2.19, .010), (-1.62, .012), (-1.46, .018), (-1.30, .026), (-1.12, .036), (-.95, .052), (.30, .052), (.62, .036), (.86, .012), (FRONT, .010))
CORNER_H = Curve((REAR, .007), (-2.19, .009), (-1.62, .010), (-1.46, .016), (-1.30, .022), (-1.12, .028), (-.95, .036), (.30, .036), (.62, .026), (.86, .009), (FRONT, .008))


def corner(s):
    return CORNER_W(s), CORNER_H(s)


def warp(x, y, z):
    a = abs(x)
    under = .13 * a * a * smooth(.500, .445, z)      # the panel below the bumper is bent more than the face
    return x, y - nosing(y) * BOW_F(a) - pulled(y) * (LEAN_S(z) + under) + aft(y) * BOW_B(a) + leaning(y) * LEAN_B(z), z


def across(s):
    """Columns from the corner to the middle: beside the joints of both lids, and along the folds of the bonnet."""
    if -1.42 < s < .62:
        return [0, .035, .08, .14, .21, .30, .40, .52, .64, .76, .88, 1]
    half = crest(s).x - CORNER_W(s)
    if s < 0:
        j = min(max(1 - BOOT_X(s) / half, .006), .05)
        return [0, j * .5, j, j + .022, j + .06, j + .12, .22, .33, .46, .62, .80, 1]
    e = 1 - FOLD_X(s) / half
    return [0, .012, .035, max(.10, e * .40), e * .72, e - .012, e, e + .012, e + .12, e + .27, .5 + (e + .27) / 2, 1]


STATIONS = [REAR, -2.2042, -2.2030, -2.2005, -2.1965, -2.1910, -2.1830, -2.1720, -2.1580, -2.1400, -2.1180, -2.0900, -2.0550, -2.0150, *np.linspace(-1.965, -1.76, 5), -1.730, -1.708, -1.691, -1.675, *np.linspace(-1.661, -1.601, 10), -1.588, -1.5690, -1.5575, *np.linspace(-1.544, -1.440, 8), *np.linspace(-1.415, -1.13, 14), *np.linspace(-1.10, -.96, 5), *np.linspace(-.88, .06, 10), .120,
            *np.linspace(1.10, 1.62, 10), *np.linspace(1.665, 1.86, 6), 1.892, 1.920, 1.944, 1.964, 1.980, 1.9925, 2.0015, 2.0075, 2.0110, 2.0135, 2.0152, FRONT]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .008, .005, screen=SCREEN)
COACH.valley = "flat"
COACH.cols = {None: ([.14, .28, .42, .55, .67, .78, .87, .94, 1], [.16, .32, .48, .62, .74, .84, .92, .97, 1]), "far": (0, 1), "tiny": (0, 1)}      # the panel below the nose is a bow from above

ARCH_F = smooth_line([(1.716, .235), (1.700, .285), (1.676, .312), (1.652, .345), (1.630, .4026), (1.6087, .459), (1.578, .511), (1.535, .5635), (1.4826, .6043), (1.4217, .6287), (1.352, .644), (1.2826, .648), (1.2217, .644), (1.152, .6304), (1.092, .6026), (1.040, .5635), (.999, .5157),
                      (.971, .472), (.936, .411), (.909, .333), (.895, .235)], 2)
ARCH_B = smooth_line([(-.885, .235), (-.905, .329), (-.911, .368), (-.927, .420), (-.953, .472), (-.992, .524), (-1.044, .572), (-1.105, .607), (-1.175, .627), (-1.247, .6348), (-1.321, .633), (-1.391, .620), (-1.452, .5957), (-1.504, .559), (-1.543, .520), (-1.599, .468), (-1.633, .4287),
                      (-1.660, .381), (-1.685, .333), (-1.698, .300), (-1.715, .235)], 2)
DOOR_F = [(.5000, .9280, .010), (.1080, 1.2540, .018), (-.2900, 1.2560, .008), (-.2310, .9100, .008), (.1500, .9180)]
DOOR_B = [(-.3630, 1.2560, .008), (-.3360, .9080, .008), (-.7200, .9160), (-1.0880, .9250, .008), (-.8900, 1.2360, .020), (-.6000, 1.2490)]
BACKLIGHT = mirror_x([(0, 1.2790, .5), (.300, 1.2750, .5), (.5680, 1.2630, .055), (.6300, 1.1350, .5), (.7065, .9390, .006), (.560, .9450, .5), (.350, .9518, .5), (0, .9560, .5)])


def wider(path, d=.013):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


CAR = Family(COACH, (wider(ARCH_F), wider(ARCH_B)), [DOOR_F, DOOR_B], SCREEN.outline(), BACKLIGHT, (-1.600, .610, .350, (-.860, .640)), .46, None, (.011, .034, .034), (None, .0170, .0170), .010, .05, lips=(None, None), rubber=(TIRE, TIRE), under=-.95, bowed=True)

JOINTS = [[(.6560, .8920), (.6592, .8819), (.6696, .8460), (.6780, .7765), (.6840, .6720), (.6880, .5500), (.6850, .5220), (.6820, .4900), (.6826, .4200), (.6826, .3340)],
          [(-.2990, .9000), (-.2970, .8500), (-.2897, .7380), (-.2850, .6130), (-.2850, .5410), (-.2895, .5150), (-.2900, .4900), (-.2870, .4200), (-.2870, .3340)],
          [(-1.1830, .9140), (-1.1890, .8880), (-1.2009, .7940), (-1.2035, .7243), (-1.2043, .6900)]]
AROUND_ARCH = [(-1.2043, .6900), (-1.2020, .6660), (-1.1930, .6550), (-1.1650, .6480), (-1.1220, .6330), (-1.0610, .5980), (-1.0090, .5504), (-.9610, .4896), (-.9300, .4287), (-.9090, .3765), (-.8980, .3340)]


def nose(u, v, d):
    """A point on the face, d ahead of it."""
    return Vector((u, FRONT - BOW_F(abs(u)) - LEAN_S(v) - .13 * u * u * smooth(.500, .445, v) + d, v))


def panel(u, v, d):
    """The same on the even plane of lamps and grille, which the lip of the bonnet stands over."""
    return Vector((u, FRONT - BOW_F(abs(u)) - (.0235 + .13 * (.70 - v)) + d, v))


def back(u, v, d=0.0):
    """A point on the tail, d behind it."""
    return Vector((u, REAR + BOW_B(abs(u)) + LEAN_B(v) - d, v))


MOUTH = mirror_x([(0, .7655, .5), (.6700, .7650, .3), (.7480, .7590, .012), (.7540, .6000, .012), (.6740, .5960, .3), (0, .5960, .5)])
SLOT = mirror_x([(0, .4920, .5), (.6900, .4920, .004), (.6930, .4720, .5), (.6700, .4500, .030), (.5800, .4400, .3), (0, .4370, .5)])
PLATE_BED = [(-.2700, .6000, .012), (.2700, .6000, .012), (.2700, .7380, .012), (-.2700, .7380, .012)]


# --- The pressing ----------------------------------------------------------------------------

CUPS = [((-.1780, -.0290), (.7900, .8470)), ((-1.1250, -.9760), (.8080, .8650))]      # behind the door handles


def cup(ys, zs, r=.012):
    return rounded([(ys[0], zs[0]), (ys[1], zs[0]), (ys[1], zs[1]), (ys[0], zs[1])], r, 3)


def shell(parts, panes):
    def more(skin):
        return [pocket(skin, FROM_FRONT, rounded(MOUTH, .01), .075, TIRE, .05, lift=.03), pocket(skin, FROM_FRONT, rounded(SLOT, .01), .070, TIRE, .05, lift=.03), pocket(skin, FROM_BACK, rounded(PLATE_BED, .012, 3), .010, PAINT, .05, lift=.03)] \
            + both([pocket(skin, SIDE_R, cup(*c), .018, PAINT, .04, draft=.006, lift=.003) for c in CUPS])
    dark = [(TIRE, lambda c, n, z: c.z < .3325 and -1.10 < c.y < 1.10)]      # the sills between the wheels are black
    skin = CAR.shell(parts, panes, more, dark)
    lips_ = [flare(skin, resample([Vector(p) for p in a if p[1] > foot], .040, False), k) for a, foot, k in ((ARCH_F, .275, 1), (ARCH_B, .295, -1))]
    # The joint of the rear door runs along the arch, on its lip.
    out = lips_ + [badges.marked(1)(laid)(Skin(parts[0], lips_[1]), SIDE_R, smooth_line([Vector(p) for p in AROUND_ARCH], 3), .0052, TIRE, .0026, step=.012, tol=.0003)]
    parts += both([o for o in out if o])
    return skin


def flare(skin, path, k_):
    """The arch is pressed out: a broad lip that runs into the ridge along the doors."""
    rows, high_ = [], .60
    for i, p in enumerate(path):
        t = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        out = -out if out.dot(p - Vector((k_ * AXLE - .015, .30))) < 0 else out
        k = smooth(.30, high_, p[1])
        broad = .34 + .66 * k
        row = []
        for u, h in ((0, -.040), (0, .0115), (.0020, .0142), (.0065, .0155), (.020, .0150), (.026, .0142), (.046, .0095), (.066, .0040), (.080, .0006), (.085, -.0014)):
            hit = SIDE_R.shoot(skin, p + out * max(u * (broad if u > .02 else 1), .015))
            if hit:
                back_ = min(u * (broad if u > .02 else 1) - .015, 0)
                row.append(hit[0] + Vector((h * (.35 + .65 * k) * (.12 + .88 * smooth(.285, .400, p[1])) if h > .0005 else h, out.x * back_, out.y * back_)))
        if len(row) == 10:
            rows.append(row)
    o = sheet(rows, PAINT, SIDE_R.d)
    finish(o, 40)
    return o


# --- Sides -----------------------------------------------------------------------------------

def sides(skin):
    joint = badges.marked(1)(laid)
    out = [joint(skin, SIDE_R, smooth_line([Vector(p) for p in line], 3), .0055, TIRE, .0026) for line in JOINTS]
    p = on(skin, SIDE_R)
    # The frames of the windows are black: all around both panes, with the pillar between them.
    out.append(patch("pillar", skin, SIDE_R, [(-.2170, .9060), (-.2790, 1.2690), (-.3740, 1.2690), (-.3480, .9035)], SATIN, .0012, .05))
    for line in ([(.5220, .9240), (.4050, 1.0220), (.2550, 1.1470), (.1080, 1.2700)], [(.1130, 1.2660), (-.1000, 1.2680), (-.2850, 1.2680)], [(-.3700, 1.2680), (-.6000, 1.2630), (-.8960, 1.2510)], [(-.8940, 1.2510), (-1.0000, 1.0850), (-1.1030, .9240)]):
        out.append(laid(skin, SIDE_R, [Vector(q) for q in line], .0190, SATIN, .0022, crown=.0020))
    out.append(laid(skin, SIDE_R, [Vector(q) for q in ((-.2970, .9060), (-.3280, 1.2680))], .0035, RIM, .0030))
    # A bright strip along their foot.
    for a, b in ((.5800, -.2920), (-.3050, -1.1420)):
        ys = np.linspace(a, b, 8)
        out.append(laid(skin, SIDE_R, [Vector((y, BELT(y) - .0040)) for y in ys], .0110, RIM, .0026, crown=.0030))
    out += gutter(skin) + pillar(skin)
    for (y0, y1), (z0, z1) in CUPS:
        # A bright flap over the upper part of the cup.
        ym, zm = (y0 + y1) / 2, z1 - .0215
        at_ = (p(y0 - .006, zm, 0) + p(y1 + .006, zm, 0)) / 2
        out += [box(at_ + Vector((.0010, 0, 0)), (.0190, y1 - y0 - .012, .0340), CHROME, .0060, 3, rot=(0, .16, 0)), box(at_ + Vector((-.0060, 0, -.0190)), (.0100, y1 - y0 - .020, .0060), TIRE, 0)]
    at_, nor, _ = SIDE_R.shoot(skin, (-.1960, .8250))
    out += [turned([(-.002, .0165), (.0040, .0160), (.0065, .0130), (.0060, .0080)], 16, CHROME, at_, nor), turned([(.0060, .0080), (.0070, .0060), (.0066, 0)], 10, TRIM, at_, nor)]
    # The rubber strip on the ridge, bright along its upper edge: a piece for each panel. Those at both ends of the car lie higher.
    for a, b, z in ((1.7800, 1.6250, .5250), (.9350, .6950, .4990), (.6700, -.2740, .4990), (-.3000, -.9250, .4990), (-1.6250, -2.0950, .5170)):
        ys = np.linspace(a, b, max(2, round((a - b) / .16)))
        out.append(strip(skin, SIDE_R, [(y, z) for y in ys], .0190, .0080, TRIM, .10))
        out.append(tube([p(y, z + .0085, .0072) for y in np.linspace(a - .003, b + .003, len(ys))], .0026, RIM, 5))
    return [o for o in out if o]


def gutter(skin):
    """The bright drip rail along the edge of the roof. Behind the rear door it turns down to the foot of the window."""
    roof = [(.1500, 1.2830), (.0600, 1.2870), (-.1000, 1.2905), (-.3000, 1.2895), (-.5000, 1.2860), (-.7200, 1.2800), (-.8800, 1.2725)]
    line = smooth_line([Vector((y, min(z, COACH.rim(y) - .006))) for y, z in roof], 3)
    down = [Vector(q) for q in ((-.9080, 1.2640), (-1.0150, 1.1020), (-1.1330, .9290))]
    front = [Vector((q[0], q[1])) for q in COACH.post(.0045, .03, .94, 13)]
    return [strip(skin, SIDE_R, line, .0110, .0085, RIM, .035), laid(skin, SIDE_R, down, .0130, RIM, .0055, crown=.0030), laid(skin, SIDE_R, front, .0070, TIRE, .0030)]


def pillar(skin):
    """The rear pillar: a field with three rows of narrow slots, which follow the edge of the door."""
    a, b, c, d = Vector((-1.3300, .9330)), Vector((-1.1660, .9330)), Vector((-.9330, 1.2550)), Vector((-1.0520, 1.2430))
    out = [badges.marked(1)(laid)(skin, SIDE_R, rounded([a, b, c, d], .010, 3), .0030, TIRE, .0008, closed=True)]
    for t in (.350, .570, .790):
        foot, head = a.lerp(b, t), d.lerp(c, t)
        at_ = lambda v, u, h: SIDE_R.shoot(skin, foot.lerp(head, v) + Vector((u, 0)))[0] + Vector((h, 0, 0))
        # A rib that rises towards the rear: its face there is the slot, dark and in four pieces.
        vs = np.linspace(.050, .950, 9)
        rib = sheet([[at_(v, .0130, .0004), at_(v, .0020, .0050), at_(v, -.0080, .0072), at_(v, -.0100, .0060)] for v in vs], PAINT, SIDE_R.d)
        finish(rib, 30)
        wall = sheet([[at_(v, -.0100, .0062), at_(v, -.0125, .0004)] for v in vs], PAINT, (0, 1, 0))
        out += [badges.marked(1)(lambda: rib)(), badges.marked(1)(lambda: wall)()]
        for u0, u1 in ((.065, .270), (.290, .500), (.520, .730), (.750, .935)):
            out.append(badges.marked(1)(sheet)([[at_(v, -.0106, .0052), at_(v, -.0150, .0012)] for v in (u0, (u0 + u1) / 2, u1)], TIRE, (-.3, 1, 0)))
    return out


def solid_of(rows, material, angle=40):
    """A closed body from rings of points."""
    n = len(rows[0])
    vs = [tuple(v) for row in rows for v in row]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)] + [tuple(range(n)), tuple((len(rows) - 1) * n + j for j in range(n))]
    o = solid(mesh(vs, fs, [material] * len(fs)))
    finish(o, angle)
    return o


def mirror(skin):
    """A bright mirror with soft corners on the driver's door."""
    rows = []
    for x, y, z, d, h, r in ((.7960, .4020, .9950, .0220, .0600, .5), (.8080, .3980, .9930, .0400, .0880, .9), (.8300, .3920, .9920, .0500, .0990, 1), (.8900, .3800, .9920, .0520, .1000, 1), (.9280, .3700, .9930, .0460, .0940, 1), (.9420, .3660, .9940, .0280, .0700, .6)):
        ring_ = rounded([(-d / 2, -h / 2), (d / 2, -h / 2 + .008), (d / 2, h / 2 - .008), (-d / 2, h / 2)], .016 * r, 2)
        rows.append([Vector((-x, y + p.x, z + p.y)) for p in ring_])
    at_, nor, _ = SIDE_L.shoot(skin, (.4300, .9080))
    arm = smooth_line([at_ + nor * .004, at_ + nor * .030 + Vector((0, -.008, .012)), Vector((-.8300, .4050, .9520))], 3)
    return [solid_of(rows, CHROME), box((-.8680, .3570, .9930), (.1260, .0030, .0800), REFLECTOR, .001, 1, rot=(0, 0, .17)), box(at_ + nor * .003, (.0140, .0620, .0300), CHROME, .0050, 2, rot=(0, .5, 0)), tube(arm, .0095, CHROME, 8)]


def filler(skin):
    """The flap over the filler, on the right only."""
    line = rounded([(-1.9380, .6490), (-1.7690, .6490), (-1.7690, .7770), (-1.9380, .7770)], .034, 4)
    return [badges.marked(1)(laid)(skin, SIDE_R, line, .0045, TIRE, .0024, closed=True)]


# --- Bonnet, roof and boot -------------------------------------------------------------------

def seen(x, s):
    """Where a point of the bonnet at a station lies, seen from above."""
    q = s - SCREEN.swept(x, s) if s < 1.3 else s
    return x, warp(x, q, top(x, q))[1]


def lid(skin, screen):
    """The bonnet with its joints, the row of slots below the screen, the nozzles and the wipers."""
    joint = badges.marked(1)(laid)
    side = [seen(JOINT_X(s), s) for s in (.900, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.78, 1.85, 1.91, 1.955, 1.985, 2.002, 2.010, 2.014)]
    out = both([joint(skin, FROM_TOP, smooth_line([Vector((JOINT_X(.80) - .003, .7800))] + [Vector(p) for p in side], 3), .0056, TIRE, .0028, step=.012, tol=.0002)])
    out.append(joint(skin, FROM_TOP, [Vector(SCREEN.between(1, x)) for x in np.linspace(-.7100, .7100, 31)], .0050, TIRE, .0028, step=.012, tol=.0002))
    # From the bonnet's corner a joint leads back to the foot of the pillar.
    out += both([joint(skin, FROM_TOP, [Vector((.7150, .7650)), Vector((.7340, .7180)), Vector((.7560, .6700))], .0048, TIRE, .0026, step=.012, tol=.0002)])
    for k in range(27):
        for s in SIDES:
            x = s * (.0100 + .0155 * k)
            y = SCREEN.between(.42, x)[1]
            out.append(patch("slot", skin, FROM_TOP, [(x - .0045, y - .0055), (x + .0045, y - .0055), (x + .0045, y + .0055), (x - .0045, y + .0055)], TIRE, .0012, .05))
    for how in (((-.4300, .7300), -.1200, (.0800, .9880), (-.3300, .9820)), ((.1300, .7560), .3400, (.6000, .9820), (.2000, .9880))):
        out += swab(skin, screen, *how)
    for x in (-.2000, .2000):
        at_, nor, _ = FROM_TOP.shoot(skin, (x, .9000))
        out.append(turned([(-.002, .0080), (.0050, .0075), (.0090, .0050), (.0100, 0)], 8, RIM, at_, nor))
    # The aerial stands on the right wing.
    at_, nor, _ = FROM_TOP.shoot(skin, (.7450, .8600))
    out += [turned([(-.004, .0170), (.004, .0165), (.014, .0110), (.022, .0060), (.024, 0)], 12, TIRE, at_, nor), tube([at_ + Vector((0, 0, .018)), at_ + Vector((.0050, -.1200, .7600))], .0018, RIM, 5)]
    return [o for o in out if o]


def held(o):
    """Marks the skin on both sides of the front edge of the boot's lid, so that it keeps its shape from 16 m on: flattened, it came up through the joint and the rubber."""
    marks = o.data.attributes.get("badge") or o.data.attributes.new("badge", "INT", "FACE")
    for p in o.data.polygons:
        c, a = p.center, abs(p.center.x)
        if a < BOOT_X(c.y) and -1.690 < c.y < foot(a) + .025 and .88 < c.z < .970:
            marks.data[p.index].value = 3 + (int(a / .075) + (c.y > edge(a)) + (c.y > foot(a))) % 2


def boot_lid(skin):
    joint = badges.marked(1)(laid)
    side = [Vector((BOOT_X(s), warp(BOOT_X(s), s, top(BOOT_X(s), s))[1])) for s in (-1.5620, -1.60, -1.70, -1.80, -1.90, -2.00, -2.08, -2.14, -2.175, -2.193, -2.2005)]
    out = both([joint(skin, FROM_TOP, smooth_line(side, 3), .0060, TIRE, .0028, step=.012, tol=.0002)])
    out += both([joint(skin, FROM_BACK, [Vector((.7185, .8400)), Vector((.7180, .8050)), Vector((.7160, .7700))], .0058, TIRE, .0028, step=.012, tol=.0002)])
    # Its front edge follows the foot of the window, and each of its corners is cut off straight. From there a filled joint leads to the window's corner.
    # The skin's facets cross this line at an angle, so it is laid on a fine sheet at the height of the lid, or it would waver.
    even = sheet([[Vector((x, y, boot(abs(x), y) + .0028)) for y in np.linspace(-1.680, -1.540, 15)] for x in np.linspace(-.7600, .7600, 77)], PAINT, FROM_TOP.d)
    level = Skin(even)
    bpy.data.objects.remove(even)
    right = [Vector((x, edge(x))) for x in (*np.linspace(.02, .64, 40), BEND, CUT)]
    out.append(joint(level, FROM_TOP, [Vector((-p.x, p.y)) for p in reversed(right)] + right, .0055, TIRE, .0028, step=.012, tol=.0002))
    out += both([weld(skin, FROM_TOP, smooth_line([Vector(p) for p in ((.7290, -1.4760), (.7375, -1.5020), (.7420, -1.5330), (.7395, -1.5600))], 4))])
    out.append(joint(skin, FROM_BACK, [Vector((x, .7715)) for x in np.linspace(-.7160, .7160, 31)], .0062, TIRE, .0028, step=.012, tol=.0002))
    at_, nor, _ = FROM_BACK.shoot(skin, (0, .8240))
    out += [turned([(-.002, .0190), (.0040, .0185), (.0075, .0150), (.0080, .0110)], 18, CHROME, at_, nor), turned([(.0080, .0110), (.0095, .0095), (.0092, 0)], 14, RIM, at_, nor), box(at_ + nor * .0098, (.0022, .0010, .0110), TIRE, 0)]
    # TAUNUS above 1.6 GL on the left, the oval on the right.
    out += badges.shadowed(badges.spot(skin, FROM_BACK, (-.4450, .7030), True), "TAUNUS", .0225, .1700, RIM, bold=.010)
    out += badges.shadowed(badges.spot(skin, FROM_BACK, (-.4300, .6620), True), "1.6 GL", .0320, .2000, RIM, bold=.013)
    out += badges.ford(badges.spot(skin, FROM_BACK, (.4700, .6830), True), .1130)
    return [o for o in out if o]


# --- Nose ------------------------------------------------------------------------------------

LAMP_AT = [(.4030, .6000), (.6720, .6000), (.6720, .7610), (.4030, .7625)]
BULB = Vector((.5350, .6830))


def headlamp():
    """The large lamp: a pale plastic frame with soft corners, a deep bowl, and the fine lines of the pressed glass."""
    frame = rounded(LAMP_AT, .012, 4)
    mid, edge = [Vector(p) for p in badges.grown(frame, -.0040)], [Vector(p) for p in badges.grown(frame, -.0130)]
    rows = [[panel(*a, -.040), panel(*a, .0020), panel(*a.lerp(b, .5), .0055), panel(*b, .0060)] for a, b in zip(frame + frame[:1], mid + mid[:1])]
    seal = sheet(rows, ENAMEL, (0, -1, 0))
    rows = [[panel(*a, .0060), panel(*a.lerp(b, .5), .0052), panel(*b, .0010)] for a, b in zip(mid + mid[:1], edge + edge[:1])]
    border = badges.marked(1)(sheet)(rows, ENAMEL, (0, -1, 0))
    for o in (seal, border):
        finish(o, 40)
        dimmed(o, .55)
    out = [seal, border] + reflector(nose, edge, BULB, (.130, .092))
    a, b, c, d = [Vector(p) for p in LAMP_AT]
    glass = lambda u, z, e: panel(u, z, e + .0030)
    for t in np.linspace(.08, .92, 28):
        low_, high_ = a.lerp(b, t), d.lerp(c, t)
        out.append(hair(glass, [low_.lerp(high_, v) for v in (.09, .50, .91)], .0014))
    out.append(hair(glass, [a.lerp(d, .30).lerp(b.lerp(c, .30), t) for t in np.linspace(.06, .94, 6)], .0016))
    return out


AROUND = Way([(u, panel(u, .680, 0).y) for u in (.6500, .6700, .6900, .7100, .7300)] + [(.7500, 1.9010), (.7620, 1.8800), (.7700, 1.8620)], 1, lambda z: .13 * (.680 - z))


def flasher():
    """The amber glass beside the lamp, bent around the corner by a finger's breadth."""
    us = [AROUND.of_x(.6775), *np.linspace(AROUND.of_x(.6805), AROUND.of_x(.7480), 6), *np.linspace(AROUND.of_x(.7535), AROUND.of_y(1.8840), 3), AROUND.of_y(1.8810)]
    n = len(us) - 1
    ends = lambda i: (.6030 + .0050 * smooth(n - 3, n, i), .7590 - .0070 * smooth(n - 4, n, i))
    rows, bed = [], []
    for i, u in enumerate(us):
        a, b = ends(i)
        e = -.002 if i in (0, n) else .0060
        rows.append([AROUND(u, a, -.004)] + [AROUND(u, a + (b - a) * v, e + (.0012 * math.sin(math.pi * v) if e > 0 else 0)) for v in (.03, .25, .5, .75, .97)] + [AROUND(u, b, -.004)])
        g = -.0040 if i == 0 else .0045 if i == n else 0
        bed.append([AROUND(u + g, z, d) for z, d in ((a - .0050, -.030), (a - .0045, .0012), (b + .0045, .0012), (b + .0050, -.030))])
    o, frame = sheet(rows, AMBER, (-.5, -.85, 0)), sheet(bed, TIRE, (-.5, -.85, 0))
    finish(o, 35)
    finish(frame, 30)
    dimmed(o, .75)
    lines_ = [hair(lambda u, z, d: AROUND(u, z, .0078), [(u, .612), (u, .751)], .0013) for u in np.linspace(us[1] + .004, us[-2] - .004, 11)]
    for h in lines_:
        h.data.materials[0] = mat(AMBER)
        h.data.attributes["badge"].data.foreach_set("value", [6] * len(h.data.polygons))
        dimmed(h, .45)
    return [o, frame] + lines_


def face(parts, skin):
    parts += both(headlamp() + flasher())
    # The grille lies in a frame with soft corners: eight thin bars before the dark.
    frame = rounded(mirror_x([(0, .7630), (.3980, .7620, .014), (.3980, .6000, .014), (0, .5990)]), .3, 4)
    inner = [Vector(p) for p in badges.grown(frame, -.0130)]
    rows = [[panel(*a, -.040), panel(*a, -.0030), panel(*a.lerp(b, .3), .0010), panel(*b, -.0060), panel(*b, -.0320)] for a, b in zip(list(map(Vector, frame + frame[:1])), inner + inner[:1])]
    o = sheet(rows, TRIM, (0, -1, 0))
    finish(o, 35)
    parts.append(o)
    us = np.linspace(-.3860, .3860, 13)
    for k in range(8):
        z = .6200 + .0178 * k
        bar = sheet([[panel(u, z + dz, d) for dz, d in ((.0024, -.0300), (.0028, -.0110), (0, -.0085), (-.0028, -.0110), (-.0024, -.0300))] for u in us], TRIM, (0, -1, 0))
        finish(bar, 25)
        parts.append(bar)
    for x in (-.29, -.19, -.095, .095, .19, .29):
        parts.append(sheet([[panel(x + dx, z, -.0170) for z in (.6130, .6800, .7500)] for dx in (-.0020, .0020)], TRIM, (0, -1, 0)))
    place = badges.Place(panel(0, .6840, -.0060), Vector((0, 1, .10)).normalized(), Vector((0, -.10, 1)).normalized())
    parts += badges.ford(place, .1130, .0070)
    # The slats in the opening below the bumper.
    for z in (.4520, .4640, .4760):
        half = .600 if z < .46 else .665
        parts.append(sheet([[nose(u, z + dz, -.030 - d) for dz, d in ((.0025, .020), (0, 0), (-.0025, .020))] for u in np.linspace(-half, half, 11)], TRIM, (0, -1, 0)))


# --- Tail ------------------------------------------------------------------------------------

LAMPS = Way([(0, back(0, .68).y), (.5000, back(.50, .68).y), (.5800, back(.58, .68).y), (.6300, back(.63, .68).y), (.6700, back(.67, .68).y), (.7000, back(.70, .68).y), (.7250, back(.725, .68).y), (.7480, back(.748, .68).y), (.7700, -2.1690), (.7880, -2.1530), (.8010, -2.1330), (.8090, -2.1080), (.8130, -2.0800)], -1)
SPLIT = .6745


def rear_lamp():
    """Amber above red, with a white field on the inner side. The inner edge slants, the outer end goes around the corner."""
    look, out, ax = Vector((.35, 1, 0)), [], LAMPS.of_x
    inner = lambda z: ax(.5930 + .0660 * (z - .584) / .176)
    outer = lambda z: LAMPS.of_y(-2.1060 - .0220 * (z - .584) / .176)
    at_ = lambda t, z, d: LAMPS(inner(z) + (outer(z) - inner(z)) * t, z, d)

    def field(z0, z1, ts, material, light_, lift=.0125, m=1):
        prof = [(z0, .002), (z0 + .0015, lift - .0015), (z0 + .0045, lift), (z1 - .0045, lift), (z1 - .0015, lift - .0015), (z1, .002)]
        rows = [[at_(t, z, (d if i not in (0, len(ts) - 1) else .001)) for z, d in prof] for i, t in enumerate(ts)]
        o = badges.marked(m)(sheet)(rows, material, look)
        finish(o, 30)
        out.append(dimmed(o, light_))
        return ts, z0, z1

    whole = [0, .012, .10, .22, .34, .46, .58, .70, .80, .90, .985, 1]
    t0, t1 = .085, .355      # the white field
    beside = [t1 + .004, t1 + .012, .46, .58, .70, .80, .90, .985, 1]
    field(.7390, .7600, whole, AMBER, .42)
    field(.6930, .7385, [0, .010, .045, t0 - .008, t0 - .003], AMBER, .52)
    field(.6930, .7385, beside, AMBER, .62)
    field(SPLIT + .0010, .6925, whole, AMBER, .50)
    field(.6950, .7375, [t0, t0 + .008, .22, t1 - .008, t1], PRESSED, .85, .0135)
    out.append(sheet([[at_(t, z, .0040) for z in (.6950, .7375)] for t in (t0, .22, t1)], REFLECTOR, look))
    field(.6480, SPLIT - .0010, whole, TAIL, .30)
    field(.6130, .6475, whole, TAIL, .36, .0115)
    field(.5850, .6125, whole, TAIL, .42)
    # Fine upright ribs in the glass.
    for z0, z1, m, light_ in ((.6960, .7365, AMBER, .40), (.6500, .6720, TAIL, .20), (.6150, .6455, TAIL, .24)):
        for t in np.linspace(.40 if m == AMBER else .03, .97, 15 if m == AMBER else 22):
            h = hair(lambda t_, z, d: at_(t_, z, .0134 if m == AMBER else .0132 if z > .648 else .0124), [(t, z0), (t, z1)], .0018)
            h.data.materials[0] = mat(m)
            h.data.attributes["badge"].data.foreach_set("value", [6] * len(h.data.polygons))
            out.append(dimmed(h, light_))
    bed = sheet([[at_(t, z, d) for z, d in ((.5800, -.010), (.5805, .0030), (.6700, .0036), (.7640, .0030), (.7645, -.010))] for t in (-.012, 0, .10, .22, .34, .46, .58, .70, .80, .90, 1, 1.012)], TIRE, look)
    finish(bed, 30)
    return out + [bed]


def rear(parts, skin):
    parts += both(rear_lamp())
    parts += boot_lid(skin)
    board = number_plate(Vector((0, back(0, .668).y - .0020, .6680)), True, TRIM, PLATE, (.5150, .1080), label=PLATE_TEXT)
    parts += board[:-1] + badges.marked(2)(lambda: [board[-1]])()


# --- Bumpers ---------------------------------------------------------------------------------

BEAM_F = [(.8260, 1.7960), (.8260, 1.8300), (.8255, 1.8800), (.8200, 1.9250), (.8050, 1.9600), (.7800, 1.9830), (.7400, 2.0000), (.6400, 2.0230), (.4500, 2.0490), (.2300, 2.0670), (0, 2.0730)]
CORE_F = [(.7460, 1.7960), (.7460, 1.8280), (.7455, 1.8620), (.7420, 1.8840), (.7340, 1.9010), (.7200, 1.9120), (.6950, 1.9230), (.6050, 1.9450), (.4300, 1.9690), (.2250, 1.9870), (0, 1.9930)]
BEAM_B = [(.8440, -2.0950), (.8440, -2.1300), (.8430, -2.1800), (.8370, -2.2250), (.8220, -2.2550), (.7980, -2.2740), (.7600, -2.2850), (.6400, -2.2940), (.4500, -2.3010), (.2300, -2.3050), (0, -2.3060)]
CORE_B = [(.7640, -2.0950), (.7640, -2.1280), (.7630, -2.1620), (.7590, -2.1830), (.7510, -2.1940), (.7380, -2.2010), (.7150, -2.2060), (.6050, -2.2140), (.4300, -2.2210), (.2250, -2.2250), (0, -2.2260)]
# (height, how far inside the plan): the bright bar with its broad upper face and a rounded foot, and the black rubber along its middle.
BAR = [(.5640, .0780), (.5660, .0500), (.5630, .0260), (.5560, .0120), (.5470, .0050), (.5440, .0070), (.5000, .0070), (.4970, .0050), (.4900, .0060), (.4840, .0140), (.4820, .0280), (.4850, .0780)]
RUBBER = [(.5455, .0090), (.5450, .0010), (.5410, -.0025), (.5220, -.0040), (.5030, -.0025), (.4990, .0010), (.4985, .0090)]


def bumper(front, level=None):
    half, core = (BEAM_F, CORE_F) if front else (BEAM_B, CORE_B)
    lower = 0 if front else .0060
    if level:
        keep = (0, 2, 4, 6, 8, 10) if level == "far" else (0, 3, 6, 10)
        half, core = [half[i] for i in keep], [core[i] for i in keep]
    n = 0 if level else 2
    out = []
    for prof, material, pick in ((BAR, CHROME, (0, 2, 4, 7, 9, 11)), (RUBBER, TRIM, (0, 1, 5, 6))):
        prof = [prof[i] for i in pick] if level else prof
        if material == TRIM and level:
            prof = [(z, d - .006) for z, d in prof]
        o = wrap(plan(half, n), [(z - lower * (1 + (z < .52)), d) for z, d in prof], material, inner=plan(core, n))
        if not level:
            finish(o, 30)
        out.append(o)
    return out


def horn(front):
    """A black rubber horn before the bumper on both sides of the plate."""
    s, y, x0, x1 = (1, 2.0640, .2700, .3200) if front else (-1, -2.3040, .3300, .3800)
    rows = []
    for z, d in ((.4380, .004), (.4440, .020), (.4700, .026), (.5200, .028), (.5600, .026), (.5800, .016), (.5850, .002)):
        z -= 0 if front else .010
        rows.append([Vector((x, y + s * q, z)) for x, q in ((x0, -.060), (x0, d - .008), (x0 + .008, d), (x1 - .008, d), (x1, d - .008), (x1, -.060))])
    return solid_of(rows, TIRE, 50)


def bumpers(parts):
    parts += bumper(True) + bumper(False) + both([horn(True), horn(False)])
    *board, text = number_plate(Vector((0, 2.0810, .5120)), False, TRIM, PLATE, (.5150, .1040), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    # Two housings on the rear bumper light the plate.
    for s in SIDES:
        parts += [box((s * .1150, -2.2560, .5640), (.0700, .0360, .0180), TRIM, .004, 1), box((s * .1150, -2.2460, .5735), (.0480, .0160, .0016), LAMP)]
    # What closes the view below: engine and front axle, the live rear axle, the tank, the silencer and its pipe on the left.
    parts += [box((0, 1.30, .300), (.70, .66, .10), TIRE, .03, 1), box((0, 1.285, .290), (1.18, .10, .07), TIRE, .02, 1), box((0, -1.289, .292), (1.18, .09, .09), TIRE, .03, 1), turned([(-.11, .06), (-.08, .105), (.08, .105), (.11, .06), (.11, 0)], 12, TIRE, (0, -1.289, .292), (0, 1, 0))]
    parts += [box((0, 1.880, .5150), (1.10, .20, .05), TIRE, .01, 1), box((0, -2.150, .5000), (1.10, .24, .05), TIRE, .01, 1), box((.12, -1.780, .355), (.80, .42, .12), TIRE, .03, 1)]
    parts.append(tube([(-.4600, -1.6200, .3400), (-.4600, -1.9800, .3400)], .0560, STEEL, 14))
    pipe = [Vector(q) for q in ((-.4600, -1.9600, .3360), (-.4600, -2.0600, .3280), (-.4640, -2.1500, .3140), (-.4700, -2.2150, .3000))]
    parts += [badges.marked(1)(tube)(smooth_line(pipe, 3), .0190, STEEL, 12), turned([(.0010, .0180), (.0014, .0160), (.0008, 0)], 12, TIRE, pipe[-1], (pipe[-1] - pipe[-2]).normalized())]


def interior(parts):
    cabin(parts, SEAT_AT, [.55, math.pi - .55, math.pi + .55, -.55], .420, .925, .670, shelf=(-1.300, .902, .30), pleats=5, bench=-.10)
    # The shelf follows the foot of the window.
    parts.append(sheet([[Vector((x, -1.440, .9130)), Vector((x, max(-1.700 + .226 * (abs(x) / .72) ** 2.2 + .075, -1.590), .9130))] for x in np.linspace(-.600, .600, 13)], CABIN, (0, 0, 1)))
    CAR.beside_wheels(parts)
    parts += looking_glass(.140, 1.225, (0, 1.330))


def wheel():
    """The sports wheel of the GL: silver steel with a deep rim, eight round spokes between dark openings, and a black hub with a cap."""
    t, n = .0790, 32
    tire = [(.0640, .184), (t, .214), (t, .246), (.0710, .269), (.0530, .2875), (.0320, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[:0:-1]] + [(.003 - tire[0][0], tire[0][1] - .006)])], 28)]
    # Rings from the hub to the rim; of the four steps of each spoke two stand out and two lie in the opening.
    rs, high_, low_ = (.0560, .0720, .0980, .1230, .1330), (.0440, .0520, .0500, .0370, .0300), (.0400, .0260, .0180, .0180, .0280)
    verts, faces, mats = [], [], []
    for i in range(n):
        a, k = math.tau * (i + .5) / n, i % 4
        for q, r in enumerate(rs):
            out_ = k in (0, 1)
            turn = 0 if q in (0, 4) else (.012 if k in (1, 2) else -.012) * (1 if q == 3 else .4)
            verts.append((high_[q] if out_ else low_[q], r * math.cos(a + turn), r * math.sin(a + turn)))
    m = len(rs)
    for i in range(n):
        j = (i + 1) % n
        for q in range(m - 1):
            faces.append((i * m + q, i * m + q + 1, j * m + q + 1, j * m + q))
            mats.append(TIRE if i % 4 == 2 else RIM)
    parts.append(mesh(verts, faces, mats))
    parts.append(spin([(.0660, 0, None), (.0660, .0230, TRIM), (.0610, .0290, TRIM), (.0500, .0310, TRIM), (.0470, .0580, TIRE)], 16))
    parts.append(spin([(.0668, 0, None), (.0668, .0110, RIM)], 12))
    for i in range(4):
        a = math.tau * (i + .5) / 4
        parts.append(turned([(.0010, .0105), (.0120, .0100), (.0150, .0070), (.0152, 0)], 6, TRIM, (.0460, .0470 * math.cos(a), .0470 * math.sin(a)), (1, 0, 0)))
    parts.append(spin([(.0290, .1330, None), (.0240, .1430, RIM), (.0300, .1540, RIM), (.0520, .1610, RIM), (.0640, .1680, RIM), (.0700, .1790, RIM), (.0690, .1845, RIM), (-.0580, .1820, TRIM), (-.0580, 0, TRIM)], 28))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


# --- From afar -------------------------------------------------------------------------------

def traffic(level):
    far = level == "far"
    stations = [REAR, -2.15, -1.655, -1.575, -1.480, -1.18, -.98, 1.10, 1.50, 1.80, 1.96, FRONT] if far else [REAR, -2.12, -1.65, -1.20, -.98, 1.10, 1.70, FRONT]
    keep, CAR.backlight = CAR.backlight, mirror_x([(0, 1.2700, .5), (.5250, 1.2520, .030), (.6880, .9580, .004), (0, .9660, .5)])      # clear of the coarse cabin's corners
    parts, hull = CAR.light(level, stations)
    CAR.backlight = keep
    corners = [panel(u, v, .012) for u, v in LAMP_AT]
    right = [sheet([[corners[0], corners[3]], [corners[1], corners[2]]], LAMP, (0, -1, 0))]
    us = (AROUND.of_x(.677), AROUND.of_x(.740), AROUND.of_y(1.8840))
    right.append(dimmed(sheet([[AROUND(u, z, .013) for z in (.603, .758)] for u in us], AMBER, (-.5, -.85, 0)), .55))
    inner = lambda z: LAMPS.of_x(.593 + .066 * (z - .584) / .176)
    us = [None, LAMPS.of_x(.725), LAMPS.of_x(.780), LAMPS.of_y(-2.112)] if far else [None, LAMPS.of_x(.770), LAMPS.of_y(-2.112)]
    for z0, z1, m, k in ((.584, SPLIT, TAIL, .45), (SPLIT, .760, AMBER, .50)):
        right.append(dimmed(sheet([[LAMPS(inner(z) if u is None else u, z, .020) for z in (z0, z1)] for u in us], m, (.35, 1, 0)), k))
    if far:
        right.append(sheet([[LAMPS(u, z, .026) for z in (.695, .737)] for u in (LAMPS.of_x(.665), LAMPS.of_x(.728))], REFLECTOR, (0, 1, 0)))
        right.append(decal(hull, SIDE_R, [(-.225, .906), (-.285, 1.262), (-.372, 1.262), (-.345, .904)], SATIN, .008))
        right.append(decal(hull, SIDE_R, [(.900, .488), (-.905, .488), (-.905, .509), (.900, .509)], TRIM, .014))
        right.append(decal(hull, SIDE_R, [(-.880, .250), (.880, .250), (.900, .330), (-.890, .330)], TIRE, .014))
    parts += both(right)
    parts.append(decal(hull, FROM_FRONT, mirror_x([(0, .764), (.399, .763), (.399, .598), (0, .597)]), TRIM, .010))
    if far:
        parts += [decal(hull, FROM_FRONT, mirror_x([(0, .487), (.680, .487), (.600, .442), (0, .438)]), TIRE, .012), box((-.870, .382, .993), (.140, .048, .098), CHROME)]
    return [o for o in parts if o] + bumper(True, level) + bumper(False, level) + [box((0, 2.084, .512), (.515, .012, .104), TRIM), box((0, back(0, .668).y - .004, .668), (.515, .012, .108), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    held(parts[0])
    parts += both(sides(skin)) + mirror(skin) + filler(skin) + lid(skin, skin)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    inside = sum(p.area for o in parts for p in o.data.polygons if o.data.materials[p.material_index].name == mat(CABIN).name)
    print("CABIN", round(inside, 2))
    return done(parts, panes, wheel())


def bright(p):
    """The bumpers' ends leave no dark blots on the flanks, and the cups behind the handles are painted."""
    if abs(p.x) > .62 and p.z > .47 and (p.y > 1.66 or p.y < -1.80):
        return .70
    if abs(p.x) > .66 and p.z > .74:
        return .45
    if p.y < -2.12 and .55 < p.z < .80:
        return .55
    return 0


if __name__ == "__main__":
    run(Spec("taunus", AXLE, RADIUS, .158, TRACK, .190, lambda p: True, lift=.014, far_only=traffic, disc=STEEL, far_glass=False, bright=bright), build)
