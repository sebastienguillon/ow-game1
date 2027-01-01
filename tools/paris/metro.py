"""The metro where it runs above the streets, in the two levels of detail of a chunk: line 2 from the ramp at Anvers to the one behind
Jaurès, line 5 from Saint-Marcel through the Gare d'Austerlitz, over the Seine and down the loop to the Quai de la Rapée, and line 6 in
three pieces: from the Seine to Pasteur, from the cutting of Saint-Jacques to Corvisart, and from Place d'Italie to Bercy.

The rails follow the register, which knows where they lie. Its heights are only filled in on lines 5 and 6 and up to 2 m off, so those come from the laser scan.
All is measured along the track (m)."""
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
    track climbs out of the ground between walls. arch: the feet of an arch that carries the track. cuts: where it lies in an open cutting
    (its walls are TRENCHES in ground.py). arcade: where arches of stone carry it over a bridge. bare: where bridges.py draws the columns. rail: the heights of the rails (x in the
    game, m above the sea) if not those of the register; then the box is where the line begins and ends. first: the same for its western end alone, up to the last x given.
    heights: the same for a line that turns back: places on it (x and z in the game) and the height of the rails there, in the game as well. path: with True these places are the line itself, and the register isn't asked."""

    def __init__(self, box, stations=(), ramps=(), arch=None, cuts=(), arcade=None, rail=None, bare=None, first=None, heights=(), path=False):
        self.path = path
        self.box, self.stations, self.ramps, self.arch = shapely.box(*box), stations, ramps, arch
        self.cuts, self.arcade, self.rail, self.bare, self.first, self.heights = cuts, arcade, rail, bare, first, heights
        self.tracks = None

    def read(self):
        """The register splits the line at each railway crossing and station. Keep its surveyed rail heights."""
        if self.path:
            self.tracks = [Track(self, np.array([(652000 + x, 6861800 - z, h + 28) for x, z, h in self.heights]))]
            return
        sources.look_at(self.box.bounds, 0)
        parts = []
        for g, p in sources.layer("troncon_de_voie_ferree"):
            if p["nature"] == "Métro" and p["position_par_rapport_au_sol"] in ("0", "1", "2"):
                line = shapely.geometry.shape(g)
                if line.intersects(self.box):
                    parts.append(line)
        self.tracks = []
        lines = shapely.line_merge(shapely.MultiLineString(parts))
        for line in shapely.get_parts(lines.intersection(self.box) if self.rail else lines):
            c = shapely.get_coordinates(line, include_z=True)
            c = c[::-1] if c[0, 0] > c[-1, 0] else c
            c = c[np.append(True, np.hypot(*np.diff(c[:, :2], axis=0).T) > .01)]
            if self.rail:
                if not any(line.distance(Point(q)) < 30 for pair in self.stations for q in pair):
                    continue                                                  # Line 5 leaves its tunnel in the box of line 6. Until 2026-12-31 a piece of it stood 21 m above its rails there.
                far = np.array(self.rail, float) + [652000, 0]
                x = np.union1d(c[:, 0], far[(far[:, 0] > c[0, 0]) & (far[:, 0] < c[-1, 0]), 0])
                c = np.column_stack([x, np.interp(x, c[:, 0], c[:, 1]), np.interp(x, *far.T)])
            if self.first:
                far = np.array(self.first, float) + [652000, 0]
                n = np.searchsorted(c[:, 0], far[-1, 0])                      # up to there it runs from west to east
                x = np.union1d(c[:n, 0], far[(far[:, 0] > c[0, 0]), 0])
                c = np.vstack([np.column_stack([x, np.interp(x, c[:n + 1, 0], c[:n + 1, 1]), np.interp(x, *far.T)]), c[n:]])
            if self.heights:
                s = np.append(0, np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T)))
                path = LineString(c[:, :2])
                known = sorted((path.project(p), h + 28) for x, z, h in self.heights for p in [Point(652000 + x, 6861800 - z)] if path.distance(p) < 3)
                at = np.unique(np.round(np.concatenate([s, [k for k, _ in known]]), 2))
                c = np.column_stack([np.interp(at, s, c[:, 0]), np.interp(at, s, c[:, 1]), np.interp(at, *np.array(known).T)])
            self.tracks.append(Track(self, c))


class Track:
    """A piece of a line without a gap."""

    def __init__(self, line, c):
        self.x, self.y, z = c.T
        # The crossing above the Nord tracks needs enough clearance for the road deck and its overhead lights. From there it runs down to La Chapelle: until 2026-12-31 the rails fell by 2 m within 4 m (rails.again).
        self.z = np.maximum(z, np.where(self.y > 6865000, np.interp(self.x, [652770, 652810, 652942, 653056], [0, 65, 64.5, 61.6], right=0), 0))
        d = np.diff(c[:, :2], axis=0)
        long = np.hypot(*d.T)
        self.s = np.append(0, np.cumsum(long))
        left = np.column_stack([-d[:, 1], d[:, 0]]) / long[:, None]
        self.left = np.vstack([left[:1], left[:-1] + left[1:], left[-1:]])
        self.left /= np.linalg.norm(self.left, axis=1)[:, None]
        self.path = LineString(c[:, :2])
        self.long = self.s[-1]
        near = lambda pairs: [tuple(sorted(self.path.project(Point(q)) for q in pair)) for pair in pairs if all(self.path.distance(Point(q)) < 30 for q in pair)]
        self.stations, self.ramps, self.cuts = near(line.stations), near(line.ramps), near(line.cuts)
        self.arcade = (near([line.arcade]) or [None])[0] if line.arcade else None
        self.bare = (near([line.bare]) or [None])[0] if line.bare else None
        self.arch = (near([line.arch]) or [None])[0] if line.arch else None

    def at(self, s, side, up):
        """Places beside the track, `up` above the rails."""
        n = np.column_stack([np.interp(s, self.s, self.left[:, k]) for k in (0, 1)])
        n /= np.linalg.norm(n, axis=1)[:, None]
        return np.column_stack([np.interp(s, self.s, self.x) + n[:, 0] * side, np.interp(s, self.s, self.y) + n[:, 1] * side, np.interp(s, self.s, self.z) + up])


here = lambda *q: tuple((652000 + x, 6861800 - z) for x, z in q)
LINES = (
    Line((652050, 6864440, 653830, 6865210),
        # Barbès, La Chapelle, Stalingrad and Jaurès.
        stations=[((a, 6865100), (b, 6865100)) for a, b in ((652338, 652413), (653059, 653134), (653455, 653530))] + [((653814, 6864858), (653815, 6864783))],
        # Out of a cutting between the two carriageways, at both ends. In the west the register has the rails 1 m below the street where the tunnel begins, with heights that are only filled in: a train needs 4.4 m there. The
        # chunks baked before 2026-12-31 have the old ones: the game takes that piece of the viaduct away and draws it anew (scripts/rail/rail_deck.gd).
        ramps=[((652130, 6865024), (652251, 6865046)), ((653814.6, 6864616), (653814.5, 6864470))], first=((130, 61.2), (285, 67.2))),
    # Line 5 comes out of its tunnel in the grounds of the Salpêtrière, between two walls that carry it up to its viaduct, and goes down the same way behind the Seine. Over the river it keeps the register's height, 0.5 m too
    # low, because the arches hang on it. The gap in the hall of the Gare d'Austerlitz is the game's (scripts/rail/rail_gallery.gd).
    Line((653100, 6860070, 653800, 6860790), ramps=[here((1148.6, 1684.6), (1177.2, 1626.5)), here((1681.0, 1112.0), (1600.3, 1025.1))], arch=((653556.0, 6860529.0), (653659.0, 6860619.5)),
        heights=((1117.2, 1747.2, 11.95), (1130.7, 1720.4, 12.84), (1144.1, 1693.6, 13.94), (1157.5, 1666.7, 15.12), (1166.3, 1648.8, 16.01), (1175.1, 1630.8, 16.76), (1184.2, 1613.0, 17.15), (1198.1, 1586.4, 17.33),
            (1216.0, 1550.6, 17.28), (1229.5, 1523.8, 16.98), (1256.1, 1470.1, 15.80), (1282.6, 1428.0, 14.85), (1316.9, 1408.0, 14.02), (1355.0, 1395.8, 13.24), (1373.9, 1389.2, 13.08), (1397.2, 1378.7, 13.0),
            (1475.7, 1333.2, 13.0), (1484.4, 1328.3, 12.92), (1508.9, 1311.0, 12.30), (1524.4, 1298.3, 11.72), (1539.4, 1285.1, 11.08), (1556.7, 1270.2, 10.5), (1662.7, 1174.6, 10.5), (1675.9, 1154.4, 10.22), (1681.4, 1135.2, 9.55),
            (1681.5, 1115.2, 8.64), (1676.5, 1096.0, 7.78), (1660.2, 1071.0, 6.68), (1640.0, 1048.8, 5.65), (1623.6, 1037.6, 4.83), (1606.0, 1028.1, 4.05), (1600.3, 1025.1, 3.85))),
    # Behind a street that covers it lies its station Quai de la Rapée in a cutting, and then its bridge over the mouth of the canal. The game draws both (scripts/rail/rail_quay.gd).
    Line((653430, 6860830, 653540, 6861000), cuts=[here((1438.4, 808.9), (1526.1, 971.8))],
        heights=((1438.4, 808.9, 5.35), (1439.1, 828.9, 6.24), (1442.8, 848.5, 6.78), (1447.8, 867.9, 7.3), (1468.2, 902.0, 7.3), (1480.9, 917.4, 7.17), (1493.7, 932.8, 6.74), (1506.5, 948.2, 6.02), (1519.3, 963.6, 5.25), (1526.1, 971.8, 4.85))),
    # Line 6. Passy lies beyond the map; Bir-Hakeim, Dupleix, La Motte-Picquet, Cambronne and Sèvres-Lecourbe.
    Line((647602, 6860545, 649548, 6862190),
        stations=[here(*q) for q in (((-4121, 60), (-4164, -6)), ((-3811, 427), (-3877, 395)), ((-3414, 620), (-3481, 588)), ((-3125, 756), (-3193, 725)), ((-2646, 971), (-2702, 946)))],
        ramps=[here((-2571, 1024), (-2505, 1152))], cuts=[here((-2505, 1152), (-2453, 1254))],
        rail=((-4400, 42.8), (-4117, 42.8), (-4106, 42.4), (-4074, 41.1), (-4042, 40.3), (-3887, 40.4), (-3761, 40.3), (-3725, 40.6), (-3635, 41.4), (-3527, 42.5), (-3401, 42.8), (-3347, 42.8), (-3202, 43.8),
            (-2573, 44.0), (-2564, 43.9), (-2545, 43.0), (-2500, 40.65), (-2452, 38.6)), bare=here((-4353, -258), (-4198, -92))),
    # Saint-Jacques, Glacière and Corvisart.
    Line((651300, 6859020, 652456, 6859430),
        stations=[here(*q) for q in (((-621, 2407), (-690, 2378)), ((-157, 2605), (-222, 2578)), ((343, 2732), (285, 2759)))],
        ramps=[here(*q) for q in (((-540, 2442), (-396, 2503)), ((-346, 2525), (-249, 2566)), ((262, 2769), (376, 2716)))], cuts=[here(*q) for q in (((-698, 2375), (-548, 2438)), ((376, 2716), (456, 2680)))],
        rail=((-700, 51.15), (-580, 51.15), (-543, 51.45), (-506, 52.0), (-470, 52.7), (-440, 53.1), (-378, 53.1), (-341, 52.7), (-304, 51.7), (-280, 51.2), (-28, 51.0), (82, 51.2), (156, 52.6), (250, 52.9), (378, 52.65),
            (414, 51.8), (456, 50.7))),
    # Nationale, Chevaleret, Quai de la Gare, and the bridge of Bercy.
    Line((652948, 6859270, 654425, 6860230),
        stations=[here(*q) for q in (((1262, 2356), (1200, 2387)), ((1657, 2161), (1594, 2192)), ((1996, 1931), (1946, 1967)))],
        ramps=[here(*q) for q in (((1037, 2467.6), (1121, 2426)), ((2254, 1728.5), (2338, 1660)))], cuts=[here(*q) for q in (((948, 2511), (1037, 2467.6)), ((2338, 1660), (2424, 1593.5)))],
        arcade=here((2051, 1892.5), (2175, 1792.5)),
        rail=((948, 51.4), (989, 52.35), (1061, 54.55), (1115, 56.1), (1187, 56.25), (1276, 56.1), (1330, 54.5), (1402, 51.9), (1456, 49.8), (1491, 48.5), (1527, 47.5), (1671, 47.2), (1758, 46.7), (1825, 45.6), (1857, 44.1), (1888, 43.0),
            (1919, 42.1), (2173, 41.9), (2189, 41.5), (2204, 40.7), (2235, 38.9), (2266, 37.6), (2329, 34.3), (2391, 31.2), (2424, 29.6))))

# Line 8 over the Marne, for rails.py and network.py alone: overpasses.py draws the deck, with the register's heights, which are up to 1.8 m too high there, and the game takes that away and draws the real bridge
# (scripts/rail/rail_marne.gd). These are of the scan, which has the gravel, and 12 cm more.
MARNE = Line((657150, 6857450, 657400, 6857800), heights=(
    (5193.0, 4033.0, 14.60), (5206.5, 4052.8, 14.42), (5219.5, 4073.0, 14.29), (5235.1, 4098.6, 14.14), (5250.5, 4124.4, 13.92), (5256.7, 4134.7, 13.76), (5262.9, 4144.9, 13.53), (5269.0, 4155.2, 13.23), (5281.4, 4175.8, 12.60),
    (5293.7, 4196.4, 11.60), (5306.1, 4217.0, 10.62), (5318.4, 4237.6, 9.66), (5330.7, 4258.2, 8.72), (5340.0, 4273.6, 7.98), (5350.0, 4288.6, 7.14), (5360.7, 4303.0, 6.41), (5374.5, 4320.2, 5.50)))

# Line 13 from behind the edge of the map, where it comes from Châtillon, through Malakoff to its tunnel: for rails.py and network.py alone, because all of it is drawn by the game (scripts/rail/rail_bank.gd, rail_malakoff.gd).
# The path is the register's, with the middle between its two tracks where these part before Châtillon. Its heights there are 0.4 to 1.8 m too high: these are of the scan, which has the gravel, and 12 cm more.
MALAKOFF = Line((648200, 6856900, 648800, 6858250), path=True,
    heights=((-3251.0, 4884.0, 55.45), (-3268.0, 4850.0, 55.45), (-3284.0, 4817.0, 55.45), (-3300.0, 4788.0, 55.45), (-3306.5, 4778.0, 55.45), (-3331.0, 4741.0, 55.45), (-3351.5, 4711.4, 55.45),
        (-3365.8, 4692.1, 55.40), (-3380.1, 4672.1, 55.27), (-3394.5, 4652.1, 55.04), (-3423.1, 4612.2, 54.34), (-3460.9, 4554.9, 53.22), (-3467.8, 4545.2, 53.01), (-3509.5, 4483.7, 51.68),
        (-3551.3, 4422.2, 50.54), (-3566.2, 4399.6, 50.13), (-3577.4, 4381.3, 49.94), (-3588.7, 4363.0, 49.85), (-3596.6, 4351.4, 49.85), (-3638.5, 4287.3, 49.85), (-3639.4, 4286.1, 49.85),
        (-3644.9, 4276.6, 49.85), (-3650.3, 4267.1, 49.74), (-3655.8, 4257.6, 49.49), (-3661.3, 4248.2, 49.32), (-3671.6, 4227.7, 48.96), (-3681.8, 4207.2, 48.56), (-3694.3, 4180.3, 48.14),
        (-3710.9, 4138.0, 47.64), (-3718.2, 4116.1, 47.39), (-3728.6, 4079.7, 47.04), (-3733.7, 4056.4, 46.83), (-3737.2, 4037.9, 46.63), (-3741.9, 4000.5, 46.24), (-3743.1, 3980.8, 46.03),
        (-3743.8, 3941.0, 45.66), (-3742.5, 3905.2, 45.26), (-3740.9, 3884.8, 44.92), (-3738.1, 3863.3, 44.43), (-3735.5, 3848.6, 44.00), (-3730.5, 3830.0, 43.30), (-3725.5, 3811.5, 42.53),
        (-3710.4, 3774.0, 40.89), (-3701.8, 3756.9, 40.11), (-3690.5, 3738.2, 39.20), (-3680.7, 3723.5, 38.47), (-3667.6, 3705.9, 37.58), (-3593.3, 3619.9, 32.91)))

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
        within = lambda pieces: any(start <= a < end for start, end in pieces)
        cut, ramp = within(track.cuts), within(track.ramps)
        if not cut:
            beam(a, b, -4.25, 4.25, -1.12, -.16, STEEL)
        if ramp:
            beam(a, b, -4.1, 4.1, -8, -1.11, STONE, solid=True)
        for side in (-1, 1):
            offset = side * 4.12
            if not cut:
                beam(a, b, offset - .16, offset + .16, -1.31, .45, RIM)
                beam(a, b, offset - .10, offset + .10, 1.06, 1.16, STEEL, True)
                beam(a, min(a + .09, b), offset - .09, offset + .09, .40, 1.12, STEEL, True)
            for rail in (1.05, 2.50):
                t = side * rail
                beam(a, b, t - .075, t + .075, -.16, .01, SLEEPER, True)
            if within(track.stations):
                # Island of light between the canopies, with a glazed outer wall and iron ribs.
                lo, hi = sorted((side * 3.1, side * 7.6))
                beam(a, b, lo, hi, -4.5 if ramp else -1.05, .91, STONE)
                beam(a, b, lo - .25, hi + .25, 5.32, 5.68, ROOF)
                edge = side * 7.46
                if cut:
                    for t in np.arange(a, b, 6):
                        beam(t, t + .2, side * 5.6 - .1, side * 5.6 + .1, .91, 5.35, STEEL)
                    continue
                beam(a, b, edge - .10, edge + .10, .80, 5.32, GLASS)
                for h in (1.0, 2.25, 5.12):
                    beam(a, b, edge - .21, edge + .21, h, h + .22, RIM, True)
                for t in np.arange(a, b, 3):
                    beam(t, t + .15, edge - .21, edge + .21, .92, 5.35, STEEL, True)
    if track.arch:
        arch(track, frame, beam)
    if track.arcade:
        arcade(track, frame, levels, beam)
    for a, b in track.cuts:
        # The black mouth of the tunnel at its end.
        end = 0 if a < 3 else track.long if b > track.long - 3 else None
        if end is not None and frame.contains(Point(track.at([end], 0, 0)[0, :2])):
            beam(max(end - .3, 0), min(end + .3, track.long), -3.7, 3.7, -.2, 3.9, SLEEPER)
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
        if any(a - 2 < place < b + 2 for a, b in (*track.ramps, *track.cuts, *([track.arcade] if track.arcade else []), *([track.bare] if track.bare else []))) or track.arch and track.arch[0] - 6 < place < track.arch[1] + 6:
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


def arcade(track, frame, levels, beam):
    """On the Pont de Bercy (1909): two rows of narrow arches of stone, with a way between them."""
    first, last = track.arcade
    n = int(round((last - first) / 6.2))
    step = (last - first) / n
    wide, steps = step - 1.5, 5
    for i in range(n + 1):
        s = first + i * step
        q = track.at([s, s + step / 2], 0, 0)
        if not frame.contains(Point(q[0, :2])):
            continue
        down = float(levels.at(np.zeros(1), *q[:1, :2].T)[0] - q[0, 2])
        spring = -1.7 - wide / 2
        for side in (-1, 1):
            lo, hi = sorted((side * 2.5, side * 3.75))
            beam(s - .75, s + .75, lo, hi, down - .6, -1.1, STONE, solid=True)
            for bottom, top, more in ((down - .6, down + .55, .12), (spring - .3, spring, .1)):
                beam(s - .75 - more, s + .75 + more, lo - more, hi + more, bottom, top, STONE, True)
            if i < n:
                # The ring of each arch, and the wall above it.
                x = -np.cos(np.linspace(0, math.pi, 2 * steps + 1)) * wide / 2
                y = spring + np.sqrt(np.maximum(wide * wide / 4 - x * x, 0))
                for k in range(2 * steps):
                    a, b = s + step / 2 + x[k], s + step / 2 + x[k + 1]
                    beam(a, b, lo - .06, hi + .06, y[k], y[k] + .5, STONE, rise=y[k + 1] - y[k])
                    beam(a, b, lo, hi, max(y[k], y[k + 1]) + .1, -1.1, STONE)
    breaks = np.linspace(first - .75, last + .75, 12)
    for a, b in zip(breaks, breaks[1:]):
        if frame.contains(Point(track.at([(a + b) / 2], 0, 0)[0, :2])):
            beam(a, b, -4.3, 4.3, -1.35, -1.05, STONE)
            for side in (-1, 1):
                lo, hi = sorted((side * 3.95, side * 4.3))
                beam(a, b, lo, hi, -1.1, .95, STONE)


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
