"""French articulated city bus of 1983 to 1985 (Renault PR 180) in the pale paint and greens of Paris, as delivered in 1983 for line 91: the front part. Run as in carkit.py.
`pr180_rear.py` makes the part behind the joint, with what both share from here.

Measured in nine photos, their cameras solved together with the angle of the joint in each: they agree within 2 cm. What makes the shape: upright sides under a tall
roof edge with two thin stripes, a face that stands upright to the foot of the screen and leans back above it, corners cut off by a narrow face with a black wedge of
glass, and a peak with square corners that juts out over all of it. Doors, windows and arches repeat along the whole bus every 1.44 m.
The body is a grid around the plan, not a `Coach`: its rows follow the colours of the livery, so no edge between two paints needs a sticker.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, TRACK, RADIUS = 2.800, 1.045, .488
END = -3.900                # where the body stops before the joint
GAP = .780                  # from there to the joint, on both sides of it
FLOOR = .650
SEAT_AT = (.560, 4.100, 1.190)
LINE, FLEET = "91", "4501"         # both end with a 1: see `figures`
WHERE_TO = (("GARE", .099, .195), ("MONTPARNASSE", -.424, .575))      # words of the blind: middle and width
SKIRT = FOREST              # the dark green below, and LIME for the light band
FLAME = ORANGE              # the ground of the blinds, and the seats
CLOTH = ENAMEL              # the bellows, as in bellows.gdshader
AHEAD = Frame((0, 5, 0), (1, 0, 0), (0, -1, 0))
SIDE_L = SIDE_R.mirrored()

# --- Section and plan, for both parts --------------------------------------------------------

# Heights where the paint changes. Sides: green skirt, white, light green, white, two stripes on the edge of the roof.
SIDE_BANDS = ((.250, .585, SKIRT), (.728, .928, LIME), (2.692, 2.720, LIME), (2.751, 2.772, SKIRT))
GUTTER = 2.607
SOFFIT = 2.517
ROWS = [(.302, 0), (.585, 0), (.728, 0), (.790, 0), (.802, 0), (.848, 0), (.868, 0), (.896, 0), (.922, 0), (.928, 0), (.950, 0), (1.200, 0), (1.300, 0), (1.420, 0), (1.600, 0), (1.840, 0), (2.100, 0), (2.300, 0),
        (2.448, 0), (SOFFIT, 0), (SOFFIT, 1), (GUTTER, 1), (2.692, 1), (2.720, 1), (2.751, 1), (2.772, 1)]


def half(z):
    """Half the width of the sides, which lean in by 3 cm above the waist."""
    return float(np.interp(z, [1.20, GUTTER, 2.80], [1.250, 1.222, 1.215]))


def top(x):
    """The roof is an arc across the bus."""
    return 2.930 - .118 * (x / 1.20) ** 2


class Column:
    """One upright row of points of the body: place(z, upper) gives x and y, inset the way in to the roof. zone: what the faces on its way to the next one are."""

    def __init__(self, place, inset, zone, foot=.302):
        self.place, self.inset, self.zone, self.foot = place, inset, zone, foot

    def points(self, rows):
        out = [Vector((*self.place(z, up), max(z, self.foot) if k == 0 else z)) for k, (z, up) in enumerate(rows)]
        x, y = self.place(2.80, 1)
        ix, iy = self.inset
        out.append(Vector((x, y, top(x) - .032)))
        out.append(Vector((x - ix * .009, y - iy * .009, top(x) - .009)))
        out.append(Vector((x - ix * .032, y - iy * .032, top(x - ix * .032))))
        return out


def side_column(y, inset=0.0):
    return Column(lambda z, up: (half(z) - inset, y), (1, 0), "side")


def grid(name, columns, inner, ends, bands, rows=ROWS):
    """The closed box of one part. columns: the right half, from the front to the back. inner: how many of the first or last ones carry the lines of the roof.
    ends: (is the first one on the middle line, is the last one). bands(zone, z): the paint."""
    n = len(columns)
    pts = [c.points(rows) for c in columns]
    m = len(pts[0])
    flip = Vector((-1, 1, 1))
    front, back = ends
    # Around the bus: up the left side and down the right one, open where the joint is.
    order = [(i, 1) for i in range(n)] + [(i, -1) for i in range(n - 1, -1, -1)]
    if front:      # start at the joint, on the left
        order = [(i, -1) for i in range(n - 1, 0, -1)] + [(i, 1) for i in range(n)]
    elif back:
        order = [(i, 1) for i in range(n)] + [(i, -1) for i in range(n - 2, -1, -1)]
    verts, faces, paint = [], [], []
    where = {}
    for c, (i, s) in enumerate(order):
        for k in range(m):
            where[i, s, k] = len(verts)
            verts.append(pts[i][k] * (flip if s < 0 else Vector((1, 1, 1))))
    zs = [z for z, _ in rows] + [9, 9, 9]
    for (i, s), (j, t) in zip(order, order[1:]):
        zone = columns[min(i, j)].zone
        for k in range(m - 1):
            faces.append((where[i, s, k], where[j, t, k], where[j, t, k + 1], where[i, s, k + 1]))
            paint.append(bands(zone, (zs[k] + zs[k + 1]) / 2 if zs[k + 1] < 9 else 9))
    # The roof: lines across from side to side, whose inner points stand over those of the face or the tail.
    count_ = len(order)
    faces.append([c * m for c in range(count_)])
    paint.append(TRIM)
    line = [pts[i][-1] for i in (range(inner) if front else range(n - 1, n - 1 - inner, -1))]
    xs = [p.x for p in line]
    stations = [i for i in range(n) if columns[i].zone == "side" or i == n - 1 and front or i == 0 and back]
    if back:
        stations = [i for i in range(n) if columns[i].zone in ("side", "end")]
    cross = {}
    for i in stations:
        for s in SIDES:
            for a, x in enumerate(xs):
                if x > 1e-6 or s > 0:
                    cross[i, s, a] = len(verts)
                    verts.append(Vector((s * x, pts[i][-1].y, top(x))))
                else:
                    cross[i, s, a] = None
        for a, x in enumerate(xs):
            if cross[i, -1, a] is None:
                cross[i, -1, a] = cross[i, 1, a]

    def row(i):
        return [where[i, -1, m - 1]] + [cross[i, -1, a] for a in range(inner - 1, 0, -1)] + [cross[i, 1, a] for a in range(inner)] + [where[i, 1, m - 1]]
    for i, j in zip(stations, stations[1:]):
        p, q = row(i), row(j)
        for a in range(len(p) - 1):
            faces.append((p[a], p[a + 1], q[a + 1], q[a]))
            paint.append(PAINT)
    # From the last line across to the edge of the face or the tail, and its corners.
    near = stations[0] if front else stations[-1]
    ring = list(range(inner)) if front else list(range(n - 1, n - 1 - inner, -1))
    for s in SIDES:
        for a in range(inner - 1):
            f = [cross[near, s, a], cross[near, s, a + 1], where[ring[a + 1], s, m - 1] if (ring[a + 1], s, m - 1) in where else None, where[ring[a], s if (ring[a], s, m - 1) in where else 1, m - 1]]
            faces.append(f)
            paint.append(PAINT)
        rest = range(inner - 1, near + 1) if front else range(n - inner, near - 1, -1)
        faces.append([cross[near, s, inner - 1]] + [where[i, s, m - 1] for i in rest])
        paint.append(PAINT)
    # The wall before the joint.
    i = n - 1 if front else 0
    wall = [where[i, 1, k] for k in range(m)] + row(i)[-2:0:-1] + [where[i, -1, k] for k in range(m - 1, -1, -1)]
    faces.append(wall)
    paint.append(TRIM)
    o = make(name, verts, faces, PAINT)
    kinds = [PAINT]
    for p in paint:
        if p not in kinds:
            kinds.append(p)
            o.data.materials.append(mat(p))
    for f, p in zip(o.data.polygons, paint):
        f.material_index = kinds.index(p)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    loose = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    if loose:
        print("Warning: open edges in", name, loose)
    bm.to_mesh(o.data)
    bm.free()
    return o


def side_paint(z):
    for a, b, p in SIDE_BANDS:
        if a < z < b:
            return p
    return PAINT


def hollow(points, lean=lambda y, z: 0, low=FLOOR, high=2.572):
    """The space inside, to be cut out. points: the right half of its plan, from front to back; it runs out through the end at the joint. lean: how much further forward it is at a height."""
    ring = [Vector(p) for p in points] + [Vector((-p[0], p[1])) for p in points[::-1] if p[0] > 1e-6]
    zs = [low, 1.40, 1.84, high]
    verts = [Vector((p.x * (half(z) / 1.25), p.y + lean(p.y, z), z)) for p in ring for z in zs]
    n, m = len(ring), len(zs)
    faces = [(i * m + k, (i + 1) % n * m + k, (i + 1) % n * m + k + 1, i * m + k + 1) for i in range(n) for k in range(m - 1)]
    walls = len(faces)
    faces += [[i * m for i in range(n)][::-1], [i * m + m - 1 for i in range(n)]]
    o = make("cut", verts, faces, ENAMEL)
    o.data.materials.append(mat(CABIN))
    for i, f in enumerate(o.data.polygons):
        f.material_index = 1 if i >= walls or i % (m - 1) == 0 else 0
    return solid(o)


# --- Openings, for both parts ----------------------------------------------------------------

LOW, HIGH = 1.604, 2.584


def slot(a, b, low, high, r, n=4):
    return rounded([(a, low), (b, low), (b, high), (a, high)], r, n)


def tidy(line, least=.004):
    """Without points that nearly coincide: a cutter made from them would not be closed."""
    out = []
    for p in line:
        if not out or (Vector(p[:2]) - out[-1]).length > least:
            out.append(Vector(p[:2]))
    return out[:-1] if (out[0] - out[-1]).length < least else out


def inner_line(line, d):
    return tidy(badges.grown([tuple(p) for p in tidy(line)], -d))


def groove(skin, frame, a, b, width=.0055):
    """A straight joint between two panels, which may run over openings."""
    return ribbon(skin, frame, [a, b], width, TRIM, .0012, step=.4, gap=9)


def through(line, side, depth=.90):
    return prism(line, "x", side * depth, side * 1.40, TRIM)


def pane(skin, frame, line, parts, panes, rim=None, step=.30, rubber=.028, sunk=.012):
    """Glass in black rubber, which starts at the outline. rim: width of the bright frame inside it."""
    panes.append(patch("pane", skin, frame, inner_line(line, rubber * .6), GLASS, -sunk, step))
    flat = frame in (SIDE_R, SIDE_L)
    parts.append(ribbon(skin, frame, inner_line(line, rubber / 2), rubber, TRIM, .004 if flat else .002, True, step, 0 if flat else .006, 9))
    if rim:
        parts.append(ribbon(skin, frame, inner_line(line, rubber + rim / 2), rim, RIM, -.001, True, step, .004, 9))


class Glazing:
    """Side windows that stand next to each other in one black frame. panes: (rear edge, front edge, with a top that tilts), from the back to the front."""

    def __init__(self, side, *panes):
        self.side, self.panes, self.frame = side, panes, SIDE_R if side > 0 else SIDE_L
        self.lines = []
        for k, (a, b, _) in enumerate(panes):
            behind, ahead = .108 if k == 0 else .070, .108 if k == len(panes) - 1 else .070
            self.lines.append(rounded([(a, LOW, behind), (b, LOW, ahead), (b, HIGH, ahead), (a, HIGH, behind)], .1, 4))

    def cuts(self):
        return [through(inner_line(w, .008), self.side) for w in self.lines]

    def fit(self, skin, parts, panes):
        for line, (a, b, tilts) in zip(self.lines, self.panes):
            pane(skin, self.frame, line, parts, panes, .020)
            if tilts:
                parts.append(tube([Vector((self.side * 1.224, y, 2.378)) for y in (a + .028, b - .028)], .017, RIM, 6))
        # The black pillars, with the corners between the round ends of two panes.
        for k in range(len(self.panes) - 1):
            a, b, r = self.panes[k][1] - .008, self.panes[k + 1][0] + .008, .064      # its edges lie under the rubber
            turn = [(r * math.sin(t), r * (1 - math.cos(t))) for t in np.linspace(math.pi / 2, 0, 5)]
            low = [(a - r + dx, LOW + dz) for dx, dz in turn[::-1]], [(b + r - dx, LOW + dz) for dx, dz in turn]
            high = [(b + r - dx, HIGH - dz) for dx, dz in turn[::-1]], [(a - r + dx, HIGH - dz) for dx, dz in turn]
            line = low[0][:0] + [(a - r, LOW), (b + r, LOW)] + [(b + r - dx, LOW + dz) for dx, dz in turn[::-1]][1:] + high[0][::-1][:-1] + [(b + r, HIGH), (a - r, HIGH)] + high[1][::-1][1:] + low[0][::-1][:-1]
            parts.append(patch("pillar", skin, self.frame, line, TRIM, .0030, .30))


class Door:
    """Two leaves that fold back, with a broad rubber where they meet. c: the middle of it."""
    WIDE = .685

    def __init__(self, c):
        self.c = c
        self.lines = [slot(c + a, c + b, .985, 2.258, .075) for a, b in ((-.592, -.155), (.155, .592))]

    def cuts(self):
        return [through(inner_line(w, .006), 1) for w in self.lines]

    def fit(self, skin, parts, panes):
        c = self.c
        for line in self.lines:
            pane(skin, SIDE_R, line, parts, panes, None, .3, .022)
        parts.append(strip(skin, SIDE_R, [(c, 2.376), (c, .305)], .190, .022, TRIM, .5))
        for s in SIDES:
            parts.append(strip(skin, SIDE_R, [(c + s * .672, 2.376), (c + s * .672, .305)], .036, .012, TRIM, .5))
            for low, high, m in () if c + s * .75 > SHUT else ((.305, .585, SKIRT), (.585, .728, PAINT), (.728, .928, LIME), (.928, 2.376, PAINT)):      # the rounded edge of the body beside the leaves
                parts.append(sweep(skin, SIDE_R, [(c + s * .722, low), (c + s * .722, high)], [(-.030, -.002), (-.024, .010), (-.006, .014), (.012, .010), (.030, -.002)], m, False, .8))
            a, b = sorted((c + s * .135, c + s * .625))
            parts += [groove(skin, SIDE_R, (a, z), (b, z)) for z in (.745, .905)] + [groove(skin, SIDE_R, (y, .745), (y, .905)) for y in (a, b)]
        parts += [strip(skin, SIDE_R, [(c - .690, 2.388), (c + .690, 2.388)], .026, .014, TRIM, .5), box((1.225, c, .276), (.060, 1.35, .050), ENAMEL, .008, 1)]

    def inside(self):
        """The steps behind the leaves, the bars to hold on to."""
        c = self.c
        out = [box((1.130, c + s * .400, 1.060), (.020, .020, 1.0), RIM, rot=(s * .35, 0, 0)) for s in SIDES]
        return out + [tube([(1.02, c + s * .700, FLOOR), (1.02, c + s * .700, 2.56)], .016, YELLOW if s < 0 else RIM, 6) for s in SIDES]


WELL = .520
SLANT = [(.578, .302), (.565, .600), (.520, .780), (.452, .920), (.385, 1.022), (.340, 1.072), (.290, 1.100), (.240, 1.109)]


class Arch:
    """The black panel around a wheel: slanting ends and a flat top, with a round opening."""

    def __init__(self, y):
        self.y = y
        self.arc = [(y + WELL * math.cos(a), .478 + WELL * math.sin(a)) for a in np.linspace(-.345, math.pi + .345, 25)]
        self.shape = [(y + u, v) for u, v in SLANT] + [(y - u, v) for u, v in SLANT[::-1]]

    def cuts(self):
        # Not round but along the outline of the black panel that hides it: a round edge loses points in the simplified version, and the paint shows below the lip.
        half_ = [(.560, .05), (.548, .620), (.437, .920), (.270, 1.092)]
        line = [(self.y + u, v) for u, v in half_] + [(self.y - u, v) for u, v in half_[::-1]]
        return [prism(line, "x", s * .62, s * 1.40, TRIM) for s in SIDES]

    def clear(self, platforms):
        """Cuts the housings of the wheels out of the platforms under the seats, which would hang before the wheels."""
        arc = [(self.y + .606 * math.cos(a), .478 + .606 * math.sin(a)) for a in np.linspace(-.5, math.pi + .5, 21)]
        for o in platforms:
            for s in SIDES:
                co = [v.co for v in o.data.vertices]
                if max(s * p.x for p in co) > .62 and min(p.y for p in co) < self.y + .6 and max(p.y for p in co) > self.y - .6:
                    cut(o, [prism(arc, "x", s * .612, s * 1.30, CABIN)])
        return platforms

    def fit(self, skin):
        out = [patch("arch", skin, SIDE_R, self.shape + self.arc[::-1], TRIM, .007, .30),
               lip(skin, [(p[0], max(p[1], .304)) for p in self.arc], rise=.016, width=.014, inner=.03, material=TRIM, step=.09),
               sweep(skin, SIDE_R, self.shape, [(-.004, -.002), (-.004, .010), (.004, .020), (.026, .020), (.034, .006)], TRIM, False, .12)]
        return both(out)

    def housing(self):
        """The tin over the wheel: a dark tunnel from outside, a hump under the seats from inside."""
        turns = np.linspace(-.18, math.pi + .18, 15)
        out = []
        for r, material, k in ((.602, TRIM, 1), (.630, CABIN, -1)):
            arc = [Vector((0, self.y + r * math.cos(a), .478 + r * math.sin(a))) for a in turns]
            wall_x = .625 if k > 0 else .595
            tunnel = make("housing", [p + Vector((x, 0, 0)) for p in arc for x in (wall_x, 1.205)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(arc) - 1)], material)
            middle = Vector((.9, self.y, .478))
            if sum((middle - p.center).dot(p.normal) for p in tunnel.data.polygons) * k < 0:
                tunnel.data.flip_normals()
            finish(tunnel, 40)
            wall = make("housing", [p + Vector((wall_x, 0, 0)) for p in arc], [list(range(len(arc)))], material)
            if wall.data.polygons[0].normal.x * k < 0:
                wall.data.flip_normals()
            out += [tunnel, wall]
        return both(out)


def carved(hull, cuts):
    """Cuts all openings and gives the panels their even shading back."""
    original = hull.copy()
    original.data = hull.data.copy()
    cut(hull, cuts)
    keep_reflections(hull, original, crisp=True)
    bpy.data.objects.remove(original)
    return hull


def side_things(skin, parts, y0, y1, rails, amber, seams):
    """Along both flanks from y0 to y1: the gutter, strips of bright metal over the skirt, lamps, joints between the panels.
    rails, amber, seams: for the right and the left side."""
    for k, f in enumerate((SIDE_R, SIDE_L)):
        parts += [strip(skin, f, [(y0, GUTTER + .006), (y1, GUTTER + .006)], .016, .014, PAINT, .8), ribbon(skin, f, [(y0, GUTTER - .006), (y1, GUTTER - .006)], .008, TRIM, .0015, step=.8, gap=9)]
        parts += [strip(skin, f, [(a, .608), (b, .608)], .040, .010, ENAMEL, .8) for a, b in rails[k]]
        point = on(skin, f)
        s = 1 if f is SIDE_R else -1
        for y, z, w, h in amber[k]:
            line = box_of(y - w / 2, y + w / 2, z - h / 2, z + h / 2) if s > 0 else [(y + w / 2, z - h / 2), (y - w / 2, z - h / 2), (y - w / 2, z + h / 2), (y + w / 2, z + h / 2)]
            parts.append(quad_lens(lambda u, v, d, q=point: q(u, v, d + .012), line, AMBER, .008, 0, 2, 4))
            parts.append(ribbon(skin, f, slot(y - w / 2 - .003, y + w / 2 + .003, z - h / 2 - .003, z + h / 2 + .003, .008, 2), .012, TRIM, .009, True, .3, .003, 9))
        for y, low, high in seams[k]:
            parts.append(groove(skin, f, (y, low), (y, high)))


def board(side, a, b, texts):
    """A yellow sign with the stops of the line, under the windows."""
    x, y, z, h = side * 1.253, (a + b) / 2, 1.528, .126
    parts = [box((x, y, z), (.018, b - a, h), YELLOW, .002, 1)] + [box((x, e, z), (.026, .030, h + .012), TRIM) for e in (a, b)]
    on_it = badges.Place((x + side * .0092, y, z), (side, 0, 0))
    return parts + [badges.word(on_it.moved((share - .5) * (b - a), up), words, size, TRIM, None, z0=.0008, z1=.0008, fine=1) for share, up, size, words in texts]


def tall(high, bold):
    """The height to ask for, and how far to go up, for capitals and figures that are really `high` and stand in the middle of their place: those of the font are lower than it says."""
    ends = [y for _, y in badges.letters("4", bold, 1.0, 0.0, 2)[0]]
    asked = high / (max(ends) - min(ends))
    return asked, (.5 - (max(ends) + min(ends)) / 2) * asked


@badges.emblem
def figures(place, text, high, wide, material, bold=.03, z0=0.0, z1=.0010, thick=.19):
    """A number that ends with a 1, drawn as a plain stem with a small flag: the 1 of the font has a foot."""
    asked, up = tall(high, bold)
    stem, flag, r = thick * high, .10 * high, wide / 2
    rest = wide - stem - flag - .06 * high
    one = [(r, -high / 2), (r, high / 2), (r - stem * .95, high / 2), (r - stem - flag, high * .35), (r - stem - flag, high * .18), (r - stem, high * .27), (r - stem, -high / 2)]
    return [badges.word(place.moved(-r + rest / 2, up), text[:-1], asked, material, rest, z0=z0, z1=z1, bold=bold), badges.marked(2)(badges.plate)(place, one, material, z0, z1)]


@badges.emblem
def line_plate(place, w, h):
    """The yellow plate with the number of the line in thin figures, as if drawn with a stencil. Marked as an emblem, so that it can still be read from across the street."""
    k, pen = h * .47, h * .042
    nine = [(.02, .08), (.09, .02), (.20, 0), (.33, .03), (.43, .14), (.48, .32), (.50, .55), (.50, .74), (.46, .89), (.37, .98), (.25, 1), (.13, .98), (.04, .89), (0, .74), (.03, .58), (.11, .48), (.23, .45), (.36, .48), (.46, .58)]
    at = place.moved(-w * .265, -k * .47, .010)
    return [badges.plate(place, badges.slab_of(w, h, .022, 3), YELLOW, 0, .010), badges.stroke(at, [(x * k, y * k) for x, y in badges.curve2(nine, 2)], pen, TRIM, 0, .0012),
            badges.stroke(at, [(w * .475, -pen / 2), (w * .475, k + pen / 2)], pen, TRIM, 0, .0012)]


def notice(skin, side, y, z=1.045):
    """The small black sign beside a door."""
    f = SIDE_R if side > 0 else SIDE_L
    at = badges.spot(skin, f, (y, z))
    return [badges.plate(at, badges.slab_of(.105, .180, .012, 2), TRIM, 0, .0022), badges.plate(at.moved(0, .030), badges.circle(.030, 20), PLATE, 0, .0030), badges.plate(at.moved(0, -.055), badges.slab_of(.075, .020), PLATE, 0, .0030)]


def lamp(side, y, z, w, h, material, deep=.030):
    """A small box lamp or a reflector on the flank."""
    return [box((side * (half(z) + deep / 2 - .004), y, z), (deep, w, h), material, .008, 2), box((side * (half(z) + .002), y, z), (.010, w + .012, h + .012), TRIM)]


def hatch(y, w=.66, long=.72):
    """A lid of pale plastic in the roof."""
    return [box((0, y, 2.944), (w, long, .052), PAINT, .018, 2), box((0, y, 2.924), (w + .05, long + .05, .030), TIRE)]


def hoop(y, way):
    """The bright frame at the end of a body, to which the bellows is laced. way: towards the joint."""
    line = [(half(z) - .012, z) for z in (.330, 1.20, 2.00, 2.60, 2.76)] + [(x, top(x) - .012) for x in (1.13, .85, .55, .28, 0)]
    path = [Vector((x, y + way * .012, z)) for x, z in line] + [Vector((-x, y + way * .012, z)) for x, z in line[-2::-1]]
    return tube(path, .016, RIM, 5)


# --- Inside, for both parts ------------------------------------------------------------------

@badges.marked(2)
def squares(origin, u, v, w, h, m, n, off):
    """The pattern of the seats: dark red squares on orange. Marked like lettering, so the version for the distance leaves it out."""
    vs, fs = [], []
    u, v = Vector(u), Vector(v)
    out = u.cross(v) * off
    for i in range(m):
        for k in range(n):
            if (i + k) % 2 == 0:
                fs.append([len(vs) + q for q in range(4)])
                vs += [Vector(origin) + u * ((i + a) / m - .5) * w + v * ((k + b) / n - .5) * h + out for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
    return make("squares", vs, fs, CLARET)


# Marked like lettering: things inside that nobody sees from 16 m away, which the version for the distance leaves out.
near = badges.marked(2)


@near
def grips(x, y, wide, base, way, count_, floor):
    """A handle on the back beside the gangway, and the foot under the seats."""
    out = []
    if x:
        u = x - math.copysign(wide / 2 - .150, x)
        out.append(tube([(u + a, y - way * (.310 + b * .17), base + 1.040 + b) for a, b in ((-.070, 0), (-.062, .056), (.062, .056), (.070, 0))], .010, TRIM, 5))
    low = floor or base - .040
    return out + [box((x, y, (low + base + .400) / 2), (.060, .300, base + .400 - low), TRIM)]


@near
def pads(boxes):
    return [box(at, size, material, bevel, 1, rot=rot) for at, size, material, bevel, rot in boxes]


@badges.emblem
def plain_pads(boxes):
    """Hidden in the padded ones, and in their place from 16 m on. Emblems stay as they are: so many round edges kept the whole bus from getting simpler."""
    return [box(at, tuple(v - .012 for v in size), material, 0, rot=rot) for at, size, material, _, rot in boxes]


def bench(x, y, wide, base=FLOOR, way=1, count_=2, floor=None):
    """Seats side by side, facing forwards (way = 1) or back, in orange and dark red cloth that is folded over the top of their black shells. floor: under their foot."""
    out, one, boxes = [], wide / count_, []
    turn, lean = Matrix.Rotation(way * .17, 3, "X"), (way * .17, 0, 0)
    for k in range(count_):
        u = x - wide / 2 + one * (k + .5)
        back = Vector((u, y - way * .222, base + .765))
        cap = back + turn @ Vector((0, -way * .018, .250))
        boxes += [((u, y, base + .430), (one - .012, .420, .070), FLAME, .022, (0, 0, 0)), (back, (one - .012, .056, .590), FLAME, .020, lean),
                  (back + turn @ Vector((0, -way * .034, -.060)), (one - .036, .036, .520), TRIM, .012, lean), (cap, (one - .012, .092, .092), FLAME, .024, lean)]
        out += [squares(back + turn @ Vector((0, way * .0285, 0)), (-way, 0, 0), turn @ Vector((0, 0, 1)), one - .05, .545, 4, 6, .0006), squares((u, y, base + .4656), (1, 0, 0), (0, 1, 0), one - .05, .380, 4, 4, .0006),
                squares(cap + turn @ Vector((0, -way * .0465, 0)), (way, 0, 0), turn @ Vector((0, 0, 1)), one - .06, .050, 4, 1, .0006)]
    return out + pads(boxes) + plain_pads(boxes) + grips(x, y, wide, base, way, count_, floor)


def poles(spots, rail_ends, x=.420):
    """Bright posts from floor to ceiling, and the two rails under it."""
    return [tube([(px, y, FLOOR), (px, y, 2.565)], .017, RIM, 6) for px, y in spots] + [tube([(s * x, y, 2.300) for y in rail_ends], .016, RIM, 6) for s in SIDES]


def tongue(y, way):
    """The floor between the end of a body and the round plate over the joint, on both sides of the gangway. way: from the body towards the joint.
    Its corners leave the other part's free up to 52 degrees."""
    r, joint_y = PLATE_R + .010, y + way * GAP
    arc = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(math.radians(27), math.radians(57.5), 7)]
    line = [(1.150, GAP + .05), (1.150, .600)] + arc
    return [prism([(s * x, joint_y - way * d) for x, d in line], "z", FLOOR - .060, FLOOR - .002, TIRE) for s in SIDES]


PLATE_R = .975              # of the round floor that turns over the joint


def curtain(joint_y, way, r):
    """The curved walls beside the round floor: each part of the bus has its half of them, which slide past each other. way: from the joint to that part."""
    turns = np.radians(np.linspace(-6, 50, 8))
    out = []
    for s in SIDES:
        arc = [Vector((s * r * math.cos(a), joint_y + way * r * math.sin(a), 0)) for a in turns]
        for t, material, za, zb in ((.012, TRIM, .655, 1.420), (.017, FLAME, 1.200, 1.330)):
            rows = [[p * k + Vector((0, joint_y * (1 - k), z)) for z in (za, zb)] for k in (1 - t / r, 1 + t / r) for p in arc]
            n = len(arc)
            loop = rows[:n] + rows[n:][::-1]
            vs = [v for row in loop for v in row]
            m = len(loop)
            out.append(solid(make("curtain", vs, [(2 * i, (2 * i + 2) % (2 * m), (2 * i + 3) % (2 * m), 2 * i + 1) for i in range(m)] + [(2 * i + 1, 2 * i + 3, 2 * (m - 2 - i) + 1, 2 * (m - 1 - i) + 1) for i in range(n - 1)] + [(2 * i, 2 * i + 2, 2 * (m - 2 - i), 2 * (m - 1 - i)) for i in range(n - 1)], material)))
        inside = [p * (1 - .0185 / r) + Vector((0, joint_y * (.0185 / r), 0)) for p in arc]
        for i, (p, q) in enumerate(zip(inside, inside[1:])):
            for k in range(2):
                for e in range(2):
                    if (i * 2 + e + k) % 2 == 0:
                        a, b = p.lerp(q, e / 2), p.lerp(q, (e + 1) / 2)
                        way_in = (Vector((0, joint_y, 0)) - a)
                        o = make("squares", [a + Vector((0, 0, 1.205 + .060 * k)), b + Vector((0, 0, 1.205 + .060 * k)), b + Vector((0, 0, 1.265 + .060 * k)), a + Vector((0, 0, 1.265 + .060 * k))], [(0, 1, 2, 3)], CLARET)
                        if o.data.polygons[0].normal.dot(way_in) < 0:
                            o.data.flip_normals()
                        out.append(o)
        out.append(tube([p + Vector((0, 0, 1.450)) for p in arc], .018, RIM, 6))
    return out


# --- Wheels ----------------------------------------------------------------------------------

def wheel(deep=False):
    """A steel disc with round holes and ten nuts, in a truck's tyre. deep: of a twin wheel, its disc far inside.
    Below 1,680 triangles the game halves it only once for the distance, and the rim stays round: so there are no rings where nobody looks."""
    outer = [(.108, .302), (.124, .318), (.138, .350), (.142, .390), (.132, .436), (.094, .480), (.062, RADIUS), (.053, .476), (.044, RADIUS), (.012, RADIUS), (.008, .478)]
    inner = [(-.008, .478), (-.012, RADIUS), (-.044, RADIUS), (-.053, .476), (-.062, RADIUS), (-.094, .480), (-.132, .436), (-.138, .360), (-.108, .302)]
    side = [(x, r, TIRE if i else None) for i, (x, r) in enumerate(outer + inner)]
    if deep:
        hub = [(.052, 0, None), (.052, .066, RIM), (.004, .078, RIM), (-.002, .150, RIM), (-.032, .162, RIM), (-.046, .238, RIM), (-.030, .268, RIM), (.060, .276, RIM), (.118, .292, RIM), (.118, .306, RIM), (.104, .308, RIM)]
        nut, hole = (.010, .115), (-.0405, .222)
    else:
        hub = [(.150, 0, None), (.150, .078, RIM), (.142, .088, RIM), (.118, .092, RIM), (.114, .190, RIM), (.074, .206, RIM), (.052, .240, RIM), (.046, .262, RIM), (.066, .276, RIM), (.118, .292, RIM), (.118, .306, RIM), (.104, .308, RIM)]
        nut, hole = (.118, .142), (.0535, .238)
    parts = [spin(side, 24), spin(hub, 24)]
    for i in range(10):
        _, y, z = polar(0, nut[1], i * math.tau / 10)
        x = nut[0]
        parts.append(spin([(x + .014, 0, None), (x + .014, .013, RIM), (x - .012, .015, RIM)], 6, (y, z)))
        if i % 2 == 0:
            _, y, z = polar(0, hole[1], (i + .5) * math.tau / 10)
            parts.append(spin([(hole[0], 0, None), (hole[0], .018, TIRE)], 7, (y, z)))
    if deep:       # the tyre of the inner wheel
        parts.append(spin([(-.170, .46, None), (-.195, RADIUS, TIRE), (-.405, RADIUS, TIRE), (-.430, .46, TIRE), (-.430, 0, TIRE)], 12))
    else:          # what closes it on the inside
        parts.append(spin([(-.108, .304, None), (-.108, 0, TRIM)], 12))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


# --- The front part --------------------------------------------------------------------------

SHUT = 5.105                # here the sides end and the cut-off corner begins
FACE = Curve((.300, 5.345), (.785, 5.362), (1.040, 5.380), (1.300, 5.390), (1.420, 5.384), (1.840, 5.312), (2.448, 5.204), (SOFFIT, 5.192))
EDGE = Curve((.300, 1.140), (.850, 1.138), (1.300, 1.130), (1.560, 1.126), (2.190, 1.166), (2.448, 1.190), (SOFFIT, 1.196))      # where the face meets the cut-off corner
BROW = Curve((SOFFIT, 5.250), (2.700, 5.286), (2.810, 5.304), (2.950, 5.312))


def facing(x, z):
    return FACE(z) - .037 * (x / 1.135) ** 2


def corner_at(t, z):
    """On the cut-off corner: 0 at the face, 1 at the side."""
    x = EDGE(z)
    a, b = Vector((x, facing(x, z))), Vector((half(z) - .004, SHUT))
    return tuple(a.lerp(b, t))


def nose_columns(level=None):
    xs = (0, .36, .72, 1.080) if not level else (0, 1.080)
    out = [Column(lambda z, up, x=x: (x, BROW(z) - .012 * (x / 1.2) ** 2 if up else facing(x, z)), (0, 1), "face", .440) for x in xs]
    out.append(Column(lambda z, up: (1.150, BROW(z) - .012) if up else (EDGE(z), facing(EDGE(z), z)), (0, 1), "corner", .440))
    if not level:
        out.append(Column(lambda z, up: (1.196, BROW(z) - .0135) if up else corner_at(.45, z), (.3, 1), "corner", .420))
        out.append(Column(lambda z, up: (1.214, BROW(z) - .032) if up else corner_at(.88, z), (1, .7), "edge", .320))
    else:
        out.append(Column(lambda z, up: (1.214, BROW(z) - .014) if up else corner_at(.5, z), (1, 1), "corner", .400))
    return out


def front_paint(zone, z):
    if zone == "side":
        return side_paint(z)
    if z < .790 and zone != "edge":
        return TRIM
    return PAINT


def front_paint_far(zone, z):
    """From afar the two stripes of the nose are part of the skin."""
    return front_paint(zone, z) if zone != "face" or z < .790 else SKIRT if .868 < z < .896 else LIME if .922 < z < .950 else PAINT


def body(level=None):
    ys = [SHUT, 4.80, 4.10, 3.40, 2.60, 1.80, 1.00, .20, -.60, -1.40, -2.20, -3.00, -3.60, END + .035] if not level else [SHUT, .60]
    rows = [r for r in ROWS if r[0] not in (.868, .896, .922, .950)] if not level else [r for r in ROWS if r[0] in ((.302, .585, .728, .790, .868, .896, .922, .928, .950, 1.300, 1.840, SOFFIT, 2.692, 2.720, 2.751, 2.772) if level == "far" else (.302, .585, .728, .790, .896, .928, 1.420, SOFFIT, 2.720, 2.751))]
    nose = nose_columns(level)
    paint = front_paint_far if level != "tiny" else lambda zone, z: SKIRT if zone == "side" and 2.720 < z < 2.76 else front_paint_far(zone, z)
    if not level:
        paint = front_paint
    return grid("shell", nose + [side_column(y) for y in ys] + [side_column(END, .016)], 5 if not level else 3, (True, False), paint, rows)


SCREEN = [(0, 1.318), (.300, 1.325), (.600, 1.346), (.850, 1.374), (1.060, 1.405, .190), (1.163, 2.448, .140)]
CORNER = Frame((1.246 + .9162, SHUT + .4008, 0), (-.4008, .9162, 0), (-.9162, -.4008, 0))
WEDGE = rounded([(.032, .885, .070), (.188, .885, .070), (.243, 1.560, .200), (.066, 2.190, .014), (.034, 2.190, .014)], .05, 5)
CAB = [(3.620, 1.477, .105), (5.040, 1.477, .105), (5.040, 2.488, .105), (3.620, 2.488, .105)]
BLIND = [(.766, 2.600, .055), (.740, 2.822, .050), (.460, 2.850), (.230, 2.862), (0, 2.866)]
DOORS = (Door(4.395), Door(-1.400))
ARCHES = (Arch(AXLE), Arch(-AXLE))
RIGHT = (Glazing(1, (-.620, .742, True), (.768, 2.172, True), (2.198, 3.550, True)), Glazing(1, (-3.570, -2.275, True)))
LEFT = (Glazing(-1, (-3.570, -2.160, False), (-2.134, -.728, True), (-.702, .712, False), (.738, 2.156, True), (2.182, 3.545, False)),)


def screen_line():
    right = rounded([(0, 1.300, 0)] + [(p[0], p[1], p[2] if len(p) > 2 else 0) for p in SCREEN] + [(0, 2.448, 0)], 0, 7)
    right = [p for p in right if p.x > 1e-6]
    return [Vector((0, SCREEN[0][1]))] + right + [Vector((0, 2.448))] + [Vector((-p.x, p.y)) for p in right[::-1]]


def blind_line():
    right = [p for p in rounded([(0, 2.600, 0)] + [(p[0], p[1], p[2] if len(p) > 2 else 0) for p in BLIND], 0, 5) if p.x > 1e-6]
    return [Vector((0, 2.600))] + right + [Vector((0, 2.866))] + [Vector((-p.x, p.y)) for p in right[::-1]]


def kept(hull, where):
    """Counts nose or tail as an emblem: simplified with the rest of the skin they lost the ends of the bands and the corners of the windows."""
    hull.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [int(where(p.center)) for p in hull.data.polygons])
    return hull


def shell(parts, panes):
    hull = body()
    skin = Skin(hull)
    cab = rounded([(a, b, r) for a, b, r in CAB], .1, 5)
    screen, blind = screen_line(), blind_line()
    cuts = [pocket(skin, AHEAD, inner_line(screen, .020), .190, TRIM, .12)]
    wedge = pocket(skin, CORNER, inner_line(WEDGE, .012), .110, TRIM, .10)
    cuts += [wedge] + mirrored([wedge])
    cuts.append(hollow([(0, 5.320), (.90, 5.300), (1.070, 5.220), (1.185, 5.030), (1.190, 4.900), (1.190, END - .10)], lambda y, z: FACE(min(z, 2.5)) - 5.390 if y > 5.1 else 0))
    for q in ARCHES + DOORS + RIGHT + LEFT:
        cuts += q.cuts()
    cuts.append(through(inner_line(cab, .008), -1))
    cuts.append(pocket(skin, AHEAD, inner_line(blind, .014), .035, TRIM, .12))
    hull = carved(hull, cuts)
    parts.append(kept(hull, lambda p: p.y > 3.62))
    for q in RIGHT + LEFT + DOORS:
        q.fit(skin, parts, panes)
    pane(skin, SIDE_L, cab, parts, panes, .030)
    pane(skin, AHEAD, screen, parts, panes, None, .10, .046, .014)
    a, b = [], []
    pane(skin, CORNER, WEDGE, a, b, None, .10, .022)
    parts += both(a)
    panes += both(b)
    for q in ARCHES:
        parts += q.fit(skin)
    return skin


# The line, where it goes and whose bus it is are read from across the street: marked as emblems, not as lettering, which is left out from 16 m on.
big_word = badges.emblem(badges.word.__wrapped__)
big_ratp = badges.emblem(badges.ratp_word.__wrapped__)


def mend():
    """Made bold, the G of the font puts out a thorn at the foot of its bar. The mesh of a word is kept, so once is enough."""
    points = badges.letters("GARE", .035, 1.06, 0.0, 2)[0]
    for i, p in enumerate(points):
        if math.hypot(p[0] - 1.001, p[1] - .250) < .002:
            points[i] = (.696, .262)


def big_figures(*args):
    out = figures(*args)
    for o in out:
        o.data.attributes["badge"].data.foreach_set("value", [1] * len(o.data.polygons))
    return out


@badges.emblem
def stripes(skin):
    """Two stripes across the face, interrupted by the board's letters and the lozenge. Sheets of their own: the light version would lose such narrow bands of the skin."""
    out = []
    for a, b, m in ((.868, .896, SKIRT), (.922, .950, LIME)):
        def lozenge(z):
            return .118 - (z - .905) * .729 if z > .905 else .118 - (.905 - z) * .850
        spans = [(lambda z: -1.134, lambda z: -lozenge(z)), (lozenge, lambda z: .612 - (z - .858) * .54), (lambda z: .990 - (z - .858) * .50, lambda z: 1.134)]
        for left, right in spans:
            inner = [x for x in (-1.080, -.72, -.36, .36, .72, 1.080) if max(left(a), left(b)) + .01 < x < min(right(a), right(b)) - .01]
            vs = []
            for i in range(len(inner) + 2):
                for z in (a, b):
                    h = AHEAD.shoot(skin, (left(z) if i == 0 else right(z) if i > len(inner) else inner[i - 1], z))
                    vs.append(h[0] + h[1] * .0012)
            fs = [(2 * i + 2, 2 * i, 2 * i + 1, 2 * i + 3) for i in range(len(inner) + 1)]
            out.append(make("stripe", vs, fs, m))
    return out


def fleet_number(place, w, h, high, wide):
    """Heavy white figures on black, as on the backs of the photos of 1984."""
    return [badges.plate(place, badges.slab_of(w, h), TRIM, 0, .002)] + figures(place, FLEET, high, wide, PLATE, .05, .002, .0032, .22)


def peak(parts, skin):
    """What stands on the face over the screen: the blind behind its glass, the pressed panels beside it."""
    ahead = on(skin, AHEAD)
    parts.append(ribbon(skin, AHEAD, inner_line(blind_line(), .011), .030, TIRE, .004, True, .10, .008, 9))

    def spot(x, z):
        return badges.Place((x, BROW(z) - .012 * (x / 1.2) ** 2 - .030, z), (0, 1, -.17))
    for a, b in ((.400, .738), (-.738, .232)):
        at = spot((a + b) / 2, 2.707)
        parts.append(badges.plate(at, badges.slab_of(b - a, .192), FLAME, 0, .001))
    # Seen from in front, the right of the bus is on the left.
    mend()
    parts += big_figures(spot(.545, 2.713).moved(0, 0, .0012), LINE, .140, .146, PLATE)
    asked, up = tall(.124, .035)
    for text, x, w in WHERE_TO:
        # Twice: the bold letters of this font lose the bar of the A, the plain ones have it.
        parts += [big_word(spot(x, 2.722).moved(0, up, .0012), text, asked, PLATE, w, z1=.0010, bold=b, spacing=1.06) for b in (.035, -.005)]
    parts.append(badges.emblem(badges.plate)(spot(-.066, 2.681).moved(0, 0, .0012), badges.slab_of(.050, .018), PLATE, 0, .0010))
    for s in SIDES:
        x0, x1 = .806, 1.140
        line = rounded([(s * x0, 2.592), (s * x1, 2.592), (s * x1, 2.768), (s * x0, 2.806)][::s], .034, 4)
        parts += [ribbon(skin, AHEAD, line, .016, PAINT, .002, True, .08, .007, 9), seam(skin, AHEAD, inner_line(line, .012), .0035, n=0, step=.08)]
        parts.append(sweep(skin, AHEAD, [(s * .784, 2.560), (s * .784, 2.838)], [(-.006, 0), (-.005, .008), (.005, .008), (.006, 0)], PAINT, False, .1))
    for x in (.430, -.360):
        parts.append(turned([(0, .012), (.004, .011), (.006, 0)], 10, TRIM, ahead(x, 2.500, 0), (0, 1, 0)))


def bumper(level=None):
    """White steel around the cut-off corners to the sides, its lower edge falling towards them."""
    half_ = [(1.247, 5.112), (1.240, 5.132), (1.098, 5.412), (1.060, 5.428), (.70, 5.438), (.35, 5.444), (0, 5.446)] if not level else [(1.247, 5.112), (1.098, 5.412), (0, 5.446)]
    path = [Vector(p) for p in half_] + [Vector((-x, y)) for x, y in half_[-2::-1]]

    def profile(p, i, n):
        low = float(np.interp(abs(p.x), [1.080, 1.244], [.396, .302]))
        if level:
            return [(.603, .06), (.599, 0), (low, .004), (low + .004, .06)]
        return [(.602, .090), (.603, .012), (.597, .002), (.590, 0), (low + .014, 0), (low + .004, .004), (low, .014), (low + .002, .070)]
    return wrap(path, profile, PAINT)


def face(parts, skin):
    ahead = on(skin, AHEAD)
    # The letters of the board and the hand on the left as one looks at it, on their own white ground across the stripes; the maker's lozenge in the middle.
    parts += stripes(skin)
    parts += big_ratp(badges.spot(skin, AHEAD, (.772, .909), lift=.0014), .385, .084, TRIM)
    parts += badges.ratp_hand(badges.spot(skin, AHEAD, (.828, 1.155), lift=.0010), .311)
    parts += badges.bus_lozenge(badges.spot(skin, AHEAD, (0, .906), lift=.002), .232)
    # Lamps in the black band: square ones in bright frames, amber over clear outside them.
    right = square_lamp(ahead, box_of(.672, .945, .612, .775), .022, .016, .014, .010, 14, RIM)
    for f in right[1].data.polygons:      # clear glass: the bulb and its bright bowl show through
        f.material_index = 0
    right.append(tube([Vector(ahead(p.x, p.y, .0125)) for p in rounded(box_of(.689, .928, .629, .758), .014, 4)], .0045, TRIM, 4, True))
    for z, m in ((.735, AMBER), (.647, LAMP)):
        at = Vector(ahead(1.025, z, 0))
        right += [turned([(0, .043), (.008, .042), (.012, .037)], 16, TRIM, at, (0, 1, 0)), turned([(.010, .038), (.018, .030), (.022, .015), (.023, 0)], 16, m, at, (0, 1, 0))]
    parts += both(right)
    parts.append(bumper())
    out = 5.440
    for s in SIDES:      # rubber blocks across the bumper
        o = box((s * .612, out + .006, .484), (.118, .060, .196), TRIM, .012, 2)
        parts += [o, box((s * .612, out - .040, .602), (.118, .110, .014), TIRE, .004, 1)]
        line = rounded(box_of(.692, .920, .414, .588, s)[::s], .012, 3)
        parts.append(tube([Vector((p.x, 5.4405 - .010 * (abs(p.x) - .4) , p.y)) for p in line], .0028, ENAMEL, 3, True))
    parts += fleet_number(badges.Place((0, out + .006, .489), (0, 1, 0)), .460, .096, .080, .232)
    parts += [box((0, 5.200, .345), (2.10, .20, .120), TRIM), box((0, 5.340, .355), (.36, .06, .06), TRIM, .01, 1)]
    # Two wipers with double arms that hang from above, their blades parked upright beside each other.
    for foot, low, high in ((.650, (.112, 1.790), (.172, 2.368)), (-.640, (-.128, 1.795), (-.078, 2.366))):
        hub = Vector(ahead(foot, 2.480, .004))
        mid = ((low[0] + high[0]) / 2, (low[1] + high[1]) / 2)
        parts += [box(hub + Vector((d, .012, 0)), (.044, .036, .050), TRIM, .008, 1) for d in (0, .062 * (1 if foot > 0 else -1))]
        for d in (0, .062 * (1 if foot > 0 else -1)):
            pts = [hub + Vector((d, .026, -.008))]
            for t, h in ((.35, .060), (.75, .055), (1, .026)):
                u = foot + d * (1 - t * .8) + (mid[0] - foot) * t
                pts.append(Vector(ahead(u, 2.465 + (mid[1] - 2.465) * t, h)))
            parts.append(tube(pts, .0060, TRIM, 5))
        line = [Vector(ahead(low[0] + (high[0] - low[0]) * t, low[1] + (high[1] - low[1]) * t, .018)) for t in np.linspace(0, 1, 6)]
        parts += [tube(line, .009, TRIM, 5), tube([line[1] + Vector((0, .006, 0)), Vector(ahead(*mid, .034)), line[4] + Vector((0, .006, 0))], .006, TRIM, 4)]


def mirrors(parts):
    """Tall plates on bent rods from the corners of the peak."""
    for s in SIDES:
        x = 1.318 if s > 0 else 1.368
        at = Vector((s * x, 5.215, 2.222 if s > 0 else 2.250))
        turn = s * -.10
        parts += [box(at, (.158, .052, .390), TRIM, .030, 2, rot=(0, 0, turn)), box(at + Vector((0, -.0265, 0)), (.134, .004, .350), REFLECTOR, 0, rot=(0, 0, turn))]
        if s < 0:      # the driver's has a pale back
            parts.append(box(at + Vector((0, .0262, 0)), (.136, .006, .362), PAINT, .002, 1, rot=(0, 0, turn)))
        hang = at + Vector((s * .004, .034, 0))
        parts.append(tube(smooth_line([Vector((s * 1.205, 5.130, 2.470)), Vector((s * (x - .08), 5.190, 2.480)), Vector((s * (x - .01), 5.240, 2.462)), hang + Vector((0, 0, .150)), hang + Vector((0, 0, -.060))], 3), .011, TRIM, 6))
        parts.append(box((s * 1.212, 5.128, 2.470), (.040, .060, .060), TRIM, .010, 1))


def interior(parts):
    x, y, z = SEAT_AT
    parts += [box((-x, y, z - .032), (.480, .440, .120), SEAT, .045, 2), box((-x, y - .235, z + .260), (.460, .110, .560), SEAT, .045, 2, rot=(.16, 0, 0)), box((-x, y, (z + FLOOR) / 2 - .06), (.300, .300, z - FLOOR - .10), TRIM, .01, 1)]
    turned_ = Matrix.Translation((-x, y + .440, z + .270)) @ Matrix.Rotation(.55, 4, "X")
    items = [tube([(.240 * math.cos(a), .240 * math.sin(a), 0) for a in np.linspace(0, math.tau, 24, False)], .015, TRIM, 5, True), turned([(-.40, .035), (-.03, .035), (.010, .050), (.020, 0)], 14, TRIM, (0, 0, 0), (0, 0, 1))]
    items += [box((0, s * .12, 0), (.050, .235, .024), TRIM, .008, 1) for s in SIDES]
    for o in items:
        o.data.transform(turned_)
    parts += items
    # Dashboard with its desk beside the driver, the cash desk, the wall behind the driver.
    parts += [box((-.10, 5.050, 1.130), (2.02, .300, .400), CABIN, .060, 2), box((-x, 4.890, 1.390), (.620, .200, .160), TRIM, .040, 1), box((-x, 4.786, 1.395), (.520, .008, .100), INK, .004, 1),
              box((-1.080, 4.350, 1.180), (.180, .900, .260), TRIM, .030, 1), box((-.120, 4.380, 1.080), (.240, .620, .860), CABIN, .040, 2), box((-.680, 3.590, 1.330), (.980, .030, 1.340), CABIN, .008, 1),
              box((.330, 3.700, 1.360), (.200, .240, .360), FLAME, .020, 2), tube([(.330, 3.700, FLOOR), (.330, 3.700, 1.200)], .022, RIM, 6)]
    for d in DOORS:
        parts += d.inside()
    # The seats stand on platforms beside a lower gangway, which rise a little towards the back.
    podium = .800
    platforms = [box((-.800, -.150, (FLOOR + podium) / 2), (.760, 7.30, podium - FLOOR + .01), CABIN, .010, 1), box((.800, 1.400, (FLOOR + podium) / 2), (.760, 4.00, podium - FLOOR + .01), CABIN, .010, 1), box((.800, -2.980, (FLOOR + podium) / 2), (.760, 1.60, podium - FLOOR + .01), CABIN, .010, 1)]
    for a in ARCHES:
        a.clear(platforms)
    parts += platforms

    def base(v):
        return .800 + (1.0 - v) * .022
    for s, ys in ((-1, (1.72, .93, .14, -.65, -1.44)), (1, (1.72, .93, .14))):
        for v in ys:
            parts += bench(s * .770, v, .860, base(v))
    for s in SIDES:      # on the wheels
        for a in (AXLE, -AXLE):
            parts += bench(s * .800, a, .800, base(a) + .02, floor=1.100)
    parts += bench(-.770, -3.540, .860, base(-3.5), way=-1)
    parts += poles([(-.42, 3.30), (.42, 3.30), (-.42, 1.30), (.42, 1.30), (-.42, -.30), (.42, -.30), (-.42, -2.05), (.42, -2.40), (-.42, -3.70), (.42, -3.70)], (3.50, -3.85))
    for a in ARCHES:
        parts += a.housing()
    parts += [box((s * .62, v, 2.560), (.12, 1.10, .020), PLATE) for s in SIDES for v in (2.9, 1.3, -.3, -1.9, -3.2)]
    parts += tongue(END, -1) + curtain(END - GAP, 1, .945)


def flanks(parts, skin):
    seams_l = [(y, .310, 1.596) for y in (3.584, 2.168, .725, -.715, -2.147)]
    seams_r = [(y, .310, 1.596) for y in (2.186, .755)]
    side_things(skin, parts, SHUT - .02, END + .04, (((.10, 2.20), (3.40, 3.60)), ((-2.21, .44), (1.80, 2.22), (3.40, 3.62))),
                (((3.560, .522, .100, .060), (1.490, .522, .100, .060), (-.560, .522, .100, .060), (-3.440, .522, .100, .060)), ((3.520, .531, .100, .060), (1.500, .531, .100, .060), (-.580, .531, .100, .060), (-3.390, .531, .100, .060))), (seams_r, seams_l))
    # The driver's window slides in two halves; a joint below it.
    parts.append(tube([SIDE_L.shoot(skin, (4.330, z))[0] + Vector((.010, 0, 0)) for z in (1.510, 2.455)], .015, RIM, 6))
    parts += [groove(skin, SIDE_L, (3.640, 1.420), (5.030, 1.420)), badges.plate(badges.spot(skin, SIDE_L, (4.300, 1.040)), badges.circle(.036, 14), PLATE, 0, .0020), badges.plate(badges.spot(skin, SIDE_L, (4.300, 1.040)), badges.circle(.018, 10), TRIM, 0, .0028)]
    parts += big_ratp(badges.spot(skin, SIDE_L, (4.690, 1.312)), .520, .118, TRIM) + big_ratp(badges.spot(skin, SIDE_R, (3.165, 1.473)), .500, .128, TRIM)
    for s, ahead_, red in ((1, 3.560, 2.040), (-1, 3.480, 3.170)):
        parts += lamp(s, ahead_, 1.355, .080, .130, AMBER, .045) + lamp(s, red, 1.338, .125, .070, RED, .016) + lamp(s, -3.720, 1.360, .075, .125, AMBER, .045)
    stops = ["GARE MONTPARNASSE", "PORT-ROYAL", "GOBELINS", "GARE D'AUSTERLITZ", "GARE DE LYON", "BASTILLE"]
    size = .044

    def pair(a, b):
        return [(.28, .012, size, stops[a]), (.76, .012, size, stops[b])]
    parts += board(-1, .715, 2.100, pair(0, 1)) + board(-1, -.670, .690, pair(2, 3)) + board(-1, -2.120, -.695, pair(4, 5))
    parts += board(1, .745, 2.120, pair(5, 4)) + board(1, -.600, .715, pair(3, 2)) + board(1, -3.530, -2.130, pair(1, 0))
    parts += notice(skin, 1, -2.235) + notice(skin, 1, -.545) + notice(skin, 1, 3.500, 1.010)
    parts += [hoop(END, -1)] + hatch(2.660) + hatch(-2.060)
    parts += [box((s * .92, y, .250), (.30, .020, .26), TIRE, .004, 1) for s in SIDES for y in (-3.44, 2.16)]


# --- For traffic in the distance -------------------------------------------------------------

def light_sides(hull, level, glazing, doors, arches):
    """Windows, doors and arches as flat patches on the coarse body."""
    far, out = level == "far", []
    for g in glazing:
        a, b = g.panes[0][0], g.panes[-1][1]
        out.append(decal(hull, g.frame, box_of(a, b, LOW, HIGH), TRIM, .006))
        if far:
            out += [decal(hull, g.frame, box_of(p + .035, q - .035, LOW + .035, HIGH - .035), GLASS, .012) for p, q, _ in g.panes]
        else:
            out.append(decal(hull, g.frame, box_of(a + .04, b - .04, LOW + .035, HIGH - .035), GLASS, .012))
    for d in doors:
        out += [decal(hull, SIDE_R, box_of(d.c + a, d.c + b, 1.00, 2.245), GLASS, .008) for a, b in ((-.58, -.165), (.165, .58))]
        out += [decal(hull, SIDE_R, box_of(d.c - .095, d.c + .095, .305, 2.37), TRIM, .012)]
        if far:
            out += [decal(hull, SIDE_R, box_of(d.c + s * .672 - .018, d.c + s * .672 + .018, .305, 2.37), TRIM, .010) for s in SIDES]
    for a in arches:
        pick = a.shape[1::2] if far else a.shape[1::3]
        for f in (SIDE_R, SIDE_L):
            out.append(decal(hull, f, [(a.y + .578, .304)] + [p for p in pick if p[0] > a.y] + [(a.y - (p[0] - a.y), p[1]) for p in pick[::-1] if p[0] > a.y] + [(a.y - .578, .304)], TRIM, .007))
    return [o for o in out if o]


def coarse_cuts(hull, level, arches):
    tools = []
    for a in arches:
        line = [(a.arc[0][0], .05)] + a.arc[:: 4 if level == "far" else 8] + [(a.arc[-1][0], .05)]
        tools += [prism(line, "x", s * .70, s * 1.40, TRIM) for s in SIDES]
    cut(hull, tools)


def traffic(level):
    far = level == "far"
    hull = body(level)
    coarse_cuts(hull, level, ARCHES)
    parts = [hull] + light_sides(hull, level, RIGHT + LEFT, DOORS, ARCHES)
    parts += [decal(hull, SIDE_L, box_of(3.65, 5.01, 1.505, 2.460), GLASS, .010)]
    screen = [(-1.03, 1.43), (-.55, 1.345), (.55, 1.345), (1.03, 1.43), (1.13, 2.38), (1.03, 2.42), (-1.03, 2.42), (-1.13, 2.38)]
    parts.append(decal(hull, AHEAD, screen, GLASS, .010))
    parts += both([p for p in [decal(hull, CORNER, [(.050, .91), (.165, .91), (.225, 1.56), (.066, 2.15), (.040, 2.15)], GLASS, .008)] if p])
    # The blind, lamps, bumper, plates.
    y = BROW(2.709)
    lean = (.17, 0, 0)
    parts += [box((0, y + .006, 2.722), (1.50, .020, .240), TRIM, rot=lean), box((.569, y + .018, 2.709), (.330, .016, .185), FLAME, rot=lean), box((-.253, y + .018, 2.709), (.970, .016, .185), FLAME, rot=lean)]
    if far:
        parts += [box((.545, y + .030, 2.704), (.110, .012, .120), PLATE, rot=lean), box((-.262, y + .030, 2.720), (.80, .012, .060), PLATE, rot=lean)]
        parts += [box((.893, 5.374, 1.212), (.105, .014, .105), GREEN), box((.788, 5.378, 1.098), (.105, .014, .120), TRIM), box((.772, 5.372, .909), (.360, .008, .084), TRIM), box((0, 5.376, .906), (.140, .020, .140), TRIM, rot=(0, .78, 0)), box((-1.250, 4.69, 1.312), (.004, .44, .100), TRIM), box((1.245, 3.165, 1.473), (.004, .44, .100), TRIM)]
    right = [box((.808, 5.342, .694), (.273, .024, .163), RIM), box((.808, 5.350, .694), (.225, .022, .118), LAMP), box((1.025, 5.336, .735), (.070, .030, .070), AMBER)]
    right += [box((1.340, 5.215, 2.235), (.158, .052, .390), TRIM), box((.612, 5.446, .484), (.118, .060, .196), TRIM)]
    parts += both(right) + [bumper(level), box((0, 5.446, .489), (.460, .010, .096), TRIM), box((0, 5.200, .345), (2.10, .20, .120), TRIM)]
    for s, a, b in ((-1, -2.12, 2.10), (1, -.60, 2.12), (1, -3.53, -2.13)):
        parts.append(box((s * 1.250, (a + b) / 2, 1.528), (.020, b - a, .126), YELLOW))
    if far:
        parts += [o for y in (2.660, -2.060) for o in hatch(y)[:0]] + [box((0, y, 2.940), (.66, .72, .050), PAINT) for y in (2.660, -2.060)]
        parts += [box((-1.256, 4.330, 1.98), (.012, .030, .95), RIM)]
    return [p for p in parts if p]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    peak(parts, skin)
    face(parts, skin)
    flanks(parts, skin)
    mirrors(parts)
    interior(parts)
    return done(parts, panes, wheel())


def bright(p):
    """Small things on the large pale panels (seams, frames, lids) must not blacken them."""
    if p.z > 2.60 or p.y > 5.15 and (.80 < p.z < 1.32 or .385 < p.z < .606):
        return .82
    if abs(p.z - FLOOR) < .012:      # the corners of the floor lie under the platforms, and would blacken the gangway between them
        return .45
    return .82 if .60 < p.z and abs(p.x) > 1.205 else 0


if __name__ == "__main__":
    run(Spec("pr180", AXLE, RADIUS, .276, TRACK, .304, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False, bright=bright), build)
