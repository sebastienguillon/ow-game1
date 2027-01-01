"""Sculpts the Statue of Liberty of the Pont de Grenelle, as it stood there in 1984, and writes liberty.npz, which liberty.py puts on its pedestal.

    python liberty_figure.py --blender <blender.exe>        a minute; needs the Python in .venv, and Blender to thin out the triangles

Nothing here comes from a scan. Her shape was measured in photos of her: ten cameras solved together from some forty points that several photos show, then the outline of the gown in each of them, and 269 lines of its folds and
hems, traced by hand. What is left of that is liberty_form.json:
  tubes     the gown without folds, as rings around an axis: where the axis is (c) and how far the cloth is from it all around (r), in cm, every 0.1 or 0.2 along the axis
  lines     [kind, [depth, how wide on either side], whether it goes on beyond its start, its end, points]. v a valley between folds, c a crease, p a pleat that runs to the ground, s a soft hollow, h and H a hem: the cloth ends,
            and the layer below lies deeper, on the line's first or second side
  tablet    where the middle of the tablet is, how it is turned (a rotation vector), its width, height and thickness, and the notches at its foot
Head, hands and feet are those of the CC0 body of sculptor.py, bent to her pose and her face. Everything else (hair, diadem, torch) is worked out below.

Axes: x to her left, y up from the top of the stone slab that she stands on, z ahead of her. The unit of the measurements is UNIT metres: the survey's outline of the pedestal says how long that is.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import types

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
UNIT = .9576                                                    # m
FILE, FORM = os.path.join(HERE, "liberty.npz"), os.path.join(HERE, "liberty_form.json")
STEP = .022                                                     # of the grid for the cloth
X0 = .045                                                       # the middle of her head lies a little to her left
# How many triangles each part keeps.
KEEP = dict(cloth=64000, head=6500, eyes=300, neck=280, hair=15000, curls=3000, diadem=5600, torch=6100, flame=1800, arm_r=3600, arm_l=3600, foot_r=1500, foot_l=1500, sole_r=68, tablet=28, plinth=12)
SOFT = ("cloth", "hair", "head", "arm_r", "arm_l", "foot_r", "foot_l")


def unit(a):
    return np.asarray(a, float) / np.linalg.norm(a)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def normals(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    out = np.zeros_like(V)
    for k in range(3):
        for a in range(3):
            out[:, a] += np.bincount(F[:, k], n[:, a], len(V))
    return out / np.maximum(np.linalg.norm(out, axis=1), 1e-12)[:, None]


# --- Fields: how far a place is from a surface, on a grid ------------------------------------------------------------------------

class Grid:
    def __init__(self, lo, hi, step):
        self.lo, self.step = np.array(lo, float), step
        n = np.ceil((np.array(hi) - lo) / step).astype(int) + 1
        self.X, self.Y, self.Z = np.meshgrid(*[(self.lo[k] + np.arange(n[k]) * step).astype(np.float32) for k in range(3)], indexing="ij", sparse=True)

    def part(self, lo, hi):
        """The same grid between two corners, and which cells that are."""
        a, b = (np.round((np.array(q) - self.lo) / self.step).astype(int) for q in (lo, hi))
        q, cells = Grid.__new__(Grid), tuple(slice(max(i, 0), j) for i, j in zip(a, b))
        q.X, q.Y, q.Z = self.X[cells[0]], self.Y[:, cells[1]], self.Z[:, :, cells[2]]
        return q, cells

    def moved(self, x, z):
        q = Grid.__new__(Grid)
        q.X, q.Y, q.Z = self.X - x, self.Y, self.Z - z
        return q


def join(a, b, soft):
    """Both together, with a soft valley between them."""
    w = np.clip(.5 + .5 * (b - a) / soft, 0, 1)
    return b * (1 - w) + a * w - soft * w * (1 - w)


def capsule(g, a, b, r0, r1):
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    t = np.clip(((g.X - a[0]) * d[0] + (g.Y - a[1]) * d[1] + (g.Z - a[2]) * d[2]) / (d @ d), 0, 1)
    return np.sqrt((g.X - a[0] - t * d[0]) ** 2 + (g.Y - a[1] - t * d[1]) ** 2 + (g.Z - a[2] - t * d[2]) ** 2) - (r0 + (r1 - r0) * t)


def rod(g, points, radii):
    d = None
    for i in range(len(points) - 1):
        q = capsule(g, points[i], points[i + 1], radii[i], radii[i + 1])
        d = q if d is None else np.minimum(d, q)
    return d


def ellipsoid(g, c, r):
    return ((np.sqrt(((g.X - c[0]) / r[0]) ** 2 + ((g.Y - c[1]) / r[1]) ** 2 + ((g.Z - c[2]) / r[2]) ** 2) - 1) * min(r)).astype(np.float32)


def surface(f, lo, step):
    """The surface f = 0 of a grid that begins at lo: points and triangles that look outwards (surface nets: a point in each cell that it passes)."""
    inside = f < 0
    c = np.zeros([n - 1 for n in f.shape], np.int8)
    corners = [(a, b, d) for a in (0, 1) for b in (0, 1) for d in (0, 1)]
    for o in corners:
        c += inside[tuple(slice(k, n - 1 + k) for k, n in zip(o, f.shape))]
    cells = np.argwhere((c > 0) & (c < 8))
    number = np.full(c.shape, -1, np.int32)
    number[tuple(cells.T)] = np.arange(len(cells))
    total, count = np.zeros((len(cells), 3)), np.zeros(len(cells))
    for axis in range(3):
        for a, b in ((0, 0), (0, 1), (1, 0), (1, 1)):
            p = cells.copy()
            p[:, (axis + 1) % 3] += a
            p[:, (axis + 2) % 3] += b
            q = p.copy()
            q[:, axis] += 1
            u, v = f[tuple(p.T)], f[tuple(q.T)]
            k = (u < 0) != (v < 0)
            at = (p - cells)[k].astype(float)
            at[:, axis] = u[k] / (u[k] - v[k])
            total[k] += at
            count[k] += 1
    F = []
    for axis in range(3):
        o1, o2 = (axis + 1) % 3, (axis + 2) % 3
        low, high = [slice(None)] * 3, [slice(None)] * 3
        low[axis], high[axis] = slice(0, -1), slice(1, None)
        a, b = inside[tuple(low)], inside[tuple(high)]
        for turned, k in ((False, a & ~b), (True, ~a & b)):
            p = np.argwhere(k)
            p = p[(p[:, o1] > 0) & (p[:, o2] > 0) & (p[:, o1] < f.shape[o1] - 1) & (p[:, o2] < f.shape[o2] - 1)]
            quad = []
            for i, j in ((1, 1), (0, 1), (0, 0), (1, 0)):
                q = p.copy()
                q[:, o1] -= i
                q[:, o2] -= j
                quad.append(number[tuple(q.T)])
            quad = np.stack(quad[::-1] if turned else quad, axis=1)
            F += [quad[:, [0, 1, 2]], quad[:, [0, 2, 3]]]
    return (cells + total / count[:, None]) * step + lo, np.concatenate(F)


# --- The gown without folds ------------------------------------------------------------------------------------------------------

def tube(g, t, grow=0.0):
    """About how far a place is from a tube of liberty_form.json; negative inside."""
    O, (e1, e2, e3) = np.array(t["O"]), np.array(t["e"])
    rows, c, r = np.array(t["rows"]), np.array(t["c"]) / 100., np.array(t["r"]) / 100.
    fine = np.linspace(0, len(rows) - 1, 4 * len(rows) - 3)       # finer and calmer along the axis
    c, r = (ndimage.gaussian_filter1d(a, 1, axis=0, mode="nearest") for a in (c, r))
    c, r = (np.stack([ndimage.map_coordinates(a[:, k], [fine], order=3, mode="nearest") for k in range(a.shape[1])], axis=1) for a in (c, r))
    rows = np.linspace(rows[0], rows[-1], len(fine))
    dx, dy, dz = g.X - O[0], g.Y - O[1], g.Z - O[2]
    s = dx * e3[0] + dy * e3[1] + dz * e3[2]
    k = np.clip((s - rows[0]) / (rows[1] - rows[0]), 0, len(rows) - 1.001)
    a = dx * e1[0] + dy * e1[1] + dz * e1[2] - np.interp(s, rows, c[:, 0])
    b = dx * e2[0] + dy * e2[1] + dz * e2[2] - np.interp(s, rows, c[:, 1])
    around = (np.arctan2(a, b) / (2 * np.pi)) % 1 * r.shape[1]
    R = ndimage.map_coordinates(np.concatenate([r, r[:, :2]], axis=1).astype(np.float32), [k.ravel(), around.ravel()], order=1).reshape(s.shape)
    return np.maximum(np.sqrt(a * a + b * b) - R - grow, np.maximum(rows[0] - s, s - rows[-1])).astype(np.float32)


def cuff(g, d):
    """The bunched edge of her right sleeve: four thick wrinkles around the arm, melted into it."""
    a, w = np.array([-.99, 8.70, .73]), unit((-.20, .90, .42))
    u = unit(np.cross((0, 0, 1.), w))
    v, t = np.cross(w, u), np.linspace(0, 2 * np.pi, 25)
    q, cells = g.part((-1.65, 7.9, -.1), (-.35, 9.1, 1.5))
    e = d[cells]
    for s, r0, r1, k, shift in ((.02, .37, .075, 3, 0), (-.16, .41, .085, 4, 1.3), (-.33, .43, .08, 3, 2.9), (-.50, .44, .07, 5, .6)):
        R = r0 * (1 + .05 * np.sin(t * k + shift))
        h = s + .10 * np.sin(t * 2 + shift) + .03 * np.sin(t * 5 + shift * 2)
        e = join(e, rod(q, a + np.outer(np.cos(t) * R, u) + np.outer(np.sin(t) * R, v) + np.outer(h, w), r1 * (1 + .25 * np.sin(t * 7 + shift))), .07)
    d[cells] = e
    return d


def draped(tubes):
    g = Grid((-1.8, .2, -2.1), (2.4, 9.1, 2.1), STEP)
    d = join(tube(g, tubes["body"]), capsule(g, (X0, 7.25, -.05), (X0, 7.60, .03), .37, .31), .14)          # towards her neck
    # Her right foot is lifted behind her: the cloth ends before it.
    d = -join(-d, capsule(g, (-1.02, .98, -1.52), (-1.50, .22, -1.42), .36, .40), .10)
    d = cuff(g, join(d, tube(g, tubes["sleeve_r"]), .08))
    # The left sleeve is open towards the hand, and hollow.
    bag, t = tube(g, tubes["sleeve_l"]), tubes["sleeve_l"]
    depth = (g.X - 1.86) * .552 + (g.Z + .46) * .834
    room = np.minimum(tube(g, t, -.085), tube(g.moved(.552 * .16, .834 * .16), t, -.085))
    room = np.maximum(np.maximum(room, -(depth + .75)), np.maximum(4.74 - g.Y, g.Y - 5.95))
    d = join(d, -join(-bag, room, .03), .05)
    return surface(ndimage.gaussian_filter(d, 1.0), g.lo, STEP)


# --- Its folds -------------------------------------------------------------------------------------------------------------------

WIDE, DEEP = 1.9, 1.25                                          # valleys are wider and deeper than they were traced: narrow ones look like scratches


def laid(V, N, lines):
    """The traced lines on the surface: points close together, the way out of the cloth there, the way across the line, and how far along it."""
    tree = cKDTree(V)
    for kind, size, goes_on, goes_on_after, points in lines:
        p = np.array(points, float) / 100
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        t = np.linspace(0, s[-1], max(int(s[-1] / .025), 4) + 1)
        p = ndimage.gaussian_filter1d(np.stack([np.interp(t, s, p[:, k]) for k in range(3)], axis=1), 1.5, axis=0, mode="nearest")
        out = ndimage.gaussian_filter1d(N[tree.query(p)[1]], 2, axis=0, mode="nearest")
        out /= np.linalg.norm(out, axis=1)[:, None]
        across = np.cross(np.gradient(p, axis=0), out)
        across /= np.linalg.norm(across, axis=1)[:, None] + 1e-9
        yield kind, size, p, out, across, np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))], goes_on, goes_on_after


def pressed(V, N, lines):
    """How far every point of the cloth moves outwards."""
    fold, hem, edge, tree = np.zeros(len(V)), np.zeros(len(V)), np.zeros(len(V)), cKDTree(V)
    for kind, size, p, out, across, s, goes_on, goes_on_after in laid(V, N, lines):
        w1, w2 = (size[1], .05) if kind == "h" else (.05, size[1]) if kind == "H" else size[1:3]
        k = np.unique(np.concatenate(tree.query_ball_point(p[::3], max(w1, w2) * WIDE + .06))).astype(int)
        if not len(k):
            continue
        far, j = cKDTree(p).query(V[k])
        ok = (N[k] * out[j]).sum(axis=1) > .15                  # not the other side of a thin piece of cloth
        k, far, j = k[ok], far[ok], j[ok]
        first = ((V[k] - p[j]) * across[j]).sum(axis=1) > 0
        u = np.clip(far / (np.where(first, w1, w2) * (WIDE if kind in "vp" else 1.3 if kind == "s" else 1)), 0, 1)
        low = first if kind == "h" else ~first
        if kind in "hH":
            g = np.where(low, (1 - u) ** 1.3, 1 - smooth(u))
        elif kind in "vpc":                                     # sharp at the bottom, round at the top
            g = .7 * (1 - np.sqrt(np.clip(1 - (1 - u) ** 2, 0, 1))) + .3 * (1 - smooth(u))
        else:
            g = 1 - smooth(u)
        run, least = min(.05 if kind == "p" else .3, s[-1] * .35), .25 if kind in "hH" else 0
        end = np.ones(len(k))
        if not goes_on:
            end *= np.maximum(smooth(s[j] / run), least)
        if not goes_on_after:
            end *= np.maximum(smooth((s[-1] - s[j]) / run), least)
        g = g * end * size[0] * (DEEP if kind in "vp" else 1)
        if kind in "hH":
            edge[k] = np.maximum(edge[k], ~low * smooth(far / .05) * np.clip(1 - far / .18, 0, 1) ** 2 * .05 * end)             # the cloth has an edge that stands out a little. Nothing may jump at the line, or the edge gets teeth when the triangles are thinned out
            hem[k] = np.maximum(hem[k], g)
        else:
            fold[k] = np.maximum(fold[k], g)
    return edge - fold - hem


def clear(V, N, lines):
    """How much every point matters when the cloth is thinned out: along the hems it keeps them, or they get teeth like a saw."""
    w = np.zeros(len(V))
    for kinds, most, reach in (("hH", 1, .07), ("vpc", .2, .03)):
        p = [q[2] for q in laid(V, N, lines) if q[0] in kinds]
        if p:
            w = np.maximum(w, most * (1 - smooth((cKDTree(np.concatenate(p)).query(V)[0] - reach) / .06)))
    return w


def over_her_foot(V, h):
    """The gown opens over the toes of her left foot, and lies over its instep in arched folds."""
    u = np.hypot((V[:, 0] - .72) / .37, (V[:, 1] - .22) / .44)
    bump = lambda at, wide: np.exp(-((u - at) / wide) ** 2)
    d = .38 * smooth((1.04 - u) / .40) - .035 * bump(1.12, .07) + .03 * bump(1.30, .05) - .03 * bump(1.45, .07) + .025 * bump(1.62, .05)
    d *= smooth((V[:, 2] - .55) / .3)
    return V - np.outer(d, (0, 0, 1)), h - .6 * np.maximum(d, 0)


def calmed(V, F, at, r, times=30):
    """Evens out what lies within r of a place."""
    far = np.linalg.norm(V - at, axis=1)
    w = smooth((r - far) / (r * .5))[:, None] * .6
    f = F[(far < r * 1.2)[F].any(axis=1)]
    e = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1), axis=0)
    many = np.bincount(e.ravel(), minlength=len(V)).clip(1)[:, None]
    for _ in range(times):
        t = np.zeros_like(V)
        np.add.at(t, e[:, 0], V[e[:, 1]])
        np.add.at(t, e[:, 1], V[e[:, 0]])
        V = V + (t / many - V) * w
    return V


def cloth(form):
    """Points, triangles, how deep each point lies in a fold, and how much it matters."""
    V, F = draped(form["tubes"])
    N = normals(V, F)
    h, w = pressed(V, N, form["lines"]), clear(V, N, form["lines"])
    V, h = over_her_foot(V + N * h[:, None], h)
    return calmed(V, F, (.18, 7.60, .33), .34), F, h, w         # her collar


# --- Drawing with rings ----------------------------------------------------------------------------------------------------------

def merged(*parts):
    V, F, n = [], [], 0
    for v, f in parts:
        V.append(np.asarray(v, float))
        F.append(np.asarray(f, int) + n)
        n += len(v)
    return np.concatenate(V), np.concatenate(F)


def outwards(V, F):
    """Turns a closed piece outwards."""
    a, b, c = (V[F[:, k]] - V.mean(axis=0) for k in range(3))
    return V, F if (a * np.cross(b, c)).sum() > 0 else F[:, ::-1]


def rows_of(n, m, closed=True):
    """Triangles between n rows of m points."""
    i = np.arange(n * m).reshape(n, m)
    i, j = (i, np.roll(i, -1, 1)) if closed else (i[:, :-1], i[:, 1:])
    q = np.stack([i[:-1], j[:-1], j[1:], i[1:]], axis=-1).reshape(-1, 4)
    return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])


def frame(w, up=(0, 0, 1)):
    u = unit(np.cross(up, w))
    return u, np.cross(w, u), w


def lathe(at, way, profile, n=32, shape=None):
    """A turned body: profile has (along, radius) from one end to the other, shape(angle, along) what the radius is multiplied with."""
    u, v, w = frame(way)
    t = np.arange(n) * 2 * np.pi / n
    P = []
    for s, r in profile:
        r = r * (np.ones(n) if shape is None else shape(t, s))
        P.append(np.array(at) + w * s + np.outer(np.cos(t) * r, u) + np.outer(np.sin(t) * r, v))
    return np.concatenate(P), rows_of(len(profile), n)


def bar(points, radii, n=10, flat=None, shape=None):
    """A bent bar. flat: its other radius."""
    p, m, t = np.array(points, float), len(points), np.arange(n) * 2 * np.pi / n
    way, u, P = np.gradient(p, axis=0), None, []
    for i in range(m):
        w = unit(way[i])
        u = unit(np.cross((0, 0, 1.), w) if u is None else u - w * (u @ w))
        k = np.ones(n) if shape is None else shape(t, i / (m - 1))
        P.append(p[i] + np.outer(np.cos(t) * radii[i] * k, u) + np.outer(np.sin(t) * (radii[i] if flat is None else flat[i]) * k, np.cross(w, u)))
    i, c = np.arange(n), m * n
    j = (i + 1) % n
    return np.concatenate([*P, p[:1], p[-1:]]), np.concatenate([rows_of(m, n), np.stack([np.full(n, c), j, i], axis=1), np.stack([np.full(n, c + 1), i + c - n, j + c - n], axis=1)])


def spline(points, n):
    p = np.array(points, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :3], axis=0), axis=1))]
    return CubicSpline(s, p)(np.linspace(0, s[-1], n))


def rings(R, bottom=True):
    """A closed prism through rings of corners."""
    m, V = len(R[0]), np.concatenate(R)
    lid = np.array([(0, i, i + 1) for i in range(1, m - 1)])
    return outwards(V, np.concatenate([rows_of(len(R), m), lid[:, ::-1], lid + m * (len(R) - 1)]))


# --- The CC0 body ----------------------------------------------------------------------------------------------------------------

REST = dict(arm_r=((.3, -1, .1), (.1, -1, .1)), arm_l=((.3, -1, .1), (.1, -1, .1)))


def body():
    """sculptor.py, which is written for Blender's Python: what is used of it here needs none of that."""
    for name in ("bpy", "mathutils", "mathutils.bvhtree"):
        sys.modules.setdefault(name, types.ModuleType(name))
    sys.modules["mathutils"].Vector, sys.modules["mathutils.bvhtree"].BVHTree = tuple, object
    import sculptor
    sculptor.RIG = sculptor.Rig()
    return sculptor


def piece(V, F, keep):
    f = F[keep[F].all(axis=1)]
    used, f = np.unique(f, return_inverse=True)
    return V[used], f.reshape(-1, 3)


def divided(V, F):
    """Each triangle in four, with the new points on a round surface."""
    N = normals(V, F)
    e, k = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1), axis=0, return_inverse=True)
    x, y, z = k.reshape(3, -1) + len(V)
    a, b = e.T
    d = V[b] - V[a]
    m = (V[a] + V[b]) / 2 + (N[a] * (d * N[a]).sum(axis=1)[:, None] - N[b] * (d * N[b]).sum(axis=1)[:, None]) / 8
    return np.concatenate([V, m]), np.concatenate([np.stack(t, axis=1) for t in ((F[:, 0], x, z), (x, F[:, 1], y), (z, y, F[:, 2]), (x, y, z))])


# From the young face to hers: a straight line from forehead to nose, a long nose, a heavy chin, a strong neck. A place on the body's head (m), and where it goes; x = 0 in her middle, the other side alike.
FACE = [((0, .659, .159), (0, 8.315, .955)), ((0, .647, .147), (0, 8.265, .865)), ((0, .637, .148), (0, 8.205, .866)), ((0, .629, .143), (0, 8.165, .848)), ((0, .614, .141), (0, 8.085, .852)), ((0, .594, .134), (0, 8.00, .775)),
        ((0, .588, .10), (0, 7.985, .60)), ((0, .690, .140), (0, 8.60, .862)), ((0, .675, .149), (0, 8.45, .915)), ((0, .705, .142), (0, 8.69, .868)), ((0, .735, .137), (0, 8.86, .83)), ((0, .794, .044), (0, 9.14, .22)),
        ((0, .718, -.046), (0, 8.74, -.20)), ((.031, .686, .118), (.162, 8.588, .735)), ((.043, .6865, .108), (.240, 8.602, .670)), ((.0165, .684, .120), (.085, 8.578, .765)), ((.030, .704, .127), (.150, 8.715, .80)),
        ((.016, .652, .140), (.100, 8.312, .835)), ((.022, .6345, .135), (.120, 8.208, .795)), ((.04, .600, .115), (.20, 8.03, .665)), ((.083, .6915, .030), (.385, 8.53, .37)), ((.079, .645, .032), (.375, 8.30, .38)),
        ((.056, .613, .065), (.305, 8.09, .48)), ((.055, .660, .105), (.285, 8.40, .66)), ((.045, .565, .02), (.30, 7.80, .12)), ((.05, .600, .01), (.30, 8.0, .10)), ((0, .565, .072), (0, 7.83, .43)), ((0, .56, -.045), (0, 7.80, -.32)),
        ((0, .60, -.04), (0, 8.05, -.22)), ((.075, .74, .03), (.40, 8.86, .28))]


def head(C):
    v = C.posed("woman", REST)[0]
    V, F = piece(v, C.RIG.body, (v[:, 1] > .548) & (np.abs(v[:, 0]) < .10))
    label = np.arange(len(V))                                    # nothing of what lies inside the mouth and the eyes: the largest piece that hangs together
    while True:
        new = label.copy()
        np.minimum.at(new, F.ravel(), np.repeat(label[F].min(axis=1), 3))
        if (new == label).all():
            break
        label = new
    V, F = piece(V, F, label == np.bincount(label).argmax())
    a, b = (np.array([q[k] for q in FACE]) for k in (0, 1))
    side = a[:, 0] > 0
    a, b = (np.concatenate([q, q[side] * [-1, 1, 1]]) for q in (a, b))
    W = RBFInterpolator(a * 5.5, b, kernel="thin_plate_spline", smoothing=.0008)(V * 5.5)
    k = 1 - .20 * smooth((7.97 - W[:, 1]) / .22)                 # its lower edge ends inside the neck
    middle = np.interp(W[:, 1], [7.7, 7.85, 8.02], [.03, .08, .13])
    return divided(np.column_stack([W[:, 0] * k + X0, W[:, 1], middle + (W[:, 2] - middle) * k]), F)


def eyes():
    a, b = np.meshgrid(np.linspace(0, np.pi, 9), np.arange(12) * np.pi / 6, indexing="ij")
    P = np.stack([np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)], axis=-1).reshape(-1, 3)
    return merged(*(outwards(P * [.092, .080, .080] + [X0 + e * .160, 8.588, .668], rows_of(9, 12)) for e in (-1, 1)))


def limb(C, side, pose, scale, wrist, length, fat, hand, loose=(), other={}):
    """A bare forearm with its hand. length: how much of the arm beyond the wrist (units of the body), fat: how much thicker the arm is, hand: how much larger the hand. loose: fingers that follow another pose."""
    v, H = C.posed("woman", pose)[:2]
    E, W = H["lowerarm01." + side], H["wrist." + side]
    own, far = np.zeros(len(v)), np.zeros(len(v))
    for bone, q in C.RIG.weights.items():
        if bone.endswith("." + side) and len(q):
            i, m = np.array([int(x[0]) for x in q]), np.array([x[1] for x in q])
            own[i] += m * bone.startswith(("upperarm", "lowerarm", "wrist", "finger", "metacarpal"))
            far[i] += m * bone.startswith(tuple(loose))
    if loose:
        v2, H2 = C.posed("woman", dict(pose, **other))[:2]
        v = v + (v2 - H2["wrist." + side] + W - v) * far[:, None]
    way = unit(W - E)
    V, F = piece(v, C.RIG.body, (own > .5) & ((v - W) @ way * scale > -length))
    A = H["upperarm01." + side]
    best, axis = np.full(len(V), 9.), np.zeros_like(V)
    for a, b in ((A, E), (E, W)):
        d = b - a
        q = a + np.clip((V - a) @ d / (d @ d), 0, 1)[:, None] * d
        near = np.linalg.norm(V - q, axis=1)
        best, axis = np.minimum(best, near), np.where((near < best)[:, None], q, axis)
    k = smooth((V - W) @ way / .09 + .55)[:, None]               # 1 in the hand
    V = V + (V - axis) * (fat - 1) * (1 - k)
    V = V + (V - W) * (hand - 1) * k
    return divided((V - W) * scale + wrist, F)


def behind(V, q):
    """Keeps her left thumb inside the tablet: in all photos four fingers lie on its front, and the thumb is out of sight."""
    turn, half = Rotation.from_rotvec(q[3:6]).as_matrix(), q[8] / 2
    p = (V - q[:3]) @ turn
    thumb = (np.abs(p[:, 0]) < .375) & (np.abs(p[:, 1]) < q[7] / 2)
    p[thumb, 2] = np.maximum(p[thumb, 2], .025 - half)
    return p @ turn.T + q[:3]


def foot(C, side, heel, toe, sole, scale):
    """A bare foot with its heel in a place, pointing at another. sole: the way that looks."""
    v, H = C.posed("woman", REST)[:2]
    V, F = piece(v, C.RIG.body, (v[:, 1] < H["foot." + side][1] + .05) & (v[:, 0] * (1 if side == "L" else -1) > 0))
    a, b = V[np.argmin(V[:, 2])].copy(), V[np.argmax(V[:, 2])].copy()
    a[1] = b[1] = V[:, 1].min()
    down, w = np.array([0, -1., 0]), unit(np.array(toe) - heel)
    n = unit(sole - w * (np.array(sole) @ w))
    A, B = np.stack([unit(b - a), down, np.cross(unit(b - a), down)], axis=1), np.stack([w, n, np.cross(w, n)], axis=1)
    return divided((V - a) @ A @ B.T * scale + heel, F)


def sandal(heel, toe, sole, wide=.19, thick=.05):
    heel, toe = np.array(heel), np.array(toe)
    w, long = unit(toe - heel), np.linalg.norm(toe - heel) + .06
    n = unit(sole - w * (np.array(sole) @ w))
    t, half = np.linspace(0, 1, 9), np.array([.45, .68, .87, .78, .72, .88, 1.0, .85, .45]) * wide
    left, right = ([heel - w * .03 + w * long * a + e * np.cross(w, n) * b for a, b in zip(t, half)] for e in (1, -1))
    V = np.array(left + right)
    V = np.concatenate([V, V + n * thick])
    i = np.arange(8)
    lid = np.concatenate([np.stack([i, i + 1, i + 10], axis=1), np.stack([i, i + 10, i + 9], axis=1)])
    rim = np.r_[np.arange(9), np.arange(17, 8, -1)]
    a, b = rim, np.roll(rim, -1)
    return outwards(V, np.concatenate([lid[:, ::-1], lid + 18, np.stack([a, b, b + 18], axis=1), np.stack([a, b + 18, a + 18], axis=1)]))


# --- Her hair --------------------------------------------------------------------------------------------------------------------

ROLL = [(0, 8.935, .845, .08), (.10, 8.915, .84, .105), (.21, 8.845, .775, .11), (.31, 8.745, .645, .10), (.375, 8.65, .52, .095), (.415, 8.56, .38, .09), (.425, 8.50, .23, .085), (.40, 8.45, .06, .09), (.36, 8.42, -.08, .10)]


def hair(step=.014):
    """A cap of fine waves, rolled up around her face and gathered in a bun. Also how far into its grooves each point lies (1: on a ridge)."""
    g = Grid((-.80, 7.85, -.85), (.80, 9.45, 1.1), step)
    d = np.maximum(ellipsoid(g, (0, 8.71, .27), (.475, .535, .50)), (g.Z - .62) * .9 - (g.Y - 8.95) * .5)
    for e in (-1, 1):
        roll = spline(ROLL, 25) * [e, 1, 1, 1]
        d = join(d, rod(g, roll[:, :3], roll[:, 3]), .035)
    d = join(d, ellipsoid(g, (0, 8.34, -.27), (.47, .285, .25)), .05)
    d = join(d, ellipsoid(g, (0, 8.30, -.36), (.175, .27, .20)), .02)
    V, F = surface(ndimage.gaussian_filter(d, .012 / step), g.lo, step)
    N, (x, y, z) = normals(V, F), V.T
    near, along = np.full(len(V), 9.), np.zeros(len(V))
    for e in (-1, 1):
        q = spline(ROLL, 200)[:, :3] * [e, 1, 1]
        far, i = cKDTree(q).query(V)
        along = np.where(far < near, np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))][i], along)
        near = np.minimum(far, near)
    on_roll = (near < np.interp(along, [0, .1, .5, 1.1], [.095, .125, .125, .105])) & (z > -.05)
    ridges = lambda t: np.abs(np.sin(t)) ** .6                  # with sharp valleys
    around = np.arctan2(x, .30 - z)
    m = np.where(on_roll, ridges(along * 60 + .8 * np.sin(y * 24)), ridges(around * 29 + .55 * np.sin(y * 42) + .3 * np.sin(y * 19 + 1)))
    parting = np.exp(-(x / .018) ** 2) * (y > 8.9)
    return V + N * ((m - 1) * np.where(on_roll, .016, .013) - .03 * parting)[:, None] + [X0, 0, 0], F, m - parting


def curls():
    """Three ringlets behind each ear, and a long lock on each shoulder."""
    twisted = lambda n: (lambda t, s: 1 + .13 * np.sin(t - s * n))
    out = []
    for e in (-1, 1):
        for points, turns, n in ((((.425, 8.50, .27, .05), (.455, 8.38, .275, .075), (.46, 8.25, .275, .078), (.455, 8.13, .265, .06), (.45, 8.10, .262, .02)), 34, 26),
                                 (((.41, 8.42, .09, .05), (.435, 8.28, .07, .075), (.435, 8.12, .06, .08), (.42, 7.98, .065, .062), (.415, 7.95, .066, .02)), 36, 28),
                                 (((.37, 8.36, -.05, .05), (.40, 8.22, -.06, .07), (.40, 8.09, -.06, .066), (.395, 8.03, -.06, .02)), 26, 20),
                                 (((.415, 8.50, .33, .03), (.405, 8.28, .345, .045), (.405, 8.08, .30, .05), (.43, 7.93, .215, .055), (.52, 7.80, .12, .062), (.64, 7.66, .06, .055), (.72, 7.57, .05, .03)), 22, 26)):
            q = spline(points, n) * [e, 1, 1, 1] + [X0, 0, 0, 0]
            r = np.maximum(q[:, 3], .008)
            out.append(bar(q[:, :3], r, 12, flat=r * .7 if turns == 22 else None, shape=twisted(turns)))
    return merged(*out)


# --- What she wears and holds ----------------------------------------------------------------------------------------------------

OUT, TOP, MIDDLE = unit((0, .486, .874)), unit((0, .874, -.486)), np.array([X0, 8.90, .415])              # of the diadem: ahead, up, its middle
LEFT = np.array([1., 0, 0])


def diadem():
    """The crown: a raised rim with a row of small niches (the windows of the one in New York), open behind, and seven rays."""
    end = np.radians(131)
    a = np.linspace(-end, end, 249)
    k, i = (a / end) ** 2, np.arange(len(a))
    ring = lambda r, n: MIDDLE + np.outer(np.sin(a) * r, LEFT) + np.outer(np.cos(a) * r, OUT) + np.outer(np.ones(len(a)) * n, TOP)
    up, low, drop = .635 - .02 * k, .552 + .035 * k, -.165 + .02 * k
    A, S, B, Q, R, I = ring(up, .012), ring(up - .002, -.022), ring(low, drop), ring(low - .05, drop), ring(.40, drop + .05), ring(.40, .0)
    at = lambda t: S + (B - S) * np.broadcast_to(np.asarray(t, float), len(a))[:, None]
    pier = i % 4 == 0                                            # every fourth step stands between two niches, whose heads are round
    arch = np.where(pier, .17, np.where(i % 4 == 2, .21, .31))
    inwards = np.where(pier, 0, .045)[:, None] * (TOP * .35 - .9 * (np.outer(np.sin(a), LEFT) + np.outer(np.cos(a), OUT)))
    rows = [A, S, at(.17), at(arch - .005), at(arch + .01) + inwards, at(.80) + inwards, at(.82), B, Q, R, I, A]
    out = [outwards(np.concatenate(rows), rows_of(len(rows), len(a), False))]
    for s in (0, -1):
        q = np.array([p[s] for p in (A, S, B, Q, R, I)])
        f = np.array([(0, j, j + 1) for j in range(1, 5)])
        out.append((q, f[:, ::-1] if s == 0 else f))
    for j in range(-3, 4):
        t, k = np.radians(32.5 * j), abs(j) / 3
        w = np.sin(t) * LEFT + np.cos(t) * OUT
        foot_, tip = MIDDLE - TOP * .012 + w * .55, MIDDLE - TOP * .012 + w * (1.265 - .135 * k) + TOP * (.298 - .19 * k)
        s = np.cross(TOP, w)
        n = unit(np.cross(s, tip - foot_))
        out.append(rings([[p + s * wide * x + n * thick * y for x, y in ((-1, 0), (0, 1), (1, 0), (0, -1))] for p, wide, thick in ((foot_, .074, .032), (tip, .006, .006))]))
    return merged(*out)


FOOT_OF_TORCH, UP = np.array([-1.30, 9.87, 1.58]), unit((-.045, 1.54, -.01))
TORCH = [(0, .004), (.02, .05), (.06, .10), (.10, .117), (.135, .10), (.15, .085), (.17, .10), (.22, .135), (.30, .15), (.36, .155), (.40, .175), (.42, .158), (.44, .17), (.46, .17), (.475, .146), (.80, .150), (1.10, .158), (1.19, .175),
         (1.20, .20), (1.235, .222), (1.27, .225), (1.30, .205), (1.31, .175), (1.35, .175), (1.39, .21), (1.43, .285), (1.47, .355), (1.49, .392), (1.52, .395), (1.54, .375), (1.545, .345), (1.55, .30), (1.55, .17), (1.79, .163), (1.80, .18),
         (1.83, .18), (1.84, .165)]


def torch():
    """A fluted handle with a foot of leaves, and a gallery with a railing of crossing arches."""
    def carved(t, s):
        return 1 + .10 * np.abs(np.cos(t * 4)) ** 1.5 if .14 < s < .40 else 1 - .09 * np.abs(np.cos(t * 7)) ** 6 if .46 < s < 1.19 else np.ones(len(t))
    out = [lathe(FOOT_OF_TORCH, UP, TORCH, 42, carved)]
    for s0, s1, r in ((1.545, 1.565, .362), (1.715, 1.745, .378)):
        out.append(lathe(FOOT_OF_TORCH, UP, [(s0, r - .022), (s0, r), (s1, r), (s1, r - .022), (s0, r - .022)], 42))
    u, v, w = frame(UP)
    n, t = 21, np.linspace(0, 1, 7)
    for j in range(n):
        for e in (-1, 1):
            a = 2 * np.pi / n * (j + e * 1.5 * t)
            out.append(bar(FOOT_OF_TORCH + np.outer(1.56 + .16 * np.sin(t * np.pi / 2), w) + np.outer(np.cos(a) * (.352 + .012 * t), u) + np.outer(np.sin(a) * (.352 + .012 * t), v), [.011] * 7, 4))
    return merged(*out)


def flame():
    """The flame of 1983: a round bud of leafy tongues that leans a little to her right. Today's is larger, and gilded."""
    n, m, (u, v, w) = 48, 24, frame(UP)
    t, base, P = np.arange(n) * 2 * np.pi / n, FOOT_OF_TORCH + UP * 1.835, []
    for k in np.linspace(0, 1, m):
        tongue = np.abs(np.cos(t * 3.5 + 2.2 * k + .6 * np.sin(k * 7))) ** .7
        fine = np.abs(np.cos(t * 8 - k * 5)) ** .7
        r = np.interp(k, [0, .06, .18, .38, .58, .76, .90, 1], [.165, .20, .245, .262, .245, .195, .12, .03]) * (1 + (.24 * (tongue - .6) + .11 * (fine - .6)) * np.sin(min(k * 1.15, 1) * np.pi) ** .5)
        P.append(base + w * (k * .41 + .12 * (tongue - .5) * k ** 1.5 + .04 * fine * k)[:, None] - LEFT * .10 * k ** 2 + np.outer(np.cos(t) * r, u) + np.outer(np.sin(t) * r, v))
    i, c = np.arange(n), m * n
    out = [(np.concatenate([*P, [P[-1].mean(axis=0) + w * .03]]), np.concatenate([rows_of(m, n), np.stack([np.full(n, c), i + c - n, (i + 1) % n + c - n], axis=1)]))]
    for a, k, high, lean in ((.4, .62, .17, -.02), (1.5, .70, .19, -.07), (2.5, .55, .17, -.09), (3.4, .66, .21, -.10), (4.4, .58, .15, -.05), (5.5, .72, .18, -.03)):              # their tips
        e = np.cos(a) * u + np.sin(a) * v
        p = base + w * k * .41 + e * np.interp(k, [.38, .58, .76, .90], [.25, .235, .185, .11]) - .10 * k ** 2 * LEFT
        out.append(bar([p - w * .10 - e * .03, p, p + w * high * .5 + e * .035, p + w * high * .85 + e * .01 + LEFT * lean * .5, p + w * high * 1.15 - e * .02 + LEFT * lean], [.03, .062, .045, .022, .004], 7, flat=[.02, .03, .024, .014, .004]))
    return merged(*out)


def tablet(q):
    """A board with a notch at both corners of its foot."""
    turn = Rotation.from_rotvec(q[3:6]).as_matrix()
    wide, high, thick, n, m = q[6:11]
    line = [(-wide / 2 + n, 0), (wide / 2 - n, 0), (wide / 2 - n, m), (wide / 2, m), (wide / 2, high), (-wide / 2, high), (-wide / 2, m), (-wide / 2 + n, m)]
    V = np.array([np.array(q[:3]) + turn @ (x, y - high / 2, t) for t in (-thick / 2, thick / 2) for x, y in line])
    lid, i = np.array([(0, 1, 2), (0, 2, 7), (3, 4, 5), (3, 5, 6), (2, 3, 6), (2, 6, 7)]), np.arange(8)
    j = (i + 1) % 8
    return outwards(V, np.concatenate([lid[:, ::-1], lid + 8, np.stack([i, j, j + 8], axis=1), np.stack([i, j + 8, i + 8], axis=1)]))


def parts(form):
    """Everything but the cloth, by name: points and triangles; those of the hair with a third."""
    C, h = body(), 1.64
    lifted = dict(heel=(-.86, 1.06, -1.40), toe=(-1.34, .30, -1.18), sole=(-.35, -.1, -1))
    raised = dict(REST, arm_r=((.15, .92, .39), (.10, .97, .25)), hand_r=(.50, .85, .20), palm_r=(-.35, .1, 1), grip_r=1.08)
    bent = dict(REST, arm_l=((.38, -.9, -.46), (.60, .14, .76)), hand_l=(.66, .22, .70), palm_l=(-.72, .15, .66), grip_l=.62)
    left = limb(C, "L", bent, 5.3, (2.03, 5.74, .05), 1.06, 1.2, 1.35)
    return dict(
        head=head(C), eyes=eyes(), neck=bar([(X0, 8.02, .13), (X0, 7.85, .08), (X0, 7.70, .03), (X0, 7.55, -.02), (X0, 7.35, -.05)], [.25, .298, .335, .36, .38], 28, [.28, .318, .345, .37, .38]),
        hair=hair(), curls=curls(), diadem=diadem(), torch=torch(), flame=flame(), tablet=tablet(form["tablet"]),
        arm_r=limb(C, "R", raised, 5.15, (-1.155, 10.33, 1.265), 2.6, 1.5, 1.4, ("finger1", "finger2"), dict(grip_r=.28)),
        arm_l=(behind(left[0], form["tablet"]), left[1]),
        foot_r=foot(C, "R", scale=4.9, **lifted), sole_r=sandal(lifted["heel"], np.array(lifted["heel"]) + unit(np.subtract(lifted["toe"], lifted["heel"])) * 1.13, lifted["sole"]),
        foot_l=foot(C, "L", (.54, .24, .27), (.73, .24, 1.62), (0, -1, 0), 5.9),
        plinth=rings([[(x, y, z) for x, z in ((-h, -h), (-h, h), (h, h), (h, -h))] for y in (0, .235)]))


# --- What a century by the river did to her --------------------------------------------------------------------------------------

def sheltered(V, N, F):
    """How much of the sky each point sees, from 0 to 1: how full of bronze the air is at a few distances before it."""
    step = .05
    lo = V.min(axis=0) - 1
    size = np.ceil((V.max(axis=0) + 1 - lo) / step).astype(int)
    full = np.zeros(size, bool)
    a, b, c = (V[F[:, k]] for k in range(3))
    for u, v in ((.33, .33), (.05, .05), (.9, .05), (.05, .9), (.5, .5), (.5, 0), (0, .5)):
        full[tuple(((a + u * (b - a) + v * (c - a) - lo) / step).astype(int).T)] = True
    full = ndimage.binary_closing(full, iterations=2)
    full[:, :int((.2 - lo[1]) / step)] = True                    # the slab under her
    outside = ndimage.label(~full)[0]
    full = (outside != outside[-1, -1, -1]).astype(np.float32)
    light = np.ones(len(V))
    for reach, share in ((.10, .9), (.22, .8), (.5, .7)):
        air = ndimage.gaussian_filter(full, reach * .55 / step)
        light *= 1 - share * np.clip(ndimage.map_coordinates(air, ((V + N * reach - lo) / step - .5).T, order=1) * 2 - .25, 0, 1)
    return np.clip(light, 0, 1)


def mantle(V):
    """1 on the mantle that she wears over her gown, 0 on the gown: that shows below the mantle's hem, on her right shoulder and on her right arm."""
    around = np.degrees(np.arctan2(V[:, 0], V[:, 2]))
    foot_ = np.interp(around, [-165, -148, -128, -98, -60, -40, -24, -19, 8, 29, 33, 51, 62, 67, 84, 99, 126, 145, 176, 195], [.89, 1.22, 1.09, 1.01, 1.12, 1.28, 1.41, 1.40, 1.66, 1.98, 2.35, 2.90, 2.84, 1.68, 1.37, 1.55, 1.10, 1.50, .85, .89])
    chest = np.interp(around, [-180, -172, -104, -50, -34, 9, 60, 80, 84], [7.3, 7.18, 6.06, 5.72, 6.04, 7.0, 7.4, 7.57, 12])
    chest = np.where(around > 84, np.interp(around, [84, 172, 180], [12, 12, 7.3]), chest)
    return smooth((V[:, 1] - foot_) / .05) * smooth((chest - V[:, 1]) / .07)


def patina(name, V, N, F, depth, light, rng):
    """How bright each point is, and how far its colour goes from the pale green of the rain to the dark one of the shelter."""
    around = np.arctan2(V[:, 0], V[:, 2]) * 180 / np.pi
    noise = lambda across, down: ndimage.map_coordinates(rng, (around / across % rng.shape[0], V[:, 1] / down % rng.shape[1]), order=1, mode="grid-wrap")
    runs = .6 * noise(2.5, 1.1) + .4 * noise(1.0, .5)            # long streaks from top to bottom
    patches = noise(14, .45)
    dark = dict(cloth=.05 + .75 * mantle(V), hair=.55, curls=.55, diadem=.65, torch=.6, flame=.85, tablet=.45, plinth=.7).get(name, .4)
    dark = dark + .32 * runs + .24 * patches + .45 * (1 - light) - .25 * np.clip(N[:, 1], 0, 1)
    bright = (.30 + .70 * light) * (1 + .10 * runs) * np.clip(1 + depth * 1.6, .55, 1)
    return np.clip(bright, 0, 1), np.clip(dark, 0, 1)


# --- Lighter, for the game -------------------------------------------------------------------------------------------------------

def thinned(path, out):
    """Runs in Blender: every part of a file with as many triangles as KEEP says."""
    import bpy
    done = {}
    with np.load(path) as q:
        for name in KEEP:
            V, F = q[name + "_V"], q[name + "_F"]
            me = bpy.data.meshes.new(name)
            me.from_pydata(V.tolist(), [], F.tolist())
            ob = bpy.data.objects.new(name, me)
            bpy.context.scene.collection.objects.link(ob)
            m = ob.modifiers.new("d", "DECIMATE")
            m.ratio, m.use_collapse_triangulate = min(1, KEEP[name] / len(F)), True
            if name == "cloth":
                w, g = np.round(q["matters"] * 10), ob.vertex_groups.new(name="matters")
                for i in range(1, 11):
                    g.add(np.flatnonzero(w == i).tolist(), i / 10, "REPLACE")
                m.vertex_group, m.invert_vertex_group, m.vertex_group_factor = "matters", True, 1e-4
            me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
            me.calc_loop_triangles()
            v, t = np.empty(len(me.vertices) * 3), np.empty(len(me.loop_triangles) * 3, int)
            me.vertices.foreach_get("co", v)
            me.loop_triangles.foreach_get("vertices", t)
            done[name + "_V"], done[name + "_F"] = v.reshape(-1, 3), t.reshape(-1, 3)
            bpy.data.objects.remove(ob)
    np.savez(out, **done)


def cornered(V, F, turn=50):
    """A normal for every corner, which takes in only those triangles around the point that lie within so many degrees of its own. Returns points, triangles and normals, with a point of its own for each normal."""
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    flat = n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    at, of = F.ravel(), np.repeat(np.arange(len(F)), 3)
    order = np.argsort(at, kind="stable")
    start = np.searchsorted(at[order], np.arange(len(V) + 1))
    many = np.diff(start)[at]
    i = np.repeat(np.arange(len(at)), many)
    j = order[np.repeat(start[at], many) + np.arange(len(i)) - np.repeat(np.cumsum(many) - many, many)]
    ok = (flat[of[i]] * flat[of[j]]).sum(axis=1) > np.cos(np.radians(turn))
    N = np.stack([np.bincount(i[ok], n[of[j[ok]], k], len(at)) for k in range(3)], axis=1)
    N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    _, first, k = np.unique(np.column_stack([at, np.round(N * 40)]), axis=0, return_index=True, return_inverse=True)
    return V[at[first]], k.reshape(-1, 3), N[first]


def main():
    blender = sys.argv[sys.argv.index("--blender") + 1]
    began, say = time.time(), lambda *a: print(*a, "%.0f s" % (time.time() - began), flush=True)
    with open(FORM) as f:
        form = json.load(f)
    fine = dict(cloth=cloth(form), **parts(form))
    say("sculpted:", sum(len(q[1]) for q in fine.values()), "triangles,")
    with tempfile.TemporaryDirectory() as there:
        a, b = os.path.join(there, "fine.npz"), os.path.join(there, "light.npz")
        np.savez(a, matters=fine["cloth"][3], **{"%s_%s" % (k, w): q[i] for k, q in fine.items() for i, w in enumerate("VF")})
        subprocess.run([blender, "--background", "--factory-startup", "--python-exit-code", "1", "--python", os.path.abspath(__file__), "--", "thin", a, b], check=True, stdout=subprocess.DEVNULL)
        with np.load(b) as q:
            light = {k: (q[k + "_V"], q[k + "_F"]) for k in KEEP}
    say("thinned out,")
    V, F = merged(*((q[0], q[1]) for q in fine.values()))
    N, at, sky = normals(V, F), np.cumsum([0] + [len(q[0]) for q in fine.values()]), None
    sky = sheltered(V, N, F)
    rng = ndimage.gaussian_filter(np.random.default_rng(1886).random((180, 64)), .8, mode="wrap")
    rng = (rng - rng.mean()) / rng.std() * .5
    P, T, M, tone, n = [], [], [], [], 0
    for i, (name, q) in enumerate(fine.items()):
        k = slice(at[i], at[i + 1])
        v, f = light[name]
        if name in SOFT:                                         # the light of the finer shape lies on them
            m = normals(v, f)
            same = cKDTree(q[0]).query(v)[1]
            m = np.where(((N[k][same] * m).sum(axis=1) > .5)[:, None], N[k][same], m)
        else:
            v, f, m = cornered(v, f)
            same = cKDTree(q[0]).query(v)[1]
        depth = np.minimum(q[2], 0) if name == "cloth" else .35 * (q[2] - 1) if name == "hair" else np.zeros(len(q[0]))
        tone.append(np.stack(patina(name, v, m, f, depth[same], sky[k][same], rng), axis=1))
        P.append(v), T.append(f + n), M.append(m)
        n += len(v)
    P, T, M, tone = (np.concatenate(q) for q in (P, T, M, tone))
    T = T[np.argsort(T.min(axis=1), kind="stable")]              # neighbours side by side, and each number as the step from the one before: that packs well
    order = np.full(len(P), len(P))
    np.minimum.at(order, T.ravel(), np.arange(T.size))
    order = np.argsort(order, kind="stable")
    place = np.empty(len(P), int)
    place[order] = np.arange(len(P))
    P, M, tone, T = P[order], M[order], tone[order], place[T]
    np.savez_compressed(FILE, v=np.round(P * UNIT * 2000).astype(np.int16), f=np.diff(T.ravel(), prepend=0).astype(np.int32), n=np.round(M * 127).astype(np.int8), tone=np.round(tone * 255).astype(np.uint8))
    say("%d triangles, %d points, %d kB," % (len(T), len(P), os.path.getsize(FILE) // 1000))


if "thin" in sys.argv:
    thinned(*sys.argv[-2:])
else:
    from scipy import ndimage
    from scipy.interpolate import CubicSpline, RBFInterpolator
    from scipy.spatial import cKDTree
    from scipy.spatial.transform import Rotation
    sys.path.insert(0, HERE)
    if __name__ == "__main__":
        main()
