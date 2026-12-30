"""When the traffic lights change (assets/paris/lights.bin): which streets of a junction go together, how long each has green, and the clocks of junctions that
lie close together.

  python lights.py         (a few seconds; bake.py does it at the end of every bake)

roads.py only knows the angles of the streets. Here the turns of the finished map tell who gets in whose way, and a guess of how many cars take each lane tells
what that costs:
  1. Streets go together where they hinder each other least: at most two phases. Where all can go at once, the other phase is for people on foot, no
     longer than they need.
  2. Whoever has more cars gets the longer green.
  3. The clocks are set so that cars that leave one junction find the next one green. This matters most where there is no room to wait in between.
On the circles of circles.py nobody waits at a light: only the streets that lead into them have some, as the posts stand there. On small roundabouts all go at once: whoever stopped at red there
closed the circle for all others.
"""
import collections
import os
import sys

import numpy as np

import circles
import groups
from packed import read

CYCLE = 46                      # as in ParisRoads: seconds, the same for all lights
AMBER = 3
PAUSE = 1                       # all red between the first green and the second...
LAST = 3                        # ...and before the first one begins again
WALK = 1.3                      # ParisTraffic.can_cross(): how fast people cross (m/s)
START = 5                       # They have so long to set off (s).
SHORT = 9                       # No green is shorter than this.
ENTER = 37                      # Green for whoever drives into a circle, or less if people need more time to cross their street.
CHOICE = np.array([5.0, 2.0, 2.0, 0.0])                         # ParisDriver._weight(): straight on, right, left, back
STEPS = 14                      # So many junctions a car passes before it is taken out of the game.
CROSSING = 4.0                  # So many times worse than others in each other's way are two that cross each other straight on.
FAR = 160.0                     # Lights further apart than this don't care for each other (m).
LIGHTS = 1                      # ParisRoads.node_lights
BACK = 3                        # ParisRoads.turn_kind


def flows(start, end, kind, count):
    """How many cars take each lane and each turn, if traffic appears everywhere alike and drivers choose as they do in the game."""
    w = CHOICE[kind]
    ends = (np.bincount(start, minlength=count) > 0) & (np.bincount(start, kind != BACK, count) == 0)
    w = np.where(ends[end], 0, w)                                   # nobody turns into a dead end
    total = np.bincount(start, w, count)
    share = w / np.where(total[start] > 0, total[start], 1)
    f = np.ones(count)
    for _ in range(STEPS):
        f = .1 + .9 * np.bincount(end, f[start] * share, count)
    return f, f[start] * share


def split(load, wide):
    """Seconds of green for both phases, from their loads and the widest street people cross while each of them has red."""
    room = CYCLE - 2 * AMBER - PAUSE - LAST
    low = max(SHORT, int(np.ceil(wide[1] / WALK + START)) - AMBER - PAUSE - LAST)
    high = min(room - SHORT, room + AMBER + PAUSE - int(np.ceil(wide[0] / WALK + START)) + LAST)
    first = int(round(room * load[0] / max(load[0] + load[1], 1e-9)))
    first = min(max(first, low), high) if low <= high else (low + high) // 2
    first = min(max(first, SHORT), room - SHORT)
    return first, room - first


def plan(arms, coming, wide, cost, flow, leaving, together=False):
    """The phases of a junction's streets, and the seconds of green of both. cost: (a, b) -> what streets a and b lose if they go together. leaving: street -> who drives into it.
    together: all streets go at once, whatever that costs."""
    best = None
    walk = max(int(np.ceil(max(wide.values(), default=0) / WALK + START)), 6)
    n = len(coming)
    for code in range(1 if together else 1 << max(n - 1, 0)):
        side = {a: (code >> k) & 1 for k, a in enumerate(coming)}
        load = [max((flow[a] for a in coming if side[a] == p), default=0.0) + sum(c for (a, b), c in cost.items() if side[a] == side[b] == p) for p in (0, 1)]
        green = CYCLE - AMBER - walk if code == 0 else CYCLE - 2 * AMBER - PAUSE - LAST
        value = sum(load) / max(green, 1)
        if best is None or value < best[0] - 1e-9:
            best = (value, side, load, code)
    _, side, load, code = best
    if code and load[1] > load[0]:                    # the first phase is the main street's
        side, load = {a: 1 - p for a, p in side.items()}, load[::-1]
    # Nobody comes from the others: people cross them while those have red who would drive into them.
    for a in arms:
        if a not in side:
            into = [sum(f for b, f in leaving.get(a, ()) if side.get(b) == p) for p in (0, 1)]
            side[a] = int(into[1] > into[0])
    if code == 0:
        return side, (max(CYCLE - AMBER - walk, SHORT), 0)
    return side, split(load, [max((wide[a] for a in arms if side[a] == p and a in wide), default=0.0) for p in (0, 1)])


def small_roundabouts(start, end, kind, across, long, before, after):
    """The junctions of small roundabouts. across, long: how long each turn and each lane is (m); before, after: the junctions at both ends of each lane."""
    ways = collections.defaultdict(list)
    for t in np.flatnonzero(kind != BACK):
        ways[start[t]].append((end[t], across[t] + long[end[t]]))
    return {n for l in np.flatnonzero(long < groups.CIRCLE) if groups.goes_around(l, ways) for n in (before[l], after[l])}


def greens(first, second):
    """When both phases have green, second by second."""
    g = np.zeros((2, CYCLE))
    g[0, :first] = 1
    g[1, first + AMBER + PAUSE:first + AMBER + PAUSE + second] = 1
    return g


def make(out, write, log=print):
    """Reads the finished map in the folder `out` and writes lights.bin."""
    r, m = read(os.path.join(out, "roads.bin")), read(os.path.join(out, "map.bin"))
    points, at = r["lane_points"].reshape(-1, 3).astype(float), r["lane_at"]
    long = np.hypot(*np.diff(points[:, [0, 2]], axis=0, prepend=points[:1, [0, 2]]).T)
    long[at[:-1]] = 0
    long = np.add.reduceat(long, at[:-1])
    start, end, kind = r["turn_from"], r["turn_to"], r["turn_kind"]
    arm_node, lit = r["arm_node"], r["node_lights"] == LIGHTS
    arm_in, arm_out = r["lane_to"], r["lane_from"]
    ends = [r[k].reshape(-1, 3)[:, [0, 2]].astype(float) for k in ("arm_a", "arm_b")]
    width = np.hypot(*(ends[0] - ends[1]).T)
    faces = np.arctan2(-(ends[0] - ends[1])[:, 1], (ends[0] - ends[1])[:, 0])            # the direction away from the junction
    crossed = set(r["links"].reshape(-1, 3)[:, 2])
    flow, taken = flows(start, end, kind, len(long))
    streets = collections.defaultdict(list)
    for a, n in enumerate(arm_node):
        streets[n].append(a)
    per_arm, onto = collections.defaultdict(float), collections.defaultdict(list)
    for l, a in enumerate(arm_in):
        per_arm[a] = max(per_arm[a], flow[l])
    for t in range(len(start)):
        onto[arm_out[end[t]]].append((arm_in[start[t]], taken[t]))
    cost, across = collections.defaultdict(lambda: collections.defaultdict(float)), set()
    for t in range(len(start)):
        a = arm_in[start[t]]
        if not lit[arm_node[a]]:
            continue
        for u in r["against"][r["against_at"][t]:r["against_at"][t + 1]]:
            b = arm_in[start[u]]
            if a == b and t < u:
                per_arm[a] += min(taken[t], taken[u])
            elif a < b:
                # One waits for the other, whether they turn or go straight on. But two streets that really cross should not have green together.
                crossing = kind[t] == kind[u] == 0 and end[t] != end[u] and abs(np.sin(faces[a] - faces[b])) > .64
                cost[arm_node[a]][a, b] += min(taken[t], taken[u]) * (CROSSING if crossing else 1)
                if crossing:
                    across.add(arm_node[a])
    # On a small roundabout there is no room to wait for green. Where two of its streets really cross, it is none.
    q, k = r["turn_points"].reshape(-1, 3).astype(float), r["turn_at"]
    step = np.hypot(*np.diff(q[:, [0, 2]], axis=0, prepend=q[:1, [0, 2]]).T)
    step[k[:-1]] = 0
    small = small_roundabouts(start, end, kind, np.add.reduceat(step, k[:-1]), long, arm_node[arm_out], arm_node[arm_in]) - across
    phase, first, second = np.array(r["arm_phase"], "u1"), np.zeros(len(lit), "u1"), np.zeros(len(lit), "u1")
    ring = {n: arms for n, arms in circles.entrances(r).items() if lit[n]}
    by_turns = lit.copy()                                              # the junctions whose streets take turns
    by_turns[list(ring)] = False
    for n in np.flatnonzero(by_turns):
        arms = streets[n]
        side, (first[n], second[n]) = plan(arms, [a for a in arms if a in per_arm], {a: width[a] for a in arms if a in crossed}, cost[n], per_arm, onto, n in small)
        for a, p in side.items():
            phase[a] = p
    for n, inside in ring.items():
        phase[streets[n]] = 1
        phase[list(inside)] = 0
        walk = int(np.ceil(max((width[a] for a in streets[n] if a in crossed), default=0) / WALK + START))
        first[n], second[n] = CYCLE, max(min(ENTER, CYCLE - AMBER - walk), SHORT)
    clock = clocks(by_turns, arm_node[arm_in], arm_node[arm_out], phase, arm_in, first, second, long, r["lane_speed"], start, end, taken, flow)
    # The posts were set up with the phases of roads.py. Which street does each belong to? It stands at one corner and looks along the street.
    posts = m["signals"].reshape(-1, 6)
    shows = np.zeros(len(posts), "u1")
    for k, (x, _, z, way, n, p) in enumerate(posts):
        near = [(min(np.hypot(*(e[a] - (x, z))) for e in ends) + 50 * (1 - np.sin(faces[a] - way)), a) for a in streets[int(n)] if a in per_arm]
        shows[k] = phase[min(near)[1]] if near else p
    write("lights.bin", {"arm_phase": phase.tobytes(), "node_first": first.tobytes(), "node_second": second.tobytes(), "node_clock": clock.astype("u1").tobytes(), "signals": shows.tobytes()})
    alone = by_turns & (second == 0)
    log("  %d junctions with lights: at %d all cars go at once, %.0f s of green on average, %d of them on small roundabouts; %d streets change their phase" % (
        lit.sum(), alone.sum(), first[alone].mean(), len([n for n in small if by_turns[n]]), (phase != r["arm_phase"])[lit[arm_node]].sum()))
    return dict(phase=phase, first=first, second=second, clock=clock, flow=flow)


def clocks(lit, to, off, phase, arm_in, first, second, long, speed, start, end, taken, flow):
    """What every junction's clock is ahead (s)."""
    before = collections.defaultdict(list)
    for t in range(len(start)):
        before[end[t]].append(t)
    shows = {n: greens(first[n], second[n]) for n in np.flatnonzero(lit)}
    leaves = np.r_[np.ones(10), np.full(CYCLE - 10, .5)]               # most of them right after the change
    # How well a junction's clock suits the one before it, for every difference between the two.
    suits = collections.defaultdict(lambda: np.zeros(CYCLE))
    for l in np.flatnonzero(lit[to]):
        goal = shows[to[l]][phase[arm_in[l]]]
        todo = [(l, long[l], long[l] / speed[l], 1.0, 0)]
        while todo:
            lane, far, time, share, deep = todo.pop()
            n = off[lane]
            if far > FAR or n == to[l]:
                continue
            for t in before[lane]:
                part = share * taken[t]
                if part < .02:
                    continue
                if lit[n]:
                    p = phase[arm_in[start[t]]]
                    g = shows[n][p]
                    begin = int(np.argmax(g))
                    go = np.roll(g * np.roll(leaves, begin), int(round(time + 2)))
                    # suits[a, b][d]: d is how much b's clock is ahead of a's
                    fit = np.array([(go * np.roll(goal, -d)).sum() for d in range(CYCLE)]) / max(go.sum(), 1e-9)
                    suits[n, to[l]] += part * (1 + 30 / max(far, 10.0)) * fit
                elif deep < 3:
                    q = start[t]
                    todo.append((q, far + long[q], time + long[q] / speed[q], part / flow[q], deep + 1))
    links = collections.defaultdict(list)
    for (a, b), s in suits.items():
        links[a].append((b, np.roll(s[::-1], 1)))                      # the same as a function of how much a is ahead of b
        links[b].append((a, s))
    clock = np.arange(len(lit)) * 17 % CYCLE
    # Those that matter most to each other first: groups grow together.
    group = {n: [n] for n in shows}
    of = {n: n for n in shows}
    both = collections.defaultdict(lambda: np.zeros(CYCLE))
    for (a, b), s in suits.items():
        both[(a, b) if a < b else (b, a)] += s if a < b else np.roll(s[::-1], 1)
    for (a, b), s in sorted(both.items(), key=lambda k: -np.ptp(k[1])):
        if of[a] == of[b]:
            continue
        small, large = (a, b) if len(group[of[a]]) < len(group[of[b]]) else (b, a)
        wanted = int(np.argmax(s))                                     # how much b should be ahead of a
        turn = (clock[b] - wanted if small == a else clock[a] + wanted) - clock[small]
        g, h = of[small], of[large]
        clock[group[g]] = (clock[group[g]] + turn) % CYCLE
        for n in group[g]:
            of[n] = h
        group[h] += group.pop(g)
    for _ in range(30):
        moved = 0
        for n, others in links.items():
            s = sum(np.roll(v, clock[o]) for o, v in others)
            best = int(np.argmax(s))
            if s[best] > s[clock[n]] + 1e-6:
                clock[n] = best
                moved += 1
        if not moved:
            break
    return clock


if __name__ == "__main__":
    import bake
    make(bake.OUT, bake.write)
    bake.written()
