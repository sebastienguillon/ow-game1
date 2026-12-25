"""The elevated part of line 2 from the ramp at Anvers to Stalingrad, in the two levels of detail of a chunk."""
import numpy as np
import shapely

import ground as G
import sources

# Bay ends and platform roofs follow the register. Coordinates along the viaduct are Lambert x, in metres.
STATIONS = ((652338, 652413), (653059, 653134), (653455, 653530))  # Barbès, La Chapelle, Stalingrad
STEEL, RIM, SLEEPER, STONE, ROOF, GLASS = range(6)
COLORS = np.array([(.085, .145, .131), (.18, .24, .21), (.077, .063, .056),
                   (.47, .425, .35), (.26, .29, .32), (.036, .064, .075)])


def axis():
    """The register splits the line at each railway crossing and station. Keep its surveyed rail heights."""
    bounds = shapely.box(652050, 6865000, 653650, 6865210)
    sources.look_at(bounds.bounds, 0)
    parts = []
    for g, p in sources.layer("troncon_de_voie_ferree"):
        if p["nature"] == "Métro" and p["position_par_rapport_au_sol"] in ("0", "1", "2"):
            line = shapely.geometry.shape(g)
            if line.intersects(bounds):
                parts.append(line)
    line = shapely.line_merge(shapely.MultiLineString(parts))
    coords = shapely.get_coordinates(line, include_z=True)
    if coords[0, 0] > coords[-1, 0]:
        coords = coords[::-1]
    return coords[coords[:, 0] < 653700]


def build(mine, r, levels, network, bake, out, far):
    """Draw the deck and station canopies above the street. Only the supporting piers stop the player."""
    empty = np.empty((0, 3, 3))
    if not shapely.box(*mine).intersects(shapely.box(652129, 6865010, 653600, 6865140)):
        return empty
    x, y, z = axis().T
    sources.look_at(r["area"])
    # The crossing above the Nord tracks needs enough clearance for the road deck and its overhead lights.
    z = np.maximum(z, np.interp(x, [652770, 652810, 652942, 652995], [0, 65, 64.5, 0]))
    shapes = []

    def beam(a, b, left, right, bottom, top, finish, detail=False, solid=False, rise=0.0):
        shapes.append((a, b, left, right, bottom, top, finish, detail, solid, rise))

    # Each cross-section follows the plan and the slope of the track. Use the same break points on either side of a sheet.
    breaks = np.unique(np.r_[x, np.arange(x[0], x[-1], 12), np.ravel(STATIONS), 652251])
    for a, b in zip(breaks, breaks[1:]):
        if b < mine[0] - 25 or a > mine[2] + 25 or b - a < .01:
            continue
        beam(a, b, -4.25, 4.25, -1.12, -.16, STEEL)
        if a < 652251:
            # The first 120 m climb out of a cutting between the two carriageways.
            beam(a, b, -4.1, 4.1, -8, -1.11, STONE, solid=True)
        for side in (-1, 1):
            offset = side * 4.12
            beam(a, b, offset - .16, offset + .16, -1.31, .45, RIM)
            beam(a, b, offset - .10, offset + .10, 1.06, 1.16, STEEL, True)
            beam(a, a + .09, offset - .09, offset + .09, .40, 1.12, STEEL, True)
            for rail in (1.05, 2.50):
                t = side * rail
                beam(a, b, t - .075, t + .075, -.16, .01, SLEEPER, True)
            if any(start <= a < end for start, end in STATIONS):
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

    # Move a pair of columns along the median if it would otherwise stand on a crossing.
    # At Barbès the survey marks the entire station forecourt as road. Check the actual traffic lanes.
    blocked = [f for f, k in zip(r["faces"], r["kinds"]) if k in (G.CURB, G.HOUSE, G.WALL)]
    obstacles = shapely.STRtree(blocked)
    traffic = shapely.STRtree([shapely.LineString(l["points"]) for k in ("lanes", "turns") for l in network[k]
                              if l["points"][0, 0] > 651700 and l["points"][0, 1] > 6864500])
    paths = network["paths"][network["links"][:, :2]]
    paths = paths[(paths[:, 0, 0] > 652000) & (paths[:, 0, 1] > 6864930) & (paths[:, 0, 1] < 6865200)]
    walks = shapely.STRtree(shapely.linestrings(paths))
    for station in np.arange(652268, 653610, 24):
        if not mine[0] - 20 < station < mine[2] + 20:
            continue
        for t in station + np.array([0, 3, -3, 6, -6, 9, -9]):
            xy = np.array([[t, np.interp(t, x, y) + s] for s in (-3.15, 3.15)])
            points = shapely.points(xy)
            if any(tree.query(points, predicate="dwithin", distance=d).size
                   for tree, d in ((traffic, 2.6), (obstacles, 1.1), (walks, 1.05))):
                continue
            bottom = levels.at(np.zeros(2), *xy.T) - np.interp(t, x, z)
            if max(bottom) > -2.7:
                continue
            for offset, base in zip((-3.15, 3.15), bottom):
                beam(t - .36, t + .36, offset - .36, offset + .36, base - .65, -1.06, STEEL, solid=True)
                for lo, hi, w, color in ((base - .6, base + .87, .58, STONE), (-1.88, -1.05, .74, RIM)):
                    beam(t - w, t + w, offset - w, offset + w, lo, hi, color, True)
            beam(t - .43, t + .43, -4.44, 4.44, -1.53, -1.05, RIM)
            break

    if not shapes:
        return empty
    a, b, lo, hi, bot, top, finish, detail, solid, rise = np.array(shapes).T
    def vertex(at, side, height):
        return np.column_stack([at, np.interp(at, x, y) + side, np.interp(at, x, z) + height])

    v = np.stack([vertex(a, lo, bot), vertex(b, lo, bot + rise), vertex(b, hi, bot + rise), vertex(a, hi, bot),
                  vertex(a, lo, top), vertex(b, lo, top + rise), vertex(b, hi, top + rise), vertex(a, hi, top)], axis=1)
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
