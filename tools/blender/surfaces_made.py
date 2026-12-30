"""Draws the wall and roof surfaces no photo was good enough for, and packs the lawn.

  blender --background --python tools/blender/surfaces_made.py -- <dir with Grass005_2K-JPG_*.jpg, or -> <out dir>

Same files as surfaces.py makes: <name>_color.webp (roughness in its alpha) and <name>_normal.webp.
Every surface repeats seamlessly. Rows of the arrays go up, as in Blender. Sizes: see FacadeBuilder.TILE_SIZES.
"""
import os, sys
import bpy
import numpy as np

GRASS, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
N = 2048
rng = np.random.default_rng(7)
Y, X = np.mgrid[0:N, 0:N].astype(np.float32) / N


def to_srgb(lin):
    return np.where(lin < .0031308, lin * 12.92, 1.055 * np.power(np.maximum(lin, 1e-6), 1 / 2.4) - .055)


def save(px, name):
    img = bpy.data.images.new("out", N, N, alpha=True)
    img.alpha_mode = "CHANNEL_PACKED"
    img.pixels.foreach_set(px.astype(np.float32).ravel())
    img.filepath_raw = os.path.join(OUT, name)
    img.file_format = "WEBP"
    img.save(quality=90)
    bpy.data.images.remove(img)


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


def write(name, tone, rough, height, size):
    """tone: linear brightness. height (m) and size (m) give the normal map."""
    lin = np.repeat(np.clip(tone, 0, 1)[..., None], 3, axis=2)
    print("MEAN", name, float(lin.mean()))
    save(np.dstack([to_srgb(lin), np.clip(rough, 0, 1)]), name + "_color.webp")
    px = size / N
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / (2 * px)
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / (2 * px)
    n = np.dstack([-dx, -dy, np.ones_like(dx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    save(np.dstack([n * .5 + .5, np.ones_like(dx)]), name + "_normal.webp")


def siding():
    """Painted boards that overlap, 12.5 cm apart. 2 x 2 m."""
    rows = 16
    row = (Y * rows).astype(int) % rows
    f = Y * rows - np.floor(Y * rows)                       # 0 at the lower edge of a board
    tone = .56 + rng.uniform(-.025, .025, rows)[row]
    gap = np.zeros((N, N), np.float32)
    for r in range(rows):
        # Where two boards of a row meet; each has its own shade.
        cuts = np.sort((rng.uniform(0, 1) + np.array([0, rng.uniform(.4, .6)])) % 1)
        own = rng.uniform(-.018, .018, 2)
        here = row == r
        first = here & (X >= cuts[0]) & (X < cuts[1])
        tone[here] += own[0]
        tone[first] += own[1] - own[0]
        for c in cuts:
            gap[here & (np.abs(X - c) * 2.0 < .0012)] = 1
    grain = noise(6, 700, 2) * .6 + noise(3, 160, 3) * .4
    tone *= 1 + .035 * grain + .05 * noise(3, 3, 4)
    lap = np.clip((f - .955) / .045, 0, 1)                    # the board above hangs over this part
    tone *= (1 - .45 * np.clip((f - .86) / .14, 0, 1) ** 2 - .35 * lap) * (1 - .55 * gap) * (1 + .07 * np.exp(-f / .03))
    height = .011 * (1 - f) + .00025 * grain - .002 * gap
    write("siding", tone, .52 + .06 * noise(8, 8, 3) + .1 * gap, height, 2.0)


def shingles():
    """Asphalt roof shingles: rows of 15 cm, tabs of random widths, some raised. 2.4 x 2.4 m."""
    rows = 16
    f = Y * rows - np.floor(Y * rows)
    tone, raised, edge = (np.zeros((N, N), np.float32) for _ in range(3))
    for r in range(rows):
        lo, hi = r * N // rows, (r + 1) * N // rows
        start = int(rng.integers(0, 200))
        x, k = start, 0
        while x < start + N:
            w = int(rng.uniform(.10, .30) / 2.4 * N)
            if start + N - x - w < 90:
                w = start + N - x
            idx = np.arange(x, x + w) % N
            tone[lo:hi, idx] = rng.uniform(.78, 1.2)
            raised[lo:hi, idx] = k % 2
            edge[lo:hi, np.arange(x - 2, x + 3) % N] = 1
            x += w
            k += 1
    grit = rng.normal(0, 1, (N, N)).astype(np.float32)
    grit = np.clip((grit + np.roll(grit, 1, 0) + np.roll(grit, 1, 1)) / 1.7, -2, 2)
    tone *= .19 * (1 + .22 * grit + .10 * noise(5, 5, 4))
    under = np.clip((f - .90) / .10, 0, 1)
    tone *= (1 - .55 * under ** 1.5) * (1 - .35 * edge * (f < .9)) * (1 + .12 * np.exp(-f / .05))
    write("shingles", tone, np.full((N, N), .92), .006 * (1 - f) + .003 * raised + .0005 * grit, 2.4)


def corrugated():
    """Painted steel sheets with a rib every 20 cm. 2 x 2 m."""
    f = X * 10 - np.floor(X * 10)
    up = np.clip((f - .10) / .12, 0, 1) * np.clip((.62 - f) / .12, 0, 1)        # flat top, slanted sides
    up = up * up * (3 - 2 * up)
    dirt = noise(24, 2, 4)
    tone = .50 * (1 + .05 * noise(3, 3, 4) + .06 * dirt) * (.84 + .16 * up)
    seam = (np.abs(Y - .5) * 2.0 < .0035).astype(np.float32)      # one sheet ends, the next begins
    below = np.clip(1 - (.5 - Y) * 2.0 / .05, 0, 1) * (Y < .5)
    tone *= (1 - .5 * seam) * (1 - .22 * below)
    height = .032 * up
    for cx in np.arange(10) / 10 + .036:            # screws in the middle of the ribs
        for cy in (.03, .47, .53, .97):
            d = np.hypot((X - cx) * 2.0, (Y - cy) * 2.0)
            tone[d < .009] = .33
            tone[(d >= .009) & (d < .012)] *= .6
            height += .003 * np.clip(1 - d / .009, 0, 1) ** .5
    write("corrugated", tone, .42 + .08 * dirt, height, 2.0)


def grass():
    """The lawn: a CC0 texture from ambientCG, darker and less green than it comes. 1.6 x 1.6 m."""
    def load(kind):
        img = bpy.data.images.load(os.path.join(GRASS, "Grass005_2K-JPG_%s.jpg" % kind))
        px = np.empty(N * N * 4, np.float32)
        img.pixels.foreach_get(px)
        return px.reshape(N, N, 4)
    c = load("Color")[..., :3]
    lin = np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    grey = lin.mean(axis=2, keepdims=True)
    lin = (grey + (lin - grey) * .72) * np.array([.52, .43, .62]) * (.45 + .55 * load("AmbientOcclusion")[..., :1])
    print("MEAN grass", lin.reshape(-1, 3).mean(axis=0).round(3))
    save(np.dstack([to_srgb(lin), np.full((N, N), .88)]), "grass_color.webp")
    n = load("NormalGL")
    n[..., 3] = 1
    save(n, "grass_normal.webp")


bpy.ops.wm.read_homefile(use_empty=True)
os.makedirs(OUT, exist_ok=True)
siding()
shingles()
corrugated()
if GRASS != "-":
    grass()
