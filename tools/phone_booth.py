"""Draws assets/street/phone_booth.png: the signs of a telephone booth, and the faces of the two telephones in them (scripts/paris/phone_model.gd).

    tools/paris/.venv/Scripts/python tools/phone_booth.py [out.png]

Everything is drawn from measures taken in photos: the band with TELEPHONE is 0.76 m wide, its letters 85 mm high. The letters are made of strokes, so no font is needed.
phone_model.gd knows where each picture lies (ATLAS): change both together.
"""
import math
import os
import sys

from PIL import Image, ImageDraw

SIZE = 1024
FINE = 4                                  # drawn so much larger, then reduced
# x, y, width, height in pixels
SIGN = (0, 0, 912, 164)                   # TELEPHONE, 0.76 x 0.137 m
ARCH = (0, 172, 822, 164)                 # the receiver over the door, 0.685 x 0.137 m
URBAN = (0, 344, 400, 272)                # the sloping plate of the blue telephone: dial and red label
LONG = (412, 344, 440, 664)               # the front of the grey one for calls far away
CARD = (0, 640, 128, 368)                 # what a call costs
NOTE = (140, 640, 256, 180)               # emergency numbers

BROWN = (74, 45, 25)
WHITE = (240, 240, 238)

image = Image.new("RGB", (SIZE * FINE, SIZE * FINE), (128, 128, 128))
draw = ImageDraw.Draw(image)


class Field:
    """A rectangle of the picture with its own scale: x and y run from 0 to its width and height in the unit given."""

    def __init__(self, box, wide):
        self.x, self.y, self.w, self.h = (v * FINE for v in box)
        self.s = self.w / wide

    def at(self, x, y):
        return self.x + x * self.s, self.y + y * self.s

    def fill(self, color):
        # A little over the edge, for the smaller versions of the picture.
        draw.rectangle((self.x - 4 * FINE, self.y - 4 * FINE, self.x + self.w + 4 * FINE - 1, self.y + self.h + 4 * FINE - 1), fill=color)

    def box(self, x, y, w, h, color, r=0.0):
        a, b = self.at(x, y), self.at(x + w, y + h)
        draw.rounded_rectangle((*a, *b), radius=r * self.s, fill=color)

    def disc(self, x, y, r, color):
        a, b = self.at(x - r, y - r), self.at(x + r, y + r)
        draw.ellipse((*a, *b), fill=color)

    def shape(self, points, color):
        draw.polygon([self.at(*p) for p in points], fill=color)

    def line(self, x0, y0, x1, y1, wide, color):
        draw.line((*self.at(x0, y0), *self.at(x1, y1)), fill=color, width=max(int(wide * self.s), 1))


def letters(f, word, x, y, high, thick, gap, color, back):
    """Capitals made of strokes. x, y: the upper left corner. Returns where the word ends."""
    t = thick
    wide = {"T": .50, "E": .43, "L": .41, "P": .48, "H": .53, "O": .55, "N": .55}
    for c in word:
        w = wide[c] * high
        if c in "ELPHN":
            f.box(x, y, t, high, color)
        if c in "HN":
            f.box(x + w - t, y, t, high, color)
        if c in "TE":
            f.box(x, y, w, t * .94, color)
        if c == "T":
            f.box(x + (w - t) / 2, y, t, high, color)
        if c in "EL":
            f.box(x, y + high - t * .94, w, t * .94, color)
        if c == "E":
            f.box(x, y + (high - t * .9) * .49, w * .9, t * .9, color)
        if c == "H":
            f.box(x, y + (high - t) * .48, w, t * .94, color)
        if c == "N":
            f.shape([(x, y), (x + t * 1.12, y), (x + w, y + high), (x + w - t * 1.12, y + high)], color)
        if c == "P":
            deep = high * .56
            f.box(x, y, w, deep, color, r=high * .22)
            f.box(x, y, t, deep, color)
            f.box(x + t, y + t * .94, w - 2 * t, deep - 1.88 * t, back, r=high * .10)
        if c == "O":
            f.box(x, y, w, high, color, r=w * .48)
            f.box(x + t, y + t * .96, w - 2 * t, high - 1.92 * t, back, r=(w - 2 * t) * .48)
        x += w + gap
    return x - gap


def dial(f, x, y, r, ring=(236, 236, 230)):
    """Ten holes over a ring of numbers, open at the lower right."""
    f.disc(x, y, r, (58, 60, 64))
    f.disc(x, y, r * .95, ring)
    f.disc(x, y, r * .40, (44, 45, 48))
    f.disc(x, y, r * .30, (150, 152, 155))
    for k in range(10):
        a = math.radians(-62 - k * 29.0)
        px, py = x + math.cos(a) * r * .70, y + math.sin(a) * r * .70
        f.disc(px, py, r * .145, (112, 114, 118))
        f.disc(px, py, r * .115, (28, 28, 30))
    a = math.radians(24)
    f.line(x + math.cos(a) * r * .55, y + math.sin(a) * r * .55, x + math.cos(a) * r * .98, y + math.sin(a) * r * .98, r * .09, (70, 72, 76))


# --- The bands ------------------------------------------------------------------------------------

f = Field(SIGN, .760)
f.fill(BROWN)
high = .086
gaps = (.545 - high * (.50 + 3 * .43 + .41 + .48 + .53 + .55 + .55)) / 8
letters(f, "TELEPHONE", (.760 - .545) / 2, (.137 - high) / 2, high, .0155, gaps, WHITE, BROWN)

f = Field(ARCH, .685)
f.fill(BROWN)
cx, cy, turn = .3425, .0785, math.radians(-7)


def tilted(points):
    return [(cx + x * math.cos(turn) - y * math.sin(turn), cy + x * math.sin(turn) + y * math.cos(turn)) for x, y in points]


# The grip is an arch, thinner at its top, and ends in two blocks that point down.
top, under = [], []
for k in range(41):
    u = -1 + k / 20
    y = -.034 + .036 * abs(u) ** 2.3
    top.append((u * .128, y - .0125))
    under.append((u * .118, y + .0125 + .004 * abs(u)))
f.shape(tilted(top + under[::-1]), WHITE)
for s in (-1, 1):
    f.shape(tilted([(s * .070, .002), (s * .126, -.022), (s * .143, .022), (s * .137, .031), (s * .086, .036), (s * .078, .030)]), WHITE)

# --- The blue telephone: 0.25 x 0.17 m ------------------------------------------------------------

f = Field(URBAN, .25)
f.fill((176, 182, 190))
f.box(.006, .006, .238, .158, (196, 201, 208), r=.006)
dial(f, .092, .086, .062)
f.box(.172, .016, .064, .136, (186, 52, 34), r=.003)
for k in range(9):
    f.box(.178, .024 + k * .0136, .050 - .011 * (k * 7 % 3), .0052, (238, 226, 220))

# --- The grey one: 0.33 x 0.50 m ------------------------------------------------------------------

f = Field(LONG, .33)
GREY = (150, 153, 157)
f.fill(GREY)
f.box(.020, .016, .290, .118, (108, 111, 116), r=.004)
f.box(.026, .022, .278, .106, (34, 35, 38), r=.003)
for k in range(4):                                       # a slot and the picture of a coin for 20 centimes, 1/2, 1 and 5 francs
    x = .118 + k * .046
    f.box(x - .005, .036, .010, .044, (206, 208, 210), r=.004)
    f.box(x - .002, .040, .004, .036, (22, 22, 24))
    f.disc(x, .104, .0145, (204, 48, 30))
    f.disc(x, .104, .0085, (34, 35, 38))
f.disc(.060, .058, .009, (188, 190, 192))
f.box(.040, .096, .044, .012, (120, 122, 126), r=.002)
f.box(.128, .148, .184, .088, (206, 209, 212), r=.003)   # how to make a call
for k in range(4):
    f.box(.136 + k * .044, .155, .034, .0035, (70, 72, 76))
    f.box(.136 + k * .044, .162, .026, .0030, (110, 112, 116))
    f.box(.136 + k * .044, .212, .032, .0030, (110, 112, 116))
    f.box(.136 + k * .044, .219, .022, .0030, (110, 112, 116))
f.disc(.246, .189, .0165, (36, 37, 40))
f.disc(.246, .189, .0060, (206, 209, 212))
f.box(.150, .176, .008, .026, (36, 37, 40), r=.003)
for x in (.194, .206, .278, .290):
    f.box(x, .180, .008, .018, (36, 37, 40), r=.001)
f.box(.132, .256, .180, .132, (118, 121, 125), r=.003)   # the windows where one's coins wait
for k in range(4):
    f.box(.141 + k * .043, .264, .033, .116, (182, 185, 188), r=.002)
    f.box(.148 + k * .043, .270, .019, .104, (46, 48, 50), r=.002)
f.box(.010, .400, .310, .003, (112, 115, 119))
f.box(.226, .428, .070, .046, (104, 107, 111), r=.004)   # coins come back here
f.box(.231, .433, .060, .036, (24, 24, 26), r=.003)
dial(f, .074, .444, .046)

# --- Paper ----------------------------------------------------------------------------------------

f = Field(CARD, .16)
f.fill((214, 208, 190))
f.box(.010, .010, .140, .030, (196, 70, 44))
for k in range(26):
    y = .056 + k * .0154
    f.box(.012, y, .040 + .034 * (k * 5 % 4) / 3, .0062, (84, 82, 80))
    f.box(.118, y, .028, .0062, (84, 82, 80))
f = Field(NOTE, .128)
f.fill((226, 224, 216))
f.box(.006, .006, .116, .020, (52, 84, 128))
for k in range(4):
    f.box(.008, .034 + k * .0135, .020, .0085, (186, 52, 34))
    f.box(.034, .036 + k * .0135, .048 + .011 * (k * 3 % 4), .0050, (70, 70, 72))

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "street", "phone_booth.png")
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
image.resize((SIZE, SIZE), Image.LANCZOS).save(out, optimize=True)
