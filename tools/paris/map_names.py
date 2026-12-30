"""Where the names of the streets stand on the big map: assets/paris/labels.bin, for MapNames.

    python map_names.py         half a minute; every bake ends with it

It reads the finished map: the names in map.bin, what is street in the pictures of the sheets, and the lanes of the ring road. A name is a straight
line of letters, so it needs a stretch of its street that is as good as straight. How long that is and how straight depends on how far one has zoomed out:
from far away a few metres beside the street don't show, but the letters cover half a kilometre of it. So a street gets several places, from long to short:

* room: how long the straight stretch is (m). The name may stand there if its letters are no longer than that.
* off: how far the street strays from the line there (m), less what its width forgives. Zoomed in, the name would stand beside it.
* size: how much of the same name lies around (m²), the mean of roadway and lanes. The wide and long streets come first on the map. The roadway alone
  doesn't tell: goods yards made "Rue de l'Évangile" larger than the Champs-Élysées. Nor do the lanes: Rue de Rivoli has few for its width.
"""
import os
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy import ndimage

from packed import read, save, variant
from street_list import STEP, along

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "paris")
PLAN = 2                      # m per pixel in the sheets
WATER, PATH = (44, 88, 122), (140, 132, 104)                             # plan() in bake.py. Roadway and sidewalk are its lighter greys.
STRETCHES = (2600, 1750, 1150, 770, 510, 340, 225, 150, 100, 65)        # m
STRAY = .045                  # of the stretch: half the height of the letters when they just fit
EXACT = 3.0                   # m. A place this good serves at every scale...
APART = 200.0                 # ...so the next one only stands this far away.
SQUARE = 340.0                # m
AROUND = 600.0                # m, for the size
LEAST = 16                    # pixels
MOST = 1500                   # More of them don't make a place any better.
SQUARES = ("Place", "Rond-Point", "Rond-point", "Carrefour", "Parvis", "Esplanade", "Forum")     # Their names lie level, whatever their shape.
LANE = 3.5                    # m
NO_CARS = .1                  # What a square metre of roadway counts without lanes.
FORGIVES = .2                 # of the width of a street
SQUARE_ROOM = 2.2             # The name of a square may be so much longer than the square.
WIDE = 26.0                   # m: a river, not a canal
BRIDGE = 64.0                 # m: the widest bridge with everything on its piers
RIVER_FROM = 3e5              # m²: smaller water is a lake (the largest has 11 ha)
LONG = 500                    # m: the shortest stretch for the name of the river
RING = 2                      # lane_fast of the ring road
RING_ROAD, RIVER = "Boulevard Périphérique", "La Seine"                 # The first as in ParisMap.
CELL = 800                    # m: the file is sorted by such squares, and in each the longest stretches come first
OTHERS = {"All": "Allée", "Pl": "Place", "Sq": "Square"}


def tidy(name):
    kind, _, rest = name.partition(" ")
    kind = OTHERS.get(kind, kind)
    return kind[0].upper() + kind[1:] + (" " + rest if rest else "")


def upright(angle, like=None):
    """Letters stand on their feet. Beside a line that runs north they read from the bottom to the top, and all along one street the same way (`like`)."""
    angle = (angle + np.radians(95)) % np.pi - np.radians(95)
    if like is not None and abs(angle - like) > np.pi / 2:
        other = angle + np.pi if angle < like else angle - np.pi
        if abs(other) < np.radians(100):
            return other
    return angle


def places(p, roadway, lanes, square=False, least=0):
    """Where a name can stand along the points p (n, 2): rows of x, z, angle, room, off, size. roadway: how much of it each point has (m²).
    lanes: points every STEP metres along those of the street."""
    if len(p) > MOST:
        keep = np.linspace(0, len(p) - 1, MOST).astype(int)
        roadway = roadway[keep] * (len(p) / MOST)
        p = p[keep]
    x, z = p.T - p.mean(axis=0)[:, None]
    middle = p.mean(axis=0)
    whole = float(np.hypot(np.ptp(x), np.ptp(z)))
    one = np.stack([np.ones_like(x), x, z, x * x, z * z, x * z], axis=1)
    out, spare = [], (0,)

    def size(at):
        road = roadway[(x - at[0]) ** 2 + (z - at[1]) ** 2 < AROUND ** 2].sum()
        return NO_CARS * road + (road * LANE * STEP * (((lanes - middle - at) ** 2).sum(axis=1) < AROUND ** 2).sum()) ** .5

    # First all of it, if that is not too long. Several towns have a Place de la Mairie: each gets its name.
    for reach in [SQUARE] if square else [2.1 * whole] * (whole < STRETCHES[0]) + [r for r in STRETCHES if least <= r < whole]:
        # One try for every square of a third of the stretch, at the middle of what lies in it.
        step = max(reach / 3, 24.0)
        square_of = np.floor(x / step).astype(int) * 4096 + np.floor(z / step).astype(int)
        _, which, n = np.unique(square_of, return_inverse=True, return_counts=True)
        c = np.stack([np.bincount(which, x) / n, np.bincount(which, z) / n], axis=1)
        far = (c[:, :1] - x) ** 2 + (c[:, 1:] - z) ** 2
        near = far < (reach / 2) ** 2
        s = near @ one
        n = s[:, 0]
        ok = n >= min(LEAST, len(x)) / 2
        n = np.maximum(n, 1)
        mx, mz = s[:, 1] / n, s[:, 2] / n
        xx, zz, xz = s[:, 3] / n - mx * mx, s[:, 4] / n - mz * mz, s[:, 5] / n - mx * mz
        angle = .5 * np.arctan2(2 * xz, xx - zz)
        spread = np.sqrt((xx - zz) ** 2 / 4 + xz ** 2)
        long, wide = np.sqrt((xx + zz) / 2 + spread), np.sqrt(np.maximum((xx + zz) / 2 - spread, 0))
        # Where a name stands already that serves here as well, nothing needs to be worked out.
        taken = lambda at, room: any((at[0] - r[0]) ** 2 + (at[1] - r[1]) ** 2 < (reach * .9 if r[4] > EXACT else max(min(reach, r[3]) * .9, APART)) ** 2
            for r in out if r[4] <= EXACT or r[3] < room * 1.3)
        if reach < 400 and n.max() > spare[0]:
            q = np.argmax(n)
            spare = n[q], mx[q], mz[q], upright(angle[q]) if wide[q] < .6 * long[q] else 0.0, 3.4 * long[q]        # almost its length, if it is an even strip
        for q in np.argsort(-n if square else wide - long):
            if not ok[q] or taken((mx[q], mz[q]), 0.0):
                continue
            here = near[q]
            if wide[q] > .6 * long[q] and not square:
                continue                                         # a wide street seen from too close, or a yard
            a = 0.0 if square else float(angle[q])
            d = np.array([np.cos(a), np.sin(a)])
            along, across = (x[here] - mx[q]) * d[0] + (z[here] - mz[q]) * d[1], (z[here] - mz[q]) * d[0] - (x[here] - mx[q]) * d[1]
            lo, hi = along.min(), along.max()
            room = hi - lo
            if room < STRETCHES[-1] * (.3 if square else .6):
                continue
            if square:
                at, off, room = np.array([mx[q], mz[q]]), 0.0, room * SQUARE_ROOM
            else:
                # The middle of the street in twelve pieces. Two or three of them may be missing, where others cross it.
                part = np.clip(((along - lo) / room * 12).astype(int), 0, 11)
                n = np.bincount(part, minlength=12)
                if (n == 0).sum() > 2:
                    continue
                side = np.bincount(part, across, minlength=12) / np.maximum(n, 1)
                side = side[n > 0]
                shift = (side.max() + side.min()) / 2
                off = max(float(np.sort(np.abs(side - shift))[-2]) - FORGIVES * 3.46 * across.std(), 0.0)          # 3.46: from the deviation to the width of a strip
                if off > STRAY * room:
                    continue
                at = np.array([mx[q], mz[q]]) + d * (lo + hi) / 2 + np.array([-d[1], d[0]]) * shift
            if taken(at, room):
                continue
            out.append((*at, upright(a, out[0][2] if out else None), room, off, size(at)))
    if not out and spare[0]:
        out.append((*spare[1:], 0.0, size(np.array(spare[1:3]))))                    # a yard has no direction
    return [(r[0] + middle[0], r[1] + middle[1], *r[2:]) for r in out]


def make(out, write, log=print):
    m, roads = read(os.path.join(out, "map.bin")), read(os.path.join(out, "roads.bin"))
    names = m["streets"].decode().split("\n")
    (w, h), width, depth = m["sheet"], m["width"], m["depth"]
    street = np.frombuffer(m["street_at"], "<u2")
    cell = round((width * depth / len(street)) ** .5)
    street = street.reshape(depth // cell, width // cell)
    water = np.zeros((depth // cell, width // cell), bool)
    first = m["chunks"].reshape(-1, 2) * 200 - (m["x"], m["z"])

    def sheet(at):
        """What is street in a sheet: places, how much of each is roadway (0: a path), and the number of the street."""
        j, i = at
        plan = np.frombuffer(read(os.path.join(out, "sheet_%d_%d.bin" % (i, j)))["plan"], np.uint8).reshape(h // PLAN, w // PLAN, 3).astype(np.int16)
        r, g, b = plan[..., 0], plan[..., 1], plan[..., 2]
        water[j * h // cell:(j + 1) * h // cell, i * w // cell:(i + 1) * w // cell] = (np.abs(plan - WATER).max(axis=-1) < 12)[::cell // PLAN, ::cell // PLAN]
        grey = (b - r >= 5) & (b - r <= 14) & (r > 100)
        path = np.abs(plan - PATH).max(axis=-1) < 20
        row, col = np.nonzero(grey | path)
        at = street[(j * h + row * PLAN) // cell, (i * w + col * PLAN) // cell]
        keep = at > 0
        row, col = row[keep], col[keep]
        return np.column_stack([m["x"] + i * w + (col + .5) * PLAN, m["z"] + j * h + (row + .5) * PLAN]).astype(np.float32), np.where(grey[row, col], np.clip((r[row, col] - 112) / 56, .01, 1), 0).astype(np.float32) * PLAN ** 2, at[keep]

    with ThreadPoolExecutor(min(os.cpu_count(), 4)) as pool:
        found, paved, number = map(np.concatenate, zip(*pool.map(sheet, sorted(set(zip((first[:, 1] // h).tolist(), (first[:, 0] // w).tolist()))))))
    order = np.argsort(number, kind="stable")
    found, paved = found[order], paved[order]
    start = np.searchsorted(number[order], np.arange(1, len(names) + 2))
    titles = [tidy(n) for n in names]
    ring = np.frombuffer(roads["lane_fast"], np.uint8) == RING
    lanes = along(roads["lane_at"], roads["lane_points"], ~ring)
    col, row = ((lanes - [m["x"], m["z"]]) // cell).astype(int).T
    inside = (col >= 0) & (row >= 0) & (col < street.shape[1]) & (row < street.shape[0])
    lanes, on = lanes[inside], street[row[inside], col[inside]]
    order = np.argsort(on, kind="stable")
    lanes, first_lane = lanes[order], np.searchsorted(on[order], np.arange(1, len(names) + 2))
    rows = []

    def add(title, p, roadway, lanes, square=False, least=0):
        if len(p) >= LEAST:
            rows.extend((*r, title) for r in places(p.astype(np.float64), roadway, lanes, square, least))

    for i, title in enumerate(titles):
        here = slice(start[i], start[i + 1])
        p, roadway = found[here], paved[here]
        # Paths of a park beside a street are no part of it, but some have nothing else.
        if (roadway > 0).sum() > .25 * len(p):
            p, roadway = p[roadway > 0], roadway[roadway > 0]
        add(i, p, roadway, lanes[first_lane[i]:first_lane[i + 1]], title.split(" ")[0] in SQUARES)
    # The ring road, from its own lanes: it runs above and below other streets.
    p = along(roads["lane_at"], roads["lane_points"], ring)
    add(len(titles), p, np.full(len(p), LANE * STEP), p)
    # The river: water that is wide enough. The bridges cut it into pieces, and it leaves the map twice, but every other water is smaller.
    broad = ndimage.binary_opening(ndimage.binary_closing(water, iterations=round(BRIDGE / cell / 2)), iterations=round(WIDE / cell / 2) + 1)
    piece = ndimage.label(ndimage.binary_dilation(broad, iterations=4))[0]
    large = np.bincount((piece * broad).ravel()) * cell ** 2 > RIVER_FROM
    large[0] = False
    if large.any():
        row, col = np.nonzero(broad & large[piece])
        p = np.column_stack([m["x"] + (col + .5) * cell, m["z"] + (row + .5) * cell])
        add(len(titles) + 1, p, np.full(len(p), float(cell ** 2)), p, least=LONG)
    titles += [RING_ROAD, RIVER]
    # Of places that are about as large, the straighter one comes first.
    rows.sort(key=lambda r: (-round(np.log(r[5] + 1) * 8), r[4] > EXACT, -r[3]))
    used = sorted({r[6] for r in rows})
    place = {t: i for i, t in enumerate(used)}
    a = np.array([r[:6] for r in rows])
    across, down = -(-width // CELL), -(-depth // CELL)
    in_cell = np.clip((a[:, 1] - m["z"]) // CELL, 0, down - 1).astype(int) * across + np.clip((a[:, 0] - m["x"]) // CELL, 0, across - 1).astype(int)
    order = np.lexsort((-a[:, 3], in_cell))
    a = a[order]
    write("labels.bin", {"names": "\n".join(titles[t] for t in used).encode(), "name": ("int", np.array([place[r[6]] for r in rows])[order]), "rank": ("int", order),
        "cell": CELL, "across": across, "cells": ("int", np.searchsorted(in_cell[order], np.arange(across * down + 1))),
        "at": ("vector2", np.round(a[:, :2], 1)), "angle": ("float", np.round(a[:, 2], 3)), "room": ("float", np.round(a[:, 3])), "off": ("float", np.round(a[:, 4], 1)),
        "size": ("float", np.round(a[:, 5]))})
    log("  names on the map: %d of %d, at %d places" % (len(used), len(titles), len(rows)))
    return rows, titles


if __name__ == "__main__":
    t0 = time.time()
    make(OUT, lambda name, value: print("  %s: %d kB" % (name, save(os.path.join(OUT, name), variant(value)) / 1000)))
    print("  %.1f s" % (time.time() - t0))
