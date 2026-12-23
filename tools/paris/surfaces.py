"""Draws the surfaces of Paris: cut limestone, zinc roofs, slates, cobbles and granite.

    python tools/paris/surfaces.py assets/surfaces

Same files as tools/blender/surfaces_made.py makes: <name>_color.webp (roughness in its alpha) and
<name>_normal.webp, all repeating seamlessly. Rows of the arrays go up. Sizes: see WallBuilder.TILE_SIZES.
"""
import os
import sys

import numpy as np
from PIL import Image

N = 2048
rng = np.random.default_rng(1984)
Y, X = np.mgrid[0:N, 0:N].astype(np.float32) / N


def to_srgb(lin):
    return np.where(lin < .0031308, lin * 12.92, 1.055 * np.power(np.maximum(lin, 1e-6), 1 / 2.4) - .055)


def save(px, name):
    Image.fromarray((np.clip(px, 0, 1)[::-1] * 255 + .5).astype(np.uint8)).save(os.path.join(sys.argv[1], name), quality=90, method=4)


def noise(fx, fy, octaves=4):
    """Repeating smooth noise around 0, about -1 to 1. fx, fy: waves across the picture."""
    out = np.zeros((N, N), np.float32)
    for o in range(octaves):
        gx, gy = int(fx * 2 ** o), int(fy * 2 ** o)
        if max(gx, gy) > N:
            break
        g = rng.uniform(-1, 1, (gy, gx)).astype(np.float32)
        x, y = X * gx, Y * gy
        i, j = x.astype(int), y.astype(int)
        u, v = x - i, y - j
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        i1, j1 = (i + 1) % gx, (j + 1) % gy
        out += ((g[j, i] * (1 - u) + g[j, i1] * u) * (1 - v) + (g[j1, i] * (1 - u) + g[j1, i1] * u) * v) * .5 ** o
    return out / 1.4


def write(name, tone, tint, rough, height, size):
    """tone: linear brightness, tint: its colour. height (m) and size (m) give the normal map."""
    lin = np.clip(tone[..., None] * np.asarray(tint, np.float32), 0, 1)
    print("MEAN", name, lin.reshape(-1, 3).mean(axis=0).round(3))
    save(np.dstack([to_srgb(lin), np.clip(rough, 0, 1)]), name + "_color.webp")
    px = size / N
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / (2 * px)
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / (2 * px)
    n = np.dstack([-dx, -dy, np.ones_like(dx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    save(n * .5 + .5, name + "_normal.webp")


def blocks(rows, lo, hi, size):
    """Rows of stones of random widths (m). For every pixel: the distances to the stone's edges and its number."""
    row = np.minimum((Y * rows).astype(int), rows - 1)
    f = Y * rows - row
    dy = np.minimum(f, 1 - f) * size / rows
    dx = np.zeros((N, N), np.float32)
    ident = np.zeros((N, N), int)
    k = 0
    for r in range(rows):
        widths = []
        while sum(widths) < size - lo:
            widths.append(rng.uniform(lo, hi))
        widths = np.array(widths) * size / sum(widths)
        edges = np.concatenate([[0], np.cumsum(widths)])
        x = (X[0] * size + rng.uniform(0, size)) % size
        i = np.clip(np.searchsorted(edges, x, side="right") - 1, 0, len(widths) - 1)
        here = slice(r * N // rows, (r + 1) * N // rows)
        dx[here] = np.minimum(x - edges[i], edges[i + 1] - x)
        ident[here] = k + i
        k += len(widths)
    return dx, dy, ident, k


def limestone():
    """Smooth blocks 40 cm high with thin joints, washed by the rain. 4 x 4 m."""
    dx, dy, ident, n = blocks(10, .7, 1.25, 4.0)
    own = rng.uniform(-1, 1, n)[ident]
    d = np.minimum(dx, dy)
    joint = np.clip(1 - d / .005, 0, 1)
    pores = np.clip(noise(260, 260, 3) - .35, 0, 1)
    tone = .55 * (1 + .055 * own + .07 * noise(5, 3, 5) + .035 * noise(60, 60, 3)) * (1 - .30 * pores)
    tone *= 1 - .30 * joint - .05 * np.clip(1 - d / .03, 0, 1)
    tone *= 1 - .06 * np.clip(noise(30, 2, 4), 0, 1)
    height = .0022 * (1 - joint) + .0004 * noise(90, 90, 3) - .0010 * pores
    write("limestone", tone, (1.0, .915, .765), .86 + .05 * noise(9, 9, 3), height, 4.0)


def zinc():
    """Sheets 65 cm wide between raised battens, dull and stained. 2.6 x 2.6 m."""
    f = X * 4 - np.floor(X * 4)
    sheet = (X * 4).astype(int) % 4
    d = np.minimum(f, 1 - f) * .65
    batten = np.clip((.024 - d) / .006, 0, 1)
    cut = (Y + np.array([.12, .62, .37, .87])[sheet]) % 1
    seam = np.clip(1 - np.minimum(cut, 1 - cut) * 2.6 / .006, 0, 1) * (1 - batten)
    own = rng.uniform(-1, 1, 4)[sheet]
    tone = .27 * (1 + .05 * own + .16 * noise(4, 3, 5) + .10 * np.clip(noise(26, 3, 4), -1, 1))
    tone *= 1 - .45 * seam - .22 * np.clip(1 - np.maximum(d - .024, 0) / .02, 0, 1) * (1 - batten) + .12 * batten
    height = .035 * batten + .004 * seam + .0012 * noise(5, 5, 3)
    write("zinc", tone, (.95, 1.0, 1.06), .50 + .10 * noise(6, 6, 4) + .1 * seam, height, 2.6)


def slate():
    """Slates 20 cm wide in rows 11 cm apart, each a little different. 2.2 x 2.2 m."""
    rows, cols = 20, 11
    row = np.minimum((Y * rows).astype(int), rows - 1)
    f = Y * rows - row
    x = X * cols + .5 * (row % 2)
    col = np.floor(x).astype(int) % cols
    g = x - np.floor(x)
    own = rng.uniform(-1, 1, (rows, cols))[row, col]
    tilt = rng.uniform(-1, 1, (rows, cols))[row, col]
    side = np.minimum(g, 1 - g) * .2
    gap = np.clip(1 - side / .003, 0, 1)
    under = np.clip((f - .88) / .12, 0, 1)
    tone = .105 * (1 + .20 * own + .10 * noise(5, 5, 4) + .08 * noise(40, 90, 3))
    tone *= (1 - .55 * under) * (1 - .5 * gap) * (1 + .15 * np.exp(-f / .06))
    height = .007 * (1 - f) + .0025 * tilt * (g - .5) - .003 * gap + .0004 * noise(70, 120, 3)
    write("slate", tone, (.93, .99, 1.10), .55 + .10 * own + .05 * noise(9, 9, 3), height, 2.2)


def cobbles():
    """Worn sandstone and granite setts in rows. 2.4 x 2.4 m."""
    rows = 18
    dx, dy, ident, n = blocks(rows, .12, .21, 2.4)
    wob = .006 * noise(24, 24, 3)
    d = np.minimum(dx, dy) + wob
    # Rounded corners: both distances count near a corner.
    r = .035
    round_ = np.hypot(np.maximum(r - dx, 0), np.maximum(r - dy, 0))
    top = np.clip((np.minimum(d, r - round_) - .004) / .028, 0, 1)
    dome = np.sqrt(np.clip(1 - (1 - top) ** 2, 0, 1))
    own = rng.uniform(-1, 1, n)[ident]
    warm = rng.uniform(0, 1, n)[ident]
    stone = .20 * (1 + .26 * own + .10 * noise(12, 12, 4) + .10 * noise(150, 150, 3))
    joint = .055 * (1 + .5 * noise(70, 70, 3))
    tone = joint * (1 - dome) + stone * dome * (.72 + .28 * top)
    lin_tint = np.dstack([1.0 + .05 * warm, .97 + .01 * warm, .93 - .09 * warm])
    height = .016 * dome + .0012 * noise(80, 80, 3) + .003 * own * dome
    write("cobbles", tone, lin_tint, .80 - .16 * dome + .05 * noise(20, 20, 3), height, 2.4)


def granite():
    """Curb stones: grey, speckled, chipped. 1.6 x 1.6 m."""
    speck = noise(420, 420, 2)
    tone = .34 * (1 + .30 * speck + .10 * noise(120, 120, 3) + .08 * noise(5, 5, 4))
    chips = np.clip(noise(45, 45, 4) - .45, 0, 1)
    write("granite", tone * (1 - .3 * chips), (1.0, .975, .95), .72 + .08 * speck, .0006 * speck - .004 * chips + .0008 * noise(18, 18, 3), 1.6)


if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for make in (limestone, zinc, slate, cobbles, granite):
        make()
