"""The bodies of the animals: parts drawn in side view, melted into one skin.

A part (`Sweep`) is a row of cross-sections, each given as two points of the outline in side view (front or top, back or bottom) and its half width: that is what one reads off a photo.
Ears, horns, wings and whatever else doesn't lie in a plane along the body is a `Tube`. All parts together make a field (`Body.field`): negative inside, about the distance to the skin outside.
Parts on a side (`side=True`) are drawn once, for x > 0, and count on both.

Axes: x to the animal's right, y up, z backwards (it looks towards -z, as everything in Godot does). Tables use f = -z, metres in front of the middle, because that reads more easily.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator, Akima1DInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

DENSE = 15                                                    # sections drawn between two of the table


def curve(rows, dense=DENSE):
    """The rows of a table with smooth ones in between, and where each lies (in rows)."""
    rows = np.asarray(rows, float)
    n = len(rows)
    t = np.linspace(0, n - 1, (n - 1) * dense + 1)
    if n == 2:
        return rows[0] + (rows[1] - rows[0]) * (t / (n - 1))[:, None], t
    steps = np.linalg.norm(np.diff(rows[:, :2], axis=0), axis=1) if rows.shape[1] > 2 else np.ones(n - 1)
    at = np.concatenate([[0], np.cumsum(np.maximum(steps, 1e-4) ** .5)])
    s = np.interp(t, np.arange(n), at)
    return Akima1DInterpolator(at, rows, method="makima")(s), t


class Part:
    side = False

    def bones_at(self, t):
        """How much each bone moves the skin at t (in rows): {bone: share}. `bones` is a list of (row, bone): in between two of them it goes over from one to the other."""
        at = np.array([b[0] for b in self.bones], float)
        out = {}
        for k, (_, name) in enumerate(self.bones):
            bump = np.zeros(len(self.bones))
            bump[k] = 1
            w = np.interp(t, at, bump)
            out[name] = out.get(name, 0) + w * w * (3 - 2 * w) if len(self.bones) > 1 else out.get(name, 0) + np.ones_like(t)
        return out


class Sweep(Part):
    """rows: (f1, y1, f2, y2, half width[, x of the middle[, power[, egg]]]). power: 2 an ellipse, more is squarer. egg > 0: wider below than above."""

    def __init__(self, name, rows, bones, k=.05, side=False, caps=(1, 1), tint=None, power=2.0, shag=None):
        """shag: (how far, how large, stretch along x, y, z): tufts of a mane that stand out from the smooth form."""
        self.shag = shag
        full = [list(r) + [0, power, 0][len(r) - 5:] for r in rows]
        self.name, self.bones, self.k, self.side, self.tint, self.caps = name, bones, k, side, tint or name, caps
        d, self.t = curve(np.array(full, float))
        self.a, self.b = d[:, :2], d[:, 2:4]                       # the two edges, (f, y)
        self.w, self.x, self.e, self.q = np.maximum(d[:, 4], 1e-3), d[:, 5], np.clip(d[:, 6], 1.3, 9), d[:, 7]
        self.c = (self.a + self.b) / 2
        self.h = np.maximum(np.linalg.norm(self.a - self.b, axis=1) / 2, 1e-3)
        self.d = (self.a - self.b) / (2 * self.h[:, None])
        n = np.stack([self.d[:, 1], -self.d[:, 0]], axis=1)         # along the part
        way = np.gradient(self.c, axis=0)
        n[np.einsum("ij,ij->i", n, way) < 0] *= -1
        along = np.abs(np.einsum("ij,ij->i", n, way)) / np.maximum(np.linalg.norm(way, axis=1), 1e-9)
        if along.min() < .3:                                       # a section that lies along the way instead of across it
            print("%s: the section near row %.1f lies along the part" % (name, self.t[along.argmin()]))
        self.n = n
        self.reach = max(.06, 1.3 * k) * max(1.3, *caps)
        self._map()

    def _map(self):
        """A picture of the side view: for each pixel, where along the part it lies (t), how far across (v) and how far beyond its ends."""
        lo = np.minimum(self.a, self.b).min(0) - self.reach - .05
        hi = np.maximum(self.a, self.b).max(0) + self.reach + .05
        self.px = px = max(.004, float((hi - lo).max()) / 360)
        self.lo = lo
        n = np.ceil((hi - lo) / px).astype(int) + 2
        self.hi = lo + (n - 1) * px
        q = np.stack(np.meshgrid(lo[0] + np.arange(n[0]) * px, lo[1] + np.arange(n[1]) * px, indexing="ij"), axis=-1).reshape(-1, 2)
        t, v, end = (np.empty(len(q)) for _ in range(3))
        m = len(self.t)
        for i in range(0, len(q), 20000):
            r = q[i:i + 20000, None] - self.c[None]
            along, across = np.einsum("ijk,jk->ij", r, self.n), np.einsum("ijk,jk->ij", r, self.d)
            j = np.argmin(along ** 2 + np.maximum(np.abs(across) - self.h, 0) ** 2, axis=1)
            row = np.arange(len(j))
            s = along[row, j]
            o = np.clip(j + np.where(s >= 0, 1, -1), 0, m - 1)
            so = along[row, o]
            with np.errstate(divide="ignore", invalid="ignore"):
                a = np.where((o != j) & (s * so < 0), s / (s - so), 0.0)
            f = j + np.where(s >= 0, a, -a)
            t[i:i + 20000] = f
            v[i:i + 20000] = across[row, j] * (1 - a) + across[row, o] * a
            end[i:i + 20000] = np.where((j == 0) & (s < 0), s, np.where((j == m - 1) & (s > 0), s, 0.0))
        # Beyond the edges the nearest row can jump from one pixel to the next: smooth, or the skin gets splinters there.
        self.maps = [gaussian_filter(g.reshape(n), .009 / px, mode="nearest") for g in (t, v, end)]

    def near(self, p):
        """Which of these points this part can touch at all."""
        f = -p[:, 2]
        m = self.reach
        x = p[:, 0]
        return (f > self.lo[0]) & (f < self.hi[0]) & (p[:, 1] > self.lo[1]) & (p[:, 1] < self.hi[1]) & (x > (self.x - self.w).min() - m) & (x < (self.x + self.w).max() + m)

    def at(self, p):
        """Distance to the skin of this part, t (in rows) and v (-1 at the back or bottom edge, 1 at the front or top) of points p."""
        g = np.stack([(-p[:, 2] - self.lo[0]) / self.px, (p[:, 1] - self.lo[1]) / self.px])
        i, v, end = (map_coordinates(m, g, order=1, mode="nearest") for m in self.maps)
        k = np.arange(len(self.t))
        w, x, e, q, h, t = (np.interp(i, k, a) for a in (self.w, self.x, self.e, self.q, self.h, self.t))
        u = p[:, 0] - x
        s = v / h
        w = w * (1 - q * np.clip(s, -1, 1))
        cap = np.where(end < 0, self.caps[0], self.caps[1]) * np.minimum(w, h)
        a, b = np.abs(u) / w, np.abs(s)
        k0 = (a ** e + b ** e + 1e-12) ** (1 / e)
        ga, gb = (a / k0) ** (e - 1) / w, (b / k0) ** (e - 1) / h
        c = np.abs(end) / np.maximum(cap, 1e-3)
        kk = np.sqrt(k0 ** 2 + c ** 2)
        slope = np.sqrt((k0 / kk) ** 2 * (ga ** 2 + gb ** 2) + (c / kk / np.maximum(cap, 1e-3)) ** 2)
        d = np.maximum((kk - 1) / np.maximum(slope, 1e-6), (k0 - 1) / np.maximum(np.hypot(ga, gb), 1e-6))
        if self.shag:
            far, size, stretch = self.shag
            d = d - far * np.abs(rough(p * stretch, size, 2)) * step(0, 1, t) * step(-3 * far, 0, d)
        return np.maximum(d, -np.minimum(w, h)), t, s


class Tube(Part):
    """rows: (x, y, f, half a, half b): a way through space. across: the direction of the half width a, for all rows or one for each. cup: how hollow it is across (an ear), in shares of a."""

    def __init__(self, name, rows, bones, across, k=.02, side=False, tint=None, cup=0.0, caps=(1, 1), power=2.0):
        self.name, self.bones, self.k, self.side, self.tint, self.cup, self.caps, self.e = name, bones, k, side, tint or name, cup, caps, power
        rows = np.asarray(rows, float)
        d, self.t = curve(np.column_stack([rows[:, 0], rows[:, 1], -rows[:, 2], rows[:, 3:]]), 9)
        self.c = d[:, :3]
        self.a, self.b = np.maximum(d[:, 3], 1e-3), np.maximum(d[:, 4], 1e-3)
        way = np.gradient(self.c, axis=0)
        self.way = way / np.linalg.norm(way, axis=1)[:, None]
        across = np.asarray(across, float)
        across = np.repeat(across[None], len(rows), axis=0) if across.ndim == 1 else across
        g = np.stack([np.interp(self.t, np.arange(len(rows)), across[:, i]) for i in range(3)], axis=1) * [1, 1, -1]
        g -= self.way * np.einsum("ij,ij->i", g, self.way)[:, None]
        self.u = g / np.linalg.norm(g, axis=1)[:, None]
        self.v = np.cross(self.way, self.u)
        self.tree = cKDTree(self.c)
        self.reach = max(.06, 2.2 * k)

    def near(self, p):
        m = self.reach + max(self.a.max(), self.b.max())
        return np.all((p > self.c.min(0) - m) & (p < self.c.max(0) + m), axis=1)

    def at(self, p):
        _, j = self.tree.query(p)
        r = p - self.c[j]
        s = np.einsum("ij,ij->i", r, self.way[j])
        n = len(self.t)
        o = np.clip(j + np.where(s >= 0, 1, -1), 0, n - 1)
        so = np.einsum("ij,ij->i", p - self.c[o], self.way[o])
        with np.errstate(divide="ignore", invalid="ignore"):
            g = np.where((o != j) & (s * so < 0), s / (s - so), 0.0)
        mix = lambda z: z[j] * ((1 - g) if z.ndim == 1 else (1 - g)[:, None]) + z[o] * (g if z.ndim == 1 else g[:, None])
        r = p - mix(self.c)
        w, h, t = mix(self.a), mix(self.b), mix(self.t)
        u, v = np.einsum("ij,ij->i", r, mix(self.u)), np.einsum("ij,ij->i", r, mix(self.v))
        end = np.where(((j == 0) & (s < 0)) | ((j == n - 1) & (s > 0)), s, 0.0)
        v = v - self.cup * u * u / np.maximum(w, 1e-3)
        e = self.e
        a, b = np.abs(u) / w, np.abs(v) / h
        k0 = (a ** e + b ** e + 1e-12) ** (1 / e)
        ga, gb = (a / k0) ** (e - 1) / w, (b / k0) ** (e - 1) / h
        cap = np.maximum(np.where(end < 0, self.caps[0], self.caps[1]) * np.minimum(w, h), 1e-3)
        c = np.abs(end) / cap
        kk = np.sqrt(k0 ** 2 + c ** 2)
        slope = np.sqrt((k0 / kk) ** 2 * (ga ** 2 + gb ** 2) + (c / kk / cap) ** 2)
        d = np.maximum((kk - 1) / np.maximum(slope, 1e-6), (k0 - 1) / np.maximum(np.hypot(ga, gb), 1e-6))
        return np.maximum(d, -np.minimum(w, h)), t, v / h


def ball(name, x, y, f, r, bone, k=.004, tint=None, side=True, stretch=(1, 1, 1), out=.35):
    """An eyeball, a joint, a nostril: a short tube. The x of an eye is worked out: `out` says how deep its middle lies in the head, in shares of its radius."""
    a, b, c = r * stretch[0], r * stretch[1], r * stretch[2]
    made = Tube(name, [(x, y, f - c * .02, a, b), (x, y, f + c * .02, a, b)], [(0, bone)], (1, 0, 0), k=k, side=side, tint=tint, caps=(c / min(a, b), c / min(a, b)))
    made.out = out
    return made


TETRA = np.array([(1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)], float)


def slope(f, p, e, unit=False):
    """Which way a function of places rises: four looks around each place."""
    g = sum(c * f(p + c * e)[:, None] for c in TETRA)
    return g / np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None] if unit else g / (4 * e)


def melt(a, b, k):
    """The smaller of two distances, with a round transition of about k."""
    h = np.clip(1 - np.abs(a - b) / k, 0, 1)
    return np.minimum(a, b) - h * h * k / 4


FAR = 9.0


class Body:
    """All parts of an animal. dents: parts that are taken away (nostrils, the hollow of an ear)."""

    def __init__(self, parts, joints, dents=(), scale=1.0):
        self.parts, self.joints, self.dents = [q for q in parts if q.name != "eye"], joints, list(dents)
        for eye in (q for q in parts if q.name == "eye"):          # an eyeball looks out of its socket by a third, however wide the head is there
            p = eye.c.mean(0)
            x = np.linspace(0, p[0] * 1.6 + .02, 400)
            inside = self.field(np.column_stack([x, np.full(400, p[1]), np.full(400, p[2])])) < 0
            eye.c = eye.c + [x[np.flatnonzero(inside).max()] - eye.out * eye.a.mean() - p[0], 0, 0]
            eye.tree = cKDTree(eye.c)
            self.parts = self.parts + [eye]

    def field(self, p, each=False):
        """The distance to the skin at points p (n, 3); with `each` also a table of (distance, t, v) for each part, on the side x > 0."""
        p = np.asarray(p, float)
        out = np.full(len(p), FAR)
        table = []
        for part in self.parts:
            d, t, v = np.full(len(p), FAR), np.zeros(len(p)), np.zeros(len(p))
            for mirror in ((1, -1) if part.side else (1,)):
                q = p * [mirror, 1, 1]
                near = part.near(q)
                if not near.any():
                    continue
                dd, tt, vv = part.at(q[near])
                if mirror == 1:
                    d[near], t[near], v[near] = dd, tt, vv
                out[near] = melt(out[near], dd, part.k)
            if each:
                table.append((d, t, v))
        for part in self.dents:
            for mirror in ((1, -1) if part.side else (1,)):
                q = p * [mirror, 1, 1]
                near = part.near(q)
                if near.any():
                    out[near] = -melt(-out[near], part.at(q[near])[0], part.k)
        return (out, table) if each else out

    def normals(self, p, e=.004):
        return slope(self.field, p, e, True)

    def bounds(self):
        lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for part in self.parts:
            if isinstance(part, Sweep):
                a = np.array([(part.x - part.w).min(), min(part.a[:, 1].min(), part.b[:, 1].min()), -max(part.a[:, 0].max(), part.b[:, 0].max())])
                b = np.array([(part.x + part.w).max(), max(part.a[:, 1].max(), part.b[:, 1].max()), -min(part.a[:, 0].min(), part.b[:, 0].min())])
            else:
                m = max(part.a.max(), part.b.max())
                a, b = part.c.min(0) - m, part.c.max(0) + m
            lo, hi = np.minimum(lo, a), np.maximum(hi, b)
        side = max(abs(lo[0]), abs(hi[0]))
        lo[0], hi[0] = -side, side
        return lo - .08, hi + .08

    def skin(self, size):
        """The half x >= 0 of the skin as a net of squares about `size` wide: points and squares (four numbers of points, seen from outside against the clock)."""
        lo, hi = self.bounds()
        nx = int(np.ceil(hi[0] / size)) + 1
        x = (np.arange(nx + 1) - .5) * size                    # the squares in the middle have their points on x = 0
        y = np.arange(lo[1], hi[1] + size, size)
        z = np.arange(lo[2], hi[2] + size, size)
        g = np.stack(np.meshgrid(x, y, z, indexing="ij"), axis=-1)
        f = np.concatenate([self.field(c.reshape(-1, 3)) for c in np.array_split(g, 8)]).reshape(g.shape[:3])
        self.sample = (f.astype(np.float32), np.array([x[0], y[0], z[0]]), size)
        return net(f, self.sample[1], size)

    def quick(self, p):
        """The field from the samples that `skin` took: good for the light in folds, not for the skin itself."""
        f, origin, size = self.sample
        q = (np.abs(p * [1, 0, 0]) + p * [0, 1, 1] - origin) / size
        far = np.maximum(np.maximum(-q, q - (np.array(f.shape) - 1)), 0).max(1) * size
        return map_coordinates(f, q.T, order=1, mode="nearest") + far

    def settle(self, p, n, steps=2):
        """Moves points along n onto the skin."""
        p = p.copy()
        for _ in range(steps):
            p -= n * np.clip(self.field(p), -.03, .03)[:, None]
        return p


def net(f, origin, size):
    """Surface nets: one point in each cell that the skin passes, and a square around each edge that it crosses."""
    inside = f < 0
    n = np.array(f.shape) - 1
    corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    cut = lambda a, c: a[c[0]:c[0] + n[0], c[1]:c[1] + n[1], c[2]:c[2] + n[2]]
    count = sum(cut(inside, c).astype(np.int8) for c in corners)
    cells = np.argwhere((count > 0) & (count < 8))
    number = np.full(n, -1)
    number[tuple(cells.T)] = np.arange(len(cells))
    total, times = np.zeros((len(cells), 3)), np.zeros(len(cells))
    value = {c: f[cells[:, 0] + c[0], cells[:, 1] + c[1], cells[:, 2] + c[2]] for c in corners}
    for a in corners:
        for axis in range(3):
            if a[axis]:
                continue
            b = tuple(1 if i == axis else a[i] for i in range(3))
            va, vb = value[a], value[b]
            on = (va < 0) != (vb < 0)
            with np.errstate(divide="ignore", invalid="ignore"):
                s = np.where(on, va / (va - vb), 0)
            q = np.array(a, float)[None] + np.eye(3)[axis] * s[:, None]
            total[on] += q[on]
            times += on
    points = origin + (cells + total / times[:, None]) * size
    squares = []
    for axis in range(3):
        b, c = (axis + 1) % 3, (axis + 2) % 3
        lo, hi = [slice(None)] * 3, [slice(None)] * 3
        lo[axis], hi[axis] = slice(0, -1), slice(1, None)
        s0, s1 = inside[tuple(lo)], inside[tuple(hi)]
        e = np.argwhere(s0 != s1)
        e = e[(e[:, b] > 0) & (e[:, c] > 0) & (e[:, b] < n[b]) & (e[:, c] < n[c])]
        out = s0[tuple(e.T)]                                       # inside first: the skin looks along the axis
        ring = []
        for db, dc in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
            q = e.copy()
            q[:, b] += db
            q[:, c] += dc
            ring.append(number[tuple(q.T)])
        ring = np.stack(ring, axis=1)
        ring[~out] = ring[~out][:, ::-1]
        squares.append(ring)
    squares = np.concatenate(squares)
    half = (points[squares][:, :, 0] >= -1e-6).all(1)              # the left half comes back as a mirror image
    squares = squares[half]
    used = np.unique(squares)
    again = np.full(len(points), -1)
    again[used] = np.arange(len(used))
    points = points[used]
    points[np.abs(points[:, 0]) < size * .02, 0] = 0
    return points, again[squares]


# --- noise ---------------------------------------------------------------------------------------------------------------------------------------------------------
_rng = np.random.default_rng(1984)
_LATTICE = gaussian_filter(_rng.standard_normal((48, 48, 48)), .55, mode="wrap")
_LATTICE /= _LATTICE.std()


def noise(p, size):
    """Smooth random numbers in space (about -2 to 2), lumps of about `size` metres (a number, or one for each axis)."""
    return map_coordinates(_LATTICE, (np.asarray(p) / size * 1.0).T % 48, order=1, mode="grid-wrap")


def rough(p, size, octaves=3):
    out = 0
    for i in range(octaves):
        out = out + noise(p + 17.3 * i, size / 2 ** i) / 2 ** i
    return out / 1.6


def step(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)
