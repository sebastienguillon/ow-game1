"""Closes the famous buildings where one could look into them. bake.make_landmark calls both for each model, with p, n: triangles (k, 3, 3) and their normals, finish: (k,). Both return the three with
what is new at the end, and for each triangle the number of the one it was made from.

backs  A triangle of the game has one side only: from behind one looks through it. The drawing tools leave out the backs of nearly everything, because nobody sees them, but a front that rises above
       the roof behind it, a belfry with open windows, a gate that stands by itself or a roof that reaches out over the wall does show its back. This looks at the finished model from all around, from
       above and from below, and wherever the nearest triangle turns its back, the wall around it gets a second face the other way.
feet   Most models stand on one level, but the ground slopes. A wall that ends above the ground, with nothing below it, is carried down into it. High above the ground it is an arch or a house on stilts,
       unless it goes on below the level that the model was drawn for: then it was to end in the ground, and only the slope is steeper than somebody thought. The same goes for what is low, such as the plinth
       of a monument: a railing or a bench is left alone.
"""
import numpy as np
import shapely
from scipy.spatial import cKDTree

VIEWS = [(a, 14) for a in range(0, 360, 30)] + [(a, 42) for a in range(15, 360, 45)] + [(a, -30) for a in range(0, 360, 30)]           # from where, how steep: degrees
NEAR = 2.0                      # m: how far around a place that was seen a wall gets its back
OPENING = 2.1                   # m: a wall that ends higher above the ground than this is meant to: an arch, a house on stilts
TALL = 1.6                      # m: anything lower is a parapet, a railing or a bench
DEEP = .3                       # m: how far a wall goes on below the ground
BELOW = .7                      # m: how far below its own level a model has a wall that is to end in the ground
PLINTH = .2                     # m: the same for anything lower than TALL
FAR = 10.0                      # m: further down than this nothing is carried: the keystone of a bridge over a ravine lies below the level of its road, too


def backs(p, n, finish, plan, at):
    """plan: what stands on the ground. Nobody looks up through that. at: the height of the ground at points (k, 2)."""
    flat = n.mean(axis=1)
    q, of, seen = _seen(p, flat / np.maximum(np.linalg.norm(flat, axis=1), 1e-9)[:, None], plan, at)
    if not seen.any():
        return p, n, finish, np.arange(len(p))
    # A wall is many triangles, and the pictures miss the small ones: all go together that lie in one plane, are of one kind and near a place that was seen.
    plane = np.column_stack([np.round(flat, 2), np.round((p[:, 0] * flat).sum(axis=1), 1), finish])
    plane = np.unique(plane, axis=0, return_inverse=True)[1].ravel()
    own = np.isin(plane[of], np.unique(plane[of[seen]]))
    q = np.column_stack([q, plane[of] * 1e3])
    near = cKDTree(q[seen]).query(q[own], distance_upper_bound=NEAR)[0] < NEAR
    marked = np.zeros(len(p), bool)
    marked[of[own][near]] = True
    return np.concatenate([p, p[marked][:, ::-1]]), np.concatenate([n, -n[marked][:, ::-1]]), np.concatenate([finish, finish[marked]]), np.concatenate([np.arange(len(p)), np.flatnonzero(marked)])


def _seen(p, n, plan, at):
    """Points all over the triangles, the triangle that each lies on, and whether it is seen from behind."""
    area = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / 2
    size = float(np.clip(np.sqrt(area.sum()) / 450, .15, .8))                                  # of a pixel
    rng = np.random.default_rng(7)
    of = np.repeat(np.arange(len(p)), np.maximum(1, rng.poisson(np.minimum(area * 4.0 / size ** 2, 1e6))))
    u, v = rng.random((2, len(of)))
    over = u + v > 1
    u[over], v[over] = 1 - u[over], 1 - v[over]
    q = p[of, 0] + u[:, None] * (p[of, 1] - p[of, 0]) + v[:, None] * (p[of, 2] - p[of, 0])
    # From below: what is in the ground doesn't count, and a floor keeps one from looking into the building.
    x0, y0, x1, y1 = plan.bounds
    floor = np.stack(np.meshgrid(np.arange(x0, x1, size * .7), np.arange(y0, y1, size * .7)), axis=-1).reshape(-1, 2)
    shapely.prepare(plan)
    floor = floor[shapely.contains_xy(plan, *floor.T)]
    floor = np.column_stack([floor, at(floor)]) if len(floor) else np.zeros((0, 3))
    free = np.ones(len(q), bool)
    low = q[:, 2] < (floor[:, 2].max() if len(floor) else at(q[:1, :2])[0]) + 3
    free[low] = q[low, 2] > at(q[low, :2])
    middle = q.mean(axis=0)
    above, below = (q - middle, np.arange(len(q))), (np.concatenate([q[free], floor]) - middle, np.concatenate([np.flatnonzero(free), np.full(len(floor), -1)]))
    out = np.zeros(len(q) + 1, bool)                                                           # the last one: the floor
    for turn, steep in VIEWS:
        w, which = above if steep > 0 else below
        a, e = np.radians(turn), np.radians(steep)
        eye, right = np.array([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)]), np.array([-np.sin(a), np.cos(a), 0.0])
        x, y = (np.floor((w @ d) / size).astype(int) for d in (right, np.cross(eye, right)))
        x, y = x - x.min() + 1, y - y.min() + 1
        wide, high = x.max() + 2, y.max() + 2
        face = np.where(which < 0, 1.0, (n @ eye)[of[which]])
        near = np.argsort(w @ eye + np.where(face > 0, .1, 0.0))                               # where two lie in the same place, the one that faces us
        picture = np.full(wide * high, -1)
        picture[(y * wide + x)[near]] = near
        behind = ((picture >= 0) & (np.where(picture >= 0, face[picture], 0) < -.08)).reshape(high, wide)
        behind = behind & np.roll(behind, 1, 0) & np.roll(behind, -1, 0) & np.roll(behind, 1, 1) & np.roll(behind, -1, 1)     # a single pixel is a gap between two points
        out[which[picture[behind.ravel()]]] = True
    return q, of, out[:-1]


def feet(p, n, finish, at, but=(), zero=-np.inf):
    """at: the height of the ground at points (k, 2). but: finishes that end above the ground, such as the iron of a railing. zero: the level that the model was drawn for, above the sea like all heights here."""
    flat, same = n.mean(axis=1), (p, n, finish, np.arange(len(p)))
    wall = (np.abs(flat[:, 2]) < .25) & ~np.isin(finish, but)
    low = p[..., 2].min(axis=1)
    if not wall.any():
        return same
    corners = p.reshape(-1, 3)[:, :2]
    around = np.stack(np.meshgrid(*(np.linspace(corners[:, k].min(), corners[:, k].max(), 24) for k in range(2))), axis=-1).reshape(-1, 2)
    near = low < max(at(around).max(), zero) + OPENING + TALL + 1
    a, b, c = (np.concatenate([p[wall & near][:, (k + j) % 3] for j in range(3)]) for k in range(3))
    of = np.tile(np.flatnonzero(wall & near), 3)
    length = np.linalg.norm((b - a)[:, :2], axis=1)
    ok = (c[:, 2] > np.maximum(a[:, 2], b[:, 2]) + 1e-3) & (length > .02) & (np.abs(a[:, 2] - b[:, 2]) < .6 * length)
    a, b, of = a[ok], b[ok], of[ok]
    out = flat[of] * [1, 1, 0] * .3
    ground = np.stack([at(((1 - t) * a + t * b + out)[:, :2]) for t in np.linspace(0, 1, 9)])
    hangs = np.minimum(a[:, 2], b[:, 2]) - ground.min(axis=0)
    ok = (hangs > .02) & ((hangs < OPENING) | (np.maximum(a[:, 2], b[:, 2]) < zero - BELOW) & (hangs < FAR))
    a, b, of, ground = a[ok], b[ok], of[ok], ground[:, ok]
    if not len(a):
        return same
    # Everything there is near the ground, as points a hand's breadth apart along its edges.
    s, e = (np.concatenate([p[near][:, (k + j) % 3] for j in range(3)]) for k in range(2))
    many = np.clip(np.ceil(np.linalg.norm(e - s, axis=1) / .2), 1, 600).astype(int) + 1
    i = np.repeat(np.arange(len(s)), many)
    t = (np.arange(len(i)) - np.repeat(np.cumsum(many) - many, many)) / np.repeat(many - 1, many)
    q = s[i] + t[:, None] * (e - s)[i]
    tree = cKDTree(q[:, :2])
    middle = (a + b) / 2
    free = np.array([len(k) > 0 and q[k, 2].min() > z - .06 and (q[k, 2].max() > z + TALL or z < zero - PLINTH) for k, z in zip(tree.query_ball_point(middle[:, :2], .45), middle[:, 2])])
    if not free.any():
        return same
    a, b, of, ground = a[free], b[free], of[free], ground[:, free]
    c, d = b.copy(), a.copy()
    c[:, 2], d[:, 2] = np.minimum(ground[4:].min(axis=0) - DEEP, b[:, 2]), np.minimum(ground[:5].min(axis=0) - DEEP, a[:, 2])
    new = np.concatenate([np.stack([a, b, c], axis=1), np.stack([a, c, d], axis=1)])
    of = np.tile(of, 2)
    return np.concatenate([p, new]), np.concatenate([n, np.repeat(flat[of][:, None], 3, axis=1)]), np.concatenate([finish, finish[of]]), np.concatenate([same[3], of])
