"""Turns the downloaded map data into the game's Paris (assets/paris/).

    python tools/paris/fetch.py          downloads the data (once, about 550 MB)
    python tools/paris/bake.py           all steps, about 3 minutes
    python tools/paris/bake.py export    only the last one, from the results of an earlier run

Steps: ground.py (what each piece of ground is), terrain.py (its heights and triangles), buildings.py (roofs
and facades), and here: everything is cut into chunks of 200 m, as scripts/paris/paris_map.gd reads them.

The game's origin is Lambert 93 (652000, 6861800), 28 m above the sea: x to the east, z to the south.
"""
import os
import pickle
import struct
import sys
import time
import zlib

import numpy as np
import shapely

import buildings as BU
import crossings as X
import ground as G
import roads as R
import terrain as T

AREA = (651400, 6861000, 652600, 6862200)
ORIGIN = np.array([652000.0, 6861800.0, 28.0])
CHUNK = 200
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "paris")

# The surfaces of ParisLook, in the same order.
LIMESTONE, PLASTER, ZINC, SLATE, COBBLES, GRANITE, ASPHALT, CONCRETE, GRASS, GRAVEL, BRICK, PAVING = range(12)
# Styles of paris.gdshader.
SURFACE, STREET = 0, 1
MARKING = 9
GROUND = {      # kind: surface, tint, style
    G.STREET: (ASPHALT, (.20, .20, .21), STREET), G.BRIDGE: (ASPHALT, (.20, .20, .21), STREET),
    G.SIDEWALK: (ASPHALT, (.35, .345, .33), SURFACE), G.BRIDGE_WALK: (ASPHALT, (.37, .365, .35), SURFACE),
    G.COURT: (COBBLES, (.95, .95, .95), SURFACE), G.GARDEN: (GRASS, (1.0, 1.0, 1.0), SURFACE),
    G.QUAY: (COBBLES, (1.25, 1.22, 1.15), SURFACE), G.WALL: (LIMESTONE, (.58, .57, .55), SURFACE),
    G.CURB: (GRANITE, (.75, .75, .75), SURFACE), G.GUTTER: (COBBLES, (.85, .85, .87), SURFACE),
    G.LANE: (COBBLES, (.95, .93, .90), SURFACE)}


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


def write(name, value):
    data = variant(value)
    with open(os.path.join(OUT, name), "wb") as f:
        f.write(struct.pack("<I", len(data)) + zlib.compress(data, 9))
    return os.path.getsize(os.path.join(OUT, name))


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

    def join(self):
        return [np.concatenate(a) for a in (self.p, self.n, self.c, self.u, self.k)]


def chunk_of(xz):
    return np.floor(xz / CHUNK).astype(int)


def quads(q):
    """Quads as triangles, in the same turning direction."""
    return np.stack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]], axis=1).reshape(-1, 3, 3)


def ground_triangles(t, out):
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
    for kind, (layer, tint, style) in GROUND.items():
        s = t["kind"] == kind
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
    """The exact height of the road between the corners of its triangles."""

    def __init__(self, t):
        self.p = t["pos"][np.isin(t["kind"], (G.STREET, G.BRIDGE, G.GUTTER, G.LANE))]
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


def white_lines(n, tarmac, out):
    q = n["lines"]
    z = tarmac.at(q.reshape(-1, 2), None).reshape(-1, 4)
    ok = ~np.isnan(z).any(axis=1)
    p = to_game(np.dstack([q[ok], z[ok] + 0.012]))
    k = chunk_of(p.mean(axis=1)[:, [0, 2]])
    out.add(quads(p), np.tile([0.0, 1.0, 0.0], (len(p) * 2, 3, 1)), (1.0, 1.0, 1.0, 0.0), (ASPHALT, MARKING), np.repeat(k, 2, axis=0))


def write_roads(n, tarmac, levels):
    """The network of roads.py for ParisRoads."""
    rough = lambda x, y: levels.at(np.zeros(len(x), int), x, y)
    lift = lambda q: np.round(to_game(np.column_stack([q, tarmac.at(q, rough)])), 2)
    starts = lambda items: ("int", np.concatenate([[0], np.cumsum([len(i) for i in items])]))
    lanes, turns, arms = n["lanes"], n["turns"], n["arms"]
    return write("roads.bin", {
        "lane_at": starts([l["points"] for l in lanes]), "lane_points": ("vector3", lift(np.concatenate([l["points"] for l in lanes]))),
        "lane_from": ("int", [l["start"] for l in lanes]), "lane_to": ("int", [l["end"] for l in lanes]), "lane_speed": ("float", [l["speed"] for l in lanes]),
        "turn_at": starts([t["points"] for t in turns]), "turn_points": ("vector3", lift(np.concatenate([t["points"] for t in turns]))),
        "turn_from": ("int", [t["start"] for t in turns]), "turn_to": ("int", [t["end"] for t in turns]), "turn_kind": ("int", [t["kind"] for t in turns]),
        "against_at": starts([t["against"] for t in turns]), "against": ("int", [a for t in turns for a in t["against"]]),
        "node": ("vector3", lift(np.array([v["center"] for v in n["nodes"]]))), "node_lights": ("int", [int(v["lights"]) for v in n["nodes"]]),
        "arm_node": ("int", [a["node"] for a in arms]), "arm_phase": ("int", [a["phase"] for a in arms]),
        "arm_a": ("vector3", lift(np.array([a["a"] for a in arms]))), "arm_b": ("vector3", lift(np.array([a["b"] for a in arms]))),
        "walk": ("vector2", np.round(np.column_stack([n["paths"][:, 0] - ORIGIN[0], ORIGIN[1] - n["paths"][:, 1]]), 2)), "links": ("int", n["links"]),
        "spaces": ("vector3", lift(n["spaces"][:, :2])), "space_ways": ("vector2", np.round(n["spaces"][:, 2:] * [1, -1], 3))})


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


# --- What CityLight needs: heights above the city's ground, and colours -----------------------------

def pictures(r, b, levels):
    """One picture of the whole area, 1 m per pixel: height above the street, and the square root of the colour."""
    area = r["area"]
    size = area[2] - area[0]
    base = T.base_map(levels, area)
    y1 = area[3]
    kinds = levels.kind[::2, ::2]
    height = np.zeros((size, size))
    color = np.zeros((size, size, 3))
    color[:] = (.085, .085, .088)
    for kind, tone in ((G.SIDEWALK, .16), (G.COURT, .13), (G.LANE, .14), (G.QUAY, .16), (G.WALL, .4), (G.BRIDGE_WALK, .16)):
        color[kinds == kind] = tone
    color[kinds == G.GARDEN] = (.055, .07, .028)
    color[kinds == G.WATER] = (.03, .045, .04)
    P = np.array([h["poly"] for h in b["buildings"]], dtype=object)
    label = G.paint(P, np.argsort(-shapely.area(P)), area)[::2, ::2]
    top = np.array([h["eave"] + h["rise"] * 0.55 for h in b["buildings"]])
    tint = np.array([wall_tint(h) for h in b["buildings"]]) * .42
    on = label >= 0
    height[on] = top[label[on]] - base[on]
    color[on] = tint[label[on]]
    out = np.dstack([np.clip(np.round(height), 0, 255), np.sqrt(np.clip(color, 0, 1)) * 255 + .5]).astype(np.uint8)
    return out, base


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

def export(r, t, b, n, log):
    os.makedirs(OUT, exist_ok=True)
    area, levels, B = r["area"], t["levels"], b["buildings"]
    home_at = to_game(np.array([[*h["poly"].representative_point().coords[0], 28.0] for h in B]))[:, [0, 2]]
    home_chunk = chunk_of(home_at)
    out = Triangles()
    ground_triangles(t, out)
    log("%d triangles of bridges" % X.build(r, levels, sys.modules[__name__], out))
    n_ground = sum(len(a) for a in out.p)
    roof_triangles(b, home_chunk, out)
    pots, pot_chunk = chimney_triangles(b, home_chunk, out)
    tarmac = Tarmac(t)
    white_lines(n, tarmac, out)
    roads_size = write_roads(n, tarmac, levels)
    p, n, c, u, k = out.join()
    is_ground = np.arange(len(p)) < n_ground
    log("%d triangles" % len(p))
    # Physics only feels the side from which a triangle turns clockwise.
    solid = p.copy()
    turn = np.einsum("ij,ij->i", np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), n[:, 0]) > 0
    solid[turn] = solid[turn][:, ::-1]
    picture, base = pictures(r, b, levels)

    wa, wb = (to_game(np.column_stack([b[w], b[z]])) for w, z in (("wall_a", "wall_za"), ("wall_b", "wall_zb")))
    x0, z0 = (area[0] - ORIGIN[0]), -(area[3] - ORIGIN[1])
    trees = np.array([q[0] for q, _ in r["survey"].get("Arbre", [])])
    trees = trees[(trees[:, 0] > area[0]) & (trees[:, 0] < area[2]) & (trees[:, 1] > area[1]) & (trees[:, 1] < area[3])]
    kind = levels.kind[((area[3] - trees[:, 1]) * 2).astype(int), ((trees[:, 0] - area[0]) * 2).astype(int)]
    trees, kind = trees[~np.isin(kind, (G.HOUSE, G.WATER, G.STREET, G.BRIDGE))], kind[~np.isin(kind, (G.HOUSE, G.WATER, G.STREET, G.BRIDGE))]
    tz = levels.at(np.where(kind == G.QUAY, T.LOW, T.UPPER), trees[:, 0], trees[:, 1]) + T.STEP / 2
    trees = to_game(np.column_stack([trees, tz]))
    keys, total = [], roads_size
    n_x = (area[2] - area[0]) // CHUNK
    for j in range(n_x):
        for i in range(n_x):
            key = np.array([i + int(x0 // CHUNK), j + int(z0 // CHUNK)])
            corner = np.array([key[0] * CHUNK, 0.0, key[1] * CHUNK])
            s = (k == key).all(axis=1)
            v, nn, cc, uu, index = shared(p[s] - corner, n[s], c[s], u[s])
            hit = solid[s & is_ground] - corner
            homes = np.flatnonzero((home_chunk == key).all(axis=1))
            local = {h: m for m, h in enumerate(homes)}
            w = np.flatnonzero(np.isin(b["wall_of"], homes))
            walls = np.column_stack([wa[w] - corner, wb[w] - corner, b["wall_street"][w], [local[h] for h in b["wall_of"][w]]]) if len(w) else np.zeros((0, 8))
            table = np.array([[B[h]["base"] - 28, B[h]["eave"] - 28, B[h]["first"], B[h]["floors"], B[h]["each"], B[h]["style"], B[h]["seed"], B[h]["roof"], *wall_tint(B[h]), B[h]["rise"]] for h in homes]).reshape(-1, 12)
            s = (np.floor(trees[:, [0, 2]] / CHUNK) == key).all(axis=1)
            total += write("chunk_%d_%d.bin" % tuple(key), {
                "v": ("vector3", np.round(v, 3)), "n": ("vector3", nn), "c": ("color", cc), "u": ("vector2", uu), "i": ("int", index),
                "hit": ("vector3", np.round(hit, 3)), "walls": ("float", np.round(walls, 3)), "homes": ("float", np.round(table, 3)),
                "pots": ("vector3", np.round(pots[(pot_chunk == key).all(axis=1)] - corner, 2)),
                "trees": ("vector3", np.round(trees[s] - corner, 2)),
                "picture": picture[j * CHUNK:(j + 1) * CHUNK, i * CHUNK:(i + 1) * CHUNK].tobytes()})
            keys += key.tolist()
    # The height to stand on, every 50 cm, in cm.
    lift = np.array([T.RAISED.get(q, T.STEP / 2) for q in range(12)] + [0.0, 0.0])[levels.kind]
    level = np.append(T.level_of(np.arange(12)), [0, 0])[levels.kind]
    stand = np.choose(level, levels.maps) + lift
    stand[levels.kind == G.WATER] = G.RIVER - 1.5
    total += write("map.bin", {"chunks": ("int", keys), "x": int(x0), "z": int(z0), "size": int(area[2] - area[0]), "water": ("float", [G.RIVER - 28.0]),
        "ground": np.round((stand - 28) * 100).astype("<i2").tobytes(), "base": ("float", np.round(base - 28, 2))})
    log("%d chunks, %.1f MB" % (len(keys) // 2, total / 1e6))


def main():
    t0 = time.time()
    log = lambda *a: print("%6.1f s" % (time.time() - t0), *a, flush=True)
    cached = lambda name: os.path.join(G.sources.RAW, name + ".pickle")
    load = lambda name: pickle.load(open(cached(name), "rb"))
    step = sys.argv[1] if len(sys.argv) > 1 else "all"

    def save(name, value):
        with open(cached(name), "wb") as f:
            pickle.dump(value, f)
    if step == "all":
        r = G.build(AREA, log)
        r["survey"] = {k: v for k, v in r["survey"].items() if k != "curb tree"}
        save("ground", {**r, "h": None})
    else:
        r = load("ground")
        r["h"] = G.Heights(AREA) if step != "export" else None
    if step in ("all", "terrain"):
        t = T.build(r, log)
        save("terrain", t)
    else:
        t = load("terrain")
    if step in ("all", "terrain", "buildings"):
        b = BU.build(r, t["levels"], log)
        save("buildings", b)
    else:
        b = load("buildings")
    if step in ("all", "roads"):
        n = R.build(r, t["levels"], log)
        save("roads", n)
    else:
        n = load("roads")
    export(r, t, b, n, log)


if __name__ == "__main__":
    main()
