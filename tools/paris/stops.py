"""Where cars wait before a junction (assets/paris/stops.bin): how far short of the painted line, on the lanes that end in the way of others.

  python stops.py          (4 seconds; bake.py does it at the end of every bake)

A lane ends at its stop line. At some 600 junctions a turn from another street passes so close to that point that a car which waits there blocks it, and the two
wait for each other. For each lane a waiting car is moved back until everybody else has room to pass, by the measure of TrafficManager._gap_corridor. The lines
on the street stay where they are.

It is not only the turns of the same junction that count. Where several junctions lie close together, a lane between them, or a turn of the next one, can lead right
through the place too: on the Place de Dublin, whoever came from the Rue de Turin or the Rue de Moscou drove into the cars that waited in the Rue
de Léningrad.
"""
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

from packed import read

HALF, WIDE = 2.2, .88           # half the length and the width of a car
BEFORE = .5                     # ParisDriver.STOP_BEFORE
BESIDE, FACING = .32, .15       # the room that whoever drives past wants beside its own half width, and beside a car that faces it
STEP, MOST = .5, 14.0           # how far back is tried (m)
SPARE = .1                      # Where two lanes lie closer together than that all the way, the others get as much as they ever get, less this.
TWO = 10.8                      # room for two cars, one behind the other (m)
NEAR = 6.0                      # A way that stays further than this from every place where the car could wait doesn't matter (m).
EVERY = .25                     # The ways have a point at least so often (m).
FREE = 2                        # ParisRoads.node_lights: the ring road, where nobody stops


def dense(points, at):
    """All ways (x, y, z) with a point at least every EVERY metres, and where each begins."""
    step = np.hypot(*np.diff(points[:, [0, 2]], axis=0, prepend=points[:1, [0, 2]]).T)
    step[at[:-1]] = 0
    d = np.cumsum(step)
    long = d[at[1:] - 1] - d[at[:-1]]
    count = np.maximum(np.ceil(long / EVERY), 1).astype(int) + 1
    first = np.r_[0, np.cumsum(count)]
    of = np.repeat(np.arange(len(count)), count)
    x = d[at[:-1]][of] + (np.arange(first[-1]) - first[of]) * (long / (count - 1))[of]
    # One way after the other along a single line: a step of 1 m between them keeps their ends apart.
    apart = np.repeat(np.arange(len(count)), np.diff(at))
    return np.column_stack([np.interp(x + of, d + apart, points[:, k]) for k in range(3)]), first


def along(v):
    return v / np.maximum(np.hypot(*v.T), 1e-6)[:, None]


def spare(middle, ahead, way):
    """How much more room than it needs a car on this way has beside one that stands at each of these places (m)."""
    v = way[None, :, [0, 2]] - middle[:, None]
    a = np.abs((v * ahead[:, None]).sum(2)) - HALF
    b = np.abs(v[..., 0] * ahead[:, None, 1] - v[..., 1] * ahead[:, None, 0]) - WIDE
    room = np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0)
    facing = ahead @ along(np.gradient(way[:, [0, 2]], axis=0)).T < -.5
    return (room - WIDE - np.where(facing, FACING, BESIDE)).min(1)


def held(lane, turns, others):
    """How far back a car has to wait on this lane so that everybody gets past, and whether they do then. The turns of its own junction come first: whoever waits here waits
    for them, and they for the car if it is in their way. If nothing suits the others as well, most of them must. But they never take the room for a second car from a short piece
    of street: that car would stand on the junction behind (Place Edmond Rostand)."""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(lane[:, [0, 2]], axis=0).T))]
    back = np.arange(0, min(MOST, max(d[-1] - 2 * HALF - BEFORE, 0)) + .01, STEP)      # not with its tail in the junction behind
    s = np.maximum(d[-1] - BEFORE - HALF - back, 0)
    at = lambda x: np.column_stack([np.interp(x, d, lane[:, k]) for k in (0, 2)])
    middle, ahead = at(s), along(at(s + 1.0) - at(s - 1.0))
    room = np.array([spare(middle, ahead, w) for w in turns + others])
    fits = room >= np.minimum(room.max(1, keepdims=True) - SPARE, 0)
    first = fits[:len(turns)].all(0)
    if not first.any():      # Stop where the one with the least room has the most.
        return back[np.argmax(room[:len(turns)].min(0))], False
    first &= back <= max(back[np.argmax(first)], d[-1] - TWO)
    best = np.argmax(np.where(first, fits.sum(0), -1))
    return back[best], fits[:, best].all()


def make(out, write, log=print):
    """Reads the finished map in the folder `out` and writes stops.bin."""
    r = read(os.path.join(out, "roads.bin"))
    points, turns = (r[k].reshape(-1, 3).astype(float) for k in ("lane_points", "turn_points"))
    at, count = r["lane_at"], len(r["lane_to"])
    arm, start, end, fast = r["lane_to"], r["turn_from"], r["turn_to"], np.frombuffer(r["lane_fast"], "u1")
    node = r["arm_node"][arm]
    # The ways are all lanes and, behind them, all turns.
    way, first = dense(np.r_[points, turns], np.r_[at, r["turn_at"][1:] + at[-1]])
    of = np.repeat(np.arange(len(first) - 1), np.diff(first))
    tree = cKDTree(way[:, [0, 2]])
    from_arm = np.r_[arm, arm[start]]                    # whoever comes from the same street waits, too, or is gone
    before = [set() for _ in range(count)]               # the way to a lane: whoever is on it comes from behind
    for t, (a, b) in enumerate(zip(start, end)):
        before[b].update((a, count + t))
    # A lane that one gets to from a single street only (the other side of a dead end) is no concern of those who wait in that street.
    low, high = np.full(count, len(r["arm_node"])), np.full(count, -1)
    np.minimum.at(low, end, arm[start])
    np.maximum.at(high, end, arm[start])
    only_from = np.r_[np.where(low == high, low, -1), np.full(len(start), -1)]
    has_way = np.bincount(start, minlength=count) > 0
    back, tight = np.zeros(count), 0
    # On most lanes nobody else comes close to the car that waits at the line.
    last = first[1:count + 1] - 1
    every = np.maximum(np.hypot(*(way[last] - way[last - 1])[:, [0, 2]].T), 1e-3)
    middle = way[np.maximum(last - np.round((BEFORE + HALF) / every).astype(int), first[:count])]
    ahead = along((way[last] - middle)[:, [0, 2]])
    those = np.flatnonzero((fast == 0) & has_way & (r["node_lights"][node] != FREE))
    close = tree.query_ball_point(middle[those][:, [0, 2]], np.hypot(HALF, WIDE) + WIDE + BESIDE + EVERY)
    l, n = np.repeat(those, [len(c) for c in close]), np.concatenate(close).astype(int)
    v = (way[n] - middle[l])[:, [0, 2]]
    beside = np.hypot(np.maximum(np.abs((v * ahead[l]).sum(1)) - HALF, 0), np.maximum(np.abs(v[:, 0] * ahead[l, 1] - v[:, 1] * ahead[l, 0]) - WIDE, 0))
    for l in np.unique(l[(from_arm[of[n]] != arm[l]) & (beside < WIDE + BESIDE + EVERY)]):
        lane = points[at[l]:at[l + 1]]
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(lane[:, [0, 2]], axis=0).T))]
        x = np.arange(s[-1], max(s[-1] - MOST - 2 * HALF, 0) - .01, -2.0)
        near = np.concatenate(tree.query_ball_point(np.column_stack([np.interp(x, s, lane[:, k]) for k in (0, 2)]), NEAR)).astype(int)
        its, others = [], []      # the turns of this junction that pass near the line, and everybody else
        for o in np.unique(of[near]):
            if arm[l] not in (from_arm[o], only_from[o]) and o not in before[l]:
                w = way[first[o]:first[o + 1]]
                w = w[np.abs(w[:, 1] - np.interp(np.hypot(*(w - lane[-1])[:, [0, 2]].T), s[-1] - s[::-1], lane[::-1, 1])) < 2.5]
                if len(w) > 1:
                    mine = o >= count and node[start[o - count]] == node[l] and np.hypot(*(w - lane[-1])[:, [0, 2]].T).min() < NEAR
                    (its if mine else others).append(w)
        if its or others:
            back[l], fits = held(lane, its, others)
            tight += not fits
    some = np.flatnonzero(back)
    write("stops.bin", {"lane": ("int", some), "back": ("float", back[some])})
    log("  cars wait before the line on %d of %d lanes, at %d junctions: %.1f m on average, %.1f at most; on %d lanes they are still in somebody's way" % (
        len(some), count, len(set(node[some])), back[some].mean(), back.max(), tight))
    return back


if __name__ == "__main__":
    import bake
    make(bake.OUT, bake.write)
    bake.written()
