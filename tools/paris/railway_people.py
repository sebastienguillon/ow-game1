"""Where people walk in the Gare de Lyon (railway.py writes it to railway.bin, RailwayGround adds it to the footpaths when the map is opened).

Since the station stands as it did in 1984, the footpaths of the map lead across its tracks: they come from the platforms of today. Those go, and a net of ways takes their place: from the footpath before the front through
the open doors, the hall with the ticket windows and the concourse, and along both edges of every platform. Each piece that leads through something solid is left out. Where a door of a TGV stops there is a point of its own.
The ways know the footpaths of roads.bin by their numbers, so run railway.py again whenever that file changes; the game leaves the station without people if they don't fit (and a test fails)."""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, box

import gare_de_lyon as GL

CLEAR = .36                                      # So far from anything solid they walk (m),
KNEE, HEAD = .25, 1.7                            # which matters between these heights.
APART = 12.0                                     # From point to point along a platform (m).
IN_FRONT = -7.0                                  # About there the footpath before the front runs (u).
SPINES = {"hall": (-2.2, 4.6), "concourse": (21.0, 36.0, 52.0)}     # The ways across the tracks, in the hall and behind it (u).
EDGE = .60                                       # So near to the edge of a platform they get when they walk around a post.
ACROSS = 214.0                                   # The one to the platforms with numbers.
# The doors of a TGV, as in Railway._lay_out (railway.gd) and tools/blender/tgv.py: m from its end at the buffers.
MOTOR, END, PITCH = 22.15, 21.845, 18.7
DOOR_END, DOOR_MIDDLE = 6.50, 2.78               # From the outer end of a coach to the middle of its door.
WALL = 1.405                                     # Half as wide as a car there.


def doors_of_a_train():
    joint = MOTOR + END
    length = 2 * joint + 6 * PITCH
    near = [MOTOR + DOOR_END, *[joint + PITCH * k + DOOR_MIDDLE for k in range(3)]]
    return np.array(near + [length - s for s in near[::-1]])


def walkways(m, tracks, stop, sides):
    """Points (u, v), links between them, and the places of the doors: [(platform, number of a point, u, v, which way one gets out)]. sides: {"C": -1, ...}, on which side of its track a train has its platform."""
    points, links, doors = [], [], []
    at, beside = {}, {}                          # beside: the pieces along a platform, with its middle line.

    def point(u, v):
        key = (round(float(u), 2), round(float(v), 2))
        if key not in at:
            at[key] = len(points)
            points.append(key)
        return at[key]

    def chain(those):
        links.extend(zip(those[:-1], those[1:]))
    parts = [p for p in GL.platforms(tracks) if p[2] == GL.FLOOR]
    fronts = [(GL.DOORS[k][0] + GL.DOORS[k][1]) / 2 for k in GL.OPEN]
    # The hall.
    vs = np.unique(np.round([GL.HALL[2] + 2.4, *fronts, *GL.WAYS, GL.HALL[3] - 2.4], 2))
    for u in SPINES["hall"]:
        chain([point(u, v) for v in vs])
    for v in vs:
        chain([point(u, v) for u in SPINES["hall"]])
    front = [point(IN_FRONT, v) for v in fronts]
    chain(front)
    for v in fronts:
        chain([point(IN_FRONT, v), point(SPINES["hall"][0], v)])
    # The concourse: a grid, from the ways through the wall to the platforms.
    # The platform beside the wall of the shed is a narrow strip there: one walks along the edge of it.
    head_of = lambda mid: min(mid[0, 1], GL.WALLS[1] - 1.1)
    heads = [head_of(p[3]) for p in parts if p[3][0, 0] == GL.HEAD]
    vs = np.unique(np.round([2.4, *GL.WAYS, *heads], 2))
    for u in SPINES["concourse"]:
        chain([point(u, v) for v in vs])
    for v in vs:
        chain([point(u, v) for u in SPINES["concourse"]])
    for v in GL.WAYS:
        chain([point(SPINES["hall"][1], v), point(SPINES["concourse"][0], v)])
    # The platforms.
    stops = stop + doors_of_a_train()
    over = []
    for top, ramp, h, mid, roofs, names in parts:
        start, end = mid[0, 0] + 3.5, mid[-1, 0] - GL.RAMP - 3.0
        lanes = []
        for s, name in ((-1, names[0]), (1, names[1])):
            # A train stands on the other side of its track's own edge: the platform lies above (1) or below (-1) it.
            those = []
            if isinstance(name, str) and sides.get(name) == -s:
                t = tracks[name]
                far = np.r_[0, np.cumsum(np.hypot(*np.diff(t, axis=0).T))]
                for d in stops:
                    k = np.clip(np.searchsorted(far, d), 1, len(t) - 1)
                    way = (t[k] - t[k - 1]) / np.hypot(*(t[k] - t[k - 1]))
                    p = t[k - 1] + way * (d - far[k - 1])
                    those.append((name, p, np.array([-way[1], way[0]]) * -s))
            us = np.arange(start, end, APART)
            us = np.unique(np.round(np.r_[[u for u in us if all(abs(u - p[0]) > 4 for _, p, _ in those)], end, [p[0] for _, p, _ in those]], 2))
            wide = np.interp(us, mid[:, 0], mid[:, 2])
            v = np.interp(us, mid[:, 0], mid[:, 1]) + s * np.clip(wide / 2 - 1.0, .75, 2.6)
            v = np.where(us < GL.UPPER[1][0], np.minimum(v, GL.WALLS[1] - 1.1), v)
            lane = [point(*q) for q in zip(us, v)]
            beside.update({tuple(sorted(x)): mid for x in zip(lane[:-1], lane[1:])})
            chain(lane)
            lanes.append(lane)
            for name, p, out in those:
                doors.append((name, lane[int(np.argmin(np.abs(us - p[0])))], *(p + out * WALL), *out))
        for k in (0, -1):
            chain([lanes[0][k], lanes[1][k]])
        if mid[0, 0] == GL.HEAD:
            for lane in lanes:
                chain([point(SPINES["concourse"][-1], head_of(mid)), lane[0]])
        over.append((mid, lanes))
    # Over to those with numbers, from the platform between track C and the wall of its shed on. The others are reached from the concourse only: tracks lie in between.
    row = []
    for mid, lanes in over:
        if mid[0, 1] > 78:
            for lane in lanes:
                k = int(np.argmin([abs(points[n][0] - ACROSS) for n in lane]))
                v = float(np.interp(ACROSS, mid[:, 0], mid[:, 1]))
                row.append((v + (-1.6 if lane is lanes[0] else 1.6), lane[k]))
    row.sort()
    spine = [point(ACROSS, v) for v, _ in row]
    chain(spine)
    for n, (_, k) in zip(spine, row):
        links.append((n, k))
    links = sorted({tuple(sorted(x)) for x in links if x[0] != x[1]})
    # Clear of everything solid, and above a floor.
    solid = np.concatenate([s.reshape(-1, 3, 3) for s in m.solid])
    low, high = solid[:, :, 2].min(axis=1), solid[:, :, 2].max(axis=1)
    t = solid[(low < GL.FLOOR + HEAD) & (high > GL.FLOOR + KNEE)]
    walls = shapely.union_all([LineString(q[[0, 1, 2, 0], :2]) if len(np.unique(np.round(q[:, :2], 3), axis=0)) > 1 else Point(q[0, :2]) for q in t])
    shapely.prepare(walls)
    links = [x for l in links for x in (around(l, points, point, walls, beside[l]) if l in beside else [l])]
    p = np.array(points)
    lines = shapely.linestrings(p[np.array(links)])
    ok = shapely.distance(lines, walls) > CLEAR
    links = np.array(links)[ok]
    # Only what hangs together with the front.
    near = {}
    for a, b in links:
        near.setdefault(a, []).append(b)
        near.setdefault(b, []).append(a)
    seen, todo = {front[0]}, [front[0]]
    while todo:
        for n in near.get(todo.pop(), []):
            if n not in seen:
                seen.add(n)
                todo.append(n)
    lost = {name for name, n, *_ in doors if n not in seen}
    if lost:
        raise SystemExit("no way to the doors of the trains at %s" % ", ".join(sorted(lost)))
    links = np.array([x for x in links if x[0] in seen])
    return p, links, doors, front, int((~ok).sum()), len(seen)


def around(link, points, point, walls, mid):
    """A piece of a way along a platform that runs against a mast or a kiosk bends around it, on the side that is nearer. Returns the pieces; the same one if there is no room."""
    a, b = sorted((points[n] for n in link))
    clear = lambda p, q: shapely.distance(LineString([p, q]), walls) > CLEAR
    if clear(a, b):
        return [link]
    room = lambda p: float(np.interp(p[0], mid[:, 0], mid[:, 2])) / 2 - EDGE - abs(p[1] - float(np.interp(p[0], mid[:, 0], mid[:, 1])))
    way, here = [a], a
    for _ in range(6):
        if clear(here, b):
            way.append(b)
            chain = [point(*q) for q in way]
            return [tuple(sorted(x)) for x in zip(chain[:-1], chain[1:]) if x[0] != x[1]]
        # Where the trouble begins and ends.
        t = np.arange(0, 1.0001, .1 / max(b[0] - here[0], .1))
        line = np.array(here) + np.outer(t, np.subtract(b, here))
        bad = np.flatnonzero(shapely.distance(shapely.points(line), walls) <= CLEAR + .02)
        if not len(bad):
            return [link]
        stop = np.flatnonzero(np.diff(bad) > 1)
        first, last = line[bad[0]], line[bad[stop[0] if len(stop) else -1]]
        for d in np.repeat(np.arange(.2, 2.6, .1), 2) * np.tile([1, -1], 24):
            p, q = (max(first[0] - .5, here[0] + .05), first[1] + d), (min(last[0] + .5, b[0] - .05), last[1] + d)
            if p[0] < q[0] and min(room(p), room(q)) >= 0 and clear(here, p) and clear(p, q):
                way += [p, q]
                here = q
                break
        else:
            return [link]
    return [link]


def old_paths(walk, links):
    """Which of the map's footpaths lie in the station (walk in its axes), and the one before its front, which the doors open onto."""
    a, b = walk[links[:, 0]], walk[links[:, 1]]
    m = (a + b) / 2
    inside = ((m[:, 0] > -5.4) & (m[:, 0] < 212) & (m[:, 1] > .3) & (m[:, 1] < 81.7)) | ((m[:, 0] > 200) & (m[:, 0] < 612) & (m[:, 1] > -1) & (m[:, 1] < 138.2))
    for p in (a, b):                                                     # those that only reach in
        inside |= (p[:, 0] > 212) & (p[:, 0] < 470) & (p[:, 1] > 0) & (p[:, 1] < 137)
    first, last = (GL.DOORS[GL.OPEN[0]][0], GL.DOORS[GL.OPEN[-1]][1])
    before = (np.abs(a[:, 0] - IN_FRONT) < 1.5) & (np.abs(b[:, 0] - IN_FRONT) < 1.5) & (np.minimum(a[:, 1], b[:, 1]) < first) & (np.maximum(a[:, 1], b[:, 1]) > last)
    return np.flatnonzero(inside & ~before), np.flatnonzero(before)


def heights(parts, floor, plan_of, corner):
    """The floors in the grid of the heights to stand on (two to the metre, the first 0.25 m from the corner of the map): [row, from, to, height in cm]. plan_of: from (u, v) to the game's x and z."""
    low = shapely.union_all([p for p, _, h, *_ in parts if h != GL.FLOOR])
    ramps = shapely.union_all([r for _, r, *_ in parts])
    out = []
    for g, h in ((floor.difference(low).difference(ramps), GL.FLOOR), (low, GL.LOW)):
        g = shapely.transform(g.buffer(-.02), plan_of)
        x0, z0, x1, z1 = g.bounds
        for j in range(int(np.ceil((z0 - corner[1]) * 2 - .5)), int((z1 - corner[1]) * 2 - .5) + 1):
            z = corner[1] + .25 + j * .5
            for part in shapely.get_parts(g.intersection(LineString([(x0 - 1, z), (x1 + 1, z)]))):
                if part.geom_type != "LineString":
                    continue
                a, _, b, _ = part.bounds
                i, k = int(np.ceil((a - corner[0]) * 2 - .5)), int(np.floor((b - corner[0]) * 2 - .5))
                if k >= i:
                    out.append((j, i, k, round(h * 100)))
    return np.array(out)
