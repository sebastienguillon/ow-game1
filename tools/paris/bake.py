"""Turns the downloaded map data into the game's Paris (assets/paris/).

    python tools/paris/fetch.py                  downloads the data (once, about 5 GB)
    python tools/paris/bake.py                   all steps, about 25 minutes
    python tools/paris/bake.py terrain           from that step on, with the results of an earlier run
    python tools/paris/bake.py terrain 2_1 3_1   only for these sheets of the map
    python tools/paris/bake.py seams             looks for places where neighbouring sheets do not agree

The map is made in sheets of 1000 x 800 m, several at a time: sheet 0_0 is the north-west corner, 1_0 the one to its east. Each is worked
out with a margin around it, so that it fits its neighbours, and only its own part is kept.

Steps: around (around.py: what is seen from afar; not part of a run for single sheets); for each sheet ground (ground.py: what each piece of
ground is; seams.py then settles what neighbours see differently), terrain (parks.py lays out paths and lawns, terrain.py gives the ground its heights and triangles) and buildings (buildings.py:
roofs and facades; parks.py finds the trees, cafes.py places for terraces); for the whole map landmarks (notre_dame.py, churches.py, churches_west.py, churches_east.py, palaces.py, louvre.py, towers.py, monuments.py, monuments_east.py,
monuments_south.py, monuments_west.py, monuments_north_east.py, villette.py, monuments_ring_south.py, monuments_centre.py, monuments_left_bank.py, churches_parish.py, the palaces, fronts and statues in monuments_state.py, monuments_squares.py, monuments_theatres.py, monuments_statues.py and
monuments_fountains.py; only those that changed are built again) and roads (roads.py makes lanes, lights, crosswalks, and footpaths that go around the landmarks); and
for each sheet the export: crossings.py (bridges), stairs.py (steps), street_things.py (lamps, traffic lights, benches, name plates), and here: everything is cut
into chunks of 200 m, as scripts/paris/paris_map.gd reads them: chunk_x_y.bin, for when the player comes near. far_i_j.bin has all the
chunks of a sheet as they are seen from afar and is always in memory, sheet_i_j.bin has the pictures of a sheet, ground_i_j.bin the heights
to stand on (in memory near the player), map.bin is for the whole map, overview.bin has the pictures of all sheets in small (overview.py),
streets.bin where the GPS finds each street (street_list.py), labels.bin where its name stands on the big map (map_names.py), phones.bin where the telephone booths stand (phones.py),
stops.bin says where cars wait before a junction (stops.py; before that, side_lanes.py finds a way on for lanes that roads.py had to leave out, circles.py gives large roundabouts
their lanes, across.py takes away what stands across a street and lays ramps where it jumps, island.py draws the ways from two bridges down to the Île aux Cygnes, straight.py takes the swings out of the white lines, clear_lanes.py leads lanes around what stands in them, and walks.py footpaths around walls), groups.bin between which junctions cars could lock each other up (groups.py), lights.bin when the traffic lights change (lights.py),
merges.bin where cars on the ring road fall in one behind the other (merges.py),
buses.bin where a bus fits (buses.py), zoo.bin which animals live in the zoo of Vincennes and where they can walk (zoo_animals.py), rails.bin where the trains of the métro run and when (rails.py), railway.bin those of the main lines and station_lyon.bin the Gare de Lyon from the inside (railway.py), and each landmark_N.bin holds one famous building.

The game's origin is Lambert 93 (652000, 6861800), 28 m above the sea: x to the east, z to the south.
"""
import concurrent.futures
import copy
import ctypes
import glob
import hashlib
import math
import multiprocessing
import os
import pickle
import sys
import time

import numpy as np
import shapely
from scipy import ndimage

import across
import around as AR
import buildings as BU
import buses
import cafes as CF
import churches as CH
import churches_east as CE
import churches_west as CW
import circles
import clear_lanes
import closing
import night
import crossings as X
import figures
import pedestals as PD
import evenly
import former as FO
import map_names
import merges
import monuments_modern as MX
import monuments_north_east as MN
import fire_stations as FS
import stations_brick as SB
import stations_brigade as SG
import stations_court as SC
import stations_modern as SX
import stations_royal as SR
import stations_south as SZ
import stations_stone as SN
import stations_yard as SY
import monuments_centre as MC
import bridges as BR
import chapels as CQ
import chapels_small as CB
import churches_parish as CP
import churches_small as CX
import churches_more as CY
import churches_quarters as CZ
import churches_suburbs as CU
import temples as TE
import monuments_gardens as GA
import memorials as GM
import monuments_tombs as GR
import monuments_left_bank as ML
import monuments_ring_south as MR
import monuments_south as MS
import monuments_squares as SQ
import monuments_state as MT
import monuments_fountains as MF
import monuments_statues as MA
import fronts as FR
import monuments_theatres as TH
import monuments_trades as TR
import champs_elysees as CC
import hospitals as HO
import town_halls as HV
import town_halls_more as HX
import small_sights as SI
import cite_universitaire as CI
import outskirts as OS
import war_memorials as WM
import playhouses as PH
import stores as KA
import high_rises as HR
import tower_blocks as TB
import defense as LD
import front_de_seine as FD
import pioneers as PN
import warehouses as WH
import barracks as BA
import museums as MU
import famous_cafes as FC
import mansions as HM
import latin as LQ
import marais as MZ
import ministries as MY
import monuments_sport as SP
import monuments_west as MW
import monuments_woods as WO
import notre_dame as ND
import palaces as PA
import towers as TW
import monuments as MO
import monuments_east as ME
import ground as G
import groups
import holodeck
import lights
import louvre as LV
import metro
import metro_entrances as MM
import metro_roofs as MQ
import overpasses
import overview
import packed
import parks as PK
import passages
import phones
import ring
import ring_edges as RE
import roads as R
import seams as SM
import side_lanes
import sounds as SO
import sources
import stairs as SA
import stops
import straight
import street_list
import street_things as ST
import terrain as T
import villette as VI
import walks
import zoo
import rails
import railway
import zoo_animals
import zoo_rocks as ZR
from extent import AREA, CHUNK, CHUNKS, SHEET, SHEETS, core, square

MARGIN = 160
AT_ONCE = max(1, int(os.environ.get("BAKE_SHEETS", 3)))  # each sheet takes up to 2 GB of memory
ORIGIN = np.array([652000.0, 6861800.0, 28.0])
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "paris")
OUTLINE = shapely.simplify(shapely.union_all([shapely.box(*square(*c)) for c in sorted(CHUNKS)]), .01)          # of the map
shapely.prepare(OUTLINE)

# The surfaces of ParisLook, in the same order.
LIMESTONE, PLASTER, ZINC, SLATE, COBBLES, GRANITE, ASPHALT, CONCRETE, GRASS, GRAVEL, BRICK, PAVING = range(12)
# Styles of paris.gdshader.
SURFACE, STREET = 0, 1
PAINTED, MARKING, CARPET = 3, 9, 10
GROUND = {      # kind: surface, tint, style
    G.STREET: (ASPHALT, (.20, .20, .21), STREET), G.BRIDGE: (ASPHALT, (.20, .20, .21), STREET),
    G.SIDEWALK: (ASPHALT, (.35, .345, .33), SURFACE), G.BRIDGE_WALK: (ASPHALT, (.37, .365, .35), SURFACE),
    G.COURT: (COBBLES, (.95, .95, .95), SURFACE), G.GARDEN: (GRASS, (.66, .88, .46), SURFACE),
    G.QUAY: (COBBLES, (1.25, 1.22, 1.15), SURFACE), G.WALL: (LIMESTONE, (.58, .57, .55), SURFACE),
    G.CURB: (GRANITE, (.75, .75, .75), SURFACE), G.GUTTER: (COBBLES, (.85, .85, .87), SURFACE),
    G.LANE: (COBBLES, (.95, .93, .90), SURFACE), G.PATH: (GRAVEL, (1.35, 1.18, .92), SURFACE), G.LAWN: (GRASS, (.70, .88, .50), SURFACE)}



def finish_of(kind):
    """The colour and the numbers in UV2 of a kind of ground."""
    layer, tint, style = GROUND[kind]
    return (*(v / 3 for v in tint), 0.0), (layer, style)


BALLAST = (1.0, .92, .80)            # the tint of the gravel on railways
# The middle colour of the textures (linear), for what is drawn without them from afar.
MIDDLE_COLOR = {LIMESTONE: (.537, .491, .412), COBBLES: (.151, .144, .130), GRANITE: (.336, .326, .319), ASPHALT: (.224, .217, .211), GRASS: (.055, .070, .027), GRAVEL: (.098, .099, .088)}


PACKERS = concurrent.futures.ThreadPoolExecutor(G.CORES)
writing = []


def write(name, value):
    """Packs and saves a file on another core. written() waits for them all."""
    writing.append(PACKERS.submit(packed.save, os.path.join(OUT, name), packed.variant(value)))


def written():
    """How many bytes were written since the last call."""
    size = sum(w.result() for w in writing)
    writing.clear()
    return size


def fine(a, per=256):
    """Rounded to 1/256 m: numbers with few digits in binary take less room in a file than those with few decimals."""
    return np.round(np.asarray(a) * per) / per


def to_game(p):
    """Lambert 93 (x, y, height) to the game's x, y (up), z."""
    q = np.asarray(p, float) - ORIGIN
    return np.stack([q[..., 0], q[..., 2], -q[..., 1]], axis=-1)


# --- One mesh per chunk ---------------------------------------------------------------------------

class Triangles:
    """Triangles with their finish, all over the map."""

    def __init__(self):
        self.p, self.n, self.c, self.u, self.k = [], [], [], [], []

    def add(self, p, n, color, uv2, chunk):
        m = len(p)
        self.p.append(p)
        self.n.append(n)
        self.c.append(np.broadcast_to(color, (m, 4)))
        self.u.append(np.broadcast_to(uv2, (m, 2)))
        self.k.append(chunk)

    def add_all(self, other):
        for mine, its in zip((self.p, self.n, self.c, self.u, self.k), (other.p, other.n, other.c, other.u, other.k)):
            mine += its

    def join(self):
        return [np.concatenate(a) for a in (self.p, self.n, self.c, self.u, self.k)]


def chunk_of(xz):
    return np.floor(xz / CHUNK).astype(int)


def number_of(key):
    """One number for a chunk, the same however large the map is: else every far_i_j.bin would change with the map's width.
    ParisAround and patchwork.gdshaderinc take it apart again. A 32-bit float must hold it."""
    return (int(key[1]) + 500) * 1000 + int(key[0]) + 500


def quads(q):
    """Quads as triangles, in the same turning direction."""
    return np.stack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]], axis=1).reshape(-1, 3, 3)


DROP = .62                      # cosine of the steepest slope that keeps its paving


def ground_triangles(t, out, tinted):
    p = to_game(t["pos"])
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])          # x, up, z: points up for our counterclockwise ones
    n[n[:, 1] < 0] *= -1
    # Smooth across the pieces of one kind.
    key = np.round(np.column_stack([p.reshape(-1, 3)[:, [0, 2]] * 100, np.repeat(np.isin(t["kind"], (G.QUAY,)), 3) * 1.0])).astype(np.int64)
    _, at = np.unique(key, axis=0, return_inverse=True)
    at = at.ravel()
    total = np.zeros((at.max() + 1, 3))
    np.add.at(total, at, np.repeat(n, 3, axis=0))
    total /= np.linalg.norm(total, axis=1, keepdims=True)
    smooth = total[at].reshape(-1, 3, 3)
    k = chunk_of(p.mean(axis=1)[:, [0, 2]])
    # No grass on the cliffs of the old quarries.
    flat = n[:, 1] / np.maximum(np.linalg.norm(n, axis=1), 1e-9)
    rock = (t["kind"] == G.GARDEN) & (flat < .62)
    if rock.any():
        shapely.prepare(hills := shapely.Polygon(G.GARDENS.get(G.HILLS)))
        rock &= shapely.contains_xy(hills, *t["pos"].mean(axis=1)[:, :2].T)
        out.add(p[rock], smooth[rock], (.58 / 3, .54 / 3, .46 / 3, 0.0), (LIMESTONE, SURFACE), k[rock])
    # Where a street or a yard drops to a railway or a lower street, the scan has a slope a few metres wide: in truth a wall. It gets the stones of one.
    drop = np.isin(t["kind"], (G.SIDEWALK, G.COURT, G.PATH)) & (flat < DROP) & (np.ptp(p[..., 1], axis=1) > 1.2)
    out.add(p[drop], smooth[drop], (.45 / 3, .45 / 3, .45 / 3, 0.0), (LIMESTONE, SURFACE), k[drop])
    done = rock | drop
    gravel = t["kind"] == G.PATH
    for shape, tint in tinted:
        shapely.prepare(shape)
        s = gravel & ~done
        s[s] = shapely.contains_xy(shape, *t["pos"][s].mean(axis=1)[:, :2].T)
        done |= s
        out.add(p[s], smooth[s], (*(v / 3 for v in tint), 0.0), (GRAVEL, SURFACE), k[s])
    for kind, (layer, tint, style) in GROUND.items():
        s = (t["kind"] == kind) & ~done
        if s.any():
            out.add(p[s], smooth[s], (*(v / 3 for v in tint), 0.0), (layer, style), k[s])
    # Curbs, quay walls, steps.
    q = to_game(t["quad"])
    n = np.column_stack([t["quad_normal"][:, 0], np.zeros(len(q)), -t["quad_normal"][:, 1]])
    high = (t["quad"][:, 2:, 2] - t["quad"][:, 1::-1, 2]).max(axis=1)
    tri, n3 = quads(q), np.repeat(n, 2, axis=0)
    k = np.repeat(chunk_of((q.mean(axis=1) - n * 0.01)[:, [0, 2]]), 2, axis=0)
    stone = np.repeat(high > 0.45, 2)
    for s, (layer, tint) in ((stone, (LIMESTONE, .55)), (~stone, (GRANITE, .75))):
        out.add(tri[s], np.repeat(n3[s][:, None], 3, axis=1), (tint / 3, tint / 3, tint / 3, 0.0), (layer, SURFACE), k[s])


def roof_triangles(b, home_chunk, out):
    B = b["buildings"]
    p = to_game(b["pos"])
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    n[n[:, 1] < 0] *= -1
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    of = b["roof_of"]
    roof = np.array([h["roof"] for h in B])[of]
    seed = np.array([h["seed"] for h in B])[of]
    steep = n[:, 1] < 0.72
    color = np.zeros((len(p), 4))
    uv2 = np.zeros((len(p), 2))
    shade = 0.85 + 0.3 * ((seed * 37) % 100) / 100

    def finish(s, layer, tint):
        color[s, :3] = np.array(tint) / 3 * shade[s, None]
        uv2[s, 0] = layer
    finish(np.ones(len(p), bool), ZINC, (.62, .63, .64))
    finish((roof == BU.SLATE) & steep, SLATE, (1.0, 1.0, 1.0))
    finish((roof == BU.TILES), SLATE, (2.5, 1.55, 1.1))
    finish(roof == BU.FLAT, GRAVEL, (.9, .9, .9))
    special = np.array([h["special"] for h in B])[of]
    finish(special & ~(n[:, 1] < 0.30), SLATE, (1.15, 1.15, 1.15))
    finish(special & (n[:, 1] < 0.30), LIMESTONE, (.66, .65, .63))
    color[:, 3] = seed / 255
    k = home_chunk[of]
    out.add(p, np.repeat(n[:, None], 3, axis=1), 0, 0, k)
    out.c[-1], out.u[-1] = color, uv2
    # Party walls: rough plaster, or the stone of a parapet.
    q = to_game(b["quad"])
    d = q[:, 1] - q[:, 0]
    n = np.column_stack([-d[:, 2], np.zeros(len(d)), d[:, 0]])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    of = b["quad_of"]
    seed = np.array([h["seed"] for h in B])[of]
    low = (b["quad"][:, 2:, 2] - b["quad"][:, 1::-1, 2]).max(axis=1) < 0.95
    tone = (.45 + .32 * ((seed * 53) % 100) / 100)[:, None] * np.array([1.0, .95, .86])
    tone[low] = (.8, .8, .78)
    c = np.column_stack([tone / 3, seed / 255])
    u = np.column_stack([np.where(low, LIMESTONE, PLASTER), np.zeros(len(q))])
    out.add(quads(q), np.repeat(np.repeat(n, 2, axis=0)[:, None], 3, axis=1), 0, 0, np.repeat(home_chunk[of], 2, axis=0))
    out.c[-1], out.u[-1] = np.repeat(c, 2, axis=0), np.repeat(u, 2, axis=0)


def chimney_triangles(b, home_chunk, out):
    """The stacks. Returns where the pots stand, and their chunks."""
    s = BU.chimneys(b["buildings"], b["party"])
    if not len(s):                                   # in the middle of a wood
        return np.zeros((0, 3)), np.zeros((0, 2), int)
    m, d, half, wide, foot, top, luck = s[:, :2], s[:, 2:4], s[:, 4], s[:, 5], s[:, 6], s[:, 7], s[:, 8]
    home = home_chunk[s[:, 9].astype(int)]
    side = np.column_stack([d[:, 1], -d[:, 0]])

    def box(more, z0, z1, layer, tint):
        l, w = (half + more)[:, None] * d, (wide + more)[:, None] * side
        ring = [m - l + w, m + l + w, m + l - w, m - l - w]
        at = lambda p, z: np.column_stack([p, z])
        faces = [np.stack([at(ring[i], z0), at(ring[(i + 1) % 4], z0), at(ring[(i + 1) % 4], z1), at(ring[i], z1)], axis=1) for i in range(4)]
        ways = [side, d, -side, -d]
        faces.append(np.stack([at(p, z1) for p in ring], axis=1))
        for f, way in zip(faces, ways + [None]):
            n = np.tile([0.0, 1.0, 0.0], (len(m), 1)) if way is None else np.column_stack([way[:, 0], np.zeros(len(m)), -way[:, 1]])
            k = len(m) * 2
            out.add(quads(to_game(f)), np.repeat(np.repeat(n, 2, axis=0)[:, None], 3, axis=1), 0, 0, np.repeat(home, 2, axis=0))
            out.c[-1] = np.repeat(np.column_stack([tint / 3, luck]), 2, axis=0)
            out.u[-1] = np.repeat(np.column_stack([layer, np.zeros(len(m))]), 2, axis=0)
    brick = luck < 0.45
    tone = (0.55 + 0.35 * ((luck * 7) % 1))[:, None]
    box(np.zeros(len(m)), foot, top, np.where(brick, BRICK, PLASTER), tone * np.where(brick[:, None], (1.25, 1.2, 1.15), (1.0, .95, .86)))
    box(np.full(len(m), 0.05), top, top + 0.10, np.full(len(m), CONCRETE), np.tile([.6, .6, .58], (len(m), 1)))
    pots, of = [], []
    for i in range(len(m)):
        n = max(int((half[i] * 2 - 0.2) / 0.42), 1)
        for k in range(n):
            pots.append((*(m[i] + d[i] * ((k + 0.5) / n - 0.5) * (half[i] * 2 - 0.1)), top[i] + 0.10))
            of.append(home[i])
    return to_game(np.array(pots)), np.array(of)


class Tarmac:
    """The exact height between the corners of the selected ground triangles."""

    def __init__(self, t, kinds=(G.STREET, G.BRIDGE, G.GUTTER, G.LANE)):
        self.p = t["pos"][np.isin(t["kind"], kinds)]
        self.tree = shapely.STRtree(shapely.polygons(self.p[:, :, :2]))

    def at(self, xy, else_):
        """Heights at xy; where there is no road, those of the function else_(x, y)."""
        z = np.full(len(xy), np.nan)
        i, k = self.tree.query(shapely.points(xy), predicate="intersects")
        a, b, c = self.p[k, 0], self.p[k, 1], self.p[k, 2]
        q = xy[i]
        cross = lambda u, v: u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
        whole = cross(b - a, c - a)
        u, v = cross(q - a[:, :2], (c - a)[:, :2]) / whole, cross((b - a)[:, :2], q - a[:, :2]) / whole
        z[i] = a[:, 2] + u * (b - a)[:, 2] + v * (c - a)[:, 2]
        gone = np.isnan(z)
        if else_ is not None and gone.any():
            z[gone] = else_(xy[gone, 0], xy[gone, 1])
        return z

    def beside(self, xy, reach=.8):
        """Heights of the nearest ground within reach of xy, NAN where there is none."""
        i, k = self.tree.query_nearest(shapely.points(xy), max_distance=reach, all_matches=False)
        q = shapely.get_coordinates(shapely.shortest_line(self.tree.geometries[k], shapely.points(xy[i]))).reshape(-1, 2, 2)[:, 0]
        a, u, v = self.p[k, 0], self.p[k, 1] - self.p[k, 0], self.p[k, 2] - self.p[k, 0]
        n = np.cross(u, v)
        out = np.full(len(xy), np.nan)
        ok = np.abs(n[:, 2]) > .2 * np.linalg.norm(n, axis=1)                    # not up on a slope that is as good as a wall
        out[i[ok]] = (a[:, 2] - ((q - a[:, :2]) * n[:, :2]).sum(axis=1) / np.where(ok, n[:, 2], 1))[ok]
        return out


def station_tracks(r, t, out, far):
    """Draw the track beds behind the stations. Roads crossing the yards stay on top.
    Rails are visible only in nearby chunks and add no steps to the collision surface."""
    if not r.get("railways"):
        return
    lines, lengths = [], []
    for axis, count in r["railways"]:
        for offset in (-1.9, 1.9) if count == 2 else (0.,):
            line = axis.offset_curve(offset).segmentize(5)
            for part in shapely.get_parts(line):
                xy = shapely.get_coordinates(part)
                lines.append(np.stack([xy[:-1], xy[1:]], axis=1))
                lengths.append(len(xy) - 1)                 # of about 5 m each
    ends = np.concatenate(lines)
    d = ends[:, 1] - ends[:, 0]
    cross = np.column_stack([-d[:, 1], d[:, 0]]) / np.linalg.norm(d, axis=1)[:, None]
    ground = Tarmac(t, (G.COURT, G.SIDEWALK, G.PATH))
    xy = ends[:, [0, 1, 1, 0]] + cross[:, None, :] * np.array([1.7, 1.7, -1.7, -1.7])[None, :, None]
    h = ground.at(xy.reshape(-1, 2), None).reshape(-1, 4)
    # Omit sections through the platforms and the cuttings below road bridges.
    keep = (np.ptp(h, axis=1) < .75) & np.isfinite(ground.at(ends.mean(axis=1), None))
    # Where the ground is higher for up to 130 m, it is a street above the tracks. Lower for up to 60 m, it is one below them.
    level, a = h.mean(axis=1), 0
    for count in lengths:
        z, seen = level[a:a + count], np.isfinite(level[a:a + count])
        if seen.any():
            z = np.interp(np.arange(count), np.flatnonzero(seen), z[seen])
            bed = ndimage.grey_opening(ndimage.grey_closing(z, 13, mode="nearest"), 27, mode="nearest")
            keep[a:a + count] &= z < bed + 1.2
        a += count
    # A bridge's sidewalks and central promenade share surface types with the yard below.
    # Cover the transition onto each approach as well as the deck itself.
    decks = [shapely.LineString([a, b]).buffer(w / 2, cap_style="flat").buffer(3) for a, b, w, *_ in G.RAMPS]
    keep &= ~shapely.intersects(shapely.union_all(decks), shapely.polygons(xy))

    corners = np.dstack([xy[keep], h[keep]])

    def strip(a, b, rise, color, surface, distant=False):
        blend = np.array([a, a, b, b])[None, :, None]
        points = corners[:, [0, 1, 1, 0]] * (1 - blend) + corners[:, [3, 2, 2, 3]] * blend
        p = quads(to_game(points[:, ::-1] + [0, 0, rise]))
        n = np.tile([0., 1., 0.], (len(p), 3, 1))
        chunks = chunk_of(p.mean(axis=1)[:, [0, 2]])
        out.add(p, n, color, surface, chunks)
        if distant:
            far.add(p, n, color, surface, chunks)

    strip(0, 1, .045, (.12, .105, .092, 0.), (GRAVEL, SURFACE), distant=True)
    for side in (-1, 1):
        center = .5 + side * .75 / 3.4
        strip(center - .017, center + .017, .11, (.27, .25, .22, 0.), (.4, PAINTED))


def barriers(r, levels, out):
    """Marks where one can leave the map: red and white planks, and a wall behind them. The game shows neither: holodeck.py reads where they stand and
    the game puts the holodeck there. Returns the triangles of the wall."""
    F = np.array(r["faces"], dtype=object)
    open_ = np.isin(r["kinds"], (G.STREET, G.SIDEWALK, G.LANE, G.GUTTER, G.CURB, G.BRIDGE, G.BRIDGE_WALK, G.COURT, G.GARDEN, G.QUAY, G.PATH, G.LAWN))
    edge = OUTLINE.buffer(-1.2, join_style="mitre")
    F = F[open_ & ~shapely.within(F, edge)]
    line = shapely.line_merge(shapely.intersection(shapely.union_all(F, grid_size=0.01), edge.exterior))
    q, colors, normals = [], [], []

    def face(a, b, c, d, n, color):
        q.append((a, b, c, d))
        normals.append(n)
        colors.append(color)
    red, white, grey = (.45, .03, .02, 0.0), (.55, .54, .51, 0.0), (.16, .16, .17, 0.0)
    for g in shapely.get_parts(line):
        if g.length < 0.8:
            continue
        p = shapely.get_coordinates(shapely.segmentize(g, 2.4))
        kind = PK.looked_up(levels.kind, r["area"], p)
        level = np.where(np.isin(kind, (G.BRIDGE, G.BRIDGE_WALK)), T.DECK, np.where(kind == G.QUAY, T.LOW, T.UPPER))
        z = levels.at(level, p[:, 0], p[:, 1])
        for k in range(len(p) - 1):
            a, b = p[k], p[k + 1]
            l = math.dist(a, b)
            if l < 0.3:
                continue
            d = (b - a) / l
            s = np.array([-d[1], d[0]])
            for e in (1, -1):
                n = (*s * e, 0.0)
                o = s * e * 0.03
                at = lambda t, h: (*(a + d * t + o), z[k] + (z[k + 1] - z[k]) * t / l + h)
                m = max(int(l / 0.4), 1)
                for i in range(m):
                    u, v = l * i / m, l * (i + 1) / m
                    for lo in (0.42, 0.88):
                        face(at(u, lo), at(v, lo), at(v, lo + .22), at(u, lo + .22), n, red if (i + (lo > .5)) % 2 else white)
                face(at(0.02, -.1), at(0.09, -.1), at(0.09, 1.14), at(0.02, 1.14), n, grey)
    if q:
        f = to_game(np.array(q))
        n = np.array(normals)
        n = np.column_stack([n[:, 0], np.zeros(len(n)), -n[:, 1]])
        out.add(quads(f), np.repeat(np.repeat(n, 2, axis=0)[:, None], 3, axis=1), 0, 0, np.repeat(chunk_of(f.mean(axis=1)[:, [0, 2]]), 2, axis=0))
        out.c[-1], out.u[-1] = np.repeat(np.array(colors), 2, axis=0), np.tile([0.6, PAINTED], (len(f) * 2, 1))
    # Walls nobody sees, all around.
    stop = []
    for ring_ in shapely.get_rings(shapely.orient_polygons(edge)):                     # the map on the left
        c = shapely.get_coordinates(ring_)
        c = to_game(np.column_stack([c, np.zeros(len(c))]))
        for a, b in zip(c[:-1], c[1:]):
            t = np.linspace(0, 1, int(math.dist(a, b) / 24) + 1)
            for u, v in zip(t[:-1], t[1:]):
                p, q_ = a + (b - a) * u, a + (b - a) * v
                p, q_, up = p * [1, 0, 1] - [0, 5, 0], q_ * [1, 0, 1] - [0, 5, 0], np.array([0, 75, 0])
                stop += [(p, q_, q_ + up), (p, q_ + up, p + up)]
    return np.array(stop)


def pools(r, levels, out, standing):
    """The water basins of the parks: a stone rim around still water. Returns the rims to collide with. standing: a famous fountain has a basin of its own."""
    solid = [np.zeros((0, 3, 3))]
    for g in r["pools"]:
        if g.intersection(standing).area > .5 * g.area:
            continue
        g = shapely.geometry.polygon.orient(g.simplify(.05), 1.0)
        c = shapely.get_coordinates(g.exterior)
        ground = lambda q: levels.at(np.zeros(len(q), int), q[:, 0], q[:, 1])
        around = ground(shapely.get_coordinates(shapely.segmentize(g.exterior, 2.0)))
        z = float(max(np.median(around), np.quantile(around, .9) - .3)) + T.STEP / 2             # on a slope: level with the upper side
        rim = shapely.geometry.polygon.orient(g.buffer(.4, join_style="mitre", mitre_limit=2), 1.0)

        def flat(shape, h, color, uv2):
            tri = shapely.get_coordinates(shapely.constrained_delaunay_triangles(shape)).reshape(-1, 4, 2)[:, :3]
            p = to_game(np.dstack([tri, np.full(tri.shape[:2], z + h)]))
            out.add(p, np.tile([0.0, 1.0, 0.0], (len(p), 3, 1)), color, uv2, chunk_of(p.mean(axis=1)[:, [0, 2]]))
        stone, s = (.62 / 3, .61 / 3, .58 / 3, 0.0), (LIMESTONE, SURFACE)
        flat(g, .30, (.012, .020, .015, 0.0), (0.06, PAINTED))
        flat(rim.difference(g), .42, stone, s)
        for ring, turn, low in ((rim, 1, -.3), (g, -1, .25)):
            p = shapely.get_coordinates(shapely.segmentize(ring.exterior, 3.0))[::turn]
            a, b = p[:-1], p[1:]
            foot = np.minimum(low, ground(p) - z - .3) if low < 0 else np.full(len(p), low)      # the outer side stands on the ground
            d = (b - a) / np.maximum(np.hypot(*(b - a).T), 1e-6)[:, None]
            at = lambda q, h: np.column_stack([q, np.broadcast_to(z + h, len(q))])
            q = to_game(np.stack([at(a, foot[:-1]), at(b, foot[1:]), at(b, .42), at(a, .42)], axis=1))
            n = np.column_stack([d[:, 1], np.zeros(len(d)), d[:, 0]])
            out.add(quads(q), np.repeat(np.repeat(n, 2, axis=0)[:, None], 3, axis=1), stone, s, np.repeat(chunk_of(q.mean(axis=1)[:, [0, 2]]), 2, axis=0))
            solid += [quads(q), quads(q)[:, ::-1]]
    return np.concatenate(solid)


def white_lines(n, tarmac, area, out, levels):
    q = n["lines"][shapely.contains_xy(shapely.box(*area), n["lines"].mean(axis=1))]
    z = tarmac.at(q.reshape(-1, 2), None).reshape(-1, 4)
    # A stroke of the street on top that reaches over an edge hung down to the street below as a slanted sheet.
    ok = ~np.isnan(z).any(axis=1) & (np.ptp(z, axis=1) < .5 + .2 * np.hypot(*np.ptp(q, axis=1).T))
    q, z = [q[ok]], [z[ok]]
    here = shapely.box(*area)
    for some, pieces in n["ring_lines"]:
        some = some[shapely.contains_xy(here, some.mean(axis=1))]
        if len(some):
            there = tarmac.at(some.reshape(-1, 2), None)
            q.append(some)
            z.append(ring.right([dict(points=some.reshape(-1, 2), pieces=pieces)], [there])[0].reshape(-1, 4))
    some = n["low_lines"][shapely.contains_xy(here, n["low_lines"].mean(axis=1))]
    if len(some):
        q.append(some)
        z.append(Tarmac(passages.ground(levels, area, sys.modules[__name__])).at(some.reshape(-1, 2), lambda x, y: X.below(levels, np.column_stack([x, y]), -T.STEP / 2)).reshape(-1, 4))
    p = to_game(np.dstack([np.concatenate(q), np.concatenate(z) + 0.012]))
    k = chunk_of(p.mean(axis=1)[:, [0, 2]])
    out.add(quads(p), np.tile([0.0, 1.0, 0.0], (len(p) * 2, 3, 1)), (1.0, 1.0, 1.0, 0.0), (ASPHALT, MARKING), np.repeat(k, 2, axis=0))


def places_of(n):
    """All places of the network whose height counts, and how many there are of each kind."""
    lists = [np.concatenate([l["points"] for l in n["lanes"]]), np.concatenate([t["points"] for t in n["turns"]]), np.array([v["center"] for v in n["nodes"]]),
        np.array([a["a"] for a in n["arms"]]), np.array([a["b"] for a in n["arms"]]), n["spaces"][:, :2]]
    # Lanes may swing over the edge of the map by a hand's breadth: they get the height at the edge.
    p = np.concatenate(lists)
    out = np.flatnonzero(~shapely.contains_xy(OUTLINE, *p.T))
    if len(out):
        inner = OUTLINE.buffer(-.01, join_style="mitre")
        p[out] = shapely.get_coordinates(shapely.shortest_line(inner, shapely.points(p[out])))[::2]
    return p, [len(q) for q in lists]


def under_bridges(n, places, z, r, levels):
    """The heights z of these places of the network, with those right that lie below the deck of a bridge: see G.UNDER."""
    ways = [(w, w["under"]) for w in n["lanes"]] + [(t, n["lanes"][t["start"]]["under"] or n["lanes"][t["end"]]["under"]) for t in n["turns"]]
    flags = np.concatenate([np.full(len(w["points"]), under) for w, under in ways])
    xy = places_of(n)[0][places]
    # Junctions below a deck, too, where only such lanes meet.
    of = [n["arms"][a]["node"] for a in range(len(n["arms"]))]
    arms = np.zeros(len(n["arms"]), bool)
    arms[[a for l in n["lanes"] if l["under"] for a in (l["start"], l["end"])]] = True
    nodes = np.bincount(of, arms, len(n["nodes"])) == np.maximum(np.bincount(of, minlength=len(n["nodes"])), 1)
    flags = np.concatenate([flags, nodes, arms, arms, np.zeros(len(n["spaces"]), bool)])
    low = np.flatnonzero(flags[places] & shapely.contains_xy(shapely.union_all([*(g for g, _, _ in r["decks"]), passages.decks()]).buffer(.05), xy))
    z = z.copy()
    z[low] = X.below(levels, xy[low], -T.STEP / 2)
    return z


def on_the_ring(n, places, z):
    """The heights z of these places of the network, with those of the ring road right where it runs on a viaduct or in a tunnel."""
    ways = [*n["lanes"], *({**t, "pieces": some} if (some := ring.pieces_of(t, n["lanes"])) else t for t in n["turns"])]
    first = np.cumsum([0, *(len(w["points"]) for w in ways)])
    # The middle of a junction lies on the first lane that ends or begins there.
    here = {}
    for l in n["lanes"]:
        if "pieces" in l:
            for a in (l["start"], l["end"]):
                here.setdefault(n["arms"][a]["node"], l["pieces"])
    middle = [dict(points=v["center"][None], pieces=here[k]) if v["lights"] == 2 and k in here else {} for k, v in enumerate(n["nodes"])]
    of = np.searchsorted(first, places, side="right") - 1
    beyond = places >= first[-1]
    of[beyond] = np.minimum(len(ways) + places[beyond] - first[-1], len(ways) + len(middle))
    ways += [*middle, {}]
    z = z.copy()
    for k in np.unique(of):
        if "pieces" in ways[k]:
            s = np.flatnonzero(of == k)
            at = places[s] - first[k] if k < len(first) - 1 else np.zeros(len(s), int)
            z[s] = ring.right([dict(points=np.asarray(ways[k]["points"])[at], pieces=ways[k]["pieces"])], [z[s]])[0]
        elif len(n["lanes"]) <= k < len(first) - 1 and (some := ring.leads_to(ways[k], n["lanes"])):
            s = np.flatnonzero(of == k)
            z[s] = ring.onto(dict(points=np.asarray(ways[k]["points"])[places[s] - first[k]], pieces=some), z[s])
    return z


def write_roads(n, z):
    """The network of roads.py for ParisRoads. z: the heights of places_of()."""
    places, count = places_of(n)
    lanes_, turns_, nodes_, a_, b_, spaces_ = np.split(np.round(to_game(np.column_stack([places, z])), 2), np.cumsum(count)[:-1])
    starts = lambda items: ("int", np.concatenate([[0], np.cumsum([len(i) for i in items])]))
    lanes, turns, arms = n["lanes"], n["turns"], n["arms"]
    write("roads.bin", {
        "lane_at": starts([l["points"] for l in lanes]), "lane_points": ("vector3", lanes_),
        "lane_from": ("int", [l["start"] for l in lanes]), "lane_to": ("int", [l["end"] for l in lanes]), "lane_speed": ("float", [l["speed"] for l in lanes]),
        "lane_fast": np.array([0 if "pieces" not in l else 2 if l["pieces"][0].ring else 1 for l in lanes], "u1").tobytes(),
        "turn_at": starts([t["points"] for t in turns]), "turn_points": ("vector3", turns_),
        "turn_from": ("int", [t["start"] for t in turns]), "turn_to": ("int", [t["end"] for t in turns]), "turn_kind": ("int", [t["kind"] for t in turns]),
        "against_at": starts([t["against"] for t in turns]), "against": ("int", [a for t in turns for a in t["against"]]),
        "node": ("vector3", nodes_), "node_lights": ("int", [int(v["lights"]) for v in n["nodes"]]),
        "arm_node": ("int", [a["node"] for a in arms]), "arm_phase": ("int", [a["phase"] for a in arms]), "arm_a": ("vector3", a_), "arm_b": ("vector3", b_),
        "walk": ("vector2", np.round(np.column_stack([n["paths"][:, 0] - ORIGIN[0], ORIGIN[1] - n["paths"][:, 1]]), 2)), "links": ("int", n["links"]),
        "spaces": ("vector3", spaces_), "space_ways": ("vector2", np.round(n["spaces"][:, 2:] * [1, -1], 3))})


def shared(p, n, c, u):
    """Triangles as vertices and an index, clockwise from the side the normal points to. c: a colour for each triangle, or for each of its corners."""
    turn = np.einsum("ij,ij->i", np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), n[:, 0])
    flip = turn > 0
    p, n, c = p.copy(), n.copy(), np.repeat(c[:, None], 3, axis=1) if c.ndim == 2 else c.copy()
    p[flip], n[flip], c[flip] = p[flip][:, ::-1], n[flip][:, ::-1], c[flip][:, ::-1]
    row = np.column_stack([p.reshape(-1, 3), n.reshape(-1, 3), c.reshape(-1, 4), np.repeat(u, 3, axis=0)])
    key = np.round(row * [1000, 1000, 1000, 100, 100, 100, 500, 500, 500, 255, 10, 10]).astype(np.int64)
    _, first, index = np.unique(key, axis=0, return_index=True, return_inverse=True)
    # In the order the triangles use them: better for the graphics card, and for compression.
    order = np.argsort(first)
    rank = np.empty(len(order), int)
    rank[order] = np.arange(len(order))
    row = row[first[order]]
    return row[:, :3], np.round(row[:, 3:6], 3), np.round(row[:, 6:10], 3), row[:, 10:], rank[index.ravel()]


# --- Landmarks, modelled instead of scanned --------------------------------------------------------

SPRAYED = PLASTER + .2                                       # its normals are rounded off: paris.gdshader then lays the texture along the axes, or it would turn with them
FINISH = {          # surface or roughness, tint or colour, style
    ND.STONE: (LIMESTONE, (.56, .545, .51), SURFACE), ND.LEAD: (ZINC, (.36, .385, .40), SURFACE), ND.GLASS: (0.25, (.018, .021, .027), PAINTED),
    ND.WOOD: (0.6, (.085, .040, .022), PAINTED), ND.IRON: (0.5, (.014, .014, .014), PAINTED), ND.DARK: (0.9, (.012, .011, .010), PAINTED),
    CH.SLATE: (SLATE, (.95, .97, 1.0), SURFACE), CH.TILE: (SLATE, (2.3, 1.45, 1.05), SURFACE), CH.GOLD: (0.35, (.62, .38, .09), PAINTED), CH.BLUE: (0.5, (.012, .035, .16), PAINTED),
    LV.PAINT: (0.6, (.42, .41, .38), PAINTED), LV.CLAY: (0.45, (.22, .085, .06), PAINTED), LV.BRONZE: (0.45, (.035, .085, .06), PAINTED),
    TW.BROWN: (0.55, (.105, .072, .048), PAINTED), MO.ROSE: (0.6, (.40, .255, .20), PAINTED),
    TW.SMOKE: (0.22, (.042, .058, .075), PAINTED), TW.ALUMINIUM: (0.42, (.12, .12, .115), PAINTED),
    PA.VERDIGRIS: (0.52, (.13, .26, .21), PAINTED), MO.SCARLET: (0.40, (.65, .018, .025), PAINTED),
    CW.TRAVERTINE: (LIMESTONE, (.81, .80, .76), SURFACE), ME.BRICK: (0.85, (.20, .085, .055), PAINTED),
    MS.TURF: (GRASS, (.62, .84, .42), SURFACE), MS.AZURE: (0.42, (.035, .11, .27), PAINTED), MS.CONCRETE: (CONCRETE, (.62, .61, .58), SURFACE),
    MW.PANE: (0.2, (.19, .24, .26), PAINTED), MW.RESEDA: (0.5, (.20, .27, .215), PAINTED),
    MC.LEAF: (0.45, (.03, .19, .055), PAINTED), MC.MIMOSA: (0.45, (.70, .40, .02), PAINTED),
    VI.STEEL: (0.02, (.56, .58, .60), PAINTED), VI.CANVAS: (0.6, (.36, .37, .385), PAINTED), MN.RUBBLE: (CONCRETE, (.60, .51, .40), SURFACE), SP.REDCLAY: (0.9, (.33, .125, .062), PAINTED),
    FS.GATE_GREEN: (0.45, (.010, .052, .034), PAINTED), FS.VINE: (0.7, (.034, .072, .016), PAINTED),
    PD.WATER: (0.06, (.012, .020, .015), PAINTED), PD.SPRAY: (0.3, (.42, .47, .50), PAINTED), PD.GRANITE: (CONCRETE, (.46, .36, .33), SURFACE), PD.CAST: (0.42, (.022, .085, .052), PAINTED),
    MQ.VERDURE: (0.42, (.030, .085, .060), PAINTED), MQ.LAVA: (0.22, (.42, .135, .008), PAINTED), MQ.FROST: (0.22, (.40, .45, .43), PAINTED), MF.LANTERN: (.2, (.55, .53, .47), ST.LAMPGLASS),
    FR.NEON: (4.0, (.80, .030, .022), ST.LAMPGLASS), FR.GLOW: (2.2, (.78, .50, .16), ST.LAMPGLASS), FR.CREAM: (0.75, (.47, .41, .27), PAINTED),
    HO.OCHRE: (0.8, (.355, .25, .145), PAINTED), CI.UMBER: (0.85, (.115, .062, .046), PAINTED), WM.BASALT: (CONCRETE, (.17, .175, .18), SURFACE), WO.DAUB: (CONCRETE, (.66, .47, .21), SURFACE),
    zoo.SAND: (GRAVEL, (2.3, 1.95, 1.45), SURFACE), zoo.POOL: (0.06, (.012, .020, .015), PAINTED), zoo.CANVAS: (0.7, (.50, .47, .40), PAINTED), MN.ROCK: (SPRAYED, (.415, .383, .278), SURFACE)}          # below 0.05 the shader takes it for metal
PANES = (ND.GLASS, TW.SMOKE, MW.PANE)
FINISH |= night.finishes(PANES, FINISH)                               # glass with a light behind it


# From how far on (m) details of what size (m) are left out. A pixel is 0.4 m wide at 400 m, 1.1 m at 1100 m and 3.1 m at 3200 m: a corner moves by a third to a half of that.
# The last one is drawn from all over the city and always in memory, so it has to be coarse: with 1.1 m, 700 landmarks had six million triangles there.
SIMPLER = ((400.0, .5), (1100.0, 1.4), (3200.0, 3.4))


def simpler(p, n, finish, cell):
    """The same triangles for far away: corners in the same cube of this size become one."""
    at = p.reshape(-1, 3)
    of = np.unique(np.floor(at / cell + .5).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    many = np.bincount(of)
    middle = np.column_stack([np.bincount(of, at[:, k]) / many for k in range(3)])
    t = of.reshape(-1, 3)
    ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0])
    t, n, finish = t[ok], n[ok].mean(axis=1), finish[ok]
    if cell > .5:                                                                             # far away nobody sees anything from below
        ok = n[:, 1] > -.8
        t, n, finish = t[ok], n[ok], finish[ok]
    n = np.round(n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None] * 4) / 4            # few directions: more points can be shared
    first = np.sort(np.unique(np.column_stack([np.sort(t, axis=1), np.sign(np.round(n * 2))]).astype(np.int64), axis=0, return_index=True)[1])
    n = n[first]
    return middle[t[first]], np.repeat((n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None])[:, None], 3, axis=1), finish[first]


def without(b, gone):
    """The buildings of buildings.py, except those numbers."""
    keep = np.ones(len(b["buildings"]), bool)
    keep[gone] = False
    new = np.cumsum(keep) - 1
    out = dict(b)
    for of, fields in (("roof_of", ("pos",)), ("quad_of", ("quad",)), ("light_of", ("light",)), ("wall_of", ("wall_a", "wall_b", "wall_za", "wall_zb", "wall_street", "wall_kind"))):
        s = keep[b[of]]
        out[of] = new[b[of][s]]
        for f in fields:
            out[f] = np.asarray(b[f])[s]
    out["buildings"] = [h for h, k in zip(b["buildings"], keep) if k]
    out["party"] = [(p, q, new[i], new[j]) for p, q, i, j in b["party"] if keep[i] and keep[j]]
    # The neighbors get a wall of their own on that side: what stands there now can be lower, or further away.
    own, beside = b["shared_by"].T
    s = keep[own] & ~keep[beside]
    out["bared"], out["bared_by"] = b["shared"][s], new[own[s]]
    out["quad"], out["quad_of"] = np.concatenate([out["quad"], out["bared"]]), np.concatenate([out["quad_of"], out["bared_by"]])
    return out


def laid_bare(b, famous):
    """The walls that a landmark stands before (AGAINST in its module) lose their windows: the fronts of ordinary houses came through it. The piece behind it becomes a plain wall 1.2 m further in."""
    zones = [g.buffer(.3, join_style="mitre") for f in famous for g in f.get("against", ())]
    if not zones:
        return b
    zone, A, C = shapely.union_all(zones), np.asarray(b["wall_a"], float), np.asarray(b["wall_b"], float)
    lines = shapely.linestrings(np.stack([A[:, :2], C[:, :2]], axis=1))
    hit = np.flatnonzero(shapely.length(shapely.intersection(lines, zone)) > .5)
    fields, rows, plain, of = ("wall_a", "wall_b", "wall_za", "wall_zb", "wall_street", "wall_kind", "wall_of"), {}, [], []
    keep = np.ones(len(A), bool)
    keep[hit] = False
    for i in hit:
        l, inside = lines[i].length, shapely.intersection(lines[i], zone)
        t = sorted(lines[i].project(shapely.Point(q)) / l for q in shapely.get_coordinates(inside))
        t0, t1 = (v if .6 < v * l < l - .6 else round(v) for v in (t[0], t[-1]))
        at = lambda v: {"wall_a": A[i] + (C[i] - A[i]) * v, "z": b["wall_za"][i] + (b["wall_zb"][i] - b["wall_za"][i]) * v}
        for u, v in ((0, t0), (t1, 1)):
            if v > u:
                p, q = at(u), at(v)
                for k, w in zip(fields, (p["wall_a"], q["wall_a"], p["z"], q["z"], b["wall_street"][i], b["wall_kind"][i], b["wall_of"][i])):
                    rows.setdefault(k, []).append(w)
        p, q, home = at(t0), at(t1), b["buildings"][b["wall_of"][i]]
        d = (C[i] - A[i])[:2] / l
        inward = np.array([-d[1], d[0]]) * 1.2                                        # the house lies to the left of a -> b
        a, c = p["wall_a"][:2] + inward, q["wall_a"][:2] + inward
        plain.append([(*a, p["z"] - .5), (*c, q["z"] - .5), (*c, home["eave"]), (*a, home["eave"])])
        of.append(b["wall_of"][i])
    out = dict(b)
    for k in fields:
        old = np.asarray(b[k])
        out[k] = np.concatenate([old[keep], np.array(rows[k], old.dtype).reshape(-1, *old.shape[1:])]) if rows else old[keep]
    out["quad"], out["quad_of"] = np.concatenate([b["quad"], np.array(plain)]), np.concatenate([b["quad_of"], np.array(of, int)])
    return out


def to_build():
    """(module, name) of every landmark."""
    out = [(ND, "notre_dame"), *((m, k) for m in (CH, CW, PA, TW, MO) for k in m.PLACES), (LV, "louvre"), *((m, k) for m in (CE, ME, MS, MW, MN, VI, MR, FO, MC, ML, MT, SQ, TH, TR, MX, HM, MY, MZ, LQ, MU, HO, HV, HX, SI, CI, OS, WM, PH, KA, HR, TB, FD, PN, WH, FC, CC, MA, MF, CP, CX, CY, CZ, CU, CB, TE, GA, GR, GM, CQ, BR, WO, SP, MQ, FS, SB, SN, SX, SY, SZ, SC, SR, SG, ZR, BA, LD) for k in m.PLACES)]
    twice = {k for _, k in out if sum(k == q for _, q in out) > 1}
    assert not twice, "two landmarks have the same name, and the second one would never be built: %s" % twice
    return out


def closed(p, n, finish, part, plan, at, zero=-np.inf):
    """A model without holes that one could look into (closing.py). The last one: the triangles to collide with, which need no backs."""
    p, n, finish, of = closing.feet(p, n, finish, at, (ND.IRON,), zero)
    part = part[of]
    hard = p
    p, n, finish, of = closing.backs(p, n, finish, plan, at)
    return p, n, finish, part[of], hard


def make_landmark(name, homes, at, survey, log):
    """Builds one of them. homes: [(ground plan, whether it is a church or a tower)] of all buildings around it, at: the height of the city's ground
    at points. Returns meshes: [(origin, triangles as from shared(), from how far to how far they are drawn)], triangles, floors: [(ground plan, plans of the houses it replaces, paving)],
    solid: the triangles to collide with."""
    module = next(m for m, k in to_build() if k == name)
    ND.Model.people = figures.who(module)
    inside = lambda shape, much: [g for g, _ in homes if g.intersects(shape) and g.intersection(shape).area > much * g.area]
    if module is ND:
        p, n, finish, part = ND.build()
        shape = ND.outline()
        p, n, finish, part, hard = closed(p, n, finish, part, shape, at)
        models = [(p[part == i], n[part == i], finish[part == i], shape) for i in range(len(ND.PARTS))]
        floors = [(shape, inside(shape, .4), [])]
    elif module is LV:
        p, n, finish, part, palace, arch = LV.build(at)
        p, n, finish, part, hard = closed(p, n, finish, part, palace, at)
        models = [(p[part == i], n[part == i], finish[part == i], shapely.box(*(lambda q: (*q.min(axis=0), *q.max(axis=0)))(p[part == i][..., :2].reshape(-1, 2)))) for i in range(len(LV.PARTS))]
        floors = [(palace, inside(shapely.union_all([shapely.Polygon(g.exterior) for g in shapely.get_parts(palace)]), .5), []), (arch, inside(arch.convex_hull, .5), [])]
    else:
        p, n, finish, plan, gone = module.build(name, homes) if module is CH else module.build(name, homes, survey)
        there = (module is not CH or gone) and not plan.is_empty
        hard = p
        if module not in (BR, ZR) and len(p):                                     # what nobody ever sees of a bridge is open on purpose
            below = shapely.Point(*p[..., :2].reshape(-1, 2).mean(axis=0)).buffer(1) if plan.is_empty else plan          # a statue on a bridge, a roof over stairs
            own = module.PLACES[name][3:4]                                                # its own level, where the table has one
            p, n, finish, _, hard = closed(p, n, finish, np.zeros(len(p), int), below, at, own[0] if own and isinstance(own[0], (int, float)) else -np.inf)
        models = [(p, n, finish, plan if there else shapely.Point(*p[..., :2].reshape(-1, 2).mean(axis=0)).buffer(1))]
        floors = [(plan, [homes[i][0] for i in gone], list(PA.PAVED.get(name, ())) if module is PA else SQ.paved(name) if module is SQ else [])] if there else []
        if name in TW.SIMPLE:
            models = [(*module.build(name, homes, survey, 1)[:3], plan), *models]
    ground = at(np.array(shapely.union_all([m[3] for m in models]).centroid.coords))[0]
    models = [(p, n, night.lit(name, module.__name__, p, n, finish, PANES, ground), plan) for p, n, finish, plan in models]
    color = np.array([(*(v / 3 if FINISH[f][2] == SURFACE else v for v in FINISH[f][1]), (night.code_of(f, name, module.__name__) + .4) / 255) for f in range(len(FINISH))])       # + .4: the file rounds it, and Godot cuts off what is left
    uv2 = np.array([(FINISH[f][0], FINISH[f][2]) for f in range(len(FINISH))], float)

    tinted = getattr(module, "TINTED", {}).get(name)

    def colors(p, n, f, origin):
        """A colour for each corner: the rocks of the zoo have stains, the Statue of Liberty her patina."""
        c = np.repeat(color[f][:, None], 3, axis=1)
        rock = f == MN.ROCK
        if rock.any():
            c[rock, :, :3] *= ZR.stains(*(q[rock][..., [0, 2, 1]] * [1, -1, 1] for q in (p, n)))[..., None]
        if tinted:
            c[..., :3] = tinted(c[..., :3], f, (p + origin)[..., [0, 2, 1]] * [1, -1, 1] + ORIGIN)
        return c
    meshes, solid = [], [np.zeros((0, 3, 3))]
    limit = getattr(module, "REACH", 0.0)                                         # statues are too small to be seen from everywhere
    for p, n, finish, plan in models:
        origin = np.floor(to_game(np.array([*plan.centroid.coords[0], 28.0]))) * [1, 0, 1]
        m = np.stack([n[..., 0], n[..., 2], -n[..., 1]], axis=-1)
        q = to_game(p) - origin
        if limit:
            for cell, start, end in ((0, 0.0, 260.0), (.16, 260.0, limit)) if len(p) > 3000 else ((0, 0.0, limit),):
                a, b_, c = simpler(q, m, finish, cell) if cell else (q, m, finish)
                meshes.append((origin, shared(a, b_, colors(a, b_, c, origin), uv2[c]), (start, end)))
            continue
        if name in TW.SIMPLE:
            meshes.append((origin, shared(q, m, colors(q, m, finish, origin), uv2[finish]), (0.0, TW.SIMPLE[name]) if meshes else (TW.SIMPLE[name], 0.0)))
            continue
        steps = ((0.0, 0), *SIMPLER) if len(p) >= 5000 else ((0.0, 0), SIMPLER[1])
        for k, (start, cell) in enumerate(steps):
            a, b_, c = simpler(q, m, finish, cell) if cell else (q, m, finish)
            if len(a):                                                                         # nothing is left of a garden wall
                meshes.append((origin, shared(a, b_, colors(a, b_, c, origin), uv2[c]), (start, steps[k + 1][0] if k + 1 < len(steps) else 0.0)))
    for shape, _, _ in floors:
        for ring in (np.array(q.coords) for g in shapely.get_parts(shape) for q in (lambda g: (g.exterior, *g.interiors))(shapely.geometry.polygon.orient(g, 1.0))):
            low = at(ring).min()
            lo, hi = np.full(len(ring) - 1, low - 2.0), np.full(len(ring) - 1, low + 14.0)
            a, b_ = ring[:-1], ring[1:]
            walls = np.stack([np.column_stack([a, lo]), np.column_stack([b_, lo]), np.column_stack([b_, hi]), np.column_stack([a, hi])], axis=1)
            solid.append(quads(to_game(walls))[:, ::-1])           # counterclockwise walls, seen from outside: turned around
    if module in (ME, TE, GM, WO, BR, FS, SB, SN, SX, SY, SZ, SC, SR, SG, ZR):
        q = quads(to_game(module.walks(name)))
        q = q[np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) > 1e-6]             # triangles come as quads with a corner twice
        solid += [q, q[:, ::-1]]
    if name == "forum":
        # Nobody walks into the pit, but a car can fly in: its floor and its glass carry whoever lands there.
        p, n = models[0][:2]
        size = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / 2
        q = to_game(p[(size > .5) & (n[..., 2].mean(axis=1) > .3) & shapely.contains_xy(MC.pits()[0], p[..., 0].mean(axis=1), p[..., 1].mean(axis=1))])
        solid += [q, q[:, ::-1]]
    triangles = np.concatenate([p for p, _, _, _ in models[:1]] if name in TW.SIMPLE else [hard]).astype(np.float32)
    log("  %s: %d triangles" % (name, len(triangles)))
    middle = np.array(shapely.union_all([m[3] for m in models]).centroid.coords)
    if floors and triangles[..., 2].max() < at(middle)[0]:                                # its height in PLACES is above the sea, not that of the game
        log("  WARNING: %s lies below the ground" % name)
    return dict(name=name, meshes=meshes, triangles=triangles, floors=floors, solid=np.concatenate(solid), against=[floors[0][0]] if name in getattr(module, "AGAINST", ()) else [])


def slabs_of(B, tree, gone, plans):
    """Thin houses right before the walls of a landmark: {number of the house: name of the landmark}. That is no house: a balcony, a lift, a strip of what was cut away for the fronts of a square.
    As a slab 20 m high it hid the front of the Ritz. B: the houses of a sheet, tree: of their plans, gone: those that a landmark replaces, plans: [(name, (plan, ...))]."""
    slabs = {}
    for name, (shape, *_) in plans:
        for i in tree.query(shape, predicate="dwithin", distance=.4).tolist():
            g = B[i]["poly"]
            if i not in gone and g.area < 40 and B[i]["eave"] - B[i]["base"] > 2.5 and g.buffer(-.9).is_empty:
                beside = [B[k]["poly"] for k in tree.query(g, predicate="dwithin", distance=.05).tolist() if k != i and k not in gone and B[k]["poly"].area > 40]
                if shapely.boundary(g).intersection(shapely.union_all(beside).buffer(.06)).length < .35 * g.length:
                    slabs[i] = name
    return slabs


# They cover the ground themselves. On a steep bank paving under them ran straight from its top to its foot, and buried the tiers of the arena. Under the Statue of Liberty the scan's ground is a guess, 3 m too high: the sheet of paving stuck out of her pedestal.
STEEP = ("cascade", "lutece", "liberty")


def replace_houses(b, t, levels, area, famous, out, mine, floors):
    """The other buildings of a sheet, and paving below the landmarks. t: the finished ground, mine: the sheet's core. floors: takes the triangles of those one drives on."""
    B = b["buildings"]
    tree, gone = shapely.STRtree(np.array([h["poly"] for h in B], dtype=object)), set()
    pits = shapely.union_all(MC.pits() + zoo.pits() + [G.outer_towns.slab.HALL])
    around = Tarmac(t, tuple(k for k in range(14) if k != G.WALL)) if famous else None
    there = shapely.polygons(t["pos"][:, :, :2]) if famous else None
    solid_ground = shapely.STRtree(there) if famous else None

    def bare(floor):
        """What of a floor has no ground: the survey ends at the walls of the houses that went. Elsewhere a sheet of paving is of no use, and on a hollow slope it stood out of the grass beside a statue."""
        ground = shapely.union_all(there[solid_ground.query(floor, predicate="intersects")])
        holes = shapely.get_parts(floor.difference(ground))
        holes = holes[~shapely.is_empty(shapely.buffer(holes, -.15))]                 # not the hairlines above the walls of a quay
        return shapely.union_all(holes).buffer(-.02, join_style="mitre").buffer(.07, join_style="mitre")

    def pave(floor, above, height=None, outside=False):
        """Paving, that much higher than the ground. height: a surface of its own, a function of points. outside: before the walls, where the ground may lie metres lower than inside."""
        floor = shapely.intersection(shapely.difference(floor, pits), [shapely.box(x, y, x + CHUNK, y + CHUNK) for x in range(area[0] // CHUNK * CHUNK, area[2], CHUNK) for y in range(area[1] // CHUNK * CHUNK, area[3], CHUNK)])
        c = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.segmentize(floor[shapely.area(floor) > 1e-3], 1.0 if outside else 8.0)))).reshape(-1, 4, 2)[:, :3]
        if len(c):
            xy = c.reshape(-1, 2)
            z = levels.at(np.zeros(len(xy), int), xy[:, 0], xy[:, 1])
            # Under a house every sheet guesses the ground by itself: on the edges the one to the west or to the north counts.
            edge = np.flatnonzero((np.abs(xy[:, 0] - mine[0]) < .01) | (np.abs(xy[:, 1] - mine[3]) < .01))
            if len(edge):
                z[edge] = Everywhere().at(np.zeros(len(edge), int), xy[edge, 0] - .02, xy[edge, 1] + .02)
            # At its edges it goes down to lower ground beside, or it stands in the air like a shelf. But never up: that buried the tiers of the Roman arena.
            low = around.at(xy, None) - T.STEP / 2
            z = np.where((low < z) & (low > z - 1.0), low, z)
            if outside:
                low = around.beside(xy) - T.STEP / 2
                z = np.where(low < z - 1.0, low, z)
            if height:
                z = height(xy)
                floors.append(np.column_stack([xy, z + T.STEP / 2 + above]).reshape(-1, 3, 3))
            f = to_game(np.column_stack([xy, z + T.STEP / 2 + above]).reshape(-1, 3, 3))
            out.add(f, np.tile([0.0, 1.0, 0.0], (len(f), 3, 1)), (*(v / 3 for v in GROUND[G.SIDEWALK][1]), 0.0), (PAVING, SURFACE), chunk_of(f.mean(axis=1)[:, [0, 2]]))
    plans = [(m["name"], f) for m in famous for f in m["floors"]]
    for _, (_, houses, _) in plans:
        if houses:
            zone = shapely.union_all(houses)
            gone |= {i for i in tree.query(zone, predicate="intersects").tolist() if B[i]["poly"].intersection(zone).area > .5 * B[i]["poly"].area}
    slabs = slabs_of(B, tree, gone, plans)
    gone |= set(slabs)
    for name, (shape, houses, more) in plans:
        houses = [*houses, *(B[i]["poly"] for i, k in slabs.items() if k == name)]
        yards = [k for k in FS.PAVED if k.split("/")[0] == name]
        own = shapely.union_all([FS.PAVED[k] for k in yards])
        for k in yards:                           # one floor for the yard and the garage, sometimes another for a second court
            pave(FS.PAVED[k], 0.0, FS.floor(k, lambda q: levels.at(np.zeros(len(q), int), q[:, 0], q[:, 1])))
        floor = shapely.union_all([shape.buffer(0.5), *[g.buffer(0.05) for g in houses]]).difference(own)
        floor = bare(floor.difference(shape.buffer(.05 if houses else .5)) if name in STEEP else floor)
        pave(floor.intersection(shape), -0.02)
        pave(floor.difference(shape), -0.02, outside=True)
        # Over sand and grass, in small pieces that follow them.
        for g in more:
            x0, y0, x1, y1 = g.bounds
            pieces = shapely.intersection(g, [shapely.box(x, y, x + 2, y + 2) for x in np.arange(x0, x1, 2.0) for y in np.arange(y0, y1, 2.0)])
            for q in np.array_split(pieces[shapely.area(pieces) > 1e-3], 1):
                pave(shapely.GeometryCollection(q.tolist()) if len(q) else shapely.Polygon(), 0.03)
    return without(b, sorted(gone)) if gone else {**b, "bared": np.zeros((0, 4, 3)), "bared_by": np.zeros(0, int)}


# --- What CityLight needs: heights above the city's ground, and colours -----------------------------

def pictures(b, levels, landmark, area):
    """Pictures of a sheet, 1 m per pixel: height above the street with the square root of the colour, and the height of the street."""
    across, down = area[2] - area[0], area[3] - area[1]
    base = passages.light(T.base_map(levels, area), levels, area)
    kinds = levels.kind[::2, ::2]
    height = np.zeros((down, across))
    color = np.zeros((down, across, 3))
    color[:] = (.085, .085, .088)
    for kind, tone in ((G.SIDEWALK, .16), (G.COURT, .13), (G.LANE, .14), (G.QUAY, .16), (G.WALL, .4), (G.BRIDGE_WALK, .16)):
        color[kinds == kind] = tone
    color[np.isin(kinds, (G.GARDEN, G.LAWN))] = (.040, .064, .016)
    color[kinds == G.PATH] = (.27, .23, .165)
    color[kinds == G.WATER] = (.03, .045, .04)
    P = np.array([h["poly"] for h in b["buildings"]], dtype=object)
    label = G.paint(P, np.argsort(-shapely.area(P)), area)[::2, ::2]
    top = np.array([h["eave"] + h["rise"] * 0.55 for h in b["buildings"]])
    tint = np.array([wall_tint(h) for h in b["buildings"]]) * .42
    on = label >= 0
    height[on] = top[label[on]] - base[on]
    color[on] = tint[label[on]]
    # The landmarks from above: points spread over their triangles.
    q = spread_over(landmark, 24, area)
    at = np.minimum((area[3] - q[:, 1]).astype(int), down - 1), (q[:, 0] - area[0]).astype(int)
    tall = np.zeros_like(height)
    np.maximum.at(tall, at, q[:, 2])
    s = tall > 0
    height[s] = tall[s] - base[s]
    color[s] = (.23, .22, .20)
    out = np.dstack([np.clip(np.round(height), 0, 255), np.sqrt(np.clip(color, 0, 1)) * 255 + .5]).astype(np.uint8)
    return out, base


def spread_over(triangles, count, area):
    """Points on them, inside the area."""
    u = np.random.default_rng(5).dirichlet((1, 1, 1), count).astype(np.float32)
    q = np.einsum("ki,tij->tkj", u, triangles).reshape(-1, 3)
    return q[(q[:, 0] > area[0]) & (q[:, 0] < area[2]) & (q[:, 1] > area[1]) & (q[:, 1] < area[3])]


def clear_of(landmark, planted):
    """Which trees stand clear of the famous buildings: no wall or roof of them reaches far into the crown."""
    ok = np.ones(len(planted), bool)
    if not len(landmark) or not len(planted):
        return ok
    q = np.concatenate([landmark[..., :2], landmark[:, :1, :2]], axis=1).astype(float)
    lines, flat = shapely.linestrings(q), shapely.polygons(q)
    low, high = landmark[..., 2].min(axis=1), landmark[..., 2].max(axis=1)
    foot, tall, wide = planted[:, 2], planted[:, 3], planted[:, 4]
    near = np.clip(.45 * wide, .5, 2.8)
    p = shapely.points(planted[:, :2])
    for shapes, some in ((lines, dict(predicate="dwithin", distance=near)), (flat, dict(predicate="intersects"))):
        some_ = shapes if shapes is lines else np.where(np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])) > .02, shapes, shapely.Polygon())
        i, k = shapely.STRtree(some_).query(p, **some)
        ok[i[(high[k] > foot[i] + 1.5) & (low[k] < foot[i] + tall[i])]] = False
    return ok


def plan(levels, landmark, area):
    """The minimap and full city map, 2 m per pixel (sRGB)."""
    tones = np.full((16, 3), (72, 74, 80), np.float32)                      # houses and what is not named below
    for kinds, tone in (((G.STREET, G.BRIDGE, G.CURB, G.GUTTER, G.LANE), (168, 172, 180)), ((G.SIDEWALK, G.BRIDGE_WALK, G.QUAY), (112, 115, 122)), ((G.COURT,), (88, 91, 98)),
            ((G.GARDEN, G.LAWN), (66, 112, 62)), ((G.PATH,), (140, 132, 104)), ((G.WATER,), (44, 88, 122))):
        tones[list(kinds)] = tone
    # HOUSE is -2, one of the two default tones at the end. Index 0 is STREET.
    big = tones[levels.kind]
    # The ring road and what joins it, wherever they run.
    fast = ring.on_the_plan(area)
    if fast:
        shapes = [(q, bright) for g, bright in fast for q in shapely.get_parts(g)]
        on = G.paint(np.array([q for q, _ in shapes], dtype=object), range(len(shapes)), area)
        big[on >= 0] = np.array([bright for _, bright in shapes])[on[on >= 0], None] * (214, 188, 128)
    big = big.reshape(big.shape[0] // 4, 4, big.shape[1] // 4, 4, 3).mean(axis=(1, 3))
    # Landmarks stand out.
    q = spread_over(landmark, 12, area)
    big[np.minimum((area[3] - q[:, 1]).astype(int) // 2, len(big) - 1), (q[:, 0] - area[0]).astype(int) // 2] = (158, 128, 88)
    return np.round(big).astype(np.uint8)


def wall_tint(h):
    """Tint of the walls (linear, times the surface). Also used by ParisFacades, through the file."""
    v = ((h["seed"] * 73) % 100) / 100
    w = ((h["seed"] * 31) % 100) / 100
    if h["style"] in (BU.HAUSSMANN, BU.MONUMENT):
        return np.array([1.0, .985, .95]) * (.54 + .28 * v)          # limestone, more or less washed
    if h["style"] == BU.RESTORATION:
        return np.array([1.18, 1.12 + .03 * w, .98 + .06 * w]) * (.58 + .30 * v)
    if h["style"] == BU.OLD:
        tones = [(1.28, 1.24, 1.13), (1.22, 1.12, .93), (1.15, 1.10, 1.0), (1.25, 1.18, 1.05), (1.1, 1.0, .85)]
        return np.array(tones[int(w * 4.99)]) * (.55 + .33 * v)
    if h["style"] == BU.INTERWAR:
        return np.array([1.0, .97, .92]) * (.62 + .28 * v)
    return np.array([1.0, .98, .95]) * (.8 + .4 * v)


# --- All of it ------------------------------------------------------------------------------------

def write_things(names):
    """The models of the street furniture, and the picture with the street names."""
    out = {"kinds": ("int", [len(ST.KINDS)])}
    # Alpha: only the colour of ST.OWN is mixed with that of the single thing (see own in paris.gdshader).
    color = np.array([(*ST.FINISH[f][0], 7 / 255 if f in (ST.OWN, ST.TOMB) else 1.0) for f in range(len(ST.FINISH))])
    uv2 = np.array([ST.FINISH[f][1:] for f in range(len(ST.FINISH))], float)
    for k, (p, n, f) in ST.models().items():
        i = ST.KINDS.index(k)
        v, nn, cc, uu, index = shared(p, np.repeat(n[:, None], 3, axis=1) if n.ndim == 2 else n, color[f], uv2[f])
        out.update({"v%d" % i: ("vector3", np.round(v, 3)), "n%d" % i: ("vector3", nn), "c%d" % i: ("color", cc), "u%d" % i: ("vector2", uu), "i%d" % i: ("int", index)})
    ST.names_picture(names, os.path.join(OUT, "names.png"), os.path.join(G.sources.RAW, "FjallaOne-Regular.ttf"))
    write("things.bin", out)


def settle_pit(stand, pit, landmark, area):
    """The heights to stand on in an open pit, whose floors belong to a landmark: the uppermost ones."""
    x0, y0, x1, y1 = pit.bounds
    t = landmark[(landmark[..., 0].max(axis=1) > x0) & (landmark[..., 0].min(axis=1) < x1) & (landmark[..., 1].max(axis=1) > y0) & (landmark[..., 1].min(axis=1) < y1)]
    y, x = np.mgrid[:stand.shape[0], :stand.shape[1]]
    inside = shapely.contains_xy(pit, area[0] + x * .5 + .25, area[3] - y * .5 - .25)
    high = np.where(inside, 1000.0, stand)
    low = settle(high, dict(pos=t, kind=np.zeros(len(t), int)), area, np.zeros(stand.shape, int))
    return np.where(inside & (low < high), low, stand)


def settle(stand, t, area, kind):
    """The heights to stand on, corrected to those of the triangles, which leave out small bumps and join levels softly."""
    p = t["pos"][~np.isin(t["kind"], (G.WALL, G.WATER))]
    q = np.stack([(p[..., 0] - area[0]) * 2 - 0.5, (area[3] - p[..., 1]) * 2 - 0.5, p[..., 2]], axis=-1)
    lo, hi = np.ceil(q[..., :2].min(axis=1)).astype(int), np.floor(q[..., :2].max(axis=1)).astype(int)
    size = hi - lo + 1
    ok = (size > 0).all(axis=1)
    q, lo, size = q[ok], lo[ok], size[ok]
    best = np.full(stand.shape, np.nan)
    flat, old = best.ravel(), stand.ravel()
    grade = np.ceil(np.log2(size.max(axis=1) + 1)).astype(int)
    for g in np.unique(grade):
        s = grade == g
        n = 2 ** g
        i, j = np.meshgrid(np.arange(n), np.arange(n))
        for part in np.array_split(np.flatnonzero(s), max(s.sum() * n * n // 4_000_000, 1)):
            x, y = lo[part, 0][:, None] + i.ravel(), lo[part, 1][:, None] + j.ravel()
            a, b, c = q[part, 0][:, None], q[part, 1][:, None], q[part, 2][:, None]
            d = (b[..., 0] - a[..., 0]) * (c[..., 1] - a[..., 1]) - (c[..., 0] - a[..., 0]) * (b[..., 1] - a[..., 1])
            d = np.where(np.abs(d) < 1e-9, np.nan, d)
            u = ((x - a[..., 0]) * (c[..., 1] - a[..., 1]) - (c[..., 0] - a[..., 0]) * (y - a[..., 1])) / d
            v = ((b[..., 0] - a[..., 0]) * (y - a[..., 1]) - (x - a[..., 0]) * (b[..., 1] - a[..., 1])) / d
            z = a[..., 2] + u * (b[..., 2] - a[..., 2]) + v * (c[..., 2] - a[..., 2])
            hit = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (x >= 0) & (y >= 0) & (x < stand.shape[1]) & (y < stand.shape[0])
            at, z = (y * stand.shape[1] + x)[hit], z[hit]
            closer = np.isnan(flat[at]) | (np.abs(z - old[at]) < np.abs(flat[at] - old[at]))
            flat[at[closer]] = z[closer]
    # In a gap between two faces, narrower than a pixel, the picture of the kinds shows water.
    wet = kind == G.WATER
    wet &= ndimage.uniform_filter(wet.astype(np.float32), 5) > .3
    return np.where(np.isnan(best) | wet | (kind == G.WALL), stand, best)


def mesh_table(mesh, per):
    """A mesh of shared() for a file, its points rounded to 1/per m."""
    v, n, c, u, i = mesh
    return {"v": ("vector3", fine(v, per)), "n": ("vector3", n), "c": ("color", c), "u": ("vector2", u), "i": ("int", i)}


def home_table(homes):
    """What the game knows of buildings, see ParisFacades."""
    return np.array([[h["base"] - 28, h["eave"] - 28, h["first"], h["floors"], h["each"], h["style"], h["seed"], h["roof"], *wall_tint(h), h["rise"]] for h in homes]).reshape(-1, 12)


def light_city(a, out, home_tile, tile_at):
    """Roofs, plain walls, river banks and ground of around.py. home_tile: the square of each building; tile_at: that of a place."""
    B = a["buildings"]
    p = to_game(a["roof"])
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    n[n[:, 1] < 0] *= -1
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    of = a["roof_of"]
    kind, seed, special = (np.array([h[k] for h in B])[of] for k in ("roof", "seed", "special"))
    shade = 0.85 + 0.3 * ((seed * 37) % 100) / 100
    layer = np.where(kind == BU.FLAT, GRAVEL, np.where((kind == BU.TILES) | (kind == BU.SLATE) & (n[:, 1] < .8) | special, SLATE, ZINC))
    layer[special & (n[:, 1] < .3)] = LIMESTONE                       # the walls of its towers, as in roof_triangles
    tint = np.where((layer == GRAVEL)[:, None], (.9, .9, .9), np.where((layer == LIMESTONE)[:, None], (.66, .65, .63), np.where((kind == BU.TILES)[:, None], (2.5, 1.55, 1.1), np.where((layer == SLATE)[:, None], (1.0, 1.0, 1.0), (.62, .63, .64)))))
    out.add(p, np.repeat(n[:, None], 3, axis=1), 0, 0, home_tile[of])
    out.c[-1], out.u[-1] = np.column_stack([tint / 3 * shade[:, None], seed / 255]), np.column_stack([layer, np.zeros(len(p))])

    def upright(q, color, uv2, tile):
        q = to_game(q)
        d = q[:, 1] - q[:, 0]
        n = np.column_stack([-d[:, 2], np.zeros(len(d)), d[:, 0]])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        out.add(quads(q), np.repeat(np.repeat(n, 2, axis=0)[:, None], 3, axis=1), color, uv2, np.repeat(tile, 2, axis=0))
    upright(a["plain"], (.62 / 3, .59 / 3, .53 / 3, 0.0), (PLASTER, SURFACE), home_tile[a["plain_of"]])
    upright(a["banks"][:, [1, 0, 3, 2]], (.55 / 3, .55 / 3, .55 / 3, 0.0), (LIMESTONE, SURFACE), tile_at(a["banks"][:, 0, :2]))
    g = to_game(a["ground"])
    if "tone" in a:
        s = a["ground_kind"] != G.WATER
        out.add(g[s], np.tile([0.0, 1.0, 0.0], (s.sum(), 3, 1)), np.column_stack([a["tone"][s], np.zeros(s.sum())]), (.9, PAINTED), tile_at(a["ground"][s].mean(axis=1)[:, :2]))
    for kind in (G.STREET, G.GARDEN) if "tone" not in a else ():
        s = a["ground_kind"] == kind
        layer, tint, style = GROUND[kind]
        out.add(g[s], np.tile([0.0, 1.0, 0.0], (s.sum(), 3, 1)), (*(v / 3 for v in tint), 0.0), (layer, style), tile_at(a["ground"][s].mean(axis=1)[:, :2]))
    s = a["ground_kind"] == G.WATER
    out.add(g[s], np.tile([0.0, 1.0, 0.0], (s.sum(), 3, 1)), (.008, .030, .035, 0.0), (.06, PAINTED), tile_at(a["ground"][s].mean(axis=1)[:, :2]))


def tones(kind, area, tinted, places):
    """The colour of the ground around these places as it is close by, in the middle of all its pieces within 13 m. kind: levels.kind, tinted: see ground_triangles()."""
    kind = kind[2::4, 2::4]                                      # every 2 m
    color = np.zeros((max(GROUND) + 1, 4))
    for k, (layer, tint, style) in GROUND.items():
        color[k] = *np.multiply(MIDDLE_COLOR[layer], tint), 1
    seen = np.where((kind >= 0)[..., None], color[np.maximum(kind, 0)], 0.0)
    row, col = np.nonzero(kind == G.PATH)
    for shape, tint in reversed(tinted):                        # the first one counts
        mine = shapely.contains_xy(shape, area[0] + col * 2 + 1.25, area[3] - row * 2 - 1.25)
        seen[row[mine], col[mine], :3] = np.multiply(MIDDLE_COLOR[GRAVEL], tint)
    seen = np.dstack([T.ndimage.uniform_filter(seen[..., k], 13, mode="nearest") for k in range(4)])
    row, col = (np.clip(v / 2, 0, n - 1).astype(int) for v, n in zip((area[3] - places[:, 1], places[:, 0] - area[0]), kind.shape))
    c = seen[row, col]
    return np.where(c[:, 3:] > .01, c[:, :3] / np.maximum(c[:, 3:], .01), color[G.SIDEWALK, :3])


class Afar:
    """The chunks of a sheet as they are seen from afar, in one piece: the game hides those that it has loaded as they are."""

    def __init__(self, corner):
        self.corner, self.numbers, self.mesh, self.of, self.walls, self.wall_of, self.homes, self.trees, self.pictures = corner, [], [], [], [], [], [], [], []

    def add(self, number, corner, mesh, walls, homes, trees, picture):
        """number: of number_of(); the chunk's walls and trees start from its own corner."""
        v, n, c, u, i = mesh
        self.numbers.append(number)
        self.mesh.append((v, n, c, u, i + sum(len(m[0]) for m in self.mesh)))
        self.of.append(np.full(len(v), number))
        move = corner - self.corner
        self.walls.append(walls + [*move, *move, 0, sum(len(h) for h in self.homes)])
        self.wall_of.append(np.full(len(walls), number))
        self.homes.append(homes)
        self.trees.append(trees)
        self.pictures.append(picture.tobytes())

    def table(self):
        return {"origin": ("vector3", [self.corner]), "numbers": ("int", self.numbers), **mesh_table([np.concatenate([m[k] for m in self.mesh]) for k in range(5)], 32), "of": ("float", np.concatenate(self.of)),
            "walls": ("float", fine(np.concatenate(self.walls))), "wall_of": ("int", np.concatenate(self.wall_of)), "homes": ("float", np.round(np.concatenate(self.homes), 3)),
            "trees": ("float", np.concatenate(self.trees)), "tree_at": ("int", np.cumsum([0] + [len(t) for t in self.trees])), "pictures": b"".join(self.pictures)}


def light_version(b, here, r, levels, bridges):
    """A sheet as it is seen from afar: its triangles, as from Triangles.join()."""
    B, out = b["buildings"], Triangles()
    eave = np.array([h["eave"] for h in B])
    plain, of = [], []
    for p, q, i, j in b["party"]:
        if abs(eave[i] - eave[j]) > 0.6:
            if eave[j] > eave[i]:
                p, q, i, j = q, p, j, i
            plain.append([(*p, eave[j]), (*q, eave[j]), (*q, eave[i]), (*p, eave[i])])
            of.append(i)
    plain += b["bared"].tolist()
    of += b["bared_by"].tolist()
    tile_at = lambda xy: chunk_of(np.column_stack([xy[:, 0] - ORIGIN[0], ORIGIN[1] - xy[:, 1]]))
    home_tile = tile_at(np.array([h["poly"].representative_point().coords[0] for h in B]))
    light_city({**here, "buildings": B, "roof": b["light"], "roof_of": b["light_of"], "plain": np.array(plain).reshape(-1, 4, 3), "plain_of": np.array(of, int)}, out, home_tile, tile_at)
    decks = shapely.intersection(np.array([g for g, _, _ in r["decks"]], dtype=object), shapely.union_all([r["water"].buffer(3.0), *(shapely.Polygon(q).buffer(.1) for q, _ in G.UNDER)]))
    c = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.segmentize(decks, 10.0)))).reshape(-1, 4, 2)[:, :3]
    xy = c.reshape(-1, 2)
    p = np.column_stack([xy, levels.at(np.full(len(xy), T.DECK), *xy.T)]).reshape(-1, 3, 3)
    layer, tint, style = GROUND[G.BRIDGE]
    out.add(to_game(p), np.tile([0.0, 1.0, 0.0], (len(p), 3, 1)), (*(v / 3 for v in tint), 0.0), (layer, SURFACE), tile_at(p.mean(axis=1)[:, :2]))
    out.add_all(bridges)
    return out.join()


def export_around(a, log):
    """The city beyond the area, in squares."""
    B = a["buildings"]
    corner_at = lambda xy: np.floor((xy - np.array(AR.WHOLE[:2])) / AR.TILE).astype(int)
    out = Triangles()
    home_tile = corner_at(np.array([h["poly"].representative_point().coords[0] for h in B]))
    light_city(a, out, home_tile, corner_at)
    p, n, color = AR.horizon(OUTLINE, log)
    out.add(to_game(p), np.stack([n[..., 0], n[..., 2], -n[..., 1]], axis=-1), 0, 0, np.tile([(AR.WHOLE[k + 2] - AR.WHOLE[k]) // AR.TILE // 2 for k in (0, 1)], (len(p), 1)))
    out.c[-1] = np.column_stack([color[:, :3], np.zeros(len(p))])
    out.u[-1] = np.column_stack([np.where(color[:, 3] > .5, ASPHALT, .7), np.where(color[:, 3] > .5, CARPET, PAINTED)])
    p, n, c, u, k = out.join()
    wa, wb, trees = to_game(a["wall_a"]), to_game(a["wall_b"]), np.column_stack([to_game(a["trees"][:, :3]), a["trees"][:, 3:]])
    wall_tile, tree_tile = home_tile[a["wall_of"]], corner_at(a["trees"][:, :2])
    for j in range((AR.WHOLE[3] - AR.WHOLE[1]) // AR.TILE):
        for i in range((AR.WHOLE[2] - AR.WHOLE[0]) // AR.TILE):
            corner = np.array([AR.WHOLE[0] + i * AR.TILE - ORIGIN[0], 0.0, ORIGIN[1] - AR.WHOLE[1] - (j + 1) * AR.TILE])
            mine = lambda t: (t == [i, j]).all(axis=1)
            s = mine(k)
            mesh = mesh_table(shared(p[s] - corner, n[s], c[s], u[s]), 32)
            homes = np.flatnonzero(mine(home_tile))
            local = {h: m for m, h in enumerate(homes)}
            w = np.flatnonzero(mine(wall_tile))
            walls = np.column_stack([wa[w] - corner, wb[w] - corner, a["wall_street"][w], [local[h] for h in a["wall_of"][w]]]) if len(w) else np.zeros((0, 8))
            write("around_%d_%d.bin" % (i, j), {
                "origin": ("vector3", [corner]), **mesh, "walls": ("float", fine(walls, 32)), "homes": ("float", np.round(home_table([B[h] for h in homes]), 3)), "trees": ("float", fine(trees[mine(tree_tile)] - [*corner, 0, 0, 0], 32))})
    log("around: %d triangles, %d walls, %.1f MB" % (len(p), len(wa), written() / 1e6))


# --- The sheets -----------------------------------------------------------------------------------

def part_of(g, box):
    """The surfaces of a shape inside another one."""
    return [q for q in shapely.get_parts(shapely.get_parts(shapely.intersection(g, box, grid_size=G.SNAP))) if q.geom_type == "Polygon" and q.area > .001]


def with_margin(i, j, whole):
    """What a sheet is worked out from: its own part, the margin, and all of the bridges and houses that begin inside."""
    c = shapely.box(*core(i, j))
    boxes = [c.buffer(MARGIN, join_style="mitre")] + [g.buffer(60) for g, _, _ in whole["decks"] if g.intersects(c)]
    sources.look_at(core(i, j), 0)
    for g, p in sources.layer("batiment"):
        for poly in g["coordinates"]:
            q = shapely.Polygon([v[:2] for v in poly[0]]).buffer(0)
            if not q.is_empty and c.contains(q.representative_point()):
                boxes.append(q.buffer(20))
    x0, y0, x1, y1 = shapely.total_bounds(np.array(boxes, dtype=object))
    down, up = lambda v: int(v // 20 * 20), lambda v: int(-(-v // 20) * 20)
    return max(down(x0), AREA[0]), max(down(y0), AREA[1]), min(up(x1), AREA[2]), min(up(y1), AREA[3])


def path_of(name, i=None, j=None):
    folder = G.sources.RAW if i is None else os.path.join(G.sources.RAW, "sheets", "%d_%d" % (i, j))
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, name + ".pickle")


def load(name, *sheet):
    with open(path_of(name, *sheet), "rb") as f:
        return pickle.load(f)


def save(name, value, *sheet):
    with open(path_of(name, *sheet) + ".part", "wb") as f:
        pickle.dump(value, f, 5)
    os.replace(path_of(name, *sheet) + ".part", path_of(name, *sheet))
    return value


class Everywhere:
    """The heights of terrain.Levels all over the map."""

    def __init__(self):
        self.sheets = {}

    def at(self, level, x, y):
        out = np.zeros(len(x))
        i, j = ((x - AREA[0]) // SHEET[0]).astype(int), ((AREA[3] - y) // SHEET[1]).astype(int)
        for a, b in set(zip(i.tolist(), j.tolist())) - set(SHEETS):              # beyond the map: the sheet that ends closest to it, which knows a little of what lies there
            s = np.flatnonzero((i == a) & (j == b))
            near = np.argmin(shapely.distance(shapely.points(x[s], y[s])[:, None], shapely.box(*np.array([core(*q) for q in SHEETS]).T)[None]), axis=1)
            i[s], j[s] = np.array(SHEETS)[near].T
        for a, b in set(zip(i.tolist(), j.tolist())):
            if (a, b) not in self.sheets:
                self.sheets[a, b] = load("levels", a, b)
            s = (i == a) & (j == b)
            out[s] = self.sheets[a, b].at(level[s], x[s], y[s])
        return out


ORDER = ("around", "ground", "terrain", "buildings", "landmarks", "roads", "export")


def survey_ground(i, j, log):
    """The step ground of a sheet."""
    whole = load("whole")
    G.learn(whole)
    area = with_margin(i, j, whole)
    sources.look_at(area)
    r = G.build(area, whole, log)
    for g, kind in G.mouths(r):
        SM.give(r, g, kind)
    for g, kind in G.islands(r):
        SM.give(r, g, kind)
    for g, kind in G.strips(r):
        SM.give(r, g, kind)
    for g, kind in G.plateaus(r):
        SM.give(r, g, kind)
    for g, kind in G.refuges(r):
        SM.give(r, g, kind)
    r["survey"] = {"Arbre": r["survey"].get("Arbre", [])}
    save("ground", {**r, "h": None}, i, j)


def compare(i, j):
    """What this sheet and its neighbours to the east and south have to change to agree: [(sheet, surface, kind)]."""
    out, mine = [], load("ground", i, j)
    for other in ((i + 1, j), (i, j + 1)):
        if other in SHEETS and os.path.exists(path_of("ground", *other)):
            out += [(((i, j), other)[k], g, kind) for k, g, kind in SM.verdicts(mine, load("ground", *other), SM.edge_between(core(i, j), core(*other)))]
    return out


def change(sheet, surfaces):
    r = load("ground", *sheet)
    for g, kind in surfaces:
        SM.give(r, g, kind)
    save("ground", r, *sheet)


def agree(sheets, log):
    """Settles where neighbouring sheets see different ground. Returns those that changed."""
    changed = set()
    with concurrent.futures.ProcessPoolExecutor(AT_ONCE, multiprocessing.get_context("spawn"), quietly) as pool:
        for _ in range(4):                             # what a sheet takes over can reach its next edge
            todo = {}
            around = {(i - a, j - b) for i, j in {*sheets, *changed} for a, b in ((0, 0), (1, 0), (0, 1)) if (i - a, j - b) in SHEETS}
            for found in pool.map(compare, *zip(*sorted(around))):
                for sheet, g, kind in found:
                    todo.setdefault(sheet, []).append((g, kind))
            if not todo:
                break
            list(pool.map(change, todo, todo.values()))
            changed.update(todo)
            for sheet, those in sorted(todo.items()):
                log("  %d_%d takes over from a neighbour: %s" % (*sheet, ", ".join("%.0f m2 at %.0f, %.0f" % (g.area, g.centroid.x - ORIGIN[0], ORIGIN[1] - g.centroid.y) for g, _ in those)))
    return changed


def survey_sheet(i, j, step, log):
    """The steps terrain and buildings of a sheet, from `step` on. What the whole map needs of them goes to share.pickle."""
    again = lambda name: ORDER.index(step) <= ORDER.index(name)
    G.learn(load("whole"))
    r = load("ground", i, j)
    sources.look_at(r["area"])
    r["h"] = G.Heights(r["area"])
    r["faces"], r["kinds"] = PK.lay_out(r["faces"], r["kinds"], r)
    if again("terrain"):
        t = T.build(r, log)
        save("levels", t["levels"], i, j)
        save("terrain", {**t, "levels": None}, i, j)
        save("rims", SM.rims(t, core(i, j)), i, j)
        levels = t["levels"]
        del t
    else:
        levels = load("levels", i, j)
    b = BU.build(r, levels, log)
    b["light"], b["light_of"] = AR.roofs(b["buildings"], [h["free"] for h in b["buildings"]], r["h"])
    save("buildings", b, i, j)
    planted = PK.trees(r, levels, log)
    mine = core(i, j)
    box = shapely.intersection(shapely.box(*mine), OUTLINE)
    box = shapely.union_all([g for g in shapely.get_parts(box) if g.geom_type == "Polygon"])          # where the map only touches the sheet, there would be lines
    here = lambda q: (q[..., 0] >= mine[0]) & (q[..., 0] < mine[2]) & (q[..., 1] >= mine[1]) & (q[..., 1] < mine[3]) & shapely.contains_xy(OUTLINE, q[..., 0], q[..., 1])
    F, kinds = np.array(r["faces"], dtype=object), np.asarray(r["kinds"])
    s = shapely.intersects(F, box)
    F, kinds = F[s], kinds[s]
    whole_ones = shapely.within(F, box)
    cut = [(q, k) for f, k in zip(F[~whole_ones], kinds[~whole_ones]) for q in part_of(f, box)]
    save("share", dict(faces=[*F[whole_ones], *(q for q, _ in cut)], kinds=np.concatenate([kinds[whole_ones], np.array([k for _, k in cut], int)]),
        fence=shapely.union_all([v["fence"] for v in r["parks"].values()]).intersection(box), low=r["low"].intersection(box), planted=planted[here(planted)],
        places=[p for p in CF.sites(r, b, levels, planted) if here(p[1]["p"])],
        homes=[(h["poly"], h["special"]) for h in b["buildings"] if here(np.array(h["poly"].representative_point().coords[0]))]), i, j)


def standing_there():
    """Where the famous buildings, the statues and the stairs of the métro are: nobody walks there."""
    return shapely.union_all([*[g for _, k in to_build() for g in load("landmarks/%s.box" % k)["plans"]], MM.plans()], grid_size=.01)


def network(log):
    """The step roads: joins what the sheets share."""
    shares = [load("share", *s) for s in SHEETS]
    low = shapely.union_all([s["low"] for s in shares])
    whole = load("whole")
    lanes = [(l, p, ok and not G.down_by_the_river(l, p, low)) for l, p, ok in whole["streets"]]
    r = dict(area=AREA, outline=OUTLINE, dug=whole["dug"], hills=whole["gardens"].get(G.HILLS), decks=whole["decks"], lanes=lanes, faces=[f for s in shares for f in s["faces"]], kinds=np.concatenate([s["kinds"] for s in shares]), parks={"all": {"fence": shapely.union_all([s["fence"] for s in shares])}})
    planted = np.concatenate([s["planted"] for s in shares])
    cafes = CF.choose([p for s in shares for p in s["places"]], log)
    yards = shapely.union_all(list(FS.PAVED.values()))
    standing = standing_there()
    famous = FC.terraces()
    cafes = famous + [c for c in cafes if not c["area"].intersects(yards) and c["area"].intersection(standing).area < .3 and all(c["area"].distance(k["area"]) > 14 for k in famous)]
    log("  %d faces, %d trees" % (len(r["faces"]), len(planted)))
    closed = RE.closed_to_walkers(ground_at, log)
    n = save("roads", {**R.build(r, planted, cafes, log, closed, standing), "cafes": cafes, "standing": standing})
    meet_streets(n, log)


def ground_at(xy, kinds=tuple(range(14))):
    """The heights of the finished ground of the step terrain, all over the map. NAN where there is none of these kinds."""
    out = np.full(len(xy), np.nan)
    i, j = ((xy[:, 0] - AREA[0]) // SHEET[0]).astype(int), ((AREA[3] - xy[:, 1]) // SHEET[1]).astype(int)
    for s in set(zip(i.tolist(), j.tolist())) & set(SHEETS):
        on = (i == s[0]) & (j == s[1])
        out[on] = Tarmac(load("terrain", *s), kinds).at(xy[on], None)
    return out


def meet_streets(n, log):
    """How high the streets lie where slip roads begin and end, for ring.py."""
    path = os.path.join(sources.RAW, "ring_ends.pickle")
    if os.path.exists(path):
        os.remove(path)                                  # or it would compare with what it did itself
        ring.whole.cache_clear()

    height = lambda xy: ground_at(xy, (G.STREET, G.BRIDGE, G.GUTTER, G.LANE))
    return ring.meet_streets(n["lanes"], n["turns"], height, log)


# Where the palaces are that are drawn in the coordinates of the map.
MIDDLE = {"institut": (651362, 6862073), "luxembourg": (651357, 6861150), "royal": (651398, 6862867), "exchange": (651786, 6862732), "town_hall": (651676, 6862420), "louvre": (651200, 6862600), "notre_dame": (652300, 6861640)}


def make_landmarks(name, log):
    """Builds a landmark, unless nothing about it has changed."""
    homes = load("homes")
    module = next(m for m, k in to_build() if k == name)
    if module is FO:
        near = FO.QUARTERS[FO.PLACES[name]].buffer(20)
    else:
        at = MIDDLE.get(name) or (lambda x, y: (652000 + x, 6861800 - y) if module is CH else (x, y))(*module.PLACES[name][:2])
        near = shapely.Point(at).buffer(700 if module is LV else 350)
    homes = [h for h in homes if h[0].intersects(near)]
    state = hashlib.sha1()
    for m in sorted({ND, CH, CW, PA, TW, figures, closing, night, module, *([module.FR] if hasattr(module, "FR") else []), *getattr(module, "USES", ())} | ({zoo, ZR} if module is ZR or name == "rocher" else set()), key=lambda m: m.__name__):
        with open(m.__file__, "rb") as f:
            state.update(f.read())
    with open(figures.FILE, "rb") as f:
        state.update(f.read())
    state.update(repr((FINISH, SIMPLER, [shapely.to_wkb(g) for g, _ in homes])).encode())
    levels, corners = Everywhere(), shapely.get_coordinates([g for g, _ in homes])
    state.update(np.round(levels.at(np.zeros(len(corners), int), *corners.T), 1).tobytes())
    cache = path_of("landmarks/" + name)
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    if os.path.exists(cache) and os.path.exists(path_of("landmarks/%s.box" % name)) and load("landmarks/%s.box" % name)["state"] == state.hexdigest():
        return
    sources.look_at(near.bounds)
    survey = {q["cleabs"][-16:]: shapely.union_all([shapely.Polygon([c[:2] for c in part[0]], [[c[:2] for c in hole] for hole in part[1:]]) for part in g["coordinates"]]) for g, q in sources.layer("batiment")}
    m = save("landmarks/" + name, make_landmark(name, homes, lambda q: levels.at(np.zeros(len(q), int), q[:, 0], q[:, 1]), survey, log))
    q = m["triangles"][..., :2].reshape(-1, 2)
    save("landmarks/%s.box" % name, dict(state=state.hexdigest(), box=(*q.min(axis=0), *q.max(axis=0)), plans=[g for g, _, _ in m["floors"]]))          # small: every sheet asks all of them


def export_sheet(i, j, log):
    """Writes the chunks of a sheet. What the whole map needs goes to part.pickle."""
    G.learn(load("whole"))
    r = load("ground", i, j)
    area, mine = r["area"], core(i, j)
    sources.look_at(area)
    r["faces"], r["kinds"] = PK.lay_out(r["faces"], r["kinds"], r)
    t, levels, b, n_ = load("terrain", i, j), load("levels", i, j), load("buildings", i, j), load("roads")
    t = SM.meet(t, mine, lambda west, north: load("rims", i - west, j - north) if (i - west, j - north) in SHEETS else None)
    names = ST.names_of(load("whole")["streets"])
    frame = shapely.box(*area)
    famous = [{**load("landmarks/" + k), "name": k} for _, k in to_build() if frame.intersects(shapely.box(*load("landmarks/%s.box" % k)["box"]))]
    standing = shapely.union_all([g for m in famous for g, _, _ in m["floors"]])
    landmark = np.concatenate([np.zeros((0, 3, 3), np.float32)] + [m["triangles"] for m in famous])
    out = Triangles()
    floors = []
    b = laid_bare(replace_houses(b, t, levels, area, famous, out, mine, floors), famous)
    B = b["buildings"]
    home_at = to_game(np.array([[*h["poly"].representative_point().coords[0], 28.0] for h in B]))[:, [0, 2]]
    home_chunk = chunk_of(home_at)
    steps, bridges = Triangles(), Triangles()
    t, ramps, ends, handrails, flights = SA.build(r, t, levels, standing.union(MM.plans(frame)).buffer(.6), sys.modules[__name__], steps)
    t = SA.cut(t, [g for g in MC.pits() + zoo.pits() if g.intersects(frame)])
    t = ring.cut(t, area, levels, log, mine)
    b = ring.above_tunnels(b, area)
    t = evenly.mend(t, area, levels, n_, sys.modules[__name__], r, log)
    t = RE.shored(RE.cleared(t, area, mine, log), area, levels, n_, log)
    t = SA.cut(t, [g.buffer(-.1) for g in FS.PAVED.values() if g.intersects(frame)])
    ways_down = MM.works(t, frame, Tarmac, log)
    t = MM.cut(t, [w.e for w in ways_down], SA)
    below, sills, parapets = MM.build(ways_down, sys.modules[__name__], steps)
    t = passages.cut(t, area, levels)
    tinted = [(r["ballast"], BALLAST), *r["tinted"]]                  # between the tracks the gravel is grey and brown
    ground_triangles(t, out, tinted)
    if r["decks"]:
        ways = ring.in_the_open([*n_["lanes"], *n_["turns"]])
        X.build(r, levels, sys.modules[__name__], bridges, shapely.STRtree([w for w in ways if w.intersects(frame)]))
    passages.build(r, levels, sys.modules[__name__], bridges)
    out.add_all(bridges)
    n_ground = sum(len(a) for a in out.p)
    # The raised water belongs in both views, after the triangles that stop the player.
    water = Triangles()
    X.canal_water(mine, sys.modules[__name__], water)
    out.add_all(water)
    bridges.add_all(water)
    station_tracks(r, t, out, bridges)
    out.add_all(steps)
    piers = np.concatenate([m.build(mine, r, levels, n_, sys.modules[__name__], out, bridges) for m in (metro, overpasses)])
    roof_triangles(b, home_chunk, out)
    pots, pot_chunk = chimney_triangles(b, home_chunk, out)
    solid = np.concatenate([piers, *[m["solid"] for m in famous], barriers(r, levels, out), pools(r, levels, out, standing),
        quads(to_game(np.concatenate([ramps, ends, below, sills])))[:, ::-1], *[quads(to_game(q))[:, way] for q in (handrails, parapets) for way in (slice(None), slice(None, None, -1))]])
    tarmac = Tarmac(t)
    white_lines(n_, tarmac, area, out, levels)
    in_core = lambda q: (q[..., 0] >= mine[0]) & (q[..., 0] < mine[2]) & (q[..., 1] >= mine[1]) & (q[..., 1] < mine[3]) & shapely.contains_xy(OUTLINE, q[..., 0], q[..., 1])
    places = np.flatnonzero(in_core(places_of(n_)[0]))
    heights = on_the_ring(n_, places, under_bridges(n_, places, tarmac.at(places_of(n_)[0][places], lambda x, y: levels.at(np.zeros(len(x), int), x, y)), r, levels))
    p, n, c, u, k = out.join()
    is_ground = np.arange(len(p)) < n_ground
    # A ball sees nothing of itself: the polished one of la Villette would mirror its own outline from this picture, with teeth a metre wide.
    picture, base = pictures(b, levels, np.concatenate([np.zeros((0, 3, 3), np.float32)] + [m["triangles"] for m in famous if m["name"] != "geode"]), area)
    # The height to stand on, every 50 cm.
    lift = np.array([T.RAISED.get(q, T.STEP / 2) for q in range(14)] + [0.0, 0.0])[levels.kind]
    level = np.append(T.level_of(np.arange(14)), [0, 0])[levels.kind]
    stand = np.choose(level, levels.maps) + lift
    row, col = np.nonzero(levels.kind == G.WALL)
    stand[row, col] = levels.at(np.zeros(len(row), int), area[0] + col * .5 + .25, area[3] - row * .5 - .25) + T.STEP / 2
    stand[levels.kind == G.WATER] = G.river_of(area)[levels.kind == G.WATER] - 1.5
    stand = settle(stand, t, area, levels.kind)
    levels.stand = stand = settle(stand, dict(pos=quads(ramps), kind=np.zeros(2 * len(ramps), int)), area, levels.kind)
    if ways_down:
        slopes = np.array([w.slope for w in ways_down])
        levels.stand = stand = settle(stand, dict(pos=quads(slopes), kind=np.zeros(2 * len(slopes), int)), area, np.zeros(stand.shape, int))
    for pit in MC.pits():
        if pit.intersects(frame):
            levels.stand = stand = settle_pit(stand, pit, landmark, area)
    if zoo.WHOLE.intersects(frame):
        levels.stand = stand = settle_pit(stand, shapely.union_all(zoo.pits()), ZR.floor_triangles(), area)
    for f in floors:
        levels.stand = stand = settle(stand, dict(pos=f, kind=np.zeros(len(f), int)), area, np.zeros(stand.shape, int))
    # Landmarks have replaced some houses since cafes.py looked for places.
    walls_at = {CF.ends_of(p_, q_): m for m, (p_, q_) in enumerate(zip(b["wall_a"], b["wall_b"]))}
    cafes = [{**c, "wall": walls_at[c["ends"]]} for c in n_["cafes"] if c["ends"] in walls_at]
    cafes = [c for c in cafes if b["wall_street"][c["wall"]]]            # a wall beside a landmark is bare
    cafes += [{**c, "wall": -1} for c in n_["cafes"] if c["ends"] is None and c["area"].intersects(frame)]          # those of famous_cafes.py
    # No terrace on the bank of the ring road: one stood on the first viaduct of Issy.
    cafes = [c for c in cafes if not ring.takes(c["area"].buffer(1))]
    planted = n_["planted"][shapely.contains_xy(frame, n_["planted"][:, :2])]
    planted[:, 2] = PK.looked_up(stand, area, planted)
    reach = RE.Room(overpasses.decks(area)).trees(planted)
    log("  %d of %d trees would reach into a road or a railway above them" % (reach.sum(), len(planted)))
    planted = planted[clear_of(landmark, planted) & ~FS.in_the_way(planted) & ~reach & ~shapely.contains_xy(MM.plans(frame).buffer(.3), *planted[:, :2].T)]
    things = ST.place(r, n_, levels, b, planted, cafes, names, log)
    if things["shrub"]:
        bush = np.array(things["shrub"], float)
        things["shrub"] = [row for row, ok in zip(things["shrub"], clear_of(landmark, np.column_stack([bush[:, :3], np.tile([2.0, 2.4], (len(bush), 1))]))) if ok]
    for kind in ("shrub", "flowers", "bench"):                         # the yards of the fire stations were lawns to parks.py
        things[kind] = [row for row, no in zip(things[kind], FS.in_the_way(np.array(things[kind], float))) if not no]
    room = shapely.union_all([standing.buffer(.3), MM.plans(frame).buffer(.5), MM.mouths(frame)])           # nothing stands in the foot of a monument, or before the stairs of the métro
    gone = []                                                               # graves whose place a famous one takes
    for kind in ("lantern", "mast", "bench", "morris", "kiosk", "wallace", "planter", "candelabra", "flowers", "shrub", "graves", "graves_b", "graves_c"):
        if len(things[kind]):
            before = things[kind]
            inside = shapely.intersects(room, PK.modules(before)) if kind.startswith("graves") else shapely.contains_xy(room, *np.array([row[:2] for row in before], float).T)
            things[kind] = [row for row, no in zip(before, inside) if not no]
            gone += [row for row, no in zip(before, inside) if no] if kind.startswith("graves") else []
    for kind, rows in MM.things(ways_down).items():
        things[kind] += rows
    paths = shapely.linestrings(n_["paths"][n_["links"][:, :2]])
    paths = paths[shapely.intersects(paths, frame)]
    rails = np.concatenate([np.reshape(things["rails"], (-1, 7)), RE.fences(r["ring_edges"], stand, area, levels.kind, paths, G, PK.looked_up)])
    rails[:, :3], rails[:, 3:6] = to_game(rails[:, :3]), to_game(rails[:, 3:6])
    rail_chunk = chunk_of((rails[:, [0, 2]] + rails[:, [3, 5]]) / 2)
    rows = np.array([(m, *row) for m, kind in enumerate(ST.KINDS) for row in things[kind] if kind != "signal"], float).reshape(-1, 8)
    rows[:, 1:4] = to_game(rows[:, 1:4])
    thing_chunk = chunk_of(rows[:, [1, 3]])
    # Railings stop everything, from both sides.
    q = np.stack([rails[:, :3], rails[:, 3:6], rails[:, 3:6] + rails[:, 6:] * [0, 1, 0], rails[:, :3] + rails[:, 6:] * [0, 1, 0]], axis=1)
    solid = np.concatenate([solid, quads(q), quads(q)[:, ::-1], quads(to_game(PK.without(r["tombs"], gone)))[:, ::-1]])
    more = chunk_of(solid.mean(axis=1)[:, [0, 2]])
    b = {**b, "wall_street": np.where(np.asarray(b["wall_street"]) > 0, 1.0 + ST.depth_of_walks(b, levels, area), 0.0)}
    wa, wb = (to_game(np.column_stack([b[w], b[z]])) for w, z in (("wall_a", "wall_za"), ("wall_b", "wall_zb")))
    trees = np.column_stack([to_game(planted[:, :3]), planted[:, 3:]])
    shown = copy.copy(levels)
    shown.kind = ZR.shown(levels.kind, area)
    here = dict(zip(("ground", "ground_kind", "banks"), AR.land(mine, G.Heights(area))))
    here["tone"] = tones(shown.kind, area, tinted, here["ground"].mean(axis=1)[:, :2])
    light = light_version(b, here, r, levels, bridges)
    left, top = int(mine[0] - ORIGIN[0]) // CHUNK, int(ORIGIN[1] - mine[3]) // CHUNK
    afar = Afar(np.array([left * CHUNK, 0.0, top * CHUNK]))
    x_, y_ = mine[0] - area[0], area[3] - mine[3]               # the corner of the sheet's own part in its pictures (m)
    for v in range(SHEET[1] // CHUNK):
        for w_ in range(SHEET[0] // CHUNK):
            if (i * SHEET[0] // CHUNK + w_, j * SHEET[1] // CHUNK + v) not in CHUNKS:
                continue
            key = np.array([left + w_, top + v])
            corner = np.array([key[0] * CHUNK, 0.0, key[1] * CHUNK])
            s_ = (k == key).all(axis=1)
            mesh = shared(p[s_] - corner, n[s_], c[s_], u[s_])
            homes = np.flatnonzero((home_chunk == key).all(axis=1))
            local = {h: m for m, h in enumerate(homes)}
            w = np.flatnonzero(np.isin(b["wall_of"], homes))
            walls = np.column_stack([wa[w] - corner, wb[w] - corner, b["wall_street"][w], [local[h] for h in b["wall_of"][w]]]) if len(w) else np.zeros((0, 8))
            table = home_table([B[h] for h in homes])
            wall_at = {int(a): m for m, a in enumerate(w)}
            terraces = [(wall_at[c_["wall"]], c_["bay"], c_["bays"], c_["name"], c_["color"], c_["deep"]) for c_ in cafes if c_["wall"] in wall_at]
            s = (np.floor(trees[:, [0, 2]] / CHUNK) == key).all(axis=1)
            q = (light[4] == key).all(axis=1)
            trees_here = fine(trees[s] - [*corner, 0, 0, 0], 32)
            afar.add(number_of(key), corner, shared(light[0][q] - afar.corner, *(a[q] for a in light[1:4])), walls, table, trees_here, picture[y_ + v * CHUNK:, x_ + w_ * CHUNK:][:CHUNK, :CHUNK])
            # The first triangles are the ground: one collides with them, and with those in "hit". Physics only feels the side
            # from which a triangle turns clockwise.
            write("chunk_%d_%d.bin" % tuple(key), {**mesh_table(mesh, 256), "ground": int((s_ & is_ground).sum()),
                "walls": ("float", fine(walls)), "homes": ("float", np.round(table, 3)), "trees": ("float", trees_here),
                "hit": ("vector3", fine(solid[(more == key).all(axis=1)] - corner)),
                "pots": ("vector3", fine(pots[(pot_chunk == key).all(axis=1)] - corner, 32)),
                "cafes": ("float", np.array(terraces, float).ravel()), "rails": ("float", fine(rails[(rail_chunk == key).all(axis=1)] - [*corner, *corner, 0], 32)),
                "things": ("float", fine(rows[(thing_chunk == key).all(axis=1)] - [0, *corner, 0, 0, 0, 0]))})
    write("far_%d_%d.bin" % (i, j), afar.table())
    # The ground has one more row and column than the sheet, so that the game can look between the last two.
    ground = np.pad(stand, ((0, 1), (0, 1)), "edge")[y_ * 2:, x_ * 2:][:SHEET[1] * 2 + 1, :SHEET[0] * 2 + 1]
    own = lambda q: np.array(q, float).reshape(len(q), -1)[in_core(np.array(q, float).reshape(len(q), -1))] if len(q) else np.zeros((0, 7))
    a = slice(y_, y_ + SHEET[1]), slice(x_, x_ + SHEET[0])
    save("part", dict(ground=np.round((ground - 28) * 100).astype("<i2"), base=(base[a] - 28).astype("<f2"), kinds=shown.kind[::2, ::2][a], plan=plan(shown, landmark[~ZR.low(landmark)], area)[y_ // 2:, x_ // 2:][:SHEET[1] // 2, :SHEET[0] // 2],
        places=places, heights=heights, signals=own(things["signal"])[:, :6], guests=own(things["guests"])[:, :5], lamps={kind: own(things[kind]) for kind in ST.HEAD}), i, j)
    log("  %d flights of steps in the survey, %d more in the register" % flights)
    log("  %d triangles, from afar %d, %.1f MB" % (len(p), len(light[0]), written() / 1e6))


def without_pinholes(h):
    """The heights to stand on (1/100 m, two points per metre) of a sheet: a point or two in the hairline between two triangles had the height of the water far below. Returns them, and how many points were filled."""
    full = ndimage.grey_closing(h, size=3)
    label, n = ndimage.label((h < -200) & (full - h > 200), np.ones((3, 3)))            # below -2 m there is only the Seine
    size = np.bincount(label.ravel(), minlength=n + 1)
    small = (label > 0) & (size[label] <= 4)
    out = np.where(small, full, h)
    # Also fill isolated hilltop river-bed chasms (Seine <= 0.10 m or Marne <= 4.50 m, up to 25 px surrounded by >= 8 m higher terrain), leaving canals and lakes alone.
    wide = ndimage.grey_closing(out, size=9)
    label2, n2 = ndimage.label((out <= 450) & (wide - out > 800), np.ones((3, 3)))
    size2 = np.bincount(label2.ravel(), minlength=n2 + 1)
    small2 = (label2 > 0) & (size2[label2] <= 25)
    out = np.where(small2, wide, out)
    return out, int(small.sum() + small2.sum())


def assemble(log):
    """What the whole map has in common, once all sheets are there."""
    n = load("roads")
    whole = load("whole")
    parts = {s: load("part", *s) for s in SHEETS}
    each = lambda name: np.concatenate([q[name] for q in parts.values()])
    signals, guests = each("signals"), each("guests")
    signals[:, :3], guests[:, :3] = to_game(signals[:, :3]), to_game(guests[:, :3])
    glow, lamps = ST.glow({k: np.concatenate([q["lamps"][k] for q in parts.values()]) for k in ST.HEAD}, AREA)
    lamps[:, :3] = to_game(lamps[:, :3])
    z = np.full(len(places_of(n)[0]), 28.0)
    for q in parts.values():
        z[q["places"]] = q["heights"]
    write_roads(n, z)
    names = ST.names_of(whole["streets"])
    write_things(names)
    ST.keep(names)
    holes = 0
    for q in parts.values():
        q["ground"], k = without_pinholes(q["ground"])
        holes += k
    log("  %d pinholes in the heights to stand on filled" % holes)
    # ParisMap interpolates across the last row and column. Copy each sample from the
    # sheet that owns it, including the southeast corner where four sheets meet.
    for (i, j), q in parts.items():
        if (i + 1, j) in parts:
            q["ground"][:, -1] = parts[i + 1, j]["ground"][:, 0]
    for (i, j), q in parts.items():
        if (i, j + 1) in parts:
            q["ground"][-1, :] = parts[i, j + 1]["ground"][0, :]
        lit = glow[j * SHEET[1]:(j + 1) * SHEET[1], i * SHEET[0]:(i + 1) * SHEET[0]].astype("<f2")
        write("sheet_%d_%d.bin" % (i, j), {"street": np.dstack([q["base"], lit]).tobytes(), "plan": q["plan"].tobytes()})
        # What one walks on, every meter: STONE, GRAVEL and GRASS of ParisMap.
        floor = np.where(q["kinds"] == G.PATH, 1, np.where(np.isin(q["kinds"], (G.LAWN, G.GARDEN)), 2, 0)).astype("u1")
        write("ground_%d_%d.bin" % (i, j), {"ground": q["ground"].tobytes(), "floor": floor.tobytes()})
    famous = [load("landmarks/" + k) for _, k in to_build()]
    meshes = [m for f in famous for m in f["meshes"]]
    plans = [(f["name"], g) for f in famous for g, _, _ in f["floors"]]
    for a, b in shapely.STRtree([g for _, g in plans]).query([g for _, g in plans], predicate="intersects").T:
        if plans[a][0] < plans[b][0] and plans[a][1].intersection(plans[b][1]).area > .5 * min(plans[a][1].area, plans[b][1].area):
            log("  WARNING: %s and %s stand in the same place" % (plans[a][0], plans[b][0]))
    for q, (origin, mesh, reach) in enumerate(meshes):
        write("landmark_%d.bin" % q, {"origin": ("vector3", [origin]), "reach": ("float", reach), **mesh_table(mesh, 512)})
    left, top = int(AREA[0] - ORIGIN[0]), int(ORIGIN[1] - AREA[3])
    keys = [(left // CHUNK + i, top // CHUNK + j) for i, j in sorted(CHUNKS, key=lambda c: c[::-1])]
    street_at, streets = ST.streets(whole["streets"], whole["decks"], AREA)
    write("map.bin", {"chunks": ("int", keys), "landmarks": len(meshes), "around": ("int", [(AR.WHOLE[k + 2] - AR.WHOLE[k]) // AR.TILE for k in (0, 1)]), "x": left, "z": top, "width": AREA[2] - AREA[0], "depth": AREA[3] - AREA[1],
        "sheet": ("int", SHEET), "lamps": ("float", np.round(lamps, 2)), "signals": ("float", np.round(signals, 3)), "guests": ("float", np.round(guests, 3)), "street_at": street_at.tobytes(), "streets": "\n".join(streets).encode()})
    # Files of an earlier run: the map may have had other squares.
    known = {"chunk_%d_%d.bin" % key for key in keys} | {"far_%d_%d.bin" % at for at in parts} | {"landmark_%d.bin" % q for q in range(len(meshes))} | {"%s_%d_%d.bin" % (kind, *at) for at in parts for kind in ("sheet", "ground")} \
        | {"around_%d_%d.bin" % (i, j) for i in range((AR.WHOLE[2] - AR.WHOLE[0]) // AR.TILE) for j in range((AR.WHOLE[3] - AR.WHOLE[1]) // AR.TILE)}
    for path in glob.glob(os.path.join(OUT, "*_*.bin")):
        if os.path.basename(path) not in known:
            os.remove(path)
    size = written()
    sources.look_at(AREA)
    SO.make(G.the_water(), n, OUTLINE, OUT, to_game, write, log)
    written()
    # The sheets that this bake left alone have the paint of straight.py, but the lanes are new.
    straight.undo(OUT, write, log)
    written()
    side_lanes.make(OUT, write, log, side_lanes.dropped(n, log))
    written()
    circles.make(OUT, write, log)
    written()
    across.make(OUT, write, log)
    written()
    import island                                            # it needs this file itself
    island.make(OUT, write, log)
    written()
    import pajol_station
    pajol_station.make(OUT, write, log)
    written()
    straight.make(OUT, write, log)
    written()
    clear_lanes.make(OUT, write, log)
    written()
    walks.make(OUT, write, log)
    written()
    stops.make(OUT, write, log)
    merges.make(OUT, write, log)
    groups.make(OUT, write, log)
    lights.make(OUT, write, log)
    buses.make(OUT, write, log)
    written()
    holodeck.make(OUT, write, log)
    written()
    import map_fixes
    map_fixes.make(OUT, write, log)
    written()
    overview.make(OUT, write, log)
    written()
    street_list.make(OUT, write, log)
    map_names.make(OUT, write, log)
    phones.make(OUT, write, log)
    zoo_animals.make(write, log)
    rails.make(OUT, write, log)
    written()
    railway.make(OUT, log)
    log("%d chunks, %d landmarks, %d signals, %d lamps; the files of the whole map: %.1f MB, everything: %.1f MB"
        % (len(keys), len(meshes), len(signals), len(lamps), size / 1e6, sum(os.path.getsize(q) for q in glob.glob(os.path.join(OUT, "*.*"))) / 1e6))


def seams(log):
    """Compares neighbouring sheets along their common edge: what the ground is, and how high. Every bake ends with it: it should have
    nothing to say but houses, whose ground does not show."""
    for i, j in SHEETS:
        a, (x0, y0, x1, y1) = load("levels", i, j), core(i, j)
        for other, x, y in (((i + 1, j), np.full(SHEET[1] * 2, x1), np.arange(y0, y1, .5) + .25), ((i, j + 1), np.arange(x0, x1, .5) + .25, np.full(SHEET[0] * 2, y0))):
            if other not in SHEETS:
                continue
            b = load("levels", *other)
            kind = [q.kind[((q.y1 - y) * 2).astype(int), ((x - q.x0) * 2).astype(int)] for q in (a, b)]
            drawn = [T.level_of(k) for k in kind]                 # on a bridge its deck, not the river bank below
            off = np.abs(a.at(drawn[0], x, y) - b.at(drawn[1], x, y))
            for what, bad in (("kind", kind[0] != kind[1]), ("height", (off > .06) & (kind[0] >= 0) & (kind[0] != G.WATER))):
                runs = np.flatnonzero(np.diff(np.concatenate([[0], bad.astype(int), [0]])))
                for s, e in zip(runs[::2], runs[1::2]):
                    if e - s >= 4:
                        log("%d_%d / %d_%d: %s, %.1f m at game position %.0f, %.0f: %s" % (i, j, *other, what, (e - s) / 2, x[s] - ORIGIN[0], ORIGIN[1] - y[s],
                            (kind[0][s], kind[1][s]) if what == "kind" else "%.2f m" % off[s:e].max()))


def quietly():
    """Leaves the computer to others: this process only gets what they do not need."""
    if os.name == "nt":
        ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)


def job(task):
    """One of the functions above in its own process. Returns the title and what it has to say."""
    title, work, *args = task
    t0, said = time.time(), []
    work(*args, lambda *a: said.append("%6.1f s %s" % (time.time() - t0, " ".join(str(v) for v in a))))
    written()
    return title, said + ["%6.1f s in all" % (time.time() - t0)]


def side_by_side(jobs, log, count=AT_ONCE, each=1):
    """[(title, function, arguments...)], some at a time, each in a new process: that gives its memory back. each: how many jobs a process does; more than one only
    for landmarks, because what woods.py and parks.py remember holds for a single sheet."""
    os.environ["BAKE_CORES"] = str(max(8 // count, 1))
    if each > 1:
        with concurrent.futures.ProcessPoolExecutor(count, multiprocessing.get_context("spawn"), quietly, max_tasks_per_child=each) as pool:
            for done in concurrent.futures.as_completed([pool.submit(job, task) for task in jobs]):
                title, said = done.result()
                if len(said) > 1:
                    log("[%s]\n%s" % (title, "\n".join("           " + v for v in said)))
        return

    def alone(task):
        # Stops with an error if the process dies; a Pool would wait for it forever.
        with concurrent.futures.ProcessPoolExecutor(1, multiprocessing.get_context("spawn"), quietly) as one:
            return one.submit(job, task).result()
    with concurrent.futures.ThreadPoolExecutor(count) as pool:
        try:
            for done in concurrent.futures.as_completed([pool.submit(alone, task) for task in jobs]):
                title, said = done.result()
                if len(said) > 1:
                    log("[%s]\n%s" % (title, "\n".join("           " + v for v in said)))
        except BaseException:
            pool.shutdown(cancel_futures=True)
            raise


def main():
    t0 = time.time()
    log = lambda *a: print("%6.1f s" % (time.time() - t0), *a, flush=True)
    quietly()
    os.makedirs(OUT, exist_ok=True)
    words = sys.argv[1:]
    step = words.pop(0) if words and words[0] in (*ORDER, "seams") else "around" if not words else "ground"
    if step == "seams":
        return seams(log)
    every = SHEETS
    sheets = [tuple(int(v) for v in w.split("_")) for w in words] or every
    again = lambda name: ORDER.index(step) <= ORDER.index(name)
    if again("ground") and not words or not os.path.exists(path_of("whole")):
        save("whole", G.prepare(AREA, log, OUTLINE))
    if step == "around":
        export_around(save("around", AR.build(OUTLINE, log)), log)
        if sys.argv[1:]:
            return
        written()
    if again("ground"):
        side_by_side([("%d_%d" % s, survey_ground, *s) for s in sheets], log)
        sheets = sorted({*sheets, *agree(sheets, log)}, key=lambda s: s[::-1])
    if again("buildings"):
        side_by_side([("%d_%d" % s, survey_sheet, *s, step) for s in sheets], log)
    if again("buildings") or not os.path.exists(path_of("homes")):
        save("homes", [h for s in SHEETS for h in load("share", *s)["homes"]])
    if again("landmarks"):
        side_by_side([(k, make_landmarks, k) for _, k in to_build()], log, each=25)
    # A new statue is in the way of the footpaths. Otherwise the streets don't care about a famous building that was only improved.
    if again("roads") and (step != "landmarks" or not os.path.exists(path_of("roads")) or not load("roads").get("standing", shapely.Point()).equals(standing_there())):
        before = places_of(load("roads")) if os.path.exists(path_of("roads")) else None
        network(log)
        # Every sheet knows the points of lanes, junctions and parked cars by their numbers, which are the same for the whole map.
        # A few points come out a millimetre or two elsewhere whenever this step runs again: that is no other place.
        now = places_of(load("roads"))
        if len(sheets) < len(every) and (before is None or before[1] != now[1] or np.abs(before[0] - now[0]).max() > .01):
            log("  the points of the streets have new numbers: all sheets are written again")
            sheets = every
    side_by_side([("%d_%d" % s, export_sheet, *s) for s in sheets], log)
    assemble(log)
    seams(log)


if __name__ == "__main__":
    main()
