"""Looks at the finished map for faults of the famous buildings that no picture of a single model shows. Run it after a bake; it changes nothing.

    python tools/paris/landmark_check.py houses [SHEET...]     ordinary houses that still stand inside a model, and slabs before its walls
    python tools/paris/landmark_check.py holes [SHEET...]      places on land with neither ground nor a building: one looks through them at the water below the city
    python tools/paris/landmark_check.py feet [NAME...]        walls that end above the ground
    python tools/paris/landmark_check.py floating [NAME...]    pieces that touch the ground nowhere, and small monuments that stand too high or too low
    python tools/paris/landmark_check.py inside [NAME...]      models that one can look into: a side without a wall shows the inside of the wall behind it
    python tools/paris/landmark_check.py heights [NAME...]     models that are higher or lower than the laser scan has them, or stand beside their place

Without a sheet or a name it goes through all of them: 2 to 8 minutes on six cores, 1 to 2 GB each (N=3 in the environment for fewer). Not beside a bake.

How to read the lists. Not every line is a fault:
- houses: many a church really is built against its neighbours. What was built after 1984 goes into LATER (ground.py and its tables), what stands in the way for no reason is part of the landmark: into its ids.
- holes: arches have a paving of their own that is not counted, and beyond the edge of the map nothing is missing.
- feet: porches, arches and terraces hang above the ground on purpose. A length that is as good as the whole outline means a wrong height in PLACES.
- floating: what hangs on an ordinary house (awnings, the statues on its roof), and the lamps of a bridge. Everything else is wrong: until 2026-12-30 the guns before the Invalides hung 2 m up in the air, and Pasteur 1.4 m.
  "off by": the fourth number in PLACES is not the height of the ground there. On a slope, or on a terrace of its own, that can be right.
- inside: a few m² in the corners of a large roof are nothing. closing.py mends the usual cases by itself. Bridges and the zoo are left out, unless one names them: they are open where nobody gets to.
- heights: takes 10 s for all. The scan is of today: what was built, torn down or covered by trees since 1984 is listed too, and it misses the tips of steeples and shows light wells that a model roofs over. "too high" and "too low" say what the
  model is, "better by" where it would fit better (m to the east and to the north). On 2026-12-30 it found a church 3 m beside its place, a tower 27 m too low and a town hall with a storey too many. Look at the script's own notes first: some models leave out a storey
  on purpose, because it was added later (the town hall of Saint-Mandé, the Théâtre des Champs-Élysées).
"""
import functools
import math
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import shapely
from scipy import ndimage
from scipy.spatial import cKDTree

import bake
import sources
import walks

WORKERS = int(os.environ.get("N", 6))
CLOSE = 0.6                            # a house nearer than this to a model may be in its way
SOLID = -0.12                          # how much a face must look away from the eye to count as its inside


def game(x, y):
    return "%8.1f %8.1f" % (x - 652000, 6861800 - y)


def landmarks_of(area):
    """The famous buildings whose box touches an area: [(name, what the bake kept of it, its plans)]."""
    out = []
    for _, name in bake.to_build():
        kept = bake.load("landmarks/%s.box" % name)
        if area.intersects(shapely.box(*kept["box"])):
            out.append((name, bake.load("landmarks/" + name), list(kept["plans"])))
    return out


def replaced(found):
    """The ground plans of the houses that these models take the place of, as one shape."""
    houses = [h for _, f, _ in found for _, hs, _ in f["floors"] for h in hs]
    return shapely.union_all(houses) if houses else shapely.Polygon()


def names(what):
    """All models. Bridges and the enclosures of the zoo are open where nobody gets to."""
    return sorted({name for module, name in bake.to_build() if what != "inside" or module not in (bake.BR, bake.ZR)})


# --- Whole sheets --------------------------------------------------------------------------------

def houses(sheet):
    """Ordinary houses of a sheet that share more than 1 m² with a model, and thin ones that touch it."""
    mine = shapely.box(*bake.core(*sheet))
    found = landmarks_of(mine.buffer(5))
    zone = replaced(found)
    walls = [g.buffer(.3) for _, f, _ in found for g in f.get("against", ())]
    walls = shapely.union_all(walls) if walls else shapely.Polygon()
    out = []
    B = bake.load("buildings", *sheet)["buildings"]
    gone = {k for k, h in enumerate(B) if h["poly"].intersects(zone) and h["poly"].intersection(zone).area > .5 * h["poly"].area}
    gone |= set(bake.slabs_of(B, shapely.STRtree([h["poly"] for h in B]), gone, [(name, q) for name, f, _ in found for q in f["floors"]]))
    for k, h in enumerate(B):
        p = h["poly"]
        if k in gone or not mine.contains(p.representative_point()):
            continue
        thin = p.buffer(-.9).is_empty
        for name, _, plans in found:
            for plan in plans:
                if p.distance(plan) < CLOSE:
                    common = p.intersection(plan).difference(walls)
                    much = common.buffer(-.25).area
                    if much > 1 or thin:
                        c = (common if much > 1 else p).representative_point()
                        out.append((much, "%7.1f m2 of %7.1f, %5.1f m high %-5s %-26s at %s  %d_%d" % (much, p.area, h["eave"] - h["base"], "slab" if thin else "", name, game(c.x, c.y), *sheet)))
    return out


def holes(sheet):
    """Places of a sheet that nothing covers."""
    mine = shapely.box(*bake.core(*sheet))
    frame = mine.buffer(1)
    triangles = shapely.polygons(bake.load("terrain", *sheet)["pos"][:, :, :2])
    triangles = triangles[shapely.intersects(triangles, mine) & (shapely.area(triangles) > 1e-4)]
    found = landmarks_of(frame)
    zone = replaced(found)
    cover = [shapely.union_all(shapely.buffer(triangles, .02, join_style="mitre")), zone.buffer(.05)]
    cover += [plan.buffer(.5) for _, _, plans in found for plan in plans]
    for h in bake.load("buildings", *sheet)["buildings"]:
        p = h["poly"]
        if p.intersects(frame) and not (p.intersects(zone) and p.intersection(zone).area > .5 * p.area):
            cover.append(p.buffer(.05))
    rest = mine.intersection(bake.OUTLINE).difference(shapely.union_all(cover)).buffer(-.12).buffer(.12)
    levels = bake.load("levels", *sheet)
    out = []
    for g in shapely.get_parts(rest):
        c = g.representative_point()
        if g.area > 1.5 and levels.kind[int((levels.y1 - c.y) * 2), int((c.x - levels.x0) * 2)] != bake.G.WATER:             # two pixels to the metre
            out.append((g.area, "%7.1f m2 at %s  %d_%d" % (g.area, game(c.x, c.y), *sheet)))
    return out


# --- Single models -------------------------------------------------------------------------------

def triangles_of(name):
    """What of a landmark is drawn from close by, in Lambert 93, and its box."""
    f = bake.load("landmarks/" + name)
    out = []
    for corner, mesh, seen in f["meshes"]:
        if seen[0] <= 0:
            q = (np.asarray(mesh[0], float) + corner)[np.asarray(mesh[-1]).reshape(-1, 3)][:, ::-1]             # Godot counts the corners the other way round
            out.append(np.stack([q[..., 0] + 652000, 6861800 - q[..., 2], q[..., 1] + 28], -1))
    t = np.concatenate(out) if out else np.zeros((0, 3, 3))
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) / 2
    area = np.linalg.norm(n, axis=1)
    ok = area > 1e-6
    return f, t[ok], n[ok] / area[ok, None], area[ok]


def feet(name):
    """Walks along the outline of its plan, half a metre outside, and compares the ground there with the lowest point of the walls within 0.8 m."""
    f, t, n, area = triangles_of(name)
    upright = np.abs(n[:, 2]) < .3
    t = t[upright]
    out, along = [], []
    for shape, _, _ in f["floors"]:
        for g in shapely.get_parts(shape):
            g = shapely.geometry.polygon.orient(g, 1.0)
            for ring in (g.exterior, *g.interiors):
                if ring.length >= 3:
                    s = np.arange(.25, ring.length, .5)
                    p = shapely.get_coordinates(shapely.line_interpolate_point(ring, s))
                    d = shapely.get_coordinates(shapely.line_interpolate_point(ring, (s + .05) % ring.length)) - p
                    size = np.linalg.norm(d, axis=1)
                    ok = size > 1e-3
                    d = d[ok] / size[ok, None]
                    along.append(p[ok])
                    out.append(p[ok] + .5 * np.stack([d[:, 1], -d[:, 0]], -1))
    if not len(t) or not out:
        return []
    along, out = np.concatenate(along), np.concatenate(out)
    ground = walks.Ground(bake.OUT).at(np.stack([out[:, 0] - 652000, 6861800 - out[:, 1]], -1)) + 28
    top = np.nanmax(ground) + 4
    t = t[t[:, :, 2].min(axis=1) < top]
    edges = []
    for u, v in ((0, 1), (1, 2), (2, 0)):
        a, b = t[:, u], t[:, v]
        count = np.clip(np.ceil(np.linalg.norm(b - a, axis=1) / .3), 1, 400).astype(int) + 1
        i = np.repeat(np.arange(len(t)), count)
        share = (np.arange(len(i)) - np.repeat(np.cumsum(count) - count, count)) / (count[i] - 1)
        edges.append(a[i] + share[:, None] * (b - a)[i])
    edges = np.concatenate(edges)
    edges = edges[edges[:, 2] < top]
    if not len(edges):
        return []
    near = cKDTree(edges[:, :2]).query_ball_point(along, .8)
    hang = np.array([edges[i, 2].min() if len(i) else np.nan for i in near]) - ground
    gap = (hang > .05) & (hang < 1.2)                      # more than that is an arch or a porch
    if gap.sum() < 4:
        return []
    w = int(np.argmax(np.where(gap, hang, -1)))
    return [(gap.sum() * .5, "%7.1f m of %7.1f %-26s worst at %s: %.2f m" % (gap.sum() * .5, len(along) * .5, name, game(*out[w]), hang[w]))]


def floating(name):
    """Draws the model from above in squares of 0.3 m. Squares that hang together are a piece, and one of its squares must touch the ground."""
    f, t, n, area = triangles_of(name)
    if not len(t):
        return []
    size, ground = .3, walks.Ground(bake.OUT)
    at = lambda q: ground.at(np.stack([q[:, 0] - 652000, 6861800 - q[:, 1]], -1)) + 28
    count = np.clip(np.ceil(np.maximum(np.linalg.norm(t[:, 1] - t[:, 0], axis=1), np.linalg.norm(t[:, 2] - t[:, 0], axis=1)) / .2), 1, 400).astype(int)
    points = []
    for k in np.unique(count):
        u, v = (q.ravel() / k for q in np.meshgrid(np.arange(k + 1), np.arange(k + 1)))
        u, v = u[u + v < 1 + 1e-9], v[u + v < 1 + 1e-9]
        q = t[count == k]
        points.append((q[:, None, 0] + u[None, :, None] * (q[:, None, 1] - q[:, None, 0]) + v[None, :, None] * (q[:, None, 2] - q[:, None, 0])).reshape(-1, 3))
    points = np.concatenate(points)
    square = np.floor(points[:, :2] / size).astype(int)
    corner = square.min(axis=0)
    square -= corner
    low = np.full(square.max(axis=0) + 1, np.inf)
    np.minimum.at(low, (square[:, 0], square[:, 1]), points[:, 2])
    piece, many = ndimage.label(np.isfinite(low), np.ones((3, 3)))
    has = np.argwhere(piece)
    of, middle = piece[has[:, 0], has[:, 1]], (has + corner + .5) * size
    hang = ndimage.minimum(low[has[:, 0], has[:, 1]] - at(middle), of, np.arange(1, many + 1))
    out = []
    for k in np.flatnonzero(hang > .05):
        q = middle[of == k + 1]
        out.append((len(q) * size ** 2, "%7.1f m2 of %-26s at %s: %.2f m above the ground" % (len(q) * size ** 2, name, game(*q.mean(axis=0)), hang[k])))
    module = next(m for m, k in bake.to_build() if k == name)
    level = (getattr(module, "PLACES", {}).get(name) or ())[3:4] if module is not bake.BR and isinstance(getattr(module, "PLACES", {}), dict) else ()
    plan = shapely.union_all([s for s, _, _ in f["floors"]]) if f["floors"] else shapely.Polygon()
    if level and isinstance(level[0], (int, float)) and 0 < plan.area < 200:
        around = at(shapely.get_coordinates(shapely.segmentize(plan.convex_hull.buffer(1.5).exterior, 1)))
        off = level[0] - float(np.median(around))
        if abs(off) > .25:
            out.append((abs(off) / 100, "off by %5.2f m: %-26s at %s, the ground there from %.1f to %.1f m" % (off, name, game(plan.centroid.x, plan.centroid.y), around.min(), around.max())))
    return out


@functools.lru_cache(maxsize=6)
def houses_of(i, j):
    """The ordinary houses of a sheet: outlines, a tree of them and the heights of their ridges."""
    B = bake.load("buildings", i, j)["buildings"]
    P = np.array([h["poly"] for h in B], dtype=object)
    return P, shapely.STRtree(P), np.array([h["eave"] + h["rise"] for h in B])


def inside(name):
    """Looks at a model from twelve sides, a little from above, and adds up what it sees of the inner side of walls. What a neighbour covers doesn't count."""
    f, t, n, area = triangles_of(name)
    if not len(t):
        return []
    random = np.random.default_rng(1)
    pixel = float(np.clip(math.sqrt(area.sum()) / 260, .22, 1.2))
    i = np.repeat(np.arange(len(t)), np.maximum(1, random.poisson(area * 4.5 / pixel ** 2)))
    u, v = random.random((2, len(i)))
    over = u + v > 1
    u[over], v[over] = 1 - u[over], 1 - v[over]
    p = t[i, 0] + u[:, None] * (t[i, 1] - t[i, 0]) + v[:, None] * (t[i, 2] - t[i, 0])
    middle = p.mean(axis=0)
    p -= middle
    lo, hi = t.reshape(-1, 3).min(axis=0), t.reshape(-1, 3).max(axis=0)
    box = shapely.box(lo[0] - 4, lo[1] - 4, hi[0] + 4, hi[1] + 4)
    zone = replaced([(name, f, [])])
    neighbours = []
    for sheet in bake.SHEETS:
        if box.intersects(shapely.box(*bake.core(*sheet))):
            P, tree, ridge = houses_of(*sheet)
            for k in tree.query(box).tolist():
                if P[k].intersection(zone).area < .5 * P[k].area:
                    neighbours.append((P[k].buffer(.6), ridge[k] + .8))
                    shapely.prepare(neighbours[-1][0])
    worst = (0.0, 0, None)
    tilt = math.radians(14)
    for turn in range(0, 360, 30):
        a = math.radians(turn)
        eye = np.array([math.cos(a) * math.cos(tilt), math.sin(a) * math.cos(tilt), math.sin(tilt)])
        right = np.array([-math.sin(a), math.cos(a), 0.0])
        faces = n[i] @ eye
        x, y = ((p @ right) / pixel).astype(int), ((p @ np.cross(eye, right)) / pixel).astype(int)
        x, y = x - x.min() + 1, y - y.min() + 1
        across, down = x.max() + 2, y.max() + 2
        order = np.argsort(p @ eye + np.where(faces > 0, .12, 0))      # of two faces in the same place the one that looks here
        seen = np.full(across * down, -1)
        seen[y[order] * across + x[order]] = order
        back = ((seen >= 0) & (np.where(seen >= 0, faces[seen], 0) < SOLID)).reshape(down, across)
        back &= np.roll(back, 1, 0) & np.roll(back, -1, 0) & np.roll(back, 1, 1) & np.roll(back, -1, 1)
        q = p[seen[back.ravel()]] + middle
        free = np.ones(len(q), bool)
        for step in (.4, 1.6, 3.5):
            for shape, top in neighbours:
                free &= ~((q[:, 2] + eye[2] * step < top) & shapely.contains_xy(shape, q[:, 0] + eye[0] * step, q[:, 1] + eye[1] * step))
        if free.sum() * pixel ** 2 > worst[0]:
            worst = (free.sum() * pixel ** 2, turn, np.median(q[free], axis=0))
    if worst[0] < 1.5:
        return []
    return [(worst[0], "%7.1f m2 %-26s seen from %3d degrees (from the east to the north), at %s, %.1f m high" % (worst[0], name, worst[1], game(*worst[2][:2]), worst[2][2] - lo[2]))]


def heights(name):
    """Draws the model from above in squares of 1 m and compares its top with the scan of the surface, half a metre to each side."""
    f, t, n, area = triangles_of(name)
    plan = shapely.union_all([g for g, _, _ in f["floors"]]) if f["floors"] else shapely.Polygon()
    if not len(t) or plan.area < 40:
        return []
    x0, y0, x1, y1 = (int(v) for v in np.add(np.round(plan.bounds), (-6, -6, 6, 6)))
    t = t[np.abs(n[:, 2]) > .05]
    count = np.clip(np.ceil(np.maximum(np.linalg.norm((t[:, 1] - t[:, 0])[:, :2], axis=1), np.linalg.norm((t[:, 2] - t[:, 0])[:, :2], axis=1)) / .7), 1, 200).astype(int)
    top = np.full((x1 - x0, y1 - y0), -np.inf)
    for k in np.unique(count):
        u, v = (q.ravel() / k for q in np.meshgrid(np.arange(k + 1), np.arange(k + 1)))
        u, v = u[u + v < 1 + 1e-9], v[u + v < 1 + 1e-9]
        every = t[count == k]
        for q in np.array_split(every, max(1, len(every) * len(u) // 2000000)):
            p = (q[:, None, 0] + u[None, :, None] * (q[:, None, 1] - q[:, None, 0]) + v[None, :, None] * (q[:, None, 2] - q[:, None, 0])).reshape(-1, 3)
            i, j = np.floor(p[:, 0]).astype(int) - x0, np.floor(p[:, 1]).astype(int) - y0
            ok = (i >= 0) & (j >= 0) & (i < x1 - x0) & (j < y1 - y0)
            np.maximum.at(top, (i[ok], j[ok]), p[ok, 2])
    scan = sources.heights("MNT", (x0, y0, x1, y1)) + np.nan_to_num(sources.heights("MNH", (x0, y0, x1, y1)))
    low, high = (kind(edge(scan[::-1].T, 3).reshape(x1 - x0, 2, y1 - y0, 2), axis=(1, 3)) for kind, edge in ((np.min, ndimage.minimum_filter), (np.max, ndimage.maximum_filter)))
    x, y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5, indexing="ij")
    mine = shapely.contains_xy(plan.buffer(-1.2), x, y) & np.isfinite(top) & np.isfinite(low)
    if mine.sum() < 25:
        return []

    def off(dx, dy):
        """How far each square is above (or below) what the scan has, if the model stood dx, dy further."""
        i, j = np.nonzero(mine)
        i_, j_ = np.clip(i + dx, 0, x1 - x0 - 1), np.clip(j + dy, 0, y1 - y0 - 1)
        return top[i, j] - np.clip(top[i, j], low[i_, j_] - .3, high[i_, j_] + .3)
    here = off(0, 0)
    miss = lambda d: np.minimum(np.abs(d), 4).mean()
    far = np.abs(here) > 1.2
    ways = {(dx, dy): miss(off(dx, dy)) for dx in range(-4, 5) for dy in range(-4, 5)}
    best = min(ways, key=ways.get)
    moved = max(map(abs, best)) >= 2 and ways[best] < .7 * miss(here) and miss(here) > .3
    if far.mean() < .15 and not moved:
        return []
    c = plan.centroid
    return [(far.mean(), "%4.0f%% of %6d m2 off by more than 1.2 m, half of all by %5.1f, too high %3.0f%%, too low %3.0f%%  %-28s at %s%s" % (
        far.mean() * 100, mine.sum(), np.median(here), (here > 1.2).mean() * 100, (here < -1.2).mean() * 100, name, game(c.x, c.y), "  better by %+d, %+d" % best if moved else ""))]


CHECKS = {"houses": houses, "holes": holes, "feet": feet, "floating": floating, "inside": inside, "heights": heights}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in CHECKS:
        sys.exit(__doc__)
    what, which = sys.argv[1], sys.argv[2:]
    tasks = ([tuple(map(int, s.split("_"))) for s in which] or bake.SHEETS) if what in ("houses", "holes") else which or names(what)
    found = []
    with ProcessPoolExecutor(WORKERS, max_tasks_per_child=8 if what in ("houses", "holes") else 200) as pool:
        for part in pool.map(CHECKS[what], tasks):
            found += part
    for _, line in sorted(found, key=lambda q: -q[0]):
        print(line)
    print("%d places" % len(found))


if __name__ == "__main__":
    main()
