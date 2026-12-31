"""Where the trains run and when: assets/paris/rails.bin, for Trains (scripts/rail/).

    python rails.py              a few seconds; every bake ends with it

So far line 6 of the metro. A line is one path from end to end, in the middle between its two tracks, with the height of the rails:
- in the open air the one that metro.py draws the viaducts along, point for point, or the wheels would leave the rails;
- in the tunnels the line of Île-de-France Mobilités (a point every 25 to 60 m, drawn for maps), led over into the other and rounded. Nobody publishes the
  heights there: the tunnels lie DEEP below the street, so that a hall fits between them and the stairs in the sidewalk, and their stations are level.
For each direction there is a timetable: where the middle of a train is after so many seconds, with the stops. The game only looks it up, so a train costs the same
wherever it is, and every train of a line does the same as the one before it.

Where a line leaves the open air there is a mouth: `front` looks for the place where the street lies level above it again. From there on RailBed draws a tunnel of DEPTH metres
with a black end, in which the trains vanish. It also digs out the floor of the cuttings (`dug`): the scan has the roofs of the station at Saint-Jacques for the ground there, up
to 2.2 m above the rails, and slopes before every mouth. One open cutting is on no list of metro.py and in no other file of the map: Bel-Air (`Way.cuts`), a trench in the middle
of a boulevard, whose points are given by hand. `trench` tells the game how high the street lies on both sides of it.

`doors` are the stairs in the sidewalks (metro_entrances.py) around each station below the ground, measured on the finished map: scripts/rail/under_station.gd goes on from there.

To add a line, add it to LINES. A railway would keep left (`side`), and may end at the edge of the map.
"""
import json
import math
import os
import time

import numpy as np
import shapely
from shapely.geometry import LineString, Point

import metro
import metro_entrances as ME
import packed
import sources
from walks import Ground

STEP = .5                   # The timetable has a line for each so many seconds.
FILL = 5.0                  # From point to point in the tunnels (m).
OVER = 120.0                # So much room has one path to go over into the other (m).
DEEP = 8.4                  # How far the rails lie below the street in a tunnel (m): the stairs in the sidewalk go down 3.3 m, and the tunnel below their hall needs 5,
BEYOND = 200.0               # The path goes on so far behind the last station (m),
AWAY = 155.0                 # and a train rolls so far away from it (its middle): out of sight behind the bend, until it comes back on the other track.
STEEP = .04                 # and the steepest slope on the way there.
STRAIGHT = 48.0              # Behind the last station the loop begins so far from its middle (m).
LEVEL = 45.0                # In a station below the ground they are level so far from its middle (m),
BENDS = 5.0                 # and go over into a slope along so many metres.
DEPTH = 22.0                # How far one sees into a tunnel (m).
ROOM = 4.2                  # From the rails to the street above a mouth, at least (m).
HALF, WIDE = 4.3, 7.9       # What is dug out of a cutting: from its middle to the side, and where there are platforms (m).
TRENCH = 4.7                # Of a trench drawn by hand: the walls that the survey has along it today go, too.
BESIDE = (30, 90)           # Around each end of a station in the open air the game wants to know how high the street lies: from here to there, from its middle (m),
ASIDE = (-6, 0, 6)          # and so far to the left of the line.
REACH = 190.0               # Stairs further away than this belong to another line's station of the same name (m).
ALONG = 48.7                # The wide part of a cutting reaches so far from the middle of the platforms: their stairs end there, below the house (m).
# Stairs in the sidewalk that metro_entrances.txt lacks, as lines of that file: the game puts them into the street when it reads the map (scripts/rail/rail_stairs.gd). Once the list has them and their
# sheet is baked again, they go from here. Picpus: the low wall that the street survey has around them, with the knobs of Guimard's two lamps.
ADDED = ("g;656062.37;6860710.42;171.3;5.29;6.00;Picpus",)
RIMS = (-8.1, -6, -5, 5, 6, 8.1)    # Beside a trench the game wants to know how high the street lies: so far to the left of the line (m).


class Way:
    """name: as the open data calls it. track: metro.LINES with its pieces in the open air. side: where a train runs, seen in its direction (-1: on the right),
    apart: from the middle of the line to that of a track (m). long: a train, over its couplings (m). fast: its top speed (m/s). pull, brake: m/s². lean: the most
    it takes in a bend (m/s²). stay: the time in a station. turn: the time from leaving the last station until it arrives there again on the other track (s).
    moved: stations below the ground that lie so far further along than the open data says (m), clear of a mouth. deep: those that lie so far below the street (m), if DEEP leaves no room between
    their vault and the foot of the stairs.
    loops: the radius of the bend that begins behind the first station and behind the last (m), positive for one to the left as one goes there. Those of 1984 were loops under the squares, which nobody has published.
    ours: stations in the open air that the game draws and not metro.py: the middle of the platforms (x and z in the game), so far before the first piece of `track` that the rails
    lie level (m), half the width of what is dug out, and how far that reaches before and behind the middle (m).
    cuts: trenches that metro.py doesn't know, each a list of points by hand: x, z and the height of the rails, all in the game. They begin and end below the street, at the mouths."""

    def __init__(self, name, start, track, side=-1, apart=1.775, long=75.4, fast=19.0, pull=1.1, brake=1.0, lean=.85, stay=18.0, turn=150.0, moved=(), deep=(), loops=(60, 60), ours=(), cuts=()):
        self.name, self.start, self.track, self.side, self.apart, self.long = name, start, track, side, apart, long
        self.loops, self.cuts = loops, cuts
        self.fast, self.pull, self.brake, self.lean, self.stay, self.turn, self.moved, self.deep, self.ours = fast, pull, brake, lean, stay, turn, dict(moved), dict(deep), dict(ours)


LINES = {
    # The MP 73: 75 m, on rubber tyres. Its line begins at the Étoile. There and back it takes 70 minutes.
    "6": Way("METRO 6", "Charles De Gaulle-Étoile", metro.LINES[2:5], moved={"Pasteur": 78.0, "Picpus": 12.0}, deep={"Pasteur": 11.6}, 
             ours={"Passy": (-4394.86, -364.67, 48.0, 7.7, ALONG, ALONG), "Bel-Air": (4030.55, 1488.04, 0.0, 8.0, 39.4, 64.6)},
             # Bel-Air, after BD TOPO's tracks. Its measured points have the rails at 21.6 on both sides of the platforms, and so do the photos: the wall towards the street stands on 1 to 2 m of stone. Those at
             # 20.2 between them are only filled in, as the file says itself (methode_d_acquisition_altimetrique). Before the platforms the slope is as steep as the line has it anywhere.
             cuts=[[(3995.00, 1624.90, 17.90), (4006.58, 1581.41, 19.66), (4018.84, 1532.94, 21.60), (4030.55, 1488.04, 21.60), (4042.16, 1442.91, 21.45), (4053.38, 1397.27, 19.37),
                    (4076.80, 1306.23, 15.20), (4089.66, 1253.79, 12.70)]]),
}
NAMES = {"La Motte Picquet-Grenelle": "La Motte-Picquet-Grenelle", "Charles De Gaulle-Étoile": "Charles de Gaulle-Étoile"}


def features(name):
    with open(os.path.join(sources.RAW, name), encoding="utf-8") as f:
        return json.load(f)["features"]


def long_of(c):
    return np.append(0, np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T)))


def on_the_map(way):
    """The line of the open data from its start to its end, and its stations: (name, x, y)."""
    parts = []
    for f in features("idfm_lines.geojson"):
        if f["properties"]["res_com"] == way.name:
            g = shapely.geometry.shape(f["geometry"])
            parts += [LineString(np.column_stack(sources.L93.forward(*np.radians(shapely.get_coordinates(p)).T))) for p in shapely.get_parts(g)]
    # The pieces between two stations meet to a few centimetres.
    line = shapely.line_merge(shapely.set_precision(shapely.MultiLineString(parts), .5))
    if line.geom_type != "LineString":
        raise SystemExit("%s: its pieces don't make one line but %d" % (way.name, len(line.geoms)))
    stations = [(p["nom_gares"], p["x"], p["y"]) for p in (f["properties"] for f in features("idfm_stations.geojson")) if p["res_com"] == way.name]
    first = next(Point(x, y) for name, x, y in stations if name == way.start)
    c = shapely.get_coordinates(line)
    return (c[::-1] if line.project(first) > line.length / 2 else c), stations


def rounded(c):
    """Cuts the corners twice (Chaikin). The ends stay."""
    for _ in range(3):
        a, b = c[:-1], c[1:]
        c = np.vstack([c[:1], np.stack([a * .75 + b * .25, a * .25 + b * .75], axis=1).reshape(-1, 2), c[-1:]])
    return c


def by_hand(points):
    """A trench: its few points as a smooth line (x, y, height of the rails above the sea)."""
    c = np.array([(652000 + x, 6861800 - z, h + 28) for x, z, h in points])
    s = long_of(c)
    at = np.linspace(0, s[-1], int(s[-1] / 2) + 1)
    soft = np.exp(-(np.subtract.outer(at, at) / 9) ** 2 / 2)
    ends = c[[0, -1]]
    c = soft / soft.sum(axis=1)[:, None] @ np.column_stack([np.interp(at, s, c[:, k]) for k in range(3)])
    # Near its ends the mean is that of one side: they stay where they were, and what lies 24 m beside them is right again.
    return np.vstack([ends[:1], c[12:-12:6], ends[1:]])


def filled(c):
    s = long_of(c)
    at = np.linspace(0, s[-1], max(int(np.ceil(s[-1] / FILL)), 1) + 1)
    return np.column_stack([np.interp(at, s, c[:, k]) for k in range(2)])


def front(c, s, end, way, ground):
    """Where the street begins to lie level above the rails, from the end of the open air on, and how high above them: (m along the line, m). way: 1 towards its end."""
    left = np.column_stack([-np.gradient(c[:, 1], s), np.gradient(c[:, 0], s)])
    left /= np.hypot(*left.T)[:, None]

    def high(at):
        q = np.array([[np.interp(at, s, c[:, k]) + off * np.interp(at, s, left[:, k]) for k in range(2)] for off in (-4, -2, 0, 2, 4)])
        return ground.at(np.column_stack([q[:, 0] - 652000, 6861800 - q[:, 1]])) + 28 - np.interp(at, s, c[:, 2])
    for d in np.arange(0, 45, .5):
        h = np.array([high(end + way * (d + k)) for k in (0, .5, 1, 1.5, 2)])
        if h.min() > ROOM and np.ptp(h, axis=0).max() < .5 and np.ptp(h) < 1.2:
            return end + way * d, float(np.median(h))
    raise SystemExit("the tunnel at %.0f m has no street above it" % end)


def path_of(way, ground):
    """The points of the whole line (x, y, height of the rails above the sea), where one can see its trains (m along it), its stations, its mouths (place, 1 if the tunnel lies
    towards the end of the line or else -1, how far one sees in, height of the street, where metro.py ends) and what is dug out (from, to, half the width)."""
    flat, stations = on_the_map(way)
    # The middle of a train stands at the ends of the line: carry them on, straight for its other half and then around the loop.
    for end, next_, radius in ((0, 1, way.loops[0]), (-1, -2, way.loops[1])):
        d = flat[end] - flat[next_]
        d /= np.hypot(*d)
        angle = np.linspace(0, (BEYOND - STRAIGHT) / abs(radius), 24)
        ahead = STRAIGHT + abs(radius) * np.sin(angle)
        aside = radius * (1 - np.cos(angle))
        more = flat[end] + ahead[:, None] * d + aside[:, None] * np.array([-d[1], d[0]])
        flat = np.vstack([more[::-1], flat] if end == 0 else [flat, more])
    line = LineString(flat)
    stations = [(name, *line.interpolate(line.project(Point(x, y)) + way.moved[name]).coords[0]) if name in way.moved else (name, x, y) for name, x, y in stations]
    pieces = []
    for part in way.track:
        if part.tracks is None:
            part.read()
        for t in part.tracks:
            c = np.column_stack([t.x, t.y, t.z])
            if max(line.distance(Point(q)) for q in c) > 30:
                continue                                     # Another line passes through the same box: line 5 at Saint-Marcel.
            a, b = line.project(Point(c[0])), line.project(Point(c[-1]))
            pieces.append((a, b, c) if a < b else (b, a, c[::-1]))
    for c in map(by_hand, way.cuts):
        pieces.append((line.project(Point(c[0])), line.project(Point(c[-1])), c))
    pieces.sort(key=lambda p: p[0])
    s = long_of(flat)
    out, high, from_ = [], [], 0.0
    ends = [(None, None)] + [(p, p) for p in pieces] + [(None, None)]
    for (before, _), (after, _) in zip(ends, ends[1:]):
        a, b = before[1] if before else 0.0, after[0] if after else line.length
        # The tunnel from a to b, pulled over to the ends of what is drawn.
        at = np.unique(np.concatenate([[a, b], s[(s > a) & (s < b)]]))
        q = np.column_stack([np.interp(at, s, flat[:, k]) for k in range(2)])
        for piece, end, d in ((before, 0, at - a), (after, -1, b - at)):
            if piece:
                w = np.clip(1 - d / OVER, 0, 1)
                q += (piece[2][-1 if end == 0 else 0, :2] - q[end])[None] * (w * w * (3 - 2 * w))[:, None]
        q = filled(rounded(q))
        lead = long_of(q)
        # As deep as usual, but no steeper than a train can climb from the mouths.
        z = ground.at(np.column_stack([q[:, 0] - 652000, 6861800 - q[:, 1]])) + 28
        here = LineString(q)
        halts = [here.project(Point(x, y)) for _, x, y in stations if here.distance(Point(x, y)) < 30 and 0 < here.project(Point(x, y)) < here.length]
        if not before or not after:
            # The loops lie as deep as their stations, whatever the street above them does.
            z[(lead < min(halts) - LEVEL) if not before else (lead > max(halts) + LEVEL)] = np.nan
        z = np.interp(lead, lead[~np.isnan(z)], z[~np.isnan(z)]) - DEEP
        soft = np.exp(-(np.subtract.outer(lead, lead) / 60) ** 2 / 2)
        z = soft @ z / soft.sum(axis=1)
        # From place to place it may rise and fall by STEEP for each metre between them, but not for those in a station.
        low = [(here.project(Point(x, y)), way.deep[name]) for name, x, y in stations if name in way.deep and here.distance(Point(x, y)) < 30 and 0 < here.project(Point(x, y)) < here.length]
        slopes = lambda at: at - sum(np.clip(at - p + LEVEL, 0, 2 * LEVEL) for p in halts)
        free = slopes(lead)
        for p, deep in low:
            z = np.minimum(z, np.interp(p, lead, z) + DEEP - deep + STEEP * np.abs(free - np.interp(p, lead, free)))
        z = (z[None] + STEEP * np.abs(free[:, None] - free[None])).min(axis=1)
        if before:
            z = np.clip(z, before[2][-1, 2] - STEEP * (free - free[0]), before[2][-1, 2] + STEEP * (free - free[0]))
        if after:
            level = max((q[2] for q in way.ours.values()), default=0) if not before else 0
            far = np.maximum(free[-1] - free - level, 0)
            z = np.clip(z, after[2][0, 2] - STEEP * far, after[2][0, 2] + STEEP * far)
        soft = np.exp(-(np.subtract.outer(lead, lead) / BENDS) ** 2 / 2)
        soft[[0, -1]] = 0
        soft[0, 0] = soft[-1, -1] = 1
        z = soft @ z / soft.sum(axis=1)
        out.append(np.column_stack([q, z])[1 if before else 0:-1 if after else None])
        if after:
            out.append(after[2])
    c = np.vstack(out)
    s = long_of(c)
    done, open_air = 0, []
    for k, part in enumerate(out):
        if k % 2:
            open_air.append((s[done], s[done + len(part) - 1]))
        done += len(part)
    whole = LineString(c[:, :2])
    # In the open air the platforms are where metro.py has drawn them.
    middles = {name: np.array([652000 + x, 6861800 - z]) for name, (x, z, *_) in way.ours.items()}
    for part in way.track:
        for t in part.tracks:
            for a, b in t.stations:
                q = t.at([(a + b) / 2], 0, 0)[0, :2]
                middles[min(stations, key=lambda p: np.hypot(p[1] - q[0], p[2] - q[1]))[0]] = q
    stops = sorted((whole.project(Point(middles.get(name, (x, y)))), NAMES.get(name, name), name in middles) for name, x, y in stations)
    mouths, dug, seen, trench = [], [], [], []
    wide = {name: q[3:] for name, q in way.ours.items()}
    cut = [Point(c[0]) for c in map(by_hand, way.cuts)]
    for a, b in open_air:
        ends = []
        if any(abs(whole.project(p) - a) < 1 for p in cut):
            # A trench is dug out from mouth to mouth, wider at its platforms.
            for end, w in ((a, -1), (b, 1)):
                at, street = front(c, s, end, w, ground)
                mouths.append((at, w, DEPTH, street, end))
                ends.append(at)
            p, (room, before, beyond) = next((p, wide[name]) for p, name, _ in stops if a < p < b)
            dug += [(ends[0], p - before, TRENCH), (p - before, p + beyond, room), (p + beyond, ends[1], TRENCH)]
            trench.append((ends[0], ends[1]))
            seen.append((ends[0] - DEPTH, ends[1] + DEPTH))
            continue
        for end, w in ((a, -1), (b, 1)):
            at, street = front(c, s, end, w, ground)
            mouths.append((at, w, DEPTH, street, end))
            ends.append(at)
            # From the mouth back to where the ground falls away below the viaduct.
            back = np.arange(0, 180, 1.0)
            q = np.column_stack([np.interp(at - w * back, s, c[:, k]) for k in range(3)])
            low = np.flatnonzero(ground.at(np.column_stack([q[:, 0] - 652000, 6861800 - q[:, 1]])) + 28 - q[:, 2] < -.3)
            to = at - w * (back[low[0]] if len(low) else back[-1])
            if any(min(at, to) < p < at + 80 for p, name, _ in stops if name in way.ours):
                to -= 8 * w                                  # The lawn goes on under the first metres of the viaduct.
            # Platforms on the way take more room.
            cuts = [(min(at, to), max(at, to), HALF)]
            for p, name, _ in ((p, name, is_open) for p, name, is_open in stops if is_open and min(at, to) - 20 < p < max(at, to) + 20):
                room, before, beyond = wide.get(name, (WIDE, ALONG, ALONG))
                lo, hi = max(p - before, min(at, to)), min(p + beyond, max(at, to))
                cuts = [(u, v, h) for u, v, h in ((cuts[0][0], lo, HALF), (lo, hi, room), (hi, cuts[0][1], HALF)) if v - u > .5]
            dug += cuts
        seen.append((ends[0] - DEPTH, ends[1] + DEPTH))
    return c, s, seen, stops, mouths, dug, trench


def beside(c, s, stops, ground):
    """The height of the street above the rails around the ends of each station in the open air, every metre: for its first end and its last, along each of ASIDE. The stairs
    of scripts/rail/rail_station.gd end there. No ground at all (the river): 99 m below."""
    left = np.column_stack([-np.gradient(c[:, 1], s), np.gradient(c[:, 0], s)])
    left /= np.hypot(*left.T)[:, None]
    out = []
    for at, _, is_open in stops:
        if is_open:
            for way in (-1, 1):
                p = np.clip(at + way * np.arange(BESIDE[0], BESIDE[1] + 1), 0, s[-1])
                for off in ASIDE:
                    q = np.array([np.interp(p, s, c[:, k]) + off * np.interp(p, s, left[:, k]) for k in range(2)])
                    h = ground.at(np.column_stack([q[0] - 652000, 6861800 - q[1]])) + 28 - np.interp(p, s, c[:, 2])
                    out.append(np.where(np.isnan(h), -99, h))
    return np.ravel(out)


def rims(c, s, trench, ground):
    """How high the street lies beside the trenches: for each the place it begins at and how many rows it has, then a row for every metre with the height in the game at each of RIMS."""
    left = np.column_stack([-np.gradient(c[:, 1], s), np.gradient(c[:, 0], s)])
    left /= np.hypot(*left.T)[:, None]
    out = []
    for a, b in trench:
        p = np.minimum(np.arange(a, b + 1), b)
        rows = []
        for off in RIMS:
            q = np.array([np.interp(p, s, c[:, k]) + off * np.interp(p, s, left[:, k]) for k in range(2)])
            h = ground.at(np.column_stack([q[0] - 652000, 6861800 - q[1]]))
            there = ~np.isnan(h)
            rows.append(np.interp(p, p[there], h[there]))
        out += [[a, len(p)], np.column_stack(rows).ravel()]
    return np.concatenate(out) if out else np.zeros(0)


def added(ground):
    """The ADDED stairs, as bake.py would build them on this ground: metro_entrances.Works of each, and what rails.bin has about them. A row of numbers for each: how many triangles, triangles to
    collide with and things; the four corners of the hole (x, z), and those of the slope one walks on as far as one sees the sky (x, y, z)."""
    import bake
    works, rows, p, n, c, u, hit, things = [], [], [], [], [], [], [], []
    for e in map(ME.Entrance, ADDED):
        at = lambda q: ground.at(np.column_stack([np.array(q)[:, 0] - 652000, 6861800 - np.array(q)[:, 1]])) + 28
        around = at(shapely.get_coordinates(shapely.segmentize(e.plan.buffer(.30, join_style="mitre").exterior, .8)))
        w = ME.Works(e, float(np.nanmedian(at([e.xy(x, -.1) for x in np.linspace(-e.inner, e.inner, 5)]))), float(np.nanmin(around)), float(np.nanmax(around)))
        out = bake.Triangles()
        ramps, leads, solid = ME.build([w], bake, out)
        v, normal, colour, uv, _ = out.join()
        back = np.einsum("ij,ij->i", np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), normal[:, 0]) > 0
        v[back] = v[back][:, ::-1]                                            # one sees a triangle from the side its normal points to, as in bake.shared; its corners share normal and colour
        for mine, its in zip((p, n, c, u), (v, normal, colour, uv)):
            mine.append(its.reshape(-1, its.shape[-1]) if its.ndim == 3 else np.repeat(its, 3, axis=0))
        solid = bake.quads(bake.to_game(solid))
        hit.append(np.concatenate([bake.quads(bake.to_game(np.concatenate([ramps, leads])))[:, ::-1], solid, solid[:, ::-1]]).reshape(-1, 3))
        kinds = np.array([(bake.ST.KINDS.index(kind), *row) for kind, row in w.rows], float)
        kinds[:, 1:4] = bake.to_game(kinds[:, 1:4])
        things.append(kinds)
        corners = np.array([e.xy(x, y) for x, y in ((e.wide / 2, 0), (e.wide / 2, e.long), (-e.wide / 2, e.long), (-e.wide / 2, 0))]) - [652000, 6861800]
        if len(set(map(tuple, np.floor(corners / 200)))) > 1:
            print("  WARNING: the stairs of %s lie in two chunks" % e.station)
        rows.append([len(p[-1]) // 3, len(hit[-1]) // 3, len(kinds), *(corners * [1, -1]).ravel(), *bake.to_game(w.slope).ravel()])
        works.append(w)
    join = lambda a, width: np.concatenate(a) if a else np.zeros((0, width))
    return works, {"added": ("float", np.ravel(rows)), "added_v": ("vector3", np.round(join(p, 3), 4)), "added_n": ("vector3", np.round(join(n, 3), 4)), "added_c": ("color", join(c, 4)), "added_u": ("vector2", join(u, 2)),
        "added_hit": ("vector3", np.round(join(hit, 3), 4)), "added_things": ("float", np.round(join(things, 8), 4))}


def doors(c, s, stops, OUT, more):
    """The stairs in the sidewalks around the stations below the ground: DOOR numbers for each, from the finished map. The number of the station, the middle of the first step (x, z in the game), the way
    down (x, z), the height of the corridor's floor, that of its ceiling, half its width, how far from the first step it ends at a wall, and half the width of the gate in that. more: the works of `added`."""
    out, chunks = [], {}
    far = lambda i, x, z: math.hypot(np.interp(stops[i][0], s, c[:, 0]) - 652000 - x, 6861800 - np.interp(stops[i][0], s, c[:, 1]) - z)
    for w in more:
        x, z = w.e.o[0] - 652000, 6861800 - w.e.o[1]
        i = min(range(len(stops)), key=lambda i: far(i, x, z))
        if not stops[i][2] and far(i, x, z) < REACH:
            out.append([i, x, z, w.e.d[0], -w.e.d[1], w.floor - 28, w.ceiling - 28, w.e.inner, w.end, w.gate])
    for e in ME.everyone():
        x, z = e.o[0] - 652000, 6861800 - e.o[1]
        i = min(range(len(stops)), key=lambda i: far(i, x, z))
        if stops[i][2] or far(i, x, z) > REACH:
            continue
        down, right = np.array([e.d[0], -e.d[1]]), np.array([e.r[0], -e.r[1]])
        faces = []
        for key in {(math.floor((x + a) / 200), math.floor((z + b) / 200)) for a in (-13, 13) for b in (-13, 13)}:
            if key not in chunks:
                path = os.path.join(OUT, "chunk_%d_%d.bin" % key)
                chunks[key] = np.zeros((0, 3, 3))
                if os.path.exists(path):
                    chunks[key] = packed.read(path)["hit"].reshape(-1, 3, 3).astype(float) + [key[0] * 200, 0, key[1] * 200]
            faces.append(chunks[key])
        p = np.concatenate(faces).reshape(-1, 3)
        u, v = (p[:, [0, 2]] - [x, z]) @ down, (p[:, [0, 2]] - [x, z]) @ right
        p, u, v = (a[(u > e.long) & (u < 18) & (np.abs(v) < e.inner + .02)] for a in (p, u, v))
        if not len(p):
            print("  WARNING: no corridor below the stairs of %s at %.0f, %.0f" % (e.station, x, z))
            continue
        end = u.max()
        wall = p[u > end - .01, 1]
        out.append([i, x, z, *down, wall.min(), wall.max(), np.abs(v).max(), end, min(np.abs(v).max() - .12, 1.35)])
    return np.array(sorted(out, key=lambda q: q[0]))


def bends(c, s, step=1.0):
    """How tight the line is every `step` metres: 1 / radius, seen over 20 m, because its points are as far apart."""
    at = np.arange(0, s[-1] + step, step)
    q = np.column_stack([np.interp(at, s, c[:, k]) for k in range(2)])
    k = int(12 / step)
    way = np.unwrap(np.arctan2(*(np.roll(q, -k, axis=0) - np.roll(q, k, axis=0)).T))
    turn = np.abs(np.roll(way, -k) - np.roll(way, k)) / (2 * k * step)
    turn[:2 * k + 1] = turn[-2 * k - 1:] = 0
    return at, turn


def timetable(way, c, s, stops):
    """One direction, from the loop behind its first stop to the loop behind its last: where the middle of the train is every STEP seconds and how fast, and when it arrives and leaves at each stop."""
    at, turn = bends(c, s)
    step = at[1]
    limit = np.minimum(way.fast, np.sqrt(way.lean / np.maximum(turn, 1e-5)))
    # Its ends are 37 m away: the whole train must be out of a bend.
    half = int(way.long / 2 / step)
    limit = -np.array([(-limit)[max(i - half, 0):i + half + 1].max() for i in range(len(limit))])
    ticks, times, where = [], [], []
    clock = 0.0
    halts = [stops[0][0] - AWAY] + [q[0] for q in stops] + [stops[-1][0] + AWAY]
    for i, (a, b) in enumerate(zip(halts, halts[1:])):
        stay = way.stay if i else 0.0
        k = np.arange(int(round(a / step)), int(round(b / step)) + 1)
        room = np.linspace(0, b - a, len(k))
        d = room[1]
        v2 = limit[k] ** 2
        v2[0] = v2[-1] = 0
        for j in range(1, len(k)):
            v2[j] = min(v2[j], v2[j - 1] + 2 * way.pull * max(1 - v2[j - 1] / 700, .25) * d)       # The faster it runs, the less its motors pull.
        for j in range(len(k) - 2, -1, -1):
            v2[j] = min(v2[j], v2[j + 1] + 2 * way.brake * d)
        v = np.sqrt(v2)
        t = clock + stay + np.append(0, np.cumsum(2 * d / (v[1:] + v[:-1])))
        if i:
            ticks.append((clock, t[0]))
        times += [[clock], t]
        where += [[a], a + room]
        clock = t[-1]
    times, where = np.concatenate(times), np.concatenate(where)
    # Nobody opens the throttle in an instant.
    fine = np.arange(0, times[-1] + STEP, .1)
    p = np.interp(fine, times, where)
    w = np.exp(-(np.arange(-15, 16) * .1 / .45) ** 2 / 2)
    p = np.convolve(np.pad(p, 15, mode="edge"), w / w.sum(), mode="valid")
    v = np.gradient(p, .1)
    return p[::5], v[::5], np.array(ticks)


def make(OUT, write, log=print):
    ground = Ground(OUT)
    everything = {"lines": " ".join(LINES)}
    more, new = added(ground)
    for name, way in LINES.items():
        c, s, open_air, stops, mouths, dug, trench = path_of(way, ground)
        sources.look_at(None)
        there = timetable(way, c, s, stops)
        back = timetable(way, c[::-1], s[-1] - s[::-1], [(s[-1] - q, *rest) for q, *rest in stops[::-1]])
        entrances = doors(c, s, stops, OUT, more)
        # What the way through the loop takes is part of the time at the end of the line.
        turn = way.turn - there[2][0, 0] - (len(there[0]) * STEP - there[2][-1, 1])
        everything[name] = {"x": ("vector3", np.round(np.column_stack([c[:, 0] - 652000, c[:, 2] - 28, 6861800 - c[:, 1]]), 3)), "s": ("float", s), "open": ("vector2", open_air),
            "stops": "\n".join(q[1] for q in stops), "stop_at": ("float", [q[0] for q in stops]), "stop_open": ("int", [int(q[2]) for q in stops]),
            "doors": ("float", np.ravel(entrances)), "mouths": ("float", np.ravel(mouths)), "dug": ("vector3", dug), "beside": ("float", beside(c, s, stops, ground)), "trench": ("float", rims(c, s, trench, ground)),
            "shape": ("float", [way.side, way.apart, way.long, STEP, way.stay, turn]),
            "there": ("float", there[0]), "there_speed": ("float", there[1]), "there_stops": ("vector2", there[2]),
            "back": ("float", s[-1] - back[0]), "back_speed": ("float", back[1]), "back_stops": ("vector2", back[2][::-1])}
        everything[name].update(new)                             # so far all of them belong to its only line
        climb = np.abs(np.diff(c[:, 2]) / np.maximum(np.diff(s), .01))
        log("  line %s: %.1f km, %d stations, %.1f km in the open air, %.0f and %.0f minutes, up to %.0f km/h, no steeper than %.1f%%"
            % (name, s[-1] / 1000, len(stops), sum(b - a - 2 * DEPTH for a, b in open_air) / 1000, (there[2][-1, 1] - there[2][0, 0]) / 60, (back[2][-1, 1] - back[2][0, 0]) / 60, there[1].max() * 3.6, climb.max() * 100))
        log("    %d stairs in the sidewalks lead to %d stations below the ground" % (len(entrances), len({q[0] for q in entrances})))
        log("    mouths: " + ", ".join("%.1f (street %.1f m above)" % (q[0], q[3]) for q in mouths) + "; dug: " + ", ".join("%.0f-%.0f by %.1f" % tuple(q) for q in dug))
    write("rails.bin", everything)


if __name__ == "__main__":
    import bake
    start = time.time()
    make(bake.OUT, bake.write)
    print("  %.0f KB, %.1f s" % (bake.written() / 1e3, time.time() - start))
