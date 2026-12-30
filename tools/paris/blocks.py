"""Churches and towers that have no model of their own, as plain blocks with plain roofs, for buildings.py.

The laser scan has a point every 50 cm. A dome or a steeple drawn through a few of them came out as a bundle of blades (60 churches until 2026-12-29).
So only the shape is read from it: where the outline of what is higher than some height stays the same over a few metres, there are upright walls. What stands on them is a
block (a nave above its aisles, a tower above the nave), and its roof rises with the distance from its walls as the scan has it on average: a ridge, a dome or a spire.
"""
import numpy as np
import shapely
from scipy import ndimage
from shapely.geometry import Point

CELL = .5                       # m, as the scan
WALL = 3.0                      # what is upright over so many metres is a wall
KEEPS = .72                     # and keeps so much of its area on the way up, because a scanned wall leans a little
LEAST = 9.0                     # m2 of the smallest block: a turret less wide is left out
SHARES = np.array([0, .12, .3, .5, .75, .96])         # where a roof bends, between the wall and the middle
DOME, ROUND = 25.0, .87          # m2 of the smallest dome, and how close to a circle it is
STEEPEST = {0: 1.5, 1: 2.2, 2: 6.0}                   # how much a roof rises per metre: over the whole house, a nave, a tower


def turned(g):
    """The smallest rectangle around a shape, as (direction of its longer side, the rectangle)."""
    p = shapely.get_coordinates(shapely.convex_hull(g))
    o, p = p[0], p - p[0]
    d = np.diff(p, axis=0)
    d = d[np.hypot(*d.T) > .05]
    d = d / np.hypot(*d.T)[:, None]
    u, v = p @ d.T, p @ np.column_stack([-d[:, 1], d[:, 0]]).T
    a, b = np.ptp(u, axis=0), np.ptp(v, axis=0)
    k = int(np.argmin(np.round(a * b, 2)))
    side = np.array([-d[k][1], d[k][0]])
    corners = [o + d[k] * x + side * y for x, y in ((u[:, k].min(), v[:, k].min()), (u[:, k].max(), v[:, k].min()), (u[:, k].max(), v[:, k].max()), (u[:, k].min(), v[:, k].max()))]
    return d[k] if a[k] >= b[k] else side, shapely.Polygon(corners)


def pieces_of(mask):
    """The parts of a mask that hang together, without what is only a cell or two wide."""
    label, n = ndimage.label(ndimage.binary_opening(mask, np.ones((3, 3), bool)))
    return [label == k + 1 for k in range(n)]


def round_(mask):
    """How much a part looks like a circle, up to 1. A square has .83."""
    row, col = np.nonzero(mask)
    r2 = len(row) / np.pi
    both = ((row - row.mean()) ** 2 + (col - col.mean()) ** 2 < r2).sum()
    return both / (2 * len(row) - both)


def outline(mask, x, y):
    """The ground plan of a block: a rectangle, a circle, or whatever it is with straight edges. mask: rows along y, columns along x, whose first cell begins at x, y."""
    row, col = np.nonzero(mask)
    cells = shapely.box(x + col * CELL, y + row * CELL, x + (col + 1) * CELL, y + (row + 1) * CELL)
    g = shapely.union_all(cells)
    g = max(shapely.get_parts(g.buffer(.75, join_style="mitre").buffer(-1.5, join_style="mitre").buffer(.75, join_style="mitre")), key=lambda q: q.area, default=g)
    if g.is_empty or g.geom_type != "Polygon":
        return None
    g = shapely.Polygon(g.exterior)
    like = lambda q: q.intersection(g).area / q.union(g).area
    plain = [shapely.box(*(np.percentile(v, p) for v, p in ((x + col * CELL, 2), (y + row * CELL, 2), (x + (col + 1) * CELL, 98), (y + (row + 1) * CELL, 98)))), turned(g)[1]]
    if g.area < 700:
        r = np.sqrt(g.area / np.pi)
        plain.append(Point(g.centroid).buffer(r * 1.01, quad_segs=2 if r < 4 else 3 if r < 7 else 5))
    best = max(plain, key=like)
    if like(best) > .8:
        return best
    return g.simplify(1.1)


def profile(d, z, foot, far, steepest):
    """The roof as (distance from the wall, height above its foot), from the scan's heights z at distances d."""
    out, last = [(0.0, 0.0)], 0.0
    for a, b, share in zip(SHARES[:-1], SHARES[1:], SHARES[1:]):
        s = (d > far * (a + share) / 2) & (d <= far * (min(share + (share - a) / 2, 1.0) if share < .9 else 1.01))
        rise = float(np.median(z[s])) - foot if s.sum() > 2 else last
        if share > .9 and far > 5:
            steepest = min(steepest, (out[-1][1] - out[-2][1]) / (out[-1][0] - out[-2][0]))          # the lantern on a dome made a witch's hat of it
        last = float(np.clip(rise, last, last + (share - a) * far * steepest))
        out.append((max(share * far, out[-1][0] + .05), last))
    return out if last > .6 else [(0.0, 0.0)]


def blocks(g, h, eave):
    """What stands on a ground plan: (the eave, the profile of its roof, [(ground plan, foot, eave, profile) of each block on it]).
    h: ground.Heights. eave: what the register says (m above the sea)."""
    # In the building's own axes, so that its walls come out straight.
    d, _ = turned(g)
    turn, o = np.array([d, [-d[1], d[0]]]), np.array(g.centroid.coords[0])
    own = shapely.transform(g, lambda p: np.round((p - o) @ turn.T, 6))              # rounded, or the last point is not quite the first
    x0, y0, x1, y1 = np.floor(own.bounds) + [-1, -1, 2, 2]
    X, Y = np.meshgrid(np.arange(x0 + CELL / 2, x1, CELL), np.arange(y0 + CELL / 2, y1, CELL))
    p = np.column_stack([X.ravel(), Y.ravel()]) @ turn + o
    Z = ndimage.map_coordinates(h.top, [(h.y1 - p[:, 1]) * h.scale - .5, (p[:, 0] - h.x0) * h.scale - .5], order=1, mode="nearest").reshape(X.shape)
    Z = ndimage.median_filter(Z, 3)                    # antennas, crosses, the crown of a tree
    inside = shapely.contains_xy(own, X, Y)
    out = []

    def size(mask):
        return mask.sum() * CELL ** 2

    def wall_up(mask, foot):
        """How high the upright walls around a part reach."""
        t = foot
        while size(mask & (Z > t + WALL)) > KEEPS * size(mask & (Z > t)) and t < foot + 90:
            t += CELL
        return t

    def look(mask, eave, depth, drum=False):
        """Finds the blocks that stand on this one. Returns its eave, higher if hardly anything of it is low, and which cells are its own roof.
        drum: its own roof is the dome."""
        rest = mask.copy()
        t = eave
        while t < eave + 60:
            t += CELL
            high = mask & rest & (Z > t)
            if size(high) < LEAST:
                break
            for part in pieces_of(high):
                if size(part) < LEAST:
                    continue
                if size(part & (Z > t + WALL)) >= KEEPS * size(part):
                    top = wall_up(part, t)
                elif not drum and DOME < size(part) < .6 * size(mask) and round_(part) > ROUND and any(size(q) > .3 * size(part) and round_(q) > ROUND for q in pieces_of(part & (Z > t + WALL))):
                    top = t                            # a dome that begins right on the roof
                else:
                    continue
                if size(part) > .7 * size(mask):
                    if not out and top > eave + 1:
                        eave = top                     # the whole house is higher than the register says
                    t = max(t, top)
                    break
                plan = outline(part, x0, y0)
                if plan is None or plan.area < LEAST:
                    rest &= ~part
                    continue
                rest &= ~ndimage.binary_dilation(part, iterations=2)
                k = len(out)
                out.append(None)
                if depth < 2:
                    top, roof = look(part, top, depth + 1, len(plan.exterior.coords) > 8)
                else:
                    roof = part
                out[k] = (plan, eave, top, slope(plan, roof, top, 2 if plan.area < 260 else 1))
        return eave, rest

    def slope(plan, roof, eave, steep):
        edge = shapely.boundary(plan)
        at = shapely.points(X[roof], Y[roof])
        d = shapely.distance(at, edge)
        m = shapely.contains_xy(plan, X, Y)
        far = float(shapely.distance(shapely.points(X[m], Y[m]), edge).max()) if m.any() else 1.0
        return profile(d, Z[roof], eave, far, STEEPEST[steep])

    eave, roof = look(inside, eave, 0)
    edge = shapely.boundary(own)
    d = shapely.distance(shapely.points(X[inside], Y[inside]), edge)
    near = shapely.distance(shapely.points(X[roof], Y[roof]), edge)
    back = lambda q: shapely.transform(q, lambda p: np.round(p @ turn + o, 6))
    return eave, profile(near, Z[roof], eave, float(d.max()) if len(d) else 1.0, STEEPEST[0]), [(back(plan), foot, top, shape) for plan, foot, top, shape in out]


def roof(plan, eave, shape):
    """The triangles of a roof that rises from the edges of a shape."""
    edge, rings = shapely.boundary(plan), [plan]
    for d, _ in shape[1:]:
        inner = shapely.simplify(plan.buffer(-d, join_style="mitre", mitre_limit=3), .03)
        if inner.is_empty or inner.area < .02:
            break
        rings.append(inner)
    parts = [shapely.difference(a, b) for a, b in zip(rings[:-1], rings[1:])] + rings[-1:]
    c = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(np.array(parts, dtype=object)))).reshape(-1, 4, 2)[:, :3]
    turn = np.cross(np.append(c[:, 1] - c[:, 0], np.zeros((len(c), 1)), axis=1), np.append(c[:, 2] - c[:, 0], np.zeros((len(c), 1)), axis=1))[:, 2]
    c = c[np.abs(turn) > 1e-4]
    turn = turn[np.abs(turn) > 1e-4]
    c[turn < 0] = c[turn < 0][:, ::-1]
    z = eave + np.interp(shapely.distance(shapely.points(c), edge), *zip(*shape))
    return np.dstack([c, z])


def triangles(stack):
    """Walls and roofs of what blocks() found, seen from outside."""
    out = [np.zeros((0, 3, 3))]
    for plan, foot, top, shape in stack:
        p = shapely.get_coordinates(shapely.orient_polygons(plan))
        a, b, lo, hi = p[:-1], p[1:], np.full(len(p) - 1, foot), np.full(len(p) - 1, top)
        q = np.stack([np.column_stack([a, lo]), np.column_stack([b, lo]), np.column_stack([b, hi]), np.column_stack([a, hi])], axis=1)
        out += [np.stack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]], axis=1).reshape(-1, 3, 3), roof(plan, top, shape)]
    return np.concatenate(out)
