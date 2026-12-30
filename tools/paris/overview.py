"""The whole city at a glance: what the game would otherwise put together from all sheets at its first start.

    python overview.py         under a minute; every bake ends with it

It reads the finished sheets (sheet_i_j.bin) and nothing else. overview.bin holds:

* plan: the picture on the minimap and the map screen, 2 m per pixel, with all its smaller versions, compressed as the graphics card reads it (BC1,
  half a byte per pixel). It has to happen here: only Godot's editor can compress pictures. The exported game failed at it without a word on
  the screen, and kept 140 MB in video memory instead of 18.
* far: height of the streets and light of their lamps, 4 m per pixel, for what lies beyond the sheets around the player (city_light.gdshaderinc).
"""
import os
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy import ndimage

from packed import read

PLAN = 2                      # m per pixel, in the sheets too
FAR = 4                       # m per pixel, FAR_SCALE of ParisMap
FINE = np.array([16, 128], np.float32)       # The heights are rounded to 1/16 m and the light to 1/128: from a kilometre away nobody sees it, and the file is 7 MB smaller.
AT_ONCE = 1 << 16             # blocks
CHUNK = 200                   # m
NOTHING = (24, 25, 29)        # what the plan shows where the rectangle around the map has no sheet


def unpacked(c):
    """5, 6 and 5 bits as the graphics card reads them, 0 to 255."""
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    return np.stack([r << 3 | r >> 2, g << 2 | g >> 4, b << 3 | b >> 2], axis=-1).astype(np.float32)


def quantized(c):
    return np.clip(np.round(c * (np.array([31, 63, 31], np.float32) / 255)), 0, (31, 63, 31)).astype(np.int32)


SHARE = np.array([1, 0, 2 / 3, 1 / 3], np.float32)            # of the first colour, by index


def fitted(x, ends):
    """The best index for each pixel of the blocks x (n, 16, 3) between two colours (n, 2, 3), and the squared error of each block."""
    e = unpacked(ends)
    table = SHARE[:, None] * e[:, None, 0] + (1 - SHARE[:, None]) * e[:, None, 1]
    d = ((x[:, :, None] - table[:, None]) ** 2).sum(axis=-1)
    k = d.argmin(axis=-1)
    return k, np.take_along_axis(d, k[..., None], axis=-1)[..., 0].sum(axis=-1)


def pairs(bits):
    """For each value from 0 to 255 the two colours of few bits whose mixture 2 : 1 comes closest."""
    top = 1 << bits
    v = np.arange(top)
    v = (v << (8 - bits) | v >> (2 * bits - 8)).astype(float)
    mixed = (2 * v[:, None] + v[None]) / 3
    # Of equal ones the pair that lies close together: cards round the mixture in their own ways.
    cost = np.abs(mixed.ravel() - np.arange(256)[:, None]) + np.abs(v[:, None] - v[None]).ravel() * .002
    return np.stack(np.divmod(cost.argmin(axis=1), top), axis=-1)


FIVE, SIX = pairs(5), pairs(6)


def blocks_of(x):
    """Compresses blocks of 4 x 4 pixels (n, 16, 3)."""
    even = (x == x[:, :1]).all(axis=(1, 2))
    mean = x.mean(axis=1, keepdims=True)
    d = x - mean
    # Along the line on which the colours lie...
    spread = np.einsum("nki,nkj->nij", d, d)
    line = spread[np.arange(len(x)), np.einsum("nii->ni", spread).argmax(axis=1)]
    for _ in range(6):
        line = np.einsum("nij,nj->ni", spread, line) + 1e-9
        line /= np.linalg.norm(line, axis=1, keepdims=True)
    t = np.einsum("nki,ni->nk", d, line)
    ends = quantized(np.stack([mean[:, 0] + line * t.max(axis=1, keepdims=True), mean[:, 0] + line * t.min(axis=1, keepdims=True)], axis=1))
    k, off = fitted(x, ends)
    # ...and then the two ends that suit the chosen mixtures best.
    for _ in range(2):
        a = SHARE[k]
        aa, ab, bb = (a * a).sum(axis=1), (a * (1 - a)).sum(axis=1), ((1 - a) ** 2).sum(axis=1)
        ax, bx = np.einsum("nk,nki->ni", a, x), np.einsum("nk,nki->ni", 1 - a, x)
        det = aa * bb - ab * ab
        ok = det > 1e-3
        det = np.where(ok, det, 1)[:, None]
        better = quantized(np.stack([(bb[:, None] * ax - ab[:, None] * bx) / det, (aa[:, None] * bx - ab[:, None] * ax) / det], axis=1))
        k2, off2 = fitted(x, better)
        ok &= off2 < off
        ends[ok], k[ok], off[ok] = better[ok], k2[ok], off2[ok]
    # A single colour is mixed from two, or grey would turn greenish.
    c = x[even, 0].astype(int)
    ends[even] = np.stack([FIVE[c[:, 0]], SIX[c[:, 1]], FIVE[c[:, 2]]], axis=-1)
    k[even] = 2
    pair = ends[..., 0] << 11 | ends[..., 1] << 5 | ends[..., 2]
    # The first number must be the larger one, or the block has only three colours.
    turn = pair[:, 0] < pair[:, 1]
    pair[turn] = pair[turn, ::-1]
    k[turn] ^= 1
    k[pair[:, 0] == pair[:, 1]] = 0
    out = np.empty(len(x), [("ends", "<u2", 2), ("index", "<u4")])
    out["ends"] = pair
    out["index"] = (k.astype(np.uint32) << np.arange(0, 32, 2, dtype=np.uint32)).sum(axis=1, dtype=np.uint32)
    return out


def compressed(picture, pool):
    """BC1 of a picture (height, width, 3)."""
    h, w = picture.shape[:2]
    p = np.pad(picture, ((0, -h % 4), (0, -w % 4), (0, 0)), "edge")
    x = p.reshape(p.shape[0] // 4, 4, p.shape[1] // 4, 4, 3).swapaxes(1, 2).reshape(-1, 16, 3)
    # Most of a map is even: each kind of block is worked out once.
    x, back = np.unique(np.ascontiguousarray(x).reshape(len(x), -1).view("V48"), return_inverse=True)
    x = x.view(np.uint8).reshape(-1, 16, 3)
    done = list(pool.map(lambda i: blocks_of(x[i:i + AT_ONCE].astype(np.float32)), range(0, len(x), AT_ONCE)))
    return np.concatenate(done)[back.ravel()].tobytes()


def halved(a):
    """Half the size, like Image.generate_mipmaps."""
    h, w = max(a.shape[0] // 2, 1), max(a.shape[1] // 2, 1)
    a = np.pad(a, ((0, max(h * 2 - a.shape[0], 0)), (0, max(w * 2 - a.shape[1], 0)), (0, 0)), "edge")[:h * 2, :w * 2].astype(np.uint16)
    return ((a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2] + 2) // 4).astype(np.uint8)


def make(out, write, log=print):
    """Reads the files of the finished map in the folder `out`."""
    m = read(os.path.join(out, "map.bin"))
    (w, h), width, depth = m["sheet"], m["width"], m["depth"]
    plan = np.full((depth // PLAN, width // PLAN, 3), NOTHING, np.uint8)
    far = np.zeros((depth // FAR, width // FAR, 2), "<f2")
    there = np.zeros((depth // h, width // w), bool)
    first = m["chunks"].reshape(-1, 2) * CHUNK - (m["x"], m["z"])
    there[first[:, 1] // h, first[:, 0] // w] = True

    def sheet(at):
        i, j = at
        s = read(os.path.join(out, "sheet_%d_%d.bin" % at))
        a, b = h // PLAN, w // PLAN
        plan[j * a:(j + 1) * a, i * b:(i + 1) * b] = np.frombuffer(s["plan"], np.uint8).reshape(a, b, 3)
        a, b = h // FAR, w // FAR
        mean = np.frombuffer(s["street"], "<f2").reshape(a, FAR, b, FAR, 2).astype(np.float32).mean(axis=(1, 3))
        far[j * a:(j + 1) * a, i * b:(i + 1) * b] = np.round(mean * FINE) / FINE

    with ThreadPoolExecutor(min(os.cpu_count(), 8)) as pool:
        list(pool.map(sheet, [(int(i), int(j)) for j, i in zip(*np.nonzero(there))]))
        # Beyond the edge of the map the streets go on at the height that they have there: the suburbs take their light from it.
        gone = np.kron(~there, np.ones((h // FAR, w // FAR), bool))
        if gone.any():
            row, col = ndimage.distance_transform_edt(gone, return_distances=False, return_indices=True)
            far[gone, 0] = far[row[gone], col[gone], 0]
        levels = [plan]
        while max(levels[-1].shape[:2]) > 1:
            levels.append(halved(levels[-1]))
        packed = b"".join(compressed(a, pool) for a in levels)
    write("overview.bin", {"plan": packed, "far": far.tobytes()})
    log("  overview: %d x %d pixels, %.1f MB on the graphics card" % (plan.shape[1], plan.shape[0], len(packed) / 1e6))
    return plan, packed, far


if __name__ == "__main__":
    import bake
    t0 = time.time()
    make(bake.OUT, bake.write)
    print("  %.1f MB, %.1f s" % (bake.written() / 1e6, time.time() - t0))
