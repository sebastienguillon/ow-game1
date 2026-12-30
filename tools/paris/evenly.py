"""Takes steps out of ordinary streets, at the export, after ring.cut.

Beyond the city's border no survey says where a roadway ends (`roadside` in ground.py), and beside the ring road the ground scan has slopes, floors of cuttings and the edges of bridges under it.
What is lower than the street then lies within its outline, and the triangles, up to 10 m long, carry the step across the lanes: cars fell down 1 to 4 m there or ran against it.
`mend` looks along every lane of a sheet for such steps. Around them the lanes and turns get new heights, that follow the scan where most of it agrees and never climb by more than `STEEP`.
Only the strip under the lanes changes, with a small wall at its edge where the ground beside it lies lower.
"""
import numpy as np
import scipy.ndimage
import scipy.sparse
import scipy.sparse.linalg
import shapely
from scipy.spatial import cKDTree
from shapely.geometry import LineString, box

import ring
import terrain as T

STEEP = .13
REACH, BEYOND = 45.0, 12.0         # around a step the heights are free, and a little further they are known (m)
HALF = 2.1                         # of the strip under a lane
ENDS = 18                          # of the lanes that go with a turn (m)
FAULT = dict(tilt=.6, step=.6)     # across 1.6 m and along 1.5 m
SPAN, HOLE = 25, 2.0               # What lies this much lower (m) over less than so many metres of a street is a hole in it: the ring road's own ground, seen through the end of a bridge.


def _ways(n):
    """The lanes and turns that lie on the ground and don't belong to the ring road, as lists of points. A turn comes with the ends of its lanes, or nobody could say that it lies in a hole."""
    lanes = n["lanes"]
    fine = [l["points"][:, :2] for l in lanes]
    tail = [q[max(len(q) - 1 - ENDS // 6, 0):-1] for q in fine]                      # a point every 6 m
    out = [q for q, l in zip(fine, lanes) if "pieces" not in l and not l["under"]]
    for t in n["turns"]:
        a, b = t["start"], t["end"]
        if ring.pieces_of(t, lanes) or lanes[a]["under"] or lanes[b]["under"]:
            continue
        out.append(np.concatenate([tail[a] if "pieces" not in lanes[a] else fine[a][:0], t["points"][:, :2], fine[b][1:1 + ENDS // 6] if "pieces" not in lanes[b] else fine[b][:0]]))
    return out


def _sampled(ways, frame):
    """Places every metre: (xy, number of the way, direction)."""
    xy, of, along = [], [], []
    for k, p in enumerate(ways):
        g = LineString(p)
        if g.length < .5 or not g.intersects(frame):
            continue
        s = np.linspace(0, g.length, max(int(np.ceil(g.length)), 2) + 1)
        q = shapely.get_coordinates(shapely.line_interpolate_point(g, s))
        d = np.gradient(q, axis=0)
        xy.append(q)
        of.append(np.full(len(q), k))
        along.append(d / np.maximum(np.hypot(*d.T), 1e-9)[:, None])
    if not xy:
        return np.zeros((0, 2)), np.zeros(0, int), np.zeros((0, 2))
    return np.concatenate(xy), np.concatenate(of), np.concatenate(along)


def _solve(z, low, fixed, a, b, long, c, d):
    """Heights close to z for most places, that change by no more than STEEP from a to b (long m apart), are the same at c and d (side by side) and stay above low."""
    n, out = len(z), z.copy()
    for turn in range(80):
        near = 1 / np.maximum(np.abs(out - z), .05)                          # the sum of the differences, not of their squares: a wall under the scan has no say
        near[fixed] = 1e6
        under = (out < low) & ~fixed
        near[under] = 1e4
        slope = (out[b] - out[a]) / long
        more = np.where(np.abs(slope) > STEEP * .97, 4000.0, 2.0) / long
        want = np.clip(slope, -STEEP, STEEP) * long
        side = np.full(len(c), 30.0)
        i, j, w = np.concatenate([a, c]), np.concatenate([b, d]), np.concatenate([more, side])
        t = np.concatenate([np.where(np.abs(slope) > STEEP * .97, want, 0.0), np.zeros(len(c))])
        m = scipy.sparse.coo_matrix((np.concatenate([near, w, w, -w, -w]), (np.concatenate([np.arange(n), i, j, i, j]), np.concatenate([np.arange(n), i, j, j, i]))), (n, n)).tocsc()
        right = near * np.where(under, low, z)
        np.add.at(right, i, -w * t)
        np.add.at(right, j, w * t)
        new = scipy.sparse.linalg.spsolve(m, right)
        if np.abs(new - out).max() < .002:
            return new
        out = out + (new - out) * .7
    return out


def mend(t, area, levels, n, B, r, log=print):
    """t: the triangles of terrain.build after ring.cut."""
    frame = box(*area).buffer(-4)
    xy, of, way = _sampled(_ways(n), frame)
    decks = shapely.union_all([g for g, _, _ in r["decks"]]).buffer(4)                 # the bridges of the city have their own care
    ok = shapely.contains_xy(frame, *xy.T) & ~shapely.contains_xy(decks, *xy.T)
    tarmac = B.Tarmac(t)
    side = np.column_stack([-way[:, 1], way[:, 0]]) * .8
    z, left, right = np.full((3, len(xy)), np.nan)
    z[ok], left[ok], right[ok] = (tarmac.at(q, None) for q in (xy[ok], (xy + side)[ok], (xy - side)[ok]))
    same = lambda k: np.append(of[k:] == of[:-k], np.zeros(k, bool))
    wrong = np.abs(left - right) > FAULT["tilt"]
    drop = np.flatnonzero(same(1))
    long = np.hypot(*(xy[drop + 1] - xy[drop]).T)
    wrong[drop] |= np.abs(z[drop + 1] - z[drop]) > FAULT["step"] / 1.5 * np.maximum(long, .3)
    closed = z.copy()
    for a, b in ring.runs(~np.isnan(z)):
        for u in np.split(np.arange(a, b), np.flatnonzero(np.diff(of[a:b])) + 1):
            if len(u) > 4:
                closed[u] = scipy.ndimage.grey_closing(z[u], min(SPAN, 2 * len(u) - 1), mode="nearest")
    hole = closed - z > HOLE
    # Not where the ring road's own ground is, which ring.cut has set right.
    tree = ring.ground()[0]
    own = shapely.union_all([g.buffer(1.0) for g in tree.geometries[tree.query(box(*area), predicate="intersects")]])
    if hole.any():
        own = own.difference(shapely.union_all(shapely.points(xy[hole])).buffer(4.0))
    on_ring, low = shapely.contains_xy(own, *xy.T), np.full(len(xy), -1e3)
    for s in ring.tunnels(area):                                                     # and no street goes through the ceiling of a tunnel
        m = np.flatnonzero(shapely.contains_xy(s.shape.buffer(.5), *xy.T))
        if len(m):
            f = s.field.height(*xy[m].T, 14.0)
            f = np.where(np.isnan(f), np.nanmedian(f), f)
            low[m] = np.maximum(low[m], s.ceiling(*xy[m].T, f) + .12)
    places = np.flatnonzero((wrong | hole) & ~on_ring)
    if not len(places):
        return t
    find = cKDTree(xy)
    label = np.full(len(places), -1)
    near = cKDTree(xy[places])
    count = 0
    for k in range(len(places)):                                                     # those that hang together
        if label[k] >= 0:
            continue
        todo = [k]
        label[k] = count
        while todo:
            for j in near.query_ball_point(xy[places[todo.pop()]], REACH):
                if label[j] < 0:
                    label[j] = count
                    todo.append(j)
        count += 1
    pos, kind, quad, normal, quad_kind = t["pos"], t["kind"], t["quad"], t["quad_normal"], t["quad_kind"]

    def faults(tarmac, some):
        """How much is wrong at these places and right behind them."""
        z, l, r = (tarmac.at(q, None) for q in (xy[some], (xy + side)[some], (xy - side)[some]))
        after = np.flatnonzero(np.isin(some[:-1], drop) & (np.diff(some) == 1))
        slope = np.abs(z[after + 1] - z[after]) / np.maximum(np.hypot(*(xy[some[after + 1]] - xy[some[after]]).T), .3)
        return np.nansum(np.maximum(np.abs(l - r) - FAULT["tilt"] * .6, 0)) + np.nansum(np.maximum(slope - FAULT["step"] / 1.5 * .6, 0)) + np.isnan(z).sum()
    for k in range(count):
        if not wrong[places[label == k]].any():                                      # an even dip
            continue
        core = xy[places[label == k]]
        away = cKDTree(core).query(xy, distance_upper_bound=REACH + BEYOND)[0]
        some = np.flatnonzero(np.isfinite(away) & ok & ~np.isnan(z))
        q, now = xy[some], z[some]
        # The heights of the scan, smoothed. What the ring road has set holds.
        fixed = (away[some] > REACH) | on_ring[some]
        want = np.maximum(levels.at(np.full(len(some), T.UPPER), *q.T) - T.STEP / 2, low[some])
        want = np.where(fixed, now, np.where(hole[some], closed[some], want))
        number = np.full(len(xy), -1)
        number[some] = np.arange(len(some))
        a = some[np.isin(some, drop) & (number[np.minimum(some + 1, len(xy) - 1)] >= 0)]
        a, b = number[a], number[a + 1]
        c, d = cKDTree(q).query_pairs(3.4, output_type="ndarray").T if len(q) > 1 else np.zeros((2, 0), int)
        lanes = of[some]
        apart = (lanes[c] != lanes[d]) & (np.abs(want[c] - want[d]) < 2.0) & (np.abs((q[c] - q[d]) @ np.eye(2) * way[some][c]).sum(axis=1) < .8)       # beside each other, not one after the other
        new = _solve(want, low[some], fixed, a, b, np.maximum(np.hypot(*(q[a] - q[b]).T), .2), c[apart], d[apart])
        moved = np.abs(new - now) > .04
        if not moved.any():
            continue
        # The strip: whole pieces of lanes from the first place that moves to the last.
        strips = []
        for l in np.unique(lanes):
            m = np.flatnonzero(lanes == l)
            for u, v in ring.runs(moved[m]):
                s = m[max(u - 2, 0):v + 3]
                for s in np.split(s, np.flatnonzero(np.hypot(*np.diff(q[s], axis=0).T) > 1.6) + 1):
                    if len(s) > 1:
                        strips.append(LineString(q[s]).buffer(HALF, cap_style="flat"))
        region = shapely.union_all(strips).buffer(.3, join_style="mitre").buffer(-.3, join_style="mitre").difference(own.buffer(-.9)).intersection(frame.buffer(3.9)).difference(decks.buffer(-3.9))
        region = shapely.union_all([g for g in shapely.get_parts(region) if g.geom_type == "Polygon" and g.area > .3]).simplify(.02)
        if region.is_empty:
            continue
        near_, height = cKDTree(q), new

        def at(x, y):
            far, i = near_.query(np.column_stack([x, y]), k=min(6, len(q)))
            w = 1 / (far + .15) ** 3
            lead = height[i[:, :1]]
            w = np.where(np.abs(height[i] - lead) < 1.0, w, 0)
            return (w * height[i]).sum(axis=1) / w.sum(axis=1)
        was = pos, kind, quad, normal, quad_kind
        i = np.abs(new - now).argmax()
        said = ("  a step taken out of a street at game position %.0f, %.0f: up to %.1f m, %d m2, slopes up to %.0f%%" % (q[i, 0] - 652000, 6861800 - q[i, 1], abs(new - now)[i], region.area,
            100 * (np.abs(new[a] - new[b]) / np.maximum(np.hypot(*(q[a] - q[b]).T), .2)).max() if len(a) else 0))
        before = faults(B.Tarmac({**t, "pos": pos, "kind": kind}), some)
        quad, normal, quad_kind = ring.opened_up(quad, normal, quad_kind, region.buffer(-.05), lambda x, y: (at(x, y) - .02, at(x, y) + 4.0))
        pos, kind, up = ring.smooth(pos, kind, region, at, None)
        quad, normal, quad_kind = np.concatenate([quad, up]), np.concatenate([normal, ring.standing(up)]), np.append(quad_kind, np.full(len(up), T.WALL))
        after = faults(B.Tarmac({**t, "pos": pos, "kind": kind}), some)
        if after > .8 * before:                                 # other roads cross there at heights of their own
            pos, kind, quad, normal, quad_kind = was
            log("  a step left in a street at game position %.0f, %.0f (%.1f to %.1f)" % (q[i, 0] - 652000, 6861800 - q[i, 1], before, after))
        else:
            log(said)
    return {**t, "pos": pos, "kind": kind, "quad": quad, "quad_normal": normal, "quad_kind": quad_kind}
