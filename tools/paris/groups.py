"""Junctions that lie too close together to wait between them (assets/paris/groups.bin).

  python groups.py         (a few seconds; bake.py does it at the end of every bake)

Where many streets meet, the register has several junctions with pieces of street of 2 to 6 m between them. Whoever waits at the end of such a piece still stands on
the junction before it. So a driver asks for the whole way across at once (ParisDriver._ask), and has to know who else passes there:
  "lane"           the pieces that are too short to wait on
  "one", "other"   turns of two different junctions that get in each other's way. roads.py ("against") only compares those of the same one.

Only pieces count on which cars can lock each other up (in_a_ring): one waits there for a car on another such piece, which waits for the first one, or for a third one that does.
And only in groups in which ways of different junctions really cross. That leaves 435 of 4,309 pieces. Everywhere else the drivers' order at each junction is enough, and to ask for the
whole way does harm, because whoever has it keeps others out of junctions that are still far ahead: on Avenue Daumesnil by the lake 71 instead of 83 cars got through in two minutes.

Small roundabouts are left out, too, with the pieces that lead there and away. Between their short pieces there is room for a car or two: if each waits until the place of
the other is free, nobody moves again, and whoever wants to get in never finds the whole way free. On that of the Route de la Pyramide 27% of the cars waited for more than
30 s instead of 15%.
"""
import collections
import heapq
import os
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from packed import read

SHORT = 7.0                     # A car with the gaps before and behind it (m).
CLEAR = 2.35                    # as in roads.py: turns that come closer than this get in each other's way
CIRCLE = 120.0                  # A lane from which one gets back to it on a shorter way than this belongs to a small roundabout (m).
FREE = 2                        # ParisRoads.node_lights: the ring road, where nobody stops
BACK = 3                        # ParisRoads.turn_kind


def dense(q, every=.4):
    """A line (x, y, z) with a point at least every 40 cm."""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, [0, 2]], axis=0).T))]
    x = np.linspace(0, d[-1], max(int(np.ceil(d[-1] / every)), 1) + 1)
    return np.column_stack([np.interp(x, d, q[:, k]) for k in range(3)])


def goes_around(lane, ways):
    """Does a circle shorter than CIRCLE lead from the lane back to it? ways: lane -> (the lane behind each of its turns, the length of both)."""
    best, todo = {}, [(0.0, lane)]
    while todo:
        far, l = heapq.heappop(todo)
        for m, more in ways[l]:
            if far + more < min(best.get(m, CIRCLE), CIRCLE):
                if m == lane:
                    return True
                best[m] = far + more
                heapq.heappush(todo, (far + more, m))
    return False


def in_a_ring(inner, start, end, some, in_the_way):
    """The short pieces on which cars can wait for each other in a ring. A car that came to one by a turn and goes on by another waits for whoever came by a turn that is in
    the way of that (`in_the_way`), and for those who stand where it leads. `some`: which turns count."""
    into, out = collections.defaultdict(list), collections.defaultdict(list)
    for t in np.flatnonzero(some & inner[end]):
        into[end[t]].append(t)
    for t in np.flatnonzero(some & inner[start]):
        out[start[t]].append(t)
    cars = [(came, goes) for l in into for came in into[l] for goes in out[l]]
    by, on = collections.defaultdict(list), collections.defaultdict(list)
    for i, (came, goes) in enumerate(cars):
        by[came].append(i)
        on[start[goes]].append(i)
    waits = [(i, k) for i, (_, goes) in enumerate(cars) for k in on[end[goes]] + [k for t in in_the_way(goes) for k in by[t]] if k != i]
    i, k = np.array(waits, int).reshape(-1, 2).T
    ring = connected_components(coo_matrix((np.ones(len(i)), (i, k)), (len(cars), len(cars))), connection="strong")[1]
    return np.unique([start[goes] for (_, goes), n in zip(cars, np.bincount(ring)[ring]) if n > 1]).astype(int)


def make(out, write, log=print):
    """Reads the finished map in the folder `out` and writes groups.bin."""
    r = read(os.path.join(out, "roads.bin"))
    lanes, turns = ([r[points].reshape(-1, 3)[i:j].astype(float) for i, j in zip(r[at][:-1], r[at][1:])]
                    for points, at in (("lane_points", "lane_at"), ("turn_points", "turn_at")))
    start, end, arm_node, lights = r["turn_from"], r["turn_to"], r["arm_node"], r["node_lights"]
    before, after = arm_node[r["lane_from"]], arm_node[r["lane_to"]]
    long, across = ([np.hypot(*np.diff(l[:, [0, 2]], axis=0).T).sum() for l in some] for some in (lanes, turns))
    long = np.array(long)
    inner = (long < SHORT) & (np.frombuffer(r["lane_fast"], "u1") == 0) & (lights[before] != FREE) & (lights[after] != FREE) & (before != after)
    ways = collections.defaultdict(list)
    for t in np.flatnonzero(r["turn_kind"] != BACK):
        ways[start[t]].append((end[t], across[t] + long[end[t]]))
    near = np.zeros(len(lights), bool)
    near[before[inner]] = near[after[inner]] = True
    around = np.zeros(len(lights), bool)
    for l in np.flatnonzero(near[after] & (long < CIRCLE)):
        if goes_around(l, ways):
            around[before[l]] = around[after[l]] = True
    left_out = inner & (around[before] | around[after])
    inner &= ~left_out
    # Which junctions belong together?
    root = np.arange(len(lights))

    def of(n):
        while root[n] != n:
            root[n] = n = root[root[n]]
        return n
    for l in np.flatnonzero(inner):
        root[of(before[l])] = of(after[l])
    group = np.array([of(n) for n in range(len(root))])
    many = np.bincount(group, minlength=len(group)) > 1
    members = collections.defaultdict(list)
    for t, l in enumerate(start):
        if many[group[after[l]]]:
            members[group[after[l]]].append(t)
    ones, others = [], []
    for some in members.values():
        # The piece behind a turn belongs to its way.
        way = [dense(np.concatenate([turns[t], lanes[end[t]]]) if inner[end[t]] else turns[t]) for t in some]
        low, high = np.array([w.min(0) - CLEAR for w in way]), np.array([w.max(0) + CLEAR for w in way])
        for i, s in enumerate(some):
            near = np.flatnonzero((low[i] <= high).all(1) & (high[i] >= low).all(1))
            for k in near[near > i]:
                t = some[k]
                if after[start[s]] == after[start[t]] or end[s] == start[t] or end[t] == start[s]:
                    continue
                clear = CLEAR
                for p, q in ((s, t), (t, s)):                       # one leads into a lane beside the one the other comes from
                    if r["lane_from"][end[p]] == r["lane_from"][start[q]]:
                        clear = min(clear, np.hypot(*(lanes[end[p]][0] - lanes[start[q]][0])[[0, 2]]) - .15)
                d = way[i][:, None] - way[k][None]
                if (np.hypot(d[..., 0], d[..., 2]) + 9 * (np.abs(d[..., 1]) > 2.5)).min() < clear:
                    ones.append(s)
                    others.append(t)
    crossed = np.zeros(len(lights), bool)
    crossed[group[after[start[ones]]]] = True
    short = inner.sum()
    inner &= crossed[group[after]]
    beside = collections.defaultdict(list)
    for s, t in zip(ones + others, others + ones):
        beside[s].append(t)
    against = r["against"]
    held = np.zeros(len(long), bool)
    held[in_a_ring(inner, start, end, r["turn_kind"] != BACK, lambda t: beside[t] + list(against[r["against_at"][t]:r["against_at"][t + 1]]))] = True
    ringed = np.zeros(len(lights), bool)
    ringed[group[after[held]]] = True
    pairs = [(s, t) for s, t in zip(ones, others) if ringed[group[after[start[s]]]]]
    write("groups.bin", {"lane": ("int", np.flatnonzero(held)), "one": ("int", [s for s, _ in pairs]), "other": ("int", [t for _, t in pairs])})
    log("  cars can lock each other up on %d of %d pieces of street that are too short to wait on, in %d groups of junctions with %d pairs of ways in conflict (%d pieces at small roundabouts left out)" % (
        held.sum(), short, ringed.sum(), len(pairs), left_out.sum()))


if __name__ == "__main__":
    import bake
    make(bake.OUT, bake.write)
    bake.written()
