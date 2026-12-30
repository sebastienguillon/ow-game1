"""French front-wheel-drive delivery van of 1959 to 1980, in its last form (1973 to 1980): grille of pressed slots, folded lozenge,
rectangular indicators, bumper in one deep blade. Run as in carkit.py.

Traced from nine photos solved together. What makes the shape: a bowed nose that leans back in one sweep from the fenders to the visor over the
screen, flat sides that lean in above a round swage, fenders pressed out of the panels with one line that runs from the arches around the nose,
and a roof of two sheets with a lap between them. The skin is not a `Coach`: it is drawn on a map wrapped around the van, how far around and how high.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, RADIUS, TRACKS = 1.135, .313, (.735, .755)
EDGE_X, EDGE_R = .020, .1605  # where the disc of a wheel ends, from its middle
SEAT_AT = (.440, 1.130, .900)
FLOOR, EAVE = .625, 1.752
PLATE_TEXT = "2486 QV 75"

# --- The skin ----------------------------------------------------------------------------------
# Horizontal sections. The nose with its bow, the tail, and the half widths of the sides at four heights, all without fenders and mouldings.
NOSE_Y = Curve((.27, 2.050), (.36, 2.066), (.50, 2.076), (.62, 2.078), (.76, 2.074), (.90, 2.055), (1.00, 2.025), (1.09, 1.987), (1.20, 1.937), (1.28, 1.900), (1.52, 1.783), (1.756, 1.665), (1.782, 1.657), (1.805, 1.662), (1.835, 1.682), (1.87, 1.702))
TAIL_Y = Curve((.27, -1.776), (.37, -1.786), (1.06, -1.786), (1.15, -1.780), (1.22, -1.766), (1.47, -1.718), (1.725, -1.668), (1.80, -1.655))
BOW = .26
WIDTHS = {.75: Curve((1.95, .765), (1.79, .788), (1.5, .818), (1.2, .842), (.86, .861), (.4, .868), (0, .870), (-.6, .867), (-1.1, .855), (-1.54, .832), (-1.85, .812)),
          1.17: Curve((1.95, .690), (1.78, .728), (1.5, .783), (1.2, .820), (.86, .848), (.4, .858), (0, .860), (-.6, .856), (-1.1, .842), (-1.54, .815), (-1.85, .790)),
          1.29: Curve((1.95, .690), (1.715, .744), (1.5, .775), (1.2, .806), (.915, .829), (.4, .840), (0, .842), (-.6, .838), (-1.1, .825), (-1.5, .803), (-1.85, .778)),
          1.705: Curve((1.95, .600), (1.7, .665), (1.53, .703), (1.2, .741), (.915, .761), (.4, .770), (0, .772), (-.6, .768), (-1.1, .757), (-1.49, .742), (-1.85, .710))}
# How far before the corner of nose and side the rounding begins on either of them, over the height, and the same at the tail.
CUT_F = Curve((.40, .165), (.70, .155), (1.0, .10), (1.2, .055), (1.32, .040), (1.80, .040)), Curve((.40, .25), (.70, .22), (1.0, .14), (1.2, .075), (1.32, .055), (1.80, .055))
CUT_R = Curve((.40, .225), (1.2, .215), (1.75, .200)), Curve((.40, .29), (1.2, .28), (1.75, .25))


def flank(y, z):
    """Half width of the bare side: bent softly below the swage, flat above it."""
    ks = list(WIDTHS)
    w = [WIDTHS[k](y) for k in ks]
    if z <= ks[0]:
        return w[0]
    if z <= ks[1]:
        t = (z - ks[0]) / (ks[1] - ks[0])
        return w[0] + (w[1] - w[0]) * (.35 * t + .65 * t * t)
    if z <= ks[2]:
        return w[1] + (w[2] - w[1]) * (z - ks[1]) / (ks[2] - ks[1])
    t = (z - ks[2]) / (ks[3] - ks[2])
    return w[2] + (w[3] - w[2]) * t + .010 * math.sin(math.pi * min(t, 1))


def nose(x, z):
    return NOSE_Y(z) - BOW * x * x


def stern(x, z):
    return TAIL_Y(z) + .02 * x * x


# Columns along the side, close together where the legs of the fenders stand: their places at a height of .7.
SPOTS = [1.68, 1.62, 1.55, 1.50, 1.465, 1.44, 1.41, 1.36, 1.28, 1.18, 1.08, .98, .90, .845, .80, .768, .745, .728, .714, .704, .695, .685, .67, .645, .60, .42, .20, -.05, -.30, -.52, -.68, -.735, -.752, -.764, -.776, -.790, -.808, -.832, -.87, -.93, -1.02, -1.12, -1.24, -1.36, -1.45]
STEPS = [(SPOTS[0] - y) / (SPOTS[0] + 1.51) for y in SPOTS]
COLUMNS = (15, 11, len(STEPS), 13, 7)


def section(z, n):
    """The outline at the height z, from the middle of the nose along the right side to the middle of the tail."""
    xf = xr = .78
    for _ in range(12):
        xf, xr = flank(nose(xf, z), z), flank(stern(xr, z), z)
    yf, yr = nose(xf, z), stern(xr, z)
    a, b, c, d = CUT_F[0](z), CUT_F[1](z), CUT_R[0](z), CUT_R[1](z)

    def turn(p, q, r, n):
        return [tuple((1 - t) ** 2 * u + 2 * t * (1 - t) * v + t * t * w for u, v, w in zip(p, q, r)) for t in np.linspace(0, 1, n, False)]
    out = [(x, nose(x, z)) for x in np.linspace(0, xf - a, n[0], False)] + turn((xf - a, nose(xf - a, z)), (xf, yf), (flank(yf - b, z), yf - b), n[1])
    out += [(flank(y, z), y) for y in (yf - b + (yr + d - yf + b) * t for t in STEPS)] + turn((flank(yr + d, z), yr + d), (xr, yr), (xr - c, stern(xr - c, z)), n[3])
    return out + [(x, stern(x, z)) for x in np.linspace(xr - c, 0, n[4])]


# The map: how far around the van (metres at a height of .7 from the middle of the nose), and the height.
LEVELS = np.arange(.24, 1.901, .01)
TABLE = np.array([section(z, COLUMNS) for z in LEVELS])
HOME = np.array(section(.70, COLUMNS))
AROUND = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(HOME, axis=0).T))])
ROUND = float(AROUND[-1])
TURN_F, TURN_R = sum(COLUMNS[:2]), sum(COLUMNS[:3])


def ring_at(z):
    """All columns of the bare skin at the height z."""
    k = min(max((z - LEVELS[0]) / .01, 0), len(LEVELS) - 1.001)
    i = int(k)
    return TABLE[i] * (1 - k + i) + TABLE[i + 1] * (k - i)


def bare(q, z):
    s = ring_at(z)
    return float(np.interp(q, AROUND, s[:, 0])), float(np.interp(q, AROUND, s[:, 1]))


def at_y(y, z=.70):
    """The place on the map of a point of the side."""
    s = ring_at(z)
    return float(np.interp(-y, -s[:, 1], AROUND))


def at_x(x, z=.70, back=False):
    """The same for a point of the nose or the tail."""
    s = ring_at(z)
    if back:
        return float(np.interp(-x, -s[TURN_R + 6:, 0], AROUND[TURN_R + 6:]))
    return float(np.interp(x, s[:TURN_F, 0], AROUND[:TURN_F]))


def outward(q, z):
    """The direction the bare skin faces."""
    e = .012
    a, b, c, d = bare(max(q - e, 0), z), bare(min(q + e, ROUND), z), bare(q, z - e), bare(q, z + e)
    n = Vector((b[0] - a[0], b[1] - a[1], 0)).cross(Vector((d[0] - c[0], d[1] - c[1], 2 * e))).normalized()
    if q < e:
        n.x = 0
    return n if n.x * (HOME[int(np.interp(q, AROUND, range(len(HOME))))][0]) + n.y * (1 if q < ROUND / 2 else -1) * (.3 if e < q < ROUND - e else 9) > 0 else -n


LEDGE_F = [(-.2, 1.000), (0, 1.000), (.20, .996), (.32, .987), (.42, .973), (.50, .955), (.565, .925), (.612, .880), (.650, .822), (.690, .770), (.740, .732), (.810, .710), (.885, .706), (1.15, .716)] + [
    (at_y(y), z) for y, z in ((1.25, .717), (.96, .714), (.880, .706), (.815, .694), (.765, .673), (.727, .640), (.706, .600), (.694, .540), (.685, .470), (.675, .40), (.665, .20))]
LEDGE_R = [(at_y(y), z) for y, z in ((-.757, .20), (-.757, .584), (-.766, .635), (-.797, .680), (-.845, .712), (-.905, .727), (-1.10, .731), (-1.50, .730))] + [(ROUND - .80, .728), (ROUND - .60, .730), (ROUND + .2, .730)]
RING_F, RING_R = LEDGE_F + [(-.2, .20)], LEDGE_R + [(ROUND + .2, .20)]
HOLLOW = [(at_y(y), z) for y, z in ((1.425, .20), (1.425, .500), (1.440, .555), (1.480, .595), (1.560, .612), (1.690, .612), (1.732, .590), (1.750, .530), (1.755, .20))]
LAMP_R = (ROUND - .662, .717)
Q60, Q66, Q70, Q75, Q80 = (at_y(y) for y in (.60, .66, .70, -.70, -.80))
OUT = .036
BOTTOM = Curve((0, .448), (.60, .448), (.88, .440), (at_y(1.60), .420), (at_y(1.40), .418), (at_y(1.30), .30), (Q70, .297), (Q75, .297), (at_y(-1.45), .322), (ROUND - .60, .292), (ROUND, .288))
LEDGE = Curve((0, 1.0), (.32, .987), (.50, .955), (.612, .88), (.69, .77), (.74, .735), (.885, .709), (1.15, .716), (Q70, .716), (Q80, .730), (ROUND, .730))


def depth(path, ring, p):
    """How far p lies inside the area below the line `path` (negative: outside)."""
    best, hit = 9, False
    for a, b in zip(path, path[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = min(max(((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy), 0), 1)
        best = min(best, math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy))
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]):
            hit = not hit
    return best if hit else -best


def swell(t, foot=.22):
    """The section of a fender's upper edge: a hollow at the panel (`foot`: its share of the width), then a wide round."""
    t = min(max(t, 0), 1)
    return (1 - (1 - t) ** 2.3) * smooth(0, foot, t)


def relief(q, z):
    """How far the body stands out from its bare panels: fenders, the hollow above the step, the sill, the mounds of the tail lamps."""
    d = 0.0
    if q < Q60:
        e = depth(LEDGE_F, RING_F, (q, z))
        if e > 0:
            soft = 1 - smooth(.60, .95, q)
            d = OUT * swell(e / (.050 + .060 * soft), .22 + .38 * soft)
        if q > .80:
            d -= .038 * smooth(0, .055, depth(HOLLOW, HOLLOW, (q, z))) * smooth(.425, .455, z)
    elif q > Q75:
        e = depth(LEDGE_R, RING_R, (q, z))
        if e > 0:
            d = OUT * swell(e / .050) * (1 - .85 * smooth(ROUND - .98, ROUND - .66, q))
        d = max(d, .020 * (1 - smooth(.038, .085, math.hypot(q - LAMP_R[0], max(abs(z - LAMP_R[1]) - .040, 0)))))
    if Q66 < q < Q75 and z < .366:
        d = max(d, .018 * math.sqrt(max(0, 1 - ((z - .3315) / .0345) ** 2)))
    return d


def point(q, z, lift=0.0):
    """A point of the finished right half of the body."""
    x, y = bare(q, z)
    return Vector((x, y, z)) + outward(q, z) * (relief(q, z) + lift)


def crown_edge(x):
    """Height of the roof's front edge: it rises over the screen as a visor."""
    a = abs(x)
    return LIP(a) + (1.856 - .08 * a * a - LIP(a)) * (1 - smooth(.33, .475, a))


LIP = Curve((0, 1.805), (.3, 1.803), (.5, 1.793), (.55, 1.786), (.6, 1.776), (.69, 1.757), (.80, 1.757))


SWAGE = Curve((0, 1.2285), (.15, 1.2265), (.30, 1.2195), (.45, 1.211), (.60, 1.1985), (.72, 1.189), (.95, 1.1875), (ROUND - 1.0, 1.1875), (ROUND - .60, 1.196), (ROUND, 1.196))


def heights(q):
    """The heights of the rows of the body: close together where the fenders begin."""
    a, z = BOTTOM(q), LEDGE(q)
    low = [a, a + .006, a + .019, a + .0345, a + .050, a + .062, a + .069] if Q70 <= q <= Q80 else [a + .0115 * k for k in range(7)]
    out = low + [low[-1] + (z - .10 - low[-1]) * k / 9 for k in range(1, 10)] + [z + d for d in (-.082, -.066, -.052, -.040, -.029, -.020, -.012, -.005, .002, .020)]
    top = out[-1]
    x, y = bare(q, 1.75)
    end = max(EAVE, crown_edge(x) - .006) if y > 1 else EAVE
    b = SWAGE(q)   # rows on either side of the swage and none under its edges, where they would be baked dark
    return out + [top + (b - .040 - top) * k / 6 for k in range(1, 7)] + [b, b + .040, max(1.29, b + .055), 1.36, 1.44, 1.52, 1.60, 1.68, 1.735, (1.735 + end) / 2, end]


def closed_grid(rows, material=PAINT):
    """The whole body from rows of points of its right half, with a bottom and a lid."""
    n, m = len(rows), len(rows[0])
    verts = [Vector((max(p.x, 0) if 0 < c < m - 1 else 0, p.y, p.z)) for r in rows for c, p in enumerate(r)] + [Vector((-max(p.x, 0), p.y, p.z)) for r in rows for p in r[1:-1]]

    def left(i, c):
        return i * m + c if c in (0, m - 1) else n * m + i * (m - 2) + c - 1
    faces = []
    for i in range(n - 1):
        for c in range(m - 1):
            faces.append([i * m + c, i * m + c + 1, (i + 1) * m + c + 1, (i + 1) * m + c])
            faces.append([left(i, c), left(i + 1, c), left(i + 1, c + 1), left(i, c + 1)])
    for i in (0, n - 1):
        for c in range(m - 1):
            q = [i * m + c, i * m + c + 1, left(i, c + 1), left(i, c)]
            q = list(dict.fromkeys(q))
            faces.append(q if i else q[::-1])
    o = solid(make("shell", verts, faces, material))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


class Shell:
    """Takes the place of a `Coach` for `light`."""

    def hull(self, level=None, stations=None):
        if not level:
            rows = [heights(q) for q in AROUND]
            return closed_grid([[point(q, rows[c][i]) for c, q in enumerate(AROUND)] for i in range(len(rows[0]))])
        qs = [at_x(x) for x in ((0, .36, .62) if level == "far" else (0, .55))] + [at_y(y) for y in ((1.80, 1.45, .76, .66, -.74, -.80, -1.50) if level == "far" else (1.72, .70, -.76, -1.50))] + (
            [at_x(.72, back=True), at_x(.50, back=True), ROUND] if level == "far" else [at_x(.66, back=True), ROUND])

        def zs(q):
            a, z = BOTTOM(q), LEDGE(q)
            x, y = bare(q, 1.75)
            top_ = max(EAVE - .002, crown_edge(x) - .007) if y > 1 else EAVE - .002
            return [a, z - .05, z + .002, 1.17, 1.29, top_] if level == "far" else [a, z - .03, 1.23, top_]
        rows = [zs(q) for q in qs]
        return closed_grid([[point(q, rows[c][i]) for c, q in enumerate(qs)] for i in range(len(rows[0]))])


class Map(Frame):
    """A drawing board wrapped around the van. at: a place on it, for parts that face one way."""

    def __init__(self, side=1, at=None):
        self.side = side
        n = outward(*at) if at else Vector((1, 0, 0))
        self.o, self.u, self.v = Vector((0, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
        self.d = -Vector((n.x * side, n.y, n.z))

    def shoot(self, skin, p):
        q, s = p[0], self.side
        if q < 0:
            q, s = -q, -s
        n = outward(q, p[1])
        n = Vector((n.x * s, n.y, n.z))
        x, y = bare(q, p[1])
        return skin.hit(Vector((x * s, y, p[1])) + n * .16, -n)


MAP_R, MAP_L = Map(1), Map(-1)


def mould(skin, board, line, profile, material, closed=False, step=.04, taper=(0, 0), up=(0, 0, 1)):
    """A moulding that follows line and skin around any corner. The profile holds (across, above the skin); across counts towards the middle
    of a closed line, towards `up` along an open one. taper: length over which either end sinks round into the skin."""
    points = [Vector(p[:2]) for p in resample(line, step, closed)]
    for reach in taper:   # more points where an end is round
        if reach:
            way = (points[1] - points[0]).normalized()
            points = [points[0] + way * reach * f for f in ((0, .035, .13, .30, .55, .80, 1.05) if reach > .01 else (0, .30, 1.05))] + [p for p in points if (p - points[0]).length > reach * 1.3]
        points.reverse()
    hits = [h for h in (board.shoot(skin, p) for p in points) if h]
    n, m = len(hits), len(profile)
    mid = sum((h[0] for h in hits), Vector()) / n
    run, way = [0.0], 0.0
    for a, b in zip(hits, hits[1:]):
        way += (b[0] - a[0]).length
        run.append(way)
    vs = []
    for i, (at_, nor, _) in enumerate(hits):
        a = hits[i - 1][0] if i or closed else at_
        b = hits[(i + 1) % n][0] if i < n - 1 or closed else at_
        side = nor.cross((b - a).normalized()).normalized()
        if side.dot(mid - at_ if closed else Vector(up)) < 0:
            side = -side
        k = 1.0
        for reach, t in zip(taper, (run[i], way - run[i])):
            if reach and t < reach:
                k = min(k, math.sqrt(max(1 - (1 - t / reach) ** 2, 0)) * .985 + .015)
        vs += [at_ + side * (c * k) + nor * (h * k if h > 0 else h) for c, h in profile]
    fs = [[i * m + k, i * m + k + 1, (i + 1) % n * m + k + 1, (i + 1) % n * m + k] for i in range(n if closed else n - 1) for k in range(m - 1)]
    if not closed:
        fs += [list(range(m)), [(n - 1) * m + k for k in range(m)]]
    o = make("moulding", vs, fs, material)
    if sum(p.normal.dot(hits[min(p.vertices) // m][1]) * p.area for p in o.data.polygons[:(n if closed else n - 1) * (m - 1)]) < 0:
        o.data.flip_normals()
    if not closed:
        for p, way_ in zip(o.data.polygons[-2:], (hits[0][0] - hits[1][0], hits[-1][0] - hits[-2][0])):
            if p.normal.dot(way_) < 0:
                p.flip()
    return o


def plateau(place, u0, u1, v0, v1, r, lift, nu=14, nv=5, edge=.009, material=PAINT):
    """A pressed field with round corners that stands `lift` above the sheet around it. place(u, v, height) puts it on the car."""
    turn = [(r * (1 - math.sin(t)), r * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, 5)]
    rows = [(v0 + dv, du) for du, dv in turn] + [(v, 0) for v in np.linspace(v0 + r, v1 - r, nv)[1:-1]] + [(v1 - dv, du) for du, dv in turn[::-1]]
    grid = [[(u0 + du + (u1 - u0 - 2 * du) * t, v) for t in np.linspace(0, 1, nu)] for v, du in rows]
    top = sheet([[place(u, v, lift) for u, v in row] for row in grid], material, (-1, 0, 0))
    line = grid[0] + [g[-1] for g in grid[1:-1]] + grid[-1][::-1] + [g[0] for g in grid[-2:0:-1]]
    n = len(line)
    skirt = []
    for i, (u, v) in enumerate(line):
        a, b = line[i - 1], line[(i + 1) % n]
        t = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        skirt.append([place(u + t.y * d * edge, v - t.x * d * edge, h * lift) for d, h in ((1.0, -.25), (.62, .35), (.30, .82), (0, 1))])
    side = sheet(skirt + skirt[:1], material, (-1, 0, 0))
    ahead = place((u0 + u1) / 2, (v0 + v1) / 2, .05) - place((u0 + u1) / 2, (v0 + v1) / 2, 0)
    for o in (top, side):
        if sum(p.normal.dot(ahead) * p.area for p in o.data.polygons) < 0:
            o.data.flip_normals()
        finish(o, 60)
    return [top, side]


def side_line(points, side=1):
    """Points of the side view (y, z) on the map."""
    return [(at_y(p[0], p[1]), p[1], *p[2:]) for p in points]


def nose_line(points):
    return [(math.copysign(at_x(abs(p[0]), p[1]), p[0]), p[1], *p[2:]) for p in points]


def tail_line(points):
    return [(at_x(p[0], p[1], True), p[1], *p[2:]) for p in points]


# --- Openings and lines ------------------------------------------------------------------------
ARCH_F = [(1.412, .400), (1.400, .446), (1.371, .506), (1.324, .555), (1.282, .584), (1.241, .594), (1.194, .600), (1.124, .605), (1.036, .607), (.961, .606), (.920, .598), (.874, .580), (.833, .559), (.799, .523), (.776, .480), (.756, .418), (.738, .356), (.724, .300), (.716, .270)]
ARCH_B = [(-.778, .270), (-.782, .310), (-.788, .336), (-.807, .376), (-.823, .42), (-.843, .485), (-.876, .533), (-.92, .565), (-.97, .583), (-1.01, .592), (-1.09, .596), (-1.20, .598), (-1.28, .594), (-1.33, .584), (-1.37, .560), (-1.41, .50), (-1.44, .42), (-1.457, .36), (-1.484, .310), (-1.500, .270)]
DOOR_L = [(1.780, .752), (1.762, 1.10), (1.722, 1.284), (1.558, 1.742), (.862, 1.746), (.855, 1.28), (.853, .757)]
DOOR_R = [(1.796, .754), (1.778, 1.10), (1.738, 1.286), (1.557, 1.745), (.874, 1.742), (.872, 1.28), (.871, .757)]
GLASS_L = rounded([(1.698, 1.284, .075), (1.521, 1.705, .055), (.910, 1.703, .060), (.904, 1.288, .075)], .06, 7)
GLASS_R = rounded([(1.722, 1.287, .075), (1.531, 1.708, .055), (.921, 1.703, .060), (.935, 1.289, .075)], .06, 7)
SCREEN = mirror_x([(0, 1.307, .3), (.30, 1.303, .3), (.55, 1.292, .3), (.696, 1.280, .115), (.634, 1.755, .105), (.50, 1.765, .3), (.25, 1.775, .3), (0, 1.778, .3)])
SCREEN = rounded([(p[0] * .985, p[1] + (.012 if p[1] < 1.5 else -.012), p[2]) for p in SCREEN if not (p[0] == 0 and False)], .1, 7)
BACK_GLASS = rounded([(-.437, 1.317, .085), (.437, 1.317, .085), (.395, 1.662, .085), (-.395, 1.662, .085)], .085, 7)
LAMP_AT = (.507, 2.065, .805)
SLOTS_Z = [.765 - (y - 1167) * .001013 for y in (1167, 1200, 1209, 1241, 1250, 1281, 1291, 1323, 1332, 1363, 1373, 1405)]


def slot_edge(z):
    """Half width of the field of slots."""
    return .3695 + .054 * (SLOTS_Z[0] - z) / (SLOTS_Z[0] - SLOTS_Z[-1])


SLOTS = rounded([(-slot_edge(SLOTS_Z[-1]), SLOTS_Z[-1], .007), (slot_edge(SLOTS_Z[-1]), SLOTS_Z[-1], .007), (slot_edge(SLOTS_Z[0]), SLOTS_Z[0], .007), (-slot_edge(SLOTS_Z[0]), SLOTS_Z[0], .007)], .02, 4)
HATCH = [(-.446, .490, .040), (.446, .490, .040), (.344, .926, .030), (.20, .941, .1), (0, .946, .1), (-.20, .941, .1), (-.344, .926, .030)]
NICHE = [(-.0675, .984), (-.0655, .982), (.0655, .982), (.0675, .984)] + [(.0675 * math.cos(t), 1.038 + .068 * math.sin(t)) for t in np.linspace(0, math.pi, 15)]
CORNER = Frame((.757, -1.724, 0), (.6, .8, 0), (-.8, .6, 0))   # the board of the right-hand corner post
CUP = rounded([(-.500, .435, .05), (-.112, .435, .05), (-.088, .738, .07), (-.512, .744, .07)], .06, 5)
BELT = [(-.033, -.003), (-.027, .009), (-.018, .0165), (-.006, .0200), (.006, .0200), (.018, .0165), (.027, .009), (.033, -.003)]
CREASE = [(-.013, -.002), (-.006, .0022), (.000, .0058), (.008, .0064), (.024, .0040), (.050, -.0012)]
WALL_Z = 1.1875


def room():
    """The space inside, cut out of the hull: horizontal sections of the bare skin, 35 mm further in."""
    rows = []
    for z in (FLOOR, .80, 1.0, 1.17, 1.29, 1.45, 1.60, 1.735):
        rows.append([Vector((bare(q, z)[0], bare(q, z)[1], z)) - Vector((outward(q, z).x, outward(q, z).y, 0)).normalized() * (.036 if q < 3.5 else .040) for q in AROUND[::2].tolist() + [ROUND]])
    return closed_grid(rows, CABIN)


def cut_side(outline, side):
    return hole([(p[0], p[1]) for p in outline], side)


def shell(parts, panes):
    hull = Shell().hull()
    skin = Skin(hull)
    blacken(hull, lambda c, n, z: n.z > .9 and c.z > 1.70, TRIM)
    door = rounded([(*p, .02) for p in DOOR_L], .02, 3)
    sunk = lambda: pocket(skin, SIDE_L, door, lambda p: .002 + .015 * smooth(1.60, .95, p[0]), PAINT, .12)
    plain = hull.copy()
    plain.data = hull.data.copy()
    bpy.context.scene.collection.objects.link(plain)
    cut(plain, [sunk()])
    done_ = Skin(plain)
    bpy.data.objects.remove(plain)
    cuts = [sunk()]
    cuts += [pocket(skin, FROM_FRONT, SCREEN, .085, TRIM, .09), pocket(skin, FROM_BACK, BACK_GLASS, .085, TRIM, .09)]
    cuts += [pocket(skin, FROM_BACK, CUP, .016, PAINT, .08, draft=.022, lift=.003)]
    cuts += [pocket(skin, FROM_FRONT, SLOTS, .055, PAINT, .09), pocket(skin, CORNER, NICHE, .080, PAINT, .05)]
    cuts += both([pocket(skin, FROM_FRONT, [(LAMP_AT[0] + .078 * math.cos(a), LAMP_AT[2] + .078 * math.sin(a)) for a in np.linspace(0, math.tau, 20, False)], .100, TRIM, .10)])
    cuts += cut_side(GLASS_R, 1) + cut_side(GLASS_L, -1) + [room()] + tub(ARCH_F, .56) + tub(ARCH_B, .56)
    carve(hull, cuts)
    parts.append(hull)
    for f, line in ((FROM_FRONT, SCREEN), (FROM_BACK, BACK_GLASS)):
        g, seal = glaze(skin, f, line, .028, None, .12, crown=.005, rubber=TIRE)
        panes.append(g)
        parts += seal
    for f, s, line in ((SIDE_R, skin, GLASS_R), (SIDE_L, done_, GLASS_L)):
        g, seal = glaze(s, f, line, .026, None, .12, crown=.005, sunk=.010, rubber=TIRE)
        panes.append(g)
        parts += seal
    parts += both([lip(skin, a, rise=.004, width=.022, step=.045) for a in (ARCH_F, ARCH_B)])
    return skin, done_


# --- The roof ----------------------------------------------------------------------------------
ACROSS = Curve((0, 1), (.32, .962), (.49, .905), (.594, .856), (.68, .800), (.761, .717), (.848, .59), (.905, .455), (.950, .300), (.975, .170), (1, 0))
RISE_F = Curve((0, 0), (.03, .22), (.06, .36), (.127, .54), (.2, .65), (.3, .745), (.5, .855), (.8, .955), (1.04, 1))
RISE_R = Curve((0, 0), (.011, .09), (.056, .33), (.113, .54), (.17, .70), (.225, .79), (.338, .91), (.45, .965), (.60, 1))
LAP, GROOVES, NICKS = .681, (-.031, -.707, -1.375), (1.26, .97, .42, .19, -.25, -.45, -.90, -1.11)


def roof_edge(u):
    """Where the roof ends, behind and in front."""
    a = abs(u)

    def corner(a0, c):
        return c * (1 - math.sqrt(max(0, 1 - max(0, (a - a0) / (1 - a0)) ** 2)))
    x = a * .735
    return -1.680 + .02 * x * x + corner(.94, .040), 1.715 - BOW * (a * .705) ** 2 - corner(.78, .150)


def roof_point(u, y, lift=0.0, notch=0.0):
    a = abs(u)
    lo, hi = roof_edge(u)
    x = a * (flank(y, 1.757) + .018)
    low = 1.757 + .009 * (1 - ((y + .06) / 1.6) ** 2)
    base = low + (LIP(x) - 1.757) * smooth(.45, 0, hi - y)
    z = base + (low + .180 * ACROSS(a) - base) * RISE_F(max(hi - y, 0)) * RISE_R(max(y - lo, 0))
    if y > 1.1:
        v = LIP(x) + (1.856 - .08 * x * x - LIP(x)) * (1 - smooth(.33, .475, x)) + .12 * (hi - y) - .03 * smooth(.33, .475, x) * smooth(0, .10, hi - y)
        k = .012
        z = max(z, v) + max(k - abs(z - v), 0) ** 2 / (4 * k) * smooth(0, .03, hi - y)
    z += lift * (1 - smooth(.930, .972, a) if lift < 0 else 1) - notch * (1 - smooth(.45, .62, a))
    return Vector((math.copysign(x, u), y, z))


def under_edge(p):
    """The nearest place on the body for a point of the roof's lower edge, a little below its surface."""
    z = p.z - (.004 if p.y > 1.4 else -.004)
    line, best = [Vector(q) for q in ring_at(min(z, crown_edge(p.x) - .010))], None
    s = Vector((abs(p.x), p.y))
    for a, b in zip(line, line[1:]):
        d = b - a
        t = min(max((s - a).dot(d) / max(d.length_squared, 1e-9), 0), 1)
        q = a + d * t
        if best is None or (q - s).length < (best - s).length:
            best = q
    best = best + (best - s).normalized() * .006
    return Vector((math.copysign(best.x, p.x), best.y, z))


def roof(parts, level=None):
    """Two sheets with a lap between them. The rows around each groove keep its shading narrow."""
    def both_ways(half):
        return [-a for a in half[:0:-1]] + list(half)

    def ends(front, shares, y, u):
        lo, hi = roof_edge(u)
        return [hi - s * (hi - y) for s in shares] if front else [lo + s * (y - lo) for s in shares]
    if level:
        us = both_ways((0, .46, .68, .90, 1) if level == "far" else (0, .62, .92, 1))
        rows = [[roof_point(u, roof_edge(u)[0] + t) for u in us] for t in ((0, .08, .25) if level == "far" else (0, .14))]
        rows += [[roof_point(u, .65) for u in us]]
        rows += [[roof_point(u, roof_edge(u)[1] - t) for u in us] for t in ((.40, .10, 0) if level == "far" else (.20, 0))]
        if level == "tiny":  # it also casts the shadow of the full model, where a wide eave leaves a smudge at the rear corners
            rows = [[Vector((p.x * .978, p.y + .030 * smooth(-1.1, -1.6, p.y), p.z)) for p in r] for r in rows]
        parts.append(sheet(rows, PAINT, (0, 0, -1)))
        border = rows[0] + [r[-1] for r in rows[1:-1]] + rows[-1][::-1] + [r[0] for r in rows[-2:0:-1]]
    else:
        us = both_ways((0, .22, .42, .56, .66, .75, .82, .875, .915, .945, .968, .985, 1))
        ys = [(y + d, lift, 0) for y in GROOVES for d, lift in ((-.042, 0), (-.026, 0), (-.012, -.009), (.012, -.009), (.026, 0), (.042, 0))]
        ys += [(y + d, 0, n) for y in NICKS if y < LAP for d, n in ((-.024, 0), (-.009, 0), (0, .0030), (.009, 0), (.024, 0))]
        ys = sorted(ys)
        shares = (0, .02, .06, .12, .20, .32, .46, .62, .80, 1)
        rows = [[roof_point(u, ends(False, shares, ys[0][0] - .02, u)[k]) for u in us] for k in range(len(shares))]
        rows += [[roof_point(u, y, lift, n) for u in us] for y, lift, n in ys] + [[roof_point(u, LAP - .03) for u in us], [roof_point(u, LAP + .010) for u in us]]
        parts.append(sheet(rows, PAINT, (0, 0, -1)))
        us = both_ways((0, .15, .30, .42, .47, .52, .56, .60, .64, .68, .73, .78, .83, .87, .905, .935, .957, .974, .988, 1))
        rows = [[roof_point(u, y, lift, n) for u in us] for y, lift, n in ((LAP - .0185, -.001, 0), (LAP - .018, .006, 0), (LAP - .013, .009, 0), (LAP + .012, .009, 0), (LAP + .020, 0, 0), (LAP + .035, 0, 0))]
        rows += [[roof_point(u, y + d, 0, n) for u in us] for y in NICKS[1::-1] for d, n in ((-.024, 0), (-.009, 0), (0, .0030), (.009, 0), (.024, 0))]
        shares = (.92, .74, .60, .48, .37, .27, .185, .115, .065, .030, .010, 0)
        rows += [[roof_point(u, ends(True, shares, NICKS[0], u)[k]) for u in us] for k in range(len(shares))]
        parts.append(sheet(rows, PAINT, (0, 0, -1)))
        n = 11
        border = [roof_point(u, roof_edge(u)[0]) for u in us] + [roof_point(1, roof_edge(1)[0] + (roof_edge(1)[1] - roof_edge(1)[0]) * k / n) for k in range(1, n)]
        border += [roof_point(u, roof_edge(u)[1]) for u in us[::-1]] + [roof_point(-1, roof_edge(1)[1] + (roof_edge(1)[0] - roof_edge(1)[1]) * k / n) for k in range(1, n)]
    n = len(border)
    lower = [p + Vector((0, 0, -.009)) for p in border]
    inner = [under_edge(p) for p in lower]
    ring_ = [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]
    parts.append(make("edge", border + lower, ring_, PAINT))
    if sum(p.normal.dot(Vector((p.center.x, p.center.y * .4, 0))) * p.area for p in parts[-1].data.polygons) < 0:
        parts[-1].data.flip_normals()
    # Painted under the visor, a dark gap elsewhere.
    front = lambda f: sum((lower + inner)[i].y for i in f) / 4 > 1.40
    for m, fs in ((PAINT, [f for f in ring_ if front(f)]), (TRIM, [f for f in ring_ if not front(f)])):
        parts.append(make("under", lower + inner, fs, m))
        if sum(p.normal.z * p.area for p in parts[-1].data.polygons) > 0:
            parts[-1].data.flip_normals()


def roof_lines(parts):
    """The pressed fields along the shoulders of the roof."""
    def field(y0, y1, slant=0.0):
        def place(x, y, h):
            wide = flank(y, 1.757) + .018
            y += slant * smooth(.62, .74, x) * smooth(y0, y1, y)
            e = .004
            p, a, b = roof_point(x / .775, y), roof_point(x / .775 - e, y), roof_point(x / .775, y + e)
            return p + (a - p).cross(b - p).normalized() * (h if (a - p).cross(b - p).z > 0 else -h)
        out = plateau(place, .530, .738, y0, y1, .055, .0045, 6, 5, .010)
        return out
    parts += both(field(.722, 1.350, .035) + field(.012, .640) + field(-.664, -.074) + field(-1.334, -.750))


# --- Sides -------------------------------------------------------------------------------------
def belt(skin, board, points, taper=(0, 0)):
    return mould(skin, board, points, BELT, PAINT, False, .06, taper)


def on_wall(y, z, lift, side=1):
    """A point of the side, `lift` above the bare sheet."""
    q = at_y(y, z)
    x, _ = bare(q, z)
    n = outward(q, z)
    return Vector(((x + n.x * lift) * side, y + n.y * lift, z + n.z * lift))


def lever(line, across, ahead, material=CHROME):
    """A flat lever with rounded edges: points with their width and thickness."""
    n, vs = 10, []
    for p, w, h in line:
        for a in np.linspace(0, math.tau, n, False):
            c, k = math.cos(a), math.sin(a)
            vs.append(p + across * (w / 2 * math.copysign(abs(c) ** .7, c)) + ahead * (h / 2 * math.copysign(abs(k) ** .8, k)))
    m = len(line)
    o = solid(make("lever", vs, [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(m - 1) for k in range(n)] + [list(range(n)), list(range((m - 1) * n, m * n))], material))
    finish(o, 50)
    return o


def handle(skin, y, z):
    """The passenger door's: a boss on the swage and a pointed lever that lies forward along it."""
    at_, nor = SIDE_R.shoot(skin, (y, z))[:2]
    at_ = at_ + nor * .018
    up = Vector((0, 0, 1))
    line = [(-.030, .001, .006, .004, .010), (-.027, .001, .014, .007, .011), (-.018, .002, .019, .009, .013), (0, .002, .021, .010, .015), (.022, .001, .019, .010, .016), (.050, -.003, .015, .009, .017), (.076, -.007, .010, .007, .016), (.092, -.010, .006, .005, .014), (.096, -.0105, .002, .002, .013)]
    return [turned([(-.004, .0165), (.004, .0165), (.009, .013), (.012, .010)], 16, CHROME, at_, nor), lever([(at_ + Vector((0, dy, dz)) + nor * out, w, h) for dy, dz, w, h, out in line], up, nor)]


def upright(skin, frame, y, z0, z1, side=-1, metal=CHROME):
    """An upright lever, a flat blade above its boss, with a round knob beside its foot (`side`: 1 ahead, -1 behind)."""
    at_, nor = frame.shoot(skin, (y, z0))[:2]
    top_ = frame.shoot(skin, (y, z1))[0]
    line = [(-.10, .012, .008, .021), (-.04, .018, .010, .024), (.10, .020, .009, .027), (.35, .021, .008, .031), (.65, .021, .008, .032), (.85, .018, .007, .029), (.96, .011, .006, .025), (1, .003, .003, .024)]
    along = Vector((0, side, 0))
    foot = at_ + nor * .024
    return [turned([(-.002, .016), (.004, .016), (.010, .011), (.022, .010)], 14, metal, at_, nor),
            lever([(at_.lerp(top_, t) + nor * out, w, h) for t, w, h, out in line], along, nor, metal),
            tube([foot, foot + along * .014, foot + along * .017], .0055, metal, 8), turned([(.012, .004), (.014, .0085), (.019, .0100), (.024, .0085), (.027, 0)], 12, metal, foot, along)]


def sides(parts, skin, sunk):
    for board, frame, on_skin, door in ((MAP_R, SIDE_R, skin, DOOR_R), (MAP_L, SIDE_L, sunk, DOOR_L)):
        left = board is MAP_L
        # Doors. The hinged one closes flush; the sliding one lies deeper towards its rear edge, behind a black seal.
        ring_ = rounded([(*p, .015) for p in door], .015, 2)
        parts.append(ribbon(skin, frame, ring_, .007, TRIM, .0012, True, .06))
        parts.append(seam(skin, frame, [(door[0][0] - .001 - .021 * t, door[0][1] - (door[0][1] - .425) * t) for t in np.linspace(0, 1, 26)], .006, n=0, step=.013))
        # The black gap under the gutter.
        if left:
            parts.append(ribbon(sunk, frame, [(1.552, 1.7385), (.862, 1.7385)], .026, TIRE, .0020, step=.06))
            parts.append(ribbon(sunk, frame, [(.8655, 1.750), (.8665, 1.28), (.8645, .760)], .024, TIRE, .0022, step=.08))
        else:
            parts.append(ribbon(skin, frame, [(door[3][0] - .01, 1.748), (door[4][0] - .01, 1.750)], .009, TRIM, .0016, step=.1))
        # The swage: on the door, on the post behind it, on the wall and around the tail.
        a = 1.625 if left else 1.700
        rear = door[-1][0] + (.026 if left else .012)
        parts.append(belt(on_skin if left else skin, frame, [(rear, 1.185), (a, 1.185)], (0, .034)))
        if left:
            parts.append(belt(skin, frame, [(-1.538, WALL_Z), (.835, WALL_Z)]))
        else:
            parts.append(belt(skin, frame, [(.722, WALL_Z), (.862, WALL_Z)], (.034, 0)))
            parts.append(belt(skin, frame, [(-1.538, WALL_Z), (-.052, WALL_Z)]))
        post = [(q, WALL_Z + (1.196 - WALL_Z) * smooth(at_y(-1.55, WALL_Z), at_x(.62, WALL_Z, True), q)) for q in np.linspace(at_y(-1.552, WALL_Z), at_x(.588, WALL_Z, True), 14)]
        parts.append(mould(skin, board, post, BELT, PAINT, False, .06))
        # Pressed fields and the joint of the corner post.
        parts += plateau(lambda y, z, h, k=-1 if left else 1: on_wall(y - .018 * (1.284 - z) / .43 * (y < -1), z, h, k), -1.480, .785 if left else -.030, 1.284, 1.710, .075, .0060, 17)
        parts += lines(skin, frame, [(-1.545, .74), (-1.545, 1.20), (-1.538, 1.745)], width=.0045, n=0)
        # Sliding panes: the bar between them, with a knob.
        bar = 1.215 if left else 1.235
        x_in = .012 if left else 0
        p0, p1 = frame.shoot(skin, (bar, 1.298))[0], frame.shoot(skin, (bar, 1.698))[0]
        s = -1 if left else 1
        way = (p1 - p0).normalized()
        out_ = Vector((s, 0, 0))
        for w, d, m in ((.0085, .0015, TRIM), (.0022, .0030, RIM)):
            rows = [[p - out_ * x_in + way.cross(out_) * c + out_ * h for c, h in ((-w, -.006), (-w, d), (w, d), (w, -.006))] for p in (p0, (p0 + p1) / 2 + out_ * .0045, p1)]
            parts.append(sheet(rows, m, -out_))
        # Three small drains under the rubber.
        for y in (1.585, 1.360, 1.140):
            h = frame.shoot(on_skin, (y, 1.2745))
            parts.append(box(h[0] + h[1] * .002, (.006, .020, .012), TIRE, .002, 1))
        k = frame.shoot(skin, (bar + .040, 1.325))
        parts.append(turned([(-.016, .009), (.002, .009), (.005, .006), (.006, 0)], 10, TRIM, k[0] - Vector((s * x_in, 0, 0)), k[1]))
    # Left: an upright lever at the front edge of the sliding door. Right: hinges in front, a lever on the swage behind.
    parts += upright(sunk, SIDE_L, 1.700, 1.156, 1.275)
    parts += handle(skin, .918, 1.187)
    for z in (.850,):
        at_, nor = SIDE_R.shoot(skin, (1.788, z))[:2]
        parts += [box(at_ + nor * .001, (.006, .046, .100), TRIM, .002, 1), box(at_ + nor * .006, (.014, .034, .085), PAINT, .003, 1), tube([at_ + nor * .014 + Vector((0, .004, d)) for d in (-.046, .046)], .008, PAINT, 8)]
    # The filler lies in a niche of the right-hand corner post.
    at_ = CORNER.shoot(skin, (0, 1.0))[0]
    # Its lining, seen from outside and from the load bay.
    rims = [CORNER.shoot(skin, p)[0] for p in NICHE]
    into = Vector((-.8, .6, 0))
    for more, m in ((0, PAINT), (.004, CABIN)):
        mid = sum(rims, Vector()) / len(rims)
        rows = [[p + (p - mid).normalized() * more + into * d for p in rims + rims[:1]] for d in ((.001, .040, .078) if not more else (.030, .082))]
        lining = join("lining", [sheet(rows, m, (0, 0, 1)), make("back", rows[-1][:-1], [list(range(len(rims)))], m)])
        for p in lining.data.polygons:
            if (p.normal.dot(mid + into * .04 - p.center) > 0) == bool(more):
                p.flip()
        finish(lining, 40)
        parts.append(lining)
    foot = Vector((at_.x - .8 * .040, at_.y + .6 * .040, .980))
    parts += [turned([(0, .021), (.016, .021), (.017, .026), (.020, .026)], 18, RIM, foot, (0, 0, 1)),
              turned([(.019, .027), (.020, .0325), (.034, .0335), (.040, .030), (.041, .017), (.047, .015), (.048, 0)], 20, TIRE, foot, (0, 0, 1))]


LOAD = (.695, -.045, .345, 1.738)


def load_door(parts, skin):
    """The load bay's door stands in front of the wall and slides back over it, on the right only."""
    y0, y1, z0, z1 = LOAD
    ys = np.linspace(y0, y1, 13)
    zs = [z0, .42, .55, .70, .85, 1.0, 1.10, 1.147, 1.228, 1.29, 1.40, 1.55, 1.68, z1]

    def at_(y, z, lift):
        x, _ = bare(at_y(y, z), z)
        return Vector((x + lift, y, z))
    face = sheet([[at_(y, z, .018) for z in zs] for y in ys], PAINT, (-1, 0, 0))
    finish(face, 60)
    parts.append(face)
    ring_ = [(y, z0) for y in ys] + [(y1, z) for z in zs[1:]] + [(y, z1) for y in ys[::-1][1:]] + [(y0, z) for z in zs[::-1][1:-1]]
    # Its edge: a narrow fold of the sheet, then the black seal, which does not glint as lacquer does at this angle.
    for lifts, m in (((.018, .0145), PAINT), ((.0145, -.004), TIRE)):
        edge = sheet([[at_(y, z, d) for d in lifts] for y, z in ring_ + ring_[:1]], m, (-1, 0, 0))
        if sum(p.normal.dot(p.center - Vector((.86, (y0 + y1) / 2, 1.0))) * p.area for p in edge.data.polygons) < 0:
            edge.data.flip_normals()
        finish(edge, 60)
        parts.append(edge)
    parts.append(ribbon(skin, SIDE_R, [(y0 + .004, z0 - .004), (y1 - .006, z0 - .004), (y1 - .006, z1), (y0 + .005, z1)], .016, TIRE, .0014, True, .06))
    own = Skin(face)
    parts.append(belt(own, SIDE_R, [(y1 + .004, WALL_Z), (y0 - .003, WALL_Z)], (0, .022)))
    parts += plateau(lambda y, z, h: at_(y, z, .018 + h), y1 + .045, y0 - .045, 1.284, 1.700, .070, .0060, 9)
    parts += upright(own, SIDE_R, .652, 1.022, 1.140, metal=TIRE)
    # The rail lies behind a cover under the gutter. The track on the wall below carries the door when it is open.
    cover = [[Vector((flank(y, 1.75) + d, y, z)) for d, z in ((.010, 1.757), (.032, 1.752), (.034, 1.722), (.030, 1.708), (.012, 1.706))] for y in np.linspace(.690, -.770, 14)]
    parts.append(sheet(cover, PAINT, (-1, 0, .1)))
    finish(parts[-1], 50)
    for y in (.690, -.770):
        parts.append(box((flank(y, 1.75) + .018, y, 1.731), (.030, .004, .046), PAINT, .001, 1))
    track = [(flank(y, .37) + .006, y, .372) for y in np.linspace(-.060, -.745, 8)]
    parts.append(tube(track, .007, PAINT, 6))
    for y in (-.12, -.34, -.56, -.70):
        parts.append(turned([(-.003, .007), (.003, .006), (.004, 0)], 8, RIM, SIDE_R.shoot(skin, (y, .392))[0], (1, 0, 0)))


# --- Nose --------------------------------------------------------------------------------------
def grille(skin):
    """One sheet with six rows of five slots, their corners round and their edges folded inwards."""
    ahead = on(skin, FROM_FRONT)
    columns = [(-9, -.2503), (-.2404, -.0894), (-.0795, .0719), (.0823, .2333), (.2432, 9)]
    edges = [-9, -.24535, -.08445, .0771, .23825, 9]
    level = [SLOTS_Z[0] + .0045] + [(a + b) / 2 for a, b in zip(SLOTS_Z[1:-1:2], SLOTS_Z[2::2])] + [SLOTS_Z[-1] - .0045]
    held = lambda x, z, more: math.copysign(min(abs(x), slot_edge(z) + more), x)
    vs, fs = [], []
    for i in range(6):
        top_, low = SLOTS_Z[2 * i], SLOTS_Z[2 * i + 1]
        for k, (xa, xb) in enumerate(columns):
            slot = [(held(xa, low, 0), low), (held(xb, low, 0), low), (held(xb, top_, 0), top_), (held(xa, top_, 0), top_)]
            loop_, r_ = [], .0068
            for j, c in enumerate(slot):
                c, p, q = Vector(c), Vector(slot[j - 1]), Vector(slot[(j + 1) % 4])
                a, b = c + (p - c).normalized() * r_, c + (q - c).normalized() * r_
                loop_ += [a, (a + b) / 2 * .42 + c * .58, b]
            cell = [(held(edges[k + (j in (1, 2))], level[i + (j < 2)], .0045), level[i + (j < 2)]) for j in range(4)]
            o = len(vs)
            vs += [ahead(x, z, -.0004 if abs(x) > slot_edge(z) or z in (level[0], level[-1]) else .0016) for x, z in cell]
            mid = sum(loop_, Vector((0, 0))) / 12
            for shrink, d in ((0, .0012), (.0012, -.0008), (.0014, -.0075)):
                vs += [ahead(p.x - math.copysign(shrink, p.x - mid.x), p.y - math.copysign(shrink, p.y - mid.y), d) for p in loop_]
            for j in range(4):
                c, p = o + j, o + 4 + 3 * j
                fs += [[c, p, p + 1], [c, p + 1, p + 2], [c, p + 2, o + 4 + (3 * j + 3) % 12, o + (j + 1) % 4]]
            fs += [[o + 4 + 12 * w + j, o + 16 + 12 * w + j, o + 16 + 12 * w + (j + 1) % 12, o + 4 + 12 * w + (j + 1) % 12] for w in (0, 1) for j in range(12)]
    out = make("grille", vs, fs, PAINT)
    if sum(p.normal.y * p.area for p in out.data.polygons) < 0:
        out.data.flip_normals()
    bm = bmesh.new()
    bm.from_mesh(out.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(out.data)
    bm.free()
    finish(out, 40)
    return out


def face(parts, skin):
    ahead = on(skin, FROM_FRONT)
    # Swage across the nose, from door to door.
    path = [(x, z) for x, z in ((0, 1.2285), (.15, 1.2265), (.30, 1.2195), (.45, 1.211), (.60, 1.1985))]
    path = [(-x, z) for x, z in path[:0:-1]] + path
    ends = [(-at_y(1.792, 1.186), 1.186)] + nose_line(smooth_line(path, 3)) + [(at_y(1.806, 1.186), 1.186)]
    parts.append(mould(skin, MAP_R, ends, BELT, PAINT, False, .05, (.030, .030)))
    # Brow under the visor, with its two shallow fields.
    for s in SIDES:
        parts.append(mould(skin, FROM_FRONT, rounded([(s * .009, 1.803), (s * .395, 1.797), (s * .350, 1.834), (s * .009, 1.840)], .009, 3), [(-.005, -.001), (-.0015, .003), (.002, .0025), (.006, -.0015)], PAINT, True, .05))
    # The hatch with its slots: bars of the sheet itself left standing over a dark hollow. Behind the outer columns lies sheet metal.
    hatch = rounded(HATCH, .04, 5)
    parts.append(seam(skin, FROM_FRONT, hatch + hatch[:1], .0042, n=0))
    parts.append(mould(skin, FROM_FRONT, [(p[0] * .985, .72 + (p[1] - .72) * .985) for p in hatch], [(-.007, -.001), (-.002, .0045), (.005, .005), (.016, -.001)], PAINT, True, .05))
    parts.append(grille(skin))
    for s in SIDES:
        back = [(s * .225, SLOTS_Z[-1] - .003), (s * (slot_edge(SLOTS_Z[-1]) + .003), SLOTS_Z[-1] - .003), (s * (slot_edge(SLOTS_Z[0]) + .003), SLOTS_Z[0] + .003), (s * .225, SLOTS_Z[0] + .003)]
        parts.append(patch("back", skin, FROM_FRONT, back, PAINT, -.022, .10))
    parts.append(patch("dark", skin, FROM_FRONT, SLOTS, TRIM, -.050, .10))
    parts.append(sheet([[ahead(x, SLOTS_Z[-1] + .0008, d) for d in (-.008, -.050)] for x in np.linspace(-.232, .232, 6)], TIRE, (0, 0, -1)))
    for x, z in ((.322, .908), (.239, .471)):
        for s in SIDES:
            h = FROM_FRONT.shoot(skin, (s * x, z))
            parts.append(turned([(-.002, .0085), (.002, .008), (.004, .005), (.004, 0)], 12, PAINT if z > .6 else TRIM, h[0], h[1]))
    for s in SIDES:
        parts.append(seam(skin, FROM_FRONT, [(s * .338, .486), (s * .340, .452)], .0045, n=0))
    parts.append(tube([on(skin, FROM_FRONT)(-.0835, z, .004) for z in (1.040, 1.092, 1.144)], .0035, PAINT, 6))
    # Louvres on either side of the flap with the emblem.
    for s in SIDES:
        for k in range(8):
            z = 1.139 - k * .0174
            x0, x1 = .100, .203 + .072 * k / 7
            line = [(s * x0, z), (s * x1, z)]
            parts.append(ribbon(skin, FROM_FRONT, line, .0085, TRIM, .0010, step=.05))
            parts.append(mould(skin, FROM_FRONT, [(s * x0, z + .0050), (s * x1, z + .0050)], [(-.0045, .0042), (-.0020, .0052), (.0030, .0030), (.0060, -.0010)], PAINT, False, .05, (.006, .006)))
    flap_ = rounded(box_of(-.0775, .0775, 1.018, 1.166), .020, 4)
    parts.append(patch("flap", skin, FROM_FRONT, flap_, PAINT, .0045, .04))
    parts.append(mould(skin, FROM_FRONT, flap_, [(-.0045, -.001), (-.002, .0040), (.002, .0052), (.006, .0045)], PAINT, True, .03))
    parts.append(ribbon(skin, FROM_FRONT, rounded(box_of(-.083, .083, 1.0125, 1.1715), .024, 4), .003, TRIM, .0008, True, .03))
    at_, nor = FROM_FRONT.shoot(skin, (0, 1.095))[:2]
    parts += badges.lozenge(badges.Place(at_ + nor * .0050, nor), .088, TRIM, RIM, .005)
    lamps(parts, skin)
    wipers(parts, skin)


def pressed(grid, material, look, deep):
    """Fluted glass from columns of points, every second one a hair higher. Clear glass is marked like lettering, which the version for 16 to 68 m
    leaves out, and has plain glass marked like an emblem `deep` behind it."""
    pale = material == PRESSED
    out = [badges.marked(2 if pale else 0)(sheet)(grid, material, look)]
    finish(out[0], 1.5)
    if pale:
        out.append(badges.marked(1)(sheet)([[p + look * deep for p in row] for row in grid[::4]], material, look))
        finish(out[1], 40)
    return out


def headlight(at_, r, look):
    """A round lamp: the pressed lower half as a smooth field up to a flat gable, clear glass above, through which one sees the bowl and its bulb."""
    side = look.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(look)
    dome = lambda u, v, d=0.0: at_ + side * (u * r) + up * (v * r) + look * (.016 * (1 - u * u - v * v) + d)
    top_ = lambda u: -.16 - .28 * abs(u)
    grid = []
    for u in np.linspace(-.94, .94, 14):
        low = -math.sqrt(.965 ** 2 - u * u)
        grid.append([dome(u, low + (max(top_(u), low + .01) - low) * t) for t in (0, .5, 1)])
    # It stands before the bowl, so it has to shine by itself at night, or half of the lamp stays dark.
    out = [sheet(grid, LAMP, look)]
    finish(out[0], 60)
    around = np.linspace(0, math.tau, 29)
    out.append(badges.marked(1)(sheet)([[dome(k * math.cos(a), k * math.sin(a), d) for k, d in ((1, -.001), (.980, .0004), (.965, 0), (.955, -.004))] for a in around], PRESSED, -look))
    finish(out[-1], 40)
    out.append(turned([(-.0040 - .050 * (1 - k * k), .965 * r * k) for k in (1, .94, .82, .65, .45, .25, .12)], 28, LAMP, at_, look))
    finish(out[-1], 80)
    out.append(turned([(-.054, .0125), (-.030, .0120), (-.024, .0085), (-.022, 0)], 14, LAMP, at_, look))
    return out


def lamps(parts, skin):
    at_ = Vector((LAMP_AT[0], LAMP_AT[1], LAMP_AT[2]))
    look = Vector((.035, 1, -.01)).normalized()
    right = [turned([(-.082, .1118), (-.040, .1038), (-.022, .0985), (-.018, .0940)], 32, PAINT, at_, look)]
    right += [turned([(-.024, .0965), (-.010, .0962), (.000, .0935), (.006, .0885), (.0060, .0840), (-.001, .0795)], 32, CHROME, at_, look)]
    right += [turned([(-.001, .0795), (.0012, .0780), (.0010, .0755), (-.007, .0740)], 32, STEEL, at_, look)]
    right += headlight(at_ + look * -.004, .0745, look)
    right.append(turned([(-.080, .093), (0, .093), (.001, 0)], 16, CABIN, at_ + Vector((0, -.128, 0)), (0, -1, 0)))   # the housing, seen from the cab
    # Indicator: orange over white, in one black rubber frame that follows the corner.
    q0 = at_x(.652, .600)
    q1 = q0 + .121
    z0, z1, zm = .531, .633, .567
    board = Map(1, ((q0 + q1) / 2, zm))
    laid = lambda u, v, d: (lambda h: h[0] + h[1] * d)(board.shoot(skin, (u, v)))
    outline = rounded([(q0, z0), (q1, z0 + .004), (q1 - .004, z1), (q0 - .002, z1 + .004)], .012, 4)
    right.append(mould(skin, board, outline, [(-.005, -.002), (-.004, .011), (.000, .014), (.005, .013), (.008, .002)], TRIM, True, .04))
    # The glass is a wedge: two nearly flat faces that meet above the round corner of the body.
    for low, high, m in ((zm + .0006, z1 - .003, AMBER), (z0 + .005, zm - .0006, PRESSED)):
        grid = []
        for i, t in enumerate(np.linspace(0, 1, 45)):
            h = .0095 + .012 * (1 - abs(2 * t - 1) ** 1.3) + .00010 * (1 if i % 2 else -1)
            grid.append([laid(q0 + .005 + (q1 - q0 - .010) * t, z, h) for z in (low, high)])
        right += pressed(grid, m, board.d, .0006)
        for k, z in ((0, low), (-1, high)):
            if (k == 0) == (m == PRESSED):   # its lower and upper edge, down to the frame
                right.append(sheet([[g[k], g[k] + board.d * .012] for g in grid[::4]], m, Vector((0, 0, 1 if k == 0 else -1))))
    parts += both(right)


def wipers(parts, skin):
    ahead = on(skin, FROM_FRONT)
    # Both rest towards the right-hand side, their pivots under the rubber of the screen.
    for foot, a, b in (((.132, 1.284), (.590, 1.380), (.250, 1.352)), ((-.407, 1.272), (.035, 1.418), (-.262, 1.350))):
        hub, nor = FROM_FRONT.shoot(skin, foot)[:2]
        mid = (a[0] * .5 + b[0] * .5, a[1] * .5 + b[1] * .5)
        parts += [turned([(-.004, .017), (.010, .016), (.018, .011), (.020, 0)], 14, RIM, hub, nor),
                  tube([hub + nor * .014, ahead(foot[0] * .6 + mid[0] * .4, foot[1] * .6 + mid[1] * .4, .026), ahead(*mid, .022)], .0050, TRIM, 6),
                  tube([ahead(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, .012) for t in np.linspace(0, 1, 7)], .0058, TRIM, 6)]
    for x, z in ((.203, 1.278), (-.340, 1.268)):
        h = FROM_FRONT.shoot(skin, (x, z))
        parts.append(turned([(-.002, .010), (.004, .009), (.009, .005), (.010, 0)], 10, TRIM, h[0], h[1]))


# --- Tail --------------------------------------------------------------------------------------
FLAP_Z, DOOR_Z = 1.062, .362


def tail(parts, skin):
    back = on(skin, FROM_BACK)
    parts.append(belt(skin, FROM_BACK, [(-.572, 1.196), (.572, 1.196)]))
    side = [(.580, DOOR_Z), (.580, 1.10), (.574, 1.30), (.560, 1.728)]
    parts += lines(skin, FROM_BACK, side, [(-p[0], p[1]) for p in side], [(0, DOOR_Z), (0, FLAP_Z)], width=.0075, n=0)
    parts += lines(skin, FROM_BACK, [(-.580, FLAP_Z), (.580, FLAP_Z)], [(-.580, DOOR_Z), (.580, DOOR_Z)], width=.0075, n=0)
    parts += lines(skin, FROM_BACK, [(-.560, 1.728), (.560, 1.728)], width=.009, n=0)
    # The oval lever in the middle of the flap.
    at_, nor = FROM_BACK.shoot(skin, (0, 1.127))[:2]
    parts += [turned([(-.002, .017), (.005, .017), (.012, .012), (.022, .012)], 16, CHROME, at_, nor), box(at_ + nor * .024, (.090, .015, .021), CHROME, .0072, 3)]
    for s in SIDES:
        # Hinges: two above the window, a strap below the joint, a catch at the foot of each door.
        at_, nor = FROM_BACK.shoot(skin, (s * .400, 1.728))[:2]
        parts += [box(at_ + nor * .007, (.052, .010, .062), PAINT, .003, 1), tube([at_ + nor * .013 + Vector((d, 0, .010)) for d in (-.028, .028)], .007, PAINT, 8)]
        z = .948
        at_ = Vector(back(s * .580, z, 0))
        parts += [box(at_ + Vector((-s * .040, -.005, 0)), (.080, .008, .036), PAINT, .002, 1), box(at_ + Vector((s * .038, -.006, 0)), (.044, .010, .062), PAINT, .004, 1),
                  tube([at_ + Vector((s * .006, -.010, d)) for d in (-.022, .022)], .0085, PAINT, 8)]
        for dx in (-.066, -.030):
            for dz in (-.009, .009):
                parts.append(turned([(0, .004), (.0015, .003), (.002, 0)], 6, TRIM, at_ + Vector((s * dx, -.009, dz)), (0, -1, 0)))
        # The catch: a plate on the corner post with a spring barrel, a plate with a hook on the door.
        for outline in ([(.590, .468), (.668, .447), (.716, .443), (.727, .432), (.716, .421), (.590, .404)], [(.500, .440), (.512, .470), (.552, .472), (.571, .462), (.571, .412), (.512, .416)]):
            plate = rounded([(s * x, z_, .003) for x, z_ in outline], .003, 1)
            parts += [patch("plate", skin, FROM_BACK, plate, PAINT, .0045, .03), mould(skin, FROM_BACK, plate, [(-.0012, -.001), (0, .0045), (.0025, .0045)], PAINT, True, .035)]
        y = back(s * .60, .43, 0).y - .014
        parts += [turned([(-.045, 0), (-.045, .012), (.038, .012), (.042, .009), (.042, 0)], 12, PAINT, (s * .622, y, .433), (s, 0, 0)), box((s * .557, y + .002, .434), (.062, .014, .020), PAINT, .003, 1),
                  tube([(s * .556, y + .004, .425), (s * .556, y + .004, .392)], .0035, RIM, 6), turned([(.003, .0045), (.0060, .004), (.0065, 0)], 8, TRIM, back(s * .714, .432, 0), (0, -1, 0))]
    # Two-line plate in its hollow on the left-hand door, a black lamp above it, the maker's name on the other door.
    yp = back(-.283, .574, 0).y + .013
    parts += [box((-.283, yp, .574), (.282, .010, .208), RIM, .003, 1), box((-.283, yp - .003, .574), (.270, .010, .196), TRIM, .003, 1)]
    a, b = PLATE_TEXT.split(" ", 1)
    parts += [letters(t, Vector((-.283, yp - .0088, .574 + dz)), True, w, .074) for t, w, dz in ((a, .205, .047), (b, .238, -.047))]
    lamp = Vector((-.291, back(-.291, .714, 0).y - .006, .714))
    parts += [box(lamp, (.088, .060, .044), TIRE, .010, 2), box(lamp + Vector((0, -.010, -.0215)), (.060, .030, .004), REFLECTOR, .001, 1)]
    parts.append(patch("name", skin, FROM_BACK, rounded(box_of(.086, .319, .680, .728), .004, 2), TIRE, .003, .05))
    parts += plaque(badges.spot(skin, FROM_BACK, (.2025, .704)))
    right = []
    # Upright oval lamps on their mounds, amber over red, with a round reflector below.
    c = (.662, .7135)
    oval = [(c[0] + .0375 * math.cos(t), c[1] + math.copysign(.044, math.sin(t)) + .0375 * math.sin(t)) for t in np.linspace(.0001, math.tau + .0001, 28, False)]
    q = tail_line(oval)
    board = Map(1, (at_x(c[0], c[1], True), c[1]))
    y = back(*c, 0).y
    right.append(ring(oval, [(c[0] + (p[0] - c[0]) * .86, c[1] + (p[1] - c[1]) * .93) for p in oval], TRIM, ((0, y + .020), (0, y - .009), (.3, y - .012), (.8, y - .012), (1, y - .008))))
    for z_a, z_b, m in ((c[1] + .001, c[1] + .078, AMBER), (c[1] - .078, c[1] - .001, TAIL)):
        right.append(oval_lens(c, .0330, .0445, z_a, z_b, y - .010, m))
    h = FROM_BACK.shoot(skin, (.662, .583))
    right += [turned([(-.004, .037), (.010, .036), (.014, .032), (.011, .029)], 20, TRIM, h[0], h[1]), badges.marked(1)(turned)([(.010, .0295), (.014, .022), (.0155, 0)], 20, RED, h[0], h[1])]
    parts += both(right)


def letters(text, center, back, width, height):
    """Lettering drawn out to the size it has on French plates."""
    o = lettering(text, center, back, PLATE, height)
    vs = o.data.vertices
    lo, hi = [Vector([f(v.co[i] for v in vs) for i in range(3)]) for f in (min, max)]
    for v in vs:
        v.co = (center.x + ((v.co.x - lo.x) / (hi.x - lo.x) - .5) * width, v.co.y, center.z + ((v.co.z - lo.z) / (hi.z - lo.z) - .5) * height)
    return o


def oval_lens(c, r, half, z0, z1, y, material):
    """One colour of an upright lamp with round ends, domed and fluted across."""
    rows = []
    zs = np.linspace(z0, z1, 10)
    for i, z in enumerate(zs):
        dz = max(abs(z - c[1]) - half, 0)
        w = math.sqrt(max(r * r - dz * dz, 1e-6))
        e = min(1, (r + half - abs(z - c[1])) / .022)
        rows.append([Vector((c[0] + w * u, y - .013 * (1 - u ** 4) * (1 - (1 - max(e, 0)) ** 2) - (.0002 if i % 2 else 0), z)) for u in np.linspace(-1, 1, 11)])
    o = sheet(rows, material, (0, 1, 0))
    finish(o, 40)
    return o


@badges.marked(2)
def plaque(place):
    """The maker's name on a small black plate: a lozenge, then the letters."""
    rhomb = [(-.098, 0), (-.0865, .0155), (-.075, 0), (-.0865, -.0155)]
    inner = [(-.0865 + (x + .0865) * .55, y * .55) for x, y in rhomb]
    return [badges.plate(place, [rhomb, inner[::-1]], RIM, .003, .0045), badges.word(place.moved(.021, 0), "RENAULT", .0215, RIM, .160, z0=.003, z1=.0045)]


# --- Bumpers and wheels ------------------------------------------------------------------------
BLADE = [(.893, 1.395), (.888, 1.500), (.870, 1.640), (.838, 1.800), (.760, 1.965), (.640, 2.078), (.500, 2.130), (.300, 2.168), (0, 2.186)]
PROFILE = [(.462, .100), (.462, .060), (.452, .016), (.442, .004), (.430, 0), (.412, .003), (.398, .009), (.372, .010), (.360, .003), (.346, 0), (.334, .004), (.322, .018), (.318, .040), (.330, .046)]


def front_bumper(level=None):
    path = plan(BLADE, 3) if not level else plan([BLADE[i] for i in ((0, 3, 4, 5, 7, 8) if level == "far" else (0, 4, 6, 8))], 0)
    prof = PROFILE if not level else [PROFILE[i] for i in ((0, 2, 4, 9, 11) if level == "far" else (0, 3, 10))]
    n = len(path)
    k = lambda p: 1 - smooth(.30, .22, abs(p.x)) if not level else 1

    def shape(p, i, m):
        # Flat in the middle, where the number plate sits.
        return [(z, d * (k(p) if .33 < z < .425 else 1)) for z, d in prof]
    return wrap(path, shape, CHROME)


CORNER_R = [(.897, -1.462), (.904, -1.580), (.890, -1.695), (.835, -1.785), (.735, -1.832), (.566, -1.845)]


def rear_bumper(level=None):
    path = [Vector(p) for p in (smooth_line(CORNER_R, 4) if not level else [CORNER_R[i] for i in ((0, 2, 3, 5) if level == "far" else (0, 2, 5))])]
    prof = PROFILE if not level else [PROFILE[i] for i in (0, 3, 10)]
    inner = [p + (Vector((.55, -1.45)) - p).normalized() * INNER for p in path]
    o = wrap(path, [(.283 + (z - .318) * .89, d * .85) for z, d in prof], CHROME, inner=inner)
    for v in o.data.vertices:   # its front edge leans back towards the foot
        v.co.y -= .030 * (.411 - v.co.z) / .128 * smooth(-1.60, -1.47, v.co.y)
    return o


def bumpers(parts):
    parts.append(front_bumper())
    right = [rear_bumper()]
    # Black overriders, and ribbed pads on the ends that serve as steps.
    y = 2.186 - .235 * .505 ** 2
    prof = [(-.100, .492), (-.060, .508), (-.020, .510), (.014, .498), (.032, .470), (.038, .435), (.038, .350), (.032, .310), (.018, .284), (-.010, .280), (-.040, .286)]
    turn = math.atan(.47 * .505)
    rows = []
    for x in (-.053, -.047, -.026, .026, .047, .053):
        k = 1 - (.10 if abs(x) > .05 else 0)
        rows.append([Vector((.505 + x * math.cos(turn) + (dy * k) * math.sin(turn), y - x * math.sin(turn) + dy * k, .40 + (z - .40) * (1 - (.03 if abs(x) > .05 else 0)))) for dy, z in prof])
    o = sheet(rows, TIRE, (0, -1, 0))
    finish(o, 40)
    right.append(o)
    for r in (rows[0], rows[-1]):
        e = make("cheek", r, [list(range(len(r)))], TIRE)
        if e.data.polygons[0].normal.x * (1 if r is rows[-1] else -1) < 0:
            e.data.flip_normals()
        right.append(e)
    pad = [(.786, 1.735), (.872, 1.735), (.900, 1.560), (.900, 1.400), (.800, 1.400), (.785, 1.520)]
    right.append(prism(rounded(pad, .012, 2), "z", .440, .4545, TIRE))
    for x in np.linspace(.800, .886, 8):
        a, b = (1.725 - max(0, x - .87) * 5, 1.410)
        right.append(box((x, (a + b) / 2, .4555), (.005, a - b, .005), TIRE))
    for p in ((.690, -1.8375, .336), (.8895, -1.665, .340)):
        look = (0, -1, 0) if p[1] < -1.8 else (1, 0, 0)
        right.append(turned([(-.004, .009), (.003, .008), (.005, .004), (.005, 0)], 10, RIM, p, look))
    parts += both(right)
    parts += number_plate(Vector((0, 2.193, .380)), False, TRIM, PLATE, (.455, .094), label=PLATE_TEXT)[:2] + [letters(PLATE_TEXT, Vector((0, 2.1998, .380)), False, .425, .070)]
    parts += [box((0, .12, .300), (1.10, 3.70, .060), TRIM, .020, 1), box((0, 1.90, .380), (1.10, .36, .120), TRIM, .020, 1),
              tube([(-.25, .60, .250), (-.25, -1.50, .245), (-.32, -1.72, .235), (-.32, -1.80, .222)], .020, RIM, 10)]


def wheel():
    """A steel wheel, measured in three quarter photos: one pressing with a tall dome over the hub, three nuts on studs in the hollow
    around it, a rounded ring as far out as the rim's lip, and four narrow gaps where its edge is cut straight."""
    t = .082
    tire = [(.058, .200), (.072, .212), (t, .236), (t, .262), (.075, .288), (.062, .303), (.050, .310), (.036, RADIUS), (.032, .306), (.027, .306), (.024, RADIUS),
            (-.036, .312), (-.060, .304), (-t, .262), (-.075, .214), (-.058, .200)]  # its inner side is hardly ever seen
    # In overlapping pieces, because their open edges keep the wheel round when the game simplifies it.
    dome = [(.105, 0), (.1035, .014), (.098, .028), (.087, .041), (.070, .051), (.054, .0565), (.045, .061), (.038, .070)]
    plate = [(.040, .066), (.0395, .095)]
    disc = [(.040, .091), (.046, .101), (.058, .109), (.064, .117), (.060, .126), (.050, .138), (EDGE_X + .020, .148), (EDGE_X, EDGE_R), (.010, .1610)]
    rim = [(.008, .158), (.010, .166), (.020, .172), (.024, .180), (.036, .186), (.052, .192), (.062, .197), (.063, .202), (.050, .200)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire)], 24)]
    parts += [spin([(x, r, STEEL if i else None) for i, (x, r) in enumerate(q)], 32) for q in (dome, plate, disc)]
    parts.append(spin([(x, r, STEEL if i else None) for i, (x, r) in enumerate(rim)] + [(-.060, .200, TRIM), (-.060, 0, TRIM)], 32))
    for i in range(3):
        _, y, z = polar(0, .0785, (i + .5) * math.tau / 3)
        parts.append(spin([(.071, 0, None), (.070, .0042, STEEL), (.056, .0044, STEEL), (.055, .0095, STEEL), (.0435, .0105, STEEL), (.0425, .0150, TRIM), (.036, .0155, TRIM)], 6, (y, z)))
    for i in range(4):
        rows, half = [], .40
        for k in range(9):
            a = (k / 4 - 1) * half
            r = EDGE_R * math.cos(half) / math.cos(a)  # the disc is cut straight here
            rows.append([Vector(polar(EDGE_X + .0016 + (EDGE_R - q) * .020 / (EDGE_R - .148), q, a + (i + .35) * math.tau / 4)) for q in (r, EDGE_R + .001)])
        parts.append(sheet(rows, TIRE, (-1, 0, 0), "gap"))
    _, y, z = polar(0, .174, 2.35)
    parts.append(spin([(.050, 0, None), (.050, .0035, TRIM), (.018, .0045, TRIM)], 5, (y, z)))  # the valve
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


# --- Inside ------------------------------------------------------------------------------------
def interior(parts):
    x, y, z = SEAT_AT
    # Dashboard: a flat shelf across the nose with one round instrument; the engine's cover between the seats.
    top_ = [(-.66, 1.60), (.66, 1.60), (.64, 1.70), (.40, 1.80), (0, 1.845), (-.40, 1.80), (-.64, 1.70)]
    parts += [prism(top_, "z", 1.195, 1.235, CABIN), box((0, 1.640, 1.150), (1.30, .040, .110), CABIN, .010, 1),
              box((-x, 1.590, 1.215), (.300, .110, .115), TRIM, .025, 3), box((-x, 1.533, 1.215), (.230, .004, .075), INK, .004, 1), turned([(0, .052), (.004, .050), (.005, .044), (.003, 0)], 20, TRIM, (-x, 1.531, 1.215), (0, -1, 0)),
              box((0, 1.260, .800), (.400, .820, .360), CABIN, .060, 3), tube([(.02, 1.62, .80), (.02, 1.49, 1.06)], .008, RIM, 6), turned([(-.02, .015), (0, .020), (.014, .016), (.018, 0)], 12, TRIM, (.02, 1.49, 1.06), (0, -.3, 1))]
    for k in (-x, x):
        parts += [box((k, y - .010, z - .040), (.440, .460, .120), SEAT, .045, 3), box((k, y - .010, z - .175), (.360, .360, .170), TRIM, .010, 1), box((k, y - .235, z + .215), (.430, .110, .440), SEAT, .045, 3, rot=(.17, 0, 0))]
    # The large wheel lies flat on its long column.
    m = Matrix.Translation((-x, y + .330, z + .305)) @ Matrix.Rotation(.80, 4, "X")
    items = [tube([(.212 * math.cos(a), .212 * math.sin(a), 0) for a in np.linspace(0, math.tau, 40, False)], .0125, TRIM, 8, True),
             turned([(-.60, .020), (-.060, .022), (-.050, .036), (.004, .040), (.014, .030), (.016, 0)], 16, TRIM, (0, 0, 0), (0, 0, 1))]
    for a in (math.radians(20), math.radians(160), math.radians(270)):
        items.append(tube([(.03 * math.cos(a), .03 * math.sin(a), -.008), (.205 * math.cos(a), .205 * math.sin(a), 0)], .0085, TRIM, 6))
    for o in items:
        o.data.transform(m)
    parts += items
    parts += looking_glass(1.560, 1.640, (0, 1.735))


def mirrors(parts, skin):
    """Large mirrors on two arms from the front edge of the doors."""
    m, turn = Vector((.915, 1.690, 1.386)), -.30
    line = rounded([(-.072, -.058, .030), (.070, -.090, .034), (.074, .088, .034), (-.070, .062, .030)], .03, 5)
    right = []
    spin_ = Matrix.Translation(m) @ Matrix.Rotation(turn, 4, "Z")
    n = len(line)
    vs = [spin_ @ Vector((p[0] * k, y, p[1] * k)) for k, y in ((.93, -.014), (1, -.010), (1, .004), (.86, .016), (.45, .022)) for p in line]
    fs = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(4) for i in range(n)] + [list(range(n)), list(range(4 * n, 5 * n))]
    right.append(solid(make("mirror", vs, fs, PLASTIC)))
    vs = [spin_ @ Vector((p[0] * .90, -.0150, p[1] * .90)) for p in line]
    right.append(make("glass", vs, [list(range(n))], REFLECTOR))
    if right[-1].data.polygons[0].normal.y > 0:
        right[-1].data.flip_normals()
    hub = spin_ @ Vector((-.010, .030, 0))
    for z0, back_ in ((1.426, .4), (1.325, -.4)):
        h = MAP_R.shoot(skin, (at_y(1.722 - (z0 - 1.284) * .36, z0), z0))
        right += [box(h[0] + h[1] * .005, (.020, .026, .026), RIM, .005, 1), tube(smooth_line([h[0] + h[1] * .006, h[0].lerp(hub, .40) + Vector((0, .012, (z0 - 1.378) * .38)), h[0].lerp(hub, .80) + Vector((0, .010, (z0 - 1.378) * .62)), hub], 3), .0058, RIM, 7)]
    right.append(turned([(-.014, .013), (.004, .012), (.008, .007), (.008, 0)], 12, RIM, hub, (math.sin(-turn), math.cos(turn), 0)))
    parts += both(right)


# --- Light versions ----------------------------------------------------------------------------
def traffic(level):
    far = level == "far"
    parts, hull = light(Shell(), level, None, (ARCH_F, ARCH_B), [GLASS_R], ((FROM_FRONT, SCREEN), (FROM_BACK, BACK_GLASS)), .56)
    roof(parts, level)
    n = 10 if far else 6
    right = [turned([(-.12, .115), (-.02, .099)], n, PAINT, LAMP_AT, (0, 1, 0)), *([turned([(-.02, .099), (.004, .090), (.004, .078)], n, CHROME, LAMP_AT, (0, 1, 0)), turned([(.003, .080), (.010, 0)], n, LAMP, LAMP_AT, (0, 1, 0))] if far else [turned([(-.02, .099), (.004, .088), (.010, 0)], n, LAMP, LAMP_AT, (0, 1, 0))])]
    corner = Frame((.72, 2.1, 0), (1, -.95, 0), (-.95, -1, 0))
    right += [decal(hull, corner, box_of(-.055, .062, .567, .632), AMBER, .006), decal(hull, corner, box_of(-.055, .062, .532, .567), PRESSED, .006)]
    right += [decal(hull, FROM_BACK, box_of(.627, .699, .714, .790), AMBER, .008), decal(hull, FROM_BACK, box_of(.627, .699, .637, .714), TAIL, .008)]
    if far:
        right += [decal(hull, FROM_BACK, box_of(.576, .584, DOOR_Z, 1.72), TRIM, .004)]
        parts += [decal(hull, FROM_BACK, box_of(-.58, .58, FLAP_Z - .004, FLAP_Z + .004), TRIM, .004)]
        parts += [decal(hull, SIDE_L, [(p[0], p[1]) for p in ((.866, .757), (.846, .757), (.846, 1.745), (.866, 1.745))], TRIM, .004)]
        # The swage, the louvres with the emblem between them, the load bay's door, the name.
        ys = (1.62, .90, 0, -.90, -1.50)
        right += [sheet([[on_wall(y, 1.187 + dz, d) for dz, d in ((-.030, .001), (-.008, .021), (.010, .020), (.030, .001))] for y in ys], PAINT, (-1, 0, 0))]
        right += [decal(hull, FROM_FRONT, box_of(.100, .205 + .010 * k, 1.127 - .0174 * k, 1.134 - .0174 * k), TRIM, .004) for k in range(0, 8, 2)]
        parts += [decal(hull, FROM_FRONT, [(0, 1.050), (.034, 1.095), (0, 1.140), (-.034, 1.095)], RIM, .006), decal(hull, FROM_BACK, box_of(.086, .319, .680, .728), TIRE, .004)]
        parts += [decal(hull, SIDE_R, [(y + .007, .345), (y - .007, .345), (y - .007, 1.738), (y + .007, 1.738)], TRIM, .004) for y in (.705, -.055)]
        parts += [decal(hull, SIDE_R, [(.876, .757), (.868, .757), (.868, 1.742), (.876, 1.742)], TRIM, .004)]
    parts += both(right)
    z = SLOTS_Z
    if far:
        for k in range(0, 12, 2):
            w = slot_edge((z[k] + z[k + 1]) / 2)
            parts.append(decal(hull, FROM_FRONT, box_of(-w, w, z[k + 1], z[k]), TRIM, .005))
    else:
        parts.append(decal(hull, FROM_FRONT, box_of(-.390, .390, z[-1] + .01, z[0] - .01), TRIM, .005))
    parts += [front_bumper(level), box((0, 2.192, .378), (.500, .012, .100), TRIM), decal(hull, FROM_BACK, box_of(-.424, -.142, .470, .678), TRIM, .005)]
    parts += both([rear_bumper(level), box((.505, 2.14, .400), (.120, .090, .230), TIRE), box((.930, 1.700, 1.378), (.140, .030, .170), PLASTIC)])
    return parts


def build():
    parts, panes = [], []
    skin, sunk = shell(parts, panes)
    roof(parts)
    roof_lines(parts)
    sides(parts, skin, sunk)
    load_door(parts, skin)
    face(parts, skin)
    tail(parts, skin)
    bumpers(parts)
    interior(parts)
    mirrors(parts, skin)
    return done([p for p in parts if p], panes, wheel())


def least_light(p):
    """The least value of the baked shade at a point: hollows light themselves, which the bake does not know (see Spec)."""
    r = math.hypot(p.y, p.z)
    if 0 < p.x < .11 and r < .1985:  # the disc of the wheel: the bake takes the ground to lie at the height of the axle
        return .60 if .158 < r < .176 and p.x < .032 else .74 if .060 < r < .102 and p.x < .050 else .95
    if p.y < -1.45 and p.z > 1.70 and abs(p.x) > .55:  # beside the visor
        return .8
    if p.x > .60 and -1.80 < p.y < -1.62 and .97 < p.z < 1.11:
        return .5
    if p.y > 1.9 and .52 < p.z < .77 and abs(p.x) < .43:  # the recess of the number plate
        return .62
    if abs(p.x) > .74 and 1.40 < p.y < 1.77 and .42 < p.z < .63:
        return .55
    if p.y < -1.74 and -.53 < p.x < -.07 and .42 < p.z < .76:
        return .5
    return 0


if __name__ == "__main__":
    run(Spec("estafette", AXLE, RADIUS, .164, TRACKS, .200, lambda p: True, lift=.016, far_only=traffic, disc=STEEL, far_glass=False, bright=least_light), build)
