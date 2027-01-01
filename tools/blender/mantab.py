"""Opel Manta B 1.9 S Berlinetta of 1978: the coupé with the slanted nose. Run as in carkit.py.

Measured in ten photos of eight cars at once, with the wheels as a scale. What makes the shape: a nose without a grille that leans far back between two large lamps, a bonnet whose raised middle runs down to it between
two folds, a small light cabin with a rear window as flat as a hatchback's, a boot that goes on falling, and lamps in dark red frames that turn the corner of the tail. The Berlinetta wears black vinyl from the
windscreen to the tips of the side windows.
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

AXLE, TRACK, RADIUS = 1.259, (.692, .694), .2925
FRONT, REAR = 2.0720, -2.2720
SEAT_AT = (.350, -.200, .418)
PLATE_TEXT = "3164 TK 92"

# Heights along the middle: the roof, the boot, and the raised middle of the bonnet.
ROOF = Curve((-1.30, 1.170), (-1.20, 1.2120), (-1.105, 1.2430), (-1.00, 1.2640), (-.90, 1.2810), (-.80, 1.2940), (-.70, 1.3035), (-.60, 1.3100), (-.45, 1.3165), (-.30, 1.3195), (-.15, 1.3190), (0, 1.3140), (.08, 1.3070), (.157, 1.2965), (.25, 1.2750), (.80, .980))
BOOT = Curve((REAR, .7970), (-2.268, .8005), (-2.255, .8042), (-2.20, .8160), (-2.10, .8400), (-2.0, .8645), (-1.9, .8890), (-1.80, .9100), (-1.70, .9280), (-1.40, .9700))
BOOT_Z = Curve((REAR, .7650), (-2.23, .7790), (-2.20, .7880), (-2.10, .8090), (-2.0, .8280), (-1.85, .8550), (-1.72, .8740), (-1.62, .8850), (-1.50, .8930), (-1.40, .8960))      # at the joints of its lid
BOOT_X = Curve((REAR, .6560), (-2.0, .6600), (-1.85, .6670), (-1.72, .6740), (-1.60, .6830), (-1.40, .6950))
HOOD = Curve((.60, .9360), (.79, .9280), (.94, .9210), (1.16, .9130), (1.27, .9065), (1.38, .8980), (1.485, .8860), (1.59, .8700), (1.70, .8495), (1.81, .8230), (1.87, .8060), (1.92, .7895), (1.95, .7770), (2.00, .7500), (2.10, .690))
WING = Curve((.60, .8990), (.90, .8945), (1.0, .8925), (1.2, .8850), (1.4, .8710), (1.5, .8620), (1.6, .8505), (1.7, .8370), (1.75, .8290), (1.82, .8155), (1.90, .7965), (1.95, .7855), (1.98, .7790), (2.10, .755))      # beside the raised middle
JOINT_Z = Curve((.60, .8800), (.75, .8800), (1.0, .8810), (1.25, .8700), (1.5, .8490), (1.7, .8190), (1.82, .7970), (1.87, .7875), (1.94, .7745), (2.10, .740))
JOINT_X = Curve((.75, .7420), (1.0, .7340), (1.25, .7280), (1.5, .7245), (1.7, .7105), (1.82, .6990), (1.87, .6950), (2.10, .6900))
CREST_X = Curve((.75, .7570), (1.0, .7500), (1.25, .7440), (1.5, .7410), (1.7, .7290), (1.82, .7230), (1.88, .7280), (1.94, .7400), (2.10, .7450))
FOLD_I = Curve((.80, .4060), (.90, .3970), (1.1, .3760), (1.35, .3530), (1.6, .3430), (1.70, .3420), (1.79, .3450), (1.87, .3520), (1.95, .3610), (2.10, .3660))      # the slope between the raised middle and the rest of the bonnet: its upper
FOLD_O = Curve((.80, .4270), (.90, .4260), (1.0, .4300), (1.12, .4340), (1.25, .4360), (1.4, .4350), (1.6, .4310), (1.93, .4240), (2.10, .4240))      # and its lower edge. It is narrow and steep at the screen and gets wider and flatter towards the nose
CROWN = Curve((.80, .0060), (1.1, .0070), (1.4, .0085), (1.75, .0085), (1.93, .0060), (2.10, .0055))      # how far the raised middle falls to its edge

WIDTH = Curve((-2.224, .660), (-2.214, .690), (-2.200, .7090), (-2.182, .7230), (-2.160, .7350), (-2.13, .7450), (-2.10, .7520), (-2.05, .7600), (-2.0, .7665), (-1.9, .7770), (-1.8, .7860), (-1.66, .7970), (-1.54, .8060), (-1.4, .8170), (-1.26, .8260), (-.98, .8320), (-.30, .8350), (.30, .8345),
              (.62, .8330), (.975, .8290), (1.3, .8250), (1.55, .8145), (1.7, .8030), (1.8, .7925), (1.88, .7820), (1.92, .7755), (1.950, .7690), (1.965, .7640), (1.975, .7580), (1.985, .7490), (1.992, .7400), (2.000, .7250), (2.010, .7000))
INWARD = Curve((.235, .102), (.25, .0920), (.28, .0760), (.30, .0665), (.35, .0450), (.40, .0290), (.45, .0165), (.50, .0075), (.55, .0022), (.60, .0002), (.625, 0), (.65, .0010), (.70, .0070), (.745, .0165), (.78, .0290), (.81, .0400), (.835, .0500), (.86, .0615), (.88, .0705), (.90, .0790),
               (1.0, .1185), (1.1, .1575), (1.2, .1985), (1.262, .2270), (1.42, .3150))
CREASE = Curve((REAR, .735), (-2.2, .750), (-2.1, .763), (-1.9, .788), (-1.7, .806), (-1.4, .826), (-1.0, .838), (.62, .840), (1.0, .834), (1.25, .824), (1.5, .804), (1.7, .777), (1.82, .757), (1.9, .744), (1.95, .736))      # the soft edge along the shoulder
BELT = Curve((-1.487, .8685), (-1.40, .8695), (-1.30, .8690), (-.90, .8640), (-.30, .8640), (.20, .8700), (.50, .8765), (.62, .8800))      # the foot of the side windows
EDGE_X = Curve((-2.30, .6560), (-2.23, .6790), (-2.18, .6895), (-2.06, .7045), (-1.90, .7165), (-1.75, .7215), (-1.60, .7240), (-1.487, .7275))      # behind them it runs on as a sharp edge to the corner of the tail,
EDGE_Z = Curve((-2.30, .7520), (-2.23, .7680), (-2.18, .7785), (-2.06, .8005), (-1.90, .8250), (-1.75, .8440), (-1.60, .8585), (-1.487, .8685))      # and an even strip lies between it and the lid of the boot
BOTTOM = Curve((REAR, .3180), (-2.15, .3290), (-1.95, .3260), (-1.75, .3180), (-1.62, .3110), (-1.50, .250), (-.90, .2500), (0, .2460), (.90, .2480), (1.50, .250), (1.64, .2960), (1.80, .2965), (1.88, .2900), (FRONT, .2760))
LEAN_S = Curve((.240, .092), (.276, .074), (.300, .060), (.330, .045), (.360, .034), (.390, .030), (.440, .028), (.500, .020), (.560, .006), (.600, 0), (.700, .0400), (.7755, .0702), (.90, .120))      # how far the face leans back over the height: where the lamps are,
LEAN_M = Curve((.240, .092), (.276, .074), (.300, .060), (.330, .045), (.360, .034), (.390, .030), (.440, .028), (.500, .020), (.560, .006), (.600, 0), (.639, .0140), (.700, .0430), (.730, .0650), (.755, .0920), (.775, .1220), (.79, .150), (.82, .22))      # and between them
BOW_F = Curve((0, 0), (.20, .0060), (.30, .0125), (.37, .0175), (.42, .0205), (.50, .0300), (.60, .0470), (.70, .0660), (.745, .0790), (.758, .0880), (.768, .1020), (.780, .1400), (.80, .2000))      # and how far it bends back towards the corners
BOW_B = Curve((0, 0), (.25, .0050), (.50, .0200), (.60, .0320), (.655, .0430), (.690, .0560), (.715, .0740), (.735, .0980), (.747, .1250), (.757, .1600), (.80, .2600))
LEAN_B = Curve((.300, .150), (.318, .140), (.335, .125), (.36, .098), (.40, .066), (.45, .042), (.50, .030), (.57, .0225), (.66, .0120), (.6970, .0060), (.7030, .0020), (.72, 0), (.74, .0005), (.78, .0110), (.797, .0180), (.83, .0330))      # the tail


class Screen(Windscreen):
    """The pillar keeps its straight edge, but only close to the screen: further down lies the door, which knows nothing of it."""

    def flank(self, x, y):
        straight, (_, _, zh, _, _), (_, _, zf, _, _) = super().flank(x, y), *self.lines[:2]
        if straight is x:
            return x
        z0 = zh + (zf - zh) * min(max((y - self.head) / (self.foot - self.head), 0), 1)
        return lambda z: x(z) + (straight(z) - x(z)) * smooth(z0 - .15, z0 - .04, z)


SCREEN = Screen((.5650, .1070, 1.2690, .0500, .0275), (.7480, .6190, .8900, .1540, .0360), (.7420, .7520, .1550), ((.7585, .8880), (.6130, 1.2700)), .026, (.030, .045), curl=.4, reach=1.05)


def pulled(s):
    """How much of the lean of the face a station has."""
    return smooth(1.72, FRONT, s)


def nosing(s):
    return smooth(1.35, FRONT, s)


def aft(s):
    return smooth(-1.75, REAR, s)


def leaning(s):
    return smooth(-1.98, REAR, s)


def lean(a, z):
    """How far the face leans back at a place. Between the lamps it lies deeper the higher one looks, with a slope on both sides."""
    lamps = LEAN_S(z) - .07 * max(z - .600, 0) * min(max((a - .41) / .34, 0), 1.1)
    if a > .412 or z < .600:
        return lamps
    return lamps + (LEAN_M(z) + .008 * smooth(.60, .66, z) * (a / .37) ** 2 - lamps) * (1 - smooth(.366, .412, a))


def lip(a, z):
    """The panel below the bumper bends back much more than the face, to the arches."""
    return .34 * a * a * a * (.35 + .65 * smooth(.35, .75, a)) * smooth(.480, .320, z)


def step(a, z):
    """The lid of the boot stands proud of the panel with the lamps."""
    return .0085 * smooth(.7025, .6975, z) * smooth(.40, .55, z) * (1 - smooth(.650, .668, a))


TRUE = {}


def at_true(s):
    """Where the flank of a station lies: both ends bend back towards their corners."""
    if s not in TRUE:
        TRUE[s] = s
        if s < -1.75 or s > 1.35:
            a, b = (s - .26, s) if s > 0 else (s, s + .26)
            for _ in range(40):
                y = (a + b) / 2
                x = WIDTH(y) - .004
                a, b = (y, b) if y + nosing(s) * BOW_F(x) + pulled(s) * .004 - aft(s) * BOW_B(x) - leaning(s) * .016 < s else (a, y)
            TRUE[s] = a
    return TRUE[s]


def upper(s):
    """The same just below the windows, where the stations beside the windscreen are bent."""
    return s - (SCREEN.swept(.742, s) if -.2 < s < 1.3 else 0)


def low(s):
    return BOTTOM(at_true(s))


def on_wing(s):
    return smooth(.64, .80, upper(s))


def placed(x, s, z):
    """Where a point of a station ends up along the car."""
    a = abs(x)
    if s > 0:
        # The middle leans back three times as far as the lamps, so it begins earlier: at the lamps' pace six stations lay within a hand's breadth, where the fold of the bonnet runs out.
        mid = (1 - smooth(.366, .440, a)) * smooth(.600, .680, z)
        return s - nosing(s) * BOW_F(a) - (pulled(s) * (1 - mid) + smooth(1.42, FRONT, s) * mid) * (lean(a, z) + lip(a, z))
    return s + aft(s) * BOW_B(a) + leaning(s) * (LEAN_B(z) + step(a, z))


def solved(x, s, height):
    """The height of a surface given in the car's own places, at a station whose place depends on that height."""
    z = height(x, s)
    if s > 1.35 or s < -1.75:
        lo, hi = .60, 1.0
        for _ in range(26):
            z = (lo + hi) / 2
            if height(x, placed(x, s, z)) > z:
                lo = z
            else:
                hi = z
    return z


TIP = -1.487      # where the side windows end


def met(s, x, z):
    """(x, z) of a line along the boot at a station: the end of the car bends it back."""
    y = s
    for _ in range(40):
        y = (y + placed(x(y), s, z(y))) / 2
    return Vector((x(y), z(y)))


def crest(s):
    """(x, z) of the edge below the windows, which runs on as the edge of the wings beside the joints of the bonnet and along the boot."""
    if s <= TIP:
        return met(s, EDGE_X, EDGE_Z)
    y, f = upper(s), on_wing(s)
    t = at_true(s)
    z = BELT(y)
    p = Vector((WIDTH(t) - INWARD(z) - LEANT * smooth(-.90, -1.45, s), z))
    if f:
        x = min(CREST_X(max(t if s > 1.3 else y, .75)), WIDTH(t) - .026)
        p = p.lerp(Vector((x, (solved(x, s, bonnet) if s > 1.3 else bonnet(x, max(y, .75))) - .0010)), f)
    return p


LEANT = WIDTH(TIP) - INWARD(EDGE_Z(TIP)) - EDGE_X(TIP)


CRESTS = {}


def crest_at(s):
    if s not in CRESTS:
        CRESTS[s] = crest(s)
    return CRESTS[s]


def inward(s, z):
    """How far the flank leans in at a height. Towards the rear pillar and along the boot the shoulder leans in more than on the doors."""
    if s > -.90 or z < .68:
        return INWARD(z)
    c = crest_at(s)
    more = WIDTH(at_true(s)) - INWARD(c.y) - c.x
    return INWARD(z) + more * (((z - .68) / (c.y - .68)) ** 1.3 if z < c.y else 1 - smooth(c.y + .06, 1.19, z))


def side(height):
    """The flank along a line at that height."""
    return lambda s: WIDTH(at_true(s)) - inward(s, height(s))


def crease(s):
    return min(CREASE(at_true(s)), crest_at(s).y - .008)


def level_at(z, n=1, sharp=False, below=.036, fine=False):
    """A line at one height along the car, unless the bottom rises above it or the shoulder falls below it."""
    height = lambda s: min(max(z, low(s) + .012 + (z - .240) * .20), crease(s) - below)
    return Line(height, side(height), n, sharp, fine=fine)


def share(t, d, fine=False):
    """A point between the shoulder and the edge below the windows: at the share t of the way up. On the wings the panel is a round roll, and it lies d of the way in; elsewhere it follows the curve of the doors."""
    def x(s):
        a, c, k = side(crease)(s), crest_at(s), on_wing(s)
        z = crease(s) + (c.y - crease(s)) * t
        return (WIDTH(at_true(s)) - inward(s, z)) * (1 - k) + (a + (c.x - a) * d) * k
    return Line(lambda s: crease(s) + (crest_at(s).y - crease(s)) * t, x, 1, fine=fine)


def up(z, n=2, fine=False):
    """The sides of the cabin lean in from there."""
    def x(s):
        k, c = on_wing(s), crest_at(s)
        return (WIDTH(at_true(s)) - inward(s, z)) * (1 - k) + (c.x - .25 * (z - c.y)) * k
    return Line(lambda s: z, x, n, fine=fine)


# --- What one sees from above ----------------------------------------------------------------

def soft(y):
    """How round the two edges of the fold are, and how far they reach beyond it: crisp from the screen on, and a soft corner beside the lamp, where the fold runs out and the lamp begins to stand above the middle."""
    k = smooth(1.50, 1.83, y)
    return k, .024 * k


def bonnet(x, y):
    a = abs(x)
    o, j, jx, fi, fo = WING(y), JOINT_Z(y), JOINT_X(max(y, .75)), FOLD_I(y), FOLD_O(y)
    if a >= jx:
        d = min(a - jx, .07)
        return j - .22 * d - 2.4 * d * d
    outer = o + (j - o) * (max(a - fo, 0) / (jx - fo)) ** 1.4
    middle = HOOD(y) - CROWN(y) * min(a / fi, 1) ** 2
    k, broad = soft(y)
    t = min(max((a - fi + broad) / (fo - fi + 2 * broad), 0), 1)
    return middle + (outer - middle) * (t + (t * t * (3 - 2 * t) - t) * k)


def deck(x, y):
    a = min(abs(x), .80)
    jx, jz = BOOT_X(y), BOOT_Z(y)
    if a > jx:
        return jz + (EDGE_Z(y) - jz) * (a - jx) / (EDGE_X(y) - jx)
    return BOOT(y) + (jz - BOOT(y)) * (a / jx) ** 2.1


def rear_foot(a):
    """(y, z) of the lower edge of the rear window's seal."""
    q = min(a / .690, 1.12)
    return -1.795 + .185 * q ** 2.2, .9180 - .0320 * q * q


def rear_head(a):
    q = min(a / .566, 1.35)
    return -1.105 + .105 * q * q, 1.2430 - .0310 * q * q


def window(a, y):
    """Height in the plane of the rear window."""
    (y0, z0), (y1, z1) = rear_foot(a), rear_head(a)
    return z1 - (z1 - z0) * (y1 - y) / (y1 - y0) if y > y0 else z0 - .55 * (y0 - y)


def highest(a, b, r=.008):
    """The higher of two surfaces with a small round between them."""
    d = max(r - abs(a - b), 0) / r
    return max(a, b) + d * d * r * .25


def top(x, s):
    if s > .60:
        return solved(x, s, bonnet)
    a = min(abs(x), .80)
    lid = solved(a, s, deck) if s < -1.0 else 0
    if s < -1.90:
        return lid
    q = min(a / .566, 1.3)
    roof = ROOF(s - .105 * smooth(-.62, -1.02, s) * q * q) - .080 * a * a - .42 * a ** 6
    if s < -.84:
        glass, head = window(a, s), rear_head(a)[0]
        k = smooth(head + .070, head - .012, s)
        roof = roof * (1 - k) + glass * k if s > head - .012 else glass
        return highest(roof, lid)
    return roof


CORNER_W = Curve((REAR, .008), (-2.20, .012), (-1.75, .016), (-1.60, .022), (-1.40, .034), (-1.12, .044), (-.90, .054), (.28, .054), (.62, .036), (.86, .018), (1.6, .016), (1.9, .012), (FRONT, .007))
CORNER_H = Curve((REAR, .006), (-2.20, .009), (-1.75, .010), (-1.60, .014), (-1.40, .022), (-1.12, .030), (-.90, .034), (.28, .034), (.62, .024), (.86, .012), (1.6, .010), (1.9, .008), (FRONT, .005))


FRAME = [(.5480, .8780), (.3260, 1.0750), (.1390, 1.2215), (.0980, 1.2480), (.0500, 1.2610), (-.1660, 1.2645), (-.3200, 1.2610), (-.4700, 1.2540), (-.6000, 1.2420), (-.7200, 1.2255), (-.8000, 1.2065), (-.8600, 1.1840), (-.9870, 1.1320), (-1.2080, 1.0290), (-1.4895, .8765)]      # the bright strip over the side windows
OVER = Curve(*[(y, z + .012) for y, z in FRAME[:8:-1]])
FOOT = -1.613      # where the corner of the rear window meets the boot
FLAT = Curve((-1.62, 1), (-1.48, .94), (-1.30, .86), (-1.10, .50), (-.90, 0))      # how flat the rear pillar is, from its foot to the roof
CORNERS = {}


def beside(s):
    """(x, z) of the inner edge of the rear pillar beside the rear window, and of the strip that runs on from it, at the joint of the lid."""
    b = .600
    for _ in range(12):
        b = .5450 + (1.2060 - min(top(b, s), 1.2060)) * .3974 + .020
    if s < -1.60:
        b += (met(s, BOOT_X, BOOT_Z).x - b) * smooth(-1.60, -1.66, s)
    return Vector((b, top(b, s)))


def foot(s):
    """(x, z) of the line where the pillar ends: straight from the tip of the side windows to the corner of the rear window. There the flat panel folds into the strip."""
    if s >= TIP:
        z = crest_at(s).y + .0004 + .0120 * smooth(TIP, -1.44, s)
        return Vector((WIDTH(at_true(s)) - inward(s, z) if s < .60 else crest_at(s).x - .003, z))
    return crest_at(TIP).lerp(beside(FOOT), (TIP - s) / (TIP - FOOT)) if s > FOOT else beside(s)


FEET = {}


def foot_at(s):
    if s not in FEET:
        FEET[s] = foot(s)
    return FEET[s]


def corner(s):
    """The rear pillar is one flat panel from the strip over the side windows to the rear window."""
    if s >= -.90:
        return CORNER_W(s), CORNER_H(s)
    if s not in CORNERS:
        flank, low_ = COACH.flank(s), foot_at(min(s, TIP)).y
        z = COACH.edge(s, flank)
        x = flank(z)
        a = OVER(s) + (low_ - OVER(s)) * smooth(-1.450, TIP, s)
        b = beside(s).x
        k = smooth(-.90, -1.10, s)
        CORNERS[s] = CORNER_W(s) * (1 - k) + (x - b) * k, CORNER_H(s) * (1 - k) + (z - a) * k
    return CORNERS[s]


def warp(x, y, z):
    return x, placed(x, y, z) if abs(y) > 1.35 else y, z


def across(s):
    """Columns from the corner to the middle: beside the joints of both lids, and along the slopes of the bonnet."""
    if -1.42 < s < .60:
        return [0, .035, .08, .14, .21, .30, .40, .52, .64, .76, .88, 1]
    if s < 0:
        return [0, .02, .05, .09, .15, .22, .31, .42, .54, .68, .84, 1]
    half = crest_at(s).x - CORNER_W(s)
    y = at_true(s) if s > 1.3 else s
    fi, fo = FOLD_I(y), FOLD_O(y)
    r = min(.24 * (fo - fi), .016)      # the lower edge is a little hollow, the upper one crisp
    k, broad = soft(y)
    fold = [a * (1 - k) + (fo + broad + (fi - fo - 2 * broad) * q) * k for a, q in zip((fo + .003, fo - r, fi + .3 * r, fi - .004), (.07, .34, .66, .93))]
    return [0] + [1 - x / half for x in (half - .010, half - .030, (half + fo) / 2, fo + .030 + .008 * k, *fold, fi - .060, .16, 0)]


LINES = [Line(low, side(low), 1), Line(lambda s: low(s) + .010, side(lambda s: low(s) + .012), 1, fine=True), level_at(.330, 1), level_at(.360, 1, fine=True), level_at(.400, 1), level_at(.450, 1), level_at(.500, 1), level_at(.550, 1, fine=True), level_at(.600, 1),
         level_at(.635, 1, fine=True, below=.075), level_at(.665, 1, below=.055), level_at(.6965, 1, below=.0400), level_at(.7035, 1, below=.0330), level_at(.725, 1, below=.018), level_at(.750, 1, fine=True, below=.009), level_at(.790, 1, fine=True, below=.005),
         Line(crease, side(crease), 1), share(.20, .11, True), share(.42, .25), share(.656, .444, True), share(.84, .66), share(.94, .84, True), Line(lambda s: crest_at(s).y, lambda s: crest_at(s).x, 1, True), Line(lambda s: foot_at(s).y, lambda s: foot_at(s).x, 1, True), up(.905, 1), up(.95, 2, True), up(1.05), up(1.15, 1), up(1.235, 1), up(1.29, 1, True), up(1.40, 1)]

STATIONS = [REAR, -2.2712, -2.2700, -2.2670, -2.2620, -2.2550, -2.2450, -2.2320, -2.2150, -2.1950, -2.1700, -2.1400, -2.1050, -2.0650, *np.linspace(-2.02, -1.82, 5), -1.785, -1.755, -1.725, -1.695, -1.670, -1.642, FOOT, -1.592, -1.571, -1.550, -1.529, -1.508, TIP, -1.472, -1.455, *np.linspace(-1.42, -1.13, 11), *np.linspace(-1.10, -.92, 7), *np.linspace(-.84, .00, 9), .055,
            *np.linspace(1.15, 1.62, 9), *np.linspace(1.665, 1.90, 7), 1.930, 1.956, 1.980, 2.000, 2.018, 2.032, 2.044, 2.053, 2.0600, 2.0650, 2.0685, 2.0706, FRONT]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .007, .005, screen=SCREEN)
COACH.valley = "flat"
COACH.bevel = FLAT
COACH.cols = {None: ([.18, .36, .53, .68, .80, .885, .925, .955, .98, 1], [.15, .30, .44, .485, .510, .535, .565, .66, .76, .86, .93, .972, 1]), "far": (0, 1), "tiny": (0, 1)}

ARCH_F = smooth_line([(1.642, .235), (1.636, .290), (1.624, .365), (1.614, .4330), (1.588, .5030), (1.543, .5670), (1.473, .6115), (1.384, .6370), (1.281, .6490), (1.180, .6400), (1.085, .6170), (1.001, .5667), (.951, .5030), (.915, .4070), (.900, .330), (.893, .235)], 2)
ARCH_B = smooth_line([(-.902, .235), (-.903, .311), (-.9095, .400), (-.9443, .490), (-1.014, .5735), (-1.112, .6270), (-1.2515, .6470), (-1.389, .6305), (-1.487, .5870), (-1.556, .5180), (-1.5945, .4285), (-1.609, .338), (-1.618, .235)], 2)
DOOR = [(.4840, .8900, .008), (.0830, 1.2270, .018), (-.1000, 1.2395), (-.3000, 1.2385), (-.5870, 1.2230, .008), (-.5190, .8810, .008), (.0000, .8820)]
QUARTER = [(-.7460, 1.1880, .008), (-.7130, .8820, .008), (-1.2900, .8890, .020), (-1.3250, .9300, .024), (-.9870, 1.0990), (-.8300, 1.1690, .040)]
BACKLIGHT = mirror_x([(0, 1.2330, .5), (.300, 1.2255, .5), (.5450, 1.2060, .020), (.6670, .8990, .020), (.350, .9210, .5), (0, .9290, .5)])


def wider(path, d=.013):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


CAR = Family(COACH, (wider(ARCH_F), wider(ARCH_B)), [DOOR, QUARTER], SCREEN.outline(), BACKLIGHT, (-1.660, .640, .345, (-.880, .620)), .46, None, (.011, .030, .028), (None, .0080, None), .010, .05, lips=(None, None), rubber=(TIRE, TIRE), under=-.95, bowed=True)

JOINTS = [[(.5980, .8740), (.6120, .8560), (.6480, .7850), (.6800, .7000), (.6950, .6400), (.6990, .5600), (.6985, .4700), (.6920, .3700), (.6780, .2820), (.6740, .2560)],
          [(-.5260, .8580), (-.5430, .8000), (-.5560, .7200), (-.5620, .6200), (-.5640, .5000), (-.5660, .3800), (-.5680, .2840)],
          [(-.5680, .2840), (-.2000, .2800), (.3000, .2770), (.6720, .2760)]]


def nose(u, v, d):
    """A point on the face, d ahead of it."""
    a = abs(u)
    return Vector((u, FRONT - BOW_F(a) - lean(a, v) - lip(a, v) + d, v))


def lamp(u, v, d):
    """The same on the even glass of the headlamps."""
    t = (abs(u) - .411) / .339
    return Vector((u, 2.0450 - .0560 * max(t, 0) ** 1.35 - (v - .607) * (.415 - .075 * t) + d, v))


def back(u, v, d=0.0):
    """A point on the tail, d behind it."""
    a = abs(u)
    return Vector((u, REAR + BOW_B(a) + LEAN_B(v) + step(a, v) - d, v))


# --- The pressing ----------------------------------------------------------------------------

LAMP_AT = [(.4110, .6080), (.7500, .6070), (.7410, .7540), (.4230, .7665)]
MOUTH = mirror_x([(0, .5300, .5), (.7180, .5300, .004), (.7160, .4550, .030), (.6750, .4120, .040), (.5400, .3980, .3), (0, .3900, .5)])
SLOTS = [[(.0400, .6400, .006), (.3500, .6400, .006), (.3560, .6720, .006), (.0400, .6720, .006)]]
CUP = [(-.4960, .7560), (-.3560, .7560), (-.3560, .8060), (-.4960, .8060)]      # behind the door handle


def ends(a):
    """Where the vinyl ends: along the foot of the rear window, and in a straight line from its corner to the tip of the side windows."""
    b = foot_at(FOOT).x
    return rear_foot(a)[0] - .004 if a < .660 else np.interp(a, [.660, b, EDGE_X(TIP), EDGE_X(TIP) + .001], [rear_foot(.660)[0] - .004, FOOT, TIP, 9])


def vinyl(c, n, z):
    """The Berlinetta's black vinyl: roof and pillars, down to the line on which the side windows stand."""
    a = abs(c.x)
    if not -1.80 < c.y < .78:
        return False
    if abs(n.x) > .55 and n.z < .75:
        return c.z > BELT(c.y) + .0030 and (c.y > -1.10 or c.y > ends(a)) and c.y < .66
    return c.z > .86 and ends(a) < c.y < SCREEN.y(1, a) - .004


def edged(hull):
    """Around the rear window and at the foot of its pillars the vinyl ends in even lines: the pressing is split along them."""
    half = [(x, ends(x)) for x in (*np.linspace(0, .660, 9), foot_at(FOOT).x, EDGE_X(TIP))] + [(crest_at(y).x - .002, y) for y in (-1.472, -1.40, -1.30, -1.20, -1.10)]
    painted(hull, FROM_TOP, [(-x, y) for x, y in half[:0:-1]] + half, SATIN)
    sill = [(y, BELT(y) + .0030) for y in (-1.10, -1.20, -1.30, -1.40, -1.472)] + [(TIP, .8690), (TIP, 1.30), (-1.10, 1.30)]
    for f in SIDE_R, SIDE_L:
        painted(hull, f, sill, SATIN)


def shell(parts, panes):
    def more(skin):
        return [pocket(skin, FROM_FRONT, rounded(MOUTH, .01), .075, TIRE, .05, lift=.03)] + both([pocket(skin, FROM_FRONT, rounded(LAMP_AT, .020, 4), .070, TIRE, .05, lift=.03), pocket(skin, SIDE_R, rounded(CUP, .016, 3), .018, PAINT, .04, draft=.006, lift=.003)]
                                                                                                + [pocket(skin, FROM_FRONT, rounded(q, .006, 3), .050, TIRE, .05, lift=.03) for q in SLOTS])
    skin = CAR.shell(parts, panes, more, [(SATIN, lambda c, n, z: vinyl(c, n, z) and c.y > -1.10)], edged)
    # The bright line on the rubber of the rear window lies clear of it: at the usual height it sank into the wide rubber along the foot.
    parts.append(ribbon(skin, FROM_BACK, rounded(BACKLIGHT, .05), .0080, CHROME, .0062, True, .022, .0020))
    lips_ = [flare(skin, resample([Vector(p) for p in a if p[1] > foot], .040, False), k) for a, foot, k in ((ARCH_F, .300, 1), (ARCH_B, .314, -1))]
    parts += both(lips_)
    return skin


def flare(skin, path, k_):
    """The arch is pressed out a little, and a bright strip follows its edge."""
    rows = []
    for i, p in enumerate(path):
        t = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        out = -out if out.dot(p - Vector((k_ * AXLE, .30))) < 0 else out
        k = smooth(.29, .52, p[1])
        broad = .30 + .70 * k
        row = []
        for u, h in ((0, -.036), (0, .0060), (.0020, .0082), (.0090, .0082), (.0110, .0050), (.0150, .0052), (.026, .0048), (.042, .0026), (.056, .0004), (.060, -.0014)):
            v = u * (broad if u > .016 else 1)
            hit = SIDE_R.shoot(skin, p + out * max(v, .015))
            if hit:
                back_ = min(v - .015, 0)
                row.append(hit[0] + Vector((h if h < .0005 or u < .012 else h * k, out.x * back_, out.y * back_)))
        if len(row) == 10:
            rows.append(row)
    n = len(rows[0])
    o = mesh([tuple(v) for row in rows for v in row], [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n - 1)], [TIRE if j == 0 else RIM if j < 4 else PAINT for i in range(len(rows) - 1) for j in range(n - 1)])
    if sum(q.normal.x * q.area for q in o.data.polygons) < 0:
        o.data.flip_normals()
    finish(o, 40)
    return o


# --- Sides -----------------------------------------------------------------------------------

def sides(skin):
    joint = badges.marked(1)(laid)
    out = [joint(skin, SIDE_R, smooth_line([Vector(p) for p in line], 3) if len(line) > 4 else [Vector(p) for p in line], .0055, TIRE, .0026) for line in JOINTS]
    p = on(skin, SIDE_R)
    # Black between the panes and the bright strip: the frame of the door, the field between both windows with three upright slats, and the tip behind the quarter light.
    out.append(patch("pillar", skin, SIDE_R, [(-.5060, .8740), (-.5760, 1.2360), (-.7560, 1.2100), (-.7230, .8740)], TIRE, .0012, .05))
    for t in (.26, .52, .78):
        foot, head = Vector((-.5250 - .1900 * t, .8800)), Vector((-.5930 - .1500 * t, 1.2260 - .0240 * t))
        out.append(strip(skin, SIDE_R, [foot.lerp(head, v) for v in (0, .5, 1)], .0260, .0060, SATIN, .10))
    inner = lambda line, d: badges.grown(line, d)
    frame = smooth_line([Vector(q) for q in FRAME], 3)
    out.append(strip(skin, SIDE_R, frame, .0125, .0058, RIM, .035))
    belt = [Vector((y, BELT(y) + .0010)) for y in np.linspace(.5400, -1.4840, 19)]
    out.append(strip(skin, SIDE_R, belt, .0135, .0058, RIM, .10))
    for line in ([(.5080, .8860), (.3140, 1.0600), (.1300, 1.2100), (.0900, 1.2350), (.0400, 1.2490), (-.1660, 1.2520), (-.3200, 1.2485), (-.5900, 1.2310)], [(-.7450, 1.2060), (-.8080, 1.1890), (-.9870, 1.1160), (-1.2080, 1.0130), (-1.3600, .9330)]):
        out.append(laid(skin, SIDE_R, [Vector(q) for q in line], .0180, SATIN, .0022, crown=.0010))
    out.append(patch("tip", skin, SIDE_R, [(-1.2850, .8790), (-1.4600, .8800), (-1.3300, .9500), (-1.3080, .9300)], SATIN, .0014, .05))
    # The sill shines from arch to arch.
    out.append(laid(skin, SIDE_R, [Vector((y, BOTTOM(y) + .0085)) for y in np.linspace(.8800, -.8960, 9)], .0120, RIM, .0022, crown=.0030))
    # The handle lies over its cup, with the button of the lock ahead of it.
    at_ = (p(-.4840, .7830, 0) + p(-.3620, .7830, 0)) / 2
    out += [box(at_ + Vector((.0030, 0, 0)), (.0200, .1240, .0300), CHROME, .0060, 3, rot=(0, .10, 0)), box(at_ + Vector((-.0060, 0, -.0170)), (.0100, .1140, .0060), TIRE, 0)]
    at_, nor, _ = SIDE_R.shoot(skin, (-.3270, .7800))
    out += [turned([(-.002, .0145), (.0040, .0140), (.0065, .0110), (.0060, .0070)], 16, CHROME, at_, nor), turned([(.0060, .0070), (.0070, .0050), (.0066, 0)], 10, TRIM, at_, nor)]
    # The rubber strip with its bright upper edge, a piece for each panel.
    for line in ([(1.9280, .5980), (1.7400, .6130), (1.5500, .6250)], [(.9780, .6350), (.7020, .6350)], [(.6860, .6350), (.0600, .6350), (-.5520, .6350)], [(-.5740, .6350), (-.9750, .6350)], [(-1.5400, .6310), (-1.8400, .6250), (-2.1260, .6140)]):
        out.append(strip(skin, SIDE_R, resample([Vector(q) for q in line], .16, False), .0190, .0085, TRIM, .10))
        out.append(tube([p(q.x, q.y + .0085, .0075) for q in resample([Vector(q) for q in line], .16, False)], .0026, RIM, 5))
    return [o for o in out if o]


def solid_of(rows, material, angle=40):
    """A closed body from rings of points."""
    n = len(rows[0])
    vs = [tuple(v) for row in rows for v in row]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)] + [tuple(range(n)), tuple((len(rows) - 1) * n + j for j in range(n))]
    o = solid(mesh(vs, fs, [material] * len(fs)))
    finish(o, angle)
    return o


def mirror(skin):
    """A black mirror with soft corners on the driver's door."""
    rows = []
    for x, y, z, d, h, r in ((.7850, .4760, .9600, .0260, .0640, .5), (.7980, .4730, .9590, .0480, .0880, .9), (.8200, .4680, .9590, .0600, .0960, 1), (.8900, .4550, .9600, .0620, .0960, 1), (.9280, .4460, .9610, .0540, .0880, 1), (.9420, .4420, .9620, .0320, .0640, .6)):
        ring_ = rounded([(-d / 2, -h / 2), (d / 2, -h / 2 + .010), (d / 2, h / 2 - .010), (-d / 2, h / 2)], .018 * r, 2)
        rows.append([Vector((-x, y + p.x, z + p.y)) for p in ring_])
    at_, nor, _ = SIDE_L.shoot(skin, (.4650, .9080))
    arm = smooth_line([at_ - nor * .004, at_ + nor * .024 + Vector((0, 0, .008)), Vector((-.8120, .4720, .9350))], 3)
    return [solid_of(rows, TRIM), box((-.8680, .4260, .9610), (.1240, .0030, .0780), REFLECTOR, .001, 1, rot=(0, 0, .17)), box(at_ + nor * .003, (.0140, .0560, .0400), TRIM, .0050, 2, rot=(0, .4, 0)), tube(arm, .0110, TRIM, 8)]


def filler(skin):
    """The round flap over the filler, on the right only."""
    c = Vector((-1.4870, .7900))
    line = [c + Vector((math.cos(t), math.sin(t))) * .0585 for t in np.linspace(0, math.tau, 28, False)]
    dent = [c + Vector((-.0440 + math.cos(t) * .0110, math.sin(t) * .0090)) for t in np.linspace(0, math.tau, 10, False)]
    return [badges.marked(1)(laid)(skin, SIDE_R, line, .0048, TIRE, .0024, closed=True), patch("dent", skin, SIDE_R, dent, TIRE, .0012, .05)]


# --- Bonnet, roof and boot -------------------------------------------------------------------

def seen(x, s):
    """Where a point of the bonnet at a station lies, seen from above."""
    return x, warp(x, s, top(x, s))[1]


FRONT_JOINT = [(0, 1.9290), (.10, 1.9285), (.20, 1.9265), (.30, 1.9225), (.360, 1.9210), (.392, 1.9205), (.410, 1.9170), (.424, 1.9080), (.437, 1.8980), (.455, 1.8910), (.50, 1.8840), (.55, 1.8765), (.60, 1.8695), (.65, 1.8630), (.6955, 1.8590)]


def lid(skin, screen):
    """The bonnet with its joints, the slots below the screen, the nozzles and the wipers."""
    joint = badges.marked(1)(laid)
    side = [Vector((JOINT_X(y), y)) for y in (.752, .85, .95, 1.05, 1.15, 1.25, 1.35, 1.45, 1.55, 1.65, 1.75, 1.82, 1.859)]
    out = both([joint(skin, FROM_TOP, smooth_line(side, 3), .0056, TIRE, .0028, step=.012, tol=.0002)])
    front = [Vector((-x, y)) for x, y in FRONT_JOINT[:0:-1]] + [Vector(p) for p in FRONT_JOINT]
    out.append(joint(skin, FROM_TOP, smooth_line(front, 3), .0062, TIRE, .0028, step=.012, tol=.0002))
    # From the bonnet's corner a joint leads on to the lamp's.
    out += both([joint(skin, FROM_TOP, [Vector((.6955, 1.8590)), Vector((.7160, 1.8960)), Vector((.7340, 1.9280))], .0048, TIRE, .0026, step=.012, tol=.0002)])
    out.append(joint(skin, FROM_TOP, [Vector(SCREEN.between(1, x)) for x in np.linspace(-.7380, .7380, 31)], .0050, TIRE, .0028, step=.012, tol=.0002))
    for k in range(12):
        for s in SIDES:
            x = s * (.4750 + .0175 * k)
            a, b = SCREEN.between(.30, x)[1], SCREEN.between(.74, x)[1]
            out.append(patch("slot", skin, FROM_TOP, [(x - .0045, a), (x + .0045, a), (x + .0045, b), (x - .0045, b)], TIRE, .0012, .05))
    for how in (((-.3000, .8000), -.0600, (.1500, .9800), (-.2900, .9850)), ((.2500, .8050), .5200, (.6700, .9700), (.2600, .9860))):
        out += swab(skin, screen, *how)
    for x in (-.3200, .3200):
        at_, nor, _ = FROM_TOP.shoot(skin, (x, .9250))
        out.append(turned([(-.002, .0080), (.0050, .0075), (.0090, .0050), (.0100, 0)], 8, RIM, at_, nor))
    # The aerial stands on the right wing.
    at_, nor, _ = FROM_TOP.shoot(skin, (.7550, .8600))
    out += [turned([(-.004, .0150), (.004, .0145), (.012, .0100), (.018, .0060), (.020, 0)], 12, TIRE, at_, nor), tube([at_ + Vector((0, 0, .015)), at_ + Vector((.0050, -.1200, .5200))], .0018, RIM, 5)]
    return [o for o in out if o]


# MANTA as it is stencilled on the boot, in heights of the capital: thin gaps part the letters and their strokes.
MANTA = [[(0.16, 0.76), (0.56, 0.27), (0.56, 0.06), (0, 0.02), (0.01, 0.07), (0.09, 0.09)],
         [(0.17, 1.01), (0.66, 0.97), (1.06, 0.47), (0.71, 0.16)],
         [(1.47, 0.81), (1.44, 0.27), (1.29, 0.05), (0.77, 0.05)],
         [(1.61, 0.98), (2.19, 0.97), (1.66, 0.14), (1.52, 0.09)],
         [(1.77, 0.18), (2.68, 0.28), (2.7, 0.22), (2.32, 0.16), (2.16, 0.01), (1.48, -0.01), (1.52, 0.05), (1.67, 0.09)],
         [(2.35, 0.8), (2.62, 0.41), (2.01, 0.34)], [(2.47, 0.99), (2.98, 0.96), (2.98, 0.14)], [(3.09, 0.91), (3.58, 0.35), (3.58, 0.02), (2.82, 0.02), (2.85, 0.07), (3.02, 0.08)], [(3.2, 0.97), (3.68, 0.94), (3.99, 0.56), (3.97, 0.18)], [(4.15, 0.96), (4.23, 0.96), (4.24, 0.85), (4.69, 0.84), (4.69, 0.06), (4, 0.03), (4.02, 0.08), (4.09, 0.08)], [(4.84, 0.83), (5.33, 0.89), (5.36, 0.98), (5.6, 0.99), (5.05, 0.08), (4.81, 0.02)], [(5.7, 0.92), (5.98, 0.46), (5.48, 0.43)], [(5.85, 0.96), (6.39, 1.02), (6.96, 0.03), (6.34, 0.02), (6.36, 0.08), (6.49, 0.1)]]


def boot_lid(skin):
    joint = badges.marked(1)(laid)
    # Its front corners are cut in close to the rear window, and only there one sees its front edge: from half a metre off the middle on that lies under the rubber.
    front = [(.5040, -1.7035), (.5370, -1.6955), (.5770, -1.6876), (.6157, -1.6795), (.6457, -1.6752), (.6600, -1.6762), (.6705, -1.6825), (.6745, -1.6920)]
    side_ = [Vector(p) for p in front] + [Vector((BOOT_X(y), y)) for y in (-1.72, -1.80, -1.90, -2.00, -2.08, -2.14, -2.18, -2.205, -2.217)]
    out = both([joint(skin, FROM_TOP, smooth_line(side_, 3), .0060, TIRE, .0028, step=.012, tol=.0002)])
    out += both([joint(skin, FROM_BACK, [Vector((.6555, .7800)), Vector((.6560, .7500)), Vector((.6560, .7050))], .0058, TIRE, .0028, step=.012, tol=.0002)])
    # A filled joint leads on from there to the corner of the window.
    out += both([weld(skin, FROM_TOP, [Vector((.6735, -1.6790)), Vector((.6790, -1.6480)), Vector((.6885, -1.6165))])])
    at_, nor, _ = FROM_BACK.shoot(skin, (0, .7470))
    out += [turned([(-.002, .0160), (.0050, .0155), (.0090, .0125), (.0095, .0090)], 18, CHROME, at_, nor), turned([(.0095, .0090), (.0105, .0080), (.0102, 0)], 14, RIM, at_, nor), box(at_ + nor * .0108, (.0022, .0010, .0100), TIRE, 0)]
    out += badges.opel(badges.spot(skin, FROM_TOP, (0, -2.2280), True), .0260, RIM, .0050, .16)
    place, h = badges.spot(skin, FROM_BACK, (.4640, .7340), True), .0330
    out += badges.marked(1)(lambda: [badges.plate(place, [[((x - 3.46) * h, (y - .48) * h) for x, y in q]], SATIN, 0, .0014) for q in MANTA])()
    return [o for o in out if o]


# --- Nose ------------------------------------------------------------------------------------

BULB = Vector((.5900, .6870))


def headlamp():
    """The large lamp: a dark seal, a thin bright edge, a deep bowl, and the fine lines of the pressed glass."""
    frame = rounded(LAMP_AT, .020, 4)
    mid, edge = [Vector(p) for p in badges.grown(frame, -.0055)], [Vector(p) for p in badges.grown(frame, -.0110)]
    rows = [[lamp(*a, -.045), lamp(*a, .0010), lamp(*a.lerp(b, .5), .0040), lamp(*b, .0045)] for a, b in zip(frame + frame[:1], mid + mid[:1])]
    seal = sheet(rows, TIRE, (0, -1, 0))
    rows = [[lamp(*a, .0045), lamp(*a.lerp(b, .5), .0052), lamp(*b, .0010)] for a, b in zip(mid + mid[:1], edge + edge[:1])]
    border = badges.marked(1)(sheet)(rows, RIM, (0, -1, 0))
    for o in (seal, border):
        finish(o, 40)
    out = [seal, border] + reflector(lamp, edge, BULB, (.120, .080))
    a, b, c, d = [Vector(p) for p in LAMP_AT]
    glass = lambda u, z, e: lamp(u, z, e + .0030)
    for t in np.linspace(.07, .93, 30):
        low_, high_ = a.lerp(b, t), d.lerp(c, t)
        out.append(hair(glass, [low_.lerp(high_, v) for v in (.24, .57, .90)], .0014))
    out.append(hair(glass, [a.lerp(d, .22).lerp(b.lerp(c, .22), t) for t in np.linspace(.05, .95, 6)], .0016))
    return out


def face(parts, skin):
    parts += both(headlamp())
    # The slots in the nose have soft pressed edges.
    for q in SLOTS:
        line = rounded(q, .006, 3)
        inner, outer, far_ = ([Vector(p) for p in (badges.grown(line, d) if d else line)] for d in (-.0005, .0060, .0130))
        rows = [[nose(*a, -.0300), nose(*a, .0002), nose(*a.lerp(b, .5), .0036), nose(*b, .0034), nose(*c, .0002)] for a, b, c in zip(inner + inner[:1], outer + outer[:1], far_ + far_[:1])]
        o = sheet(rows, PAINT, (0, -1, 0))
        finish(o, 60)
        parts += both([o])
    # A bright strip below lamps and nose, from side to side.
    us = [*np.linspace(0, .70, 12), .730, .748, .757, .7615]
    us = [-u for u in us[:0:-1]] + us
    d = lambda u: .0040 + .0050 * smooth(.34, .44, abs(u)) * (1 - smooth(.72, .76, abs(u)))
    o = sheet([[nose(u, z, d(u) + e) for z, e in ((.5920, -.008), (.5920, .0030), (.5950, .0052), (.6020, .0052), (.6050, .0030), (.6050, -.008))] for u in us], RIM, (0, -1, 0))
    finish(o, 30)
    parts.append(o)
    at_ = nose(0, .7290, .0008)
    lie = Vector((0, 1, .80)).normalized()
    parts += badges.opel(badges.Place(at_, lie, Vector((0, -lie.z, lie.y))), .0370, RIM, .0090, .15, .0110)
    # The opening below the bumper has a bright edge.
    edge = [Vector(p) for p in rounded(MOUTH, .01) if p[1] < .500]
    edge.sort(key=lambda p: p.x)
    rows = [[nose(p.x * k, p.y - e, d_) for k, e, d_ in ((.998, -.002, -.012), (.998, -.001, .0026), (1.003, .0030, .0046), (1.008, .0075, .0026), (1.010, .0090, -.002))] for p in edge]
    o = sheet(rows, RIM, (0, -1, 0))
    finish(o, 35)
    parts.append(o)
    # Amber glass at both ends of the opening.
    rows = [[nose(u, z, e) for z, e in ((.4400, -.030), (.4410, -.0130), (.4460, -.0090), (.4700, -.0080), (.4850, -.0090), (.4870, -.030))] for u in (.5450, .5480, .58, .62, .66, .6900, .6930)]
    o = sheet(rows, AMBER, (0, -1, 0))
    finish(o, 30)
    dimmed(o, .70)
    bed = box((.6200, nose(.62, .46, 0).y - .040, .4630), (.170, .040, .066), TIRE, .004, 1)
    parts += both([o, bed])
    # Two small slots in the panel below it.
    parts += both([patch("vent", skin, FROM_FRONT, [(.2350, .3370), (.3500, .3400), (.3500, .3520), (.2350, .3490)], TIRE, .0014, .05)])


# --- Tail ------------------------------------------------------------------------------------

LAMPS = Way([(x, back(x, .62).y) for x in (0, .30, .50, .60, .655, .690, .715, .733)] + [(.7455, -2.1300), (.7530, -2.1000), (.7600, -2.0500)], -1, lambda z: LEAN_B(z) - LEAN_B(.62))
INNER, POINT = .3310, -2.1280


def rear_lamp():
    """White, two reds and amber in a dark red frame, whose upper edge runs down around the corner of the tail to a tip."""
    look, out, ax = Vector((.35, 1, 0)), [], LAMPS.of_x
    tip = LAMPS.of_y(POINT)
    bend = ax(.6300)
    high_ = lambda u: .6870 - .0980 * min(max((u - bend) / (tip - bend), 0), 1) ** 2.1
    low_ = lambda u: .5640 + .0060 * smooth(bend, tip, u)

    def slab(us, z0, z1, lift, material, light_=None, m=1, flat=0):
        rows = []
        for i, u in enumerate(us):
            a, b, d = z0(u), z1(u), (flat if i in (0, len(us) - 1) else lift)
            e = min(.003, (b - a) * .2)
            rows.append([LAMPS(u, z, q) for z, q in ((a, flat), (a + e * .3, d * .8 + flat * .2), (a + e, d), ((a + b) / 2, d), (b - e, d), (b - e * .3, d * .8 + flat * .2), (b, flat))])
        o = badges.marked(m)(sheet)(rows, material, look)
        finish(o, 35)
        if light_:
            dimmed(o, light_)
        out.append(o)

    # The frame: a rim whose broad upper side falls away towards the body.
    us = [INNER, INNER + .004, .40, .48, .56, *np.linspace(bend, tip, 9)[:-1], tip - .006, tip]
    rows = []
    for i, u in enumerate(us):
        a, b = low_(u), high_(u)
        end = i in (0, len(us) - 1)
        k = 1 - .55 * smooth(bend, tip, u)
        prof = [(a - .0050, -.004), (a - .0045, .0105), (a + .0040, .0135), (a + .0060, .0100), (b - .0200 * k, .0100), (b - .0180 * k, .0145), (b, .0050), (b + .0010, -.004)]
        rows.append([LAMPS(u, min(max(z, a - .005), max(b, a) + .001), -.004 if end else d) for z, d in prof])
    frame = sheet(rows, CLARET, look)
    finish(frame, 30)
    out.append(dimmed(frame, .60))
    z0, z1 = lambda u: low_(u) + .0062, lambda u: high_(u) - .0200 * (1 - .55 * smooth(bend, tip, u))
    fields = ((INNER + .0300, .4280, PRESSED, .90, 3), (.4310, .5160, TAIL, .34, 4), (.5185, ax(.6060), TAIL, .40, 4), (ax(.6085), tip - .0200, AMBER, .55, 9))
    for a, b, material, light_, n in fields:
        us = [a, a + .0015, *np.linspace(a, b, n + 2)[1:-1], b - .0015, b]
        slab(us, z0, z1, .0165, material, light_, flat=.0095)
        if material == PRESSED:
            out.append(sheet([[LAMPS(u, z, .0112) for z in (z0(u), z1(u))] for u in np.linspace(a, b, 4)], REFLECTOR, look))
            continue
        # Fine level ribs in the glass.
        for z in np.arange(.5760, .6660, .0088):
            line = [u for u in np.linspace(a + .003, b - .003, 2 if b < .60 else 8) if z < z1(u) - .003 and z > z0(u) + .002]
            if len(line) > 1:
                h = hair(lambda u, v, d: LAMPS(u, v, .0172), [(u, z) for u in line], .0020)
                h.data.materials[0] = mat(material)
                h.data.attributes["badge"].data.foreach_set("value", [6] * len(h.data.polygons))
                out.append(dimmed(h, light_ * .62))
    return out


def rear(parts, skin):
    parts += both(rear_lamp())
    parts += boot_lid(skin)
    board = number_plate(Vector((0, back(0, .640).y - .0080, .6400)), True, TRIM, PLATE, (.5150, .1080), label=PLATE_TEXT)
    parts += board[:-1] + badges.marked(2)(lambda: [board[-1]])()


# --- Bumpers ---------------------------------------------------------------------------------

BEAM_F = [(.8160, 1.7600), (.8180, 1.8000), (.8180, 1.8600), (.8130, 1.9150), (.8000, 1.9620), (.7770, 2.0000), (.7400, 2.0300), (.6600, 2.0620), (.5000, 2.0900), (.2700, 2.1130), (0, 2.1220)]
CORE_F = [(.7560, 1.7600), (.7560, 1.8000), (.7555, 1.8450), (.7520, 1.8850), (.7420, 1.9180), (.7240, 1.9450), (.6950, 1.9660), (.6250, 1.9910), (.4800, 2.0150), (.2620, 2.0350), (0, 2.0430)]
BEAM_B = [(.7900, -2.0300), (.7920, -2.0700), (.7900, -2.1250), (.7830, -2.1750), (.7680, -2.2170), (.7420, -2.2500), (.7000, -2.2710), (.6000, -2.2880), (.4000, -2.3010), (.2000, -2.3070), (0, -2.3090)]
CORE_B = [(.7280, -2.0300), (.7280, -2.0700), (.7260, -2.1100), (.7200, -2.1450), (.7080, -2.1720), (.6880, -2.1920), (.6550, -2.2060), (.5700, -2.2190), (.3850, -2.2310), (.1940, -2.2370), (0, -2.2390)]
# (height, how far inside the plan): the bright blade with its broad sloping upper side, and the black rubber that stands out along its lower half.
BAR = [(.0480, .0800), (.0500, .0420), (.0470, .0270), (.0370, .0140), (.0200, .0060), (.0080, .0040), (-.0320, .0040), (-.0390, .0060), (-.0460, .0130), (-.0490, .0270), (-.0460, .0800)]
RUBBER = [(.0085, .0060), (.0080, -.0060), (.0040, -.0095), (-.0120, -.0110), (-.0280, -.0095), (-.0320, -.0060), (-.0325, .0060)]
LEVEL_F, LEVEL_B = .5380, .5080


def bumper(front, level=None):
    half, core = (BEAM_F, CORE_F) if front else (BEAM_B, CORE_B)
    middle = LEVEL_F if front else LEVEL_B
    if level:
        keep = (0, 3, 6, 8, 10) if level == "far" else (0, 3, 6, 10)
        half, core = [half[i] for i in keep], [core[i] for i in keep]
    n = 0 if level else 2
    out = []
    for prof, material, pick in ((BAR, CHROME, (0, 1, 3, 5, 8, 10)), (RUBBER, TRIM, (0, 1, 5, 6))):
        prof = [prof[i] for i in pick] if level else prof
        o = wrap(plan(half, n), [(middle + z, d - (.004 if level and material == TRIM else 0)) for z, d in prof], material, inner=plan(core, n))
        if not level:
            finish(o, 30)
        out.append(o)
    # The rubber ends in a cap that closes the bar.
    if not level:
        ring_ = [(z, d) for z, d in RUBBER[1:-1]] + [(-.0470, .0140), (-.0480, .0450), (.0460, .0450), (.0400, .0150)]
        s, y, x = (1, half[0][1], half[0][0]) if front else (-1, half[0][1], half[0][0])
        rows = [[Vector((x - d * k - (1 - k) * .020, y - s * q, middle + z * k)) for z, d in ring_] for q, k in ((-.004, 1), (.006, 1), (.013, .90), (.016, .60))]
        out += both([solid_of(rows, TRIM, 45)])
    return out


def horn(front):
    """A black rubber horn over the bumper: it hangs down below it and leans back there."""
    s, x, middle = (1, .3950, LEVEL_F) if front else (-1, .4150, LEVEL_B)
    line = plan(BEAM_F if front else BEAM_B, 2)
    y = abs(np.interp(x, sorted(p[0] for p in line if p[0] >= 0), [abs(p[1]) for p in sorted(line, key=lambda p: p[0]) if p[0] >= 0]))
    rows = []
    for z, d, deep, half in ((-.1050, -.0420, .040, .0190), (-.1000, -.0280, .060, .0215), (-.0600, -.0020, .080, .0225), (-.0400, .0130, .060, .0225), (-.0100, .0190, .040, .0225), (.0250, .0190, .040, .0220), (.0400, .0080, .034, .0210), (.0440, -.0060, .020, .0180)):
        rows.append([Vector((x + u, s * (y + q), middle + z)) for u, q in ((-half, d - deep), (-half, d - .007), (-half + .007, d), (half - .007, d), (half, d - .007), (half, d - deep))])
    return solid_of(rows, TIRE, 50)


def bumpers(parts):
    parts += bumper(True) + bumper(False) + both([horn(True), horn(False)])
    *board, text = number_plate(Vector((0, 2.0560, .3560)), False, TRIM, PLATE, (.5150, .1040), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    # A black housing on the rear bumper lights the plate.
    parts += [box((0, -2.2780, .5500), (.0960, .0640, .0280), TRIM, .008, 2), box((0, -2.2680, .5650), (.0600, .0240, .0016), LAMP)]
    # What closes the view below: engine and front axle, the live rear axle, the tank, the silencer and its pipe on the left.
    parts += [box((0, 1.27, .300), (.70, .66, .10), TIRE, .03, 1), box((0, 1.255, .290), (1.16, .10, .07), TIRE, .02, 1), box((0, -1.259, .2925), (1.16, .09, .09), TIRE, .03, 1), turned([(-.11, .06), (-.08, .105), (.08, .105), (.11, .06), (.11, 0)], 12, TIRE, (0, -1.259, .2925), (0, 1, 0))]
    parts += [box((0, 1.930, .5250), (1.10, .26, .05), TIRE, .01, 1), box((0, -2.150, .5000), (1.10, .24, .05), TIRE, .01, 1), box((.14, -1.800, .365), (.72, .42, .10), TIRE, .03, 1)]
    parts.append(tube([(-.3400, -1.6400, .3500), (-.3400, -1.9900, .3500)], .0560, STEEL, 14))
    pipe = [Vector(q) for q in ((-.3400, -1.9700, .3420), (-.3360, -2.0600, .3300), (-.3300, -2.1500, .3080), (-.3260, -2.2200, .2950), (-.3230, -2.2800, .2860))]
    parts += [badges.marked(1)(tube)(smooth_line(pipe, 3), .0200, STEEL, 12), turned([(.0010, .0190), (.0014, .0170), (.0008, 0)], 12, TIRE, pipe[-1], (pipe[-1] - pipe[-2]).normalized())]


def interior(parts):
    cabin(parts, SEAT_AT, [.40, math.pi - .40, math.pi + .40, -.40], .420, .900, .660, shelf=(-1.360, .872, .26), pleats=5, bench=0)
    # The shelf follows the foot of the window.
    parts.append(sheet([[Vector((x, -1.480, .8850)), Vector((x, rear_foot(abs(x))[0] + .070, .8850))] for x in np.linspace(-.580, .580, 13)], CABIN, (0, 0, 1)))
    CAR.beside_wheels(parts)
    parts += looking_glass(.085, 1.190, (0, 1.290))


def wheel():
    """The sports wheel: a deep bright rim, and a black star whose four narrow spokes are bright, with the nuts between them and a small cap."""
    t, n = .0890, 32
    tire = [(.0640, .186), (t, .214), (t, .246), (.0800, .269), (.0620, .2865), (.0360, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[:0:-1]] + [(.003 - tire[0][0], tire[0][1] - .006)])], 28)]
    rs, high_, low_ = (.0300, .0420, .0720, .1080, .1320), (.0420, .0440, .0420, .0350, .0290), (.0340, .0290, .0190, .0130, .0200)
    verts, faces, mats = [], [], []
    for i in range(n):
        a, k = math.tau * (i + .5) / n, i % 8
        for q, r in enumerate(rs):
            out_ = k in (0, 1)
            turn = (.050 if k == 0 else -.050) * (q in (1, 2)) + (-.050 if k == 7 else .050) * (k in (2, 7) and q > 0)
            verts.append((high_[q] if out_ else low_[q], r * math.cos(a + turn), r * math.sin(a + turn)))
    m = len(rs)
    for i in range(n):
        j = (i + 1) % n
        for q in range(m - 1):
            faces.append((i * m + q, i * m + q + 1, j * m + q + 1, j * m + q))
            mats.append(RIM if i % 8 == 0 else TRIM if q < 1 or i % 8 in (1, 7) else TIRE)
    parts.append(mesh(verts, faces, mats))
    parts.append(spin([(.0560, 0, None), (.0560, .0200, TRIM), (.0540, .0265, RIM), (.0400, .0290, RIM), (.0340, .0310, RIM)], 16))
    for i in range(4):
        a = math.tau * (i * 8 + 5) / n
        parts.append(turned([(.0010, .0110), (.0160, .0100), (.0200, .0070), (.0202, 0)], 6, CHROME, (.0240, .0560 * math.cos(a), .0560 * math.sin(a)), (1, 0, 0)))
    parts.append(spin([(.0250, .1320, None), (.0270, .1360, RIM), (.0300, .1420, RIM), (.0520, .1570, RIM), (.0610, .1640, RIM), (.0680, .1740, RIM), (.0700, .1830, RIM), (.0670, .1870, RIM), (-.0580, .1840, TRIM), (-.0580, 0, TRIM)], 28))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


# --- From afar -------------------------------------------------------------------------------

def traffic(level):
    far = level == "far"
    stations = [REAR, -2.20, -1.82, -1.65, TIP, -1.12, -.92, 1.15, 1.50, 1.80, 1.96, FRONT] if far else [REAR, -2.17, -1.70, TIP, -1.08, 1.20, 1.75, FRONT]
    parts, hull = CAR.light(level, stations)
    # So few panels can't follow the vinyl's edge: those behind the rear window's corner stay painted, and those beside the tip of the side windows are black down to the line these stand on.
    blacken(parts[0], lambda c, n, z: c.y > -1.66 and (vinyl(c, n, z) or -1.48 < c.y < -1.10 and c.z > BELT(c.y) + .001), SATIN)
    corners = [lamp(u, v, .012) for u, v in LAMP_AT]
    right = [sheet([[corners[0], corners[3]], [corners[1], corners[2]]], LAMP, (0, -1, 0))]
    ax, tip = LAMPS.of_x, LAMPS.of_y(POINT)
    top_ = lambda u: .672 - .070 * min(max((u - ax(.63)) / (tip - ax(.63)), 0), 1) ** 2.1
    for a, b, m, k, us in ((.360, .4295, REFLECTOR, 0, ()), (.4295, ax(.607), TAIL, .45, ()), (ax(.607), tip - .012, AMBER, .55, (ax(.690), ax(.725)) if far else (ax(.700),))):
        o = sheet([[LAMPS(u, z, .020) for z in (.570, top_(u))] for u in (a, *us, b)], m, (.35, 1, 0))
        right.append(dimmed(o, k) if k else o)
    if far:
        right.append(sheet([[LAMPS(u, z, .018) for z in (top_(u) - .001, top_(u) + .018)] for u in (INNER, ax(.62), ax(.700), ax(.735), tip)], CLARET, (.35, 1, .3)))
        right.append(decal(hull, SIDE_R, [(-.516, .880), (-.586, 1.228), (-.748, 1.200), (-.716, .880)], SATIN, .008))
        right.append(decal(hull, SIDE_R, [(.970, .625), (-.960, .625), (-.960, .646), (.970, .646)], TRIM, .014))
    parts += both(right)
    if far:
        parts += both([decal(hull, FROM_FRONT, [(.040, .640), (.352, .640), (.352, .672), (.040, .672)], TIRE, .010)])
        parts += [decal(hull, FROM_FRONT, mirror_x([(0, .500), (.655, .500), (.630, .412), (0, .392)]), TIRE, .012), box((-.870, .452, .960), (.140, .056, .094), TRIM)]
    plate_ = lambda y, z, h: sheet([[Vector((x, y, z + q)) for q in (-h, h)] for x in (-.2575, .2575)], TRIM, (0, 1 if y < 0 else -1, 0))
    return [o for o in parts if o] + bumper(True, level) + bumper(False, level) + [plate_(2.066, .356, .052), plate_(back(0, .64).y - .016, .640, .054)]


def script(skin):
    """Berlinetta behind the front wheels, once for each side."""
    out = []
    for f in (SIDE_R, SIDE_L):
        y = .7990 if f is SIDE_R else .7990
        out.append(badges.word(badges.spot(skin, f, (y, .4120), True), "Berlinetta", .0300, RIM, .1500, 0, .0022, bold=.010, slant=.35))
    return out


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    parts += both(sides(skin)) + mirror(skin) + filler(skin) + lid(skin, skin) + script(skin)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    inside = sum(p.area for o in parts for p in o.data.polygons if o.data.materials[p.material_index].name == mat(CABIN).name)
    print("CABIN", round(inside, 2))
    return done(parts, panes, wheel())


def bright(p):
    """The bumpers' ends leave no dark blots on the flanks, and the cups behind the handles are painted."""
    if abs(p.x) > .62 and p.z > .47 and (p.y > 1.70 or p.y < -1.95):
        return .70
    if abs(p.x) > .66 and p.z > .72:
        return .45
    if p.y < -2.12 and .56 < p.z < .80:
        return .55
    if p.y > 1.90 and .60 < p.z:
        return .55
    if abs(p.x) < .09 and .150 < math.hypot(p.y, p.z) < .187:
        return .28 + 9 * (math.hypot(p.y, p.z) - .150)      # the rim, in the wheel's own axes
    return 0


if __name__ == "__main__":
    run(Spec("mantab", AXLE, RADIUS, .178, TRACK, .188, lambda p: True, lift=.014, far_only=traffic, disc=STEEL, far_glass=False, bright=bright), build)
