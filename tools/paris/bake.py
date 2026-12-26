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
roofs and facades; parks.py finds the trees, cafes.py places for terraces); for the whole map roads (roads.py makes lanes, lights, crosswalks,
footpaths) and landmarks (notre_dame.py, churches.py, churches_west.py, churches_east.py, palaces.py, louvre.py, towers.py, monuments.py, monuments_east.py; only those that changed are built again); and
for each sheet the export: crossings.py (bridges), stairs.py (steps), street_things.py (lamps, traffic lights, benches, name plates), and here: everything is cut
into chunks of 200 m, as scripts/paris/paris_map.gd reads them: chunk_x_y.bin, for when the player comes near. far_i_j.bin has all the
chunks of a sheet as they are seen from afar and is always in memory, sheet_i_j.bin has the pictures of a sheet, ground_i_j.bin the heights
to stand on (in memory near the player), map.bin is for the whole map, and each landmark_N.bin holds one famous building.

The game's origin is Lambert 93 (652000, 6861800), 28 m above the sea: x to the east, z to the south.
"""
import concurrent.futures
import ctypes
import glob
import hashlib
import math
import multiprocessing
import os
import pickle
import struct
import sys
import time
import zlib

import numpy as np
import shapely
from scipy import ndimage

import around as AR
import buildings as BU
import cafes as CF
import churches as CH
import churches_east as CE
import churches_west as CW
import crossings as X
import former as FO
import monuments_south as MS
import notre_dame as ND
import palaces as PA
import towers as TW
import monuments as MO
import monuments_east as ME
import ground as G
import louvre as LV
import metro
import overpasses
import parks as PK
import roads as R
import seams as SM
import sounds as SO
import sources
import stairs as SA
import street_things as ST
import terrain as T

AREA = (647600, 6858600, 655600, 6865800)
SHEET = (1000, 800)
MARGIN = 160
AT_ONCE = max(1, int(os.environ.get("BAKE_SHEETS", 3)))  # each sheet takes up to 2 GB of memory
ORIGIN = np.array([652000.0, 6861800.0, 28.0])
CHUNK = 200
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "paris")
ACROSS, DOWN = (AREA[2] - AREA[0]) // SHEET[0], (AREA[3] - AREA[1]) // SHEET[1]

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

BALLAST = (1.0, .92, .80)            # the tint of the gravel on railways
# The middle colour of the textures (linear), for what is drawn without them from afar.
MIDDLE_COLOR = {LIMESTONE: (.537, .491, .412), COBBLES: (.151, .144, .130), GRANITE: (.336, .326, .319), ASPHALT: (.224, .217, .211), GRASS: (.055, .070, .027), GRAVEL: (.098, .099, .088)}


# --- Godot's own format for stored values, read by bytes_to_var() -------------------------------

def variant(v):
    pad = lambda b: b + b"\0" * (-len(b) % 4)
    if isinstance(v, dict):
        return struct.pack("<II", 27, len(v)) + b"".join(variant(k) + variant(w) for k, w in v.items())
    if isinstance(v, str):
        b = v.encode()
        return struct.pack("<II", 4, len(b)) + pad(b)
    if isinstance(v, int):
        return struct.pack("<Ii", 2, v)
    if isinstance(v, bytes):
        return struct.pack("<II", 29, len(v)) + pad(v)
    kind, a = v
    a = np.asarray(a)
    code, width, dtype = {"int": (30, 1, "<i4"), "float": (32, 1, "<f4"), "vector2": (35, 2, "<f4"), "vector3": (36, 3, "<f4"), "color": (37, 4, "<f4")}[kind]
    a = a.astype(dtype).reshape(-1, width)
    return struct.pack("<II", code, len(a)) + a.tobytes()


PACKERS = concurrent.futures.ThreadPoolExecutor(G.CORES)
writing = []


def write(name, value):
    """Packs and saves a file on another core. written() waits for them all."""
    data = variant(value)

    def work():
        packed = struct.pack("<I", len(data)) + zlib.compress(data, 9)
        with open(os.path.join(OUT, name), "wb") as f:
            f.write(packed)
        return len(packed)
    writing.append(PACKERS.submit(work))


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


def ground_triangles(t, out, ballast):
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
    # Between the tracks the gravel is grey and brown.
    shapely.prepare(ballast)
    done = rock.copy()
    done[t["kind"] == G.PATH] = shapely.contains_xy(ballast, *t["pos"][t["kind"] == G.PATH].mean(axis=1)[:, :2].T)
    dark = done & ~rock & ~drop
    done |= drop
    out.add(p[dark], smooth[dark], (*(v / 3 for v in BALLAST), 0.0), (GRAVEL, SURFACE), k[dark])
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
    """Red and white planks where streets leave the map. Returns the triangles that stop everything at its edge."""
    x0, y0, x1, y1 = AREA
    F = np.array(r["faces"], dtype=object)
    open_ = np.isin(r["kinds"], (G.STREET, G.SIDEWALK, G.LANE, G.GUTTER, G.CURB, G.BRIDGE, G.BRIDGE_WALK, G.COURT, G.GARDEN, G.QUAY, G.PATH, G.LAWN))
    edge = shapely.box(x0 + 1.2, y0 + 1.2, x1 - 1.2, y1 - 1.2)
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
    c = to_game(np.array([(x0 + 1.2, y0 + 1.2, 0), (x1 - 1.2, y0 + 1.2, 0), (x1 - 1.2, y1 - 1.2, 0), (x0 + 1.2, y1 - 1.2, 0)], float))
    stop = []
    for a, b in zip(c, np.roll(c, -1, axis=0)):
        t = np.linspace(0, 1, int(math.dist(a, b) / 24) + 1)
        for u, v in zip(t[:-1], t[1:]):
            p, q_ = a + (b - a) * u, a + (b - a) * v
            p, q_, up = p * [1, 0, 1] - [0, 5, 0], q_ * [1, 0, 1] - [0, 5, 0], np.array([0, 75, 0])
            stop += [(p, q_ + up, q_), (p, p + up, q_ + up)]
    stop = np.array(stop)
    inward = np.array([(c[0] + c[2])[0] / 2, 0, (c[0] + c[2])[2] / 2]) - stop.mean(axis=1)
    turn = np.einsum("ij,ij->i", np.cross(stop[:, 1] - stop[:, 0], stop[:, 2] - stop[:, 0]), inward * [1, 0, 1]) > 0
    stop[turn] = stop[turn][:, ::-1]
    return stop


def pools(r, levels, out):
    """The water basins of the parks: a stone rim around still water. Returns the rims to collide with."""
    solid = [np.zeros((0, 3, 3))]
    for g in r["pools"]:
        g = shapely.geometry.polygon.orient(g.simplify(.05), 1.0)
        c = shapely.get_coordinates(g.exterior)
        z = float(np.median(levels.at(np.zeros(len(c), int), c[:, 0], c[:, 1]))) + T.STEP / 2
        rim = shapely.geometry.polygon.orient(g.buffer(.4, join_style="mitre", mitre_limit=2), 1.0)

        def flat(shape, h, color, uv2):
            tri = shapely.get_coordinates(shapely.constrained_delaunay_triangles(shape)).reshape(-1, 4, 2)[:, :3]
            p = to_game(np.dstack([tri, np.full(tri.shape[:2], z + h)]))
            out.add(p, np.tile([0.0, 1.0, 0.0], (len(p), 3, 1)), color, uv2, chunk_of(p.mean(axis=1)[:, [0, 2]]))
        stone, s = (.62 / 3, .61 / 3, .58 / 3, 0.0), (LIMESTONE, SURFACE)
        flat(g, .30, (.012, .020, .015, 0.0), (0.06, PAINTED))
        flat(rim.difference(g), .42, stone, s)
        for ring, turn, low in ((rim, 1, -.3), (g, -1, .25)):
            p = shapely.get_coordinates(ring.exterior)[::turn]
            a, b = p[:-1], p[1:]
            d = (b - a) / np.maximum(np.hypot(*(b - a).T), 1e-6)[:, None]
            at = lambda q, h: np.column_stack([q, np.full(len(q), z + h)])
            q = to_game(np.stack([at(a, low), at(b, low), at(b, .42), at(a, .42)], axis=1))
            n = np.column_stack([d[:, 1], np.zeros(len(d)), d[:, 0]])
            out.add(quads(q), np.repeat(np.repeat(n, 2, axis=0)[:, None], 3, axis=1), stone, s, np.repeat(chunk_of(q.mean(axis=1)[:, [0, 2]]), 2, axis=0))
            solid += [quads(q), quads(q)[:, ::-1]]
    return np.concatenate(solid)


def white_lines(n, tarmac, area, out):
    q = n["lines"][shapely.contains_xy(shapely.box(*area), n["lines"].mean(axis=1))]
    z = tarmac.at(q.reshape(-1, 2), None).reshape(-1, 4)
    ok = ~np.isnan(z).any(axis=1)
    p = to_game(np.dstack([q[ok], z[ok] + 0.012]))
    k = chunk_of(p.mean(axis=1)[:, [0, 2]])
    out.add(quads(p), np.tile([0.0, 1.0, 0.0], (len(p) * 2, 3, 1)), (1.0, 1.0, 1.0, 0.0), (ASPHALT, MARKING), np.repeat(k, 2, axis=0))


def places_of(n):
    """All places of the network whose height counts, and how many there are of each kind."""
    lists = [np.concatenate([l["points"] for l in n["lanes"]]), np.concatenate([t["points"] for t in n["turns"]]), np.array([v["center"] for v in n["nodes"]]),
        np.array([a["a"] for a in n["arms"]]), np.array([a["b"] for a in n["arms"]]), n["spaces"][:, :2]]
    # Lanes may swing over the edge of the map by a hand's breadth: they get the height at the edge.
    return np.clip(np.concatenate(lists), (AREA[0], AREA[1]), (AREA[2] - 0.01, AREA[3] - 0.01)), [len(q) for q in lists]


def write_roads(n, z):
    """The network of roads.py for ParisRoads. z: the heights of places_of()."""
    places, count = places_of(n)
    lanes_, turns_, nodes_, a_, b_, spaces_ = np.split(np.round(to_game(np.column_stack([places, z])), 2), np.cumsum(count)[:-1])
    starts = lambda items: ("int", np.concatenate([[0], np.cumsum([len(i) for i in items])]))
    lanes, turns, arms = n["lanes"], n["turns"], n["arms"]
    write("roads.bin", {
        "lane_at": starts([l["points"] for l in lanes]), "lane_points": ("vector3", lanes_),
        "lane_from": ("int", [l["start"] for l in lanes]), "lane_to": ("int", [l["end"] for l in lanes]), "lane_speed": ("float", [l["speed"] for l in lanes]),
        "turn_at": starts([t["points"] for t in turns]), "turn_points": ("vector3", turns_),
        "turn_from": ("int", [t["start"] for t in turns]), "turn_to": ("int", [t["end"] for t in turns]), "turn_kind": ("int", [t["kind"] for t in turns]),
        "against_at": starts([t["against"] for t in turns]), "against": ("int", [a for t in turns for a in t["against"]]),
        "node": ("vector3", nodes_), "node_lights": ("int", [int(v["lights"]) for v in n["nodes"]]),
        "arm_node": ("int", [a["node"] for a in arms]), "arm_phase": ("int", [a["phase"] for a in arms]), "arm_a": ("vector3", a_), "arm_b": ("vector3", b_),
        "walk": ("vector2", np.round(np.column_stack([n["paths"][:, 0] - ORIGIN[0], ORIGIN[1] - n["paths"][:, 1]]), 2)), "links": ("int", n["links"]),
        "spaces": ("vector3", spaces_), "space_ways": ("vector2", np.round(n["spaces"][:, 2:] * [1, -1], 3))})


def shared(p, n, c, u):
    """Triangles as vertices and an index, clockwise from the side the normal points to."""
    turn = np.einsum("ij,ij->i", np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), n[:, 0])
    flip = turn > 0
    p, n = p.copy(), n.copy()
    p[flip], n[flip] = p[flip][:, ::-1], n[flip][:, ::-1]
    row = np.column_stack([p.reshape(-1, 3), n.reshape(-1, 3), np.repeat(c, 3, axis=0), np.repeat(u, 3, axis=0)])
    key = np.round(row * [1000, 1000, 1000, 100, 100, 100, 500, 500, 500, 255, 10, 10]).astype(np.int64)
    _, first, index = np.unique(key, axis=0, return_index=True, return_inverse=True)
    # In the order the triangles use them: better for the graphics card, and for compression.
    order = np.argsort(first)
    rank = np.empty(len(order), int)
    rank[order] = np.arange(len(order))
    row = row[first[order]]
    return row[:, :3], np.round(row[:, 3:6], 3), np.round(row[:, 6:10], 3), row[:, 10:], rank[index.ravel()]


# --- Landmarks, modelled instead of scanned --------------------------------------------------------

FINISH = {          # surface or roughness, tint or colour, style
    ND.STONE: (LIMESTONE, (.56, .545, .51), SURFACE), ND.LEAD: (ZINC, (.36, .385, .40), SURFACE), ND.GLASS: (0.25, (.018, .021, .027), PAINTED),
    ND.WOOD: (0.6, (.085, .040, .022), PAINTED), ND.IRON: (0.5, (.014, .014, .014), PAINTED), ND.DARK: (0.9, (.012, .011, .010), PAINTED),
    CH.SLATE: (SLATE, (.95, .97, 1.0), SURFACE), CH.TILE: (SLATE, (2.3, 1.45, 1.05), SURFACE), CH.GOLD: (0.35, (.62, .38, .09), PAINTED), CH.BLUE: (0.5, (.012, .035, .16), PAINTED),
    LV.PAINT: (0.6, (.42, .41, .38), PAINTED), LV.CLAY: (0.45, (.22, .085, .06), PAINTED), LV.BRONZE: (0.45, (.035, .085, .06), PAINTED),
    TW.BROWN: (0.55, (.105, .072, .048), PAINTED), MO.ROSE: (0.6, (.40, .255, .20), PAINTED),
    TW.SMOKE: (0.22, (.042, .058, .075), PAINTED), TW.ALUMINIUM: (0.42, (.12, .12, .115), PAINTED),
    PA.VERDIGRIS: (0.52, (.13, .26, .21), PAINTED), MO.SCARLET: (0.40, (.65, .018, .025), PAINTED),
    CW.TRAVERTINE: (LIMESTONE, (.81, .80, .76), SURFACE), ME.BRICK: (0.85, (.20, .085, .055), PAINTED),
    MS.TURF: (GRASS, (.62, .84, .42), SURFACE), MS.AZURE: (0.42, (.035, .11, .27), PAINTED), MS.CONCRETE: (CONCRETE, (.62, .61, .58), SURFACE)}


# From how far on (m) details of what size (m) are left out: always less than a pixel.
SIMPLER = ((700.0, .5), (1600.0, 1.1))


def simpler(p, n, finish, cell):
    """The same triangles for far away: corners in the same cube of this size become one."""
    at = p.reshape(-1, 3)
    of = np.unique(np.floor(at / cell + .5).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    many = np.bincount(of)
    middle = np.column_stack([np.bincount(of, at[:, k]) / many for k in range(3)])
    t = of.reshape(-1, 3)
    ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0])
    t, n, finish = t[ok], n[ok].mean(axis=1), finish[ok]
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


def to_build():
    """(module, name) of every landmark."""
    return [(ND, "notre_dame"), *((m, k) for m in (CH, CW, PA, TW, MO) for k in m.PLACES), (LV, "louvre"), *((m, k) for m in (CE, ME, MS, FO) for k in m.PLACES)]


def make_landmark(name, homes, at, survey, log):
    """Builds one of them. homes: [(ground plan, whether it is a church or a tower)] of all buildings around it, at: the height of the city's ground
    at points. Returns meshes: [(origin, triangles as from shared(), from how far to how far they are drawn)], triangles, floors: [(ground plan, plans of the houses it replaces, paving)],
    solid: the triangles to collide with."""
    module = next(m for m, k in to_build() if k == name)
    inside = lambda shape, much: [g for g, _ in homes if g.intersects(shape) and g.intersection(shape).area > much * g.area]
    if module is ND:
        p, n, finish, part = ND.build()
        shape = ND.outline()
        models = [(p[part == i], n[part == i], finish[part == i], shape) for i in range(len(ND.PARTS))]
        floors = [(shape, inside(shape, .4), [])]
    elif module is LV:
        p, n, finish, part, palace, arch = LV.build(at)
        models = [(p[part == i], n[part == i], finish[part == i], shapely.box(*(lambda q: (*q.min(axis=0), *q.max(axis=0)))(p[part == i][..., :2].reshape(-1, 2)))) for i in range(len(LV.PARTS))]
        floors = [(palace, inside(shapely.union_all([shapely.Polygon(g.exterior) for g in shapely.get_parts(palace)]), .5), []), (arch, inside(arch.convex_hull, .5), [])]
    else:
        p, n, finish, plan, gone = module.build(name, homes) if module is CH else module.build(name, homes, survey)
        there = (module is not CH or gone) and not plan.is_empty
        models = [(p, n, finish, plan if there else shapely.Point(*p[..., :2].reshape(-1, 2).mean(axis=0)).buffer(1))]
        floors = [(plan, [homes[i][0] for i in gone], list(PA.PAVED.get(name, ())) if module is PA else [])] if there else []
        if name in TW.SIMPLE:
            models = [(*module.build(name, homes, survey, 1)[:3], plan), *models]
    color = np.array([(*(v / 3 if FINISH[f][2] == SURFACE else v for v in FINISH[f][1]), 7 / 255) for f in range(len(FINISH))])
    uv2 = np.array([(FINISH[f][0], FINISH[f][2]) for f in range(len(FINISH))], float)
    meshes, solid = [], [np.zeros((0, 3, 3))]
    for p, n, finish, plan in models:
        origin = np.floor(to_game(np.array([*plan.centroid.coords[0], 28.0]))) * [1, 0, 1]
        m = np.stack([n[..., 0], n[..., 2], -n[..., 1]], axis=-1)
        q = to_game(p) - origin
        if name in TW.SIMPLE or len(p) < 5000:
            reach = (0.0, 0.0) if name not in TW.SIMPLE else (0.0, TW.SIMPLE[name]) if meshes else (TW.SIMPLE[name], 0.0)
            meshes.append((origin, shared(q, m, color[finish], uv2[finish]), reach))
            continue
        for k, (start, cell) in enumerate(((0.0, 0), *SIMPLER)):
            a, b_, c = simpler(q, m, finish, cell) if cell else (q, m, finish)
            meshes.append((origin, shared(a, b_, color[c], uv2[c]), (start, SIMPLER[k][0] if k < len(SIMPLER) else 0.0)))
    for shape, _, _ in floors:
        for ring in (np.array(q.coords) for g in shapely.get_parts(shape) for q in (lambda g: (g.exterior, *g.interiors))(shapely.geometry.polygon.orient(g, 1.0))):
            low = at(ring).min()
            lo, hi = np.full(len(ring) - 1, low - 2.0), np.full(len(ring) - 1, low + 14.0)
            a, b_ = ring[:-1], ring[1:]
            walls = np.stack([np.column_stack([a, lo]), np.column_stack([b_, lo]), np.column_stack([b_, hi]), np.column_stack([a, hi])], axis=1)
            solid.append(quads(to_game(walls))[:, ::-1])           # counterclockwise walls, seen from outside: turned around
    if module is ME:
        q = quads(to_game(ME.walks(name)))
        solid += [q, q[:, ::-1]]
    triangles = np.concatenate([p for p, _, _, _ in (models[:1] if name in TW.SIMPLE else models)]).astype(np.float32)
    log("  %s: %d triangles" % (name, len(triangles)))
    return dict(name=name, meshes=meshes, triangles=triangles, floors=floors, solid=np.concatenate(solid))


def replace_houses(b, levels, area, famous, out):
    """The other buildings of a sheet, and paving below the landmarks."""
    B = b["buildings"]
    tree, gone = shapely.STRtree(np.array([h["poly"] for h in B], dtype=object)), set()

    def pave(floor, above):
        """Paving, that much higher than the ground."""
        floor = shapely.intersection(floor, [shapely.box(x, y, x + CHUNK, y + CHUNK) for x in range(area[0] // CHUNK * CHUNK, area[2], CHUNK) for y in range(area[1] // CHUNK * CHUNK, area[3], CHUNK)])
        c = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.segmentize(floor[shapely.area(floor) > 1e-3], 8.0)))).reshape(-1, 4, 2)[:, :3]
        if len(c):
            xy = c.reshape(-1, 2)
            f = to_game(np.column_stack([xy, levels.at(np.zeros(len(xy), int), xy[:, 0], xy[:, 1]) + T.STEP / 2 + above]).reshape(-1, 3, 3))
            out.add(f, np.tile([0.0, 1.0, 0.0], (len(f), 3, 1)), (*(v / 3 for v in GROUND[G.SIDEWALK][1]), 0.0), (PAVING, SURFACE), chunk_of(f.mean(axis=1)[:, [0, 2]]))
    for shape, houses, more in (f for m in famous for f in m["floors"]):
        if houses:
            zone = shapely.union_all(houses)
            gone |= {i for i in tree.query(zone, predicate="intersects").tolist() if B[i]["poly"].intersection(zone).area > .5 * B[i]["poly"].area}
        pave(shapely.union_all([shape.buffer(0.5), *[g.buffer(0.05) for g in houses]]), -0.02)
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
    base = T.base_map(levels, area)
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


def plan(levels, landmark, area):
    """The minimap and full city map, 2 m per pixel (sRGB)."""
    tones = np.full((16, 3), (72, 74, 80), np.float32)                      # houses and what is not named below
    for kinds, tone in (((G.STREET, G.BRIDGE, G.CURB, G.GUTTER, G.LANE), (168, 172, 180)), ((G.SIDEWALK, G.BRIDGE_WALK, G.QUAY), (112, 115, 122)), ((G.COURT,), (88, 91, 98)),
            ((G.GARDEN, G.LAWN), (66, 112, 62)), ((G.PATH,), (140, 132, 104)), ((G.WATER,), (44, 88, 122))):
        tones[list(kinds)] = tone
    # HOUSE is -2, one of the two default tones at the end. Index 0 is STREET.
    big = tones[levels.kind]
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
    for i, (k, (p, n, f)) in enumerate(ST.models().items()):
        v, nn, cc, uu, index = shared(p, np.repeat(n[:, None], 3, axis=1) if n.ndim == 2 else n, color[f], uv2[f])
        out.update({"v%d" % i: ("vector3", np.round(v, 3)), "n%d" % i: ("vector3", nn), "c%d" % i: ("color", cc), "u%d" % i: ("vector2", uu), "i%d" % i: ("int", index)})
    ST.names_picture(names, os.path.join(OUT, "names.png"), os.path.join(G.sources.RAW, "FjallaOne-Regular.ttf"))
    write("things.bin", out)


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
    tint = np.where((layer == GRAVEL)[:, None], (.9, .9, .9), np.where((kind == BU.TILES)[:, None], (2.5, 1.55, 1.1), np.where((layer == SLATE)[:, None], (1.0, 1.0, 1.0), (.62, .63, .64))))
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


def tones(kind, area, ballast, places):
    """The colour of the ground around these places as it is close by, in the middle of all its pieces within 13 m. kind: levels.kind."""
    kind = kind[2::4, 2::4]                                      # every 2 m
    color = np.zeros((max(GROUND) + 1, 4))
    for k, (layer, tint, style) in GROUND.items():
        color[k] = *np.multiply(MIDDLE_COLOR[layer], tint), 1
    seen = np.where((kind >= 0)[..., None], color[np.maximum(kind, 0)], 0.0)
    row, col = np.nonzero(kind == G.PATH)
    mine = shapely.contains_xy(ballast, area[0] + col * 2 + 1.25, area[3] - row * 2 - 1.25)
    seen[row[mine], col[mine], :3] = np.multiply(MIDDLE_COLOR[GRAVEL], BALLAST)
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
    decks = shapely.intersection(np.array([g for g, _, _ in r["decks"]], dtype=object), r["water"].buffer(3.0))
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
    p, n, color = AR.horizon(log)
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

def core(i, j):
    x, y = AREA[0] + i * SHEET[0], AREA[3] - j * SHEET[1]
    return x, y - SHEET[1], x + SHEET[0], y


def part_of(g, box):
    """The surfaces of a shape inside a box."""
    return [q for q in shapely.get_parts(shapely.get_parts(shapely.intersection(g, shapely.box(*box), grid_size=G.SNAP))) if q.geom_type == "Polygon" and q.area > .001]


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
        i, j = np.clip((x - AREA[0]) // SHEET[0], 0, ACROSS - 1).astype(int), np.clip((AREA[3] - y) // SHEET[1], 0, DOWN - 1).astype(int)
        for a, b in set(zip(i.tolist(), j.tolist())):
            if (a, b) not in self.sheets:
                self.sheets[a, b] = load("levels", a, b)
            s = (i == a) & (j == b)
            out[s] = self.sheets[a, b].at(level[s], x[s], y[s])
        return out


ORDER = ("around", "ground", "terrain", "buildings", "roads", "landmarks", "export")


def survey_ground(i, j, log):
    """The step ground of a sheet."""
    whole = load("whole")
    G.learn(whole)
    area = with_margin(i, j, whole)
    sources.look_at(area)
    r = G.build(area, whole, log)
    r["survey"] = {"Arbre": r["survey"].get("Arbre", [])}
    save("ground", {**r, "h": None}, i, j)


def compare(i, j):
    """What this sheet and its neighbours to the east and south have to change to agree: [(sheet, surface, kind)]."""
    out, mine = [], load("ground", i, j)
    for other in ((i + 1, j), (i, j + 1)):
        if other[0] < ACROSS and other[1] < DOWN and os.path.exists(path_of("ground", *other)):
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
            around = {(i - a, j - b) for i, j in {*sheets, *changed} for a, b in ((0, 0), (1, 0), (0, 1)) if i >= a and j >= b}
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
        levels = t["levels"]
        del t
    else:
        levels = load("levels", i, j)
    b = BU.build(r, levels, log)
    b["light"], b["light_of"] = AR.roofs(b["buildings"], [h["free"] for h in b["buildings"]], r["h"])
    save("buildings", b, i, j)
    planted = PK.trees(r, levels, log)
    mine, box = core(i, j), shapely.box(*core(i, j))
    here = lambda q: (q[..., 0] >= mine[0]) & (q[..., 0] < mine[2]) & (q[..., 1] >= mine[1]) & (q[..., 1] < mine[3])
    F, kinds = np.array(r["faces"], dtype=object), np.asarray(r["kinds"])
    s = shapely.intersects(F, box)
    F, kinds = F[s], kinds[s]
    whole_ones = shapely.within(F, box)
    cut = [(q, k) for f, k in zip(F[~whole_ones], kinds[~whole_ones]) for q in part_of(f, mine)]
    save("share", dict(faces=[*F[whole_ones], *(q for q, _ in cut)], kinds=np.concatenate([kinds[whole_ones], np.array([k for _, k in cut], int)]),
        fence=shapely.union_all([v["fence"] for v in r["parks"].values()]).intersection(box), low=r["low"].intersection(box), planted=planted[here(planted)],
        places=[p for p in CF.sites(r, b, levels, planted) if here(p[1]["p"])],
        homes=[(h["poly"], h["special"]) for h in b["buildings"] if here(np.array(h["poly"].representative_point().coords[0]))]), i, j)


def network(log):
    """The step roads: joins what the sheets share."""
    shares = [load("share", i, j) for j in range(DOWN) for i in range(ACROSS)]
    low = shapely.union_all([s["low"] for s in shares])
    whole = load("whole")
    lanes = [(l, p, ok and not G.down_by_the_river(l, p, low)) for l, p, ok in whole["streets"]]
    r = dict(area=AREA, hills=whole["gardens"].get(G.HILLS), decks=whole["decks"], lanes=lanes, faces=[f for s in shares for f in s["faces"]], kinds=np.concatenate([s["kinds"] for s in shares]), parks={"all": {"fence": shapely.union_all([s["fence"] for s in shares])}})
    planted = np.concatenate([s["planted"] for s in shares])
    cafes = CF.choose([p for s in shares for p in s["places"]], log)
    log("  %d faces, %d trees" % (len(r["faces"]), len(planted)))
    save("roads", {**R.build(r, planted, cafes, log), "cafes": cafes, "homes": [h for s in shares for h in s["homes"]]})


# Where the palaces are that are drawn in the coordinates of the map.
MIDDLE = {"institut": (651362, 6862073), "luxembourg": (651357, 6861150), "royal": (651398, 6862867), "exchange": (651786, 6862732), "town_hall": (651676, 6862420), "louvre": (651200, 6862600), "notre_dame": (652300, 6861640)}


def make_landmarks(name, log):
    """Builds a landmark, unless nothing about it has changed."""
    homes = load("roads")["homes"]
    module = next(m for m, k in to_build() if k == name)
    if module is FO:
        near = FO.QUARTERS[FO.PLACES[name]].buffer(20)
    else:
        at = MIDDLE.get(name) or (lambda x, y: (652000 + x, 6861800 - y) if module is CH else (x, y))(*module.PLACES[name][:2])
        near = shapely.Point(at).buffer(700 if module is LV else 350)
    homes = [h for h in homes if h[0].intersects(near)]
    state = hashlib.sha1()
    for m in sorted({ND, CH, CW, PA, TW, module}, key=lambda m: m.__name__):
        with open(m.__file__, "rb") as f:
            state.update(f.read())
    state.update(repr((FINISH, SIMPLER, [shapely.to_wkb(g) for g, _ in homes])).encode())
    levels, corners = Everywhere(), shapely.get_coordinates([g for g, _ in homes])
    state.update(np.round(levels.at(np.zeros(len(corners), int), *corners.T), 1).tobytes())
    cache = path_of("landmarks/" + name)
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    if os.path.exists(cache) and load("landmarks/" + name)["state"] == state.hexdigest():
        return
    sources.look_at(near.bounds)
    survey = {q["cleabs"][-16:]: shapely.union_all([shapely.Polygon([c[:2] for c in part[0]], [[c[:2] for c in hole] for hole in part[1:]]) for part in g["coordinates"]]) for g, q in sources.layer("batiment")}
    save("landmarks/" + name, {**make_landmark(name, homes, lambda q: levels.at(np.zeros(len(q), int), q[:, 0], q[:, 1]), survey, log), "state": state.hexdigest()})


def export_sheet(i, j, log):
    """Writes the chunks of a sheet. What the whole map needs goes to part.pickle."""
    G.learn(load("whole"))
    r = load("ground", i, j)
    area, mine = r["area"], core(i, j)
    sources.look_at(area)
    r["faces"], r["kinds"] = PK.lay_out(r["faces"], r["kinds"], r)
    t, levels, b, n_ = load("terrain", i, j), load("levels", i, j), load("buildings", i, j), load("roads")
    names = ST.names_of(load("whole")["streets"])
    frame = shapely.box(*area)
    famous = [load("landmarks/" + k) for _, k in to_build()]
    famous = [m for m in famous if frame.intersects(shapely.box(*(lambda q: (*q.min(axis=0), *q.max(axis=0)))(m["triangles"][..., :2].reshape(-1, 2))))]
    landmark = np.concatenate([np.zeros((0, 3, 3), np.float32)] + [m["triangles"] for m in famous])
    out = Triangles()
    b = replace_houses(b, levels, area, famous, out)
    B = b["buildings"]
    home_at = to_game(np.array([[*h["poly"].representative_point().coords[0], 28.0] for h in B]))[:, [0, 2]]
    home_chunk = chunk_of(home_at)
    steps, bridges = Triangles(), Triangles()
    t, ramps, ends, handrails, flights = SA.build(r, t, levels, shapely.union_all([g.buffer(.6) for m in famous for g, _, _ in m["floors"]]), sys.modules[__name__], steps)
    ground_triangles(t, out, r["ballast"])
    if r["decks"]:
        ways = [shapely.LineString(w["points"][:, :2]) for w in (*n_["lanes"], *n_["turns"]) if len(w["points"]) > 1]
        X.build(r, levels, sys.modules[__name__], bridges, shapely.STRtree([w for w in ways if w.intersects(frame)]))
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
    solid = np.concatenate([piers, *[m["solid"] for m in famous], barriers(r, levels, out), pools(r, levels, out),
        quads(to_game(np.concatenate([ramps, ends])))[:, ::-1], quads(to_game(handrails)), quads(to_game(handrails))[:, ::-1]])
    tarmac = Tarmac(t)
    white_lines(n_, tarmac, area, out)
    in_core = lambda q: (q[..., 0] >= mine[0]) & (q[..., 0] < mine[2]) & (q[..., 1] >= mine[1]) & (q[..., 1] < mine[3])
    places = np.flatnonzero(in_core(places_of(n_)[0]))
    heights = tarmac.at(places_of(n_)[0][places], lambda x, y: levels.at(np.zeros(len(x), int), x, y))
    p, n, c, u, k = out.join()
    is_ground = np.arange(len(p)) < n_ground
    picture, base = pictures(b, levels, landmark, area)
    # The height to stand on, every 50 cm.
    lift = np.array([T.RAISED.get(q, T.STEP / 2) for q in range(14)] + [0.0, 0.0])[levels.kind]
    level = np.append(T.level_of(np.arange(14)), [0, 0])[levels.kind]
    stand = np.choose(level, levels.maps) + lift
    row, col = np.nonzero(levels.kind == G.WALL)
    stand[row, col] = levels.at(np.zeros(len(row), int), area[0] + col * .5 + .25, area[3] - row * .5 - .25) + T.STEP / 2
    stand[levels.kind == G.WATER] = G.RIVER - 1.5
    stand = settle(stand, t, area, levels.kind)
    levels.stand = stand = settle(stand, dict(pos=quads(ramps), kind=np.zeros(2 * len(ramps), int)), area, levels.kind)
    # Landmarks have replaced some houses since cafes.py looked for places.
    walls_at = {CF.ends_of(p_, q_): m for m, (p_, q_) in enumerate(zip(b["wall_a"], b["wall_b"]))}
    cafes = [{**c, "wall": walls_at[c["ends"]]} for c in n_["cafes"] if c["ends"] in walls_at]
    planted = n_["planted"][shapely.contains_xy(frame, n_["planted"][:, :2])]
    planted[:, 2] = PK.looked_up(stand, area, planted)
    things = ST.place(r, n_, levels, b, planted, cafes, names, log)
    rails = things["rails"]
    rails[:, :3], rails[:, 3:6] = to_game(rails[:, :3]), to_game(rails[:, 3:6])
    rail_chunk = chunk_of((rails[:, [0, 2]] + rails[:, [3, 5]]) / 2)
    rows = np.array([(m, *row) for m, kind in enumerate(ST.KINDS) for row in things[kind] if kind != "signal"], float).reshape(-1, 8)
    rows[:, 1:4] = to_game(rows[:, 1:4])
    thing_chunk = chunk_of(rows[:, [1, 3]])
    # Railings stop everything, from both sides.
    q = np.stack([rails[:, :3], rails[:, 3:6], rails[:, 3:6] + rails[:, 6:] * [0, 1, 0], rails[:, :3] + rails[:, 6:] * [0, 1, 0]], axis=1)
    solid = np.concatenate([solid, quads(q), quads(q)[:, ::-1], quads(to_game(r["tombs"]))[:, ::-1]])
    more = chunk_of(solid.mean(axis=1)[:, [0, 2]])
    b = {**b, "wall_street": np.where(np.asarray(b["wall_street"]) > 0, 1.0 + ST.depth_of_walks(b, levels, area), 0.0)}
    wa, wb = (to_game(np.column_stack([b[w], b[z]])) for w, z in (("wall_a", "wall_za"), ("wall_b", "wall_zb")))
    trees = np.column_stack([to_game(planted[:, :3]), planted[:, 3:]])
    here = dict(zip(("ground", "ground_kind", "banks"), AR.land(mine, G.Heights(area))))
    here["tone"] = tones(levels.kind, area, r["ballast"], here["ground"].mean(axis=1)[:, :2])
    light = light_version(b, here, r, levels, bridges)
    left, top = int(mine[0] - ORIGIN[0]) // CHUNK, int(ORIGIN[1] - mine[3]) // CHUNK
    afar = Afar(np.array([left * CHUNK, 0.0, top * CHUNK]))
    x_, y_ = mine[0] - area[0], area[3] - mine[3]               # the corner of the sheet's own part in its pictures (m)
    for v in range(SHEET[1] // CHUNK):
        for w_ in range(SHEET[0] // CHUNK):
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
    save("part", dict(ground=np.round((ground - 28) * 100).astype("<i2"), base=(base[a] - 28).astype("<f2"), kinds=levels.kind[::2, ::2][a], plan=plan(levels, landmark, area)[y_ // 2:, x_ // 2:][:SHEET[1] // 2, :SHEET[0] // 2],
        places=places, heights=heights, signals=own(things["signal"])[:, :6], guests=own(things["guests"])[:, :5], lamps={kind: own(things[kind]) for kind in ST.HEAD}), i, j)
    log("  %d flights of steps in the survey, %d more in the register" % flights)
    log("  %d triangles, from afar %d, %.1f MB" % (len(p), len(light[0]), written() / 1e6))


def assemble(log):
    """What the whole map has in common, once all sheets are there."""
    n = load("roads")
    whole = load("whole")
    parts = {(i, j): load("part", i, j) for j in range(DOWN) for i in range(ACROSS)}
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
    # ParisMap interpolates across the last row and column. Copy each sample from the
    # sheet that owns it, including the southeast corner where four sheets meet.
    for (i, j), q in parts.items():
        if i + 1 < ACROSS:
            q["ground"][:, -1] = parts[i + 1, j]["ground"][:, 0]
    for (i, j), q in parts.items():
        if j + 1 < DOWN:
            q["ground"][-1, :] = parts[i, j + 1]["ground"][0, :]
        lit = glow[j * SHEET[1]:(j + 1) * SHEET[1], i * SHEET[0]:(i + 1) * SHEET[0]].astype("<f2")
        write("sheet_%d_%d.bin" % (i, j), {"street": np.dstack([q["base"], lit]).tobytes(), "plan": q["plan"].tobytes()})
        # What one walks on, every meter: STONE, GRAVEL and GRASS of ParisMap.
        floor = np.where(q["kinds"] == G.PATH, 1, np.where(np.isin(q["kinds"], (G.LAWN, G.GARDEN)), 2, 0)).astype("u1")
        write("ground_%d_%d.bin" % (i, j), {"ground": q["ground"].tobytes(), "floor": floor.tobytes()})
    meshes = [m for _, k in to_build() for m in load("landmarks/" + k)["meshes"]]
    for q, (origin, mesh, reach) in enumerate(meshes):
        write("landmark_%d.bin" % q, {"origin": ("vector3", [origin]), "reach": ("float", reach), **mesh_table(mesh, 512)})
    left, top = int(AREA[0] - ORIGIN[0]), int(ORIGIN[1] - AREA[3])
    keys = [(left // CHUNK + i, top // CHUNK + j) for j in range((AREA[3] - AREA[1]) // CHUNK) for i in range((AREA[2] - AREA[0]) // CHUNK)]
    street_at, streets = ST.streets(whole["streets"], AREA)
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
    SO.make(G.the_water(), n, AREA, OUT, to_game, write, log)
    written()
    log("%d chunks, %d landmarks, %d signals, %d lamps; the files of the whole map: %.1f MB, everything: %.1f MB"
        % (len(keys), len(meshes), len(signals), len(lamps), size / 1e6, sum(os.path.getsize(q) for q in glob.glob(os.path.join(OUT, "*.*"))) / 1e6))


def seams(log):
    """Compares neighbouring sheets along their common edge: what the ground is, and how high. Every bake ends with it: it should have
    nothing to say but houses, whose ground does not show."""
    for j in range(DOWN):
        for i in range(ACROSS):
            a, (x0, y0, x1, y1) = load("levels", i, j), core(i, j)
            for other, x, y in (((i + 1, j), np.full(SHEET[1] * 2, x1), np.arange(y0, y1, .5) + .25), ((i, j + 1), np.arange(x0, x1, .5) + .25, np.full(SHEET[0] * 2, y0))):
                if other[0] == ACROSS or other[1] == DOWN:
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


def side_by_side(jobs, log, count=AT_ONCE):
    """[(title, function, arguments...)], some at a time, each in a new process: that gives its memory back."""
    os.environ["BAKE_CORES"] = str(max(8 // count, 1))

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
    every = [(i, j) for j in range(DOWN) for i in range(ACROSS)]
    sheets = [tuple(int(v) for v in w.split("_")) for w in words] or every
    again = lambda name: ORDER.index(step) <= ORDER.index(name)
    if again("ground") and not words or not os.path.exists(path_of("whole")):
        save("whole", G.prepare(AREA, log))
    if step == "around":
        export_around(save("around", AR.build(AREA, log)), log)
        if sys.argv[1:]:
            return
        written()
    if again("ground"):
        side_by_side([("%d_%d" % s, survey_ground, *s) for s in sheets], log)
        sheets = sorted({*sheets, *agree(sheets, log)}, key=lambda s: s[::-1])
    if again("buildings"):
        side_by_side([("%d_%d" % s, survey_sheet, *s, step) for s in sheets], log)
    if again("roads"):
        before = places_of(load("roads"))[0] if os.path.exists(path_of("roads")) else None
        network(log)
        # Every sheet knows the points of lanes, junctions and parked cars by their numbers, which are the same for the whole map.
        if len(sheets) < len(every) and (before is None or not np.array_equal(before, places_of(load("roads"))[0])):
            log("  the points of the streets have new numbers: all sheets are written again")
            sheets = every
    if again("landmarks"):
        side_by_side([(k, make_landmarks, k) for _, k in to_build()], log)
    side_by_side([("%d_%d" % s, export_sheet, *s) for s in sheets], log)
    assemble(log)
    seams(log)


if __name__ == "__main__":
    main()
