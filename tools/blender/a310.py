"""Rear-engined V6 coupé of 1981 to 1984: the narrow body with black bumpers, before its maker gave it wide arches. Run as in carkit.py.

Measured in eight photos of one car of 1984 through cameras solved together (1.2 to 1.6 pixels off at a width of 2048). What makes the shape: a nose that is a soft V from above, with a
slope of glass over the lamps; a flat screen; a belt that climbs behind the door, where the body steps out by 6 cm around a slanted air intake; one long shoulder from there to the tail;
a glass that lies on the back like a lid, under a lip of the roof; a swelling around every wheel; and bumpers of black plastic from wheel to wheel.
The pressing is one skin. Bumpers, spoiler, intakes and lamps are parts of their own.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import badges
from coachwork import *

AXLE, TRACK, RADIUS = 1.135, (.702, .715), .284
FRONT, REAR = 2.035, -2.125
# The photos were measured with the hubs at these heights, in front and at the rear. In the game both stand at RADIUS: `settled` sets the body on its wheels.
HUBS = (.270, .292)
PLATE_TEXT = "5310 RA 76"

# --- The shape ---------------------------------------------------------------------------------
# Places along the car are those of its middle line: nose and tail are bent back towards the sides afterwards (`warp`).
# The flank: the height of its widest line (the crease on the door, the edge of the bumpers), and how far out it lies.
CREASE = Curve((REAR, .548), (-2.09, .564), (-1.85, .566), (-1.42, .550), (-1.0, .533), (-.42, .501), (.74, .486), (1.443, .474), (1.75, .461), (1.95, .449), (FRONT, .446))
WIDTH = Curve((REAR, .650), (-2.06, .676), (-1.98, .702), (-1.90, .724), (-1.75, .747), (-1.60, .767), (-1.42, .790), (-1.13, .800), (-.80, .803), (-.42, .808), (.20, .812), (.74, .800), (1.135, .800), (1.46, .793), (1.60, .777), (1.70, .762), (1.80, .742), (1.88, .715), (1.93, .693), (1.98, .660), (FRONT, .615))
BOTTOM = Curve((REAR, .36), (-1.56, .30), (-1.46, .206), (-.45, .204), (.39, .194), (1.42, .193), (1.50, .25), (FRONT, .27))
ROUND = Curve((-1.3, 1.05), (-.90, 1.03), (-.644, 1.27), (-.42, 1.25), (.50, 1.25), (.75, 1.50), (1.135, 1.70), (1.45, 1.70))
# The middle of the bonnet, and how far it falls towards the wings.
BONNET = Curve((.50, .832), (.747, .809), (.90, .793), (1.05, .775), (1.20, .756), (1.35, .735), (1.50, .712), (1.667, .680), (1.75, .654), (1.80, .632), (1.837, .611), (1.98, .507), (FRONT, .467))
FALL = Curve((.70, .030), (1.0, .026), (1.20, .020), (1.46, .018), (1.67, .008), (1.80, 0), (FRONT, 0))
ROOF = Curve((-1.13, 1.085), (-1.0, 1.104), (-.90, 1.117), (-.70, 1.135), (-.50, 1.147), (-.35, 1.151), (-.20, 1.152), (-.10, 1.150), (0, 1.145), (.08, 1.135), (.138, 1.126), (.20, 1.110))
ROOF_FALL = Curve((-1.1, .125), (-.5, .145), (-.2, .155), (.1, .130))
ROOF_X = Curve((-.99, .497), (-.63, .489), (-.20, .490), (.05, .496), (.14, .500))
# The tail: height of the long edges of the rear window and of the panel below it, where they lie, the fall of the painted strip beside them, and how much the glass bulges in the middle.
BACK = Curve((REAR, .561), (-2.118, .571), (-2.07, .634), (-2.01, .711), (-1.94, .791), (-1.90, .826), (-1.87, .843), (-1.80, .865), (-1.684, .899), (-1.533, .939), (-1.381, .977), (-1.23, 1.013), (-1.118, 1.030), (-.99, 1.047), (-.90, 1.055))
BACK_X = Curve((REAR, .455), (-2.0, .460), (-1.836, .467), (-1.684, .470), (-1.533, .475), (-1.381, .486), (-1.23, .496), (-1.118, .500), (-.99, .502))
STRIP = Curve((REAR, 0), (-1.95, 0), (-1.85, .13), (-1.68, .31), (-1.35, .57), (-1.15, .62), (-.93, .80))
BULGE = Curve((REAR, 0), (-1.98, .004), (-1.87, .048), (-1.70, .055), (-1.45, .050), (-1.30, .043), (-1.12, .038))
# The foot of the windows, and behind them the edge of the body that climbs to the roof.
BELT = Curve((-.60, .742), (-.48, .742), (0, .7375), (.247, .730), (.358, .733), (.456, .741), (.55, .752), (.631, .762), (.68, .769))
BELT_X = Curve((-.60, .690), (-.48, .690), (.10, .706), (.45, .705), (.631, .6995), (.68, .689))
EDGE = Curve((-.644, .739), (-.69, .768), (-.769, .832), (-.857, .909), (-.924, .968), (-.99, 1.0455))
LIP = -1.025            # where the roof ends over the rear window, at its sides: in the middle it reaches .10 further back
QUARTER, TIP = -.625, -.990

SCREEN = Windscreen((.500, .078, 1.097, .060, .028), (.672, .675, .775, .055, .028), (.684, .697, .050), None, .026, (.012, .030), .014, None, .30, .20, .30, 1.06)


def upper(s, h):
    """How far the flank leans in, `h` above its widest line: round beside the cabin, almost straight towards both ends."""
    back, ahead = smooth(-1.05, -1.65, s), smooth(1.35, 1.80, s)
    return (1 - back - ahead) * ROUND(s) * h * h + back * .56 * h + ahead * .38 * h


LOWER = Curve((0, 0), (.10, .020), (.20, .052), (.25, .074), (.28, .100), (.30, .130))


def flank(s, z):
    """Half width of the side at the height z, without the swellings around the wheels and without windows."""
    h = z - CREASE(s)
    if h > 0:
        return WIDTH(s) - upper(s, h)
    under = max(smooth(1.47, 1.56, s), smooth(-1.50, -1.58, s))         # what lies behind a bumper is drawn in
    return WIDTH(s) - LOWER(-h) * (1 - under) - (.035 * min(-h / .02, 1) - .25 * h) * under


def crowned(s):
    """How much the middle of the roof's rear edge lies behind its ends, along the car."""
    return .10 * (smooth(-.76, LIP, s) if s > LIP else smooth(-1.36, LIP, s))


def bowed(a, s):
    return crowned(s) * (1 - min(a / .508, 1) ** 2.5)


def strip(a, s):
    return BACK(s) - STRIP(s) * (a - BACK_X(s))


def top(x, s):
    a = abs(x)
    if s > .40:
        pad = smooth(.64, .80, s) * smooth(1.60, 1.48, s) * smooth(.195, .150, a)
        return BONNET(s) - FALL(s) * (a / .65) ** 3.5 + .006 * pad
    y = s - bowed(a, s)
    if s > LIP:
        roof = ROOF(y) - ROOF_FALL(y) * a * a
        if s > TIP:
            return roof
        return roof + (strip(a, s) - roof) * smooth(.474, .500, a)
    edge = BACK_X(y)
    if a > edge:
        return strip(a, s)
    return BACK(y) + BULGE(y) * (1 - (a / edge) ** 2)


@lru_cache(None)
def ridge(s):
    """Where flank and top meet: along the wings in front, along the shoulder behind."""
    lo, hi = CREASE(s), 1.1
    over = (lambda a: strip(a, s)) if s < 0 else (lambda a: top(a, s))
    for _ in range(30):
        z = (lo + hi) / 2
        if over(flank(s, z)) > z:
            lo = z
        else:
            hi = z
    return lo


def window(s, z):
    """The plane of the side windows behind the door."""
    low, high = (.690, .742), (.503, 1.0455 + .0295 * smooth(TIP, -.63, s))
    t = (z - low[1]) / (high[1] - low[1])
    return low[0] + (high[0] - low[0]) * t + .010 * 4 * t * (1 - t)


@lru_cache(None)
def marks(s):
    """Height and half width of the upper lines of the flank at s: two on the side, the shoulder, the edge below the window, the window's foot, two across the glass, the edge of the roof, and how it would go on."""
    c = CREASE(s)
    on_side = lambda z: (z, flank(s, z))
    if s >= SCREEN.sill - 1e-6 or s < -1.35:
        z = ridge(s)
        # Ahead of -1.35 these rows lie on the strip beside the rear window. Behind it they part again slowly, or the side has a fold there.
        t = smooth(-1.35, -1.64, s) if s < 0 else 1
        up = [c + (z - c) * (a + (b - a) * t) for a, b in zip((.385, .745, .990, .992, .994, .996, .998, 1), (.30, .58, .80, .90, .95, .97, .985, 1))]
        out = [on_side(q) for q in up]
        a, b = on_side(z - .01), on_side(z)
        return out + [(z + .10, b[1] + (b[1] - a[1]) * 10)]
    if s >= QUARTER:
        edge = ROOF_X(s) if s < SCREEN.head else .500 + .172 * (s - SCREEN.head) / (SCREEN.foot - SCREEN.head)
        y = s - SCREEN.swept(edge, s) if s > -.15 else s
        if s < SCREEN.head:
            high = SCREEN.top(edge, s)
        elif s < SCREEN.foot:
            high = 1.097 - .322 * (s - SCREEN.head) / (SCREEN.foot - SCREEN.head)
        else:
            high = .775
            edge = .672 + .012 * (s - SCREEN.foot) / (SCREEN.sill - SCREEN.foot)
        foot, wide = BELT(y), BELT_X(y)
        shoulder, step = foot - .042, foot - .019
        # Below the foot of the pillar the glass ends, and the side runs on into the wing without its bulge and without the step under the window.
        bulge = (.012 + .014 * smooth(-.1, .3, y)) * min(max(high - foot, 0) / .041, 1)
    else:
        edge = ROOF_X(max(s, TIP))
        if s > TIP:
            high = SCREEN.top(edge, s)
            step = EDGE(s) if s < -.644 else .723 + .016 * smooth(QUARTER, -.644, s)
            foot = min(step + .012 + .007 * smooth(-.66, QUARTER, s), high - .006)
            wide, bulge = window(s, foot), .010 * smooth(TIP, -.80, s)
            shoulder = step - .023 - .007 * smooth(QUARTER, -.66, s)
            if s < -.93:
                shoulder = min(shoulder, ridge(s))
        else:
            # From the tip of the window the edge of the top runs down the painted strip to the shoulder. Both sides of it describe the same surface there.
            shoulder = ridge(s)
            t = max(1 - smooth(TIP, -1.33, s), .01)
            a, b = (shoulder, flank(s, shoulder)), (BACK(s), BACK_X(s))
            line = [(a[0] + (b[0] - a[0]) * t * k - .0005, a[1] + (b[1] - a[1]) * t * k) for k in (.02, .20, .45, .72, 1)]
            return [on_side(c + (shoulder - c) * k) for k in (.385, .745)] + [(shoulder - .002, a[1]), *line, (line[-1][0] + .10, line[-1][1])]
    out = [on_side(c + (shoulder - c) * k) for k in (.385, .745, 1)]
    if s >= QUARTER:
        out.append((step, flank(s, step) - .014 * (1 - smooth(.632, .680, y))))
    elif s > -.93 or step < ridge(s):
        out.append((step, flank(s, step) - .014 * smooth(-.655, QUARTER, s)))
    else:
        out.append((step, BACK_X(s) + (BACK(s) - step) / STRIP(s)))
    out.append((foot, wide))
    for t in (.35, .70):
        out.append((foot + (high - foot) * t, wide + (edge - wide) * t + bulge * 4 * t * (1 - t)))
    out.append((high, edge))
    return out + [(high + .10, edge + (edge - out[-2][1]) / max(high - out[-2][0], .003) * .10)]


def of(i, fine=False, crease=False, n=1):
    return Line(lambda s: marks(round(s, 6))[i][0], lambda s: marks(round(s, 6))[i][1], n, crease, fine)


def low(share):
    """A line below the crease."""
    z = lambda s: BOTTOM(s) + (CREASE(s) - BOTTOM(s)) * share
    return Line(z, lambda s: flank(s, z(s)), 1, share == .07, share == .55)


LINES = [Line(BOTTOM, lambda s: flank(s, BOTTOM(s)) - .010, 1), low(.07), low(.28), low(.55), low(.80), Line(CREASE, WIDTH, 2, True),
         of(0, n=2), of(1, True, n=2), of(2, n=2), of(3, True, True), of(4, False, True, 2), of(5, True, n=2), of(6, n=2), of(7, False, True), of(8)]

CORNER = Curve((REAR, .012), (-1.95, .018), (-1.80, .026), (-1.64, .026), (-1.36, .006), (-1.34, .005), (TIP - .004, .005), (TIP + .004, .016), (-.60, .028), (-.10, .030), (.80, .030), (.95, .048), (1.30, .055), (1.60, .034), (1.80, .018), (FRONT, .010))


def columns(s):
    """Where the columns of the top lie: along both edges of the rear window, or evenly."""
    x = COACH.flank(s)
    xt = x(COACH.edge(s, x)) - COACH.corner(s)[0]
    even = [xt * k for k in (1, .96, .90, .82, .73, .62, .50, .38, .25, .12, 0)]
    if s > -.90:
        return [1 - e / xt for e in even]
    rim = min(BACK_X(s) + .004 if s < LIP - .05 else .502, xt - .002)
    own = [xt, (2 * xt + rim) / 3, (xt + 2 * rim) / 3, rim, min(.472, rim - .01), .40, .32, .24, .16, .08, 0]
    k = smooth(-.90, TIP, s)
    return [1 - (e + (o - e) * k) / xt for e, o in zip(even, own)]


# --- The arches ----------------------------------------------------------------------------------
# From the front foot to the rear foot. In front of the front wheel and behind the rear one they run on along the edge of the bumper.
ARCH_F = [(1.440, .206), (1.453, .240), (1.466, .330), (1.470, .408), (1.452, .475), (1.408, .540), (1.345, .596), (1.276, .633), (1.193, .653), (1.123, .653), (1.054, .636), (.984, .600), (.915, .540), (.859, .464), (.811, .374), (.776, .283), (.745, .203)]
ARCH_B = [(-.811, .204), (-.790, .283), (-.783, .367), (-.794, .450), (-.825, .519), (-.881, .596), (-.950, .651), (-1.033, .686), (-1.103, .697), (-1.172, .693), (-1.242, .678), (-1.311, .644), (-1.367, .603), (-1.4125, .551), (-1.443, .492), (-1.471, .408), (-1.492, .311), (-1.506, .231)]


def nearest(line, y, z):
    """Distance of a point of the side view from a line, and the place on it. Inside the arch the distance is 0."""
    best = None
    for (ya, za), (yb, zb) in zip(line, line[1:]):
        dy, dz = yb - ya, zb - za
        t = min(max(((y - ya) * dy + (z - za) * dz) / (dy * dy + dz * dz), 0), 1)
        p = ya + dy * t, za + dz * t
        d = math.hypot(y - p[0], z - p[1])
        if best is None or d < best[0]:
            best = d, p, (y - ya) * dz - (z - za) * dy
    return (best[0] if best[2] > 0 else 0), best[1]


def swelling(y, z):
    """Around every wheel the side stands out: a rounded ring with a sharp outer border, up to 7 cm where the wing is already falling away."""
    line, reach = (ARCH_F, 1.13) if y > 0 else (ARCH_B, -1.12)
    if abs(y - reach) > .50 or z < .18:
        return 0
    d, (py, pz) = nearest(line, y, z)
    side = (y - reach) / .35
    if y > 0:
        wide, edge = .066 + .028 * min(max(-side, 0), 1) - .014 * min(max(side, 0), 1), .817
    else:
        wide, edge = .083 - .030 * smooth(.6, 1, -side), .825
    if d >= wide:
        return 0
    at_lip = flank(py, pz)
    edge = at_lip + .006 + (edge - at_lip - .006) * smooth(.24, .52, pz)
    return max(edge - at_lip, 0) * (1 - (d / wide) ** 2.2)


def lag(x):
    """The V of the nose from above, with a soft point."""
    return .153 * (math.sqrt(x * x + .0009) - .03) + .0977 * x * x


def warp(x, y, z):
    s, a = y, abs(x)
    if LIP - .34 < s < -.76:
        y -= bowed(a, s)
    if s > 1.40:
        y -= lag(x) * smooth(1.40, 1.80, s) + .55 * max(.440 - z, 0) * smooth(1.85, 2.02, s)
    if s < -1.60:
        y += .094 * x * x * smooth(-1.60, -1.95, s) + .30 * max(.550 - z, 0) * smooth(-1.95, -2.10, s)
    return x, y, z


def swollen(x, y, z):
    """The same with the swellings around the wheels, for the versions drawn from afar. Close by they are sheets of their own (`rings`)."""
    x, y, z = warp(x, y, z)
    return (x + math.copysign(swelling(y, z), x) if abs(x) > .58 else x), y, z


STATIONS = [REAR, *np.linspace(-2.118, -1.95, 6), -1.925, -1.90, -1.885, -1.87, -1.85, -1.82, -1.78, *np.linspace(-1.73, -1.54, 5), -1.505, *np.linspace(-1.475, -.80, 29), -.778, LIP - .0025, LIP + .0025, TIP - .004, TIP + .004, -.755, -.73, -.71, -.69, -.672, -.658, -.644, -.634, QUARTER, -.60,
            *np.linspace(-.55, .05, 12), .09, *np.linspace(.78, 1.42, 27), 1.45, *np.linspace(1.48, 1.80, 11), 1.837, 1.88, 1.93, 1.98, 2.02, FRONT]
STATIONS = sorted(set(float(s) for s in STATIONS))
STATIONS = [s for i, s in enumerate(STATIONS) if s in (LIP - .0025, LIP + .0025, TIP - .004, TIP + .004) or min(abs(s - q) for q in (LIP, TIP)) > .009]
COACH = Coach(STATIONS, LINES, top, CORNER, columns, warp, .006, .006, screen=SCREEN)
COACH.valley = "flat"

# --- Outlines ----------------------------------------------------------------------------------
STRIP_B = [(-.4690, .735), (-.5455, .905), (-.6180, 1.0765)]                  # the middle of the painted strip between the side windows
DIVIDER = [(.222, .748), (.166, .900), (.1135, 1.032)]                         # the black bar across the window of the door
DOOR_GLASS = [(.626, .763, .010), (.463, .866, .3), (.287, .963, .3), (.118, 1.047, .10), (-.055, 1.086, .10), (-.300, 1.092, .3), (-.608, 1.0765, .006), (-.463, .7435, .006), (0, .7395, .3), (.247, .732, .3), (.400, .7365, .2), (.530, .7510, .2)]
QUARTER_GLASS = [(-.628, 1.0765, .006), (-.800, 1.066, .3), (-.965, 1.047, .008), (-.905, .985, .3), (-.760, .858, .3), (-.650, .757, .020), (-.620, .7445, .020), (-.483, .7435, .006)]
DOOR = [[(.590, .776), (.601, .769), (.650, .742), (.692, .693), (.719, .631), (.733, .561), (.739, .494), (.726, .436), (.706, .367), (.674, .276)], [(.674, .276), (.20, .280), (-.326, .286)], [(-.326, .286), (-.394, .501), (-.471, .617), (-.519, .717), (-.522, .738)]]
COVER = [(.192, .611), (.640, .613), (.620, .509), (.191, .506)]              # the glass over two lamps, in front view
BONNET_SIDE = [(.415, 1.607), (.421, 1.50), (.440, 1.30), (.453, 1.15), (.455, 1.00), (.446, .91), (.428, .805), (.424, .770)]
BUMPER, GUM = TRIM, SATIN

# The bumpers from above, from the wheel to the middle: the lip along their upper edge, the foot of their face, and in front the edge of the spoiler below it.
# Number 6 is the corner, behind which the face steps back for grille and lamps.


class Way:
    def __init__(self, *pts):
        self.x, self.y, self.last = Curve(*enumerate(p[0] for p in pts)), Curve(*enumerate(p[1] for p in pts)), len(pts) - 1

    def __call__(self, k):
        return Vector((self.x(k), self.y(k)))

    def at(self, x):
        """The place on it at the distance x from the middle of the car, beyond the corner."""
        lo, hi = 5.0, float(self.last)
        for _ in range(30):
            k = (lo + hi) / 2
            lo, hi = (k, hi) if self.x(k) > x else (lo, k)
        return Vector((x, self.y(lo)))


F_LIP = Way((.800, 1.452), (.785, 1.60), (.755, 1.73), (.732, 1.795), (.706, 1.843), (.672, 1.888), (.634, 1.923), (.58, 1.957), (.50, 1.992), (.40, 2.020), (.25, 2.052), (.12, 2.073), (0, 2.086))
F_FOOT = Way((.718, 1.478), (.716, 1.56), (.693, 1.665), (.662, 1.728), (.635, 1.772), (.614, 1.792), (.590, 1.807), (.545, 1.828), (.475, 1.853), (.38, 1.876), (.24, 1.907), (.115, 1.926), (0, 1.937))
F_CHIN = Way((.715, 1.458), (.712, 1.56), (.690, 1.68), (.672, 1.76), (.650, 1.812), (.628, 1.826), (.600, 1.838), (.555, 1.859), (.48, 1.889), (.385, 1.916), (.24, 1.952), (.117, 1.970), (0, 1.982))
R_LIP = Way((.803, -1.426), (.789, -1.58), (.769, -1.72), (.748, -1.85), (.725, -1.96), (.702, -2.03), (.672, -2.081), (.635, -2.106), (.58, -2.124), (.50, -2.136), (.40, -2.146), (.25, -2.156), (.12, -2.161), (0, -2.163))
R_FOOT = Way((.755, -1.506), (.744, -1.60), (.728, -1.73), (.705, -1.84), (.680, -1.935), (.657, -1.985), (.637, -2.010), (.600, -2.033), (.555, -2.046), (.48, -2.056), (.385, -2.064), (.245, -2.072), (.12, -2.076), (0, -2.078))


# --- The pressing ------------------------------------------------------------------------------
def rear_glass():
    """The rear window from above: under the lip of the roof, along its two long edges, and down to the spoiler."""
    half = [(a, LIP - .010 - bowed(a, LIP)) for a in (0, .10, .20, .30, .38, .44)] + [(.487, LIP - .030)] + [(BACK_X(y) - .006, y) for y in (-1.12, -1.23, -1.38, -1.53, -1.68, -1.84)] + [(.455, -1.872), (.30, -1.880), (0, -1.886)]
    return [Vector(p[:2]) for p in half[::-1]] + [Vector((-x, y)) for x, y in half[1:-1]]


def on_screen(x, z):
    """A place on the windscreen in front view, as seen from above. The bonnet stands 1 cm higher than the foot of the glass: whatever is drawn from in front lands on the bonnet there."""
    a, b = SCREEN.z(0, x), SCREEN.z(1, x)
    return x, SCREEN.y(0, x) + (SCREEN.y(1, x) - SCREEN.y(0, x)) * (a - z) / (a - b)


def smoothed(line, n=3):
    return [tuple(p) for p in smooth_line(line, n)]


def shell(parts, panes):
    hull = COACH.hull()
    skin = Skin(hull)
    # What lies behind the bumpers is black.
    hidden = lambda c, *_: c.z < CREASE(c.y + (lag(c.x) if c.y > 1.4 else 0)) - .004 and not -1.408 < c.y < 1.452
    blacken(hull, hidden, TIRE)
    cuts = [prism([(a[0][0], .05), *a, (a[-1][0], .05)], "x", s * .55, s * 1.2, TIRE) for a in (ARCH_F, ARCH_B) for s in SIDES]
    sides = [rounded(line, .01) for line in (DOOR_GLASS, QUARTER_GLASS)]     # the outer edge of the black rubber is .013 further out
    for line in sides:
        cuts += hole(line, depth=.40)
    front, rear = [Vector(on_screen(*q)) for q in rounded(SCREEN.outline(), .03)], rear_glass()
    # The gap between the foot of the screen and the rear edge of the bonnet, where the wipers stand.
    blacken(hull, lambda c, n, z: abs(c.x) < .664 and z > .74 and SCREEN.y(1, c.x) - .003 < c.y < SCREEN.y(2, c.x) + .0005, TIRE)
    room = COACH.room(-1.78, .62, .222, wall=.060, lid=.028, shelf=(-.80, .775), close=True)
    cut(room, wheel_houses(ARCH_B, .55, CABIN))
    cuts += [pocket(skin, FROM_TOP, front, .11, TRIM, .09), pocket(skin, FROM_TOP, rear, .12, CABIN, .09), room]
    # The bumper is deeper at the number plate than the end panel of the body, which stood before the lower half of the plate.
    cuts.append(prism([(-2.30, .33), (-2.00, .33), (-2.085, .514), (-2.30, .514)], "x", -.33, .33, TIRE))
    for s in SIDES:
        line = [Vector((s * a, b)) for a, b in rounded(COVER, .012)]
        cuts.append(pocket(skin, FROM_FRONT, line, .165, INK, .06))
    carve(hull, cuts, under=-.93, but=hidden)      # without `but` the metal right above the bumpers took half of its shading from behind them
    parts.append(hull)
    clear, right = [], []
    for line in sides:
        g, _ = glaze(skin, SIDE_R, line, None, sunk=.006, grow=.004)
        clear.append(g)
        right.append(ribbon(skin, SIDE_R, [Vector(q) for q in badges.grown(line, -.006)], .038, GUM, .0015, True, .035, .003))
    bar = Skin(clear[0])
    right += [ribbon(bar, SIDE_R, DIVIDER, .030, GUM, .004, step=.03), ribbon(skin, SIDE_R, STRIP_B, .013, PAINT, .007, step=.04, crown=.002)]
    # The rubber of the screen is narrow above and below, and 3 cm wide along the pillars.
    right.append(ribbon(skin, FROM_TOP, [Vector(on_screen(*Vector((.668, .7845)).lerp(Vector((.4945, 1.090)), t))) for t in np.linspace(0, 1, 9)], .034, GUM, .0022, step=.05, crown=.003))
    for frame, line, wide in ((FROM_TOP, front, .018), (FROM_TOP, rear, .024)):
        g, seal = glaze(skin, frame, line, wide, None, .10, rubber=GUM)
        panes.append(g)
        parts += seal
    panes += both(clear)
    parts += both(right)
    return skin


# --- The rings around the wheels ------------------------------------------------------------------
# Where each ring leaves the side of the car, and the crest from which the metal turns into the well.
RING_F = [(1.466, .474), (1.437, .530), (1.383, .591), (1.346, .632), (1.302, .666), (1.258, .693), (1.192, .712), (1.130, .719), (1.068, .718), (1.003, .698), (.945, .664), (.895, .617), (.851, .562), (.819, .501), (.800, .420), (.779, .330), (.744, .207)]
RING_B = [(-.742, .206), (-.722, .256), (-.709, .339), (-.712, .408), (-.737, .510), (-.765, .565), (-.793, .608), (-.829, .663), (-.878, .705), (-.943, .740), (-1.016, .767), (-1.089, .780), (-1.145, .782), (-1.210, .779), (-1.274, .761), (-1.338, .730), (-1.386, .691), (-1.417, .652), (-1.437, .606), (-1.436, .552)]
GUARD = [(-.742, .210), (-.725, .256), (-.711, .339), (-.714, .408), (-.7375, .508)]


def along(line, n):
    """n + 1 places at even distances along a line."""
    line = [Vector(p) for p in smoothed(line, 4)]
    far = np.r_[0, np.cumsum([(b - a).length for a, b in zip(line, line[1:])])]
    return [Vector((np.interp(t, far, [p.x for p in line]), np.interp(t, far, [p.y for p in line]))) for t in np.linspace(0, far[-1], n + 1)]


class Ring:
    """One of the swellings, for the right side: a sheet that leaves the flank at `line` and ends at the lip of the arch."""

    def __init__(self, line, arch, edge, start):
        self.line, self.arch, self.edge, self.start = line, arch, edge, start

    def rows(self, n, shares):
        out = []
        for i, (p, q) in enumerate(zip(along(self.line, n), along(self.arch, n))):
            crest = q + (p - q) * min(.018 / max((p - q).length, 1e-6), .6)
            low_ = flank(crest.x, crest.y)
            edge = low_ + .006 + (self.edge - low_ - .006) * smooth(.24, .52, crest.y)
            rise = max(edge - low_, .004) * (self.start + (1 - self.start) * smooth(0, .12, i / n))
            row = []
            for u in shares:
                a = p + (crest - p) * u
                row.append(Vector((flank(a.x, a.y) + rise * (1 - (1 - u) ** 1.7) - .0006 * (u == 0), a.x, a.y)))
            out.append((row, q, low_ + rise))
        return out


RINGS = Ring(RING_F, ARCH_F[4:], .817, .25), Ring(RING_B, ARCH_B[:14], .825, 1)


def fold(rows, material, arch):
    """A strip along the arch that faces the wheel."""
    o = sheet(rows, material, (-1, 0, 0))
    mid = Vector((0, sum(p[0] for p in arch) / len(arch), .25))
    if sum(p.normal.dot((mid - p.center) * Vector((0, 1, 1))) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    finish(o, 50)
    return o


def rings(parts):
    right = []
    for ring, n in zip(RINGS, (34, 38)):
        rows, turn, well = [], [], []
        for row, q, x in ring.rows(n, (0, .10, .24, .42, .62, .82, 1)):
            if ring.line is not RING_B or row[0].z > .485:      # not under the guard: from 16 m on it came through there
                rows.append(row)
            half = row[-1].yz * .35 + q * .65
            deep = min(x - .034, flank(q.x, q.y) - .014)
            turn.append([row[-1], Vector((x - .005, half.x, half.y)), Vector((x - .012, q.x, q.y)), Vector((x - .026, q.x, q.y))])
            well.append([Vector((x - .026, q.x, q.y)), Vector((deep, q.x, q.y))])
        o = sheet(rows, PAINT, (-1, 0, 0))
        finish(o, 60)
        right += [o, fold(turn, PAINT, ring.arch), fold(well, TIRE, ring.arch)]
        if ring.line is RING_B:
            blacken(right[-2], lambda c, n, z: c.y > -.84 and z < .492, TIRE)
    # The black guard ahead of the rear wheel, which takes the stones, lies on the ring like a tile and is as thick as a finger.
    rows, mid = [], Vector((-AXLE, .29))
    for row, q, x in Ring(GUARD, ARCH_B[:5], .825, 1).rows(9, (0, .10, .24, .42, .62, .82, 1)):
        half, q = row[-1].yz * .35 + q * .65, q + (mid - q).normalized() * .004
        rows.append([row[0] - Vector((.010, 0, 0))] + [v + Vector((.007 + .002 * min(k / 2, 1), 0, 0)) for k, v in enumerate(row)] + [Vector((x + .005, half.x, half.y)), Vector((x - .006, q.x, q.y)), Vector((x - .050, q.x, q.y))])
    rows.append([v + Vector((-.010, 0, .003)) for v in rows[-1]])
    right.append(sheet(rows, BUMPER, (-1, 0, 0)))
    finish(right[-1], 40)
    parts += both(right)


# --- Bumpers ------------------------------------------------------------------------------------
def closed(rows, material, angle=40):
    """A solid from closed cross-sections in a row."""
    m, n = len(rows[0]), len(rows)
    vs = [v for r in rows for v in r]
    fs = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)] + [list(range(m)), list(range((n - 1) * m, n * m))]
    o = make("bar", vs, fs, material)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    finish(o, angle)
    return o


F_TOP = Curve((0, .4735), (2, .462), (4, .452), (6, .447), (12, .4455))
R_TOP = Curve((0, .5495), (3, .565), (6, .572), (13, .563))
R_LOW = Curve((0, .231), (1, .245), (2, .268), (3, .291), (4, .315), (5, .345), (6, .372))
GRILLE, PANEL = .415, .606          # where the grille ends, and where the face of the bumper begins again


def outward(way, k):
    a, b = way(max(k - .2, 0)), way(min(k + .2, way.last))
    t = (b - a).normalized()
    n = Vector((t.y, -t.x))
    return n if n.dot(way(k) - Vector((0, math.copysign(1.2, way(k).y)))) > 0 else -n


def panel(x):
    """The upright plates that hold the front indicators."""
    return 1.871 + .28 * (.596 - abs(x))


def between_(a, b, t):
    return a + (b - a) * t


def front_face(x, z):
    """The face of the front bumper beyond its corner, as it would go on without the hollow."""
    return between_(F_FOOT.at(abs(x)).y, F_LIP.at(abs(x)).y, (z - .270) / (.430 - .270))


def front_row(k=None, x=None, depth=None):
    """A cross-section of the front bumper, at a place along the corner or at a distance from the middle. depth: None on the plain side, "panel" or "grille" in the hollow."""
    if x is None:
        l, f, c, n, zt = F_LIP(k), F_FOOT(k), F_CHIN(k), outward(F_LIP, k), F_TOP(k)
        full = smooth(0, 4, k)
    else:
        l, f, c, n, zt, full = F_LIP.at(x), F_FOOT.at(x), F_CHIN.at(x), Vector((.2 * x / .6, 1)).normalized(), .4455 + .0015 * x / .6, 1
    swell = .012 * max(1 - k, 0) if x is None else 0

    def face(z):
        t = (z - .270) / (zt - .018 - .270)
        return f + (l - f) * t + Vector((0, swell * 4 * t * (1 - t)))
    rows = [(zt - .002, l - n * .060), (zt - .001, l - n * .032), (zt - .004, l - n * .010), (zt - .010, l - n * .002), (zt - .018, l)]
    hi = .413 if k is None or k > 5 else zt - .034
    rows.append((hi, face(hi)))
    if depth is None:
        rows += [(z, face(z)) for z in (hi - .001, .3185, .3175, .271)] + [(.270, f)]
    else:
        y1 = Vector((l.x, panel(l.x)))
        y2 = y1 - Vector((0, .055))
        y1 = y1 if depth == "panel" else y2
        rows += [(hi - .001, y1), (.3185, y1), (.3175, y2), (.271, y2), (.270, f)]
    # Below the crease a ramp leads out to the edge of the spoiler. At the wheel it has no depth yet, and the spoiler's own side stands there, which shrinks to a lip at the corner.
    tip = smooth(-.05, 1, (l.y - 1.452) / (1.843 - 1.452)) if x is None else 1
    tip = .6 * tip + .4 * min(max((l.y - 1.452) / (1.843 - 1.452), 0), 1) if x is None else 1
    edge = .2675 - .0585 * tip + (.005 * smooth(.60, .45, x) if x is not None else 0)
    low_, back = .184 + .010 * tip + (.006 * smooth(.60, .45, x) if x is not None else 0), .066 - .054 * tip
    c = f + (c - f) * tip
    rows += [((.269 + edge) / 2 - .002 * tip, f + (c - f) * .45), (edge + .004, c - n * .002), (edge - .001, c - n * .001), ((edge + low_) / 2, c - n * back * .36), (low_ + .006, c - n * back * .86), (low_, c - n * (back + .008)), (low_ + .002, c - n * (back + .09))]
    return [Vector((p.x, p.y, z)) for z, p in rows]


def rear_row(k=None, x=None, depth=0.0, low_=.332):
    """The same of the rear bumper. depth: of the hollow for the lamps, or for the plate. low_: its lower edge, which is cut away over the exhaust."""
    if x is None:
        l, f, n, zt, zf = R_LIP(k), R_FOOT(k), outward(R_LIP, k), R_TOP(k), R_LOW(k)
    else:
        l, f, n, zt, zf = R_LIP.at(x), R_FOOT.at(x), Vector((.2 * x / .6, -1)).normalized(), .563 + .009 * (x / .67) ** 2, .372
    swell = -.012 * max(1 - k, 0) if x is None else 0

    def face(z, d=0.0):
        t = (z - zf) / (zt - .018 - zf)
        return f + (l - f) * t + Vector((0, swell * 4 * t * (1 - t))) - n * d
    corner = x is not None or k > 5.5
    down = low_ if corner else zf - .034
    z1, z2 = zt - .030 - min(depth * .8, .016), zf + .004 + min(depth * .7, .012)
    rows = [(zt - .002, l - n * .060), (zt - .001, l - n * .032), (zt - .004, l - n * .012), (zt - .010, l - n * .003), (zt - .018, l), (zt - .028, face(zt - .028)),
            (z1, face(z1, depth)), ((z1 + z2) / 2, face((z1 + z2) / 2, depth)), (z2, face(z2, depth)), (zf, f), (zf - .007, f - n * .005), (down, f - n * (.018 if corner else .034)), (down + .002, f - n * .09)]
    return [Vector((p.x, p.y, z)) for z, p in rows]


def mirrored_row(row):
    return [Vector((-p.x, p.y, p.z)) for p in row]


def bumpers(parts):
    side = [front_row(k) for k in (0, .33, .67, 1, 1.5, 2, 2.5, 3, 3.33, 3.67, 4, 4.33, 4.67, 5, 5.33, 5.67, 6)]
    hollow = [front_row(x=x, depth="panel") for x in (PANEL - .008, .56, .50, .46, GRILLE)]
    grille = [front_row(x=x, depth="grille") for x in (GRILLE - .001, .36, .30, .24, .18, .12, .06)]
    half = side + hollow + grille
    o = closed(half + [front_row(x=0, depth="grille")] + [mirrored_row(r) for r in half[::-1]], BUMPER)
    blacken(o, lambda c, n, z: abs(c.x) < PANEL and .269 < c.z < .414 and c.y < (panel(c.x) - .004 if c.z > .316 or abs(c.x) < GRILLE else front_face(c.x, c.z) - .010), TIRE)
    parts.append(o)
    # The grille: eight bars, the lower two of which run on below the indicators, with a few uprights behind them.
    for z in (.3900, .3750, .3600, .3455, .3300, .3145, .2975, .2815):
        for a, b in [(-.590, .590)] if z < .30 else [(-GRILLE, -.255), (.255, GRILLE)]:
            rows = [[Vector((x, front_face(x, z) - d, z + h)) for d, h in ((.030, .0035), (.009, .0022), (.007, 0), (.009, -.0022))] for x in np.linspace(a, b, max(3, int((b - a) / .05)))]
            parts.append(sheet(rows, BUMPER, (0, -1, -.2)))
    for x, lean in ((.338, .004), (.225, .012), (.110, .012), (0, 0), (.498, 0), (.452, 0)):
        for s in SIDES if x else (1,):
            top_ = .412 if x < GRILLE else .317
            rows = [[Vector((s * (x - lean * t) + d, front_face(x, z) - .013, z)) for d in (-.0035, .0035)] for t, z in ((1, top_), (0, .272))]
            parts.append(sheet(rows, BUMPER, (0, -1, 0)))
    side = [rear_row(k) for k in (0, .33, .67, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.4, 4.8, 5.2, 5.6, 6)]

    def field(x, s):
        d = .018 + .040 * smooth(.306, .262, x)
        return rear_row(x=x, depth=d, low_=.332 + .030 * (s < 0) * smooth(.408, .425, x) * smooth(.592, .575, x))
    xs = (.630, .592, .575, .50, .425, .408, .34, .306, .292, .277, .262, .18, .09)
    parts.append(closed(side + [field(x, 1) for x in xs] + [field(0, 1)] + [mirrored_row(field(x, -1)) for x in xs[::-1]] + [mirrored_row(r) for r in side[::-1]], BUMPER))


def rear_face(x, z):
    """The face of the rear bumper without its hollow: the lamps end there."""
    a = abs(x)
    return between_(R_FOOT.at(a).y, R_LIP.at(a).y, (z - .372) / (.545 - .372))


# --- Lamps ---------------------------------------------------------------------------------------
def lens(place, w, h, material, rise=.003, flutes=0, r=.10, cols=8, rows=4, z=0.0):
    """A slightly domed glass with rounded corners. r: how much of the corners is missing. Fine flutes are a second sheet that is drawn close by only."""
    def one(cols, d, wave):
        grid = []
        for i in range(cols + 1):
            s, row = 2 * i / cols - 1, []
            for k in range(rows + 1):
                t = 2 * k / rows - 1
                row.append(place(s * w / 2 * math.sqrt(1 - r * t ** 4), t * h / 2 * math.sqrt(1 - r * s ** 4), z + rise * (1 - s ** 4) * (1 - t ** 4) + d + (wave if i % 2 and 0 < k < rows else 0)))
            grid.append(row)
        o = sheet(grid, material, -place.out)
        finish(o, 5 if wave else 40)
        return o
    out = [one(cols, 0, 0)]
    if flutes:
        out.append(badges.marked(6)(one)(flutes * 2, .0006, .0011))
    return out


def lit(objs, at_, most, least, wide):
    """Coloured glass with a reflector behind its middle: clear there, and dark towards its edges."""
    for o in objs:
        dimmed(o, lambda p: least + (most - least) * smooth(1, 0, (p - at_.at).length / wide))
    return objs


def block(place, w, h, material, z0, z1, r=.006):
    return badges.plate(place, badges.slab_of(w, h, r), material, z0, z1)


def lamps(parts, skin, panes):
    # In front: amber outside and clear inside, one glass in a black frame, upright in its plate.
    for s in SIDES:
        place = badges.Place((s * .5245, panel(.5245), .3730), (s * .27, 1, 0))
        parts.append(block(place, .162, .072, TIRE, 0, .006, .010))
        for x, w, m in ((-s * .0275, .092, AMBER), (s * .0465, .055, PRESSED)):
            parts.append(block(place.moved(x), w, .057, m, .005, .010, .004))
            parts += [dimmed(o, .70 if m == AMBER else .65) for o in lens(place.moved(x, 0, .0105), w, .057, m, .0015, 12 if m == AMBER else 9, .04, 4, 3)]
    # Behind: amber, red and clear in one long glass, and the reflector above it.
    for s in SIDES:
        look = Vector((s * .10, -1, -.45))
        box_ = badges.Place((s * .4615, rear_face(.4615, .4535) - .006, .4535), look)
        parts.append(block(box_, .272, .096, TIRE, -.022, -.0035, .012))
        for x0, x1, m, sky in ((.491, .588, AMBER, .50), (.3985, .490, TAIL, .8), (.3365, .3975, PRESSED, .65)):
            w = x1 - x0
            at_ = box_.moved(s * ((x0 + x1) / 2 - .4615))
            parts += [block(at_, w, .078, m, -.012, .004, .003)] + lit(lens(at_, w, .078, m, .0012, int(w / .0055), .03, 6, 4, .0045), at_, min(sky + .25, 1), sky * .7, .050)
        spot_ = badges.Place((s * .535, rear_face(.535, .5215) - .0015, .5215), look)
        parts += [block(spot_, .090, .036, RED, -.016, .003, .002), block(spot_, .078, .025, CLARET, .0030, .0036, .001)]
    # Under the glass of the nose two lamps on each side stand upright in the dark. White lines are printed on the glass.
    line = rounded(COVER, .006, 2)
    for s in SIDES:
        ring_ = [Vector((s * a, b)) for a, b in line]
        pane = badges.marked(7)(patch)("cover", skin, FROM_FRONT, ring_, GLASS, -.0015, .05)
        panes.append(pane)
        parts.append(ribbon(skin, FROM_FRONT, ring_, .005, TRIM, .0008, True, .03))
        glass = Skin(pane)
        for u in (.045, .090, .315, .360, .407, .450, .495, .540, .858, .907, .952):
            a, b = Vector(COVER[0]).lerp(Vector(COVER[1]), u), Vector(COVER[3]).lerp(Vector(COVER[2]), u)
            a, b = a.lerp(b, .02), b.lerp(a, .02)
            parts.append(badges.marked(6)(ribbon)(glass, FROM_FRONT, [Vector((s * a.x, a.y)), Vector((s * b.x, b.y))], .0016, PLATE, .0012, step=.03))
        for x in (.297, .535):
            at_ = badges.Place((s * x, 1.735, .5590), (0, 1, .06))
            parts += [block(at_, .182, .108, TRIM, -.030, -.004, .042), badges.plate(at_, [badges.slab_of(.178, .104, .040), badges.slab_of(.166, .092, .036)], CHROME, -.004, .004)]
            parts += lens(at_, .168, .094, LAMP, .016, 15, .22, 10, 6, -.002)


# --- Details on the skin ---------------------------------------------------------------------------
MIRROR_FOOT = [(.632, .735), (.560, .739), (.494, .733), (.497, .718), (.560, .707), (.630, .716)]


def mirror(side, at_, turn):
    """One of the two, set for the driver: the one on the far side looks much further in. turn: by how much (rad)."""
    m = Matrix.Translation(Vector((side * at_[0], at_[1], at_[2]))) @ Matrix.Rotation(-side * turn, 4, "Z") @ Matrix.Rotation(side * .10, 4, "Y")
    shell_ = box((0, .004, 0), (.184, .060, .098), BUMPER, .020, 3)
    rim_ = box((0, -.022, 0), (.186, .020, .100), TIRE, .008, 2)
    glass = box((0, -.0325, 0), (.166, .003, .080), REFLECTOR, .001, 1)
    for o in (shell_, rim_, glass):
        o.data.transform(m)
    a, b = Vector((side * .760, .558, .722)), m @ Vector((-side * .050, .004, -.030))
    rows = []
    for t in (0, .35, .7, 1):
        q, w = a.lerp(b, t) + Vector((-side * .012 * math.sin(math.pi * t), 0, 0)), .027 - .004 * t
        rows.append([q + Vector((dx * w, dy * .017, 0)) for dx, dy in ((-1, 1), (1, 1), (1, -1), (-1, -1))])
    return [shell_, rim_, glass, closed(rows, BUMPER)]


def details(parts, skin):
    right = [seam(skin, SIDE_R, smoothed(line), .0055, TIRE, 2, .02) for line in DOOR[1:]]
    # The front edge of the door runs beside the swelling of the wheel: from 16 m on the simpler skin swallowed the usual joint.
    right.append(badges.marked(1)(ribbon)(skin, SIDE_R, smoothed(DOOR[0]), .0055, TIRE, .0026, step=.03))
    right.append(seam(skin, FROM_TOP, smoothed(BONNET_SIDE + [(.423, SCREEN.y(2, .423) + .003)]), .0055, TIRE, 2, .025))
    front = [(.415 * k / 6, 1.667 - .060 * (k / 6) ** 2) for k in range(-6, 7)]
    parts.append(ribbon(skin, FROM_TOP, smoothed(front), .0055, TIRE, .0020, step=.012))
    # The flat pad on the bonnet has a low edge all around: a ridge in the paint.
    pad = rounded([(.172, .800), (.192, 1.470), (-.192, 1.470), (-.172, .800)], .012, 2)
    parts.append(ribbon(skin, FROM_TOP, [Vector(q) for q in pad], .014, PAINT, .0008, True, .03, .0022))
    # A button in the upper corner of the door opens it, the lock sits below, and a notch behind the joint lets a finger in.
    for (y, z), r, m in (((-.449, .699), .0125, TIRE), ((-.398, .645), .0095, TRIM)):
        place = badges.spot(skin, SIDE_R, (y, z))
        right += [badges.plate(place, badges.circle(r + .0025, 16), TRIM, 0, .0012), badges.plate(place, badges.circle(r, 16), m, 0, .0045 if r > .01 else .0025)]
    right.append(patch("notch", skin, SIDE_R, [(-.500, .678), (-.478, .679), (-.449, .620), (-.473, .620)], TIRE, .0016, .03))
    # The mirrors: a black housing on a stalk, with a long foot below the front corner of the window.
    foot = rounded(MIRROR_FOOT, .008, 3)
    right += [patch("foot", skin, SIDE_R, foot, TIRE, .012, .03), ribbon(skin, SIDE_R, foot, .014, TIRE, .006, True, .02, .004)]
    parts += both(right) + mirror(-1, (.833, .545, .826), .22) + mirror(1, (.806, .530, .808), .66)
    # The wipers lie low on the glass, one behind the other. The arm is bent: it climbs out of the gap behind the bonnet, runs above its blade and comes down on the middle of it.
    above = on(skin, FROM_TOP)
    at_ = lambda u, v, h: above(*on_screen(u, v), h)
    for arm, blade in (([(.164, .800, .006), (.177, .803, .018), (.317, .836, .026), (.433, .852, .026), (.441, .846, .018)], [(.249, .812), (.330, .832), (.425, .840), (.530, .846), (.617, .842)]),
                       ([(-.158, .801, .006), (-.172, .803, .018), (-.318, .824, .026), (-.389, .836, .026), (-.398, .829, .018)], [(-.232, .806), (-.320, .821), (-.412, .824), (-.520, .818), (-.630, .806)])):
        parts.append(tube([at_(*q) for q in arm], .0068, TRIM, 6))
        rows = [[at_(u, v, h) + Vector((0, d, 0)) for d, h in ((.0085, .002), (.0070, .018), (0, .024), (-.0070, .018), (-.0085, .002))] for u, v in smoothed(blade, 2)]
        parts.append(sheet(rows, TIRE, (0, 0, -1)))
    parts += badges.lozenge(badges.spot(skin, FROM_FRONT, (0, .591)), .064, TRIM, RIM, .006)
    # The aerial over the screen.
    base = FROM_TOP.shoot(skin, (0, .045))[0]
    parts += [turned([(0, .014), (.006, .013), (.016, .006), (.018, 0)], 10, TIRE, base - Vector((0, 0, .002)), (0, -.35, 1)), badges.marked(6)(tube)([base + Vector((0, -.004, .014)), base + Vector((0, -.34, .24))], .0014, TIRE, 4)]


def intake(parts):
    """Behind the window of the quarter the body steps out, and the step is a black grille through which the engine breathes, in three sections."""
    def place(s, t, d):
        """t: 0 at the window, 1 at the edge of the body. d: out of the step, which looks ahead and up."""
        m = marks(round(s, 6))
        a, b = Vector((m[4][1], m[4][0])), Vector((m[3][1], m[3][0]))
        p = a + (b - a) * t
        return Vector(warp(p.x, s, p.y)) + Vector((.25, .80, .55)).normalized() * d
    ss = np.linspace(-.668, -.955, 19)
    right = [sheet([[place(s, t, d) for t, d in ((.16, -.002), (.17, .0035), (.27, .0035), (.28, .0015), (.72, .0015), (.73, .0035), (.83, .0035), (.84, -.002))] for s in ss], TIRE, (0, -1, -.5))]
    for i, s in enumerate(ss):
        wide = .0022 if i % 6 else .007
        right.append(sheet([[place(s + wide * k, t, d) for t in (.26, .74)] for k, d in ((-1, .0016), (-.6, .0055), (.6, .0055), (1, .0016))], TIRE, (0, -1, -.5)))
    parts += both(right)


# --- The tail -------------------------------------------------------------------------------------
# "Alpine" in heavy italics, as it stands on the band: widths in 43.8 mm, heights in capitals, before the letters lean over.
ALPINE = [[(.84, 0), (1.31, 0), (1.05, 1), (.66, 1)], [(.20, 0), (.34, 0), (.76, .90), (.72, 1)], [(.42, .28), (1.05, .28), (1.03, .36), (.46, .36)], [(0, 0), (.52, 0), (.52, .06), (0, .06)], [(.70, 0), (1.44, 0), (1.44, .06), (.70, .06)],
          [(1.60, 0), (2.00, 0), (2.00, 1), (1.60, 1)], [(1.46, .94), (1.60, .94), (1.60, 1), (1.46, 1)], [(1.50, 0), (2.08, 0), (2.08, .06), (1.50, .06)],
          [(2.14, -.20), (2.52, -.20), (2.52, .70), (2.14, .70)], [(2.02, .64), (2.14, .64), (2.14, .70), (2.02, .70)], [(2.52, .60), (2.66, .71), (2.86, .71), (3.00, .60), (3.06, .38), (3.00, .14), (2.86, 0), (2.68, -.02), (2.52, .06), (2.52, .12), (2.60, .08), (2.66, .16), (2.68, .36), (2.66, .54), (2.60, .60), (2.52, .54)],
          [(3.22, 0), (3.60, 0), (3.60, .70), (3.22, .70)], [(3.10, .64), (3.22, .64), (3.22, .70), (3.10, .70)], [(3.12, 0), (3.70, 0), (3.70, .06), (3.12, .06)],
          [(3.88, 0), (4.26, 0), (4.26, .70), (3.88, .70)], [(3.76, .64), (3.88, .64), (3.88, .70), (3.76, .70)], [(3.78, 0), (4.34, 0), (4.34, .06), (3.78, .06)], [(4.26, .56), (4.42, .71), (4.64, .71), (4.78, .60), (4.80, .44), (4.80, 0), (4.42, 0), (4.42, .48), (4.38, .58), (4.26, .46)], [(4.36, 0), (4.90, 0), (4.90, .06), (4.36, .06)]]
ALPINE_E = [[(5.86, .18), (5.70, .03), (5.46, -.02), (5.20, .03), (5.04, .18), (5.00, .38), (5.08, .58), (5.26, .70), (5.50, .72), (5.72, .65), (5.84, .50), (5.84, .34), (5.36, .34), (5.38, .18), (5.50, .09), (5.66, .10), (5.80, .22)], [(5.38, .41), (5.40, .57), (5.50, .65), (5.58, .57), (5.58, .41)]]


@badges.emblem
def names(place, high):
    """RENAULT in the maker's upright letters, and Alpine in italics beside it. place: the middle of both. Half as wide as the car, it can be read from across the street: all of it counts as an
    emblem, so that it stays there from 16 m on."""
    out = badges.renault_word.__wrapped__(place.moved(-.158), .340, high, PLATE, .0014)
    lean = lambda ring_: [(.060 + u * .0438 + .21 * v * high, (v - .5) * high) for u, v in ring_]
    out += [badges.plate(place, lean(r), PLATE, 0, .0014) for r in ALPINE]
    out.append(badges.plate(place, [lean(r) for r in ALPINE_E], PLATE, 0, .0014))
    out.append(badges.plate(place, lean([(3.42 + .17 * math.cos(a), .90 + .10 * math.sin(a)) for a in np.linspace(0, math.tau, 10, False)]), PLATE, 0, .0014))
    return out


@badges.marked(2)
def stripes(place, wide, high, n=12):
    """The letters are printed in thin lines: from close by one sees the black between them."""
    return [sheet([[place(x, (k / n - .5) * high + d, .0018) for x in (-wide / 2, wide / 2)] for d in (-.0006, .0006)], TRIM, -place.out) for k in range(1, n)]


def spoiler(skin):
    """The flat box of black rubber on the foot of the rear window: a wedge whose back is a shallow panel in a frame."""
    rows = []
    for u in (-1, -.985, -.945, -.925, -.6, -.3, 0, .3, .6, .925, .945, .985, 1):
        a = FROM_TOP.shoot(skin, (u * .462, -1.838 - .05 * (1 - u * u)))[0]
        t, b = Vector((u * .444, -1.877 - .019 * (1 - u * u), .914)), FROM_BACK.shoot(skin, (u * .449, .7815))[0] + Vector((0, -.006, 0))
        d = b - t
        out = Vector((0, d.z, -d.y)).normalized()
        row = [a + Vector((0, .002, -.012)), a + Vector((0, 0, .002)), t + Vector((0, .016, .001)), t + Vector((0, .004, 0))]
        for v, h in ((.03, 0), (.17, 0), (.21, .0045), (.50, .0045), (.84, .0045), (.88, 0), (.97, 0), (1.0, .004)):
            row.append(t + d * v - out * (h if abs(u) < .935 or v == 1 else 0))
        rows.append(row + [b + Vector((0, .020, -.006)), b + Vector((0, .060, .010))])
    return closed(rows, TIRE, 30)


@badges.marked(1)
def exhaust():
    """One round pipe on the left, below the cut in the bumper."""
    way = [Vector(p) for p in ((-.515, -1.72, .335), (-.512, -1.90, .318), (-.510, -2.060, .292))]
    look = Vector((0, -1, -.16)).normalized()
    return [tube(way[:2] + [way[2] - look * .034], .029, TRIM, 12), turned([(-.034, .0295), (-.020, .0305), (.004, .0310), (.006, .0290), (-.030, .0265)], 16, STEEL, way[-1], look), turned([(-.030, .0265), (-.0305, 0)], 16, TIRE, way[-1], look)]


def plate(at_, back):
    """The number plate, the same size in front and behind. The characters are lettering, which is left out from afar."""
    *board, text = number_plate(at_, back, TRIM, PLATE, (.500, .100), label=PLATE_TEXT)
    return board + [badges.marked(2)(lambda: text)()]


def tilted(objs, at_, a):
    """Leans a plate with the hollow it stands in."""
    bpy.context.view_layer.update()
    m = Matrix.Translation(at_) @ Matrix.Rotation(a, 4, "X") @ Matrix.Translation(-at_)
    for o in objs:
        o.data.transform(m @ o.matrix_world)
        o.matrix_world = Matrix.Identity(4)
    return objs


def tail(parts, skin):
    parts.append(spoiler(skin))
    band = rounded([(-.447, .800), (.447, .800), (.460, .716), (-.460, .716)], .010, 3)
    parts.append(patch("band", skin, FROM_BACK, band, SATIN, .0025, .05))
    place = badges.spot(Skin(parts[-1]), FROM_BACK, (.005, .7475))
    parts += names(place, .0575) + stripes(place, .665, .0575)
    # The number plate in its hollow, and the small lamp above it.
    mid = Vector((0, rear_face(0, .447) + .030, .4470))
    parts += tilted(plate(mid, True), mid, .40)
    y = rear_face(0, .520)
    parts += [box((0, y + .034, .5230), (.088, .030, .016), TIRE, .004, 1), box((0, y + .033, .5150), (.070, .022, .006), LAMP, .002, 1)]
    parts += exhaust()
    # Below the bumper one sees the lower side of the silencer and the black sump of the engine. Ahead of it the floor of the car hangs a little lower than the sills.
    parts += [turned([(-.32, 0), (-.32, .062), (.32, .062), (.32, 0)], 14, STEEL, (-.02, -1.915, .362), (1, 0, 0)), box((.02, -1.64, .290), (.44, .52, .150), TIRE, .03, 1), box((0, -.02, .195), (1.10, 1.50, .060), TIRE, .012, 1)]


def nose(parts):
    parts += plate(Vector((0, 2.036, .3570)), False)
    parts += [box((s * .16, 1.985, .3570), (.022, .090, .018), TIRE) for s in SIDES]


# --- Inside ---------------------------------------------------------------------------------------
SEAT_AT = .345, .090, .300          # The roof is so low that the tallest driver lies back as far as in the Countach (`recline` in the preset), and sits 10 cm further ahead than the seat was made for.
WHEEL_AT = Vector((-.345, .283, .700))


def chair(x):
    """One of the two "petals": a cushion with a roll in front, a back with wings, and a tall head restraint that carries it on. Blue-grey velour all over."""
    lean = math.atan2(.225, .742)
    up, ahead = Vector((0, -math.sin(lean), math.cos(lean))), Vector((0, math.cos(lean), math.sin(lean)))
    rings_ = []
    for t, w, wing, mid_, rear in ((0, .200, .03, .03, .05), (.05, .228, .050, .045, .062), (.16, .245, .095, .048, .066), (.30, .255, .125, .050, .066), (.44, .252, .120, .048, .064), (.54, .236, .095, .046, .062), (.595, .205, .066, .044, .060), (.622, .168, .034, .030, .052),
                                   (.640, .158, .034, .030, .052), (.665, .158, .052, .046, .060), (.80, .146, .052, .046, .060), (.93, .132, .050, .046, .058), (.98, .120, .036, .034, .046), (1, .096, .010, .010, .026)):
        profile = [(-1, -.5 * rear), (-1, .45 * wing), (-.94, .9 * wing), (-.80, wing), (-.66, .85 * wing + .15 * mid_), (-.58, mid_), (0, mid_ + .008), (.58, mid_), (.66, .85 * wing + .15 * mid_), (.80, wing), (.94, .9 * wing), (1, .45 * wing), (1, -.5 * rear), (.86, -rear), (-.86, -rear)]
        foot = Vector((x, -.195, .262)) + up * (t * math.hypot(.225, .742))
        rings_.append([foot + Vector((u * w, 0, 0)) + ahead * d for u, d in profile])
    back = closed(rings_, SLATE, 60)
    rings_ = []
    for y, w, top_, wing in ((.345, .190, .310, .310), (.335, .215, .345, .345), (.300, .228, .368, .366), (.255, .232, .362, .362), (.232, .236, .330, .345), (.15, .250, .318, .372), (.02, .258, .300, .372), (-.10, .255, .290, .362), (-.17, .245, .285, .340)):
        profile = [(-1, .225), (-1, .6 * wing + .4 * .225), (-.95, wing - .010), (-.82, wing), (-.66, .6 * wing + .4 * top_), (-.58, top_), (0, top_ + .004), (.58, top_), (.66, .6 * wing + .4 * top_), (.82, wing), (.95, wing - .010), (1, .6 * wing + .4 * .225), (1, .225)]
        rings_.append([Vector((x + u * w, y, z)) for u, z in profile])
    return [back, closed(rings_, SLATE, 60)]


def steering():
    """Three flat black spokes with holes, a padded hub and a rim of black leather."""
    hoop = [tube([(.170 * math.cos(a), .170 * math.sin(a), 0) for a in np.linspace(0, math.tau, 32, False)], .0155, TRIM, 8, True),
            turned([(-.150, .030), (-.030, .030), (-.012, .046), (.014, .046), (.022, .040), (.024, 0)], 18, CABIN, (0, 0, 0), (0, 0, 1))]
    for a in (.30, math.pi - .30, -math.pi / 2):
        place = badges.Place((0, 0, 0), (0, 0, 1))
        turn = lambda line: [(u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)) for u, v in line]
        hoop.append(badges.plate(place, [turn([(.035, -.019), (.160, -.013), (.160, .013), (.035, .019)])] + [turn([(c + q * math.cos(b), q * math.sin(b)) for b in np.linspace(0, math.tau, 8, False)]) for c, q in ((.072, .0095), (.100, .0085), (.126, .0075))], TRIM, -.003, .003))
    m = Matrix.Translation(WHEEL_AT) @ Matrix.Rotation(1.121, 4, "X")
    for o in hoop:
        o.data.transform(m)
    return hoop


def interior(parts):
    """Blue-grey velour everywhere; before the driver a hood over a black panel with seven dials, whose middle part runs down to the tunnel; two small seats behind."""
    parts += chair(SEAT_AT[0]) + chair(-SEAT_AT[0]) + steering()
    parts += [box((0, -.04, .227), (1.30, 1.44, .008), CABIN), box((0, -.10, .300), (.180, 1.30, .170), SLATE, .030, 2)]
    # The dash: a low shelf from side to side, and the hood on it.
    low_ = rounded([(-.660, .560), (.660, .560), (.667, .745), (-.667, .745)], .035, 4)
    parts.append(prism(low_, "y", .440, .690, SLATE))
    hood = [(-.625, .560), (-.610, .740), (-.555, .828), (-.130, .828), (-.072, .740), (-.060, .560), (-.084, .560), (-.095, .732), (-.142, .806), (-.543, .806), (-.588, .732), (-.601, .560)]
    parts += [prism(hood, "y", .395, .560, SLATE), prism([(-.598, .560), (-.585, .734), (-.541, .804), (-.144, .804), (-.098, .734), (-.086, .560)], "y", .436, .560, TRIM)]
    parts += [box((0, .452, .500), (.200, .060, .200), TRIM, .010, 1), box((.300, .600, .7465), (.560, .060, .003), TIRE), box((-.500, .600, .8295), (.10, .050, .003), TIRE)]
    for u, v, q in ((-.505, .725, .050), (-.275, .725, .050), (-.390, .752, .024), (-.195, .758, .024), (-.135, .742, .022), (-.195, .698, .024), (-.135, .690, .022)):
        at_ = (u, .436, v)
        parts += [turned([(-.004, q), (.006, q), (.007, q - .003), (.003, q - .005)], 16, TRIM, at_, (0, -1, 0)), turned([(.0025, q - .005), (.003, 0)], 16, TIRE, at_, (0, -1, 0)), badges.marked(6)(turned)([(.0034, q * .80), (.0036, q * .70)], 16, ORANGE, at_, (0, -1, 0))]
    parts += [turned([(0, .034), (.008, .034), (.009, .026), (.002, .024), (.001, 0)], 14, TIRE, (x, .440, .660), (0, -1, 0)) for x in (-.635, .610)]
    parts += [box((.330, .438, .650), (.440, .008, .135), SLATE, .004, 1), turned([(0, .012), (.008, .012), (.009, 0)], 10, TRIM, (.330, .434, .685), (0, -1, 0))]
    parts += [tube([(0, .255, .380), (0, .225, .500)], .0075, TRIM), turned([(-.026, .012), (-.016, .022), (.006, .025), (.020, .018), (.024, 0)], 12, TRIM, (0, .222, .515), (0, -.24, 1)), turned([(0, .055), (.030, .036), (.060, .014)], 12, TRIM, (0, .258, .382), (0, -.1, 1))]
    # The small seats behind, as far as the wheels leave room.
    for s in SIDES:
        parts += [box((s * .275, -.640, .310), (.370, .290, .150), SLATE, .045, 3), box((s * .275, -.765, .530), (.360, .090, .400), SLATE, .040, 3, rot=(.20, 0, 0))]
    # Doors: velour with a pale button and a black handle.
    inner = lambda y, z, d: Vector(COACH.warp(COACH.flank(y)(z) - .060 - d, y, z))
    door = sheet([[inner(y, z, .003) for z in (.30, .40, .52, .62, .695)] for y in np.linspace(-.44, .60, 7)], SLATE, (1, 0, 0))
    parts += both([door, box(inner(.20, .600, .016), (.022, .030, .150), TRIM, .008, 2, rot=(-.5, 0, 0)), box(inner(.26, .665, .008), (.012, .090, .042), TRIM, .004, 1)])
    parts += [box((0, .262, 1.018), (.200, .022, .052), TRIM, .010, 2), box((0, .250, 1.018), (.184, .003, .040), REFLECTOR, .002, 1), tube([(0, .266, 1.03), (0, .245, 1.075)], .007, TRIM)]


# --- Wheels --------------------------------------------------------------------------------------
def wheel(rear=False):
    """Sixteen thin vanes between a polished rim and a turned disc with eight dark slots, held by four bolts in a darker hub. The rear one is larger and deeper."""
    half, r, k, deep = (.104, .297, 1.075, .036) if rear else (.092, .280, 1.0, .008)
    rim, face = .1835 * k, half - .016
    tire = [(half - .010, rim - .004), (half - .003, rim + .016), (half, rim + .045), (half - .005, r - .024), (half - .016, r - .006), (half - .032, r), (.030, r), (.026, r - .007), (.018, r - .007), (.014, r)]
    profile = tire + [(-x, d) for x, d in tire[::-1]]
    parts = [spin([(x, d, TIRE if i else None) for i, (x, d) in enumerate(profile)], 24),
             spin([(face - .060, 0, None), (face - .060, .150 * k, TRIM), (face - .020, .1600 * k, TRIM), (face + .002, .1625 * k, RIM), (face + .006, .1690 * k, RIM), (half - .004, .1780 * k, RIM), (half - .003, rim, RIM), (half - .012, rim + .001, RIM),
                   (-half + .012, rim + .001, TIRE), (-half + .012, 0, TIRE)], 32)]
    out = badges.Place((face, 0, 0), (1, 0, 0))
    turn = lambda line, a: [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in line]
    windows = []
    for i in range(16):
        ring_ = []
        for rr, side in ((.1180 * k, -1), (.1625 * k, 1)):
            w = math.radians(22.5) / 2 - (.0026 + .0012 * (side < 0)) / rr
            bow = [(rr * math.cos(a), rr * math.sin(a)) for a in np.linspace(-w, w, 2 if side < 0 else 3)]
            ring_ += bow if side < 0 else bow[::-1]
        windows.append(turn(ring_, math.radians(95.25 + 22.5 * i)))
    star = badges.plate(out, [badges.circle(.1665 * k, 32), *windows], RIM, -.012, 0)
    for v in star.data.vertices:
        v.co.x -= deep * (1 - smooth(.118 * k, .163 * k, math.hypot(v.co.y, v.co.z)))
    parts.append(star)
    low_ = badges.Place((face - deep, 0, 0), (1, 0, 0))
    slot = [(.0740 * k, -.0038), (.1040 * k, -.0038), (.1040 * k, .0038), (.0740 * k, .0038)]
    parts += [badges.plate(low_, turn(slot, math.radians(84 + 45 * i)), TIRE, 0, .0006) for i in range(8)]
    parts.append(spin([(face - deep + .002, 0, None), (face - deep + .002, .0690 * k, PLASTIC), (face - deep - .001, .0715 * k, PLASTIC)], 24))
    parts.append(spin([(face - deep + .014, 0, None), (face - deep + .013, .012, STEEL), (face - deep + .009, .022, STEEL), (face - deep + .002, .0275, STEEL)], 16))
    for i in range(4):
        a = math.radians(47 + 90 * i)
        c = (.0485 * math.cos(a), .0485 * math.sin(a))
        parts += [badges.plate(low_, [(c[0] + x, c[1] + y) for x, y in badges.circle(.0150, 12)], TIRE, 0, .0026),
                  spin([(face - deep + .013, 0, None), (face - deep + .011, .0070, CHROME), (face - deep + .009, .0098, CHROME), (face - deep + .0026, .0100, CHROME)], 6, c)]
    for o in parts:
        finish(o, 34)
    return join("wheel_rear" if rear else "wheel", parts)


# --- From afar --------------------------------------------------------------------------------------
def lowered(y):
    """How far the body comes down at y onto wheels whose hubs are at the same height in front and at the rear. With --flat it stays as measured, to be laid over the photos."""
    return 0 if "--flat" in ARGS else RADIUS - HUBS[1] + (HUBS[1] - HUBS[0]) * (y + AXLE) / (2 * AXLE)


def settled(*objs):
    """Sets a finished body on its wheels."""
    for o in objs:
        for v in o.data.vertices:
            v.co.z += lowered(v.co.y)
    return objs


def traffic(level):
    """The car from 68 m on ("far") and from 105 m on ("tiny", which casts the shadow of the near car too): the same curves with few points. The swellings around the wheels are in the skin itself here."""
    far = level == "far"
    COACH.warp, keep = swollen, COACH.warp
    parts, hull = light(COACH, level, [REAR, -1.9, -1.5, -1.1, -.99, -.64, -.3, 1.0, 1.3, 1.5, 1.837, FRONT], (ARCH_F, ARCH_B), [], [], .56)
    COACH.warp = keep
    # The plain faces of the bumpers stand deeper than the body behind them: it is drawn in there, and black.
    blacken(hull, lambda c, n, z: c.z < CREASE(c.y) - .004 and not -1.44 < c.y < 1.452, TIRE)
    for v in hull.data.vertices:
        if v.co.z < CREASE(v.co.y) - .008:
            v.co.y = min(max(v.co.y, -1.96), 1.76)
    here = Skin(hull)
    thin = lambda line, n: [Vector(q[:2]) for q in line][::n]
    front = [Vector(on_screen(*q)) for q in rounded(SCREEN.outline(), .03, 2 if far else 1)]
    decals = [decal(hull, FROM_TOP, front, GLASS, .008), decal(hull, FROM_TOP, thin(rear_glass(), 2 if far else 3), GLASS, .008), decal(hull, FROM_BACK, [(-.452, .803), (.452, .803), (.460, .716), (-.460, .716)], SATIN, .006)]
    door, quarter = ([DOOR_GLASS[i] for i in k] for k in (((0, 1, 2, 3, 4, 5, 6, 7, 9, 11) if far else (0, 2, 3, 5, 6, 7, 9)), range(0)))
    quarter = [QUARTER_GLASS[i] for i in ((0, 1, 2, 3, 4, 6, 7) if far else (0, 2, 4, 6, 7))]
    right = [decal(hull, SIDE_R, [q[:2] for q in line], GLASS, .010) for line in (door, quarter)]
    if far:
        right += [decal(hull, SIDE_R, badges.grown([Vector(q[:2]) for q in line], .010), SATIN, .006) for line in (door, quarter)]
    right.append(decal(hull, FROM_FRONT, COVER, SATIN, .006))
    right += [decal(hull, FROM_FRONT, rounded([(x - .070, .522), (x + .070, .522), (x + .070, .596), (x - .070, .596)], .03, 2) if far else box_of(x - .065, x + .065, .525, .593), LAMP, .010) for x in (.297, .535)]
    # The bumpers without their hollows: what stands in them is laid on the plain face.
    ahead = [front_row(k) for k in ((0, 1.5, 3, 4, 5, 6) if far else (0, 3, 4.6, 6))] + ([front_row(x=x) for x in (.56, .30)] if far else [])
    behind_ = [rear_row(k) for k in ((0, 2, 4, 4.8, 5.4, 6) if far else (0, 3.5, 5, 6))] + ([rear_row(x=.40)] if far else [])
    bars = []
    for half, last, keep_ in ((ahead, front_row(x=0), (0, 2, 4, 10, 12, 16, 17) if far else (0, 4, 10, 12, 17)), (behind_, rear_row(x=0), (0, 2, 4, 9, 11, 12) if far else (0, 4, 9, 11))):
        rows = [[q[i] for i in keep_] for q in half + [last] + [mirrored_row(q) for q in half[::-1]]]
        bars.append(closed(rows, BUMPER))
    right += [decal(bars[0], FROM_FRONT, box_of(.480, .595, .343, .403), AMBER, .006), decal(bars[1], FROM_BACK, box_of(.491, .588, .414, .492), AMBER, .010), decal(bars[1], FROM_BACK, box_of(.3985, .491, .414, .492), TAIL, .010), decal(bars[1], FROM_BACK, box_of(.3365, .3985, .414, .492), PLATE, .010)]
    decals.append(decal(bars[0], FROM_FRONT, box_of(-.415, .415, .275, .410), TIRE, .004))
    # The rubber on the tail.
    rows = []
    for u in (-1, 0, 1):
        a = FROM_TOP.shoot(here, (u * .455, -1.845 - .05 * (1 - u * u)))[0]
        b = FROM_BACK.shoot(here, (u * .445, .785))[0]
        rows.append([a + Vector((0, 0, .003)), Vector((u * .444, -1.877 - .019 * (1 - u * u), .914)), b + Vector((0, -.008, 0)), b + Vector((0, .050, 0))])
    bars.append(closed(rows, TIRE, 30))
    if far:
        right.append(decal(bars[1], FROM_BACK, box_of(.490, .580, .505, .538), RED, .006))
        for side, at_, turn in ((-1, (.833, .545, .826), .22), (1, (.806, .530, .808), .66)):
            bars.append(box((side * at_[0], at_[1], at_[2]), (.184, .064, .100), BUMPER, rot=(0, 0, -side * turn)))
        bars.append(turned([(-.30, .031), (0, .031), (.001, 0)], 6, RIM, (-.510, -2.066, .290), (0, -1, -.16)))
    plates = [sheet([[Vector((x, y, z)) for x in (-.25, .25)] for z in (z0, z1)], TRIM, (0, y, 0)) for y, z0, z1 in ((2.046, .307, .407), (rear_face(0, .45) - .012, .397, .497))]
    floor = [[Vector((x, y, z)) for x in (-.66, .66)] for y, z in ((1.80, .20), (1.50, .19), (-1.55, .20), (-2.00, .33))]
    parts += decals + both([o for o in right if o]) + bars + plates + [sheet(floor, TIRE, (0, 0, 1))]
    return list(settled(*[o for o in parts if o]))


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    rings(parts)
    bumpers(parts)
    lamps(parts, skin, panes)
    details(parts, skin)
    intake(parts)
    tail(parts, skin)
    nose(parts)
    interior(parts)
    body, glass, w = done(parts, panes, wheel())
    settled(body, glass)
    return body, glass, w


def export(name):
    inside_ = lambda p: abs(p.x) < .70 and -.62 < p.y < .72 and .22 < p.z < 1.05
    bright = lambda p: .40 if inside_(p) else 0
    run(Spec(name, AXLE, RADIUS, .200, TRACK, .19, lambda p: True, lift=.020, disc=STEEL, bright=bright, far_only=traffic, far_glass=False, extra=lambda: [wheel(True)]), build)


if __name__ == "__main__":
    export("a310")
