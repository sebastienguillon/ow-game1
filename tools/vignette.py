"""The vignette of 1984: the yearly car tax, a paper hexagon stuck to the inside of the windscreen, in its lower corner on the passenger's side.

  python tools/vignette.py                    draws the sticker and finds its place on every model (half a minute)
  python tools/vignette.py golf1 bx           only these models; the others stay as they are
  python tools/vignette.py --sheet out.png    also a picture of the corner of each windscreen with the sticker on it. Look at it after a change to a model.
Run it with the Python of tools/paris/.venv (numpy, scipy, shapely, Pillow).

It writes assets/vehicles/vignette.png and scripts/vehicles/vignette_places.gd. Run it after making or changing a model, and give a new one its line in SERIES.

What it looked like, from a scan of an original and from people who collect them (docs/PERIOD_DETAILS.md has the sources): violet paper, a dark green 84,
black print, 55 x 64 mm, brown on its back. It was sold in November 1983 and held from December to the end of November 1984. The letter at the top
is the series: the tax went by fiscal horsepower and by the age of the car.
    up to 5 years old:   A 1-4 CV   B 5-7   C 8-9   D 10-11   E 12-16   F 17 and more
    from 5 to 20 years:  H 1-4 CV   J 5-7   K 8-9   L 10-11   M 12-16   N 17 and more
    G: free, for whoever paid no tax
Paper that has faded in the sun turns pink, and its figures blue: many of those on sale today look like that.
"""
import json
import os
import sys
import urllib.request
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

from vehicle_doors import MODELS, load, pieces_of

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(MODELS, "vignette.png")
OUT = os.path.join(HERE, "..", "scripts", "vehicles", "vignette_places.gd")
FONTS = os.path.join(HERE, "blender", "raw")        # TeX Gyre, downloaded the first time

# The series of each model. Fiscal horsepower from the lists of 1983 and 1984 where they have the car, or else from its engine; the age is that of the car our model shows.
SERIES = {
    "renault4": "A", "hatch205": "A", "laureate": "A", "visa": "A", "supercinq": "A", "panda": "A",
    "audi80": "B", "bx": "B", "fiesta": "B", "golf1": "B", "horizon": "B", "peugeot305": "B", "renault9": "B", "renault14": "B", "renault11": "B", "samba": "B", "solara": "B", "talbot1510": "B", "renault20": "B", "rancho": "B", "escort": "B", "delta": "B", "a112": "B",
    "trafic": "B", "trafic_sos": "B",
    "peugeot505": "C", "talbot1308": "C", "j9": "C", "espace": "C",
    "e21": "D", "ritmo": "D", "saab99": "D", "volvo245": "D", "w123": "D",
    "porsche911": "E", "porsche911_open": "E", "renault30": "E", "renault25": "E", "a310": "E",
    "targa": "F", "targa_open": "F", "corniche": "F", "w116": "F", "mulsanne": "F", "f275": "N", "countach": "F", "testarossa": "F", "camargue": "F", "rangerover": "F", "xj6": "F", "xj12": "F",
    "rolltop": "H", "cinquecento": "H", "renault4_f4": "H", "ami8": "H",
    "renault5": "J", "renault12": "J", "alfasud": "J", "beetle": "J", "gs": "J", "simca1100": "J", "estafette": "J", "mini": "J", "simca1301": "J", "peugeot104": "J",
    "coupe": "K", "w115": "K", "j7": "K", "typeh": "K", "taunus": "K", "renault16": "K",
    "peugeot504": "L", "manta": "L", "sg2": "L", "mantab": "L",
    "cx": "M",
    "v8gt": "N", "mustang_marginal": "N",
    # Taxis paid no tax.
    "peugeot504_taxi": "G", "peugeot505_taxi": "G", "w123_taxi": "G", "talbot1510_taxi": "G"}
# Buses paid none either, the Lincoln wears American plates, and nobody says whether the State, the post and the fire brigade had stickers on theirs.
NONE = ("sc10", "pr180", "landau", "renault12_police", "renault4_ptt", "jn90", "berliet770")

LETTERS = "ABCDEFGHJKLMN"       # their cells in the picture, row by row; the next one is the back
CELLS = 4                       # per row and per column
CELL = 256                      # pixels
FINE = 8
RIM = 10 / 255                  # paper left around the hexagon in its cell (Vignette.RIM)
WIDE, HIGH = .055, .064         # of the sticker (m)

PAPER, GREEN, BLACK, BACK = (168, 108, 204), (14, 62, 64), (22, 12, 30), (186, 160, 130)

# Everything below is measured in the scan, enlarged four times: the hexagon reaches from 45 to 960 and from 30 to 1097.
LEFT, RIGHT, TOP, BOTTOM = 45, 960, 30, 1097


def fetch(name):
    path = os.path.join(FONTS, "texgyre%s.otf" % name)
    if not os.path.exists(path):
        os.makedirs(FONTS, exist_ok=True)
        urllib.request.urlretrieve("https://mirrors.ctan.org/fonts/tex-gyre/opentype/" + os.path.basename(path), path)
    return path


class Sheet:
    """One cell of the picture."""

    def __init__(self, paper):
        self.im = Image.new("RGB", (CELL * FINE, CELL * FINE), paper)
        self.draw = ImageDraw.Draw(self.im)

    def px(self, x, y):
        k = CELL * FINE
        return (RIM + (x - LEFT) / (RIGHT - LEFT) * (1 - 2 * RIM)) * k, (RIM + (y - TOP) / (BOTTOM - TOP) * (1 - 2 * RIM)) * k

    def shape(self, points, ink):
        self.draw.polygon([self.px(*p) for p in points], ink)

    def oval(self, x, y, a, b, ink, k=2.6):
        t = np.linspace(0, 2 * np.pi, 120, endpoint=False)
        c, s = np.cos(t), np.sin(t)
        self.shape(list(zip(x + a * np.sign(c) * abs(c) ** (2 / k), y + b * np.sign(s) * abs(s) ** (2 / k))), ink)

    def rule(self, y, thick=4.5):
        """A line right across the hexagon."""
        slope = min(y - TOP, BOTTOM - y) / ((BOTTOM - TOP) / 4)
        half = (RIGHT - LEFT) / 2 * min(slope, 1)
        mid = (LEFT + RIGHT) / 2
        self.shape([(mid - half, y - thick / 2), (mid + half, y - thick / 2), (mid + half, y + thick / 2), (mid - half, y + thick / 2)], BLACK)

    def text(self, words, font, left, right, high, low, like="H", up=False, fat=0):
        """Type that fills the place from left to right. The capital `like` reaches from high to low. up: it reads from the bottom to the top."""
        f = ImageFont.truetype(fetch(font), 400)
        x0, _, x1, _ = f.getbbox(words)
        _, y0, _, y1 = f.getbbox(like)
        pad = 200
        mask = Image.new("L", (int(x1 - x0), int(y1 - y0) + 2 * pad))
        ImageDraw.Draw(mask).text((-x0, pad - y0), words, 255, f, stroke_width=fat)
        share = pad / (y1 - y0)
        if up:
            mask = mask.rotate(90, expand=True)
            (a, b), (c, e) = self.px(left - (right - left) * share, high), self.px(right + (right - left) * share, low)
        else:
            (a, b), (c, e) = self.px(left, high - (low - high) * share), self.px(right, low + (low - high) * share)
        mask = mask.resize((round(c - a), round(e - b)), Image.LANCZOS)
        self.im.paste(BLACK, (round(a), round(b)), mask)

    def small(self):
        return self.im.resize((CELL, CELL), Image.LANCZOS)


def front(letter, number):
    s = Sheet(PAPER)
    s.oval(326, 402, 162, 124, GREEN, 2.3)
    s.oval(320, 660, 183, 168, GREEN, 2.3)
    s.oval(327, 447, 28, 41, PAPER)
    s.oval(321, 629, 35, 46, PAPER)
    s.shape([(695, 284), (838, 284), (838, 604), (880, 604), (880, 752), (838, 752), (838, 828), (693, 828), (693, 752), (519, 752), (522, 604)], GREEN)
    s.shape([(694, 455), (694, 605), (616, 605)], PAPER)
    for y in (100, 198, 296.5, 830.5, 933, 1030):
        s.rule(y)
    f = ImageFont.truetype(fetch("heros-bold"), 400)
    half = (f.getbbox(letter)[2] - f.getbbox(letter)[0]) / (f.getbbox("R")[2] - f.getbbox("R")[0]) * 35
    s.text(letter, "heros-bold", 508 - half, 508 + half, 113, 188, fat=9)
    s.text("TAXE SUR LES AUTOMOBILES 1983-1984", "heros-bold", 210, 756, 232, 256)
    for i, c in enumerate(number):
        thin = c == "1"
        mid = 311 + i * 52
        s.text(c, "termes-bold", mid - (11 if thin else 17), mid + (11 if thin else 17), 850, 918, like="0")
    s.text("RÉPUBLIQUE FRANÇAISE", "adventor-bold", 327, 670, 970, 997)
    s.text("IMP-TPF-Périgueux", "heros-bold", 53, 66, 475, 672, up=True)
    return s.small()


def picture():
    out = Image.new("RGB", (CELL * CELLS, CELL * CELLS), PAPER)
    rng = np.random.default_rng(1984)
    for i, letter in enumerate(LETTERS):
        number = "%02d%06d" % (rng.integers(1, 30), rng.integers(10000, 999999))
        out.paste(front(letter, number), (i % CELLS * CELL, i // CELLS * CELL))
    i = len(LETTERS)
    out.paste(Sheet(BACK).small(), (i % CELLS * CELL, i // CELLS * CELL))
    out.save(PICTURE, optimize=True)


# --- Where it goes ---------------------------------------------------------------------------

STEP = .002             # a pixel of the search (m)
CLEAR = .014            # room between the sticker and the rubber or a wiper
ABOVE = .10             # whatever stands up to this far in front of the pane hides it
LIFT = .0012            # how far the paper lies in front of the pane and behind it: nothing flickers, and nobody sees the gap


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def screen_of(model):
    """The triangles of the windscreen, and all of the body."""
    parts = load(model)
    v, _, tri = parts["glass"]
    faces = v[tri]
    cross = np.cross(faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0])
    ahead = (unit(cross + 1e-12)[:, 2] < -.25) & (faces.mean(1)[:, 1] > .75)       # the flattest screen, the Countach's, faces .31 ahead
    piece = pieces_of(v, tri)
    size = np.bincount(piece[ahead], np.linalg.norm(cross[ahead], axis=1))
    body, _, corners = parts["body"]
    return faces[piece == size.argmax()], body[corners]


def heights(faces, frame, lo, shape):
    """How high the faces rise above the plane of the frame (across, up, out) on a grid: the highest, or -9 where there is none."""
    out = np.full(shape, -9.0)
    for f in (faces @ frame.T):
        a, b, c = f[:, :2]
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-10:
            continue
        i0, j0 = np.maximum(np.ceil((f[:, :2].min(0) - lo) / STEP).astype(int), 0)
        i1, j1 = np.minimum(np.floor((f[:, :2].max(0) - lo) / STEP).astype(int), (shape[0] - 1, shape[1] - 1))
        if i1 < i0 or j1 < j0:
            continue
        x, y = np.meshgrid(lo[0] + np.arange(i0, i1 + 1) * STEP, lo[1] + np.arange(j0, j1 + 1) * STEP, indexing="ij")
        s = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / d
        t = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / d
        h = np.where((s >= -1e-6) & (t >= -1e-6) & (s + t <= 1 + 1e-6), f[0, 2] + s * (f[1, 2] - f[0, 2]) + t * (f[2, 2] - f[0, 2]), -9.0)
        part = out[i0:i1 + 1, j0:j1 + 1]
        np.maximum(part, h, out=part)
    return out


def frame_at(normal):
    """Across (to the right, as one stands before the car), up along the pane, and out of it."""
    across = unit(np.cross([0, 1, 0], normal))
    return np.array([across, np.cross(normal, across), normal])


HEX = [(0, 0), (0, .5), (.5, .25), (.5, -.25), (0, -.5), (-.5, -.25), (-.5, .25)]      # its middle, then round from the top


def inside_hex(x, y, more=0.0):
    a, b = WIDE / 2 + more, HIGH / 2 + more * 1.15
    return (abs(x) <= a) & (abs(y) <= b - abs(x) * (b / 2) / a)


def drop(faces, point, along):
    """Where a line hits the faces: the outermost place along it, and the face."""
    a, e1, e2 = faces[:, 0], faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0]
    p = np.cross(along, e2)
    det = (e1 * p).sum(1)
    det = np.where(abs(det) < 1e-12, 1e-12, det)
    s = ((point - a) * p).sum(1) / det
    q = np.cross(point - a, e1)
    t = (q @ along) / det
    d = (e2 * q).sum(1) / det
    ok = (s > -1e-5) & (t > -1e-5) & (s + t < 1 + 1e-5) & (abs(d) < .05)
    if not ok.any():
        return None
    k = np.where(ok, d, -9).argmax()
    return point + along * d[k], k


def place(model):
    pane, body = screen_of(model)
    # The corner on the passenger's side (+x), seen square to the glass there.
    middle = pane.mean(1)
    low, high = pane[..., 1].min(), pane[..., 1].max()
    near = (middle[:, 0] > pane[..., 0].max() * .45) & (middle[:, 1] < low + (high - low) * .5)
    if not near.any():
        near = middle[:, 0] > 0
    cross = np.cross(pane[near, 1] - pane[near, 0], pane[near, 2] - pane[near, 0])
    normal = unit(cross.sum(0))
    for _ in range(3):
        frame = frame_at(normal)
        q = pane[pane[..., 0].max(1) > 0] @ frame.T
        lo, hi = q[..., :2].min((0, 1)) - .02, q[..., :2].max((0, 1)) + .02
        shape = tuple(np.ceil((hi - lo) / STEP).astype(int) + 1)
        glass = heights(pane, frame, lo, shape)
        depth = (body @ frame.T)[..., 2]
        flat = body[(depth.max(1) > q[..., 2].min() - .02) & (depth.min(1) < q[..., 2].max() + ABOVE)]
        metal = heights(flat, frame, lo, shape)
        free = (glass > -8) & ((metal < glass) | (metal > glass + ABOVE))
        # The whole hexagon with some room around it must lie on free glass.
        n = int((HIGH / 2 + CLEAR + .01) / STEP) + 1
        x, y = np.meshgrid(np.arange(-n, n + 1) * STEP, np.arange(-n, n + 1) * STEP, indexing="ij")
        fits = ndimage.binary_erosion(free, inside_hex(x, y, CLEAR))
        if not fits.any():
            return "no room for it", None
        i, j = np.nonzero(fits)
        # As deep in the corner as it goes: its lower edge first, for the sides of many a screen lean in.
        best = (i * 1.0 + j * 1.3).argmin()
        spot = np.array([lo[0] + i[best] * STEP, lo[1] + j[best] * STEP, 0])
        spot[2] = glass[i[best], j[best]]
        at = spot @ frame
        around = [drop(pane, at + frame[0] * px * WIDE * 1.0 + frame[1] * py * HIGH * 1.0, normal) for px, py in HEX]
        points = np.array([a[0] for a in around])
        # The plane that these seven lie in best.
        turned = np.linalg.svd(points - points.mean(0))[2][2]
        normal = turned if turned[2] < 0 else -turned
    frame = frame_at(normal)
    # The glass is bent and made of flat pieces: the paper follows it, and clears it everywhere.
    points, normals = [], []
    soft = {}
    v, back = np.unique(np.round(pane.reshape(-1, 3), 4), axis=0, return_inverse=True)
    face = np.cross(pane[:, 1] - pane[:, 0], pane[:, 2] - pane[:, 0])
    smooth = np.zeros_like(v)
    for k in range(3):
        np.add.at(smooth, back.ravel().reshape(-1, 3)[:, k], face)
    smooth = unit(smooth)
    for px, py in HEX:
        p, k = drop(pane, at + frame[0] * px * WIDE + frame[1] * py * HIGH, normal)
        a, b, c = pane[k]
        w = np.linalg.lstsq(np.array([a, b, c]).T, p, rcond=None)[0]
        points.append(p)
        normals.append(unit(w @ smooth[back.ravel().reshape(-1, 3)[k]]))
    points = np.array(points)
    worst = [0.0, 0.0]
    for k in range(6):
        a, b, c = points[0], points[1 + k], points[1 + (k + 1) % 6]
        for s in np.linspace(0, 1, 9):
            for t in np.linspace(0, 1 - s, 9):
                p = a + s * (b - a) + t * (c - a)
                hit = drop(pane, p, normal)
                if hit is not None:
                    d = (hit[0] - p) @ normal
                    worst = [max(worst[0], d), max(worst[1], -d)]
    out, behind = LIFT + worst[0], LIFT + worst[1]
    if max(out, behind) > .004:
        return f"the glass is too uneven there ({out * 1000:.1f} mm)", None
    data = {"cell": LETTERS.index(SERIES[model]), "at": np.round(points, 4).ravel().tolist(), "normals": np.round(normals, 3).ravel().tolist(),
            "lift": [round(out, 4), round(behind, 4)]}
    return data, (lo, shape, frame, glass, metal, spot)


def look(model, seen):
    """The corner of the screen as the search saw it, with the sticker on it."""
    lo, shape, frame, glass, metal, spot = seen
    rgb = np.zeros(shape + (3,), np.uint8) + 255
    rgb[glass > -8] = (190, 214, 226)
    cover = (metal > glass) & (metal < glass + ABOVE) | ((glass < -8) & (metal > -8))
    shade = np.clip(90 + (metal - np.median(glass[glass > -8])) * 900, 30, 170)
    rgb[cover] = np.repeat(shade[cover][:, None], 3, 1).astype(np.uint8)
    im = Image.fromarray(rgb.transpose(1, 0, 2)[::-1])
    sheet = Image.open(PICTURE)
    cell = LETTERS.index(SERIES[model])
    k = 2
    im = im.resize((im.width * k, im.height * k))
    e = round(RIM * CELL)
    art = sheet.crop((cell % CELLS * CELL + e, cell // CELLS * CELL + e, (cell % CELLS + 1) * CELL - e, (cell // CELLS + 1) * CELL - e)).resize((round(WIDE / STEP * k), round(HIGH / STEP * k)), Image.LANCZOS)
    mask = Image.new("L", art.size)
    ImageDraw.Draw(mask).polygon([((.5 + x) * art.width, (.5 - y) * art.height) for x, y in HEX[1:]], 255)
    x, y = (spot[0] - lo[0]) / STEP * k, im.height - (spot[1] - lo[1]) / STEP * k
    im.paste(art, (round(x - art.width / 2), round(y - art.height / 2)), mask)
    # The part near the corner.
    x0, y0 = max(0, round(x) - 130), max(0, round(y) - 150)
    return im.crop((x0, y0, x0 + 330, y0 + 260))


def work(model):
    data, seen = place(model)
    return model, data, look(model, seen) if seen else None


def main():
    args = sys.argv[1:]
    sheet = args.pop(args.index("--sheet") + 1) if "--sheet" in args else None
    named = [a for a in args if not a.startswith("--")]
    here = {f[:-4] for f in os.listdir(MODELS) if f.endswith(".glb")}
    forgotten = [m for m in here if m not in SERIES and m not in NONE and not m.endswith("_rear")]
    if forgotten:
        raise SystemExit("give these a line in SERIES (or in NONE): " + ", ".join(sorted(forgotten)))
    picture()
    places = {}
    if named and os.path.exists(OUT):
        places = json.loads(open(OUT, encoding="utf-8").read().split("const PLACES := ", 1)[1])
    pictures = []
    failed = False
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 4) - 1)) as pool:
        for model, data, im in pool.map(work, named or sorted(SERIES)):
            if isinstance(data, str):
                print(f"{model}: {data}")
                failed = True
                continue
            places[model] = data
            x, y, z = data["at"][:3]
            print(f"{model:18} {SERIES[model]}  x {x:.3f}  y {y:.3f}  z {z:.3f}  lift {data['lift'][0] * 1000:.1f} and {data['lift'][1] * 1000:.1f} mm")
            pictures.append((model, im))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("class_name VignettePlaces\nextends RefCounted\n## Generated by tools/vignette.py from the car models: do not edit.\n##\n")
        f.write("## Where the tax sticker of 1984 lies on the windscreen of each model that wears one. cell: its place in assets/vehicles/vignette.png, by its series.\n")
        f.write("## at: its middle and its six corners on the pane, round from the top, as one sees them from in front (x, y, z). normals: those of the glass there.\n")
        f.write("## lift: how far the front lies before the pane, and the back behind it (m).\n\n")
        f.write(f'const LETTERS := "{LETTERS}"\nconst BACK := {len(LETTERS)}      ## The cell of the back.\n')
        f.write("const PLACES := {\n" + ",\n".join(f'"{m}": ' + json.dumps(places[m], separators=(",", ":")) for m in sorted(places)) + "\n}\n")
    if sheet and pictures:
        columns = 8
        out = Image.new("RGB", (338 * columns, 280 * -(-len(pictures) // columns)), "white")
        for k, (model, im) in enumerate(pictures):
            out.paste(im, (k % columns * 338, k // columns * 280 + 14))
            ImageDraw.Draw(out).text((k % columns * 338 + 4, k // columns * 280 + 1), f"{model} {SERIES[model]}", fill="black")
        out.save(sheet)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
