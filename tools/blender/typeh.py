"""Citroën's corrugated front-wheel-drive van, the late panel van of 1970 to 1981 as sold in France. Run as in carkit.py.

Nearly all of it is flat sheet with pressed ribs, so it is not cut out of one skin like the cars: every panel is a drawing board of its own
(`Face`), measured by laying photos flat onto it. Ribs are shells on the panel, 42.7 mm apart on the body and 40.8 mm on the cab.
All numbers are those of the level van, whose front axle lies at the height PIVOT[1]. It stands nose down by TILT, as empty ones do.
Cab doors hinged at the back, the low shelf ahead of the front wheel and the split rear plate are French; vans for the Netherlands had other ones.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, TRACK, RADIUS = 1.250, (.805, .825), .345
TILT, PIVOT = math.radians(.5), (1.25, .312)
SEAT_AT = (.430, 1.000, .900)
PLATE_TEXT = "4172 QN 75"
REAR = -1.765


def tilted(objs):
    """Tips the level parts forward and lifts them onto the wheels."""
    m = Matrix.Translation((0, PIVOT[0], RADIUS)) @ Matrix.Rotation(-TILT, 4, "X") @ Matrix.Translation((0, -PIVOT[0], -PIVOT[1]))
    for o in objs:
        o.data.transform(m)
    return objs


def bead(face, line, profile, material, closed=True, step=.05):
    """A moulding along a line on a face. profile: (to the left of the line, height above the sheet)."""
    pts = resample([p[:2] for p in line], step, closed)
    n, m, rows = len(pts), len(profile), []
    for i, p in enumerate(pts):
        a = pts[i - 1] if i or closed else p
        b = pts[(i + 1) % n] if i < n - 1 or closed else p
        t, s = (b - a).normalized(), 1.0
        if (p - a).length > 1e-6 and (b - p).length > 1e-6:
            # In a corner the strip keeps its width.
            s = 1 / max(.5, abs(t.dot((b - p).normalized())))
        rows.append([face(p.x - t.y * c * s, p.y + t.x * c * s, h) for c, h in profile])
    if closed:
        rows.append(rows[0])
    q = pts[0]
    o = sheet(rows, material, -face.normal(q.x, q.y), "bead")
    # The crown decides which way it faces: a sheet with steep sides may cancel itself out.
    k = max(range(m), key=lambda i: profile[i][1])
    top = [f for f in o.data.polygons if k in [i % m for i in f.vertices]]
    if sum(f.normal.dot(face.normal(q.x, q.y)) * f.area for f in top) < 0:
        o.data.flip_normals()
    finish(o, 40)
    return o


def gap(face, line, width=.010, material=TIRE, closed=False, h=.0015, step=.10):
    """A rubber or a dark joint between two panels: a flat strip."""
    return bead(face, line, [(-width / 2, h - .003), (-width / 2 + .001, h), (width / 2 - .001, h), (width / 2, h - .003)], material, closed, step)


def pane(face, line, seal=.016, sunk=.006, rise=.008):
    """Flat glass in a rubber section that stands proud of the sheet: (glass, rubber)."""
    glass = panel(face, line, material=GLASS, h=-sunk)[0]
    rubber = bead(face, line, [(-seal * .45, -sunk - .004), (-seal * .45, rise * .4), (-seal * .1, rise), (seal * .35, rise * .8), (seal * .55, -.001)], TIRE, True, .06)
    return glass, rubber


def slab(face, outline, depth, material=PAINT, h=0.0):
    """The folded edge of a sheet: a wall from the outline back into the body."""
    pts = [Vector(p[:2]) for p in outline]
    n = len(pts)
    vs = [face(p.x, p.y, h) for p in pts] + [face(p.x, p.y, h - depth) for p in pts]
    o = make("edge", vs, [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)], material)
    mid = sum(vs[:n], Vector()) / n
    if sum((f.center - mid).dot(f.normal) * f.area for f in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


@badges.marked(2)
def small(objs):
    """Rivets, screws, louvres: gone in the version for 16 to 68 m, as lettering is."""
    return objs


def pit(face, line, depth, material=PAINT):
    """A groove or hollow: its floor and the walls down to it. The panel around needs a hole of the same outline."""
    walls = slab(face, line, depth, material)
    walls.data.flip_normals()
    return [panel(face, line, material=material, h=-depth)[0], walls]


def boss(face, line, high, edge, material=PAINT, h=0.0):
    """A pressed field that stands proud of the sheet, with sloping edges."""
    top = badges.grown(line, -edge)
    n = len(line)
    vs = [face(p[0], p[1], h - .0005) for p in line] + [face(p[0], p[1], h + high) for p in top]
    o = make("boss", vs, [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)], material)
    mid = sum(vs[:n], Vector()) / n
    if sum((f.center - mid).dot(f.normal) * f.area for f in o.data.polygons) < 0:
        o.data.flip_normals()
    return [o] + panel(face, top, material=material, h=h + high)


class Face:
    """A pressed sheet as a drawing board: face(u, v, h) is the point h in front of it. point(u, v) lays the board out, `out` tells which way it looks."""

    def __init__(self, point, out):
        self.point, self.out = lambda u, v: Vector(point(u, v)), Vector(out)

    def normal(self, u, v):
        a, b, c = self.point(u, v), self.point(u + .004, v), self.point(u, v + .004)
        n = (b - a).cross(c - a).normalized()
        return n if n.dot(self.out) > 0 else -n

    def __call__(self, u, v, h=0.0):
        return self.point(u, v) + self.normal(u, v) * h if h else self.point(u, v)

    def place(self, u, v, h=0.0):
        """The same spot for the emblems of badges.py."""
        return badges.Place(self(u, v, h), self.normal(u, v))


def crossings(outline, t):
    xs = []
    for a, b in zip(outline, outline[1:] + outline[:1]):
        if min(a[1], b[1]) <= t < max(a[1], b[1]):
            xs.append(a[0] + (b[0] - a[0]) * (t - a[1]) / (b[1] - a[1]))
    return sorted(xs)


def runs(outline, holes, t, half=.0135):
    """Where a rib at the height t may lie between the edges."""
    free = None
    for v in (t - half - .004, t, t + half + .004):
        xs = crossings(outline, v)
        now = list(zip(xs[::2], xs[1::2]))
        for h in holes:
            ys = crossings(h, v)
            for a, b in zip(ys[::2], ys[1::2]):
                now = [q for p in now for q in ((p[0], min(p[1], a)), (max(p[0], b), p[1])) if q[1] > q[0]]
        free = now if free is None else [(max(a[0], b[0]), min(a[1], b[1])) for a in free for b in now if min(a[1], b[1]) - max(a[0], b[0]) > 0]
    return [f for f in free if f[1] - f[0] > .05]


def turn_to(o, look):
    """Turns a sheet around if it does not face `look`."""
    if sum((p.normal.dot(Vector(look)) * p.area for p in o.data.polygons), 0.0) < 0:
        o.data.flip_normals()
    return o


def panel(face, outline, holes=(), material=PAINT, h=0.0, back=None, bands=(.58, .88, 1.22)):
    """A flat sheet with holes. bands: heights at which a tall one gets points of its own, because the light near the ground is stored per
    point: without them the shade at the foot of a wall runs evenly up to the roof. back: material of a lining seen from inside."""
    vs, edges = [], []

    def split(loop):
        out = []
        for a, b in zip(loop, loop[1:] + loop[:1]):
            a, b = Vector(a[:2]), Vector(b[:2])
            out.append(a)
            if abs(b.y - a.y) > .5:
                out += [a.lerp(b, t) for t in sorted((c - a.y) / (b.y - a.y) for c in bands if min(a.y, b.y) + .05 < c < max(a.y, b.y) - .05)]
        return out
    for loop in (outline, *holes):
        n, loop = len(vs), split(list(loop))
        vs += loop
        edges += [(n + i, n + (i + 1) % len(loop)) for i in range(len(loop))]
    lo, hi, left, right = min(p.y for p in vs), max(p.y for p in vs), min(p.x for p in vs), max(p.x for p in vs)
    if hi - lo > .5:
        for c in bands:
            for u in np.linspace(left, right, max(2, round((right - left) / .55)) + 1)[1:-1]:
                p = Vector((u, c))
                near = min((p - q).length for q in vs)
                if lo + .05 < c < hi - .05 and near > .08 and badges.within(outline, p) and not any(badges.within(x, p) for x in holes):
                    vs.append(p)
    v, _, f, *_ = delaunay_2d_cdt(vs, edges, [], 1, 1e-6)
    fs = []
    for t in f:
        m = sum((v[i] for i in t), Vector((0, 0))) / 3
        if badges.within(outline, m) and not any(badges.within(x, m) for x in holes):
            fs.append(list(t))
    pts = [face(p.x, p.y, h) for p in v]
    out = [turn_to(make("panel", pts, fs, material), face.out)]
    if back is not None:
        out.append(turn_to(make("lining", [p - face.normal(q.x, q.y) * .012 for p, q in zip(pts, v)], fs, back), -face.out))
    for o in out:
        finish(o, 30)
    return out


# A pressed rib: half its width and its height, and how it runs out at the ends (share of width and height at a distance from the tip).
PITCH, HALF, HIGH = .0427, .0132, .0075
TIP = ((0, 0, 0), (.006, .42, .20), (.020, .80, .62), (.044, 1, 1))


def rib(face, a, b, v, half=HALF, high=HIGH):
    """One level rib from u = a to b at the height v."""
    return ridge(face, (a, v), (b, v), half, high)


def ridge(face, a, b, half=HALF, high=HIGH):
    """One rib from a to b, two points of the face."""
    a, b = Vector(a), Vector(b)
    d, long = (b - a).normalized(), (b - a).length
    n, short = Vector((-d.y, d.x)), min(1, long / .10)
    stations = [(t * short, w, k) for t, w, k in TIP] + [(long - t * short, w, k) for t, w, k in TIP[::-1]]
    rows = []
    for t, w, k in stations:
        p = a + d * t
        rows.append([face(*(p + n * (half * w * s)), high * k * c - (.0006 if c == 0 else 0)) for s, c in ((-1, 0), (-.56, .74), (0, 1), (.56, .74), (1, 0))])
    m = (a + b) / 2
    o = sheet(rows, PAINT, -face.normal(m.x, m.y), "rib")
    finish(o, 38)
    return o


# --- The faces of the van ---------------------------------------------------------------------

def door_x(y, z):
    return .893 - .22 * (y - .85) - .03 * (z - .87)


def edge_y(z):
    """The raked front edge of the cab door."""
    return 1.887 - .30 * (z - .72)


def seam_at(z):
    """Where the grille box meets the panel beside it: (x, y)."""
    return .443 - .1510 * (z - .4455), 2.195 - .0803 * (z - .4455)


def cheek(x, z):
    """The panel between cab door and grille box."""
    y0 = edge_y(z)
    x0, (x1, y1) = door_x(y0, z), seam_at(z)
    return x, y0 + (y1 - y0) * (x - x0) / (x1 - x0), z


def front_y(z):
    return 2.262 - (z - .586) * .096


SIDE = Face(lambda y, z: (.953 - .041 * z, y, z), (1, 0, 0))
SLIDE = Face(lambda y, z: (1.006 - .0404 * z, y, z), (1, 0, 0))
DOOR = Face(lambda y, z: (door_x(y, z), y, z), (1, .2, 0))
CHEEK = Face(cheek, (.7, .7, 0))
FRONT = Face(lambda x, z: (x, front_y(z), z), (0, 1, 0))
SCREEN = Face(lambda x, z: (x, 1.715 - .3565 * (z - 1.383), z), (0, 1, .3))
TAIL = Face(lambda x, z: (x, REAR, z), (0, -1, 0))

RIB_CAB = .0408
# The ribs of the cab door from the window down, rear and front end.
DOOR_RIBS = [(.868, 1.656), (.872, 1.600), (.942, 1.616), (.868, 1.733), (.868, 1.745), (1.013, 1.757), (.868, 1.770), (.868, 1.783), (.868, 1.795), (.868, 1.807), (1.398, 1.820), (1.465, 1.832), (1.520, 1.843), (1.558, 1.750), (1.588, 1.855), (1.610, 1.787)]
# Those of the panel beside the grille, inner and outer end.
CHEEK_RIBS = [(.347, .644), (.354, .644), (.360, .642), (.367, .640), (.373, .637), (.378, .636), (.385, .634), (.391, .633), (.399, .631), (.405, .630), (.412, .596), (.419, .626), (.426, .624), (.432, .624)]
WINDOW = rounded([(.919, 1.752), (1.528, 1.749, .110), (1.666, 1.288, .125), (.914, 1.295)], .080, 6)
DOOR_LINE = [(.848, 1.815), (.848, .865), (1.10, .867), (1.275, .867), (1.340, .857), (1.400, .834), (1.478, .787), (1.542, .726), (1.584, .669), (1.606, .614), (1.730, .612), (1.800, .628), (1.858, .668), (1.8885, .700), (1.5505, 1.815)]
WINDSCREEN = rounded([(-.632, 1.383), (.632, 1.383), (.657, 1.770), (-.657, 1.770)], .085, 7)
ARCH_F = smooth_line([(.846, .335), (.868, .440), (.948, .562), (1.059, .648), (1.170, .692), (1.304, .701), (1.425, .665), (1.506, .612), (1.565, .540), (1.605, .450), (1.622, .365)], 3)
FLARE = smooth_line([(.846, .420), (.922, .573), (.985, .664), (1.076, .735), (1.183, .772), (1.316, .780), (1.420, .752), (1.500, .700), (1.566, .633), (1.620, .555), (1.660, .460), (1.690, .372)], 3)


def ribs(face, outline, start, pitch=PITCH, holes=(), skip=(), margin=(.03, .03), lo=None, hi=None, limits=None):
    """All ribs of a panel. margin: clear of its rear or left, and of its front or right edge. limits(v): (u0, u1) for one height, None for the whole."""
    out = []
    z0, z1 = min(p[1] for p in outline), max(p[1] for p in outline)
    z0, z1 = z0 if lo is None else lo, z1 if hi is None else hi
    k = math.ceil((z0 - start) / pitch - 1e-6)
    while start + k * pitch <= z1 + 1e-6:
        v = start + k * pitch
        k += 1
        for a, b in runs([tuple(p[:2]) for p in outline], [[tuple(p[:2]) for p in h] for h in (*holes, *skip)], v):
            a, b = a + margin[0], b - margin[1]
            if limits and limits(v):
                a, b = max(a, limits(v)[0]), min(b, limits(v)[1])
            if b - a > .05:
                out.append(rib(face, a, b, v))
    return out


def cab_door(parts, panes):
    """Hinged at the back, as sold in France until the end: only the vans for the Netherlands had their hinges in front."""
    right = panel(DOOR, DOOR_LINE, [WINDOW], back=CABIN)
    right += [rib(DOOR, a, b, 1.275 - RIB_CAB * k) for k, (a, b) in enumerate(DOOR_RIBS)]
    right.append(rib(DOOR, .876, 1.503, 1.780))
    # Two more stand upright between the window and the edges.
    right += [ridge(DOOR, (.883, 1.308), (.883, 1.756), .0095, .0050), ridge(DOOR, (1.677, 1.305), (1.552, 1.742), .0095, .0050)]
    glass, rubber = pane(DOOR, WINDOW, .017)
    panes += both([glass])
    # The rubber all around the door, thickest along the pillar.
    right += [rubber, gap(DOOR, DOOR_LINE, .0085, closed=True, step=.3), slab(DOOR, WINDOW, .030, TRIM)]
    # The sliding windows overlap at a bar, each with a knob to push it by.
    right += [gap(DOOR, [(1.232, 1.292), (1.232, 1.752)], .026, TIRE, h=-.002, step=1), gap(DOOR, [(1.232, 1.300), (1.232, 1.745)], .007, RIM, h=0, step=1)]
    right += small([turned([(-.008, .0105), (.004, .0105), (.007, .008), (.007, 0)], 12, RIM, DOOR(y, 1.523), DOOR.normal(y, 1.523)) for y in (1.548, 1.158)])
    # The hinge: half a cone on a pressed plate; the lower one sits in the fold under the door.
    plate_ = [(.850, 1.222), (.884, 1.222), (.912, 1.215), (.929, 1.192), (.912, 1.169), (.884, 1.162), (.850, 1.162)]
    right += small([bead(DOOR, smooth_line(plate_, 3), [(-.004, -.001), (0, .0035), (.004, -.001)], PAINT, False, .012)])
    ahead = (DOOR(1.0, 1.192) - DOOR(.85, 1.192)).normalized()
    right.append(turned([(-.004, .0190), (.016, .0180), (.040, .0120), (.060, .0050), (.066, 0)], 14, PAINT, DOOR(.853, 1.192, .003), ahead))
    right.append(turned([(-.016, 0), (-.016, .0075), (.016, .0075), (.016, 0)], 10, PAINT, DOOR(.846, .884, .008), (0, 0, 1)))
    # A lever that points backwards, on an oval foot with the lock in it.
    n = DOOR.normal(1.667, 1.232)
    foot = [(1.667 + .013 * math.cos(a), 1.232 + .028 * math.sin(a)) for a in np.linspace(0, math.tau, 20, False)]
    right += boss(DOOR, foot, .0045, .003, CHROME) + [turned([(.002, .0125), (.018, .0110), (.024, .0095), (.034, .0095), (.037, .006), (.037, 0)], 16, CHROME, DOOR(1.664, 1.236), n)]
    path = [DOOR(1.668, 1.237, .028), DOOR(1.650, 1.240, .031), DOOR(1.625, 1.236, .034), DOOR(1.598, 1.226, .034), DOOR(1.572, 1.218, .031), DOOR(1.552, 1.218, .028)]
    right.append(lever(path, [(.0085, .006), (.0085, .0055), (.0070, .0050), (.0062, .0045), (.0055, .0040), (.0030, .0025)], n))
    right += mirror() + flange()
    parts += both(right)


def mirror():
    """A mirror on an arm that clamps to the front edge of the door."""
    n = DOOR.normal(1.576, 1.670)
    at, look = Vector((1.020, 1.590, 1.655)), Vector((-.30, -1, .02)).normalized()
    side = look.cross(Vector((0, 0, 1))).normalized()
    head = Face(lambda u, v: at + side * u + Vector((0, 0, v)), look)
    line = rounded([(-.066, -.098), (.066, -.098), (.074, .02), (.066, .098), (-.066, .098), (-.074, .02)], .030, 4)
    n_ = len(line)
    rows = [[head(p[0] * k, p[1] * k, h) for p in line + line[:1]] for k, h in ((.955, .0005), (1.0, -.004), (1.0, -.010), (.93, -.022), (.70, -.032), (.30, -.036))]
    shell = sheet(rows, TIRE, look, "mirror")
    finish(shell, 40)
    out = [shell, turn_to(make("mirror end", rows[-1][:-1], [list(range(n_))], TIRE), -look)] + panel(head, badges.grown(line, -.005), material=REFLECTOR, h=.0008)
    clamp = [DOOR(1.576, z, h) for z, h in ((1.640, .006), (1.700, .006))]
    out += [box(sum(clamp, Vector()) / 2 + n * .008, (.022, .026, .058), PAINT, .004, 1),
            tube([DOOR(1.576, 1.655, .024), DOOR(1.576, 1.715, .024), DOOR(1.574, 1.735, .034), DOOR(1.570, 1.742, .060), at + Vector((-.030, .040, .020)), at + Vector((0, .034, .002))], .0052, RIM, 8)]
    return out


def flange():
    """Cab and box are bolted together along an angle that stands proud, with a row of pointed rivets."""
    rows = [[DOOR(y, z, h) for y, h in ((.8545, -.004), (.8545, .017), (.8515, .0195), (.8385, .0195), (.8365, .017), (.8360, -.004))] for z in (.378, .784, 1.30, 1.822)]
    o = sheet(rows, PAINT, (-1, 0, 0), "flange")
    finish(o, 40)
    out = [o]
    return out + small([turned([(.0, .0060), (.0035, .0055), (.0105, 0)], 8, PAINT, DOOR(.845, z, .019), DOOR.normal(.845, z)) for z in np.linspace(.932, 1.750, 11)])


def lever(path, half, look, material=CHROME, n=10):
    """A forged handle: an oval bar whose section changes along the path. half: (up, out) for every point."""
    rows, look = [], Vector(look)
    path = [Vector(p) for p in path]
    for i, (p, (a, b)) in enumerate(zip(path, half)):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        up = look.cross(t).normalized()
        out = t.cross(up)
        rows.append([p + up * math.cos(k * math.tau / n) * a + out * math.sin(k * math.tau / n) * b for k in range(n)])
    m = len(rows)
    vs = [v for r in rows for v in r]
    fs = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(m - 1) for k in range(n)]
    o = solid(make("lever", vs, fs + [list(range(n)), list(range((m - 1) * n, m * n))], material))
    finish(o, 50)
    return o


def cheeks(parts):
    """The two panels beside the grille, with vents along their upper edge, and the headlamps."""
    # Its rear edge follows the door.
    rear = [(door_x(edge_y(z), z) - .010, z) for z in (.700, .85, 1.0, 1.15, 1.318)]
    line = [(.442, .418), (.640, .414), (.650, .690)] + rear + [(seam_at(z)[0], z) for z in (1.243, 1.0, .75, .52)]
    vents = [rounded([(.647, 1.232), (.500, 1.202), (.500, 1.257), (.647, 1.286)], .015, 4), rounded([(.487, 1.197), (.345, 1.168), (.345, 1.223), (.487, 1.252)], .015, 4)]
    right = panel(CHEEK, line, [INDICATOR_HOLE])
    # The sheet is cut askew: its ribs rise towards the door, the upper ones more.
    for k, (a, b) in enumerate(CHEEK_RIBS):
        z, s = 1.133 - RIB_CAB * k, .115 - .0025 * k
        face = Face(lambda x, v, s=s: cheek(x, v + s * (x - .5)), CHEEK.out)
        # Two of them make room for the foot of the lamp.
        right += [rib(face, *q, z) for q in (((a, .468), (.542, b)) if k in (6, 7) else ((a, b),))]
    for v in vents:
        right += mesh(CHEEK, v)
    # Folded foot.
    right.append(bead(CHEEK, [(.632, .425), (.445, .429)], [(-.012, -.004), (-.010, .008), (.004, .009), (.012, -.001)], PAINT, False, .2))
    field = rounded([(.622, .592), (.437, .575), (.456, .466), (.616, .474)], .02, 4)
    for o in boss(CHEEK, field, .0035, .005):
        if o.name.startswith("panel"):
            bpy.data.objects.remove(o)
        else:
            right.append(o)
    right += panel(CHEEK, badges.grown(field, -.005), [INDICATOR_HOLE], h=.0035)
    # The rubber between panel and grille box.
    pts = [Vector((*seam_at(z), z)) for z in np.linspace(.425, 1.247, 8)]
    right.append(tube(pts, .0045, TIRE, 6))
    right.append(edging())
    right += headlamp() + indicator()
    parts += both(right)


def edging():
    """The flange the panel ends in along the door, a rounded strip from the sill to the gutter."""
    rows = []
    for z in (.414, .55, .69, .72, .90, 1.10, 1.300, 1.322, 1.5, 1.66, 1.826):
        y, low = edge_y(z), smooth(.72, .69, z)
        x, front = door_x(y, z), CHEEK if z < 1.31 else SCREEN
        rows.append([DOOR(y + .002 * low, z, -.006), DOOR(y + .001 + .002 * low, z, .0015), Vector((x + .0005, y + .0005, z)) + Vector((.004, .004, 0)), front(x - .010, z, .0060), front(x - .019 - .010 * low, z, .0045), front(x - .022 - .012 * low, z, -.002)])
    o = sheet(rows, PAINT, (-1, -1, 0), "edging")
    finish(o, 50)
    return o


def mesh(face, line, ring=.005):
    """An opening behind fine wire mesh in a pressed frame: from a few metres an even dark grey."""
    out = [panel(face, line, material=PLASTIC, h=.0012)[0], *small([bead(face, line, [(-ring * .7, .0008), (0, .0026), (ring, -.0008)], PAINT, True, .06)])]
    return out


def headlamp():
    """A separate lamp on a bracket: bullet-shaped shell, bright ring, fluted glass."""
    at, look = Vector((.555, 2.120, .972)), Vector((0, 1, -.01)).normalized()
    out = [turned([(.003, .0795), (.020, .0785), (.058, .0735), (.096, .063), (.126, .048), (.146, .030), (.156, .013), (.158, 0)], 28, PAINT, at, -look)]
    wide, glass = round_lamp(at, .0725, bulge=.020, rim=.0080, flutes=15)
    bpy.data.objects.remove(wide)
    out += [glass, turned([(-.007, .0800), (-.006, .0815), (.001, .0812), (.0055, .0785), (.0065, .0745), (.003, .0705)], 32, CHROME, at, look)]
    # Its foot stands on a small plate that covers two ribs.
    out += boss(CHEEK, rounded([(.473, .848), (.534, .848), (.527, .930), (.466, .930)], .008, 3), .022, .003)
    return out


def indicator():
    """An orange lens that looks straight ahead, in the hollow of a cream plate on the raked panel. The hollow is a wedge: it starts level
    with the plate on the side of the grille and is deepest behind the lens."""
    line = rounded([(.609, .480), (.494, .478), (.488, .566), (.611, .578)], .008, 3)
    a, b, c, d = (.514, .494), (.591, .496), (.593, .562), (.507, .552)
    out = [panel(CHEEK, line, [[a, b, c, d]], IVORY, .0135)[0], slab(CHEEK, line, .015, IVORY, .0135)]
    top, deep = .0135, -.030
    vs = [CHEEK(*a, top), CHEEK(*b, deep), CHEEK(*c, deep), CHEEK(*d, top), CHEEK(*b, top), CHEEK(*c, top)]
    middle = CHEEK(.553, .528, .02)
    for f in ((0, 1, 2, 3), (0, 1, 4), (3, 2, 5), (1, 2, 5, 4)):
        q = [vs[i] for i in f]
        out.append(turn_to(make("hollow", q, [list(range(len(q)))], IVORY), middle - sum(q, Vector()) / len(q)))
    out += small([turned([(.0, .004), (.0025, .003), (.0025, 0)], 8, RIM, CHEEK(x, .528, .0135), CHEEK.normal(x, .528)) for x in (.602, .498)])
    look = Vector((.20, 1, 0)).normalized()
    at = CHEEK(.562, .528, -.007)
    out += [turned([(-.034, .0305), (.001, .0305), (.001, .020)], 20, IVORY, at, look), turned([(0, .0310), (.001, .0325), (.006, .0320), (.008, .028)], 24, TIRE, at, look), cone(at + look * .005, look, .0295, .036, AMBER)]
    return out


INDICATOR_HOLE = [(.5565, .4955), (.590, .4962), (.592, .5615), (.5565, .5575)]


def grab():
    """A handle on each screen pillar, to climb in by."""
    pts = [SCREEN(x, z, h) for x, z, h in ((.676, 1.684, -.002), (.671, 1.683, .024), (.667, 1.672, .036), (.671, 1.640, .040), (.682, 1.575, .040), (.688, 1.548, .035), (.695, 1.540, .022), (.700, 1.540, -.002))]
    out = [tube(pts, .0062, PAINT, 8)]
    return out + [turned([(0, .011), (.003, .010), (.004, 0)], 10, PAINT, SCREEN(x, z), SCREEN.normal(x, z)) for x, z in ((.676, 1.684), (.700, 1.540))]


def dome(at, look, r, high, material, n=24, rings=5):
    """A lens like a cone with a round top, with rings pressed into it."""
    prof = [(0, r)]
    for i in range(1, rings + 1):
        t = i / rings
        prof.append((high * t, r * math.sqrt(max(0, 1 - t ** 2.2))))
    o = turned(prof, n, material, at, look)
    finish(o, 40)
    return o


def cone(at, look, r, high, material, n=24):
    """The lens of an indicator: a short collar, straight sides, a round tip."""
    o = turned([(0, r), (high * .16, r * .985), (high * .38, r * .86), (high * .62, r * .63), (high * .82, r * .39), (high * .95, r * .17), (high, 0)], n, material, at, look)
    finish(o, 40)
    return o


# --- Nose, bonnet, screen and cab roof ---------------------------------------------------------

BOX_TOP, BOX_ROUND = 1.250, .052


def box_row(z, y, shrink=0.0, drop=0.0):
    """The grille box in section, from its right seam around to the left one."""
    xs, ys = seam_at(min(z, 1.247))
    half = .418 - .1644 * (z - .4455) - shrink
    ys = min(ys, y - .002)
    line = bend((xs - shrink, ys, 0), (half, y, 0), (0, y, 0), .050, 7)
    row = [Vector((xs - shrink, ys, z))] + [Vector((p.x, p.y, z - drop)) for p in line]
    row += [Vector((half * t - .02 * t, y, z)) for t in (.55, .28)]
    return row + [Vector((0, y, z))] + [Vector((-p.x, p.y, p.z)) for p in row[::-1]]


def nose(parts):
    rows = [box_row(z, front_y(z) - d, s) for z, d, s in ((.412, .026, .010), (.4125, .008, .003), (.420, .001, 0), (.432, 0, 0), (.442, .004, 0))]
    rows += [box_row(z, front_y(z)) for z in np.linspace(.460, BOX_TOP - BOX_ROUND, 9)]
    for a in np.linspace(0, math.pi / 2, 7)[1:]:
        rows.append(box_row(BOX_TOP - BOX_ROUND + BOX_ROUND * math.sin(a), front_y(1.2) - (front_y(1.2) - 2.128) * (1 - math.cos(a)), .022 * (1 - math.cos(a))))
    o = sheet(rows, PAINT, (0, -1, 0), "nose")
    finish(o, 45)
    parts.append(o)
    grille(parts)
    # The bonnet: nearly flat, with soft shoulders, its front lip across the box.
    rows = []
    for t in np.linspace(0, 1, 9):
        z1 = 1.243 + (.690 - .315) * .205 * t
        x1 = .318 + (.688 - .318) * t
        y1 = 2.131 + (cheek(.688, 1.320)[1] - 2.131) * t
        # The edge follows the cheek, the middle runs from the lip to the foot of the screen.
        row = []
        for u, d in ((1.0, .010), (.995, .001), (.965, -.004), (.90, -.007), (.6, -.0105), (.3, -.012), (0, -.0125)):
            row.append(Vector((x1 * u, y1, z1 + .006 - d - .004 * t)))
        rows.append(row + [Vector((-p.x, p.y, p.z)) for p in row[-2::-1]])
    lip_ = [[p + Vector((0, d, -h)) for p in rows[0]] for d, h in ((.002, .012), (.008, .009), (.009, .004), (.005, .0008))]
    o = sheet(lip_ + rows, PAINT, (0, 0, -1), "bonnet")
    finish(o, 40)
    parts.append(o)
    parts.append(gap_line([Vector((.316, 2.137, 1.2515)), Vector((-.316, 2.137, 1.2515))], .005))
    parts += [turned([(0, .009), (.007, .008), (.010, 0)], 10, TRIM, (x, 1.990, 1.300), (0, .1, 1)) for x in (.110, -.110)]


def gap_line(pts, r, material=TIRE):
    return tube(pts, r, material, 6)


GRILLE = rounded(box_of(-.262, .262, .552, 1.140), .050, 6)
SLOTS, SLOT = [1.1120 - .01882 * k for k in range(29)], .0053


def grille(parts):
    """Two columns of louvres pressed out of the sheet beside a plain bar, in a thin bright frame, with the big chevrons on it."""
    holes = []
    for z in SLOTS:
        half = .2415 + .009 * (1.115 - z) / .54
        for k in SIDES:
            a, b = .0185 + .003 * (1.115 - z), half
            hole_ = [(k * a, z - SLOT), (k * b, z - SLOT), (k * b, z + SLOT - .004), (k * (b - .006), z + SLOT), (k * (a + .006), z + SLOT), (k * a, z + SLOT - .004)]
            holes.append(hole_)
    parts += panel(FRONT, badges.grown(GRILLE, -.004), material=TRIM, h=.0008)
    parts += panel(FRONT, badges.grown(GRILLE, -.002), holes, h=.0060)
    # Each louvre bulges a little over the slot below it.
    for z in SLOTS:
        for k in SIDES:
            a, b = sorted((k * (.024 + .003 * (1.115 - z)), k * (.236 + .009 * (1.115 - z) / .54)))
            rows = [[FRONT(x, z + .0094 + v, .0060 + h * w) for v, h in ((.0040, -.0002), (.0008, .0030), (-.0035, .0052), (-.0051, .0046), (-.0051, -.0004))] for x, w in ((a, 0), (a + .010, 1), (b - .010, 1), (b, 0))]
            o = sheet(rows, PAINT, (0, -1, 0), "louvre")
            finish(o, 50)
            parts += small([o])
    parts.append(bead(FRONT, GRILLE, [(-.0045, -.001), (-.0045, .0060), (-.0020, .0095), (.0020, .0095), (.0045, .0060), (.0045, -.001)], RIM, True, .08))
    for x0, x1 in ((.017, .232), (-.232, -.017)):
        parts += mesh(FRONT, rounded(box_of(x0, x1, 1.151, 1.206), .012, 4), .004)
    for k in SIDES:
        line = rounded([(k * .305, .474), (k * .374, .474), (k * .366, .614), (k * .300, .614)], .016, 4)
        parts += mesh(FRONT, line if k > 0 else line[::-1], .004)
    parts += chevrons()
    parts += number_plate(Vector((0, front_y(.499) + .012, .499)), False, TRIM, PLATE, (.500, .100), label=PLATE_TEXT)


@badges.emblem
def chevrons():
    """Each arm is a blade with a ridge along its middle, broad at the top and pointed at the foot. They stand on the louvres."""
    out = []
    for top in (1.0515, .961):
        for s in SIDES:
            tip = (s * .1215, top - .159)
            outer, ridge_, inner = (0, top), (0, top - .024), (0, top - .054)
            foot = (s * .1165, top - .161)
            crest = (s * .1185, top - .1595)
            # A dark edge all around lifts them off the pale louvres.
            back = [(0, top + .0045), (s * .1250, top - .1585), (s * .1240, top - .1650), (s * .1160, top - .1655), (0, top - .0590)]
            out.append(turn_to(make("badge", [FRONT(*p, .0118) for p in back], [[0, 1, 2, 3, 4]], TRIM), (0, 1, 0)))
            base, high = .0100, .0230
            vs = [FRONT(*outer, base + .004), FRONT(*ridge_, high), FRONT(*inner, base + .004), FRONT(*foot, base), FRONT(*crest, base + .004), FRONT(*tip, base)]
            fs = [[0, 1, 4, 5], [1, 2, 3, 4]]
            o = turn_to(make("badge", vs, fs, RIM), (0, 1, 0))
            finish(o, 10)
            out.append(o)
            sides_ = [FRONT(*p, 0) for p in (outer, tip, foot, inner)]
            walls = make("badge", [vs[0], vs[5], vs[3], vs[2], *sides_], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6]], RIM)
            m = sum(sides_, Vector()) / 4
            if sum((f.center - m).dot(f.normal) * f.area for f in walls.data.polygons) < 0:
                walls.data.flip_normals()
            out.append(walls)
    return out


def screen(parts, panes):
    """The flat front of the cab, between the two raked door edges."""
    def side(z):
        return door_x(edge_y(z), z) - .009
    line = [(side(z), z) for z in (1.300, 1.45, 1.6, 1.75, 1.843)]
    line = [(-x, z) for x, z in line] + [(x, z) for x, z in line[::-1]]
    out = panel(SCREEN, line, [WINDSCREEN], back=CABIN)
    glass, rubber = pane(SCREEN, WINDSCREEN, .024, .008, .010)
    panes.append(glass)
    parts += out + [rubber, slab(SCREEN, WINDSCREEN, .030, TRIM)]
    # The sheet is pressed forward around the glass.
    parts.append(bead(SCREEN, badges.grown(WINDSCREEN, .030), [(-.008, -.0006), (-.002, .0035), (.004, .0035), (.012, -.0006)], PAINT, True, .08))
    # What closes the gap between the doors and the gutter lies in the dark.
    parts += both(grab() + panel(DOOR, [(.850, 1.795), (1.560, 1.795), (1.545, 1.846), (.850, 1.846)], h=-.010))
    for x0, z0, x1, z1, x2, z2 in ((.264, 1.355, .649, 1.521, .343, 1.446), (-.305, 1.355, .046, 1.548, -.233, 1.444)):
        wipe(parts, (x0, z0), (x1, z1), (x2, z2))


def wipe(parts, foot, tip, heel):
    """A wiper: the arm rises from its foot to the middle of the blade."""
    n = SCREEN.normal(0, 1.5)
    at = SCREEN(*foot)
    mid = ((tip[0] + heel[0]) / 2, (tip[1] + heel[1]) / 2)
    parts += [turned([(-.002, .015), (.012, .014), (.020, .009), (.020, 0)], 14, TRIM, at, n), lever([SCREEN(foot[0] + (mid[0] - foot[0]) * t, foot[1] + (mid[1] - foot[1]) * t, h) for t, h in ((-.06, .016), (.1, .024), (.35, .030), (1, .024))], [(.0065, .004), (.0065, .004), (.0035, .0025), (.0025, .002)], n, RIM, 8)]
    parts.append(tube([SCREEN(heel[0] + (tip[0] - heel[0]) * t, heel[1] + (tip[1] - heel[1]) * t, .012) for t in np.linspace(0, 1, 5)], .0052, TRIM, 6))
    parts.append(tube([SCREEN(heel[0] + (tip[0] - heel[0]) * t, heel[1] + (tip[1] - heel[1]) * t, h) for t, h in ((.10, .013), (.32, .020), (.68, .020), (.90, .013))], .0032, TRIM, 5))


CAB_BACK, EAVE = .850, 1.836


def arch_z(u, top=2.178, foot=1.93):
    """The roof in section: a flat arc between tight shoulders. u: -1 to 1."""
    a = abs(u)
    return foot + (top - foot) * (.42 * (1 - a * a) + .58 * (1 - a ** 9) ** .55)


def cab_roof(parts):
    """A dome like a loaf: steep over the screen, highest at the back, where a band joins it to the box."""
    yf, us = 1.572, [*np.linspace(0, .5, 5), .6, .7, .78, .84, .88, .91, .935, .955, .978, 1.0]
    ts = [0, .012, .03, .07, .14, .24, .36, .48, .60, .70, .78, .85, .905, .945, .972, .990, 1.0]
    rows = []

    def point(u, t):
        a = abs(u)
        # The front corners are round: the last rows draw in at the sides.
        y = CAB_BACK + (yf - CAB_BACK) * t
        corner = max(0.0, (a - .90) / .10)
        y -= .055 * corner ** 2.2 * smooth(.80, 1, t)
        w = door_x(y, EAVE) + .002
        h = (2.169 - EAVE) * max(0.0, 1 - t ** 1.25) ** (1 / 2.9)
        x, z = w * a, EAVE + h * (.45 * (1 - a * a) + .55 * max(0.0, 1 - a ** 7.6) ** (1 / 1.76))
        # At the back it has the section of the box: sides that stand upright up to the shoulder.
        q, k = min(1, a / .955), 1 - smooth(.10, .92, t)
        x1 = w * q * (1 - .012 * (1 - k) * (a > .955))
        z1 = EAVE + (arch_z(q, 2.169) - EAVE) * h / (2.169 - EAVE) if a <= .955 else EAVE + (1.93 - EAVE) * h / (2.169 - EAVE) * (1 - (a - .955) / .045)
        return Vector((math.copysign(x + (x1 - x) * k, u), y, z + (z1 - z) * k))
    full = [-u for u in us[::-1]] + us[1:]
    for t in ts:
        rows.append([point(u, t) for u in full])
    o = sheet(rows, PAINT, (0, 0, -1), "dome")
    finish(o, 60)
    parts.append(o)
    # The same from inside, coarser.
    inner = [[Vector((p.x * .985, p.y, p.z - .012)) for p in (point(u, t) for u in full[::2])] for t in ts[::2]]
    parts.append(sheet(inner, CABIN, (0, 0, 1), "lining"))
    # Gutter around the cab: a lip over doors and screen.
    edge = [Vector((door_x(y, EAVE), y, EAVE)) for y in np.linspace(CAB_BACK, 1.520, 5)] + bend((door_x(1.52, EAVE), 1.52, EAVE), (door_x(1.575, EAVE), 1.575, EAVE), (.60, 1.575, EAVE), .05, 5)[1:] + [Vector((x, 1.575, EAVE)) for x in (.3, 0)]
    edge += [Vector((-p.x, p.y, p.z)) for p in edge[-2::-1]]
    rows = []
    for i, p in enumerate(edge):
        t = (edge[min(i + 1, len(edge) - 1)] - edge[max(i - 1, 0)]).normalized()
        q = Vector((t.y, -t.x, 0))
        if q.dot(Vector((p.x, p.y - .9, 0))) < 0:
            q = -q
        rows.append([p + q * d + Vector((0, 0, h)) for d, h in ((-.004, .020), (.003, .004), (.012, .001), (.0135, -.005), (.010, -.009), (-.010, -.010))])
    o = sheet(rows, PAINT, (0, 0, -1), "gutter")
    finish(o, 45)
    parts.append(o)
    # Five short upright pressings over each door.
    wall = Face(lambda y, z: (door_x(y, EAVE) * (1 - max(0, z - 1.93) * .05), y, z), (1, .2, 0))
    right = []
    for y, z1 in ((1.015, 1.955), (1.115, 1.950), (1.215, 1.942), (1.315, 1.932), (1.415, 1.915)):
        rows = [[wall(y + d, z, h * k - .002) for d, h in ((-.0140, 0), (-.0065, .0048), (.0065, .0048), (.0140, 0))] for z, k in ((1.868, .2), (1.878, 1), (z1 - .012, 1), (z1, .1))]
        right.append(sheet(rows, PAINT, (-1, 0, 0), "pressing"))
    parts += both(right)
    band = [[Vector((.866 * u, y, arch_z(u, top) if abs(u) < .9999 else 1.93)) for u in full] for y, top in ((CAB_BACK - .030, 2.150), (CAB_BACK - .028, 2.184), (CAB_BACK - .004, 2.186), (CAB_BACK + .010, 2.176), (CAB_BACK + .020, 2.150))]
    for row, dx in zip(band, (0, .010, .012, .006, 0)):
        row.insert(0, Vector((-.866 - dx, row[0].y, 1.83)))
        row.append(Vector((.866 + dx, row[0].y, 1.83)))
    o = sheet(band, PAINT, (0, 0, -1), "band")
    finish(o, 50)
    parts.append(o)


# The shelf ahead of the front wheel (x, y, z): the rim below, and the fold where its top turns down. The lip is tall at the grille and runs out at the wing.
SHELF_RIM = [(.941, 1.676, .388), (.938, 1.762, .394), (.921, 1.824, .400), (.886, 1.874, .406), (.836, 1.914, .411), (.779, 1.948, .414), (.716, 1.979, .417), (.655, 2.008, .420)]
SHELF_FOLD = [(.948, 1.684, .404), (.945, 1.767, .426), (.925, 1.828, .444), (.886, 1.876, .458), (.833, 1.912, .468), (.773, 1.945, .476), (.711, 1.975, .483), (.652, 2.006, .488)]


def skirts(parts):
    """The sheet below the cab doors, the half-round flare over the front wheel, and the shelf ahead of it."""
    line = ARCH_F[::-1] + [(.850, .858), (1.10, .862), (1.275, .862), (1.337, .852), (1.396, .829), (1.473, .782), (1.537, .721), (1.579, .665), (1.602, .608), (1.730, .607), (1.802, .623), (1.865, .663), (1.902, .698), (1.985, .420), (1.66, .380)]
    right = panel(DOOR, line, back=TRIM)
    # Two sheets meet here, the upper one folded outwards.
    right.append(bead(DOOR, [(.856, .784), (1.10, .7845), (1.245, .787), (1.325, .787), (1.380, .777), (1.427, .760), (1.470, .736), (1.508, .707), (1.545, .673), (1.575, .637), (1.603, .597), (1.627, .559), (1.648, .512)], [(-.004, -.001), (-.003, .009), (.002, .0105), (.005, .009), (.012, -.001)], PAINT, False, .3))
    right.append(bead(DOOR, [(1.690, .4425), (1.968, .4945)], [(-.007, -.001), (-.006, .0045), (.004, .0055), (.006, -.002)], PAINT, False, .3))
    right += [flare(28, 11), *shelf(), *guards()]
    for o in right:
        finish(o, 42)
    parts += both(right)


def flare(n, k):
    """A rolled sheet from the crease on the skirt out to a lip that stands upright over the tyre, although the cab narrows ahead. Its foot in front swells forward."""
    a, b = resample(FLARE, .01, False), resample(ARCH_F, .01, False)
    rows = []
    for i in range(n + 1):
        p, q = a[round(i / n * (len(a) - 1))], b[round(i / n * (len(b) - 1))]
        foot, lip_ = DOOR(p.x, p.y, -.001), Vector((max(door_x(q.x, q.y) + .010, .906 - .02 * smooth(1.1, .85, q.x)), q.x, q.y))
        side, up = Vector((lip_.x - foot.x, 0, 0)), Vector((0, lip_.y - foot.y, lip_.z - foot.z))
        full = .045 * smooth(1.42, 1.60, q.x)
        row = [foot]
        # A quarter of an ellipse: it leaves the skirt steeply and ends standing upright.
        for t in np.linspace(1 / (k - 1), 1, k - 1):
            s = math.sin(t * math.pi / 2) ** .85
            row.append(foot + side * s + up * (1 - math.cos(t * math.pi / 2)) + Vector((0, full * min(1, s / .40) ** .7 * (1 - s ** 7), 0)))
        row.append(lip_ + up.normalized() * .004 + Vector((-.006, 0, 0)))
        row.append(lip_ + Vector((-.035, 0, 0)))
        rows.append(row)
    return sheet(rows, PAINT, (-1, 0, -.4), "flare")


def shelf(every=1):
    """The step ahead of the wheel."""
    rim, fold = [Vector(p) for p in SHELF_RIM][::every], [Vector(p) for p in SHELF_FOLD][::every]
    rows, m = [], len(rim) - 1
    for i, (r, e) in enumerate(zip(rim, fold)):
        t = i / m
        y = 1.648 + (1.975 - 1.648) * t
        w = DOOR(y, .430 + .062 * t, -.004)
        d = Vector((.6, .5 * t, 0)).normalized()
        rows.append([w, w.lerp(e, .5) + Vector((0, 0, .004)), e - d * .006 + Vector((0, 0, .0015)), e + d * .001 - Vector((0, 0, .004)), r + d * .001 + Vector((0, 0, .004)), r - d * .003, r - d * .025 + Vector((0, 0, .002))])
    return [sheet(rows, PAINT, (-.5, -.5, -.6), "shelf")]


def fluted(at, cols, crown):
    """A bright plate with upright flutes against stones, in a beaded frame. at(u, v, h); crown(u): the height of its upper edge, 0 to 1."""
    grid = [[at(.04 + .92 * i / cols, v * crown(i / cols), .0035 + (.0040 if i % 2 else 0) * (0 < j < 3)) for j, v in enumerate((.04, .08, .92, .97))] for i in range(cols + 1)]
    o = sheet(grid, RIM, at(.5, .5, 0) - at(.5, .5, 1), "guard")
    finish(o, 20)
    rim = [(u, 0) for u in (0, .5, 1)] + [(u, crown(u)) for u in (1, .985, .96, .925, .88, .82, .7, .5, .3, .18, .125, .08, .045, .015, 0)]
    return [o] + small([tube([at(u, v, .0035) for u, v in rim], .0050, RIM, 6, True)])


def guards():
    """One plate below the door, one bent around the foot of the flare."""
    n = DOOR.normal(1.77, .5)
    def below(u, v, h):
        y = 1.660 + (1.893 - 1.660) * u - .012 * u * v
        return DOOR(y, .436 + .056 * u + (.120 + .008 * u) * v) + n * h
    corner = lambda u: 1 - .42 * max(0, 1 - u / .16) ** 2.2 - .40 * max(0, (u - .82) / .18) ** 2.2
    a, b, c, d = Vector((.800, 1.716, .446)), Vector((.902, 1.676, .432)), Vector((.796, 1.690, .552)), Vector((.902, 1.654, .546))
    look = Vector((.42, 1, .22)).normalized()
    def bent(u, v, h):
        return a.lerp(b, u).lerp(c.lerp(d, u), v) + look * (h + .024 * (1 - (2 * u - 1) ** 2))
    return fluted(below, 40, corner) + fluted(bent, 22, lambda u: 1.06 - .32 * max(0, 1 - u / .30) ** 2 - .34 * max(0, (u - .70) / .30) ** 2)




# --- The box behind the cab --------------------------------------------------------------------

SILL, BELT, WAIST, TOP = .325, .902, 1.302, 1.945
ARCH_B = smooth_line([(-.805, .325), (-.862, .420), (-.905, .510), (-.945, .549), (-1.010, .565), (-1.250, .566), (-1.470, .565), (-1.535, .545), (-1.578, .480), (-1.612, .400), (-1.622, .340)], 3)
HATCH = [(-.02, .305), (.703, .312), (.703, 1.930), (-.02, 1.925)]


def moulding(face, a, b, z):
    """The overlap of two sheets: the upper one ends in a lip that throws the rain off."""
    return bead(face, [(b, z), (a, z)], [(-.025, -.001), (-.021, .0035), (-.006, .0060), (.004, .0130), (.0120, .0165), (.0150, .0155), (.0140, -.002)], PAINT, False, 1)


def rail(a, b):
    """The sill: a folded edge under the panels."""
    return bead(SIDE, [(b, .325), (a, .325)], [(-.017, -.002), (-.016, .012), (-.010, .016), (.012, .019), (.018, .016), (.018, -.004)], PAINT, False, 1)


def latch(y, z, s=1):
    """A small turn-button that keeps a panel shut."""
    return small([join("latch", [turned([(0, .009), (.006, .009), (.008, .006), (.008, 0)], 10, PAINT, SIDE(y, z), (1, 0, 0)), box(SIDE(y + .012 * s, z - .004, .010), (.006, .034, .012), PAINT, .002, 1)])])[0]


def sides(parts):
    for left in (False, True):
        front = .836 if left else .040
        # On the left an upright channel and a pressed post stand between cab and panel.
        channel = box_of(.704, .732, 1.306, 1.905)
        out = panel(SIDE, [(REAR, WAIST), (front, WAIST), (front, TOP), (REAR, TOP)], [channel] if left else [])
        if left:
            out += pit(SIDE, channel, .012) + boss(SIDE, rounded(box_of(.744, .818, 1.340, 1.872), .034, 6), .011, .009)
        slots = [box_of(-.047, -.024, .342, .884), box_of(-.746, -.720, .342, .884)] if left else [box_of(-.726, -.704, .346, .884)]
        low = [(REAR, .340), (-1.622, .340)] + ARCH_B[::-1][1:] + [(-.780, SILL), (front, SILL), (front, WAIST), (REAR, WAIST)]
        out += panel(SIDE, low, slots)
        for s in slots:
            out += pit(SIDE, s, .010)
        out += [moulding(SIDE, REAR + .004, front, WAIST), moulding(SIDE, REAR + .004, front, BELT)]
        middle = [(REAR, BELT + .016), (front, BELT + .016), (front, WAIST - .014), (REAR, WAIST - .014)]
        out += ribs(SIDE, middle, .9535, margin=(.052, .010), lo=.94, hi=1.27)
        out += [rib(SIDE, -1.725, -.812, z) for z in (.818, .860)]
        if left:
            out += ribs(SIDE, box_of(.002, .826, .340, .885), .379, margin=(0, 0), lo=.37, hi=.87)
            out += [rib(SIDE, *((-.587, -.180) if z < .43 else (-.692, -.076)), z) for z in .379 + PITCH * np.arange(12)]
            out += [latch(-.128, .391), latch(-.655, .391, -1), latch(-.790, .402, -1), rail(-.0225, .826), rail(-.735, -.0255)]
        else:
            fuel = [[(-.665, .672), (-.480, .672), (-.480, .90), (-.665, .90)]]
            out += ribs(SIDE, box_of(-.692, front, .335, .885), .3885 - PITCH, margin=(.014, .0), skip=fuel, lo=.335, hi=.87)
            out += [latch(-.755, .400, -1), rail(-.830, front)]
            out += small([turned([(0, .0065), (.003, .006), (.0055, 0)], 8, PAINT, SIDE(-.686, z), (1, 0, 0)) for z in (.862, .352)])
        out += arch_box(left)
        if not left:
            out += filler() + sliding_door()
        for o in out:
            finish(o, 38)
        if left:
            new = mirrored(out)
            for o in out:
                bpy.data.objects.remove(o)
            out = new
        parts += out


def arch_box(left):
    """The rear wing: a box with a round upper edge that stands off the leaning side, square at the ends."""
    out = []
    face = Face(lambda y, z: (.957, y, z), (1, 0, 0))
    line = [(-1.745, .345), (-1.622, .340)] + ARCH_B[::-1][1:] + [(-.770, .330)]
    top = [(-.812, .56), (-.830, .700), (-.850, .752), (-1.690, .752), (-1.745, .700)]
    o = panel(face, line + top)
    out += o
    # From the edge of the flat face back to the side.
    edge = [(-.770, .330), *top, (-1.745, .345)]
    pts = resample(rounded(edge, .03, 4)[5:-5], .06, False)
    pts = [Vector((-.770, .330))] + pts + [Vector((-1.745, .345))]
    rows = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        q = Vector((t.y, -t.x))
        if q.dot(p - Vector((-1.25, .45))) < 0:
            q = -q
        row = []
        for s in np.linspace(0, 1, 6):
            v = p + q * .034 * math.sin(s * math.pi / 2)
            x0, x1 = SIDE(v.x, v.y).x - .001, .957
            row.append(Vector((x0 + (x1 - x0) * math.cos(s * math.pi / 2), v.x, v.y)))
        rows.append(row)
    o = sheet(rows, PAINT, (-1, 0, -.4), "wing")
    out.append(o)
    out.append(slab(face, ARCH_B, .020, PAINT))
    return out


def filler():
    """The filler neck stands in a niche with a round top."""
    line = [(-.625, .705), (-.515, .705), (-.515, .790)] + [(-.570 + .055 * math.cos(a), .800 + .058 * math.sin(a)) for a in np.linspace(0, math.pi, 9)] + [(-.625, .790)]
    out = panel(SIDE, line, material=TRIM, h=.0012)
    out += [bead(SIDE, line, [(-.012, -.001), (-.006, .005), (.001, .005), (.003, .0008)], PAINT, True, .06)]
    at = SIDE(-.570, .775)
    out += [turned([(-.02, .030), (.012, .030), (.014, .034), (.026, .034), (.030, .030), (.031, 0)], 20, RIM, at, (1, 0, .8))]
    return out


def sliding_door():
    """It runs outside the body on a rail under the gutter, five centimetres proud."""
    out = panel(SLIDE, HATCH)
    out += ribs(SLIDE, HATCH, .3710, margin=(.024, .014), lo=.36, hi=1.89, limits=lambda v: (.005, .544) if 1.04 < v < 1.20 else None)
    out += [rib(SLIDE, .079, .607, 1.902), rib(SLIDE, .082, .607, .332)]
    # Round rubber stops in the upper corners.
    out += [turned([(0, .012), (.004, .011), (.005, .006), (.002, 0)], 14, TIRE, SLIDE(y, 1.906), (1, 0, 0)) for y in (.667, .022)]
    # Folded edges.
    back = sheet([[SLIDE(-.02, v), SLIDE(-.02, v, -.045)] for v in (.305, 1.925)], PAINT, (0, 1, 0))
    foot = sheet([[SLIDE(u, v), SLIDE(u, v, -.045)] for u, v in HATCH[:2]], TRIM, (0, 0, 1))
    head = sheet([[SLIDE(u, v), SLIDE(u, v, -.045)] for u, v in HATCH[2:]], TRIM, (0, 0, -1))
    out += [back, foot, head, gap(SLIDE, [(.7045, .312), (.7045, 1.930)], .005, h=.0008, step=1)]
    # The grip stands upright over a shallow hollow.
    hollow = rounded([(.575, 1.070), (.658, 1.070), (.658, 1.172), (.575, 1.172)], .018, 4)
    n = SLIDE.normal(0, 1)
    out += panel(SLIDE, hollow, material=PAINT, h=.0008) + small([bead(SLIDE, hollow, [(-.008, -.0005), (-.002, .0032), (.004, .0008)], PAINT, True, .05)])
    out += [turned([(-.002, .022), (.006, .022), (.010, .019), (.010, 0)], 20, TIRE, SLIDE(.606, 1.178), n),
            lever([SLIDE(.606, v, h) for v, h in ((1.202, .020), (1.192, .030), (1.170, .034), (1.140, .040), (1.100, .040), (1.070, .032), (1.052, .022), (1.040, .010))],
                  [(.008, .006), (.017, .009), (.018, .009), (.0115, .007), (.010, .006), (.014, .007), (.017, .008), (.010, .006)], n)]
    # The rail behind the door.
    out += [box((.902, -.38, 1.915), (.034, .74, .034), PAINT, .004, 1), box((.910, -.38, 1.902), (.030, .73, .012), TRIM, 0)]
    return out


def fields():
    """The pressed fields of the rear posts, from the top down. The last one makes room for the reflector."""
    inner, outer = lambda z: .714 + .016 * (1.85 - z) / 1.4, lambda z: .853 + .024 * (1.85 - z) / 1.4
    out = [[(inner(a), a), (outer(a), a), (outer(b), b), (inner(b), b)] for a, b in ((1.545, 1.845), (1.225, 1.520), (.885, 1.200))]
    return out + [[(inner(.445), .445), (.842, .445), (.842, .512), (outer(.512), .512), (outer(.858), .858), (inner(.858), .858)]]


def tail(parts):
    """An upper flap over two doors, between two broad posts, under an arched head that carries the number."""
    half = lambda z: .953 - .041 * z
    # The head: a flat arch with pressed fields.
    us = np.linspace(-1, 1, 25)
    top = [(.866 * u, arch_z(u, 2.180) - .004) for u in us]
    line = [(-half(1.90), 1.915), (half(1.90), 1.915)] + top[::-1]
    parts += panel(TAIL, line)
    edge = lambda x: arch_z(x / .866, 2.180) - .050
    right = []
    for x0, x1, r in ((.022, .366, .022), (.402, .662, .022), (.722, .834, .020)):
        arc = [(x, edge(x)) for x in np.linspace(x1, x0, 5)]
        field = [(x0, 1.978), (x1, 1.978), (*arc[0], r * 1.4), *[(*q, .008) for q in arc[1:-1]], arc[-1]]
        right += small([bead(TAIL, rounded(field, r, 3), [(-.006, -.001), (0, .0038), (.006, -.001)], PAINT, True, .06)])
    # The rail over the doors.
    parts.append(bead(TAIL, [(.875, 1.944), (-.875, 1.944)], [(-.018, -.002), (-.017, .012), (-.012, .016), (.012, .016), (.018, .012), (.020, -.001)], PAINT, False, 1))
    post = [(.700, .335), (half(.335), .335), (half(1.93), 1.930), (.700, 1.930)]
    right += panel(TAIL, post)
    for f in fields():
        right += small([bead(TAIL, rounded(f, .016, 3), [(-.006, -.001), (0, .0038), (.006, -.001)], PAINT, True, .12)])
    for z, m in ((.808, AMBER), (.690, TAIL_LAMP)):
        at = TAIL(.812, z)
        right += [turned([(-.002, .0365), (.009, .0360), (.011, .032)], 24, TIRE, at, (0, -1, 0)), cone(at + Vector((0, -.008, 0)), Vector((0, -1, 0)), .032, .038, m)]
    at = TAIL(.898, .472)
    right += [turned([(-.002, .030), (.006, .030), (.008, .026)], 20, RIM, at, (0, -1, 0)), dome(at + Vector((0, -.006, 0)), Vector((0, -1, 0)), .026, .006, RED, 20, 3)]
    # Lower door on this side, with a plain folded edge above its ribs.
    door = [(.004, .345), (.680, .345), (.680, 1.045), (.004, 1.045)]
    leaf = Face(lambda x, z: (x, REAR - .004, z), (0, -1, 0))
    right += panel(leaf, door)
    right += [rib(leaf, .030, .652, .369 + PITCH * k) for k in range(15)]
    right.append(bead(leaf, [(.676, 1.000), (.006, 1.000)], [(-.004, -.001), (-.003, .006), (.002, .006), (.006, -.001)], PAINT, False, 1))
    right.append(gap(TAIL, [(.690, .340), (.690, 1.925)], .009, TRIM, h=.002, step=1))
    # Its strap hinge comes around the corner of the body and across the post.
    for x0, x1, h in ((.748, half(1.026) + .003, .008), (.594, .768, .012)):
        right.append(bead(TAIL, [(x1, 1.026), (x0, 1.026)], [(-.0195, -.001), (-.0190, h), (.0190, h), (.0195, -.001)], RIM, False, 1))
        right += small([turned([(0, .0065), (.003, .006), (.005, 0)], 8, RIM, TAIL(x, 1.026, h), (0, -1, 0)) for x in (x0 + .022, x1 - .022)])
    x = half(1.026) + .004
    right += [box((x, REAR + .030, 1.026), (.007, .080, .039), RIM, .001, 1), turned([(-.024, 0), (-.024, .010), (.024, .010), (.024, 0)], 10, RIM, TAIL(.759, 1.026, .012), (0, 0, 1))]
    # Rubber knobs above, for the open flap to rest on.
    right.append(turned([(0, .010), (.012, .010), (.018, .006), (.018, 0)], 10, TIRE, TAIL(.095, 2.156), (0, -1, 0)))
    parts += both(right)
    # The bolt that holds both doors, with its knob.
    parts += boss(leaf, rounded(box_of(-.262, -.058, 1.010, 1.040), .010, 3), .004, .003) + [lever([leaf(x, z, .010) for x, z in ((-.070, 1.030), (-.12, 1.026), (-.19, 1.023), (-.222, 1.016))], [(.004, .004), (.005, .004), (.005, .004), (.004, .004)], (0, -1, 0), TIRE, 8),
                                                                                                   turned([(.004, .007), (.018, .007), (.024, .013), (.034, .014), (.041, .008), (.041, 0)], 14, TIRE, leaf(-.216, 1.014), (0, -1, 0))]
    parts += rear_plate()
    parts += [gap(TAIL, line, .040, TRIM, h=-.007, step=1) for line in ([(-.691, .345), (-.691, 1.925)], [(.691, .345), (.691, 1.925)], [(-.69, 1.057), (.69, 1.057)], [(-.69, 1.912), (.69, 1.912)], [(0, .345), (0, 1.045)])]
    return [(-.680, 1.068), (.680, 1.068), (.680, 1.905), (-.680, 1.905)]


def rear_plate():
    """The number is split in two, with the lamp that lights both halves in between."""
    out, y = [], REAR - .008
    for x, text in ((-.160, PLATE_TEXT.split(" ", 1)[0]), (.160, PLATE_TEXT.split(" ", 1)[1])):
        at = Vector((x, y, 2.047))
        out += [box(at, (.246, .010, .092), TRIM, .003, 1), box(at + Vector((0, .003, 0)), (.254, .008, .100), RIM, .003, 1), lettering(text, at + Vector((0, -.0058, 0)), True, PLATE, .082)]
    out += [box((0, y - .012, 2.047), (.030, .036, .070), TIRE, .008, 2)]
    return out + both([box((.0155, y - .020, 2.047), (.003, .012, .040), LAMP, 0)])


TAIL_LAMP = 4
BACK_GLASS = rounded([(-.238, 1.288), (.238, 1.288), (.238, 1.742), (-.238, 1.742)], .070, 6)


def tail_flap(parts, panes, flap):
    face = Face(lambda x, z: (x, REAR - .006, z), (0, -1, 0))
    parts += panel(face, flap, [BACK_GLASS], back=CABIN)
    parts += ribs(face, flap, 1.0975, margin=(.030, .030), holes=[badges.grown(BACK_GLASS, .012)], lo=1.09, hi=1.89)
    glass, rubber = pane(face, BACK_GLASS, .026, .006, .010)
    panes.append(glass)
    parts += [rubber, slab(face, BACK_GLASS, .025, TRIM)]
    parts += [gap(TAIL, [(-.690, 1.057), (.690, 1.057)], .010, TRIM, h=.002, step=1), gap(TAIL, [(-.690, 1.912), (.690, 1.912)], .009, TRIM, h=.002, step=1), gap(TAIL, [(0, .345), (0, 1.045)], .007, TRIM, h=.006, step=1)]
    at, n = face(0, 1.158), Vector((0, -1, 0))
    parts += [turned([(-.002, .022), (.008, .020), (.012, .014), (.030, .012), (.030, 0)], 20, RIM, at, n), lever([face(x, 1.158 - x * .06, h) for x, h in ((-.012, .024), (.015, .034), (.06, .036), (.128, .032))], [(.008, .006), (.0095, .0055), (.0095, .005), (.0085, .0045)], n, RIM)]


def post(parts):
    """What the sliding door shuts against: flush with it, then slanting back to the narrower cab. On the left the wall of the box ends at the flange."""
    zs = (.312, 1.10, 1.930)
    rows = [[SLIDE(.7065, z, -.030), SLIDE(.7065, z, -.002), SLIDE(.773, z, -.002), SLIDE(.777, z, -.004), Vector((door_x(.835, z) + .024, .833, z)), Vector((door_x(.835, z) - .01, .8365, z))] for z in zs]
    o = sheet(rows, PAINT, (-1, -.3, 0), "post")
    finish(o, 30)
    left = [[Vector((SIDE(.834, z).x, .834, z)), Vector((SIDE(.834, z).x - .004, .838, z)), Vector((.80, .838, z))] for z in zs]
    left = sheet(left, PAINT, (-1, -.3, 0), "post")
    parts += [o] + mirrored([left]) + both([box((.790, .800, 1.12), (.16, .05, 1.55), TRIM, 0)])
    bpy.data.objects.remove(left)


def box_roof(parts):
    """The roof of the box: one arch from cab to tail, with a gutter along both sides."""
    us = [-1, -.985, -.96, -.92, -.86, -.75, -.6, -.4, -.2, 0, .2, .4, .6, .75, .86, .92, .96, .985, 1]
    # Its last edge rolls over the head of the tail.
    rows = [[Vector((.872 * u * k, y, (arch_z(u, 2.180) if abs(u) < 1 else 1.93) - d)) for u in us] for y, k, d in ((CAB_BACK - .016, .955, .050), (CAB_BACK - .017, .990, .012), (CAB_BACK - .022, 1, 0), (-.4, 1, 0), (REAR + .004, 1, 0), (REAR - .006, .999, .002), (REAR - .011, .996, .007), (REAR - .010, .992, .013))]
    o = sheet(rows, PAINT, (0, 0, -1), "roof")
    finish(o, 60)
    parts.append(o)
    parts += both([bead(SIDE, [(CAB_BACK - .03, 1.938), (REAR - .012, 1.938)], [(-.024, -.002), (-.023, .013), (.014, .015), (.017, .021), (.022, .021), (.024, .012), (.024, -.002)], PAINT, False, 1)])


def bumper(level=None):
    """Channels with their open side to the body: the front one is bent twice, the rear one goes around the corners."""
    front = [(.694, 2.030), (.690, 2.080), (.663, 2.151), (.462, 2.302), (.440, 2.317), (.408, 2.332), (.360, 2.341), (0, 2.345)]
    back = [(.966, -1.640), (.964, -1.780), (.952, -1.835), (.918, -1.872), (.860, -1.890), (.600, -1.900), (0, -1.905)]
    fore = [(.390, .028), (.394, .022), (.394, .004), (.390, 0), (.341, 0), (.337, .004), (.337, .022), (.341, .028)]
    aft = [(.330, .050), (.329, .030), (.327, .004), (.321, 0), (.257, 0), (.252, .005), (.252, .022), (.256, .028)]
    if level:
        front, back = [front[i] for i in (0, 2, 4, 6, 7)], [back[i] for i in (0, 1, 3, 4, 6)]
        fore, aft = [fore[i] for i in (1, 2, 5)], [(.330, .125), aft[2], aft[5]]
    out = []
    for line, profile in ((front, fore), (back, aft)):
        line = [Vector((x, y, 0)) for x, y in line]
        line = line + [Vector((-p.x, p.y, 0)) for p in line[-2::-1]]
        rows = []
        for i, p in enumerate(line):
            t = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
            q = Vector((t.y, -t.x, 0))
            if q.dot(Vector((-p.x * .3, -p.y, 0))) < 0:
                q = -q
            rows.append([p + q * d + Vector((0, 0, z)) for z, d in profile])
        o = sheet(rows, PAINT, (0, -1 if line[0].y > 0 else 1, 0), "bumper")
        finish(o, 40)
        out.append(o)
        if not level:
            # Its inner side is in the dark.
            out += small([sheet([[r[0], r[-1]] for r in rows], TIRE, (0, 1 if line[0].y > 0 else -1, 0), "bumper")])
    return out


SPARE = (-.700, -.300, .545)


def bumpers(parts):
    parts += bumper() + [box((0, -1.820, .3285), (1.84, .115, .007), PAINT, 0)]  # with a step up to the doors
    right = small([turned([(0, .009), (.004, .0085), (.007, .005), (.008, 0)], 10, PAINT, p, d) for p, d in (((.664, 2.150, .368), (.62, .78, 0)), ((.414, 2.330, .368), (.35, .94, 0)), ((.386, 2.337, .368), (.20, .98, 0)))])
    # Arms to the chassis.
    right += [box((.400, 2.215, .366), (.007, .220, .046), TIRE, 0, rot=(0, 0, .10)), box((.560, -1.80, .290), (.050, .180, .050), TIRE, 0)]
    # Mud flaps behind the front wheels.
    right.append(box((.835, .815, .235), (.190, .007, .190), TIRE, .002, 1))
    parts += both(right)
    parts += [box((0, .02, .325), (1.78, 1.64, .030), TRIM, 0), box((0, -1.255, .400), (1.36, .98, .030), TRIM, 0), box((0, 1.86, .400), (.80, .62, .06), TRIM, .010, 1)]
    # The spare wheel stands behind the door on the left, and its tyre reaches below the sill.
    parts.append(turned([(-.075, 0), (-.075, .28), (-.062, .325), (-.030, .342), (.030, .342), (.062, .325), (.075, .28), (.075, 0)], 28, TIRE, SPARE, (1, 0, 0)))
    pipe = [(-.420, -1.30, .470), (-.420, -1.44, .290), (-.420, -1.55, .235), (-.420, -1.72, .230), (-.420, -1.835, .222)]
    parts += [tube([Vector(p) for p in pipe], .020, TRIM, 12), turned([(0, .0155), (.001, 0)], 12, TIRE, (-.420, -1.836, .222), (0, -1, 0))]


def interior(parts):
    x, y, z = SEAT_AT
    parts += [box((0, 1.560, 1.235), (1.300, .220, .170), CABIN, .040, 2), box((-x, 1.470, 1.300), (.300, .150, .110), TRIM, .030, 2), box((-x, 1.394, 1.305), (.250, .008, .070), INK, .004, 1),
              box((0, .04, .345), (1.80, 1.62, .020), CABIN), box((0, -1.255, .425), (1.36, .98, .020), CABIN), box((0, 1.20, .420), (1.55, .75, .020), CABIN), box((0, 1.50, .72), (.46, .60, .56), CABIN, .05, 2)]
    for k in (-x, x):
        parts += [box((k, y + .02, z - .045), (.460, .440, .100), SEAT, .040, 3), box((k, y - .02, z - .200), (.360, .340, .240), TRIM, .010, 1), box((k, y - .230, z + .190), (.450, .090, .400), SEAT, .040, 3, rot=(.17, 0, 0))]
    steering(parts, SEAT_AT, [math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6])
    parts += looking_glass(1.540, 1.735, (0, 1.80))
    # The bulkhead behind the engine.
    parts.append(sheet([[Vector((x_, y_, z_)) for x_ in (-w_, 0, w_)] for y_, z_, w_ in ((1.728, 1.345, .700), (1.735, 1.290, .720), (1.735, .420, .690))], CABIN, (0, 1, 0), "bulkhead"))
    # The walls and the roof of the box from inside: without them one looks through the windows and out of the other side.
    us = [-1, -.96, -.86, -.6, -.3, 0, .3, .6, .86, .96, 1]
    ring_ = [(-.925, .36), (-.885, 1.30)] + [(.850 * u, arch_z(u, 2.150) if abs(u) < 1 else 1.90) for u in us] + [(.885, 1.30), (.925, .36)]
    parts.append(sheet([[Vector((a, y_, b)) for a, b in ring_] for y_ in (CAB_BACK - .05, -.77)], CABIN, (0, 0, 1), "lining"))
    ring_[0], ring_[-1] = (-.910, .76), (.910, .76)
    parts.append(sheet([[Vector((a, y_, b)) for a, b in ring_] for y_ in (-.77, REAR + .02)], CABIN, (0, 0, 1), "lining"))
    # The housings of the rear wheels, dark from below and grey from inside.
    for m, d in ((TRIM, 0), (CABIN, .012)):
        parts += both([sheet([[Vector((x_, y_, z_)) for y_ in (-.775, -1.74)] for x_, z_ in ((.680 - d, .40), (.680 - d, .735 + d), (.915, .735 + d))], m, (1, 0, -1) if d else (-1, 0, 1), "housing")])
        parts += both([sheet([[Vector((x_, y_ - math.copysign(d, y_ + 1.2), z_)) for x_ in (.680, .915)] for z_ in (.38, .735)], m, (0, math.copysign(1, y_ + 1.2) * (-1 if d else 1), 0), "housing") for y_ in ((-.775, -1.74) if not d else ())])


def wheel():
    """A pressed steel disc for a tall narrow tyre, with a small bright cap over the hub, five bolts and two gaps where the disc clears the rim."""
    t = .092
    tire = [(.064, .212), (.080, .226), (t, .250), (t, .276), (.084, .308), (.072, .326), (.060, .336), (.040, RADIUS), (.036, .337), (.030, .337), (.027, RADIUS)]
    disc = [(.026, .040), (.026, .100), (.020, .114), (.026, .128), (.034, .140), (.034, .150), (.022, .168), (.018, .180), (.022, .190), (.056, .198), (.068, .203), (.076, .210), (.073, .217), (.062, .219)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-.036, .337), (-.040, RADIUS), (-.070, .328), (-t, .270), (-.064, .212)])], 24),  # its inner side is hardly ever seen
             spin([(x, r, IVORY if i else None) for i, (x, r) in enumerate(disc)] + [(-.064, .208, TRIM), (-.064, 0, TRIM)], 24),
             spin([(.082, 0, None), (.081, .011, RIM), (.076, .013, RIM), (.073, .030, RIM), (.062, .048, RIM), (.044, .059, RIM), (.022, .063, RIM)], 24)]
    for i in range(5):
        _, y, z = polar(0, .090, (i + .5) * math.tau / 5)
        parts.append(spin([(.0480, 0, None), (.0480, .0050, INK), (.0500, .0060, RIM), (.0495, .0092, RIM), (.022, .0105, RIM)], 8, (y, z)))
    parts.append(spin([(.0285, .056, None), (.0285, .0730, TIRE), (.024, .0745, TIRE)], 24))  # the hub shows as a dark ring around the cap
    for s in (1, -1):
        # A dark crescent on the slope between disc and rim.
        rows = []
        for k in range(7):
            a, w = s * math.pi / 2 + (k / 6 - .5) * 1.25, 1 - (k / 3 - 1) ** 2
            rows.append([Vector(polar(*q, a)) for q in ((.0235, .1665), (.0195 + .002 * w, .1700 + .0125 * w))])
        parts.append(sheet(rows, TIRE, (-1, 0, 0), "gap"))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def traffic(level):
    """The van without its ribs, from the same outlines. Up close the tiny one casts the shadow: its sheets lie a centimetre deeper than the
    real ones, or their own shadow breaks through them in dashes along the ribs."""
    far = level == "far"
    deeper = lambda f: Face(lambda u, v: f(u, v, -.010), f.out)
    DOOR, CHEEK, SIDE, SLIDE, TAIL = (deeper(globals()[n]) for n in ("DOOR", "CHEEK", "SIDE", "SLIDE", "TAIL"))
    k = 2 if far else 3
    few = lambda line, step=k: list(line)[::step] if len(line) % step != 1 else list(line)[::step][:-1]
    box_line = lambda x0, x1, z0, z1: box_of(x0, x1, z0, z1)
    right, parts = [], []
    # Cab: door with its window, cheek, skirt and flare.
    door = [(.848, 1.830), (.848, .345), *[ARCH_F[i] for i in ((3, 6, 9, 12, 15, 18, 21, 24) if far else (3, 6, 12, 18, 24))], (1.985, .410), (1.902, .698), (1.560, 1.830)]
    right += panel(DOOR, door)
    right += panel(DOOR, few(WINDOW, 3 if far else 6), material=GLASS, h=.006)
    if far:
        right.append(gap(DOOR, DOOR_LINE[1:14:2] + [DOOR_LINE[14]], .016, TRIM, h=.004, step=9))
    zs = (.414, .70, 1.0, 1.318)
    line = [(.442, .418)] + [(door_x(edge_y(z), z), z) for z in zs] + [(seam_at(z)[0], z) for z in (1.243, .85)]
    right += panel(CHEEK, line)
    right += panel(CHEEK, [(.640, 1.232), (.345, 1.170), (.345, 1.222), (.640, 1.284)], material=PLASTIC, h=.006)
    a, b, n = resample(FLARE, .01, False), resample(ARCH_F, .01, False), 9 if far else 6
    rows = []
    for i in range(n + 1):
        p, q = a[round(i / n * (len(a) - 1))], b[round(i / n * (len(b) - 1))]
        foot, lip_ = DOOR(p.x, p.y), Vector((max(door_x(q.x, q.y) + .010, .906 - .02 * smooth(1.1, .85, q.x)), q.x, q.y))
        side, up = Vector((lip_.x - foot.x, 0, 0)), Vector((0, lip_.y - foot.y, lip_.z - foot.z))
        rows.append([foot] + [foot + side * math.sin(w) ** .85 + up * (1 - math.cos(w)) for w in ((.5, 1.05, math.pi / 2) if far else (.8, math.pi / 2))])
    right.append(sheet(rows, PAINT, (-1, 0, -.4), "flare"))
    rows = []
    for i in ((0, 2, 4, 7) if far else (0, 3, 7)):
        t = i / 7
        rows.append([DOOR(1.648 + .327 * t, .430 + .062 * t), Vector(SHELF_FOLD[i]), Vector(SHELF_RIM[i])])
    right.append(sheet(rows, PAINT, (-.5, -.5, -.6), "shelf"))
    if far:
        right.append(panel(DOOR, [(1.660, .436), (1.893, .492), (1.880, .600), (1.680, .555)], material=RIM, h=.006)[0])
        right.append(box((1.020, 1.605, 1.655), (.135, .030, .190), TIRE, 0, rot=(0, 0, -.29)))
    at = Vector((.555, 2.120, .972))
    sides_ = 10 if far else 6
    right += [turned([(.0, .080), (.09, .066), (.158, 0)], sides_, PAINT, at, (0, -1, 0)), turned([(0, .080), (.012, .070), (.016, 0)], sides_, LAMP, at, (0, 1, 0))]
    right.append(panel(CHEEK, [(.609, .480), (.494, .478), (.488, .566), (.611, .578)], material=IVORY, h=.010)[0])
    right.append(panel(CHEEK, box_line(.520, .578, .498, .556), material=AMBER, h=.030)[0])
    parts += both(right)
    # Grille box and bonnet.
    def row(z, y, shrink):
        xs, ys = seam_at(min(z, 1.247))
        half = .418 - .1644 * (z - .4455) - shrink
        r = [Vector((xs - shrink, min(ys, y - .002), z)), Vector((half, y - .035, z)), Vector((half - .035, y, z))]
        return r + [Vector((-p.x, p.y, p.z)) for p in r[::-1]]
    parts.append(sheet([row(.418, front_y(.42), 0), row(1.198, front_y(1.2), 0), row(1.238, front_y(1.2) - .018, .006), row(1.250, 2.134, .022)], PAINT, (0, -1, 0), "nose"))
    parts.append(sheet([[Vector((x * k_, y, z + d)) for k_, d in ((-1, -.006), (-.5, .002), (.5, .002), (1, -.006))] for x, y, z in ((.318, 2.134, 1.254), (.688, cheek(.688, 1.32)[1], 1.324))], PAINT, (0, 0, -1), "bonnet"))
    for z in (np.linspace(.590, 1.105, 11) if far else np.linspace(.610, 1.080, 5)):
        w = .0105 if far else .026
        for s in SIDES:
            parts += panel(FRONT, box_line(*sorted((s * .020, s * .243)), z - w, z + w), material=TRIM, h=.005)
    if far:
        for z in (1.045, .950):
            for s in SIDES:
                parts += panel(FRONT, [(0, z), (0, z - .055), (s * .105, z - .160), (s * .122, z - .160)], material=RIM, h=.014)
        for s in SIDES:
            parts += panel(FRONT, box_line(*sorted((s * .302, s * .370)), .474, .614), material=PLASTIC, h=.005) + panel(FRONT, box_line(*sorted((s * .017, s * .232)), 1.151, 1.206), material=PLASTIC, h=.005)
    parts += panel(FRONT, box_line(-.250, .250, .450, .548), material=TRIM, h=.014)
    side = lambda z: door_x(edge_y(z), z)
    parts += panel(SCREEN, [(-side(1.30), 1.30), (side(1.30), 1.30), (side(1.83), 1.83), (-side(1.83), 1.83)]) + panel(SCREEN, few(WINDSCREEN, 3 if far else 7), material=GLASS, h=.006)
    # Roofs.
    us = (-1, -.985, -.93, -.80, -.45, 0, .45, .80, .93, .985, 1) if far else (-1, -.93, -.6, .6, .93, 1)
    rows = []
    for t in ((0, .24, .55, .80, .93, 1) if far else (0, .5, .85, 1)):
        y, h = CAB_BACK + .722 * t, (2.176 - EAVE) * max(0.0, 1 - t ** 1.25) ** (1 / 2.9)
        rows.append([Vector((door_x(y, EAVE) * u, y - .055 * max(0, (abs(u) - .9) / .1) ** 2 * smooth(.8, 1, t), EAVE + h * (.45 * (1 - u * u) + .55 * max(0.0, 1 - abs(u) ** 7.6) ** (1 / 1.76)))) for u in us])
    parts.append(sheet(rows, PAINT, (0, 0, -1), "dome"))
    ends = (CAB_BACK - .01, REAR - .008)
    # Its front edge turns down to the lower dome of the cab.
    parts.append(sheet([[Vector((.874 * u * (1 - d), y, (arch_z(u, 2.180) if abs(u) < 1 else 1.93) - d)) for u in us] for y, d in ((ends[0] + .004, .07), (ends[0], 0), (ends[1], 0))], PAINT, (0, 0, -1), "roof"))
    parts.append(panel(TAIL, [(-.94, .335), (.94, .335), (.874, 1.93)] + [(.866 * u, arch_z(u, 2.180) - .004) for u in us[-2:0:-1]] + [(-.874, 1.93)])[0])
    # The box.
    arch = [ARCH_B[i] for i in ((0, 6, 12, 18, 24, 30) if far else (0, 9, 21, 30))]
    for s in SIDES:
        line = [(REAR, .340)] + arch[::-1] + [(.846, SILL), (.846, TOP), (REAR, TOP)]
        new = panel(SIDE, line)
        wing = Face(lambda y, z: (.947, y, z), (1, 0, 0))
        new += panel(wing, [(-1.745, .345)] + arch[::-1] + [(-.770, .330), (-.830, .740), (-1.745, .740)])
        new.append(sheet([[Vector((.947, y, z)), Vector((.941, y + d * .6, z + e * .6)), Vector((SIDE(y, z).x - .002, y + d, z + e))] for y, z, d, e in ((-.770, .330, .034, 0), (-.830, .740, .028, .030), (-1.745, .740, -.015, .034))], PAINT, (-1, 0, -.4), "wing"))
        if s > 0:
            new += panel(SLIDE, HATCH) + [sheet([[SLIDE(.703, v), SLIDE(.775, v), Vector((door_x(.835, v) + .02, .838, v)), DOOR(.850, v)] for v in (.312, 1.930)], PAINT, (-1, -.3, 0)), sheet([[SLIDE(-.02, v), SLIDE(-.02, v, -.045)] for v in (.305, 1.925)], TRIM, (0, 1, 0))]
        else:
            old = new
            new = mirrored(old)
            for o in old:
                bpy.data.objects.remove(o)
        parts += new
    # The tail.
    parts += panel(TAIL, few(BACK_GLASS, 3 if far else 6), material=GLASS, h=.008)
    for s in SIDES:
        for z, m in ((.810, AMBER), (.690, TAIL_LAMP)):
            parts += panel(TAIL, [(s * .812 + .038 * math.cos(a), z + .038 * math.sin(a)) for a in np.linspace(0, math.tau, 8 if far else 5, False)], material=m, h=.020)
        if far:
            parts.append(gap(TAIL, [(s * .690, .340), (s * .690, 1.925)], .014, TRIM, h=.004, step=9))
    if far:
        parts += [gap(TAIL, [(-.690, 1.057), (.690, 1.057)], .016, TRIM, h=.004, step=9), gap(TAIL, [(0, .345), (0, 1.045)], .012, TRIM, h=.004, step=9)]
        parts += [panel(TAIL, box_line(*sorted((s * .037, s * .283)), 2.001, 2.093), material=TRIM, h=.012)[0] for s in SIDES]
    parts += [box((0, .02, .325), (1.78, 1.64, .030), TRIM, 0), box((0, -1.255, .400), (1.36, .98, .030), TRIM, 0), box((0, 2.02, .400), (.80, .30, .06), TRIM, 0)]
    parts += bumper(level)
    parts = [o for o in parts if o]
    return tilted(parts)


def build():
    parts, panes = [], []
    cab_door(parts, panes)
    cheeks(parts)
    nose(parts)
    screen(parts, panes)
    cab_roof(parts)
    skirts(parts)
    sides(parts)
    tail_flap(parts, panes, tail(parts))
    box_roof(parts)
    post(parts)
    bumpers(parts)
    interior(parts)
    parts = [o for o in parts if o]
    tilted(parts + panes)
    return done(parts, panes, wheel())


def least(p):
    """The least light from the sky. Each rib hides most of it from its own underside: up close that is a soft shade, but from ten metres
    a row of black dashes. The dome's small pressings must not draw soot around themselves either."""
    if abs(p.x) < .1 and math.hypot(p.y, p.z) < .222:
        return .74  # the disc of a wheel, measured from its own middle: carkit's floor would lie through the hub
    if abs(p.x) > .78 and math.hypot(abs(p.y) - AXLE, p.z - RADIUS) < .217:
        return .74  # the same discs in the light versions
    if p.y > 1.58 and .40 < p.z < .64 and p.x * p.x > .36:
        return .52  # the bright plates against stones
    if p.z > 1.86:
        return .86
    sheet_ = p.x * p.x > .52 or p.y < REAR + .03 or p.y > 1.75
    return .58 + .24 * smooth(.36, .95, p.z) if sheet_ and p.z > .36 else 0


if __name__ == "__main__":
    run(Spec("typeh", AXLE, RADIUS, .184, TRACK, .213, lambda p: True, lift=.012, far_only=traffic, disc=IVORY, far_glass=False, bright=least), build)
