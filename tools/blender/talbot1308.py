"""Talbot 1308 GT of 1979: the five-door saloon that was a Simca and a Chrysler before. Run as in carkit.py.

Measured in photos of seven cars at once. What makes the shape: a wedge with a sharp front edge under a chrome strip, a flat face that leans back, a sharp crease from the
indicators to the tail, six side windows below a bright rail that runs down to the hatch, a long slope with a flat rear window, and thick
pale plastic bumpers that reach round to the wheels.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
import bmesh
from audi80 import laid
from classic_wheels import mesh, polar, spin
from family import *

AXLE, TRACK, RADIUS = 1.302, (.7075, .695), .298
FRONT, REAR = 2.033, -2.093
SEAT_AT = (.345, -.090, .460)
PLATE_TEXT = "2917 SV 78"
BOW_F, BOW_B = .068, .020   # how far both ends bend towards the middle, times the square of the distance from it

# Heights along the middle of the car, by the place where they were measured.
CENTRE = Curve((-2.073, .899), (-2.05, .917), (-2.00, .949), (-1.90, 1.008), (-1.865, 1.027), (-1.80, 1.059), (-1.65, 1.132), (-1.50, 1.206), (-1.35, 1.2795), (-1.21, 1.348), (-1.16, 1.363), (-1.09, 1.3765), (-1.00, 1.385), (-.85, 1.393), (-.60, 1.399), (-.40, 1.4005), (-.20, 1.399), (0, 1.393),
               (.17, 1.385), (.335, 1.368), (.88, .980))
# Height of the bonnet beside its joint, which runs along the wing, and how much higher the middle lies.
JOINT = Curve((.80, .948), (.90, .931), (1.00, .922), (1.10, .913), (1.30, .897), (1.50, .877), (1.70, .850), (1.80, .830), (1.90, .806), (1.95, .7935), (1.970, .787), (1.9735, .7855), (1.984, .779), (1.995, .772), (2.005, .766))
RAISED = Curve((.90, .584), (1.10, .578), (1.30, .574), (1.50, .567), (1.70, .559), (1.80, .548), (1.90, .53))   # the line where its raised middle begins
# Half width at the crease.
WIDTH = Curve((-2.0821, .738), (-2.0795, .7435), (-2.074, .748), (-2.064, .7505), (-2.04, .753), (-1.95, .761), (-1.80, .773), (-1.60, .7845), (-1.40, .796), (-1.20, .807), (-1.00, .8145), (-.80, .8175), (-.50, .8195), (-.20, .821), (.10, .821), (.40, .820), (.70, .818), (1.00, .8135), (1.20, .808), (1.40, .802), (1.60, .793),
              (1.70, .786), (1.80, .774), (1.89, .760), (1.93, .755), (1.954, .752), (1.966, .749), (1.9725, .7455), (1.979, .7385), (1.984, .731), (1.990, .714), (1.996, .692), (2.0015, .665), (2.005, .645))
CREASE = Curve((-2.08, .774), (-1.95, .7765), (-1.80, .779), (-1.60, .7805), (-1.20, .782), (-1.00, .782), (-.50, .777), (0, .771), (.40, .767), (.70, .763), (1.00, .7565), (1.40, .744), (1.70, .7325), (1.88, .725), (2.005, .720))
BOTTOM = Curve((-2.09, .520), (-1.72, .515), (-1.64, .440), (-1.56, .345), (-1.50, .328), (-1.00, .325), (.98, .302), (1.55, .315), (1.62, .350), (1.70, .460), (1.76, .510), (2.00, .515))
# The flank above the crease: the shoulder below the windows, the bright rail over the doors, and the edge where roof and hatch begin.
BELT = Curve((-2.087, .826), (-2.05, .848), (-2.00, .878), (-1.90, .910), (-1.80, .930), (-1.70, .940), (-1.50, .945), (.45, .945), (.66, .944), (.76, .940), (.84, .926), (.92, .909), (1.00, .897), (1.10, .886), (1.30, .869), (1.50, .849), (1.70, .822), (1.80, .802), (1.90, .778), (1.95, .764), (1.985, .751), (2.005, .744))
BELT_X = Curve((-2.0821, .7105), (-2.0795, .716), (-2.074, .7205), (-2.064, .7225), (-2.00, .7225), (-1.90, .7235), (-1.80, .727), (-1.52, .739), (-1.30, .749), (-1.03, .760), (-.60, .768), (-.20, .771), (.20, .768), (.45, .766), (.66, .763), (.76, .760), (.84, .752), (.92, .744), (1.00, .7385), (1.10, .7345), (1.30, .7305), (1.50, .7245), (1.70, .7155), (1.80, .708), (1.90, .701), (1.96, .697), (1.985, .690), (1.998, .672), (2.005, .642))
RAIL = Curve((-2.087, .854), (-2.05, .880), (-2.00, .911), (-1.90, .955), (-1.80, .991), (-1.70, 1.027), (-1.60, 1.069), (-1.50, 1.129), (-1.40, 1.186), (-1.30, 1.237), (-1.20, 1.283), (-1.10, 1.319), (-1.00, 1.340), (-.90, 1.351), (-.80, 1.358), (-.60, 1.364), (-.40, 1.365), (-.20, 1.363), (0, 1.358), (.10, 1.352), (.20, 1.345), (.34, 1.335), (.80, 1.335))
RAIL_X = Curve((-2.0821, .697), (-2.0795, .7025), (-2.074, .707), (-2.064, .709), (-2.00, .7085), (-1.90, .7075), (-1.80, .7025), (-1.70, .692), (-1.60, .678), (-1.50, .658), (-1.40, .640), (-1.30, .623), (-1.20, .607), (-1.10, .597), (-1.00, .595), (-.90, .594), (-.80, .591), (-.60, .584), (-.40, .575), (-.20, .572), (0, .573), (.10, .576), (.20, .580), (.80, .588))
EDGE = Curve((-2.087, .880), (-2.068, .894), (-2.05, .911), (-2.00, .943), (-1.90, .997), (-1.80, 1.049), (-1.65, 1.119), (-1.50, 1.190), (-1.35, 1.262), (-1.20, 1.331), (-1.10, 1.350), (-1.00, 1.363), (-.90, 1.370), (-.60, 1.381), (-.40, 1.382), (-.20, 1.380), (0, 1.374), (.20, 1.361), (.34, 1.350), (.80, 1.350))
EDGE_X = Curve((-2.0821, .6855), (-2.0795, .691), (-2.074, .6955), (-2.064, .6975), (-2.013, .697), (-1.905, .686), (-1.80, .672), (-1.65, .649), (-1.50, .628), (-1.35, .604), (-1.20, .581), (-1.10, .577), (-1.00, .581), (-.90, .581), (-.60, .570), (-.40, .561), (-.20, .558), (0, .559), (.20, .567), (.80, .575))
LEAN_F = Curve((.36, .090), (.50, .066), (.582, .042), (.64, .032), (.683, .024), (.72, .018), (.746, .010), (.757, .003), (.766, 0), (.90, 0))
LEAN_B = Curve((.40, .050), (.55, .030), (.61, .018), (.68, .009), (.76, .002), (.80, 0), (.84, 0), (.865, .003), (.880, .009), (.890, .015), (.899, .020), (1.40, .020))


def forward(s):
    return smooth(1.45, FRONT, s)


def aft(s):
    return smooth(-1.80, REAR, s)


@lru_cache(None)
def true(s):
    """Where the flank of a station lies along the car: both ends bend towards the middle."""
    lo, hi = -2.2, 2.2
    for _ in range(40):
        y = (lo + hi) / 2
        x = WIDTH(y)
        if y + forward(s) * BOW_F * x * x - aft(s) * BOW_B * x * x < s:
            lo = y
        else:
            hi = y
    return lo


def slope(s):
    """Where a station meets the hatch, whose sharp edge leans forward."""
    return s + .020 * smooth(REAR + .20, REAR, s)


def wall(s):
    return WIDTH(true(s))


def w(inward, nose=0.0):
    return lambda s: wall(s) - inward - nose * smooth(1.60, FRONT, s)


def wing(s):
    """0 beside the cabin, 1 along the bonnet, where the shoulder rolls over into the top."""
    return smooth(.80, 1.00, s)


def belt_x(s):
    return min(BELT_X(true(s)), wall(s) - .001)


def height(curve):
    """Along the hatch a line keeps the height measured at its sharp edge, which leans forward at the tail."""
    return lambda s: curve(slope(s) if s < -1.2 else true(s))


def mixed(cabin_, bonnet):
    return lambda s: cabin_(s) * (1 - wing(s)) + bonnet(true(s), s) * wing(s)


rail_z = mixed(height(RAIL), lambda y, s: BELT(y) + .022)
rail_x = mixed(lambda s: RAIL_X(true(s)), lambda y, s: belt_x(s) - .030)
edge_z = mixed(height(EDGE), lambda y, s: BELT(y) + .060)
edge_x = mixed(lambda s: EDGE_X(true(s)), lambda y, s: belt_x(s) - .110)


def bulge(t, d):
    """A point of the round flank above the crease: at the share t of the way up to the shoulder, and d of the way in."""
    return Line(lambda s: CREASE(true(s)) * (1 - t) + BELT(true(s)) * t, lambda s: wall(s) * (1 - d) + belt_x(s) * d, 2)


def halfway(t):
    return Line(lambda s: BELT(true(s)) * (1 - t) + rail_z(s) * t, lambda s: belt_x(s) * (1 - t) + rail_x(s) * t + .003, 2)


low = lambda s: BOTTOM(true(s))
step = lambda d: lambda s: CREASE(true(s)) + d
LINES = [Line(low, w(.047, .030), 1), Line(lambda s: low(s) + .012, w(.039, .026), 1, fine=True), Line(lambda s: max(low(s) + .040, .355), w(.030, .020), 2), Line(lambda s: max(low(s) + .080, .430), w(.0150, .010), 2),
         Line(lambda s: max(low(s) + .13, .520), w(.0060), 2), Line(lambda s: max(low(s) + .19, .620), w(.0035), 2), Line(step(-.0045), w(.0035), 1, True, fine=True), Line(step(0), w(0), 1, True), bulge(.22, .045), bulge(.45, .24), bulge(.72, .62),
         Line(lambda s: BELT(true(s)), belt_x, 2), halfway(.5), Line(rail_z, rail_x, 2), Line(edge_z, edge_x, 1), Line(lambda s: edge_z(s) + .15, lambda s: edge_x(s) - .10, 1)]


class Screen(Windscreen):
    """The pillar keeps its straight edge, but only close to the screen: further down lies the door, which knows nothing of it."""

    def flank(self, x, y):
        straight, (_, _, zh, _, _), (_, _, zf, _, _) = super().flank(x, y), *self.lines[:2]
        if straight is x:
            return x
        z0 = zh + (zf - zh) * min(max((y - self.head) / (self.foot - self.head), 0), 1)
        return lambda z: x(z) + (straight(z) - x(z)) * smooth(z0 - .17, z0 - .04, z)


GLASS_AT = Screen((.564, .235, 1.350, .100, .018), (.732, .745, .966, .142, .015), (.709, .979, 0), ((.745, .972), (.584, 1.354)), .036, (.022, .022), reach=1.05)


def top(x, s):
    a = min(abs(x), .80)
    if s > .82:
        y = s - forward(s) * BOW_F * .45
        k = smooth(2.005, 1.88, y)
        r = RAISED(y)
        return JOINT(y) + k * (.036 * (.469 - a * a) + .0065 * smooth(r + .006, r - .006, a) * smooth(1.915, 1.79, y))
    y = slope(s)
    crown = float(np.interp(y, [-2.07, -1.90, -1.80, -1.50, -1.20, -1.00, 0, .335, .80], [.013, .015, .020, .035, .058, .060, .060, .057, .040]))
    return CENTRE(y) - crown * a * a


def corner(s):
    bonnet = smooth(.90, 1.10, s) * (1 - .6 * smooth(1.80, FRONT, s))
    roof = smooth(.45, .10, s) * smooth(-1.20, -1.00, s)
    return .020 + .026 * bonnet + .008 * roof, .014 + .012 * bonnet


def warp(x, y, z):
    f, b = forward(y), aft(y)
    return x, y - f * BOW_F * x * x - smooth(1.80, FRONT, y) * LEAN_F(z) + b * BOW_B * x * x + smooth(REAR + .20, REAR, y) * LEAN_B(z), z


def across(s):
    """Columns of the top, two of them close to the edge of the bonnet's raised middle."""
    base = [0, .06, .13, .16, .185, .21, .29, .39, .50, .62, .75, .88, 1]
    if s < 1.0:
        return base
    x = COACH.flank(s)
    half = x(COACH.edge(s, x)) - corner(s)[0]
    r = min(max(1 - RAISED(true(s)) / half, .10), .60)
    return [0, r * .33, r * .66, r - .012, r - .001, r + .012, r + .08, r + .18, .46, .60, .74, .87, 1]


arc = np.sin(np.linspace(0, math.pi / 2, 12))
STATIONS = sorted([*(REAR + .100 * (1 - arc)), *np.linspace(-1.96, -1.24, 17), *np.linspace(-1.20, -1.04, 7), *np.linspace(-.97, .10, 11), *np.linspace(.15, 1.00, 24), *np.linspace(1.05, 1.80, 13), *(FRONT - .190 * (1 - np.sin(np.linspace(0, math.pi / 2, 20)))), 2.0005, 2.0040])
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .006, .008, screen=GLASS_AT)
COACH.valley = "flat"
COACH.cols = {None: 8, "far": 0, "tiny": 0}

ARCH_F = smooth_line([(.972, .235), (.980, .313), (.977, .380), (.982, .437), (.998, .495), (1.027, .545), (1.065, .599), (1.113, .645), (1.181, .678), (1.260, .693), (1.330, .698), (1.394, .695), (1.452, .680), (1.509, .655), (1.553, .612), (1.590, .560), (1.625, .490), (1.655, .420), (1.690, .335), (1.700, .235)], 2)
ARCH_B = smooth_line([(-.928, .235), (-.931, .373), (-.947, .412), (-.978, .474), (-1.015, .530), (-1.052, .575), (-1.100, .615), (-1.160, .649), (-1.232, .672), (-1.303, .675), (-1.386, .663), (-1.445, .640), (-1.503, .603), (-1.545, .560), (-1.580, .500), (-1.600, .440), (-1.610, .373), (-1.612, .235)], 2)
BACKLIGHT = mirror_x([(0, 1.349, .5), (.25, 1.345, .3), (.488, 1.329, .030), (.580, 1.020, .030), (.25, 1.0265, .3), (0, 1.028, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [], GLASS_AT.outline(), BACKLIGHT, (-1.80, .72, .285, (-.905, .74)), .46, None, (.016, .036, .034), (None, None), .012, .030, lips=(None, None), rubber=(TIRE, TIRE))


# --- Openings and frames ---------------------------------------------------------------------

# Outer edges of the bright window frames, and how wide each of their sides is, from every corner to the next.
FRAMES = [([(.665, .952), (.203, 1.338), (-.268, 1.353), (-.202, .947)], (.026, .026, .028, .013)),
          ([(-.2615, .942), (-.303, 1.354), (-.922, 1.338), (-1.014, .947)], (.026, .026, .026, .013)),
          ([(-1.029, .946), (-.938, 1.332), (-1.057, 1.316), (-1.21, 1.262), (-1.36, 1.195), (-1.600, 1.046), (-1.580, 1.012), (-1.530, .968), (-1.510, .954), (-1.460, .944)], (.021, .010, .010, .010, .010, .013, .013, .013, .013, .013))]
FRONT_DOOR = [(.667, .956), (.708, .917), (.745, .880), (.768, .835), (.774, .763), (.776, .634), (.777, .490), (.778, .356)]
MIDDLE = [(-.219, .944), (-.230, .853), (-.233, .778), (-.235, .665), (-.230, .520), (-.219, .416), (-.212, .366)]
REAR_DOOR = [(-.998, .944), (-1.028, .880), (-1.050, .820), (-1.062, .784), (-1.068, .720), (-1.067, .668), (-1.045, .635), (-1.013, .601), (-.980, .548), (-.936, .455), (-.905, .399), (-.892, .373)]
# Drawing boards: at right angles to the rear window (x, distance above its lower edge), over the ridge of the tail (x, y + z) and over the front edge of the bonnet (x, z - y).
SLOPE = Vector((0, .641, .320)).normalized()
HATCH = Frame((0, -1.841, 1.015), (1, 0, 0), (0, SLOPE.z, -SLOPE.y), SLOPE)
RIDGE = Frame((0, -2, 2), (1, 0, 0), (0, 1, -1), (0, .5, .5))
LIP = Frame((0, 2, 2), (1, 0, 0), (0, -1, -1), (0, -.5, .5))
# The band of grille and lamps ends beside the indicators at a slanted edge: its place along the car, by the height.
EDGE_Y = Curve((.560, 1.8985), (.585, 1.909), (.61, 1.920), (.64, 1.933), (.67, 1.945), (.70, 1.957), (.72, 1.966), (.745, 1.979), (.7545, 1.9835))
BAND = .5755, .7545
TAIL_Y = lambda z: -2.024 - .012 * (z - .615) / .142
LAMP_B = .3725, .615, .757


def inset(outer, wide, more=0.0, share=1.0):
    """An outline with every side moved in by its own width (or a share of it, and a little more)."""
    pts, n, sides_, out = [Vector(p) for p in outer], len(outer), [], []
    k = 1 if badges.turning(outer) > 0 else -1
    for i in range(n):
        t = (pts[(i + 1) % n] - pts[i]).normalized()
        sides_.append((pts[i] + Vector((-t.y, t.x)) * k * (wide[i] * share + more), t))
    for i in range(n):
        (p, t), (q, u) = sides_[i - 1], sides_[i]
        c = t.cross(u)
        out.append(q if abs(c) < .01 else p + t * ((q - p).cross(u) / c))
    return out


GLAZED = [[tuple(p) for p in inset(f, w_, .006)] for f, w_ in FRAMES]


def rear_window(d):
    """The outer edge of the rear window's bright frame on the board HATCH, moved in by d."""
    pts = [(0, .729), (.25, .726), (.494, .716), (.588, 0), (.25, .001), (0, .001), (-.25, .001), (-.588, 0), (-.494, .716), (-.25, .726)]
    return rounded([(*p, max(.024 - d, .006) if i in (2, 3, 7, 8) else .3) for i, p in enumerate(inset(pts, [0] * 10, d))], .02, 4)


def bezel(skin, outer, wide, profile, material, step=.10):
    """A frame around a side window with mitred corners. profile: (share of its width, a little further in, how far out)."""
    rings, rows, n = [inset(outer, wide, m, s) for s, m, _ in profile], [], len(outer)
    for i in range(n):
        k = max(1, math.ceil((Vector(outer[(i + 1) % n]) - Vector(outer[i])).length / step))
        for j in range(k):
            row = []
            for r, (_, _, d) in zip(rings, profile):
                h = SIDE_R.shoot(skin, r[i].lerp(r[(i + 1) % n], j / k))
                row.append(h[0] + h[1] * d)
            rows.append(row)
    o = sheet(rows + rows[:1], material, SIDE_R.d)
    finish(o, 30)
    return o


def web(skin, frame, a, b, profile, material, n=6):
    """A strip between two lines. profile: (share of the way from a to b, how far out)."""
    rows = []
    for i in range(n + 1):
        p, q = (Vector(ln[0]).lerp(Vector(ln[1]), i / n) for ln in (a, b))
        row = []
        for s, d in profile:
            h = frame.shoot(skin, p.lerp(q, s))
            row.append(h[0] + h[1] * d)
        rows.append(row)
    o = sheet(rows, material, frame.d)
    finish(o, 30)
    return o


def bays(skin):
    """What is cut out of both ends: the band of grille and lamps out of the nose, and a bed for the lamps out of the tail."""
    z0, z1 = BAND
    out = [prism([(2.3, z0), *[(EDGE_Y(z), z) for z in np.linspace(z0, z1, 9)], (2.3, z1)], "x", -1.2, 1.2, TRIM),
           prism([(2.3, z0 + .0004), (1.915, z0 + .0004), (1.915, z1 - .0004), (2.3, z1 - .0004)], "x", -.647, .647, TRIM)]
    for s in SIDES:
        out.append(prism([(s * x, y) for x, y in ((.386, -2.3), (.95, -2.3), (.95, -2.046), (.735, -2.046), (.700, -2.056), (.386, -2.066))], "z", .628, .744, TRIM))
    return out


def shell(parts, panes, bays=bays, even=False):
    """As `Family.shell`, but the foot of the screen lies lower than the bonnet before it: rays from the front would lay its rubber and glass on the bonnet.
    Hollows for the fingers are cut out of the doors, and what `bays` returns out of both ends. even: the paint ends in a straight line above the bumpers,
    which this car's own hide (without it, corners of single faces hang down into the gap)."""
    hull = COACH.hull()
    skin, screen = Skin(hull), behind(hull, lambda x: GLASS_AT.y(1, x) + .015)
    front, rear = rounded(GLASS_AT.outline(.022), .026), rear_window(.0165)
    cuts = [CAR.space()] + tub(ARCH_F, CAR.inner) + tub(ARCH_B, CAR.inner)
    for line in GLAZED:
        cuts += hole(rounded(line, .008, 3))
    cuts += [pocket(screen, FROM_FRONT, front, .20, TRIM, .09), pocket(skin, HATCH, rear, .16, TRIM, .09)]
    cuts += bays(skin)
    for line in cups():
        cuts += both([pocket(skin, SIDE_R, line, .020, PAINT, .03, draft=.007, lift=.002)])
    # A hollow for a finger behind the flap over the filler.
    cuts.append(pocket(skin, SIDE_R, rounded([(-1.7025, .674, .003), (-1.7025, .710, .003), (-1.7195, .710, .013), (-1.7195, .674, .013)], .01, 4), .008, PAINT, .03, draft=.006, lift=.002))
    if even:
        bm = bmesh.new()
        bm.from_mesh(hull.data)
        flank = lambda c, n: -2.02 < c.y < -1.49 and abs(n.x) > .8      # it bulges a little through the inner edge of the rear bumper
        for z_, near in ((.572, lambda c, n: not -1.49 < c.y < 1.56), (.600, flank)):
            ends = [f for f in bm.faces if near(f.calc_center_median(), f.normal)]
            bmesh.ops.bisect_plane(bm, geom=ends + list({e for f in ends for e in f.edges} | {v for f in ends for v in f.verts}), plane_co=(0, 0, z_), plane_no=(0, 0, 1), dist=1e-5)
        bm.to_mesh(hull.data)
        bm.free()
    blacken(hull, lambda c, n, z: (c.z < .572 or c.z < .62 and n.z < -.4 or c.z < .600 and flank(c, n) if even else z < .572) and not -1.49 < c.y < 1.56, TIRE)
    carve(hull, cuts, CAR.sill, under=-.9)
    parts.append(hull)
    right = []
    for (outer, wide), line in zip(FRAMES, GLAZED):
        panes += both([patch("pane", skin, SIDE_R, inset(outer, wide, .002), GLASS, -.008, .13)])
        right.append(bezel(skin, outer, wide, ((0, 0, -.002), (.08, 0, .0052), (.18, 0, .0066), (.46, 0, .0066), (.56, 0, .0040), (.94, 0, .0036), (1, 0, -.001)), RIM))
        right.append(bezel(skin, outer, wide, ((1, -.002, .0012), (1, .0085, .0012), (1, .0085, -.0075)), TIRE))
    panes += [patch("pane", screen, FROM_FRONT, [p + (p - Vector((0, 1.15))).normalized() * .006 for p in front], GLASS, -.008, .12), patch("pane", skin, HATCH, rear_window(.0125), GLASS, -.008, .12)]
    line = lambda d, r: rounded(GLASS_AT.outline(d), r)
    parts += [ribbon(screen, FROM_FRONT, line(.0165, .030), .033, TIRE, .0014, True, .035, .001), ribbon(screen, FROM_FRONT, line(.0095, .034), .019, RIM, .0040, True, .035, .0032)]
    parts += [ribbon(skin, HATCH, rear_window(.0095), .0245, TIRE, .0014, True, .035, .001), ribbon(skin, HATCH, rear_window(.0080), .0145, RIM, .0040, True, .035, .0032)]
    parts += both(right)
    return skin, screen


def gutter(skin):
    """The bright rail above the doors, with a dark groove below it, down to the rear corner of the last window."""
    out = Vector((.916, 0, .400))
    up = Vector((-.400, 0, .916))
    ys = [.212, .19, .10, 0, -.20, -.45, -.70, -.85, -.95, -1.03, -1.10, -1.17, -1.25, -1.35, -1.45, -1.54, -1.603]
    rows, dark = [], []
    for i, y in enumerate(ys):
        p = Vector((RAIL_X(y), y, RAIL(y)))
        k = .35 if i in (0, len(ys) - 1) else 1
        rows.append([p + out * d * (1 if d < 0 else k) + up * h * k for d, h in ((-.005, -.0070), (.0065, -.0060), (.0095, -.0030), (.0095, .0030), (.0065, .0055), (-.005, .0075))])
        dark.append([p + out * d + up * h for d, h in ((.0016, -.0060), (.0012, -.0165))])
    o = sheet(rows, RIM, -out)
    finish(o, 35)
    return [o, sheet(dark, TIRE, -out)]


def bar(skin, y0, y1, z, height, thick, material, ends=(1, 1), step=.16):
    """A closed strip along the flank; ends: how much of its section is left at either end."""
    n = max(1, math.ceil(abs(y1 - y0) / step))
    h = height / 2
    prof = [(-h, -.003), (-h, thick * .65), (-h * .7, thick), (h * .7, thick), (h, thick * .65), (h, -.003)]
    vs, m = [], len(prof)
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        p, k = SIDE_R.shoot(skin, (y, z))[0], ends[0] + (ends[1] - ends[0]) * i / n
        vs += [p + Vector((d * (k if d > 0 else 1), 0, v * k)) for v, d in prof]
    return solid(make("bar", vs, [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n) for k in range(m)] + [list(range(m)), list(range(n * m, (n + 1) * m))], material))


HANDLES = (.007, .878, (-.151, .812)), (-.840, .887, None)


def handle(skin, y, z, lock_):
    """A chrome flap that slants outwards, over a hollow for the fingers in the colour of the car. y: its front end, z: its upper edge."""
    long, prof = .160, [(-.004, 0), (.0095, -.0005), (.0120, -.0025), (.0225, -.0290), (.0220, -.0350), (.0195, -.0385), (.0165, -.0350), (.0040, -.0120)]
    a, b = (SIDE_R.shoot(skin, (v, z - .02))[0] for v in (y, y - long))
    a.z = b.z = z
    m, vs = len(prof), []
    for t, k in ((0, .90), (.02, 1), (.98, 1), (1, .90)):
        vs += [a.lerp(b, t) + Vector((d * k, 0, -.018 + (v + .018) * k)) for d, v in prof]
    flap_ = solid(make("flap", vs, [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(3) for k in range(m)] + [list(range(m)), list(range(3 * m, 4 * m))], CHROME))
    finish(flap_, 28)
    p, q, nor = Vector((.0120, 0, -.0025)), Vector((.0225, 0, -.0290)), Vector((.93, 0, .37)) * .0005
    lines_ = [sheet([[a.lerp(b, t) + p.lerp(q, s + w_) + nor for w_ in (-.045, .045)] for t in (.10, .90)], TRIM, SIDE_R.d) for s in (.34, .66)]
    out = [flap_] + badges.marked(2)(lambda: lines_)()
    if lock_:
        out.append(lock(skin, *lock_, .012))
    return out


def cups():
    """Outlines of the hollows for the fingers below the handles."""
    return [rounded([(y - .044, z - .010, .004), (y - .044, z - .079, .020), (y - .128, z - .079, .020), (y - .128, z - .010, .004)], .02, 4) for y, z, _ in HANDLES]


def sides(skin):
    out = gutter(skin)
    out += [laid(skin, SIDE_R, smooth_line(p, 5), .0048, TIRE) for p in (FRONT_DOOR, MIDDLE, REAR_DOOR, [(.778, .356), (.40, .360), (0, .363), (-.50, .368), (-.892, .373)])]
    # Between the frames of the doors stands a satin plate, with a thin black line on either side; before the last window there is only a narrow groove.
    out.append(web(skin, SIDE_R, ((-.198, .940), (-.264, 1.354)), ((-.2655, .938), (-.307, 1.356)), ((0, .0018), (1, .0018)), TIRE, 14))
    out.append(web(skin, SIDE_R, ((-.2095, .957), (-.279, 1.350)), ((-.2575, .955), (-.299, 1.351)), ((0, .0010), (.05, .0050), (.95, .0050), (1, .0010)), STEEL, 10))
    out.append(web(skin, SIDE_R, ((-1.010, .944), (-.918, 1.340)), ((-1.033, .943), (-.942, 1.332)), ((0, .0018), (1, .0018)), TIRE, 14))
    for y, z, lock_ in HANDLES:
        out += handle(skin, y, z, lock_)
    return out


def mouldings(skin):
    """The rubber strip with its bright upper edge, in three pieces, and the pointed bright end on the front wing."""
    out = []
    for y0, y1 in ((.990, .7795), (.7725, -.2300), (-.2370, -.9960)):
        out += [bar(skin, y0, y1, .5835, .0290, .0125, TIRE), bar(skin, y0, y1, .5985, .0080, .0150, RIM)]
    out.append(bar(skin, .9915, 1.044, .5865, .0320, .0150, RIM, (1, .25), .03))
    return out


def spin_corner(skin, z, x0, y1, ahead, n=9):
    """Points of the skin at one height, from x0 on the nose (ahead = 1) or the tail (-1) round the corner to y1 on the flank, at even distances, with the way out there."""
    c, line = Vector((.52, ahead * 1.80, z)), []
    for x in np.linspace(min(x0, .52) - .02, .52, max(2, math.ceil((.54 - min(x0, .52)) / .06)), endpoint=False):
        h = skin.hit(Vector((x, ahead * 3, z)), Vector((0, -ahead, 0)))
        if h:
            line.append(h[:2])
    for a in np.linspace(0, math.pi / 2, 90):
        e = Vector((math.sin(a), ahead * math.cos(a), 0))
        h = skin.hit(c + e, -e)
        if h:
            line.append(h[:2])
    for y in np.arange(1.78, y1 * ahead - .021, -.02):
        h = skin.hit(Vector((2, ahead * y, z)), Vector((-1, 0, 0)))
        if h:
            line.append(h[:2])
    keep, y1 = [], y1 * ahead
    for (p, pn), (q, qn) in zip(line, line[1:]):
        if p.x < x0 <= q.x and not keep:
            t = (x0 - p.x) / (q.x - p.x)
            keep.append((p.lerp(q, t), pn.lerp(qn, t)))
        if keep:
            if q.y * ahead <= y1:
                t = (p.y * ahead - y1) / max((p.y - q.y) * ahead, 1e-9)
                keep.append((p.lerp(q, t), pn.lerp(qn, t)))
                break
            keep.append((q, qn))
    at_ = np.cumsum([0] + [(q[0] - p[0]).length for p, q in zip(keep, keep[1:])])
    out = []
    for u in np.linspace(0, at_[-1], n):
        i = min(int(np.searchsorted(at_, u, "right")) - 1, len(keep) - 2)
        t = (u - at_[i]) / max(at_[i + 1] - at_[i], 1e-9)
        out.append((keep[i][0].lerp(keep[i + 1][0], t), keep[i][1].lerp(keep[i + 1][1], t).normalized()))
    return out


class Lens:
    """The glass of a lamp that turns around a corner of the car, laid out by the length along the skin: (share of the way round, share of the height, how far out)."""

    def __init__(self, skin, z0, z1, x0, y1, ahead, n=33):
        self.z0, self.high, self.ahead, self.n, self.rows = z0, z1 - z0, ahead, n, {}
        self.row = lambda z: spin_corner(skin, z, x0(z) if callable(x0) else x0, y1(z) if callable(y1) else y1, ahead, n)

    def line(self, t):
        t = round(t, 4)
        if t not in self.rows:
            row = self.row(self.z0 + self.high * t)
            self.rows[t] = row, sum((q[0] - p[0]).length for p, q in zip(row, row[1:]))
        return self.rows[t]

    def __call__(self, s, t, d=0.0):
        row, _ = self.line(t)
        i = min(int(s * (self.n - 1)), self.n - 2)
        k = s * (self.n - 1) - i
        return row[i][0].lerp(row[i + 1][0], k) + row[i][1].lerp(row[i + 1][1], k).normalized() * d

    def outline(self, r, n=4, step=.03):
        """The edge of the glass with round corners, as shares."""
        long = self.line(.5)[1]
        return [Vector((p.x / long, p.y / self.high)) for p in resample(rounded([(0, 0), (long, 0), (long, self.high), (0, self.high)], r, n), step)]

    def band(self, outline, steps, material):
        """A frame along the edge. steps: (how far inside, how far out)."""
        rows = []
        for p in outline:
            row = []
            for m, d in steps:
                k, j = 1 - 2 * m / self.line(p.y)[1], 1 - 2 * m / self.high
                row.append(self(.5 + (p.x - .5) * k, .5 + (p.y - .5) * j, d))
            rows.append(row)
        o = sheet(rows + rows[:1], material, (0, -self.ahead, 0))
        if sum((p.normal.x * .5 + p.normal.y * self.ahead) * p.area for p in o.data.polygons) < 0:
            o.data.flip_normals()
        finish(o, 35)
        return o

    def field(self, s0, s1, t0, t1, material, cols, rows, height):
        """A piece of the glass; height(i, k): how far out the point in the column i and the row k lies."""
        ss, ts = (np.linspace(a, b, n) if isinstance(n, int) else [a + (b - a) * v for v in n] for a, b, n in ((s0, s1, cols), (t0, t1, rows)))
        o = sheet([[self(s, t, height(i, k)) for k, t in enumerate(ts)] for i, s in enumerate(ss)], material, (0, -self.ahead, 0))
        return o


# --- Bonnet, screen and roof -----------------------------------------------------------------

def gap(skin, line, width=.0055, frame=FROM_TOP, step=.02):
    """A joint across rounded metal: a little proud and in short steps, or it sinks into the facets."""
    return laid(skin, frame, line, width, TIRE, .0016, step=step)


def lid(skin, screen):
    """The bonnet with its joint, the two slots for fresh air behind it, and the wipers."""
    side = [(.693, .200), (.6935, .170), (.692, .121), (.689, .029), (.685, -.079), (.684, -.187), (.683, -.402), (.683, -.620), (.671, -.849), (.664, -.969), (.655, -1.094), (.650, -1.157), (.647, -1.207), (.6455, -1.234)]
    out = both([gap(skin, smooth_line(side, 5), .0058, LIP, .02)])
    rear_ = [(0, .9765), (.044, .976), (.19, .974), (.33, .969), (.48, .958), (.546, .950), (.623, .954), (.672, .974), (.691, .996)]
    out += both([gap(skin, smooth_line(rear_, 4), .0055)])
    slot = [(.192, .891), (.478, .866), (.478, .951), (.192, .967)]
    lines_ = [laid(skin, FROM_TOP, [Vector(slot[0]).lerp(Vector(slot[3]), t), Vector(slot[1]).lerp(Vector(slot[2]), t)], .0060, TRIM, .0018, step=.05, crown=.0030) for t in (.14, .32, .50, .68, .86)]
    out += both([patch("slot", skin, FROM_TOP, slot, TIRE, .0012, .05)] + badges.marked(2)(lambda: lines_)())
    # Both wipers lie towards the right of the car.
    for how in (((0, .921), .43, (.655, 1.019), (.165, 1.043)), ((-.516, .885), -.080, (.135, 1.040), (-.305, 1.045))):
        out += swab(skin, screen, *how)
    return out


def swab(skin, screen, foot, joint, a, b):
    """A wiper that lies at the foot of the screen from a to b, on an arm that is broad at its foot and meets the blade at x = joint."""
    q, a, b = on(screen, FROM_FRONT), Vector(a), Vector(b)
    at_, nor, _ = FROM_TOP.shoot(skin, foot)
    out = [turned([(-.004, .0150), (.022, .0145), (.027, .0120), (.029, 0)], 12, TIRE, at_, (0, -.10, 1))]
    m = a.lerp(b, (a.x - joint) / (a.x - b.x))
    start, end = at_ + Vector((0, -.004, .021)), q(m.x, m.y + .002, .024)
    rows = []
    for t, wide, thick in ((0, .0120, .009), (.14, .0120, .009), (.32, .0075, .007), (.44, .0045, .005), (1, .0032, .004)):
        c, back = start.lerp(end, t) + Vector((0, .010 * math.sin(math.pi * t), .010 * math.sin(math.pi * t))), Vector((0, -.62, .78))
        rows.append([c + back * u * wide + Vector((0, .78, .62)) * v * thick for u, v in ((-1, -.6), (-1, .6), (-.6, 1), (.6, 1), (1, .6), (1, -.6))])
    out.append(sheet(rows, TIRE, (0, -.78, -.62)))
    blade = [a.lerp(b, t) for t in np.linspace(0, 1, 7)]
    return out + [tube([q(p.x, p.y, .007) for p in blade], .0042, TIRE, 5), tube([q(p.x, p.y + .003, .016) for p in blade[1:6]], .0050, TIRE, 5)]


def aerial(skin):
    """On the front edge of the roof."""
    at_, _, _ = FROM_TOP.shoot(skin, (0, .272))
    lean = Vector((0, -.70, .714))
    return [turned([(-.004, .0150), (.004, .0145), (.013, .0095), (.020, .0055), (.022, 0)], 12, CHROME, at_, (0, -.15, 1)), tube([at_ + lean * .012, at_ + lean * .74], .0017, RIM, 4), turned([(-.004, .0030), (.004, .0030), (.005, 0)], 6, RIM, at_ + lean * .74, lean)]


def mirror():
    """The chrome mirror on the driver's door: a flat box whose upper edge is longer than its lower one, on a foot that runs along the door."""
    back, front = [(-.792, .944), (-.791, 1.026), (-.934, 1.027), (-.922, .938)], [(-.806, .960), (-.803, 1.016), (-.913, 1.014), (-.880, .954)]
    rows = []
    for line, y, r in ((back, .4325, .012), (back, .4640, .012), (front, .4975, .010)):
        rows.append([Vector((p.x, y - .10 * (p.x + .862), p.y)) for p in rounded(line, r, 3)])
    n = len(rows[0])
    o = solid(make("mirror", [v for r in rows for v in r], [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(2) for k in range(n)] + [list(range(n)), list(range(2 * n, 3 * n))], CHROME))
    glass_ = make("glass", [Vector((p.x, .4310 - .10 * (p.x + .862), p.y)) for p in rounded([(-.798, .950), (-.797, 1.020), (-.927, 1.021), (-.916, .945)], .010, 3)], [list(range(16))], REFLECTOR)
    if glass_.data.polygons[0].normal.y > 0:
        glass_.data.flip_normals()
    # In the simplified version the housing may collapse, and only the back of the glass was left: a plain core stays.
    core = box((-.860, .455, .983), (.110, .035, .066), REFLECTOR)
    foot = [Vector(p) for p in ((-.768, .592, .906), (-.779, .574, .908), (-.791, .535, .913), (-.799, .495, .921), (-.805, .472, .932), (-.812, .462, .952))]
    arm = tube(smooth_line(foot, 3), .0085, CHROME, 8)
    return [o, glass_, core, arm, box((-.768, .588, .905), (.016, .040, .026), CHROME, .006, 2)]


# --- Nose ------------------------------------------------------------------------------------

LAMP_F, BULB = (.3275, .6385, .5815, .7500), Vector((.4825, .668))
ROOF_LINE = Curve((.3275, .598), (.400, .609), (.478, .632), (.560, .610), (.6385, .596))   # below it the glass is smooth
BARS = [.737 - .0163 * k for k in range(10)]
PLAQUE = .683


def reflector(at, edge, bulb, size):
    """The deep bowl behind a lamp's glass, which mirrors by day and shines at night. edge: the inner edge of the border, size: how far from the bulb the bowl comes back to the glass."""
    angles = sorted({round(math.atan2(p.y - bulb.y, p.x - bulb.x), 5) for p in edge} | {round(math.pi * (k / 20 - 1), 5) for k in range(40)})

    def bowl(x, z):
        return min(-.056 + .046 * (((x - bulb.x) / size[0]) ** 2 + ((z - bulb.y) / size[1]) ** 2), -.012)

    def ring_(depth, share=1.0, less=0.0):
        row = []
        for a in angles:
            e, best = Vector((math.cos(a), math.sin(a))), []
            for p, q in zip(edge, edge[1:] + edge[:1]):
                p, q = p - bulb, q - bulb
                k = e.cross(q - p)
                if abs(k) > 1e-12 and p.cross(q - p) / k > 0 and -1e-5 <= p.cross(e) / k <= 1 + 1e-5:
                    best.append(p.cross(q - p) / k)
            p = bulb + e * (min(best) * share - less)
            row.append(at(p.x, p.y, depth(p.x, p.y)))
        return row + row[:1]
    wall = sheet([ring_(lambda x, z: -.0010), ring_(lambda x, z: min(-.0080, bowl(x, z) / 2), 1, .0016), ring_(bowl, 1, .0026)], LAMP, (0, -1, 0))
    dish = sheet([ring_(bowl, r, .0026 * r) for r in (1, .94, .87, .79, .70, .60, .48, .35, .20, .05)], LAMP, (0, -1, 0))
    # The floor of the bowl is the darker band that one sees below.
    wall.data.materials.append(mat(STEEL))
    for p in wall.data.polygons:
        if p.normal.z > .6:
            p.material_index = len(wall.data.materials) - 1
    finish(wall, 30)
    finish(dish, 80)
    return [wall, dish, turned([(-.006, .0100), (.014, .0095), (.019, .0066), (.0210, 0)], 12, LAMP, at(bulb.x, bulb.y, -.0550), (0, 1, 0))]


def hair(at, points, width):
    """A line of the pressed glass."""
    grid = []
    for i, p in enumerate(points):
        a, b = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        n = Vector((a[1] - b[1], b[0] - a[0])).normalized() * width / 2
        grid.append([at(p[0] - n.x, p[1] - n.y, -.0014), at(p[0] + n.x, p[1] + n.y, -.0014)])
    return badges.marked(2)(sheet)(grid, PRESSED, (0, -1, 0))


def headlamp(at):
    """A pale border, a deep bowl, and in front of it only a few lines of the pressed glass."""
    x0, x1, z0, z1 = LAMP_F
    frame, edge = (rounded([(x0 + m, z0 + m), (x1 - m, z0 + m), (x1 - m, z1 - m), (x0 + m, z1 - m)], r, 3) for m, r in ((0, .012), (.0085, .007)))
    rows = [[at(*a, -.022), at(*a, -.0010), at(*a.lerp(b, .25), .0014), at(*a.lerp(b, .80), .0012), at(*b, -.0010)] for a, b in zip(frame, edge)]
    border = badges.marked(1)(sheet)(rows + rows[:1], PRESSED, (0, -1, 0))
    finish(border, 30)
    out = [border] + reflector(at, edge, BULB, (.115, .092))
    a, b, top_ = x0 + .0085, x1 - .0085, z1 - .0085
    for x in np.arange(a + .006, b - .002, .0076):
        out.append(hair(at, [(x, .673), (x, top_)], .0014))
    for x in np.arange(a + .004, b - .002, .0112):
        lean = .010 * smooth(.40, .56, x) - .004
        out.append(hair(at, [(x - lean, ROOF_LINE(x)), (x + lean * .3, .672)], .0010))
    return out + [hair(at, [(x, line(x)) for x in np.linspace(a, b, 9)], .0012) for line in (ROOF_LINE, lambda x: .6725)]


def chrome_edge(skin):
    """The bright strip along the front edge of the bonnet, and round the indicator down to the bumper: right half."""
    path = [FROM_FRONT.shoot(skin, (x, .7602))[:2] for x in (*np.linspace(0, .60, 9), .632, .648)] + [FROM_FRONT.shoot(skin, p)[:2] for p in ((.668, .7580), (.686, .7545))]
    path += [spin_corner(skin, z, .60, EDGE_Y(z), 1)[-1] for z in (.7440, .7340, .720, .700, .670, .640, .610, .5835, .5700)]
    rows, n = [], len(path)
    for i, (p, _) in enumerate(path):
        nor = sum((path[k][1] * w_ for k, w_ in ((max(i - 1, 0), 1), (i, 2), (min(i + 1, n - 1), 1))), Vector()).normalized()
        t = (path[min(i + 1, n - 1)][0] - path[max(i - 1, 0)][0]).normalized()
        side = nor.cross(t).normalized()
        rows.append([p + side * u + nor * d for u, d in ((-.0064, -.005), (-.0060, .0042), (-.0040, .0062), (.0040, .0062), (.0060, .0042), (.0064, -.005))])
    o = sheet(rows, RIM, (0, -1, 0))
    finish(o, 35)
    return o


def face(parts, skin):
    at = on(skin, FROM_FRONT)
    right = headlamp(at) + [chrome_edge(skin)]
    # The clear indicator that turns around the corner: a pale border, and fine flutes within.
    glass = Lens(skin, .5785, .7475, .6470, lambda z: EDGE_Y(z) + .0060, 1)
    edge = glass.outline(.006, 3, .02)
    right.append(glass.band(edge, ((0, -.016), (0, -.0010), (.0012, .0004), (.0090, .0010), (.0102, -.0004), (.0106, -.0050)), PRESSED))
    n = 34
    s0 = .0105 / glass.line(.5)[1]
    lens = glass.field(s0, 1 - s0, .062, .938, PRESSED, n + 1, (0, .33, .67, 1), lambda i, k: -.0045 + .00006 * (1 if i % 2 else -1))
    finish(lens, 2)
    right.append(lens)
    # The wiper of the headlamp: a pale grey rod below the glass, on a bent black arm.
    y = at(.47, .580, 0).y
    right += [box((.468, y + .013, .5760), (.262, .010, .0125), STEEL, .002, 1, rot=(0, 0, -.075)), box((.468, y + .009, .5835), (.250, .006, .005), TRIM, rot=(0, 0, -.075))]
    knob = at(.3215, .655, .004)
    right += [turned([(-.012, .0085), (.006, .0080), (.009, .0050), (.010, 0)], 10, TIRE, knob, (0, 1, 0)), tube(smooth_line([knob + Vector((0, .006, -.004)), knob + Vector((.001, .010, -.040)), Vector((.340, y + .030, .588)), Vector((.392, y + .025, .583)), Vector((.470, y + .021, .579))], 3), .0032, TIRE, 5)]
    parts += both(right)
    # Thin bright bars before the dark, and the square plaque with the five-sided star that breaks four of them.
    for z in BARS:
        spans = ((-.318, -.0335), (.0335, .318)) if abs(z - PLAQUE) < .031 else ((-.318, .318),)
        for a, b in spans:
            xs = np.linspace(a, b, 9 if b - a > .5 else 5)
            parts.append(sheet([[at(x, z, 0) + Vector((0, d, h)) for h, d in ((-.0022, -.024), (-.0022, -.0065), (-.0012, -.0050), (.0012, -.0050), (.0022, -.0065), (.0022, -.024))] for x in xs], RIM, (0, -1, 0)))

    place = badges.Place(at(0, PLAQUE, -.0060), (0, 1, .16))
    parts += [box(place.at + Vector((0, -.008, 0)), (.0610, .016, .0610), TIRE, .002, 1), *badges.pentastar(place, .0225, .0640)]
    parts += badges.shadowed(badges.spot(skin, FROM_TOP, (-.445, 1.938), True), "TALBOT", .026, .135, slant=.16, bold=.05, metal=RIM)


# --- Tail ------------------------------------------------------------------------------------

def tail(parts, skin):
    back = on(skin, FROM_BACK)
    x0, z0, z1 = LAMP_B
    glass = Lens(skin, z0, z1, x0, TAIL_Y, -1, 41)
    long, high = glass.line(.5)[1], z1 - z0
    s, t = (lambda x: (x - x0) / long), (lambda z: (z - z0) / high)
    lift = .0050
    ribs = [.6380, .6620, .6860, .7100, .7340]

    def piece(xa, xb, za, zb, material, cols, end=None):
        """A field of the lamp with the fine grooves that run across all of it."""
        zs, ds = [za], [0]
        for z in ribs:
            if za + .004 < z < zb - .004:
                zs += [z - .0012, z, z + .0012]
                ds += [0, -.0010, 0]
        zs, ds = zs + [zb], ds + [0]
        o = glass.field(s(xa), end or s(xb), t(za), t(zb), material, cols, [(z - za) / (zb - za) for z in zs], lambda i, k: lift + ds[k])
        finish(o, 12)
        return o
    zl, zh, last = z0 + .0085, z1 - .0085, 1 - .0085 / long
    right = [glass.band(glass.outline(.013, 4, .035), ((0, -.004), (0, .0060), (.0016, .0084), (.0074, .0084), (.0094, .0064), (.0096, .0010)), RIM),
             piece(.659, 0, zl, zh, AMBER, 11, last), piece(x0 + .0085, .474, zl, zh, TAIL, 3), piece(.572, .659, zl, zh, TAIL, 3),
             piece(.474, .572, .7215, zh, TAIL, 3), piece(.474, .572, .6735, .7215, RED, 3)]
    n = 24
    clear_ = glass.field(s(.474), s(.572), t(zl), t(.6735), PRESSED, n + 1, (0, .5, 1), lambda i, k: lift + .0004 + .00006 * (1 if i % 2 else -1))
    finish(clear_, 2)
    right.append(clear_)
    parts += both(right)
    tailgate(parts, skin)
    # Badges and the number plate.
    parts += badges.shadowed(badges.spot(skin, FROM_BACK, (-.5535, .8125)), "SIMCA", .0290, .130, metal=RIM, bold=-.004)
    parts += badges.simca_1308(badges.spot(skin, FROM_BACK, (.530, .810)))
    plate_between(parts, back)


def plate_between(parts, back, text=PLATE_TEXT):
    """The number plate between the tail lamps."""
    *board, text = number_plate(back(0, .683, .011), True, TRIM, PLATE, (.470, .100), label=text)
    parts += board + badges.marked(2)(lambda: [text])()


def tailgate(parts, skin):
    """Its joints (along the wings, over the ridge, and across above the lamps), the lock, the wiper and its nozzle."""
    lid_ = [(.450, -1.165), (.510, -1.186), (.546, -1.215), (.560, -1.265), (.576, -1.350), (.600, -1.500), (.621, -1.650), (.644, -1.800), (.658, -1.900), (.670, -1.990)]
    right = [gap(skin, smooth_line(lid_, 5), .0065), gap(skin, [(.670, -1.045), (.6745, -1.100), (.6770, -1.150), (.6765, -1.180), (.6755, -1.250), (.675, -1.317)], .0060, RIDGE, .010)]
    parts += both(right)
    parts.append(gap(skin, smooth_line([(x_, -1.080 - .085 * (abs(x_) / .45) ** 2.2) for x_ in np.linspace(-.45, .45, 17)], 2), .0065))
    parts.append(gap(skin, [(x_, .7665) for x_ in np.linspace(-.675, .675, 19)], .0055, FROM_BACK))
    at_, nor, _ = FROM_BACK.shoot(skin, (-.004, .849))
    parts += [turned([(-.002, .0165), (.005, .0160), (.0085, .0135), (.0070, .0105), (.0100, .0085), (.0105, 0)], 20, CHROME, at_, nor), box(at_ + nor * .0108, (.0020, .0012, .0080), TRIM)]
    p = on(skin, HATCH)
    foot = FROM_TOP.shoot(skin, (-.180, -1.960))[0]
    out = -HATCH.d
    along = lambda x, y: (x, (Vector((0, y, 0)) - HATCH.o).dot(HATCH.v) + (CENTRE(y) - .02 - 0) * SLOPE.z)
    hit = lambda x, y, d: FROM_TOP.shoot(skin, (x, y))[0] + out * d
    end = hit(.215, -1.742, .022)
    parts.append(turned([(-.004, .0170), (.016, .0160), (.024, .0125), (.026, 0)], 14, TIRE, foot, out))
    start, rows = foot + out * .020, []
    for t_, wide, thick in ((0, .0125, .007), (.16, .0115, .007), (.32, .0070, .006), (.44, .0045, .005), (1, .0032, .004)):
        c = start.lerp(end, t_) + out * (.012 * math.sin(math.pi * t_))
        d = (end - start).normalized()
        side = d.cross(out).normalized()
        rows.append([c + side * u * wide + out * v * thick for u, v in ((-1, -.6), (-1, .6), (-.6, 1), (.6, 1), (1, .6), (1, -.6))])
    parts.append(sheet(rows, TIRE, HATCH.d))
    blade = [hit(x, y, .008) for x, y in zip(np.linspace(.100, .505, 6), np.linspace(-1.768, -1.738, 6))]
    parts += [tube(blade, .0042, TIRE, 5), tube([v + out * .008 for v in blade[1:5]], .0050, TIRE, 5)]
    at_, nor, _ = FROM_TOP.shoot(skin, (.140, -1.955))
    parts.append(turned([(-.002, .0075), (.010, .0070), (.016, .0045), (.018, 0)], 8, TIRE, at_, out))


# --- Bumpers ---------------------------------------------------------------------------------

BEAM_F = [(.801, 1.586), (.8015, 1.66), (.8000, 1.75), (.7960, 1.84), (.7890, 1.91), (.7770, 1.958), (.7560, 1.992), (.7180, 2.017), (.640, 2.040), (.55, 2.057), (.45, 2.072), (.30, 2.0885), (.15, 2.097), (0, 2.100)]
BEAM_B = [(.797, -1.534), (.800, -1.62), (.801, -1.72), (.800, -1.83), (.7965, -1.94), (.7900, -2.02), (.7780, -2.068), (.7560, -2.097), (.7180, -2.115), (.657, -2.127), (.55, -2.133), (.40, -2.139), (.20, -2.144), (0, -2.145)]
# (height, how far inside the plan): the lower part that is drawn in, the upright face, and the ledge that rises to the body.
SECTION_F = [(.420, .200), (.364, .155), (.354, .140), (.4575, .0225), (.4655, .0180), (.5420, 0), (.5460, .0012), (.5490, .0050), (.5660, .070), (.5660, .125)]
SECTION_B = [(.440, .250), (.395, .195), (.386, .180), (.4660, .0260), (.4745, .0180), (.5480, 0), (.5520, .0012), (.5550, .0050), (.5710, .070), (.5710, .125)]
CREASES = 2, 3, 4, 5, 7


def bumper(front, level=None):
    """A thick skin of pale plastic; both ends are cut at a slant, and the ledge climbs a little along the wings."""
    half, prof = (BEAM_F, SECTION_F) if front else (BEAM_B, SECTION_B)
    a, b = (1.72, 2.06) if front else (1.80, 2.11)
    if level:
        half = [half[i] for i in ((0, 3, 5, 8, 13) if level == "far" else (0, 5, 8, 13))]
        prof = [prof[i] for i in (0, 2, 4, 5, 9)]
        line = plan(half, 0)
    else:
        line = plan(half, 3)
    rows = []
    for p in line:
        inward = Vector((-math.copysign(min(1, abs(p.x) / .72), p.x), -math.copysign(smooth(a, b, abs(p.y)), p.y)))
        climb = .017 * smooth(abs(half[4 if not level else 1][1]) + .06, abs(half[0][1]), abs(p.y))
        # The slant of the end runs out slowly, or the drawn-in foot folds over itself.
        k = 1 - (min(1, (abs(p.y) - BEAM_F[0][1]) / .434) if front else smooth(1.64, 1.80, abs(p.y)))
        row = []
        for z, d in prof:
            low = 0 if front else -.013 * k * smooth(.47, .39, z)
            z += climb * smooth(.50, .54, z) + low
            y = p.y + inward.y * d + math.copysign(k * (.567 - z) * (.52 if front else .39), p.y)
            row.append(Vector((p.x + inward.x * d, y, z)))
        rows.append(row)
    n, m = len(rows), len(prof)
    o = solid(make("bumper", [v for r in rows for v in r], [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)] + [list(range(m)), list(range((n - 1) * m, n * m))], BUMPER))
    if not level:
        # Round along its length, but with sharp edges between ledge, face and foot.
        finish(o, 32)
        for e in o.data.edges:
            i, k = sorted(v % m for v in e.vertices)
            if i == k and i in CREASES:
                e.use_edge_sharp = True
    return o


BUMPER = ENAMEL


def girdle(skin, y1, ahead, rows_, material):
    """A strip around one end of the car. rows_: (height, how far out)."""
    half = [spin_corner(skin, z, 0, y1, ahead, 40) for z, _ in rows_]
    grid = [[h[i][0] + h[i][1] * d for h, (_, d) in zip(half, rows_)] for i in range(40)]
    o = sheet(grid, material, (0, -ahead, 0))
    if sum((p.normal.x * .5 + p.normal.y * ahead) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return both([o])


def bumpers(parts, skin):
    for front in (True, False):
        beam = bumper(front)
        parts.append(beam)
        on_, board, ahead = Skin(beam), FROM_FRONT if front else FROM_BACK, 1 if front else -1
        # The black gap above the bumper, the joints beside the middle part and the plugs over its bolts.
        parts += girdle(skin, 1.583 if front else -1.528, ahead, ((.5520, .0012), (.5735 if front else .5800, .0012)), TIRE)
        x = .640 if front else .657
        top_, face_, foot = (.5470, .4660, .366) if front else (.5530, .4750, .398)
        right = [laid(on_, board, [(x, top_), (x, face_), (x, foot)], .0032, TRIM, .0010, step=.01), laid(on_, FROM_TOP, [(x, ahead * (2.030 if front else 2.118)), (x, ahead * 1.96)], .0032, TRIM, .0010, step=.01)]
        for u, z in ((.406, .499),) if front else ((.517, .510),):
            h = board.shoot(on_, (u, z))
            right.append(turned([(-.002, .0135), (.0020, .0128), (.0028, .0105), (.0028, 0)], 14, BUMPER, h[0], h[1]))
        for u, z in ((1.816, .500),) if front else ((-1.739, .505), (-2.017, .505)):
            h = SIDE_R.shoot(on_, (u, z))
            right.append(turned([(-.002, .0135), (.0020, .0128), (.0028, .0105), (.0028, 0)], 14, BUMPER, h[0], h[1]))
        hole_ = board.shoot(on_, (.50, .425 if front else .440))
        right.append(turned([(.0010, .0095), (.0010, 0)], 12, TIRE, hole_[0], hole_[1]))
        parts += both(right)
    # The folded lower edge of the wings and of the panel between the tail lamps.
    parts += girdle(skin, -1.520, -1, ((.5835, -.0010), (.5910, .0024), (.5990, -.0010)), PAINT)
    *board_, text = number_plate(Vector((0, 2.1025, .497)), False, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    parts += board_ + badges.marked(2)(lambda: [text])()
    # The lamp of the rear plate stands on the bumper.
    parts += [box((0, -2.092, .570), (.122, .062, .026), BUMPER, .004, 2, taper=(.80, .70)), box((0, -2.088, .5845), (.092, .040, .005), TIRE, .001, 1)]
    # What closes the view behind the bumpers, the tank and the engine from below, and the exhaust.
    parts += [box((0, 1.80, .455), (1.20, .20, .17), TIRE, .012, 1), box((0, -1.84, .480), (1.10, .22, .15), TIRE, .012, 1), box((0, -1.76, .365), (.88, .34, .12), TIRE, .03, 1), box((0, 1.36, .285), (.76, .46, .10), TIRE, .03, 1)]
    pipe = [Vector(p) for p in ((-.350, -1.700, .322), (-.380, -1.880, .370), (-.390, -1.960, .386), (-.397, -2.045, .388))]
    out = (pipe[-1] - pipe[-2]).normalized()
    parts += [tube(smooth_line(pipe, 2), .0195, PLASTIC, 12), turned([(.0010, .0190), (.0014, .0170), (.0008, 0)], 14, TIRE, pipe[-1], out)]


# --- Wheel and cabin -------------------------------------------------------------------------

SLOTS = 9


def pressing():
    """The pressed disc: nine raised pads with an oblong slot in each, on a slope that falls to the rim."""
    half, verts, faces, kinds = math.pi / SLOTS, [], [], []
    around = lambda line: list(line) + [(-u, r) for u, r in line[-2:0:-1]]
    slot = around([(0, .1350), (.34, .1350), (.410, .1322), (.425, .1265), (.410, .1208), (.34, .1180), (0, .1180)])
    pad = around([(0, .1440), (.50, .1440), (.670, .1400), (.710, .1265), (.670, .1150), (.50, .1120), (0, .1120)])
    edge = around([(0, .1500), (.50, .1500), (1, .1500), (1, .1265), (1, .1040), (.50, .1040), (0, .1040)])
    slope_ = Curve((.1040, .0530), (.1130, .0535), (.1265, .0505), (.1390, .0440), (.1500, .0350))
    raised_ = Curve((.1040, .0530), (.1130, .0560), (.1265, .0560), (.1390, .0535), (.1430, .0510), (.1500, .0350))
    rings = [(edge, slope_), (pad, lambda r: (slope_(r) + raised_(r) * 3) / 4 - .0004), (slot, lambda r: raised_(r) + .0004), (slot, lambda r: raised_(r) - .0085)]
    n = len(slot)
    for k in range(SLOTS):
        start = len(verts)
        for line, high in rings:
            verts += [polar(high(r), r, (2 * k + u) * half) for u, r in line]
        for j in range(len(rings) - 1):
            for i in range(n):
                a, b = start + j * n + i, start + j * n + (i + 1) % n
                faces.append((a, b, b + n, a + n))
                kinds.append(TRIM if j == 2 else STEEL)
        faces.append(list(range(start + 3 * n, start + 4 * n)))
        kinds.append(TIRE)
    o = mesh(verts, faces, kinds)
    if sum(p.normal.x * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(o.data)
    bm.free()
    return o


def wheel():
    """The steel wheel of the GT: a silver disc with nine slots in raised pads, a deep dish around it, and a black cap like a bowl with a bright ring, through
    which the four bolts show."""
    t = .083
    tire = [(.064, .177), (.077, .198), (t, .228), (.078, .266), (.061, .290), (.030, RADIUS), (.026, .291), (.021, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24), pressing(),
             # Cap: centre with its ring, the floor of the bowl, the bright ring, the dark outer ring.
             spin([(.0400, 0, None), (.0400, .0135, TRIM), (.0415, .0150, RIM), (.0405, .0180, RIM), (.0400, .0225, TRIM), (.0425, .0240, RIM), (.0405, .0285, RIM),
                   (.0360, .0420, TIRE), (.0370, .0680, TIRE), (.0480, .0820, TIRE), (.0565, .0862, TIRE), (.0585, .0875, RIM), (.0580, .0912, RIM), (.0560, .0925, TIRE), (.0560, .0985, TIRE), (.0520, .1045, TIRE)], 24),
             # The dish between disc and flange.
             spin([(.0355, .1490, None), (.0295, .1530, STEEL), (.0300, .1585, STEEL), (.0600, .1660, STEEL), (.0695, .1700, STEEL), (.0730, .1765, STEEL), (.0715, .1820, STEEL),
                   (-.060, .180, TRIM), (-.060, 0, TRIM)], 28)]
    for k in range(4):
        a = math.tau * (k + .5) / 4
        parts.append(turned([(-.004, .0098), (.0075, .0092), (.0092, .0060), (.0092, 0)], 6, RIM, polar(.0355, .0540, a), (1, 0, 0)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts, skin):
    cabin(parts, SEAT_AT, [-.20, math.pi + .20], .320, .905, .672, shelf=(-1.36, .930, .52), pod=.235, pleats=6)
    CAR.beside_wheels(parts)
    parts += looking_glass(.170, 1.262, (0, 1.340))


def filler(skin):
    """The flap over the filler, on the right only."""
    line = rounded([(-1.556, .628), (-1.700, .628), (-1.700, .757), (-1.556, .757)], .020, 4)
    return gap(skin, line + line[:1], .0045, SIDE_R)


# --- From afar -------------------------------------------------------------------------------

ROUGH_F = [(.972, .235), (.985, .455), (1.090, .625), (1.260, .694), (1.400, .694), (1.530, .640), (1.625, .490), (1.700, .235)]
ROUGH_B = [(-.928, .235), (-.965, .455), (-1.085, .603), (-1.235, .672), (-1.380, .665), (-1.510, .598), (-1.590, .470), (-1.612, .235)]


def traffic(level):
    far = level == "far"
    stations = [REAR, -2.05, -1.95, -1.60, -1.20, -.95, -.20, .35, .96, 1.60, 1.90, 2.005, FRONT] if far else [REAR, -2.03, -1.60, -1.15, -.95, .10, .96, 1.60, 2.00, FRONT]
    k, arches = 3 if far else 6, [ROUGH_F, ROUGH_B] if far else [a[:1] + a[2:6] + a[7:] for a in (ROUGH_F, ROUGH_B)]
    arches = [[p for p in a[:-1] for _ in range(k)] + a[-1:] for a in arches]
    parts, hull = light(COACH, level, stations, arches, GLAZED[:2] + [[GLAZED[2][i] for i in ((0, 1, 3, 5, 9) if far else (0, 1, 3, 5))]], ((FROM_FRONT, GLASS_AT.outline(.030)), (FROM_BACK, BACKLIGHT)), CAR.inner + .01, CAR.sill)
    blacken(hull, lambda c, n, z: z < .56 and not -1.49 < c.y < 1.56, TIRE)
    z0, z1 = BAND
    parts += [decal(hull, FROM_FRONT, box_of(-.322, .322, z0, z1), TRIM, .004), decal(hull, FROM_FRONT, box_of(-.70, .70, .7535, .7665), RIM, .006), decal(hull, FROM_BACK, box_of(-.235, .235, .633, .733), TRIM, .004)]
    right = [decal(hull, FROM_FRONT, box_of(.326, .642, z0 + .004, z1 - .002), LAMP, .005), decal(hull, FROM_FRONT, [(.646, .580), (.722, .580), (.722, .748), (.646, .748)], PRESSED, .005),
             decal(hull, SIDE_R, [(2.10, .580), (2.10, .748), (EDGE_Y(.748), .748), (EDGE_Y(.580), .580)], PRESSED, .004), decal(hull, SIDE_R, box_of(-2.20, -2.032, .620, .752), AMBER, .004),
             decal(hull, FROM_BACK, box_of(.374, .474, .618, .754), TAIL, .005), decal(hull, FROM_BACK, box_of(.474, .572, .674, .754), TAIL, .005), decal(hull, FROM_BACK, box_of(.474, .572, .618, .674), PRESSED, .005),
             decal(hull, FROM_BACK, box_of(.572, .659, .618, .754), TAIL, .005), decal(hull, FROM_BACK, box_of(.659, .734, .618, .754), AMBER, .005)]
    if far:
        right += [decal(hull, SIDE_R, [(1.03, .569), (-.99, .569), (-.99, .601), (1.03, .601)], TIRE, .006)]

    parts += both(right)
    return [o for o in parts if o] + [bumper(True, level), bumper(False, level), box((0, 2.103, .497), (.47, .012, .100), TRIM)]


def build():
    parts, panes = [], []
    skin, screen = shell(parts, panes)
    parts += both(sides(skin) + mouldings(skin)) + lid(skin, screen) + aerial(skin) + mirror()
    parts.append(filler(skin))
    face(parts, skin)
    tail(parts, skin)
    bumpers(parts, skin)
    interior(parts, skin)
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("talbot1308", AXLE, RADIUS, .166, TRACK, .183, lambda p: True, lift=.016, far_only=traffic, disc=STEEL, far_glass=False), build)
