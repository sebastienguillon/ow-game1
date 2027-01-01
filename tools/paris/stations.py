"""The ways down into the stations of the metro: from the stairs that are there in the street (metro_entrances.py) through a hall with its gates to both platforms.

    python stations.py               half a minute: asks all plans in station_plans.json whether they still fit the finished map
    python stations.py 2 9           plans the stations of these lines that have no plan yet, clear of all other plans and of the tunnels of all fifteen lines, and adds them to the file (line 2: 25 s, all lines: two minutes)
    python stations.py --at "Nation, Avron"       only these ones
    python stations.py --connect 2 6              a corridor from each station of line 2 to that of line 6 with the same name, inside the gates of both (10 s each); with --at and --again as above
    python stations.py --through 8 3 --at Opéra   for a station that has no stairs left: a room over its tunnel, and from there a corridor to the hall of line 3 with the same name, whose stairs one takes
    ... --again                      also those that have a plan: it is lost
    ... --picture out_%d.png         draws what was planned or asked
    ... --dry                        writes nothing

station_plans.json has a line for each station, and rails.py hands over to the game those of the lines that run (`rows`). It is a file of its own, in git, so that no change of the map moves a station by itself, and so that one can correct
a plan by hand: Plan.write says what the numbers mean. Those of line 6 were drawn by hand before there was this script.

Nobody publishes plans or heights of the stations of 1984, so all of this is invented, but from what is there: the stairs in the sidewalks, the platforms (network.py), and everything that may not be run
into, which is the street above, the cellars and foundations that the map has below its houses, the stairs of others, and the tunnels of all lines. For each station `Planner` looks for
- the hall: right over the tunnel at one end of the platforms, with a flight of stairs down to each of them, as in most stations (`over`); or else wherever it has room and the corridors come out shortest,
  and then only a smaller room lies over the tunnel, the "fork" (network.py leaves room for both),
- the corridors, by the shortest way through what is free (`Below.graph`), drawn as straight as possible (`Ways.tidied`), with stairs wherever they fit.
Then `faults` asks the finished shapes whether they touch anything, and a plan that does isn't taken. Where several lines share a name, the stairs in the street are shared out among them (`hubs`).

What comes out is a list of rooms and corridors in the city (`Room`, `Way`), which scripts/rail/under_station.gd draws. All places here count as in the game: x to the east, y up, z to the south.
"""
import concurrent.futures
import json
import math
import os
import re
import sys
import time
import unicodedata

import numpy as np
from scipy import ndimage, signal, sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree

import packed

# --- What the game draws (scripts/rail/under_station.gd, under_skin.gd, rail_station.gd): keep these in step. ---
LONG, INSIDE, LEVEL = 38.0, 7.46, .91       # Half the length of the platforms, how far their walls are from the middle of the line, and their height above the rails (m).
LONGER = {"1": 8.0, "4": 8.0}               # The platforms of these lines reach so much further at both ends: their trains have six cars (m).
SLOPE = .5                                  # Of all stairs.
STAIRS_AT, STAIRS_HALF = 5.75, 1.28         # The door at the end of a platform: its middle, and half its width.
ABOVE = 5.1                                 # The floor of a room over the tunnel, above the rails.
HIGH, LOWEST, COVER = 2.62, 2.25, .35       # Of a room, of one that lies right below the street, and what is left above its ceiling.
FOOT = .6                                   # So high the walls below the stairs in the street begin at their upper end when they are open (share of the whole height).
SPRING, ROUND = 1.92, .36                   # A corridor's walls, and how much its vault rises for each metre of half its width.
FORK = (11.75, 0.0, 0.0, 2.85, 7.2, ABOVE)  # The room over the tunnel: how far its middle lies behind the end of the platforms and beside the line, its turn, half its length and width, and its floor.
BELOW = (17, 20, 23)                        # So much further out lies a hall over the tunnel if the stairs in the street lead down right over the end of the platforms: one passes below them (Bréguet-Sabin).
OVER = (6.5, 5.6, 5.0)                       # Half the length of a hall right over the tunnel.
TUNNEL, VAULT = (3.85, 2.7, 1.55), (7.56, 3.46, 2.19)      # Of a tunnel and of a station, 10 cm more than one sees of them: half the width, where the vault begins, and how much higher it is in the middle (rail_tunnel.gd).
FAR, NEAR, LEFT, RIGHT = range(4)           # The walls of a room: at its end with the larger x and with the smaller one, on the left of the line and on its right.

# --- How it plans ---
CELL, RISE = .5, .25                        # What is free is known for every so many metres, across and up.
NODE = 2                                    # Corridors are looked for on every second of these points.
HALF = 1.60                                 # Half the width of a corridor,
NARROW = 1.40                               # and of one that has less room.
TIGHT = 1.20                                # A corridor to another line may be as narrow as this, if there is no other way.
WALL = .20                                  # So much stays between a corridor and what stands beside it (m).
SHELL = .30                                 # The walls of a room or a corridor, for the others.
STUB = 2.5                                  # A corridor leaves a wall at a right angle for so long (m).
SPECK = .12                                 # A piece of a way at one of its ends is longer than this (m).
LANDING = .8                                # Level floor before and behind a flight of stairs (m). At a bend the walls on its inner side need more (`at_bends`).
RAMP = 1.1                                  # What is less high than this may be a slope (m).
FLIGHT = 6.0                                # A flight goes down no further than this (m).
ROUND_ABOUT = 48.0                          # So far around the station and its stairs it looks for a way (m).
MOST = 3                                    # So many stairs lead to one hall.
REACH = 190.0                               # Stairs may be so far from the end of the platforms (m).
MANY = 5                                    # So many of them are tried for a station.
FAR_OFF, TOO_FAR = 95.0, 160.0              # A second pair of stairs stays shut if its corridor would be longer than this, and the first one, too, from here on (m).
OUT = (1.6, 2.5, 3.5, 5.0, 7.0, 10.0, 14.0, 20.0, 28.0)                 # So far straight out of a door until the first bend (m).
AROUND = (4.5, -4.5, 6.5, -6.5, 9.0, -9.0)                              # and so far to one side before it leads back (m).
TRIES = 900
ATTEMPTS, GOOD = 14, 3                      # So many halls are tried until so many plans are good, of which the best is taken.
BETWEEN = 1.5                               # From one flight of stairs to the next (m).
HALLS = ((6.5, 6.0), (6.5, 5.0), (6.0, 4.3))                    # Half the length and the width of a hall.
ON = (0.0, 5.0, 10.0)                       # A hall over the tunnel may lie so much further from the platforms.
ENOUGH = 40.0                               # A hall over the tunnel that costs less than this is good enough: no other is looked for.


def flat(a, b):
    return math.hypot(b[0] - a[0], b[2] - a[2])


def arch(z, half):
    """How high a corridor is, so far from its middle."""
    return SPRING + ROUND * half * np.sqrt(np.maximum(1 - np.square(np.minimum(np.abs(z) / half, 1)), 0))


def crown(d, station):
    """How high a tunnel reaches above its rails, d metres from its middle."""
    half, spring, rise = np.where(np.asarray(station)[..., None], VAULT, TUNNEL).T
    return np.where(d < half, spring + rise * np.sqrt(np.maximum(1 - np.square(d / half), 0)), -99)


def unit(v):
    v = np.array(v, float)
    v[1] = 0
    return v / max(math.hypot(v[0], v[2]), 1e-9)


class Room:
    """middle: of its floor. ahead: from its NEAR end to its FAR one, left: to the left of the line. half: of its length and its width."""

    def __init__(self, title, middle, ahead, left, half, high=HIGH):
        self.title, self.middle, self.ahead, self.left, self.half, self.high = title, np.array(middle, float), unit(ahead), unit(left), half, high

    def at(self, x, y, z):
        return self.middle + self.ahead * x + self.left * z + np.array([0, y, 0])

    def door(self, wall, along=0.0):
        """A place in one of its walls: the place, the way along the wall, and the way out."""
        x, z = self.half
        return ((self.at(x, 0, along), self.left, self.ahead), (self.at(-x, 0, along), self.left, -self.ahead), (self.at(along, 0, z), self.ahead, self.left), (self.at(along, 0, -z), self.ahead, -self.left))[wall]

    def corners(self, more=0.0):
        x, z = self.half[0] + more, self.half[1] + more
        return np.array([self.at(a * x, 0, b * z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


def without_specks(path):
    """Without the points inside that lie right beside one of the ends: the walls of a piece 3 mm long stand askew, and there was a hole beside the stairs of Victor Hugo."""
    ends = path[0], path[-1]
    return np.array([ends[0], *(p for p in path[1:-1] if min(math.hypot(p[0] - e[0], p[2] - e[2]) for e in ends) > SPECK), ends[1]])


class Way:
    """A corridor or a flight of stairs. path: the middle of its floor; what is steep in it is stairs. ends: what it leads from and to: ("street", number of the stairs), (room, wall, place along it), ("platform", side)
    or ("platform", side, x) for a door in the side wall, or (Room, wall, place along it, line, title, its number) in the station of another line. first, last: along the walls it is let into."""

    def __init__(self, ends, half, path, first, last):
        self.ends, self.half, self.path, self.first, self.last = ends, half, np.array(path, float), unit(first), unit(last)

    def across(self):
        """At each point of it, from the middle to the left wall, as UnderSkin.corridor draws it."""
        d = np.diff(self.path, axis=0)
        d[:, 1] = 0
        d /= np.maximum(np.hypot(d[:, 0], d[:, 2]), 1e-9)[:, None]
        left = np.column_stack([d[:, 2], 0 * d[:, 0], -d[:, 0]])
        out = []
        for k in range(len(self.path)):
            a = unit(self.first if k == 0 else self.last if k == len(self.path) - 1 else left[k - 1] + left[k])
            c = a @ left[min(k, len(left) - 1)]
            out.append(a * math.copysign(self.half / max(abs(c), .35), c))
        return np.array(out)


class Plan:
    """Of one station. way: 1 if its hall lies towards the end of the line, or -1. doors: the stairs in the street that are open, by their numbers. beside: which of them (in the order of the ways) people walk to along the railing."""

    def __init__(self, stop):
        self.stop, self.way, self.rooms, self.ways, self.doors, self.beside, self.notes, self.extra = stop, 1, {}, [], {}, -1, [], 0.0
        self.ties = []                      # the rows of those ways that lead to another line, until `tie`

    def shapes(self):
        """What all of it takes up, as (corners of the floor: 4 × 3, height of the ceiling above it in the middle and at its edges, whose it is)."""
        out = []
        for r in self.rooms.values():
            out.append((r.corners(), r.high, r.high, r))
        for w in self.ways:
            o = w.across()
            for k in range(len(w.path) - 1):
                a, b = w.path[k], w.path[k + 1]
                if flat(a, b) > .02:
                    out.append((np.array([a - o[k], b - o[k + 1], b + o[k + 1], a + o[k]]), float(arch(0, w.half)), SPRING, w))
        return out


    def write(self):
        """What the file has about it. Places count from the middle of the platforms: metres along the line there, above the rails and to its left. Where a corridor begins and ends follows from what it leads to."""
        s, wall = self.stop, ("far", "near", "left", "right")
        cm = lambda *v: [round(float(q), 2) + 0.0 for q in v]
        rooms = {t: cm(*s.inside(r.middle), math.degrees(math.atan2(r.ahead @ s.aside, r.ahead @ s.ahead)), *r.half, r.high) for t, r in self.rooms.items()}
        ends = lambda e: ["line", *e[3:5], wall[e[1]], *cm(e[2])] if isinstance(e[0], Room) else ["street", *cm(*self.doors[e[1]].top[[0, 2]])] if e[0] == "street" else [e[0], *cm(*e[1:])] if e[0] == "platform" else [e[0], wall[e[1]], *cm(e[2])]
        return {"line": s.line, "name": s.name, "way": int(self.way), **({"beside": self.beside} if self.beside >= 0 else {}), "rooms": rooms,
                "ways": [[*map(ends, w.ends), cm(w.half)[0], *(cm(*s.inside(p)) for p in w.path[1:-1])] for w in self.ways] + self.ties}

    @staticmethod
    def read(row, stop, doors):
        """The opposite. doors: the stairs in the street around there. Raises a ValueError if one is gone."""
        out = Plan(stop)
        out.way, out.beside = row["way"], row.get("beside", -1)
        for title, (x, y, z, turn, long, wide, high) in row["rooms"].items():
            a = math.radians(turn)
            ahead = stop.ahead * math.cos(a) + stop.aside * math.sin(a)
            out.rooms[title] = Room(title, stop.outside((x, y, z)), ahead, np.array([ahead[2], 0, -ahead[0]]) * out.way, (long, wide), high)
        out.ties = [w for w in row["ways"] if w[1][0] == "line"]
        out.ways = [out.corridor(w, doors) for w in row["ways"] if w[1][0] != "line"]
        return out

    def corridor(self, row, doors, other=None):
        """A way as the file has it. other: the plan that it leads to, if that is the station of another line."""
        from_, to, half, *inner = row
        stop, walls = self.stop, ("far", "near", "left", "right")
        ends, at, along = [], [], []
        for e in (from_, to):
            if e[0] == "street":
                d = min(doors, key=lambda d: math.dist(d.top[[0, 2]], e[1:]), default=None)
                if d is None or math.dist(d.top[[0, 2]], e[1:]) > .5:
                    raise ValueError("%s: the stairs at %.0f, %.0f are gone" % (stop, *e[1:]))
                self.doors[d.number] = d
                q = ("street", d.number), d.foot(), (d.down[2], 0, -d.down[0])
            elif e[0] == "platform" and len(e) > 2:
                q = tuple(e), stop.at(e[2], LEVEL, e[1] * INSIDE, self.way), stop.at(e[2] + 1, 0, e[1] * INSIDE, self.way) - stop.at(e[2] - 1, 0, e[1] * INSIDE, self.way)
            elif e[0] == "platform":
                q = tuple(e), stop.at(stop.long, LEVEL, e[1] * STAIRS_AT, self.way), stop.at(stop.long, 0, 1, self.way) - stop.at(stop.long, 0, 0, self.way)
            elif e[0] == "line":
                _, line, title, wall, place = e
                q = (other.rooms[title], walls.index(wall), place, line, title, list(other.rooms).index(title)), *other.rooms[title].door(walls.index(wall), place)[:2]
            else:
                wall = walls.index(e[1])
                q = (e[0], wall, e[2]), *self.rooms[e[0]].door(wall, e[2])[:2]
            for a, b in zip((ends, at, along), q):
                a.append(b)
        return Way(ends, half, without_specks([at[0], *(stop.outside(p) for p in inner), at[1]]), *along)

    def row(self, station, doors, lines):
        """The same as numbers for the game (UnderStation.open): the number of the station, way, beside, how many rooms and ways there are; for each room its middle, the way ahead (x, z), half its length and width, its height;
        for each way both ends (END numbers each), half its width, the ways along the walls at its ends (x, z), and its points. doors: the numbers of the stairs in the game's list. lines: their names, in the order of the game."""
        titles = list(self.rooms)
        out = [station, self.way, self.beside, len(titles), len(self.ways)]
        for r in self.rooms.values():
            out += [*r.middle, r.ahead[0], r.ahead[2], *r.half, r.high]
        for w in self.ways:
            for e in w.ends:
                out += [-3, lines.index(e[3]) * 100 + e[5] * 10 + e[1], e[2]] if isinstance(e[0], Room) else [-1, doors[e[1]], 0] if e[0] == "street" else [-2, e[1], e[2] if len(e) > 2 else 0] if e[0] == "platform" else [titles.index(e[0]), *e[1:]]
            out += [w.half, w.first[0], w.first[2], w.last[0], w.last[2], len(w.path), *w.path.ravel()]
        return out


def tie(plans):
    """Adds the ways from one of these stations to that of another line, now that all of them are read. Those to a line that isn't there stay out."""
    for p in plans:
        for row in list(p.ties):
            q = next((q for q in plans if q.stop.line == row[1][1] and known(q.stop.name) == known(p.stop.name)), None)
            if q:
                p.ways.append(p.corridor(row, (), q))
                p.ties.remove(row)
    return plans


class Stop:
    """A station on its line: the points around it as RailLine has them, so that places beside the line come out the same. only: the direction whose trains alone stop there, or None."""

    def __init__(self, line, name, points, at, only=None, s=None):
        self.line, self.name, self.points, self.only = line, name, points, only
        self.s = np.append(0, np.cumsum(np.hypot(*np.diff(points[:, [0, 2]], axis=0).T))) if s is None else s
        self.middle, self.long = at, LONG + LONGER.get(line, 0.0)          # long: half the length of its platforms
        d = np.diff(points[:, [0, 2]], axis=0)
        d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]
        way = np.vstack([d[:1], d[:-1] + d[1:], d[-1:]])
        way /= np.hypot(*way.T)[:, None]
        self.left = np.column_stack([way[:, 1], -way[:, 0]])
        self.y = self.at(0, 0, 0)[1]
        self.ahead = unit(self.at(1, 0, 0) - self.at(-1, 0, 0))
        self.aside = np.array([self.ahead[2], 0, -self.ahead[0]])          # to the left

    def inside(self, p):
        """A place in the station's own measure: along the straight line through its middle, above the rails, to the left."""
        d = p - self.at(0, 0, 0)
        return np.array([d @ self.ahead, d[1], d @ self.aside])

    def outside(self, p):
        return self.at(0, 0, 0) + self.ahead * p[0] + self.aside * p[2] + np.array([0, p[1], 0])

    def __repr__(self):
        return "%s (line %s)" % (self.name, self.line)

    def at(self, x, y, z, way=1):
        """x metres from the middle of the platforms towards the hall, y above the rails, z to the left of the line."""
        s = min(max(self.middle + way * x, 0), self.s[-1])
        k = min(max(int(np.searchsorted(self.s, s, "right")) - 1, 0), len(self.s) - 2)
        f = (s - self.s[k]) / max(self.s[k + 1] - self.s[k], .001)
        p = self.points[k] * (1 - f) + self.points[k + 1] * f
        l = self.left[k] * (1 - f) + self.left[k + 1] * f
        l = l / np.hypot(*l) * z
        return np.array([p[0] + l[0], p[1] + y, p[2] + l[1]])

    def forks(self, way, on=0.0):
        """The room over the tunnel behind the end of the platforms. Where the line bends there, its stairs would meet the tunnel: then it stands askew, in line with the platforms, or further to one side.
        on: so much further from the platforms."""
        x, z, _, a, b, up = FORK
        x, end = x + self.long + on, self.long
        for square, aside in ((x, 0), (end, 0), (end, .5), (end, -.5), (end, 1.0), (end, -1.0), (x, .6), (x, -.6)):
            ahead = unit(self.at(square + 1, 0, 0, way) - self.at(square - 1, 0, 0, way))
            left = np.array([ahead[2], 0, -ahead[0]]) * way
            middle = self.at(x, 0, z, way) if square == x else self.at(end, 0, 0, way) + ahead * (x - end)
            middle = middle + left * aside
            middle[1] = self.y + up
            yield Room("fork", middle, ahead, left, (a, b))

    def over(self, way, on=0.0):
        """The same with a whole hall over the tunnel."""
        for half in OVER:
            for fork in self.forks(way, on):
                yield Room("hall", fork.at(half - fork.half[0], 0, 0), fork.ahead, fork.left, (half, fork.half[1]))

    def down(self, fork, way, side, low=False):
        """The stairs from the room over the tunnel to a platform. low: in the middle of the way, which leads on as low as the platform."""
        a, first, _ = fork.door(NEAR, side * STAIRS_AT)
        b = self.at(self.long, LEVEL, side * STAIRS_AT, way)
        b[1] = self.y + LEVEL
        return Way(((fork.title, NEAR, side * STAIRS_AT), ("platform", side)), STAIRS_HALF, without_specks(with_stairs([a, b], not low)), first, self.at(self.long, 0, 1, way) - self.at(self.long, 0, 0, way))


class Door:
    """Stairs in the sidewalk. top: the middle of the first step. down: the way down. floor, ceiling: of the corridor at their foot. half: half its width. end: how far from the first step it ends at a wall,
    gate: with an opening half as wide as this."""

    def __init__(self, number, name, x, z, down_x, down_z, floor, ceiling, half, end, gate):
        self.number, self.name, self.floor, self.ceiling, self.half, self.end, self.gate = number, name, floor, ceiling, half, end, gate
        self.top, self.down = np.array([x, floor + 3.3, z]), np.array([down_x, 0, down_z])

    def foot(self):
        p = self.top + self.down * self.end
        p[1] = self.floor
        return p

    def row(self):
        """For the game: the middle of the first step (x, z), the way down (x, z), the height of the corridor's floor, that of its ceiling, half its width, how far from the first step it ends at a wall, and half the width of the gate in that."""
        return [self.top[0], self.top[2], self.down[0], self.down[2], self.floor, self.ceiling, self.half, self.end, self.gate]

    def shapes(self):
        """The dark box behind its gate, as long as it stays shut."""
        w = np.array([self.down[2], 0, -self.down[0]]) * (self.half + .1)
        a, b = self.foot() - self.down * .1, self.foot() + self.down * 2.2
        return [(np.array([a - w, b - w, b + w, a + w]), self.ceiling - self.floor, self.ceiling - self.floor, self)]

    def hides(self, p):
        """Which of the points p (n, 3) belong to the dark box behind its gate: UnderStation.open_gates takes that away."""
        o = p - self.top
        u, v = o @ self.down, o[:, 0] * self.down[2] - o[:, 2] * self.down[0]
        y = p[:, 1] - self.floor
        return (u > self.end - .06) & (u < self.end + 2.2) & (np.abs(v) < self.half + .12) & (y > -.2) & (y < self.ceiling - self.floor + .15)


    def lifts(self, p):
        """Which of them belong to the walls of its shaft below its steps: UnderStation.open_gates pulls those up when it opens."""
        o = p - self.top
        u, v = o @ self.down, o[:, 0] * self.down[2] - o[:, 2] * self.down[0]
        return (u > -.4) & (u < self.end + .1) & (np.abs(v) < self.half + .4) & (p[:, 1] < np.maximum(self.floor + 3.3 * FOOT * (1 - u / self.end), self.top[1] - SLOPE * u - .16))


def with_stairs(path, at_end):
    """Gives a path the heights in between: a flight of stairs in its longest piece, or before the platform, if it would be steeper than a ramp may be."""
    path = [np.array(p, float) for p in path]
    a, b = path[0][1], path[-1][1]
    long = [flat(p, q) for p, q in zip(path, path[1:])]
    if abs(b - a) <= .05 * sum(long):
        far = 0
        for k in range(1, len(path) - 1):
            far += long[k - 1]
            path[k][1] = a + (b - a) * far / sum(long)
        return path
    run = abs(b - a) / SLOPE
    k = len(path) - 2 if at_end else int(np.argmax(long))
    from_ = max(long[k] - run - .05 if at_end else (long[k] - run) / 2, 0)
    for i, p in enumerate(path):
        p[1] = a if i <= k else b
    way = unit(path[k + 1] - path[k])
    foot = path[k] + way * from_
    top = foot + way * run
    top[1] = b
    return [*path[:k + 1], foot, top, *path[k + 1:]]


# --- What is down there ------------------------------------------------------------------------------------------------------------------------------------------------

def sampled(p, step=.4):
    """Points all over the triangles p (n, 3, 3)."""
    n = np.maximum(np.ceil(np.linalg.norm(p - np.roll(p, 1, axis=1), axis=2).max(axis=1) / step).astype(int), 1) if len(p) else np.zeros(0, int)
    out = [np.zeros((0, 3), np.float32)]
    for k in np.unique(n):
        a, b = np.meshgrid(np.arange(k + 1), np.arange(k + 1))
        on = a + b <= k
        a, b = a[on] / k, b[on] / k
        out.append(np.einsum("kj,nkc->njc", np.stack([1 - a - b, a, b]), p[n == k]).reshape(-1, 3).astype(np.float32))
    return np.concatenate(out)


class City:
    """What the finished map has below its streets."""

    def __init__(self, folder, net):
        from walks import Ground
        self.folder, self.net, self.ground, self.chunks = folder, net, Ground(folder), {}
        self.famous = []                                     # the famous buildings: two corners and the file of each
        k = 0
        while os.path.exists(path := os.path.join(folder, "landmark_%d.bin" % k)):
            d = packed.read(path)
            v = np.asarray(d["v"], float).reshape(-1, 3) + d["origin"]
            if len(v):
                self.famous.append((v.min(axis=0), v.max(axis=0), path))
            k += 1

    def street(self, q):
        """The height of the street (in the game) at places (x, z)."""
        import network
        return network.street_at(self.ground, np.asarray(q, float))

    def _below(self, p):
        """Points on what lies below the street, of triangles p. The walls and the bed of a canal are drawn as far down as those of the Seine: they don't count."""
        import network
        if not len(p):
            return np.zeros((0, 3), np.float32)
        h = np.nanmax(np.vstack([[self.ground.at(p[:, k][:, [0, 2]]) for k in range(3)], np.full((1, len(p)), -99.0)]), axis=0)
        q = sampled(p[(p[:, :, 1].min(axis=1) < h - .3) & (np.ptp(p[:, :, 1], axis=1) < 70)])         # not the planks that mark the edge of the map (bake.barriers)
        s = self.ground.at(q[:, [0, 2]].astype(float))
        q, s = q[q[:, 1] < s - .3], s[q[:, 1] < s - .3]
        deep = q[:, 1] < network.BED + .3
        if deep.any():
            deep[deep] = self.street(q[deep][:, [0, 2]]) > network.CANAL - network.LOCK
        q = q[~deep]
        cells = np.floor(q * [1 / CELL, 1 / RISE, 1 / CELL]).astype(np.int64)
        return q[np.unique(cells @ [1 << 40, 1 << 20, 1], return_index=True)[1]]

    def points(self, lo, hi):
        """All of them between two corners (x, z)."""
        out = []
        for i in range(math.floor(lo[0] / 200), math.floor(hi[0] / 200) + 1):
            for j in range(math.floor(lo[1] / 200), math.floor(hi[1] / 200) + 1):
                if (i, j) not in self.chunks:
                    path = os.path.join(self.folder, "chunk_%d_%d.bin" % (i, j))
                    q = np.zeros((0, 3), np.float32)
                    if os.path.exists(path):
                        d = packed.read(path)
                        v = np.asarray(d["v"], float).reshape(-1, 3)
                        q = self._below(np.concatenate([v[np.asarray(d["i"]).reshape(-1, 3)], np.asarray(d["hit"], float).reshape(-1, 3, 3)]) + [i * 200, 0, j * 200])
                    if len(self.chunks) > 60:
                        self.chunks.pop(next(iter(self.chunks)))
                    self.chunks[i, j] = q
                out.append(self.chunks[i, j])
        for a, b, path in self.famous:
            if a[0] < hi[0] and b[0] > lo[0] and a[2] < hi[1] and b[2] > lo[1]:
                d = packed.read(path)
                out.append(self._below((np.asarray(d["v"], float).reshape(-1, 3) + d["origin"])[np.asarray(d["i"]).reshape(-1, 3)]))
        q = np.concatenate(out)
        return q[(q[:, 0] > lo[0]) & (q[:, 0] < hi[0]) & (q[:, 2] > lo[1]) & (q[:, 2] < hi[1])]


class Below:
    """What is free around a place: a grid of points, CELL apart across and RISE upwards. `occ` has those that something fills."""

    def __init__(self, city, lo, hi, floor, doors):
        """lo, hi: its corners (x, z). floor: the lowest height it needs. doors: the stairs that may be opened."""
        self.lo = np.floor(np.array(lo))
        n = (np.ceil((np.array(hi) - self.lo) / CELL / NODE) * NODE).astype(int) + 1
        self.nx, self.nz = n
        x, z = self.lo[0] + np.arange(self.nx) * CELL, self.lo[1] + np.arange(self.nz) * CELL
        self.street = city.street(np.column_stack([np.tile(x, self.nz), np.repeat(z, self.nx)])).reshape(self.nz, self.nx)
        self.street[np.isnan(self.street)] = -99
        self.y0 = floor - 4.0
        self.ny = int((self.street.max() - self.y0) / RISE) + 14
        self.occ = np.zeros((self.ny, self.nz, self.nx), bool)
        q = city.points(self.lo, self.lo + (n - 1) * CELL)
        for d in doors:
            q = q[~d.hides(q)]
        q = q[q[:, 1] > self.y0]
        self.solid = q
        i, k, j = np.round((q - [self.lo[0], self.y0, self.lo[1]]) / [CELL, RISE, CELL]).astype(int).T
        self.occ[np.minimum(k, self.ny - 1), j, i] = True
        self.tunnels(city.net)
        self.changed()

    def tunnels(self, net):
        import network
        xy = net.xy - [652000, 6861800]
        p = np.column_stack([xy[:, 0], net.z - 28, -xy[:, 1]])
        gx, gz = np.meshgrid(self.lo[0] + np.arange(self.nx) * CELL, self.lo[1] + np.arange(self.nz) * CELL)
        cells = np.column_stack([gx.ravel(), gz.ravel()])
        near = (p[:, 0] > self.lo[0] - 12) & (p[:, 0] < cells[-1, 0] + 12) & (p[:, 2] > self.lo[1] - 12) & (p[:, 2] < cells[-1, 1] + 12)
        self.tubes = []
        for piece in net.pieces:
            on = np.flatnonzero(near[piece.at])
            if not len(on):
                continue
            first = max(on[0] - 1, 0)
            at = piece.at[first:on[-1] + 2]
            # Every metre of it.
            s = np.append(0, np.cumsum(np.hypot(*np.diff(xy[at], axis=0).T)))
            t = np.arange(0, s[-1] + .5, 1.0)
            q = np.column_stack([np.interp(t, s, p[at, c]) for c in range(3)])
            station = np.zeros(len(t), bool)
            for one in net.stations:
                if one.piece is piece:
                    station |= np.abs(t + piece.s[first] - one.s) < LONG + LONGER.get(one.line, 0)
                elif one.line == piece.line:                                 # beyond a fork
                    station |= np.hypot(*(q[:, [0, 2]] - xy[one.at] * [1, -1]).T) < LONG + LONGER.get(one.line, 0) - .5
            under = q[:, 1] < np.interp(t, s, net.street[at]) - 28 - 3
            q, station = q[under], station[under]
            if not len(q):
                continue
            half = np.where(station, network.STATION, network.RUNNING)
            self.tubes.append((q, half, station, piece.line))
            d, k = cKDTree(q[:, [0, 2]]).query(cells, distance_upper_bound=network.STATION + .1)
            c = np.flatnonzero(np.isfinite(d))
            c = c[d[c] < half[k[c]]]
            self.fill(c, q[k[c], 1] - network.BELOW, q[k[c], 1] + np.maximum(crown(d[c] - .25, station[k[c]]) + .3, 1))

    def fill(self, cells, low, high):
        """Fills columns: the numbers of the points (row by row), and from where to where."""
        a = np.clip(np.floor((low - self.y0) / RISE).astype(int), 0, self.ny)
        b = np.clip(np.ceil((high - self.y0) / RISE).astype(int) + 1, 0, self.ny)
        z, x = np.divmod(cells, self.nx)
        for n in range(max(int((b - a).max()), 0) if len(cells) else 0):
            on = a + n < b
            self.occ[(a + n)[on], z[on], x[on]] = True

    def add(self, plan, but=()):
        """What a plan takes up, with its walls."""
        for q, high, _, whose in plan.shapes():
            if whose in but:
                continue
            c, low, _ = self.under(q, SHELL)
            self.fill(c, low - SHELL, low + high + SHELL)
        self.changed()

    def under(self, q, more):
        """The numbers of the points above a floor with the corners q, and up to `more` metres beside it; how high it is there; and how far outside they are."""
        x, z = self.lo[0] + np.arange(self.nx) * CELL, self.lo[1] + np.arange(self.nz) * CELL
        i = np.flatnonzero((x > q[:, 0].min() - more) & (x < q[:, 0].max() + more))
        j = np.flatnonzero((z > q[:, 2].min() - more) & (z < q[:, 2].max() + more))
        if not len(i) or not len(j):
            return np.zeros(0, int), np.zeros(0), np.zeros(0)
        gx, gz = np.meshgrid(x[i], z[j])
        p = np.column_stack([gx.ravel(), gz.ravel()])
        n = (np.repeat(j, len(i)) * self.nx + np.tile(i, len(j)))
        off, y = beside(q, p)
        on = off < more
        return n[on], y[on], off[on]

    def changed(self):
        self.free_at = {}

    def level(self, y):
        return int(round((y - self.y0) / RISE))

    def height(self, level):
        return self.y0 + level * RISE

    def taken(self, level, high, cover):
        """The points where a floor of this level has something above it, up to its ceiling, or the street too close to that."""
        a, b = max(level - 1, 0), min(level + int(math.ceil((high + .12) / RISE)) + 1, self.ny)
        return self.occ[a:b].any(axis=0) | (self.street < self.height(level) + high + cover)

    def free(self, level, half):
        """How far away the next obstacle is from each point, for a corridor (m)."""
        key = level, half
        if key not in self.free_at:
            self.free_at[key] = ndimage.distance_transform_edt(~self.taken(level, float(arch(0, half)), .3)) * CELL if 0 < level < self.ny else np.zeros((self.nz, self.nx))
        return self.free_at[key]

    # --- The shortest way ---

    def graph(self, levels, half):
        """All ways over the floors of these levels, and the stairs between one of them and the next."""
        r = half + WALL
        nz, nx = (self.nz + 1) // NODE, (self.nx + 1) // NODE
        many = nz * nx
        number = np.arange(many).reshape(nz, nx)
        rows, cols, costs = [], [], []
        open_ = {l: self.free(l, half) >= r for l in range(min(levels), max(levels) + 1)}

        def step(a, b, dz, dx, cost, ok):
            za, zb, xa, xb = max(-dz, 0), nz - max(dz, 0), max(-dx, 0), nx - max(dx, 0)
            if zb <= za or xb <= xa:
                return
            on = ok[za:zb, xa:xb]
            rows.append(number[za:zb, xa:xb][on] + a * many)
            cols.append(number[za + dz:zb + dz, xa + dx:xb + dx][on] + b * many)
            costs.append(np.full(len(rows[-1]), cost, np.float32))

        pad = 2 * NODE + int(math.ceil((FLIGHT / SLOPE + 2 * LANDING + 2) / CELL))
        wide = {}
        for l, a in open_.items():
            wide[l] = np.zeros((self.nz + 2 * pad, self.nx + 2 * pad), bool)
            wide[l][pad:-pad, pad:-pad] = a

        def moved(l, dz, dx):
            """What is open on a level, seen from the points of the graph, so many cells further on."""
            return wide[l][pad + dz:pad + dz + self.nz:NODE, pad + dx:pad + dx + self.nx:NODE]
        for n, l in enumerate(levels):
            here = open_[l][::NODE, ::NODE]
            for dz, dx in ((0, 1), (1, 0), (1, 1), (1, -1), (1, 2), (2, 1), (2, -1), (1, -2)):
                ok = here & moved(l, dz * NODE, dx * NODE) & moved(l, dz * NODE // 2, dx * NODE // 2)
                step(n, n, dz, dx, math.hypot(dz, dx) * NODE * CELL, ok)
        for n in range(len(levels)):
            for m in range(n + 1, len(levels)):
                a, b = levels[n], levels[m]
                drop = (a - b) * RISE
                if drop < RAMP:
                    # So little is a slope, or three steps anywhere on the way.
                    step(n, m, 0, 0, 4 * drop, open_[a][::NODE, ::NODE] & open_[b][::NODE, ::NODE])
                if not .3 < drop <= FLIGHT + .01:
                    continue
                run = drop / SLOPE
                for k in range(24):
                    w = np.array([math.sin(k * math.pi / 12), math.cos(k * math.pi / 12)])
                    long = run + 2 * LANDING
                    d = np.round(w * long / CELL / NODE).astype(int)
                    while math.hypot(*d) * CELL * NODE < long - .3:
                        long += .5
                        d = np.round(w * long / CELL / NODE).astype(int)
                    real = math.hypot(*d) * CELL * NODE
                    ok = np.ones((nz, nx), bool)
                    for t in np.linspace(0, 1, int(real / CELL) + 1):
                        y = a - np.clip((t * real - (real - run) / 2) / run, 0, 1) * (a - b)
                        dz, dx = np.round(d * t * NODE).astype(int)
                        for l in {math.floor(y + 1e-6), math.ceil(y - 1e-6)}:
                            ok &= moved(l, dz, dx)
                    step(n, m, *d, real * 1.25 + 3, ok)
        g = sparse.coo_matrix((np.concatenate(costs), (np.concatenate(rows), np.concatenate(cols))), shape=(many * len(levels),) * 2).tocsr()
        return Ways(self, levels, half, g, (nz, nx), {l: open_[l] for l in open_})

    def levels(self, *heights):
        """The floors that stairs may lead to, from the highest down: these ones, and more in between where they lie far apart."""
        out = sorted({self.level(y) for y in heights}, reverse=True)
        more = []
        for a, b in zip(out, out[1:]):
            parts = math.ceil((a - b) * RISE / FLIGHT)
            more += [round(a + (b - a) * k / parts) for k in range(1, parts)]
        return sorted({*out, *more}, reverse=True)

    def hall(self, y, half, ahead):
        """Where the middle of a hall with this floor may lie, for every point of the graph."""
        level = self.level(y)
        solid = self.occ[max(level - 1, 0):level + int(math.ceil((HIGH + .12) / RISE)) + 1].any(axis=0) | (self.street < y + LOWEST + COVER)
        n = int(math.hypot(*half) / CELL) + 3
        z, x = np.mgrid[-n:n + 1, -n:n + 1] * CELL
        shape = (np.abs(x * ahead[0] + z * ahead[2]) < half[0] + SHELL + CELL / 2) & (np.abs(x * ahead[2] - z * ahead[0]) < half[1] + SHELL + CELL / 2)
        hit = signal.oaconvolve(solid.astype(np.float32), shape.astype(np.float32), mode="same") > .5
        hit[:n], hit[-n:], hit[:, :n], hit[:, -n:] = True, True, True, True
        return ~hit[::NODE, ::NODE]


class Ways:
    """The graph of Below.graph, and what one can ask it."""

    def __init__(self, below, levels, half, graph, shape, open_):
        self.below, self.levels, self.half, self.g, self.shape, self.open = below, levels, half, graph, shape, open_

    def node(self, p):
        """The nearest open point to a place, or -1."""
        l = self.below.level(p[1])
        if l not in self.levels:
            return -1
        n = self.levels.index(l)
        x, z = (p[0] - self.below.lo[0]) / CELL / NODE, (p[2] - self.below.lo[1]) / CELL / NODE
        best = (9, -1)
        for j in (math.floor(z), math.floor(z) + 1):
            for i in (math.floor(x), math.floor(x) + 1):
                if 0 <= j < self.shape[0] and 0 <= i < self.shape[1] and self.open[l][j * NODE, i * NODE]:
                    best = min(best, (math.hypot(i - x, j - z), (n * self.shape[0] + j) * self.shape[1] + i))
        return best[1]

    def far(self, starts):
        """How long the way is from the nearest of these places to every point (levels, z, x), and what is needed to find it back."""
        nodes = [n for n in map(self.node, starts) if n >= 0]
        if not nodes:
            return None
        d, before, _ = csgraph.dijkstra(self.g, directed=False, indices=sorted(set(nodes)), min_only=True, return_predecessors=True)
        return d.reshape(len(self.levels), *self.shape), before

    def route(self, starts, goals):
        """The shortest way from one of `starts` to one of `goals`, each (door, along the wall, way out, cost): (number of the start, of the goal, points of its floor), or None."""
        from_ = [(self.node(p + n * STUB), k) for k, (p, _, n, _) in enumerate(starts)]
        to = [(self.node(p + n * STUB), k) for k, (p, _, n, _) in enumerate(goals)]
        from_, to = [q for q in from_ if q[0] >= 0], [q for q in to if q[0] >= 0]
        if not from_ or not to:
            return None
        n = self.g.shape[0]
        # One more point that all starts hang on, by their costs.
        a = sparse.coo_matrix((np.array([starts[k][3] + .01 for _, k in from_], np.float32), (np.full(len(from_), n), [i for i, _ in from_])), shape=(n + 1, n + 1))
        g = self.g.copy()
        g.resize((n + 1, n + 1))
        d, before = csgraph.dijkstra(g + a.tocsr(), directed=False, indices=n, return_predecessors=True)
        cost, i, goal = min((d[i] + goals[k][3], i, k) for i, k in to)
        if not math.isfinite(cost):
            return None
        chain = [i]
        while before[chain[-1]] != n:
            chain.append(before[chain[-1]])
        start = min((starts[k][3], k) for i, k in from_ if i == chain[-1])[1]
        rough = self.path(chain[::-1], starts[start], goals[goal])
        got = self.tidied(starts, goals, start, goal, rough)
        if got or not firm(rough, self.half):
            return got
        # As it is, or sloping by a few centimetres in its first and last metres to a height at which it is known what is free.
        b = self.below
        for way in (rough, [rough[0], *(np.array([p[0], b.height(round((p[1] - b.y0) / RISE)), p[2]]) for p in rough[1:-1]), rough[-1]]):
            if self.clear(way):
                return start, goal, way, float(cost) + 25
        return None

    def tidied(self, starts, goals, start, goal, rough):
        """A corridor as somebody would draw it: straight out of both doors, with few bends, and its stairs in the middle of straight pieces. (Number of the start, of the goal, points of its floor, cost.)"""
        corners = [p for k, p in enumerate(rough[1:-1], 1) if abs(rough[k + 1][1] - p[1]) < .1 and abs(rough[k - 1][1] - p[1]) < .1][1:-1]
        tries = []
        for i, (a, _, na, ca) in enumerate(starts):
            for j, (b, _, nb, cb) in enumerate(goals):
                ways = [([], 0), (corners, 0)] if corners and (i, j) == (start, goal) else [([], 0)]
                if (b - a) @ na < 0:
                    ways += [([], w) for w in AROUND]              # the goal lies behind: a corner to one side first, and back from there
                for via, aside in ways:
                    c = np.array([a, b, na, nb])[:, [0, 2]]
                    out_a, out_b = list(OUT), list(OUT)
                    turn = c[2, 0] * c[3, 1] - c[2, 1] * c[3, 0]
                    pairs = [(u, v) for u in out_a for v in out_b]
                    if abs(turn) > .1 and not via:
                        # Where both straight ways out meet there is a single bend.
                        d = c[1] - c[0]
                        u, v = (d[0] * c[3, 1] - d[1] * c[3, 0]) / turn, (d[0] * c[2, 1] - d[1] * c[2, 0]) / turn
                        if u > 1.5 and v > 1.5:
                            pairs.append((u, v))
                    u, v = np.array(pairs).T
                    m = np.array([p[[0, 2]] for p in via]).reshape(-1, 2)
                    if aside:
                        m = c[0] + u[:, None] * c[2] + aside * np.array([c[2, 1], -c[2, 0]])
                    p = np.stack([np.broadcast_to(c[0], (len(u), 2)), c[0] + u[:, None] * c[2], *([m] if aside else ()), *(np.broadcast_to(q, (len(u), 2)) for q in m if not aside), c[1] + v[:, None] * c[3], np.broadcast_to(c[1], (len(u), 2))], axis=1)
                    d = np.diff(p, axis=1)
                    long = np.hypot(d[..., 0], d[..., 1])
                    w = d / np.maximum(long, .01)[..., None]
                    there = long > .3
                    # A piece without length has the way of the one before it.
                    for k in range(1, w.shape[1]):
                        w[:, k] = np.where(there[:, k, None], w[:, k], w[:, k - 1])
                    angle = np.degrees(np.arccos(np.clip((w[:, 1:] * w[:, :-1]).sum(axis=2), -1, 1)))
                    cost = long.sum(axis=1) + np.where(angle > 4, 1 + (angle / 40) ** 2, 0).sum(axis=1) + np.where(angle > 95, 25, 0).sum(axis=1) + np.where((long < 3) & there, 2.5 * (3 - long), 0).sum(axis=1) + ca + cb
                    # Between two bends both walls need some length.
                    side = np.tan(np.radians(np.minimum(np.pad(angle, ((0, 0), (1, 1))), 130)) / 2) * self.half
                    fits = ~there | (long > side[:, :-1] + side[:, 1:] + .4)
                    tries += [(cost[k], i, j, p[k]) for k in np.flatnonzero((angle.max(axis=1) < 125) & fits.all(axis=1))]
        tries.sort(key=lambda q: q[0])
        limit = 3 * sum(flat(p, q) for p, q in zip(rough, rough[1:])) + 60
        for cost, i, j, p in tries[:TRIES]:
            if cost > limit:
                break
            path = self.laid(p, starts[i][0][1], goals[j][0][1])
            if path is not None:
                return i, j, path, cost
        return None

    def laid(self, p, ya, yb):
        """A way with the corners p (x, z) from the height ya to yb: with stairs, if it needs them, in whatever piece of it has room. None if something is in the way."""
        p = [q for k, q in enumerate(p) if k == 0 or math.dist(q, p[k - 1]) > .3 or k == len(p) - 1]
        if math.dist(p[-1], p[-2]) < .3:
            p.pop(-2)
        long = [math.dist(a, b) for a, b in zip(p, p[1:])]
        drop, whole = abs(yb - ya), sum(long)
        if drop <= .05 * whole and drop < 1.2 or drop < .02:
            s = np.append(0, np.cumsum(long)) / whole
            path = [np.array([q[0], ya + (yb - ya) * u, q[1]]) for q, u in zip(p, s)]
            return tidy(path) if self.clear(path) else None
        count = math.ceil(drop / FLIGHT)
        run = drop / count / SLOPE
        side = np.maximum(at_bends(np.array(p), self.half) + .1, LANDING)
        room = [max(int((l - side[k] - side[k + 1] + BETWEEN) / (run + BETWEEN)), 0) for k, l in enumerate(long)]
        if sum(room) < count:
            return None
        orders = [sorted(range(len(long)), key=lambda k: -long[k]), list(range(len(long))), list(range(len(long)))[::-1]]
        seen = set()
        for order in orders:
            many, left = [0] * len(long), count
            for k in order:
                many[k] = min(room[k], left)
                left -= many[k]
            for where in (.5, .0, 1.0):
                key = tuple(many), where
                if key in seen:
                    continue
                seen.add(key)
                path, y = [np.array([p[0][0], ya, p[0][1]])], ya
                for k, l in enumerate(long):
                    if many[k]:
                        w = (p[k + 1] - p[k]) / l
                        free = l - many[k] * run - (many[k] - 1) * BETWEEN
                        t = side[k] + (free - side[k] - side[k + 1]) * where
                        for _ in range(many[k]):
                            path.append(np.array([*(p[k] + w * t), y])[[0, 2, 1]])
                            t, y = t + run, y + (yb - ya) / count
                            path.append(np.array([*(p[k] + w * t), y])[[0, 2, 1]])
                            t += BETWEEN
                    path.append(np.array([*p[k + 1], y])[[0, 2, 1]])
                if self.clear(path):
                    return tidy(path)
        return None

    def clear(self, path):
        """Whether nothing is in the way of a corridor. Its first and last metres belong to the walls that it is let into."""
        b = self.below
        q = []
        for a, c in zip(path, path[1:]):
            n = max(int(flat(a, c) / .4), 1)
            q.append(a + (c - a) * (np.arange(n) / n)[:, None])
        q = np.concatenate([*q, path[-1][None]])
        q = q[(np.hypot(*(q - path[0])[:, [0, 2]].T) > STUB - .2) & (np.hypot(*(q - path[-1])[:, [0, 2]].T) > STUB - .2)]
        x, z = np.round((q[:, 0] - b.lo[0]) / CELL).astype(int), np.round((q[:, 2] - b.lo[1]) / CELL).astype(int)
        if len(q) and (x.min() < 0 or z.min() < 0 or x.max() >= b.nx or z.max() >= b.nz):
            return False
        y = (q[:, 1] - b.y0) / RISE
        for level in (np.floor(y + .1).astype(int), np.ceil(y - .1).astype(int)):
            for l in np.unique(level):
                on = level == l
                if (b.free(int(l), self.half)[z[on], x[on]] < self.half + WALL).any():
                    return False
        return True

    def place(self, i):
        n, i = divmod(int(i), self.shape[0] * self.shape[1])
        j, i = divmod(i, self.shape[1])
        return n, np.array([self.below.lo[0] + i * NODE * CELL, self.below.height(self.levels[n]), self.below.lo[1] + j * NODE * CELL])

    def sees(self, level, a, b):
        """Whether a corridor leads straight from a to b."""
        t = np.linspace(0, 1, int(flat(a, b) / .25) + 2)
        x = np.round((a[0] + (b[0] - a[0]) * t - self.below.lo[0]) / CELL).astype(int)
        z = np.round((a[2] + (b[2] - a[2]) * t - self.below.lo[1]) / CELL).astype(int)
        return bool(self.open[level][z, x].all())

    def path(self, chain, start, goal):
        floors = [[]]                                        # what lies on one level each, between two flights
        for i in chain:
            n, p = self.place(i)
            if floors[-1] and floors[-1][0][0] != n:
                floors.append([])
            floors[-1].append((n, p))
        level = [self.levels[f[0][0]] for f in floors]
        floors = [[p for _, p in f] for f in floors]
        # The doors, and the first metres straight out of them.
        floors[0][0], floors[-1][-1] = start[0] + start[2] * STUB, goal[0] + goal[2] * STUB
        if len(chain) == 1:
            floors = [[start[0] + start[2] * STUB, goal[0] + goal[2] * STUB]]
        floors = [self.taut(l, f) for l, f in zip(level, floors)]
        ya, yb = start[0][1], goal[0][1]
        floors[0].insert(0, start[0])
        floors[-1].append(goal[0])
        if len(floors) == 1:
            f = floors[0]
            s = np.append(0, np.cumsum([flat(a, b) for a, b in zip(f, f[1:])]))
            return tidy([np.array([p[0], ya + (yb - ya) * u / s[-1], p[2]]) for p, u in zip(f, s)])
        out = []
        for k, f in enumerate(floors):
            y = ya if k == 0 else yb if k == len(floors) - 1 else self.below.height(level[k])
            f = [np.array([p[0], y, p[2]]) for p in f]
            if out:
                a, b = out[-1], f[0]
                long, run = flat(a, b), abs(b[1] - a[1]) / SLOPE
                w = unit(b - a)
                out += [a + w * (long - run) / 2, np.array([0, y, 0]) + (a + w * (long + run) / 2) * [1, 0, 1]]
            out += f
        return tidy(out)

    def taut(self, level, f):
        """The same way with as few bends as possible."""
        out, i = [f[0]], 0
        while i < len(f) - 1:
            j = len(f) - 1
            while j > i + 1 and not self.sees(level, f[i], f[j]):
                j -= 1
            out.append(f[j])
            i = j
        return out


def askew(way):
    """Whether a flight of stairs doesn't lead straight through the walls at its ends."""
    d = unit(way.path[-1] - way.path[0])
    return max(abs(d @ way.first), abs(d @ way.last)) > math.sin(math.radians(22))


def at_bends(p, half):
    """How far from each point of a way (x, z) its walls meet on the inner side of the bend there (m)."""
    d = np.diff(p, axis=0)
    turn = np.arctan2(*(d[1:, 0] * d[:-1, 1] - d[1:, 1] * d[:-1, 0], (d[1:] * d[:-1]).sum(axis=1)))
    return half * np.tan(np.minimum(np.abs(np.pad(turn, 1)), 2.3) / 2)


def cramped(way):
    """Whether a piece of a way is shorter than the bends at its ends need: then the walls on the inner side cross each other, and the vault has a hole there."""
    side = at_bends(way.path[:, [0, 2]], way.half)
    return bool((np.hypot(*np.diff(way.path[:, [0, 2]], axis=0).T) < side[:-1] + side[1:] - .01).any())


def firm(path, half):
    """Whether each piece of a way is long enough for the bends at both of its ends."""
    d = np.diff([p[[0, 2]] for p in path], axis=0)
    long = np.hypot(*d.T)
    turn = np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(axis=1) / np.maximum(long[1:] * long[:-1], 1e-9), -1, 1)))
    side = np.tan(np.radians(np.minimum(np.pad(turn, 1), 130)) / 2) * half
    return bool((turn < 125).all() and (long > side[:-1] + side[1:] + .1).all())


def folded(path):
    """Whether a way goes back over itself, or stairs in it are steeper than they may be: that is what is left of a flight that was too long for its place."""
    d = np.diff(np.asarray(path, float), axis=0)
    long = np.hypot(d[:, 0], d[:, 2])
    d, long = d[long > .01], long[long > .01]
    back = (d[1:, 0] * d[:-1, 0] + d[1:, 2] * d[:-1, 2]) / (long[1:] * long[:-1]) < math.cos(math.radians(130))
    return bool(back.any() or (np.abs(d[:, 1]) > long * (SLOPE + .02)).any())


def tidy(path):
    """Without points that lie on top of each other, and without those in the middle of a straight piece."""
    out = [path[0]]
    for p in path[1:]:
        if flat(out[-1], p) > .05:
            out.append(p)
    out[-1] = path[-1]
    k = 1
    while k < len(out) - 1:
        a, b, c = out[k - 1:k + 2]
        same = abs((b[1] - a[1]) / flat(a, b) - (c[1] - b[1]) / flat(b, c)) < .002
        if same and unit(b - a) @ unit(c - b) > math.cos(math.radians(1.5)):
            out.pop(k)
        else:
            k += 1
    return out


def beside(q, p):
    """How far the places p (x, z) lie outside a floor with the corners q (negative inside), and how high that is there: it rises evenly from its first two corners... to the others."""
    c = q[:, [0, 2]]
    turn = (c[1, 0] - c[0, 0]) * (c[2, 1] - c[1, 1]) - (c[1, 1] - c[0, 1]) * (c[2, 0] - c[1, 0])
    off = np.full(len(p), -1e9)
    for a, b in zip(c, np.roll(c, -1, axis=0)):
        d = b - a
        long = math.hypot(*d)
        if long > 1e-6:
            off = np.maximum(off, ((p[:, 0] - a[0]) * d[1] - (p[:, 1] - a[1]) * d[0]) / long * (1 if turn > 0 else -1))
    # The corners 0 and 3 lie at one height, and 1 and 2 at another.
    a, b = (c[0] + c[3]) / 2, (c[1] + c[2]) / 2
    f = np.clip((p - a) @ (b - a) / max((b - a) @ (b - a), 1e-9), 0, 1)
    return off, q[0, 1] + (q[1, 1] - q[0, 1]) * f


# --- The plan of a station -----------------------------------------------------------------------------------------------------------------------------------------------

class Planner:
    """Plans the stations of a place one after the other. others: finished plans near it."""

    def __init__(self, city, log=lambda *_: None):
        self.city, self.log = city, log

    def below(self, stop, doors, others, more=()):
        """more: places that must lie in it as well."""
        ends = [stop.at(x, 0, 0) for x in (-stop.long - 22, stop.long + 22)] + [d.foot() for d in doors] + list(more)
        c = np.array(ends)[:, [0, 2]]
        b = Below(self.city, c.min(axis=0) - ROUND_ABOUT, c.max(axis=0) + ROUND_ABOUT, stop.y, doors)
        for p in others:
            b.add(p)
        return b

    def plan(self, stop, doors, others, most=MOST):
        """doors: the stairs that may lead there. Returns the plan, or None and why there is none."""
        b = self.below(stop, doors, others)
        good, why = [], []
        for on in ON:
            for way in (1, -1):
                p, wrong = self.over_the_tunnel(stop, way, b, others, stop.over(way, on))
                why.append(wrong)
                if p:
                    p.extra = on
                    self.attempt(p, good, b, doors, others, most)
            if good and good[0][0] < ENOUGH:
                break
        if good and good[0][0] < ENOUGH:
            return good[0][2]
        found = []
        for way in (1, -1):
            p, wrong = self.over_the_tunnel(stop, way, b, others, stop.forks(way))
            why.append(wrong)
            if p:
                found += [(cost, way, p, *rest) for cost, *rest in self.halls(p, b, doors)]
        found.sort(key=lambda q: q[0])
        some = []
        for q in found:
            # Not a dozen that are almost the same.
            if all(flat(q[3].middle, r[3].middle) > 7 or q[1] != r[1] or abs(q[3].middle[1] - r[3].middle[1]) > .5 or flat(q[3].middle, r[3].middle) > 2 and abs(q[3].ahead @ r[3].ahead) < .94 for r in some):
                some.append(q)
        for cost, way, p, room in some[:ATTEMPTS]:
            if good and cost > good[0][0] + 15 or len(good) >= GOOD:
                break
            one = Plan(stop)
            one.way, one.rooms, one.ways = way, {**p.rooms, "hall": room}, list(p.ways)
            self.attempt(one, good, b, doors, others, most)
        for on in BELOW if not good else ():
            for way in (1, -1):
                p, wrong = self.over_the_tunnel(stop, way, b, others, stop.over(way, on), True)
                why.append(wrong)
                if p:
                    self.attempt(p, good, b, doors, others, most)
        return good[0][2] if good else "; ".join(dict.fromkeys(q for q in why if q)) or "no way in"

    def over_the_tunnel(self, stop, way, b, others, rooms, low=False):
        """A plan with the first of `rooms` that fits and the stairs from it to the platforms, or None and what is wrong with the first."""
        why = ""
        for room in rooms:
            p = Plan(stop)
            p.way = way
            c, _, _ = b.under(room.corners(), .1)
            room.high = round(float(min(HIGH, b.street.ravel()[c].min() - COVER - room.middle[1])), 2)
            p.rooms[room.title] = room
            if room.high < LOWEST:
                why = why or "%+d: no room for the %s below the street (%.2f m)" % (way, room.title, room.high)
                continue
            p.ways = [stop.down(room, way, side, low) for side in (1.0, -1.0)]
            wrong = ["the stairs to the platform are askew"] if any(askew(w) for w in p.ways) else faults(p, b, others)
            if not wrong:
                return p, ""
            why = why or "%+d: %s" % (way, wrong[0])
        return None, why

    def attempt(self, p, good, b, doors, others, most):
        p.below = b
        why = self.corridors(p, b, doors, others, most)
        if not why:
            good.append((p.cost, len(good), p))
            good.sort(key=lambda q: q[:2])
        else:
            room = p.rooms["hall"]
            self.log("    hall at %.0f, %.0f%s: %s" % (room.middle[0], room.middle[2], "" if "fork" in p.rooms else " over the tunnel", why))

    def halls(self, p, b, doors):
        """Where a hall may lie, the best places first: (cost, Room, stairs)."""
        fork, out = p.rooms["fork"], []
        # As low as the stairs in the street lead, or the fork.
        floors = []
        for y in sorted({round(d.floor, 2) for d in doors}):
            if not floors or y - floors[-1] > .6:
                floors.append(y)
        axis = fork.ahead
        base = b.occ
        b.occ = base.copy()
        b.add(p)
        ways_free = b.occ
        b.occ = b.occ.copy()
        for d in doors:
            b.add(d)
        halls_free = b.occ
        for floor in floors[:3]:
            b.occ = ways_free
            b.changed()
            g = b.graph(b.levels(floor, fork.middle[1], *(d.floor for d in doors)), HALF)
            level = g.levels.index(b.level(floor))
            down = g.far([fork.door(w, z)[0] + fork.door(w, z)[2] * STUB for w, z in FORKS])
            if down is None:
                continue
            up = [(d, g.far([d.foot() + d.down * (STUB + 1.5)]) or g.far([d.foot() + d.down * STUB])) for d in doors]
            up = [(d, q[0][level]) for d, q in up if q is not None]
            if not up:
                continue
            down = down[0][level]
            b.occ = halls_free
            ways = [axis] + [d.down for d, _ in up]
            seen = []
            for a in ways:
                angle = math.atan2(a[2], a[0]) % (math.pi / 2)
                if any(abs((angle - q + math.pi / 4) % (math.pi / 2) - math.pi / 4) < .06 for q in seen):
                    continue
                seen.append(angle)
                for quarter in range(4):
                    ahead = np.array([math.cos(angle + quarter * math.pi / 2), 0, math.sin(angle + quarter * math.pi / 2)])
                    left = np.array([ahead[2], 0, -ahead[0]]) * p.way
                    for size, half in enumerate(HALLS):
                        room = Room("hall", (0, floor, 0), ahead, left, half)
                        ok = b.hall(floor, half, ahead)
                        if not ok.any():
                            continue
                        near = np.min([before(down, room.door(w, z)) + c for w, z, c in leaving(room)], axis=0)
                        each = np.array([np.min([before(u, room.door(w, z)) + c for w, z, c in entering(room)], axis=0) for _, u in up])
                        each.sort(axis=0)
                        cost = near + each[0] + np.minimum(each[1:MOST], FAR_OFF).sum(axis=0) * .4 + size * 4
                        cost[~ok] = np.inf
                        for _ in range(3):
                            j, i = np.unravel_index(np.argmin(cost), cost.shape)
                            if not math.isfinite(cost[j, i]):
                                break
                            at = np.array([b.lo[0] + i * NODE * CELL, floor, b.lo[1] + j * NODE * CELL])
                            r = Room("hall", at, ahead, left, half)
                            c, _, _ = b.under(r.corners(), .3)
                            r.high = round(float(np.clip(b.street.ravel()[c].min() - floor - COVER, LOWEST, HIGH)), 2)
                            out.append((cost[j, i], r))
                            cost[max(j - 6, 0):j + 7, max(i - 6, 0):i + 7] = np.inf
        b.occ = base
        b.changed()
        return out

    def corridors(self, p, b, doors, others, most):
        """Joins the rooms of a plan. Returns what went wrong."""
        hall, fork = p.rooms["hall"], p.rooms.get("fork")
        base = b.occ.copy()
        try:
            b.add(p)
            p.cost = p.extra + .02 * (room_of(HALLS[0]) - room_of(hall.half)) + 1.5 * max(np.median([d.floor for d in doors]) - hall.middle[1] - 1, 0)
            if fork:
                for d in doors:
                    b.add(d)
                for half in (HALF, NARROW):
                    got = self.join(b, leaving(hall), hall, [(w, z, 0) for w, z in FORKS], fork, half)
                    if got:
                        break
                if not got:
                    return "no way from the hall to the platforms"
                p.ways.insert(0, got[0])
                p.cost += got[1]
                wrong = faults(p, b, [*others, *doors])
                if wrong:
                    return wrong[0]
            opened, tried = [], []
            for d in sorted(doors, key=lambda d: flat(d.foot(), hall.middle))[:most + 3]:
                if len(opened) == most:
                    break
                there = [w for w in p.ways if w.ends[1][0] == "hall"]
                slots = entering(hall, there)
                if not slots:
                    break
                shut = [e for e in doors if e is not d and e not in opened]
                b.occ = base.copy()
                b.add(p)
                for e in shut:
                    b.add(e)
                got = None
                for half in (min(HALF, d.gate + .3), NARROW):
                    g = b.graph(b.levels(d.floor, hall.middle[1]), half)
                    got = g.route([(d.foot(), np.array([d.down[2], 0, -d.down[0]]), d.down, 0)], [hall.door(w, z) + (c,) for w, z, c in slots])
                    if got:
                        break
                if not got:
                    tried.append("stairs %d: no way to the hall" % d.number)
                    continue
                if got[3] > (FAR_OFF if opened else TOO_FAR):
                    tried.append("stairs %d: too far away" % d.number)
                    continue
                wall, along, _ = slots[got[1]]
                w = Way((("street", d.number), ("hall", wall, along)), half, got[2], (d.down[2], 0, -d.down[0]), hall.door(wall, along)[1])
                p.ways.insert(len(opened), w)
                wrong = faults(p, b, [*others, *shut])
                if wrong:
                    p.ways.remove(w)
                    tried.append("stairs %d: %s" % (d.number, wrong[0]))
                    continue
                p.cost += got[3] if not opened else min(got[3], 60) * .4 - 40          # the more stairs are open, the better
                opened.append(d)
                p.doors[d.number] = d
            p.notes = tried
            return "" if opened else "no way from the street to the hall (%s)" % "; ".join(tried)
        finally:
            b.occ = base
            b.changed()

    def connect(self, p, q, doors, others):
        """The corridor from a station to that of another line, inside the gates of both. Returns it, or why there is none."""
        b = self.below(p.stop, [*p.doors.values(), *q.doors.values()], [p, q, *others], [r.middle for one in (p, q) for r in one.rooms.values()])
        for d in doors:
            b.add(d)
        starts, goals = behind_gates(p), behind_gates(q)
        why = "no way between them"
        # The cheapest pair of doors first. If that way can't be drawn, each pair by itself.
        graphs = {half: b.graph(b.levels(*(r.middle[1] for r, *_ in starts + goals)), half) for half in (HALF, NARROW, TIGHT)}
        for which in [(starts, goals)] + [([s], [g]) for s in starts for g in goals]:
            for half, graph in graphs.items():
                got = graph.route(*([r.door(w, z) + (c,) for r, w, z, c in those] for those in which))
                if got:
                    (a, w, z, _), (c, u, v, _) = which[0][got[0]], which[1][got[1]]
                    one = Way(((a.title, w, z), (c, u, v, q.stop.line, c.title, list(q.rooms).index(c.title))), half, got[2], a.door(w, z)[1], c.door(u, v)[1])
                    p.ways.append(one)
                    wrong = faults(p, b, [q, *others, *(d for d in doors if d.number not in p.doors)])
                    if not wrong:
                        return one
                    p.ways.remove(one)
                    why = wrong[0]
        return why

    def through(self, stop, q, doors, others):
        """A plan for a station that no stairs in the street are left for: a room over the tunnel with the stairs to the platforms, and a corridor to the hall of the plan q, the same station on another line. One comes from the street through that."""
        good, why = [], []
        b = self.below(stop, [], [q, *others], [r.middle for r in q.rooms.values()])
        for on in ON:
            for way in (1, -1):
                p, wrong = self.over_the_tunnel(stop, way, b, [q, *others], stop.forks(way, on))
                if p:
                    wrong = self.connect(p, q, doors, others)
                    if isinstance(wrong, Way):
                        good.append((sum(flat(a, b) for a, b in zip(wrong.path, wrong.path[1:])), len(good), p))
                        continue
                    wrong = "%+d: %s" % (way, wrong)
                why.append(wrong)
        return min(good)[2] if good else "; ".join(dict.fromkeys(why))

    def join(self, b, from_, one, to, other, half):
        g = b.graph(b.levels(one.middle[1], other.middle[1]), half)
        got = g.route([one.door(w, z) + (c,) for w, z, c in from_], [other.door(w, z) + (c,) for w, z, c in to])
        if not got:
            return None
        a, z, path, cost = got
        return Way(((one.title, *from_[a][:2]), (other.title, *to[z][:2])), half, path, one.door(*from_[a][:2])[1], other.door(*to[z][:2])[1]), cost


def room_of(half):
    return 4 * half[0] * half[1]


class Only:
    """A plan of one corridor."""

    def __init__(self, way):
        self.way = way

    def shapes(self):
        p = Plan(None)
        p.ways = [self.way]
        return p.shapes()


FORKS = ((FAR, 0.0), (LEFT, 0.0), (RIGHT, 0.0), (FAR, 4.2), (FAR, -4.2))


def entering(hall, there=()):
    """Where corridors from the street may come into a hall, on that side of its gates: (wall, place along it, cost). `there`: those that come in already. The ticket office needs a wall as well."""
    x, z = hall.half
    holes = [(w.ends[1][1], w.ends[1][2]) for w in there]
    out = [(FAR, 0.0, 0)] + [(FAR, s * (z - 1.85), 1) for s in (1, -1)] + [(wall, x * .52, 3) for wall in (LEFT, RIGHT)]
    return [q for q in out if all(q[0] != w or abs(q[1] - a) > 2 * HALF + .5 for w, a in holes) and has_office(hall, [*holes, q[:2]])]


def has_office(hall, holes):
    """Whether the ticket office finds a place between these doors: on a side wall, or on the one at the end (UnderStation._draw_gates has the same rule)."""
    x, z = hall.half
    for wall, s in ((LEFT, 1), (RIGHT, -1)):
        if not any(w == wall and a > 0 or w == FAR and s * a + HALF > z - OFFICE for w, a in holes):
            return True
    return all(w != FAR or abs(a) > 2.3 + HALF for w, a in holes)


def leaving(hall):
    """Where the corridor to the platforms may begin."""
    x, z = hall.half
    return [(NEAR, 0.0, 0), (LEFT, -x * .55, 3), (RIGHT, -x * .55, 3), (NEAR, z - 2.1, 1), (NEAR, 2.1 - z, 1)]


def behind_gates(p):
    """Where a corridor to another line may begin or end: (room, wall, place along it, cost)."""
    out = []
    for r in p.rooms.values():
        holes = [(e[1], e[2]) for q in p.ways for e in q.ends if e[0] == r.title]
        for wall, along, cost in leaving(r) if r.title == "hall" else [(*q, 0) for q in FORKS]:
            if all(wall != w or abs(along - a) > 2 * HALF + .5 for w, a in holes) and (r.title != "hall" or has_office(r, [*holes, (wall, along)])):
                out.append((r, wall, along, cost))
    return out


OFFICE = 2.35                               # A door in the wall at the end may be no closer to the wall with the ticket office (m).


def shifted(a, by):
    """The values of a, seen from every point of the graph, `by` (x, z) metres further on."""
    dz, dx = int(round(by[2] / CELL / NODE)), int(round(by[0] / CELL / NODE))
    out = np.full(a.shape, np.inf)
    nz, nx = a.shape
    za, zb, xa, xb = max(-dz, 0), nz - max(dz, 0), max(-dx, 0), nx - max(dx, 0)
    if zb > za and xb > xa:
        out[za:zb, xa:xb] = a[za + dz:zb + dz, xa + dx:xb + dx]
    return out


def before(a, door):
    """How far it is from a door of a hall, for every place that this may lie at. It costs something to turn round right before the door."""
    at, _, out = door
    here, on = shifted(a, at + out * STUB), shifted(a, at + out * (STUB + 3))
    with np.errstate(invalid="ignore"):
        return here + np.clip(np.where(np.isfinite(on), on - here, 3) + 3, 0, 6) * 1.5


# --- What is wrong with it -----------------------------------------------------------------------------------------------------------------------------------------------

def faults(plan, b, others=()):
    """Where the finished shapes of a plan touch something: the street, what the map has below it, a tunnel, or each other. It asks the shapes, not the grid that they were found with."""
    out = []
    shapes = plan.shapes()
    names = {id(r): "the " + r.title for r in plan.rooms.values()}
    names.update({id(w): "the way from %s to %s" % (w.ends[0][0], w.ends[1][0]) for w in plan.ways})
    foreign = [s for o in others for s in o.shapes()]
    out += ["%s has no room for its stairs" % names[id(w)] for w in plan.ways if folded(w.path)]
    out += ["%s has a landing too short for its bend" % names[id(w)] for w in plan.ways if cramped(w)]
    for q, high, side, whose in shapes:
        name = names[id(whose)]
        lo, hi = q.min(axis=0), q.max(axis=0)
        # The street.
        c, y, _ = b.under(q, .05)
        at_door = np.zeros(len(c), bool)
        if isinstance(whose, Way) and whose.ends[0][0] == "street":
            z, x = np.divmod(c, b.nx)
            at_door = np.hypot(b.lo[0] + x * CELL - whose.path[0][0], b.lo[1] + z * CELL - whose.path[0][2]) < whose.half + .5
        room = b.street.ravel()[c] - y - high
        if len(c) and (room[~at_door] < .15).any():
            out.append("%s comes within %.2f m of the street" % (name, room[~at_door].min()))
        # What is solid.
        p = b.solid[(b.solid[:, 0] > lo[0] - .1) & (b.solid[:, 0] < hi[0] + .1) & (b.solid[:, 2] > lo[2] - .1) & (b.solid[:, 2] < hi[2] + .1) & (b.solid[:, 1] > lo[1] - .1) & (b.solid[:, 1] < hi[1] + high + .1)]
        for d in plan.doors.values():
            p = p[~d.lifts(p)]
        if len(p):
            off, y = beside(q, p[:, [0, 2]])
            top = np.where(off > -.4, side, high)
            bad = (off < .02) & (p[:, 1] > y - .02) & (p[:, 1] < y + top + .02)
            if isinstance(whose, Way) and whose.ends[0][0] == "street":
                bad &= np.hypot(*(p[:, [0, 2]] - whose.path[0][[0, 2]]).T) > whose.half + .6
            if bad.any():
                k = np.flatnonzero(bad)[np.argmax((y + top - p[:, 1])[bad])]
                out.append("%s runs into something at %.1f, %.1f, %.1f (%.2f m below its ceiling)" % (name, *p[k], (y + top - p[:, 1])[k]))
        # The tunnels and the platforms.
        for t, half, station, line in b.tubes:
            near = (t[:, 0] > lo[0] - 9) & (t[:, 0] < hi[0] + 9) & (t[:, 2] > lo[2] - 9) & (t[:, 2] < hi[2] + 9)
            if not near.any():
                continue
            t, half, station = t[near], half[near], station[near]
            g = grid(q, .5)
            d, k = cKDTree(t[:, [0, 2]]).query(g[:, [0, 2]])
            on = np.ones(len(d), bool)
            if isinstance(whose, Way) and whose.ends[1][0] == "platform":
                on &= np.hypot(*(g[:, [0, 2]] - whose.path[-1][[0, 2]]).T) > whose.half + (.8 if len(whose.ends[1]) < 3 else 1.6)
            low, up = g[:, 1] - t[k, 1], g[:, 1] + high - t[k, 1]
            bad = on & (low < crown(d, station[k])) & (up > -.6)
            if bad.any():
                n = np.flatnonzero(bad)[0]
                out.append("%s runs into line %s at %.0f, %.0f" % (name, line, g[n, 0], g[n, 2]))
        # The others.
        mine = [s for s in shapes if s[3] is not whose and not joined(plan, whose, s[3])]
        for q2, high2, _, whose2 in mine + foreign:
            if (q2.min(axis=0)[[0, 2]] > hi[[0, 2]] + .3).any() or (q2.max(axis=0)[[0, 2]] < lo[[0, 2]] - .3).any():
                continue
            if linked(whose, whose2):
                continue
            g = grid(q2, .4)
            off, y = beside(q, g[:, [0, 2]])
            bad = (off < .15) & (g[:, 1] < y + high + .25) & (g[:, 1] + high2 > y - .25)
            if bad.any():
                n = np.flatnonzero(bad)[0]
                out.append("%s runs into %s at %.0f, %.0f" % (name, names.get(id(whose2), "stairs that stay shut" if isinstance(whose2, Door) else "another station's %s" % (whose2.title if isinstance(whose2, Room) else "corridor")), g[n, 0], g[n, 2]))
    return out


def joined(plan, a, b):
    """Whether two pieces of a plan belong together: a room and a way that leads into it, or two pieces of the same way."""
    if a is b:
        return True
    if isinstance(a, Room) and isinstance(b, Way):
        a, b = b, a
    return isinstance(a, Way) and isinstance(b, Room) and b.title in (a.ends[0][0], a.ends[1][0]) and plan.rooms.get(b.title) is b


def linked(a, b):
    """The same for a way into a room of another station."""
    if isinstance(a, Room):
        a, b = b, a
    return isinstance(a, Way) and isinstance(b, Room) and any(q[0] is b for q in a.ends)


def grid(q, step):
    """Points all over a floor with the corners q."""
    n = max(int(math.ceil(max(math.dist(q[0], q[1]), math.dist(q[3], q[2])) / step)), 1)
    m = max(int(math.ceil(max(math.dist(q[0], q[3]), math.dist(q[1], q[2])) / step)), 1)
    u, v = (a.ravel()[:, None] for a in np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, m + 1)))
    return (q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v


# --- Stairs, stations, and those planned by hand -------------------------------------------------------------------------------------------------------------------------

def plain(name):
    """The name of a station as both lists would write it."""
    name = re.sub(r"\(.*?\)", "", name)
    name = "".join(c for c in unicodedata.normalize("NFD", name.lower()) if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", name).split())


SAME = {"gare d orleans austerlitz": "gare d austerlitz", "pierre curie": "pierre et marie curie", "europe simone veil": "europe", "maisons alfort ecole veterinaire": "ecole veterinaire de maisons alfort", "belleville commune de paris 1871": "belleville", "bir hakeim": "bir hakeim", "daumesnil felix eboue": "daumesnil", "franklin delano roosevelt": "franklin d roosevelt", "goncourt hopital saint louis": "goncourt",
        "palais royal": "palais royal musee du louvre", "pereire": "pereire levallois", "porte d orleans": "porte d orleans", "saint maur": "rue saint maur", "boulets montreuil": "rue des boulets", "chambre des deputes": "assemblee nationale", "trinite": "trinite d estienne d orves", "rue montmartre": "grands boulevards", "chaussee d antin": "chaussee d antin la fayette", "saint paul": "saint paul", "louvre": "louvre rivoli", "saint mande tourelle": "saint mande"}


def all_doors(folder, more=(), near=lambda x, z: True):
    """The stairs in the sidewalks, as the finished map has them. more: the works of those that the game itself puts there (rails.added). near: whether one at this place is wanted."""
    import metro_entrances as ME
    out, hits = [], {}
    for w in more:
        if not near(w.e.o[0] - 652000, 6861800 - w.e.o[1]):
            continue
        out.append(Door(len(out), w.e.station, w.e.o[0] - 652000, 6861800 - w.e.o[1], w.e.d[0], -w.e.d[1], w.floor - 28, w.ceiling - 28, w.e.inner, w.end, w.gate))
    for e in ME.everyone():
        x, z = e.o[0] - 652000, 6861800 - e.o[1]
        if not near(x, z):
            continue
        down, right = np.array([e.d[0], -e.d[1]]), np.array([e.r[0], -e.r[1]])
        faces = []
        for key in {(math.floor((x + a) / 200), math.floor((z + b) / 200)) for a in (-13, 13) for b in (-13, 13)}:
            if key not in hits:
                path = os.path.join(folder, "chunk_%d_%d.bin" % key)
                hits[key] = np.zeros((0, 3, 3))
                if os.path.exists(path):
                    hits[key] = packed.read(path)["hit"].reshape(-1, 3, 3).astype(float) + [key[0] * 200, 0, key[1] * 200]
            faces.append(hits[key])
        p = np.concatenate(faces).reshape(-1, 3)
        u, v = (p[:, [0, 2]] - [x, z]) @ down, (p[:, [0, 2]] - [x, z]) @ right
        on = (u > e.long) & (u < e.long + ME.CORRIDOR + .1) & (np.abs(v) < e.inner + .02)           # no further: another stairway may begin right behind it
        p, u, v = p[on], u[on], v[on]
        if not len(p):
            print("  WARNING: no corridor below the stairs of %s at %.0f, %.0f" % (e.station, x, z))
            continue
        end, half = u.max(), np.abs(v).max()
        wall = p[u > end - .01, 1]
        out.append(Door(len(out), e.station, x, z, *down, wall.min(), wall.max(), half, end, min(half - .12, 1.35)))
    return out


def stops_of(net):
    """The stations of the network that lie below the ground, each with some of its line on both sides."""
    out = []
    xy = net.xy - [652000, 6861800]
    p = np.column_stack([xy[:, 0], net.z - 28, -xy[:, 1]])
    for t in net.stations:
        if net.street[t.at] - net.z[t.at] < 3:               # in the open air
            continue
        at, s = list(t.piece.at), t.s
        for end in (0, -1):
            room = t.s if end == 0 else t.piece.s[-1] - t.s
            if room < 120 and not t.piece.loops[end]:
                # The line goes on behind a fork: along whichever piece leads straight on.
                here = np.array([p[at[end]] - p[at[1 if end == 0 else -2]]])[0]
                next_ = [q.at if q.at[0] == at[end] else q.at[::-1] for q in net.pieces if q is not t.piece and at[end] in (q.at[0], q.at[-1])]
                more = list(max(next_, key=lambda a: unit(p[a[1]] - p[a[0]]) @ unit(here))[1:40])
                if end == 0:
                    s += float(np.hypot(*np.diff(p[[at[0], *more]][:, [0, 2]], axis=0).T).sum())
                    at = more[::-1] + at
                else:
                    at += more
        out.append(Stop(t.line, t.name, p[at], s, t.only))
    return out


def known(name):
    return SAME.get(plain(name), plain(name))


FIRST = {"gare de l est": "5", "stalingrad": "5", "opera": "3", "reaumur sebastopol": "3", "michel ange auteuil": "9", "michel ange molitor": "9", "invalides": "8"}      # Where stairs are scarce, this line gets them all, because it runs first. The others share its hall some day.


def hubs(stops, doors):
    """The stations that share a name, each with the stairs in the street that belong to them: lists of (stop, its stairs, the nearest ones first). Where a place has more than one line, nobody gets a second pair of stairs before
    all have one, and those for whom there is none share the hall of another."""
    at, those = {}, {}
    for s in stops:
        at.setdefault(known(s.name), []).append(s)
    for d in doors:
        those.setdefault(known(d.name), []).append(d)
    out = []
    for name, here in at.items():
        far = lambda s, d: min(flat(d.foot(), s.at(x, 0, 0)) for x in (-s.long - 8, s.long + 8))
        left = [d for d in those.get(name, ()) if min(far(s, d) for s in here) < REACH]
        got = {id(s): [] for s in here}
        for _ in range(MANY):
            for s in [s for s in here if s.line == FIRST.get(name)] or sorted(here, key=lambda s: min((far(s, d) for d in left), default=0), reverse=len(left) < len(here)):
                near = sorted((far(s, d), k) for k, d in enumerate(left))
                if near and near[0][0] < REACH:
                    got[id(s)].append(left.pop(near[0][1]))
        out.append([(s, got[id(s)]) for s in here])
    return out


def picture(plans, path, wide=460):
    """Each plan from above, with what is solid 1.5 m below the street, the tunnels, and the stairs in the street."""
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype("Arial Bold.ttf", 13)
    except OSError:
        font = ImageFont.load_default(13)
    sheets = []
    for p in plans:
        b, k = p.below, 4
        im = np.full((b.nz, b.nx, 3), 240, np.uint8)
        low = b.solid[:, 1] < 1e9
        x, y, z = b.solid[low].T
        i, j = np.round((x - b.lo[0]) / CELL).astype(int), np.round((z - b.lo[1]) / CELL).astype(int)
        deep = b.street[j, i] - y
        for a, c, tint in ((.8, 3.2, (205, 200, 190)), (3.2, 99, (150, 140, 130))):
            on = (deep > a) & (deep < c)
            im[j[on], i[on]] = tint
        im = Image.fromarray(im).resize((b.nx * k, b.nz * k), Image.NEAREST)
        d = ImageDraw.Draw(im, "RGBA")
        at = lambda q: tuple(((np.asarray(q)[[0, 2]] - b.lo) / CELL * k).tolist())
        for t, half, _, line in b.tubes:
            for a, c, h in zip(t, t[1:], half):
                if math.dist(a, c) < 3:
                    d.line([at(a), at(c)], fill=(90, 120, 200, 90), width=int(2 * (h - .3) / CELL * k))
        shapes = p.shapes()
        for q, _, _, whose in shapes:
            steep = abs(q[0, 1] - q[1, 1]) > .1 * flat(q[0], q[1])
            d.polygon([at(c) for c in q], fill=(230, 90, 40, 210) if steep else (250, 170, 40, 200) if isinstance(whose, Way) else (60, 160, 90, 200), outline=(40, 30, 20, 255))
        for e in p.near:
            f, w = e.foot(), np.array([e.down[2], 0, -e.down[0]]) * e.half
            d.polygon([at(e.top - w), at(e.top + w), at(f + w), at(f - w)], fill=(200, 30, 30, 230) if any(w.ends[0] == ("street", e.number) for w in p.ways) else (120, 60, 60, 160))
        c = np.concatenate([q for q, *_ in shapes] + [p.stop.at(x, 0, z)[None] for x in (-p.stop.long, p.stop.long) for z in (-8, 8)])
        a, c = np.array(at(c.min(axis=0))) - 30, np.array(at(c.max(axis=0))) + 30
        im = im.crop((*a.astype(int), *c.astype(int)))
        im.thumbnail((wide, wide))
        out = Image.new("RGB", (wide, wide + 18), "white")
        out.paste(im, (0, 18))
        ImageDraw.Draw(out).text((4, 1), "%s %s: %.0f" % (p.stop.line, p.stop.name, p.cost), fill="black", font=font)
        sheets.append(out)
    n = min(len(sheets), 4)
    rows = math.ceil(len(sheets) / n)
    im = Image.new("RGB", (n * (wide + 6), rows * (wide + 24)), "white")
    for m, one in enumerate(sheets):
        im.paste(one, (m % n * (wide + 6), m // n * (wide + 24)))
    im.save(path)


# --- The file ------------------------------------------------------------------------------------------------------------------------------------------------------------

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "station_plans.json")


def saved():
    if not os.path.exists(FILE):
        return []
    with open(FILE, encoding="utf-8") as f:
        return json.load(f)


def save(rows):
    """A line for each station, or git shows nothing one can read."""
    rows = sorted(rows, key=lambda q: (int(re.match(r"\d+", q["line"])[0]), q["line"]))
    with open(FILE, "w", encoding="utf-8", newline="\n") as f:
        f.write("[\n" + ",\n".join(json.dumps(q, ensure_ascii=False) for q in rows) + "\n]\n")


def rows(lines):
    """What rails.bin has about the stations of each line: the numbers of all plans, one after the other, and the names of their rooms. lines: by their names, in the order of the game: the line's points as the game has them, where its
    stations are, what they are called, the stairs in the street that belong to it, in the order of the file, and how far along it each of the points lies (behind a fork they jump)."""
    out, plans = {name: ([], []) for name in lines}, []
    for row in saved():
        if row["line"] in lines:
            points, at, names, doors, s = lines[row["line"]]
            i = next(i for i, name in enumerate(names) if known(name) == known(row["name"]))
            plans.append(Plan.read(row, Stop(row["line"], row["name"], points, at[i], s=s), doors))
            plans[-1].number = i
    for p in tie(plans):
        numbers, titles = out[p.stop.line]
        numbers += p.row(p.number, {d.number: k for k, d in enumerate(lines[p.stop.line][3])}, list(lines))
        titles += p.rooms
    return out


FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "paris")
work = {}                                   # what each process keeps


def start(net, doors, plans):
    work.update(city=City(FOLDER, net), hubs=hubs(stops_of(net), doors), doors=doors)
    work["plans"] = tie([Plan.read(q, next(s for h in work["hubs"] for s, _ in h if s.line == q["line"] and known(s.name) == known(q["name"])), doors) for q in plans])


def around(stop, plans):
    """Those of the plans that are close enough to be in the way."""
    m = stop.at(0, 0, 0)
    return [p for p in plans if p.stop is not stop and any(flat(r.middle, m) < 260 for r in p.rooms.values())]


def plan_hub(k, wanted, there):
    """Plans the wanted stations (line, name) of a hub one after the other. there: rows of plans that were made meanwhile."""
    out, plans = [], work["plans"] + [Plan.read(q, next(s for h in work["hubs"] for s, _ in h if s.line == q["line"] and s.name == q["name"]), work["doors"]) for q in there]
    taken = {n for p in plans for n in p.doors}
    for stop, doors in work["hubs"][k]:
        if (stop.line, stop.name) not in wanted:
            continue
        said, began = [], time.time()
        doors = [d for d in doors if d.number not in taken]
        p = Planner(work["city"], said.append).plan(stop, doors, around(stop, plans)) if doors else "no stairs in the street"
        if isinstance(p, Plan):
            plans.append(p)
            p.near, p.below.occ, p.below.free_at = doors, None, None
        out.append((stop, p, said, time.time() - began))
    return out


def check(k):
    """What is wrong with a plan of the file."""
    p = work["plans"][k]
    near = [d for d in work["doors"] if min(flat(d.foot(), p.stop.at(x, 0, 0)) for x in (-p.stop.long, p.stop.long)) < REACH]
    b = Planner(work["city"]).below(p.stop, [d for d in near if d.number in p.doors], [], [q for w in p.ways for q in w.path])
    p.near, p.below, p.cost, b.occ, b.free_at = near, b, 0, None, None
    return p, faults(p, b, around(p.stop, work["plans"]) + [d for d in near if d.number not in p.doors])


def connect(k):
    """A corridor between two plans, by their numbers."""
    p, q = (work["plans"][i] for i in k)
    near = [d for d in work["doors"] if any(flat(d.foot(), r.middle) < REACH for one in (p, q) for r in one.rooms.values())]
    p.near, p.cost = near, 0
    got = Planner(work["city"]).connect(p, q, near, [o for o in around(p.stop, work["plans"]) if o is not q])
    if isinstance(got, Way):
        p.below = Planner(work["city"]).below(p.stop, list(p.doors.values()), [], [r.middle for r in q.rooms.values()])
        p.below.occ, p.below.free_at = None, None
        return k, p, p.write()["ways"][-1], sum(flat(a, b) for a, b in zip(got.path, got.path[1:]))
    return k, None, got, 0


def through(k, line, name):
    """A plan without stairs in the street for a station of this line, by the number of the plan that one gets there through."""
    q = work["plans"][k]
    stop = next(s for h in work["hubs"] for s, _ in h if s.line == line and s.name == name)
    near = [d for d in work["doors"] if any(flat(d.foot(), m) < REACH for m in (*(r.middle for r in q.rooms.values()), stop.at(stop.long, 0, 0), stop.at(-stop.long, 0, 0)))]
    p = Planner(work["city"]).through(stop, q, near, [o for o in around(stop, work["plans"]) if o is not q])
    if isinstance(p, Plan):
        p.near, p.cost = near, 0
        p.below = Planner(work["city"]).below(stop, [], [], [r.middle for r in q.rooms.values()])
        p.below.occ, p.below.free_at = None, None
    return stop, p


def served(p):
    """A plan for the file. Where trains go one way only, the other platform is out of use, and no stairs lead there: trains keep to the right."""
    out = p.write()
    if p.stop.only is not None:
        out["ways"] = [w for w in out["ways"] if w[1][:2] != ["platform", 1.0 if p.stop.only == 0 else -1.0]]
    return out


def main(args):
    import network
    import rails
    from walks import Ground
    began, dry, again = time.time(), "--dry" in args, "--again" in args
    value = lambda name: args[args.index(name) + 1] if name in args else ""
    places = [known(q) for q in value("--at").split(",") if q.strip()]
    lines = [q for q in args if q in network.LINES]
    net = network.solved(FOLDER)
    doors = all_doors(FOLDER, rails.added(Ground(FOLDER))[0])
    print("  the network and %d stairs in the street: %.0f s" % (len(doors), time.time() - began))
    plans, drawn, bad = saved(), [], 0
    key = lambda q: (q["line"], known(q["name"]))
    if "--connect" in args:
        from_, to = args[args.index("--connect") + 1:][:2]
        pairs = [(i, j) for i, p in enumerate(plans) for j, q in enumerate(plans) if (p["line"], q["line"]) == (from_, to) and key(p)[1] == key(q)[1] and (not places or key(p)[1] in places)]
        if again:
            for i, _ in pairs:
                plans[i]["ways"] = [w for w in plans[i]["ways"] if w[1][:2] != ["line", to]]
        pairs = [(i, j) for i, j in pairs if not any(w[1][:2] == ["line", other] for k, other in ((i, to), (j, from_)) for w in plans[k]["ways"])]
        with concurrent.futures.ProcessPoolExecutor(3, initializer=start, initargs=(net, doors, plans)) as pool:
            for (i, _), p, got, long in pool.map(connect, pairs):
                if p:
                    drawn.append(p)
                    plans[i]["ways"].append(got)
                print("  %s, from line %s to line %s: %s" % (plans[i]["name"], from_, to, "%.0f m" % long if p else got))
        if not dry:
            save(plans)
    if "--through" in args:
        line, by = args[args.index("--through") + 1:][:2]
        if again and places:
            plans = [q for q in plans if not (q["line"] == line and key(q)[1] in places)]
        have = set(map(key, plans))
        those = [(k, line, s.name) for h in hubs(stops_of(net), doors) for s, _ in h if s.line == line and (line, known(s.name)) not in have and (not places or known(s.name) in places)
                 for k, q in enumerate(plans) if key(q) == (by, known(s.name))]
        with concurrent.futures.ProcessPoolExecutor(3, initializer=start, initargs=(net, doors, plans)) as pool:
            for stop, p in pool.map(through, *zip(*those)) if those else ():
                if isinstance(p, Plan):
                    drawn.append(p)
                    plans.append(served(p))
                print("  %s, through line %s: %s" % (stop, by, "%.0f m" % sum(flat(a, b) for a, b in zip(p.ways[-1].path, p.ways[-1].path[1:])) if isinstance(p, Plan) else p))
        if not dry:
            save(plans)
    if "--connect" in args or "--through" in args:
        pass
    elif not lines and not places:
        with concurrent.futures.ProcessPoolExecutor(5, initializer=start, initargs=(net, doors, plans)) as pool:
            for p, wrong in pool.map(check, range(len(plans))):
                drawn.append(p)
                bad += bool(wrong)
                for q in wrong[:3]:
                    print("  %s: %s" % (p.stop, q))
        print("%d of %d plans touch something" % (bad, len(plans)) if bad else "All %d plans fit." % len(plans))
    else:
        those = hubs(stops_of(net), doors)
        wanted = {(s.line, s.name) for h in those for s, _ in h if (not lines or s.line in lines) and (not places or known(s.name) in places)}
        if again:
            plans = [q for q in plans if key(q) not in {(a, known(b)) for a, b in wanted}]
        have = set(map(key, plans))
        wanted = {q for q in wanted if (q[0], known(q[1])) not in have}
        todo = [k for k, h in enumerate(those) if any((s.line, s.name) in wanted for s, _ in h)]
        made = {}
        for turn in range(4):
            # Two hubs may lie so close together that their plans touch: then the second one is made again, with the first one in its way.
            with concurrent.futures.ProcessPoolExecutor(5, initializer=start, initargs=(net, doors, plans)) as pool:
                there = [p.write() for q in made.values() for p, _ in q if isinstance(p, Plan)]
                for f in concurrent.futures.as_completed([pool.submit(plan_hub, k, wanted, there) for k in todo]):
                    for stop, p, said, seconds in f.result():
                        made[(stop.line, stop.name)] = [(p, said)]
            done = [p for q in made.values() for p, _ in q if isinstance(p, Plan)]
            again_ = set()
            for i, p in enumerate(done):
                close = [q for q in done[:i] if known(q.stop.name) != known(p.stop.name) and known(q.stop.name) not in again_]
                if any("another station" in q for q in faults(p, p.below, around(p.stop, close))):
                    again_.add(known(p.stop.name))
            if not again_:
                break
            todo = [k for k in todo if known(those[k][0][0].name) in again_]
            made = {q: v for q, v in made.items() if known(q[1]) not in again_}
        for (line, name), [(p, said)] in sorted(made.items()):
            if isinstance(p, Plan):
                drawn.append(p)
                plans.append(served(p))
                print("  %s: %d of %d stairs, %.0f%s" % (p.stop, len(p.doors), len(p.near), p.cost, "".join("; " + q for q in p.notes)))
            else:
                bad += 1
                print("  NO PLAN for %s (line %s): %s%s" % (name, line, p, "".join("\n    " + q for q in said[:6])))
        print("%d stations planned%s" % (len(drawn), ", %d are left" % bad if bad else ""))
        if not dry:
            save(plans)
    if value("--picture"):
        for i in range(0, len(drawn), 12):
            picture(drawn[i:i + 12], value("--picture") % (i // 12) if "%" in value("--picture") else value("--picture"))
    print("  %.0f s" % (time.time() - began))


if __name__ == "__main__":
    main(sys.argv[1:])
