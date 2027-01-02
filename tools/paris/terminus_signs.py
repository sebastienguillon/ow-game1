"""What one reads in the main stations of the railway, and the painting over the ticket windows of the Gare de Lyon: assets/trains/terminus_signs.png, in ten seconds.

    python terminus_signs.py            (then import the picture)

One picture with everything in cells (`CELLS`): gare_de_lyon.py asks `cell` where each lies. White letters on dark blue or black, as in the photos of 1980 to 1985 (research folder, Railway/Gare de Lyon).
The painting is ours, not that of the station, which is by other hands and still protected: the way from Paris to Menton as the PLM's posters liked to show it, in four pieces of 18.7 m.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import station_signs as SI  # noqa: E402

WIDE, HIGH = 4096, 2048
PAINT = (4096, 232)                              # One piece of the painting.
NAVY, BLACK, WHITE, CREAM, YELLOW = (20, 34, 74), (16, 16, 17), (238, 238, 230), (232, 222, 190), (246, 206, 60)
OUT = os.path.join(HERE, "..", "..", "assets", "trains", "terminus_signs.png")

# name: (width, height) in pixels; what is on it follows from `draw`.
SIZES = {**{"painting %d" % i: PAINT for i in range(4)},
    **{"voie " + k: (252, 200) for k in "C D E F G H I J K L M 1 3 5 7 9 11 13 15".split()},
    **{k: (752, 120) for k in ("journaux", "tabac", "fleurs", "confiserie", "change", "buffet")}, **{k: (376, 156) for k in ("billets", "reservations", "banlieue")},
    "quais": (752, 92), "train bleu": (752, 236), "tgv": (360, 480), "corail": (360, 480), "menton": (360, 480), "sernam": (360, 480), "sortie": (376, 92), "metro": (376, 92)}


def layout():
    """Where each lies: rows of cells, the widest first."""
    out, x, y, row = {}, 0, 0, 0
    for name, (w, h) in sorted(SIZES.items(), key=lambda t: (-t[1][1] if t[1][0] < WIDE else -9999, t[0])):
        if x + w > WIDE:
            x, y, row = 0, y + row + 8, 0
        out[name] = (x, y, w, h)
        x, row = x + w + 8, max(row, h)
    if y + row > HIGH:
        raise SystemExit("The signs need more room: %d rows" % (y + row))
    return out


CELLS = layout()


def cell(name):
    """(left, top, right, bottom) in the picture, 0 to 1."""
    x, y, w, h = CELLS[name]
    return ((x + 1) / WIDE, (y + 1) / HIGH, (x + w - 1) / WIDE, (y + h - 1) / HIGH)


# --- The painting ------------------------------------------------------------------------------------------------------

def hills(n, seed, rough, scale):
    """A skyline, 0 to 1."""
    r = np.random.default_rng(seed)
    y = np.zeros(n)
    for k in range(6):
        s = scale / 2 ** k
        y += ndimage.zoom(r.random(int(n / s) + 4), (n + s * 3) / (int(n / s) + 4), order=3)[:n] * rough ** k
    return (y - y.min()) / (y.max() - y.min())


def layer(a, top, color, light, seed):
    """Everything below the line `top` in this colour, in strokes of the brush."""
    h, w, _ = a.shape
    r = np.random.default_rng(seed)
    strokes = ndimage.gaussian_filter(r.standard_normal((h, w)), (2.2, 9)) * 8
    y = np.arange(h)[:, None]
    k = np.clip((y - top[None]) / 1.5 + .5, 0, 1)[..., None]
    deep = np.clip((y - top[None]) / (h * .5), 0, 1)[..., None]
    tone = np.array(color) * (1 - deep) + np.array(light) * deep
    a[:] = a * (1 - k) + k * tone * (1 + .11 * strokes[..., None])


def sky(h, w, high, low, seed):
    y = np.linspace(0, 1, h)[:, None, None]
    a = np.array(high) * (1 - y) + np.array(low) * y
    a = np.repeat(a, w, axis=1)
    r = np.random.default_rng(seed)
    c = ndimage.gaussian_filter(r.standard_normal((h, w)), (9, 60)) * 42
    c = np.clip(c - .35, 0, 1)[..., None] * np.clip(1.3 - 1.4 * y, 0, 1)
    return a * (1 - .7 * c) + .7 * c * np.array((1.0, .96, .88))


def buildings(d, x, foot, names, s=1.0):
    """Small houses in a row: [(width, height)...] from left to right."""
    for w, h, wall, roof in names:
        w, h = w * s, h * s
        d.rectangle([x, foot - h, x + w, foot], fill=wall)
        d.polygon([(x - 1, foot - h), (x + w * .5, foot - h - w * .34), (x + w + 1, foot - h)], fill=roof)
        d.rectangle([x + w * .62, foot - h, x + w, foot], fill=tuple(int(c * .82) for c in wall))
        for i in range(int(w // 9)):
            for j in range(int(h // 12)):
                d.rectangle([x + 4 + i * 9, foot - h + 5 + j * 12, x + 7 + i * 9, foot - h + 10 + j * 12], fill=(92, 84, 86))
        x += w * 1.02
    return x


def village(d, x, foot, n, seed, warm=True, s=1.0):
    r = np.random.default_rng(seed)
    walls = [(236, 214, 170), (226, 190, 142), (240, 226, 196), (214, 170, 128)] if warm else [(226, 220, 204), (206, 200, 188), (238, 232, 216)]
    roofs = [(196, 98, 62), (176, 84, 58)] if warm else [(92, 98, 116), (78, 84, 100)]
    return buildings(d, x, foot, [(r.integers(16, 34), r.integers(20, 46), walls[r.integers(len(walls))], roofs[r.integers(len(roofs))]) for _ in range(n)], s)


def tower(d, x, foot, w, h, wall, cap, spire):
    d.rectangle([x - w / 2, foot - h, x + w / 2, foot], fill=wall)
    d.rectangle([x + w * .12, foot - h, x + w / 2, foot], fill=tuple(int(c * .8) for c in wall))
    if spire:
        d.polygon([(x - w / 2, foot - h), (x, foot - h - spire), (x + w / 2, foot - h)], fill=cap)


def cypress(d, x, foot, h):
    d.ellipse([x - h * .11, foot - h, x + h * .11, foot + 2], fill=(38, 62, 44))
    d.ellipse([x, foot - h * .94, x + h * .10, foot], fill=(28, 46, 36))


def palm(d, x, foot, h, lean=.1):
    d.line([(x, foot), (x + h * lean, foot - h)], fill=(120, 92, 62), width=5)
    for i in range(11):
        a = math.pi * (i / 10) * 1.2 - .3
        t = np.linspace(0, 1, 7)
        q = [(x + h * lean + math.cos(a) * 44 * s, foot - h - math.sin(a) * 30 * s + 34 * s * s) for s in t]
        d.line(q, fill=(52, 92, 52) if i % 2 else (78, 118, 60), width=5)


def tree(d, x, foot, r, color=(70, 96, 52)):
    d.line([(x, foot), (x, foot - r)], fill=(74, 54, 40), width=4)
    for dx, dy, k in ((-.5, 1.1, .7), (.5, 1.15, .7), (0, 1.5, .85)):
        d.ellipse([x + dx * r - k * r, foot - dy * r - k * r * .8, x + dx * r + k * r, foot - dy * r + k * r * .8], fill=color)
    d.ellipse([x - .1 * r, foot - 2.1 * r, x + .8 * r, foot - 1.3 * r], fill=tuple(min(255, int(c * 1.25)) for c in color))


def arches(d, x0, x1, foot, high, n, color, two=False):
    d.rectangle([x0, foot - high, x1, foot], fill=color)
    w = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + i * w + w * .13, x0 + (i + 1) * w - w * .13
        y = foot - high * (.5 if two else .84)
        b = min(b, a + 1.8 * (foot - y))
        d.rectangle([a, y + (b - a) / 2, b, foot], fill=tuple(int(c * .62) for c in color))
        d.pieslice([a, y, b, y + (b - a)], 180, 360, fill=tuple(int(c * .62) for c in color))
        if two:
            for k in (0, 1):
                p, q = a + k * (b - a) * .55, a + k * (b - a) * .55 + (b - a) * .42
                d.pieslice([p, foot - high * .93, q, foot - high * .93 + (q - p)], 180, 360, fill=tuple(int(c * .62) for c in color))
                d.rectangle([p, foot - high * .93 + (q - p) / 2, q, max(foot - high * .58, foot - high * .93 + (q - p) / 2)], fill=tuple(int(c * .62) for c in color))


def painting():
    """Four pieces from left to right, painted twice as large."""
    w, h = PAINT[0] * 4, PAINT[1] * 2
    a = sky(h, w, (.42, .58, .74), (.94, .84, .64), 5)
    x = np.linspace(0, 1, w)
    south = np.clip((x - .45) / .3, 0, 1)
    mix = lambda p, q: np.array(p)[None] * (1 - south[:, None]) + np.array(q)[None] * south[:, None]
    # Far ranges: low in the north, the Alps behind Lyon, bare rock in the south.
    far = .62 - .10 * hills(w, 1, .5, 900) - .30 * np.exp(-((x - .46) / .09) ** 2) * (.5 + .5 * hills(w, 2, .62, 260)) - .24 * np.clip((x - .72) / .1, 0, 1) * (.4 + .6 * hills(w, 3, .55, 500))
    layer(a, far * h, (.56, .60, .72), (.70, .70, .72), 11)
    near = .74 - .16 * hills(w, 4, .5, 620) * (1 - .3 * south)
    top = near * h
    layer(a, top, (.44, .54, .34), (.62, .64, .40), 12)
    sea = np.where(x > .735, .70 + .0 * x, 9)
    layer(a, np.where(x > .735, sea * h, h + 9), (.20, .46, .62), (.16, .36, .56), 13)
    river = np.full(w, h + 9.0)
    river[(x > .02) & (x < .155)] = .80 * h
    river[(x > .33) & (x < .42)] = .82 * h
    river[(x > .50) & (x < .585)] = .84 * h
    layer(a, river, (.46, .58, .62), (.40, .52, .58), 14)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    at = lambda s: s * w
    # Paris: the quays, a bridge, the cathedral.
    foot = .81 * h
    xx = at(.022)
    village(d, xx, foot, 24, 21, False, 1.5)
    c = at(.088)
    stone = (214, 202, 176)
    d.rectangle([c - 20, foot - 92, c + 190, foot], fill=(200, 188, 164))
    d.polygon([(c - 10, foot - 92), (c + 10, foot - 128), (c + 180, foot - 128), (c + 190, foot - 92)], fill=(92, 104, 120))
    d.line([(c + 96, foot - 128), (c + 96, foot - 210)], fill=(84, 94, 110), width=7)
    for k in (-62, 6):
        tower(d, c + k, foot, 52, 176, stone, stone, 0)
        d.rectangle([c + k - 9, foot - 168, c + k - 2, foot - 120], fill=(96, 86, 84))
        d.rectangle([c + k + 5, foot - 168, c + k + 12, foot - 120], fill=(80, 72, 74))
    d.ellipse([c - 42, foot - 112, c - 12, foot - 82], fill=(96, 86, 104))
    d.rectangle([c - 90, foot - 2, c + 210, foot + 10], fill=(168, 158, 140))
    arches(d, at(.108), at(.150), foot + 34, 46, 5, (206, 194, 168))
    for k in range(9):
        tree(d, at(.022 + .0065 * k), foot + 6, 20, (92, 108, 60))
    # Fontainebleau's forest, the vines of Burgundy, Dijon.
    for k in range(70):
        u = .158 + .05 * ((k * .618) % 1)
        tree(d, at(u), (.80 + .12 * ((k * .381) % 1)) * h, 26 + 10 * ((k * .27) % 1), (88, 92 + k % 3 * 10, 44))
    for k in range(26):
        y0 = .76 * h + k * 4.2
        for j in range(90):
            px = at(.214) + j * 15 + (k % 2) * 7 + k * 5
            d.ellipse([px, y0, px + 10, y0 + 7], fill=((96, 124, 58), (126, 140, 62), (150, 120, 58))[(j + k) % 3])
    xx = village(d, at(.268), .79 * h, 22, 22, False, 1.35)
    tower(d, at(.283), .79 * h, 24, 120, (206, 192, 166), (84, 92, 110), 88)
    tower(d, at(.297), .79 * h, 34, 140, (212, 200, 176), (84, 92, 110), 20)
    # Lyon: the basilica on its hill, the Saône with its bridges.
    c = at(.372)
    top_ = np.column_stack([np.linspace(at(.325), at(.43), 60), .80 * h - 120 * np.sin(np.linspace(0, math.pi, 60)) ** .8])
    d.polygon([*map(tuple, top_), (at(.43), .82 * h), (at(.325), .82 * h)], fill=(104, 124, 84))
    d.rectangle([c - 40, .80 * h - 190, c + 62, .80 * h - 116], fill=(238, 232, 220))
    for k in (-40, -12, 34, 62):
        tower(d, c + k, .80 * h - 116, 15, 96, (244, 238, 226), (230, 222, 206), 8)
    village(d, at(.328), .815 * h, 46, 23, True, 1.4)
    arches(d, at(.345), at(.402), .87 * h, 34, 9, (210, 198, 176))
    for k in range(5):
        tree(d, at(.325 + k * .004), .90 * h, 22)
    # The Rhône down to Avignon: poplars, the palace, the broken bridge.
    for k in range(34):
        cypress(d, at(.437 + k * .0021), (.84 + .03 * ((k * .381) % 1)) * h, 74 + 22 * ((k * .618) % 1))
    c, foot = at(.543), .82 * h
    d.polygon([(c - 260, foot + 6), (c - 180, foot - 44), (c + 210, foot - 52), (c + 300, foot + 6)], fill=(190, 170, 128))
    for x0, x1, high in ((-190, -120, 120), (-120, 30, 92), (30, 92, 134), (92, 190, 104)):
        d.rectangle([c + x0, foot - 40 - high, c + x1, foot - 30], fill=(230, 204, 150))
        d.rectangle([c + x0 + (x1 - x0) * .7, foot - 40 - high, c + x1, foot - 30], fill=(204, 174, 124))
        for k in range(int((x1 - x0) // 14)):
            d.rectangle([c + x0 + k * 14, foot - 50 - high, c + x0 + k * 14 + 8, foot - 40 - high], fill=(230, 204, 150))
            d.rectangle([c + x0 + k * 14 + 3, foot - 30 - high, c + x0 + k * 14 + 7, foot - 60], fill=(176, 146, 104))
    arches(d, at(.507), at(.531), .90 * h, 42, 4, (224, 204, 160))
    d.rectangle([at(.5285), .90 * h - 74, at(.531), .90 * h - 40], fill=(226, 206, 164))
    # The Pont du Gard, olives and lavender.
    arches(d, at(.592), at(.650), .84 * h, 128, 9, (226, 190, 130), True)
    for k in range(26):
        tree(d, at(.588 + .003 * k), (.90 + .05 * ((k * .618) % 1)) * h, 20, (128, 140, 104))
    for k in range(14):
        y0 = .87 * h + k * 4.4
        d.line([(at(.655) + k * 9, y0), (at(.700) - k * 3, y0 - 4)], fill=(136, 112, 168) if k % 2 else (112, 124, 84), width=4)
    # Marseille: the church on its rock over the old harbour, with sails.
    c = at(.716)
    d.polygon([(c - 210, .80 * h), (c - 60, .50 * h), (c + 50, .49 * h), (c + 190, .80 * h)], fill=(208, 190, 152))
    d.rectangle([c - 34, .49 * h - 52, c + 44, .50 * h + 4], fill=(232, 220, 196))
    for k in range(7):
        d.rectangle([c - 34 + k * 12, .49 * h - 52, c - 29 + k * 12, .50 * h + 4], fill=(150, 130, 118))
    tower(d, c - 30, .50 * h, 20, 112, (236, 226, 204), (214, 176, 70), 14)
    village(d, at(.690), .80 * h, 50, 24, True, 1.5)
    for k in range(13):
        px, py = at(.742 + .0052 * k), (.79 + .07 * ((k * .618) % 1)) * h
        d.polygon([(px, py), (px + 34, py), (px + 27, py + 8), (px + 6, py + 8)], fill=((180, 60, 44), (60, 92, 130), (226, 216, 190))[k % 3])
        d.polygon([(px + 15, py - 52), (px + 15, py - 3), (px + 38, py - 6)], fill=(246, 238, 216))
        d.polygon([(px + 12, py - 46), (px + 12, py - 3), (px - 4, py - 5)], fill=(226, 202, 160))
    # The red rocks of the Esterel with a train on a viaduct, and the bays as far as Menton.
    rock = [(at(.812), .86 * h), (at(.818), .60 * h), (at(.828), .47 * h), (at(.838), .56 * h), (at(.848), .44 * h), (at(.862), .62 * h), (at(.874), .84 * h)]
    d.polygon(rock, fill=(196, 104, 66))
    d.polygon([(x0 + 26, y0 + 30) for x0, y0 in rock], fill=(164, 78, 54))
    arches(d, at(.822), at(.874), .80 * h, 52, 9, (226, 198, 156))
    px = at(.828)
    for k in range(7):
        d.rectangle([px + k * 74, .80 * h - 76, px + k * 74 + 70, .80 * h - 55], fill=(40, 66, 122))
        d.rectangle([px + k * 74 + 6, .80 * h - 71, px + k * 74 + 64, .80 * h - 64], fill=(236, 220, 168))
    for s0, s1, high in ((.876, .935, .52), (.930, 1.02, .46)):
        t = np.linspace(0, 1, 50)
        y = .84 * h - (.84 - high) * h * np.sin(np.pi * np.clip(t * .8 + .1, 0, 1)) * (.75 + .25 * hills(50, int(s0 * 1000), .6, 14))
        d.polygon([*zip(at(s0) + (at(s1) - at(s0)) * t, y), (at(s1), .86 * h), (at(s0), .86 * h)], fill=(132, 136, 96))
    village(d, at(.882), .83 * h, 34, 25, True, 1.35)
    village(d, at(.944), .83 * h, 44, 26, True, 1.5)
    tower(d, at(.968), .80 * h, 24, 150, (238, 206, 150), (206, 120, 70), 30)
    d.rectangle([at(.876), .83 * h, w, .845 * h], fill=(226, 206, 166))
    for k in range(13):
        palm(d, at(.882 + .0092 * k), .99 * h, 96 + 24 * ((k * .618) % 1), .12 * (-1) ** k)
    for k in range(40):
        px, py = at(.945 + .0014 * k), (.93 + .05 * ((k * .618) % 1)) * h
        d.ellipse([px - 14, py - 12, px + 14, py + 10], fill=(60, 92, 48))
        d.ellipse([px - 4, py - 5, px + 3, py + 2], fill=(244, 196, 50))
    # Put it together as paint on canvas: soft edges, strokes, a warm varnish.
    im = im.filter(ImageFilter.ModeFilter(5)).filter(ImageFilter.GaussianBlur(1.1))
    a = np.asarray(im).astype(float) / 255
    r = np.random.default_rng(8)
    grain = ndimage.gaussian_filter(r.standard_normal(a.shape[:2]), (1.0, 4.0)) * 3
    a = a * (1 + .045 * grain[..., None]) * np.array((1.0, .955, .84))
    a = .06 + .88 * a
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((PAINT[0] * 4, PAINT[1]), Image.LANCZOS)
    return [im.crop((i * PAINT[0], 0, (i + 1) * PAINT[0], PAINT[1])) for i in range(4)]


# --- The signs ------------------------------------------------------------------------------------------------------------

def posters():
    w, h = SIZES["tgv"]
    out = {}
    c = SI.Cell(w, h, (238, 118, 36))
    for i in range(12):
        c.box(0, 150 + i * 13, w, 151 + i * 13 + i * .6, (250, 178, 98))
    c.shape([(14, 322), (84, 262), (132, 238), (360, 226), (360, 356), (28, 356)], (214, 66, 24))
    c.shape([(104, 258), (138, 244), (170, 243), (162, 276), (92, 280)], (24, 26, 32))
    c.shape([(14, 322), (360, 300), (360, 318), (20, 334)], (238, 238, 232))
    c.shape([(206, 246), (360, 238), (360, 262), (206, 268)], (60, 62, 66))
    c.box(0, 356, w, 364, (58, 52, 48))
    c.text(w / 2, 50, "Paris-Lyon", 58, WHITE, SI.FJALLA, w - 30)
    c.text(w / 2, 112, "2 heures", 66, WHITE, SI.FJALLA, w - 30)
    c.text(24, 420, "TGV", 74, WHITE, SI.FJALLA, anchor="lm", spread=.04)
    c.text(w - 22, 422, "SNCF", 44, WHITE, SI.FJALLA, anchor="rm")
    out["tgv"] = c
    c = SI.Cell(w, h, (232, 230, 220))
    c.box(0, 150, w, 330, (120, 160, 190))
    c.shape([(0, 330), (0, 270), (90, 236), (200, 262), (360, 220), (360, 330)], (112, 142, 84))
    c.box(0, 262, w, 320, (186, 188, 186))
    c.box(0, 284, w, 290, (236, 110, 40))
    c.box(0, 268, w, 276, (70, 74, 80))
    for x in range(8, 360, 44):
        c.box(x, 266, x + 34, 282, (44, 48, 56))
    c.text(w / 2, 58, "Corail", 92, (236, 110, 40), SI.FJALLA, w - 40)
    c.text(w / 2, 122, "le confort pour tous", 34, (40, 42, 50), SI.BOLD, w - 40)
    c.text(w / 2, 384, "Climatisé, silencieux,", 30, (40, 42, 50), SI.MEDIUM, w - 40)
    c.text(w / 2, 420, "sans supplément.", 30, (40, 42, 50), SI.MEDIUM, w - 40)
    c.text(w - 20, 456, "SNCF", 32, (40, 42, 50), SI.FJALLA, anchor="rm")
    out["corail"] = c
    c = SI.Cell(w, h, (64, 140, 186))
    c.disc(266, 110, 46, (250, 214, 90))
    c.shape([(0, 300), (70, 180), (130, 230), (210, 150), (300, 240), (360, 200), (360, 340), (0, 340)], (150, 128, 140))
    c.box(0, 300, w, 400, (30, 96, 150))
    c.shape([(0, 400), (0, 336), (120, 352), (240, 380), (360, 372), (360, 400)], (226, 196, 140))
    for i in range(9):
        c.box(14 + i * 20, 316 - i % 3 * 10, 32 + i * 20, 346, ((238, 206, 150), (226, 170, 116), (244, 226, 190))[i % 3])
    c.text(w / 2, 46, "Menton", 76, WHITE, SI.FJALLA, w - 40)
    c.text(w / 2, 436, "Le soleil en train de nuit", 34, WHITE, SI.BOLD, w - 30)
    out["menton"] = c
    c = SI.Cell(w, h, (244, 204, 40))
    c.box(40, 170, 320, 330, (196, 148, 92))
    c.box(40, 240, 320, 254, (226, 196, 150))
    c.box(172, 170, 188, 330, (226, 196, 150))
    c.text(w / 2, 70, "Vos bagages", 58, (30, 40, 90), SI.FJALLA, w - 30)
    c.text(w / 2, 128, "vous précèdent.", 44, (30, 40, 90), SI.BOLD, w - 30)
    c.text(w / 2, 400, "SERNAM", 70, (200, 40, 36), SI.FJALLA, w - 40)
    c.text(w / 2, 450, "Enregistrement quai 2", 26, (30, 40, 90), SI.MEDIUM, w - 30)
    out["sernam"] = c
    return out


ALPHABET = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789ÉÈÊÀÂÔÎÇÛË-.,:'/()&"            # As in Terminus (scripts/rail/terminus.gd).
FLAP = (40, 64)


def flaps():
    """The letters of the boards, 16 in a row and 8 rows: white on black, as on the little leaves that fell over with a rattle."""
    im = Image.new("L", (16 * FLAP[0] * 4, 8 * FLAP[1] * 4), 0)
    d = ImageDraw.Draw(im)
    f = SI.ImageFont.truetype(str(SI.FONTS / SI.BOLD), 62 * 4)
    for i, c in enumerate(ALPHABET):
        x, y = (i % 16 + .5) * FLAP[0] * 4, (i // 16) * FLAP[1] * 4
        one = Image.new("L", (FLAP[0] * 8, FLAP[1] * 4), 0)
        ImageDraw.Draw(one).text((FLAP[0] * 4, 50 * 4), c, font=f, fill=255, anchor="ms")
        box = one.getbbox()
        if box and box[1] < 3 * 4:                                           # With an accent a letter is lower, or the leaf would cut it off.
            whole = Image.new("L", (one.width, one.height * 2), 0)
            ImageDraw.Draw(whole).text((FLAP[0] * 4, 100 * 4), c, font=f, fill=255, anchor="ms")
            top = whole.getbbox()[1]
            low = whole.crop((0, top, whole.width, 100 * 4)).resize((whole.width, 46 * 4), Image.LANCZOS)
            one = Image.new("L", one.size, 0)
            one.paste(low, (0, 4 * 4))
            box = one.getbbox()
        if box and box[2] - box[0] > FLAP[0] * 3.3:                          # W and M are narrower there
            k = FLAP[0] * 3.3 / (box[2] - box[0])
            one = one.resize((int(one.width * k), one.height), Image.LANCZOS)
        im.paste(one.crop(((one.width - FLAP[0] * 4) // 2, 0, (one.width + FLAP[0] * 4) // 2, one.height)), (int(x - FLAP[0] * 2), y))
    im.resize((16 * FLAP[0], 8 * FLAP[1]), Image.LANCZOS).save(OUT.replace("signs", "flaps"), optimize=True)


def draw():
    im = Image.new("RGB", (WIDE, HIGH), BLACK)
    put = lambda name, picture: im.paste(picture if isinstance(picture, Image.Image) else picture.image.resize((picture.w, picture.h), Image.LANCZOS), CELLS[name][:2])
    for i, piece in enumerate(painting()):
        put("painting %d" % i, piece)
    for name, c in posters().items():
        put(name, c)
    for name in SIZES:
        w, h = SIZES[name]
        if name.startswith("voie "):
            c = SI.Cell(w, h, NAVY)
            c.text(20, h / 2, "voie", 46, WHITE, SI.BOLD, anchor="lm")
            c.text(w - 20, h / 2, name[5:], 148, WHITE, SI.FJALLA, 130, "rm")
            put(name, c)
    words = {"journaux": ("JOURNAUX   LIVRES", (182, 30, 30), WHITE), "tabac": ("TABAC   SOUVENIRS", (150, 24, 26), WHITE), "fleurs": ("FLEURS", (30, 84, 52), CREAM), "confiserie": ("CONFISERIE", (210, 150, 60), (60, 24, 18)),
             "change": ("BUREAU DE CHANGE", NAVY, WHITE), "buffet": ("BUFFET   EXPRESS", (70, 32, 22), CREAM), "billets": ("BILLETS", NAVY, WHITE), "reservations": ("RÉSERVATIONS", NAVY, WHITE), "banlieue": ("BANLIEUE", NAVY, WHITE),
             "quais": ("ACCÈS AUX QUAIS", NAVY, WHITE), "sortie": ("SORTIE", NAVY, WHITE), "metro": ("MÉTRO   RER", NAVY, WHITE), "train bleu": ("LE TRAIN BLEU", BLACK, WHITE)}
    for name, (said, ground, ink) in words.items():
        w, h = SIZES[name]
        c = SI.Cell(w, h, ground)
        c.text(w / 2, h / 2, said, h * (.62 if h < 200 else .5), ink, SI.FJALLA if name in ("fleurs", "confiserie", "buffet", "train bleu") else SI.BOLD, w - 40, spread=.04)
        put(name, c)
    im.save(OUT, optimize=True)
    print("%s: %d cells, %.1f MB" % (os.path.basename(OUT), len(CELLS), os.path.getsize(OUT) / 1e6))


if __name__ == "__main__":
    flaps()
    draw()
