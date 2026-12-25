"""The metro where it runs above the streets, in the two levels of detail of a chunk: line 2 from the ramp at Anvers to the one behind
Jaurès, and line 5 from Saint-Marcel through the Gare d'Austerlitz, over the Seine and down the loop to the Quai de la Rapée.

The rails follow the register, which knows their heights. All is measured along the track (m)."""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point

import ground as G
import sources

STEEL, RIM, SLEEPER, STONE, ROOF, GLASS = range(6)
COLORS = np.array([(.085, .145, .131), (.18, .24, .21), (.077, .063, .056),
                   (.47, .425, .35), (.26, .29, .32), (.036, .064, .075)])
GAUGE = 24.0                    # from one pair of columns to the next


class Line:
    """box: where the register is read; stations and ramps: from, to (Lambert 93; the nearest places on the track count). On a ramp the
    track climbs out of the ground between walls. arch: the feet of an arch that carries the track."""

    def __init__(self, box, stations=(), ramps=(), arch=None):
        self.box, self.stations, self.ramps, self.arch = shapely.box(*box), stations, ramps, arch
        self.tracks = None

    def read(self):
        """The register splits the line at each railway crossing and station. Keep its surveyed rail heights."""
        sources.look_at(self.box.bounds, 0)
        parts = []
        for g, p in sources.layer("troncon_de_voie_ferree"):
            if p["nature"] == "Métro" and p["position_par_rapport_au_sol"] in ("0", "1", "2"):
                line = shapely.geometry.shape(g)
                if line.intersects(self.box):
                    parts.append(line)
        self.tracks = []
        for line in shapely.get_parts(shapely.line_merge(shapely.MultiLineString(parts))):
            c = shapely.get_coordinates(line, include_z=True)
            c = c[::-1] if c[0, 0] > c[-1, 0] else c
            c = c[np.append(True, np.hypot(*np.diff(c[:, :2], axis=0).T) > .01)]
            self.tracks.append(Track(self, c))


class Track:
    """A piece of a line without a gap."""

    def __init__(self, line, c):
        self.x, self.y, z = c.T
        # The crossing above the Nord tracks needs enough clearance for the road deck and its overhead lights.
        self.z = np.maximum(z, np.where(self.y > 6865000, np.interp(self.x, [652770, 652810, 652942, 652995], [0, 65, 64.5, 0]), 0))
        d = np.diff(c[:, :2], axis=0)
        long = np.hypot(*d.T)
        self.s = np.append(0, np.cumsum(long))
        left = np.column_stack([-d[:, 1], d[:, 0]]) / long[:, None]
        self.left = np.vstack([left[:1], left[:-1] + left[1:], left[-1:]])
        self.left /= np.linalg.norm(self.left, axis=1)[:, None]
        self.path = LineString(c[:, :2])
        self.long = self.s[-1]
        near = lambda pairs: [tuple(sorted(self.path.project(Point(q)) for q in pair)) for pair in pairs if all(self.path.distance(Point(q)) < 30 for q in pair)]
        self.stations, self.ramps = near(line.stations), near(line.ramps)
        self.arch = (near([line.arch]) or [None])[0] if line.arch else None

    def at(self, s, side, up):
        """Places beside the track, `up` above the rails."""
        n = np.column_stack([np.interp(s, self.s, self.left[:, k]) for k in (0, 1)])
        n /= np.linalg.norm(n, axis=1)[:, None]
        return np.column_stack([np.interp(s, self.s, self.x) + n[:, 0] * side, np.interp(s, self.s, self.y) + n[:, 1] * side, np.interp(s, self.s, self.z) + up])


LINES = (
    Line((652050, 6864440, 653830, 6865210),
        # Barbès, La Chapelle, Stalingrad and Jaurès.
        stations=[((a, 6865100), (b, 6865100)) for a, b in ((652338, 652413), (653059, 653134), (653455, 653530))] + [((653814, 6864858), (653815, 6864783))],
        # Out of a cutting between the two carriageways, at both ends.
        ramps=[((652130, 6865024), (652251, 6865046)), ((653814.6, 6864616), (653814.5, 6864470))]),
    Line((653100, 6860130, 653800, 6860790), ramps=[((653655.6, 6860734.4), (653600.3, 6860774.9))], arch=((653556.0, 6860529.0), (653659.0, 6860619.5))))


def build(mine, r, levels, network, bake, out, far):
    """Draw the deck and station canopies above the street. Only the supporting piers stop the player."""
    solid = [np.empty((0, 3, 3))]
    frame = shapely.box(*mine).buffer(25)
    for line in LINES:
        if line.box.intersects(frame):
            if line.tracks is None:
                line.read()
                sources.look_at(r["area"])
            for t in line.tracks:
                if t.path.intersects(frame):
                    solid.append(viaduct(t, frame, r, levels, network, bake, out, far))
    return np.concatenate(solid)


def viaduct(track, frame, r, levels, network, bake, out, far):
    shapes = []

    def beam(a, b, left, right, bottom, top, finish, detail=False, solid=False, rise=0.0):
        shapes.append((a, b, left, right, bottom, top, finish, detail, solid, rise))

    # Each cross-section follows the plan and the slope of the track. Use the same break points on either side of a sheet.
    breaks = np.unique(np.round(np.concatenate([track.s, np.arange(0, track.long, 12), np.ravel(track.stations), np.ravel(track.ramps)]), 2))
    middle = shapely.points(track.at((breaks[1:] + breaks[:-1]) / 2, 0, 0)[:, :2])
    for a, b, here in zip(breaks, breaks[1:], shapely.within(middle, frame)):
        if not here or b - a < .01:
            continue
        beam(a, b, -4.25, 4.25, -1.12, -.16, STEEL)
        if any(start <= a < end for start, end in track.ramps):
            beam(a, b, -4.1, 4.1, -8, -1.11, STONE, solid=True)
        for side in (-1, 1):
            offset = side * 4.12
            beam(a, b, offset - .16, offset + .16, -1.31, .45, RIM)
            beam(a, b, offset - .10, offset + .10, 1.06, 1.16, STEEL, True)
            beam(a, min(a + .09, b), offset - .09, offset + .09, .40, 1.12, STEEL, True)
            for rail in (1.05, 2.50):
                t = side * rail
                beam(a, b, t - .075, t + .075, -.16, .01, SLEEPER, True)
            if any(start <= a < end for start, end in track.stations):
                # Island of light between the canopies, with a glazed outer wall and iron ribs.
                lo, hi = sorted((side * 3.1, side * 7.6))
                beam(a, b, lo, hi, -1.05, .91, STONE)
                beam(a, b, lo - .25, hi + .25, 5.32, 5.68, ROOF)
                edge = side * 7.46
                beam(a, b, edge - .10, edge + .10, .80, 5.32, GLASS)
                for h in (1.0, 2.25, 5.12):
                    beam(a, b, edge - .21, edge + .21, h, h + .22, RIM, True)
                for t in np.arange(a, b, 3):
                    beam(t, t + .15, edge - .21, edge + .21, .92, 5.35, STEEL, True)
            elif b - a > 2:
                for t in np.linspace(a, b, 5)[:-1]:
                    beam(t, t + (b - a) / 4, offset - .21, offset + .21, -1.14, -.97, STEEL, True, rise=1.19)
    if track.arch:
        arch(track, frame, beam)
    columns(track, frame, r, levels, network, beam)
    if not shapes:
        return np.empty((0, 3, 3))
    a, b, lo, hi, bot, top, finish, detail, solid, rise = np.array(shapes).T
    v = np.stack([track.at(a, lo, bot), track.at(b, lo, bot + rise), track.at(b, hi, bot + rise), track.at(a, hi, bot),
                  track.at(a, lo, top), track.at(b, lo, top + rise), track.at(b, hi, top + rise), track.at(a, hi, top)], axis=1)
    # Clockwise from outside, for both the mesh and the collision triangles.
    q = bake.to_game(v[:, [[0, 1, 2, 3], [7, 6, 5, 4], [4, 5, 1, 0], [5, 6, 2, 1], [6, 7, 3, 2], [7, 4, 0, 3]]])
    p = bake.quads(q.reshape(-1, 4, 3))
    n = np.cross(p[:, 2] - p[:, 0], p[:, 1] - p[:, 0])
    n /= np.linalg.norm(n, axis=1)[:, None]
    normals = np.repeat(n[:, None], 3, axis=1)
    colors = np.repeat(np.column_stack([COLORS[finish.astype(int)], np.zeros(len(a))]), 12, axis=0)
    keys = bake.chunk_of(p.mean(axis=1)[:, [0, 2]])
    for target, use in ((out, slice(None)), (far, np.repeat(detail == 0, 12))):
        target.add(p[use], normals[use], colors[use], (.50, bake.PAINTED), keys[use])
    return p[np.repeat(solid == 1, 12)]


def columns(track, frame, r, levels, network, beam):
    """Pairs of columns. One moves along the median if it would otherwise stand on a crossing."""
    # At Barbès the survey marks the entire station forecourt as road. Check the actual traffic lanes.
    room = track.path.buffer(40)
    blocked = [f for f, k in zip(r["faces"], r["kinds"]) if k in (G.CURB, G.HOUSE, G.WALL, G.WATER) and f.intersects(room)]
    obstacles = shapely.STRtree(blocked)
    lanes = np.array([LineString(l["points"]) for k in ("lanes", "turns") for l in network[k]], dtype=object)
    traffic = shapely.STRtree(lanes[shapely.intersects(lanes, room)])
    paths = shapely.linestrings(network["paths"][network["links"][:, :2]])
    walks = shapely.STRtree(paths[shapely.intersects(paths, room)])
    start = track.ramps[0][1] + 17 if track.ramps and track.ramps[0][0] < 200 else 8
    for place in np.arange(start, track.long - 2, GAUGE):
        if any(a - 2 < place < b + 2 for a, b in track.ramps) or track.arch and track.arch[0] - 6 < place < track.arch[1] + 6:
            continue
        if not frame.contains(Point(track.at([place], 0, 0)[0, :2])):
            continue
        for t in place + np.array([0, 3, -3, 6, -6, 9, -9]):
            feet = track.at([t, t], np.array([-3.15, 3.15]), 0)
            points = shapely.points(feet[:, :2])
            if any(tree.query(points, predicate="dwithin", distance=d).size
                   for tree, d in ((traffic, 2.6), (obstacles, 1.1), (walks, 1.05))):
                continue
            bottom = levels.at(np.zeros(2), *feet[:, :2].T) - feet[:, 2]
            if max(bottom) > -2.7:
                continue
            for offset, base in zip((-3.15, 3.15), bottom):
                beam(t - .36, t + .36, offset - .36, offset + .36, base - .65, -1.06, STEEL, solid=True)
                for lo, hi, w, color in ((base - .6, base + .87, .58, STONE), (-1.88, -1.05, .74, RIM)):
                    beam(t - w, t + w, offset - w, offset + w, lo, hi, color, True)
            beam(t - .43, t + .43, -4.44, 4.44, -1.53, -1.05, RIM)
            break


def arch(track, frame, beam):
    """The Viaduc d'Austerlitz (1904): two steel arches of 140 m from bank to bank. The track hangs from their upper part."""
    first, last = track.arch
    rail = lambda s: np.interp(s, track.s, track.z)
    foot, top = G.RIVER + 3.2, rail((first + last) / 2) + 12.0
    high = lambda s: foot + (top - foot) * (1 - (2 * (s - first) / (last - first) - 1) ** 2) - rail(s)      # above the rails there
    steps = np.linspace(first, last, 41)
    inside = shapely.within(shapely.points(track.at((steps[1:] + steps[:-1]) / 2, 0, 0)[:, :2]), frame)
    for k, (a, b) in enumerate(zip(steps, steps[1:])):
        if not inside[k]:
            continue
        lo, hi = high(a), high(b)
        # Deeper towards the haunches, slender at the feet and at the top.
        half = lambda s: .75 + .65 * math.sin(2 * math.pi * abs((s - first) / (last - first) - .5) if s not in (first, last) else 0)
        u, w = half(a), half(b)
        for side in (-1, 1):
            o = side * 4.95
            beam(a, b, o - .32, o + .32, lo + u - .22, lo + u + .16, RIM, rise=hi + w - lo - u)
            beam(a, b, o - .32, o + .32, lo - u - .16, lo - u + .22, RIM, rise=hi - w - lo + u)
            beam(a, b, o - .07, o + .07, lo - u, lo - u + .20, STEEL, rise=hi + w - lo + u - .2)
            beam(a, b, o - .07, o + .07, lo + u - .20, lo + u, STEEL, True, rise=hi - w - lo - u + .2)
            beam(a - .09, a + .09, o - .2, o + .2, lo - u, lo + u, STEEL)
            # What hangs from it, and further out what stands on it.
            if k % 2 == 0 and lo - u > .6:
                beam(a - .1, a + .1, o - .1, o + .1, -1.2, lo - u, STEEL)
            elif k % 2 == 0 and lo + u < -1.4:
                beam(a - .16, a + .16, o - .16, o + .16, lo + u, -1.1, STEEL)
            beam(a, b, *sorted((side * 4.2, side * 5.2)), -1.3, -.9, RIM)
        if lo - u > 5.2:
            # The two are held together above the trains.
            beam(a - .15, a + .15, -4.7, 4.7, lo - .2, lo + .2, STEEL)
            for v in np.arange(10):
                # Crossed bars, in short pieces that follow the curve.
                c, d = a + (b - a) * v / 10, a + (b - a) * (v + 1) / 10
                x = 9.4 * (v + .5) / 10 - 4.7
                for e in (-1, 1):
                    beam(c, d, e * x - .5, e * x + .5, high(c) - .08, high(c) + .08, STEEL, True, rise=high(d) - high(c))
    # Pylons of stone on both banks.
    for s, way in ((first, -1), (last, 1)):
        if frame.contains(Point(track.at([s], 0, 0)[0, :2])):
            a, b = sorted((s - way * 1.2, s + way * 6.5))
            down = G.RIVER - 1.5 - rail(s)
            beam(a, b, -6.6, 6.6, down, -1.15, STONE, solid=True)
            for side in (-1, 1):
                lo, hi = sorted((side * 4.7, side * 6.9))
                beam(a, b, lo, hi, -1.2, 2.3, STONE, solid=True)
                beam(a - .25, b + .25, lo - .25, hi + .25, 2.3, 2.75, STONE)
                beam(a + .6, b - .6, lo + .3, hi - .3, 2.75, 3.6, STONE)
