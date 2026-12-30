"""The stairways of the streets and parks: Montmartre, the slopes of Passy, the ways down to the river.

The street survey (PCRS) has the edge of every step as a line, without a height. Edges that follow each other are a flight. The ground of the
map is a slope there, as the laser scan saw it: the first riser begins on the ground before the flight, the last one ends on the
ground behind it, and all are equally high. The survey does not go into the parks. There
the register's lines of kind "Escalier" say where a flight is, and the ground how long it is. They also fill the gaps of the survey.

The ground of the map is not as even as a flight of steps. So it is cut out where steps are (`cut`), and small walls close the
sides (`Steps.close`), wherever the ground beside the steps is higher or lower.

One walks up a ramp through the middle of the steps: a flight is no staircase to the physics, or the player would stumble.
"""
import numpy as np
import shapely
from scipy import ndimage
from shapely.geometry import LineString

import ground as G
import sources

WALKED = (G.SIDEWALK, G.COURT, G.GARDEN, G.QUAY, G.BRIDGE_WALK, G.LANE, G.PATH, G.LAWN)
RISER = .155                    # the height of a step where there is none in the survey (m)
STEEP = .17                     # a slope from which on a way of the register has steps
TREAD, FRONT, SIDE, RAIL = (.50, .475, .425), (.40, .38, .34), (.42, .40, .36), (.020, .026, .024)


def along(line, n):
    """n points on a line, evenly spread."""
    l = shapely.LineString(line)
    return shapely.get_coordinates(shapely.line_interpolate_point(l, np.linspace(0, 1, n), normalized=True))


def median(z):
    z = z[np.isfinite(z)]
    return np.median(z) if len(z) else np.nan


def edges(area):
    """The step edges of the survey: lines with at least two points."""
    out = []
    for p in sources.step_edges():
        keep = np.r_[True, np.hypot(*np.diff(p, axis=0).T) > .02]
        p = p[keep]
        if len(p) > 1 and np.hypot(*(p[-1] - p[0])) > .7:
            out.append(p)
    return out


def flights(E, height):
    """Puts edges in a row, each the next one up from the one before: [[edge, ...], ...]. height: the ground at points."""
    if not E:
        return []
    ends = np.array([(p[0], p[-1]) for p in E])
    middle, d = np.array([along(p, 3)[1] for p in E]), ends[:, 1] - ends[:, 0]
    l = np.hypot(*d.T)
    d /= l[:, None]
    z = np.array([median(q) for q in height(np.concatenate([along(p, 5)[1:4] for p in E])).reshape(len(E), 3)])
    tree = shapely.STRtree(shapely.points(middle))
    lines = shapely.STRtree(np.array([LineString(p) for p in E], dtype=object))
    i, j = lines.query(np.array([LineString(p) for p in E], dtype=object), predicate="dwithin", distance=.8)
    s = i != j
    i, j = i[s], j[s]
    v = middle[j] - middle[i]
    side, on = np.abs(v[:, 0] * d[i, 1] - v[:, 1] * d[i, 0]), np.abs((v * d[i]).sum(axis=1))
    longer, shorter = np.maximum(l[i], l[j]), np.minimum(l[i], l[j])
    ok = (np.abs((d[i] * d[j]).sum(axis=1)) > .985) & (side > .17) & (side < .80) & (on < .25 * longer + .1) & (shorter > .55 * longer) & (z[j] > z[i] + .015) & (z[j] < z[i] + .5)
    i, j, side = i[ok], j[ok], side[ok]
    up, down = {}, {}
    for k in np.argsort(side, kind="stable"):
        a, b = int(i[k]), int(j[k])
        if a not in up and b not in down:
            up[a], down[b] = b, a
    out = []
    for a in sorted(up):
        if a not in down:
            row = [a]
            while row[-1] in up:
                row.append(up[row[-1]])
            out.append([E[k] for k in row])
    return out


def on_the_register(lines, height, free, width):
    """Flights along lines where the ground is steep. free(points): whether one may walk there."""
    out = []
    for line in lines:
        c = shapely.get_coordinates(line)
        d = np.diff(c, axis=0)
        turn = np.abs((np.degrees(np.arctan2(d[1:, 1], d[1:, 0]) - np.arctan2(d[:-1, 1], d[:-1, 0])) + 180) % 360 - 180)
        for part in np.split(np.arange(len(d)), np.flatnonzero(turn > 32) + 1):
            straight = LineString(c[part[0]:part[-1] + 2])
            trim = width / 2 if len(part) < len(d) else 0.0           # a landing in the corner
            if straight.length < 2 * trim + 2:
                continue
            s = np.arange(trim, straight.length - trim, .1)
            q = shapely.get_coordinates(shapely.line_interpolate_point(straight, s))
            z = height(q)
            if np.isnan(z).mean() > .1:
                continue
            z = ndimage.uniform_filter1d(np.interp(s, s[~np.isnan(z)], z[~np.isnan(z)]), 9)
            if z[-1] < z[0]:
                q, z = q[::-1], z[::-1]
            slope = ndimage.uniform_filter1d(np.gradient(z, .1), 15)
            steep = slope > STEEP
            label, n = ndimage.label(ndimage.binary_opening(ndimage.binary_closing(steep, iterations=6), iterations=6))
            for k in range(1, n + 1):
                at = np.flatnonzero(label == k)
                a, b = at[0], at[-1]
                rise = np.maximum.accumulate(z[a:b + 1])
                count = int(round((rise[-1] - rise[0]) / RISER))
                if count < 3:
                    continue
                where = np.interp(rise[0] + (rise[-1] - rise[0]) * np.arange(count) / count, rise + np.arange(len(rise)) * 1e-6, np.arange(a, b + 1))
                row = []
                for w in where:
                    m = min(int(w), len(q) - 2)
                    p = q[m] + (q[m + 1] - q[m]) * (w - m)
                    lo, hi = max(m - 8, 0), min(m + 8, len(q) - 1)
                    e = (q[hi] - q[lo]) / np.hypot(*(q[hi] - q[lo]))
                    e = np.array([-e[1], e[0]])
                    row.append((p, e))
                # As wide as the way is on the narrowest tenth of the flight.
                reach = np.arange(.2, width / 2 + .01, .1)
                sides = []
                for way in (-1, 1):
                    clear = np.array([free(p + e * way * reach[:, None]) for p, e in row])
                    sides.append(np.percentile(np.where(clear.all(axis=1), reach[-1], reach[np.argmin(clear, axis=1)] - .1), 10))
                if min(sides) > .45:
                    out.append([np.array([p - e * sides[0], p + e * sides[1]]) for p, e in row])
    return out


class Steps:
    def __init__(self):
        self.p, self.n, self.c, self.ramp, self.lead, self.wall, self.hole, self.sides = [], [], [], [], [], [], [], []

    def quad(self, q, n, color):
        q, n = np.asarray(q, float), np.asarray(n, float)
        turned = np.einsum("ij,ij->i", np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]), n) < 0
        q[turned] = q[turned][:, ::-1]
        self.p.append(q)
        self.n.append(n)
        self.c.append(np.tile(color, (len(q), 1)))

    def flight(self, row, height, handrail):
        """Draws one flight. Returns whether the ground is a slope there."""
        n = max(2, min(9, max(len(p) for p in row)))
        first = along(row[0], n)
        line = [first]
        for p in row[1:]:
            q = along(p, n)
            line.append(q if np.hypot(*(q[0] - line[-1][0])) + np.hypot(*(q[-1] - line[-1][-1])) < np.hypot(*(q[0] - line[-1][-1])) + np.hypot(*(q[-1] - line[-1][0])) else q[::-1])
        line = np.array(line)                                   # step, point, xy
        go = line[-1].mean(axis=0) - line[0].mean(axis=0)
        go /= np.hypot(*go)
        inner = lambda q: median(height(along(q, 7)[1:6]))
        z0, z1 = inner(line[0] - go * .3), inner(line[-1] + go * .3)
        count = len(line)
        if not np.isfinite(z0 + z1) or z1 - z0 < max(.3, .07 * count) or (z1 - z0) / count > .24:
            return False
        line = np.concatenate([line, line[-1:] + go * .32])           # the last step reaches a little onto the landing
        level = z0 + (z1 - z0) * np.arange(1, count + 1) / count
        before = np.r_[z0 - .25, level[:-1]]
        for k in range(count):
            a, b = line[k], line[k + 1]
            up = lambda q, h: np.column_stack([q, np.full(len(q), h)])
            top_a, top_b = up(a, level[k]), up(b, level[k])
            self.quad(np.stack([top_a[:-1], top_a[1:], top_b[1:], top_b[:-1]], axis=1), np.tile([0, 0, 1.0], (n - 1, 1)), TREAD)
            d = a[1:] - a[:-1]
            out = np.column_stack([d[:, 1], -d[:, 0], np.zeros(n - 1)]) / np.maximum(np.hypot(*d.T), 1e-6)[:, None]
            out *= np.where(out[:, :2] @ go > 0, -1, 1)[:, None]
            foot = up(a, before[k])
            self.quad(np.stack([foot[:-1], foot[1:], top_a[1:], top_a[:-1]], axis=1), out, FRONT)
            for e, o in ((0, 1), (-1, -2)):
                away = np.array([-(b[e] - a[e])[1], (b[e] - a[e])[0]])
                self.sides.append((a[e], b[e], level[k], min(before[k], level[k] - .2) - .12, away if away @ (a[e] - a[o]) > 0 else -away))
        for q, h, low, away in ((line[0], level[0], None, -go), (line[-1], level[-1], level[-1], go)):
            self.sides += [(q[m], q[m + 1], h, low, away) for m in range(n - 1)]
        self.hole.append(shapely.union_all(shapely.make_valid(shapely.polygons(np.concatenate([line[:-1], line[1:, ::-1]], axis=1)))))
        # The ramp one walks on.
        h = np.r_[z0, (level[:-1] + level[1:]) / 2, level[-1]]
        put = lambda k, e: (*line[k][e], h[k])
        self.ramp += [[put(k, 0), put(k, -1), put(k + 1, -1), put(k + 1, 0)] for k in range(count)]
        # Its ends dip into the ground, so that no foot is caught at an edge.
        for k, z, way in ((0, z0, -go), (count, level[-1], go)):
            a, b = line[k][0], line[k][-1]
            self.lead.append([(*a, z), (*b, z), (*(b + way * .6), z - .2), (*(a + way * .6), z - .2)])
        wide = np.hypot(*(line[0][-1] - line[0][0]))
        if handrail and count > 6:
            t = .5 if wide > 4.5 else .1 / wide
            at = lambda k, up: np.array([*(line[k][0] * (1 - t) + line[k][-1] * t), (level[min(k, count - 1)] if k < count else level[-1]) + up])
            self.bar(at(0, .92), at(count, .92), .028)
            for k in np.unique(np.linspace(0, count, max(int(np.hypot(*(line[-1].mean(axis=0) - line[0].mean(axis=0))) / 1.9), 1) + 1).round().astype(int)):
                self.bar(at(k, -.05), at(k, .92), .02)
            a, b = at(0, -.1), at(count, -.1)
            self.wall.append([a, b, b + [0, 0, 1.0], a + [0, 0, 1.0]])
        return True

    def close(self, height):
        """The walls around the steps, down to the ground where it is lower, up to it where it is higher. To be called once all flights are drawn."""
        if not self.sides:
            return
        a, b = (np.array([s[k] for s in self.sides]) for k in (0, 1))
        away = np.array([s[4] for s in self.sides])
        away = away / np.maximum(np.hypot(*away.T), 1e-6)[:, None]
        other = shapely.STRtree(self.hole).query(shapely.points((a + b) / 2 + away * .06), predicate="within")[0]
        high, inside = (np.stack([height(q - away * w) for q in (a, b)], axis=1) for w in (0, .06))
        high = np.where(high < inside + .4, high, inside)        # the wall of a terrace stands there already
        high[other] = np.nan                                      # the next flight begins there
        for (a, b, level, low, _), o, z in zip(self.sides, away, high):
            z = np.where(np.isnan(z), level, z)
            o = np.array([*o, 0])
            if low is None:                                       # the first riser: only what is too high in front of it
                low = level
            if z.min() < level - .004 or low < level and z.min() < level + .02:
                foot = max(min(low, z.min() - .12), level - 2)
                self.quad([[(*a, foot), (*b, foot), (*b, level), (*a, level)]], [o], SIDE)
            if z.max() > level + .01:
                q = [(*a, level - .06), (*b, level - .06), (*b, max(z[1], level)), (*a, max(z[0], level))]
                self.quad([q], [-o], SIDE)
                if z.max() > level + .05:
                    self.wall.append(np.array(q))

    def bar(self, a, b, r):
        d = (b - a) / np.linalg.norm(b - a)
        e = np.cross(d, [0, 0, 1.0]) if abs(d[2]) < .9 else np.array([1.0, 0, 0])
        e /= np.linalg.norm(e)
        f = np.cross(d, e)
        for u, v in ((e, f), (f, -e), (-e, -f), (-f, e)):
            self.quad([[a + (u + v) * r, b + (u + v) * r, b + (u - v) * r, a + (u - v) * r]], [u], RAIL)


def cut(t, holes, kinds=WALKED):
    """The ground without what lies under the steps."""
    if not holes:
        return t
    holes = np.array([g.buffer(-.01, join_style="mitre") for g in holes], dtype=object)
    walked = np.flatnonzero(np.isin(t["kind"], kinds))
    plan = shapely.polygons(t["pos"][walked][:, :, :2])
    i, j = shapely.STRtree(plan).query(holes, predicate="intersects")
    keep, pos, kind = np.ones(len(t["pos"]), bool), [], []
    for k in np.unique(j):
        rest = shapely.difference(plan[k], shapely.union_all(holes[i[j == k]]))
        p = t["pos"][walked[k]].astype(float)
        if rest.area > plan[k].area - 1e-6 or plan[k].area < 1e-4:
            continue
        keep[walked[k]] = False
        slope = np.linalg.solve(np.column_stack([p[:, :2] - p[0, :2], np.ones(3)]), p[:, 2])
        for g in shapely.get_parts(rest):
            if g.geom_type != "Polygon" or g.area < 1e-5:
                continue
            q = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(g))).reshape(-1, 4, 2)[:, :3]
            v, w = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
            area = v[:, 0] * w[:, 1] - v[:, 1] * w[:, 0]
            q[area < 0] = q[area < 0][:, ::-1]
            q = q[np.abs(area) > 1e-6]
            pos.append(np.concatenate([q, ((q - p[0, :2]) @ slope[:2] + slope[2])[..., None]], axis=2))
            kind.append(np.full(len(q), t["kind"][walked[k]]))
    return {**t, "pos": np.concatenate([t["pos"][keep], *pos]).astype(t["pos"].dtype), "kind": np.concatenate([t["kind"][keep], *kind]).astype(t["kind"].dtype)}


def build(r, t, levels, taken, bake, out):
    """Adds the steps of a sheet to `out`. taken: plans of the landmarks, which have steps of their own.
    Returns the ground without what is under the steps, what the player walks on (quads in Lambert 93, counterclockwise from above),
    the ends of that in the ground, and handrails and other walls (quads)."""
    area = r["area"]
    ground = bake.Tarmac(t, WALKED)
    height = lambda q: ground.at(q, None)
    frame = shapely.box(*area).buffer(-1)
    steps, drawn = Steps(), []
    zone = lambda f: shapely.MultiPoint(np.concatenate([f[0], f[-1]])).convex_hull.buffer(.3)
    parks = shapely.union_all([v["whole"] for k, v in r["parks"].items() if k != "yards"])
    for f in flights(edges(area), height):
        g = zone(f)
        if len(f) > 2 and frame.contains(g) and not g.intersects(taken) and steps.flight(f, height, not g.intersects(parks)):
            drawn.append(g)
    surveyed = len(drawn)
    known = shapely.union_all(drawn).buffer(2.5)
    lines = [q for g in sources_lines(frame) for q in shapely.get_parts(g.difference(known)) if q.geom_type == "LineString" and q.length > 2]

    def free(q):
        x, y = ((q[:, 0] - area[0]) * 2).astype(int), ((area[3] - q[:, 1]) * 2).astype(int)
        return np.isin(levels.kind[np.clip(y, 0, levels.kind.shape[0] - 1), np.clip(x, 0, levels.kind.shape[1] - 1)], (G.PATH, G.SIDEWALK))
    for f in on_the_register(lines, height, free, 3.6):
        g = zone(f)
        if frame.contains(g) and not g.intersects(taken) and not any(g.intersects(q) for q in drawn) and steps.flight(f, height, not g.intersects(parks)):
            drawn.append(g)
    none = np.zeros((0, 4, 3))
    if not steps.p:
        return t, none, none, none, (0, 0)
    steps.close(height)
    q, n, c = np.concatenate(steps.p), np.concatenate(steps.n), np.concatenate(steps.c)
    p = bake.quads(bake.to_game(q))
    n = np.repeat(np.stack([n[:, 0], n[:, 2], -n[:, 1]], axis=1), 2, axis=0)
    iron = (c == RAIL).all(axis=1).repeat(2)
    c = np.column_stack([c, np.zeros(len(c))]).repeat(2, axis=0)
    for s, finish, scale in ((~iron, (bake.LIMESTONE, bake.SURFACE), 3.0), (iron, (.45, bake.PAINTED), 1.0)):
        if s.any():
            out.add(p[s], np.repeat(n[s][:, None], 3, axis=1), 0, finish, bake.chunk_of(p[s].mean(axis=1)[:, [0, 2]]))
            out.c[-1] = c[s] / [scale, scale, scale, 1]

    def upward(q):
        q = np.array(q)
        a, b = q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]              # across: two corners may be one
        turned = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0] < 0
        q[turned] = q[turned][:, ::-1]
        return q
    return cut(t, steps.hole), upward(steps.ramp), upward(steps.lead), np.array(steps.wall).reshape(-1, 4, 3), (surveyed, len(drawn) - surveyed)


def sources_lines(frame):
    """The register's stairways on the ground."""
    out = []
    for g, p in sources.layer("troncon_de_route"):
        if p["nature"] == "Escalier" and p["position_par_rapport_au_sol"] == "0":
            q = shapely.force_2d(shapely.geometry.shape(g))
            if q.intersects(frame):
                out.append(q)
    return out
