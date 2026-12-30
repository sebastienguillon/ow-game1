"""Builds the zoo of the Bois de Vincennes from the tables in zoo.py, for bake.py: the floors, moats and parapets of its enclosures, the rocks of sprayed concrete, the houses among them, the
gates and the restaurant. Coordinates as there: metres from zoo.ORIGIN, heights above the sea."""
import functools
import math

import numpy as np
import shapely
import shapely.affinity
import shapely.ops
from scipy.spatial import Delaunay
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

import ground as G
import monuments_north_east
import monuments_south
import terrain
import zoo
from louvre import PAINT
from monuments import SCARLET
from monuments_centre import letters
from monuments_west import PANE
from notre_dame import DARK, GLASS, IRON, UP, WOOD, Frame, Model
from towers import ALUMINIUM
from zoo import CANVAS, CONCRETE, HOUSES, ORIGIN, PARTS, POOL, ROCK, ROCKS, SAND, TURF, YARDS

ground = zoo.ground

assert (TURF, CONCRETE, ROCK, 2 * zoo.STEP) == (monuments_south.TURF, monuments_south.CONCRETE, monuments_north_east.ROCK, terrain.STEP)


def _middle(yards, rocks, houses):
    g = [Polygon(YARDS[k].outline) for k in yards] + [ROCKS[k].outline for k in rocks] + [HOUSES[k].outline for k in houses]
    x0, y0, x1, y1 = shapely.union_all(g).bounds if g else (*zoo.WEST.middle, *zoo.WEST.middle)
    return ORIGIN[0] + (x0 + x1) / 2, ORIGIN[1] + (y0 + y1) / 2


PLACES = {name: _middle(*what) for name, what in PARTS.items()}          # bake.py asks every module of landmarks for these


# --- Building -------------------------------------------------------------------------------------------------------------------------------

def luck(q, k=0):
    """A number from 0 to 1 for a point: the same wherever it is asked for."""
    q = np.round(np.asarray(q, float) * 50)
    return np.abs(np.sin(q[..., 0] * 12.9898 + q[..., 1] * 78.233 + k * 37.719) * 43758.5453) % 1


def lumps(x, y, z=0.0, k=0):
    """A number from 0 to 1 that changes smoothly from place to place, over about one unit of x, y and z."""
    q = np.stack(np.broadcast_arrays(np.asarray(x, float), y, z), axis=-1) + k * 17.31
    i = np.floor(q)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = 0.0
    for a in range(8):
        c = np.array([a & 1, a >> 1 & 1, a >> 2])
        corner = i + c
        out = out + np.prod(np.where(c, f, 1 - f), axis=-1) * (np.abs(np.sin(corner @ np.array([127.1, 311.7, 74.7])) * 43758.5453) % 1)
    return out


def normals(p):
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]


def corners_of(p):
    """Which corners of triangles (n, 3, 3) lie in the same place (within 1 mm): the number of that place for each corner."""
    return np.unique(np.round(p.reshape(-1, 3) * 1000).astype(np.int64), axis=0, return_inverse=True)[1].ravel()


def rounded(p, n, sharpest=62.0):
    """Normals for the corners of rough triangles: the mean over the neighbours, but for edges sharper than that many degrees. The concrete was sprayed on, and hangs in soft folds."""
    at, face = corners_of(p), np.repeat(np.arange(len(p)), 3)
    size = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)
    # All pairs of a corner and a triangle that meets it there.
    order = np.argsort(at, kind="stable")
    many = np.bincount(at)
    first = np.cumsum(many) - many
    one = np.repeat(np.arange(len(at)), many[at])
    k = np.arange(len(one)) - np.repeat(np.cumsum(many[at]) - many[at], many[at])
    other = face[order[first[at[one]] + k]]
    ok = np.einsum("ij,ij->i", n[face[one]], n[other]) > math.cos(math.radians(sharpest))
    total = np.column_stack([np.bincount(one[ok], n[other[ok], a] * size[other[ok]], len(at)) for a in range(3)])
    return (total / np.maximum(np.linalg.norm(total, axis=1), 1e-9)[:, None]).reshape(-1, 3, 3)


def stains(p, n):
    """How dark the concrete is at the corners of triangles, about 0.3 to 1.25, for bake.py: fifty years of rain ran down it, dirt lies in its folds, and its ridges are pale. p, n: (n, 3, 3), z up."""
    at, q, up = corners_of(p), p.reshape(-1, 3), n.reshape(-1, 3)
    # How hollow it is there: whether the neighbours lie in front of the surface.
    a, b = np.concatenate([np.arange(len(q))] * 2), np.concatenate([np.arange(len(q)).reshape(-1, 3)[:, k].ravel() for k in ((1, 2, 0), (2, 0, 1))])
    d = q[b] - q[a]
    count = np.maximum(np.bincount(at[a]), 1)
    hollow = np.bincount(at[a], np.einsum("ij,ij->i", d, up[a]) / np.maximum(np.linalg.norm(d, axis=1), 1e-3)) / count
    hollow = np.clip(hollow[at] * 2.6, -1, 1)
    x, y, z = q.T
    steep = np.clip(1.25 - np.abs(up[:, 2]) * 1.4, 0, 1)
    run = np.clip(lumps(x / 1.3, y / 1.3, z / 11, 21) * .65 + lumps(x / .7, y / .7, z / 6, 22) * .35 - .47, 0, .25) * 4          # black where water comes down
    patch = lumps(x / 5, y / 5, z / 4, 23)
    dark = 1.04 - .62 * run * steep - .48 * np.maximum(hollow, 0) + .16 * np.maximum(-hollow, 0) - .30 * (patch - .3) - .12 * (1 - steep)
    return np.clip(dark, .3, 1.25).reshape(-1, 3)


def facets(m, p, finish, towards=None):
    """Triangles, each flat in the light. towards: a direction for each that it must look to."""
    p = np.asarray(p, float).reshape(-1, 3, 3)
    n = normals(p)
    if towards is not None:
        n *= np.where((n * towards).sum(axis=1) < 0, -1, 1)[:, None]
    m.add(p, n, finish)


def sheet(m, rows, finish, out):
    """The quads between rows of points [(n, 3)...], going up, as facets. out: the direction (n - 1, 2) that each column looks to."""
    towards = np.column_stack([out, np.full(len(out), .05)])
    for a, b in zip(rows[:-1], rows[1:]):
        p, q, r, s = a[:-1], a[1:], b[1:], b[:-1]
        turn = np.linalg.norm(p - r, axis=1) <= np.linalg.norm(q - s, axis=1)                    # along the shorter diagonal, or the edges cross the folds
        one = np.stack([p, q, np.where(turn[:, None], r, s)], axis=1)
        two = np.stack([np.where(turn[:, None], p, q), r, s], axis=1)
        facets(m, np.concatenate([one, two]), finish, np.concatenate([towards, towards]))


def lid(m, g, z, finish, up=True):
    """A flat shape. z: its height, or a function of points."""
    t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(g))).reshape(-1, 4, 2)[:, :3]
    if len(t):
        high = z(t.reshape(-1, 2)).reshape(-1, 3) if callable(z) else np.full(t.shape[:2], z)
        p = np.dstack([t, high])
        n = normals(p)
        m.add(p, n * np.where(n[:, 2] < 0, -1, 1)[:, None] * (1 if up else -1), finish)
    return t


WADE = .55                                                   # how deep the water is


def bed(z, finish):
    """What one stands on, where a floor looks like that: in water that is its bed."""
    return getattr(z, "bed", None) or (lambda q: z(q) - (WADE if finish == POOL else 0))


@functools.cache
def floors_of(name):
    """The floors of an enclosure: [(outline, height as a function of points, finish, what it is)], where they meet with the same points on both sides. What: "moat", "floor", "ramp" or "landing"."""
    y = YARDS[name]
    deep = (lambda q: ground(q) - .02) if y.deep is None else lambda q: np.full(len(q), y.deep)
    parts = [(y.outline, deep, y.moat, "moat")] + [(g, (lambda q: ground(q) - .02) if z is None else lambda q, z=z: np.full(len(q), z), f, "floor") for g, z, f in y.parts]
    ring, moat = y.outline.exterior, y.outline.difference(shapely.union_all([g for g, *_ in y.parts]))
    free = moat.difference(shapely.union_all([*(r.outline for r in ROCKS.values()), *(h.outline for h in HOUSES.values()), *(g for g, *_ in zoo.pavilions())]))
    ramps, feet = [], []
    for x, v in y.out:                                      # up along the edge, 2.4 m wide, with a landing where the parapet is open
        top, run = ground([(x, v)])[0], 2.4
        wet = WADE if y.moat == POOL else 0.0               # it begins on the bed, below the water
        long = max((top - y.deep + wet) * 2.6, 2.0) + run
        s = ring.project(Point(x, v))
        c = np.arange(0, long + .01, .5)
        # It comes from the side where the moat goes on at its foot. The ring runs counterclockwise: inside is on the left, and on the right for a ramp that comes the other way.
        ways = [(LineString(shapely.get_coordinates(shapely.line_interpolate_point(ring, (s - way * (long - run / 2 - c)) % ring.length))), way * 2.4) for way in (1, -1)]
        line, wide = max(ways, key=lambda k: Point(k[0].coords[0]).buffer(3.2).intersection(free).area)
        beside = lambda a, b: shapely.ops.substring(line, a, b).buffer(wide, single_sided=True, join_style="mitre", mitre_limit=2)
        strip = max(shapely.get_parts(beside(0, long).intersection(y.outline).buffer(0)), key=shapely.area)
        landing = beside(long - run, long).intersection(strip)

        def climb(q, line=line, long=long, run=run, low=y.deep - wet):
            t = np.clip(shapely.line_locate_point(line, shapely.points(q)) / (long - run), 0, 1)
            return low + t * (ground(q) - low)
        parts.append((strip, climb, CONCRETE, "ramp"))
        if wet:
            def level(q):
                return np.full(len(q), y.deep)
            level.bed = climb
            parts.append((beside(0, wet / (top - y.deep + wet) * (long - run)).intersection(strip), level, POOL, "moat"))
        parts.append((landing, lambda q: ground(q), CONCRETE, "landing"))
        ramps.append(strip)
        feet.append(beside(0, .5).buffer(.8))
    if ramps:
        # What is too narrow to walk in, or cut off from the foot of every ramp, belongs to the floor beside it: nobody could get out of there.
        left = free.difference(shapely.union_all(ramps))
        wide = left.buffer(-.95).buffer(.97).intersection(left)
        way = shapely.union_all([g for g in shapely.get_parts(wide) if g.intersects(shapely.union_all(feet))])
        seen = [g.difference(shapely.union_all([h for h, *_ in y.parts[k + 1:]])) for k, (g, *_) in enumerate(y.parts)]
        for g in shapely.get_parts(moat.difference(shapely.union_all([*ramps, way.buffer(.01)]))):
            shared = [g.buffer(.05).intersection(s).area / .05 for s in seen]
            if g.area > .02 and sum(shared) > .25 * g.length:          # not the corners between two outer walls
                parts.append((g.buffer(.01), *parts[1 + int(np.argmax(shared))][1:]))
    # Everything cut by everything: the later ones lie on top.
    shapes = [shapely.set_precision(g.intersection(y.outline), .01) for g, *_ in parts]
    net = shapely.segmentize(shapely.union_all([g.boundary for g in shapes], grid_size=.01), 1.9)
    faces = [f for f in shapely.get_parts(shapely.polygonize(shapely.get_parts(net))) if f.area > .02]
    out = {}
    for f in faces:
        q = f.representative_point()
        k = next((k for k in range(len(shapes) - 1, -1, -1) if shapes[k].contains(q)), None)
        if k is not None:
            out.setdefault(k, []).append(orient(f))
    return [(f, *parts[k][1:]) for k, group in sorted(out.items()) for f in group]


def sides(name):
    """The edges between the floors of an enclosure: [(a, b, heights of the lower side at both, those of the upper one, what is above, what is below)], seen from below a lies to the right... of b.
    What is None: the ground outside."""
    key = lambda p: (round(p[0], 2), round(p[1], 2))
    edges = {}
    faces = floors_of(name)
    for k, (f, *_ ) in enumerate(faces):
        for ring in (f.exterior, *f.interiors):
            c = np.array(ring.coords)
            for a, b in zip(c[:-1], c[1:]):
                edges[key(a), key(b)] = k
    out = []
    for (a, b), k in edges.items():
        other = edges.get((b, a))
        q = np.array([a, b])
        mine = faces[k][1](q)
        beside = ground(q) if other is None else faces[other][1](q)
        if (mine - beside).mean() < 0:                       # the wall belongs to the lower floor, which it looks at: a to b with the floor on the left
            out.append((q, mine, beside, None if other is None else faces[other][3], faces[k][3], None if other is None else faces[other][2]))
        elif other is None:
            out.append((q[::-1], beside[::-1], mine[::-1], faces[k][3], None, faces[k][2]))
    return out


def yard(m, name):
    y = YARDS[name]
    for f, z, finish, what in floors_of(name):
        lid(m, f, z, finish)
    rock = shapely.union_all([r.outline for r in ROCKS.values()] + [h.outline for h in HOUSES.values()] + [Polygon()]).buffer(.35)
    shapely.prepare(rock)
    for (a, b), low, high, above, below, finish in sides(name):
        if (high - low).max() < .03:
            continue
        # The outer wall of a moat is plain concrete, the inner one is made to look like rock.
        rough = .1 if above is None or above in ("ramp", "landing") else .34 if high.mean() - low.mean() > 1 else .08
        out = np.array([-(b - a)[1], (b - a)[0]]) / max(math.dist(a, b), 1e-9)
        rows = []
        for t in (0.0, .3, .62, 1.0) if high.mean() - low.mean() > 1.2 else (0.0, 1.0):
            q = np.array([a, b])
            shift = np.column_stack([luck(q, t * 7 + 1) - .5, luck(q, t * 7 + 2) - .5]) * 2 * rough * (0 < t < 1)
            rows.append(np.column_stack([q + shift, low + t * (high - low) + (luck(q, t * 7 + 3) - .5) * .5 * (0 < t < 1)]))
        sheet(m, rows, ROCK if rough > .2 or finish in (TURF, SAND) and above else CONCRETE, out[None])
    for q, tops, out in parapets(name):
        o = q + out * .44
        g, h = ground(q), ground(o)
        way = (q[:-1] - q[1:]) @ [[0, 1], [-1, 0]]                # towards the enclosure
        way = -way / np.maximum(np.hypot(*way.T), 1e-9)[:, None]
        way *= np.sign((way * -(out[:-1] + out[1:])).sum(axis=1))[:, None]
        sheet(m, [np.column_stack([q, g - .05]), np.column_stack([q, g + tops])], ROCK, way)
        sheet(m, [np.column_stack([q, g + tops]), np.column_stack([o, h + tops * .92])], ROCK, np.zeros_like(way))
        sheet(m, [np.column_stack([o, h - .45]), np.column_stack([o, h + tops * .92])], ROCK, -way)
        for k in (0, -1):
            e = np.array([[*q[k], g[k] - .3], [*o[k], h[k] - .3], [*o[k], h[k] + tops[k] * .92], [*q[k], g[k] + tops[k]]])
            facets(m, [e[[0, 1, 2]], e[[0, 2, 3]]], ROCK, np.tile([*(q[k] - q[k - 1 if k else 1]), 0.0], (2, 1)))
    for line in y.fences:
        fence(m, line, name)


def parapets(name):
    """The low wall along the edge of an enclosure: [(points, heights above the ground, directions outwards)]. Not where rocks and houses stand, nor at the top of a ramp."""
    y = YARDS[name]
    if not y.low:
        return []
    c = shapely.get_coordinates(shapely.segmentize(y.outline.exterior, 1.6))[:-1]
    n = len(c)
    d = np.roll(c, -1, axis=0) - np.roll(c, 1, axis=0)
    out = np.column_stack([d[:, 1], -d[:, 0]]) / np.maximum(np.hypot(*d.T), 1e-9)[:, None]
    free = shapely.union_all([r.outline.buffer(-.4) for r in ROCKS.values()] + [h.outline.buffer(-.2) for h in HOUSES.values()] + [f.buffer(.02) for f, _, _, what in floors_of(name) if what == "landing"])
    middle = (c + np.roll(c, -1, axis=0)) / 2
    ok = ~shapely.contains_xy(free, *middle.T)
    parts, k = [], 0
    if ok.all():
        parts = [np.append(np.arange(n), 0)]
    else:
        start = int(np.flatnonzero(~ok)[0]) + 1
        run = []
        for i in (start + np.arange(n)) % n:
            if ok[i]:
                run = run or [i]
                run.append((i + 1) % n)
            elif run:
                parts.append(np.array(run))
                run = []
        if run:
            parts.append(np.array(run))
    tops = y.low * (.88 + .3 * luck(c, 5))
    if not y.fences:                                       # where a floor reaches it, it rises above that
        beside = c - out * .2
        for f, z, _, what in floors_of(name):
            if what == "floor":
                here = shapely.intersects_xy(f.buffer(.15), *beside.T)
                tops[here] = np.maximum(tops[here], z(c[here]) + .95 - ground(c[here]))
    return [(c[p], tops[p], out[p]) for p in parts if len(p) > 1]


def fence(m, line, name="", high=1.35):
    """Posts and three bars of wood."""
    q = shapely.get_coordinates(shapely.segmentize(LineString(line), 2.4))
    z = floor_at(q)
    F = lambda a, n: Frame((*a, 0), (*n, 0))
    for (a, b), (za, zb) in zip(zip(q[:-1], q[1:]), zip(z[:-1], z[1:])):
        d = (b - a) / math.dist(a, b)
        side = np.array([-d[1], d[0]])
        for h in (.45, .85, 1.25):
            for s in (-1, 1):
                p = np.array([[*(a + side * .03 * s), za + h - .05], [*(b + side * .03 * s), zb + h - .05], [*(b + side * .03 * s), zb + h + .05], [*(a + side * .03 * s), za + h + .05]])
                facets(m, [p[[0, 1, 2]], p[[0, 2, 3]]], WOOD, np.tile([*(side * s), 0.0], (2, 1)))
    for a, za in zip(q, z):
        for n in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            m.relief(F(np.add(a, np.multiply(n, .06)), n), box(-.06, za - .2, .06, za + high), -.01, 0, WOOD, sides=False)


def floor_at(q):
    """The height one stands on at points of the zoo, rocks and houses aside."""
    q = np.asarray(q, float).reshape(-1, 2)
    z = ground(q)
    for name, y in YARDS.items():
        inside = shapely.intersects_xy(y.outline, *q.T)
        for k in np.flatnonzero(inside):
            for f, height, _, _ in floors_of(name):
                if shapely.intersects_xy(f.buffer(.01), *q[k]):
                    z[k] = height(q[k:k + 1])[0]
                    break
    return z


def top_of(rock):
    """The height of a rock's upper side, a function of points: between the points of its crest, in uneven ledges."""
    c = rock.crest

    def at(q):
        q = np.asarray(q, float).reshape(-1, 2)
        away = np.maximum(((q[:, None] - c[None, :, :2]) ** 2).sum(axis=2), .3) ** 1.6
        z = (c[None, :, 2] / away).sum(axis=1) / (1 / away).sum(axis=1)
        for x, y, long, wide, turn in rock.glass:             # level around a skylight
            r = shapely.distance(shapely.points(q), shapely.affinity.rotate(box(x - long / 2, y - wide / 2, x + long / 2, y + wide / 2), turn))
            here = c[np.argmin(np.hypot(c[:, 0] - x, c[:, 1] - y)), 2]
            z = np.where(r < 1.2, here, z)
            z = np.where((r >= 1.2) & (r < 2.6), here + (z - here) * (r - 1.2) / 1.4, z)
        return z
    return at


def great_rock(m, high, outline, size=1.5):
    """The rock of 65 m, for monuments_north_east.rocher. high: its height above its foot, a function of x and y; outline: its foot.
    A net of even triangles, however steep it is, around everything that lies below that height. The place where the height is looked up wanders with x, y and z: that folds the cliffs."""
    x0, y0, x1, y1 = outline.buffer(2 * size).bounds
    axes = [np.arange(a, b + size, size) for a, b in ((x0, x1), (y0, y1), (-2 * size, 68.0))]
    x, y, z = np.meshgrid(*axes, indexing="ij")
    much = np.clip(high(x, y) / 9, 0, 1)
    u = x + much * (3.4 * (lumps(x / 4.2, y / 4.2, z / 15, 1) - .5) + 1.7 * (lumps(x / 1.9, y / 1.9, z / 5, 2) - .5))
    v = y + much * (3.4 * (lumps(x / 4.2, y / 4.2, z / 15, 3) - .5) + 1.7 * (lumps(x / 1.9, y / 1.9, z / 5, 4) - .5))
    d = np.where(shapely.intersects_xy(outline, x, y), np.maximum(high(u, v), .6) + much * 2.0 * (lumps(x / 2.6, y / 2.6, 0, 5) - .5), -2.0) - z
    solid = d > 0
    # One point in each cell that the surface passes through: the middle of where it cuts the cell's edges.
    total, n = np.zeros((*(k - 1 for k in d.shape), 3)), np.zeros([k - 1 for k in d.shape])
    at = np.stack([x, y, z], axis=-1)
    for axis in range(3):
        a, b = (np.take(d, range(*k), axis) for k in ((0, d.shape[axis] - 1), (1, d.shape[axis])))
        cut = (a > 0) != (b > 0)
        p = np.take(at, range(d.shape[axis] - 1), axis).copy()
        p[..., axis] += size * np.clip(np.where(cut, a / np.where(cut, a - b, 1), 0), .05, .95)
        for i in (0, 1):
            for j in (0, 1):
                part = [slice(None)] * 3
                one, two = (k for k in range(3) if k != axis)
                part[one], part[two] = slice(i, d.shape[one] - 1 + i), slice(j, d.shape[two] - 1 + j)
                total += np.where(cut[tuple(part)][..., None], p[tuple(part)], 0)
                n += cut[tuple(part)]
    middle = total / np.maximum(n, 1)[..., None]
    net = []
    for axis in range(3):                                      # and a quad across each edge that is cut
        one, two = (k for k in range(3) if k != axis)
        part = [slice(1, k - 1) for k in d.shape]
        part[axis] = slice(0, d.shape[axis] - 1)
        after = part.copy()
        after[axis] = slice(1, d.shape[axis])
        i = np.argwhere(solid[tuple(part)] != solid[tuple(after)]) + [0 if k == axis else 1 for k in range(3)]
        out = np.where(solid[tuple(i.T)], 1.0, -1.0)
        step = np.eye(3, dtype=int)
        q = [middle[tuple((i - s).T)] for s in (step[one] + step[two], step[two], step[one] * 0, step[one])]
        seen = np.maximum.reduce([k[:, 2] for k in q]) > -1.2                    # and not what lies below the ground
        q, out = [k[seen] for k in q], out[seen]
        towards = np.zeros((len(out), 3))
        towards[:, axis] = out
        # Along the shorter diagonal, or the facets cross the folds.
        turn = (np.linalg.norm(q[0] - q[2], axis=1) > np.linalg.norm(q[1] - q[3], axis=1))[:, None]
        net.append((np.concatenate([np.stack([q[0], q[1], np.where(turn, q[3], q[2])], axis=1), np.stack([np.where(turn, q[1], q[0]), q[2], q[3]], axis=1)]), np.concatenate([towards, towards])))
    p, towards = (np.concatenate(k) for k in zip(*net))
    n = normals(p)
    m.add(p, rounded(p, n * np.where((n * towards).sum(axis=1) < 0, -1, 1)[:, None]), ROCK)


FINE = .85                                                   # how far apart the points of a rock's skin are


def crag(m, rock):
    """A rock: its sides in leaning layers, folded like cloth, its top, skylights and dens."""
    top, rough = top_of(rock), rock.rough
    c = shapely.get_coordinates(shapely.segmentize(rock.outline.simplify(.05).exterior, FINE))[:-1]
    d = np.roll(c, -1, axis=0) - np.roll(c, 1, axis=0)
    n = np.column_stack([-d[:, 1], d[:, 0]]) / np.maximum(np.hypot(*d.T), 1e-9)[:, None]                  # inwards
    base = ground(c)
    high = top(c + n * 1.6)
    away = np.full(len(c), 99.0)                             # how far it is to a skylight: right before one the side must not fall back, or its box hangs in the air
    for x, y, long, wide, turn in rock.glass:
        away = np.minimum(away, shapely.distance(shapely.points(c), shapely.affinity.rotate(box(x - long / 2, y - wide / 2, x + long / 2, y + wide / 2), turn)))
    glazed, deep = away < 2.5, np.clip((away - .3) / 4, .1, 1)
    # The crest goes up and down like teeth, but for the edge right before a skylight.
    x, y = c.T
    teeth = lumps(x / 3.4, y / 3.4, 0, 1) * 1.3 + lumps(x / 1.3, y / 1.3, 0, 9) * .4 - .97
    high = np.where(glazed, high + .3, high + teeth * 3.6 * rough * np.clip((high - base) / 9, .3, 1))
    high = np.maximum(high, base + 1.2)
    rows, reach = [np.column_stack([c + n * .02, np.full(len(c), 46.2)])], np.zeros(len(c))
    tall = (high - base).mean()
    steps = max(round(tall / (FINE * 1.05)), 4)
    for k in range(steps + 1):
        t = k / steps
        z = base - .4 + (high - base + .4) * t + (lumps(x / 2.6, y / 2.6, t * tall / 1.5, 2) - .5) * 1.0 * rough * (0 < t < 1)
        # A ledge here and there, and then steep again.
        reach += (.10 + .52 * np.clip(lumps(x / 4.5, y / 4.5, t * tall / 1.7, 3) * 7 - 3.4, 0, 1)) * rough * (t > 0) * 5 / steps
        folds = (lumps(x / 2.2, y / 2.2, z / 7.0, 4) - .5) * 1.7 + (lumps(x / 1.2, y / 1.2, z / 3.0, 5) - .5) * .8 + (lumps(x / .8, y / .8, z / .9, 8) - .5) * .22
        rows.append(np.column_stack([c + n * (deep * (reach + np.maximum(folds, -.45) * rough * min(t * 3, 1)))[:, None], z]))
    ring = [np.concatenate([r, r[:1]]) for r in rows]
    e = np.diff(ring[0][:, :2], axis=0)
    sheet(m, ring, rock.finish, np.column_stack([e[:, 1], -e[:, 0]]) / np.maximum(np.hypot(*e.T), 1e-9)[:, None])
    # The top.
    rim = rows[-1]
    inside = Polygon(rim[:, :2]).buffer(0)
    x0, y0, x1, y1 = inside.bounds
    x, y = np.meshgrid(np.arange(x0, x1, FINE * 1.35), np.arange(y0, y1, FINE * 1.2))
    q = np.column_stack([(x + (np.arange(len(x)) % 2 * FINE * .68)[:, None]).ravel(), y.ravel()])
    q += np.column_stack([luck(q, 41) - .5, luck(q, 42) - .5]) * FINE * .5
    q = q[shapely.contains_xy(inside.buffer(-.6 * FINE), *q.T)]
    flat = np.zeros(len(q), bool)
    for x, y, long, wide, turn in rock.glass:
        flat |= shapely.distance(shapely.points(q), shapely.affinity.rotate(box(x - long / 2, y - wide / 2, x + long / 2, y + wide / 2), turn)) < 1.6
    rise = ((lumps(q[:, 0] / 3.2, q[:, 1] / 3.2, 0, 6) - .5) * 2.3 + (lumps(q[:, 0] / 1.4, q[:, 1] / 1.4, 0, 43) - .5) * .7) * rough if len(q) else 0
    p = np.concatenate([rim, np.column_stack([q, top(q) + np.where(flat, 0, rise)])]) if len(q) else rim
    t = p[Delaunay(p[:, :2]).simplices]
    t = t[shapely.contains_xy(inside, *t[..., :2].mean(axis=1).T)]
    facets(m, t, rock.finish, np.tile([0, 0, 1.0], (len(t), 1)))
    for x, y, long, wide, turn in rock.glass:
        skylight(m, (x, y), long, wide, turn, float(top([(x, y)])[0]))
    for x, y, turn in rock.dens:
        den(m, (x, y), turn)


def frame_at(q, turn, z=0.0):
    a = math.radians(turn)
    return Frame((*q, z), (math.cos(a), math.sin(a), 0))


def skylight(m, q, long, wide, turn, z):
    """A flat box of glass, in panes of about 3 m."""
    g = shapely.affinity.rotate(box(q[0] - long / 2, q[1] - wide / 2, q[0] + long / 2, q[1] + wide / 2), turn)
    solid(m, g, z - 1.6, z + .42, ALUMINIUM)
    n = max(round(long / 3), 1)
    for k in range(n):
        pane = shapely.affinity.rotate(box(q[0] - long / 2 + (k + .04) * long / n, q[1] - wide / 2 + .1, q[0] - long / 2 + (k + .96) * long / n, q[1] + wide / 2 - .1), turn, origin=tuple(q))
        lid(m, pane, z + .45, PANE)


def solid(m, g, z0, z1, finish, roof=None):
    """A shape with upright walls and a flat top."""
    for g in shapely.get_parts(g):
        g = orient(g)
        for ring in (g.exterior, *g.interiors):
            c = np.array(ring.coords)
            for a, b in zip(c[:-1], c[1:]):
                d = b - a
                if np.hypot(*d) > 1e-4:
                    m.quads([[(*a, z0), (*b, z0), (*b, z1), (*a, z1)]], [np.array([d[1], -d[0], 0]) / np.hypot(*d)], finish)
        lid(m, g, z1, finish if roof is None else roof)


def den(m, q, turn, wide=1.7, high=2.1):
    """The door of a den: dark, in a rough frame that stands out of the rock."""
    z = float(floor_at([np.array(q) + 1.0 * np.array([math.cos(math.radians(turn)), math.sin(math.radians(turn))])])[0])
    F = frame_at(q, turn, z)
    m.relief(F, box(-wide / 2, -.3, wide / 2, high), .1, .42, DARK, sides=False)
    whole = Polygon([(-wide / 2 - .7, -.5), (wide / 2 + .8, -.5), (wide / 2 + .55, high * .7), (wide / 2 + .2, high + .75), (-wide / 2 + .3, high + .95), (-wide / 2 - .45, high + .3)])
    m.relief(F, whole.difference(box(-wide / 2, -1, wide / 2, high)), -1.6, .75, ROCK)


def house(m, h):
    """A house with walls like the rocks, their ragged edge higher than the roof."""
    c = shapely.get_coordinates(shapely.segmentize(orient(h.outline).exterior, FINE))[:-1]
    d = np.roll(c, -1, axis=0) - np.roll(c, 1, axis=0)
    n = np.column_stack([-d[:, 1], d[:, 0]]) / np.maximum(np.hypot(*d.T), 1e-9)[:, None]
    base = ground(c)
    x, y = c.T
    rim = h.top + .2 + 1.3 * np.clip(lumps(x / 3.0, y / 3.0, 0, 7) * 1.2 - .1, 0, 1) + .3 * lumps(x / 1.1, y / 1.1, 0, 2)
    rows = [np.column_stack([c, base - 3.2])]
    for t in np.linspace(0, 1, 7):
        z = base - .3 + (rim - base + .3) * t
        folds = lumps(x / 2.2, y / 2.2, z / 6.0, 8) * .75 + lumps(x / .9, y / .9, z / 1.6, 50) * .2 + .24 * t
        rows.append(np.column_stack([c + n * folds[:, None] * (t > 0), z]))
    roof = orient(h.outline).buffer(-1.25, join_style="mitre")
    inner = shapely.get_coordinates(shapely.line_interpolate_point(roof.exterior, shapely.line_locate_point(roof.exterior, shapely.points(c + n * 1.25))))
    rows += [np.column_stack([inner, rim - .1]), np.column_stack([inner, np.full(len(c), h.top)])]
    ring = [np.concatenate([r, r[:1]]) for r in rows]
    e = np.diff(ring[0][:, :2], axis=0)
    out = np.column_stack([e[:, 1], -e[:, 0]]) / np.maximum(np.hypot(*e.T), 1e-9)[:, None]
    sheet(m, ring[:-2], ROCK, out)
    sheet(m, ring[-3:-1], ROCK, np.zeros_like(out))
    sheet(m, ring[-2:], ROCK, -out)
    lid(m, roof, h.top, CONCRETE)
    a = math.radians(h.turn)
    u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    if h.glass:
        along, across = h.glass
        long, wide = (h.long - 3.2) / along, (h.wide - 2.6) / across
        for i in range(along):
            for j in range(across):
                q = np.array(h.middle) + u * ((i - (along - 1) / 2) * long) + v * ((j - (across - 1) / 2) * wide)
                skylight(m, tuple(q), long * .72, max(wide * .7, 1.2), h.turn, h.top)
    for x, side in h.dens:
        q = np.array(h.middle) + u * x + v * side * (h.wide / 2 - .1)
        den(m, tuple(q), h.turn + 90 * side, 1.3, 2.1)


# --- The gate, the restaurant and other plain buildings ------------------------------------------------------------------------------------

def pavilion(m, g, top, windows=True):
    """Pale walls, a flat roof with an edge, wide windows."""
    g = orient(g)
    c = np.array(g.exterior.coords)
    low = float(ground(c).min())
    for a, b in zip(c[:-1], c[1:]):
        d = b - a
        long = float(np.hypot(*d))
        if long < .05:
            continue
        F = Frame((*((a + b) / 2), 0), (d[1] / long, -d[0] / long, 0))
        holes = []
        if windows and long > 2.5:
            n = max(int(long / 2.6), 1)
            holes = [box(-long / 2 + (k + .16) * long / n, low + 1.0, -long / 2 + (k + .84) * long / n, min(low + 2.5, top - .6)) for k in range(n)]
        m.relief(F, box(-long / 2, low - 1.2, long / 2, top).difference(shapely.union_all(holes) if holes else Polygon()), -.22, 0, PAINT)
        for h in holes:
            m.relief(F, h, -.25, -.2, GLASS, sides=False)
            m.relief(F, h.difference(h.buffer(-.07)), -.2, -.1, PAINT)
    solid(m, g.buffer(.3, join_style="mitre"), top, top + .32, CONCRETE)
    lid(m, g.buffer(.3, join_style="mitre"), top, CONCRETE, up=False)


def canopy(m, c, middle):
    """An entrance: the flat roof with the zoo's name, its columns, what parts the queues, and the railings from the cabins to the fence. middle: where the name stands along the front."""
    z, top = float(ground([c.middle])[0]), c.low + 1.0
    solid(m, zoo.rect(c.middle, c.long, c.wide, c.turn), c.low, top, PAINT, CONCRETE)
    lid(m, zoo.rect(c.middle, c.long, c.wide, c.turn), c.low, PAINT, up=False)
    solid(m, zoo.rect(c.middle, c.long - 5, c.wide - 3.2, c.turn), top, top + .7, PAINT, CONCRETE)
    F = Frame((*c.at(0, c.wide / 2), 0), (*c.v, 0))
    m.relief(F, box(-c.long / 2 + .4, c.low + .15, c.long / 2 - .4, c.low + .85), 0, .03, CONCRETE, sides=False)
    letters(m, F, "PARC ZOOLOGIQUE", middle, c.low + .2, .62, .05, IRON)
    free = c.long / 2 - c.cabin
    n = max(round(2 * free / 3.5), 2)
    for k, s in enumerate(np.linspace(-free, free, n + 1)):
        for t in (-c.wide / 2 + .7, c.wide / 2 - .7):
            m.lathe((*c.at(s, t), 0), [(.17, z - .4), (.17, c.low)], 10, PAINT)
        if 0 < k < n:
            solid(m, zoo.rect(c.at(s, 0), .5, 3.4, c.turn), z - .3, z + 1.05, PAINT, WOOD)


def railings(c):
    """From the front corners of the cabins to where the fence begins."""
    ends = shapely.get_coordinates(zoo.HERE.exterior.intersection(c.opening().exterior))
    return [(c.at(s * c.long / 2, c.wide / 2 - .3), min(ends, key=lambda q: math.dist(q, c.at(s * c.long / 2, c.wide / 2)))) for s in (-1, 1)]


def railing(m, a, b, high=2.2):
    """Iron bars between two rails."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long = math.dist(a, b)
    q = a + (b - a) * np.linspace(0, 1, max(round(long / .13), 2))[:, None]
    z, n = ground(q), np.array([b[1] - a[1], a[0] - b[0]]) / long
    for k, (p, y) in enumerate(zip(q, z)):
        m.lathe((*p, 0), [(.03 if k % 16 == 0 else .011, y - .1), (.03 if k % 16 == 0 else .011, y + high)], 4, IRON)
    for h in (.15, high - .2):
        for s in (-1, 1):
            m.quads([[(*(a + n * .02 * s), z[0] + h), (*(b + n * .02 * s), z[-1] + h), (*(b + n * .02 * s), z[-1] + h + .05), (*(a + n * .02 * s), z[0] + h + .05)][::s]], [np.array([*(n * s), 0])], IRON)


def entrances(m):
    canopy(m, zoo.WEST, -9.4)
    canopy(m, zoo.BACK, 0.0)
    # Two round ticket offices before the main one, each in the arms of a low wall.
    for s, t in ((13.4, 8.5), (-14.3, 9.6)):
        q = zoo.WEST.at(s, t)
        z = float(ground([q])[0])
        m.lathe((*q, 0), [(1.5, z - .5), (1.5, z + 1.0)], 20, PAINT)
        m.lathe((*q, 0), [(1.42, z + 1.0), (1.42, z + 2.3)], 20, GLASS)
        m.lathe((*q, 0), [(1.5, z + 2.3), (2.1, z + 2.35), (2.1, z + 2.65), (.05, z + 2.7)], 20, PAINT)
        a = np.radians(zoo.WEST.turn + 90 + np.linspace(-70, 70, 15))
        arm = LineString(q + 3.8 * np.column_stack([np.cos(a), np.sin(a)])).buffer(.2, cap_style="flat")
        solid(m, arm, z - .4, z + .95, PAINT, CONCRETE)


def restaurant(m):
    """Some hundred tables under parasols."""
    r = np.random.default_rng(1983)
    room = zoo.TERRACE.buffer(-1.0)
    n = 0
    for x in np.arange(193, 214, 2.35):
        for y in np.arange(214, 251, 2.35):
            q = np.array([x, y]) + r.uniform(-.25, .25, 2)
            if not room.contains(Point(q)) or 223 < y < 226.5:
                continue
            z = float(ground([q])[0])
            m.lathe((*q, 0), [(1.12, z + 2.15), (.03, z + 2.62)], 8, CANVAS if r.random() < .72 else SCARLET, True, r.uniform(0, 1))
            m.lathe((*q, 0), [(1.12, z + 2.02), (1.12, z + 2.15)], 8, CANVAS, True)
            m.lathe((*q, 0), [(.03, z), (.03, z + 2.5)], 4, IRON)
            m.lathe((*q, 0), [(.42, z + .72), (.42, z + .75), (.02, z + .755)], 8, PAINT)
            n += 1
    return n


def terrace_roof(m):
    """The flat terrace in the middle of the horseshoe, 7 m up, with its oval well."""
    g = Polygon([(318, 456.8), (318, 440), (321, 437.8), (324.3, 431.8), (330, 428.8), (336, 430.3), (340.2, 434.8), (342.7, 441), (342.7, 456.8)])
    well = shapely.affinity.scale(Point(331, 443).buffer(1, quad_segs=6), 4.6, 8.2)
    solid(m, g.difference(well), 48.5, 58.0, ROCK, CONCRETE)
    solid(m, g.difference(g.buffer(-.4)), 57.9, 58.9, ROCK)
    solid(m, well.buffer(.35).difference(well), 57.9, 58.8, ROCK)
    lid(m, well, 50.6, SAND)
    return well


def build(name, homes, survey, part=0):
    """What bake.make_landmark asks for: triangles, normals, finishes, the ground they cover, the houses they replace. The ground stays as it is and none of today's houses is left, so the last two are empty."""
    m = Model()
    yards, rocks, houses = PARTS[name]
    for k in yards:
        yard(m, k)
    for k in rocks:
        crag(m, ROCKS[k])
    for k in houses:
        house(m, HOUSES[k])
    for g, top, whose in zoo.pavilions():
        if whose == name:
            pavilion(m, g, top)
    if name == "zoo_gate":
        entrances(m)
        for c in (zoo.WEST, zoo.BACK):
            for a, b in railings(c):
                railing(m, a, b)
    if name == "zoo_lawn":
        restaurant(m)
    if name == "zoo_horseshoe":
        terrace_roof(m)
    p, n, f = (np.concatenate(q) for q in (m.p, m.n, m.f))
    ok = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-7
    p, n, f = p[ok], n[ok], f[ok]
    rock = f == ROCK
    if rock.any():
        n[rock] = rounded(p[rock], n[rock, 0])
    return p + [*ORIGIN, 0.0], n, f, Polygon(), []


def floor_triangles():
    """What one stands on in the enclosures, for the heights: triangles in Lambert 93. In water one stands on its bed."""
    out = [np.zeros((0, 3, 3))]
    for name in YARDS:
        for f, z, finish, _ in floors_of(name):
            t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(f))).reshape(-1, 4, 2)[:, :3]
            high = bed(z, finish)(t.reshape(-1, 2)).reshape(-1, 3)
            out.append(np.dstack([t, high]))
    return np.concatenate(out) + [*ORIGIN, 0.0]


def shown(kind, area):
    """The kinds of ground for the plan, the colour from afar and the sound of steps, with the floors of the enclosures: gravel, lawn and water. kind: levels.kind of a sheet."""
    if not zoo.WHOLE.intersects(box(*area)):
        return kind
    kind = kind.copy()
    where = {POOL: G.WATER, TURF: G.GARDEN}
    for name in YARDS:
        for f, _, finish, _ in floors_of(name):
            f = shapely.affinity.translate(f, *ORIGIN)
            x0, y0, x1, y1 = f.bounds
            c = slice(max(int((x0 - area[0]) * 2), 0), max(int((x1 - area[0]) * 2) + 1, 0))
            r = slice(max(int((area[3] - y1) * 2), 0), max(int((area[3] - y0) * 2) + 1, 0))
            part = kind[r, c]
            if part.size:
                row, col = np.indices(part.shape)
                part[shapely.contains_xy(f, area[0] + (c.start + col) / 2 + .25, area[3] - (r.start + row) / 2 - .25)] = where.get(finish, G.PATH)
    return kind


def low(triangles):
    """Which triangles of the landmarks (Lambert 93) are floors and moats of the zoo: they are no buildings on the plan."""
    q = triangles.reshape(-1, 3)[:, :2]
    inside = shapely.contains_xy(zoo.WHOLE, *q.T)
    out = np.zeros(len(q), bool)
    out[inside] = triangles.reshape(-1, 3)[inside, 2] < ground(q[inside] - ORIGIN) + 1.4
    return out.reshape(-1, 3).all(axis=1)


def walks(name):
    """What stops people and cars, as quads in Lambert 93: floors, the walls between them, parapets, rocks and houses."""
    yards, rocks, houses = PARTS[name]
    m, out = Model(), [np.zeros((0, 4, 3))]
    quad = lambda a, b, z0, z1: out.append(np.array([[(*a, z0[0]), (*b, z0[1]), (*b, z1[1]), (*a, z1[0])]]))
    for k in yards:
        for f, z, finish, _ in floors_of(k):
            t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(f))).reshape(-1, 4, 2)[:, :3]
            high = bed(z, finish)(t.reshape(-1, 2)).reshape(-1, 3)
            p = np.dstack([t, high])
            out.append(p[:, [0, 1, 2, 2]])
        for (a, b), low, high, above, below, _ in sides(k):
            quad(a, b, low - .8, high)
        for q, tops, way in parapets(k):
            o, g = q + way * .44, ground(q)
            for i in range(len(q) - 1):
                quad(q[i], q[i + 1], g[i:i + 2] - .3, g[i:i + 2] + tops[i:i + 2])
                quad(o[i], o[i + 1], g[i:i + 2] - .3, g[i:i + 2] + tops[i:i + 2])
                out.append(np.array([[(*q[i], g[i] + tops[i]), (*q[i + 1], g[i + 1] + tops[i + 1]), (*o[i + 1], g[i + 1] + tops[i + 1]), (*o[i], g[i] + tops[i])]]))
        for line in YARDS[k].fences:
            q = shapely.get_coordinates(shapely.segmentize(LineString(line), 8.0))
            z = floor_at(q)
            for i in range(len(q) - 1):
                quad(q[i], q[i + 1], z[i:i + 2] - .3, z[i:i + 2] + 1.3)
    for k in rocks:
        crag(m, ROCKS[k])
    for k in houses:
        house(m, HOUSES[k])
    for g, top, whose in zoo.pavilions():
        if whose == name:
            solid(m, g, float(ground(shapely.get_coordinates(g)).min()) - 1.0, top + .3, PAINT)
    if name == "zoo_horseshoe":
        lid(m, terrace_roof(m), 57.9, SAND)                    # nobody falls into the well
    if name == "zoo_gate":
        entrances(m)
        for c in (zoo.WEST, zoo.BACK):
            for a, b in railings(c):
                quad(a, b, ground([a, b]) - .3, ground([a, b]) + 2.2)
    if m.p:
        p = np.concatenate(m.p)
        size = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / 2
        p = p[size > .04]
        out.append(p[:, [0, 1, 2, 2]])
    return np.concatenate(out) + [*ORIGIN, 0.0]


if __name__ == "__main__":
    # A quick look without a bake: python zoo.py FILE.npz writes all triangles.
    import sys
    out = [build(k, [], {}) for k in PARTS]
    print({k: len(p) for k, (p, *_) in zip(PARTS, out)}, {k: len(walks(k)) for k in PARTS})
    if sys.argv[1:]:
        np.savez(sys.argv[1], p=np.concatenate([p for p, *_ in out]) - [*ORIGIN, 0], n=np.concatenate([q[1] for q in out]), f=np.concatenate([q[2] for q in out]))
