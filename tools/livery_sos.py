"""Draws the livery of the breakdown van of SOS Dépannage (Trafic) into assets/vehicles/livery_sos.png.

    python tools/livery_sos.py [--sheet out.png]        needs Pillow and numpy (tools/paris/.venv has both)

Traced from five stills of one van: the camera of each was solved from known points of our model, and its sides and tail were unrolled into
flat drawings, right to about 1 cm. So all numbers here are metres on the van: along it (y, the front is +), across it (x) and up (z).

The picture holds no colours but where they go: red ink in R, black in G, white in B; elsewhere the paint shows. `car.gdshader` lays it on the paint by
position (LIVERY_... there: change both together). Three bands one above the other, each as one sees that side: left, right, tail.
--sheet shows the bands in colour.
"""
import os
import sys
import urllib.request

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "vehicles", "livery_sos.png")
FONTS = os.path.join(HERE, "blender", "raw")        # TeX Gyre Heros, downloaded the first time
SIZE, FINE = 2048, 4
WIDE, HIGH = 3.8, 1.24          # m that a band shows
TOP = 1.885                     # height of its upper edge
FRONT, BACK, HALF = 1.70, -2.10, .95
PX = SIZE * FINE / WIDE

RED, BLACK, WHITE = 0, 1, 2
layers = [Image.new("L", (SIZE * FINE, SIZE * FINE)) for _ in range(3)]


class Side:
    """A band. `at` turns its own coordinate (y or x) into metres from its left edge."""

    def __init__(self, band, at):
        self.band, self.at = band, at
        self.right = 1 if at(1) > at(0) else -1     # the way to the right, as one sees this side

    def px(self, a, z):
        return self.at(a) * PX, (TOP - z + self.band * HIGH) * PX

    def lay(self, mask, ink, box=None):
        """Puts one ink where the mask says, and takes the others away there."""
        for i, layer in enumerate(layers):
            layer.paste(255 if i == ink else 0, box, mask)

    def shape(self, outline, ink, holes=()):
        mask = Image.new("L", layers[0].size)
        d = ImageDraw.Draw(mask)
        d.polygon([self.px(*p) for p in outline], 255)
        for h in holes:
            d.polygon([self.px(*p) for p in h], 0)
        box = mask.getbbox()
        self.lay(mask.crop(box), ink, box)

    def line(self, points, width, ink):
        for (a, b), (c, e) in zip(points, points[1:]):
            n = np.array([-(e - b), c - a]) / max(np.hypot(c - a, e - b), 1e-9) * width / 2
            self.shape([(a + n[0], b + n[1]), (c + n[0], e + n[1]), (c - n[0], e - n[1]), (a - n[0], b - n[1])], ink)

    def text(self, text, font, left, right, base, high, ink, grow=0.0, like="x", apart=0.0):
        """A word between two edges, as wide as measured. high: of the letter `like`; grow: makes the pen fatter (m), apart: moves the letters apart (m)."""
        f = ImageFont.truetype(fetch(font), 2000)
        tall = -f.getbbox(like, anchor="ls")[1]
        size = 2000 * high * PX / tall
        f, pen = ImageFont.truetype(fetch(font), size), round(grow * PX)
        x0, y0, x1, y1 = f.getbbox(text, anchor="ls", stroke_width=pen)
        mask = Image.new("L", (int(x1 - x0 + apart * PX * (len(text) - 1)) + 2, int(y1 - y0) + 2))
        for i, letter in enumerate(text):
            ImageDraw.Draw(mask).text((-x0 + f.getlength(text[:i]) + i * apart * PX, -y0), letter, 255, f, anchor="ls", stroke_width=pen)
        a, b = sorted((self.at(left) * PX, self.at(right) * PX))
        mask = mask.resize((round(b - a), mask.height), Image.LANCZOS)
        y = round((TOP - base + self.band * HIGH) * PX + y0)
        self.lay(mask, ink, (round(a), y, round(a) + mask.width, y + mask.height))

    def figure(self, letter, left, right, low, high, ink):
        """One big letter that fills its box."""
        f = ImageFont.truetype(fetch("bold"), 1600)
        x0, y0, x1, y1 = f.getbbox(letter)
        mask = Image.new("L", (int(x1 - x0), int(y1 - y0)))
        ImageDraw.Draw(mask).text((-x0, -y0), letter, 255, f)
        (a, b), (c, e) = self.px(left, high), self.px(right, low)
        mask = mask.resize((round(c - a), round(e - b)), Image.LANCZOS)
        self.lay(mask, ink, (round(a), round(b), round(a) + mask.width, round(b) + mask.height))


def fetch(name):
    path = os.path.join(FONTS, "texgyreheros-%s.otf" % name)
    if not os.path.exists(path):
        os.makedirs(FONTS, exist_ok=True)
        urllib.request.urlretrieve("https://mirrors.ctan.org/fonts/tex-gyre/opentype/" + os.path.basename(path), path)
    return path


def soft(points, n=8):
    """A closed curve through points; one with a third value is a corner."""
    p, out = [np.array(q[:2], float) for q in points], []
    k = len(p)
    corner = [len(q) > 2 for q in points]
    for i in range(k):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % k], p[(i + 2) % k]
        m0 = (c - b) if corner[i] else (c - a) / 2
        m1 = (c - b) if corner[(i + 1) % k] else (d - b) / 2
        for t in np.arange(n) / n:
            out.append(tuple((2 * t ** 3 - 3 * t ** 2 + 1) * b + (t ** 3 - 2 * t ** 2 + t) * m0 + (3 * t ** 2 - 2 * t ** 3) * c + (t ** 3 - t ** 2) * m1))
    return out


def ring(x, z, a, b, n=72):
    return [(x + a * np.cos(t), z + b * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]


def barrel(x, z, a, b, k=2.6, n=96):
    """An oval with flatter flanks, as the o of "allo" and its narrow counter."""
    return [(x + a * np.sign(np.cos(t)) * abs(np.cos(t)) ** (2 / k), z + b * np.sign(np.sin(t)) * abs(np.sin(t)) ** (2 / k)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]


# --- The parts -------------------------------------------------------------------------------
# u runs from the left edge of the pressed field to the right, as one sees it.

LETTER_A = [(.1363, 1.6237, 1), (.1874, 1.6237, 1), (.1884, 1.6430), (.1945, 1.6600), (.2060, 1.6690), (.2165, 1.6650), (.2215, 1.6510), (.2225, 1.6260, 1), (.2060, 1.6170), (.1720, 1.6030), (.1440, 1.5850), (.1285, 1.5640), (.1250, 1.5430),
            (.1290, 1.5220), (.1410, 1.5060), (.1600, 1.4970), (.1810, 1.4955), (.2020, 1.5000), (.2235, 1.5125, 1), (.2295, 1.5000, 1), (.2840, 1.5000, 1), (.2775, 1.5130), (.2752, 1.5350), (.2745, 1.5900), (.2745, 1.6330),
            (.2710, 1.6560), (.2600, 1.6750), (.2420, 1.6875), (.2200, 1.6920), (.1950, 1.6905), (.1700, 1.6810), (.1500, 1.6640), (.1390, 1.6440)]
COUNTER_A = [(.2230, 1.6005, 1), (.2030, 1.5930), (.1860, 1.5790), (.1780, 1.5600), (.1785, 1.5430), (.1870, 1.5310), (.2010, 1.5265), (.2150, 1.5300), (.2255, 1.5385, 1)]


def telephone(s, x, base):
    """The set with its handset, and the plumber in the dial. He holds his bag on the right on every side."""
    k = s.right
    half = [(.0, .3680), (.060, .3640), (.130, .3480), (.185, .3270), (.2150, .3020), (.2320, .2710), (.2400, .2275), (.1170, .2275), (.1190, .2550), (.1300, .2810), (.0960, .2810), (.0975, .2420), (.1020, .2250), (.1660, .1450), (.1640, 0)]
    curve = [half[0]] + [p for p in soft([(-q[0], q[1]) for q in half[1:6][::-1]] + list(half[:6]) + [(*half[6], 1), (-half[6][0], half[6][1], 1)]) if p[0] > 0 and p[1] > half[6][1]] + half[6:]
    s.shape([(x + p, base + q) for p, q in curve] + [(x - p, base + q) for p, q in curve[::-1]], BLACK, [ring(x, base + .1370, .1140, .1140)])
    at = lambda *ps: [(x + k * p, base + q) for p, q in ps]
    s.shape(at((-.0580, .2700), (.0580, .2700), (.0580, .2840), (-.0580, .2840)), WHITE)
    s.shape(ring(x, base + .1370, .1140, .1140), WHITE)
    # Cap, head and neck.
    s.shape(at((-.0170, .2215), (-.0080, .2270), (.0010, .2305), (.0100, .2295), (.0125, .2190), (.0110, .2160), (-.0070, .2160)), BLACK)
    s.shape(ring(x + k * .0020, base + .2060, .0085, .0125, 24), BLACK)
    s.shape(at((-.0030, .1960), (.0070, .1960), (.0080, .1820), (-.0040, .1820)), BLACK)
    # Shirt: arms and collar, with the light bib between the braces.
    s.shape(at((-.0240, .1880), (.0280, .1880), (.0350, .1800), (.0460, .1240), (.0370, .1220), (.0250, .1620), (.0220, .1440), (-.0180, .1440), (-.0210, .1620), (-.0290, .1240), (-.0380, .1260), (-.0310, .1800)), BLACK)
    s.shape(at((-.0120, .1830), (-.0040, .1740), (.0080, .1740), (.0160, .1830), (.0170, .1520), (.0130, .1470), (-.0090, .1470), (-.0130, .1520)), WHITE)
    s.shape(at((-.0120, .1690), (.0160, .1690), (.0160, .1655), (-.0120, .1655)), BLACK)
    # Trousers.
    s.shape(at((-.0170, .1480), (.0200, .1480), (.0215, .1100), (.0225, .0500), (.0090, .0500), (.0070, .1130), (-.0020, .1160), (-.0105, .0500), (-.0230, .0500), (-.0180, .1100)), BLACK)
    # A spanner in one hand, the bag in the other.
    s.shape(at((-.0560, .1290), (-.0540, .1340), (-.0360, .1300), (-.0260, .1180), (-.0310, .1140), (-.0430, .1230)), BLACK)
    s.line(at((.0440, .1230), (.0300, .0850)), .0020, BLACK)
    s.line(at((.0440, .1230), (.0580, .1080), (.0610, .0850)), .0020, BLACK)
    s.shape(at((.0230, .0820), (.0280, .0850), (.0620, .0880), (.0660, .0830), (.0600, .0740), (.0300, .0720)), BLACK)


def field(s, at):
    """The pressed field of a side: allo dépannage, SOS 99·99 and the telephone. Its floor is white (FIELD in trafic.py, without the slope)."""
    s.shape([(.237, 1.2925), (.261, 1.3020), (.273, 1.3270), (.286, 1.8330), (.276, 1.8590), (.250, 1.8700), (-1.835, 1.8640), (-1.867, 1.8520), (-1.879, 1.8200), (-1.920, 1.3300), (-1.908, 1.3040), (-1.880, 1.2935)], WHITE)
    s.shape([(at(u), z) for u, z in soft(LETTER_A)], BLACK, [[(at(u), z) for u, z in soft(COUNTER_A)]])
    for u in (.3010, .3790):
        s.shape([(at(u), 1.500), (at(u + .0525), 1.500), (at(u + .0525), 1.790), (at(u), 1.790)], BLACK)
    s.shape([(at(u), z) for u, z in barrel(.5390, 1.5985, .0815, .0965, 2.25)], BLACK, [[(at(u), z) for u, z in barrel(.5385, 1.5990, .0240, .0715, 3.6)]])
    s.text("dépannage", "regular", at(.0590), at(.6880), 1.3555, .0755, BLACK, .0016)
    s.shape([(at(u), z) for u, z in ((.7530, 1.2820), (1.6480, 1.2820), (1.6480, 1.8820), (.7530, 1.8820))], RED)
    for letter, a, b in (("S", .8820, 1.0930), ("O", 1.0830, 1.3310), ("S", 1.3180, 1.5320)):
        s.figure(letter, at(a), at(b), 1.5560, 1.8280, WHITE)
    for a in (.8860, 1.0250, 1.2330, 1.3720):
        s.figure("9", at(a), at(a + .1410), 1.3380, 1.5290, WHITE)
    s.shape([(at(u), z) for u, z in ((1.1830, 1.4150), (1.2180, 1.4150), (1.2180, 1.4490), (1.1830, 1.4490))], WHITE)
    telephone(s, at(1.9430), 1.3930)


def trades(s, tops):
    """Six black panels with what gets repaired, from the tail forwards; tops: the rear end of each. Both sides of the van mirror each other. (0, 0) is the middle of a panel."""
    middle = 1.006
    for y, draw in zip(tops, (snow, key, screen, radiator, plug, tap)):
        at = lambda p, q, y=y: (y + .1265 + p, middle + q)
        s.shape([at(-.1265, .0705), at(.0545, .0705), at(.1265, -.0700), at(-.0545, -.0700)], BLACK)
        draw(s, at)


def snow(s, at):
    for i in range(6):
        t = np.pi / 2 + i * np.pi / 3
        c, d = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])
        s.line([at(0, 0), at(*(c * .0500))], .0048, WHITE)
        for e in (1, -1):
            s.line([at(*(c * .0280)), at(*(c * .0440 + d * e * .0150))], .0042, WHITE)
            s.shape([at(*(c * .0440 + d * e * .0150 + np.array(p) * .0036)) for p in ring(0, 0, 1, 1, 12)], WHITE)


def key(s, at):
    s.shape([at(p, q) for p, q in ring(.0380, .0010, .0215, .0290)], WHITE, [[at(p, q) for p, q in ring(.0380, .0010, .0110, .0185)]])
    s.shape([at(p, q) for p, q in ((.0180, -.0040), (-.0550, -.0040), (-.0550, .0270), (-.0420, .0270), (-.0420, .0230), (-.0370, .0230), (-.0370, .0290), (-.0230, .0290), (-.0230, .0095), (.0180, .0095))], WHITE)


def screen(s, at):
    box = lambda a, b: [at(-a, -b + .0020), at(a, -b + .0020), at(a, b + .0020), at(-a, b + .0020)]
    s.shape(box(.0630, .0530), WHITE, [box(.0510, .0415)])
    x0, x1 = sorted((at(-.0250, 0)[0], at(.0250, 0)[0]), key=s.at)
    s.text("T.V", "bold", x0, x1, .9960, .0260, WHITE, like="T")


def radiator(s, at):
    s.shape([at(p, q) for p, q in ((-.0450, .0390), (.0480, .0390), (.0480, .0310), (.0340, .0310), (.0340, .0250), (.0480, .0250), (.0480, -.0330), (.0330, -.0380), (.0240, -.0460), (.0240, -.0560), (.0140, -.0560), (.0110, -.0480),
                                      (-.0210, -.0480), (-.0210, -.0560), (-.0310, -.0560), (-.0330, -.0470), (-.0450, -.0470))], WHITE)
    for i in range(6):
        s.line([at(-.0320 + i * .0125, .0320), at(-.0320 + i * .0125, -.0400)], .0022, BLACK)


def plug(s, at):
    for q in (.0180, -.0170):
        s.shape([at(-.0470, q - .0065), at(-.0050, q - .0065), at(-.0050, q + .0065), at(-.0470, q + .0065)], WHITE)
    s.shape([at(*p) for p in soft([(-.0125, .0370, 1), (-.0080, .0370, 1), (.0100, .0360, 1), (.0300, .0330, 1), (.0400, .0230, 1), (.0480, .0080), (.0480, -.0060), (.0400, -.0220, 1), (.0300, -.0320, 1), (-.0080, -.0360, 1), (-.0125, -.0360, 1)], 4)], WHITE)


def tap(s, at):
    s.shape([at(*p) for p in ((-.0220, .0290), (.0540, .0290), (.0540, .0440), (-.0220, .0440))], WHITE)
    s.shape([at(*p) for p in ((.0080, .0300), (.0240, .0300), (.0210, .0220), (.0270, .0130), (.0050, .0130), (.0110, .0220))], WHITE)
    s.shape([at(*p) for p in soft([(-.0480, -.0500, 1), (-.0470, -.0210), (-.0380, -.0010), (-.0200, .0115), (.0050, .0140, 1), (.0270, .0140, 1), (.0400, .0110), (.0520, .0170, 1), (.0620, .0170, 1), (.0620, -.0160, 1), (.0500, -.0160, 1), (.0380, -.0200), (.0180, -.0260),
                                   (-.0020, -.0210), (-.0110, -.0160, 1), (-.0140, -.0260), (-.0140, -.0500, 1)], 6)], WHITE)


def stripes(s, tops, k, span, low=.6590, high=.8890, wide=.0620, lean=.1160):
    """Red bars that lean, cut off at the edges of `span`. k: which way their feet go."""
    a, b = span
    for y in tops:
        bar = [(y, high), (y + wide, high), (y + wide + k * lean, low), (y + k * lean, low)]
        for edge, keep in ((a, 1), (b, -1)):
            cut = []
            for p, q in zip(bar, bar[1:] + bar[:1]):
                inside = [(r[0] - edge) * keep >= 0 for r in (p, q)]
                if inside[0]:
                    cut.append(p)
                if inside[0] != inside[1]:
                    t = (edge - p[0]) / (q[0] - p[0])
                    cut.append((edge, p[1] + (q[1] - p[1]) * t))
            bar = cut
            if not bar:
                break
        if bar:
            s.shape(bar, RED)


def door(s, a, b):
    """The name on a front door, in small letters. a, b: its ends from left to right."""
    along = lambda t: a + (b - a) * t
    s.text("SOS", "regular", along(0), along(.256), .9860, .0590, BLACK, .0016, like="S", apart=.0100)
    s.text("dépannage", "regular", along(.342), along(1), .9860, .0440, BLACK, .0016, apart=.0050)


def tail(s):
    rounded = lambda x0, x1, z0, z1, r: [(cx + r * np.cos(t), cz + r * np.sin(t)) for cx, cz, t0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, .5), (x0 + r, z0 + r, 1), (x1 - r, z0 + r, 1.5)) for t in np.linspace(t0, t0 + .5, 9) * np.pi]
    s.shape(rounded(-.5860, -.0800, 1.3240, 1.8380, .075), WHITE)
    telephone(s, -.3380, 1.4200)
    s.shape(rounded(.0800, .5860, 1.3240, 1.8380, .075), RED)
    for letter, a, b in (("S", .1160, .2520), ("O", .2480, .4060), ("S", .3970, .5330)):
        s.figure(letter, a, b, 1.6210, 1.7960, WHITE)
    for a in (.1140, .2110, .3340, .4310):
        s.figure("9", a, a + .1010, 1.4840, 1.6130, WHITE)
    s.shape([(.3140, 1.5320), (.3340, 1.5320), (.3340, 1.5530), (.3140, 1.5530)], WHITE)
    s.text("dépannage", "bold", .1140, .5310, 1.3950, .0440, WHITE)
    stripes(s, [.0740 + .1380 * i for i in range(-2, 5)], 1, (.0120, .6640), .6520, .8810, .0700, .1000)


def draw():
    left, right, back = Side(0, lambda y: FRONT - y), Side(1, lambda y: y - BACK), Side(2, lambda x: x + HALF)
    field(left, lambda u: .2900 - u)
    field(right, lambda u: u - 1.9100)
    trades(right, [-1.8270 + .3700 * i for i in range(6)])
    trades(left, [.0580 - .3765 * i for i in range(5, -1, -1)])
    # On both sides from the tail lamp to the front edge of the door. The feet point backwards.
    stripes(right, [-2.0050 + .1340 * i for i in range(-1, 26)], -1, (-2.0600, 1.4660))
    stripes(left, [1.1900 - .0620 - .1343 * i for i in range(-2, 25)], -1, (-2.0600, 1.4660))
    door(left, 1.2330, .5870)
    door(right, .5020, 1.1480)
    tail(back)
    return [np.asarray(l.resize((SIZE, SIZE), Image.BOX), float) / 255 for l in layers]


if __name__ == "__main__":
    ink = draw()
    Image.fromarray((np.stack(ink, 2) * 255 + .5).astype("uint8")).save(OUT, optimize=True)
    if "--sheet" in sys.argv:
        paint = [np.array(c) / 255 for c in ((0xd8, 0x37, 0x1e), (0x1b, 0x1c, 0x20), (0xf4, 0xf5, 0xf5), (0xe2, 0xe4, 0xde))]
        rest = 1 - sum(ink)
        Image.fromarray((sum(a[..., None] * c for a, c in zip([*ink, rest], paint)) * 255).clip(0, 255).astype("uint8")).save(sys.argv[sys.argv.index("--sheet") + 1])
    print("wrote", os.path.normpath(OUT))
