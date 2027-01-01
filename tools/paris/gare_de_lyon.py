"""The Gare de Lyon from the inside, as it was in 1984: for railway.py, which writes it to assets/paris/station_lyon.bin (Terminus in scripts/rail/ shows it).

From the street one sees the landmark (gare_de_lyon in monuments_east.py), a shell without a floor. This is everything behind its doors: the hall with the ticket windows along the front, the
concourse before the restaurant, both sheds with their iron, the platforms with their roofs, and the tracks as far as the throat. Everything is measured along the station's own axes (railway.py): u along the
tracks, v across them, and heights as the game counts them. The tracks come from a photo of the IGN of 12 May 1986, the inside from photos of 1980 to 1993 (research folder, Railway/Gare de Lyon).

Made up, because no photo shows it: what the ticket windows look like, and the painting above them, which is ours and not that of the station. Left out so far: the escalators to the RER and what lies below.
"""
import numpy as np
import shapely
from shapely import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

from notre_dame import UP, Frame, Model

FLOOR = 10.85                                    # The platforms and the halls,
RAIL = 10.30                                     # the top of the rails,
BED = RAIL - .17                                 # the gravel between them,
LOW = FLOOR - .18                                # and the platforms for the luggage.
STREET = 10.77                                   # The forecourt.
SHED = (26.0, 211.0)                             # The sheds, from where to where along the tracks,
HALVES = (20.5, 61.5)                            # the middle of each,
WIDE = 20.5                                      # half as wide,
EAVE, RISE = 24.85, .4                           # and their roofs: height beside the walls, and how steep.
BAYS = 15
WALLS = (.35, 81.65)                             # The inner side of their outer walls.
ROW = 41.0                                       # The columns between them.
HEAD = 58.0                                      # Where the tracks begin.
DEPARTS = 47.0                                   # Where the great boards hang.
BACK = 9.0                                       # The wall below the restaurant, towards the trains,
HALL = (-5.35, 8.4, 10.6, 86.6)                  # and the hall with the ticket windows behind it: u, u, v, v.
CEILING = 16.85
DOORS = [(21.3, 24.04), (25.25, 28.33), (29.15, 32.24), (33.06, 36.18), (36.96, 40.09), (40.95, 44.03), (44.82, 47.94), (48.76, 51.88), (52.67, 55.79), (56.6, 59.69), (60.5, 63.6), (64.5, 67.54),
         (68.7, 71.45), (72.66, 75.39)]          # Those in the front, as the landmark has them (v),
OPEN = (2, 3, 6, 7, 10, 11)                      # and which of them stand open.
WAYS = (20.5, 35.5, 46.5, 61.5, 76.5)            # From that hall to the concourse (v), this wide and high:
WAY = (3.4, 3.3)
ARCHES = (5.5, 13.0, 20.5, 28.0, 35.5, 46.5, 54.0, 61.5, 69.0, 76.5)
STAIRS = 20.5                                    # The stairs to the restaurant, on both sides of this.

# The middles of the tracks beyond the platforms (u, v), as the photo has them; between HEAD and the first point they are straight.
TRACKS = {
    "M": [(300, 7.05), (350, 7.05), (370, 7.4), (400, 8.9), (420, 12.0), (450, 19.8), (470, 26), (490, 32.5), (510, 38.5), (530, 43.8), (550, 48), (570, 51.4), (590, 53.6), (620, 54.6)],
    "L": [(300, 10.6), (350, 10.6), (370, 10.9), (400, 12.4), (420, 15.6), (450, 23.3), (470, 29.5), (490, 35.5), (505, 39), (520, 42.5), (540, 46.5), (560, 50.2), (580, 53), (600, 54.2), (620, 54.6)],
    "K": [(300, 19.0), (350, 18.8), (370, 19.0), (400, 20.7), (420, 23.9), (450, 31.9), (470, 37.6), (490, 42), (510, 45.5), (530, 49), (550, 52.2), (570, 55), (590, 57), (620, 58.4)],
    "J": [(300, 22.5), (350, 22.3), (370, 22.5), (400, 24.2), (420, 27.4), (450, 35.3), (470, 41), (490, 45), (510, 48), (530, 51), (550, 54), (570, 57.8), (590, 60.6), (620, 62.6)],
    "I": [(300, 31.0), (350, 30.8), (370, 31.1), (400, 33.1), (420, 36.6), (450, 43.5), (470, 47.6), (490, 50.5), (510, 52.6), (530, 55), (550, 58.5), (570, 62), (590, 65), (605, 66.2), (620, 66.4)],
    "H": [(300, 34.5), (350, 34.3), (370, 34.6), (400, 36.6), (420, 40.1), (450, 46.9), (470, 50.2), (485, 51.6), (500, 52.2), (520, 54), (540, 57.5), (560, 61.5), (580, 65), (600, 68.5), (620, 70.1)],
    "G": [(300, 43.75), (370, 43.6), (400, 45.1), (420, 48), (450, 53.7), (470, 58.2), (490, 62.2), (510, 65), (530, 65.6), (550, 65), (575, 64.4), (596, 63.7), (620, 62.6)],
    "D": [(300, 65.75), (370, 65.1), (400, 65.9), (420, 67.3), (450, 70.6), (470, 72), (490, 73.7), (510, 76), (530, 77.8), (550, 78.6), (575, 78.9), (600, 79.6), (620, 80.2)],
    "1": [(225, 88.0), (400, 87.9), (450, 87.4), (500, 87), (530, 88.2), (550, 90), (570, 91.6), (590, 92.4), (620, 92.6)],
    "3": [(225, 91.2), (400, 91.1), (450, 90.7), (500, 91), (530, 92), (550, 93.5), (575, 95.6), (600, 96.5), (620, 96.4)],
    "5": [(225, 100.5), (400, 100.4), (450, 100.3), (500, 99.5), (550, 98.6), (580, 98.9), (600, 99.5), (620, 100.1)],
    "7": [(225, 103.9), (400, 103.7), (450, 103.6), (500, 103), (550, 102.2), (580, 102.6), (600, 103.3), (620, 103.9)],
    "9": [(225, 113.2), (400, 113.2), (450, 113.2), (500, 112.5), (550, 110.8), (600, 108.3), (620, 107.6)],
    "11": [(225, 116.6), (400, 116.6), (450, 116.6), (500, 115.4), (550, 113.9), (600, 112), (620, 111.4)],
    "13": [(225, 126.5), (400, 126.5), (450, 126.3), (500, 125), (550, 123.7), (600, 121.2), (620, 120.1)],
    "15": [(225, 130.0), (400, 129.9), (450, 129.7), (500, 128.5), (550, 127), (600, 124.6), (620, 123.9)]}
NUMBERED = 223.0                                 # There those with a number begin.
OFF = 1.70                                       # From the middle of a track to the edge of a platform.
# The platforms: what bounds each on its lower and its upper side (a track, or a line of points), from where to where, whether it is one for luggage,
# and its roofs: from, to, 0 for the white ones of the sheds' ends, 1 for the older dark ones, 2 for those of pale sheet.
SIDE = [(58, .35), (211, .35), (212, -1.2), (345, -1.2), (346, -3.4), (381, -3.4), (400, -1.8), (420, .6), (435, 3.8), (450, 7.6), (460, 11), (470, 14.9), (480, 19.5)]
FAR = [(205, 138.2), (620, 138.2)]
PLATFORMS = [(SIDE, "M", 480, 0, [(213, 413, 0)]), ("L", "K", 478, 0, [(213, 272, 0), (272, 413, 1)]), ("J", "I", 478, 0, [(213, 272, 0), (272, 413, 1)]), ("H", "G", 452, 0, [(214, 392, 0)]),
             ("G", "F", 446, 1, []), ("F", "E", 448, 0, [(214, 391, 0)]), ("E", "D", 449, 1, []), ("D", "C", 455, 0, [(214, 393, 0)]), ("C", "1", 482, 0, [(218, 258, 0), (258, 415, 1)]),
             ("3", "5", 540, 0, [(218, 257, 0), (257, 415, 1), (415, 485, 2)]), ("7", "9", 590, 0, [(218, 258, 0), (258, 415, 1), (415, 532, 2)]), ("11", "13", 598, 0, [(218, 269, 0), (269, 416, 1), (416, 532, 2)]),
             ("15", FAR, 598, 0, [(218, 259, 0), (259, 416, 1), (416, 532, 2)])]
RAMP = 7.0                                       # Each ends in a ramp down to the gravel: nobody is ever caught down there.
# The ground of the map goes inside this (u, v), and the gravel of the throat lies there instead: a lower and an upper edge.
LOWER = [(-6.2, .35), (211, .35), (211.01, -1.2), (345, -1.2), (345.01, -3.4), (381, -3.4), (400, -1.8), (420, .6), (435, 3.8), (450, 7.6), (460, 11), (470, 14.9), (480, 19.5), (490, 28), (510, 35), (530, 40), (550, 44.5), (570, 48), (612, 51)]
UPPER = [(-6.2, 81.65), (205, 81.65), (205.01, 138.2), (545, 138.2), (565, 136.5), (612, 136.5)]
END = 612.0

# --- What things are made of: colour, and what terminus.gdshader makes of it (a layer of the photographed surfaces, or a part) with its roughness or kind.
PLAIN, ROOF, SIGN, LAMP, WINDOW, ROOM, NEON, BOARD, CLOCK = 20, 21, 22, 23, 24, 25, 26, 27, 28
LOOKS = {}


def look(name, color, part, kind=.6):
    LOOKS[name] = (len(LOOKS), color, part, kind)
    return len(LOOKS) - 1


IRON = look("iron", (.052, .046, .040), PLAIN, .55)                  # the sheds, brown black with soot
GREEN = look("green", (.075, .115, .085), PLAIN, .5)                 # doors and panels
CREAM = look("cream", (1.20, 1.10, .90), 1)                          # pilasters, painted plaster
FRIEZE = look("frieze", (.80, .68, .48), 1)
STONE = look("stone", (1.05, 1.0, .92), 0)
CARVED = look("carved", (.98, .93, .85), 0)
ASPHALT = look("asphalt", (.98, .95, .90), 6)
TILES = look("tiles", (1.0, .96, .90), 11)
EDGE = look("edge", (1.25, 1.22, 1.15), 5)
CONCRETE = look("concrete", (.9, .87, .82), 7)
WHITE = look("white", (.62, .62, .59), PLAIN, .45)
CANOPY = look("canopy", (.50, .50, .47), PLAIN, .6)
DARK = look("dark", (.075, .072, .068), PLAIN, .7)
PALE = look("pale", (.30, .30, .28), PLAIN, .6)
BOARDS = look("boards", (.215, .135, .062), PLAIN, .75)              # the lower part of the roof
SHEET = look("sheet", (.030, .029, .028), PLAIN, .8)                 # the dark bands across it
SKY = look("sky", (1, 1, 1), ROOF)
PANES = look("panes", (1, 1, 1), WINDOW)
LIT = look("lit", (1, .78, .46), ROOM)
LAMPS = look("lamps", (1, 1, 1), LAMP)
SIGNS = look("signs", (1, 1, 1), SIGN)
BRASS = look("brass", (.34, .23, .08), PLAIN, .35)
WOOD = look("wood", (.115, .060, .028), PLAIN, .45)
RED = look("red", (.36, .03, .025), PLAIN, .4)
YELLOW = look("yellow", (.62, .40, .03), PLAIN, .5)
DEPARTURES = look("departures", (1, 1, 1), BOARD)
SLATS = look("slats", (.27, .15, .070), PLAIN, .5)                  # the benches
DIAL = look("dial", (1, 1, 1), CLOCK)
BLUE = look("blue", (.10, .38, 1.0), NEON)
STEEL = look("steel", (.30, .30, .30), PLAIN, .35)
BLACK = look("black", (.018, .018, .018), PLAIN, .45)

E = lambda u: Frame((u, 0, 0), (1, 0, 0))        # boards that look along the tracks (x = v),
W = lambda u: Frame((u, 0, 0), (-1, 0, 0))       # back to the street (x = -v),
N = lambda v: Frame((0, v, 0), (0, 1, 0))        # towards Rue de Chalon (x = -u)
S = lambda v: Frame((0, v, 0), (0, -1, 0))       # and towards Rue de Bercy (x = u)


class Work(Model):
    """Triangles in pieces, by where they are and from how far one sees them. Every corner has its place on the face (m), or in the picture of the signs."""

    def __init__(self):
        super().__init__()
        self.pieces, self.solid, self.lamps, self.at = {}, [], [], ("head", 0)

    def to(self, where, near=0):
        """What follows belongs there. near: 0 for what one sees from afar, 1 for small things."""
        self.at = (where, near)

    def add(self, p, n, finish, uv=None):
        p, n = np.asarray(p, float), np.asarray(n, float)
        if not len(p):
            return
        if n.ndim == 2:
            n = np.repeat(n[:, None], 3, axis=1)
        if uv is None:
            m = n.mean(axis=1)
            t = np.cross(UP, m)
            long = np.linalg.norm(t, axis=1)
            steep = long > .55
            t = np.where(steep[:, None], t / np.maximum(long, 1e-9)[:, None], np.array([1.0, 0, 0]))
            b = np.cross(m, t)
            b /= np.maximum(np.linalg.norm(b, axis=1), 1e-9)[:, None]
            uv = np.stack([(p * t[:, None]).sum(axis=2), (p * b[:, None]).sum(axis=2)], axis=2)
        # Counterclockwise, as one looks at them, whoever drew them.
        turn = (np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) * n.mean(axis=1)).sum(axis=1) < 0
        p, n, uv = (np.where(turn[:, None, None], x[:, ::-1], x) for x in (p, n, uv))
        self.pieces.setdefault(self.at, []).append((p, n, uv, np.full(len(p), finish)))

    def rect(self, F, a0, a1, z0, z1, out, finish, both=False):
        """A flat rectangle on a board. a: along the station's own axis, whichever way the board looks."""
        s = 1 if F.r.sum() > 0 else -1
        x0, x1 = sorted((s * a0, s * a1))
        q = F.at(np.array([(x0, z0), (x1, z0), (x1, z1), (x0, z1)]), np.full(4, out))
        self.quads([q], [F.n], finish)
        if both:
            self.quads([q[::-1]], [-F.n], finish)

    def picture(self, F, a0, a1, z0, z1, out, cell, finish=None):
        """The same with a cell of the picture of the signs: (left, top, right, bottom)."""
        s = 1 if F.r.sum() > 0 else -1
        x0, x1 = sorted((s * a0, s * a1))
        q = F.at(np.array([(x0, z0), (x1, z0), (x1, z1), (x0, z1)]), np.full(4, out))
        l, t, r, b = cell
        w = np.array([(l, b), (r, b), (r, t), (l, t)], float)
        k = np.array([[0, 1, 2], [0, 2, 3]])
        self.add(q[k], np.tile(F.n, (2, 1)), SIGNS if finish is None else finish, w[k])

    def shape(self, F, g, out0, out1, finish, **k):
        """A flat shape drawn in the station's axes, standing out of a board."""
        if F.r.sum() < 0:
            g = shapely.affinity.scale(g, -1, 1, origin=(0, 0))
        self.relief(F, g, out0, out1, finish, **k)

    def cube(self, u0, u1, v0, v1, z0, z1, finish, solid=False, faces="NSEWT"):
        c = {"E": [(u1, v0, z0), (u1, v1, z0), (u1, v1, z1), (u1, v0, z1)], "W": [(u0, v1, z0), (u0, v0, z0), (u0, v0, z1), (u0, v1, z1)], "N": [(u1, v1, z0), (u0, v1, z0), (u0, v1, z1), (u1, v1, z1)],
             "S": [(u0, v0, z0), (u1, v0, z0), (u1, v0, z1), (u0, v0, z1)], "T": [(u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)], "B": [(u0, v1, z0), (u1, v1, z0), (u1, v0, z0), (u0, v0, z0)]}
        n = {"E": (1, 0, 0), "W": (-1, 0, 0), "N": (0, 1, 0), "S": (0, -1, 0), "T": (0, 0, 1), "B": (0, 0, -1)}
        if finish is not None:
            self.quads([c[f] for f in faces], [n[f] for f in faces], finish)
        if solid:
            self.block_off([c[f] for f in "NSEWT"])

    def block_off(self, quads):
        """What nobody gets through: four corners each, counterclockwise as one looks at it."""
        q = np.asarray(quads, float).reshape(-1, 4, 3)
        self.solid.append(np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]))

    def bar(self, a, b, wide, high, finish, up=UP, sides=4):
        """A bar from a to b. sides 2: a flat one, seen from both sides; its width stands along `up`."""
        a, b, up = (np.asarray(x, float) for x in (a, b, up))
        d = (b - a) / np.linalg.norm(b - a)
        r = np.cross(d, up if abs(d @ up) < .99 * np.linalg.norm(up) else (1.0, 0, 0))
        r /= np.linalg.norm(r)
        w = np.cross(r, d)
        h, k = w * high / 2, r * wide / 2
        if sides == 2:
            q = [[a - h, b - h, b + h, a + h], [b - h, a - h, a + h, b + h]]
            self.quads(q, [r, -r], finish)
            return
        self.quads([[a - h + k, b - h + k, b + h + k, a + h + k], [b - h - k, a - h - k, a + h - k, b + h - k], [a + h + k, b + h + k, b + h - k, a + h - k], [a - h - k, b - h - k, b - h + k, a - h + k]], [r, -r, w, -w], finish)

    def lattice(self, a, b, deep, n, finish=None, chord=.13, rod=.07, thick=.10):
        """A girder of two chords and a zigzag between them. a, b: its upper chord; deep: from there to the lower one."""
        finish = IRON if finish is None else finish
        a, b, deep = (np.asarray(x, float) for x in (a, b, deep))
        high = np.linalg.norm(deep)
        up = -deep / high
        self.bar(a, b, thick, chord, finish, up)
        self.bar(a + deep, b + deep, thick, chord, finish, up)
        t = np.linspace(0, 1, n + 1)[:, None]
        p, q = a + (b - a) * t, a + deep + (b - a) * t
        d = (b - a) / np.linalg.norm(b - a)
        side = np.cross(d, up)
        for k in range(n):
            for s, e in ((p[k], q[k + 1]), (q[k], p[k + 1])):
                w = np.cross(side, (e - s) / np.linalg.norm(e - s)) * rod / 2
                self.quads([[s - w, e - w, e + w, s + w], [e - w, s - w, s + w, e + w]], [side, -side], finish)

    def lamp(self, p, size=1.0):
        self.lamps.append((*p, size))


# --- The tracks and the platforms in the plan --------------------------------------------------------------------

def along(line, u):
    """v of a line of points at the places u."""
    q = np.asarray(line, float)
    return np.interp(u, q[:, 0], q[:, 1])


def smoothed(points, start):
    """A track through these points, a point every 2 m along u, without corners."""
    q = np.asarray(points, float)
    u = np.arange(start, END + 30, 2.0)
    v = np.interp(u, q[:, 0], q[:, 1])
    w = np.ones(13) / 13
    for _ in range(3):
        v = np.convolve(np.pad(v, 6, mode="edge"), w, mode="valid")
    return np.column_stack([u, v])


def edge(line, u, side):
    """The edge of a platform beside a track (or a line that is the edge itself)."""
    v = along(line, u)
    if line[0][0] != u[0] and len(line) < 20:
        return np.column_stack([u, v])
    slope = np.gradient(v, u)
    return np.column_stack([u - side * OFF * slope / np.hypot(1, slope), v + side * OFF / np.hypot(1, slope)])


def platforms(tracks):
    """[(outline, outline of its ramp, height, its middle line, roofs)]"""
    out = []
    for low, high, end, luggage, roofs in PLATFORMS:
        start = HEAD if isinstance(low, list) or tracks[low][0, 0] < 100 else 205.2
        u = np.unique(np.r_[start, np.arange(np.ceil(start / 4) * 4, end - RAMP, 4), end - RAMP, end])
        sides = []
        for side, line in ((1, low), (-1, high)):
            if isinstance(line, str):
                t = tracks[line]
                v = np.interp(u, t[:, 0], t[:, 1])
                slope = np.gradient(v, u)
                sides.append(np.column_stack([u, v + side * OFF * np.hypot(1, slope)]))
            else:
                more = np.array([q[0] for q in line if start < q[0] < end])
                sides.append(np.column_stack([u, along(line, u)]))
        flat = u <= end - RAMP
        top = Polygon([*sides[0][flat], *sides[1][flat][::-1]])
        ramp = Polygon([*sides[0][~flat | np.r_[~flat[1:], False]], *sides[1][~flat | np.r_[~flat[1:], False]][::-1]])
        out.append((top, ramp, LOW if luggage else FLOOR, np.column_stack([u, (sides[0][:, 1] + sides[1][:, 1]) / 2, (sides[1][:, 1] - sides[0][:, 1])]), roofs, (low, high)))
    return out


def flat(m, g, z, finish, down=False):
    """A floor, or a ceiling. z: its height, or a function of (u, v)."""
    for part in shapely.get_parts(g):
        if part.geom_type != "Polygon" or part.area < 1e-3:
            continue
        t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(orient(part, 1.0)))).reshape(-1, 4, 2)[:, :3]
        h = z(t) if callable(z) else np.full(t.shape[:2], z)
        p = np.dstack([t, h])
        a, b = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]
        turn = (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0] > 0) == down
        p = np.where(turn[:, None, None], p[:, ::-1], p)
        if finish is not None:
            m.add(p, np.tile(-UP if down else UP, (len(p), 1)), finish)
        yield p


def sides(m, ring, z0, z1, finish, outwards=True, only=None):
    """Upright faces along a line of points, looking to its right (or to its left)."""
    c = np.asarray(ring, float)
    a, b = c[:-1], c[1:]
    d = b - a
    ok = np.hypot(*d.T) > 1e-4
    a, b, d = a[ok], b[ok], d[ok]
    if only is not None:
        k = np.array([only((p + q) / 2) for p, q in zip(a, b)], bool)
        a, b, d = a[k], b[k], d[k]
    if not len(a):
        return
    h = (lambda p, z: np.column_stack([p, z(p) if callable(z) else np.full(len(p), z)]))
    q = np.stack([h(a, z0), h(b, z0), h(b, z1), h(a, z1)], axis=1)
    n = np.column_stack([d[:, 1], -d[:, 0], np.zeros(len(d))]) / np.hypot(*d.T)[:, None]
    if not outwards:
        q, n = q[:, ::-1], -n
    if finish is not None:
        m.quads(q, n, finish)
    m.block_off(q)


# --- The sheds -------------------------------------------------------------------------------------------------------

def roof_at(v, c):
    return EAVE + (WIDE - np.abs(np.asarray(v, float) - c)) * RISE


def shed(m, c):
    u = np.linspace(*SHED, BAYS + 1)
    zone = lambda k: "west" if k < BAYS / 2 else "east"
    for s in (-1, 1):
        n = np.array([0, s * RISE, -1]) / np.hypot(1, RISE)              # down and inwards
        at = lambda a, x: (a, c + s * x, EAVE + (WIDE - x) * RISE)
        def sheet(a, b, x0, x1, finish):
            q = [at(a, x0), at(b, x0), at(b, x1), at(a, x1)]
            m.quads([q if s > 0 else q[::-1]], [n], finish)
        for k in range(BAYS):
            m.to(zone(k))
            a, b = u[k], u[k + 1]
            sheet(a, b, WIDE, 15.4, BOARDS)
            for i, j, f in ((a, a + 1.5, SHEET), (a + 1.5, b - 1.5, SKY), (b - 1.5, b, SHEET)):
                sheet(i, j, 15.4, 2.0, f)
            sheet(a, b, 2.0, 0, SHEET)
            # Ribs over the boards, girders along the roof, and bars of iron that carry the glass.
            for x in np.linspace(a, b, 11)[1:-1]:
                m.bar(np.array(at(x, WIDE)) + n * .05, np.array(at(x, 15.4)) + n * .05, .08, .10, IRON, n)
            for x in np.linspace(a + 1.5, b - 1.5, 5)[1:-1]:
                m.bar(np.array(at(x, 15.4)) + n * .04, np.array(at(x, 2.0)) + n * .04, .06, .08, IRON, n)
            for x in (15.4, 11.9, 8.5, 5.2, 2.0):
                m.lattice(np.array(at(a, x)) + n * .1, np.array(at(b, x)) + n * .1, n * .62, 11)
        for k in range(1, BAYS):
            # The trusses: a lattice rafter on each side, held by rods.
            m.to(zone(k))
            a = u[k]
            m.lattice(np.array(at(a, WIDE)) + n * .12, np.array(at(a, 0)) + n * .12, n * .95, 18, chord=.18, thick=.20)
            joint, mid = (a, c + s * 9.4, EAVE + 1.9), np.array(at(a, 10.2)) + n * 1.0
            m.bar((a, c + s * 19.9, EAVE - .7), joint, .07, .07, IRON)
            m.bar(joint, (a, c, EAVE + WIDE * RISE - 1.2), .06, .06, IRON)
            m.bar(joint, mid, .12, .12, IRON)
            m.bar(joint, (a, c, EAVE + 2.1), .07, .07, IRON)
            # A bracket bends from the wall or the column into the rafter.
            t = np.linspace(0, np.pi / 2, 8)
            arc = lambda r: np.column_stack([np.full(8, a), c + s * (WIDE - .3 - 5.0 + r * np.cos(t)), EAVE - 4.4 + r * np.sin(t) * 1.0])
            outer, inner = arc(5.0), arc(4.55)
            for i in range(7):
                m.bar(outer[i], outer[i + 1], .16, .10, IRON)
                m.bar(inner[i], inner[i + 1], .16, .08, IRON)
                m.bar(inner[i], outer[i + 1], .05, .06, IRON)
        m.bar((u[0], c, EAVE + WIDE * RISE - .15), (u[-1], c, EAVE + WIDE * RISE - .15), .3, .3, IRON) if s > 0 else None
    for k in range(1, BAYS):
        m.to(zone(k))
        m.bar((u[k], c, EAVE + 2.1), (u[k], c, EAVE + WIDE * RISE - 1.0), .06, .06, IRON)
        for x in (-13.5, 0, 13.5):
            # Lamps like bells, on long rods.
            z = EAVE - .2 if x else EAVE + .6
            m.to(zone(k), 1)
            m.bar((u[k], c + x, z + .5), (u[k], c + x, z + (4.5 if x else 1.4)), .03, .03, IRON)
            m.lathe((u[k], c + x, z), [(.34, 0), (.30, .16), (.13, .34), (.07, .5)], 10, GREEN)
            m.lathe((u[k], c + x, z - .12), [(.0, 0), (.16, .03), (.20, .12)], 10, LAMPS)
            m.lamp((u[k], c + x, z - .1), 3.2)


def gable(m, c, u, lintel, towards):
    """The glass wall at the end of a shed, over an iron lintel. towards: 1 if one sees it looking back from the trains."""
    F = E(u) if towards > 0 else W(u)
    m.to("head" if towards > 0 else "east")
    whole = Polygon([(c - WIDE, lintel), (c + WIDE, lintel), (c + WIDE, EAVE), (c, EAVE + WIDE * RISE), (c - WIDE, EAVE)])
    m.shape(F, whole, -.02, 0, PANES, sides=False)
    for x in np.arange(-19.5, 20, 1.5):
        top = float(roof_at(c + x, c))
        big = abs(x % 4.5) < .01
        m.bar((u + towards * .05, c + x, lintel), (u + towards * .05, c + x, top), .16 if big else .07, .18 if big else .08, IRON, (1, 0, 0))
    for z in np.arange(lintel + 2.9, EAVE + WIDE * RISE - .5, 2.9):
        half = min(WIDE, (EAVE + WIDE * RISE - z) / RISE)
        m.bar((u + towards * .06, c - half, z), (u + towards * .06, c + half, z), .14, .16, IRON)
    # The lintel is a girder of its own: two bands with crosses between them.
    m.cube(u - .28, u + .28, c - WIDE, c + WIDE, lintel - .22, lintel, IRON, faces="NSEWTB")
    m.cube(u - .28, u + .28, c - WIDE, c + WIDE, lintel - 1.5, lintel - 1.32, IRON, faces="NSEWTB")
    for o in (-.2, .2):
        m.lattice((u + o, c - WIDE, lintel - .2), (u + o, c + WIDE, lintel - .2), (0, 0, -1.15), 28, thick=.06, rod=.11)


def column(m, u, zone, high=EAVE):
    """One of those between the sheds: riveted boxes of iron on a foot of cast iron."""
    m.to(zone)
    z = FLOOR
    for half, z0, z1 in ((.42, z, z + .9), (.36, z + .9, z + 1.0), (.26, z + 1.0, high - 4.6), (.36, high - 4.6, high - 4.35), (.30, high - 4.35, high - .9), (.44, high - .9, high - .5)):
        m.cube(u - half, u + half, ROW - half, ROW + half, z0, z1, IRON, faces="NSEWTB" if half > .3 else "NSEW")
    m.to(zone, 1)
    for s, F in ((1, N(ROW + .26)), (-1, S(ROW - .26))):
        for z0 in np.arange(z + 1.3, high - 5.2, 1.9):
            m.shape(F, box(u - .20, z0, u + .20, z0 + 1.6).difference(box(u - .12, z0 + .1, u + .12, z0 + 1.5)), 0, .03, IRON)
    h = .42
    m.cube(u - h, u + h, ROW - h, ROW + h, z, z + 2.6, None, solid=True)


def middle_row(m):
    u = np.linspace(*SHED, BAYS + 1)
    for k, x in enumerate(u):
        column(m, x, "head" if k == 0 else "west" if k < BAYS / 2 else "east")
    for k in range(BAYS):
        m.to("west" if k < BAYS / 2 else "east")
        a, b = u[k], u[k + 1]
        for o in (-.22, .22):
            m.lattice((a, ROW + o, EAVE - .35), (b, ROW + o, EAVE - .35), (0, 0, -1.3), 12, thick=.06, rod=.10)
        m.cube(a, b, ROW - .34, ROW + .34, EAVE - .35, EAVE + .2, IRON, faces="NSB")
        for s, x in ((1, a), (-1, b)):
            t = np.linspace(0, np.pi / 2, 7)
            arc = np.column_stack([x + s * (.3 + 2.6 - 2.6 * np.cos(t)), np.full(7, ROW), EAVE - 4.3 + 2.6 * np.sin(t)])
            for i in range(6):
                m.bar(arc[i], arc[i + 1], .22, .14, IRON, (0, 1, .01))


def side_wall(m, v, towards):
    """The long wall beside a shed, from the inside: panels and windows below, a cornice, tall windows in iron frames above."""
    F = N(v) if towards > 0 else S(v)
    u = np.linspace(*SHED, 2 * BAYS + 1)
    z = FLOOR
    for k in range(2 * BAYS):
        zone = "west" if k < BAYS else "east"
        m.to(zone)
        a, b = u[k] + .45, u[k + 1] - .45
        m.rect(F, u[k], u[k + 1], z, z + .55, .06, EDGE)
        m.rect(F, a, b, z + .55, z + 3.5, 0, GREEN)
        m.rect(F, a, b, z + 3.5, z + 6.2, -.12, PANES)
        m.rect(F, u[k], u[k + 1], z + 6.2, z + 7.4, .1, FRIEZE)
        m.rect(F, a, b, z + 7.4, z + 7.9, 0, GREEN)
        m.rect(F, a, b, z + 7.9, z + 12.7, -.15, PANES)
        m.rect(F, u[k], u[k + 1], z + 12.7, EAVE + .1, .05, IRON)
        s = 1 if F.r.sum() > 0 else -1
        x0, x1 = sorted((s * u[k], s * u[k + 1]))
        m.strip(F, x0, x1, [(.1, z + 6.9), (.34, z + 7.05), (.5, z + 7.3), (.5, z + 7.45), (0, z + 7.5)], CARVED, ends=False)
        m.strip(F, x0, x1, [(.1, z + 6.1), (.2, z + 6.16), (.2, z + 6.3), (.1, z + 6.34)], CARVED, ends=False)
        for e, far in ((a, 1), (b, -1)):
            # The sides of both windows.
            for z0, z1, deep in ((3.5, 6.2, -.12), (7.9, 12.7, -.15)):
                q = F.at(np.array([(s * e, z + z0), (s * e, z + z0), (s * e, z + z1), (s * e, z + z1)]), np.array([deep, 0, 0, deep]))
                m.quads([q if far * s > 0 else q[::-1]], [F.r * far * s], GREEN)
        m.to(zone, 1)
        # Bars of the windows, and the leaves of a door in the panels of every third bay.
        for z0, z1, n, rows, deep in ((3.5, 6.2, 5, 3, -.12), (7.9, 12.7, 5, 5, -.15)):
            for x in np.linspace(a, b, n + 1)[1:-1]:
                m.bar((x, v + towards * (deep + .04), z + z0), (x, v + towards * (deep + .04), z + z1), .07, .07, GREEN, (0, 1, 0))
            for y in np.linspace(z0, z1, rows + 1)[1:-1]:
                m.bar((a, v + towards * (deep + .03), z + y), (b, v + towards * (deep + .03), z + y), .05, .05, GREEN)
        mid = (a + b) / 2
        if k % 3 == 1:
            m.shape(F, box(mid - 1.3, z + .05, mid + 1.3, z + 3.2).difference(box(mid - 1.14, z + .05, mid + 1.14, z + 3.05)), 0, .09, CREAM)
            for e in (-.57, .57):
                m.rect(F, mid + e - .36, mid + e + .36, z + 1.3, z + 2.8, .04, PANES)
                m.shape(F, box(mid + e - .46, z + .2, mid + e + .46, z + 1.1).difference(box(mid + e - .36, z + .3, mid + e + .36, z + 1.0)), 0, .03, GREEN)
        else:
            for e in (-1.7, 0, 1.7):
                m.shape(F, box(mid + e - .72, z + .8, mid + e + .72, z + 3.25).difference(box(mid + e - .6, z + .92, mid + e + .6, z + 3.13)), 0, .035, GREEN)
        for x in np.arange(u[k] + .35, u[k + 1], .62):
            m.shape(F, box(x - .11, z + 6.45, x + .11, z + 6.95), .1, .30, CARVED, )
    for k in range(2 * BAYS + 1):
        m.to("west" if k <= BAYS else "east")
        x = np.clip(u[k], SHED[0] + .3, SHED[1] - .3)
        for half, z0, z1, out in ((.48, 0, .9, .52), (.40, .9, 6.1, .42), (.50, 5.75, 6.1, .5), (.34, 7.4, 12.7, .30), (.42, 12.3, 12.7, .38)):
            lo, hi = sorted((v, v + towards * out))
            m.cube(x - half, x + half, lo, hi, z + z0, z + z1, CREAM, faces=("EWTB" + ("N" if towards > 0 else "S")))
    m.block_off([F.at(np.array(sorted([(-SHED[0] if F.r.sum() < 0 else SHED[0], z - 1), (-SHED[1] if F.r.sum() < 0 else SHED[1], z - 1)])), np.full(2, .4)).tolist() and
                 [F.at(np.array([(x, y)]), np.array([.42]))[0] for x, y in zip(np.array(sorted(((1 if F.r.sum() > 0 else -1) * SHED[0], (1 if F.r.sum() > 0 else -1) * SHED[1])))[[0, 1, 1, 0]], (z - 1, z - 1, z + 6, z + 6))]])


# --- The head of the station ------------------------------------------------------------------------------------------

def arch(x, half, sill, spring, n=9):
    t = np.linspace(0, np.pi, n)
    return Polygon([(x - half, sill), (x + half, sill), *zip(x + half * np.cos(t), spring + half * np.sin(t))])


def restaurant(m, cell):
    """The wall below Le Train Bleu: great arches over the doors, iron stairs that come up from both sides, and the roof before it."""
    m.to("head")
    F, z = E(BACK), FLOOR
    top = 20.3
    windows = [arch(x, 2.35, z + 4.75, z + 5.75) for x in ARCHES]
    ways = [box(x - WAY[0] / 2, z - .05, x + WAY[0] / 2, z + WAY[1]) for x in WAYS]
    shops = [x for x in ARCHES if x not in WAYS and abs(x - STAIRS) > 9]
    fronts = [box(x - 2.2, z + .1, x + 2.2, z + 3.1) for x in shops]
    wall = box(WALLS[0], z - .05, WALLS[1], top).difference(shapely.union_all([*windows, *ways, *fronts]))
    m.shape(F, wall, -.5, 0, STONE)
    for x, g in zip(ARCHES, windows):
        m.shape(F, g, -.46, -.45, LIT, sides=False)
        ring = arch(x, 2.85, z + 4.75, z + 5.75).difference(g)
        m.shape(F, ring, 0, .16, CARVED)
        m.shape(F, arch(x, 3.02, z + 5.75, z + 5.75).difference(arch(x, 2.85, z + 5.5, z + 5.75)), 0, .24, CARVED)
        m.cube(BACK, BACK + .32, x - .28, x + .28, z + 7.95, z + 8.75, CARVED, faces="NSETB")
        for e in (-1.2, 0, 1.2):
            m.bar((BACK - .38, x + e, z + 4.75), (BACK - .38, x + e, z + 5.75 + np.sqrt(2.35 ** 2 - e ** 2)), .10, .10, WOOD, (1, 0, 0))
        m.bar((BACK - .38, x - 2.35, z + 5.75), (BACK - .38, x + 2.35, z + 5.75), .12, .14, WOOD)
        if x != STAIRS:
            m.bar((BACK - .38, x - 2.35, z + 5.1), (BACK - .38, x + 2.35, z + 5.1), .08, .08, WOOD)
    for y, high, out in ((4.05, .5, .34), (8.75, .6, .42)):
        m.ledge(F, *WALLS, z + y, high, 0, out, CARVED)
    edges = sorted({WALLS[0] + .5, WALLS[1] - .5, *[(a + b) / 2 for a, b in zip(ARCHES[:-1], ARCHES[1:])]})
    for x in edges:
        for half, z0, z1, out in ((.46, 0, .9, .26), (.38, .9, 4.0, .18), (.38, 4.6, 8.7, .18), (.5, 8.2, 8.7, .28)):
            m.cube(BACK, BACK + out, x - half, x + half, z + z0, z + z1, STONE if half < .4 else CARVED, faces="NSET")
    # The ways through to the ticket hall, and the shops between them.
    for x in WAYS:
        m.cube(HALL[1], BACK - .5, x - WAY[0] / 2, x + WAY[0] / 2, z + WAY[1], z + WAY[1] + .05, CREAM, faces="B")
        for s in (-1, 1):
            e = x + s * WAY[0] / 2
            m.rect(N(e) if s < 0 else S(e), HALL[1] - .02, BACK - .48, z, z + WAY[1], 0, CREAM)
    for x, name in zip(shops, ("journaux", "tabac", "fleurs", "confiserie", "change", "buffet")):
        m.rect(F, x - 2.2, x + 2.2, z + .1, z + .7, -.3, WOOD)
        m.rect(F, x - 2.2, x + 2.2, z + .7, z + 2.45, -.3, LIT)
        m.cube(BACK - .32, BACK + .12, x - 2.35, x + 2.35, z + 2.45, z + 3.25, BLACK, faces="NSETB")
        m.picture(E(BACK + .13), x - 2.2, x + 2.2, z + 2.5, z + 3.2, 0, cell(name))
        for e in (-2.15, -.72, .72, 2.15):
            m.bar((BACK - .24, x + e, z + .1), (BACK - .24, x + e, z + 2.45), .07, .07, WOOD, (1, 0, 0))
        m.block_off([[(BACK, x - 2.4, z - 1), (BACK, x + 2.4, z - 1), (BACK, x + 2.4, z + 3), (BACK, x - 2.4, z + 3)]])
    # Solid is the wall with its ways only.
    at = [WALLS[0], *[e for x in WAYS for e in (x - WAY[0] / 2, x + WAY[0] / 2)], WALLS[1]]
    for a, b in zip(at[::2], at[1::2]):
        m.block_off([[(BACK + .1, a, z - 1), (BACK + .1, b, z - 1), (BACK + .1, b, top), (BACK + .1, a, top)]])
    for a, b in zip(at[1:-1:2], at[2:-1:2]):
        m.block_off([[(BACK + .1, a, z + WAY[1]), (BACK + .1, b, z + WAY[1]), (BACK + .1, b, top), (BACK + .1, a, top)]])
        for e, s in ((a, 1), (b, -1)):
            q = [(HALL[1] - .1, e, z - 1), (BACK + .1, e, z - 1), (BACK + .1, e, z + WAY[1]), (HALL[1] - .1, e, z + WAY[1])]
            m.block_off([q[::-1] if s > 0 else q])
    # The roof before it: boards between beams, with glass over the arches.
    for a, b in zip(edges[:-1], edges[1:]):
        m.quads([[(BACK, a, top), (BACK, b, top), (12.5, b, top), (12.5, a, top)][::-1]], [-UP], BOARDS)
        m.quads([[(12.5, a, top), (12.5, b, top), (22.5, b, top), (22.5, a, top)][::-1]], [-UP], SKY)
        m.quads([[(22.5, a, top), (22.5, b, top), (SHED[0], b, top), (SHED[0], a, top)][::-1]], [-UP], BOARDS)
    for x in edges:
        m.lattice((BACK, x, top - .05), (SHED[0], x, top - .05), (0, 0, -.75), 16, chord=.16, thick=.16)
        t = np.linspace(0, np.pi / 2, 7)
        arc = np.column_stack([BACK + .2 + 2.6 - 2.6 * np.cos(t), np.full(7, x), top - 3.4 + 2.6 * np.sin(t)])
        for i in range(6):
            m.bar(arc[i], arc[i + 1], .16, .14, IRON, (0, 1, .01))
    for u in (12.5, 17.5, 22.5):
        m.bar((u, WALLS[0], top - .1), (u, WALLS[1], top - .1), .12, .18, IRON)
    # What closes it at both ends.
    for v, F2 in ((WALLS[0], N(WALLS[0])), (WALLS[1], S(WALLS[1]))):
        m.rect(F2, BACK - .5, SHED[0], z, z + .55, .05, EDGE)
        m.rect(F2, BACK - .5, SHED[0], z + .55, z + 6.2, 0, CREAM)
        m.rect(F2, BACK - .5, SHED[0], z + 6.2, z + 7.4, .05, FRIEZE)
        m.rect(F2, BACK - .5, SHED[0], z + 7.4, top, 0, CREAM)
        q = [(BACK - .5, v, z - 1), (SHED[0], v, z - 1), (SHED[0], v, z + 6), (BACK - .5, v, z + 6)]
        m.block_off([q[::-1] if v < 10 else q])
    stairs(m, cell)


def stairs(m, cell):
    z, high, deep = FLOOR, 4.7, (9.7, 12.5)
    half, n = 2.8, 28
    top = z + high
    run = .32
    far = half + n * run
    m.to("head")
    m.cube(BACK, deep[1] + .1, STAIRS - half, STAIRS + half, top - .28, top, IRON, faces="NSEB")
    m.quads([[(BACK, STAIRS - half, top), (deep[1] + .1, STAIRS - half, top), (deep[1] + .1, STAIRS + half, top), (BACK, STAIRS + half, top)]], [UP], TILES)
    m.block_off([[(BACK, STAIRS - half, top), (deep[1] + .1, STAIRS - half, top), (deep[1] + .1, STAIRS + half, top), (BACK, STAIRS + half, top)],
                 [(BACK, STAIRS + half, top - .28), (deep[1] + .1, STAIRS + half, top - .28), (deep[1] + .1, STAIRS - half, top - .28), (BACK, STAIRS - half, top - .28)],
                 [(deep[1] + .1, STAIRS - half, top - .28), (deep[1] + .1, STAIRS + half, top - .28), (deep[1] + .1, STAIRS + half, top + 1.0), (deep[1] + .1, STAIRS - half, top + 1.0)],
                 [(deep[1] + .05, STAIRS + half, top - .28), (deep[1] + .05, STAIRS - half, top - .28), (deep[1] + .05, STAIRS - half, top + 1.0), (deep[1] + .05, STAIRS + half, top + 1.0)]])
    for u in (deep[1] - .1,):
        for e in (-half + .2, half - .2):
            m.cube(u - .11, u + .11, STAIRS + e - .11, STAIRS + e + .11, z, top - .28, GREEN)
            m.cube(u - .15, u + .15, STAIRS + e - .15, STAIRS + e + .15, z, z + 2.5, None, solid=True)
    for s in (-1, 1):
        step = lambda k: STAIRS + s * (half + k * run)
        for k in range(n):
            a, b = sorted((step(k), step(k + 1)))
            y = top - high * (k + 1) / (n + 1)
            m.quads([[(deep[0], a, y), (deep[1], a, y), (deep[1], b, y), (deep[0], b, y)]], [UP], STONE)
            m.rect(N(step(k)) if s > 0 else S(step(k)), *deep, y, y + high / (n + 1), 0, CARVED)
        # The strings at both sides, and the underside.
        ya, yb = top - high / (n + 1), z
        a, b = step(0), step(n)
        for u, F in ((deep[0], W(deep[0])), (deep[1], E(deep[1]))):
            m.shape(F, Polygon([(a, ya - .45), (a, ya + .22), (b, yb + .22), (b, yb), (b - s * .6, yb)]).buffer(0), 0, .08, IRON, back=True)
        q = [(deep[0], a, ya - .4), (deep[1], a, ya - .4), (deep[1], b - s * .6, yb), (deep[0], b - s * .6, yb)]
        m.quads([q if s < 0 else q[::-1]], [(0, -s * .45, -.9)], IRON)
        # One walks on a ramp through the middle of the steps.
        q = [(deep[0], a, top), (deep[1], a, top), (deep[1], b + s * .1, z), (deep[0], b + s * .1, z)]
        m.block_off([q if s > 0 else q[::-1], ([(x, y, w - .3) for x, y, w in q][::-1] if s > 0 else [(x, y, w - .3) for x, y, w in q])])
        for u, turn in ((deep[0], 1), (deep[1], -1)):
            # Railings that nobody falls over, seen and solid from both sides.
            r = [(u, a, top - .5), (u, b, z - .5), (u, b, z + 1.0), (u, a, top + 1.0)]
            m.block_off([r, r[::-1]])
        m.to("head", 1)
        for u in deep:
            for h, w in ((.98, .07), (.12, .05), (.80, .035)):
                m.bar((u, a, top + h), (u, b, z + h + .16), w, w, GREEN if h < .9 else BRASS)
            for t in np.linspace(0, 1, 2 * n + 1):
                y = np.array([u, a + (b - a) * t, top + (z + .16 - top) * t])
                m.bar(y + [0, 0, .1], y + [0, 0, .96], .03, .03, GREEN, (1, 0, 0), sides=2)
            m.cube(u - .09, u + .09, b - .09, b + .09, z, z + 1.35, GREEN)
            m.lathe((u, b, z + 1.35), [(.05, 0), (.05, .9), (.16, 1.0), (.17, 1.2), (.0, 1.36)], 8, LAMPS)
            m.lamp((u, b, z + 2.5), .5)
        m.to("head")
    m.to("head", 1)
    for h, w in ((.98, .07), (.12, .05), (.80, .035)):
        m.bar((deep[1], STAIRS - half, top + h), (deep[1], STAIRS + half, top + h), w, w, GREEN if h < .9 else BRASS)
    for x in np.arange(-half, half + .01, .16):
        m.bar((deep[1], STAIRS + x, top + .1), (deep[1], STAIRS + x, top + .96), .03, .03, GREEN, (1, 0, 0), sides=2)
    for s in (-1, 1):                                        # from the landing back to the wall: open towards the flights
        pass
    m.picture(E(BACK + .5), STAIRS - 1.9, STAIRS + 1.9, FLOOR + 6.3, FLOOR + 7.5, 0, cell("train bleu"), BLUE)


def fresco_hall(m, cell):
    """The hall with the ticket windows, right behind the doors of the front."""
    m.to("hall")
    u0, u1, v0, v1 = HALL
    z, top = FLOOR, CEILING
    F, B = E(u0), W(u1)
    doors = [arch((a + b) / 2, (b - a) / 2, STREET - .15, 13.95) for a, b in DOORS]
    m.shape(F, box(v0, STREET - .25, v1, top).difference(shapely.union_all(doors)), -.3, 0, STONE)
    for k, ((a, b), g) in enumerate(zip(DOORS, doors)):
        x = (a + b) / 2
        m.shape(F, arch(x, (b - a) / 2 + .22, z, 13.95).difference(g), 0, .09, CARVED)
        fan = g.intersection(box(a, 13.85, b, 17))
        m.shape(F, fan, -.3, -.29, PANES, sides=False)
        m.bar((u0 - .25, a, 13.85), (u0 - .25, b, 13.85), .14, .16, GREEN)
        for w in (-.75, 0, .75):
            m.bar((u0 - .25, x + w, 13.85), (u0 - .25, x + w, 13.95 + np.sqrt(max((b - a) ** 2 / 4 - w * w, 0))), .06, .06, GREEN, (1, 0, 0))
        if k in OPEN:
            for e, s in ((a, 1), (b, -1)):
                # A leaf of the door, folded back against the wall.
                m.cube(u0 + .02, u0 + .10, *sorted((e - s * .10, e - s * 1.35)), z + .02, 13.75, GREEN, faces="NSET")
                m.rect(E(u0 + .11), *sorted((e - s * .28, e - s * 1.17)), z + 1.1, 13.5, 0, PANES)
        else:
            for w in (-1, 1):
                m.rect(F, *sorted((x, x + w * (b - a) / 2)), z - .2, 13.85, -.28, GREEN)
                m.rect(F, *sorted((x + w * .22, x + w * ((b - a) / 2 - .2))), z + 1.1, 13.55, -.26, PANES)
                m.rect(F, x + w * .1 - .025, x + w * .1 + .025, z + .95, z + 1.45, -.2, BRASS)
    # Solid: the front with its open doors only. The pavement before them lies a little lower.
    holes = [DOORS[k] for k in OPEN]
    at = [v0, *[e for h in holes for e in h], v1]
    for a, b in zip(at[::2], at[1::2]):
        m.block_off([[(u0, a, z - 1), (u0, b, z - 1), (u0, b, top), (u0, a, top)]])
    for a, b in holes:
        m.block_off([[(u0, a, 14.6), (u0, b, 14.6), (u0, b, top), (u0, a, top)]])
        for e, s in ((a, 1), (b, -1)):
            q = [(-6.3, e, z - 1), (u0, e, z - 1), (u0, e, 14.6), (-6.3, e, 14.6)]
            m.block_off([q[::-1] if s > 0 else q])
        q = [(-6.4, a, STREET), (u0, a, z), (u0, b, z), (-6.4, b, STREET)]      # it comes out of the ground of the map, which ends at LOWER
        m.quads([q], [UP], EDGE)
        m.block_off([q])
    # The wall with the ticket windows.
    ways = [box(x - WAY[0] / 2, z - .05, x + WAY[0] / 2, z + WAY[1]) for x in WAYS]
    booths = []
    for a, b in zip([v0 + 1, *[x + 2.6 for x in WAYS]], [*[x - 2.6 for x in WAYS], v1 - 1]):
        n = int((b - a) // 2.15)
        booths += [(a + b) / 2 + (i - (n - 1) / 2) * 2.15 for i in range(n)]
    desks = [box(x - .85, z + 1.08, x + .85, z + 2.35) for x in booths]
    m.shape(B, box(v0, z - .05, v1, top).difference(shapely.union_all([*ways, *desks])), -.35, 0, STONE)
    m.rect(B, v0, v1, z + 2.62, z + 3.5, .10, GREEN)
    for x in WAYS:
        m.shape(B, box(x - WAY[0] / 2 - .25, z, x + WAY[0] / 2 + .25, z + WAY[1] + .25).difference(box(x - WAY[0] / 2, z - .1, x + WAY[0] / 2, z + WAY[1])), 0, .14, WOOD)
        m.picture(W(u1 - .16), x - 1.9, x + 1.9, z + 3.56, z + 4.02, .02, cell("quais"))
    for i, x in enumerate(booths):
        m.rect(B, x - .85, x + .85, z + 1.08, z + 2.35, -.32, LIT)
        m.picture(B, x - .8, x + .8, z + 2.72, z + 3.38, .12, cell(("billets", "billets", "billets", "reservations", "billets", "banlieue")[i % 6]))
        m.to("hall", 1)
        m.cube(u1 - .42, u1, x - .95, x + .95, z + 1.0, z + 1.08, EDGE, faces="NSWTB")
        m.shape(B, box(x - .92, z + 1.08, x + .92, z + 2.42).difference(box(x - .8, z + 1.08, x + .8, z + 2.3)), 0, .07, BRASS)
        m.bar((u1 + .02, x, z + 1.08), (u1 + .02, x, z + 2.3), .04, .05, BRASS, (1, 0, 0))
        m.shape(B, box(x - .95, z + .12, x + .95, z + .96), 0, .05, WOOD)
        m.to("hall")
    for a, b in zip([v0, *[x + WAY[0] / 2 for x in WAYS]], [*[x - WAY[0] / 2 for x in WAYS], v1]):
        m.block_off([[(u1 - .05, b, z - 1), (u1 - .05, a, z - 1), (u1 - .05, a, top), (u1 - .05, b, top)]])
    for x in WAYS:
        a, b = x - WAY[0] / 2, x + WAY[0] / 2
        m.block_off([[(u1 - .05, b, z + WAY[1]), (u1 - .05, a, z + WAY[1]), (u1 - .05, a, top), (u1 - .05, b, top)]])
    # The painting above them, from one end of the hall to the other: from Paris to Menton.
    n = 4                                                                    # The painting, in four pieces.
    at = np.linspace(v1 - .6, v0 + .6, n + 1)
    for k in range(n):
        m.picture(B, at[k + 1], at[k], z + 4.2, z + 5.7, .05, cell("painting %d" % k))
    m.shape(B, box(v0 + .45, z + 4.05, v1 - .45, z + 5.85).difference(box(v0 + .6, z + 4.2, v1 - .6, z + 5.7)), 0, .12, BRASS)
    # Both ends and the ceiling with its beams.
    for v, G, s in ((v0, N(v0), 1), (v1, S(v1), -1)):
        m.rect(G, u0 - .3, u1 + .35, z - .1, top, 0, STONE)
        m.rect(G, u0 + 1.2, u1 - 1.2, z + 1.0, z + 4.6, .03, CREAM)
        q = [(u0 - .3, v, z - 1), (u1 + .3, v, z - 1), (u1 + .3, v, top), (u0 - .3, v, top)]
        m.block_off([q[::-1] if s > 0 else q])
    m.quads([[(u0 - .3, v0, top), (u0 - .3, v1, top), (u1 + .35, v1, top), (u1 + .35, v0, top)]], [-UP], CREAM)
    beams = np.linspace(v0, v1, 20)
    for v in beams[1:-1]:
        m.cube(u0, u1, v - .22, v + .22, top - .42, top, CREAM, faces="NSB")
    for u in (u0 + .25, (u0 + u1) / 2, u1 - .25):
        m.cube(u - .22, u + .22, v0, v1, top - .36, top, CREAM, faces="EWB")
    for a, b in zip(beams[:-1], beams[1:]):
        for u in (u0 + 3.5, u1 - 3.5):
            x = (a + b) / 2
            m.to("hall", 1)
            m.bar((u, x, top), (u, x, top - .9), .03, .03, BRASS)
            m.lathe((u, x, top - 1.34), [(0, 0), (.17, .06), (.24, .22), (.17, .38), (.06, .46)], 10, LAMPS)
            m.lamp((u, x, top - 1.1), .9)
            m.to("hall")


# --- Floors, platforms, roofs over them -----------------------------------------------------------------------------------

def floors(m, tracks):
    """Returns the outline of all that one walks on."""
    parts = platforms(tracks)
    concourse = box(BACK, WALLS[0], HEAD, WALLS[1])
    hall = box(HALL[0], HALL[2], HALL[1], HALL[3])
    ways = shapely.union_all([box(HALL[1] - .01, x - WAY[0] / 2, BACK + .01, x + WAY[0] / 2) for x in WAYS])
    across = box(205.2, 76.2, NUMBERED - .5, FAR[0][1])
    high = shapely.union_all([t.buffer(.003) for t, _, h, *_ in parts if h == FLOOR] + [across]).buffer(-.003, join_style="mitre")
    low = shapely.union_all([t for t, _, h, *_ in parts if h != FLOOR])
    m.to("hall")
    for p in flat(m, shapely.union_all([hall, ways]), FLOOR, TILES):
        m.solid.append(p)
    whole = shapely.union_all([concourse, high])
    beds = shapely.union_all([LineString(t).buffer(OFF + .01, cap_style="flat") for t in tracks.values()])
    rim = whole.intersection(beds.buffer(.42)).buffer(0)
    low_rim = low.intersection(beds.buffer(.30)).buffer(0)
    zones = {"head": box(-20, -20, HEAD, 200), "west": box(HEAD, -20, 118, 200), "east": box(118, -20, 211, 200), "mid": box(211, -20, 330, 200), "out": box(330, -20, 470, 200), "far": box(470, -20, 700, 200)}
    for name, z in zones.items():
        m.to(name)
        for g, h, f in ((whole.difference(rim), FLOOR, ASPHALT), (rim, FLOOR, EDGE), (low.difference(low_rim), LOW, CONCRETE), (low_rim, LOW, EDGE)):
            for p in flat(m, g.intersection(z), h, f):
                m.solid.append(p)
        for _, ramp, h, mid, _, _ in parts:
            end = mid[-1, 0]
            slope = lambda t, h=h, end=end: h + (BED + .02 - h) * np.clip((t[..., 0] - (end - RAMP)) / RAMP, 0, 1)
            if z.contains(Point(end - 1, mid[-1, 1])):
                for p in flat(m, ramp, slope, CONCRETE):
                    m.solid.append(p)
                sides(m, np.array(orient(ramp).exterior.coords), BED - .3, slope, CONCRETE, True, lambda q: True)
        for g, h in ((whole, FLOOR), (low, LOW)):
            for part in shapely.get_parts(g):
                for ring in (orient(part).exterior, *orient(part).interiors):
                    inner = lambda q, h=h: z.contains(Point(q)) and (h == LOW or q[0] > HEAD - .1) and not (q[1] < WALLS[0] + .05 and q[0] < 211) and not (abs(q[1] - WALLS[1]) < .05 and q[0] < 205.3)
                    sides(m, np.array(ring.coords), BED - .3, h, CONCRETE, True, inner)
    return whole.union(low).union(hall).union(ways).union(shapely.union_all([r for _, r, *_ in parts])), parts


def canopies(m, parts):
    """The roofs over the platforms outside: a flat V of sheet over a row of posts."""
    for _, _, h, mid, roofs, names in parts:
        for a, b, kind in roofs:
            finish, under = ((WHITE, CANOPY), (DARK, DARK), (PALE, PALE))[kind]
            n = max(int(round((b - a) / 12.3)), 1)
            cuts = np.linspace(a, b, 2 * n + 1)
            v = np.interp(cuts, mid[:, 0], mid[:, 1])
            half = np.minimum(np.interp(cuts, mid[:, 0], mid[:, 2]) / 2 + .2, 2.6 if kind != 2 else 3.0)
            z = FLOOR + 3.9
            for k in range(len(cuts) - 1):
                u = (cuts[k] + cuts[k + 1]) / 2
                m.to("mid" if u < 330 else "out" if u < 470 else "far")
                i, j = k, k + 1
                for s in (-1, 1):
                    inner = [(cuts[i], v[i], z), (cuts[j], v[j], z)]
                    outer = [(cuts[i], v[i] + s * half[i], z + .55), (cuts[j], v[j] + s * half[j], z + .55)]
                    q = [inner[0], inner[1], outer[1], outer[0]]
                    m.quads([q[::-1] if s > 0 else q], [(0, s * .2, -.98)], under)
                    t = [(x, y, w + .28 - .1 * (w > z + .1)) for x, y, w in q]
                    m.quads([t if s > 0 else t[::-1]], [(0, -s * .2, .98)], finish)
                    e = [outer[0], outer[1], t[2], t[3]]
                    m.quads([e[::-1] if s > 0 else e], [(0, s, 0)], finish)
                m.to(m.at[0], 1)
                m.bar((cuts[i] + .3, v[i], z - .03), (cuts[j] - .3, v[j], z - .03), .16, .07, LAMPS)
                m.lamp((u, (v[i] + v[j]) / 2, z - .3), .7)
            for e, way in ((0, -1), (-1, 1)):
                m.to("mid" if cuts[e] < 330 else "out" if cuts[e] < 470 else "far")
                q = [(cuts[e], v[e] - half[e], z + .55), (cuts[e], v[e], z), (cuts[e], v[e] + half[e], z + .55), (cuts[e], v[e] + half[e], z + .73), (cuts[e], v[e], z + .28), (cuts[e], v[e] - half[e], z + .73)]
                for c in ((0, 1, 4, 5), (1, 2, 3, 4)):
                    w = [q[i] for i in c]
                    m.quads([w if way > 0 else w[::-1]], [(way, 0, 0)], finish)
            for k in range(n):
                u = a + (k + .5) * (b - a) / n
                y = float(np.interp(u, mid[:, 0], mid[:, 1]))
                m.to("mid" if u < 330 else "out" if u < 470 else "far")
                m.cube(u - .17, u + .17, y - .13, y + .13, h, z + .05, finish if kind == 0 else IRON, faces="NSEW")
                m.cube(u - .2, u + .2, y - .2, y + .2, h, h + 2.4, None, solid=True)
                for s in (-1, 1):
                    m.bar((u, y, z - .55), (u, y + s * 1.9, z + .36), .10, .12, finish if kind == 0 else IRON)
    # The one across, before the tracks with numbers.
    m.to("mid")
    z = FLOOR + 4.1
    m.cube(206, 218.5, 78.5, 138.2, z, z + .35, WHITE, faces="NSEWT")
    m.cube(206, 218.5, 78.5, 138.2, z, z + .35, CANOPY, faces="B")
    for v in np.arange(81, 138, 6.3):
        m.cube(217.3, 217.7, v - .16, v + .16, FLOOR, z, WHITE, faces="NSEW")
        m.cube(217.3, 217.7, v - .2, v + .2, FLOOR, FLOOR + 2.4, None, solid=True)
        m.to("mid", 1)
        m.bar((207, v + 3, z - .03), (217, v + 3, z - .03), .16, .07, LAMPS)
        m.lamp((212, v + 3, z - .3), .8)
        m.to("mid")


def buffers(m, tracks):
    for name, t in tracks.items():
        u, v = t[0]
        m.to("west" if u < 100 else "mid", 1)
        for s in (-1, 1):
            m.cube(u - .3, u + .75, v + s * .82 - .62, v + s * .82 + .62, BED, FLOOR + .55, WHITE)
            m.lathe((0, 0, 0), [(0, 0)], 3) if False else None
            m.bar((u + .75, v + s * .87, RAIL + 1.02), (u + 1.7, v + s * .87, RAIL + 1.02), .26, .26, STEEL)
            m.cube(u + 1.68, u + 1.76, v + s * .87 - .24, v + s * .87 + .24, RAIL + .78, RAIL + 1.26, BLACK, faces="NSEWTB")
            m.cube(u + .74, u + .80, v + s * .87 - .30, v + s * .87 + .30, RAIL + .72, RAIL + 1.32, RED, faces="NSETB")
        m.cube(u - .35, u + .9, v - OFF, v + OFF, BED, FLOOR + .55, None, solid=True)
        m.cube(u - .32, u + .2, v - .2, v + .2, BED, FLOOR + .35, CONCRETE)


def signs(m, tracks, parts, cell):
    """What tells where the trains go: letters over the platforms, the great board, clocks."""
    letters = "CDEFGHIJKLM"
    for name in letters:
        u, v = tracks[name][0]
        m.to("head", 1)
        # A box on a post at the head of each track, with its letter on both sides.
        side = 1 if name in "MKIGFD" or name == "E" else -1
        x = v
        m.cube(HEAD - 1.35, HEAD - 1.2, x - .06, x + .06, FLOOR, FLOOR + 3.1, STEEL)
        m.cube(HEAD - 1.4, HEAD - 1.15, x - .2, x + .2, FLOOR, FLOOR + 1.0, None, solid=True)
        m.cube(HEAD - 1.42, HEAD - 1.12, x - .75, x + .75, FLOOR + 2.55, FLOOR + 3.75, BLACK, faces="NSEWTB")
        for F in (W(HEAD - 1.43), E(HEAD - 1.11)):
            m.picture(F, x - .7, x + .7, FLOOR + 2.6, FLOOR + 3.7, 0, cell("voie " + name))
    for k, name in enumerate(("1", "3", "5", "7", "9", "11", "13", "15")):
        u, v = tracks[name][0]
        m.to("mid", 1)
        m.cube(u - 1.35, u - 1.2, v - .06, v + .06, FLOOR, FLOOR + 3.1, STEEL)
        m.cube(u - 1.4, u - 1.15, v - .2, v + .2, FLOOR, FLOOR + 1.0, None, solid=True)
        m.cube(u - 1.42, u - 1.12, v - .6, v + .6, FLOOR + 2.55, FLOOR + 3.5, BLACK, faces="NSEWTB")
        for F in (W(u - 1.43), E(u - 1.11)):
            m.picture(F, v - .55, v + .55, FLOOR + 2.6, FLOOR + 3.45, 0, cell("voie " + name))
    # A barrier between the concourse and the heads of the tracks, open before each platform.
    for name in letters:
        u, v = tracks[name][0]
        m.to("head", 1)
        for h in (.5, 1.0):
            m.bar((HEAD - .9, v - 1.6, FLOOR + h), (HEAD - .9, v + 1.6, FLOOR + h), .05, .05, WHITE)
        for e in (-1.6, 0, 1.6):
            m.bar((HEAD - .9, v + e, FLOOR), (HEAD - .9, v + e, FLOOR + 1.02), .05, .05, WHITE, (1, 0, 0))
        m.cube(HEAD - .95, HEAD - .85, v - 1.65, v + 1.65, FLOOR, FLOOR + 1.1, None, solid=True)
    # Clocks: on the columns between the sheds, and one over the middle of each lintel.
    for u in (SHED[0], 75.3, 137.0):
        m.to("head" if u < 50 else "west" if u < 118 else "east", 1)
        for F, e in ((E(u + .62), 1), (W(u - .62), -1)):
            m.shape(F, Point(ROW, FLOOR + 6.3).buffer(.72, quad_segs=6), -.16, .0, IRON)
            m.picture(F, ROW - .62, ROW + .62, FLOOR + 5.68, FLOOR + 6.92, .012, (0, 0, 1, 1), DIAL)
        m.cube(u - .5, u + .5, ROW - .1, ROW + .1, FLOOR + 6.2, FLOOR + 6.4, IRON, faces="NSTB")


def kiosk(m, cell):
    """The kiosk in the concourse with the boards of the next trains on its roof (1980: a wooden one)."""
    u, v = 41.0, 52.0
    z = FLOOR
    m.to("head")
    m.cube(u - 1.7, u + 1.7, v - 2.9, v + 2.9, z, z + 2.9, WOOD, solid=True)
    m.cube(u - 2.1, u + 2.1, v - 3.3, v + 3.3, z + 2.9, z + 3.12, IRON, faces="NSEWTB")
    m.to("head", 1)
    for F in (W(u - 1.72), E(u + 1.72)):
        m.rect(F, v - 2.5, v + 2.5, z + 1.15, z + 2.5, 0, LIT)
        for e in np.linspace(-2.5, 2.5, 6):
            m.bar((F.o[0] + F.n[0] * .03, v + e, z + 1.1), (F.o[0] + F.n[0] * .03, v + e, z + 2.55), .06, .06, WOOD, (1, 0, 0))
        m.cube(*sorted((F.o[0], F.o[0] + F.n[0] * .35)), v - 2.6, v + 2.6, z + 1.02, z + 1.1, EDGE, faces="NSEWTB")
    # The boards hang from the roof, on rods.
    for c in HALVES:
        m.to("head")
        w, h, x = 4.6, 2.3, DEPARTS
        y = FLOOR + 5.2
        m.cube(x - .22, x + .22, c - w - .1, c + w + .1, y - .1, y + h + .1, BLACK, faces="NSEWTB")
        for e in (-w + .5, w - .5):
            m.bar((x, c + e, y + h), (x, c + e, float(roof_at(c + e, c)) - .8), .05, .05, IRON, (1, 0, 0))
        for F in (W(x - .23), E(x + .23)):
            m.picture(F, c - w, c + w, y, y + h, 0, (0, 0, 1, 1), DEPARTURES)


def furniture(m, parts, cell):
    """Benches, bins, posters, and carts for the luggage."""
    def bench(u, v, h, zone):
        m.to(zone, 1)
        for s in (-1, 1):
            for k in range(4):
                a = .09 + k * .105
                m.cube(u - .95, u + .95, *sorted((v + s * a, v + s * (a + .085))), h + .41, h + .445, SLATS, faces="NSEWT")
            for z in (.58, .72):
                m.cube(u - .95, u + .95, *sorted((v + s * .02, v + s * .05)), h + z, h + z + .11, SLATS, faces="NSEWT")
        for e in (-.7, .7):
            m.cube(u + e - .025, u + e + .025, v - .46, v + .46, h + .36, h + .41, IRON, faces="NSEWB")
            m.cube(u + e - .025, u + e + .025, v - .02, v + .02, h + .41, h + .80, IRON)
            for s in (-.34, .34):
                m.cube(u + e - .03, u + e + .03, v + s - .03, v + s + .03, h, h + .36, IRON)
        m.cube(u - .95, u + .95, v - .45, v + .45, h, h + .62, None, solid=True)

    def bin_(u, v, h, zone):
        m.to(zone, 1)
        m.lathe((u, v, h), [(.20, 0), (.24, .75), (.26, .78), (.20, .80), (.18, .5)], 10, GREEN)
        m.cube(u - .2, u + .2, v - .2, v + .2, h, h + .8, None, solid=True)

    def poster(u, v, h, zone, name):
        m.to(zone, 1)
        for e in (-.68, .68):
            m.cube(u + e - .04, u + e + .04, v - .05, v + .05, h, h + 2.3, STEEL)
        m.cube(u - .68, u + .68, v - .06, v + .06, h + .55, h + 2.3, STEEL, faces="NSTB")
        for F in (N(v + .065), S(v - .065)):
            m.picture(F, u - .6, u + .6, h + .62, h + 2.22, 0, cell(name))
        m.cube(u - .7, u + .7, v - .1, v + .1, h, h + 2.3, None, solid=True)
    i = 0
    for _, _, h, mid, roofs, names in parts:
        if h != FLOOR:
            continue
        start = mid[0, 0]
        for u in np.arange(max(start, 66) + 14, mid[-1, 0] - 25, 24.6):
            v, wide = np.interp(u, mid[:, 0], mid[:, 1]), np.interp(u, mid[:, 0], mid[:, 2])
            if wide < 4.4:
                continue
            zone = "west" if u < 118 else "east" if u < 211 else "mid" if u < 330 else "out" if u < 470 else "far"
            if abs(v - ROW) < 3:
                v = ROW - 1.1                     # beside the columns
            i += 1
            bench(u, v, h, zone)
            bin_(u + 1.6, v, h, zone)
            if i % 2:
                poster(u + 5.5, v, h, zone, ("tgv", "corail", "menton", "sernam")[i // 2 % 4])
    for c in HALVES:
        for u, v in ((32, c - 12), (32, c + 12)):
            bench(u, v, FLOOR, "head")
    # Carts for the luggage, in a row by the wall.
    for k in range(7):
        u, v = 30.0 + k * .42, 79.6
        m.to("head", 1)
        m.bar((u, v - .3, FLOOR + .95), (u, v + .3, FLOOR + .95), .035, .035, STEEL)
        for e in (-.27, .27):
            m.bar((u, v + e, FLOOR + .95), (u + .25, v + e, FLOOR + .15), .03, .03, STEEL, (0, 1, 0))
            m.bar((u + .2, v + e, FLOOR + .2), (u + .95, v + e, FLOOR + .16), .03, .03, STEEL)
        m.rect(E(u + .9), v - .27, v + .27, FLOOR + .16, FLOOR + .2, 0, STEEL)
    m.cube(29.9, 33.6, 79.2, 80.0, FLOOR, FLOOR + 1.0, None, solid=True)


def outside(m):
    """The wall on the side of Rue de Bercy, where the sheds end."""
    m.to("mid")
    m.cube(211, 345, -1.5, -1.2, 9.0, FLOOR + 2.6, CONCRETE, solid=True)
    for u in np.arange(217, 345, 6.15):
        m.cube(u - .2, u + .2, -1.2, -1.02, FLOOR, FLOOR + 2.6, CONCRETE, faces="NEWT")
    m.cube(211, 345, -1.55, -1.15, FLOOR + 2.6, FLOOR + 2.72, EDGE, faces="NSEWTB")


def build(cell, ways):
    """cell(name): a place in the picture of the signs. ways: {"C": points (u, v) of the track beside that platform...}, those of railway.py.
    Returns the work: pieces, what is solid, lamps; the outline of the floors; all tracks; and the platforms."""
    tracks = {k: smoothed([(HEAD if int(q[0][0]) >= 300 else NUMBERED, q[0][1]), *q], HEAD if q[0][0] >= 300 else NUMBERED) for k, q in TRACKS.items()}
    for name, q in ways.items():
        k = (q[:, 0] >= HEAD - .01) & (q[:, 0] < END + 40)
        tracks[name] = q[k]
    m = Work()
    for c in HALVES:
        shed(m, c)
        gable(m, c, SHED[0], FLOOR + 8.3, 1)
        gable(m, c, SHED[1], FLOOR + 8.3, -1)
    middle_row(m)
    side_wall(m, WALLS[0], 1)
    side_wall(m, WALLS[1], -1)
    restaurant(m, cell)
    fresco_hall(m, cell)
    floor, parts = floors(m, tracks)
    canopies(m, parts)
    buffers(m, tracks)
    signs(m, tracks, parts, cell)
    kiosk(m, cell)
    furniture(m, parts, cell)
    outside(m)
    return m, floor, tracks, parts


if __name__ == "__main__":
    import railway as R
    middle = R.middle_of(R.register())
    w = R.ways(middle, 6857000)
    m, floor, tracks, _ = build(lambda name: (0, 0, 1, 1), {k: R.to(w[k, 0]) for k in "CEF"})
    for k, v in sorted(m.pieces.items()):
        print(k, sum(len(p) for p, *_ in v), "triangles")
    print(sum(len(s) for s in m.solid), "solid,", len(m.lamps), "lamps, floor %.0f m²" % floor.area)
