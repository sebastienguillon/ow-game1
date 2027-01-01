"""The wires over the tracks of the main lines, with the gantries and masts that carry them: for railway.py.

Everything is measured along the station's axes (u, v) with the game's heights, also far out on the line. A support is a row of posts across the tracks with something between them: a girder of steel over the points
of the throat and along the line (`GANTRIES`, `along_the_line`), wires from mast to mast over the platforms (`MASTS`), or from wall to wall in the sheds. Where a track passes below one, its wires hang there, and from one such
place to the next they run as a span: the contact wire level above the rails, the one that carries it in a bow, and droppers between them.

The gantries of the throat stand where a photo of the IGN of 12 May 1986 has them, put right for how far things of some height lean away from its middle (4.0 m for 12 m there) and checked against their shadows. What they look like comes from photos of 1985 and 1998
(research folder, Railway/Gare de Lyon). Beyond the photo they are spread evenly. The line has direct current of 1,500 V, hence the heavy old girders and two contact wires, drawn as one.
"""
import numpy as np
import shapely

import gare_de_lyon as GL
from notre_dame import UP

WIRE = 5.40                                      # The contact wire above the rails: tgv.py raises its current collectors to it.
HUNG, SAG = 1.30, .32                            # The carrying wire above that, where it hangs and between two supports.
TIGHT = .14                                      # The same below a street.
STEADY = .20                                     # The wire across the tracks that keeps them in place, above the contact wire.
GIRDER, DEEP = 7.55, .85                         # A girder's lower edge above the rails, and how deep it is.
TALL = 12.0                                      # Its posts go on above it.
LONGEST = 96.0                                   # Further apart two supports don't belong together (m).
CLEAR = 2.15                                     # From the middle of a track to a post, at least.
THICK = {"contact": .020, "carrier": .018, "dropper": .008, "across": .014, "head": .018}

IRON = GL.look("gantry", (.026, .033, .029), GL.PLAIN, .5)
MAST = GL.look("mast", (.30, .275, .225), GL.PLAIN, .75)
CHINA = GL.look("insulator", (.17, .085, .045), GL.PLAIN, .25)
FACE = GL.look("signal", (.012, .012, .013), GL.PLAIN, .6)
STOP = GL.look("red light", (1.0, .035, .02), GL.NEON)

# Over the platforms a mast stands in every 22.5 m in the middle of some of them, and wires run from one to the next: u, and the rows by the platform in whose middle they stand (or v).
ROWS = [232.5, 255.0, 278.0, 300.0, 322.5, 345.0, 367.5, 390.0, 413.0, 435.0]
MASTS = [("M", -1), ("H", "G"), ("C", "1"), ("11", "13"), 134.6]
MORE = [[(438.5, 84.2), (441, 108.7), (442, 134.6)], [(461, 84.2), (464, 108.7), (465, 134.6)], [(488, 96.5), (490, 109.0), (490, 134.6)], [(513.5, 95.6), (515, 109.2), (516, 134.6)], [(539.5, 96.4), (541, 108.0), (542, 134.6)],
        [(453.2, 66.9), (454, 51.3)], [(566.5, 107.0), (566, 134.0)]]
IN_SHED = [GL.SHED[0] + (GL.SHED[1] - GL.SHED[0]) / GL.BAYS * k for k in (3, 5, 7, 9, 11, 13)]
# The girders of the throat, by their posts.
GANTRIES = [[(460.7, 83.5), (461, 73.3)], [(488.3, 96.2), (484.9, 56.5)], [(491.2, 95.8), (487.9, 56.2)], [(482.8, 56.4), (481.6, 26.7)], [(510.5, 95.7), (508.6, 61.5), (507.3, 32.2)], [(513.5, 95.5), (511.6, 61.3), (510.3, 32.0)],
            [(539.3, 96.3), (537, 68.3), (535.7, 41.3)], [(566.4, 106.8), (565.5, 71.3)], [(562.8, 71.2), (560.5, 45.0)], [(587.5, 131.8), (587, 107.0), (586, 73.5)], [(584, 73.3), (583.4, 46.0)]]
# The one that carries the signals at the ends of the platforms with letters.
SIGNALS = [(454.0, 51.3), (456.2, 40.4), (458.4, 30.0), (460.0, 19.3)]


class Support:
    def __init__(self, posts, kind, rail=None):
        self.posts, self.kind, self.rail = [np.asarray(p, float) for p in posts], kind, rail


class Wires:
    """Every piece of wire: from where to where, and how thick (m)."""

    def __init__(self):
        self.parts = []

    def add(self, points, kind):
        p = np.asarray(points, float)
        self.parts.append(np.column_stack([p[:-1], p[1:], np.full(len(p) - 1, THICK[kind])]))

    def all(self):
        return np.concatenate(self.parts) if self.parts else np.zeros((0, 7))


def off_the_tracks(p, tracks, along_=None):
    """A post that stands too near a track moves to the nearest place beside it."""
    p = np.asarray(p, float)
    lines = [shapely.LineString(t[:, :2]) for t in tracks.values() if shapely.LineString(t[:, :2]).distance(shapely.Point(p)) < 12]
    way = np.array([0.0, 1.0]) if along_ is None else along_
    for d in np.concatenate([[0.0], *[[s, -s] for s in np.arange(.1, 6, .1)]]):
        q = p + way * d
        if all(line.distance(shapely.Point(q)) >= CLEAR for line in lines):
            return q
    return None


def where_they_cross(tracks, supports):
    """{track: [(m along it, support, place on the row, rails)]}"""
    out = {}
    rows = [shapely.LineString(np.array([p[:2] for p in s.posts])) for s in supports]
    tree = shapely.STRtree(rows)
    for name, t in tracks.items():
        line = shapely.LineString(t[:, :2])
        far = np.r_[0, np.cumsum(np.hypot(*np.diff(t[:, :2], axis=0).T))]
        found = []
        for k in tree.query(line, predicate="intersects"):
            for p in shapely.get_parts(line.intersection(rows[k])):
                if p.geom_type != "Point":
                    continue
                s = shapely.line_locate_point(line, p)
                found.append((s, int(k), shapely.line_locate_point(rows[k], p), float(np.interp(s, far, t[:, 2]))))
        out[name] = sorted(found)
    return out


def spans(wires, tracks, crossings, covered):
    for name, t in tracks.items():
        far = np.r_[0, np.cumsum(np.hypot(*np.diff(t[:, :2], axis=0).T))]
        at = lambda s: np.column_stack([np.interp(s, far, t[:, k]) for k in range(3)])
        stops = []
        for c in crossings[name]:
            if not stops or c[0] - stops[-1] > 9:
                stops.append(c[0])
        for a, b in zip(stops[:-1], stops[1:]):
            if b - a > LONGEST:
                continue
            n = max(int(round((b - a) / 6.5)), 2)
            s = np.linspace(a, b, n + 1)
            p = at(s)
            low = covered(p)
            bow = np.where(low, TIGHT, SAG + (HUNG - SAG) * (2 * (s - a) / (b - a) - 1) ** 2)
            wires.add(p + [0, 0, WIRE], "contact")
            wires.add(p + np.outer(WIRE + bow, UP), "carrier")
            for q, h in zip(p[1:-1], bow[1:-1]):
                wires.add([q + [0, 0, WIRE], q + [0, 0, WIRE + h]], "dropper")


def post(m, p, base, top, iron, across, solid=True):
    """iron: two channels with a zigzag between them, or a plain mast of concrete."""
    u, v = p[:2]
    if iron:
        w = np.array([*across, 0.0]) * .24
        a, b = np.array([u, v, base]), np.array([u, v, top])
        m.lattice(a - w, b - w, 2 * w, int((top - base) / .8), IRON, chord=.10, rod=.06, thick=.26)
    else:
        m.bar((u, v, base), (u, v, top), .30, .30, MAST, (1, 0, 0))
    if solid:
        m.cube(u - .2, u + .2, v - .2, v + .2, base, base + 4, None, solid=True)


def insulator(m, a, b):
    """Hangs from a to b: a rod with a thick piece in the middle."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    m.to(m.at[0], 1)
    m.bar(a, b, .03, .03, IRON, (1, 0, 0))
    m.bar(a + (b - a) * .25, a + (b - a) * .75, .11, .11, CHINA, (1, 0, 0))


def support(m, wires, s, hangs, base):
    """Draws one. hangs: [(place along the row, height of the rails)]; base: the height of the ground at a place."""
    posts = s.posts
    long = np.r_[0, np.cumsum([np.hypot(*(b - a)[:2]) for a, b in zip(posts[:-1], posts[1:])])]
    rail = float(np.median([h for _, h in hangs])) if hangs else s.rail if s.rail is not None else GL.RAIL
    place = lambda x: np.array([np.interp(x, long, [p[k] for p in posts]) for k in range(2)])
    iron = s.kind != "masts"
    if s.kind != "walls":
        for k, p in enumerate(posts):
            q = posts[min(k + 1, len(posts) - 1)] - posts[max(k - 1, 0)]
            high = TALL if s.kind != "line" else GIRDER + DEEP + .5
            post(m, p, base(p), rail + high, iron, (q / np.hypot(*q))[:2])
    for k in range(len(posts) - 1):
        a, b = posts[k][:2], posts[k + 1][:2]
        d = (b - a) / np.hypot(*(b - a))
        size = np.hypot(*(b - a))
        m.to(m.at[0])
        here = [(x, h) for x, h in hangs if long[k] - .01 <= x < long[k + 1] + (.01 if k == len(posts) - 2 else -.01)]
        steady = rail + WIRE + STEADY
        if s.kind in ("girder", "line", "signals"):
            low = rail + GIRDER + (.35 if s.kind == "signals" else 0)
            over = .8 if s.kind != "line" else .3
            p, q = np.array([*(a - d * over), low + DEEP]), np.array([*(b + d * over), low + DEEP])
            m.lattice(p, q, (0, 0, -DEEP), max(int((size + 2 * over) / 1.9), 2), IRON, chord=.15, rod=.09, thick=.16)
            # The brackets that hold the wire across the tracks.
            n = max(int(np.ceil(size / 12)), 1)
            feet = [a + d * .3] + [off_the_wires(a + d * size * i / n, d, [place(x) for x, _ in here]) for i in range(1, n)] + [b - d * .3]
            for i, f in enumerate(feet):
                if 0 < i < n:
                    for x in (-.75, .75):
                        m.bar([*(f + d * x), low], [*(f + d * x * .2), steady + .45], .07, .07, IRON)
                    m.bar([*f, steady + .5], [*f, steady - .05], .22, .22, IRON, (1, 0, 0))
            wires.add([[*f, steady] for f in feet], "across")
            for x, h in here:
                insulator(m, [*place(x), low], [*place(x), h + WIRE + HUNG])
        else:
            # Wires only: one that carries them all, from the heads of the masts, and two across.
            top = rail + (TALL - .4 if s.kind == "masts" else 9.4)
            upper = rail + WIRE + HUNG
            t = np.linspace(0, 1, 9)
            y = upper + .5 + (top - upper - .5) * (2 * t - 1) ** 2
            wires.add([[*(a + d * size * x), h] for x, h in zip(t, y)], "head")
            wires.add([[*a, upper], [*b, upper]], "across")
            wires.add([[*a, steady], [*b, steady]], "across")
            for x, h in here:
                f = (x - long[k]) / size
                hang = [*place(x), upper + .5 + (top - upper - .5) * (2 * f - 1) ** 2]
                wires.add([hang, [*place(x), upper]], "dropper")
        m.to(m.at[0], 1)
        for x, h in here:
            for side in (-1, 1):
                c = place(x) + d * side * 1.25
                if .6 < x + side * 1.25 - long[k] < size - .6:
                    m.bar([*(c - d * .2), steady], [*(c + d * .2), steady], .07, .07, CHINA)


def off_the_wires(p, d, places):
    """A bracket hangs between two tracks and not over one."""
    for x in np.concatenate([[0.0], *[[s, -s] for s in np.arange(.2, 3.1, .2)]]):
        q = p + d * x
        if all(abs((q - c[:2]) @ d) > 1.5 for c in places):
            return q
    return p


def signal(m, p, h):
    """One of those at the end of a platform, over its track, as the drivers see it: two red lights, one above the other."""
    u, v = p
    low = h + GIRDER - 1.15
    for z in (low + 1.5, low + .2):
        m.bar((u - .12, v - .8, z), (u - .12, v + .8, z), .05, .05, IRON)
    for x in (-.8, .8):
        m.bar((u - .12, v + x, low + .2), (u - .12, v + x, h + GIRDER + .5), .05, .05, IRON, (1, 0, 0))
    oval = lambda r: shapely.LineString([(v, low + .45), (v, low + 1.05)]).buffer(r, quad_segs=5)
    board = GL.W(u - .3)
    m.shape(board, oval(.43), -.03, 0, GL.WHITE)
    m.shape(board, oval(.37), 0, .02, FACE)
    m.cube(u - .28, u, v - .22, v + .22, low + .2, low + 1.3, FACE, faces="NSET")
    for z in (low + .52, low + .98):
        m.shape(board, shapely.Point(v, z).buffer(.085, quad_segs=3), .02, .03, STOP)
        m.cube(u - .52, u - .32, v - .10, v + .10, z + .09, z + .11, FACE, faces="NSTB")
    m.rect(board, v + .5, v + .95, low + .5, low + .95, .02, GL.WHITE)
    m.rect(board, v + .54, v + .91, low + .54, low + .91, .025, FACE)


def station(m, wires, tracks, parts, base):
    """What stands in the station and its throat. tracks: {name: (u, v, rails)}. Returns the supports."""
    out = [Support([(u, GL.WALLS[0]), (u, GL.ROW)], "walls") for u in IN_SHED] + [Support([(u, GL.ROW), (u, GL.WALLS[1])], "walls") for u in IN_SHED]
    middles = [(both, middle) for _, _, _, middle, _, both in parts]
    def row(which, u):
        if not isinstance(which, tuple):
            return which
        for (low, high), middle in middles:
            if high == which[0] if which[1] == -1 else (low, high) == which:
                return float(np.interp(u, middle[:, 0], middle[:, 1]))
        raise SystemExit("no platform %s" % (which,))
    for u in ROWS:
        rows = [(u, row(w, u)) for w in MASTS]
        out.append(Support(rows if u < 430 else rows[:3], "masts"))
    out += [Support(r, "masts") for r in MORE] + [Support(r, "girder") for r in GANTRIES] + [Support(SIGNALS, "signals")]
    moved = 0
    for s in out:
        if s.kind == "walls":
            continue
        for k, p in enumerate(s.posts):
            q = off_the_tracks(p, tracks)
            if q is None:
                raise SystemExit("no room for the post at %.0f %.0f" % tuple(p))
            moved += np.hypot(*(q - p)) > .01
            s.posts[k] = q
    return out, moved


def along_the_line(axis, tracks, ours, start, room, base, covered, every=54.0):
    """Girders across all tracks beside each other, along the line behind the throat. axis: (u, v, rails) of its middle; ours: the names of its own tracks; room(s): how far from the middle its cutting leaves room, or a large number."""
    far = np.r_[0, np.cumsum(np.hypot(*np.diff(axis[:, :2], axis=0).T))]
    at = lambda s: np.array([np.interp(s, far, axis[:, k]) for k in range(3)])
    lines = {name: shapely.LineString(t[:, :2]) for name, t in tracks.items()}
    out, s, before = [], start, start - every
    while s < far[-1] - 1:
        # Not below a street: before or behind it.
        free = [d for d in (0, -6, 6, -12, 12, -18, 18, -24, 24) if start <= s + d < far[-1] - 1 and not covered(np.array([at(s + d + e) for e in (-3, 0, 3)])).any()]
        if not free:
            s += 20
            continue
        s += free[0]
        p = at(s)
        d = at(min(s + 2, far[-1])) - at(max(s - 2, 0))
        d = np.array([-d[1], d[0]]) / np.hypot(*d[:2])
        wide = min(room(s), 46.0)
        row = shapely.LineString([p[:2] - d * wide, p[:2] + d * wide])
        found = []
        for name, line in lines.items():
            for c in shapely.get_parts(line.intersection(row)):
                if c.geom_type != "Point":
                    continue
                q = shapely.get_coordinates(c)[0]
                t = tracks[name]
                k = np.hypot(*(t[:, :2] - q).T).argmin()
                if abs(t[k, 2] - p[2]) < 1.2:
                    found.append(((q - p[:2]) @ d, name))
        found.sort()
        x = np.array([f[0] for f in found])
        mid = [i for i, f in enumerate(found) if f[1] in ours]
        if not mid:
            s += 20
            continue
        # Those that lie side by side without a wide gap.
        i, j = min(mid), max(mid)
        while i > 0 and x[i] - x[i - 1] < 11:
            i -= 1
        while j < len(x) - 1 and x[j + 1] - x[j] < 11:
            j += 1
        x = x[i:j + 1]
        edge = (max(x[0] - 2.7, -wide + .4), min(x[-1] + 2.7, wide - .4))
        posts = [edge[0]]
        gaps = [(b + a) / 2 for a, b in zip(x[:-1], x[1:]) if b - a > 2 * CLEAR + .1]
        while edge[1] - posts[-1] > 34:
            good = [g for g in gaps if 8 < g - posts[-1] <= 34]
            if not good:
                break
            posts.append(good[-1])
        posts.append(edge[1])
        out.append(Support([p[:2] + d * v for v in posts], "line", p[2]))
        before = s
        s += every
    return out


def draw(wires, supports, tracks, base, covered, into):
    """into(support): the work it belongs to, and which piece of that. Returns how many spans hang there, and how many posts stand."""
    crossings = where_they_cross(tracks, supports)
    spans(wires, tracks, crossings, covered)
    by = {}
    for name, rows in crossings.items():
        for s, k, x, h in rows:
            by.setdefault(k, []).append((x, h))
    for k, s in enumerate(supports):
        m, name = into(s)
        m.to(name)
        support(m, wires, s, sorted(by.get(k, [])), base)
        m.to(name)
        if s.kind == "signals":
            row = shapely.LineString([p[:2] for p in s.posts])
            for x, h in sorted(by.get(k, [])):
                q = shapely.get_coordinates(shapely.line_interpolate_point(row, x))[0]
                signal(m, q, h)
    return sum(max(len(r) - 1, 0) for r in crossings.values()), sum(len(s.posts) for s in supports if s.kind != "walls")
