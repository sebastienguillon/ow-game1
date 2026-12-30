"""What lies beyond the edge of the map: the floor of the holodeck (scripts/paris/holodeck.gd).

    python holodeck.py         half a minute; every bake ends with it

It reads the finished map and nothing else. The holodeck is the ring of squares (chunks) around the map, whatever its outline: 200 m from the
edge to the wall. holodeck.bin holds, for each of them, the height of the floor every 4 m, and along each side of the map every 50 cm:

* rim: the height of the floor. Where the map is open it is that of the ground, so that one walks and drives on without a step. Behind houses and
  where a cutting or the river leaves the map it runs on evenly from one opening to the next. Further out all of it levels out like a cloth held at the edge.
* ground: the height of the ground itself. A black wall closes what is left between the two.
* open: where one gets out. bake.barriers() puts red and white planks there. They are only marks: the game leaves them out (cuts), and
  the wall behind them stops everybody but the player.
* look: surface and colour of the ground at the edge, which runs on for some metres before it falls apart.
"""
import os
import sys
import time

import numpy as np

from ground import river
from packed import read

CHUNK = 200                   # m
CELL = 4.0                    # of the floor
FINE = 0.5                    # along the edge
N, M = int(CHUNK / CELL) + 1, int(CHUNK / FINE) + 1
BLOCK = 8.0                   # The floor further out follows averages of this length.
FAR = 360.0                   # They count up to here.
SOFT = 16.0                   # Steps in the ground at the edge end within this distance.
ROOF = 70.0                   # Height of the ceiling.
ABOVE = 0.15                  # The floor lies at least this much above the level of the Seine.
PAINTED = 3                   # style of the planks, see bake.py
MARK = 1.2                    # how far inside the edge the planks and the wall stand
SIDES = np.array([(1, 0), (-1, 0), (0, 1), (0, -1)])        # from a square of the ring to the map


class Side:
    """An edge of a chunk of the map, seen from a square of the ring. s runs along it, with x or z."""

    def __init__(self, cell, d):
        self.cell, self.d, self.of = tuple(cell), d, tuple(np.add(cell, SIDES[d]))
        self.axis = 1 if d < 2 else 0                                          # what changes along it: 0 is x, 1 is z
        self.at = (cell[1 - self.axis] + (SIDES[d].sum() > 0)) * CHUNK         # the other one
        self.start = cell[self.axis] * CHUNK

    def points(self, s):
        p = np.empty((len(s), 2))
        p[:, self.axis], p[:, 1 - self.axis] = self.start + s, self.at
        return p

    def along(self, p):
        return p[..., self.axis] - self.start

    def inside(self, p):
        """How far inside the map."""
        return (p[..., 1 - self.axis] - self.at) * SIDES[self.d].sum()


def ring(chunks):
    """The squares around the map, corners too."""
    out = {(x + i, z + j) for x, z in chunks for i in (-1, 0, 1) for j in (-1, 0, 1)} - chunks
    return sorted(out, key=lambda k: (k[1], k[0]))


def study(side, d, ground_at):
    """Learns from the chunk `d` where the map is open along this side, how high the ground is, and what it looks like."""
    corner = np.array([side.of[0] * CHUNK, 0.0, side.of[1] * CHUNK])
    s = np.arange(M) * FINE
    mid = s[:-1] + FINE / 2
    v, i, u = d["v"].reshape(-1, 3).astype(float) + corner, d["i"].reshape(-1, 3), d["u"].reshape(-1, 2)
    c = d["c"].reshape(-1, 4)
    flat = v[:, [0, 2]]
    e, along = side.inside(flat), side.along(flat)
    # The planks: one block of triangles, on their own line.
    marks = (np.abs(e - MARK) < .04) & (np.round(u[:, 1]) == PAINTED)
    planks = np.flatnonzero(marks[i].all(1))
    side.open = np.zeros(M, bool)
    for a, b in zip(along[i[planks]].min(1), along[i[planks]].max(1)):
        side.open[int(np.ceil((a - .1) / FINE)):int((b + .1) / FINE) + 1] = True
    side.open[:int(1.5 / FINE) + 1] |= side.open[int(1.5 / FINE) + 1]                  # the planks of two sides meet inside a corner
    side.open[-int(1.5 / FINE) - 1:] |= side.open[-int(1.5 / FINE) - 2]
    # The ground: triangles with an edge on the edge of the map.
    ground = i[:int(d["ground"])]
    on = np.abs(e[ground]) < .012
    stand = ground_at(side.points(s) + SIDES[side.d] * .3)
    side.ground = stand.copy()
    side.look = np.zeros((M - 1, 4), np.uint8)
    middle = (stand[1:] + stand[:-1]) / 2
    near, near_mid = np.full(M, .6), np.full(M - 1, .6)
    for t in np.flatnonzero(on.sum(1) == 2):
        a, b = ground[t][on[t]]
        if along[a] > along[b]:
            a, b = b, a
        if along[b] - along[a] < .02:
            continue
        lo, hi = int(np.ceil((along[a] - .01) / FINE)), int((along[b] + .01) / FINE)
        for k in range(max(lo, 0), min(hi, M - 1) + 1):
            y = np.interp(s[k], (along[a], along[b]), (v[a, 1], v[b, 1]))
            if abs(y - stand[k]) < near[k]:
                near[k], side.ground[k] = abs(y - stand[k]), y
        lo, hi = int(np.ceil((along[a] - FINE / 2) / FINE)), int((along[b] - FINE / 2) / FINE)
        for k in range(max(lo, 0), min(hi, M - 2) + 1):
            y = np.interp(mid[k], (along[a], along[b]), (v[a, 1], v[b, 1]))
            if abs(y - middle[k]) < near_mid[k] and np.round(u[a, 1]) < 2:
                near_mid[k] = abs(y - middle[k])
                side.look[k] = [*np.clip(np.round(c[a, :3] * 255), 0, 255), 1 + int(np.round(u[a, 0])) + 16 * int(np.round(u[a, 1]))]
    return planks


def lowest(p):
    """Of the floor, in places of the game."""
    return river(p[:, 0] + 652000, 6861800 - p[:, 1]) - 28 + ABOVE


def loops(sides):
    """The sides in the order in which one walks around the map, and whether along or against s."""
    at = {}
    for q in sides:
        for p in q.points(np.array([0.0, CHUNK])).astype(int).tolist():
            at.setdefault(tuple(p), []).append(q)
    left = dict.fromkeys(sides)
    while left:
        q = next(iter(left))
        end = tuple(q.points(np.array([0.0])).astype(int)[0])
        out = []
        while q is not None:
            del left[q]
            a, b = (tuple(p) for p in q.points(np.array([0.0, CHUNK])).astype(int).tolist())
            out.append((q, a == end))
            end = b if a == end else a
            q = min((o for o in at[end] if o in left), key=lambda o: o.of != q.of, default=None)
        yield out


def between(sides):
    """The height of the floor along the edge."""
    for loop in loops(sides):
        turned = lambda a, forward: a if forward else a[::-1]
        ground = np.concatenate([turned(q.ground, f) for q, f in loop])
        open_ = np.concatenate([turned(q.open, f) for q, f in loop])
        k = np.arange(len(ground))
        even = np.interp(k, k[open_], ground[open_], period=len(k)) if open_.any() else ground
        rim = np.where(open_ | (np.abs(ground - even) < 3.0), ground, even)
        for m, (q, f) in enumerate(loop):
            q.rim = np.maximum(turned(rim[m * M:(m + 1) * M], f), lowest(q.points(np.arange(M) * FINE)))
    # Two neighbours meet in the same point.
    ends = {}
    for q in sides:
        for k in (0, -1):
            ends.setdefault(tuple(q.points(np.array([0.0, CHUNK]))[k]), []).append((q, k))
    for both in ends.values():
        open_ = [q.rim[k] for q, k in both if q.open[k]]
        y = np.mean(open_ or [q.rim[k] for q, k in both])
        for q, k in both:
            q.rim[k] = y


def make(out, write, log=print):
    chunks = {tuple(k) for k in read(os.path.join(out, "map.bin"))["chunks"].reshape(-1, 2).tolist()}
    m = read(os.path.join(out, "map.bin"))
    sheet = m["sheet"]
    west, north, across = m["x"], m["z"], m["width"] // sheet[0]
    heights = {}

    def ground_at(p):
        """ParisMap.ground_height, for places in one sheet."""
        i, j = ((p.mean(0) - [west, north]) // sheet).astype(int)
        if (i, j) not in heights:
            heights[i, j] = np.frombuffer(read(os.path.join(out, "ground_%d_%d.bin" % (i, j)))["ground"], "<i2").reshape(sheet[1] * 2 + 1, -1) * .01
        g = heights[i, j]
        q = (p - [west + i * sheet[0], north + j * sheet[1]]) * 2 - .5
        q = np.clip(q, 0, [g.shape[1] - 1.001, g.shape[0] - 1.001])
        k, f = q.astype(int), q % 1
        row = lambda dz: g[k[:, 1] + dz, k[:, 0]] * (1 - f[:, 0]) + g[k[:, 1] + dz, k[:, 0] + 1] * f[:, 0]
        return row(0) * (1 - f[:, 1]) + row(1) * f[:, 1]

    cells = ring(chunks)
    sides = [Side(k, d) for k in cells for d in range(4) if tuple(np.add(k, SIDES[d])) in chunks]
    cuts, known = {}, {}
    for q in sides:
        if q.of not in known:
            known[q.of] = read(os.path.join(out, "chunk_%d_%d.bin" % q.of))
        d = known[q.of]
        planks = study(q, d, ground_at)
        h = d["hit"].reshape(-1, 3, 3).astype(float)
        wall = np.flatnonzero((np.abs(q.inside(h[..., [0, 2]] + np.array(q.of) * CHUNK) - MARK) < .02).all(1) & (h[..., 1].min(1) < -4.5))
        cuts.setdefault(q.of, [[], []])
        cuts[q.of][0].append(planks)
        cuts[q.of][1].append(wall)
    rows = []
    for k, lists in sorted(cuts.items()):
        row = [*k]
        for a in lists:
            a = np.unique(np.concatenate(a))
            assert len(a) == 0 or a[-1] - a[0] + 1 == len(a), "the marks at the edge of chunk %d_%d are not in one piece" % k
            row += [int(a[0]) if len(a) else 0, len(a)]
        rows.append(row)
    between(sides)
    # Far out: averages of the edge, near ones first, as a sheet of rubber would hang.
    per = int(BLOCK / FINE)
    middle = np.concatenate([q.points(np.arange(BLOCK / 2, CHUNK, BLOCK)) for q in sides])
    level = np.concatenate([(q.rim[:-1].reshape(-1, per).mean(1) + q.rim[1:].reshape(-1, per).mean(1)) / 2 for q in sides])

    def hang(p):
        near = (np.abs(middle - p.mean(0)) < FAR + CHUNK).all(1)
        d = np.linalg.norm(p[:, None] - middle[near], axis=2)
        w = np.maximum(1 - d / FAR, 0) ** 2 / (d ** 2 + BLOCK ** 2 / 4)
        return w @ level[near] / w.sum(1)

    for q in sides:
        q.off = q.rim - hang(q.points(np.arange(M) * FINE))
    floors = []
    x, z = np.meshgrid(np.arange(N) * CELL, np.arange(N) * CELL)
    for k in cells:
        p = np.column_stack([x.ravel(), z.ravel()]) + np.array(k) * CHUNK
        y = hang(p)
        most, weight, off = np.zeros(len(p)), np.zeros(len(p)), np.zeros(len(p))
        for q in sides:
            if max(abs(q.cell[0] - k[0]), abs(q.cell[1] - k[1])) > 1:
                continue
            s = np.clip(q.along(p), 0, CHUNK)
            d = np.linalg.norm(p - q.points(s), axis=1)
            t = np.clip(d / SOFT, 0, 1)
            w = 1 / (d + 1e-6) ** 2
            off += w * np.interp(s, np.arange(M) * FINE, q.off) * (1 - t * t * (3 - 2 * t))
            weight += w
        floors.append(np.maximum(y + off / weight, lowest(p)))

    def roof(p):
        d = np.linalg.norm(middle - p, axis=1)
        w = np.maximum(1 - d / 600, 0)
        return max(w @ level / w.sum() + ROOF, level[d < 320].max() + ROOF * .7)

    index = {k: n for n, k in enumerate(cells)}
    cm = lambda a: np.round(np.array(a) * 100).astype("<i2").tobytes()
    write("holodeck.bin", {
        "cells": ("int", cells), "floor": cm(floors),
        "roof": ("float", [round(float(roof((np.array(k) + c) * CHUNK)), 2) for k in cells for c in ((0, 0), (1, 0), (0, 1), (1, 1))]),
        "sides": ("int", [(index[q.cell], q.d) for q in sides]),
        "rim": cm([q.rim for q in sides]), "ground": cm([q.ground for q in sides]),
        "open": np.array([q.open for q in sides], np.uint8).tobytes(), "look": np.array([q.look for q in sides], np.uint8).tobytes(),
        "cuts": ("int", rows)})
    open_ = np.concatenate([q.open for q in sides])
    log("  holodeck: %d squares around %.1f km of edge, %d%% of it open" % (len(cells), len(sides) * CHUNK / 1000, round(100 * open_.mean())))
    return dict(cells=cells, sides=sides, floors=np.array(floors).reshape(-1, N, N), rows=rows)


if __name__ == "__main__":
    import bake
    t0 = time.time()
    make(bake.OUT, bake.write)
    print("  %.1f MB, %.1f s" % (bake.written() / 1e6, time.time() - t0))
