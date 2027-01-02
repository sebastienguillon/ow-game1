"""One-skin car bodies: sides, pillars, roof, screens and tail are a single pressing.

A car is described the way a photo shows it: feature lines along the flank (their height and how far they stand
out, from nose to tail), a height for every point seen from above, and outlines of the openings in side, front, rear
or top view. The openings, seams, seals and lamps are projected onto that skin, so they always lie flush with it, and
the light versions for traffic come from the same lines. All coordinates in metres, +Y is the front.
"""
import copy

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


class Windscreen:
    """A windscreen as three measured lines across the car: the outer edge of its seal above (`head`) and below (`foot`), and the rear edge of the
    bonnet (`joint`). A `Coach` bends its stations along them, so that every surface runs straight from line to line, whatever its other curves say:
    the lower edge can't come out rounder than measured, the bonnet follows the glass, and the pillar is an even strip between two straight lines."""

    def __init__(self, head, foot, joint, pillar=None, seal=.024, round=(.035, .035), tight=.014, level=None, back=.35, ahead=.22, curl=0.0, reach=1.12):
        """head, foot, joint: (x, y, z, bow, rise): the end of the line, and how far its middle lies ahead of and above it. joint: without its heights
        (x, y, bow) it lies on the bonnet as it is. pillar: outer edge of the painted pillar in front view, ((x, z) at the foot, (x, z) at the head).
        round: radii of the lower and the upper corners. tight: of the pillar's edge. level: heights between which the flank begins to follow the lines.
        back, ahead: how far they reach into the roof and the bonnet. curl: 0 for even bows, 1 if they are nearly straight in the middle.
        reach: how far beyond their ends the lines go on to bend, as a share of x: hardly at all (1.04) if the screen wraps around the corner."""
        self.lines = head, foot, joint if len(joint) == 5 else (joint[0], joint[1], None, joint[2], 0)
        self.head, self.foot, self.sill = (ln[1] + ln[3] for ln in self.lines)
        self.pillar, self.seal, self.round, self.tight, self.back, self.ahead, self.curl, self.reach = pillar, seal, round, tight, back, ahead, curl, reach
        self.level = level or (foot[2] - .15, foot[2] - .03)
        self.old = None

    def bend(self, k, x):
        """How much of its bow the line k has used up at x."""
        a = min(abs(x) / self.lines[k][0], self.reach) ** 2
        return a + (a * a - a) * self.curl

    def lag(self, k, x):
        return self.lines[k][3] * self.bend(k, x)

    def y(self, k, x):
        """Where the line k lies at x."""
        return self.lines[k][1] + self.lines[k][3] - self.lag(k, x)

    def z(self, k, x):
        ln = self.lines[k]
        return self.old(x, self.y(k, x)) if ln[2] is None else ln[2] + ln[4] * (1 - min(abs(x) / ln[0], self.reach) ** 2)

    def swept(self, x, y):
        """How far the skin lies behind its station."""
        head, foot, sill = (self.lag(k, x) for k in range(3))
        if y < self.head:
            return head * smooth(self.head - self.back, self.head, y)
        if y < self.foot:
            return head + (foot - head) * (y - self.head) / (self.foot - self.head)
        if y < self.sill:
            return foot + (sill - foot) * (y - self.foot) / (self.sill - self.foot)
        return sill * (1 - smooth(self.sill, self.sill + self.ahead, y))

    def top(self, x, y):
        if self.head <= y < self.sill:
            k, a, b = (0, self.head, self.foot) if y < self.foot else (1, self.foot, self.sill)
            low, high = self.z(k, x), self.z(k + 1, x)
            return low + (high - low) * (y - a) / (b - a)
        z = self.old(x, y - self.swept(x, y))
        if y < self.head:
            return z + (self.z(0, x) - self.old(x, self.y(0, x))) * smooth(self.head - self.back, self.head, y)
        return z + (self.z(2, x) - self.old(x, self.y(2, x))) * (1 - smooth(self.sill, self.sill + self.ahead, y))

    def warp(self, x, y, z):
        return x, y - self.swept(x, y) * smooth(*self.level, z), z

    def corner(self, r, y):
        """The skin turns sharply beside the screen."""
        w, h = r if isinstance(r, tuple) else (r, r)
        t = smooth(self.head - .16, self.head - .02, y) * (1 - smooth(self.sill, self.sill + .16, y))
        return w + (self.tight - w) * t, h + (self.tight - h) * t

    def flank(self, x, y):
        """The outer edge of the pillar is straight too."""
        t = smooth(self.head - .30, self.head - .04, y) * (1 - smooth(self.foot, self.sill + .10, y))
        if not self.pillar or not t:
            return x
        (x0, z0), (x1, z1) = self.pillar
        return lambda z: x(z) + (x0 + (x1 - x0) * (z - z0) / (z1 - z0) - x(z)) * t * smooth(z0 - .06, z0 + .02, z)

    def stations(self, ys, level=None):
        own = [self.head, *([] if level else np.linspace(self.head, self.foot, 14)[1:-1]), self.foot, *([] if level or self.sill - self.foot < .03 else [(self.foot + self.sill) / 2]), self.sill]
        gap = .06 if level else .012
        return sorted([y for y in ys if not own[0] - gap < y < own[-1] + gap] + own)

    def outline(self, inset=None):
        """The middle of the seal in front view, for the opening and the glass."""
        e = self.seal / 2 if inset is None else inset
        (xu, yu, zu, _, ru), (xl, yl, zl, _, rl) = self.lines[:2]
        rise = e * (zu - zl) / math.hypot(zu - zl, yl - yu)
        slope = (xl - xu) / (zu - zl)
        up = [(t * (xu - e + slope * rise), zu + ru * (1 - t * t) - rise) for t in (0, .3, .6, .85, 1)]
        low = [(t * (xl - e - slope * rise), zl + rl * (1 - t * t) + rise) for t in (1, .85, .6, .3, 0)]
        return mirror_x([(*up[0], .5), *[(*p, .3) for p in up[1:-1]], (*up[-1], self.round[1]), (*low[0], self.round[0]), *[(*p, .3) for p in low[1:-1]], (*low[-1], .5)])

    def between(self, t, x):
        """A point seen from above: t = 0 on the lower edge of the screen, 1 on the edge of the bonnet."""
        return x, self.y(1, x) + (self.y(2, x) - self.y(1, x)) * t

    def across(self, t, x0, x1=None, n=24):
        """A line across the car between screen and bonnet, seen from above, from x0 to x1."""
        return [self.between(t, x) for x in np.linspace(x0, -x0 if x1 is None else x1, n + 1)]

    def scuttle(self, reach):
        """Test for the faces between screen and bonnet, `reach` metres to either side, for `dark` in `Family.shell`: under a black strip
        the paint would break through in the simplified version."""
        return lambda c, n, z: n.z > .3 and abs(c.x) < reach and self.y(1, c.x) - .02 < c.y < self.y(2, c.x)

    def band(self, t0, t1, x0, x1=None, n=24):
        """A strip between two such lines, for a grille or a panel."""
        return [Vector(p) for p in self.across(t0, x0, x1, n) + self.across(t1, x0, x1, n)[::-1]]


class Coach:
    def __init__(self, stations, lines, top, corner, across, warp=None, nose_r=.04, tail_r=.03, floor=None, bevel=None, screen=None):
        """top(x, y): height of the skin seen from above. corner(y): radius between flank and top, or (width, height) of a wide bevel.
        across: where the columns of the top lie, from the corner (0) to the middle (1), or a function of y that says so (always as many).
        warp(x, y, z): shapes both ends (rake and bow). nose_r, tail_r: rounding of the end panels.
        bevel(y): 0 for a round corner, 1 for a flat chamfer. screen: a `Windscreen`, which shapes the skin from the roof to the bonnet."""
        self.lines, self.top, self.corner, self.across, self.screen = lines, top, corner, across, screen
        self.warp = warp or (lambda x, y, z: (x, y, z))
        if screen:
            screen.old = top
            self.top, self.corner = screen.top, lambda y: screen.corner(corner(y), y)
            self.warp = lambda x, y, z: warp(*screen.warp(x, y, z)) if warp else screen.warp(x, y, z)
            stations = screen.stations(stations)
        self.front, self.rear = max(stations), min(stations)
        self.stations, self.nose_r, self.tail_r = sorted(stations), nose_r, tail_r
        self.floor, self.bevel = floor, bevel
        self.few = {"far": [0, .22, .6, 1], "tiny": [0, .45, 1]}   # columns of the light versions
        # Columns of the end panels from the middle to the side, or (rear, front). The light versions have none, unless the ends are strongly bowed.
        # A list says where they lie (1 = the side): close together where the panel turns around the corner.
        self.cols = {None: 7, "far": 0, "tiny": 0}
        # True where the top dips between nose and wings at the very front, "deep" if it dips below the edge of the wings.
        # "flat" where it is almost level there: rows of the end panel through its columns would be slivers that glitter.
        # "level" is both of the last two: for a long flat edge that hardly dips at all.
        self.valley = False
        self.drape = 0        # With a `valley`: so many rows of the end panel run along the edge of the top, instead of one row of long triangles up to it. For a nose that dips far between its lamps (the Ami 8)
        self.hollow = False   # True where the top sinks between its edges, as a rear window that curves inwards does: the room then stays below it. "ribs": its edges stand up like rails (Renault 16)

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
        return self.screen.flank(x, y) if self.screen else x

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

    def post(self, gap=.012, low=0.0, high=1.0, n=9):
        """The painted pillar beside the screen in side view, `gap` below its outer edge, from its foot (0) up to the roof (1): for drip rails."""
        out = []
        for t in np.linspace(low, high, n):
            y = self.screen.foot + (self.screen.head - self.screen.foot) * float(t)
            x = self.flank(y)
            z = self.edge(y, x)
            out.append((y - self.screen.swept(x(z), y), z - gap))
        return out

    def rim(self, y):
        """Height of the edge between flank and top above a point of the side view: beside the screen the stations are bent."""
        s = y
        for _ in range(8 if self.screen else 0):
            x = self.flank(s)
            s = y + self.screen.swept(x(self.edge(s, x)), s)
        return self.edge(s, self.flank(s))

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
            self.stations = self.screen.stations(stations, level) if self.screen else sorted(stations)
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
            low = low if (self.valley in ("flat", "level") and not level) or (self.valley and any(b.y < a.y for a, b in zip(half[low:], half[low + 1:]))) else m - 1
            while self.valley in ("deep", "level") and 1 < low < m - 1 and half[low].y > min(p.y for p in half[low + 1:]) - .003:
                low -= 1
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
                last = grid[-1]
                for k in range(1, self.drape + 1 if not level else 1):
                    row, t = [rim[0]], k / (self.drape + 1)
                    for i in rim[1:-1]:
                        i -= j * n
                        p = Vector((half[i].x, half[i].y)) if i < m else Vector((-half[n - i].x, half[n - i].y))
                        row.append(len(verts))
                        verts.append(self.warp(p.x * (t + (1 - t) * min(1, half[low].x / half[low + 1].x)), y, half[low].y + (p.y - half[low].y) * t))
                    row.append(rim[-1])
                    faces += between(verts, last, row) if k == 1 else [f for a, b, c, d in zip(last, last[1:], row[1:], row) if len(f := list(dict.fromkeys([a, b, c, d]))) > 2]
                    last = row
                faces += between(verts, last, rim) if last is grid[-1] else [f for a, b, c, d in zip(last, last[1:], rim[1:], rim) if len(f := list(dict.fromkeys([a, b, c, d]))) > 2]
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

    def room(self, y0, y1, floor, wall=.035, lid=.03, shelf=None, close=False, bowed=False):
        """The space inside, to be cut out of the hull: it follows the skin at the distance `wall`.
        shelf: (y, height) behind which the floor steps up over the rear wheels. close: follow a sharp step in the flank
        too, such as the shoulder below the windows, where straight pieces between few heights would break through the skin.
        y1 must reach to within .20 of the foot of the windscreen (the depth of its opening in `Family.shell`), or solid body stands behind the lower half of the glass.
        bowed: the front wall follows the bow of the screen or the nose. As a single face across the car it cuts that corner and leaves a lump in the middle."""
        verts, faces = [], []
        ys = [y0] + [y for y in self.stations[::2] if y0 + .02 < y < y1 - .02] + [y1]
        if shelf:
            ys = sorted([y for y in ys if abs(y - shelf[0]) > .03] + [shelf[0] - .004, shelf[0] + .004])
        base = floor
        for j, y in enumerate(ys):
            floor = shelf[1] if shelf and y < shelf[0] else base
            x = self.flank(y)
            top = self.edge(y, x) - lid
            if self.hollow == "ribs":
                top = min(top, *(self.top(x(top) - wall - d, y) - lid for d in (.03, .05, .08, .12, .20)))
            zs = [floor + (top - floor) * t for t in ((0, .2, .4, .55, .7, .82, .92, 1) if not close else (0, .2, .35, .45, .50, .54, .58, .62, .66, .7, .82, .92, 1))]
            width = (lambda z: min(x(z + d) for d in (-.025, 0, .025))) if close else x
            half = [(width(max(z, floor + .1)) - wall - (.03 if i == len(zs) - 1 else 0), z) for i, z in enumerate(zs)]
            xt = half[-1][0]
            half += [(xt * t, self.top(xt * t, y) - lid if self.hollow else max(self.top(xt * t, y) - lid, top)) for t in (.7, .35, 0)]
            loop = half + [(-a, b) for a, b in half[-2::-1]]
            n = len(loop)
            verts += [self.warp(a, y, b) for a, b in loop]
            if j:
                faces += [((j - 1) * n + i, (j - 1) * n + (i + 1) % n, j * n + (i + 1) % n, j * n + i) for i in range(n)]
        faces.append(list(range(n)))
        last = (len(ys) - 1) * n
        if bowed:
            # Rows from side to side at every height, with columns where those of the lid lie. The uppermost row is the edge of the lid itself.
            m, rows = len(half), []
            for i, (a, z) in enumerate(half[:-3]):
                inner = [last + k for k in range(m - 3, m + 2)] if i == m - 4 else list(range(len(verts), len(verts) + 5))
                if i < m - 4:
                    verts += [self.warp(a * t, y1, z) for t in (.7, .35, 0, -.35, -.7)]
                rows.append([last + i, *inner, last + n - 1 - i])
            faces += [(p[k], p[k + 1], q[k + 1], q[k]) for p, q in zip(rows, rows[1:]) for k in range(6)]
            faces = [f if tuple(f) != (last - 1, last - n, last, last + n - 1) else (last - 1, last - n, *rows[0]) for f in faces]
        else:
            faces.append(list(range(last, last + n)))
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


def carve(hull, tools, sill=None, under=-.6, crisp=True, but=None):
    """Cuts the openings and takes the reflections from the uncut pressing, with crisp flat panels. The underside is black,
    and so is everything below the height `sill`. under: how far down a face must look to count as underside.
    crisp: "round" for a body without flat panels, but: faces that don't count for the shading (see `keep_reflections` for both)."""
    blacken(hull, lambda c, n, z: (n.z < under and c.z < .45) or (sill and z < sill + .002))
    original = hull.copy()
    original.data = hull.data.copy()
    cut(hull, tools)
    keep_reflections(hull, original, crisp, but)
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


def carried_on(frame, mid, grow, most=.02):
    """The drawing board for the glass, which reaches `grow` further out than the outline of its window. Out there a point can miss the window's surface: where the bonnet
    stands higher than the foot of the screen, it landed on the bonnet, 20 cm ahead (the Horizon's, until 2026-12-29). Such a point goes straight on from the glass beside it."""
    if not hasattr(frame, "u"):
        return frame
    board = copy.copy(frame)

    def shoot(skin, p):
        p = Vector(p[:2])
        inside = p + (mid - p).normalized() * grow
        hit, near = frame.shoot(skin, p), frame.shoot(skin, inside)
        if not near:
            return hit
        way = frame.u * (p.x - inside.x) + frame.v * (p.y - inside.y)
        there = near[0] + way - frame.d * (way.dot(near[1]) / frame.d.dot(near[1]))
        return hit if hit and (hit[0] - there).length < most else (there, near[1], 0)
    board.shoot = shoot
    return board


def glaze(skin, frame, outline, seal=.014, bright=None, step=.13, sunk=.008, grow=.006, crown=.003, rubber=TRIM, even=0):
    """Glass just below the skin and a flat rubber seal around it. bright: width of a metal trim on the rubber.
    rubber: a rear window that faces the sky mirrors it in the satin TRIM and looks grey; TIRE stays black.
    even: for a wide seal on a sharply bent skin (see `ribbon`); it then lies a little higher and has more points."""
    ring = [Vector(p[:2]) for p in outline]
    mid = sum(ring, Vector((0, 0))) / len(ring)
    wide = [p + (p - mid).normalized() * grow for p in ring]
    glass = patch("pane", skin, carried_on(frame, mid, grow), wide, GLASS, -sunk, step)
    parts = [ribbon(skin, frame, outline, seal, rubber, .003 if even else .0015, True, .02 if even else .035, crown, even=even)] if seal else []
    if bright:
        parts.append(ribbon(skin, frame, outline, bright, CHROME, .004, True, .035, .003))
    return glass, parts


def lip(skin, path, frame=SIDE_R, rise=.006, width=.03, inner=.02, material=PAINT, step=.03, kept=False):
    """The folded edge of a wheel arch: it turns into the well and runs out softly into the flank. kept: marked so that it stays round from 16 m on (see `kept` in horizon.py)."""
    rows = []
    pts = resample(path, step, False)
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
    o = sheet(rows, material, frame.d)
    if kept:
        o.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [3 + f.index // 5 // 3 % 2 for f in o.data.polygons])
    return o


def seam(skin, frame, line, width=.0045, material=TRIM, n=5, step=.02):
    return ribbon(skin, frame, smooth_line(line, n) if n else line, width, material, .0012, step=step)


def strip(skin, frame, line, height, thick, material, step=.04):
    """A moulding with a rounded face along a line on the skin."""
    h = height / 2
    return sweep(skin, frame, line, [(-h, -.002), (-h, thick * .7), (-h * .7, thick), (h * .7, thick), (h, thick * .7), (h, -.002)],
                 material, False, step)


def rim(skin, edge, foot, n=13):
    """The thick rubber along an edge that a roof leaves when it is taken off, from one side over the car to the other.
    edge(x, z): where that edge is along the car. foot: (x, z) about where it begins on the right."""
    half = []
    for a in np.linspace(math.atan2(foot[1] - .800, foot[0]), math.pi / 2, n):
        look, at_ = Vector((math.cos(a), 0, math.sin(a))), Vector((foot[0], 0, .9))
        for _ in range(4):
            at_ = skin.hit(Vector((0, edge(at_.x, at_.z), .800)), look)[0]
        half.append(at_ - look * .006)
    return tube([Vector((-p.x, p.y, p.z)) for p in half[:-1]] + half[::-1], .0095, TIRE, 6)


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


def painted(o, frame, outline, material):
    """Gives an area of a body a second colour with a sharp edge: the faces that look at the drawing board `frame` are split along the outline on it,
    and what lies inside changes its material. For two-tone bodies, before anything is cut out of them: the shape stays as it is, so the reflections run on."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    ring = [Vector(p[:2]) for p in outline]

    def flat(p):
        return Vector(((p - frame.o).dot(frame.u), (p - frame.o).dot(frame.v)))
    for a, b in zip(ring, ring[1:] + ring[:1]):
        t = b - a
        if t.length < 1e-5:
            continue
        faces = []
        for f in bm.faces:
            if f.normal.dot(frame.d) < -.02:
                ps = [flat(v.co) - a for v in f.verts]
                off, on_ = [t.cross(p) / t.length for p in ps], [p.dot(t) / t.length for p in ps]
                if min(off) < -1e-5 and max(off) > 1e-5 and max(on_) > 0 and min(on_) < t.length:
                    faces.append(f)
        if faces:
            geom = faces + list({e for f in faces for e in f.edges}) + list({v for f in faces for v in f.verts})
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=frame.o + frame.u * a.x + frame.v * a.y, plane_no=(frame.u * t.x + frame.v * t.y).cross(frame.d).normalized())
    names = [m.name for m in o.data.materials]
    if mat(material).name not in names:
        o.data.materials.append(mat(material))
        names.append(mat(material).name)
    k = names.index(mat(material).name)
    for f in bm.faces:
        if f.normal.dot(frame.d) < -.02:
            p, inside = flat(f.calc_center_median()), False
            for a, b in zip(ring, ring[1:] + ring[:1]):
                if (a.y > p.y) != (b.y > p.y) and p.x < a.x + (b.x - a.x) * (p.y - a.y) / (b.y - a.y):
                    inside = not inside
            if inside:
                f.material_index = k
    bm.to_mesh(o.data)
    bm.free()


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


def framed_screen(g, base, edge, brow, seal=.022, bright=0.0, bulge=.008, ahead=(0, -1, -.6)):
    """The windscreen of a cabin put together from panels: glass, seal and the painted sheet around them, from the bonnet to the roof and out to the sides.
    g: a `Windscreen` (its head, foot, pillar-side corners and their radii). base(u), edge(t), brow(u): where that sheet ends on the bonnet and at the roof
    (u from -1 to 1 across the car) and at the right side of the cabin (t from 0 at the foot to 1). bright: width of a chrome frame in the seal.
    Returns the glass, the painted sheet, the seals, and a function for points on the glass: (x, distance from the foot), height above it."""
    (xh, yh, zh, bh, rh), (xf, yf, zf, bf, rf) = g.lines[:2]
    far, lean = math.hypot(yf - yh, zh - zf), math.hypot(xf - xh, yf - yh, zh - zf) / math.hypot(yf - yh, zh - zf)

    def foot(u):
        return Vector((u * xf, yf + bf * (1 - u * u), zf + rf * (1 - u * u)))

    def head(u):
        return Vector((u * xh, yh + bh * (1 - u * u), zh + rh * (1 - u * u)))

    def at(p, lift=0.0):
        t = p[1] / far
        u = p[0] / (xf + (xh - xf) * t)
        v = foot(u).lerp(head(u), t)
        if lift:
            n = (foot(u + .01).lerp(head(u + .01), t) - foot(u - .01).lerp(head(u - .01), t)).cross(head(u) - foot(u)).normalized()
            v += n * (lift if n.y * ahead[1] < 0 else -lift)
        return v

    n, straight = 6, (22, 12, 18, 12)

    def ring(d):
        """The outline d inside the outer edge of the seal, always with as many points: a corner, then the side that follows it."""
        half = [xf + (xh - xf) * v / far - d * lean for v in (d, far - d)]
        low, high = (max(r - d, .006) for r in g.round)
        line = rounded([(-half[0], d, low), (half[0], d, low), (half[1], far - d, high), (-half[1], far - d, high)], low, n)
        out = []
        for c in range(4):
            corner, after = line[c * (n + 1):(c + 1) * (n + 1)], line[(c + 1) * (n + 1) % len(line)]
            out += corner + [corner[-1].lerp(after, k / straight[c]) for k in range(1, straight[c])]
        return out

    def flip(v):
        return Vector((-v.x, v.y, v.z))

    ends, round_ = [], []   # where the painted sheet ends beside each point, and how much it bulges there instead of running out flat
    corners = (flip(edge(0)), base(-1)), (base(1), edge(0)), (edge(1), brow(1)), (brow(-1), flip(edge(1)))
    sides = (lambda s: base(2 * s - 1)), edge, (lambda s: brow(1 - 2 * s)), (lambda s: flip(edge(1 - s)))
    for c in range(4):
        a, b = corners[c]
        ends += [a.lerp(b, k / n) for k in range(n + 1)] + [sides[c](k / straight[c]) for k in range(1, straight[c])]
        round_ += [(1 - k / n, k / n, 1, 1)[c] for k in range(n + 1)] + [(0, 1, 1, 1)[c]] * (straight[c] - 1)

    def closed(row):
        return row + row[:1]

    start, inside = ring(0), ring(.008)
    rows = [closed([at(p, -.003) for p in inside])]
    for k in (0, .2, .45, .7, .9, 1):
        row = []
        for p, q, w in zip(start, ends, round_):
            a = at(p)
            v = a.lerp(q, k) + (at(p, 1) - a) * (w * bulge * 4 * k * (1 - k))
            v.z += (1 - w) * (a.z - q.z) * ((1 - k) ** 2 - (1 - k))
            row.append(v)
        rows.append(closed(row))
    paint = sheet(rows, PAINT, ahead, "surround")
    finish(paint, 50)
    seals = []
    dark = [(0, -.003), (.002, .006), (seal - .003, .007), (seal, -.004)]
    if bright:
        seals.append(sheet([closed([at(p, h) for p in ring(d)]) for d, h in ((0, -.003), (.001, .005), (bright * .5, .008), (bright, .005))], CHROME, ahead))
        dark = [(bright, .005), (seal, .004), (seal, -.004)]
    seals.append(sheet([closed([at(p, h) for p in ring(d)]) for d, h in dark], TIRE, ahead))
    for o in seals:
        finish(o, 60)
    v, f, _ = fill(ring(seal * .6), .12)
    pane = make("screen", [at(p) for p in v], f, GLASS)
    if sum(p.normal.dot(Vector(ahead)) * p.area for p in pane.data.polygons) > 0:
        pane.data.flip_normals()
    finish(pane, 60)
    return pane, paint, seals, at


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
