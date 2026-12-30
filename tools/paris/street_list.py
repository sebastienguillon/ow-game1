"""Every street of the map with the place the GPS leads to: assets/paris/streets.bin, for ParisPlaces.

    python street_list.py         a few seconds; every bake ends with it

It reads the finished map (map.bin and roads.bin) and the borders of the towns (towns.json, by districts.py). A name belongs to one street in each
town: Paris has a single Avenue Victor Hugo, but there are six more in the suburbs. So each street says where it is, "16e" or "Clichy".

The place is the one nearest to the middle of the street: on a lane, or where nobody drives, on the ground.
"""
import json
import os
import time

import numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from packed import read

HERE = os.path.dirname(os.path.abspath(__file__))
CHUNK = 200           # m
RING = 2              # lane_fast of the ring road, which lies above or below the streets beside it. ParisPlaces knows it without this list.
STEP = 5.0            # between two points of a lane (m)
SLIVER = 0.34         # A piece of a street beyond the border of its town, if it is less than this part of the rest, belongs to it...
BORDER = 80.0         # ...and touches it (m). So does a larger one, if its town has a street of that name elsewhere...
ELSEWHERE = 300.0     # ...this far away.
SHARE = 0.12          # An arrondissement is named if it has this part of the street...
MANY = 3              # ...but not if there are more than this.
LEAST = 100          # Smaller scraps (m²) are streets of the ground beyond the map.
DRIVEN = 0.25         # A street has lanes of its own if they are this long, compared with its length. Else they only cross it.
WHOLE = {"All": "Allée", "Pl": "Place", "Sq": "Square"}       # what the register shortens now and then


def tidy(name):
    kind, _, rest = name.partition(" ")
    kind = WHOLE.get(kind, kind)
    return kind[0].upper() + kind[1:] + (" " + rest if rest else "")


def districts():
    """The outlines of the arrondissements, from the game's own table."""
    with open(os.path.join(HERE, "..", "..", "scripts", "paris", "paris_districts.gd"), encoding="utf-8") as f:
        table = f.read().split("static var POLYS := {")[1].split("\n}")[0]
    rows = [line.split(": PackedFloat32Array([") for line in table.strip().splitlines()]
    return {int(n): np.array(p.split("]")[0].split(","), float).reshape(-1, 2) for n, p in rows}


def drawn(outlines, m, cell):
    """In which outline each cell lies: its place in the list, from 1."""
    picture = Image.new("L", (m["width"] // cell, m["depth"] // cell))
    pen = ImageDraw.Draw(picture)
    for i, p in enumerate(outlines):
        pen.polygon([tuple(q) for q in (np.array(p) - [m["x"], m["z"]]) / cell - .5], fill=i + 1)
    return np.asarray(picture).ravel()


def pieces(street, town, wide):
    """Numbers what hangs together of the same street in the same town, in streets that several towns have. 0: all others."""
    key = street.astype(np.int64) * 256 + town
    key[(street == 0) | (town == 0)] = 0
    pairs = np.unique(key[key > 0]) // 256
    several = np.zeros(street.max() + 1, bool)
    several[pairs[1:][pairs[1:] == pairs[:-1]]] = True
    asked = np.flatnonzero(several[street] & (key > 0))
    place = np.zeros(len(key), np.int32)
    place[asked] = np.arange(1, len(asked) + 1)
    a, b = [], []
    for step in (1, wide):
        first = asked[asked + step < len(key)]
        first = first[key[first] == key[first + step]]
        a.append(place[first] - 1), b.append(place[first + step] - 1)
    a, b = np.concatenate(a), np.concatenate(b)
    out = np.zeros(len(key), np.int32)
    out[asked] = connected_components(coo_matrix((np.ones(len(a), np.int8), (a, b)), shape=(len(asked), len(asked))), directed=False)[1] + 1
    return out


def along(lane_at, points, wanted):
    """Points every STEP metres along the wanted lanes (x, z)."""
    p = points.reshape(-1, 3)[:, [0, 2]]
    good = np.repeat(wanted, np.diff(lane_at))
    good[lane_at[1:] - 1] = False                                # the last point of each lane has none after it
    first = np.flatnonzero(good)
    a, b = p[first], p[first + 1]
    n = np.maximum(np.ceil(np.linalg.norm(b - a, axis=1) / STEP).astype(int), 1)
    which = np.repeat(np.arange(len(a)), n)
    t = (np.arange(len(which)) - np.repeat(np.cumsum(n) - n, n) + .5) / n[which]
    return a[which] + (b - a)[which] * t[:, None]


def make(out, write, log=print):
    m, roads = read(os.path.join(out, "map.bin")), read(os.path.join(out, "roads.bin"))
    names = m["streets"].decode().split("\n")
    street = np.frombuffer(m["street_at"], "<u2")
    across = m["width"] * m["depth"] / len(street)
    cell = round(across ** .5)
    wide = m["width"] // cell
    with open(os.path.join(HERE, "towns.json"), encoding="utf-8") as f:
        borders = json.load(f)
    towns = sorted(borders)
    paris = towns.index("Paris") + 1
    town = drawn([borders[t] for t in towns], m, cell)
    # The map is no rectangle: some chunks of it are missing.
    held = np.zeros((m["depth"] // CHUNK, m["width"] // CHUNK), bool)
    i, j = (m["chunks"].reshape(-1, 2) - [m["x"] // CHUNK, m["z"] // CHUNK]).T
    held[j, i] = True
    town = town * np.kron(held, np.ones((CHUNK // cell, CHUNK // cell), bool)).ravel()
    piece = pieces(street, town, wide)
    number = districts()
    district = drawn([number[k] for k in sorted(number)], m, cell)

    def at(p):
        return ((p[:, 1] - m["z"]) // cell).astype(int) * wide + ((p[:, 0] - m["x"]) // cell).astype(int)

    # Both the ground and the lanes, sorted by street.
    cells = np.flatnonzero((street > 0) & (town > 0))
    cells = cells[np.argsort(street[cells], kind="stable")]
    ground = np.column_stack([m["x"] + (cells % wide + .5) * cell, m["z"] + (cells // wide + .5) * cell])
    lanes = along(roads["lane_at"], roads["lane_points"], np.frombuffer(roads["lane_fast"], np.uint8) != RING)
    inside = ((lanes > [m["x"], m["z"]]) & (lanes < [m["x"] + m["width"], m["z"] + m["depth"]])).all(axis=1)
    lanes = lanes[inside]
    lanes = lanes[town[at(lanes)] > 0]
    lanes = lanes[np.argsort(street[at(lanes)], kind="stable")]
    on = at(lanes)
    count = np.arange(1, len(names) + 2)
    from_cell, from_lane = np.searchsorted(street[cells], count), np.searchsorted(street[on], count)

    rows = []
    for i, name in enumerate(names):
        c = slice(from_cell[i], from_cell[i + 1])
        g, where, part, of = ground[c], town[cells[c]].copy(), district[cells[c]], piece[cells[c]]
        l, there, by = lanes[from_lane[i]:from_lane[i + 1]], town[on[from_lane[i]:from_lane[i + 1]]].copy(), piece[on[from_lane[i]:from_lane[i + 1]]]
        if of.any():
            found, size = np.unique(of, return_counts=True)
            order = np.argsort(-size)
            tree = {k: cKDTree(g[of == k]) for k in found}
            home = {k: where[of == k][0] for k in found}
            for n, k in enumerate(found[order]):
                gap = {q: tree[q].query(tree[k].data[::2], distance_upper_bound=ELSEWHERE + 1)[0].min() for q in found if q != k}
                own = [gap[q] for q in found[order][:n] if home[q] == home[k]]
                strange = bool(own) and min(own) > ELSEWHERE
                for larger, big in zip(found[order], size[order]):
                    if larger != k and home[larger] != home[k] and gap[larger] < BORDER and tree[k].n < (1 if strange else SLIVER) * big:
                        home[k] = home[larger]
                        where[of == k], there[by == k] = home[k], home[k]
                        break
        for t in np.unique(where):
            mine, driven = g[where == t], l[there == t]
            if len(mine) * cell * cell < LEAST:
                continue
            middle = mine.mean(axis=0)
            length = np.linalg.norm(np.ptp(mine, axis=0))
            on_lane = len(driven) * STEP > DRIVEN * length
            here = np.round(driven if on_lane else mine, 1)
            here = here[street[at(here)] == i + 1]         # not over the edge of a cell
            label = towns[t - 1]
            if t == paris:
                n, much = np.unique(part[(where == t) & (part > 0)], return_counts=True)
                n = n[much >= SHARE * much.sum()]
                label = ", ".join("1er" if k == 1 else "%de" % k for k in n) if 0 < len(n) <= MANY else "Paris"
            rows.append((tidy(name), label, *here[np.argmin(((here - middle) ** 2).sum(axis=1))], len(mine) * cell * cell, on_lane))
    write("streets.bin", {"names": "\n".join(r[0] for r in rows).encode(), "towns": "\n".join(r[1] for r in rows).encode(),
        "at": ("vector2", [r[2:4] for r in rows]), "size": ("int", [r[4] for r in rows])})
    log("  streets: %d of %d names, %d of them in Paris, %d without a lane" % (len(rows), len(names), sum(r[1] == "Paris" or r[1][0].isdigit() for r in rows), sum(not r[5] for r in rows)))
    return rows


if __name__ == "__main__":
    import bake
    t0 = time.time()
    make(bake.OUT, bake.write)
    print("  %.2f MB, %.1f s" % (bake.written() / 1e6, time.time() - t0))
