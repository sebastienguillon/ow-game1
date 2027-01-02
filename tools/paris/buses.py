"""Where a bus fits (assets/paris/buses.bin): the lanes and turns one of 11 m gets through, and the parking spaces kept free for it. And
where an articulated one of 18 m does.

  python buses.py          (25 minutes on the development PC with BAKE_SHEETS=3, in up to 6 GB; bake.py does it at the end of every bake)

A bus is driven along every lane and turn with the steering of AIDriver.drive(), and the room beside its body is measured on the
finished map: to walls and barriers, to what stands on the sidewalk, to parked cars, to the footpaths, and to the cars that come the other way.
Where only parked cars are in the way on a major street, they are taken out: "free" lists those spaces. "reach" says how far a bus can go on
from the start of each lane: ParisDriver puts buses only where it is long, and turns only where it stays long. All other lanes are for cars alone.
"long_reach" and "long_takes" say the same for the articulated bus. It is tried where the other one gets through, with the same spaces free.

What stands around the lanes is looked at in STRIPS from west to east (`Around`), each by a process that returns the least room on every way through it.
With all of it in memory at once, as until 2027-01-01, the map with the suburbs took more than 8 GB.
"""
import os
import sys
import tempfile
from collections import namedtuple
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.spatial import cKDTree

import street_things as ST
from packed import read

# From the middle between the axles to either end, the wheelbase, the lock. Behind a joint: how far back that is, from there to the third axle,
# and from that axle to the front and the back of the rear part (VehicleFactory.REARS).
Bus = namedtuple("Bus", "front rear base lock joint reach before behind", defaults=(0, 0, 0, 0))
SC10 = Bus(5.40, 5.52, 5.58, np.radians(40))
PR180 = Bus(5.44, 3.90, 5.60, np.radians(42), 4.68, 4.38, 3.60, 3.10)
HALF = 1.25             # half the width of both
STREET = 10.0           # Lanes where cars go slower than this (m/s) are in lanes too small for a bus.
MAJOR = 13.0            # On the major ones they go faster than this.
WALLS, BARRIERS, THINGS, TREES, PARKED, PEOPLE, ONCOMING = range(7)
ROOM = np.array([.1, .1, .1, .1, .1, 0.0, .05])                 # what it needs beside it (m)
OFF = 2.2               # The middle strays no further than this from the lane, or the turn is too tight.
STEP = .25
BEFORE = 18.0           # A turn is judged with so much of both lanes...
BEFORE_LONG = 32.0      # ...and for the articulated bus with so much, until its rear part is through.
AHEAD = 6.25            # How far ahead the driver looks in a bend, as in AIDriver.drive()...
AHEAD_LANE = 8.0        # ...and on the way.
FAR = 6000.0
LOW, HIGH = .35, 2.9    # what stands lower than this, or hangs higher, does not matter
SIZE = {**ST.STOPS, "kiosk": 1.2, "cafe": .47, "planter": .25}          # half widths, as in ParisChunks.build()
CELL = 2.0
STRIPS = 12


def resample(q):
    """A line (x, y, z) with a point every STEP."""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, [0, 2]], axis=0).T))]
    keep = np.r_[True, np.diff(d) > 1e-6]
    d, q = d[keep], q[keep]
    if len(d) < 2:
        return np.zeros((0, 3))
    x = np.arange(0, d[-1], STEP)
    return np.column_stack([np.interp(x, d, q[:, k]) for k in range(3)])


def spread(a, b, every):
    """Points on the lines from a to b, and which line each is on."""
    n = np.maximum(np.ceil(np.hypot(*(b - a)[:, [0, -1]].T) / every).astype(int), 1) + 1
    i = np.repeat(np.arange(len(a)), n)
    t = (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)) / np.repeat(n - 1, n)
    return a[i] + (b - a)[i] * t[:, None], i


class Nearby:
    """Squares of CELL that a bus can reach."""

    def __init__(self, points):
        self.low = points.min(0) - 30.0
        self.on = np.zeros(((points.max(0) - self.low + 30.0) / CELL).astype(int) + 1, bool)
        c = np.unique(self.of(points), axis=0)
        n = int(np.ceil((SC10.rear + 2.5) / CELL))
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                self.on[c[:, 0] + i, c[:, 1] + j] = True

    def of(self, p):
        return np.clip(((p - self.low) / CELL).astype(int), 0, np.array(self.on.shape) - 1)

    def __call__(self, p):
        c = self.of(p)
        return self.on[c[:, 0], c[:, 1]]


def packed(p):
    """Points as (x, z) and (from and to which height, half width, kind, heading). With 8 bytes for
    each number, those of the whole map took over 11 GB."""
    return p[:, :2].copy(), p[:, 2:].astype(np.float32)


def obstacles(path, nearby):
    """What stands in a chunk, as packed points."""
    d = read(path)
    cx, cz = (int(k) * 200.0 for k in os.path.basename(path)[6:-4].split("_"))
    out = [np.zeros((0, 7))]

    def add(x, z, low, high, half, kind):
        p = np.column_stack([x + cx, z + cz])
        ok = nearby(p)
        out.append(np.column_stack([p, *np.broadcast_arrays(low, high, half, kind, 0.0)] if len(p) else [np.zeros((0, 7))])[ok])
    w, homes = d["walls"].reshape(-1, 8).astype(float), d["homes"].reshape(-1, 12)
    if len(w):
        low = np.minimum(w[:, 1], w[:, 4])
        eave = homes[w[:, 7].astype(int), 1]
        tall = eave > low + 0.15
        if tall.any():
            p, i = spread(w[tall, :3], w[tall, 3:6], .4)
            add(p[:, 0], p[:, 2], low[tall][i], eave[tall][i], 0.0, WALLS)
    q = d["hit"].reshape(-1, 3, 3).astype(float)
    n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    q = q[np.abs(n[:, 1]) < .5 * np.linalg.norm(n, axis=1)]      # upright ones
    # Large triangles would give millions of points: they are cut up, and only what lies near a lane is cut further.
    while len(q):
        size = np.max([np.linalg.norm(q[:, k] - q[:, k - 1], axis=1) for k in range(3)], axis=0)
        small = size < .6
        m = q[small].mean(1)
        add(m[:, 0], m[:, 2], m[:, 1], m[:, 1], .15, BARRIERS)
        q, size = q[~small], size[~small]
        near = nearby(q.mean(1)[:, [0, 2]] + [cx, cz]) | (size > 6.0)
        q = q[near]
        a, b, c = q[:, 0], q[:, 1], q[:, 2]
        ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2
        q = np.concatenate([np.stack(t, axis=1) for t in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))])
    t = d["things"].reshape(-1, 8)
    for kind, half in SIZE.items():
        p = t[t[:, 0] == ST.KINDS.index(kind)]
        add(p[:, 1], p[:, 3], p[:, 2], p[:, 2] + 3.0, half, THINGS)
    t = d["trees"].reshape(-1, 6)
    add(t[:, 0], t[:, 2], t[:, 1], t[:, 1] + 3.0, .23, TREES)
    return packed(np.concatenate(out))


def drive(paths, ahead, bus):
    """The way of the middle between the axles (x, z, heading, height) along each path, a step apart; its length; how far it strays."""
    count, longest = len(paths), max(map(len, paths))
    ends = np.array([len(p) for p in paths])
    way = np.zeros((count, longest, 3))
    for k, p in enumerate(paths):
        way[k, :len(p)] = p
        way[k, len(p):] = p[-1] + (p[-1] - p[-2]) * np.arange(1, longest - len(p) + 1)[:, None]
    height, way = way[..., 1], way[..., [0, 2]]
    k = np.arange(count)
    d = way[:, min(8, longest - 1)] - way[:, 0]
    turn = np.arctan2(d[:, 1], d[:, 0])
    facing = lambda: np.column_stack([np.cos(turn), np.sin(turn)])
    rear, at, steer = way[:, 0] - bus.base / 2 * facing(), np.zeros(count, int), np.zeros(count)
    out = np.zeros((count, longest, 4))
    away = np.zeros(count)
    for m in range(longest):
        middle = rear + bus.base / 2 * facing()
        for _ in range(3):
            nxt = np.minimum(at + 1, longest - 1)
            at = np.where(np.hypot(*(way[k, nxt] - middle).T) < np.hypot(*(way[k, at] - middle).T), nxt, at)
        away = np.maximum(away, np.where(m < ends, np.hypot(*(way[k, at] - middle).T), 0))
        out[:, m] = np.column_stack([middle, turn, height[k, at]])
        goal = way[k, np.minimum(at + int(ahead / STEP), longest - 1)] - rear
        aside = goal[:, 1] * np.cos(turn) - goal[:, 0] * np.sin(turn)
        want = np.clip(np.arctan(2 * bus.base * aside / np.maximum((goal ** 2).sum(1), .25)), -bus.lock, bus.lock)
        steer += np.clip(want - steer, -.15, .15)
        rear = rear + STEP * facing()
        turn = turn + STEP * np.tan(steer) / bus.base
    return out, ends, away


def follow(out, bus):
    """The way of the third axle behind the joint: it only ever rolls towards that (RearSection.follow)."""
    ahead = np.stack([np.cos(out[..., 2]), np.sin(out[..., 2])], axis=-1)
    joint = out[..., :2] - bus.joint * ahead
    axle = joint[:, 0] - bus.reach * ahead[:, 0]
    rear = out.copy()
    for m in range(out.shape[1]):
        to = joint[:, m] - axle
        to /= np.hypot(*to.T)[:, None]
        axle = joint[:, m] - bus.reach * to
        rear[:, m, :2], rear[:, m, 2] = axle, np.arctan2(to[:, 1], to[:, 0])
    return rear


def driven(job):
    """Drives a bus along some ways. Returns which they are, how far each strays, and for each part of the bus: a row for every second point (x, z, heading, height), the way each row belongs to, which
    ways there are, and the headings at their start and their end: a turning bus meets those who wait in the street it enters."""
    some, paths, ahead, bus = job
    out, ends, off = drive(paths, ahead, bus)
    parts = [(out, 0)]
    if bus.joint:
        # Its rear part counts from where it stands on this way with its whole length. Before that, the way before this one tells.
        parts.append((follow(out, bus), int((bus.joint + bus.reach + bus.behind) / STEP)))
    rows = []
    for way, skip in parts:
        those = [k for k in range(len(some)) if ends[k] > skip + 1]
        q = [way[k][skip:ends[k]:2] for k in those]
        rows.append((np.concatenate(q or [np.zeros((0, 4))]), np.repeat(some[those], [len(w) for w in q]), some[those], np.array([(w[0, 2], w[-1, 2]) for w in q]).reshape(-1, 2)))
    return some, off, rows


def gather(job):
    """Puts what stands in one strip into files. Returns how many points that are, and from where to where they reach."""
    folder, k, paths, nearby = job
    with np.load(os.path.join(folder, "own_%d.npz" % k)) as f:
        at, about, number = [f["at"]], [f["about"]], f["number"]
    for path in paths:
        p, more = obstacles(path, nearby)
        at.append(p)
        about.append(more)
    at = np.concatenate(at)
    np.save(os.path.join(folder, "at_%d.npy" % k), at)
    np.save(os.path.join(folder, "about_%d.npy" % k), np.concatenate(about))
    np.save(os.path.join(folder, "number_%d.npy" % k), np.append(number, np.full(len(at) - len(number), -1)))
    return len(at), *((at[:, 0].min(), at[:, 0].max()) if len(at) else (0.0, 0.0))


def beside(job):
    """The least distance from a body (so long before and behind its point) to every kind of obstacle of a strip, for each way through it, and the pairs (way, point) with parked cars too close."""
    folder, k, first, last, front, rear = job
    load = lambda name, **more: np.load(os.path.join(folder, name + ".npy"), **more)
    at, about, number, gone = load("at_%d" % k), load("about_%d" % k), load("number_%d" % k), load("gone")
    tree = cKDTree(at, leafsize=32)
    rows, who, turned = load("rows", mmap_mode="r")[first:last], load("who", mmap_mode="r")[first:last], load("turned")
    best = np.full((len(turned), len(ROOM)), 9.0)
    touched = [np.zeros((0, 2), int)]
    half = (front + rear) / 2
    for part in range(0, len(rows), 3000):
        q, w = np.array(rows[part:part + 3000]), np.array(who[part:part + 3000])
        c, s = np.cos(q[:, 2]), np.sin(q[:, 2])
        middle = q[:, :2] + (front - rear) / 2 * np.column_stack([c, s])
        hits = tree.query_ball_point(middle, np.hypot(half, HALF) + .8)
        n = np.array([len(h) for h in hits])
        if not n.sum():
            continue
        b, a = np.concatenate([np.asarray(h, int) for h in hits if h]), np.repeat(np.arange(len(q)), n)
        p = about[b]
        ok = (p[:, 1] > q[a, 3] + LOW) & (p[:, 0] < q[a, 3] + HIGH) & ~gone[number[b]]
        a, b, p = a[ok], b[ok], p[ok]
        dx, dz = (at[b] - middle[a]).T
        u, v = np.abs(dx * c[a] + dz * s[a]) - half, np.abs(dz * c[a] - dx * s[a]) - HALF
        gap = np.where((u > 0) & (v > 0), np.hypot(u, v), np.maximum(u, v)) - p[:, 2]
        kind = p[:, 3].astype(int)
        # Only lanes against its own street: those that go the same way or cross are a matter of who goes first.
        along = np.column_stack([q[:, 2], turned[w]])
        gap[(kind == ONCOMING) & (np.cos(p[:, 4, None] - along[a]) > -.9).all(1)] = 9.0
        np.minimum.at(best, (w[a], kind), gap)
        close = (kind == PARKED) & (gap < ROOM[PARKED])
        touched.append(np.unique(np.column_stack([w[a[close]], number[b[close]]]), axis=0))
    return best, np.concatenate(touched)


class Around:
    """Everything a bus could run into, in strips. parked: points around the parked cars; own: what else is in no chunk; all of it packed."""

    def __init__(self, out, folder, pool, nearby, parked, own):
        self.folder, self.pool, self.parked = folder, pool, len(parked[0])
        names = [f for f in os.listdir(out) if f.startswith("chunk_")]
        column = np.array([int(f.split("_")[1]) for f in names])
        west = column.min()
        size = np.bincount(column - west, [os.path.getsize(os.path.join(out, f)) for f in names])
        strip = np.minimum((np.cumsum(size) - size / 2) / size.sum() * STRIPS, STRIPS - 1).astype(int)          # of each column of chunks: all strips have about as much in them
        at, about = (np.concatenate(q) for q in zip(parked, *own))
        number = np.where(np.arange(len(at)) < self.parked, np.arange(len(at)), -1)
        mine = strip[np.clip((at[:, 0] // 200).astype(int) - west, 0, len(strip) - 1)]
        for k in range(STRIPS):
            np.savez(os.path.join(folder, "own_%d.npz" % k), at=at[mine == k], about=about[mine == k], number=number[mine == k])
        self.strips = list(pool.map(gather, [(folder, k, sorted(os.path.join(out, f) for f, c in zip(names, column) if strip[c - west] == k), nearby) for k in range(STRIPS)]))

    def room(self, paths, ahead, bus=SC10, gone=()):
        """The least distance to every kind of obstacle on each way, how far it strays, and the pairs (way, point of a parked car) that come too close. gone: numbers of the points that do not count.
        A way shorter than two points passes."""
        best, away, touched = np.full((len(paths), len(ROOM)), 9.0), np.zeros(len(paths)), [np.zeros((0, 2), int)]
        # Those of about the same length together.
        order = np.array(sorted((k for k in range(len(paths)) if len(paths[k]) > 2), key=lambda k: len(paths[k])))
        bodies = [[] for _ in range(2 if bus.joint else 1)]
        for some, off, rows in self.pool.map(driven, [(some, [paths[k] for k in some], ahead, bus) for some in np.array_split(order, max(len(order) // 250, 1))]):
            away[some] = off
            for body, more in zip(bodies, rows):
                body.append(more)
        save = lambda name, value: np.save(os.path.join(self.folder, name + ".npy"), value)
        less = np.zeros(self.parked + 1, bool)          # the last one stands for all that is no parked car
        less[np.asarray(gone, int)] = True
        save("gone", less)
        for body, (front, rear) in zip(bodies, ((bus.front, bus.rear), (bus.before, bus.behind))):
            rows, who, which, headings = (np.concatenate(q) for q in zip(*body))
            body.clear()
            # From west to east, so that what belongs to a strip lies in one piece.
            west = np.argsort(rows[:, 0], kind="stable")
            x = rows[west, 0]
            save("rows", rows[west])
            save("who", who[west])
            turned = np.zeros((len(paths), 2))
            turned[which] = headings
            save("turned", turned)
            del rows, who, west
            far = front + rear + HALF + 1.0
            jobs = [(self.folder, k, *np.searchsorted(x, (low - far, high + far)).tolist(), front, rear) for k, (count, low, high) in enumerate(self.strips) if count]
            for near, cars in self.pool.map(beside, jobs):
                np.minimum(best, near, out=best)
                touched.append(cars)
        return best, away, np.concatenate(touched)


def reaches(length, ok, a, b, ends):
    """How far one can go on from the start of every lane, over the turns from lane a to lane b."""
    go = ok[a] & ok[b]
    a, b = a[go], b[go]
    far = np.where(ok, length, 0.0)
    far[ok & ends] = FAR
    for _ in range(1000):
        best = np.zeros(len(length))
        np.maximum.at(best, a, far[b])
        more = np.where(ok, np.where(ends, FAR, np.minimum(length + best, FAR)), 0.0)
        if np.abs(more - far).max() < 1.0:
            break
        far = more
    return far


def make(out, write, log=print):
    """Reads the finished map in the folder `out` and writes buses.bin."""
    r = read(os.path.join(out, "roads.bin"))
    along = lambda points, at: [r[points].reshape(-1, 3)[i:j].astype(float) for i, j in zip(r[at][:-1], r[at][1:])]
    lanes, turns = ([resample(q) for q in along(*k)] for k in (("lane_points", "lane_at"), ("turn_points", "turn_at")))
    length = np.array([len(q) * STEP for q in lanes])
    streets = (r["lane_speed"] > STREET) & (np.frombuffer(r["lane_fast"], "u1") == 0)              # none on the ring road
    a, b = r["turn_from"], r["turn_to"]
    some = np.flatnonzero(streets[a] & streets[b] & (r["turn_kind"] < 3))
    on = np.concatenate([q for q in lanes + turns if len(q)])[:, [0, 2]]
    nearby = Nearby(on)

    # Parked cars, as points around them. A point's number tells the space.
    spaces, facing = r["spaces"].reshape(-1, 3).astype(float), r["space_ways"].reshape(-1, 2).astype(float)
    around = np.array([(u, v) for u in (-.88, .88) for v in np.linspace(-2.25, 2.25, 8)] + [(u, v) for u in (-.4, 0, .4) for v in (-2.25, 2.25)])
    side = np.column_stack([-facing[:, 1], facing[:, 0]])
    cars = spaces[:, None, [0, 2]] + around[:, 0, None] * side[:, None] + around[:, 1, None] * facing[:, None]
    low = np.repeat(spaces[:, 1], len(around))
    parked = packed(np.column_stack([cars.reshape(-1, 2), low, low + 1.4, np.zeros(len(low)), np.full(len(low), PARKED), np.zeros(len(low))]))
    # Footpaths. Those that cross a street without a crosswalk are left out: there people look out for cars as well.
    walk, links = r["walk"].reshape(-1, 2).astype(float), r["links"].reshape(-1, 3)
    p, _ = spread(walk[links[links[:, 2] < 0, 0]], walk[links[links[:, 2] < 0, 1]], .8)
    p = p[nearby(p)]
    p = p[cKDTree(on).query(p, distance_upper_bound=1.0)[0] > .95]
    own = [packed(np.column_stack([p, np.full(len(p), -1e6), np.full(len(p), 1e6), np.zeros(len(p)), np.full(len(p), PEOPLE), np.zeros(len(p))]))]
    # The other lanes, as wide as a car.
    for q in lanes:
        if len(q) > 1:
            d = np.gradient(q[:, [0, 2]], axis=0)
            own.append(packed(np.column_stack([q[:, 0], q[:, 2], q[:, 1], q[:, 1] + 1.4, np.full(len(q), .88), np.full(len(q), ONCOMING), np.arctan2(d[:, 1], d[:, 0])])[::3]))
    with tempfile.TemporaryDirectory() as folder, ProcessPoolExecutor(int(os.environ.get("BAKE_SHEETS", 3))) as pool:
        return judged(Around(out, folder, pool, nearby, parked, own), r, lanes, turns, length, streets, some, len(around), write, log)


def judged(near, r, lanes, turns, length, streets, some, corners, write, log):
    """Which lanes and turns let a bus through: writes buses.bin. near: an Around; some: the turns that are tried; corners: so many points stand for each parked car."""
    a, b = r["turn_from"], r["turn_to"]
    n = int(BEFORE / STEP)
    ways = [np.concatenate([lanes[a[t]][-n:], turns[t], lanes[b[t]][:n]]) for t in some]
    kept = np.flatnonzero(streets)
    lane_room, lane_off, lane_cars = near.room([lanes[l] for l in kept], AHEAD_LANE)
    turn_room, turn_off, turn_cars = near.room(ways, AHEAD)
    major = r["lane_speed"] > MAJOR
    # Only the major streets give up parking spaces.
    fits = lambda room, off, gives: (room >= np.where(np.arange(len(ROOM)) == PARKED, np.where(gives[:, None], -9, ROOM), ROOM)).all(1) & (off < OFF)
    ok = np.zeros(len(lanes), bool)
    ok[kept[fits(lane_room, lane_off, major[kept])]] = True
    passes = np.zeros(len(turns), bool)
    passes[some[fits(turn_room, turn_off, (major[a] & major[b])[some])]] = True
    ends = np.bincount(a, minlength=len(lanes)) == 0
    reach = reaches(length, ok, a[passes], b[passes], ends)
    passes &= ok[a] & ok[b]
    # Buses go where they can go on: only there does anybody have to give up a parking space.
    good = reach >= 500.0
    used = np.concatenate([lane_cars[good[kept[lane_cars[:, 0]]], 1], turn_cars[(passes & good[a] & good[b])[some[turn_cars[:, 0]]], 1]])
    free = np.unique(used // corners)
    # The articulated bus, where the other one goes on.
    kept_long = np.flatnonzero(ok)
    some_long = np.flatnonzero(passes)
    gone = (free[:, None] * corners + np.arange(corners)).ravel()
    n = int(BEFORE_LONG / STEP)
    ways = [np.concatenate([lanes[a[t]][-n:], turns[t], lanes[b[t]][:n]]) for t in some_long]
    long_lane, off, _ = near.room([lanes[l] for l in kept_long], AHEAD_LANE, PR180, gone)
    fine = np.zeros(len(lanes), bool)
    fine[kept_long[(long_lane >= ROOM).all(1) & (off < OFF)]] = True
    long_turn, off, _ = near.room(ways, AHEAD, PR180, gone)
    rounds = np.zeros(len(turns), bool)
    rounds[some_long[(long_turn >= ROOM).all(1) & (off < OFF)]] = True
    long_reach = reaches(length, fine, a[rounds], b[rounds], ends)
    rounds &= fine[a] & fine[b]
    write("buses.bin", {"reach": ("float", np.round(reach, -1)), "takes": ("int", np.flatnonzero(passes)), "free": ("int", free),
                        "long_reach": ("float", np.round(long_reach, -1)), "long_takes": ("int", np.flatnonzero(rounds))})
    far = long_reach >= 1000.0
    log("  articulated buses: %d lanes (%.0f km) and %d turns" % (far.sum(), length[far].sum() / 1000, (rounds & far[a] & far[b]).sum()))
    log("  buses: %d lanes (%.0f km) and %d turns, %.0f%% of the major streets; %d of %d parking spaces stay free" % (
        good.sum(), length[good].sum() / 1000, (passes & good[a] & good[b]).sum(), 100 * length[good & major].sum() / length[major].sum(), len(free), r["spaces"].size // 3))
    return dict(reach=reach, passes=passes, free=free, lane_room=lane_room, turn_room=turn_room, kept=kept, some=some,
                long_reach=long_reach, rounds=rounds, long_lane=long_lane, long_turn=long_turn, kept_long=kept_long, some_long=some_long)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    import bake
    make(bake.OUT, bake.write)
    bake.written()
