"""Rolls-Royce Corniche convertible of 1981, as sold in Europe: the drophead coupe by Mulliner Park Ward with its hood up. Run as in carkit.py.

Measured in fourteen photos of twelve cars at once. What makes the shape: a tall radiator shell with a gabled top that stands ahead of the lamps, a small pressed
step that runs along the whole flank, dips behind the door and rises over the rear wheel, a long low boot, and a padded hood of dark cloth
that lies on the body like a hat. The body is one skin without a cabin; hood, windscreen frame and windows stand on it, as on the real car.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, TRACK, RADIUS = 1.5305, (.762, .757), .345
FRONT, REAR = 2.275, -2.685
SEAT_AT = (.375, -.090, .520)
PLATE_TEXT = "412 ERC 75"
TUCK, TAIL_TUCK = .122, .095   # how far the corners of nose and tail lie behind their middle


def table(*pts):
    """A line through measured points, straight between them."""
    xs, ys = zip(*sorted(pts))
    return lambda v: float(np.interp(v, xs, ys))


# --- The measured lines, over the place along the car (+ is ahead, 0 midway between the axles) ----
# C: the middle of the bonnet and D of the boot. K: the crest of the wings. RIDGE, JOINT: the crease of the bonnet and the gap beside it, (half width, height).
C = Curve((.40, 1.096), (.80, 1.095), (.90, 1.092), (1.05, 1.084), (1.27, 1.067), (1.48, 1.051), (1.73, 1.032), (1.92, 1.016), (2.04, 1.004), (2.19, .988), (2.30, .975))
D = Curve((-2.70, .780), (-2.680, .820), (-2.665, .850), (-2.640, .880), (-2.595, .915), (-2.50, .950), (-2.35, .985), (-2.20, 1.012), (-2.0, 1.044), (-1.8, 1.072), (-1.6, 1.084), (-1.2, 1.090))
K = Curve((.60, 1.012), (.80, 1.010), (1.0, 1.005), (1.25, .999), (1.47, .990), (1.71, .979), (1.95, .963), (2.04, .952), (2.12, .938), (2.18, .916), (2.23, .892), (2.26, .862), (2.275, .80))
RIDGE_X = Curve((.90, .66), (1.10, .612), (1.30, .560), (1.50, .511), (1.70, .465), (1.90, .427), (2.0, .407), (2.10, .378), (2.19, .315), (2.30, .30))
RIDGE_Z = Curve((.90, 1.024), (1.10, 1.004), (1.30, .985), (1.50, .967), (1.70, .952), (1.90, .940), (2.0, .935), (2.10, .928), (2.19, .915), (2.30, .905))
JOINT_X = Curve((.80, .702), (.93, .700), (1.10, .690), (1.20, .682), (1.35, .669), (1.50, .656), (1.65, .640), (1.80, .616), (1.90, .608), (2.0, .604), (2.08, .600), (2.30, .598))
JOINT_Z = Curve((.80, 1.020), (.93, 1.016), (1.10, 1.001), (1.20, .992), (1.35, .977), (1.50, .957), (1.65, .934), (1.80, .902), (1.90, .890), (2.0, .886), (2.10, .8855), (2.15, .884), (2.20, .876), (2.24, .864), (2.275, .850))
# The flank: half width, foot, the pressed step (whose upper edge is the painted line) and the shoulder.
WIDTH = Curve((-2.60, .798), (-2.55, .814), (-2.40, .832), (-2.2, .849), (-2.0, .861), (-1.8, .870), (-1.5, .880), (-1.2, .885), (-.8, .885), (-.55, .886), (-.3, .889), (.3, .894), (.69, .896), (1.0, .897), (1.3, .894), (1.6, .887), (1.8, .880),
              (1.95, .870), (2.05, .858), (2.10, .847), (2.125, .840), (2.155, .831))
BOTTOM = Curve((-2.60, .395), (-2.48, .345), (-2.31, .312), (-2.02, .283), (-1.80, .275), (-1.1, .268), (1.05, .268), (1.90, .285), (1.97, .295), (2.05, .320), (2.155, .400))
STEP = Curve((-2.60, .794), (-2.55, .802), (-2.40, .822), (-2.2, .842), (-2.0, .856), (-1.8, .865), (-1.6, .8705), (-1.4, .8715), (-1.2, .862), (-1.12, .852), (-1.05, .839), (-.98, .820), (-.93, .807), (-.88, .8005), (-.82, .8015), (-.70, .805),
             (-.55, .811), (-.3, .820), (0, .831), (.3, .838), (.68, .845), (1.0, .8455), (1.3, .842), (1.6, .834), (1.8, .823), (1.95, .811), (2.05, .799), (2.10, .786), (2.155, .772))
SHOULDER = Curve((-2.60, .890), (-2.48, .908), (-2.32, .930), (-2.17, .951), (-2.02, .967), (-1.87, .981), (-1.73, .991), (-1.60, .999), (-1.42, 1.004), (-1.25, 1.003), (-1.09, .996), (-.99, .984), (-.90, .971), (-.80, .968), (-.70, .972), (-.53, .983),
                 (-.33, .993), (0, 1.000), (.30, 1.005), (.65, 1.008), (1.0, .990), (1.25, .981), (1.47, .971), (1.71, .960), (1.95, .945), (2.04, .934), (2.10, .922), (2.155, .905))
BELT = 1.030           # the height of the door's upper edge
# How far nose and tail lean back from their foremost and rearmost line, by height, and how far their corners lie behind the middle, by half width.
LEAN_F = Curve((.34, .080), (.50, .056), (.54, .046), (.60, .032), (.66, .020), (.72, .010), (.78, .002), (.80, 0), (.83, .003), (.86, .014), (.88, .030), (.895, .052), (.905, .075), (.92, .10), (.95, .15), (1.0, .20))
LAG_F = Curve((0, 0), (.66, 0), (.73, .004), (.76, .012), (.79, .030), (.815, .062), (.833, TUCK), (.90, .20))
LEAN_B = Curve((.34, .080), (.42, .060), (.50, .040), (.56, .022), (.62, .008), (.68, 0), (.72, 0), (.76, .003), (.80, .007), (.845, .020), (.87, .034), (.89, .052), (.91, .080), (.93, .120), (1.0, .20))
LAG_B = Curve((0, 0), (.40, .004), (.63, .012), (.70, .020), (.74, .029), (.77, .045), (.79, .068), (.80, TAIL_TUCK), (.86, .17))


def forward(s):
    return smooth(1.62, FRONT, s)


def aft(s):
    return smooth(-2.22, REAR, s)


def true(s):
    """Where the flank of a station lies along the car."""
    return s - TUCK * forward(s) + TAIL_TUCK * aft(s)


def on_side(z):
    """Half width in the plane of the side windows."""
    return .742 - (z - 1.045) * .254


w = lambda inward: lambda s: WIDTH(true(s)) - inward
low = lambda s: BOTTOM(true(s))
RIDGE_UP = .0100       # how far the pressed step lies above the painted line, which is what was measured
step_z = lambda d: lambda s: STEP(true(s)) + RIDGE_UP + d


def upper(t, inward, fine=False, n=1):
    """A line between the pressed step and the shoulder."""
    return Line(lambda s: (STEP(true(s)) + RIDGE_UP) * (1 - t) + SHOULDER(true(s)) * t, w(inward), n, fine=fine)


def above(d, fine=False):
    """The ledge between shoulder and windows: beside bonnet and boot the wing just goes on leaning inwards."""
    def x(s):
        y = true(s)
        k = max(smooth(.70, 1.0, y), smooth(-1.10, -1.60, y))
        return (WIDTH(y) - .100 - (WIDTH(y) - .100 - .744) * min(d / max(BELT - SHOULDER(y), .012), 1.4)) * (1 - k) + (WIDTH(y) - .100 - 1.9 * d) * k
    return Line(lambda s: SHOULDER(true(s)) + d, x, 1, fine=fine)


LINES = [Line(low, w(.056), 1), Line(lambda s: low(s) + .018, w(.049), 1, fine=True), Line(lambda s: max(low(s) + .05, .345), w(.041), 1, fine=True), Line(lambda s: max(low(s) + .09, .400), w(.030), 1, fine=True), Line(lambda s: max(low(s) + .13, .460), w(.018), 1, fine=True),
         Line(lambda s: max(low(s) + .18, .550), w(.0055), 1), Line(lambda s: max(low(s) + .22, .640), w(0), 1, fine=True), Line(step_z(-.060), w(-.0005), 1), Line(step_z(-.0075), w(.0010), 1, True), Line(step_z(0), w(-.0042), 1, True),
         upper(.10, -.0015, True), upper(.28, .0085), upper(.45, .0170, True), upper(.62, .0275, True), upper(.74, .0395, True), upper(.84, .0560, True), upper(.93, .0790, True), upper(1.0, .100), above(.012, True), above(.035, True), above(.075)]


# --- The top: bonnet, scuttle, the ledge around the cabin, boot ----------------------------------

def settle(profile, lean, cap, s, sign, share):
    """Where a station meets the profile of nose or tail: (place along the car, height). The end panels lean by `lean`, but no further than at the height `cap`,
    where they turn into the top. Without that limit panel and top describe the same curve twice, and the edge between them wanders from column to column."""
    w = cap
    for _ in range(40):
        y = s + sign * share * lean(min(w, cap))
        w = .5 * w + .5 * profile(y)
    return s + sign * share * lean(min(w, cap)), w


NOSE_CAP, TAIL_CAP = .872, .848


def drop_f(x):
    """How much lower than on the crest of the wings the front panel ends, over the half width."""
    a = min(abs(x), .82)
    return .013 * smooth(.42, .56, a) * (1 - smooth(.62, .70, a)) + (2.8 * (a - .735) ** 2 - .5 * LAG_F(a) if a > .735 else 0)


def bonnet(x, s):
    a, y, lift = abs(x), s, 0
    if s > 1.62:
        f = forward(s)
        y = settle(K, LEAN_F, NOSE_CAP, s, -1, f)[0]
        lift = .5 * LAG_F(min(a, .82)) * f * smooth(1.95, 2.25, s)
    c, xr, zr, xj, zj, k = C(y), RIDGE_X(y), RIDGE_Z(y), JOINT_X(y), JOINT_Z(y), K(y)
    if a <= xr:
        p = 1.9 - .72 * smooth(1.2, 2.17, y)
        return c - (c - zr) * (a / xr) ** p
    if a <= xj:
        t = (a - xr) / (xj - xr)
        return zr + (zj - zr) * (1 - (1 - t) ** (1 + 1.1 * smooth(1.5, 1.9, y)))
    if a <= .735:
        t = (a - xj) / (.735 - xj)
        return zj + (k - zj) * (t * t * (3 - 2 * t) * .55 + .45 * (1 - (1 - t) ** 2)) + lift * t
    return k - 2.8 * (a - .735) ** 2 + lift


def drop_b(x, y=-2.7):
    """How much lower than in its middle the boot is, over the half width."""
    a = min(abs(x), .84)
    e = table((-2.55, 0), (-2.35, .06), (-1.95, .20), (-1.6, .24))(y)
    return .085 * a * a + e * max(0, a - .62) + 2.4 * max(0, a - .735) ** 2


def lift_b(x):
    """What the corners of the tail, which lie further ahead, keep of the height the boot has there."""
    return .55 * LAG_B(min(abs(x), .775))


def boot(x, y):
    return D(y) - drop_b(x, y)


def tail_top(x, s):
    b = aft(s)
    y, w = settle(D, LEAN_B, TAIL_CAP, s, 1, b)
    return w - drop_b(x, y) + lift_b(x) * b * smooth(-2.32, -2.60, s)


def top(x, s):
    if s >= .95:
        return bonnet(x, s)
    if s <= -1.80:
        return tail_top(x, s)
    a = abs(x)
    if s > .55:
        # The scuttle ends level with the ledge of the doors.
        k = smooth(.58, .95, s)
        far = 1.095 - .145 * a * a if a < .70 else 1.024 - .30 * (a - .70)
        return bonnet(x, .95) * k + max(far, BELT - 3 * max(0, a - .76)) * (1 - k) if a > .70 else (bonnet(x, .95) + C(s) - C(.95)) * k + far * (1 - k)
    if s > -1.05:
        return BELT
    k = smooth(-1.05, -1.62, s)
    return BELT * (1 - k) + boot(x, s) * k


def corner(s):
    k = max(smooth(.80, 1.10, s), smooth(-1.25, -1.70, s))
    return .010 + .030 * k, .006 + .012 * k


def warp(x, y, z):
    f, b, a = forward(y), aft(y), abs(x)
    if f:
        y -= f * (LAG_F(min(a, .90)) + LEAN_F(min(z + drop_f(x), NOSE_CAP)))
    if b:
        y += b * (LAG_B(min(a, .86)) + LEAN_B(min(z + drop_b(x) - lift_b(x), TAIL_CAP)))
    return x, y, z


BONNET_AT = [.80, .765, .735, .705, .680, .655, .632, .612, .595, .555, .50, .45, .41, .375, .345, .285, .245, .18, .09, 0]


def across(s):
    """Columns of the top: over the bonnet they stay with the crests, the joints and the ridges."""
    n = len(BONNET_AT)
    even = [(i / (n - 1)) ** 1.25 for i in range(n)]
    if s < .95:
        return even
    x = COACH.flank(s)
    half = x(COACH.edge(s, x)) - corner(s)[0]
    k = smooth(.95, 1.35, s)
    spread = lambda a: a if a > .60 or a < .30 else a + (RIDGE_X(s) - RIDGE_X(1.95)) * (1 - abs(a - .43) / .17)
    return [0] + [e * (1 - k) + k * max(.012 * i, 1 - spread(a) / half) for i, (e, a) in enumerate(zip(even, BONNET_AT)) if 0 < i < n - 1] + [1]


STATIONS = [*np.linspace(REAR, -2.42, 14), *np.linspace(-2.38, -1.90, 8), *np.linspace(-1.82, -1.45, 5), *np.linspace(-1.37, -.72, 17), *np.linspace(-.60, .60, 8), *np.linspace(.70, 1.65, 12), *np.linspace(1.72, 2.05, 7), *np.linspace(2.09, FRONT, 11)]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .004, .004)
COACH.valley = "deep"
SPREAD = [.10, .30, .50, .66, .78, .86, .92, .965, 1.0]
COACH.cols = {None: ([.25, .5, .72, .84, .91, .955, .985, 1.0], SPREAD), "far": (2, 0), "tiny": (1, 0)}
COACH.few = {"far": [0, .10, .28, .60, 1], "tiny": [0, .14, .5, 1]}

ARCH_F = smooth_line([(2.006, .270), (1.996, .329), (1.982, .374), (1.959, .432), (1.932, .486), (1.895, .540), (1.849, .597), (1.803, .642), (1.747, .681), (1.691, .710), (1.634, .729), (1.577, .739), (1.519, .741), (1.451, .735), (1.393, .719),
                      (1.333, .692), (1.278, .655), (1.228, .605), (1.181, .545), (1.143, .483), (1.113, .420), (1.087, .354), (1.068, .300), (1.060, .250)], 2)
ARCH_B = smooth_line([(-1.128, .250), (-1.130, .300), (-1.137, .345), (-1.146, .392), (-1.158, .447), (-1.189, .512), (-1.226, .572), (-1.270, .622), (-1.319, .663), (-1.374, .697), (-1.434, .722), (-1.504, .737), (-1.582, .741), (-1.662, .734),
                      (-1.737, .714), (-1.798, .682), (-1.852, .641), (-1.893, .596), (-1.920, .549), (-1.935, .503), (-1.944, .450), (-1.953, .400), (-1.963, .350), (-1.976, .300), (-1.992, .250)], 2)
INNER = .46
SCREEN_AT = Windscreen((.645, .344, 1.396, .065, .050), (.742, .707, 1.028, .135, .066), (.70, .925, .025), None, .034, (.060, .070))
SIDE = Vector((1, 0, .254)).normalized()


# --- The hood: a cap between its seams and a skirt that hangs from them ---------------------------

SEAM = [(.525, .285, 1.466), (.533, .18, 1.486), (.545, .05, 1.496), (.560, -.10, 1.503), (.578, -.30, 1.508), (.585, -.50, 1.508), (.582, -.70, 1.505), (.572, -.90, 1.496), (.562, -1.10, 1.478), (.556, -1.22, 1.462), (.551, -1.315, 1.446)]
MIDDLE = Curve((-1.34, 1.478), (-1.25, 1.493), (-1.10, 1.512), (-.90, 1.524), (-.70, 1.532), (-.40, 1.537), (-.10, 1.533), (.10, 1.519), (.25, 1.499), (.355, 1.474))
BACK_AT = lambda x: (-1.340 + .025 * (abs(x) / .551) ** 3, 1.478 - .032 * (abs(x) / .551) ** 4)   # the seam across, above the rear window: nearly straight, seen from above
FOOT = [(.742, -.985, 1.030), (.741, -1.08, 1.030), (.736, -1.20, 1.030), (.730, -1.32, 1.031), (.722, -1.43, 1.034), (.709, -1.53, 1.039), (.690, -1.615, 1.044), (.655, -1.676, 1.053), (.603, -1.706, 1.064), (.555, -1.716, 1.068),
        (.460, -1.725, 1.074), (.361, -1.731, 1.080), (.24, -1.735, 1.085), (.12, -1.737, 1.088), (.05, -1.738, 1.089), (0, -1.738, 1.090)]   # from the press studs, which three photos show on both sides
FRONT_EDGE = lambda u: Vector((.655 * u, .355 - .098 * u * u, 1.472 - .044 * u * u - .030 * abs(u) ** 7))   # its front edge on the frame of the windscreen
SLANT = ((-.700, 1.378), (-.985, 1.032))   # the rear edge of the last window


def on_hood_seam(y):
    line = [Vector(p) for p in SEAM]
    for a, b in zip(line, line[1:]):
        if b.y <= y <= a.y:
            return a.lerp(b, (y - a.y) / (b.y - a.y))
    return line[0] if y > 0 else line[-1]


def hood_columns(fine=True):
    """Pairs of points: on the seam and on the lower edge, from the front around the side to the middle of the back. The corner's seam runs down at CORNER."""
    out = []
    for y in (.238, .16, .0, -.20, -.40, -.60) if fine else (.262, -.20, -.60):
        z = 1.398 - .004 * smooth(-.2, -.62, y)
        out.append((on_hood_seam(y + .012), Vector((on_side(z) + .010, y, z))))
    for t, y in ((.06, -.72), (.22, -.80), (.42, -.885), (.62, -.95), (.82, -1.01)) if fine else ((.10, -.74), (.55, -.94)):
        a, b = SLANT
        yy, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        out.append((on_hood_seam(y), Vector((on_side(z) + .009, yy + .012, z))))
    ys = (-1.05, -1.10, -1.15, -1.19, -1.225, -1.255, -1.280, -1.300, -1.315)
    for (x, y, z), sy in list(zip(FOOT, ys))[:: 1 if fine else 2]:
        out.append((on_hood_seam(sy), Vector((x, y, z))))
    corner_ = len(out) - 1
    for x, y, z in FOOT[9:] if fine else FOOT[10::2] + FOOT[-1:]:
        u = x / FOOT[8][0]
        xs = .551 * u
        by, bz = BACK_AT(xs)
        out.append((Vector((xs, by, bz)), Vector((x, y, z))))
    return out, corner_


def skirt(a, b, k, n_top=5, n_low=7):
    """One column of the skirt: it leaves the seam in the slope of the roof, bends over a padded edge and falls to its foot, a little rounded. k: 0 at the sides, 1 behind."""
    drop = b - a
    out = Vector((1, 0, 0)) * (1 - k) + Vector((0, -1, 0)) * k
    if k < 1:
        out = (Vector((b.x - a.x, 0, 0)) + Vector((0, min(b.y - a.y, 0) * smooth(0, .5, k), 0))).normalized() if k == 0 else out.normalized()
    fall = min(1.0, .105 / max(-drop.z, .02))
    q = a.lerp(b, fall)
    back = smooth(.36, .5, k)                 # the padding of the sides ends at the corner: there the cloth is drawn tight
    q += Vector((.030 * (1 - back), 0, 0)) * (1 if -drop.z > .2 else 0)
    if -drop.z <= .2:                       # above the windows: a short round eave
        m = Vector((b.x - .254 * (a.z - .018 - b.z), (a.y + b.y) / 2, a.z - .018))
        return [(1 - t) ** 2 * a + 2 * t * (1 - t) * m + t * t * b for t in np.linspace(0, 1, n_top + n_low - 1)]
    m = Vector((q.x + (q.x - b.x) * .25 * (1 - k), a.y + (q.y - a.y) * .45, a.z - .014)).lerp(a.lerp(q, .42) + Vector((0, -.012, .010)), back)
    top_ = [(1 - t) ** 2 * a + 2 * t * (1 - t) * m + t * t * q for t in np.linspace(0, 1, n_top)]
    low_ = [q.lerp(b, t) + out * (.010 * (1 - k) * 4 * t * (1 - t)) for t in np.linspace(0, 1, n_low)[1:]]
    return top_ + low_


def hood_grid(fine=True):
    cols, corner_ = hood_columns(fine)
    ks = [0 if i < 8 else min(1, .5 * smooth(8, corner_, i)) if i <= corner_ else 1 for i in range(len(cols))] if fine else [0 if i <= corner_ - 2 else .5 if i <= corner_ else 1 for i in range(len(cols))]
    n = (5, 7) if fine else (2, 3)
    return [skirt(a, b, k, *n) for (a, b), k in zip(cols, ks)], corner_


def front_column(n):
    """Where the cloth is drawn down onto the frame of the windscreen, from the seam out to the corner: n points."""
    return [FRONT_EDGE(.8 + .2 * t) for t in np.linspace(0, 1, n)]


def cap(fine=True, lower=0.0):
    """The roof between the seams, from the frame of the windscreen to the seam across."""
    rows = []
    us = np.linspace(-1, 1, 21 if fine else 5)
    for t in [0, .024, *np.linspace(0, 1, 17)[1:]] if fine else np.linspace(0, 1, 5):   # it rolls over the frame in the last 4 cm
        row = []
        for u in us:
            a = abs(float(u))
            f = FRONT_EDGE(a * .800)
            by, bz = BACK_AT(.551 * a)
            y = f.y + (by - f.y) * t
            s = on_hood_seam(min(max(y, -1.315), .285))
            x = s.x * a if 0 < t < 1 else (f.x if t == 0 else .551 * a)
            crown = MIDDLE(min(max(y, -1.34), .355))
            z = f.z if t == 0 else bz if t == 1 else crown + (s.z - crown) * a ** 2.2
            row.append(Vector((math.copysign(x, u), y, z - lower)))
        rows.append(row)
    return rows


def hood(parts):
    """The cloth outside, a lining inside, and the hole for the rear window through both."""
    grid, corner_ = hood_grid()
    right = sheet([front_column(len(grid[0]))] + grid, TIRE, (-1, 0, 0), "skirt")
    left = mirrored([right])[0]
    roof = sheet(cap(), TIRE, (0, 0, -1), "roof")
    shell_ = join("hood", [right, left, roof])
    bm = bmesh.new()
    bm.from_mesh(shell_.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=3e-3)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.z * f.calc_area() for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(shell_.data)
    bm.free()
    skin = Skin(shell_)
    thicken(shell_, .016)
    cut(shell_, [prism([tuple(p) for p in rounded(BACKLIGHT, .05, 5)], "y", -2.0, -1.10, TIRE)])
    finish(shell_, 40)
    parts.append(shell_)
    return skin, grid, corner_


BACKLIGHT = mirror_x([(0, 1.416, .5), (.30, 1.412, .3), (.446, 1.402, .055), (.458, 1.300, .3), (.470, 1.200, .3), (.480, 1.119, .055), (.30, 1.127, .3), (0, 1.131, .5)])


# --- The body -------------------------------------------------------------------------------

def wider(path, d=.028):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the flare."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.30, top_, p[1]))) for p in path]


def well():
    """The outline of the opening for the cabin, seen from above: inside the ledge of the doors, the foot of the hood and the seal of the windscreen."""
    front = [(x, SCREEN_AT.y(1, x) - .030) for x in np.linspace(0, .690, 9)]
    side = [(.722, .60), (.726, .30), (.726, -.90), (.712, -1.25), (.694, -1.45), (.655, -1.57), (.590, -1.645), (.40, -1.680), (0, -1.690)]
    half = front + side
    return half + [(-x, y) for x, y in half[-2:0:-1]]


def shell(parts, panes):
    hull = COACH.hull()
    skin = Skin(hull)
    cuts = tub(wider(ARCH_F), INNER) + tub(wider(ARCH_B), INNER)
    cuts += [COACH.room(-1.60, .72, .285, shelf=(-1.02, .72), close=True), prism(well(), "z", .90, 1.4, CABIN)]
    # A notch for the radiator shell, a hollow behind the lamps, and the pressed hollow around the rear number plate.
    cuts += [prism([(-.297, 2.194), (.297, 2.194), (.297, 2.60), (-.297, 2.60)], "z", .515, 1.20, TRIM)]
    cuts += [prism([(s * x, z) for x, z in badges.grown([tuple(q) for q in BEZEL], -.008)], "y", 2.205, 2.60, TIRE) for s in SIDES]
    cuts += [pocket(skin, FROM_BACK, rounded(PLATE_AT, .03, 4), .016, PAINT, .06, draft=.012, lift=.002)]
    carve(hull, cuts, None, under=-.9)
    blacken(hull, lambda c, n, z: c.z < .43 and abs(n.x) < .75 and (n.z < -.45 or c.y > 2.125 or c.y < -2.60))   # the slopes below the end panels, behind the bumpers
    parts.append(hull)
    return skin


# --- Tools of this car ------------------------------------------------------------------------

def side(y, z, d=0.0):
    """A point in the plane of the side windows, d metres outside it."""
    return Vector((on_side(z), y, z)) + SIDE * d


def joint(skin, pts, width=.0052, material=TIRE, lift=.0016, step=.015, crown=0.0):
    """A strip along points in space, each laid on the nearest place of the skin: for joints that run over the top and down an end."""
    hits = [skin.trees[0].find_nearest(p)[:2] for p in resample([Vector(p) for p in pts], step, False)]
    rows, look = [], Vector()
    for i, (p, nor) in enumerate(hits):
        a = (hits[min(i + 1, len(hits) - 1)][0] - hits[max(i - 1, 0)][0]).cross(nor).normalized() * width / 2
        rows.append([p - a + nor * lift] + ([p + nor * (lift + crown)] if crown else []) + [p + a + nor * lift])
        look -= nor
    o = sheet(rows, material, look)
    if sum(f.normal.dot(hits[min(f.vertices[0] // len(rows[0]), len(hits) - 1)][1]) for f in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def gap(skin, line, width=.0052, frame=SIDE_R, lift=.0016):
    return ribbon(skin, frame, line, width, TIRE, lift, step=.015)


def cone(points, radii, material, n=12, flat=1.0):
    """A round bar whose thickness changes. flat: its depth along the car, as a share of its width."""
    pts, rows = [Vector(p) for p in points], []
    for i, (p, r) in enumerate(zip(pts, radii)):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        s = t.cross(Vector((0, 1, 0))).normalized()
        u = t.cross(s)
        rows.append([p + (s * math.cos(a) + u * math.sin(a) * flat) * r for a in np.linspace(0, math.tau, n, False)])
    vs = [v for r in rows for v in r]
    fs = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(rows) - 1) for k in range(n)]
    return solid(make("cone", vs, fs + [list(range(n)), list(range((len(rows) - 1) * n, len(rows) * n))], material))


def slab(outline, z, thick, material=PAINT, round_=.010, slope=lambda p: 0.0):
    """A shelf seen from above: a flat top, a rounded edge and its front down to the underside."""
    line = [tuple(p[:2]) for p in outline]
    loops = []
    for d, h in ((-round_, 0), (-round_ * .45, -round_ * .18), (-round_ * .12, -round_ * .5), (0, -round_), (0, -thick), (-.02, -thick - .002)):
        ring_ = [Vector(p) for p in (badges.grown(line, d) if d else line)]
        loops.append([Vector((p.x, p.y, z + h + slope(p))) for p in ring_ + ring_[:1]])
    edge = sheet(loops, material, (0, 0, 0))
    mid = sum(loops[3], Vector()) / len(loops[3])
    if sum(p.normal.dot(p.center - mid) * p.area for p in edge.data.polygons) < 0:
        edge.data.flip_normals()
    v, f, _ = fill(badges.grown(line, -round_), .10)
    top_ = make("slab", [Vector((p.x, p.y, z + slope(p))) for p in v], f, material)
    if sum(p.normal.z * p.area for p in top_.data.polygons) < 0:
        top_.data.flip_normals()
    return [edge, top_]


# --- Windscreen and side windows ----------------------------------------------------------------

def seal_ring(d, n=6):
    """The outline of the windscreen's seal, d metres outside its edge, as (x, distance from the foot)."""
    (xh, yh, zh, _, _), (xf, yf, zf, _, _) = SCREEN_AT.lines[:2]
    far, lean = math.hypot(yf - yh, zh - zf), math.hypot(xf - xh, yf - yh, zh - zf) / math.hypot(yf - yh, zh - zf)
    half = [xf + (xh - xf) * v / far + d * lean for v in (-d, far + d)]
    low_, high = (r + d for r in SCREEN_AT.round)
    line = rounded([(-half[0], -d, low_), (half[0], -d, low_), (half[1], far + d, high), (-half[1], far + d, high)], .06, n)
    return resample(line, .06)


def windscreen(parts, panes, skin):
    def base(u):
        x = u * .728
        y = SCREEN_AT.y(1, x) + .024 + .010 * abs(u) ** 4
        return FROM_TOP.shoot(skin, (x, y))[0] - Vector((0, 0, .0006))

    def edge(t):
        return side(.618 - .333 * t, 1.029 + .365 * t, -.002)

    def brow(u):
        return FRONT_EDGE(u) + Vector((0, -.012, -.002))
    pane, sheet_, seals, at_ = framed_screen(SCREEN_AT, base, edge, brow, SCREEN_AT.seal, .021, .005)
    frame_skin = Skin(sheet_)
    thicken(sheet_, .012)
    panes.append(pane)
    parts += [sheet_, *seals]
    rows = []
    for d, h in ((.0075, -.003), (.0065, .0025), (.0015, .0045), (-.002, .001)):
        r = seal_ring(d)
        rows.append([at_(tuple(p), h) for p in r + r[:1]])
    parts.append(sheet(rows, TIRE, (0, -1, -.6)))
    # Two bright arms with black blades; both blades lie towards the car's right, as on every left-hand drive car.
    for pivot, knee, end, a, b in (((.245, .800, 1.080), (.330, .062), (.500, .096), (.712, .028), (.372, .068)), ((-.366, .771, 1.078), (-.262, .085), (-.045, .152), (.185, .124), (-.166, .110))):
        pivot = Vector(pivot)
        k, m = at_(knee, .017), at_(end, .016)
        parts += [turned([(-.016, .012), (.004, .0115), (.012, .0095), (.0145, .006), (.015, 0)], 12, RIM, pivot, (0, .35, 1)),
                  cone([pivot + Vector((0, .001, .012)), pivot.lerp(k, .35) + Vector((0, .004, .009)), k, m], (.0062, .0060, .0046, .0032), RIM, 6, .7), box(m, (.026, .010, .009), RIM, .002, 1)]
        line = [Vector(a).lerp(Vector(b), t) for t in np.linspace(0, 1, 9)]
        parts += [tube([at_(tuple(p), .0065) for p in line], .0034, TIRE, 5), tube([at_((p.x, p.y + .006), .0095) for p in line[1:-1]], .0026, TIRE, 4)]
    return at_, frame_skin


def flat_sheet(line, material, d=0.0, step=.16):
    """A sheet with this outline in the plane of the side windows."""
    v, f, _ = fill([Vector(p) for p in line], step, False)
    o = make("flat", [side(p.x, p.y, d) for p in v], f, material)
    if sum(p.normal.x * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def moulded(line, wide, high, material, d=0.0, closed=False):
    """A bright strip lying in the plane of the side windows, along points (y, z)."""
    pts = [Vector(p) for p in line]
    n, rows = len(pts), []
    for i in range(n + (1 if closed else 0)):
        i %= n
        a, b, c = pts[i - 1] if i or closed else pts[i], pts[i], pts[(i + 1) % n] if i < n - 1 or closed else pts[i]
        t1, t2 = (b - a).normalized() if a != b else (c - b).normalized(), (c - b).normalized() if c != b else (b - a).normalized()
        q = Vector((-t1.y - t2.y, t1.x + t2.x)).normalized()
        k = 1 / max(q.dot(Vector((-t1.y, t1.x))), .5)
        rows.append([side(*(b + q * (u * wide / 2 * k)), d + h) for u, h in ((-1, -.004), (-1, high * .6), (-.55, high), (.55, high), (1, high * .6), (1, -.004))])
    return sheet(rows, material, -SIDE)


QUARTER = [(.578, 1.050), (.299, 1.051), (.280, 1.372)]
DOOR_PANE = [(.251, 1.051), (.230, 1.384), (-.478, 1.377), (-.478, 1.049)]
REAR_PANE = [(-.526, 1.049), (-.529, 1.374), (-.695, 1.368), (-.920, 1.049)]


def windows(parts, panes):
    """Flat panes in bright frames: the fixed quarter light, the door's window and the one behind it, which both slide down."""
    right, clear = [], []
    clear.append(flat_sheet([(.606, 1.040), (.296, 1.040), (.272, 1.396)], GLASS, -.004))
    clear.append(flat_sheet([(.262, 1.040), (.240, 1.392), (-.490, 1.386), (-.490, 1.040)], GLASS, -.004))
    clear.append(flat_sheet([(-.516, 1.040), (-.518, 1.384), (-.690, 1.378), (-.930, 1.040)], GLASS, -.004))
    # The quarter light's own frame, then a pair of upright bars at both dividers.
    right.append(moulded([(.597, 1.046), (.279, 1.391)], .017, .006, RIM))
    right += [moulded([(.2885, 1.044), (.2680, 1.392)], .020, .007, RIM), moulded([(.2620, 1.044), (.2415, 1.392)], .021, .009, RIM)]
    right += [moulded([(-.4895, 1.044), (-.4900, 1.386)], .022, .009, RIM), moulded([(-.5150, 1.044), (-.5165, 1.386)], .020, .007, RIM)]
    right += [moulded([(.251, 1.3870), (-.10, 1.3890), (-.480, 1.3815)], .010, .008, RIM), moulded([(-.506, 1.3800), (-.692, 1.3735)], .009, .006, RIM), moulded([(-.692, 1.3750), (-.930, 1.045)], .010, .004, TIRE)]
    # The rail at the foot of the windows; its pieces meet at the door's joints. Behind them a dark seal under the edge of the hood.
    for a, b in ((.622, -.507), (-.513, -.972)):
        right.append(moulded([(a, 1.0375), ((a + b) / 2, 1.0375), (b, 1.0375)], .021, .009, RIM, .003))
    right.append(moulded([(.262, 1.3985), (-.10, 1.3995), (-.60, 1.3925), (-.704, 1.3850), (-.80, 1.262), (-.94, 1.065)], .016, .003, TIRE, -.002))
    parts += both(right)
    panes += both(clear)


# --- The flanks ----------------------------------------------------------------------------

FRONT_JOINT = [(.638, 1.026), (.648, 1.010), (.656, 1.0), (.665, .985), (.673, .970), (.678, .950), (.684, .920), (.690, .860), (.694, .750), (.696, .650), (.694, .450), (.690, .400), (.686, .362)]
REAR_JOINT = [(-.540, 1.026), (-.542, 1.010), (-.547, .985), (-.551, .950), (-.560, .890), (-.563, .800), (-.557, .650), (-.550, .550), (-.541, .450), (-.535, .400), (-.523, .362)]
SILL_Z = .3535


@badges.marked(1)
def flare(skin, path):
    """The rolled edge of a wheel arch: it stands 2 cm out of the flank and runs out over 8 cm. With it the car is as wide as its data sheet says.
    Marked like an emblem, or the version for 16 to 68 m makes a polygon of it."""
    shape = ((-.0010, -.050), (-.0015, .0120), (.0030, .0188), (.0110, .0210), (.026, .0172), (.045, .0090), (.063, .0027), (.080, -.0008))
    rows, pts = [], resample(path, .050, False)
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        row = []
        for u, h in shape:
            hit = SIDE_R.shoot(skin, p + out * max(u, .002))
            if hit:
                back = min(u - .002, 0)
                row.append(hit[0] + Vector((h, out.x * back, out.y * back)))
        if len(row) == len(shape):
            rows.append(row)
    ends = [[Vector((min(q.x, r[-1].x) - .004, q.y, q.z)) for q in r] for r in (rows[0], rows[-1])]   # closed at both feet
    return sheet(ends[:1] + rows + ends[1:], PAINT, SIDE_R.d)


def coachline(d):
    """The painted line under the pressed step, d metres above its middle; in front it turns down around the wing's corner."""
    pts = [Vector((WIDTH(y), y, STEP(y) + d)) for y in np.linspace(-2.592, 1.98, 90)]
    return pts + [Vector((WIDTH(p[0]), *p)) for p in smooth_line([(2.049 + d * .10, .7995 + d), (2.088 + d * .5, .7885 + d * .9), (2.120 + d * .8, .7710 + d * .6), (2.138 + d, .7510 + d * .3), (2.145 + d, .722)], 4)]


def handle(skin):
    """A long bar that tapers to a point in front, with a round push button under its rear end."""
    p = on(skin, SIDE_R)
    ys = [-.494, -.491, -.482, -.466, -.450, -.40, -.33, -.26, -.205, -.186]
    half = [.0040, .0090, .0112, .0112, .0088, .0080, .0070, .0056, .0042, .0018]
    out_ = [.012, .024, .029, .031, .029, .030, .029, .026, .020, .012]
    z = lambda y: .9000 + .0022 * smooth(-.40, -.48, y)
    grip = [[p(a, z(a) + h * u, 0) + Vector((o * k, 0, 0)) for u, k in ((-1, .45), (-1, .78), (-.62, .96), (0, 1.0), (.62, .96), (1, .78), (1, .45))] for a, h, o in zip(ys, half, out_)]
    parts = [sheet(grip, CHROME, SIDE_R.d), sheet([[r[0], r[-1]] for r in grip], TRIM, -SIDE_R.d)]
    for y, w_, h in ((-.474, .030, .019), (-.212, .022, .007)):
        a = p(y, z(y), .010)
        parts.append(box(a, (.026, w_, h), CHROME, .003, 2))
    at_, nor, _ = SIDE_R.shoot(skin, (-.478, .8705))
    parts += [turned([(-.002, .0150), (.0035, .0145), (.0050, .0125), (.0045, .0112)], 18, CHROME, at_, nor), turned([(.0040, .0108), (.0170, .0104), (.0190, .0088), (.0180, .0060), (.0170, 0)], 16, CHROME, at_, nor)]
    return parts


@badges.marked(1)
def mirror():
    """A chrome housing on a slim chrome foot, turned towards the driver."""
    mid, t = Vector((.866, .246, 1.106)), math.radians(30)
    along, ahead = Vector((math.cos(t), -math.sin(t), 0)), Vector((math.sin(t), math.cos(t), 0))
    line = rounded([(-.094, -.052, .020), (.094, -.049, .024), (.094, .049, .026), (-.094, .053, .022)], .02, 4)
    place = lambda p, k, d: mid + along * p.x * k + Vector((0, 0, p.y * k)) + ahead * d
    ring_ = lambda k, d: [place(p, k, d) for p in line + line[:1]]
    out = [sheet([ring_(k, d) for k, d in ((.965, -.014), (1, -.009), (1, .004), (.965, .018), (.86, .029), (.60, .037), (.25, .040), (.01, .040))], CHROME, -ahead),
           sheet([ring_(k, d) for k, d in ((.90, -.012), (.93, -.0165), (.965, -.0165), (.970, -.012))], TIRE, ahead)]
    v, f, _ = fill([p * .915 for p in line], .06)
    glass = make("mirror", [place(p, 1, -.0125) for p in v], f, REFLECTOR)
    if sum(p.normal.dot(ahead) * p.area for p in glass.data.polygons) > 0:
        glass.data.flip_normals()
    foot = Vector((.808, .262, .984))
    out += [glass, cone([foot + Vector((-.004, 0, -.010)), foot, foot + Vector((.010, .001, .026)), foot + Vector((.022, .003, .052)), foot + Vector((.030, .004, .078))], (.0245, .0240, .0190, .0140, .0120), CHROME, 14, 1.25),
            cone([foot + Vector((-.004, 0, -.012)), foot + Vector((.001, 0, .0035))], (.0275, .0268), TIRE, 14, 1.25)]
    return out


def door_gap(skin, line):
    """The joint of a door: up the flank as seen from the side, then over the round shoulder to the window, where a ray from the side only grazes the skin."""
    side_ = [p for p in smooth_line(line, 3) if p.y < .965]
    if side_[0].y > side_[-1].y:
        side_ = side_[::-1]
    pts = [SIDE_R.shoot(skin, p)[0] for p in side_]
    end, y1 = pts[-1], line[0][0]
    for k in np.linspace(0, 1, 9)[1:]:
        hit = FROM_TOP.shoot(skin, (end.x - .006 + (.752 - end.x + .006) * k, end.y + (y1 - end.y) * k))
        if hit and hit[0].z > pts[-1].z:
            pts.append(hit[0])
    return joint(skin, pts)


def flanks(parts, skin):
    # In front the lip ends behind the bumper: below it the wing is smooth.
    right = [flare(skin, [p for p in a if p[1] > (.440 if p[0] > 1.9 else .285)]) for a in (ARCH_F, ARCH_B)]
    right += [door_gap(skin, FRONT_JOINT), door_gap(skin, REAR_JOINT), gap(skin, [(.686, .3625), (.10, .3625), (-.523, .3625)], .004)]
    right += [joint(skin, coachline(d), .0034, ENAMEL, .0016, .042) for d in (.0036, -.0038)]
    right.append(strip(skin, SIDE_R, [(1.050, SILL_Z), (0, SILL_Z), (-1.120, SILL_Z)], .0135, .0065, RIM, .20))
    right += handle(skin) + mirror()
    parts += both(right)


PLATE_AT = [(-.284, .5640), (.284, .5640), (.284, .7300), (-.284, .7300)]


# --- Bonnet and boot --------------------------------------------------------------------------

BONNET = [(.0, .950), (.20, .955), (.38, .966), (.50, .968), (.60, .952), (.660, .936), (.694, .931), (.7005, .945), (.698, .985)]
BONNET_FRONT = [(.599, 2.04), (.594, 2.080), (.582, 2.112), (.562, 2.132), (.53, 2.144), (.50, 2.150), (.45, 2.159), (.40, 2.172), (.36, 2.184), (.335, 2.188), (.318, 2.186), (.306, 2.176), (.302, 2.160)]
LID = [(0, -1.905, 1.06), (.30, -1.907, 1.05), (.52, -1.905, 1.04), (.625, -1.905, 1.02), (.652, -1.915, 1.018), (.664, -1.945, 1.016), (.6640, -2.10, 1.0), (.6580, -2.30, .965), (.6510, -2.45, .930), (.6475, -2.55, .900), (.6460, -2.61, .868), (.6450, -2.64, .840),
       (.6440, -2.665, .800), (.6430, -2.675, .773), (.6350, -2.678, .7530), (.6150, -2.680, .7485), (.30, -2.682, .749), (0, -2.684, .750)]


def lids(parts, skin):
    top_line = smooth_line(BONNET, 3) + [Vector((JOINT_X(y), y)) for y in np.linspace(1.03, 2.0, 40)] + smooth_line(BONNET_FRONT, 3)
    parts += both([gap(skin, top_line, frame=FROM_TOP), joint(skin, smooth_line(LID, 4))])
    # The bright strip along the middle, and the slots of the air intake.
    parts.append(strip(skin, FROM_TOP, [(0, y) for y in np.linspace(.945, 2.202, 30)], .0125, .0050, RIM, .05))
    for s in SIDES:
        for i in range(44):
            x = .030 + i * .0101
            y = .930 - .034 * (x / .47) ** 2
            parts.append(ribbon(skin, FROM_TOP, [(s * x, y), (s * (x + .002), y - .034)], .0050, TIRE, .0012, step=.04))
        # The panel with the slots has a joint of its own.
        parts.append(ribbon(skin, FROM_TOP, [(s * .490, .966), (s * .487, .905), (s * .478, .868)], .0035, TIRE, .0012, step=.02))
    at_, nor, _ = FROM_TOP.shoot(skin, (0, .876))
    parts += [turned([(-.002, .014), (.004, .0135), (.007, .010), (.009, 0)], 14, RIM, at_, nor), box(at_ + Vector((0, .002, .010)), (.034, .008, .007), RIM, .002, 1)]
    at_, nor, _ = FROM_TOP.shoot(skin, (.765, 1.035))
    parts += [box(at_ + nor * .003, (.018, .034, .010), RIM, .004, 2), box(at_ + nor * .0085, (.011, .024, .004), TRIM, .0015, 1)]


# --- The face -------------------------------------------------------------------------------

EAVE, PEAK, OPEN_X, OPEN = .9180, .9815, .2790, (.5385, .8950)
BLADES, NOSE, PITCH = 11, .0025, .0252   # on each side: how many, where the first one begins and how far apart they are


def grille_y(x):
    return 2.3000 - .0130 * min(abs(x) / .286, 1) ** 1.6


def gable(x, eave=EAVE, peak=PEAK, half=.286):
    a = math.hypot(x, .010) - .010
    return peak - (peak - eave) * a / (half - .004)


def grille():
    """The radiator shell: a pediment over upright bars, its sides a little wider behind than in front."""
    out, rows = [], []
    us = [-1, -.985, -.90, -.70, -.45, -.20, -.07, -.025, 0, .025, .07, .20, .45, .70, .90, .985, 1]
    for u in us:
        xf, xr = .2865 * u, .2990 * u
        zf, yf, yr = gable(xf), grille_y(xf), 2.198 - .008 * abs(u)
        zr = .9900 - (.9900 - .9155) * (math.hypot(u, .035) - .035) / .9656
        rows.append([Vector(p) for p in ((xr, yr - .004, zr - .020), (xr, yr, zr), (xr * .5 + xf * .5, (yr + yf) / 2, (zr + zf) / 2 + .0008), (xf, yf - .0065, zf), (xf, yf - .0018, zf - .0016), (xf, yf, zf - .0060), (xf, yf, .8985), (xf, yf - .0012, OPEN[1]), (xf, yf - .055, OPEN[1]))])
    out.append(sheet(rows, CHROME, (0, -1, -.6)))
    for s in SIDES:
        rows = []
        for z in (EAVE - .001, .880, .70, .560, .5225):
            yf = grille_y(.286)
            rows.append([Vector((s * x, y, z)) for x, y in ((.2990, 2.186), (.2990, 2.190), (.2885, yf - .0060), (.2872, yf - .0016), (.2845, yf), (.2800, yf), (OPEN_X, yf - .0012), (OPEN_X, yf - .055))])
        out.append(sheet(rows, CHROME, (-s, -1, 0)))
    # The foot, the bars, and the dark behind them.
    foot = [Vector((x, grille_y(x), 0)) for x in np.linspace(-.286, .286, 9)]
    out.append(sheet([[p + Vector((0, d, z)) for d, z in ((-.055, OPEN[0]), (-.0015, OPEN[0]), (0, OPEN[0] - .002), (0, .5250), (-.002, .5225), (-.055, .5225))] for p in foot], CHROME, (0, -1, 0)))
    # The bars are blades: a narrow bright nose, and from it a bright side that runs back and outwards in two facets. The side towards the middle is dark. So the half of the
    # radiator nearer to the eye shows broad bars, the other one fine bright lines on black.
    # From 16 m on they are kept as they are, but for the black sides: simplified with the body, they would melt together.
    ends_ = ((.5400, .022), (.5470, .008), (.5600, 0), (.8960, 0))
    for s in SIDES:
        for k in range(BLADES):
            x = NOSE + PITCH * k
            y = grille_y(x) - .0095
            for prof, material, look in (((( .0002, -.0190), (-.0002, -.0012)), TIRE, (s, 0, 0)), (((-.0002, -.0012), (.0008, 0), (.0034, 0), (.0041, -.0012)), RIM, (-s * .3, -1, 0)), (((.0041, -.0012), (.0064, -.0062), (.0094, -.0150)), STEEL, (-s, -.5, 0))):
                out.append(badges.marked(2 if material == TIRE else 1)(sheet)([[Vector((s * (x + a), y + d - back, z)) for a, d in prof] for z, back in ends_], material, look))
    out.append(badges.marked(1)(sheet)([[Vector((x, grille_y(x) - .046, z)) for z in (.523, .900)] for x in np.linspace(-.285, .285, 5)], TIRE, (0, -1, 0)))
    out += badges.rolls(badges.Place((0, grille_y(0) + .0002, .9405), (0, 1, 0)), .0660)
    out += badges.spirit((0, 2.250, .9845), .120)
    return out


KEPT = badges.marked(1)   # what the version for 16 to 68 m simplifies only a little: the frames of the lamps, by which one knows the face


def fluted(rows, material, look, kind=0):
    """Pressed glass: strips two or three millimetres wide that differ by a few degrees only, smooth along their length. rows: a row of points along every edge between two strips.
    kind: how the version for 16 to 68 m treats it (`badges.marked`): 0 as a lamp, 1 kept as it is, 2 left out."""
    o, m = sheet(rows, material, look), len(rows[0])
    finish(o, 180)
    for e in o.data.edges:
        if e.vertices[0] // m == e.vertices[1] // m:
            e.use_edge_sharp = True
    if kind:
        o.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [kind] * len(o.data.polygons))
    return o


def clear(rows, look, angle=40):
    """Smooth clear glass, which the version for 16 to 68 m keeps."""
    o = badges.marked(1)(sheet)(rows, PRESSED, look)
    finish(o, angle)
    return o


def headlamp(at_, r, n=40, rows=4):
    """A domed glass, seen as its pale rim and, behind it, the bowl with the cap of its bulb. The flutes of the glass are pressed into the bowl's mirror: it shows the sky below
    and the dark street above, in fine upright streaks."""
    b = r - .0055
    ring_ = lambda q, d: [at_ + Vector((math.cos(a) * q, d, math.sin(a) * q)) for a in np.linspace(0, math.tau, 29)]
    grid = []
    for i in range(n + 1):
        u = (2 * i / n - 1) * .9995
        half = math.sqrt(1 - u * u)
        grid.append([at_ + Vector((u * b, -.006 - .46 * b * (1 - u * u - v * v * half * half) + .00004 * (1 if i % 2 else -1), v * half * b)) for v in np.linspace(-1, 1, rows + 1)])
    return [KEPT(turned)([(-.040, r + .0056), (-.004, r + .0070), (.004, r + .0049), (.006, r + .0014), (.002, r - .002)], 28, CHROME, at_, (0, 1, 0)), fluted(grid, LAMP, (0, -1, 0)),
            clear([ring_(r - .0005, .0015), ring_(r - .0022, .0048), ring_(b, .0062), ring_(b - .0006, -.0062)], (0, -1, 0)),
            turned([(-.0225, .0080), (-.0195, .0080), (-.0182, .0066), (-.0178, 0)], 10, RIM, at_, (0, 1, 0))]


def fog_lamp(at_, w, h, n=22):
    """An oblong lamp: a broad border of pale glass with rounded corners, and inside it a clear window, bowed at both ends, before a bright bowl.
    The bowl bends quickly above and below its middle: so it shows sky and street, and the fronts of the houses only as a narrow band, not as a chequered pattern."""
    p = lambda x, y, z: at_ + Vector((x, y, z))

    def outer(u, v, d=0.0):
        k = (abs(u) ** 8 + abs(v) ** 8) ** -.125 if max(abs(u), abs(v)) else 1
        return (w - d) * u * k * (1 - .035 * v * v), (h - d) * v * k

    def window(u, v):
        return (w - .0150) * u * (1 - .13 * v * v), (h - .0115) * v
    us, vs = (-1, -.93, -.78, -.4, 0, .4, .78, .93, 1), (-1, -.88, -.6, 0, .6, .88, 1)
    loop = [(u, -1) for u in us] + [(1, v) for v in vs[1:]] + [(u, 1) for u in us[-2::-1]] + [(-1, v) for v in vs[-2::-1]]
    steps = ((lambda q: outer(*q), -.0110), (lambda q: outer(*q), -.0025), (lambda q: outer(*q, .0025), 0), (lambda q: outer(*q, .0065), -.0002), (lambda q: outer(*q, .0075), -.0022), (lambda q: window(*q), -.0026), (lambda q: window(*q), -.0050))
    out = [clear([[p(f(q)[0], d, f(q)[1]) for q in loop] for f, d in steps], (0, -1, 0), 30), sheet([[p(outer(*q, i)[0], d, outer(*q, i)[1]) for q in loop] for i, d in ((.0010, -.0105), (.0030, -.0400))], TRIM, (0, -1, 0))]
    grid = []
    for i in range(n + 1):
        u = 2 * i / n - 1
        row = []
        for v in (-1, -.55, -.18, 0, .18, .55, 1):
            x, z = window(u * 1.01, v * 1.01)
            row.append(p(x, -.0045 - .028 * (1 - u * u) ** .8 * (1 - .80 * abs(v) ** 1.5) + .00003 * (1 if i % 2 else -1), z))
        grid.append(row)
    return out + [fluted(grid, REFLECTOR, (0, -1, 0)), turned([(-.0190, .0085), (-.0150, .0085), (-.0140, .0070), (-.0138, 0)], 10, RIM, at_, (0, 1, 0))]


def reversing_lamp(point):
    """Milky pressed glass with fine rings around its middle, held by two screws; a thin dark seal and hardly any chrome. point(u, v, d) lays it on the tail."""
    (x0, x1), (z0, z1) = (.394, .508), (.6190, .6760)
    xm, zm, w, h = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2

    def at_(u, v, k, d):
        q = (abs(u) ** 5 + abs(v) ** 5) ** -.2
        return point(xm + (w * k) * u * q, zm + (h - w + w * k) * v * q, d)
    us, vs = (-1, -.93, -.75, -.3, .3, .75, .93, 1), (-1, -.80, -.4, .4, .80, 1)
    loop = [(u, -1) for u in us] + [(1, v) for v in vs[1:]] + [(u, 1) for u in us[-2::-1]] + [(-1, v) for v in vs[-2::-1]]
    look = Vector(point(xm, zm, 0)) - Vector(point(xm, zm, .05))
    line = lambda k, d: [at_(u, v, k, d) for u, v in loop]
    out = [sheet([line(1.075, -.002), line(1.065, .0032), line(1.0, .0036)], TIRE, look), KEPT(sheet)([line(1.02, .0030), line(1.012, .0060), line(.98, .0055)], CHROME, look)]
    dome = lambda x, z: .0062 + .0075 * (1 - min(1, abs(x / w)) ** 3) * (1 - min(1, abs(z / h)) ** 3)
    glass = [line(.985, .0045)]
    for k in (.985, .94, .80, .5):
        glass.append([point(xm + x, zm + z, dome(x / max(k, .5) * k, z)) for x, z in ((w * k * u * q, (h - w + w * k) * v * q) for u, v, q in ((u, v, (abs(u) ** 5 + abs(v) ** 5) ** -.2) for u, v in loop))])
    glass.append([point(xm + p_[0] * .02, zm, dome(0, 0)) for p_ in loop])
    out.append(clear(glass, look, 50))
    rows = []
    for i, r in enumerate(np.linspace(.0060, .0225, 9)):
        rows.append([point(xm + math.cos(a) * r, zm + math.sin(a) * r, dome(math.cos(a) * r, math.sin(a) * r) + .0007 + .00005 * (1 if i % 2 else -1)) for a in np.linspace(0, math.tau, 19)])
    out.append(fluted(rows, PRESSED, look, 2))
    for k in SIDES:
        c = Vector(point(xm + k * (w - .0095), zm, dome(w - .0095, 0) - .0006))
        out.append(turned([(0, .0036), (.0012, .0032), (.0018, 0)], 8, RIM, c, -look))
    return out


BEZEL = [(.669, .815), (.662, .829), (.638, .845), (.597, .857), (.544, .863), (.472, .865), (.402, .862), (.354, .850), (.326, .832), (.314, .808), (.313, .778), (.322, .735), (.340, .691), (.364, .667), (.396, .655), (.429, .656), (.459, .663), (.4945, .667), (.531, .663),
         (.563, .656), (.592, .657), (.620, .669), (.643, .688), (.660, .713), (.670, .747), (.673, .786)]
LAMPS = ((.4120, .7430), (.5770, .7415))


def lamps():
    """Two round lamps under one chrome brow."""
    line = [tuple(p) for p in smooth_line(BEZEL + BEZEL[:1], 2)[:-1]]
    face = 2.2620

    def loop(d, y, brow=0.0, deep=0.0):
        """The outline d inside its edge, `brow` more of it at the top."""
        a, b = (badges.grown(line, -v) if v else line for v in (d, d + brow))
        pts = []
        for p, q in zip(a, b):
            p, q = Vector(p[:2]), Vector(q[:2])
            k = smooth(.790, .850, p.y)
            r = p.lerp(q, k)
            pts.append(Vector((r.x, y + deep * k, r.y)))
        return pts + pts[:1]
    rows = [loop(-.0005, face - .020), loop(0, face + .004), loop(.0020, face + .0080, .003, .001), loop(.0075, face + .0125, .012, .010), loop(.0110, face + .0130, .017, .014), loop(.0135, face + .0110, .019, .013), loop(.0150, face - .0056, .019, .004)]
    out = [KEPT(sheet)(rows, CHROME, (0, -1, 0))]
    # The satin panel with a round hole for each lamp. Seen from the front the car's right is on the left.
    out.append(badges.plate(badges.Place((0, face - .0065, 0), (0, 1, 0)), [[(-p.x, p.z) for p in loop(.0140, 0, .018)[:-1]]] + [badges.circle(.0790, 24, -x, z) for x, z in LAMPS], RIM, 0, .002))
    for x, z in LAMPS:
        at_ = Vector((x, face + .0040, z))
        out.append(turned([(-.012, .0812), (-.0072, .0810), (-.0064, .0780)], 24, TIRE, at_, (0, 1, 0)))
        out += headlamp(at_, .0705)
    out.append(box((.4945, face - .001, .6830), (.030, .010, .010), CHROME, .003, 2))
    return out


def brushes():
    """Between each pair of lamps a tiny plate with the maker's letters, and the brush that cleans them: cars for Europe and Australia had these, those for America did not.
    Both arms lean the same way, so they are not mirrored."""
    face, out = 2.2620, []
    y = face + .026
    for mid, pivot, knee, tip in ((.4970, .5160, .4915, .4820), (-.4920, -.4340, -.4905, -.5050)):
        out.append(box((mid, face - .001, .8010), (.0135, .0060, .0240), RIM, .0015, 1))
        out += badges.rr_pair(badges.Place((mid, face + .0022, .8010), (0, 1, 0)), .0170, TRIM, 0, .0004)
        root, bend, top_ = Vector((pivot, y - .004, .6120)), Vector((knee, y, .6620)), Vector((tip, y - .001, .8180))
        out += [turned([(-.012, .0165), (.002, .0160), (.008, .0120), (.016, .0115), (.018, .0090), (.018, 0)], 10, CHROME, (pivot, face, .6100), (0, 1, 0)),
                cone([root, bend, bend.lerp(top_, .12), top_], (.0046, .0040, .0036, .0032), RIM, 6)]
        low = bend.lerp(top_, .22)
        out += [sheet([[p + Vector((.0010, -.003, 0)), p + Vector((.0150, -.012, 0))] for p in (low, top_)], ENAMEL, look) for look in ((0, -1, 0), (0, 1, 0))]
    return out


FLASHER = [(.794, .736), (.791, .769), (.779, .791), (.763, .799), (.746, .791), (.735, .768), (.730, .739), (.730, .701), (.737, .663), (.754, .636), (.763, .632), (.772, .636), (.786, .663), (.793, .701)]


def glass_in(outline, zs, place, material, bulge, n=18):
    """Glass with fine upright flutes inside an outline, between the first and the last of the heights zs. place(x, z, d) puts a point on the car."""
    def grid(cols, relief, d):
        out = []
        for i in range(-1, cols + 2):   # the first and the last row are the edge of the glass, down to its frame
            u, row = min(max(i / cols, 0), 1), []
            if i in (-1, cols + 1):
                out.append([place(between(outline, z)[int(u)], z, -.006) for z in zs])
                continue
            for z in zs:
                x0, x1 = between(outline, z)
                row.append(place(x0 + (x1 - x0) * u, z, d + bulge * (1 - abs(2 * u - 1) ** 2.4) + relief * (1 if i % 2 else -1)))
            out.append(row)
        return out
    look = Vector(place(*outline[0][:2], 0)) - Vector(place(*outline[0][:2], .05))
    if material != PRESSED:
        return [fluted(grid(n, .00035, 0), material, look)]
    return [fluted(grid(n, .00018, .0006)[1:-1], material, look, 2), clear(grid(8, 0, 0), look)]


def flasher(skin):
    line = [tuple(p) for p in smooth_line(FLASHER + FLASHER[:1], 3)[:-1]]
    p = on(skin, FROM_FRONT)
    inner = [tuple(q) for q in badges.grown(line, -.0045)]
    low_, high = min(q[1] for q in inner) + .0006, max(q[1] for q in inner) - .0006
    out = [ribbon(skin, FROM_FRONT, badges.grown(line, .0035), .010, TIRE, .0008, True, .015), KEPT(ribbon)(skin, FROM_FRONT, line, .0100, CHROME, .0045, True, .015, .0035),
           KEPT(ribbon)(skin, FROM_FRONT, badges.grown(line, .0048), .0045, CHROME, .0022, True, .015)]
    place = lambda x, z, d: p(x, z, d + .0045)
    out += glass_in(inner, [.6950, .735, .762, .781, .790, high], place, AMBER, .011) + glass_in(inner, [low_, .645, .662, .6930], place, PRESSED, .011)
    x0, x1 = between(inner, .694)
    out.append(sheet([[p(x0 + (x1 - x0) * u, .694 + a, .0045 + .011 * (1 - abs(2 * u - 1) ** 2.4) + h) for a, h in ((-.0016, -.002), (-.0010, .0012), (.0010, .0012), (.0016, -.002))] for u in np.linspace(.02, .98, 9)], TRIM, (0, -1, 0)))
    for z in (.788, .645):   # a screw at the top and one at the foot
        x0, x1 = between(inner, z)
        out.append(turned([(0, .0034), (.0012, .0030), (.0018, 0)], 8, RIM, place((x0 + x1) / 2, z, .0115), place(.76, z, .05) - place(.76, z, 0)))
    return out


SHELF_F = [(.300, 2.170, .01), (.305, 2.338, .034), (.40, 2.342, .3), (.60, 2.334, .3), (.810, 2.316, .045), (.850, 2.238, .040), (.846, 2.130, .02)]


def front(parts, skin):
    parts += grille()
    right = lamps() + flasher(skin) + slab(rounded(SHELF_F, .02, 4), .5460, .032)
    # The dark seal where the shelf meets the front of the wings.
    p = on(skin, FROM_FRONT)
    right.append(sheet([[p(x, .5480 + a, d) for a, d in ((-.003, .006), (.0035, .004), (.0045, -.002))] for x in np.linspace(.303, .800, 18)], TIRE, (0, -1, 0)))
    parts += both(right) + brushes()
    # The bright tray under the grille, and the dark between shelf and bumper.
    parts.append(sheet([[Vector((x, y, z)) for y, z in ((2.200, .521), (2.330, .515), (2.340, .505))] for x in (-.304, 0, .304)], CHROME, (0, 0, -1)))
    bumper(parts, True)
    # The black dam below with two oblong lamps.
    half = [(.755, 1.960), (.752, 2.030), (.715, 2.092), (.620, 2.130), (.40, 2.150), (0, 2.160)]
    parts.append(wrap(plan(half, 3), [(.405, .050), (.400, .008), (.340, 0), (.250, -.006), (.222, -.004), (.214, .006), (.214, .045), (.300, .060)], TIRE))
    lamp_ = [box((.545, 2.184, .3100), (.150, .060, .080), TRIM, .012, 1)] + fog_lamp(Vector((.545, 2.2515, .3100)), .0790, .0450)
    parts += both(lamp_)


# Seen from above: the middle piece from the joint to the middle of the car, and the corner pieces, which bend twice within four centimetres and then run straight along the wing.
BEAM_F = [(.7960, 2.3270), (.6300, 2.3490), (.3200, 2.3730), (0, 2.3850)]
BEAM_B = [(.7440, -2.7590), (.6300, -2.7770), (.3200, -2.8120), (0, -2.8260)]
CORNER_F = [(.7960, 2.3270), (.8320, 2.3070), (.8620, 2.2620), (.8880, 2.0050)]
CORNER_B = [(.7440, -2.7590), (.7720, -2.7460), (.7930, -2.7210), (.8000, -2.6880), (.8600, -2.3720)]
# The section as (height, how far inside the lower edge of the bevel): an upright face that leans in towards its foot, and a steep flat bevel above it, with narrow rounded edges between.
BEAM = [(.5140, .100), (.5140, .0215), (.5118, .0160), (.4800, .0012), (.4755, .0002), (.4040, .0120), (.3990, .0165), (.3990, .100)]


def mitred(path, d):
    """A path seen from above, moved d towards the middle of the car, its corners kept sharp."""
    out = []
    for i, p in enumerate(path):
        ns = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if a >= 0 and b < len(path):
                e = (Vector(path[b]) - Vector(path[a])).normalized()
                q = Vector((-e.y, e.x))
                ns.append(q if q.dot(-p) > 0 else -q)
        m = sum(ns, Vector((0, 0)))
        out.append(p + m * (d / m.dot(ns[0])))
    return out


def beam(path, section, joints, proud=0.0):
    """A black bar with flat faces and crisp edges along a path. joints: the rings (0, -1) that meet the next piece; the others are free ends, cut back over and under their longest point."""
    path, m = [Vector(p[:2]) for p in path], len(section)
    s, n = math.copysign(1, path[0].y), len(path)
    rows = [[] for _ in path]
    for z, d in section:
        line = mitred(path, d - proud)
        for i in joints:   # the joint leans outwards on the bevel, the same way for both pieces
            line[i] = path[i] + (d - proud) * Vector((math.copysign(.9, path[i].x), -1.3 * s))
        if d > .05:        # far inside it would fold over in the bends
            line = [Vector((p.x * .86, p.y - s * .075 * smooth(*((2.03, 2.25) if s > 0 else (2.36, 2.62)), abs(p.y)))) for p in path]
        for row, q in zip(rows, line):
            row.append(Vector((q.x, q.y, z)))
    for i, j in ((0, 1), (-1, -2)):
        for a, b in zip(rows[i], rows[j]):
            a += (b - a).normalized() * (.0014 if i in joints else CUT_BACK(a.z))
    fs = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)]
    o = solid(make("beam", [v for r in rows for v in r], fs + [list(range(m)), list(range((n - 1) * m, n * m))], TIRE))
    finish(o, 8.5)
    return o


CUT_BACK = table((.399, .036), (.420, .022), (.440, .009), (.470, 0), (.4800, .001), (.5118, .010), (.514, .020))   # the free ends are longest at the edge between face and bevel


def bumper(parts, ahead):
    """A black beam in three pieces with a bevel along the upper edge; in the middle a chrome strip covers the upper part of the bevel."""
    half, corner_ = (BEAM_F, CORNER_F) if ahead else (BEAM_B, CORNER_B)
    line = plan(half, 2)
    parts.append(beam(line, BEAM, (0, -1)))
    parts += [beam([(s * x, y) for x, y in corner_], BEAM, (0,), .0016) for s in SIDES]
    # The strip's ends are cut where the corner pieces begin.
    strip_ = [(.5130, .098), (.5200, .090), (.5225, .060), (.5205, .034), (.5140, .0180), (.5030, .0085), (.4935, .0032), (.4895, .0024), (.4885, .0062), (.5000, .098)]
    k = math.copysign(INNER_AT, line[0].y)
    inner = [Vector((p.x, p.y - k)) for p in line]
    for i in (0, -1):
        inner[i] = Vector((line[i].x + math.copysign(.9 * INNER_AT, line[i].x), line[i].y - 1.3 * k))
    parts.append(wrap(line, lambda p, i, n: [(z, d if 0 < i < n - 1 else min(d, .030)) for z, d in strip_], CHROME, True, None, inner))
    if ahead:
        parts += number_plate(Vector((0, 2.3990, .3900)), False, TRIM, PLATE, (.500, .108), label=PLATE_TEXT)


INNER_AT = .10


# --- The tail -------------------------------------------------------------------------------

LAMP_OUT = [(.740, -2.590, .9115), (.7620, -2.603, .9085), (.7755, -2.609, .895), (.7820, -2.611, .880), (.7840, -2.616, .860), (.7850, -2.635, .820), (.7840, -2.653, .780), (.7790, -2.666, .740), (.7730, -2.680, .700), (.7630, -2.691, .670), (.7490, -2.696, .655)]
LAMP_IN = [(.740, -2.592, .9110), (.7250, -2.610, .9075), (.7160, -2.627, .896), (.7100, -2.651, .880), (.7080, -2.666, .860), (.7050, -2.681, .820), (.7060, -2.692, .780), (.7090, -2.702, .740), (.7140, -2.713, .700), (.7220, -2.712, .670), (.7440, -2.703, .6555)]
SHELF_B = [(.806, -2.560, .02), (.814, -2.630, .02), (.812, -2.702, .035), (.710, -2.757, .2), (.40, -2.780, .3), (0, -2.790, .3)]


def tail_lamp():
    zs = [.9110, .9030, .885, .850, .8110, .8090, .770, .730, .690, .672, .6580]
    out_, in_ = ([Curve(*[(p[2], p[i]) for p in line]) for i in (0, 1)] for line in (LAMP_OUT, LAMP_IN))
    us, ribs = np.linspace(0, 1, 11), np.linspace(0, 1, 25)

    def at_(u, z, d):
        a, b = Vector((in_[0](z), in_[1](z), z)), Vector((out_[0](z), out_[1](z), z))
        n = Vector((a.y - b.y, b.x - a.x, 0)).normalized()
        n = -n if n.y > 0 else n
        wide = (b - a).length
        return a.lerp(b, u) + n * (d + min(.016, wide * .30) * (1 - abs(2 * u - 1) ** 2.2))
    out = []
    for part, material in (((0, 5), AMBER), ((5, len(zs)), TAIL)):
        relief = .00016 if material == AMBER else .00007   # upright ribs, clear in the amber glass and faint in the red one
        out.append(fluted([[at_(u, z, .0060 + relief * (1 if i % 2 else -1)) for z in zs[part[0]:part[1]]] for i, u in enumerate(ribs)], material, (0, 1, 0)))
    out.append(sheet([[at_(u, .8100 + a, .0060 + h) for a, h in ((-.0016, -.002), (-.0010, .0010), (.0010, .0010), (.0016, -.002))] for u in us], TRIM, (0, 1, 0)))
    # The frame: broad and bright outside, a thin edge inside.
    for line, wide, h in ((LAMP_OUT, .0105, .0085), (LAMP_IN, .0045, .0040)):
        pts, other = smooth_line(line, 3), smooth_line(LAMP_IN if line is LAMP_OUT else LAMP_OUT, 3)
        rows = []
        for p, q in zip(pts, other):
            s = (p - q)
            s = s.normalized() if s.length > 1e-4 else Vector((0, 0, 1))
            n = Vector((.45, -1, 0)).normalized()
            rows.append([p + s * a * wide + n * d for a, d in ((-.65, .002), (-.60, h * .8), (-.20, h), (.25, h * .75), (.35, -.004))])
        out.append(KEPT(sheet)(rows, CHROME, (-.45, 1, 0)))
    # The round reflector lies flush in the foot of the glass.
    ringed = lambda r, d: [at_(.50 + r * math.cos(a) / .058, .6945 + r * math.sin(a), d) for a in np.linspace(0, math.tau, 21)]
    out += [sheet([ringed(r, d) for r, d in ((.0262, .0055), (.0258, .0078), (.0240, .0082), (.0228, .0066))], TAIL, (0, 1, 0)), sheet([ringed(r, d) for r, d in ((.0230, .0068), (.0120, .0072), (.0005, .0074))], RED, (0, 1, 0))]
    return out


def tail(parts, skin):
    back = on(skin, FROM_BACK)
    right = tail_lamp()
    right += reversing_lamp(lambda u, v, d: back(u, v, d))
    parts += both(right)
    shelf = SHELF_B[:-1] + SHELF_B[-1:] + [(-p[0], *p[1:]) for p in SHELF_B[-2::-1]]
    parts += slab(rounded(shelf, .02, 4), .5480, .030)
    parts.append(sheet([[back(x, .5500 + a, d) for a, d in ((-.003, .006), (.0035, .004), (.0045, -.002))] for x in np.linspace(-.780, .780, 41)], TIRE, (0, 1, 0)))
    bumper(parts, False)
    # The boot's handle with its lock, and the car's name on a bright plate.
    rows = []
    for x in np.linspace(-.137, .137, 25):
        t = abs(x) / .137
        z = .8590 - .0015 * t
        boss = smooth(.058, .034, abs(x))
        up, down, o = .0070 * (1 - .25 * t ** 3), .0080 * (1 - .25 * t ** 3) + .0200 * boss, .010 + .026 * (1 - t ** 9) + .009 * boss
        rows.append([back(x - .006, z - down, .002), back(x - .006, z - down, o * .72), back(x - .006, z - down * .6, o), back(x - .006, z + up * .4, o), back(x - .006, z + up, o * .8), back(x - .006, z + up, .002)])
    parts.append(sheet(rows, CHROME, (0, 1, 0)))
    c = back(-.004, .8500, .0450)
    parts += [turned([(-.004, .0135), (.0022, .0130), (.0032, .0105), (.0014, .0090)], 18, CHROME, c, (0, -1, 0)), turned([(.0010, .0092), (.0028, .0080), (.0028, 0)], 12, RIM, c, (0, -1, 0)), box(c + Vector((0, -.003, 0)), (.0016, .0015, .009), TRIM)]
    parts += badges.corniche(badges.spot(skin, FROM_BACK, (.3785, .8260)), .1700, .0385)
    # The number plate in its hollow and the painted lamp under it.
    parts += number_plate(back(0, .6520, .004), True, TRIM, PLATE, (.500, .108), label=PLATE_TEXT)
    parts.append(box(back(0, .5700, .006), (.310, .050, .026), PAINT, .008, 2))
    # Two red lamps under the bumper, and the ends of the exhaust.
    for s in SIDES:
        parts += [badges.marked(1)(box)((s * .430, -2.705, .3600), (.112, .030, .052), RED, .006, 1), box((s * .430, -2.690, .3720), (.122, .030, .084), TRIM, .006, 1)]
        parts += [tube([(s * .60, -2.20, .300), (s * .655, -2.45, .330), (s * .678, -2.58, .347)], .0285, STEEL, 10),
                  turned([(-.200, .0290), (-.0010, .0290), (0, .0284), (0, .0268), (-.0010, .0262)], 16, STEEL, (s * .681, -2.763, .349), (0, -1, 0)),
                  turned([(-.0008, .0263), (-.009, .0262), (-.035, .0255), (-.110, .0190), (-.160, 0)], 16, TIRE, (s * .681, -2.763, .349), (0, -1, 0))]
    # The flap of the tank on the left rear deck, between the hood's foot and the lid (cars from 1979 on).
    line = rounded([(-.703, -1.755, .012), (-.699, -1.855, .022), (-.552, -1.880, .022), (-.553, -1.806, .012)], .02, 4)
    parts.append(ribbon(skin, FROM_TOP, line, .0042, TIRE, .0014, True, .02))


# --- The hood's trim ---------------------------------------------------------------------------

def hood_trim(parts, panes, skin, grid, corner_):
    """Glass, seams and the piping at the foot of the cloth."""
    line = rounded(BACKLIGHT, .05, 5)
    pane, seal = glaze(skin, FROM_BACK, line, .020, None, .12, .010, rubber=TRIM)
    panes.append(pane)
    parts += seal
    lift = Vector((0, 0, .0015))
    seam_ = [r[0] for r in grid]
    right = [tube([p + Vector((0, 0, .0010)) for p in smooth_line([FRONT_EDGE(.8), seam_[0], *seam_[2:corner_:3], seam_[corner_]], 4)], .0034, TRIM, 5)]
    # The seam that runs down each rear corner, and the piping around the foot.
    right.append(tube([p for p in grid[corner_]], .0034, TRIM, 5))
    foot = [r[-1] for r in grid[11:]]
    right.append(tube([p + Vector((0, 0, .0045)) for p in foot], .0050, TIRE, 6))
    parts += both(right)
    parts.append(tube([Vector((x, BACK_AT(x)[0], BACK_AT(x)[1] + .001)) for x in np.linspace(-.548, .548, 17)], .0034, TRIM, 5))
    # The seam across runs on around the corner and ends on the side; another one runs down on each side of the rear window.
    tail_ = [Vector((.551, -1.315, 1.446)).lerp(Vector((.634, -1.284, 1.414)), t) for t in np.linspace(0, 1, 6)]
    tail_ = [(skin.hit(p + Vector((.3, -.1, .3)), Vector((-.3, .1, -.3)).normalized()) or [p])[0] for p in tail_]
    parts += both([tube(tail_, .0036, TIRE, 5)])
    for s in SIDES:
        hits = [FROM_BACK.shoot(skin, (s * (.470 + .040 * t), 1.408 - .322 * t)) for t in np.linspace(0, 1, 7)]
        parts.append(tube([h[0] - Vector((0, .0008, 0)) for h in hits if h], .0028, TRIM, 5))
    # Press studs hold it to the body.
    for i in (15, 17, 19, 22, 24):
        if i < len(grid):
            p = grid[i][-1].lerp(grid[i][-2], .20)
            out = (grid[i][-2] - Vector((0, -1.0, grid[i][-2].z))).normalized()
            for s in SIDES:
                parts.append(turned([(0, .0065), (.0025, .0060), (.0040, .0035), (.0042, 0)], 8, RIM, Vector((s * p.x, p.y, p.z)) + Vector((s * out.x, out.y, 0)) * .002, Vector((s * out.x, out.y, .25))))


# --- Wheels, cabin ----------------------------------------------------------------------------

def wheel():
    """A deep satin rim, a dark gap, and a large domed cover of brushed steel whose rolled edge stands proud; in its middle a black disc in a bright ring. The tyre has a narrow cream ring."""
    tire = [(.0880, .2215, TIRE), (.0930, .2255, TIRE), (.0968, .2415, IVORY), (.0990, .262, TIRE), (.0985, .288, TIRE), (.090, .312, TIRE), (.076, .3315, TIRE), (.060, .3412, TIRE), (.032, RADIUS, TIRE), (.0275, .3380, TIRE), (.023, RADIUS, TIRE),
            (-.062, .3405, TIRE), (-.080, .2070, TIRE)]
    cover = [(.0975, .0500, BLACK), (.1015, .0535, CHROME), (.1008, .0590, CHROME), (.0948, .0672, CHROME), (.0885, .0990, RIM), (.0808, .1310, RIM), (.0822, .1345, CHROME), (.0808, .1382, CHROME), (.0755, .1398, CHROME),
             (.0480, .1400, RIM), (.0300, .1440, TIRE), (.0280, .1680, TIRE)]
    rim = [(.0310, .1735, RIM), (.0705, .1835, RIM), (.0780, .1910, CHROME), (.0790, .1990, CHROME), (.0755, .2070, CHROME), (.0720, .2078, TIRE)]
    parts = [spin([(.0975, 0, None), *cover, *rim, *tire], 24), spin([(-.070, .219, None), (-.064, 0, TIRE)], 10)]   # closes the inner side: one looks at it from behind and from below
    parts += badges.rolls_hub(badges.Place((.0976, 0, 0), (1, 0, 0)), .0500)
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts):
    """Leather seats, a two-spoke wheel with the gear selector on its column, and a dashboard with a broad face from door to door."""
    new = []
    seats(new, SEAT_AT, 5)
    for o in new[-3:]:     # the gear lever on the floor of the other cars
        bpy.data.objects.remove(o)
    del new[-3:]
    steering(new, SEAT_AT, [math.pi * 7 / 6, math.pi * 11 / 6])
    new.append(cone([(-.352, .330, .850), (-.262, .285, .945), (-.222, .262, .985)], (.0060, .0052, .0085), CHROME, 8))
    face = .420
    new += [box((0, face + .165, .953), (1.380, .400, .062), CABIN, .026, 2), box((0, face + .080, .862), (1.360, .160, .132), SEAT, .010, 1), box((0, face + .075, .762), (1.360, .200, .080), CABIN, .030, 1),
            box((0, face + .030, .645), (.270, .190, .190), CABIN, .024, 1), box((.030, face - .002, .872), (.190, .012, .042), TRIM, .003, 1), box((.420, face - .002, .826), (.400, .006, .006), RIM, .001, 1),
            box((0, -.32, .300), (1.366, 2.1, .02), CABIN), box((0, -1.52, .930), (1.242, .440, .024), CABIN, .008, 1)]
    for x, r in ((-.615, .036), (-.485, .046), (-.360, .046), (-.215, .036), (.185, .034)):
        ring_ = turned([(0, r + .004), (.005, r + .003), (.006, r - .003), (.001, r - .006)], 12, RIM, (x, face, .866), (0, -1, 0))
        new += [ring_, turned([(.0015, r - .004), (.0015, 0)], 12, TRIM, (x, face, .866), (0, -1, 0))]
    parts += new + looking_glass(.300, 1.330, (0, 1.420))


# --- The light versions -------------------------------------------------------------------------

def quad(a, b, c, d, material, look):
    return sheet([[Vector(a), Vector(b)], [Vector(d), Vector(c)]], material, look)


def traffic(level):
    """The whole car for the distance: body and hood from the same lines, and the things one knows it by."""
    near = level == "far"
    if near:
        stations = [REAR, -2.58, -2.40, -2.0, -1.55, -1.22, -1.0, -.82, .60, 1.05, 1.60, 1.95, 2.14, 2.225, FRONT]
    else:
        stations = [REAR, -2.45, -1.95, -1.35, -.90, .60, 1.30, 2.02, FRONT]
    parts, hull = light(COACH, level, stations, [a[::2] + a[-1:] for a in (ARCH_F, ARCH_B)] if near else (ARCH_F, ARCH_B), [], (), INNER + .01, None)
    # The hood: the same grid with fewer columns. One pane each for the windows.
    grid, _ = hood_grid(False)
    grid[0] = front_column(len(grid[0]))
    if not near:   # the columns at both ends of the windows, at the corner and in the middle of the back carry its shape
        grid = [[r[0], r[2], r[-1]] for r in (grid[k] for k in (0, 2, 5, 7, 9, 11, len(grid) - 1))]
    right = [sheet(grid, TIRE, (-1, 0, 0), "skirt")]
    roof = cap(False)
    under = .012 if near else .020   # its edges reach under the skirt, or the sky shows between their coarse facets
    for row in roof[1:]:
        for e in (row[0], row[-1]):
            e += Vector((math.copysign(under, e.x), 0, -.7 * under))
    for e in roof[-1]:
        e += Vector((0, -under, -.7 * under))
    parts.append(sheet(roof if near else roof[::2], TIRE, (0, 0, -1), "roof"))
    # A darker rear window lies on the cloth.
    skin = Skin(right[0], parts[-1])
    xs = np.linspace(-.462, .462, 5)
    face_ = [[(FROM_BACK.shoot(skin, (abs(x) * (1 - .05 * k), 1.128 + .276 * k)) or [None])[0] for k in (0, .5, 1)] for x in xs]
    if all(q is not None for r in face_ for q in r):
        parts.append(sheet([[Vector((math.copysign(q.x, x), q.y - (.010 if near else .024), q.z + (.006 if near else .014))) for q in r] for r, x in zip(face_, xs)], GLASS, (0, 1, -.6)))
    right.append(sheet([[side(.604, 1.036), side(.276, 1.394)], [side(-.50, 1.036), side(-.50, 1.392)], [side(-.945, 1.036), side(-.700, 1.388)]], GLASS, -SIDE))
    (xh, yh, zh, bh, rh), (xf, yf, zf, bf, rf) = SCREEN_AT.lines[:2]
    us = np.linspace(-1, 1, 7 if near else 5)
    foot = [Vector((u * xf, yf + bf * (1 - u * u), zf + rf * (1 - u * u))) for u in us]
    head = [Vector((u * xh, yh + bh * (1 - u * u), zh + rh * (1 - u * u))) for u in us]
    parts.append(sheet([[a.lerp(b, .05), a.lerp(b, .97)] for a, b in zip(foot, head)], GLASS, (0, -1, -.6)))
    parts.append(sheet([[a.lerp(b, .97) + Vector((0, .003, .003)), b + Vector((0, 0, .006)), FRONT_EDGE(u) + Vector((0, -.02, .004))] for a, b, u in zip(foot, head, us)], CHROME if near else PAINT, (0, -.5, -1)))
    parts.append(sheet([[a + Vector((0, .030, -.022)), a + Vector((0, .010, .006)), a.lerp(b, .06) + Vector((0, .003, .004))] for a, b in zip(foot, head)], CHROME, (0, -1, -.6)))
    right.append(sheet([[foot[-1].lerp(foot[-2], .10) + Vector((0, .006, .006)), foot[-1] + Vector((.002, .010, -.02)), side(.600, 1.020, .003)], [head[-1].lerp(head[-2], .10) + Vector((0, .004, .006)), head[-1], side(.270, 1.396, .003)]], PAINT, (-1, -.6, 0)))
    # Bright trim: the rail under the windows, the two pairs of bars, the strip on the sill.
    bar = lambda y0, z0, y1, z1, w_, d=.006: quad(side(y0 - w_, z0, d), side(y0 + w_, z0, d), side(y1 + w_, z1, d), side(y1 - w_, z1, d), RIM, -SIDE)
    right += [bar(.274, 1.045, .254, 1.392, .020), bar(-.502, 1.045, -.503, 1.386, .022), quad(side(.622, 1.026, .008), side(-.972, 1.026, .008), side(-.972, 1.050, .008), side(.622, 1.050, .008), RIM, -SIDE)]
    band = lambda line, h, material, lift: decal(hull, SIDE_R, [(y, z - h) for y, z in line] + [(y, z + h) for y, z in line[::-1]], material, lift)
    right.append(band([(1.045, SILL_Z), (-1.115, SILL_Z)], .008, RIM, .007))
    if near:
        for a, b in ((2.02, .70), (.70, -.80), (-.84, -1.45), (-1.45, -2.52)):
            right.append(band([(y, STEP(y)) for y in np.linspace(a, b, 5)], .0045, ENAMEL, .005))
        right.append(quad((.905, -.494, .893), (.905, -.186, .897), (.905, -.186, .904), (.905, -.494, .909), CHROME, (-1, 0, 0)))
    right.append(box((.866, .246, 1.106), (.180, .055, .104), CHROME, 0, rot=(0, 0, -math.radians(30))))
    # The radiator: a gabled block, dark in front, with some of its bars.
    line = [(-.2865, .5225), (.2865, .5225), (.2880, EAVE), (.0, PEAK), (-.2880, EAVE)]
    block = [[Vector((x * k, y, z)) for x, z in line + line[:1]] for y, k in ((2.180, 1.035), (2.293, 1))]
    parts.append(sheet(block, CHROME, (0, 0, -1)))
    if sum((p.center - Vector((0, 2.24, .75))).dot(p.normal) * p.area for p in parts[-1].data.polygons) < 0:
        parts[-1].data.flip_normals()
    parts.append(make("front", [Vector((x, 2.293, z)) for x, z in line], [[0, 1, 2, 3, 4]], CHROME))
    if parts[-1].data.polygons[0].normal.y < 0:
        parts[-1].data.flip_normals()
    parts.append(quad((-.277, 2.297, .541), (.277, 2.297, .541), (.277, 2.297, .894), (-.277, 2.297, .894), TIRE, (0, -1, 0)))
    n = 13 if near else 7
    for k in range(n):
        x, h = -.277 + .554 * (k + .5) / n, .0085 if near else .015
        parts.append(quad((x - h, 2.301, .545), (x + h, 2.301, .545), (x + h, 2.301, .892), (x - h, 2.301, .892), RIM, (0, -1, 0)))
    # Her silhouette: a leaning body and two raised wings.
    if near:
        parts.append(cone([(0, 2.25, .985), (0, 2.25, 1.004), (0, 2.249, 1.030), (0, 2.262, 1.066), (0, 2.283, 1.074)], (.022, .010, .007, .009, .004), CHROME, 5))
        for k in SIDES:
            for look in ((-k, 0, 0), (k, 0, 0)):
                parts.append(quad((0, 2.262, 1.060), (k * .029, 2.224, 1.104), (k * .020, 2.224, 1.076), (0, 2.246, 1.046), CHROME, look))
    else:
        parts.append(cone([(0, 2.250, .985), (0, 2.246, 1.090)], (.016, .008), CHROME, 3))
    # Lamps: a chrome block with two round glasses, and the flasher on the corner of the wing.
    bezel = [(.316, .790), (.345, .685), (.400, .655), (.592, .655), (.655, .700), (.672, .800), (.610, .855), (.350, .850)]
    right.append(prism(bezel, "y", 2.200, 2.284, CHROME))   # as far ahead as the real brow, or its shadow lets the sun through
    right.append(quad((.352, 2.2865, .680), (.632, 2.2865, .680), (.655, 2.2865, .822), (.345, 2.2865, .822), TIRE, (0, -1, 0)))
    for x, z in LAMPS:
        right.append(turned([(0, .072), (.012, 0)], 10 if near else 7, LAMP, (x, 2.287, z), (0, 1, 0)))
    flash = [(.733, .665), (.763, .634), (.790, .665), (.794, .736), (.779, .791), (.746, .791), (.731, .736)]
    right.append(decal(hull, FROM_FRONT, flash, AMBER, .008))
    # Tail lamps, reversing lamps.
    for za, zb, material in ((.655, .810, TAIL), (.810, .911, AMBER)):
        rows = []
        for z in (za, (za + zb) / 2, zb):
            a, b = (Vector((float(np.interp(z, [q[2] for q in line_[::-1]], [q[0] for q in line_[::-1]])), float(np.interp(z, [q[2] for q in line_[::-1]], [q[1] for q in line_[::-1]])), z)) for line_ in (LAMP_IN, LAMP_OUT))
            m = (a + b) / 2 + Vector((.008, -.020, 0))
            rows.append([a + Vector((-.004, -.002, 0)), m, b + Vector((.006, 0, 0))])
        right.append(sheet(rows, material, (-.3, 1, 0)))
    if near:
        right += [box((.451, REAR - .004, .6475), (.112, .030, .056), REFLECTOR), decal(hull, FROM_BACK, [(.297, .809), (.460, .809), (.460, .843), (.297, .843)], RIM, .006)]
        parts.append(box((-.005, -2.692, .858), (.260, .020, .018), CHROME))
    # Shelves and bumpers.
    for ahead in (True, False):
        s_ = 1 if ahead else -1
        if ahead:
            right.append(prism([(.300, 2.16), (.303, 2.338), (.790, 2.318), (.848, 2.238), (.846, 2.12)], "z", .505, .546, PAINT))
        else:
            half = [(.804, -2.58), (.811, -2.70), (.710, -2.757), (0, -2.790)]
            parts.append(prism(half + [(-x, y) for x, y in half[-2::-1]], "z", .510, .548, PAINT))
        half = [(.887, 2.012), (.862, 2.262), (.832, 2.307), (.796, 2.327), (0, 2.385)] if ahead else [(.859, -2.378), (.800, -2.688), (.779, -2.740), (.744, -2.759), (0, -2.826)]
        line = plan(half, 0)
        inner = [Vector((p.x * (1 - .10 * min(1, abs(p.x) / .6)), p.y - s_ * .09 * min(1, max(0, (abs(p.y) - 2.0) / .28)))) for p in line]
        for p, q in zip(line, inner):
            q.xy = p + (q - p).normalized() * INNER
        parts.append(wrap(line, [(.5135, .09), (.5135, .0180), (.4775, 0), (.3990, .0140), (.3990, .09)], TIRE, True, None, inner))
        finish(parts[-1], 15)
        parts.append(wrap(line[3:-3], [(.505, .092), (.5215, .060), (.486, -.004), (.480, .092)], CHROME, True, None, inner[3:-3]))
    parts += [box((0, 2.394, .390), (.50, .014, .108), TRIM), box((0, -2.690, .652), (.50, .014, .108), TRIM)]
    parts.append(wrap(plan([(.752, 1.98), (.690, 2.105), (0, 2.160)], 0), [(.405, .04), (.340, 0), (.216, 0), (.216, .10)], TIRE))
    if near:
        right.append(box((.545, 2.215, .310), (.156, .070, .088), REFLECTOR))
        right += [tube([(.675, -2.55, .345), (.681, -2.765, .349)], .030, STEEL, 6), turned([(.0015, .0255), (.0015, 0)], 6, TIRE, (.681, -2.765, .349), (0, -1, 0))]
    return parts + both(right)


def least(p):
    """The least light on flat painted ledges, where the baked sky leaves saw teeth between the few points of the skin."""
    x = abs(p.x)
    if .515 < p.z < .600 and (p.y < -2.55 or p.y > 2.14):
        return .62
    if -2.05 < p.y < -1.70 and p.z > .97 and x < .80:
        return .72
    return 0


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    hood_skin, grid, corner_ = hood(parts)
    hood_trim(parts, panes, hood_skin, grid, corner_)
    windscreen(parts, panes, skin)
    windows(parts, panes)
    flanks(parts, skin)
    lids(parts, skin)
    front(parts, skin)
    tail(parts, skin)
    interior(parts)
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("corniche", AXLE, RADIUS, .200, TRACK, .207, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False, bright=least), build)
