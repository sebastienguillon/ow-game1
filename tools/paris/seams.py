"""Makes neighbouring sheets agree on the ground they share. A sheet judges a face by what it can see of it: where a street has no curbs in the
survey for a while, one sheet still finds the street and the other only a sidewalk that goes on for blocks. On the common edge that gave
strips of another surface and steps of 14 cm across the road. bake.py settles this after the step ground, before anything has a height.
"""
import numpy as np
import shapely
from shapely.geometry import LineString

import ground as G

# Which of two answers counts: the one that took evidence, rather than what is left when there is none.
FIRST = (G.HOUSE, G.WATER, G.BRIDGE, G.BRIDGE_WALK, G.STREET, G.QUAY, G.WALL, G.LANE, G.GARDEN, G.SIDEWALK, G.COURT)


def disputed(a, b, edge):
    """Where two sheets differ along their edge: [(surface, kind in a, kind in b)]."""
    F, kinds = [], []
    for r in (a, b):
        f, k = np.array(r["faces"], dtype=object), np.asarray(r["kinds"])
        s = shapely.dwithin(f, edge, .02) & (k >= G.HOUSE)
        F.append(f[s])
        kinds.append(k[s])
    i, j = shapely.STRtree(F[1]).query(F[0], predicate="intersects")
    s = kinds[0][i] != kinds[1][j]
    out = []
    for m, n in zip(i[s], j[s]):
        for g in shapely.get_parts(shapely.intersection(F[0][m], F[1][n], grid_size=G.SNAP)):
            if g.geom_type == "Polygon" and 2 * g.area / g.length > .15 and g.intersection(edge).length > .5:
                out.append((g, int(kinds[0][m]), int(kinds[1][n])))
    return out


def give(r, g, kind):
    """This surface gets another kind."""
    F, kinds = np.array(r["faces"], dtype=object), np.asarray(r["kinds"])
    cut = np.flatnonzero(shapely.intersects(F, g) & (kinds != kind))
    cut = cut[shapely.area(shapely.intersection(F[cut], g)) > .01]
    faces, new = [], []
    for k in cut:
        for part, its in ((shapely.difference(F[k], g, grid_size=G.SNAP), kinds[k]), (shapely.intersection(F[k], g, grid_size=G.SNAP), kind)):
            for q in shapely.get_parts(part):
                if q.geom_type == "Polygon" and q.area > .02:
                    faces.append(q)
                    new.append(its)
    r["faces"] = [*np.delete(F, cut), *faces]
    r["kinds"] = np.concatenate([np.delete(kinds, cut), np.array(new, int)]).astype(kinds.dtype)


def seen_whole(r, g):
    """Whether the face around this surface ends within what the sheet can see."""
    F = np.array(r["faces"], dtype=object)
    face = F[shapely.contains(F, g.point_on_surface())]
    return len(face) == 1 and face[0].boundary.intersection(shapely.box(*r["area"]).exterior).length < .5


def verdicts(a, b, edge):
    """What to change so that both see the same: [(0 for a or 1 for b, surface, kind)]. The sheet that sees the whole face is right."""
    out = []
    for g, ka, kb in disputed(a, b, edge):
        # A house is drawn as a whole by the sheet it belongs to: the ground below it does not matter.
        if ka not in FIRST[1:] or kb not in FIRST[1:]:
            continue
        whole = [seen_whole(r, g) for r in (a, b)]
        kind = min(ka, kb, key=FIRST.index) if whole[0] == whole[1] else (ka, kb)[whole.index(True)]
        out.append((int(kind == ka), g, kind))
    return out


def edge_between(core, other):
    """The line between two cores (x0, y0, x1, y1), or None."""
    line = shapely.intersection(shapely.box(*core), shapely.box(*other))
    return line if line.geom_type == "LineString" else None


def rims(t, core):
    """The finished ground along the four sides of a sheet's core: {(0 for x or 1 for y, where): rows of start, height, end, height, kind}."""
    out = {}
    for axis, at in ((0, core[0]), (0, core[2]), (1, core[1]), (1, core[3])):
        p = t["pos"]
        on = np.abs(p[:, :, axis] - at) < .005
        rows = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            s = on[:, a] & on[:, b] & (np.abs(p[:, a, 1 - axis] - p[:, b, 1 - axis]) > .01)          # no upright sides
            q = np.column_stack([p[s, a, 1 - axis], p[s, a, 2], p[s, b, 1 - axis], p[s, b, 2], np.asarray(t["kind"])[s]])
            back = q[:, 0] > q[:, 2]
            q[back, :4] = q[back][:, [2, 3, 0, 1]]
            rows.append(q)
        out[axis, at] = np.unique(np.concatenate(rows).round(3), axis=0)
    return out


def heights_along(rows, u, z, kind=None, most=.6):
    """The height that the ground of a rim has at the places u along it: of several (a curb, a wall) the one closest to z. NAN if none is within `most`."""
    out = np.full(len(u), np.nan)
    order = np.argsort(u)
    for m in np.array_split(order, max(len(u) // 500, 1)):
        near = rows[(rows[:, 2] > u[m].min() - .01) & (rows[:, 0] < u[m].max() + .01)] if len(m) else rows[:0]
        if not len(near):
            continue
        at = u[m][:, None]
        high = near[:, 1] + (near[:, 3] - near[:, 1]) * np.clip((at - near[:, 0]) / (near[:, 2] - near[:, 0]), 0, 1)
        cost = np.abs(high - z[m][:, None]) + np.where(np.maximum(near[:, 0] - at, at - near[:, 2]) > .015, np.inf, 0)
        if kind is not None:
            cost += .03 * (near[:, 4] != kind[m][:, None])
        best = cost.argmin(axis=1)
        s = cost[np.arange(len(m)), best] < most
        out[m[s]] = high[s, best[s]]
    return out


def only_height(rows, u, z):
    """The height of a rim at the places u where it has a single level, whatever the difference: a ditch that one of two sheets took for a building site,
    or a wall that only one of them has. It runs out towards the edge then. NAN where the rim has a wall."""
    out = np.full(len(u), np.nan)
    for n in range(len(u)):
        there = rows[(rows[:, 0] < u[n] + .03) & (rows[:, 2] > u[n] - .03)]
        if len(there) and not (there[:, 4] == G.WALL).any():
            high = there[:, 1] + (there[:, 3] - there[:, 1]) * np.clip((u[n] - there[:, 0]) / (there[:, 2] - there[:, 0]), 0, 1)
            if np.ptp(high) < .25 and abs(high.mean() - z[n]) < 5:
                out[n] = high[np.abs(high - z[n]).argmin()]
    return out


def meet(t, core, rim_of):
    """Every sheet smooths the ground by itself, and on a steep bank the results differed by up to 0.3 m. Here the ground of a sheet takes over the line that
    the sheet to the west and the one to the north have along the common edge: the heights, and the corners in between, which split its triangles.
    rim_of(west, north): the rims of the sheet so many further, or None."""
    x0, y0, x1, y1 = core
    for axis, at, from_, to, neighbour in ((0, x0, y0, y1, (1, 0)), (1, y1, x0, x1, (0, 1))):
        rim = rim_of(*neighbour)
        if rim is None:
            continue
        rim, pos, kinds = rim[axis, at], t["pos"].copy(), np.asarray(t["kind"])
        on = (np.abs(pos[:, :, axis] - at) < .005) & (pos[:, :, 1 - axis] > from_ - .005) & (pos[:, :, 1 - axis] < to + .005)
        i, k = np.nonzero(on)
        # At the corner of four sheets the one in the north-west counts.
        corner = np.abs(pos[i, k, 0] - x0) + np.abs(pos[i, k, 1] - y1) < .01
        across = rim_of(1, 1)
        for rows, mine in ((rim, ~corner), (across[axis, at] if across is not None else rim, corner)):
            z = heights_along(rows, pos[i[mine], k[mine], 1 - axis], pos[i[mine], k[mine], 2], kinds[i[mine]])
            z = np.where(np.isnan(z), only_height(rows, pos[i[mine], k[mine], 1 - axis], pos[i[mine], k[mine], 2]), z)
            s = ~np.isnan(z)
            pos[i[mine][s], k[mine][s], 2] = z[s]
        knots = np.unique(np.concatenate([rim[:, 0], rim[:, 2]]))
        gone, new, like = [], [], []
        for n in np.flatnonzero(on.sum(axis=1) == 2):
            c = int(np.flatnonzero(~on[n])[0])
            a, b, tip = pos[n, (c + 1) % 3], pos[n, (c + 2) % 3], pos[n, c]
            ua, ub = a[1 - axis], b[1 - axis]
            u = knots[(knots > min(ua, ub) + .03) & (knots < max(ua, ub) - .03)]
            if not len(u):
                continue
            z = a[2] + (b[2] - a[2]) * (u - ua) / (ub - ua)
            high = heights_along(rim, u, z, np.full(len(u), kinds[n]))
            if np.isnan(high).any():                    # at the foot of a wall that only the neighbour has a corner at, its ground can lie some metres off the straight line
                same = rim[rim[:, 4] == kinds[n]]
                ends = heights_along(same, np.array([ua, ub]), np.array([a[2], b[2]]), most=.03) if len(same) else np.array([np.nan])
                if not np.isnan(ends).any():
                    high = np.where(np.isnan(high), heights_along(same, u, z, most=5.0), high)
            s = np.abs(high - z) > .01                 # not where there is none
            if not s.any():
                continue
            u, high = (v[s][::1 if ub > ua else -1] for v in (u, high))
            line = np.zeros((len(u) + 2, 3))
            line[0], line[-1] = a, b
            line[1:-1, axis], line[1:-1, 1 - axis], line[1:-1, 2] = at, u, high
            gone.append(n)
            new += [(p, q, tip) for p, q in zip(line[:-1], line[1:])]
            like += [n] * (len(line) - 1)
        # The curbs and other upright sides that end on the edge move with the ground.
        moved = {(round(float(v[1 - axis]), 2), round(float(v[2]), 2)): float(w) for v, w in zip(t["pos"][i, k], pos[i, k, 2])}
        quad = t["quad"].copy()
        for a, b in zip(*np.nonzero(np.abs(quad[:, :, axis] - at) < .005)):
            quad[a, b, 2] = moved.get((round(float(quad[a, b, 1 - axis]), 2), round(float(quad[a, b, 2]), 2)), quad[a, b, 2])
        t = {**t, "pos": pos, "quad": quad}
        if gone:
            stay = np.setdiff1d(np.arange(len(pos)), gone)
            count = len(pos)
            t = {key: v[np.concatenate([stay, like])] if isinstance(v, np.ndarray) and len(v) == count else v for key, v in t.items()}
            t["pos"][len(stay):] = np.array(new)
    return t
