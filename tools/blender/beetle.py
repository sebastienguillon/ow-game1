"""Volkswagen Beetle 1300 saloon of the 1972 model year (August 1971 to July 1972), in the European version. Run as in carkit.py.

Measured in photos of several cars at once, with their cameras solved together. What makes the shape: an egg of a body that is narrow at both ends,
four round wings bolted onto it with a bead in the joint, lamps upright in the noses of the front ones, running boards that join them, and a
bonnet and an engine lid that both run out to a rounded point between the wings.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from classic_wheels import mesh, polar
from family import *

AXLE, TRACK, RADIUS = 1.200, (.655, .675), .322
REAR, FRONT = -1.985, 1.826


class Spline:
    """A smooth curve through points, without the small kinks in its bend that `Curve` has: they show in polished paint. Straight beyond its ends."""

    def __init__(self, *pts):
        pts = sorted(pts)
        self.x, self.y = np.array([p[0] for p in pts], float), np.array([p[1] for p in pts], float)
        n, h = len(pts), np.diff(self.x)
        a, b = np.eye(n), np.zeros(n)
        for i in range(1, n - 1):
            a[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
            b[i] = 6 * ((self.y[i + 1] - self.y[i]) / h[i] - (self.y[i] - self.y[i - 1]) / h[i - 1])
        self.m = np.linalg.solve(a, b)

    def __call__(self, v):
        x, y, m = self.x, self.y, self.m
        i = min(max(int(np.searchsorted(x, v)) - 1, 0), len(x) - 2)
        h = x[i + 1] - x[i]
        if v < x[0]:
            return float(y[0] + (v - x[0]) * ((y[1] - y[0]) / h - h * m[1] / 6))
        if v > x[-1]:
            return float(y[-1] + (v - x[-1]) * ((y[-1] - y[-2]) / h + h * m[-2] / 6))
        t = (v - x[i]) / h
        return float((1 - t) * y[i] + t * y[i + 1] + h * h / 6 * (((1 - t) ** 3 - (1 - t)) * m[i] + (t ** 3 - t) * m[i + 1]))


def eased(points, radius=.035):
    """Traced points as a curve without the tremble of the tracing: each value is the middle of a parabola through its neighbours."""
    pts = np.array(sorted(points), float)
    out = []
    for v, y in pts:
        near = abs(pts[:, 0] - v) < radius * 1.6
        if near.sum() > 3 and v not in (pts[0, 0], pts[-1, 0]):
            y = np.polyfit(pts[near, 0] - v, pts[near, 1], 2, w=np.exp(-((pts[near, 0] - v) / radius) ** 2 / 2))[-1]
        out.append((v, y))
    return Spline(*out)


# The middle of the car, from the rear apron over lid, window, roof, screen and bonnet to the front apron.
CENTRE = eased([(REAR, .285), (-1.978, .315), (-1.968, .350), (-1.950, .400), (-1.930, .450), (-1.910, .505), (-1.892, .570), (-1.868, .654), (-1.838, .728), (-1.802, .787), (-1.745, .857), (-1.665, .934), (-1.598, .998), (-1.505, 1.078),
                (-1.405, 1.160), (-1.320, 1.227), (-1.240, 1.288), (-1.160, 1.336), (-1.080, 1.367), (-1.000, 1.392), (-.840, 1.431), (-.680, 1.460), (-.525, 1.480), (-.370, 1.492), (-.210, 1.496), (-.060, 1.493), (.097, 1.482), (.174, 1.473),
                (.252, 1.459), (.330, 1.439), (.400, 1.416), (.430, 1.404)], .045)
BONNET = eased([(.560, 1.071), (.625, 1.066), (.660, 1.063), (.750, 1.057), (.870, 1.048), (.940, 1.042), (1.050, 1.027), (1.180, 1.001), (1.310, .962), (1.410, .920), (1.490, .876), (1.565, .826), (1.638, .764), (1.690, .703), (1.725, .645),
                (1.748, .595), (1.765, .545), (1.777, .496), (1.786, .455), (1.794, .420), (1.808, .376), (FRONT, .342)], .035)


def bow(s, z):
    """How far the car runs back towards its corners, for each square metre of x²: the nose (> 0) and the tail (< 0) are round seen from above, the aprons below them flatter."""
    if s > 0:
        return 1.05 * smooth(.80, 1.65, s) * float(np.interp(z, [.32, .46, .50, .60], [.66, .75, .86, 1]))
    return -1.22 * smooth(-.75, -1.85, s) * float(np.interp(z, [.26, .33, .48, .53], [.26, .33, .74, 1]))


def warp(x, y, z):
    return x, y - bow(y, z) * x * x, z


def station(x, y, z):
    """The station whose warped place at x is y."""
    s = y
    for _ in range(40):
        s = s + .6 * (y - warp(x, s, z)[1])
    return s


def width(z, *pts):
    """Half width at the height z, from points (y, x) as they lie on the car."""
    return eased([(station(x, y, z), x) for y, x in pts], .06)


JOINT_R = [(-1.525, .507), (-1.604, .470), (-1.649, .445), (-1.683, .423), (-1.724, .398), (-1.760, .389)]
JOINT_F = [(1.387, .436), (1.441, .402), (1.500, .373), (1.559, .345), (1.610, .322), (1.652, .303), (1.690, .297)]
SILL = width(.30, (-1.920, .387), *JOINT_R, (-1.40, .555), (-1.20, .625), (-1.00, .655), (-.72, .672), (-.36, .688), (0, .690), (.30, .684), (.60, .668), (.80, .650), (1.00, .600), (1.20, .520), *JOINT_F, (1.755, .297))
LOW = width(.45, (-1.850, .387), *JOINT_R, (-1.40, .560), (-1.20, .630), (-1.00, .660), (-.72, .678), (-.36, .692), (0, .692), (.30, .683), (.60, .660), (.80, .642), (1.00, .600), (1.20, .520), *JOINT_F, (1.725, .297))
MID = width(.62, *JOINT_R, (-1.40, .562), (-1.20, .632), (-1.00, .665), (-.72, .684), (-.36, .695), (0, .691), (.30, .678), (.60, .648), (.80, .628), (1.00, .592), (1.20, .520), *JOINT_F)
HIGH = width(.78, *JOINT_R, (-1.447, .546), (-1.365, .586), (-1.273, .616), (-1.194, .634), (-1.05, .655), (-.90, .670), (-.72, .685), (-.36, .696), (0, .687), (.30, .668), (.60, .632), (.80, .607), (.976, .595), (1.15, .540), (1.25, .496), *JOINT_F[:5])
WAIST = width(.905, (-1.60, .43), (-1.50, .47), (-1.374, .545), (-1.30, .583), (-1.184, .622), (-1.00, .651), (-.72, .682), (-.36, .693), (0, .679), (.30, .653), (.60, .606), (.80, .580), (.976, .555), (1.08, .528), (1.20, .492), (1.30, .455), (1.45, .39), (1.60, .32), (1.7, .29))
FRAME = width(.945, (-1.60, .41), (-1.50, .45), (-1.374, .524), (-1.30, .560), (-1.185, .600), (-1.085, .625), (-.90, .650), (-.72, .670), (-.36, .680), (0, .664), (.26, .630), (.48, .603), (.60, .591), (.67, .583), (.83, .563), (.97, .543), (1.07, .519), (1.154, .496), (1.21, .478), (1.33, .434), (1.45, .39), (1.60, .32), (1.7, .29))
# The bright strip on the waist and the lower edge of the bonnet fall towards the nose; from there on both lie under the wing.
STRIP_Z = eased([(-2, .905), (-1.2, .905), (.60, .905), (.77, .907), (.95, .899), (1.11, .881), (1.24, .857), (1.40, .836), (1.6, .83), (1.9, .83)], .05)
EDGE_Z = eased([(-2, .955), (-1.2, .955), (.40, .952), (.67, .944), (.85, .938), (1.00, .930), (1.13, .912), (1.23, .892), (1.31, .874), (1.42, .855), (1.6, .845), (1.9, .845)], .05)
UPPER = [(1.10, width(1.10, (-1.60, .36), (-1.40, .45), (-1.25, .525), (-1.15, .565), (-1.00, .605), (-.72, .640), (-.36, .648), (0, .628), (.21, .596), (.40, .566), (.60, .548), (.80, .53), (1.0, .50), (1.2, .44), (1.7, .26))),
         (1.25, width(1.25, (-1.60, .33), (-1.30, .45), (-1.10, .535), (-.90, .588), (-.72, .607), (-.36, .616), (0, .596), (.21, .565), (.40, .532), (.60, .50), (1.0, .42), (1.7, .24))),
         (1.36, width(1.36, (-1.60, .30), (-1.30, .41), (-1.10, .485), (-.90, .546), (-.72, .572), (-.36, .583), (0, .566), (.21, .540), (.40, .500), (.60, .47), (1.0, .40), (1.7, .22))),
         (1.46, width(1.46, (-1.60, .28), (-1.30, .38), (-1.10, .45), (-.90, .51), (-.72, .535), (-.36, .545), (0, .53), (.21, .505), (.40, .465), (.60, .44), (1.0, .38), (1.7, .2)))]
BOTTOM = Curve((REAR, .250), (-1.90, .250), (-1.75, .240), (-1.40, .235), (1.30, .235), (1.60, .270), (1.78, .303), (FRONT, .306))


def inward(curve, d):
    return lambda y: curve(y) - d


LINES = [Line(BOTTOM, inward(SILL, .030), 1), Line(lambda y: BOTTOM(y) + .012, inward(SILL, .012), 1, fine=True), Line(lambda y: BOTTOM(y) + .030, SILL, 1), Line(.40, LOW, 2), Line(.62, MID, 2), Line(.78, HIGH, 3), Line(STRIP_Z, WAIST, 1), Line(EDGE_Z, FRAME, 3), *[Line(z, c, 2) for z, c in UPPER]]


def top(x, y):
    q = x * x
    if y > .56:
        # Flat across below the screen, and falling away towards the sides of the bonnet.
        fade = 1 - smooth(1.12, 1.62, y)
        return BONNET(y) - q * (.10 + .12 * smooth(.62, .95, y)) * fade - q * q * (.30 + .20 * smooth(.62, .95, y)) * fade
    k = smooth(-1.60, -1.12, y)
    return CENTRE(y) - k * (.20 * q + .55 * q * q)


def corner(y):
    """The roof rounds off into the drip rail, and the bonnet rolls down to its edge."""
    if y > .5:
        t = smooth(.60, .70, y) * (1 - smooth(1.30, 1.68, y))
        return .026 + .070 * t, .026 + .036 * t
    return .034 + .022 * smooth(-.70, -1.15, y) - .026 * smooth(-1.55, -1.80, y)


class Oval(Windscreen):
    """The flat screen of the Beetle: its upper corners are so round that the header is one long bow, and the roof rolls off beside them."""

    def z(self, k, x):
        return 1.409 - .045 * min(abs(x) / .486, self.reach) ** 3 if k == 0 else super().z(k, x)

    def corner(self, r, y):
        w, h = r if isinstance(r, tuple) else (r, r)
        t = smooth(self.head - .16, self.head - .02, y) * (1 - smooth(self.sill - .045, self.sill + .045, y))
        roll = smooth(self.head - .13, self.head - .015, y) * (1 - smooth(self.head, self.head + .040, y))
        return w + (.020 - w) * t + ROLL[0] * roll, h + (.020 - h) * t + ROLL[1] * roll

    def outline(self, inset=None):
        return mirror_x([(0, 1.400), (.110, 1.398), (.200, 1.395), (.290, 1.388), (.370, 1.373), (.425, 1.352), (.462, 1.326), (.490, 1.290), (.509, 1.245), (.523, 1.195), (.536, 1.140), (.545, 1.090), (.546, 1.065),
                         (.538, 1.045), (.518, 1.034), (.485, 1.033), (.420, 1.041), (.350, 1.050), (.250, 1.060), (.130, 1.069), (0, 1.073)])


ROLL = (.100, .040)
SCREEN = Oval((.486, .370, 1.385, .055, .023), (.545, .571, 1.018, .055, .046), (.560, .600, .055), None, .026, (.075, .110), .020)
STATIONS = [*np.linspace(REAR, -1.82, 9), *np.linspace(-1.79, -1.20, 21), *np.linspace(-1.15, -.60, 12), *np.linspace(-.53, .10, 9), *np.linspace(.16, .34, 4), .378, .404, *np.linspace(.66, 1.30, 15), *np.linspace(1.33, 1.70, 13), *np.linspace(1.72, FRONT, 7)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .05, .11, .18, .26, .34, .43, .52, .62, .72, .82, .91, 1], warp, .004, .004, screen=SCREEN)
COACH.valley = "flat"
COACH.few = {"far": [0, .3, .65, 1], "tiny": [0, .5, 1]}


def bezier(a, b, c, d, n, first=0):
    """n points along a cubic, one more with its start (first = 0)."""
    return [(1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * b + 3 * t * t * (1 - t) * c + t ** 3 * d for t in [(k + first) / n for k in range(n + 1 - first)]]


class Wing:
    """A wing as a pressing of its own. It is laid out around the wheel: every section stands in a plane through the axle at an angle (0 = away from the
    cabin, 90 = up, 180 = towards the cabin) and runs from the joint on the body over the crest and the outermost line to the edge of the arch.
    joint, arch, crest: outlines in side view as (y, z); at both ends of the car the wing falls back from the joint to the crest. reach: (angle, x of the outermost line).
    crown: (angle, how far the crest lies outside the joint, as a share of the way to the outermost line). waist: (angle, share of the way from the arch (0) to the
    crest (1) at which the wing is widest). lean: (angle, the slope at which it leaves the body). inset: (angle, how far the edge of the arch turns in)."""

    def __init__(self, end, joint, arch, crest, reach, crown, waist, lean, inset, angles, tilt, z=RADIUS):
        self.end, self.y0, self.z0 = end, end * AXLE, z
        self.joint, self.arch, self.crest = (self.polar(p) for p in (joint, arch, crest))
        self.reach, self.crown, self.waist, self.lean, self.inset = (Curve(*p) for p in (reach, crown, waist, lean, inset))
        self.angles, self.tilt, self.feet = angles, tilt, None

    def angle(self, p):
        a = math.degrees(math.atan2(p[1] - self.z0, (p[0] - self.y0) * self.end))
        return a + 360 if a < -90 else a

    def polar(self, line):
        return eased([(self.angle(p), math.hypot(p[0] - self.y0, p[1] - self.z0)) for p in line], 9)

    def at(self, a, x, r):
        # The lower edge is not quite radial: the last sections are tilted.
        a = math.radians(a + self.tilt * (1 - smooth(self.angles[0], self.angles[0] + 18, a)) * (r - self.arch(a)) / .25)
        return Vector((x, self.y0 + self.end * r * math.cos(a), self.z0 + r * math.sin(a)))

    def root(self, a, line=None):
        """Distance of the joint (or another line) from the axle, for a section that begins at the angle a on the arch."""
        line = line or self.joint
        r = line(a)
        for _ in range(8):
            p = self.at(a, 0, r)
            r = line(self.angle((p.y, p.z)))
        return r

    def fit(self, skin):
        """Finds where the joint lies on the body."""
        found = []
        for a in self.angles:
            p = self.at(a, 0, self.root(a))
            hit = SIDE_R.shoot(skin, (p.y, p.z))
            if hit:
                found.append((a, hit[0].x))
        self.feet = eased(found, 4)

    def section(self, a, n=(4, 6, 3), sunk=.004):
        """Points (x, r) from the body to the edge of the arch."""
        foot = self.feet(a) - sunk
        rj, ra = self.root(a), self.arch(a)
        rc, xo = self.root(a, self.crest), self.reach(a)
        xc = foot + (xo - foot) * self.crown(a)
        ro = ra + (rc - ra) * self.waist(a)
        s = math.radians(self.lean(a))
        j, c, o, e = Vector((foot, rj)), Vector((xc, rc)), Vector((xo, ro)), Vector((xo - self.inset(a), ra))
        d, h = max(xc - foot, .01), .54 - .10 * (1 - smooth(15, 45, a))
        out = bezier(j, j + Vector((math.cos(s), math.sin(s))) * d * .38, c - Vector((d * .42, 0)), c, n[0])
        out += bezier(c, c + Vector(((xo - xc) * h, 0)), o + Vector((0, (rc - ro) * h)), o, n[1], 1)
        out += bezier(o, o - Vector((0, (ro - ra) * .50)), e + Vector((self.inset(a) * .35, (ro - ra) * .30)), e, n[2], 1)
        return out

    def rows(self, angles=None, n=(4, 6, 3)):
        return [[self.at(a, *p) for p in self.section(a, n)] for a in (self.angles if angles is None else angles)]


WING_F = Wing(1, [(.594, .255), (.605, .320), (.640, .440), (.678, .520), (.725, .585), (.832, .694), (.970, .789), (1.075, .824), (1.160, .834), (1.260, .833), (1.345, .824), (1.390, .813), (1.441, .780), (1.500, .728), (1.559, .676), (1.610, .628), (1.652, .588), (1.690, .518), (1.722, .457), (1.761, .317)],
              [(.836, .250), (.845, .310), (.861, .388), (.916, .513), (1.016, .617), (1.142, .679), (1.231, .693), (1.347, .675), (1.450, .619), (1.550, .515), (1.590, .455), (1.608, .420)],
              [(1.600, .300), (1.615, .360), (1.628, .400), (1.636, .460), (1.637, .540), (1.630, .600), (1.616, .640), (1.588, .685), (1.545, .728), (1.500, .760), (1.462, .784), (1.383, .826), (1.291, .838), (1.200, .839), (1.110, .833), (.979, .796), (.864, .723), (.730, .594), (.631, .422), (.589, .225)],
              [(13, .712), (20, .725), (32, .744), (50, .757), (90, .765), (140, .768), (195, .762)],
              [(13, .28), (22, .34), (40, .42), (55, .40), (70, .28), (90, .14), (130, .10), (195, .08)],
              [(13, .42), (32, .42), (50, .25), (65, .13), (90, .08), (140, .10), (195, .20)],
              [(13, -20), (30, -10), (45, 10), (55, 20), (70, 14), (90, 8), (195, 8)],
              [(13, .008), (90, .003), (195, .004)], [*np.linspace(13.6, 60, 19), *np.linspace(65, 189, 25)], -24.5)
WING_R = Wing(-1, [(-.722, .262), (-.727, .320), (-.735, .390), (-.752, .440), (-.785, .523), (-.825, .600), (-.900, .706), (-1.010, .790), (-1.120, .838), (-1.230, .848), (-1.340, .826), (-1.447, .791), (-1.525, .744), (-1.604, .688), (-1.649, .644), (-1.683, .603), (-1.724, .556), (-1.752, .522), (-1.785, .475), (-1.850, .390), (-1.931, .263)],
              [(-.832, .245), (-.838, .300), (-.870, .420), (-.934, .533), (-1.024, .623), (-1.133, .662), (-1.204, .666), (-1.292, .653), (-1.397, .606), (-1.466, .548), (-1.535, .464), (-1.603, .371), (-1.686, .320)],
              [(-1.885, .250), (-1.862, .310), (-1.832, .360), (-1.806, .400), (-1.778, .445), (-1.742, .499), (-1.710, .550), (-1.678, .593), (-1.640, .640), (-1.600, .688), (-1.560, .728), (-1.525, .756), (-1.470, .790), (-1.382, .822), (-1.292, .842), (-1.200, .852), (-1.109, .838), (-.987, .779), (-.887, .695), (-.798, .554), (-.737, .404), (-.719, .246)],
              [(0, .726), (5, .750), (11, .769), (20, .781), (32, .785), (60, .780), (90, .775), (140, .772), (195, .765)],
              [(0, .42), (30, .42), (50, .34), (70, .20), (90, .12), (195, .08)],
              [(0, .42), (30, .40), (50, .22), (65, .12), (90, .06), (140, .10), (195, .20)],
              [(0, -12), (20, -8), (35, 8), (60, 14), (90, 8), (195, 8)],
              [(0, .008), (90, .003), (195, .004)], [*np.linspace(0, 60, 20), *np.linspace(65, 190, 25)], -4.7)


def wheel():
    """A tall narrow tyre on a silver rim with eight slots, and a flat bright cap with the emblem pressed into its boss."""
    t = .0725
    tire = [(.052, .198), (.060, .212), (t - .003, .236), (t, .262), (t - .002, .282), (.064, .302), (.052, .3155), (.034, .3205), (.026, RADIUS), (.024, .316), (.018, .316), (.016, RADIUS)]
    cap = [(.099, 0, None), (.099, .034, CHROME), (.103, .038, CHROME), (.101, .044, CHROME), (.096, .064, CHROME), (.086, .090, CHROME), (.072, .112, CHROME), (.056, .127, CHROME), (.046, .132, CHROME), (.036, .131, TRIM)]
    rim = [(.036, .128, None), (.037, .137, RIM), None, (.037, .163, None), (.031, .172, RIM), (.030, .178, RIM), (.040, .181, RIM), (.047, .186, RIM), (.050, .192, RIM), (.058, .197, RIM), (.059, .202, RIM), (.050, .204, RIM), (-.056, .200, TRIM), (-.056, .06, TRIM), (-.05, 0, TRIM)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin(cap, 24), spin(rim[:2], 24), vents(.037, .137, .163, 8, .56, RIM, .45), spin(rim[3:], 24)]
    for o in parts:
        finish(o, 38)
    # The emblem: V over W in its ring.
    for a, b, w in [((-.0125, .027), (0, .003), .0050), ((.0125, .027), (0, .003), .0050), ((-.0265, .014), (-.0115, -.026), .0050), ((.0265, .014), (.0115, -.026), .0050), ((-.0115, -.026), (0, -.003), .0050), ((.0115, -.026), (0, -.003), .0050)]:
        a, b = Vector(a), Vector(b)
        n = Vector((-(b - a).y, (b - a).x)).normalized() * w / 2
        parts.append(make("sign", [(.1005, p.x, p.y) for p in (a - n, b - n, b + n, a + n)], [(0, 1, 2, 3)], RIM))
        if parts[-1].data.polygons[0].normal.x < 0:
            parts[-1].data.flip_normals()
    return join("wheel", parts)


# --- Openings, measured in photos of both sides ------------------------------------------------

DOOR_GLASS = [(-.323, 1.190), (-.322, 1.270), (-.307, 1.309), (-.280, 1.328), (-.245, 1.333), (-.150, 1.332), (-.040, 1.324), (.070, 1.313), (.185, 1.298), (.258, 1.284), (.322, 1.262), (.370, 1.229), (.414, 1.183), (.455, 1.117),
              (.482, 1.064), (.491, 1.027), (.485, .996), (.460, .978), (.420, .971), (.250, .969), (.020, .968), (-.200, .965), (-.268, .967), (-.304, .985), (-.319, 1.018), (-.322, 1.080)]
REAR_GLASS = [(-.395, 1.200), (-.395, 1.100), (-.398, 1.035), (-.408, .993), (-.436, .977), (-.550, .969), (-.700, .966), (-.830, .962), (-.955, .958), (-1.018, .965), (-1.057, .984), (-1.077, 1.017), (-1.079, 1.053), (-1.059, 1.102),
              (-1.013, 1.152), (-.935, 1.202), (-.837, 1.245), (-.738, 1.279), (-.638, 1.302), (-.548, 1.317), (-.472, 1.324), (-.428, 1.323), (-.405, 1.311), (-.396, 1.285)]
BACKLIGHT = mirror_x([(0, 1.321), (.100, 1.319), (.180, 1.314), (.250, 1.306), (.320, 1.293), (.372, 1.276), (.404, 1.250), (.425, 1.212), (.440, 1.150), (.446, 1.085), (.439, 1.043), (.424, 1.028), (.400, 1.024), (.360, 1.029), (.300, 1.040),
                      (.220, 1.054), (.140, 1.065), (.070, 1.071), (0, 1.073)])
POST = [(.201, 1.297), (.255, .974)]
VENT = [(-1.102, 1.118), (-1.126, 1.105), (-1.145, 1.071), (-1.151, 1.037), (-1.143, 1.003), (-1.121, .974), (-1.096, .956), (-1.080, .955), (-1.080, .968), (-1.092, .981), (-1.108, 1.000), (-1.116, 1.034), (-1.112, 1.068), (-1.101, 1.097)]
GUTTER = [(-.066, 1.366), (-.250, 1.3685), (-.450, 1.363), (-.560, 1.354), (-.670, 1.339), (-.810, 1.308), (-.900, 1.277), (-1.010, 1.224), (-1.135, 1.141), (-1.225, 1.055), (-1.305, .984), (-1.375, .914), (-1.434, .857), (-1.470, .820), (-1.500, .788)]
PILLAR = [(.589, .940), (.542, 1.000), (.485, 1.085), (.419, 1.184), (.367, 1.249), (.313, 1.291), (.246, 1.325), (.178, 1.346), (.050, 1.361)]
EDGE = [(.655, .953), (.672, .944), (.750, .940), (.830, .938), (.970, .932), (1.070, .916), (1.154, .893), (1.215, .877), (1.328, .846), (1.393, .814), (1.468, .764), (1.539, .701), (1.575, .665)]
LID_TOP = [(0, .988), (.110, .984), (.195, .975), (.255, .965), (.320, .943), (.400, .906), (.435, .886), (.460, .867), (.482, .838), (.489, .808), (.485, .778), (.467, .720), (.450, .662)]
LID_LOW = [(.450, .662), (.430, .616), (.392, .548), (.358, .497), (.315, .467), (.275, .442), (.231, .426), (.170, .415), (.080, .413), (0, .413)]
# The ledge across the lid: below it and beside it the rim stands proud of the middle.
LEDGE = [(0, .930), (.200, .920), (.330, .890), (.420, .850), (.436, .800), (.413, .735), (.372, .668), (.330, .616), (.290, .578), (.240, .548), (.195, .533), (.150, .527), (0, .525)]
LENS = [(.565, .690), (.540, .684), (.525, .666), (.514, .632), (.509, .590), (.508, .540), (.510, .512), (.520, .500), (.545, .496), (.567, .495), (.592, .496), (.612, .500), (.622, .513), (.624, .550), (.622, .605), (.613, .645), (.600, .674), (.585, .686)]
POD = [(.560, .717), (.530, .706), (.509, .682), (.496, .640), (.489, .585), (.489, .530), (.495, .503), (.512, .486), (.545, .477), (.575, .473), (.605, .474), (.628, .483), (.637, .505), (.639, .550), (.637, .610), (.628, .660), (.610, .697), (.587, .713)]
LAMP_AT, LAMP_R = Vector((.521, 1.640, .634)), .086
SEAT_AT = (.310, -.060, .490)
ARCHES = [[(AXLE * w.end + w.end * (w.arch(a) + d) * math.cos(math.radians(a)), RADIUS + (w.arch(a) + d) * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 30)] for w, d, a0, a1 in ((WING_F, .030, 16, 188), (WING_R, .030, 2, 188))]
PLATE_TEXT = "2817 LK 75"


def corners(line, step, turn=14):
    """A closed outline as a soft curve: a point for every few degrees of its bends, and more on its long sides."""
    pts = smooth_loop([Vector(p[:2]) for p in line], 4)
    out, last = [pts[0]], pts[1] - pts[0]
    for a, b in zip(pts[1:], pts[2:] + pts[:1]):
        d = b - a
        if d.length > 1e-5 and (math.degrees(last.angle(d)) > turn or (b - out[-1]).length > step):
            out.append(a)
            last = d
    return out


def trace(skin, frame, line, step=.03, closed=False, soft=2, own=False):
    """Points on the skin under a line on the board, with the skin's normals evened out along the line. own: keep the line's own points."""
    hits = [h for h in (frame.shoot(skin, p) for p in (corners(line, step) if own else resample(line, step, closed))) if h]
    nor, n = [h[1] for h in hits], len(hits)
    for _ in range(soft):
        nor = [(nor[i - 1 if i or closed else 0] + nor[i] * 2 + nor[(i + 1) % n if i < n - 1 or closed else n - 1]).normalized() for i in range(n)]
    return [(h[0], q) for h, q in zip(hits, nor)]


def press(hits, profile, material, toward=None, closed=False):
    """A strip along traced points, with a cross-section of its own: (sideways, up) in metres. Sideways counts towards the point `toward`, if given."""
    n, rows = len(hits), []
    for i, (p, nor) in enumerate(hits):
        a = hits[i - 1][0] if i or closed else p
        b = hits[(i + 1) % n][0] if i < n - 1 or closed else p
        side = nor.cross(b - a).normalized()
        if toward and side.dot(Vector(toward) - p) < 0:
            side = -side
        rows.append([p + side * u + nor * h for u, h in profile])
    if closed:
        rows.append(rows[0])
    o = sheet(rows, material, -hits[n // 2][1], "press")
    # Along a line around a corner the first normal says nothing about the others: compare them one by one.
    if sum(p.normal.dot(hits[min(p.vertices[0] // len(profile), n - 1)][1]) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    finish(o, 40)
    return o


def round_bar(width, height, sunk=.001):
    """The section of a bright moulding."""
    w = width / 2
    return [(-w, -sunk), (-w * .85, height * .65), (0, height * 1.05), (w * .85, height * .65), (w, -sunk)]


def slot(skin, frame, a, b, w, material=TIRE, lift=.0014, step=.022):
    """A slot with round ends in the sheet metal, from a to b on the board."""
    a, b = Vector(a), Vector(b)
    t, long = (b - a).normalized(), (b - a).length
    s, r = Vector((-t.y, t.x)), w / 2
    n = max(1, math.ceil((long - w) / step))
    rows = [(r * (1 - math.cos(k)), r * math.sin(k)) for k in (0, .5, 1.05)] + [(r + (long - w) * k / n, r) for k in range(n + 1)] + [(long - r * (1 - math.cos(k)), r * math.sin(k)) for k in (1.05, .5, 0)]
    grid = []
    for along, half in rows:
        row = []
        for k in (-1, 1):
            h = frame.shoot(skin, a + t * along + s * (half * k))
            if not h:
                return None
            row.append(h[0] + h[1] * lift)
        grid.append(row)
    return hollow(sheet(grid, material, frame.d, "slot"))


def louvres(skin, frame, ends, w, lift, step):
    """A row of slots side by side, ends = [(a, b), ...]. A dark band lies below them, hidden by painted ribs: the light versions lose ribs and slots, which
    are too small to survive there, and keep the band."""
    ends = [(Vector(a), Vector(b)) for a, b in ends]
    point = lambda p, k: (lambda h: h[0] + h[1] * lift * k)(frame.shoot(skin, p))
    out = [slot(skin, frame, a, b, w, lift=lift, step=step) for a, b in ends]
    inner = [(a.lerp(b, .1), b.lerp(a, .1)) for a, b in ends]
    out.append(sheet([[point(a, .25), point(b, .25)] for a, b in inner], TRIM, frame.d, "band"))
    for (a, b), (c, d) in zip(ends, ends[1:]):
        t = (w * .5 - .0008) / (c - a).length
        o = sheet([[point(p.lerp(q, k), .62) for p, q in ((a, c), (b, d))] for k in (t, 1 - t)], PAINT, frame.d, "rib")
        finish(o, 40)
        o.data.normals_split_custom_set([tuple(frame.shoot(skin, ((a + b + c + d) / 4))[1])] * 4)
        out.append(o)
    return out


def dish(skin, frame, at, radius, depth=.55):
    """A round hollow in the paint for the fingers. The sheet stays flat: only its normals lean inwards."""
    rows, lean = [], []
    for r, tilt in ((.02, 0), (.40, .25), (.72, 1), (.90, .75), (1, 0)):
        row = []
        for k in range(13):
            d = Vector((math.cos(k * math.tau / 12), math.sin(k * math.tau / 12)))
            h = frame.shoot(skin, Vector(at) + d * radius * r)
            row.append(h[0] + h[1] * .0006)
            out = frame.u * d.x + frame.v * d.y
            lean.append((h[1] - out * depth * tilt).normalized())
        rows.append(row)
    o = sheet(rows, PAINT, frame.d, "dish")
    finish(o, 60)
    near = lambda p: min(range(len(lean)), key=lambda i: (rows[i // 13][i % 13] - p).length)
    normals = [lean[near(v.co)] for v in o.data.vertices]
    o.data.normals_split_custom_set_from_vertices([tuple(n) for n in normals])
    return o


def hollow(o):
    """Makes a black patch look like an opening: its normals point into the car, so that no light falls on it."""
    finish(o, 40)
    o.data.normals_split_custom_set([tuple(-n.vector) for n in o.data.corner_normals])
    return o


def deep(o, down, angle=30):
    """Makes coloured glass look deep: its normals lean towards the ground, so that less of the bright sky lies on it."""
    finish(o, angle)
    o.data.normals_split_custom_set([tuple((n.vector + Vector((0, 0, -down))).normalized()) for n in o.data.corner_normals])
    return o


def rubber(skin, frame, outline, width, bright=.006, step=.080):
    """The seal of a fixed window with the thin bright trim in its groove."""
    seal = trace(skin, frame, outline, step, True, own=True)
    w = width / 2
    return [press(seal, [(-w, -.001), (-w * .8, .0045), (0, .0060), (w * .8, .0045), (w, -.001)], TIRE, None, True), press(seal, [(-bright / 2, .0050), (0, .0085), (bright / 2, .0050)], RIM, None, True)]


def shell(parts, panes):
    """Body and wings with their openings, and the glass in them."""
    hull = COACH.hull()
    skin = Skin(hull)
    ahead = behind(hull, lambda x: SCREEN.y(1, x) + .035)
    screen = corners(SCREEN.outline(), .07, 9)
    cuts = [pocket(ahead, FROM_FRONT, screen, .20, TRIM, .09), pocket(skin, FROM_BACK, BACKLIGHT, .20, TRIM, .09)]
    room = COACH.room(-1.30, .50, .268, lid=.042, shelf=(-.80, .88), close=True)
    cut(room, wheel_houses(ARCHES[1], .43, CABIN))
    cuts.append(room)
    for a in ARCHES:
        cuts += tub(a, .43)
    cuts += hole(DOOR_GLASS) + hole(REAR_GLASS)
    # The apron leaves room for the two tail pipes.
    for k in SIDES:
        cuts.append(prism([(k * .223, .20), (k * .218, .262), (k * .203, .284), (k * .172, .292), (k * .143, .284), (k * .129, .262), (k * .124, .20)], "y", -2.10, -1.86, TRIM))
    carve(hull, cuts)
    behind_wings(hull)
    under_lid(hull)
    parts.append(hull)
    g, _ = glaze(ahead, FROM_FRONT, screen, 0, None, .12)
    panes.append(g)
    parts += rubber(ahead, FROM_FRONT, screen, .026, .007)
    g, _ = glaze(skin, FROM_BACK, BACKLIGHT, 0, None, .10)
    panes.append(g)
    parts += rubber(skin, FROM_BACK, BACKLIGHT, .025, .006)
    right, clear = rubber(skin, SIDE_R, REAR_GLASS, .021, .0055), []
    for line in (DOOR_GLASS, REAR_GLASS):
        g, _ = glaze(skin, SIDE_R, line, 0, None, .12)
        clear.append(g)
    # The door's window: a bright edge outside, the black channel of the glass inside it.
    edge = trace(skin, SIDE_R, DOOR_GLASS, .080, True, own=True)
    mid = (.60, .08, 1.14)
    right += [press(edge, [(-.004, -.001), (-.002, .0045), (.002, .0050), (.005, .0010)], CHROME, mid, True), press(edge, [(.004, .0020), (.008, .0005), (.018, -.006)], TIRE, mid, True)]
    right += [press(trace(skin, SIDE_R, [(y + .010, z) for y, z in POST], .05), [(-.010, -.004), (-.009, .001), (.009, .001), (.010, -.004)], TIRE), press(trace(skin, SIDE_R, POST, .05), [(-.008, -.004), (-.007, .006), (0, .008), (.007, .006), (.008, -.004)], CHROME)]
    # The quarter light's own frame, with the catch at its foot.
    leaf = [(.226, 1.275), (.270, 1.262), (.318, 1.240), (.362, 1.205)]
    right.append(press(trace(skin, SIDE_R, leaf, .03), [(-.004, -.004), (-.003, .002), (.003, .002), (.004, -.004)], CHROME))
    foot = [(.272, .990), (.360, .990), (.430, .992), (.460, 1.000), (.473, 1.020)]
    right.append(press(trace(skin, SIDE_R, foot, .02), [(-.005, -.004), (-.004, .002), (.004, .002), (.005, -.004)], CHROME))
    at, nor = SIDE_R.shoot(skin, (.284, 1.000))[:2]
    right.append(box(at - nor * .010, (.010, .036, .018), CHROME, .003, 1))
    panes += both(clear)
    parts += both(right)
    return hull, skin


def under_lid(hull):
    """The lid is a sheet of its own (see `pressing`): the body below it goes."""
    half = [Vector(p) for p in LID_TOP + LID_LOW[1:]]
    work = bmesh.new()
    work.from_mesh(hull.data)
    def below(p):
        x, z = abs(p.x) + .022, p.z
        zs = [a.y + (b.y - a.y) * (x - a.x) / (b.x - a.x) for a, b in zip(half, half[1:]) if a.x != b.x and min(a.x, b.x) <= x <= max(a.x, b.x)]
        return len(zs) > 1 and min(zs) + .022 < z < max(zs) - .022
    gone = [f for f in work.faces if f.normal.y < -.2 and f.calc_center_median().y < -1.4 and all(below(v.co) for v in f.verts)]
    print("BELOW THE LID", sum(len(f.verts) - 2 for f in gone))
    bmesh.ops.delete(work, geom=gone, context="FACES")
    work.to_mesh(hull.data)
    work.free()


def behind_wings(hull):
    """The side of the body behind the wings is dark: one can look past the tyre at it."""
    names = [m.name for m in hull.data.materials]
    if f"m{TRIM}" not in names:
        return
    co = [v.co for v in hull.data.vertices]
    for p in hull.data.polygons:
        if names[p.material_index] != f"m{PAINT}" or abs(p.normal.x) < .30:
            continue
        for w in (WING_F, WING_R):
            around = [(w.angle((co[v].y, co[v].z)), math.hypot(co[v].y - w.y0, co[v].z - w.z0)) for v in p.vertices]
            if all(w.arch(a) + .025 < d < w.joint(a) - .020 and a < 200 for a, d in around):
                p.material_index = names.index(f"m{TRIM}")


def wings(parts, skin):
    """The four wings, each a pressing of its own with a folded edge, a dark inside and the bead in its joint. Returns their skin (right-hand side)."""
    right = []
    for w in (WING_F, WING_R):
        w.fit(skin)
        rows = w.rows()
        outside = sheet(rows, PAINT, (-1, 0, 0), "wing")
        finish(outside, 60)
        right.append(outside)
        # The folded edge is a strip of its own, a hair away from the wing: joined to it, it cost the arch its round shape in the simplified version.
        right.append(sheet([[r[-1] + Vector((-.0003, 0, 0)), r[-1] + Vector((-.012, 0, 0))] for r in rows], PAINT, w.at(90, 0, 1), "fold"))
        inside = sheet([[p + (Vector((0, w.y0, w.z0)) - p).normalized() * .004 for p in r] for r in w.rows(w.angles[::3] + w.angles[-1:], (2, 3, 2))], TRIM, (1, 0, 0), "liner")
        right.append(inside)
        right.append(tube([Vector(r[0]) + Vector((.004, 0, 0)) for r in rows], .0045, TIRE, 4))
    parts += both(right)
    return Skin(*[o for o in right if o.name.startswith("wing")])


def flanks(parts, skin, over):
    """Joints, mouldings, handles and hinges of the sides, and the running boards."""
    top = eaves(COACH, GUTTER, .008)
    rail = PILLAR + [(p[0], p[1]) for p in top]
    right = [press(trace(skin, SIDE_R, smooth_line(rail, 3), .060), [(-.007, -.001), (-.0065, .008), (-.002, .0105), (.002, .008), (.0045, .0010), (.0075, .0006)], PAINT, (0, 0, 3))]
    door = [(-.356, 1.352), (-.355, 1.150), (-.354, .916), (-.350, .700), (-.348, .345), (-.340, .318), (-.315, .306), (.300, .307), (.580, .309), (.606, .318), (.614, .345), (.612, .600), (.603, .860), (.595, .905), (.578, .930)]
    right += [seam(skin, SIDE_R, rounded_path(door, .02), .0050, n=0), press(trace(skin, SIDE_R, [(y - .010 * (z < 1.30), z - .011) for y, z in PILLAR + [(-.066, 1.366), (-.250, 1.3685), (-.356, 1.366)]], .03), [(-.003, .0010), (.003, .0010)], TRIM)]
    for line in ([(-1.183, .862), (-1.100, .875), (-1.020, .887), (-.900, .899), (-.750, .909), (-.560, .916), (-.362, .918)], [(-.348, .919), (-.200, .919), (.120, .916), (.440, .912), (.592, .909)], [(.612, .908), (.770, .908), (.860, .905), (.950, .899), (1.080, .880), (1.160, .862), (1.198, .853)]):
        hits = trace(skin, SIDE_R, smooth_line(line, 3), .035)
        right.append(press(hits, round_bar(.0115, .0055), RIM))
        for p, q in (hits[0], hits[-1]):
            right.append(turned([(-.001, .0057), (.0030, .0050), (.0052, .0025), (.0056, 0)], 10, RIM, p, q))
    # The handle: a bar that tapers forwards, with its push button in the thick end.
    at = on(skin, SIDE_R)
    grip = []
    for y, h, d0, d1 in ((-.338, .008, .004, .024), (-.334, .0125, .003, .032), (-.318, .0135, .003, .036), (-.290, .0125, .004, .036), (-.262, .0105, .018, .035), (-.222, .0095, .022, .035), (-.182, .0085, .020, .033), (-.158, .0072, .010, .028), (-.144, .0058, .003, .020), (-.138, .0035, .003, .012)):
        z = .8585 + .003 * (y + .338) / .2
        p = at(y, z, 0)
        d = (d0 + d1) / 2
        r = (d1 - d0) / 2
        grip.append([p + Vector((d + r * math.cos(t) * (1.0 if abs(math.cos(t)) > .9 else .92), 0, h * math.sin(t))) for t in np.linspace(0, math.tau, 13)])
    bar = sheet(grip, CHROME, (-1, 0, 0), "handle")
    solid_normals(bar)
    right.append(bar)
    p = at(-.318, .8585, .0345)
    right += [turned([(0, .0085), (.003, .0080), (.0042, .0065), (.0042, 0)], 16, RIM, p, (1, 0, 0)), patch("pad", skin, SIDE_R, rounded([(-.346, .840), (-.284, .842), (-.284, .876), (-.346, .877)], .012, 4), TIRE, .0016, .03), patch("pad", skin, SIDE_R, rounded([(-.160, .850), (-.131, .852), (-.131, .868), (-.160, .870)], .007, 3), TIRE, .0016, .03)]
    parts += [dish(skin, frame, (-.252, .860), .043) for frame in (SIDE_R, SIDE_L)]
    for y, z in ((.601, .872), (.609, .377)):
        p = at(y, z, 0)
        right += [box(p + Vector((.006, -.004, 0)), (.016, .034, .066), PAINT, .004, 2), tube([p + Vector((.012, .013, -.036)), p + Vector((.012, .013, .036))], .0062, PAINT, 10)]
    # The air outlet behind the side window.
    ring = trace(skin, SIDE_R, rounded(VENT, .010, 2), .014, True)
    right.append(patch("vent", skin, SIDE_R, rounded(VENT, .010, 2), TIRE, .0012, .03))
    right.append(press(ring, [(-.004, -.001), (-.003, .0035), (0, .0050), (.0035, .0040), (.0050, .0010)], TRIM, (.62, -1.112, 1.034), True))
    for t in np.linspace(.10, .90, 13):
        z = .966 + .140 * t
        outer = float(np.interp(z, [.956, .974, 1.003, 1.037, 1.071, 1.105, 1.118], [-1.096, -1.121, -1.143, -1.151, -1.145, -1.126, -1.102]))
        inner = float(np.interp(z, [.955, .968, .981, 1.000, 1.034, 1.068, 1.097, 1.118], [-1.080, -1.080, -1.092, -1.108, -1.116, -1.112, -1.101, -1.102]))
        if inner - outer > .012:
            right.append(ribbon(skin, SIDE_R, [(outer + .003, z), (inner - .003, z + .002)], .0045, PLASTIC, .0024, step=.05))
    parts += both(right)
    # The fuel flap, on the right only.
    flap_line = rounded([(.811, .884), (.965, .884), (.984, .804), (.813, .777)], .018, 5)
    parts += [press(trace(skin, SIDE_R, flap_line, .02, True), [(-.0022, .0010), (.0022, .0010)], TRIM, None, True)]
    boards(parts)


def rounded_path(pts, r, n=4):
    """An open line with rounded corners."""
    out = [Vector(pts[0])]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        out += bend(a, b, c, r, n)
    return out + [Vector(pts[-1])]


def boards(parts):
    """Running boards: ribbed rubber on a pressed step, with a bright strip along the edge."""
    outer = Curve((-.80, .748), (-.725, .748), (0, .745), (.648, .736), (.72, .735))
    top = [(.660, .2960)]
    for i in range(9):
        x = .672 + i * .0066
        top += [(x, .2925), (x + .0012, .2952), (x + .0038, .2952), (x + .0050, .2925)]
    top += [(.7335, .2935), (.7400, .2900), (.7440, .2830), (.7450, .2700), (.7440, .2520), (.7380, .2470), (.6500, .2470)]
    ys = [-.80, -.40, 0, .36, .72]
    rows = [[(x + (outer(y) - .745) * smooth(.66, .74, x), y, z) for x, z in top] for y in ys]
    board = sheet(rows, TIRE, (-1, 0, -1), "board")
    strip_ = sheet([[(outer(y) + d, y, z) for d, z in ((-.002, .2525), (.0035, .2535), (.0060, .2570), (.0060, .2660), (.0035, .2695), (-.002, .2705))] for y in ys], CHROME, (-1, 0, 0), "edge")
    parts += both([board, strip_])


def lamps(parts, skin, over):
    """Upright round lamps: each wing has a collar drawn forward to the bright ring. The indicators sit on top."""
    x, y, z = LAMP_AT
    right, rows, ring = [], [], []
    turns = [(math.cos(t), math.sin(t)) for t in np.linspace(0, math.tau, 36, False)]
    # The ring reaches back to the wing, deeper above than below.
    near = [FROM_FRONT.shoot(over, (x + .1125 * c, z + .1125 * s)) for c, s in turns]
    back = [min(max(h[0].y - y if h else -.046, -.046), -.016) for h in near]
    for _ in range(3):
        back = [(back[i - 1] + 2 * back[i] + back[(i + 1) % 36]) / 4 for i in range(36)]
    for (c, s), first, d in zip(turns, near, back):
        ring.append([Vector((x + r * c, y + u, z + r * s)) for u, r in ((d - .012, .1040), (d, .1100), (max(-.012, d + .004), .1072), (.000, .1015), (.006, .0965), (.0075, .0925), (.0060, .0890), (.0010, .0868), (-.004, .0860))])
        depth = max(y + d - first[0].y, 0) if first else 0
        far, hit = .034 + .40 * depth, None
        while hit is None and far > .008:
            hit = FROM_FRONT.shoot(over, (x + (.108 + far) * c, z + (.108 + far) * s))
            if hit and hit[0].y < y - .30:
                hit = None
            far = far if hit else far * .8
        a = Vector((x + .1065 * c, y + d - .003, z + .1065 * s))
        b, n = (hit or first)[:2]
        flow = Vector((c, 0, s))
        flow = (flow - n * flow.dot(n)).normalized()
        long = (b - a).length
        rows.append(bezier(a, a + Vector((c * .45, -1, s * .45)) * min(long * .40, max(a.y - b.y, .004) * .7), b - flow * long * .42 + n * .0004, b - n * .0010, 6))
    collar = sheet(rows + rows[:1], PAINT, (0, -1, 0), "collar")
    finish(collar, 60)
    look = Vector((0, 1, 0))
    band = sheet(ring + ring[:1], CHROME, (0, -1, 0), "ring")
    finish(band, 50)
    right += [collar, band, turned([(-.004, .0870), (-.002, .0840), (-.004, .080)], 32, TRIM, LAMP_AT, look)]
    right += round_lamp(LAMP_AT + Vector((0, -.003, 0)), LAMP_R, bulge=.013, flutes=17, rim=.002, look=look)[1:]
    for a in (128, 250, 290):
        t = math.radians(a)
        right.append(turned([(0, .0035), (.0022, .0030), (.0028, 0)], 8, RIM, LAMP_AT + Vector((.0935 * -math.cos(t), .0060, .0935 * math.sin(t))), look))
    right += indicator(over)
    parts += both(right)


def indicator(over):
    """A bright drop on the crest of the wing: a short orange glass faces forwards under its brow."""
    f, r = Vector((.529, 1.387)), Vector((.543, 1.235))
    ax, long = (r - f).normalized(), (r - f).length
    side = Vector((ax.y, -ax.x))
    if side.x < 0:
        side = -side
    half = Curve((0, .0290), (.10, .0345), (.28, .0365), (.50, .0325), (.75, .0220), (.92, .0110), (1, .0030))
    tall = Curve((0, .0300), (.08, .0385), (.25, .0430), (.45, .0415), (.70, .0310), (.90, .0165), (1, .0060))
    ts = [0, .02, .06, .12, .20, .28, .36, .44, .4401, .54, .66, .78, .88, .95, 1]
    rows, gum = [], []
    for t in ts:
        c = f + ax * (long * t)
        w, h = half(t), tall(t)
        row = []
        ground = [FROM_TOP.shoot(over, c + side * (w * u)) for u in (-1, 0, 1)]
        base = [g[0].z if g else .83 for g in ground]
        for u, v in ((-1, 0), (-1, .30), (-.97, .62), (-.88, .84), (-.70, .96), (-.35, 1), (0, 1.02), (.35, 1), (.70, .96), (.88, .84), (.97, .62), (1, .30), (1, 0)):
            q = c + side * (w * u * (1 - .10 * v)) + ax * (.018 * v * (1 - min(t / .12, 1)))
            low = base[1] + (base[0 if u < 0 else 2] - base[1]) * abs(u)
            row.append(Vector((q.x, q.y, low + .002 + h * v)))
        rows.append(row)
        gum.append(c)
    n, m = len(rows), len(rows[0])
    verts = [p for r_ in rows for p in r_]
    faces, mats = [], []
    for i in range(n - 1):
        for k in range(m - 1):
            faces.append((i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k))
            mats.append(AMBER if ts[i] < .44 and k not in (4, 5, 6, 7) else CHROME)
    faces.append(tuple(range(m)))
    mats.append(AMBER)
    o = mesh(verts, faces, mats)
    solid_normals(o)
    out = [o]
    around = [f + ax * (long * t) + side * (half(t) + .004) for t in (0, .1, .28, .5, .75, .92, 1)] + [f + ax * (long * t) - side * (half(t) + .004) for t in (1, .92, .75, .5, .28, .1, 0)]
    around = [around[0] - ax * .004] + around[1:-1] + [around[-1] - ax * .004]
    out.append(press(trace(over, FROM_TOP, around, .02, True), [(-.001, -.001), (0, .0045), (.006, .0055)], TIRE, (f.lerp(r, .4).x, f.lerp(r, .4).y, .85), True))
    return out


def bonnet(parts, skin, over):
    """The lid of the boot: its joint, the two raised fields with the bright strip between them, emblem, handle and the slots behind it."""
    right = [press(trace(skin, SIDE_R, smooth_line(EDGE, 3), .03), [(-.0045, .0006), (0, .0012), (.0030, .0010)], TIRE, (0, 1.0, -2))]
    low = [(.392, .720), (.345, .652), (.312, .602), (.274, .550), (.245, .500), (.221, .471), (.198, .454), (.160, .438), (.090, .428), (0, .425)]
    parts.append(seam(skin, FROM_FRONT, mirror_x(low), .0060, TIRE, n=3))
    rear_edge = [(.578, .662), (.570, .654), (.552, .652), (.500, .672), (.420, .704), (.300, .752), (.160, .800), (0, .818)]
    parts.append(seam(skin, FROM_TOP, mirror_x(rear_edge), .0032, TRIM, n=3))
    # The raised field: along its rear and outer edge seen from above, and around its foot seen from the front.
    above = [(.034, 1.500), (.036, 1.300), (.040, 1.160), (.052, 1.030), (.080, .930), (.150, .856), (.250, .808), (.340, .786), (.400, .784), (.440, .800), (.456, .832), (.450, .900), (.432, 1.000), (.402, 1.120), (.376, 1.215), (.346, 1.330), (.310, 1.425)]
    ahead = [(.300, .840), (.262, .766), (.222, .684), (.190, .620), (.158, .565), (.128, .534), (.100, .521), (.070, .522), (.047, .537), (.033, .566), (.027, .620), (.027, .700), (.030, .790)]
    hits = trace(skin, FROM_TOP, smooth_line(above, 3), .060) + trace(skin, FROM_FRONT, smooth_line(ahead, 3), .050)
    field = [(-.011, -.0010), (-.0045, .0010), (0, .0030), (.006, .0036), (.020, .0026), (.045, -.0008)]
    n = len(hits)
    centre = Vector((.24, 1.15, 1.0))
    rows = []
    for i, (p, nor) in enumerate(hits):
        side = nor.cross(hits[(i + 1) % n][0] - hits[i - 1][0]).normalized()
        if side.dot((Vector((.20, p.y, p.z)) if .86 < p.y < 1.66 else Vector((.22, 1.2, p.z - .1)) if p.y < 1 else Vector((.09, 1.6, .8))) - p) < 0:
            side = -side
        rows.append([p + side * u + nor * h for u, h in field])
    raised_ = sheet(rows + rows[:1], PAINT, (0, 0, -1), "field")
    finish(raised_, 60)
    right.append(raised_)
    parts += both(right)
    spine = []
    for y in np.linspace(.940, 1.722, 26):
        s = float(y)
        spine.append((Vector((0, s, BONNET(s))), Vector((0, -(BONNET(s + .01) - BONNET(s - .01)) / .02, 1)).normalized()))
    parts.append(press(spine, round_bar(.0125, .0060), RIM))
    for p, q in (spine[0], spine[-1]):
        parts.append(turned([(-.001, .0062), (.0035, .0056), (.0058, .0028), (.0062, 0)], 10, RIM, p, q))
    at, nor = FROM_TOP.shoot(skin, (0, .873))[:2]
    place = badges.Place(at + nor * .002, nor, (0, -1, 0))
    parts += badges.vw(place, .0425, CHROME, None, .0075)
    # The handle: a flat hoop with the push button in its foot.
    foot, head = FROM_FRONT.shoot(skin, (0, .492)), FROM_FRONT.shoot(skin, (0, .628))
    a, b = head[0], foot[0]
    out = ((head[1] + foot[1]) / 2).normalized()
    path = [a - out * .004 + Vector((0, 0, .004)), a + out * .012 + Vector((0, 0, .001)), a.lerp(b, .10) + out * .027, a.lerp(b, .28) + out * .036, a.lerp(b, .5) + out * .038, a.lerp(b, .72) + out * .035, a.lerp(b, .88) + out * .026, b + out * .013, b - out * .004]
    path = smooth_line(path, 3)
    rows = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        nor = Vector((1, 0, 0)).cross(t).normalized()
        w = .0105 + .003 * (abs(i / (len(path) - 1) - .5) * 2) ** 3
        rows.append([p + Vector((w * math.cos(k), 0, 0)) + nor * (.0052 * math.sin(k)) for k in np.linspace(0, math.tau, 9)])
    hoop = sheet(rows, CHROME, (0, -1, 0), "hoop")
    solid_normals(hoop)
    parts.append(hoop)
    for h, r in ((head, .0165), (foot, .0185)):
        parts.append(turned([(-.002, r), (.0035, r * .95), (.0050, r * .7), (.0050, 0)], 20, CHROME, h[0], h[1]))
    parts.append(turned([(0, .0072), (.016, .0068), (.0185, .0050), (.0190, 0)], 14, CHROME, b + out * .014 + Vector((0, 0, -.004)), out))
    # Fresh air enters through a row of slots in the cowl.
    parts += louvres(skin, FROM_TOP, [((x, .7435 - .30 * x * x), (x, .7965 - .30 * x * x)) for x in np.linspace(-.155, .155, 24)], .0062, .0026, .03)
    at, nor = FROM_TOP.shoot(skin, (0, .690))[:2]
    parts.append(turned([(-.002, .0095), (.004, .0085), (.010, .0060), (.013, 0)], 12, CHROME, at, nor))


def wipers(parts, screen, skin):
    """Two silver arms with black blades. On a car with the wheel on the left they rest towards it."""
    glass = on(screen, FROM_FRONT)
    for x0, y0, tip, mid in ((.246, .640, (-.100, 1.118), (.095, 1.100)), (-.150, .650, (-.470, 1.082), (-.300, 1.090))):
        foot, nor = FROM_TOP.shoot(skin, (x0, y0))[:2]
        joint = glass(*mid, .020)
        parts += [turned([(-.002, .014), (.008, .012), (.012, .0095), (.026, .0090), (.030, .0060), (.030, 0)], 14, RIM, foot, nor)]
        a = foot + nor * .024
        parts.append(tube([a, a.lerp(joint, .35) + Vector((0, .012, .010)), joint], .0046, RIM, 6))
        parts.append(box(a.lerp(joint, .16) + Vector((0, .007, .006)), (.050, .011, .010), RIM, .003, 1, rot=(0, -math.atan2(joint.z - a.z, joint.x - a.x), 0)))
        far = Vector(mid) * 2 - Vector(tip)
        blade = [glass(*(far.lerp(Vector(tip), t)), .008) for t in np.linspace(0, 1, 7)]
        parts += [tube(blade, .0032, TRIM, 5), tube([p + Vector((0, .006, .003)) for p in blade[1:-1]], .0034, RIM, 5)]


def pressing(skin):
    """The sheet metal of the engine's lid: smooth and slightly hollow in the middle, with a rim that rolls outwards around its lower half."""
    def closed(half):
        line = smooth_line(half, 3)
        return [Vector(p[:2]) for p in line] + [Vector((-p[0], p[1])) for p in line[-2:0:-1]]
    edge, ledge, mid = closed(LID_TOP + LID_LOW[1:]), closed(LEDGE), Vector((0, .705))

    def reach(loop, t):
        """How far the loop lies from the middle, in the direction t."""
        d = Vector((math.sin(t), math.cos(t)))
        for a, b in zip(loop, loop[1:] + loop[:1]):
            a, b = a - mid, b - mid
            n = b - a
            k = d.x * n.y - d.y * n.x
            if abs(k) > 1e-9:
                far, along = (a.x * n.y - a.y * n.x) / k, (a.x * d.y - a.y * d.x) / k
                if far > 0 and -1e-6 <= along <= 1 + 1e-6:
                    return far
    rows = []
    turns = 64
    for i in range(turns):
        t = math.tau * i / turns
        d, out, turn = Vector((math.sin(t), math.cos(t))), reach(edge, t), reach(ledge, t)
        row = []
        for r in (0, turn * .30, turn * .60, turn - .034, turn - .010, turn + (out - turn) * .06, turn + (out - turn) * .20, turn + (out - turn) * .36, turn + (out - turn) * .62, turn + (out - turn) * .85, out - .001):
            p = mid + d * r
            h = FROM_BACK.shoot(skin, p)
            u = (r - turn) / (out - turn)
            proud = (.0085 * (1 - smooth(.60, .84, p.y)) + .0005) * smooth(-.04, .38, u) * (1 - smooth(.55, 1.02, u) * .97)
            row.append(h[0] + h[1] * (proud + .0004))
        rows.append(row)
    o = sheet(rows + rows[:1], PAINT, (0, 1, -.4), "pressing")
    finish(o, 60)
    return o


def lid(parts, skin, hull):
    """The engine's lid with all that stands on it, and the air slots above it and in it."""
    back = on(skin, FROM_BACK)
    parts.append(press(trace(skin, FROM_BACK, smooth_line([(-x, z) for x, z in LID_TOP[:0:-1]] + LID_TOP, 3), .025), [(-.0038, .0004), (-.002, .0022), (.002, .0022), (.0038, .0004)], TIRE))
    parts.append(seam(skin, FROM_BACK, LID_LOW + [(-x, z) for x, z in LID_LOW[-2::-1]], .0055, TRIM, n=3))
    parts.append(pressing(skin))
    OPEN.update({spot_of(v.co): .93 for v in parts[-1].data.vertices if abs(v.co.x) < .27 and .60 < v.co.z < .80})
    skin = Skin(parts[-1], hull)
    back = on(skin, FROM_BACK)
    parts += louvres(skin, FROM_BACK, [((x, 1.049 - .30 * x * x), (x, 1.006 - .43 * x * x)) for x in np.linspace(-.386, .386, 50)], .0084, .0036, .022)
    for k in SIDES:
        for (tl, tr, br, bl), n in ((((.194, .911), (.354, .861), (.337, .793), (.190, .841)), 7), (((.009, .929), (.175, .915), (.171, .856), (.009, .870)), 6)):
            for i in range(n):
                t = i / (n - 1)
                a, b = Vector(tl).lerp(Vector(bl), t), Vector(tr).lerp(Vector(br), t)
                parts.append(slot(skin, FROM_BACK, (k * a.x, a.y), (k * b.x, b.y), .0072))
    parts += plate_lamp(skin)
    # The lock: a bright knob on its plate, with the catch hanging below.
    at, nor = FROM_BACK.shoot(skin, (0, .493))[:2]
    parts += [box(at + nor * .002, (.030, .006, .056), TIRE, .002, 1, rot=(-.22, 0, 0)), box(at + nor * .005, (.026, .006, .050), CHROME, .002, 1, rot=(-.22, 0, 0)), turned([(.006, .0125), (.016, .0120), (.019, .0095), (.0195, 0)], 18, CHROME, at + Vector((0, 0, .006)), nor),
              box(at + nor * .014 + Vector((0, 0, -.026)), (.013, .006, .034), CHROME, .002, 1, rot=(.35, 0, 0))]
    y = back(0, .632, 0).y - .022
    lean = Matrix.Translation((0, y, .632)) @ Matrix.Rotation(-.15, 4, "X")
    top, low = PLATE_TEXT[:4], PLATE_TEXT[5:]
    plate = [box((0, 0, 0), (.276, .008, .200), TRIM, .003, 1), box((0, .003, 0), (.288, .006, .212), CHROME, .003, 1), lettering(top, Vector((0, -.0048, .047)), True, PLATE, .098), lettering(low, Vector((0, -.0048, -.047)), True, PLATE, .094)]
    for o in plate:
        o.data.transform(lean)
    parts += plate
    parts += script(skin)


def lerp_(a, b, t):
    return a + (b - a) * t


# The least open sky at some corners (see `Spec.bright`): the shade below the plate's lamp fades into the lid, whose own sheet is too coarse to carry it.
OPEN = {}


def spot_of(p):
    return round(p.x, 4), round(p.y, 4), round(p.z, 4)


def plate_lamp(skin):
    """The housing of the plate's lamp: an eyebrow that stands 7 cm out over the plate, with a crowned top, pointed ends and a dark underside."""
    back = on(skin, FROM_BACK)
    foot = Curve((0, .816), (.050, .813), (.100, .803), (.137, .788))
    # Section in the middle: share of the way from the upper to the lower edge, height, how far it stands out from the lid.
    middle = [(0, .816, 0), (.08, .8155, .022), (.18, .814, .045), (.28, .8105, .063), (.36, .8045, .0755), (.44, .795, .0805), (.62, .780, .0800), (.80, .766, .0770), (.93, .757, .0715), (1, .7535, .0655)]
    us = [math.sin(t) for t in np.linspace(-math.pi / 2, math.pi / 2, 23)]
    rows, under = [], []
    for u in us:
        k = 1 - abs(u) ** 2.8
        top, low = foot(abs(u) * .137), .7535 + .0045 * u * u
        rows.append([back(u * (.137 + .029 * smooth(.30, 1, a)), low + (top - low) * (z - .7535) / (.816 - .7535), d * k + .0010) for a, z, d in middle])
        lip = rows[-1][-1]
        inner = back(u * .163, low - .0145 * k ** .5, .0012)
        under.append([lip, lip.lerp(inner, .10) + Vector((0, 0, .0035 * k)), lip.lerp(inner, .5), inner])
    hood = sheet(rows, PAINT, (0, 1, -.5), "hood")
    finish(hood, 50)
    # The seal shows as a thin black line all around the foot.
    line = [(-.166, .7575)] + [(-x, foot(x)) for x in (.137, .118, .090, .060, .030)] + [(x, foot(x)) for x in (0, .030, .060, .090, .118, .137)] + [(.166, .7575)]
    seal = press(trace(skin, FROM_BACK, line, .02, own=False), [(-.0042, .0004), (-.0020, .0032), (.0020, .0032), (.0030, .0004)], TIRE)
    # The lamp's glass in the underside, and the lid below it as a finer sheet of its own, so that the shade of the housing can lie on it.
    def below(x, t):
        a = Vector((x, *under_at(x)))
        return a.lerp(back(x * .98, .7395, .0012), t) + Vector((0, 0, -.0018))
    under_at = lambda x: (float(np.interp(x, [r[0].x for r in under], [r[0].y for r in under])), float(np.interp(x, [r[0].x for r in under], [r[0].z for r in under])))
    glass = sheet([[below(x, t) for t in (.22, .70)] for x in (-.043, -.015, .015, .043)], REFLECTOR, (0, 0, 1), "glass")
    finish(glass, 30)
    xs, zs = np.linspace(-.190, .190, 19), (.688, .704, .717, .728, .740, .752)
    hits = [[FROM_BACK.shoot(skin, (x, z))[:2] for z in zs] for x in xs]
    shade = sheet([[p + n * .0009 for p, n in row] for row in hits], PAINT, (0, 1, -.4), "shade")
    finish(shade, 60)
    shade.data.normals_split_custom_set_from_vertices([tuple(n) for row in hits for _, n in row])
    for v in shade.data.vertices:
        OPEN[spot_of(v.co)] = .93 * max(smooth(.022, .062, .7535 - v.co.z), smooth(.140, .182, abs(v.co.x)))
    return [hood, hollow(sheet(under, TIRE, (0, 0, 1), "under")), seal, glass, shade]


# The script's foot line and the height of its letters on the board from behind, measured in two photos.
SCRIPT = (-.297, .7295), (-.101, .8300), (.0015, .0205)


def script(skin):
    """The name on the left of the lid, clear of the slots and of the lamp."""
    a, b, rise = (Vector(p) for p in SCRIPT)
    p = badges.spot(skin, FROM_BACK, (a + b + rise) / 2, True)
    foot = lambda q: FROM_BACK.shoot(skin, q)[0] - p.at
    along, up = foot(b) - foot(a), (foot(a + rise) - foot(a) + foot(b + rise) - foot(b)) / 2
    flat = lambda v: Vector((v.dot(p.right), v.dot(p.up)))
    along, up = flat(along), flat(up)
    t = along.normalized()
    tall = up.dot(Vector((-t.y, t.x)))
    q = p.moved(turn=math.atan2(t.y, t.x))
    q.skin = skin
    print("SCRIPT %.3f long, %.4f tall, leaning %.2f, turned %.0f" % (along.length, tall, up.dot(t) / tall, math.degrees(math.atan2(t.y, t.x))))
    return badges.vw_1300(q, along.length, tall, up.dot(t) / tall)


def tail_lamps(parts, skin, over):
    """The lamp of 1968 to 1972: a pod in the body's colour on a black gasket, with a bright rim, orange glass above, red with a reflector in the middle, and clear glass at the foot."""
    def surface(x, z, bulge=1.0):
        """The lens: upright, and round across and along."""
        y = np.interp(z, [.473, .499, .593, .688, .717], [-1.7630, -1.7450, -1.7080, -1.6600, -1.6450])
        u, v = (x - .566) / .058, (z - .593) / .098
        return float(y) - .024 * bulge * max(1 - u * u * .8, 0) * max(1 - v * v * v * v, 0) - .004
    right = []
    ring, gum = [Vector(p) for p in smooth_loop(LENS, 2)], [Vector(p) for p in smooth_loop(POD, 2)]
    mid = Vector((.566, .592))
    rows, edge, rim = [], [], []
    for p, g in zip(ring, gum):
        h = FROM_BACK.shoot(over, g)
        a = h[0]
        b = Vector((p.x, surface(p.x, p.y) + .003, p.y))
        o = (p - mid).normalized()
        wide = p + o * .008
        c = Vector((wide.x, surface(p.x, p.y) + .006, wide.y))
        rows.append(bezier(a + h[1] * -.001, a.lerp(c, .30) + Vector((0, -abs(a.y - c.y) * .30, 0)), a.lerp(c, .72) + Vector((0, -abs(a.y - c.y) * .22, 0)), c, 5))
        edge.append((a, h[1]))
        rim.append([c + Vector((o.x * .001, .002, o.y * .001)), Vector((wide.x - o.x * .001, c.y - .0065, wide.y - o.y * .001)), Vector((p.x + o.x * .003, c.y - .0095, p.y + o.y * .003)), Vector((p.x - o.x * .001, c.y - .0060, p.y - o.y * .001)), b])
    pod = sheet(rows + rows[:1], PAINT, (0, 1, 0), "pod")
    finish(pod, 60)
    right += [pod, press(edge, [(-.005, -.0005), (-.003, .0045), (.002, .0045), (.004, -.0005)], TIRE, (.566, -1.70, .592), True)]
    bright = sheet(rim + rim[:1], CHROME, (0, 1, 0), "rim")
    finish(bright, 60)
    right.append(bright)
    # The glass, in level rows, so that the colours meet on a straight line.
    def across(z):
        xs = [a.x + (b.x - a.x) * (z - a.y) / (b.y - a.y) for a, b in zip(ring, ring[1:] + ring[:1]) if min(a.y, b.y) <= z < max(a.y, b.y)]
        return min(xs), max(xs)
    top, low = max(p.y for p in ring), min(p.y for p in ring)
    for z0, z1, n, m in ((low + .0008, .5455, 4, REFLECTOR), (.5455, .553, 1, TAIL), (.553, .585, 4, TAIL), (.585, .632, 3, TAIL), (.632, top - .0008, 6, AMBER)):
        grid, band = [], z0 == .553
        for k in range(n + 1):
            t = k / n
            z = z0 + (z1 - z0) * (1 - (1 - t) ** 1.7 if m == AMBER else t ** 1.6 if m == REFLECTOR else t)
            x0, x1 = across(z)
            grid.append([Vector((x, surface(x, z) - ((.0024 if band else .0018 if m == REFLECTOR else .0010) if (i + k * band) % 2 and 0 < k < n else 0), z)) for i, x in enumerate(np.linspace(x0, x1, 11))])
        glass = sheet(grid, m, (0, 1, 0), "lens")
        right.append(deep(glass, 1.0 if m == REFLECTOR else .70 if m == AMBER else .25 if band else 1.05, 8 if band or m == REFLECTOR else 30))
        if z1 < .68:
            x0, x1 = across(z1)
            right.append(tube([Vector((x, surface(x, z1) - .0004, z1)) for x in np.linspace(x0 + .001, x1 - .001, 9)], .0011, TRIM, 4))
    for x, z in ((.5245, .6205), (.6075, .6205), (.566, .5055)):
        right.append(turned([(-.001, .0040), (.0016, .0036), (.0024, 0)], 10, RIM, (x, surface(x, z), z), (0, -1, 0)))
    parts += both(right)


def smooth_loop(pts, n):
    """A soft closed curve through the points."""
    p, out = [Vector(q) for q in pts], []
    m = len(p)
    for i in range(m):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % m], p[(i + 2) % m]
        for k in range(n):
            t = k / n
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


BEAM_F = [(.745, 1.648), (.746, 1.676), (.740, 1.710), (.724, 1.747), (.694, 1.782), (.640, 1.811), (.530, 1.842), (.420, 1.868), (.310, 1.890), (.150, 1.913), (0, 1.920)]
BEAM_R = [(.738, -1.706), (.735, -1.736), (.722, -1.771), (.690, -1.816), (.640, -1.861), (.555, -1.922), (.460, -1.982), (.360, -2.036), (.250, -2.072), (.120, -2.094), (0, -2.100)]
BEAM_Z = (.447, .400)


def bumpers(parts, skin, over):
    """Square one-piece bumpers with a black strip in the groove of their face, on brackets that come through the wings."""
    for half, c, inside, bolts in ((BEAM_F, BEAM_Z[0], 1, (.310, .530)), (BEAM_R, BEAM_Z[1], -1, (.360, .555))):
        path = plan(half, 2)
        profile = [(c - .036, .020), (c - .0455, .008), (c - .041, .0005), (c - .016, 0), (c - .0115, .0010), (c - .0100, .0060), (c + .0100, .0060), (c + .0115, .0010), (c + .030, .0004), (c + .0365, .0030), (c + .0405, .0085), (c + .0490, .0440), (c + .0470, .0450), (c + .036, .014), (c, .012)]
        beam = wrap(path, profile, CHROME, bands={5: TIRE})
        if inside < 0:
            # The ends of the rear one are cut at a slant.
            for v in beam.data.vertices:
                v.co.y += (v.co.z - c) * .30 * smooth(.700, .738, abs(v.co.x))
        parts.append(beam)
        for x in bolts:
            for k in SIDES:
                i = min(range(len(path)), key=lambda i: abs(path[i].x - k * x))
                t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
                n = Vector((-t.y, t.x))
                n = n if n.y * inside > 0 else -n
                parts.append(turned([(-.004, .0085), (.002, .0080), (.0050, .0055), (.0062, 0)], 14, CHROME, Vector((path[i].x - n.x * .0055, path[i].y - n.y * .0055, c)), (n.x, n.y, 0)))
    right = []
    for frame, spot_, beam in ((FROM_FRONT, (.341, .463), (.353, 1.850, .478)), (FROM_BACK, (.418, .424), (.425, -1.965, .428))):
        x, z = spot_
        right.append(slot(over, frame, (x, z - .040), (x, z + .032), .034, TIRE, .0025))
        a = frame.shoot(over, (x, z - .012))[0]
        b = Vector(beam)
        right.append(sheet([[a + Vector((d, 0, .014)), b + Vector((d, 0, .004)), b + Vector((d, 0, -.03)), a + Vector((d, 0, -.028)), a + Vector((d, 0, .014))] for d in (-.006, .006)], TIRE, (-1, 0, 0), "arm"))
        for d, look in ((-.006, 1), (.006, -1)):
            right.append(sheet([[a + Vector((d, 0, .014)), b + Vector((d, 0, .004))], [a + Vector((d, 0, -.028)), b + Vector((d, 0, -.03))]], TIRE, (look, 0, 0), "arm"))
    # The two tail pipes.
    right += [tube([(.172, -1.80, .292), (.171, -1.95, .288), (.170, -2.120, .280)], .0185, RIM, 16), turned([(.0005, .0162), (.0010, .0150), (-.030, .0140), (-.030, 0)], 16, TIRE, (.170, -2.1200, .280), (0, -1, -.05)), turned([(-.002, .0185), (.0015, .0178), (.0010, .0150)], 16, RIM, (.170, -2.1200, .280), (0, -1, -.05))]
    parts += both(right)
    parts += number_plate(Vector((0, 1.931, .447)), False, TRIM, PLATE, (.412, .094), label=PLATE_TEXT)


def mirror(parts, skin):
    """The driver's mirror: a bright head, narrower at the top, on a short arm from the door."""
    at, nor = SIDE_L.shoot(skin, (.522, .996))[:2]
    parts += [turned([(-.004, .0150), (.004, .0145), (.012, .0115), (.017, .0060), (.018, 0)], 16, CHROME, at, nor)]
    c = Vector((-.748, .508, 1.043))
    joint = at + nor * .012
    parts.append(tube([joint, joint + Vector((-.020, .008, .022)), c + Vector((.045, .012, -.012)), c + Vector((0, .010, -.008))], .0052, CHROME, 8))
    line = [(-.018, .068, .012), (.026, .062, .016), (.052, -.010, .018), (.040, -.058, .020), (-.036, -.062, .020), (-.052, -.022, .018)]
    outline = [Vector(p[:2]) for p in rounded(line, .02, 4)]
    turn = Matrix.Rotation(.20, 4, "Z")
    rows = []
    for k, d in ((1.0, -.004), (1.02, .001), (1.0, .007), (.90, .017), (.70, .026), (.40, .032), (.02, .034)):
        rows.append([c + turn @ Vector((-p.x * k, d, p.y * k)) for p in outline + outline[:1]])
    head = sheet(rows, CHROME, (0, -1, 0), "head")
    finish(head, 50)
    glass = make("glass", [c + turn @ Vector((-p.x * .97, -.002, p.y * .97)) for p in outline], [list(range(len(outline)))], REFLECTOR)
    if glass.data.polygons[0].normal.y > 0:
        glass.data.flip_normals()
    parts += [head, glass]


def interior(parts):
    """Two seats without head restraints, a bench, and a flat dashboard with one round dial before the driver."""
    x, y, z = SEAT_AT
    for u in (-x, x):
        parts.append(box((u, y + .040, z - .078), (.460, .440, .120), SEAT, .050, 2, rot=(.07, 0, 0)))
        for k in range(5):
            parts.append(box((u + (k - 2) * .076, y - .186, z + .215), (.071, .070, .400), SEAT, .016, 1, rot=(.23, 0, 0)))
        parts.append(box((u, y - .224, z + .212), (.470, .100, .510), SEAT, .046, 2, rot=(.23, 0, 0), taper=(.86, 1)))
    parts += [box((0, -.660, .430), (1.18, .400, .150), SEAT, .050, 2), box((0, -.870, .690), (1.16, .120, .480), SEAT, .050, 2, rot=(.26, 0, 0)), box((0, -1.08, .880), (1.12, .40, .02), CABIN)]
    at = Matrix.Translation((-x, y + .318, z + .372)) @ Matrix.Rotation(1.10, 4, "X")
    for p in [tube([(.196 * math.cos(a), .196 * math.sin(a), 0) for a in np.linspace(0, math.tau, 28, False)], .0105, TRIM, 6, True), box((0, .004, 0), (.380, .040, .014), TRIM, .006), turned([(-.330, .022), (-.006, .030), (.006, .040), (.024, .032), (.026, 0)], 18, TRIM, (0, 0, 0), (0, 0, 1))]:
        p.data.transform(at)
        parts.append(p)
    parts += [box((0, .520, .915), (1.10, .110, .190), CABIN, .030, 3), box((0, .510, 1.008), (1.06, .150, .030), TRIM, .012, 2), turned([(-.004, .062), (.010, .060), (.012, .054)], 24, CHROME, (-x, .465, .930), (0, -1, .1)), turned([(.006, .054), (.007, 0)], 24, INK, (-x, .465, .930), (0, -1, .1)),
              box((-x, .4560, .938), (.004, .003, .040), PLATE, .001, 1), box((.02, .463, .925), (.150, .006, .080), TRIM, .006, 1), box((.33, .463, .925), (.300, .006, .100), TRIM, .010, 1),
              tube([(0, .200, .260), (0, .120, .400), (0, .060, .520)], .008, TRIM, 8), turned([(-.026, .014), (-.012, .022), (.013, .021), (.018, 0)], 12, TRIM, (0, .058, .525), (0, -.24, 1)), box((0, -.06, .330), (.110, 1.30, .160), CABIN, .040, 2), box((0, -.15, .250), (1.18, 1.36, .02), CABIN)]
    parts += looking_glass(.330, 1.315, (0, 1.400))


def underside(parts):
    """What one sees below the bumpers: the rear silencer and the front axle's tubes."""
    parts += [box((0, -1.72, .330), (.62, .16, .13), TRIM, .040, 2), tube([(-.50, 1.13, .26), (.50, 1.13, .26)], .024, TRIM, 8), tube([(-.50, 1.13, .38), (.50, 1.13, .38)], .024, TRIM, 8), tube([(-.55, -1.20, .322), (.55, -1.20, .322)], .034, TRIM, 8)]


def traffic(level):
    """The shell for the distance: the same lines with few points, wings and all."""
    far = level == "far"
    stations = [REAR, -1.91, -1.74, -1.56, -1.38, -1.18, -.95, -.70, -.35, .05, .72, .95, 1.18, 1.40, 1.56, 1.68, 1.76, FRONT] if far else [REAR, -1.90, -1.65, -1.38, -1.05, -.60, .05, .75, 1.10, 1.45, 1.70, FRONT]
    parts, hull = light(COACH, level, stations, ARCHES, [], (), .44)
    skin = Skin(hull)
    k = 2 if far else 3
    thin = lambda line, n: [Vector(p) for p in resample(line, sum((Vector(a) - Vector(b)).length for a, b in zip(line, line[1:] + line[:1])) / n)]
    parts += [decal(hull, FROM_BACK, thin(BACKLIGHT, 11 if far else 8), GLASS, .008), decal(hull, FROM_FRONT, thin([tuple(p) for p in SCREEN.outline()], 12 if far else 8), GLASS, .008)]
    right = [decal(hull, SIDE_R, thin(DOOR_GLASS, 10 if far else 7), GLASS), decal(hull, SIDE_R, thin(REAR_GLASS, 10 if far else 7), GLASS)]
    for w in (WING_F, WING_R):
        if w.feet is None:
            w.fit(Skin(COACH.hull()))
        count_ = 10 if far else 7
        angles = list(np.linspace(w.angles[0], w.angles[-1], count_))
        rows = w.rows(angles, (2, 2, 1) if far else (1, 1, 1))
        right.append(sheet(rows, PAINT, (-1, 0, 0), "wing"))
        right.append(sheet([[r[-1], r[-1] * .5 + r[0] * .5 - Vector((.05, 0, 0))] for r in rows[::2]], TRIM, (1, 0, 0), "liner"))
    disc = lambda c, r, n: [(c[0] + r * math.cos(i * math.tau / n), c[2] + r * math.sin(i * math.tau / n)) for i in range(n)]
    n = 8 if far else 6
    x, y, z = LAMP_AT
    right.append(turned([(-.09, .112), (.004, .100), (.006, 0)], n, LAMP, LAMP_AT, (0, 1, 0)))
    lens = thin(LENS, 8 if far else 5)
    cols = ((LENS[0][1] - .066, AMBER, 1), (LENS[0][1] - .066, TAIL, -1))
    for low, high, m in ((.495, .632, TAIL), (.632, .690, AMBER)):
        w0, w1 = (.510, .622) if m == TAIL else (.512, .620), (.508, .622) if m == TAIL else (.545, .590)
        q = [Vector((w0[0], -1.750 if m == TAIL else -1.722, low)), Vector((w0[1], -1.735 if m == TAIL else -1.705, low)), Vector((w1[1], -1.710 if m == TAIL else -1.668, high)), Vector((w1[0], -1.728 if m == TAIL else -1.675, high))]
        right.append(box((sum(p.x for p in q) / 4, sum(p.y for p in q) / 4 + .015, (low + high) / 2), (.108 if m == TAIL else .080, .045, high - low), m, 0, rot=(-.42, 0, 0)))
    if far:
        right += [box((.700, -.030, .270), (.095, 1.44, .046), TIRE), box((.525, 1.340, .852), (.055, .17, .036), CHROME), box((.522, 1.405, .850), (.058, .05, .034), AMBER)]
        parts.append(decal(hull, FROM_BACK, [(-.386, 1.004), (-.386, .944), (0, 1.006), (.386, .944), (.386, 1.004), (0, 1.049)], SATIN, .004))
        right.append(decal(hull, FROM_BACK, [(.033, .866), (.342, .793), (.360, .861), (.030, .928)], SATIN, .004))
    else:
        right.append(box((.700, -.030, .270), (.095, 1.44, .046), TIRE))
    parts += both(right)
    for half, c in ((BEAM_F, BEAM_Z[0]), (BEAM_R, BEAM_Z[1])):
        half = [half[i] for i in ((0, 3, 5, 8, len(half) - 1) if far else (0, 4, len(half) - 1))]
        parts.append(wrap(plan(half, 0), [(c - .044, .012), (c - .040, 0), (c + .036, 0), (c + .046, .040)], CHROME))
    return parts + [box((0, 1.929, .447), (.412, .012, .094), TRIM), box((0, -1.898, .641), (.276, .012, .200), TRIM)]


def build():
    parts, panes = [], []
    hull, skin = shell(parts, panes)
    side = wings(parts, skin)
    over = Skin(*[o for o in parts if o.name.startswith("wing")])
    flanks(parts, skin, over)
    lamps(parts, skin, over)
    bonnet(parts, skin, over)
    wipers(parts, behind_screen(), skin)
    lid(parts, skin, hull)
    tail_lamps(parts, skin, over)
    bumpers(parts, skin, over)
    mirror(parts, skin)
    interior(parts)
    beside_wheels(parts, ARCHES[1], .43)
    underside(parts)
    return done(parts, panes, wheel())


def behind_screen():
    hull = COACH.hull()
    skin = behind(hull, lambda x: SCREEN.y(1, x) + .035)
    bpy.data.objects.remove(hull)
    return skin


if __name__ == "__main__":
    run(Spec("beetle", AXLE, RADIUS, .145, TRACK, .190, lambda p: True, lift=.012, far_only=traffic, disc=RIM, far_glass=False, bright=lambda p: OPEN.get(spot_of(p), 0)), build)
