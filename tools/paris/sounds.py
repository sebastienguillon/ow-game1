"""Where the sounds of the city come from (assets/paris/sounds.bin): bell towers, trees, cafes, fountains, the river's edge,
and whether one walks on stone, gravel or grass.

  tools/paris/.venv/Scripts/python.exe -X utf8 tools/paris/sounds.py

bake.py does this at the end of every bake. Run on its own it takes a few seconds and reads what the last bake left.
The game plays the sounds in scripts/audio/city_sounds.gd; the bells are made by tools/audio/city.py.
"""
import os
import pickle
import struct
import zlib

import numpy as np
import shapely
from scipy.spatial import cKDTree
from shapely.geometry import box

import churches
import churches_west
import ground as G
import notre_dame
import palaces
import street_things as ST

# Tower, where its bells hang (in the coordinates of the script that builds it: along, across, up) and the note they strike (Hz).
BELLS = (("notre_dame", 10.1, -13.55, 50.0, 185.0), ("sulpice", 63.4, -21.4, 45.0, 208.0), ("city_hall", -15.5, -19.3, 40.0, 220.0), ("eustache", 48.0, -14.9, 44.0, 233.0),
    ("germain", 47.2, -.9, 31.0, 262.0), ("bell_tower", 0.0, 0.0, 22.0, 277.0), ("nicolas", 25.0, -14.6, 22.0, 311.0), ("severin", 21.6, -9.0, 25.0, 392.0), ("sorbonne", 0.0, 0.0, 34.0, 415.0))
SHORE = 14.0          # between two places on the river's edge (m)


def place_of(name, u, v, high):
    """The same turn and shift as in the build() of each script. Lambert 93, m above the sea."""
    if name == "notre_dame":
        a = notre_dame.AXIS
        return np.array([*(notre_dame.ORIGIN + u * a + v * np.array([-a[1], a[0]])), notre_dame.GROUND + high])
    for module in (churches, churches_west, palaces):
        if name in module.PLACES:
            x, y, angle, ground = module.PLACES[name][:4]
            if module is churches:
                x, y = 652000.0 + x, 6861800.0 - y
            c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
            return np.array([x + u * c - v * s, y + u * s + v * c, ground + high])
    raise KeyError(name)


def read(path):
    """The opposite of bake.write()."""
    with open(path, "rb") as f:
        b = zlib.decompress(f.read()[4:])
    at = 0

    def take(form):
        nonlocal at
        at += struct.calcsize(form)
        return struct.unpack_from(form, b, at - struct.calcsize(form))

    def value():
        nonlocal at
        kind, n = take("<Ii")
        if kind == 2:
            return n
        if kind == 27:
            return {value(): value() for _ in range(n)}
        size, dtype = {4: (n, None), 29: (n, None), 30: (n * 4, "<i4"), 32: (n * 4, "<f4"), 35: (n * 8, "<f4"), 36: (n * 12, "<f4"), 37: (n * 16, "<f4")}[kind]
        raw = b[at:at + size]
        at += size + -size % 4
        return raw.decode() if kind == 4 else raw if dtype is None else np.frombuffer(raw, dtype)
    return value()


def make(r, n, kind, area, out, to_game, write, log=print):
    """r, n: what the steps "ground" and "roads" of bake.py found; kind: what the ground is made of, every 50 cm. Reads the files of
    the finished map in the folder `out`."""
    bells = np.array([[*to_game(place_of(*b[:4])), b[4]] for b in BELLS])
    t = n["planted"]                    # place, height of the ground, height, half width, kind
    trees = np.column_stack([to_game(np.column_stack([t[:, :2], t[:, 2] + .7 * t[:, 3]])), t[:, 4]])
    here = box(*area)
    trees = trees[shapely.contains_xy(here, t[:, 0], t[:, 1])]

    guests = read(os.path.join(out, "map.bin"))["guests"].reshape(-1, 5)
    middle = to_game(np.array([[*(c["p"] + c["along"] * c["wide"] / 2 + c["out"] * c["deep"] / 2), 28.0] for c in n["cafes"]]))
    whose = cKDTree(middle[:, [0, 2]]).query(guests[:, [0, 2]])[1]
    cafes = np.array([[*guests[whose == i, :3].mean(axis=0), (whose == i).sum()] for i in range(len(middle)) if (whose == i).any()])

    edge = shapely.intersection(shapely.boundary(r["water"]), here.buffer(-2))
    shore = np.array([[*line.interpolate(d).coords[0], G.RIVER] for line in shapely.get_parts(shapely.line_merge(edge)) for d in np.arange(SHORE / 2, line.length, SHORE)])
    shore = to_game(shore)

    c = np.array([*G.FOUNTAIN.centroid.coords[0], 35.3 + 3.0])
    fountains = [[*to_game(c), 1.0]]    # the last number: 1 for a big one, 0 for a drinking fountain
    for name in sorted(os.listdir(out)):
        if name.startswith("chunk_"):
            corner = np.array([int(k) * 200.0 for k in name[6:-4].split("_")])
            things = read(os.path.join(out, name))["things"].reshape(-1, 8)
            for q in things[things[:, 0] == ST.KINDS.index("wallace")]:
                fountains.append([q[1] + corner[0], q[2] + 1.2, q[3] + corner[1], 0.0])
    # What one walks on, every meter: 0 stone or asphalt, 1 gravel, 2 grass.
    floor = np.where(kind == G.PATH, 1, np.where(np.isin(kind, (G.LAWN, G.GARDEN)), 2, 0)).astype("u1")[::2, ::2]
    write("sounds.bin", {"floor": floor.tobytes(), "bells": ("float", np.round(bells, 2)), "trees": ("float", np.round(trees, 1)), "cafes": ("float", np.round(cafes, 2)),
        "shore": ("float", np.round(shore, 1)), "fountains": ("float", np.round(fountains, 2))})
    log("  sounds: %d bell towers, %d trees, %d cafes, %d places at the river, %d fountains" % (len(bells), len(trees), len(cafes), len(shore), len(fountains)))


if __name__ == "__main__":
    import bake
    load = lambda name: pickle.load(open(os.path.join(G.sources.RAW, name + ".pickle"), "rb"))
    make(load("ground"), load("roads"), load("terrain")["levels"].kind, bake.AREA, bake.OUT, bake.to_game, bake.write)
    print("%.1f KB" % (bake.written() / 1e3))
