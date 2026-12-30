"""Names on buildings in real typefaces, for the scripts of the famous buildings: neon scripts, gilded capitals, painted boards and cloth.

`fronts.letters` draws plain capitals out of strokes, which is right for letters cut in stone. What a store, a hotel or a café wears has a shape of its own: `word` draws a line of it, `bent` one that goes around a corner.
The outlines come from fonts of Google Fonts under the SIL Open Font License (docs/CREDITS.md), the nearest to what photos show: no logo is traced. They are downloaded once to raw/fonts, at a fixed version, and are no part of the game.

Try one: python lettering.py out.png besley "GALERIES LAFAYETTE" pacifico "Café de Flore"
"""
import functools
import os
import sys
import urllib.request

import numpy as np
import shapely
from PIL import Image, ImageDraw, ImageFont
from shapely import affinity

import sources

VERSION = "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/"
#         file, weight if the font has several
FONTS = {
    "besley": ("besley/Besley%5Bwght%5D.ttf", 800),             # a wide Clarendon: the Galeries Lafayette
    "cinzel": ("cinzel/Cinzel%5Bwght%5D.ttf", 600),             # Roman capitals
    "jost": ("jost/Jost%5Bwght%5D.ttf", 600),                   # geometric capitals of the 1920s and 1930s
    "jost_light": ("jost/Jost%5Bwght%5D.ttf", 400),
    "archivo": ("archivoblack/ArchivoBlack-Regular.ttf", None), # heavy letters without serifs
    "playfair": ("playfairdisplaysc/PlayfairDisplaySC-Bold.ttf", None),
    "pacifico": ("pacifico/Pacifico-Regular.ttf", None),        # round tubes of neon
    "norican": ("norican/Norican-Regular.ttf", None),           # a pen with thick and thin
    "niconne": ("niconne/Niconne-Regular.ttf", None),
}
TALL = 180                                                      # pixels of a capital H when an outline is traced
EVEN = .7                                                       # how far a corner may lie off the outline (pixels)
FINE = .01                                                      # and how far on the finished sign (m): small letters get fewer corners


@functools.lru_cache(None)
def font(name):
    """The font at the size where an H is TALL pixels high, and the height of its foot below the top of the picture."""
    file, weight = FONTS[name]
    path = os.path.join(sources.RAW, "fonts", os.path.basename(file).replace("%5B", "[").replace("%5D", "]"))
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(VERSION + file, headers={"User-Agent": "landmark-lab/1.0"}), timeout=60) as r:
            said = r.read()
        with open(path + ".part", "wb") as f:
            f.write(said)
        os.replace(path + ".part", path)

    def at(size):
        f = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.BASIC)
        if weight:
            f.set_variation_by_axes([weight])
        return f
    _, top, _, foot = at(1000).getbbox("H", anchor="ls")
    return at(round(1000 * TALL / (foot - top)))


def traced(a):
    """The outline of what is brighter than half, between the pixels: a shape in pixels, y upwards."""
    a = np.pad(a.astype(float) / 255 - .5, 1, constant_values=-.5)
    a[a == 0] = 1e-6
    h, w = a.shape
    inside = a > 0
    y, x = np.mgrid[0:h, 0:w]
    level = np.stack([x[:, :-1] + a[:, :-1] / np.where(inside[:, :-1] != inside[:, 1:], a[:, :-1] - a[:, 1:], 1), y[:, :-1]], axis=-1)       # where it crosses each side of the grid
    upright = np.stack([x[:-1], y[:-1] + a[:-1] / np.where(inside[:-1] != inside[1:], a[:-1] - a[1:], 1)], axis=-1)
    sides = [level[:-1], upright[:, 1:], level[1:], upright[:, :-1]]                                                                          # of a cell: above, right, below, left
    crossed = [inside[:-1, :-1] != inside[:-1, 1:], inside[:-1, 1:] != inside[1:, 1:], inside[1:, :-1] != inside[1:, 1:], inside[:-1, :-1] != inside[1:, :-1]]
    n = sum(c.astype(int) for c in crossed)
    lines = []
    for i in range(4):
        for j in range(i + 1, 4):
            k = (n == 2) & crossed[i] & crossed[j]
            lines.append(np.stack([sides[i][k], sides[j][k]], axis=1))
    for i, j in ((0, 3), (1, 2)):                                                                                                             # two corners that only touch stay apart
        lines.append(np.stack([sides[i][n == 4], sides[j][n == 4]], axis=1))
    parts = []
    for g in shapely.get_parts(shapely.polygonize(shapely.linestrings(np.concatenate(lines)))):
        p = g.representative_point()
        if inside[min(int(round(p.y)), h - 1), min(int(round(p.x)), w - 1)]:
            parts.append(g)
    return affinity.scale(shapely.union_all(parts), 1, -1, origin=(0, 0))


@functools.lru_cache(None)
def outline(name, text):
    """A piece of text, its foot on y = 0 and its start at x = 0, in heights of a capital."""
    f = font(name)
    x0, y0, x1, y1 = f.getbbox(text, anchor="ls")
    if x1 <= x0 or y1 <= y0:
        return shapely.Polygon()
    im = Image.new("L", (x1 - x0 + 4, y1 - y0 + 4))
    ImageDraw.Draw(im).text((2 - x0, 2 - y0), text, font=f, fill=255, anchor="ls")
    g = traced(np.array(im)).simplify(EVEN)
    return affinity.affine_transform(g, [1 / TALL, 0, 0, 1 / TALL, (x0 - 3) / TALL, (3 - y0) / TALL])


def advance(name, text):
    return font(name).getlength(text) / TALL


def line(name, text, high, wide=1.0, gap=0.0):
    """The letters of a line and where the middle of each lies, around x = 0. gap: more room between them, as a share of the height."""
    out, x = [], 0.0
    for i, c in enumerate(text):
        at = advance(name, text[:i + 1]) - advance(name, c) + gap * i
        if c != " ":
            g = outline(name, c)
            x0, _, x1, _ = g.bounds
            out.append((at + (x0 + x1) / 2, affinity.translate(g, -(x0 + x1) / 2)))
        x = at + advance(name, c)
    if high * EVEN / TALL < FINE:
        out = [(c, g.simplify(FINE / high)) for c, g in out]
    first, last = out[0], out[-1]
    a, b = first[0] + first[1].bounds[0], last[0] + last[1].bounds[2]
    return [((c - (a + b) / 2) * high * wide, affinity.scale(g, high * wide, high, origin=(0, 0))) for c, g in out]


def shape(name, text, x, y, high, wide=1.0, gap=0.0):
    """A line of text as one flat shape: its middle at x, its foot at y."""
    return shapely.union_all([affinity.translate(g, x + c, y) for c, g in line(name, text, high, wide, gap)])


def length(name, text, high, wide=1.0, gap=0.0):
    q = line(name, text, high, wide, gap)
    return q[-1][0] + q[-1][1].bounds[2] - q[0][0] - q[0][1].bounds[0]


def word(m, F, name, text, x, y, high, z=0.0, out=.08, finish=0, wide=1.0, gap=0.0, back=False, sides=True, fit=None, lean=0.0):
    """A line on a board: its middle at x, the foot of its letters at y, capitals `high` metres. fit: no longer than this, or it is drawn narrower. lean: upwards to the right (degrees)."""
    if fit:
        wide = min(wide, wide * fit / length(name, text, high, wide, gap))
    g = shape(name, text, x, y, high, wide, gap)
    if lean:
        g = affinity.rotate(g, lean, origin=(x, y))
    m.relief(F, g, z, z + out, finish, back=back, sides=sides)
    return g


def down(m, F, name, text, x, y, high, z=0.0, out=.08, finish=0, step=1.25, back=False):
    """One letter below the other; y: the foot of the first."""
    for i, c in enumerate(text):
        if c != " ":
            m.relief(F, affinity.translate(line(name, c, high)[0][1], x, y - i * step * high), z, z + out, finish, back=back)


def bent(m, frame, name, text, y, high, z=0.0, out=.08, finish=0, wide=1.0, gap=0.0, back=False, fit=None):
    """A line around a corner or a dome. frame(s): the board that stands s metres to the right of the middle of the line; each letter gets one of its own."""
    if fit:
        wide = min(wide, wide * fit / length(name, text, high, wide, gap))
    for c, g in line(name, text, high, wide, gap):
        m.relief(frame(c), affinity.translate(g, 0, y), z, z + out, finish, back=back)


def along(walls, middle=.5):
    """For `bent`: boards along a line of walls (the street on its right), as `churches.between` has them. middle: where the middle of the text lies, as a share of its length."""
    from churches import between
    p = np.array(walls, float)
    l = np.hypot(*np.diff(p, axis=0).T)
    start = np.concatenate([[0], np.cumsum(l)])

    def frame(s):
        s = s + middle * start[-1]
        k = int(np.clip(np.searchsorted(start, s) - 1, 0, len(l) - 1))
        F, _ = between(p[k], p[k + 1])
        return F.moved(x=s - start[k] - l[k] / 2)
    return frame


def around(c, r, middle, n=0, turn=0.0):
    """For `bent`: boards along a round wall. c: its centre, r: its radius, middle: the direction of the middle of the line (degrees from u to v). n, turn: a wall of n flat sides, its first corner at that angle (rad)."""
    a = np.radians(middle)
    if n:                                                       # start opposite, at a corner, so that the middle is not where the ring closes
        k = np.round((a - np.pi - turn) / (2 * np.pi / n))
        t = turn + (k + np.arange(n + 1)) * 2 * np.pi / n
        share = (a - t[0]) / (2 * np.pi)
    else:
        t, share = a - np.pi + np.arange(97) * 2 * np.pi / 96, .5
    return along(np.column_stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)]), share)


def stand(m, F, name, text, x, y, high, out=.22, finish=0, foot=.5, wide=1.0, gap=0.0, frame=None, step=2.6):
    """Letters that stand on a roof, on a frame of iron. y: the roof, foot: how far above it the letters begin."""
    import notre_dame as ND
    from monuments_south import bars
    iron = ND.IRON if frame is None else frame
    word(m, F, name, text, x, y + foot, high, 0, out, finish, wide, gap, back=True)
    l = length(name, text, high, wide, gap)
    for h in (foot - .06, foot + high * .55):
        m.block(F, x - l / 2, x + l / 2, y + h - .05, y + h + .05, -.14, -.04, iron)
    n = max(int(round(l / step)), 1)
    q = np.linspace(x - l / 2 + .15, x + l / 2 - .15, n + 1)
    top, back = foot + high * .55, -max(high * .55, .8)
    ends = lambda y_, z_: F.at(np.column_stack([q, np.full(n + 1, y_)]), np.full(n + 1, z_))
    bars(m, ends(y - .2, -.09), ends(y + top, -.09), .045, iron)
    bars(m, ends(y - .2, back), ends(y + top, -.12), .04, iron)


def on_roof(m, shape, y, name, text, high, towards, finish=0, inset=.8, foot=.5, wide=1.0, gap=.1):
    """`stand` above the outer walls of a tower that look best towards some directions (degrees from u to v). y: the height of its roof."""
    from churches import between
    c = np.array(shapely.geometry.polygon.orient(shape.simplify(.5), 1.0).exterior.coords)
    walls = [between(a, b) for a, b in zip(c[:-1], c[1:]) if np.hypot(*(b - a)) > .5]
    for t in towards:
        d = np.array([np.cos(np.radians(t)), np.sin(np.radians(t)), 0])
        F, l = max(walls, key=lambda q: q[1] * max(q[0].n @ d, 0) ** 4)
        stand(m, F.moved(z=-inset), name, text, 0, y, high, finish=finish, foot=foot, wide=min(wide, (l - .5) / length(name, text, high, 1, gap)), gap=gap)


def on_edge(m, line, out, y, name, texts, high, finish, z=.015, wide=1.0, gap=0.0, thick=.012, share=.86):
    """Words on the hanging strip of a canopy along walls: one text (or None, or several side by side) for each piece of the line. out: how far the strip hangs before the walls, y: the foot of the letters."""
    from churches import between
    from famous_cafes import outside
    q = outside(line, out)
    for a, b, t in zip(q[:-1], q[1:], texts):
        t = [t] if isinstance(t, str) else t or []
        F, l = between(a, b)
        for i, one in enumerate(t):
            word(m, F, name, one, -l / 2 + (i + .5) * l / len(t), y, high, z, thick, finish, wide, gap, sides=False, fit=l / len(t) * share)


if __name__ == "__main__":
    out, *q = sys.argv[1:]
    rows = list(zip(q[::2], q[1::2]))
    s = 90
    im = Image.new("RGB", (1500, int(s * 2.2) * len(rows)), "white")
    d = ImageDraw.Draw(im)
    for i, (name, text) in enumerate(rows):
        g = shape(name, text, 0, 0, s)
        n = 0
        for p in shapely.get_parts(affinity.translate(g, 20 - g.bounds[0], 0)):
            n += len(p.exterior.coords) + sum(len(r.coords) for r in p.interiors)
            foot = int(s * 2.2) * i + s * 1.5
            d.polygon([(x, foot - y) for x, y in p.exterior.coords], fill="black")
            for r in p.interiors:
                d.polygon([(x, foot - y) for x, y in r.coords], fill="white")
        print("%s %s: %d corners, %.1f times as long as high" % (name, text, n, length(name, text, 1)))
    im.save(out)
