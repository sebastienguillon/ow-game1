"""Who lives where in the zoo of Vincennes, and where they can walk or swim there (assets/paris/zoo.bin, read by scripts/paris/zoo_animals.gd).

    python tools/paris/zoo_animals.py            2 s; every bake ends with it, and it only needs the tables in zoo.py

The kinds are those the zoo was known for in 1984 (docs/CREDITS.md). Which of them lived in which enclosure is a guess: no source says so. The seals have a pool, the bears and the big cats
live below rocks with dens, the giraffes beside the tall stable, the elephants in the yard with the stepped pool, and the hoofed animals on the large lawns.
"""
import time

import numpy as np
import shapely
from shapely.geometry import LineString, Point

import zoo
import zoo_rocks as ZR
from zoo import HOUSES, ORIGIN, POOL, ROCKS, YARDS

CELL = .5                       # of the grids (m)
STEP = .35                      # floors whose heights differ by less are one ground
LOW = 28.0                      # the game's height 0 above the sea, as in bake.py
WADE = .27                      # how deep a flamingo stands in the water

# Enclosure, what they move on ("land", "water" or "both": waders), {kind: how many}.
HERE = (
    ("west", "land", {"rhino": 2}), ("south_of_lake", "land", {"zebra": 6}), ("small_south", "land", {"okapi": 2}), ("lawn", "land", {"oryx": 7, "zebra": 3}),
    ("north_west", "land", {"bear": 2}), ("north", "land", {"bear": 3}), ("lake", "both", {"flamingo": 18}), ("pond", "both", {"flamingo": 8}),
    ("ice", "land", {"polar": 2}), ("chain_middle", "water", {"sealion": 4}), ("chain_middle", "land", {"sealion": 3}), ("chain_east", "land", {"penguin": 9}),
    ("horseshoe", "land", {"baboon": 14}), ("crescent", "land", {"panda": 1}), ("middle_west", "land", {"okapi": 2}), ("stables_west", "land", {"giraffe": 2}), ("large", "land", {"elephant": 2}),
    ("sand_north", "land", {"lion": 1, "lioness": 2}), ("plain", "land", {"giraffe": 5}), ("meadow", "land", {"oryx": 8, "zebra": 4}), ("south_east", "land", {"lion": 2, "lioness": 5}))


def solid():
    """What stands in the way: rocks, houses, and the trunks of trees."""
    trunks = [Point(x, y).buffer(.25 + .012 * h, quad_segs=2) for x, y, h in zoo.TREES]
    return shapely.union_all([*(r.outline for r in ROCKS.values()), *(h.outline for h in HOUSES.values()), *(g for g, *_ in zoo.pavilions()), *trunks], grid_size=.01)


def grounds(name, on):
    """The pieces of an enclosure they can be on, and a function that gives the height of points there."""
    parts = [(f, z, finish == POOL) for f, z, finish, what in ZR.floors_of(name) if what == "floor" or what == "moat" and finish == POOL and on != "land"]
    if on != "both":
        parts = [q for q in parts if q[2] == (on == "water")]
    # Floors with a high step between them are apart: the largest group counts.
    low = [float(z(np.array(f.representative_point().coords))[0]) for f, z, _ in parts]
    group = list(range(len(parts)))
    for a in range(len(parts)):
        for b in range(a):
            if group[a] != group[b] and (on == "both" or abs(low[a] - low[b]) < STEP) and parts[a][0].intersection(parts[b][0]).length > .5:
                group = [group[b] if g == group[a] else g for g in group]
    best = max(set(group), key=lambda g: sum(f.area for (f, *_), k in zip(parts, group) if k == g))
    parts = [q for q, g in zip(parts, group) if g == best]
    area = shapely.union_all([f for f, *_ in parts], grid_size=.01).difference(solid())
    for line in YARDS[name].fences:
        area = area.difference(LineString(line).buffer(.12))

    def high(q):
        near = np.argmin([shapely.distance(f, shapely.points(q)) for f, *_ in parts], axis=0)
        out = np.empty(len(q))
        for k, (_, z, wet) in enumerate(parts):
            if (near == k).any():
                out[near == k] = z(q[near == k]) - (WADE if wet and on == "both" else 0)
        return out
    return area, high


def make(write, log=print):
    out, count = {}, {}
    for k, (name, on, kinds) in enumerate(HERE):
        area, high = grounds(name, on)
        x0, y0, x1, y1 = area.bounds
        x0, y1 = np.floor(x0) - 1, np.ceil(y1) + 1
        wide, long = int((x1 - x0) / CELL) + 3, int((y1 - y0) / CELL) + 3
        x, y = np.meshgrid(x0 + np.arange(wide) * CELL, y1 - np.arange(long) * CELL)       # the corners of the cells: the game reads between them
        q = np.column_stack([x.ravel(), y.ravel()])
        shapely.prepare(area)
        room = np.where(shapely.contains_xy(area, *q.T), shapely.distance(area.boundary, shapely.points(q)), 0)
        z = high(q) - LOW
        base = float(np.floor(z.min()))
        out.update({"at%d" % k: ("float", [ORIGIN[0] - 652000 + x0, base, 6861800 - ORIGIN[1] - y1]), "size%d" % k: ("int", [wide, long]),
            "room%d" % k: np.minimum(np.floor(room * 10), 255).astype("u1").tobytes(), "high%d" % k: np.round((z - base) * 100).astype("<u2").tobytes()})
        for kind, n in kinds.items():
            count[kind] = count.get(kind, 0) + n
    write("zoo.bin", {"cell": ("float", [CELL]), "yards": " ".join(name for name, *_ in HERE), "on": " ".join(on for _, on, _ in HERE), "kinds": " ".join(",".join("%s:%d" % i for i in kinds.items()) for *_, kinds in HERE), **out})
    log("  the zoo: %d animals of %d kinds in %d enclosures" % (sum(count.values()), len(count), len({name for name, *_ in HERE})))


if __name__ == "__main__":
    import bake
    start = time.time()
    make(bake.write)
    print("  %.0f KB, %.1f s" % (bake.written() / 1e3, time.time() - start))
