"""Second step of bake.py: the ground's faces get heights and become triangles.

Faces that meet at different heights get an upright strip in between: that makes curbs, quay walls and steps.
"""
import concurrent.futures

import numpy as np
import shapely
from scipy import ndimage
from shapely import STRtree
from shapely.geometry import LineString

import ground as G
import sources
from ground import (BRIDGE, BRIDGE_WALK, COURT, CURB, GARDEN, GUTTER, HOUSE, LANE, LAWN, PATH, QUAY, RIVER, SIDEWALK, SNAP, STREET, WALL, WATER)

CELL = 10                       # Long faces are cut every so many meters, to follow the slope.
CURB_WIDTH, GUTTER_WIDTH = 0.30, 0.24
STEP = 0.14                     # Height of a curb.
BASE = 0.55                     # Height of the low walls under the railings of parks.
UPPER, LOW, DECK = 0, 1, 2      # Which ground: the city's, the quays by the water, the bridges.
CLIFFS = (654621, 6864590, 654849, 6864821)      # where the ground is as steep as a wall: around the lake of the Buttes-Chaumont
RAISED = {STREET: -STEP / 2, GUTTER: -STEP / 2, BRIDGE: -STEP / 2}      # all others: +STEP / 2


def level_of(kinds):
    out = np.full(len(kinds), UPPER)
    out[np.isin(kinds, (QUAY, LAWN))] = LOW
    out[np.isin(kinds, (BRIDGE, BRIDGE_WALK))] = DECK
    return out


def smooth_where(raster, mask, sigmas):
    """The raster smoothed from the pixels in the mask only, and carried on beyond them."""
    out = np.zeros_like(raster, np.float32)
    done = np.zeros(raster.shape, bool)
    m = mask.astype(np.float32)
    for s in sigmas:
        # Wide smoothing works on a smaller picture.
        f = 4 if s >= 8 else 1
        shrink = lambda a: a.reshape(a.shape[0] // f, f, a.shape[1] // f, f).mean(axis=(1, 3)) if f > 1 else a
        grow = lambda a: ndimage.zoom(a, f, order=1, grid_mode=True, mode="nearest") if f > 1 else a
        w = grow(ndimage.gaussian_filter(shrink(m), s / f, truncate=3))
        z = grow(ndimage.gaussian_filter(shrink(raster * m), s / f, truncate=3))
        new = (w > (0.2 if s == sigmas[0] else 0.01)) & ~done
        out[new] = z[new] / w[new]
        done |= new
    if not done.all():
        out[~done] = np.median(raster[mask]) if mask.any() else RIVER
    return out


class Levels:
    """Smooth heights of the three grounds, each from its own pixels."""

    def __init__(self, r):
        self.x0, self.y1 = r["area"][0], r["area"][3]
        F = np.array(r["faces"], dtype=object)
        kinds = np.append(r["kinds"], WATER).astype(np.int8)
        label = G.paint(F, G.nested(F, r["kinds"]), r["area"])
        kind = kinds[label]
        level = np.append(level_of(r["kinds"]), -1).astype(np.int8)[label]
        level[np.isin(kind, (HOUSE, WATER, WALL))] = -1
        self.kind = kind
        h = r["h"]
        upper = level == UPPER
        # On Quai d'Orléans the public road and the ramp below touch at the bend. The lower
        # bank would pull the local median down and make the road look like a spike in the scan.
        if shapely.box(*r["area"]).intersects(shapely.box(652540, 6861430, 652680, 6861570)):
            row, col = np.ogrid[:kind.shape[0], :kind.shape[1]]
            bend = (np.abs(self.x0 + col * .5 - 652610) < 70) & (np.abs(self.y1 - row * .5 - 6861500) < 70)
            upper[bend & (h.ground < 33)] = False
        strange = self.strange(h.ground, upper)
        real = [shapely.Polygon(G.GARDENS[G.HILLS])] if G.HILLS in G.GARDENS else []    # its cliffs
        real += [line.buffer(12) for line in G.RETAINING] + [line.buffer(w, cap_style="flat") for line, w in G.SURE]
        strange &= G.paint(np.array(real, dtype=object), range(len(real)), r["area"]) < 0
        down = [q[:2] for g, p in sources.layer("troncon_de_route") if (p["position_par_rapport_au_sol"] or "0") < "0" for q in (g["coordinates"][0], g["coordinates"][-1])]
        strange &= ~self.along_streets(h.ground, [l for l, p, _ in r["lanes"] if p["position_par_rapport_au_sol"] == "0"], shapely.multipoints(down) if down else shapely.Point(), r["area"])
        level[(level == UPPER) & strange] = -1
        down, right = np.gradient(h.deck, 0.5)
        gentle = np.hypot(down, right) < 0.12
        # Where the roadways are known, the deck lies as high as they do: over the walks the scan may have seen the metro's viaduct.
        known = np.array([g for g, _, name in r["decks"] if name in G.ROADWAYS] or [shapely.Polygon()], dtype=object)
        walks = (kind == BRIDGE_WALK) & (G.paint(known, range(len(known)), r["area"]) >= 0)
        # A canal footbridge is narrower than the scan's smoothing window. The scan there sees
        # the water or the trees above it. Keep those readings out of the approaches too.
        canals = [(g, line, name) for g, line, name in r["decks"] if name in G.CANAL_BRIDGES]
        seen = (level == DECK) & ~walks
        if canals:
            span = G.paint([g.buffer(1) for g, _, _ in canals], range(len(canals)), r["area"])
            seen &= span < 0
        deck = self.bare_deck(seen, gentle)
        ground = self.ends_of_bridges(h, kind, level, deck, gentle)
        inner = lambda k: deck if k is None else ndimage.binary_erosion(level == k, iterations=2 if k != UPPER else 1)
        with concurrent.futures.ThreadPoolExecutor(min(G.CORES, 3)) as pool:
            self.maps = list(pool.map(lambda j: smooth_where(j[0], inner(j[1]), j[2]), [
                (ground, UPPER, (1.6, 4.0, 10.0, 30.0)), (h.ground, LOW, (1.6, 4.0, 10.0, 30.0)), (h.deck, None, (4.0, 10.0, 30.0))]))
        # Join the approaches at three split-level crossings in our single-level road model.
        # A smaller patch eases two steep switchbacks in the garden below the Sacré-Cœur.
        for x, y, radius, sigma, fade in (
            (652123, 6864394, 110, 28, 65),  # Bellefond / Pierre Semard
            (650115, 6864461, 110, 28, 65),  # Rocher / Madrid
            (651889, 6865280, 72, 10, 25),   # Square Willette
            (655326, 6864437, 70, 16, 45),   # Arthur Rozier / Crimée
        ):
            c, r0 = (x - self.x0) * 2, (self.y1 - y) * 2
            size = radius + 10
            if not (size <= c <= kind.shape[1] - size and size <= r0 <= kind.shape[0] - size):
                continue
            patch = self.maps[UPPER][r0 - size:r0 + size, c - size:c + size]
            row, col = np.ogrid[-size:size, -size:size]
            weight = np.clip((radius - np.hypot(row, col)) / fade, 0, 1)
            patch += weight * (ndimage.gaussian_filter(patch, sigma) - patch)
        self.find_steps(F, np.asarray(r["kinds"]))
        # Carry each short span from one landing to the other.
        for i, (_, line, name) in enumerate(canals):
            a, b = np.asarray(line.coords)
            ends = self.at(np.full(2, UPPER), *np.asarray(line.coords).T)
            row, col = np.nonzero(span == i)
            xy = np.column_stack([self.x0 + col * .5 + .25, self.y1 - row * .5 - .25])
            along = (xy - a) @ (b - a) / line.length ** 2
            along = np.clip(along, 0, 1)
            self.maps[DECK][row, col] = np.interp(along, [0, 1], ends) + G.RISES.get(name, 0) * 4 * along * (1 - along)
            # At the Arsenal lock the scan drops to the bank under the outer lanes.
            # Match the entire width of each landing and ease back to street level beyond it.
            if G.BRIDGE_WIDTHS[name] >= 15:
                radius = G.BRIDGE_WIDTHS[name] / 2 + 1
                for (x, y), height in zip((a, b), ends):
                    c, r0 = (x - self.x0) * 2 - .5, (self.y1 - y) * 2 - .5
                    reach = int((radius + 10) * 2)
                    rows = np.arange(max(0, int(r0) - reach), min(kind.shape[0], int(r0) + reach + 1))
                    cols = np.arange(max(0, int(c) - reach), min(kind.shape[1], int(c) + reach + 1))
                    weight = np.clip((np.hypot(rows[:, None] - r0, cols - c) * .5 - radius) / 10, 0, 1)
                    at = np.ix_(rows, cols)
                    self.maps[UPPER][at] = height + weight * (self.maps[UPPER][at] - height)

    def find_steps(self, F, kinds):
        """The edges of the walls that have higher ground on one side. The smoothing mixes both grounds for 2 m, and the pieces of 10 m carry that far
        into the street beside it: `at` takes the heights there from a little further away."""
        self.edges, self.tree = np.zeros((0, 2, 2)), None
        walls = shapely.get_parts(shapely.union_all(F[kinds == WALL], grid_size=SNAP))
        rings = shapely.segmentize(shapely.get_rings(shapely.orient_polygons(walls[shapely.get_dimensions(walls) == 2])), 5.0)
        xy, of = shapely.get_coordinates(rings, return_index=True)
        same = of[1:] == of[:-1]
        p, q = xy[:-1][same], xy[1:][same]
        long = np.hypot(*(q - p).T) > 0.02
        p, q = p[long], q[long]
        if not len(p):
            return
        d = (q - p) / np.hypot(*(q - p).T)[:, None]
        out = np.column_stack([d[:, 1], -d[:, 0]])
        middle = (p + q) / 2

        def free(way):
            """How far one can go before the next wall, up to 2 m."""
            far = np.zeros(len(p))
            open_ = np.ones(len(p), bool)
            for u in (0.75, 1.0, 1.25, 1.5, 1.75, 2.0):
                x, y = (middle + way * u).T
                row = np.clip(((self.y1 - y) * 2).astype(int), 0, self.kind.shape[0] - 1)
                col = np.clip(((x - self.x0) * 2).astype(int), 0, self.kind.shape[1] - 1)
                open_ &= ~np.isin(self.kind[row, col], (WALL, HOUSE, WATER))
                far[open_] = u
            return far
        far = free(out)
        here = self.plain(np.full(len(p), UPPER), *(middle + out * far[:, None]).T)
        there = self.plain(np.full(len(p), UPPER), *(middle - out * 3.0).T)
        high = np.abs(here - there)
        s = (far >= 1.5) & (high > 0.35)
        self.edges, self.out, self.far, self.high = np.stack([p, q], axis=1)[s], out[s], far[s], high[s]
        self.tree = STRtree(shapely.linestrings(self.edges)) if s.any() else None
        self.walls = STRtree(walls)

    def in_wall(self, x, y):
        """Which points lie on a wall, not on its edge."""
        out = np.zeros(len(x), bool)
        if self.tree is not None:
            out[self.walls.query(shapely.points(x, y), predicate="within")[0]] = True
        return out

    @staticmethod
    def bare_deck(deck, gentle):
        """The parts of the bridges that the scan saw: without the edges and without the trees over their ends."""
        inside = ndimage.binary_erosion(deck, iterations=2)
        bare = inside & gentle
        middle = bare & ndimage.binary_erosion(deck, iterations=7)
        bare = ndimage.binary_propagation(middle, mask=bare)
        # Narrow bridges have no middle.
        label, n = ndimage.label(deck)
        seen = np.zeros(n + 1, bool)
        seen[label[bare]] = True
        return bare | inside & ~seen[label]

    @staticmethod
    def ends_of_bridges(h, kind, level, deck, gentle, reach=45.0, gap=0.4):
        """The scan's ground has no bridges, and at their ends it falls to the river bank. There the street comes from the
        scan's surface instead, and `level` forgets the sidewalks: they follow the street."""
        away, at = ndimage.distance_transform_edt(~deck[::2, ::2], return_indices=True)
        grow = lambda a: a.repeat(2, axis=0).repeat(2, axis=1)
        near = grow(away) < reach
        # Not where trees or awnings hide the street: it goes on from the bridge without a jump and without a steep slope.
        like = np.abs(h.deck - grow(h.deck[::2, ::2][tuple(at)])) < 0.5 + 0.05 * grow(away)
        like &= gentle & near & ~np.isin(kind, (HOUSE, WATER))
        like = ndimage.binary_propagation(deck, mask=like | deck)
        off = near & like & (h.deck - h.ground > gap)
        off = ndimage.binary_opening(off, iterations=2)
        street = off & (kind == STREET)
        off = ndimage.binary_dilation(street, iterations=24) & near & (np.abs(h.deck - h.ground) > gap)
        level[off & ~street & (level == UPPER)] = -1
        level[street] = UPPER
        return np.where(street, h.deck, h.ground)

    @staticmethod
    def strange(ground, known, width=20, most=0.6):
        """Where the scan saw stairs down to the metro, building sites or tents instead of the street: more than
        `most` m off the middle height of the `width` m around."""
        f = 4
        shrink = lambda a: a.reshape(a.shape[0] // f, f, a.shape[1] // f, f)
        n = shrink(known).sum(axis=(1, 3))
        mean = shrink(ground * known).sum(axis=(1, 3)) / np.maximum(n, 1)
        near = ndimage.distance_transform_edt(n == 0, return_distances=False, return_indices=True)
        middle = ndimage.median_filter(mean[tuple(near)], size=int(width * 2 / f) * 2 + 1)
        off = np.abs(ground - ndimage.zoom(middle, f, order=1, grid_mode=True, mode="nearest")) > most
        return ndimage.binary_dilation(off, iterations=2)

    @staticmethod
    def along_streets(ground, lines, tunnels, area, wide=10.0, most=0.6, steep=0.3, run=20.0, ramp=150.0):
        """Where the scan is right whatever lies around: beside the middle of a street that rises evenly for `run` m. On the slopes of Belleville and
        Montmartre two streets can lie next to each other with a wall of 5 m in between. Not on the way down to a tunnel or to the river."""
        height = np.full(ground.shape, np.nan, np.float32)
        frame = shapely.box(*area).buffer(-1)
        for l in shapely.get_parts(shapely.line_merge(shapely.union_all(lines))) if lines else ():
            for part in shapely.get_parts(l.intersection(frame)):
                n = int(part.length * 2) if part.geom_type == "LineString" else 0
                if n < run * 2:
                    continue
                xy = shapely.get_coordinates(shapely.line_interpolate_point(part, np.arange(n) * .5))
                row, col = ((area[3] - xy[:, 1]) * 2).astype(int), ((xy[:, 0] - area[0]) * 2).astype(int)
                z = ground[row, col]
                even = np.append(np.abs(z[2:] - z[:-2]) < steep, [False, False])
                even &= (z > RIVER + 4.5) & ~(shapely.distance(shapely.points(xy), tunnels) < ramp)          # NAN if there are none
                even = ndimage.binary_opening(even, np.ones(int(run * 2) - 4))
                height[row[even], col[even]] = z[even]
        away, at = ndimage.distance_transform_edt(np.isnan(height), return_indices=True)
        return (away < wide * 2) & (np.abs(ground - height[tuple(at)]) < most) if np.isfinite(height).any() else np.zeros(ground.shape, bool)

    def at(self, level, x, y, wall=None):
        """Between the pixels, for arrays of points. wall: which of them are the feet of walls, that stand on the higher of two grounds."""
        z = self.plain(level, x, y)
        if self.tree is None:
            return z
        q = np.column_stack([x, y])
        i, j = self.tree.query_nearest(shapely.points(q), max_distance=2.0)
        s = np.asarray(level)[i] == UPPER
        i, j = i[s], j[s]
        if not len(i):
            return z
        first = np.lexsort((-self.high[j], i))           # of several edges, the one with the highest step
        i, j = i[first], j[first]
        first = np.append(True, i[1:] != i[:-1])
        i, j = i[first], j[first]
        a, b = self.edges[j, 0], self.edges[j, 1]
        u = np.clip(((q[i] - a) * (b - a)).sum(axis=1) / ((b - a) ** 2).sum(axis=1), 0, 1)
        foot = a + (b - a) * u[:, None]
        away = np.hypot(*(q[i] - foot).T)
        ahead = ((q[i] - foot) * self.out[j]).sum(axis=1)
        way = np.where((away > 0.05)[:, None], (q[i] - foot) / np.maximum(away, 1e-6)[:, None], self.out[j])
        beside = self.plain(np.full(len(i), UPPER), *(foot + way * self.far[j][:, None]).T)
        new = np.where((away < self.far[j]) & (ahead > -0.01), beside, z[i])
        w = np.asarray(wall)[i] if wall is not None else np.zeros(len(i), bool)
        w[ahead <= -0.01] |= self.in_wall(*q[i[ahead <= -0.01]].T)
        if w.any():
            new[w] = np.max([self.plain(np.full(w.sum(), UPPER), *(foot + self.out[j] * u[:, None])[w].T) for u in (self.far[j], np.full(len(j), -3.0))], axis=0)
        t = np.clip((self.high[j] - 0.35) / 0.25, 0, 1)
        z[i] += (new - z[i]) * t
        return z

    def plain(self, level, x, y):
        """The same without a thought of the walls."""
        c, r = (x - self.x0) * 2 - 0.5, (self.y1 - y) * 2 - 0.5
        out = np.zeros(len(x))
        for k, m in enumerate(self.maps):
            s = level == k
            out[s] = ndimage.map_coordinates(m, [r[s], c[s]], order=1, mode="nearest")
        return out


def flat(g):
    """Only the surfaces of a mixed collection."""
    parts = shapely.get_parts(shapely.get_parts(g))
    return shapely.union_all(parts[shapely.get_dimensions(parts) == 2])


def parents(r):
    """The faces of ground.py joined by kind, with the curb stones and the gutter added: [(Polygon, kind, level)]."""
    F, kinds = np.array(r["faces"], dtype=object), r["kinds"]
    level = level_of(kinds)
    whole = {}
    for k, l in {(int(a), int(b)) for a, b in zip(kinds, level) if a != HOUSE}:
        # Walls stay apart: each has its own height.
        whole[k, l] = shapely.union_all(F[(kinds == k) & (level == l)], grid_size=SNAP)
    out = []
    for road, walks, l in ((STREET, (SIDEWALK, COURT, GARDEN, PATH), UPPER), (BRIDGE, (BRIDGE_WALK,), DECK)):
        if (road, l) not in whole:
            continue
        street = whole[road, l]
        near = street.buffer(CURB_WIDTH, join_style="mitre", mitre_limit=2)
        beside = []
        for w in walks:
            if (w, l) in whole:
                curb = flat(whole[w, l].intersection(near).buffer(-0.04).buffer(0.04, join_style="mitre").intersection(whole[w, l]))
                beside.append(curb)
                out.append((curb, CURB, l))
                whole[w, l] = flat(whole[w, l].difference(curb, grid_size=SNAP))
        gutter = shapely.union_all(beside).buffer(GUTTER_WIDTH, join_style="mitre", mitre_limit=2).buffer(0)          # the buffer can cross itself
        gutter = flat(gutter.intersection(street))
        out.append((gutter, GUTTER, l))
        whole[road, l] = flat(street.difference(gutter, grid_size=SNAP))
    out += [(g, k, l) for (k, l), g in whole.items()]
    parts = []
    for g, k, l in out:
        for part in shapely.get_parts(shapely.simplify(g, 0.02) if k in (CURB, GUTTER) else g):
            if part.geom_type == "Polygon" and part.area > 0.01:
                parts.append((part, k, l))
    return parts


def cut_up(lines, area, tile=200):
    """All pieces between the lines and a grid, one tile of the map at a time on several cores."""
    find = STRtree(lines)

    def work(at):
        x, y = at
        b = shapely.box(x, y, x + tile, y + tile)
        mine = shapely.intersection(lines[find.query(b, predicate="intersects")], b)
        grid = [LineString([(u, y), (u, y + tile)]) for u in range(x, x + tile + 1, CELL)] + [LineString([(x, v), (x + tile, v)]) for v in range(y, y + tile + 1, CELL)]
        F = shapely.get_parts(shapely.polygonize(shapely.get_parts(shapely.union_all([*mine[shapely.get_dimensions(mine) == 1], *grid], grid_size=SNAP))))
        return F[shapely.area(F) > 0.0004]
    with concurrent.futures.ThreadPoolExecutor(G.CORES) as pool:
        return np.concatenate(list(pool.map(work, [(x, y) for x in range(area[0], area[2], tile) for y in range(area[1], area[3], tile)])))


def triangles(polygons):
    """Non-degenerate counterclockwise triangles and the polygon each belongs to."""
    tri, of = shapely.get_parts(shapely.constrained_delaunay_triangles(polygons), return_index=True)
    c = np.round(shapely.get_coordinates(tri).reshape(-1, 4, 2)[:, :3], 2)
    a, b = c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]
    area2 = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    c[area2 < 0] = c[area2 < 0][:, ::-1]
    ok = np.abs(area2) > 1e-5
    return c[ok], of[ok]


def build(r, log=print):
    """The triangles of the ground: positions (x, y, height), material (a kind) and chunk of each corner."""
    x0, y0, x1, y1 = r["area"]
    levels = Levels(r)
    log("  heights")
    whole = parents(r)
    log("  %d joined faces" % len(whole))
    P = np.array([g for g, _, _ in whole], dtype=object)
    # The decks that rise in a curve are cut every 2 m.
    ribs = []
    for g, line, name in r["decks"]:
        if name in G.RISES:
            start, end = line.coords
            u, v = (end[0] - start[0]) / line.length, (end[1] - start[1]) / line.length
            for d in np.arange(2.0, line.length - 1, 2.0):
                x, y = start[0] + u * d, start[1] + v * d
                ribs.append(G.snap(LineString([(x - v * 3, y + u * 3), (x + v * 3, y - u * 3)]).intersection(g)))
    # And the cliffs of the Buttes-Chaumont every 3 m.
    a, b, c, d = CLIFFS
    if shapely.box(*r["area"]).intersects(shapely.box(*CLIFFS)):
        ribs += [LineString([(x, b), (x, d)]) for x in range(a, c + 1, 3)] + [LineString([(a, y), (c, y)]) for y in range(b, d + 1, 3)]
    F = cut_up(np.concatenate([shapely.get_parts(shapely.boundary(P)), shapely.get_parts(r["built"].boundary), np.array(ribs, dtype=object)]), r["area"])
    log("  %d pieces" % len(F))
    inside = shapely.point_on_surface(F)
    owner = np.full(len(F), -1)
    a, b = STRtree(P).query(inside, predicate="within")
    owner[a] = b
    # Hairlines between two faces belong to the ground beside them. Without them the walls along them had holes.
    thin = np.flatnonzero((owner < 0) & (2 * shapely.area(F) / shapely.length(F) < 0.15))
    thin = thin[~shapely.contains(r["built"], inside[thin])]
    ground = np.array([i for i, (_, k, _) in enumerate(whole) if k != WALL])
    a, b = STRtree(P[ground]).query_nearest(inside[thin], max_distance=0.3, all_matches=False)
    owner[thin[a]] = ground[b]
    log("  %d hairlines closed" % len(a))
    keep = owner >= 0
    F, owner = shapely.orient_polygons(F[keep]), owner[keep]
    kind = np.array([k for _, k, _ in whole])[owner]
    level = np.array([l for _, _, l in whole])[owner]
    lift = np.array([RAISED.get(k, STEP / 2) for k in range(14)])[kind]
    # Walls are as high as the scan says, within reason.
    wall = kind == WALL
    if wall.any():
        up = r["h"].top - r["h"].ground
        c = shapely.get_coordinates(shapely.point_on_surface(P))
        row, col = (np.clip(v, 1, n - 2).astype(int) for v, n in zip(((y1 - c[:, 1]) * 2, (c[:, 0] - x0) * 2), up.shape))
        high = np.array([np.median(up[i - 1:i + 2, j - 1:j + 2]) for i, j in zip(row, col)])
        high = np.where((high > 0.4) & (high < 3.5), high, 1.0)
        base = shapely.union_all([v["base"] for v in r["parks"].values()])         # what the scan sees there is the railing on it
        high[shapely.length(shapely.intersection(P, base)) > 0.5] = BASE
        lift[wall] += high[owner[wall]]
    held = wall & shapely.intersects(G.RETAINED, inside[keep])       # these stand on the higher of the two grounds

    def heights(x, y, face):
        z = levels.at(level[face], x, y, wall[face])
        o = held[face]
        if o.any():
            z[o] = np.max([levels.at(level[face[o]], x[o] + u, y[o] + v) for u, v in ((0, 0), (1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5))], axis=0)
        base = levels.at(np.zeros(len(x), int), x, y, wall[face])
        # Where two grounds nearly meet, they do meet: at the ends of bridges, at the top of ramps.
        t = np.clip((np.abs(z - base) - 0.35) / 0.4, 0, 1)
        z = base + (z - base) * t
        return np.where(kind[face] == WATER, RIVER - 1.5, z + lift[face])

    # The triangles.
    dry = np.flatnonzero(kind != WATER)
    c, of = triangles(F[dry])
    of = dry[of]
    log("  %d triangles" % len(c))
    corner_face = np.repeat(of, 3)
    xy = c.reshape(-1, 2)
    pos = np.column_stack([xy, heights(xy[:, 0], xy[:, 1], corner_face)])

    # The upright strips. Every edge of every piece, with its other side.
    ring, piece = shapely.get_rings(F, return_index=True)
    pts, at = shapely.get_coordinates(ring, return_index=True)
    same = at[1:] == at[:-1]
    p, q, f = np.round(pts[:-1][same], 2), np.round(pts[1:][same], 2), piece[at[:-1][same]]
    zp, zq = heights(p[:, 0], p[:, 1], f), heights(q[:, 0], q[:, 1], f)
    key = lambda u, v: [tuple(w) for w in np.round(np.column_stack([u, v]) * 100).astype(np.int64).tolist()]
    other = {k: i for i, k in enumerate(key(q, p))}
    strips, strip_kind, strip_face = [], [], []
    for i, k in enumerate(key(p, q)):
        j = other.get(k)
        if j is None or kind[f[i]] == WATER:
            continue
        # j runs the other way: its start is our end.
        lp, lq = zq[j], zp[j]
        if zp[i] - lp > 0.01 or zq[i] - lq > 0.01:
            if level[f[i]] == DECK and level[f[j]] != DECK:
                if kind[f[j]] in (WATER, QUAY):
                    lp, lq = zp[i] - 1.0, zq[i] - 1.0
            strips.append((p[i], zp[i], q[i], zq[i], min(lp, zp[i]), min(lq, zq[i])))
            strip_kind.append(kind[f[i]])
            strip_face.append(f[i])
    log("  %d upright strips" % len(strips))
    A = np.array([s[0] for s in strips])
    B = np.array([s[2] for s in strips])
    za, zb, la, lb = (np.array([s[i] for s in strips]) for i in (1, 3, 4, 5))
    quad = np.stack([np.column_stack([A, la]), np.column_stack([B, lb]), np.column_stack([B, zb]), np.column_stack([A, za])], axis=1)
    # Our piece lies to the left of A -> B, so the strip faces right.
    d = B - A
    n = np.column_stack([d[:, 1], -d[:, 0], np.zeros(len(d))]) / np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-6)[:, None]
    return dict(pos=pos.reshape(-1, 3, 3), kind=kind[of], quad=quad, quad_normal=n, quad_kind=np.array(strip_kind),
        levels=levels)


def base_map(levels, area):
    """Height of the city's own ground, 1 m per pixel, carried across the river: light and far cars use it."""
    return levels.maps[UPPER][::2, ::2]


def draw(t, where, scale, path):
    """Shaded picture of the triangles, from above."""
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = where
    im = Image.new("RGB", (int((x1 - x0) * scale), int((y1 - y0) * scale)), "white")
    d = ImageDraw.Draw(im)
    colors = dict(G.COLORS)
    colors.update({CURB: (255, 255, 255), GUTTER: (30, 30, 30)})
    for p, k in zip(t["pos"], t["kind"]):
        if p[:, 0].max() > x0 and p[:, 0].min() < x1 and p[:, 1].max() > y0 and p[:, 1].min() < y1:
            z = p[:, 2].mean()
            f = 0.6 + 0.4 * ((z * 2) % 1.0)
            d.polygon([((q[0] - x0) * scale, (y1 - q[1]) * scale) for q in p], fill=tuple(int(c * f) for c in colors[k]))
    for q, k in zip(t["quad"], t["quad_kind"]):
        if q[:, 0].max() > x0 and q[:, 0].min() < x1 and q[:, 1].max() > y0 and q[:, 1].min() < y1 and (q[2:, 2] - q[1::-1, 2]).max() > 0.5:
            d.line([((v[0] - x0) * scale, (y1 - v[1]) * scale) for v in q[:2]], fill=(255, 0, 255), width=2)
    im.save(path)
