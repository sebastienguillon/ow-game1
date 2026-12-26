"""One-skin car bodies: sides, pillars, roof, screens and tail are a single pressing.

A car is described the way a photo shows it: feature lines along the flank (their height and how far they stand
out, from nose to tail), a height for every point seen from above, and outlines of the openings in side, front, rear
or top view. The openings, seams, seals and lamps are projected onto that skin, so they always lie flush with it, and
the light versions for traffic come from the same lines. All coordinates in metres, +Y is the front.
"""
from carkit import *
from classic_wheels import spin, vents, polar

SIDES = (-1, 1)
SIDE_L = SIDE_R.mirrored()


def at(curve, y):
    return curve(y) if callable(curve) else curve


class Line:
    """A feature line along the flank: height and half width (numbers or curves over y), and the rows of faces
    between it and the next line. Across a `crease` the surface changes direction sharply. The light versions leave out
    what is `fine`."""

    def __init__(self, z, x, n=2, crease=False, fine=False):
        self.z, self.x, self.n, self.crease, self.fine = z, x, n, crease, fine


def between(verts, low, high):
    """Triangles between two rows of vertices (their numbers), both from left to right."""
    a, b, faces = 0, 0, []
    while a < len(low) - 1 or b < len(high) - 1:
        if b == len(high) - 1 or (a < len(low) - 1 and verts[low[a + 1]][0] < verts[high[b + 1]][0]):
            faces.append((low[a], low[a + 1], high[b]))
            a += 1
        else:
            faces.append((low[a], high[b + 1], high[b]))
            b += 1
    return faces


class Coach:
    def __init__(self, stations, lines, top, corner, across, warp=None, nose_r=.04, tail_r=.03, floor=None, bevel=None):
        """top(x, y): height of the skin seen from above. corner(y): radius between flank and top, or (width, height) of a wide bevel.
        across: where the columns of the top lie, from the corner (0) to the middle (1), or a function of y that says so (always as many).
        warp(x, y, z): shapes both ends (rake and bow). nose_r, tail_r: rounding of the end panels.
        bevel(y): 0 for a round corner, 1 for a flat chamfer."""
        self.lines, self.top, self.corner, self.across = lines, top, corner, across
        self.warp = warp or (lambda x, y, z: (x, y, z))
        self.front, self.rear = max(stations), min(stations)
        self.stations, self.nose_r, self.tail_r = sorted(stations), nose_r, tail_r
        self.floor, self.bevel = floor, bevel
        self.few = {"far": [0, .22, .6, 1], "tiny": [0, .45, 1]}   # columns of the light versions
        # Columns of the end panels from the middle to the side, or (rear, front). The light versions have none, unless the ends are strongly bowed.
        # A list says where they lie (1 = the side): close together where the panel turns around the corner.
        self.cols = {None: 7, "far": 0, "tiny": 0}
        self.valley = False   # True where the top dips between nose and wings at the very front

    def flank(self, y):
        """Half width of the body over the height, at y."""
        groups, now = [], []
        for ln in self.lines:
            p = (at(ln.z, y), at(ln.x, y))
            now.append(p)
            if ln.crease:
                groups.append(now)
                now = [p]
        if len(now) > 1:
            groups.append(now)
        curves = [(g[0][0], g[-1][0], Curve(*g) if len(g) > 2 else None, g) for g in groups]

        def x(z):
            for lo, hi, c, g in curves:
                if z <= hi or g is curves[-1][3]:
                    if c:
                        return c(z)
                    t = min(max((z - g[0][0]) / (g[1][0] - g[0][0]), 0), 1)
                    return g[0][1] + t * (g[1][1] - g[0][1])
        return x

    def columns(self, y, level=None):
        if level:
            return self.few[level]
        return self.across(y) if callable(self.across) else self.across

    def edge(self, y, x):
        """Height at which the flank meets the top."""
        lo, hi = at(self.lines[0].z, y) + .02, max(1.9, self.top(0, y) + .1)
        for _ in range(26):
            mid = (lo + hi) / 2
            if self.top(x(mid), y) > mid:
                lo = mid
            else:
                hi = mid
        return lo

    def half(self, y, inset=0.0, level=None):
        """Half cross-section as (x, z), from the middle of the floor around to the middle of the top."""
        x = self.flank(y)
        ze = self.edge(y, x)
        z0 = at(self.lines[0].z, y)
        r = self.corner(y)
        r, rise = r if isinstance(r, tuple) else (min(r, (ze - z0) * .4),) * 2
        stop = ze - min(rise, (ze - z0) * .4)
        zs = []
        lines = [ln for ln in self.lines if not (level and ln.fine)]
        for a, b in zip(lines, lines[1:]):
            n = a.n if not level else (max(1, a.n // 3) if level == "far" else 1)
            za, zb = at(a.z, y), at(b.z, y)
            zs += [min(za + (zb - za) * k / n, stop) for k in range(n)]
        zs.append(min(at(self.lines[-1].z, y), stop))
        if at(self.lines[-1].z, y) < stop:
            zs[-1] = stop
        if level == "tiny":
            zs = [zs[0]] + [z for i, z in enumerate(zs[1:-1]) if i % 2] + [zs[-1]]
        side = [Vector((x(z), z)) for z in zs]
        xt = x(ze) - r
        columns = self.columns(y, level)
        lid = [Vector((xt * (1 - t), self.top(xt * (1 - t), y))) for t in columns]
        tip = Vector((x(ze), ze))
        if self.bevel:
            tip = tip.lerp((side[-1] + lid[0]) / 2, self.bevel(y))
        arc = [(1 - t) ** 2 * side[-1] + 2 * t * (1 - t) * tip + t * t * lid[0]
               for t in ((.2, .4, .6, .8) if not level else (.5,))]
        low = self.floor(y) if self.floor else z0
        pts = [Vector((0, low))] + side + arc + lid
        if inset:
            mid = (z0 + ze) / 2
            pts = [Vector((max(p.x - inset, 0), p.y - inset * max(-1, min(1, (p.y - mid) / max((ze - z0) * .32, .01))))) for p in pts]
        return pts

    def ends(self, level=None):
        """Stations with the rounding of both end panels: (y, inset)."""
        steps = 5 if not level else 2 if level == "far" else 1
        inner = [y for y in self.stations if self.rear + self.tail_r * .98 < y < self.front - self.nose_r * .98]
        tail, nose = self.rear + self.tail_r, self.front - self.nose_r
        out = [(self.rear + self.tail_r * (1 - math.cos(b)), self.tail_r * (1 - math.sin(b)))
               for b in np.linspace(0, math.pi / 2, steps + 1)]
        if not level:
            out += [(y, 0) for y in inner if tail + .004 < y < nose - .004]
        else:
            out += [(y, 0) for y in inner]
        out += [(self.front - self.nose_r * (1 - math.sin(b)), self.nose_r * (1 - math.cos(b)))
                for b in np.linspace(0, math.pi / 2, steps + 1)]
        return out

    def hull(self, level=None, stations=None):
        """The closed body before anything is cut out of it."""
        keep = self.stations
        if stations:
            self.stations = sorted(stations)
        verts, faces = [], []
        rings = self.ends(level)
        self.stations = keep
        for j, (y, inset) in enumerate(rings):
            half = self.half(y, inset, level)
            loop = half + [Vector((-p.x, p.y)) for p in half[-2:0:-1]]
            n = len(loop)
            verts += [self.warp(p.x, y, p.y) for p in loop]
            if j:
                for i in range(n):
                    a, b = j * n + i, j * n + (i + 1) % n
                    faces.append((a - n, b - n, b, a))
        m = len(half)
        for j in (0, len(rings) - 1):
            y, inset = rings[j]
            half = self.half(y, inset, level)
            cols = self.cols[level]
            cols = cols[j > 0] if isinstance(cols, tuple) else cols
            places = cols if isinstance(cols, list) else None
            cols = len(places) if places else cols
            # Where the top has a valley, rows straight across would fold over: `low` is the last row below it.
            low = m - 1 - len(self.columns(0, level)) - (1 if level else 4)
            low = low if self.valley and any(b.y < a.y for a, b in zip(half[low:], half[low + 1:])) else m - 1
            rim = [j * n + (n - i) % n for i in range(low + 1, m)] + [j * n + i for i in range(m - 2, low, -1)]
            if not cols:
                if low < m - 1:
                    faces += between(verts, [j * n + n - low, j * n + low], rim)
                for i in range(1, low + 1):
                    k = i - 1
                    faces.append(list(dict.fromkeys([j * n + p for p in (k, i, (n - i) % n, (n - k) % n)])))
                continue
            # The end panels get a grid of their own, so that they can be bowed.
            ids = [j * n + i for i in range(1, low + 1)]
            grid = [[None] * (2 * cols + 1) for _ in ids]
            for r, i in enumerate(range(1, low + 1)):
                p = half[i]
                for c in range(-cols, cols + 1):
                    if c in (cols, -cols):
                        grid[r][c + cols] = j * n + (i if c > 0 else (n - i) % n)
                    elif i == m - 1 or p.x < 1e-6:
                        grid[r][c + cols] = j * n + i
                    else:
                        grid[r][c + cols] = len(verts)
                        verts.append(self.warp(math.copysign(places[abs(c) - 1], c) * p.x if places and c else p.x * c / cols, y, p.y))
            for r in range(len(ids) - 1):
                for c in range(2 * cols):
                    q = list(dict.fromkeys([grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]]))
                    if len(q) > 2:
                        faces.append(q)
            if low < m - 1:
                faces += between(verts, grid[-1], rim)
            base = [grid[0][c] for c in range(2 * cols + 1)]
            faces += [[j * n, base[c], base[c + 1]] for c in range(2 * cols)]
        o = make("shell", verts, faces, PAINT)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-4)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data)
        bm.free()
        return o

    def room(self, y0, y1, floor, wall=.035, lid=.03, shelf=None, close=False):
        """The space inside, to be cut out of the hull: it follows the skin at the distance `wall`.
        shelf: (y, height) behind which the floor steps up over the rear wheels. close: follow a sharp step in the flank
        too, such as the shoulder below the windows, where straight pieces between few heights would break through the skin."""
        verts, faces = [], []
        ys = [y0] + [y for y in self.stations[::2] if y0 + .02 < y < y1 - .02] + [y1]
        if shelf:
            ys = sorted([y for y in ys if abs(y - shelf[0]) > .03] + [shelf[0] - .004, shelf[0] + .004])
        base = floor
        for j, y in enumerate(ys):
            floor = shelf[1] if shelf and y < shelf[0] else base
            x = self.flank(y)
            top = self.edge(y, x) - lid
            zs = [floor + (top - floor) * t for t in ((0, .2, .4, .55, .7, .82, .92, 1) if not close else (0, .2, .35, .45, .50, .54, .58, .62, .66, .7, .82, .92, 1))]
            width = (lambda z: min(x(z + d) for d in (-.025, 0, .025))) if close else x
            half = [(width(max(z, floor + .1)) - wall - (.03 if i == len(zs) - 1 else 0), z) for i, z in enumerate(zs)]
            xt = half[-1][0]
            half += [(xt * t, max(self.top(xt * t, y) - lid, top)) for t in (.7, .35, 0)]
            loop = half + [(-a, b) for a, b in half[-2::-1]]
            n = len(loop)
            verts += [self.warp(a, y, b) for a, b in loop]
            if j:
                faces += [((j - 1) * n + i, (j - 1) * n + (i + 1) % n, j * n + (i + 1) % n, j * n + i) for i in range(n)]
        faces += [list(range(n)), list(range((len(ys) - 1) * n, len(ys) * n))]
        return solid(make("cut", verts, faces, CABIN))


def behind(hull, y):
    """The skin without what lies ahead of y (a number, or a curve over x): rays from the front reach the foot of the screen behind a raised bonnet."""
    o = hull.copy()
    o.data = hull.data.copy()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if min(v.co.y - at(y, v.co.x) for v in f.verts) > 0], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    skin = Skin(o)
    bpy.data.objects.remove(o)
    return skin


def carve(hull, tools, sill=None):
    """Cuts the openings and takes the reflections from the uncut pressing, with crisp flat panels. The underside is black,
    and so is everything below the height `sill`."""
    blacken(hull, lambda c, n, z: (n.z < -.6 and c.z < .45) or (sill and z < sill + .002))
    original = hull.copy()
    original.data = hull.data.copy()
    cut(hull, tools)
    keep_reflections(hull, original, crisp=True)
    bpy.data.objects.remove(original)


def both(objs):
    objs = [o for o in objs if o]
    return objs + mirrored(objs)


def hole(outline, side=0, depth=.45):
    """Cuts an opening straight through the flank. side: 0 = both."""
    return [prism(outline, "x", s * depth, s * 1.2, TRIM) for s in (SIDES if side == 0 else (side,))]


def tub(path, inner):
    """A wheel well below the arch `path` (from its front foot to its rear foot)."""
    line = [(path[0][0], .05)] + list(path) + [(path[-1][0], .05)]
    return [prism(line, "x", s * inner, s * 1.2, TRIM) for s in SIDES]


def glaze(skin, frame, outline, seal=.014, bright=None, step=.13, sunk=.008, grow=.006, crown=.003, rubber=TRIM):
    """Glass just below the skin and a flat rubber seal around it. bright: width of a metal trim on the rubber.
    rubber: a rear window that faces the sky mirrors it in the satin TRIM and looks grey; TIRE stays black."""
    ring = [Vector(p[:2]) for p in outline]
    mid = sum(ring, Vector((0, 0))) / len(ring)
    wide = [p + (p - mid).normalized() * grow for p in ring]
    glass = patch("pane", skin, frame, wide, GLASS, -sunk, step)
    parts = [ribbon(skin, frame, outline, seal, rubber, .0015, True, .035, crown)] if seal else []
    if bright:
        parts.append(ribbon(skin, frame, outline, bright, CHROME, .004, True, .035, .003))
    return glass, parts


def lip(skin, path, frame=SIDE_R, rise=.006, width=.03, inner=.02, material=PAINT):
    """The folded edge of a wheel arch: it turns into the well and runs out softly into the flank."""
    rows = []
    pts = resample(path, .03, False)
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        row = []
        for u, h in ((-.0015, -inner), (-.0015, rise * .7), (.002, rise), (width * .3, rise), (width * .6, rise * .5), (width, -.0008)):
            hit = frame.shoot(skin, p + out * u)
            if hit:
                row.append(hit[0] - frame.d * h)
        if len(row) == 6:
            rows.append(row)
    return sheet(rows, material, frame.d)


def seam(skin, frame, line, width=.0045, material=TRIM, n=5):
    return ribbon(skin, frame, smooth_line(line, n) if n else line, width, material, .0012, step=.02)


def strip(skin, frame, line, height, thick, material, step=.04):
    """A moulding with a rounded face along a line on the skin."""
    h = height / 2
    return sweep(skin, frame, line, [(-h, -.002), (-h, thick * .7), (-h * .7, thick), (h * .7, thick), (h, thick * .7), (h, -.002)],
                 material, False, step)


def quad_lens(point, corners, material, bulge=.008, flutes=0, rows=6, edge=6):
    """A lens over four corners (u, v) given clockwise from the lower left. point(u, v, d) puts them on the car, d ahead
    of the skin. Vertical flutes break up the mirror image as pressed glass does."""
    a, b, c, d = [Vector(p) for p in corners]
    cols = max(8, flutes * 2)
    grid = []
    for i in range(cols + 1):
        t = i / cols
        low, high = a.lerp(b, t), d.lerp(c, t)
        row = []
        for k in range(rows + 1):
            s = k / rows
            p = low.lerp(high, s)
            dome = (1 - abs(2 * t - 1) ** edge) * (1 - abs(2 * s - 1) ** edge)
            row.append(point(p.x, p.y, bulge * dome + (.0011 * (i % 2) if flutes and 0 < k < rows else 0)))
        grid.append(row)
    p0, p1, p2 = Vector(grid[0][0]), Vector(grid[-1][0]), Vector(grid[0][-1])
    ahead = Vector(point(*corners[0], .05)) - Vector(point(*corners[0], 0))
    o = sheet(grid, material, -ahead)
    finish(o, 6 if flutes else 50)
    return o


def area(point, corners, material, d=.003, cols=24, rows=2):
    """A sheet over four corners (u, v), `d` above the skin, fine enough to follow its curve."""
    a, b, c, e = [Vector(p) for p in corners]
    grid = [[point(*a.lerp(b, i / cols).lerp(e.lerp(c, i / cols), k / rows), d) for k in range(rows + 1)] for i in range(cols + 1)]
    return sheet(grid, material, Vector(point(*corners[0], 0)) - Vector(point(*corners[0], .05)))


def on(skin, frame):
    """point(u, v, d) for things that lie on the skin, d metres above it along the line of sight."""
    def point(u, v, d):
        h = frame.shoot(skin, (u, v))
        return (h[0] if h else frame.o + frame.u * u + frame.v * v) - frame.d * d
    return point


INNER = .10   # how far apart the two paths of a bumper lie


def wrap(path, profile, material, caps=True, bands=None, inner=None):
    """A bumper: `profile(p, i, n)` or a fixed list of (height, how far inside the path) swept along a plan path.
    bands: other materials for single strips of it, by the number of the profile point they start at.
    inner: a second path with as many points, INNER further inside. Without it a deep profile folds over itself in a tight corner."""
    n, rows = len(path), []
    for i, p in enumerate(path):
        p = Vector(p)
        t = Vector(path[min(i + 1, n - 1)]) - Vector(path[max(i - 1, 0)])
        q = Vector((-t.y, t.x)).normalized()
        if q.dot(-p) < 0:
            q = -q
        if inner:
            q = (Vector(inner[i]) - p) / INNER
        prof = profile(p, i, n) if callable(profile) else profile
        rows.append([Vector((p.x + q.x * d, p.y + q.y * d, z)) for z, d in prof])
    m = len(rows[0])
    vs = [v for r in rows for v in r]
    fs = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)]
    o = make("wrap", vs, fs + ([list(range(m)), list(range((n - 1) * m, n * m))] if caps else []), material)
    for k, other in (bands or {}).items():
        o.data.materials.append(mat(other))
        for i in range(n - 1):
            o.data.polygons[i * m + k].material_index = len(o.data.materials) - 1
    return solid(o)


def plan(half, n=4):
    """A path seen from above, from the right-hand end around to the left, softened."""
    line = mirror_x(half)
    return [Vector(p) for p in (smooth_line(line, n) if n else line)]


def done(parts, panes, wheel):
    for o in parts + panes:
        if not o.data.polygons[0].use_smooth:
            finish(o, 35)
    return join("body", parts), join("glass", panes), wheel


def decal(o, frame, outline, material, offset=.006):
    """Colours an area of a coarse shell: the outline is cut into pieces along the shell's own facets, so that the paint
    cannot break through it anywhere."""
    me, skin = o.data, Skin(o)
    me.calc_loop_triangles()
    ring = [Vector(p[:2]) for p in outline]
    vs, fs = [], []
    for t in me.loop_triangles:
        nor = Vector(t.normal)
        if nor.dot(frame.d) > -.08:
            continue
        co = [me.vertices[i].co for i in t.vertices]
        uv = [Vector(((c - frame.o).dot(frame.u), (c - frame.o).dot(frame.v))) for c in co]
        if (uv[1] - uv[0]).cross(uv[2] - uv[0]) < 0:
            uv.reverse()
        piece = ring
        for i in range(3):
            a, e = uv[i], uv[(i + 1) % 3] - uv[i]
            out = []
            for p, q in zip(piece, piece[1:] + piece[:1]):
                k, m = e.cross(p - a), e.cross(q - a)
                if k >= 0:
                    out.append(p)
                if (k > 0) != (m > 0) and abs(k - m) > 1e-12:
                    out.append(p.lerp(q, k / (k - m)))
            piece = out
            if len(piece) < 3:
                break
        if len(piece) < 3 or abs(sum(p.cross(q) for p, q in zip(piece, piece[1:] + piece[:1]))) < 2e-5:
            continue

        def lift(p):
            q = frame.o + frame.u * p.x + frame.v * p.y
            return q + frame.d * ((co[0] - q).dot(nor) / frame.d.dot(nor))
        mid = sum(piece, Vector((0, 0))) / len(piece)
        hit = frame.shoot(skin, mid)
        if hit and abs((hit[0] - lift(mid)).dot(frame.d)) < .02:
            fs.append(list(range(len(vs), len(vs) + len(piece))))
            vs += [lift(p) - frame.d * offset for p in piece]
    if not fs:
        return None
    new = make("decal", vs, fs, material)
    bm = bmesh.new()
    bm.from_mesh(new.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=5e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-3)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.8), verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.dot(frame.d) > 0:
            f.normal_flip()
    bm.to_mesh(new.data)
    bm.free()
    return new


def blacken(o, test, material=TRIM):
    """Gives the faces for which test(middle, normal, highest z) holds another material: sills, undersides."""
    o.data.materials.append(mat(material))
    for p in o.data.polygons:
        if test(p.center, p.normal, max(o.data.vertices[i].co.z for i in p.vertices)):
            p.material_index = len(o.data.materials) - 1


def light(coach, level, stations, arches, panes, screens, inner=.46, sill=None):
    """The shell for traffic in the distance, from the same lines: (parts, the shell). Its windows lie on the paint."""
    hull = coach.hull(level, stations)
    blacken(hull, lambda c, n, z: (n.z < -.6 and c.z < .45) or (sill and z < sill + .002))
    step = 3 if level == "far" else 6
    tools = []
    for a in arches:
        a = [Vector(p) for p in a]
        tools += tub(a[::step] + ([a[-1]] if (len(a) - 1) % step else []), inner)
    cut(hull, tools)
    k = 2 if level == "far" else 1
    parts = [hull] + both([decal(hull, SIDE_R, rounded(p, .02, k), GLASS) for p in panes])
    parts += [decal(hull, f, rounded(p, .05, k), GLASS) for f, p in screens]
    return parts, hull


def square_lamp(point, corners, radius=.010, edge=.005, lift=.010, bulge=.005, flutes=16, rim=RIM, low=1):
    """A lamp with straight edges: fluted glass in a thin raised rim with rounded corners. Every point of both is laid on the skin, so the
    outline stays true on a raked or swept nose, where a straight box cuts through the glass and leaves a wedge of it.
    corners: clockwise from the lower left. low: the first of the eight rows of glass that has flutes."""
    c = [Vector(p) for p in corners]
    small = [p + ((c[i - 1] - p).normalized() + (c[(i + 1) % 4] - p).normalized()) * edge for i, p in enumerate(c)]
    outer, inner = [], []
    big, less = rounded(c, radius, 4), rounded(small, radius * .7, 4)
    for i, (a, b) in enumerate(zip(big, less)):
        a0, b0 = big[i - 1], less[i - 1]
        n = max(1, math.ceil((a - a0).length / .025))
        outer += [a0.lerp(a, k / n) for k in range(1, n + 1)]
        inner += [b0.lerp(b, k / n) for k in range(1, n + 1)]
    look = Vector(point(*c[0], 0)) - Vector(point(*c[0], .05))
    frame = sheet([[point(*a, -.002), point(*a, lift - .001), point(*a.lerp(b, .3), lift), point(*b, lift), point(*b, lift - .006)] for a, b in zip(outer + outer[:1], inner + inner[:1])], rim, look)
    finish(frame, 40)
    lens = quad_lens(lambda u, v, d: point(u, v, d + lift - .005), small, LAMP, bulge, flutes, 8)
    frost(lens, 8, low)
    return [frame, lens]


def frost(lens, rows, low=1):
    """Pressed glass scatters the light: every second prism of a fluted lens is milky instead of a mirror. low: the first row that is."""
    lens.data.materials.append(mat(PLATE))
    for p in lens.data.polygons:
        i, k = divmod(p.index, rows)
        if i % 2 and low <= k < rows - 1:
            p.material_index = 1


def wiper(skin, blades, frame=FROM_FRONT, size=.0050):
    """Arms and blades lying on a screen: (foot x, z, tip x, z) each."""
    p = on(skin, frame)
    out = []
    for x0, z0, x1, z1 in blades:
        mid = ((x0 * .35 + x1 * .65), (z0 * .35 + z1 * .65))
        reach = (x1 - x0) * .55
        out += [tube([p(x0, z0 - .012, .004), p(x0, z0, .016), p(mid[0], mid[1] + .012, .020)], size, TRIM, 5),
                tube([p(mid[0] + reach * t, mid[1] + (z1 - z0) * .30 * t + .010, .013) for t in np.linspace(-1, 1, 7)], size, TRIM, 5)]
    return out


def box_of(x0, x1, z0, z1, k=1):
    """Corners for quad_lens, clockwise from the lower left, on the right (k = 1) or the left side."""
    return [(k * x0, z0), (k * x1, z0), (k * x1, z1), (k * x0, z1)]
