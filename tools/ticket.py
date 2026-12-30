"""Draws the second-class métro ticket that one looks at while the city loads (scripts/ui/metro_ticket.gd), in some five seconds:

    tools/paris/.venv/Scripts/python tools/ticket.py [--sheet out.png]

- assets/ui/ticket.png: two tickets, one with its face up and one lying across it with its back up. Below them in the same picture is what
  the game lays on the back: the full stripe, the bars that the turnstile prints, and one dot of ink.
- assets/ui/boot.png: the same two on black, in the same place on the screen. The engine shows it before it has read a single script
  (`boot_splash` in project.godot), so the ticket is there from the first moment and only the stripe begins to move.

It follows photos of tickets from around 1980 and of one from 1982: the text and where it stands, the violet ink, the stripe on the back a little above
the middle (its share of the height is measured), and the bars that the turnstile left. Nothing is cut from a photo: all letters but those of "SECTION URBAINE"
(Barlow, in assets/fonts) and the large 2 (Fjalla) are drawn here with a pen, and the mark of the RATP is the one of badges.py.

Whoever moves something here must print the numbers again (they come at the end) and put them into metro_ticket.gd: the test "the ticket lies where
the script draws on it" compares them.
"""
import argparse
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "ui"
FONTS = ROOT / "assets" / "fonts"

SCREEN = (1600, 900)         # the game's canvas, on which all places are given
BOOT = (1920, 1080)
PICTURE = (1830, 1200)       # the part of ticket.png with the two tickets, at 1.5 pixels per unit of the canvas
K = 1.5
SIZE = (756.0, 360.0)        # a ticket on the canvas: 63 x 30 mm
FACE = (598.0, 278.0, -5.0)  # middle on the canvas, and how far it is turned (degrees, against the clock)
BACK = (1006.0, 610.0, 3.0)
STRIPE = (0.375, 0.535)      # of the height, on the back
SHARP = 2                    # drawn so many times larger

PAPER = (247, 226, 98)
INK = (92, 50, 78)
STAMP = (52, 28, 74)
BROWN = (92, 48, 32)


def noise(size, cell, seed):
    """Soft blotches between -1 and 1, `cell` pixels wide."""
    rng = np.random.default_rng(seed)
    small = rng.normal(0, 1, (max(2, size[1] // cell + 2), max(2, size[0] // cell + 2))).astype(np.float32)
    big = Image.fromarray(small, "F").resize(size, Image.BICUBIC)
    return np.clip(np.asarray(big) * .5, -1, 1)


def sheet(size, seed):
    """Yellow card with its fibres and what pockets do to it."""
    w, h = size
    a = np.ones((h, w, 3), np.float32) * np.array(PAPER, np.float32)
    shade = noise(size, 260, seed) * 5 + noise(size, 40, seed + 1) * 2.0 + noise(size, 3, seed + 2) * 3.0
    fibres = np.asarray(Image.fromarray(np.random.default_rng(seed + 3).normal(0, 1, (h // 2, w // 14)).astype(np.float32), "F").resize(size, Image.BICUBIC))
    a += (shade + fibres * 1.6)[..., None] * np.array((1.0, 1.0, .8))
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    edge = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
    a *= (1 - .10 * np.exp(-edge / (.012 * w)))[..., None]
    return a


def corners(size, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius, 255)
    return np.asarray(m, np.float32) / 255


def printed(paper, mask, ink, seed, worn=.24):
    """Lays ink on the paper: thinner in blotches, with bare fibres in it, and a little darker along its edges."""
    h, w = mask.shape
    thin = 1 - worn * np.clip(.45 + noise((w, h), 34, seed) * .7 + noise((w, h), 3, seed + 1) * .9, 0, 1)
    soft = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    cover = np.clip(mask * (thin + .25 * (1 - soft)), 0, 1)[..., None]
    paper[:] = paper * (1 - cover) + np.array(ink, np.float32) * cover


# --- Letters drawn with a pen: strokes in heights of the letter, y downwards ---------------------------------------------------

def arc(cx, cy, rx, ry, a, b, n=18):
    return [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


PEN = {  # width, strokes
    "U": (.62, [[(0, 0), *arc(.31, .69, .31, .31, 180, 0), (.62, 0)]]),
    "-": (.42, [[(.02, .52), (.40, .52)]]),
    "R": (.60, [[(0, 1), (0, 0), (.30, 0), *arc(.30, .27, .27, .27, -90, 90), (0, .54)], [(.28, .54), (.60, 1)]]),
    "E": (.54, [[(.54, 0), (0, 0), (0, 1), (.54, 1)], [(0, .49), (.46, .49)]]),
    "M": (.94, [[(0, 1), (.17, 0), (.47, .80), (.77, 0), (.94, 1)]]),
    "T": (.66, [[(0, 0), (.66, 0)], [(.33, 0), (.33, 1)]]),
    "O": (.98, [arc(.49, .5, .49, .5, 0, 360, 44)]),
    "A": (.88, [[(0, 1), (.44, 0), (.88, 1)], [(.17, .66), (.71, .66)]]),
    "B": (.58, [[(0, 0), (.28, 0), *arc(.28, .24, .24, .24, -90, 90), (0, .48), (.30, .48), *arc(.30, .74, .28, .26, -90, 90), (0, 1), (0, 0)]]),
    "S": (.56, [[*arc(.28, .25, .25, .25, -25, -180), *arc(.28, .25, .25, .25, 180, 90), *arc(.28, .75, .28, .25, -90, 155)]]),
    "C": (.52, [arc(.30, .5, .28, .5, -48, -312, 30)]),
    "0": (.40, [arc(.20, .5, .20, .5, 0, 360, 36)]),
    "1": (.40, [[(.06, .20), (.24, 0), (.24, 1)]]),
    "3": (.40, [[*arc(.20, .25, .19, .25, -160, 90), *arc(.20, .75, .20, .25, -90, 160)]]),
    "7": (.40, [[(0, 0), (.40, 0), (.14, 1)]]),
    " ": (.40, []),
}


def write(draw, text, x, y, height, pen, gap, right=False):
    """Text with round ends, its capitals `height` tall and `gap` of them apart. x: where it begins, or ends."""
    advance = [PEN[c][0] * height + gap * height for c in text]
    if right:
        x -= sum(advance) - gap * height
    for c, step in zip(text, advance):
        for stroke in PEN[c][1]:
            pts = [(x + px * height, y + py * height) for px, py in stroke]
            draw.line(pts, 255, round(pen), joint="curve")
            for p in pts:
                draw.ellipse((p[0] - pen / 2 + .8, p[1] - pen / 2 + .8, p[0] + pen / 2 - .8, p[1] + pen / 2 - .8), 255)
        x += step


def rounded(points, n=5):
    """An outline whose third numbers say how round its corners are."""
    out = []
    for i, p in enumerate(points):
        r = p[2] if len(p) > 2 else .025
        here = np.array(p[:2], float)
        for other in (np.array(points[i - 1][:2], float), np.array(points[(i + 1) % len(points)][:2], float)):
            d = other - here
            out.append(here + d * min(r / max(np.linalg.norm(d), 1e-9), .5))
        a, b = out[-2], out[-1]
        out[-2:] = [(1 - t) ** 2 * a + 2 * t * (1 - t) * here + t * t * b for t in np.linspace(0, 1, n)]
    return out


# The mark of the RATP of 1976, as ratp_word in tools/blender/badges.py: pieces in heights of the letters, leant afterwards. Their second ring is a hole.
MARK = [([(0, 0), (.29, 0), (.29, .44), (0, .44)],), ([(0, .43), (.77, .43, .22), (.77, 1, .26), (0, 1)], [(.29, .62), (.49, .62, .04), (.49, .75, .04), (.29, .75)]),
        ([(.533, 0), (1.05, 0), (1.10, .15), (1.50, .15), (1.50, .40), (.95, .40), (.845, .12), (.79, .12), (.63, .44), (.29, .44)],),
        ([(.965, .455), (1.15, .455), (1.25, .64), (1.32, .455), (1.46, .455), (1.46, .685), (1.30, .685), (1.30, 1), (1.09, 1)],),
        ([(1.49, 0), (1.82, 0), (1.82, .74), (1.49, .74)],), ([(1.345, .73), (2.30, .73), (2.30, 1), (1.345, 1)],), ([(2.02, 0), (2.31, 0), (2.31, .685), (2.02, .685)],),
        ([(2.30, .27), (2.875, .27, .26), (2.875, 1, .30), (2.345, 1), (2.345, .73), (2.57, .73, .05), (2.57, .52, .05), (2.30, .52)],)]


def mark(size, x, y, w, h):
    k = (w / h - .42) / 2.875
    out = Image.new("L", size, 0)
    for rings in MARK:
        piece = Image.new("L", size, 0)
        for n, ring in enumerate(rings):
            ImageDraw.Draw(piece).polygon([(x + (p[0] * k + .42 * p[1]) * h, y + (1 - p[1]) * h) for p in rounded(ring)], 0 if n else 255)
        out = ImageChops.lighter(out, piece)
    return out


def bars(w, h):
    """What the turnstile printed over the ticket it let through."""
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    step, thick, lean = w * .185, w * .098, h * .86
    x = -lean
    while x < w:
        d.polygon([(x, 0), (x + thick, 0), (x + thick + lean, h), (x + lean, h)], 255)
        x += step
    a = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    ragged = noise((w, h), 7, 71) * .22 + noise((w, h), 3, 72) * .16
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    edge = np.clip(np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / 7 - .4 + ragged * 3, 0, 1)
    thin = 1 - .42 * np.clip(noise((w, h), 60, 73) * 1.1 + .25 + noise((w, h), 4, 74) * .7, 0, 1)
    return np.clip((a + ragged * .6 - .42) * 6, 0, 1) * edge * thin


# --- The two sides -------------------------------------------------------------------------------------------------------------

def face():
    w, h = size = tuple(round(v * K * SHARP) for v in SIZE)
    mm = w / 63
    a = sheet(size, 11)
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    write(d, "U", 24.6 * mm, 8.7 * mm, 2.9 * mm, .46 * mm, 0)
    write(d, "-", 33.4 * mm, 8.7 * mm, 2.9 * mm, .46 * mm, 0)
    write(d, "U", 41.4 * mm, 8.7 * mm, 2.9 * mm, .46 * mm, 0)
    write(d, "C", 8.0 * mm, 18.1 * mm, 2.1 * mm, .44 * mm, 0)
    write(d, "RER METRO", 48.0 * mm, 18.4 * mm, 2.15 * mm, .36 * mm, .24, right=True)
    write(d, "AUTOBUS", 48.0 * mm, 21.5 * mm, 2.15 * mm, .36 * mm, .24, right=True)
    write(d, "0317", 48.0 * mm, 25.0 * mm, 1.6 * mm, .20 * mm, .40, right=True)
    m = ImageChops.lighter(m, mark(size, 8.2 * mm, 3.1 * mm, 15.2 * mm, 3.6 * mm))
    line = Image.new("L", (round(40 * mm), round(5 * mm)), 0)
    font = ImageFont.truetype(str(FONTS / "BarlowSemiCondensed-SemiBold.ttf"), round(4.2 * mm))
    ImageDraw.Draw(line).text((0, 0), "SECTION URBAINE", 255, font)
    line = line.crop(line.getbbox())
    line = line.resize((round(29.2 * mm), round(2.95 * mm)), Image.LANCZOS)
    m.paste(line, (round(18.8 * mm), round(13.1 * mm)))
    two = Image.new("L", (round(12 * mm), round(16 * mm)), 0)
    ImageDraw.Draw(two).text((0, 0), "2", 255, ImageFont.truetype(str(FONTS / "FjallaOne-Regular.ttf"), round(10 * mm)))
    two = two.crop(two.getbbox()).resize((round(5.0 * mm), round(9.0 * mm)), Image.LANCZOS)
    m.paste(two, (round(10.8 * mm), round(11.3 * mm)))
    printed(a, np.asarray(m, np.float32) / 255, INK, 21)
    return a


def back():
    size = tuple(round(v * K * SHARP) for v in SIZE)
    a = sheet(size, 41)
    # Where the stripe will be: the card a little darker, with a fine edge.
    y0, y1 = (round(v * size[1]) for v in STRIPE)
    a[y0:y1] *= np.array((.86, .82, .62), np.float32)
    for y in (y0, y1):
        a[y - 2:y + 2] *= .90
    return a


def stripe(w, h):
    a = np.ones((h, w, 3), np.float32) * np.array(BROWN, np.float32)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    shine = np.exp(-((x / w - .60) / .16) ** 2)          # a lamp somewhere above it
    a += (noise((w, h), 3, 51) * (3 + 13 * shine) + noise((w, h), 24, 52) * 3 + 14 * shine)[..., None]
    return a


def placed(canvas, art, alpha, at, shadow=True):
    """Lays a ticket on the picture, turned, with its shadow on whatever is below."""
    w, h = PICTURE[0] * SHARP, PICTURE[1] * SHARP
    ox, oy = (SCREEN[0] - PICTURE[0] / K) / 2, (SCREEN[1] - PICTURE[1] / K) / 2
    ticket = Image.fromarray(np.dstack((np.clip(art, 0, 255), alpha * 255)).astype(np.uint8), "RGBA").rotate(at[2], Image.BICUBIC, expand=True)
    x, y = round((at[0] - ox) * K * SHARP - ticket.width / 2), round((at[1] - oy) * K * SHARP - ticket.height / 2)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer.paste(ticket, (x, y))
    if shadow:
        dark = Image.new("L", (w, h), 0)
        dark.paste(ticket.getchannel("A"), (x + 6 * SHARP, y + 11 * SHARP))
        dark = dark.filter(ImageFilter.GaussianBlur(11 * SHARP)).point(lambda v: round(v * .62))
        canvas.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (w, h), (12, 8, 4)).split(), dark)))
    canvas.alpha_composite(layer)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--sheet", help="also a picture of how it looks in the game, to judge by")
    args = p.parse_args()
    big = Image.new("RGBA", (PICTURE[0] * SHARP, PICTURE[1] * SHARP), (0, 0, 0, 0))
    size = tuple(round(v * K * SHARP) for v in SIZE)
    alpha = corners(size, 9 * SHARP)
    placed(big, face(), alpha, FACE)
    placed(big, back(), alpha, BACK)
    tickets = big.resize(PICTURE, Image.LANCZOS)

    # The parts the game lays on it, below: each with a clear rim, so that its edges stay smooth when it is turned.
    rim = 4
    sw, sh = round(SIZE[0] * K), round((STRIPE[1] - STRIPE[0]) * SIZE[1] * K)
    bw, bh = 330, 176
    whole = Image.new("RGBA", (PICTURE[0], PICTURE[1] + sh + bh + 4 * rim), (0, 0, 0, 0))
    whole.paste(tickets, (0, 0))
    at = PICTURE[1] + rim
    brown = Image.fromarray(np.clip(stripe(sw, sh), 0, 255).astype(np.uint8))
    whole.paste(brown, (rim, at))
    boxes = {"STRIPE": (rim, at, sw, sh)}
    at += sh + 2 * rim
    ink = np.dstack((np.ones((bh, bw, 3)) * np.array(STAMP), bars(bw, bh) * 245)).astype(np.uint8)
    whole.paste(Image.fromarray(ink, "RGBA"), (rim, at))
    boxes["BARS"] = (rim, at, bw, bh)
    dot = 32
    y, x = np.mgrid[0:dot, 0:dot].astype(np.float32) - (dot - 1) / 2
    r = np.hypot(x, y)
    spot = np.clip((dot * .44 - r) / 3, 0, 1) * (.80 + .20 * np.clip(r / (dot * .40), 0, 1) ** 3)
    whole.paste(Image.fromarray(np.dstack((np.ones((dot, dot, 3)) * np.array(STAMP), spot * 250)).astype(np.uint8), "RGBA"), (bw + 4 * rim, at))
    boxes["DOT"] = (bw + 4 * rim, at, dot, dot)
    OUT.mkdir(parents=True, exist_ok=True)
    whole.save(OUT / "ticket.png", optimize=True)

    k = BOOT[0] / SCREEN[0]
    boot = Image.new("RGB", BOOT, (0, 0, 0))
    seen = tickets.resize((round(PICTURE[0] / K * k), round(PICTURE[1] / K * k)), Image.LANCZOS)
    boot.paste(seen, ((BOOT[0] - seen.width) // 2, (BOOT[1] - seen.height) // 2), seen)
    boot.save(OUT / "boot.png", optimize=True)
    for name, box in boxes.items():
        print(f"const {name} := Rect2{box}")
    print(f"const PICTURE := Vector2{PICTURE}\nconst DETAIL := {K}\nconst SIZE := Vector2{SIZE}\nconst MIDDLE := Vector2{BACK[:2]}\nconst TURNED := {BACK[2]}\nconst AT_STRIPE := {STRIPE[0]}")
    print(f"ticket.png {(OUT / 'ticket.png').stat().st_size // 1024} KB, boot.png {(OUT / 'boot.png').stat().st_size // 1024} KB")
    if args.sheet:
        boot.save(args.sheet)


if __name__ == "__main__":
    main()
