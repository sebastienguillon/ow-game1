"""Where the footpaths of the finished map climb a wall, they go around it or end there (writes assets/paris/roads.bin).

  python walks.py          (two minutes; bake.py does it at the end of every bake)

roads.py draws the footpaths from the ground plan alone. Where the survey has a gap in a wall or no line at all for a drop, a path leads straight over it, from a street
down to the yard or the railway below, and people walked up walls of 7 m. At the canal's footbridges they climbed the side of the ramp. Which paths do shows only on the finished
ground, with its stairs, decks and courts: a path is cut wherever that rises more steeply than any stairway (`steep`). Then `Around` looks for the shortest
way between the pieces of path on both sides that a person could walk. Where there is none, the path ends, and whoever comes there turns round. Scraps that nothing joins any more are left out.
Run it again whenever a sheet or roads.bin changes (a merge too), before lights.py and phones.py, which ask where people walk: what is right it leaves alone. The test _check_paths looks for what is left.
"""
import concurrent.futures
import functools
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree
from shapely.geometry import LineString

import phones
from packed import read

EVERY = .25                     # The ground is looked at that often along a path (m).
WALL = .5                       # Where it rises by more than that within half a metre, there is a wall (m),
SLOPE = 1.5                     # unless it goes on rising: by that many times as much within a metre.
STEEPEST = 1.3                  # Nobody walks up a slope that rises by more than that within a metre (m). Montmartre has some of 1.2, its stairways 0.9.
CLEAR = .5                      # A path ends that far before the place (m).
LEAST = 1.5                     # What is left of a link and leads nowhere must be at least that long (m),
ALONE = 60.0                    # and paths that hang together with no others this long in all.
PX = .25                        # The squares of the search (m),
MARGIN = 15.0                   # how far around the cut it looks,
CLIMB = .9                      # the steepest it goes (m per m),
WIDE = .35                      # how far it stays from walls and drops,
REACH = 1.6                     # how far a point of a path may lie from the first square,
STEP = .6                       # how far it steps down onto the roadway,
LONGEST = 30.0                  # and how long the way round may be (m).


class Ground:
    """The heights to stand on, as ParisMap.ground_height reads them."""

    def __init__(self, folder):
        self.folder = folder
        m = read(os.path.join(folder, "map.bin"))
        self.corner, self.size = np.array([m["x"], m["z"]]), np.array([m["width"], m["depth"]])
        self.sheet = 2 * np.array(m["sheet"])
        self.sheets = {}

    def sheet_at(self, i, j, keep=8):
        g = self.sheets.get((i, j))
        if g is None:
            path = os.path.join(self.folder, "ground_%d_%d.bin" % (i, j))
            if os.path.exists(path):
                g = np.frombuffer(read(path)["ground"], "<i2").reshape(self.sheet[::-1] + 1)
                self.sheets = dict([*self.sheets.items()][1 - keep:] + [((i, j), g)])
        return g

    def at(self, q):
        """At the places q (n, 2). NAN beyond the map."""
        u = np.clip((q - self.corner) * 2 - .5, 0, self.size * 2 - 1e-3)
        cell = u.astype(np.int32)
        u -= cell
        sheet = cell // self.sheet.astype(np.int32)
        cell -= sheet * self.sheet.astype(np.int32)
        out = np.full(len(q), np.nan)
        key = sheet[:, 0] * 1000 + sheet[:, 1]
        order = np.argsort(key, kind="stable")

        def look(on):
            g = self.sheet_at(*sheet[on[0]].tolist()) if len(on) else None
            if g is not None:
                (x, y), (a, b) = cell[on].T, u[on].T
                out[on] = ((g[y, x] * (1 - a) + g[y, x + 1] * a) * (1 - b) + (g[y + 1, x] * (1 - a) + g[y + 1, x + 1] * a) * b) * .01
        parts = np.split(order, np.flatnonzero(np.diff(key[order])) + 1)
        if len(parts) > 8:                                   # the whole map
            with concurrent.futures.ThreadPoolExecutor(4) as pool:
                list(pool.map(look, parts))
        else:
            for on in parts:
                look(on)
        return out


def steep(a, b, ground):
    """The places on the ways from a to b (n, 2) that nobody can climb: the number of the way, and where on it that begins and ends (m)."""
    long = np.hypot(*(b - a).T)
    n = np.maximum(np.ceil(long / EVERY).astype(np.int32), 1)
    # One place more before each end, to tell a slope from a wall there.
    many = n + 3
    of = np.repeat(np.arange(len(a), dtype=np.int32), many)
    k = np.arange(len(of), dtype=np.int32) - np.repeat(np.cumsum(many) - many, many).astype(np.int32) - 1
    s = (k / n[of]).astype(np.float32)
    z = ground.at(a[of] + (b - a)[of] * s[:, None]).astype(np.float32)
    on = (k >= 0) & (k <= n[of])

    def rises(far):
        """Where both ends of a piece of so many steps lie on the way, and by how much it rises."""
        at = np.flatnonzero(on[:-far] & on[far:] & (of[far:] == of[:-far]))
        return at, np.abs(z[at + far] - z[at])
    walls, high = rises(2)
    some = high > WALL
    walls, high = walls[some], high[some]
    walls = walls[~(np.abs(z[walls + 3] - z[walls - 1]) > SLOPE * high)]
    slopes, high = rises(4)
    slopes = slopes[high > STEEPEST]
    # A link shorter than half a metre has a wall or none.
    short = np.flatnonzero((n == 1) & (np.abs(np.diff(ground.at(np.concatenate([a, b])).reshape(2, -1), axis=0)[0]) > WALL))
    out = np.concatenate([np.column_stack([of[w], s[w] * long[of[w]], s[w + far] * long[of[w]]]) for w, far in ((walls, 2), (slopes, 4))] + [np.column_stack([short, 0 * short, long[short]])])
    return out[np.lexsort((out[:, 1], out[:, 0]))]


def cut(walk, links, ground):
    """Returns the points and links without what leads over a wall, the pieces (from, to) that were taken out, and the crosswalks among them."""
    a, b = walk[links[:, 0]], walk[links[:, 1]]
    long = np.hypot(*(b - a).T)
    bad = steep(a, b, ground)
    those = np.unique(bad[:, 0].astype(int))
    points, kept, gone = [], [], []
    crosswalks = 0
    for k, group in zip(those, np.split(bad[:, 1:], np.flatnonzero(np.diff(bad[:, 0])) + 1)):
        if links[k, 2] >= 0:
            crosswalks += 1                                                                   # half of one is none
            continue
        # The stretches to take out. What lies between two of them is no path.
        out = []
        for start, end in group:
            start, end = max(start - CLEAR, 0.0), min(end + CLEAR, long[k])
            if out and start - out[-1][1] < LEAST:
                out[-1][1] = max(out[-1][1], end)
            else:
                out.append([start, end])

        def place(u):
            for v, n in ((0.0, links[k, 0]), (long[k], links[k, 1])):
                if abs(u - v) < .05:
                    return n
            points.append(a[k] + (b[k] - a[k]) * u / long[k])
            return len(walk) + len(points) - 1
        ends = [links[k, 0]] + [place(u) for u in np.ravel(out)] + [links[k, 1]]
        kept += [(*e, -1) for e in zip(ends[::2], ends[1::2]) if e[0] != e[1]]
        gone += zip(ends[1::2], ends[2::2])
    walk = np.concatenate([walk, np.array(points).reshape(-1, 2)])
    links = np.concatenate([np.delete(links, those, axis=0), np.array(kept, int).reshape(-1, 3)])
    return walk, links, np.array(gone, int).reshape(-1, 2), crosswalks


def graph(walk, links):
    d = np.maximum(np.hypot(*(walk[links[:, 0]] - walk[links[:, 1]]).T), 1e-3)
    return coo_matrix((d, (links[:, 0], links[:, 1])), (len(walk),) * 2).tocsr()


def torn(walk, links, gone):
    """The places where a way round is wanted: the points of the paths around a cut (their numbers, and where), the piece of path that each belongs to now, and the pieces that hung together there."""
    of = connected_components(coo_matrix((np.ones(len(gone)), gone.T), (len(walk),) * 2), directed=False)[1]
    degree = np.bincount(links[:, :2].ravel(), minlength=len(walk))
    ends = np.unique(gone)
    ends = ends[degree[ends] > 0]
    ends = ends[np.argsort(of[ends], kind="stable")]
    m, tree, out = graph(walk, links), cKDTree(walk), []
    for group in np.split(ends, np.flatnonzero(np.diff(of[ends])) + 1):
        q = walk[group]
        reach = np.hypot(*np.ptp(q, axis=0))
        if len(group) < 2 or reach > 60:
            continue
        near = np.sort(np.array(tree.query_ball_point(q.mean(axis=0), reach / 2 + MARGIN)))
        piece = connected_components(m[near][:, near], directed=False)[1]
        pieces = np.unique(piece[np.searchsorted(near, group)])
        if len(pieces) > 1:
            out.append((near, walk[near], piece, pieces))
    return out


def upright(t):
    up = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    return np.abs(up[:, 1]) < .7 * np.linalg.norm(up, axis=1)


class Around:
    """The squares around a cut: how high they lie, and where one can walk."""

    def __init__(self, q, ground, landmarks):
        self.ground = ground
        self.corner = np.floor(q.min(axis=0) - 2)
        self.n = np.ceil((q.max(axis=0) + 2 - self.corner) / PX).astype(int)[::-1]                   # rows, columns
        z, x = np.mgrid[:self.n[0], :self.n[1]]
        self.places = np.column_stack([x.ravel(), z.ravel()]) * PX + self.corner + PX / 2
        self.y = ground.at(self.places).reshape(self.n)
        near = [phones.chunk(*k) for k in self.chunks() if os.path.exists(os.path.join(phones.OUT, "chunk_%d_%d.bin" % k))]
        # What stands up from the ground: walls, railings, and the solid triangles between knee and head.
        solid = [t for k in self.chunks() for t in landmarks.get(k, [])] + [c["hit"] for c in near]
        t = np.concatenate([np.zeros((0, 3, 3)), *solid])
        t = t[((t[..., [0, 2]].max(axis=1) > self.corner) & (t[..., [0, 2]].min(axis=1) < self.corner + self.n[::-1] * PX)).all(axis=1)]
        t = t[upright(t)]
        foot = self.y[self.square(t[..., [0, 2]].mean(axis=1))]
        t = t[(t[..., 1].max(axis=1) > foot + .35) & (t[..., 1].min(axis=1) < foot + 1.8)][..., [0, 2]]
        lines = np.concatenate([np.zeros((0, 2, 2)), *(c[k] for c in near for k in ("walls", "rails")), *(t[:, e] for e in ([0, 1], [1, 2], [2, 0]))])
        blocked = self.drawn(lines) | ~np.isfinite(self.y)
        # The edges of drops, and slopes that nobody climbs.
        for axis in (0, 1):
            d = np.abs(np.diff(self.y, axis=axis)) > CLIMB * PX
            for part in (slice(None, -1), slice(1, None)):
                blocked[(part, slice(None)) if axis == 0 else (slice(None), part)] |= d
        self.room = ndimage.distance_transform_edt(~blocked, sampling=PX)
        # On the roadway only beside its curb, where a sidewalk is too narrow.
        self.off = ndimage.distance_transform_edt(self.drawn(np.concatenate([np.zeros((0, 3, 2)), *(c["street"][..., [0, 2]] for c in near)]), True), sampling=PX)
        self.free = (self.room >= WIDE) & (self.off <= STEP)

    def chunks(self):
        a, b = np.floor(self.corner / phones.CHUNK).astype(int), np.floor((self.corner + self.n[::-1] * PX) / phones.CHUNK).astype(int)
        return [(x, z) for x in range(a[0], b[0] + 1) for z in range(a[1], b[1] + 1)]

    def square(self, q):
        s = ((np.asarray(q) - self.corner) / PX).astype(int)
        return tuple(np.clip(s, 0, self.n[::-1] - 1).T[::-1])

    def drawn(self, shapes, whole=False):
        image = Image.new("L", (int(self.n[1]), int(self.n[0])), 0)
        draw = ImageDraw.Draw(image)
        near = ((shapes.max(axis=1) > self.corner - 1) & (shapes.min(axis=1) < self.corner + self.n[::-1] * PX + 1)).all(axis=1)
        for p in np.unique(np.round((shapes[near] - self.corner) / PX - .5, 1).reshape(-1, shapes.shape[1] * 2), axis=0).tolist():
            draw.polygon(p, fill=1) if whole else draw.line(p, 1)
        return np.asarray(image) > 0

    def net(self):
        number = np.arange(self.y.size).reshape(self.n)
        rows, cols, costs = [], [], []
        dear = np.where(self.room < .8, 2.0, 1.0) + 2.0 * (self.off > 0)
        for dz, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
            a = slice(0, self.n[0] - dz), slice(max(-dx, 0), self.n[1] - max(dx, 0))
            b = slice(dz, None), slice(max(dx, 0), self.n[1] + min(dx, 0))
            long = PX * np.hypot(dz, dx)
            ok = self.free[a] & self.free[b] & (np.abs(self.y[a] - self.y[b]) <= CLIMB * long)
            rows.append(number[a][ok])
            cols.append(number[b][ok])
            costs.append((long * (dear[a] + dear[b]) / 2)[ok])
        return coo_matrix((np.concatenate(costs), (np.concatenate(rows), np.concatenate(cols))), (self.y.size,) * 2).tocsr()

    def ways(self, q, piece, torn):
        """The shortest ways that lead from the pieces `torn` to each other or to another path beside them: (from, to, points in between). q, piece: from torn()."""
        out, net, piece, torn = [], self.net(), piece.copy(), set(torn.tolist())
        free = np.flatnonzero(self.free)
        if not len(free):
            return out
        # The nearest square that one can step to from each of the points.
        many = min(24, len(free))
        off, at = (v.reshape(len(q), many) for v in cKDTree(self.places[free]).query(q, many))
        good = off < REACH
        some, k = np.nonzero(good)
        bad = np.unique(steep(q[some], self.places[free[at[some, k]]], self.ground)[:, 0].astype(int)) if len(some) else []
        good[some[bad], k[bad]] = False
        usable, first = good.any(axis=1), np.argmax(good, axis=1)
        off, at = off[np.arange(len(q)), first], free[at[np.arange(len(q)), first]]
        done = set()
        while True:
            left = sorted(torn - done)
            if not left or len(torn) < 2:
                return out
            mine, others = np.flatnonzero(usable & (piece == left[0])), np.flatnonzero(usable & (piece != left[0]))
            done.add(left[0])
            if not len(mine) or not len(others):
                continue
            far, before, _ = dijkstra(net, directed=False, indices=np.unique(at[mine]), return_predecessors=True, min_only=True, limit=2 * LONGEST)
            j = others[np.argmin(far[at[others]] + off[others])]
            if not np.isfinite(far[at[j]]):
                continue
            way = [at[j]]
            while before[way[-1]] >= 0:
                way.append(before[way[-1]])
            i = mine[at[mine] == way[-1]]
            i = i[np.argmin(off[i])]
            line = LineString([q[i], *self.places[way[::-1]], q[j]])
            if line.length > LONGEST:
                continue
            for even in (.3, .12, 0.0):
                p = np.array(line.simplify(even).coords)
                between = LineString(p[1:-1]).segmentize(PX / 2) if len(p) > 3 else None
                if (between is None or self.room[self.square(np.array(between.coords))].min() >= WIDE - .15) and not len(steep(p[:-1], p[1:], self.ground)):
                    break
            out.append((i, j, p[1:-1]))
            torn = torn - {left[0]} | {piece[j]}
            done.discard(piece[j])
            piece[piece == left[0]] = piece[j]


@functools.lru_cache(1)
def _landmarks(folder):
    """The upright triangles of the famous buildings, filed by chunk. Each process reads them once."""
    out = {}
    for name in os.listdir(folder):
        if name.startswith("landmark_"):
            d = read(os.path.join(folder, name))
            if d["reach"][0] > 0:                            # its version for afar
                continue
            t = d["v"].reshape(-1, 3)[d["i"]].reshape(-1, 3, 3)
            t = t[upright(t)] + d["origin"]
            for k, own in phones.split(t[..., [0, 2]]).items():
                out.setdefault(k, []).append(t[own].astype("f4"))
    return out


def _look(places, folder):
    """Several cuts in the same part of the city, in a process of its own."""
    ground, landmarks = Ground(folder), _landmarks(folder)
    return [[(group[i], group[j], p) for i, j, p in Around(q, ground, landmarks).ways(q, piece, pieces)] for group, q, piece, pieces in places]


def together(walk, links, first):
    """Leaves out stubs, what hangs together with no others and is short, and the points that nobody needs any more. first: the first point that is new."""
    long = np.hypot(*(walk[links[:, 0]] - walk[links[:, 1]]).T)
    end = (np.bincount(links[:, :2].ravel(), minlength=len(walk)) == 1) & (np.arange(len(walk)) >= first)
    links = links[~(end[links[:, 0]] | end[links[:, 1]]) | (long >= LEAST)]
    group = connected_components(graph(walk, links), directed=False)[1]
    size = np.bincount(group[links[:, 0]], np.hypot(*(walk[links[:, 0]] - walk[links[:, 1]]).T), len(walk))
    kept = links[size[group[links[:, 0]]] >= ALONE]
    used = np.zeros(len(walk), bool)
    used[kept[:, :2]] = True
    return walk[used], np.column_stack([(np.cumsum(used) - 1)[kept[:, :2]], kept[:, 2]])


def make(out, write, log=print):
    """Reads the finished map in the folder `out` and writes its roads.bin again, if any path leads over a wall."""
    r = read(os.path.join(out, "roads.bin"), True)
    walk, links = r["walk"][1].reshape(-1, 2).astype(float), r["links"][1].reshape(-1, 3)
    ground = Ground(out)
    km = lambda w, l: np.hypot(*(w[l[:, 0]] - w[l[:, 1]]).T).sum() / 1000
    before, first = km(walk, links), len(walk)
    walk, links, gone, crosswalks = cut(walk, links, ground)
    if not len(gone) and not crosswalks:
        log("  no footpath leads over a wall")
        return
    places = torn(walk, links, gone)
    # Neighbours together, because each process reads the chunks for itself.
    places.sort(key=lambda p: (p[1][0] // 400).tolist())
    parts = [places[k:k + 40] for k in range(0, len(places), 40)]
    points, more = [walk], []
    with concurrent.futures.ProcessPoolExecutor(int(os.environ.get("BAKE_SHEETS", 3))) as pool:
        n, around, new = len(walk), 0, 0.0
        for ways in pool.map(_look, parts, [out] * len(parts)):
            around += sum(len(w) > 0 for w in ways)
            for i, j, p in (w for those in ways for w in those):
                at = [i, *range(n, n + len(p)), j]
                points.append(p)
                n += len(p)
                more += [(a, b, -1) for a, b in zip(at[:-1], at[1:])]
    walk, more = np.concatenate(points), np.array(more, int).reshape(-1, 3)
    if len(more):                                            # the first and last steps of a way were not looked at
        more = np.delete(more, np.unique(steep(walk[more[:, 0]], walk[more[:, 1]], ground)[:, 0].astype(int)), axis=0)
        new = km(walk, more)
    walk, links = together(walk, np.concatenate([links, more]), first)
    write("roads.bin", {**r, "walk": ("vector2", np.round(walk, 2)), "links": ("int", links)})
    log("  footpaths over walls: %d pieces and %d crosswalks taken out; %d of %d torn places have a way round; %.1f of %.0f km gone, %.1f km new" % (len(gone), crosswalks, around, len(places), before - km(walk, links) + new, before, new))


if __name__ == "__main__":
    from packed import save, variant
    OUT = sys.argv[1] if len(sys.argv) > 1 else phones.OUT
    make(OUT, lambda name, value: save(os.path.join(OUT, name), variant(value)))
