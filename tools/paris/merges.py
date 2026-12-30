"""Where two ways on the ring road, its slip roads and the motorways become one, or come too close to drive side by side (assets/paris/merges.bin).

  python merges.py         (a few seconds; bake.py does it at the end of every bake)

Drivers there fall in one behind the other like the teeth of a zip (ParisDriver._merge_limit). For that they must know long before who comes along the other way, and how far both
have to go to the place where they meet. It is more than the turns that end in the same lane: where two slip roads run together, junctions follow each other with 3 m of road in between, and
the left lane of an exit can begin in the right lane of the ring road. So it goes by the finished lanes and turns alone, whatever junction they belong to.
"""
import collections
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

from packed import read
from stops import along, dense

NEAR = 2.2                      # Two cars side by side need so much from the middle of one to the middle of the other (m).
LEVEL = 2.0                     # Ways further apart than that in height pass above each other (m).
LEAST = 1.0                     # They meet over at least so many metres, or it is only the end of one and the beginning of the next.
FREE = 2                        # ParisRoads.node_lights: the ring road, where nobody stops
STRAIGHT = 0                    # ParisRoads.turn_kind


def make(out, write, log=print):
    """Reads the finished map in the folder `out` and writes merges.bin. A way is a lane, or the number of lanes + a turn."""
    r = read(os.path.join(out, "roads.bin"))
    points, turns = (r[k].reshape(-1, 3).astype(float) for k in ("lane_points", "turn_points"))
    start, end, kind, fast = r["turn_from"], r["turn_to"], r["turn_kind"], np.frombuffer(r["lane_fast"], "u1")
    count = len(fast)
    node = r["arm_node"][r["lane_to"]]
    quick = np.r_[fast > 0, (fast[start] > 0) & (fast[end] > 0) & (r["node_lights"][node[start]] == FREE)]
    those, at = np.flatnonzero(quick), np.r_[r["lane_at"], r["turn_at"][1:] + r["lane_at"][-1]]
    every = np.r_[points, turns]
    way, first = dense(np.concatenate([every[at[w]:at[w + 1]] for w in those]), np.r_[0, np.cumsum(np.diff(at)[those])])
    of = np.repeat(np.arange(len(those)), np.diff(first))
    ring = np.r_[fast == 2, (fast[start] == 2) & (fast[end] == 2)]
    yields = np.r_[np.zeros(count, bool), kind != STRAIGHT]
    step = np.hypot(*np.diff(way[:, [0, 2]], axis=0, prepend=way[:1, [0, 2]]).T)
    step[first[:-1]] = 0
    s = np.cumsum(step)
    s -= s[first[:-1]][of]                               # how far along its way each point is
    d = np.zeros((len(way), 2))
    d[1:-1] = way[2:, [0, 2]] - way[:-2, [0, 2]]
    d[first[:-1]] = (way[first[:-1] + 1] - way[first[:-1]])[:, [0, 2]]
    d[first[1:] - 1] = (way[first[1:] - 1] - way[first[1:] - 2])[:, [0, 2]]
    d = along(d)
    of = those[of]
    pairs = cKDTree(way[:, [0, 2]]).query_pairs(NEAR, output_type="ndarray")
    a, b = np.r_[pairs, pairs[:, ::-1]].T
    ok = (of[a] != of[b]) & (np.abs(way[a, 1] - way[b, 1]) < LEVEL) & ((d[a] * d[b]).sum(1) > .5)
    a, b = a[ok], b[ok]
    leads = set(zip(start.tolist(), (count + np.arange(len(start))).tolist())) | set(zip((count + np.arange(len(start))).tolist(), end.tolist()))
    # For every point of a way the closest one of the other.
    order = np.lexsort((np.hypot(*(way[a] - way[b])[:, [0, 2]].T), a, of[b], of[a]))
    a, b = a[order], b[order]
    keep = np.r_[True, (a[1:] != a[:-1]) | (of[b][1:] != of[b][:-1])]
    a, b = a[keep], b[keep]
    cut = np.flatnonzero(np.r_[True, (of[a][1:] != of[a][:-1]) | (of[b][1:] != of[b][:-1])])
    found = {}
    for i, j in zip(cut, np.r_[cut[1:], len(a)]):
        u, v = int(of[a[i]]), int(of[b[i]])
        if (u, v) in leads or (v, u) in leads or s[a[j - 1]] - s[a[i]] < LEAST:
            continue
        found[u, v] = s[a[i]], s[b[i]], s[a[j - 1]]
    before = collections.defaultdict(set)                # what leads to each way
    for u, v in leads:
        before[v].add(u)
    origin = lambda w: before[w] if w >= count else set().union(*(before[t] for t in before[w]))
    # Where a way is close to another right from its start, what leads to it has met the other before.
    known = lambda u, v, at: at < .5 and any((w, v) in found or w == v for w in before[u])
    rows, sorts = [], collections.Counter()
    for (u, v), (at, there, till) in sorted(found.items()):
        # Where one lane divides, nobody has to let the car behind go first.
        if (v, u) not in found or origin(u) & origin(v) and min(at, there) < .5 or known(u, v, at) or known(v, u, there):
            continue
        if u >= count and v >= count and end[u - count] == end[v - count]:
            first_ = int(yields[v]) - int(yields[u])
            sorts["into one lane"] += 1
        else:
            first_ = int(ring[u]) - int(ring[v])
            sorts["side by side"] += 1
        if origin(u) & origin(v):
            first_ = 0                                   # Both come from one lane, one behind the other: whoever is ahead stays there.
        if u < v:                                        # Both must agree on the place: whoever asks who goes first must get the same answer.
            rows += [(u, v, at, there, till, first_), (v, u, there, at, max(found[v, u][2], there), -first_)]
    rows = np.array(sorted(rows), float).reshape(-1, 6)
    write("merges.bin", {"way": ("int", rows[:, 0]), "other": ("int", rows[:, 1]), "at": ("float", rows[:, 2]), "there": ("float", rows[:, 3]), "till": ("float", rows[:, 4]), "first": ("int", rows[:, 5])})
    log("  drivers zip together at %d places of the ring road and its slip roads (%s)" % (len(rows) // 2, ", ".join("%d %s" % (n // 2, k) for k, n in sorts.items())))
    return rows


if __name__ == "__main__":
    import bake
    make(bake.OUT, bake.write)
    bake.written()
