"""French front-wheel-drive panel van of 1981 to 1984, short, with sliding cab doors and one sliding load door on the right. Run as in carkit.py.

Traced from twelve photos of eight vans solved together. What makes the shape: a face that is upright up to the hatch, steps back by two centimetres
there and leans back in one flat slope up to the roof, round lamps in grey plastic panels, flat sides with one sharp fold under the windows, doors that
stand five centimetres proud with wide bevelled edges, two narrow pressed lines all around, and a crowned roof with sixteen ribs.
The skin is drawn as horizontal sections, one half after the other, because the two sides differ. All sizes are the van's own (wheelbase 2.50 m).
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
import carkit
from family import *

AXLE, RADIUS, TRACKS = 1.250, .340, (.790, .860)
AHEAD = .043   # everything below is measured from a point this far ahead of the middle between the axles; `placed` moves it
SEAT_AT = (.470, 1.130, .965)
FLOOR, EAVE, SILL = .80, 2.006, .308
PLATE_TEXT = "5128 HV 38"
GREY = SLATE   # the moulded panels of the face: in four photos .14 to .33 times as bright as white paint beside them

# --- The skin ----------------------------------------------------------------------------------
FRONT, WALL = 2.278, .963
# How far the face leans back over the height: with the step above the hatch, and at the corners, where that step has run out.
RAKE = Curve((.30, .150), (.42, .110), (.50, .075), (.55, .060), (.62, .036), (.70, .013), (.80, .006), (.90, .001), (.98, 0), (1.04, .004), (1.075, .012), (1.095, .024), (1.112, .038), (1.13, .048),
             (1.346, .150), (1.951, .422), (2.02, .453))
SOFT = Curve((.30, .150), (.42, .110), (.50, .075), (.55, .060), (.62, .036), (.70, .013), (.80, .006), (.90, .001), (.98, 0), (1.05, .012), (1.105, .034), (1.16, .062), (1.346, .150), (1.951, .422), (2.02, .453))
STERN = Curve((.30, -2.250), (.60, -2.258), (1.09, -2.268), (1.12, -2.266), (1.306, -2.248), (1.915, -2.186), (2.02, -2.176))
LEAN = ((.30, .030), (.36, .015), (.45, .005), (.62, 0), (1.09, .003), (1.105, .004), (1.21, .024), (1.32, .046), (1.64, .084), (1.94, .120), (2.02, .131))
DOOR_X = Curve((1.03, 1.0135), (1.05, 1.013), (1.5, .985), (1.70, .965), (1.955, .926), (2.10, .900))
LOAD = [(-.788, 0), (-.750, .049), (.277, .049), (.326, 0)]   # how far the load door stands out along the van
DOOR_Z, DOOR_TOP = .550, 1.974


def lean(z):
    return float(np.interp(z, *zip(*LEAN)))


def bow(x):
    a = abs(x)
    return .2 * a * a + .08 * (a / WALL) ** 10


def nose(x, z):
    k = smooth(.86, .905, abs(x))
    return FRONT - RAKE(z) * (1 - k) - SOFT(z) * k - bow(x)


def stern(x, z):
    a = abs(x) / WALL
    return STERN(z) + .015 * x * x + .110 * a ** 12


def side(y, z, right, bare=False):
    """Half width at a point of the side. Doors stand proud of the wall. bare: without them."""
    x = WALL - lean(z)
    front = DOOR_X(y) - lean(z)
    if y > 1.80:
        x = min(x, front)
    if bare:
        return min(x, front)
    if y > 1.0455 and DOOR_Z < z < DOOR_TOP:
        return min(front, x + .010 + (y - 1.046) * .95) if y < 1.2 else front
    if y > 1.0455 and z <= DOOR_Z:
        return x - .040 * smooth(1.93, 1.80, y)
    if right and z < DOOR_TOP:
        x += float(np.interp(y, *zip(*LOAD)))
    return x


ROUND_F, ROUND_R = (.030, .040), (.030, .040)   # where the rounding of a corner begins, on the face and on the side
NOSE_T = [0, .08, .16, .24, .32, .40, .48, .56, .63, .70, .76, .82, .87, .91, .945, .975]
SIDE_T = [1, .898, .872, .70, .48, .24]
SIDE_R_Y = [1.50, 1.38, 1.26, 1.16, 1.094, 1.088, 1.050, 1.046, 1.0445, 1.02, .90, .75, .60, .46, .340, .328, .324, .279, .273, .14, 0, -.14, -.28, -.42, -.56, -.68, -.744, -.751, -.786, -.790, -.802, -.90, -1.05, -1.20, -1.35, -1.50, -1.65, -1.80]
SIDE_L_Y = [1.50, 1.38, 1.26, 1.16, 1.094, 1.088, 1.050, 1.046, 1.0445, 1.02, .90, .75, .60, .45, .30, .15, 0, -.15, -.30, -.435, -.58, -.74, -.90, -1.05, -1.20, -1.35, -1.50, -1.65, -1.80]
TAIL_X = [.905, .875, .8455, .8375, .77, .70, .6545, .6465, .55, .42, .28, .15, .0385, .0305, 0]
SWAGES = ((.902, .013), (.612, .013))


def section(z, right, bare=False, few=None):
    """The outline of one half at the height z, from the middle of the face to the middle of the tail."""
    xf, xr = .92, .95
    for _ in range(14):
        xf, xr = side(min(nose(xf, z), 2.09), z, right, True), side(stern(xr, z), z, right, True)
    yf, yr = nose(xf, z), stern(xr, z)
    (a, b), (c, d) = ROUND_F, ROUND_R

    def turn(p, q, r, ts):
        return [tuple((1 - t) ** 2 * u + 2 * t * (1 - t) * v + t * t * w for u, v, w in zip(p, q, r)) for t in ts]
    n_t, s_t, s_y, t_x, arc = few or (NOSE_T, SIDE_T, (SIDE_R_Y, SIDE_L_Y), TAIL_X, (0, .2, .4, .6, .8))
    s_y = s_y[0 if right else 1] if isinstance(s_y, tuple) else s_y
    out = [((xf - a) * t, nose((xf - a) * t, z)) for t in n_t]
    y1 = yf - b
    out += turn((xf - a, nose(xf - a, z)), (xf, yf), (side(y1, z, right, bare), y1), arc)
    top_y = s_y[0]
    out += [(side(y, z, right, bare), y) for y in [top_y + (y1 - top_y) * t for t in s_t] + list(s_y)]
    ends = [t for t in t_x if t < xr - c - .004]
    y2 = yr + d
    for t in ((.35, .7) if not few else ()):
        y = s_y[-1] + (y2 - s_y[-1]) * t
        out.append((side(y, z, right, bare), y))
    out += turn((side(y2, z, right, bare), y2), (xr, yr), (xr - c, stern(xr - c, z)), arc)
    # Always as many columns: those that fall into the rounding are squeezed beside it.
    first = xr - c
    xs = [min(t, first - .004 * k) for k, t in enumerate(t_x)]
    return out + [(x, stern(x, z)) for x in xs]


def pressed_line(x, y, right):
    """How much of the two pressed lines there is at a point of the plan: they stop short of the edges of every door."""
    if y > 1.046:
        return smooth(1.0885, 1.0945, y) * smooth(1.935, 1.86, y)
    if y < -2.0 and abs(x) < .84:
        return 1 if .0345 < abs(x) < .650 else 0
    if right and -.80 < y < .335:
        return 1 if -.745 < y < .274 else 0
    return 1


ROWS = [SILL, .322, .350, .386, .394, .43, .49, .5495, .5505, .580, .6005, .6033, .6207, .6235, .67, .73, .79, .85, .8905, .8933, .9107, .9135, .96, 1.00, 1.04, 1.068, 1.084, 1.098, 1.105, 1.116, 1.132, 1.155,
        1.21, 1.265, 1.32, 1.40, 1.50, 1.60, 1.70, 1.80, 1.90, 1.9735, 1.9745, EAVE]
DEEP = (.6033, .6207, .8933, .9107)


def ring_at(z, right, bare=False, few=None, sunk=True):
    q = np.array(section(z, right, bare, few))
    if z in DEEP and sunk:
        t = np.gradient(q, axis=0)
        n = np.stack([-t[:, 1], t[:, 0]], 1) / np.maximum(np.hypot(*t.T), 1e-9)[:, None]
        n[np.sum(n * (q - [0, 0]), 1) < 0] *= -1
        for i, (x, y) in enumerate(q):
            q[i] -= n[i] * .0050 * pressed_line(x, y, right)
    return q


def closed(rows, material=PAINT):
    """A body from closed rows of points, one above the other, with a bottom and a lid."""
    n, m = len(rows), len(rows[0])
    verts = [p for r in rows for p in r]
    faces = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)]
    o = make("shell", verts, faces + [list(range(m))[::-1], list(range((n - 1) * m, n * m))], material)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:   # a tool turned inside out cuts nothing, and Blender doesn't say so
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def around(z, inset=0.0, **how):
    """One closed row: the right half, then the left one back to the face."""
    halves = []
    for right in (True, False):
        q = ring_at(z, right, **how)
        if inset:
            t = np.gradient(q, axis=0)
            n = np.stack([-t[:, 1], t[:, 0]], 1) / np.maximum(np.hypot(*t.T), 1e-9)[:, None]
            n[np.sum(n * q, 1) < 0] *= -1
            q = q - n * inset
            q[0, 0] = q[-1, 0] = 0
        halves.append([Vector((max(x, 0) * (1 if right else -1), y, z)) for x, y in q])
    return halves[0] + halves[1][-2:0:-1]


class Shell:
    """Takes the place of a `Coach` for `light`."""

    def hull(self, level=None, sunk=True):
        """sunk: with the two pressed lines around it."""
        if not level:
            rows = [around(z, sunk=sunk) for z in ROWS]
            for row in rows[:3]:   # the face ends higher than the sills
                for p in row:
                    p.z += (.350 - p.z) * .64 * smooth(1.70, 1.90, p.y)
            return closed(rows)
        if level == "far":
            few = ([0, .45, .80, .95], [1], ([1.50, 1.09, 1.047, 1.044, .326, .277, -.750, -.788, -1.80], [1.50, 1.09, 1.047, 1.044, -1.0, -1.80]), [.86, .45, 0], (0, .5))
            rows = [SILL, .5495, .5505, .80, 1.075, 1.12, 1.32, 1.9735, 1.9745, EAVE]
        else:
            few = ([0, .70, .95], [1], ([1.07, 1.044, .30, -.77, -1.80], [1.07, 1.044, -1.80]), [.80, 0], (.5,))
            rows = [SILL, .5495, .5505, 1.075, 1.13, EAVE]
        rows = [around(z, few=few, sunk=False) for z in rows]
        for p in rows[0]:
            p.z += .027 * smooth(1.70, 1.90, p.y)
        return closed(rows)


def room():
    """The space inside, 36 mm behind the bare skin."""
    few = ([0, .3, .55, .75, .90, .97], [1, .6, .3], [1.50, 1.2, 1.0, .6, .2, -.2, -.6, -1.0, -1.4, -1.8], [.84, .6, .35, 0], (0, .33, .66))
    rows = [around(z, .036, bare=True, few=few) for z in (FLOOR, .95, 1.075, 1.12, 1.21, 1.32, 1.50, 1.64, 1.80, 1.94, 1.985)]
    for row, y in zip(rows, (1.88, 1.88, 1.88, 1.90, 2.0)):   # ahead lie lamps and grille
        for p in row:
            p.y = min(p.y, y)
    return closed(rows, CABIN)


# --- Openings ----------------------------------------------------------------------------------
ARCH_F = [(1.735, .30), (1.715, .42), (1.690, .500), (1.640, .5490), (1.30, .5492), (1.046, .5492)] + smooth_line([(1.02, .5540), (.930, .551), (.865, .513), (.815, .440), (.785, .390), (.755, .335), (.742, .29)], 4)
ARCH_B = smooth_line([(-.882, .29), (-.89, .32), (-.92, .41), (-.97, .49), (-1.06, .55), (-1.20, .575), (-1.38, .583), (-1.51, .567), (-1.605, .52), (-1.665, .45), (-1.71, .35), (-1.735, .29)], 3)
DOOR = [(1.0445, .5505), (1.979, .569), (1.986, .676), (1.993, .782), (1.994, .912), (1.991, 1.029), (1.966, 1.146), (1.914, 1.286), (1.858, 1.464), (1.784, 1.663), (1.709, 1.845), (1.663, 1.972)]
GLASS_OUT = [(1.071, 1.316, .070), (1.812, 1.316, .085), (1.655, 1.910, .062), (1.096, 1.923, .062)]


def inset(corners, d, r=None):
    """The same outline, d further in, with its corners as concentric arcs."""
    out, n = [], len(corners)
    for i, c in enumerate(corners):
        p, a, b = Vector(c[:2]), Vector(corners[i - 1][:2]), Vector(corners[(i + 1) % n][:2])
        u, v = (a - p).normalized(), (b - p).normalized()
        k = d / max(abs(u.x * v.y - u.y * v.x), .1)
        q = p + (u + v) * k
        out.append((q.x, q.y, max(c[2] - d, .004)))
    return out


GLASS_X = rounded(inset(GLASS_OUT, .019), .05, 7)
SCREEN_OUT = [(-.854, 1.346, .085), (.854, 1.346, .085), (.787, 1.951, .080), (-.787, 1.951, .080)]
SEAL = .038
SCREEN = resample(rounded(inset(SCREEN_OUT, SEAL / 2), .07, 8), .06)
BACK_GLASS = rounded([(.093, 1.319, .085), (.593, 1.319, .085), (.588, 1.902, .085), (.093, 1.902, .085)], .085, 7)
GRILLE_X, GRILLE_Z = .505, (.628, .917)
LOW_SLOT = rounded(box_of(-.249, .249, .533, .591), .012, 3)
LAMP_AT, LAMP_R = (.664, .776), .089
PANEL = [(.519, .627, .006), (.908, .621, .010), (.913, .911, .010), (.519, .914, .006)]
LAMP_FIELD = [(.541, .648, .036), (.768, .646, .040), (.768, .886, .040), (.541, .888, .036)]
SIGNAL = (.8145, .8790, .6840, .8700, .7640)
FIELDS = {SIDE_L: [([(-.370, 1.326, .060), (1.030, 1.326, .050), (1.030, 1.930, .030), (-.386, 1.930, .035)], [(-.333, 1.358, .045), (.998, 1.358, .035), (.998, 1.900, .022), (-.344, 1.900, .025)]),
                   ([(-1.869, 1.322, .060), (-.505, 1.322, .060), (-.514, 1.938, .035), (-1.864, 1.938, .035)], [(-1.820, 1.356, .045), (-.530, 1.356, .045), (-.539, 1.902, .025), (-1.815, 1.902, .025)])],
          SIDE_R: [([(-1.869, 1.322, .060), (-.806, 1.322, .030), (-.806, 1.938, .030), (-1.864, 1.938, .035)], [(-1.820, 1.356, .045), (-.836, 1.356, .030), (-.836, 1.902, .025), (-1.815, 1.902, .025)]),
                   ([(-.720, 1.317, .055), (.258, 1.317, .055), (.250, 1.926, .030), (-.716, 1.926, .030)], [(-.680, 1.350, .042), (.225, 1.350, .042), (.218, 1.885, .022), (-.677, 1.885, .022)]),
                   ([(.345, 1.325, .010), (1.022, 1.325, .050), (1.016, 1.914, .030), (.345, 1.914, .010)], [(.375, 1.358, .010), (.990, 1.358, .035), (.985, 1.880, .022), (.375, 1.880, .010)])]}
NICHE = rounded([(-1.880, .612, .022), (-1.728, .612, .022), (-1.726, .715, .05), (-1.750, .770, .045), (-1.802, .788, .06), (-1.856, .770, .045), (-1.880, .715, .05)], .03, 4)
PULLS = {1.0: (1.800, 1.924, 1.070, 1.190), .5: (.150, .256, 1.070, 1.192)}
EGG = [(.022, 1.300), (.050, 1.311), (.095, 1.298), (.135, 1.262), (.154, 1.222), (.146, 1.180), (.112, 1.148), (.060, 1.130), (.022, 1.134)]


CORNER, STRAIGHT = (4, 4, 5, 4, 4), 3   # the marks along a rounded corner, which `rounded` makes of five pieces, and along the side after it


def held(tool, frame, line):
    """Makes the version for 16 to 68 m keep the corners of a pressed field: its simplifier may slide a point along an edge, and drew dark slivers out of them.
    It can't touch a point where different marks meet, so the sloping wall is marked piece by piece. The marks go into UV.y, where the game only reads
    1 (emblem) and 2 (lettering). They move no point of the near version."""
    line = [Vector(p[:2]) for p in line]
    pieces = [(a, b - a) for a, b in zip(line, line[1:] + line[:1])]
    marks = (CORNER + (STRAIGHT,)) * (len(line) // 6)

    def mark(face):
        if not .15 < abs(face.normal.dot(frame.d)) < .96:   # floor and lid look along the board, the rim stands upright on it
            return 0
        at_ = face.center - frame.o
        q = Vector((at_.dot(frame.u), at_.dot(frame.v)))
        away = [(a + d * min(max((q - a).dot(d) / d.length_squared, 0), 1) - q).length for a, d in pieces]
        return marks[away.index(min(away))]
    tool.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [mark(p) for p in tool.data.polygons])
    return tool


def fields(skin):
    """The pressed fields where other versions have windows: two shallow steps each."""
    out = []
    for frame, pairs in FIELDS.items():
        for pair in pairs:
            for corners, depth, draft in zip(pair, (.0050, .0105), (.005, .007)):
                line = rounded(corners, .03, 5)
                out.append(held(pocket(skin, frame, line, depth, PAINT, .16, draft=draft, lift=.002), frame, line))
    return out


def hollows(skin):
    """Behind lamps and grille, the handles' recesses and the niche of the filler."""
    ring_ = [(LAMP_AT[0] + .094 * math.cos(a), LAMP_AT[1] + .094 * math.sin(a)) for a in np.linspace(0, math.tau, 24, False)]
    out = [pocket(skin, FROM_FRONT, rounded(box_of(-.507, .507, .6225, .9225), .006, 1), .075, TRIM, .10), pocket(skin, FROM_FRONT, LOW_SLOT, .060, TRIM, .08)]
    for s in SIDES:
        flip = lambda line: [(s * p[0], p[1]) for p in line][::s]
        out += [pocket(skin, FROM_FRONT, flip(rounded(PANEL, .006, 1)), .040, TRIM, .08), pocket(skin, FROM_FRONT, flip(ring_), .140, TRIM, .10)]
    y0, y1, z0, z1 = PULLS[1.0]
    line = rounded([(y0 + .030, z0, .012), (y1, z0, .028), (y1 - .004, z1, .028), (y0 + .030, z1, .012)], .02, 5)
    out += [pocket(skin, f, line, .026, PAINT, .06, draft=.009, lift=.002) for f in (SIDE_R, SIDE_L)]
    y0, y1, z0, z1 = PULLS[.5]
    line = rounded([(y0 + .024, z0, .012), (y1, z0, .024), (y1 - .002, z1, .024), (y0 + .024, z1, .012)], .02, 5)
    out += [pocket(skin, SIDE_R, line, .026, PAINT, .06, draft=.009, lift=.002), pocket(skin, SIDE_R, NICHE, .085, PAINT, .06, draft=.012, lift=.002)]
    out.append(pocket(skin, FROM_BACK, rounded(EGG, .02, 3), .013, PAINT, .06, draft=.012, lift=.002))
    return out


def shell(parts, panes):
    hull = Shell().hull()
    skin = Skin(hull)
    wells = [prism([(y0, .20), (y0, .52), (y0 - .13 * k, .70), (y1 + .13 * k, .70), (y1, .52), (y1, .20)], "x", s * .56, s * out, TRIM)
             for s in SIDES for y0, y1, k, out in ((1.69, .82, 1, .945), (-.93, -1.68, 1, .938))]
    cuts = [pocket(skin, FROM_FRONT, SCREEN, .10, TRIM, .09)]
    cuts += [pocket(skin, FROM_BACK, [(s * p[0], p[1]) for p in BACK_GLASS][::s], .09, TRIM, .09) for s in SIDES]
    cuts += [room()] + hole([(p[0], p[1]) for p in GLASS_X]) + tub(ARCH_F, .56) + tub(ARCH_B, .56) + wells
    # Like `carve`, but the reflections come from a body without the pressed lines: on so small a step they would be smoothed away.
    plain = Shell().hull(sunk=False)
    for o in (hull, plain):
        blacken(o, lambda c, n, z: n.z < -.6 and c.z < .45)
    hull.data.attributes.new("badge", "INT", "FACE")   # for the marks of `held`
    cut(hull, fields(skin) + hollows(skin) + cuts)
    keep_reflections(hull, plain, crisp=True)
    bpy.data.objects.remove(plain)
    parts.append(hull)
    for f, line in ((FROM_FRONT, SCREEN), (FROM_BACK, BACK_GLASS), (FROM_BACK, [(-p[0], p[1]) for p in BACK_GLASS])):
        g, seal = glaze(skin, f, line, SEAL if f is FROM_FRONT else .030, None, .12, crown=.007, rubber=TIRE, even=2)
        panes.append(g)
        parts += seal
    for f in (SIDE_R, SIDE_L):
        g, seal = glaze(skin, f, GLASS_X, .038, None, .12, crown=.004, rubber=TIRE)
        panes.append(g)
        parts += seal
        parts.append(ribbon(skin, f, rounded(inset(GLASS_OUT, .0165), .05, 7), .017, RIM, .0060, True, .035, .0035))   # the bright frame in it
    return skin


# --- The roof ----------------------------------------------------------------------------------
LIP_X, LIP_Z = .870, 2.010
RIBS = (.831, .671, .498, .329, .156, -.015, -.183, -.352, -.522, -.691, -.869, -1.050, -1.232, -1.411, -1.594, -1.774)
CROWN_X = Curve((0, 1), (.15, .975), (.30, .905), (.45, .80), (.60, .635), (.70, .46), (.77, .28), (.81, .14), (.87, 0))
CROWN_R = Curve((0, 0), (.06, .02), (.10, .32), (.20, .53), (.35, .70), (.60, .86), (.95, .98), (1.2, 1))
CROWN_F = Curve((0, 0), (.05, .02), (.12, .10), (.35, .33), (.63, .60), (.83, .79), (1.05, .94), (1.35, 1))


def roof_ends(u):
    """Where the lip of the roof runs behind and in front."""
    a = abs(u)

    def corner(a0, c):
        return c * (1 - math.sqrt(max(0, 1 - max(0, (a - a0) / (1 - a0)) ** 2)))
    x = a * LIP_X
    return -2.215 + .015 * x * x + corner(.80, .110), 1.840 - bow(x * .98) - corner(.93, .045)


def roof_point(u, y, lift=0.0):
    a, x = abs(u), abs(u) * LIP_X
    lo, hi = roof_ends(u)
    front, back, beside = hi - y, y - lo, LIP_X - x
    near = lambda d: smooth(.020, .060, d)
    rim = .060 * near(beside) * near(back) * (.45 + .55 * smooth(.02, .30, front)) * smooth(.004, .075, front)
    z = LIP_Z + .008 * smooth(0, .02, min(beside, back, front)) + rim + .137 * CROWN_X(x) * CROWN_R(max(back, 0)) * CROWN_F(max(front, 0))
    return Vector((math.copysign(x, u), y, z + lift * smooth(.012, .035, beside)))


def under_edge(p):
    """The nearest place on the body for a point of the lip."""
    q, best = Vector((abs(p.x), p.y)), None
    line = under_edge.line
    for a, b in zip(line, line[1:]):
        d = b - a
        t = min(max((q - a).dot(d) / max(d.length_squared, 1e-9), 0), 1)
        c = a + d * t
        if best is None or (c - q).length < (best - q).length:
            best = c
    return Vector((math.copysign(best.x, p.x) * .985, best.y * .992, p.z - .001))


def roof(parts, level=None):
    if level:
        half = (0, .5, .80, .955, 1) if level == "far" else (0, .60, .94, 1)
    else:
        half = (0, .12, .24, .36, .47, .57, .66, .74, .805, .855, .895, .925, .945, .962, .976, .988, 1)
    us = [-a for a in half[:0:-1]] + list(half)
    if level:
        back, ahead_, ys = ((0, .06, .30), (.75, .30, .08, 0), (-1.2, .6)) if level == "far" else ((0, .10), (.45, 0), (-1.3, .8))
        rows = [[roof_point(u, roof_ends(u)[0] + t) for u in us] for t in back] + [[roof_point(u, y) for u in us] for y in ys] + [[roof_point(u, roof_ends(u)[1] - t) for u in us] for t in ahead_]
    else:
        ys = sorted((y + d, h) for y in RIBS for d, h in ((-.0155, 0), (-.0060, .0074), (.0060, .0074), (.0155, 0)))
        y0, y1 = ys[0][0] - .05, ys[-1][0] + .05
        rows = [[roof_point(u, roof_ends(u)[0] + s * (y0 - roof_ends(u)[0])) for u in us] for s in (0, .010, .040, .065, .100, .135, .165, .20, .27, .37, .52, .70, 1)]
        rows += [[roof_point(u, y, h) for u in us] for y, h in ys]
        rows += [[roof_point(u, roof_ends(u)[1] - s * (roof_ends(u)[1] - y1)) for u in us] for s in (1, .86, .73, .61, .50, .40, .31, .23, .165, .115, .078, .050, .030, .014, 0)]
    top = sheet(rows, PAINT, (0, 0, -1))
    finish(top, 30)
    parts.append(top)
    border = rows[0] + [r[-1] for r in rows[1:-1]] + rows[-1][::-1] + [r[0] for r in rows[-2:0:-1]]
    under_edge.line = [Vector(p) for p in section(2.0, False, True)]
    n = len(border)
    lower = [p + Vector((0, 0, -.010)) for p in border]
    inner = [under_edge(p) for p in lower]
    ring_ = [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]
    parts.append(make("edge", border + lower, ring_, PAINT))
    if sum(p.normal.dot(Vector((p.center.x, p.center.y * .4, 0))) * p.area for p in parts[-1].data.polygons) < 0:
        parts[-1].data.flip_normals()
    parts.append(make("under", lower + inner, ring_, PAINT))
    if sum(p.normal.z * p.area for p in parts[-1].data.polygons) > 0:
        parts[-1].data.flip_normals()
    return Skin(top)


def roof_lines(parts, top):
    """Four short slanted grooves on the peak."""
    above = Frame((0, 0, 3), (1, 0, 0), (0, 0, -1), (0, 1, 0))
    for s in SIDES:
        for x0, x1 in ((.150, .115), (.470, .430)):
            parts.append(ribbon(top, above, [(s * x0, 1.440), (s * (x0 + x1) / 2, 1.330), (s * x1, 1.215)], .011, TRIM, .0010, step=.05))


# --- Small helpers -----------------------------------------------------------------------------
def board(point, outline, holes, material, loops=(), step=.05, edge=.02):
    """A pressed or moulded panel over an outline on the drawing board, with openings in it. loops: more lines its facets must follow."""
    rings = [[Vector(p[:2]) for p in resample([p[:2] for p in line], step)] for line in (outline, *holes, *loops)]

    def inside(q, ring_):
        c = False
        for a, b in zip(ring_, ring_[1:] + ring_[:1]):
            if (a.y > q.y) != (b.y > q.y) and q.x < (b.x - a.x) * (q.y - a.y) / (b.y - a.y) + a.x:
                c = not c
        return c
    pts, edges = [], []
    for r in rings:
        n = len(pts)
        pts += r
        edges += [(n + i, n + (i + 1) % len(r)) for i in range(len(r))]
    border = list(pts)
    xs, zs = [p.x for p in rings[0]], [p.y for p in rings[0]]
    nx, nz = max(1, round((max(xs) - min(xs)) / step)), max(1, round((max(zs) - min(zs)) / step))
    for i in range(nx):
        for k in range(nz):
            q = Vector((min(xs) + (max(xs) - min(xs)) * (i + .5) / nx, min(zs) + (max(zs) - min(zs)) * (k + .5) / nz))
            if min((q - p).length for p in border) > step * .45:
                pts.append(q)
    v, _, f, *_ = delaunay_2d_cdt(pts, edges, [], 1, 1e-6)
    keep = []
    for t in f:
        c = sum((Vector(v[i]) for i in t), Vector((0, 0))) / len(t)
        if inside(c, rings[0]) and not any(inside(c, h) for h in rings[1:1 + len(holes)]):
            keep.append(list(t))
    look = Vector(point(*rings[0][0], 0)) - Vector(point(*rings[0][0], .05))
    o = make("board", [point(p.x, p.y, 0) for p in v], keep, material)
    if sum(p.normal.dot(look) * p.area for p in o.data.polygons) > 0:
        o.data.flip_normals()
    finish(o, 35)
    out = [o]
    for k, r in enumerate(rings[:1 + len(holes)]):
        mid = sum(r, Vector((0, 0))) / len(r)
        wall = sheet([[point(p.x, p.y, 0), point(p.x, p.y, -edge)] for p in r + r[:1]], material, look)
        centre = Vector(point(mid.x, mid.y, 0))
        if (sum(p.normal.dot(p.center - centre) * p.area for p in wall.data.polygons) < 0) != (k > 0):
            wall.data.flip_normals()
        finish(wall, 50)
        out.append(wall)
    return out


def lever(line, across, ahead, material=TRIM, n=10):
    """A flat lever with rounded edges: points with their width and thickness."""
    vs = []
    for p, w, h in line:
        for a in np.linspace(0, math.tau, n, False):
            c, k = math.cos(a), math.sin(a)
            vs.append(p + across * (w / 2 * math.copysign(abs(c) ** .6, c)) + ahead * (h / 2 * math.copysign(abs(k) ** .7, k)))
    m = len(line)
    o = solid(make("lever", vs, [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(m - 1) for k in range(n)] + [list(range(n)), list(range((m - 1) * n, m * n))], material))
    finish(o, 50)
    return o


def bolt(at_, look, r, h, material=RIM, n=10):
    return turned([(-.002, r), (h * .6, r), (h, r * .7), (h, 0)], n, material, at_, look)


def letters(text, center, back, width, height, ink=PLATE):
    """Lettering drawn out to the size it has on French plates."""
    o = badges.marked(1)(lettering)(text, center, back, ink, height)
    vs = o.data.vertices
    lo, hi = [Vector([f(v.co[i] for v in vs) for i in range(3)]) for f in (min, max)]
    for v in vs:
        v.co = (center.x + ((v.co.x - lo.x) / (hi.x - lo.x) - .5) * width, v.co.y, center.z + ((v.co.z - lo.z) / (hi.z - lo.z) - .5) * height)
    return o


# --- Sides -------------------------------------------------------------------------------------
def pull_bar(point, y0, z0, z1):
    """The black handle: a broad head above, a bow down to a small foot, a trigger behind it."""
    s = 1 if point(1, 1, .1).x > 0 else -1
    along, out = Vector((0, 1, 0)), Vector((s, 0, 0))
    h = z1 - z0
    bow_ = [(.030, 1.0, .010, .006, .004), (.029, .985, .026, .020, .012), (.026, .93, .030, .024, .018), (.021, .84, .029, .024, .024), (.014, .72, .024, .020, .032), (.010, .55, .019, .017, .037), (.010, .38, .017, .016, .037),
            (.013, .22, .017, .016, .032), (.018, .10, .017, .015, .024), (.026, .035, .017, .014, .013), (.032, .0, .014, .010, .003)]
    out_ = [lever([(point(y0 + dy, z0 + h * t, d), w, k) for dy, t, w, k, d in bow_], along, out)]
    pull_ = [(.034, .80, .012, .008, .010), (.032, .66, .011, .008, .014), (.036, .50, .010, .007, .013), (.042, .36, .009, .006, .008), (.043, .33, .004, .004, .007)]
    out_.append(lever([(point(y0 + dy, z0 + h * t, d), w, k) for dy, t, w, k, d in pull_], along, out, n=8))
    return out_


def rail(s, y0, y1, z0):
    """A guide of the sliding doors under the gutter: a painted channel with a dark slot, and a plastic cap on its rear end."""
    x = lambda z, d: s * (WALL - lean(z) + d)
    out = []
    grid = lambda prof, m, look: sheet([[Vector((x(z, d), y, z)) for d, z in prof] for y in (y0, (y0 + y1) / 2, y1)], m, look)
    zm = z0 + (2.000 - z0) * .56
    out.append(grid([(.0470, zm), (.030, zm - .001), (.026, z0 + .010), (.046, z0 + .009)], TIRE, (-s, 0, 0)))
    fine = badges.marked(2)(grid)
    out.append(fine([(.040, 2.0015), (.0490, 1.996), (.0500, zm + .001), (.0470, zm)], PAINT, (-s, 0, 0)))
    low = fine([(.046, z0 + .009), (.050, z0 + .012), (.053, z0 + .008), (.051, z0), (-.002, z0 - .002)], PAINT, (-s, 0, .4))
    out.append(low)
    for o in out[1:]:
        finish(o, 50)
    for y in (y0, y1):
        mine = y == y0
        out.append(box((x(z0 + .025, .026 if not mine else .029), y, (z0 + 2.001) / 2), (.054 if not mine else .062, .004 if not mine else .026, 2.001 - z0 + (.006 if mine else 0)), TIRE if not mine else PLASTIC, .001 if not mine else .006, 1))
    return out


def upright(*line):
    """An upright joint through (across, height) points, bent wherever the skin is: a straight piece would dive under it."""
    us, zs = zip(*sorted(line, key=lambda p: p[1]))
    levels = [zs[0]] + [z for z in ROWS if zs[0] + .004 < z < zs[-1] - .004] + [zs[-1]]
    return [(float(np.interp(z, zs, us)), z) for z in levels]


def weld(skin, frame, line):
    """The faint ridge of a joint that was filled and painted over: a dark line would look dashed from a few metres."""
    return sweep(skin, frame, line, [(-.0055, -.0006), (-.0010, .0013), (.0010, .0013), (.0055, -.0006)], PAINT, False, .10)


def sides(parts, skin):
    for frame, s in ((SIDE_R, 1), (SIDE_L, -1)):
        wall = on(skin, frame)
        out = Vector((s, 0, 0))
        # Cab door: the open gap ahead of it, the black seal behind its bevelled edge.
        parts.append(ribbon(skin, frame, resample(DOOR[1:], .05, False), .0085, TIRE, .0014, step=.05))
        parts.append(ribbon(skin, frame, upright((1.0365, .556), (1.0365, 1.990)), .017, TIRE, .0016, step=.07))
        for y, z in ((1.090, 1.950), (1.112, 1.934), (1.668, 1.950), (1.644, 1.936)):
            at_, nor = frame.shoot(skin, (y, z))[:2]
            parts.append(bolt(at_, nor, .0078, .010))
        # Joints of the wall: the sill, the post behind, on the left another in the middle.
        spans = [(-.900, .735)] if s < 0 else [(-.895, -.800), (.340, .735)]
        for a, b in spans + [(-1.745, -2.06)]:
            parts.append(weld(skin, frame, [(a, .3865), (b, .3865)]))
        post = [(-1.919, .312), (-1.910, .70), (-1.904, 1.105), (-1.896, 2.0)]
        parts.append(weld(skin, frame, upright(*post)))
        if s < 0:
            parts.append(weld(skin, frame, upright((-.435, .312), (-.435, 1.105), (-.433, 2.0))))
        else:
            for y, w_ in ((-.796, .017), (.333, .014)):
                parts.append(ribbon(skin, frame, upright((y, .313), (y, 1.990)), w_, TIRE, .0016, step=.10))
            for y, z in ((-.728, 1.956), (-.704, 1.938), (.250, 1.956), (.228, 1.938)):
                at_, nor = frame.shoot(skin, (y, z))[:2]
                parts.append(bolt(at_, nor, .0078, .010))
        parts += rail(s, .276, 1.022, 1.946) if s < 0 else rail(s, -1.770, -.802, 1.950) + rail(s, .345, 1.022, 1.950)
        parts += pull_bar(wall, PULLS[1.0][0] + .024, 1.060, 1.249)
        if s > 0:
            parts += pull_bar(wall, PULLS[.5][0] + .004, 1.058, 1.250)
        # The edge of the sliding pane across the window.
        a, b = [frame.shoot(skin, p)[0] for p in ((1.452, 1.352), (1.344, 1.886))]
        way, inwards = (b - a).normalized(), out * -.006
        for w_, d, m in ((.0135, .0005, TRIM), (.0075, .0022, RIM)):
            parts.append(sheet([[p + inwards + way.cross(out) * c + out * h for c, h in ((-w_, -.008), (-w_, d), (w_, d), (w_, -.008))] for p in (a, b)], m, -out))
        for arch in ([p for p in ARCH_F if p[0] < 1.03], ARCH_B):
            parts.append(lip(skin, arch, frame, rise=.0045, width=.021, step=.05))
    # The filler in its niche, on the right behind the wheel.
    at_ = Vector((WALL - .060, -1.812, .676))
    look = Vector((.80, .22, .42)).normalized()
    parts += [turned([(-.050, .025), (.004, .025), (.005, .034), (.024, .035), (.028, .031), (.028, .024)], 18, TRIM, at_, look),
              turned([(.028, .024), (.0300, .0225), (.0300, .0185), (.0275, .017), (.0275, .013), (.0305, .0115), (.0305, 0)], 18, RIM, at_, look)]
    parts.append(ribbon(skin, SIDE_R, NICHE, .0036, TRIM, .0012, True, .04))


# --- Face --------------------------------------------------------------------------------------
def headlight(at_, r, look):
    """A round lamp: the pressed lower half as a smooth field up to a flat gable, clear glass above, through which one sees the bowl and its bulb."""
    side_ = look.cross(Vector((0, 0, 1))).normalized()
    up = side_.cross(look)
    dome = lambda u, v, d=0.0: at_ + side_ * (u * r) + up * (v * r) + look * (.017 * (1 - u * u - v * v) + d)
    top_ = lambda u: -.16 - .28 * abs(u)
    grid = []
    for u in np.linspace(-.94, .94, 16):
        low = -math.sqrt(.965 ** 2 - u * u)
        grid.append([dome(u, low + (max(top_(u), low + .01) - low) * t) for t in (0, .5, 1)])
    out = [sheet(grid, LAMP, look)]
    finish(out[0], 60)
    turn_ = np.linspace(0, math.tau, 33)
    out.append(badges.marked(1)(sheet)([[dome(k * math.cos(a), k * math.sin(a), d) for k, d in ((1, -.001), (.980, .0004), (.965, 0), (.955, -.004))] for a in turn_], PRESSED, -look))
    finish(out[-1], 40)
    out.append(turned([(-.0040 - .055 * (1 - k * k), .965 * r * k) for k in (1, .94, .82, .65, .45, .25, .12)], 32, LAMP, at_, look))
    finish(out[-1], 80)
    out.append(turned([(-.059, .0125), (-.034, .0120), (-.028, .0085), (-.026, 0)], 14, LAMP, at_, look))
    return out


def lens_block(point, x0, x1, z0, z1, material, height, open_below=False, open_above=False, ribs=16, round_=.010, corner=.013):
    """One colour of a lamp that stands off the body: a flat front with fine upright flutes and round edges. Two of them meet at an open side."""
    us = np.linspace(0, 1, ribs + 1)
    prof = [(0, -.004), (.0004, height * .62), (round_ * .35, height * .90), (round_, height)]   # from the edge inwards
    xs = [x0 + a for a, _ in prof] + [x0 + round_ + (x1 - x0 - 2 * round_) * u for u in us[1:-1]] + [x1 - a for a, _ in prof[::-1]]
    hs = [h for _, h in prof] + [height + (.00010 if i % 2 else -.00010) for i in range(len(us) - 2)] + [h for _, h in prof[::-1]]
    low = [(z0, None)] if open_below else [(z0 + a, h) for a, h in prof]
    high = [(z1, None)] if open_above else [(z1 - a, h) for a, h in prof[::-1]]
    rows = low + ([((z0 + z1) / 2, None)] if len(low) + len(high) < 6 else []) + high
    def soft_(x, z):
        c = (x0 + corner if x < (x0 + x1) / 2 else x1 - corner, z0 + corner if z < (z0 + z1) / 2 else z1 - corner)
        if (open_below and c[1] < (z0 + z1) / 2) or (open_above and c[1] > (z0 + z1) / 2):
            return x, z
        v = Vector((x - c[0], z - c[1]))
        if v.x * (c[0] - (x0 + x1) / 2) <= 0 or v.y * (c[1] - (z0 + z1) / 2) <= 0:
            return x, z
        v = v.normalized() * max(abs(v.x), abs(v.y))
        return c[0] + v.x, c[1] + v.y
    grid = [[point(*soft_(x, z), min(hx, h) if h is not None else hx) for z, h in rows] for x, hx in zip(xs, hs)]
    look = Vector(point(x0, z0, 0)) - Vector(point(x0, z0, .05))
    pale = material == PRESSED
    out = [badges.marked(1 if pale else 0)(sheet)(grid, material, look)]
    finish(out[0], 34)
    if pale:
        m = out[0].data
        m.normals_split_custom_set([(Vector(n.vector) + Vector((0, 0, .55))).normalized() for n in m.corner_normals])
    return out


def face(parts, skin):
    ahead = on(skin, FROM_FRONT)
    # The hatch above the grille. Its side joints run on down between grille and lamps to the bumper.
    top_ = rounded([(-.511, 1.02), (-.511, 1.1135, .022), (.511, 1.1135, .022), (.511, 1.02)], .001, 5)[6:-6]
    parts.append(ribbon(skin, FROM_FRONT, [(-x, z) for x, z in upright((.511, .925), (.511, 1.088))] + top_ + upright((.511, .925), (.511, 1.088))[::-1], .0068, TRIM, .0014, step=.05))
    for s in SIDES:
        parts.append(ribbon(skin, FROM_FRONT, upright((s * .5135, .622), (s * .5140, .528)), .0050, TRIM, .0014, step=.05))
        parts.append(ribbon(skin, FROM_FRONT, [(s * .515, .9265), (s * .72, .9290), (s * .900, .9275)], .0034, TRIM, .0010, step=.06))
        h = FROM_FRONT.shoot(skin, (s * .482, .963))
        parts.append(bolt(h[0], h[1], .0062, .0025, TRIM, 8))
        # A round dimple below the lamps, two pale tabs over the bumper.
        parts.append(mould_ring(ahead, (s * .758, .568), .021))
        parts.append(box(ahead(s * .275, .521, .004), (.048, .010, .011), PAINT, .004, 1))
    # The grille: one grey moulding with three long slots, the radiator far behind it.
    outline = rounded(box_of(-.5050, .5050, .6250, .9195), .008, 2)
    slots = [rounded(box_of(-.475, .475, b, a), .009, 3) for a, b in SLOTS]

    def grille(x, z, d):
        t = min(z - .6250, .9195 - z, .505 - abs(x))
        return ahead(x, z, .0045 - .0045 * (1 - smooth(-.001, .008, t)) + d)
    parts += board(grille, outline, slots, GREY, step=.10, edge=.026)
    parts.append(patch("dark", skin, FROM_FRONT, box_of(-.503, .503, .628, .918), TRIM, -.060, .10))
    for x in (-.300, -.255, .235, .290):
        parts.append(sheet([[ahead(x + d, z, -.045) for d in (-.004, .004)] for z in (.632, .775, .915)], PLASTIC, (0, -1, 0)))
    parts.append(patch("dark", skin, FROM_FRONT, box_of(-.247, .247, .535, .589), TRIM, -.045, .10))
    parts.append(ribbon(skin, FROM_FRONT, LOW_SLOT, .009, PAINT, .0016, True, .05, .0022))
    parts += badges.lion_81(badges.Place(ahead(-.004, .7855, .0050), (0, 1, .02)), .173)
    # Lamp panels: grey mouldings with a shallow field around the round lamp.
    right = []
    small = [(x + (-.012 if x > .65 else .012), z + (-.012 if z > .75 else .012), r - .010) for x, z, r in LAMP_FIELD]

    def depth_at(x, z):
        """How deep a point lies in the field: 1 on its floor."""
        (x0, z0), (x1, z1) = (.541, .647), (.768, .887)
        r = .036
        qx, qz = abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + r, abs(z - (z0 + z1) / 2) - (z1 - z0) / 2 + r
        d = r - math.hypot(max(qx, 0), max(qz, 0)) - min(max(qx, qz), 0)
        return smooth(-.001, .013, d)

    def panel(x, z, d):
        t = min(z - .627, .913 - z, x - .519, .911 - x)
        return ahead(x, z, .0040 - .0040 * (1 - smooth(-.001, .010, t)) - (.016 - .008 * smooth(.62, .77, x)) * depth_at(x, z) + d)
    ring_ = [(LAMP_AT[0] + .0915 * math.cos(a), LAMP_AT[1] + .0915 * math.sin(a)) for a in np.linspace(0, math.tau, 32, False)]
    right += board(panel, rounded(PANEL, .006, 3), [ring_], GREY, loops=[rounded(LAMP_FIELD, .036, 5), rounded(small, .026, 5)], step=.032, edge=.020)
    look = Vector((.07, 1, 0)).normalized()
    at_ = panel(LAMP_AT[0], LAMP_AT[1], .0) + look * .004
    right.append(turned([(-.032, .0905), (.0015, .0902), (.0040, .0885), (.0035, .0862), (-.006, .0852)], 36, RIM, at_, look))
    right += headlight(at_, LAMP_R - .0030, look)
    right.append(turned([(-.100, .092), (-.031, .0905)], 36, TRIM, at_, look))
    # The indicator stands upright beside it, orange above and clear below.
    x0, x1, z0, z1, zm = SIGNAL
    face_ = lambda x, z, d: panel((x0 + x1) / 2, z, d) + (ahead(x, z, 0) - ahead((x0 + x1) / 2, z, 0)) * 1.0
    right += lens_block(face_, x0, x1, zm, z1, AMBER, .024, open_below=True) + lens_block(face_, x0, x1, z0, zm, PRESSED, .024, open_above=True)
    right.append(badges.marked(1)(sheet)([[face_(x, z, .012) for z in (z0 + .010, zm - .002)] for x in np.linspace(x0 + .010, x1 - .010, 5)], RIM, (0, -1, 0)))
    right.append(mould_frame(face_, x0, x1, z0, z1))
    for z in (.8945, .6460):
        right.append(bolt(face_(.838, z, .0), (.35, 1, 0), .0050, .0020, TRIM, 8))
    parts += both(right)
    wipers(parts, skin)


SLOTS = ((.886, .839), (.800, .753), (.714, .667))


def mould_frame(point, x0, x1, z0, z1):
    """The black joint around an indicator."""
    line = rounded(box_of(x0 - .001, x1 + .001, z0 - .001, z1 + .001), .009, 3)
    mid = Vector(((x0 + x1) / 2, (z0 + z1) / 2))
    rows = [[point(*(p + (p - mid).normalized() * w_), d) for w_, d in ((-.002, .0030), (.0022, .0026), (.0030, -.001))] for p in line + line[:1]]
    return sheet(rows, TRIM, (0, -1, 0))


def mould_ring(point, c, r):
    """A round dimple in the sheet, seen by its rim."""
    rows = [[point(c[0] + (r + d) * math.cos(a), c[1] + (r + d) * math.sin(a), h) for d, h in ((-.007, .0004), (-.003, .0022), (.0005, .0022), (.005, -.0004))] for a in np.linspace(0, math.tau, 21)]
    o = sheet(rows, PAINT, (0, -1, 0))
    finish(o, 60)
    return o


WIPERS = (((.192, 1.299), (.375, 1.381), (.790, 1.392)), ((-.606, 1.295), (-.370, 1.376), (.030, 1.388)))


def wipers(parts, skin):
    ahead = on(skin, FROM_FRONT)
    # Both rest towards the right-hand side of the van.
    for foot, a, b in WIPERS:
        hub, nor = FROM_FRONT.shoot(skin, foot)[:2]
        k = .42
        mid = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        parts += [turned([(-.004, .019), (.004, .019), (.006, .0125), (.020, .012), (.026, .008), (.026, 0)], 16, TRIM, hub, nor)]
        near = ahead(foot[0] * .72 + mid[0] * .28, foot[1] * .72 + mid[1] * .28, .026)
        parts += [lever([(hub + nor * .020, .017, .012), (hub.lerp(near, .5) + nor * .014, .016, .012), (near, .012, .009)], Vector((0, 0, 1)), nor), tube([near, ahead(foot[0] * .3 + mid[0] * .7, foot[1] * .3 + mid[1] * .7, .026), ahead(*mid, .020)], .0036, TRIM, 6)]
        blade = [ahead(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, .009) for t in np.linspace(0, 1, 11)]
        parts += [tube(blade, .0046, TIRE, 6), tube([p + nor * d for p, d in zip(blade[1:-1], (.004, .008, .011, .013, .014, .013, .011, .008, .004))], .0034, TRIM, 5)]
    h = FROM_FRONT.shoot(skin, (-.170, 1.298))
    parts.append(turned([(-.002, .0095), (.004, .009), (.010, .006), (.011, 0)], 10, TRIM, h[0], h[1]))


# --- Tail --------------------------------------------------------------------------------------
def tail_lamp(point):
    """An upright lamp in one piece, from the top red, orange, white and red, with a square reflector low on its outer side."""
    x0, x1, z0, z1 = .700, .827, .613, .898
    levels = [z1, z1 - .25 * (z1 - z0), z1 - .43 * (z1 - z0), z1 - .62 * (z1 - z0), z0]
    out = []
    for k, m in enumerate((TAIL, AMBER, PRESSED, TAIL)):
        out += lens_block(point, x0, x1, levels[k + 1] + (.0005 if k < 3 else 0), levels[k] - (.0005 if k else 0), m, .034, open_below=k < 3, open_above=k > 0, ribs=22, round_=.013)
    out.append(badges.marked(1)(sheet)([[point(x, z, .016) for z in (levels[3] + .001, levels[2] - .001)] for x in np.linspace(x0 + .012, x1 - .012, 5)], RIM, (0, 1, 0)))
    q = box_of(.748, .815, .624, .660)
    out.append(sheet([[point(x, z, .0352) for z in (.624, .660)] for x in (.748, .770, .793, .815)], RED, (0, 1, 0)))
    out.append(sheet([[point(x + dx, z + dz, d) for dx, dz, d in ((0, 0, .0352), (gx * .0018, gz * .0018, .0325))] for x, z, gx, gz in [(*p, 1 if p[0] > .78 else -1, 1 if p[1] > .64 else -1) for p in q + q[:1]]], RED, (0, 1, 0)))
    # Its flat foot on the body.
    line = rounded(box_of(x0 - .004, x1 + .004, z0 - .004, z1 + .004), .012, 3)
    mid = Vector(((x0 + x1) / 2, (z0 + z1) / 2))
    out.append(sheet([[point(*(p + (mid - p).normalized() * w_), d) for w_, d in ((0, -.004), (.0, .0045), (.006, .0055))] for p in line + line[:1]], TRIM, (0, 1, 0)))
    return out


def tail(parts, skin):
    back = on(skin, FROM_BACK)
    side_ = [(.690, .310), (.690, .70), (.689, 1.105), (.687, 1.50), (.684, 1.981)]
    for s in SIDES:
        parts.append(ribbon(skin, FROM_BACK, upright(*[(s * x, z) for x, z in side_]), .0085, TIRE, .0014, step=.12))
    parts.append(ribbon(skin, FROM_BACK, upright((0, .310), (0, 1.981)), .0085, TIRE, .0014, step=.12))
    parts.append(ribbon(skin, FROM_BACK, [(-.688, 1.981), (.688, 1.981)], .0085, TIRE, .0014, step=.10))
    parts.append(ribbon(skin, FROM_BACK, [(-.688, .322), (.688, .322)], .0070, TIRE, .0014, step=.10))
    # Hinges: a strap on the door, a barrel, a plate on the post; above in the paint, below around the bumper's end.
    for s in SIDES:
        for z, wide in ((1.566, .052), (.467, .054)):
            at_, nor = FROM_BACK.shoot(skin, (s * .690, z))[:2]
            for dx, w_ in ((-.026, .044), (.036, .058)):
                p = FROM_BACK.shoot(skin, (s * (.690 + dx), z))
                parts.append(box(p[0] + p[1] * .004, (w_, .009, wide), PAINT, .0025, 1, rot=(-math.atan2(p[1].z, -p[1].y), 0, 0)))
            up = Vector((0, 0, 1)) - nor * nor.z
            parts.append(tube([at_ + nor * .011 + up * d for d in (-wide * .52, wide * .52)], .0078, PAINT, 8))
            for dx in (.030, .048):
                p = FROM_BACK.shoot(skin, (s * (.690 + dx), z))
                parts.append(bolt(p[0] + p[1] * .008, p[1], .0050, .0020, TRIM, 6))
    # The lever on the right-hand door, in its round recess.
    nor = Vector((0, -1, .06)).normalized()
    knob = back(.094, 1.268, .0)
    across = Vector((1, 0, 0))
    parts += [turned([(-.014, .019), (.012, .0185), (.016, .015), (.017, 0)], 16, TRIM, knob, nor),
              lever([(back(.078, z, .017), w_, h) for z, w_, h in ((1.2895, .030, .010), (1.285, .040, .022), (1.254, .042, .024), (1.2475, .034, .012))], across, nor),
              lever([(back(.062 + dx, z, d), w_, h) for dx, z, w_, h, d in ((.004, 1.288, .012, .008, .026), (.0, 1.281, .024, .016, .031), (-.001, 1.255, .027, .018, .036), (-.001, 1.225, .025, .016, .037), (.001, 1.195, .023, .014, .034), (.004, 1.170, .021, .013, .029), (.008, 1.153, .019, .012, .023), (.010, 1.146, .010, .007, .020))], across, nor),
              turned([(0, .0052), (.0030, .0050), (.0032, 0)], 10, RIM, back(.061, 1.268, .0435), nor)]
    # Number plate, its lamp, the names.
    x, z = -.343, .786
    y = back(x, z, 0).y - .006
    parts += [box((x, y, z), (.280, .010, .206), RIM, .003, 1), box((x, y - .003, z), (.268, .010, .194), TRIM, .003, 1)]
    a, b = PLATE_TEXT.split(" ", 1)
    parts += [letters(t, Vector((x, y - .0088, z + dz)), True, w_, .073) for t, w_, dz in ((a, .205, .046), (b, .232, -.046))]
    lamp = [(-.050, .000), (-.042, .030), (-.020, .038), (.020, .038), (.042, .030), (.050, .000)]
    rows = [[back(-.340 + u * k, .905 + v * (k if d > .02 else 1), d) for u, v in lamp] for k, d in ((1, -.002), (1, .030), (.94, .042), (.78, .047))]
    hood = sheet(rows, TIRE, (0, 0, -1))
    parts += [hood, make("lid", rows[-1], [list(range(6))], TIRE), make("below", [back(-.340 + u, .905, d) for u, d in ((-.050, 0), (.050, 0), (.050, .030), (.040, .046), (-.040, .046), (-.050, .030))], [list(range(6))], REFLECTOR)]
    for o, way in ((parts[-2], (0, -1, 0)), (parts[-1], (0, 0, -1))):
        if o.data.polygons[0].normal.dot(Vector(way)) < 0:
            o.data.flip_normals()
    finish(hood, 40)
    parts += badges.peugeot_81(badges.spot(skin, FROM_BACK, (-.4315, 1.0305)), .362) + badges.j9(badges.spot(skin, FROM_BACK, (.4880, 1.031)), .162)
    parts += both(tail_lamp(back))


# --- Bumpers and what lies below ---------------------------------------------------------------
FACE = [(0, 2.312), (.2, 2.307), (.4, 2.289), (.6, 2.260), (.75, 2.232), (.85, 2.203), (.925, 2.152), (.978, 2.062), (.998, 1.935)]
PROFILE = [(.548, .100), (.538, .060), (.5190, .014), (.5145, .005), (.506, .001), (.470, 0), (.425, .001), (.390, .003), (.374, .009), (.366, .020), (.364, .060), (.375, .100)]
REAR = [(.690, -2.322), (.800, -2.318), (.880, -2.298), (.942, -2.255), (.982, -2.190), (.999, -2.115), (.998, -2.035)]


def inward(path, middle):
    """The second path of a bumper, for its deep corners."""
    return [Vector(p) + (Vector(middle) - Vector(p)).normalized() * INNER for p in path]


def bumpers(parts):
    front = [Vector(p) for p in smooth_line([(-.2, 2.307)] + FACE, 4)]
    # The middle and the two corners, with a narrow joint between them.
    centre = [p for p in front if 0 <= p.x < .800] + [Vector((.8015, 2.2183))]
    centre = [Vector((-p.x, p.y)) for p in centre[:0:-1]] + centre

    def inner(path):
        out = []
        for i, p in enumerate(path):
            t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            out.append(p + Vector((t.y, -t.x)) * .095)
        return out
    parts.append(wrap(centre, PROFILE, TRIM, inner=[Vector((p.x * .965, p.y - .100)) for p in centre]))
    corner = [Vector((.8060, 2.2170))] + [p for p in front if p.x > .812]
    right = [wrap(corner, [(z, d - .0012) for z, d in PROFILE], TRIM, inner=inner(corner))]
    h = Vector((.836, 2.2095, .476))
    right.append(bolt(h, (.30, 1, 0), .0095, .0030, TRIM, 12))
    # The step ahead of the wheel: a tread between the corner piece and an upright wing.
    x_ = lambda y: .998 - .010 * (1.935 - y) / .42
    outline = rounded([(1.940, .358, .004), (1.725, .345, .06), (1.625, .338, .020), (1.578, .372, .030), (1.508, .528, .008), (1.520, .546, .008), (1.585, .550, .012), (1.612, .478, .03), (1.640, .402, .022), (1.905, .402, .020), (1.937, .500, .010), (1.940, .520, .003)], .02, 3)
    n = len(outline)
    shell_ = [[Vector((x_(p[0]) - d, p[0], p[1])) for p in outline] for d in (0, .004)]
    front_ = make("step", shell_[0], [list(range(n))], TRIM)
    bm = bmesh.new()
    bm.from_mesh(front_.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(front_.data)
    bm.free()
    if sum(p.normal.x * p.area for p in front_.data.polygons) < 0:
        front_.data.flip_normals()
    rim_ = sheet([[Vector((x_(p[0]) - d, p[0], p[1])) for d in (0, .080)] for p in outline + outline[:1]], TRIM, (0, 0, 1))
    mid = Vector((.95, 1.70, .44))
    solid_normals(rim_)
    if sum(p.normal.dot(Vector((0, p.center.y - 1.72, p.center.z - .37))) * p.area for p in rim_.data.polygons if p.center.z < .37) < 0:
        rim_.data.flip_normals()
    right += [front_, rim_]
    # Tread with its rows of knobs, the back and the ends of the hollow.
    right.append(sheet([[Vector((x, y, .400)) for x in (.755, .86, .925)] for y in (1.625, 1.78, 1.932)], TRIM, (0, 0, -1)))
    for i, x in enumerate(np.linspace(.800, .952, 9)):
        right.append(box((x, 1.775, .4025), (.0075, .245 - .008 * (i % 2), .005), TRIM, .002, 1))
    right.append(sheet([[Vector((x, y, z)) for z in (.396, .600)] for x, y in ((.930, 1.6385), (.775, 1.6385), (.757, 1.660), (.757, 1.905), (.775, 1.9300), (.930, 1.9360))], TRIM, (-1, 0, 0)))
    right[-1].data.materials[0] = mat(TRIM)
    # Rear corners.
    path = [Vector(p) for p in smooth_line(REAR, 4)]
    prof = [(.531, .100), (.525, .050), (.5160, .012), (.5110, .003), (.495, 0), (.440, 0), (.384, .001), (.366, .006), (.3575, .016), (.356, .060), (.364, .100)]
    o = wrap(path, prof, TRIM, inner=[p + (Vector((.60, -1.90)) - p).normalized() * INNER for p in path])
    for v in o.data.vertices:   # its front end leans back towards the foot
        v.co.y -= .050 * (.516 - v.co.z) / .160 * smooth(-2.12, -2.03, v.co.y)
    right += [o, bolt(Vector((.818, -2.3165, .449)), (.03, -1, 0), .0100, .0024, TIRE, 12)]
    parts += both(right)
    # Front plate, in the middle of the bumper.
    parts += [box((0, 2.3165, .4520), (.462, .008, .092), RIM, .003, 1), box((0, 2.3185, .4520), (.454, .008, .084), TRIM, .003, 1), letters(PLATE_TEXT, Vector((0, 2.3234, .4520)), False, .415, .060)]
    # Below: a dark floor, the axle, tank, silencer and its pipe on the left.
    parts += [box((0, -.10, .300), (1.50, 3.90, .040), TRIM, .010, 1), box((0, 1.90, .366), (1.30, .40, .070), TRIM, .010, 1), box((0, -1.294, .300), (1.40, .090, .080), TRIM, .020, 1), box((.45, -.55, .245), (.50, .72, .130), TRIM, .030, 2),
              turned([(-.225, 0), (-.225, .040), (-.215, .056), (.215, .056), (.225, .040), (.225, 0)], 16, RIM, (-.74, -.080, .212), (0, 1, 0)), turned([(-.040, .058), (.040, .058)], 16, RIM, (-.74, -.350, .210), (0, 1, 0)),
              tube([(-.60, .62, .250), (-.70, .30, .220), (-.74, .14, .212)], .022, RIM, 8), tube([(-.74, -.30, .210), (-.74, -.60, .196), (-.745, -.86, .168)], .022, RIM, 10), turned([(0, .0205), (.003, .0195), (.060, .0190), (.061, 0)][::-1], 10, TIRE, (-.745, -.861, .168), (0, 1, .1))]
    for s in SIDES:   # flaps behind the wheels
        parts.append(box((s * .835, -1.700, .235), (.190, .010, .190), TIRE, .003, 1))


def wheel():
    """A plain steel wheel, measured in a close-up: a deep rim, a disc with one raised ring and five large nuts, and a wide open hub in black."""
    t = .0875
    tire = [(.060, .218), (.074, .226), (t, .266), (t - .004, .300), (.072, .324), (.050, .3385), (.026, RADIUS), (.022, .3355), (-.022, .3355), (-.026, RADIUS), (-.060, .335), (-t, .285), (-.066, .220)]
    rim = [(.018, .1690), (.024, .1770), (.040, .1865), (.046, .2030), (.0700, .2135), (.0800, .2240), (.0760, .2290), (.060, .2235)]
    disc = [(.0275, .068), (.0270, .1180), (.0310, .1310), (.0440, .1440), (.0420, .1580), (.0260, .1665), (.0100, .1670)]
    hub = [(.0400, 0), (.0400, .015), (.0300, .021), (.0300, .036), (.0440, .040), (.0430, .056), (.0320, .067), (.0100, .072)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire)], 24)]
    parts.append(spin([(x, r, STEEL if i else None) for i, (x, r) in enumerate(rim)], 30))
    parts.append(spin([(x, r, STEEL if i else None) for i, (x, r) in enumerate(disc)], 30))
    parts.append(spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(hub)], 12))
    parts.append(spin([(-.050, 0, None), (-.050, .2220, TRIM)], 12))
    parts.append(spin([(-.062, .2320, None), (-.056, 0, TIRE)], 12))   # closes the inner side: one looks at it from behind and from below
    for i in range(5):
        _, y, z = polar(0, .0945, (i + .30) * math.tau / 5)
        parts.append(spin([(.0480, 0, None), (.0480, .0110, TIRE), (.0270, .0155, TIRE)], 6, (y, z)))
    _, y, z = polar(0, .1870, 2.75)
    parts.append(spin([(.062, 0, None), (.062, .0045, TRIM), (.034, .0055, TRIM)], 5, (y, z)))
    for o in parts:
        finish(o, 32)
    return join("wheel", parts)


# --- Inside ------------------------------------------------------------------------------------
def interior(parts, skin):
    x, y, z = SEAT_AT
    # Dashboard: a flat shelf below the screen, instruments ahead of the driver, the engine's cover between the seats.
    shelf = [(-.80, 1.66), (.80, 1.66), (.80, 1.80), (.60, 1.885), (.30, 1.945), (0, 1.965), (-.30, 1.945), (-.60, 1.885), (-.80, 1.80)]
    parts += [prism(shelf, "z", 1.235, 1.262, CABIN), box((0, 1.70, 1.150), (1.56, .060, .190), CABIN, .020, 2), box((-x, 1.640, 1.262), (.420, .130, .110), CABIN, .025, 3), box((-x, 1.573, 1.268), (.330, .004, .070), INK, .004, 1),
              box((0, 1.290, .900), (.440, .900, .330), CABIN, .070, 3), tube([(.03, 1.60, .98), (.03, 1.44, 1.16)], .008, RIM, 6), turned([(-.020, .016), (0, .021), (.014, .017), (.018, 0)], 12, TRIM, (.03, 1.44, 1.16), (0, -.3, 1))]
    for r_ in (-.090, .0, .090):
        parts.append(turned([(0, .034), (.003, .033), (.004, .028), (.002, 0)], 18, TRIM, (-x + r_, 1.5705, 1.268), (0, -1, 0)))
    for k in (-x, x):
        parts += [box((k, y - .010, z - .045), (.500, .500, .130), SEAT, .050, 3), box((k, y - .010, z - .150), (.420, .380, .110), TRIM, .010, 1), box((k, y - .275, z + .225), (.490, .115, .500), SEAT, .050, 3, rot=(.17, 0, 0))]
        for d in (-.12, -.04, .04, .12):   # pleats
            parts.append(box((k + d, y - .212, z + .235), (.0060, .010, .340), CABIN, 0, 1, rot=(.17, 0, 0)))
    m = Matrix.Translation((-x, y + .345, z + .300)) @ Matrix.Rotation(.62, 4, "X")
    items = [tube([(.205 * math.cos(a), .205 * math.sin(a), 0) for a in np.linspace(0, math.tau, 40, False)], .0135, TRIM, 8, True), turned([(-.420, .024), (-.060, .026), (-.045, .046), (-.012, .050), (.002, .042), (.006, 0)], 18, TRIM, (0, 0, 0), (0, 0, 1))]
    for a in (math.radians(8), math.radians(172)):
        items.append(lever([(Vector((r * math.cos(a), r * math.sin(a), h)), w_, .012) for r, h, w_ in ((.03, -.022, .050), (.12, -.014, .036), (.200, 0, .028))], Vector((-math.sin(a), math.cos(a), 0)), Vector((0, 0, 1))))
    for o in items:
        o.data.transform(m)
    parts += items
    parts += [box((.070, 1.690, 1.845), (.230, .022, .066), TRIM, .010, 2), box((.070, 1.6785, 1.845), (.212, .002, .052), REFLECTOR, .001, 1), tube([(.070, 1.700, 1.860), (.070, 1.745, 1.905)], .006, TRIM, 6)]
    for s in SIDES:   # sun visors under the roof
        parts.append(box((s * .430, 1.700, 1.925), (.420, .120, .014), CABIN, .005, 1, rot=(.35, 0, 0)))


MIRROR = Vector((1.075, 1.790, 1.450))


def mirrors(parts, skin):
    """Tall black mirrors on an arm from the lower front corner of the cab windows."""
    turn_ = -.10
    m = Matrix.Translation(MIRROR) @ Matrix.Rotation(turn_, 4, "Z")
    right = []
    line = rounded([(-.066, -.103, .024), (.066, -.103, .030), (.063, .103, .034), (-.063, .103, .028)], .03, 5)
    n = len(line)
    vs = [m @ Vector((p[0] * k, y, p[1] * (1 - (1 - k) * .62))) for k, y in ((.93, -.024), (1, -.018), (1, .008), (.95, .026), (.82, .037), (.55, .044)) for p in line]
    fs = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(5) for i in range(n)] + [list(range(n)), list(range(5 * n, 6 * n))]
    right.append(solid(make("mirror", vs, fs, TRIM)))
    finish(right[-1], 40)
    glass = make("glass", [m @ Vector((p[0] * .90, -.0246, p[1] * .935)) for p in line], [list(range(n))], REFLECTOR)
    if glass.data.polygons[0].normal.y > 0:
        glass.data.flip_normals()
    right.append(glass)
    h = SIDE_R.shoot(skin, (1.838, 1.292))
    foot = h[0]
    q = rounded([(1.805, 1.262, .010), (1.872, 1.262, .010), (1.862, 1.332, .012), (1.812, 1.332, .012)], .01, 3)
    wall = on(skin, SIDE_R)
    base = [[wall(*(Vector(p[:2]) * k + Vector((1.838, 1.295)) * (1 - k)), d) for p in q] for k, d in ((1, -.001), (1, .010), (.80, .022), (.55, .030))]
    vs = [p for r in base for p in r]
    c = len(q)
    right.append(solid(make("foot", vs, [[j * c + i, j * c + (i + 1) % c, (j + 1) * c + (i + 1) % c, (j + 1) * c + i] for j in range(3) for i in range(c)] + [list(range(c)), list(range(3 * c, 4 * c))], TRIM)))
    finish(right[-1], 40)
    low = MIRROR + Vector((.0, .004, -.128))
    start = foot + Vector((.020, 0, .008))
    right.append(lever([(start.lerp(low, t) + Vector((0, 0, dz)), w_, k) for t, dz, w_, k in ((0, 0, .034, .024), (.35, .002, .030, .022), (.38, .002, .022, .018), (.46, .002, .022, .018), (.50, .002, .030, .022), (.92, 0, .026, .020), (1.10, 0, .024, .016), (1.18, 0, .012, .008))], Vector((0, 0, 1)), Vector((0, 1, 0))))
    right.append(tube([low, low + Vector((0, 0, .035))], .010, TRIM, 8))
    parts += both(right)


# --- Light versions ----------------------------------------------------------------------------
def traffic(level):
    """The van from afar: the same lines with few points, everything else laid on them in colour."""
    far = level == "far"
    hull = Shell().hull(level)
    blacken(hull, lambda c, n, z: n.z < -.6 and c.z < .50)
    front = [(1.72, .30), (1.68, .5490), (1.03, .5490), (.86, .51), (.75, .30)] if far else [(1.70, .30), (1.66, .5490), (.96, .5490), (.75, .30)]
    rear = [(-.885, .30), (-.95, .47), (-1.10, .565), (-1.36, .583), (-1.60, .52), (-1.73, .30)] if far else [(-.885, .30), (-1.02, .56), (-1.50, .57), (-1.73, .30)]
    cut(hull, tub(front, .58) + tub(rear, .58))
    parts, right = [hull], []
    roof(parts, level)
    soft = lambda line, r: rounded([p[:2] for p in line], r, 2 if far else 1)
    lay = lambda f, line, m, d=.006: decal(hull, f, line, m, d)
    parts.append(lay(FROM_FRONT, soft(SCREEN_OUT, .08), GLASS))
    for f in (SIDE_R, SIDE_L):
        if far:
            parts.append(lay(f, soft(GLASS_OUT, .05), RIM, .005))
        parts.append(lay(f, soft(inset(GLASS_OUT, .018 if far else 0), .05), GLASS, .009))
    right.append(lay(FROM_BACK, soft(box_of(.080, .606, 1.306, 1.915), .08), GLASS))
    # Face.
    right += [lay(FROM_FRONT, [p[:2] for p in PANEL], GREY, .005)]
    parts.append(lay(FROM_FRONT, box_of(-.505, .505, .625, .920), GREY, .005))
    if far:
        parts += [lay(FROM_FRONT, box_of(-.475, .475, b, a), TRIM, .009) for a, b in SLOTS]
        parts += [lay(FROM_FRONT, box_of(-.249, .249, .533, .591), TRIM), lay(FROM_FRONT, [(0, .705), (.036, .75), (.036, .82), (0, .868), (-.036, .82), (-.036, .75)], RIM, .013)]
    else:
        parts.append(lay(FROM_FRONT, box_of(-.475, .475, .668, .885), TRIM, .009))
    x0, x1, z0, z1, zm = SIGNAL
    n = 10 if far else 7
    y = nose(*LAMP_AT)
    right.append(turned([(-.020, .090), (.010, .086), (.018, 0)], n, LAMP, (LAMP_AT[0], y, LAMP_AT[1]), (.07, 1, 0)))
    right += [lay(FROM_FRONT, box_of(x0, x1, zm, z1), AMBER, .012), lay(FROM_FRONT, box_of(x0, x1, z0, zm), PRESSED, .012)]
    # Tail lamps with their four fields.
    top_, h = .898, .285
    edges = (0, .25, .43, .62, 1)
    for a, b, m in zip(edges, edges[1:], (TAIL, AMBER, PRESSED, TAIL)):
        right.append(lay(FROM_BACK, box_of(.700, .827, top_ - b * h, top_ - a * h), m, .018))
    parts.append(lay(FROM_BACK, box_of(-.482, -.204, .684, .888), TRIM))
    # Joints and the dark gaps of the doors.
    if far:
        for x in (-.690, 0, .690):
            parts.append(lay(FROM_BACK, box_of(x - .005, x + .005, .31, 1.98), TRIM, .004))
        parts += [lay(FROM_BACK, box_of(-.62, -.272, 1.004, 1.052), TRIM, .005), lay(FROM_BACK, box_of(.408, .566, 1.008, 1.054), TRIM, .005)]
        parts += [lay(SIDE_R, [(y1, .32), (y0, .32), (y0, 1.99), (y1, 1.99)][::-1], TIRE, .003) for y0, y1 in ((-.806, -.788), (.327, .341))]
        right.append(lay(SIDE_R, [(1.029, .56), (1.043, .56), (1.043, 1.99), (1.029, 1.99)], TIRE, .003))
        right.append(lay(SIDE_R, [(1.808, 1.06), (1.846, 1.06), (1.856, 1.25), (1.822, 1.25)], TRIM, .012))
        parts.append(lay(SIDE_R, [(.150, 1.06), (.190, 1.06), (.200, 1.25), (.166, 1.25)], TRIM, .012))
    parts.append(lay(SIDE_L, box_of(.276, 1.022, 1.950, 1.998), TIRE, .012))
    parts += [lay(SIDE_R, box_of(a, b, 1.952, 1.998), TIRE, .012) for a, b in ((-1.770, -.802), (.345, 1.022))]
    # Bumpers: one piece in front, with its steps, and two corners behind.
    pick = (0, 2, 4, 5, 6, 7, 8) if far else (0, 3, 5, 7, 8)
    half = [Vector(FACE[i]) for i in pick]
    path = [Vector((-p.x, p.y)) for p in half[:0:-1]] + half
    prof = [PROFILE[i] for i in ((1, 3, 8, 10) if far else (1, 3, 9))]
    shrink = lambda p: Vector((p.x * .90, p.y - .100 + .04 * abs(p.x)))
    parts.append(wrap(path, prof, TRIM, inner=[shrink(p) for p in path]))
    right += [box((.930, 1.780, .372), (.130, .330, .060), TRIM), box((.930, 1.560, .440), (.120, .070, .190), TRIM)]
    path = [Vector(REAR[i]) for i in ((0, 2, 4, 6) if far else (0, 3, 6))]
    right.append(wrap(path, [(.525, .050), (.511, .003), (.364, .008), (.356, .060)], TRIM, inner=[p + (Vector((.60, -1.90)) - p).normalized() * INNER for p in path]))
    parts.append(box((0, 2.318, .452), (.455, .012, .084), TRIM))
    right += [box(MIRROR, (.132, .055, .206), TRIM), box((.985, 1.810, 1.318), (.150, .024, .026), TRIM)]
    parts += both(right)
    return placed([p for p in parts if p])


def placed(parts):
    """Moves finished parts to where the axles stand evenly around the origin."""
    for o in parts:
        o.data.transform(Matrix.Translation((0, AHEAD, 0)))
    return parts


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    top = roof(parts)
    roof_lines(parts, top)
    sides(parts, skin)
    face(parts, skin)
    tail(parts, skin)
    bumpers(parts)
    interior(parts, skin)
    mirrors(parts, skin)
    return done(placed([p for p in parts if p]), placed(panes), wheel())


def least_light(p):
    """The least open sky at a point: the baked shade knows no light thrown back by paint, and spreads what lies under a seal over the panel beside it."""
    if 0 < p.x < .11 and math.hypot(p.y, p.z) < .235:   # the wheel, which is baked by itself, with the ground at the height of its axle
        return .40
    x, y, z = abs(p.x), p.y - AHEAD, p.z
    if y < -2.12 and z > .56:
        return .84
    if x > .80 and 1.28 < z < 1.96:
        return .80
    if y > 1.20 and z > 1.10 and x < .90:
        return .80
    if p.x > .80 and -1.90 < y < -1.70 and .60 < z < .80:
        return .30
    if x > .85 and 1.05 < z < 1.20:
        return .50
    return 0


if __name__ == "__main__":
    run(Spec("j9", AXLE, RADIUS, .176, TRACKS, .228, lambda p: True, lift=.016, bright=least_light, far_only=traffic, disc=STEEL, far_glass=False), build)
