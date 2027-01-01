"""Charles Plumet's two station houses of 1922 over the stairs of the line 3bis, at Pelleport and Saint-Fargeau: concrete, an awning all around, a gable with METROPOLITAIN in blue tiles, and a round roof of sheet metal
behind it. The two are the same house, and mirror images of each other. The platforms lie so deep that they have lifts, which are shut here: one takes the stairs.

The baked map has a plain house in each place. Until a bake draws these, rails.py builds them with the stairs (ADDED, kind "h"), and the game puts them into their chunk (scripts/rail/rail_stairs.gd).

Local coordinates: u out of the front, towards the avenue, v to the right of whoever stands before it, w up from the street. The origin is the middle of the front. Measured in IGN's photos from above (the plan) and in photos
from the street, with the front as the scale (Metro/Station houses of line 3bis in the research folder).
"""
import math

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import LineString, Polygon, box

import lettering as LT
from notre_dame import DARK, IRON, LEAD, Frame

HALF, BACK, SIDE, END = 4.4, 6.5, 4.9, 3.3        # half the front; how deep it is; where the corners at the back begin, and half the wall between them (m)
DOOR = (1.85, 3.40, 2.42)                         # of the stairs: from, to and how high; on the side of `hand`
ROOM = (1.46, 3.66, 5.75, 2.95)                   # what the stairs stand in, no wider than their stone: from, to, how far back, how high
STAIRS = (2.56, .55, 2.20, 5.20)                  # the middle of the first step (v, how far behind the front), width and length
WALL, EAVE = .30, 3.28                            # how thick the front is; the ceiling of the awning
#        the middle of the front (Lambert 93), the way it looks (degrees from the east), on which side the stairs are, the name on the awning
HOUSES = {"Pelleport": (656089.8, 6863285.1, 152.9, 1, "RUE PELLEPORT"), "Saint-Fargeau": (656291.5, 6863671.7, -30.0, -1, "")}


def stairs(name):
    """The line for metro_entrances.Entrance."""
    x, y, angle, hand, _ = HOUSES[name]
    a = math.radians(angle)
    out, right = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    at = np.array([x, y]) - out * STAIRS[1] + right * STAIRS[0] * hand
    return "h;%.2f;%.2f;%.1f;%.2f;%.2f;%s" % (*at, (angle + 180 + 180) % 360 - 180, STAIRS[2], STAIRS[3], name)


def outline():
    return Polygon([(0, -HALF), (0, HALF), (-SIDE, HALF), (-BACK, END), (-BACK, -END), (-SIDE, -HALF)])


def room(hand):
    """What is hollow: the stairs, and the way in."""
    a, b, back, _ = ROOM
    across = lambda u0, u1, v0, v1: box(u0, min(v0 * hand, v1 * hand), u1, max(v0 * hand, v1 * hand))
    return across(-back, -WALL, a, b).union(across(-WALL - .01, .01, DOOR[0], DOOR[1]))


def solid(hand):
    """What nobody walks through: the house without that."""
    return outline().difference(room(hand))


def prism(m, shape, lo, hi, finish, top=True, under=True):
    for g in shapely.get_parts(shape):
        if g.geom_type != "Polygon" or g.area < 1e-4:
            continue
        g = shapely.geometry.polygon.orient(g, 1.0)
        t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(g))).reshape(-1, 4, 2)[:, :3]
        for wanted, w, n in ((top, hi, 1.0), (under, lo, -1.0)):
            if wanted:
                m.add(np.concatenate([t, np.full((*t.shape[:2], 1), w)], axis=2), np.tile([0, 0, n], (len(t), 1)), finish)
        for ring in (g.exterior, *g.interiors):
            c = np.array(ring.coords)
            a, b = c[:-1], c[1:]
            d = b - a
            n = np.column_stack([d[:, 1], -d[:, 0], np.zeros(len(d))]) / np.maximum(np.hypot(*d.T), 1e-9)[:, None]
            at = lambda q, w: np.column_stack([q, np.full(len(q), w)])
            m.quads(np.stack([at(a, lo), at(b, lo), at(b, hi), at(a, hi)], axis=1), n, finish)


def boards():
    """A board on each wall, its x to the right of whoever looks at it, and half its length. The front comes first."""
    c = np.array(outline().exterior.coords)
    out = []
    for a, b in zip(c[:-1], c[1:]):
        d = b - a
        l = np.hypot(*d)
        out.append((Frame([*(a + b) / 2, 0], [d[1] / l, -d[0] / l, 0]), l / 2))
    return out


def pillar(m, F, x, finish, cap, wide=.36, foot=.74, top=2.50):
    """Fluted tiles, on a plinth and below a cap."""
    m.block(F, x - wide / 2, x + wide / 2, foot, top, 0, .035, finish)
    n = 5
    for k in range(n):
        c = x - wide / 2 + (k + .5) * wide / n
        m.block(F, c - .024, c + .024, foot + .03, top - .05, .035, .06, finish)
    m.block(F, x - wide / 2 - .04, x + wide / 2 + .04, top, top + .09, 0, .11, cap)


def house(m, name, C):
    """C: the finishes: white, stone, tiles, brick, blue, steel, glow, letters."""
    white, stone, tiles, brick, blue, steel, glow, letters = C
    hand, street = HOUSES[name][3:]
    mirrored = lambda g: affinity.scale(g, hand, 1, origin=(0, 0))
    walls = boards()
    F, _ = walls[0]
    # The front: the ticket window that was, the lifts, the stairs.
    opening = lambda a, b, h: Polygon([(a, -.8), (b, -.8), (b, h - .22), (b - .16, h), (a + .16, h), (a, h - .22)])
    lifts = (-1.70, 1.30)
    front = box(-HALF, -.6, HALF, 3.2).difference(shapely.union_all([opening(*DOOR), opening(*lifts, 2.55)]))
    m.relief(F, mirrored(front), -WALL, 0, white, sides=True)
    plinth = box(-HALF - .05, -.6, HALF + .05, .72).difference(shapely.union_all([box(DOOR[0] - .02, -1, DOOR[1] + .02, 1), box(lifts[0] - .02, -1, lifts[1] + .02, 1)]))
    m.relief(F, mirrored(plinth), 0, .05, stone)
    for x in (-HALF + .20, -1.90, 1.52, HALF - .20):
        pillar(m, F, x * hand, tiles, white)
    a, b = sorted(q * hand for q in lifts)
    m.block(F, a - .1, b + .1, -.6, 2.7, -WALL - .02, -WALL - .01, DARK)
    for k in range(2):
        c = a + (k + .5) * (b - a) / 2
        m.block(F, c - .66, c - .01, 0, 2.08, -WALL - .01, -WALL + .04, steel)
        m.block(F, c + .01, c + .66, 0, 2.08, -WALL - .01, -WALL + .04, steel)
        m.block(F, c - .45, c + .45, 2.18, 2.36, -WALL - .01, -WALL + .06, steel)
    c = -3.05 * hand
    m.block(F, c - .52, c + .52, .98, 2.02, 0, .03, steel)                              # the plan of the network, in its frame
    m.block(F, c - .47, c + .47, 1.03, 1.97, .03, .035, white)
    for x, w in ((-3.05, 1.9), (-.2, 2.6), (2.62, 1.6)):                                 # slits below the awning
        m.block(F, x * hand - w / 2, x * hand + w / 2, 2.76, 2.88, 0, .012, DARK)
        for k in range(int(w / .16) + 1):
            q = x * hand - w / 2 + k * w / int(w / .16)
            m.block(F, q - .02, q + .02, 2.76, 2.88, .012, .03, white)
    # The other walls.
    for k, (B, half) in enumerate(walls[1:]):
        m.relief(B, box(-half, -.6, half, 3.2), -.05, 0, white, sides=False)
        m.relief(B, box(-half - .05, -.6, half + .05, .72), 0, .05, stone)
        if k in (0, 4):                                                                  # the pillar at the corner of the front goes around it
            pillar(m, B, (half - .20) * (-1 if k == 0 else 1), tiles, white)
            c = 0.2 * (1 if k == 0 else -1)
            m.block(B, c - .52, c + .52, .98, 2.02, 0, .03, steel)
            m.block(B, c - .47, c + .47, 1.03, 1.97, .03, .035, white)
        elif k in (1, 3):                                                                # louvres in the corners at the back
            for s in (-1, 1):
                pillar(m, B, s * (half - .20), tiles, white, .30)
            m.block(B, -half + .42, half - .42, .95, 2.35, 0, .01, DARK)
            for q in np.arange(1.0, 2.3, .12):
                m.strip(B, -half + .42, half - .42, [(.005, q), (.05, q + .02), (.012, q + .09)], white, ends=False)
    awning(m, name, white, stone, brick, blue, glow, letters, street)
    gable(m, F, white, stone, letters)
    roof(m, white, steel)


def awning(m, name, white, stone, brick, blue, glow, letters, street):
    whole = awning_plan()
    inside = outline().buffer(-.02)
    ribs = [LineString([(-.1, v), (2.3, v)]) for v in np.linspace(-HALF + .2, HALF - .2, 8)]
    for s in (-1, 1):
        ribs += [LineString([(u, s * (HALF - .1)), (u, s * 7.2)]) for u in (-.15, -1.6, -3.05, -4.5)]
        ribs += [LineString([(-.2, s * (HALF - .2)), (2.2, s * 6.9)]), LineString([(-SIDE + .1, s * (HALF - .1)), (-7.4, s * 5.2)]), LineString([(-BACK + .1, s * (END - .2)), (-7.6, s * (END + .3))])]
    ribs += [LineString([(-BACK + .1, v), (-7.7, v)]) for v in (-1.2, 1.2)]
    middle = outline().buffer(1.0, join_style="mitre").exterior.intersection(box(-SIDE, -8, 3, 8))
    beams = shapely.union_all([r.buffer(.075, cap_style="flat") for r in [*ribs, *shapely.get_parts(middle)]]).intersection(whole.buffer(-.10)).difference(inside)
    edge = whole.difference(whole.buffer(-.17))
    prism(m, edge, 3.06, 3.50, white)
    prism(m, whole.buffer(.06).difference(whole.buffer(-.01)), 3.38, 3.53, white)
    prism(m, whole.buffer(-.15).difference(inside), 3.40, 3.44, LEAD, under=False)
    prism(m, beams, 3.10, EAVE + .01, white, top=False)
    # Between the beams the ceiling is of brick, with a blue rim around each field.
    for g in shapely.get_parts(whole.buffer(-.15).difference(shapely.union_all([beams, inside]))):
        if g.area < .02:
            continue
        inner = g.buffer(-.10, join_style="mitre")
        prism(m, g.difference(inner.buffer(-.005)), EAVE, EAVE + .02, blue, top=False)
        prism(m, inner, EAVE + .02, EAVE + .03, brick, top=False)
        p = inner.representative_point() if not inner.is_empty else g.centroid
        if g.area > .45 and p.x > -4.0 and (g.centroid.x > 1.0 or abs(g.centroid.y) > 5.4):
            m.lathe((g.centroid.x, g.centroid.y, 0), [(.0, 3.17), (.09, 3.18), (.125, 3.22), (.13, 3.30)], 10, glow)
    if street:
        F = Frame([2.06, 0, 0], [1, 0, 0])
        m.block(F, -1.12, 1.12, 3.14, 3.54, -.05, .04, white)
        m.block(F, -.98, .98, 3.22, 3.46, .04, .045, DARK)
        LT.word(m, F, "jost", street, 0, 3.27, .14, .045, .012, letters[1], gap=.12, fit=1.80)


def gable(m, F, white, stone, letters):
    """It rises in steps above the awning, with openings for the air of the lifts."""
    t = np.linspace(0, 1, 9)
    x = 2.0 + 1.95 * t
    y = 5.15 + .55 * np.sqrt(np.maximum(1 - t ** 2, 0))
    right = list(zip(x, y))
    top = [(2.0, 6.25), *right, (3.95, 5.42), (4.4, 5.42), (4.4, 3.3)]
    shape = Polygon([(-a, b) for a, b in top[::-1]][::1] + top)
    louvres = box(-1.45, 4.62, 1.45, 5.44)
    slit = box(-1.60, 5.84, 1.60, 5.99)
    m.relief(F, shape.difference(louvres.union(slit)), -.32, 0, white, back=True)
    m.block(F, -1.5, 1.5, 4.5, 6.1, -.30, -.16, DARK)
    for q in (4.67, 4.74, 4.81, 5.22, 5.29, 5.36):
        m.strip(F, -1.45, 1.45, [(-.15, q), (-.06, q + .015), (-.14, q + .05)], IRON, ends=False)
    for c in (-.50, .50):
        m.block(F, c - .07, c + .07, 4.60, 5.46, -.15, .02, white)
    for k in range(6):
        m.block(F, -1.60 + k * .64 - .02, -1.60 + k * .64 + .02, 5.84, 5.99, -.15, -.02, white)
    m.block(F, -1.52, 1.52, 4.96, 5.12, -.10, .03, white)
    m.block(F, -1.20, 1.20, 4.86, 5.21, -.02, .07, white)
    m.block(F, -1.08, 1.08, 4.92, 5.15, .07, .075, DARK)
    LT.word(m, F, "jost", "METROPOLITAIN", 0, 4.955, .155, .075, .015, letters[0], gap=.10, fit=2.02)
    m.block(F, -2.12, 2.12, 6.25, 6.36, -.42, .10, stone)
    for s in (-1, 1):
        m.block(F, s * 4.175 - .27, s * 4.175 + .27, 5.42, 5.52, -.40, .06, stone)
        rim = np.array([(s * a, b) for a, b in right])
        m.relief(F, LineString(rim).buffer(.045, cap_style="flat"), -.36, .05, stone, back=True)
        for c, y0 in ((s * 1.80, 5.91), (s * 4.175, 5.18)):                                # the company's letters in a ring
            ring = shapely.Point(c, y0).buffer(.15, quad_segs=4)
            m.relief(F, ring.difference(shapely.Point(c, y0).buffer(.115, quad_segs=4)), 0, .018, white)
            LT.word(m, F, "jost", "M", c, y0 - .06, .12, 0, .015, white)
    # Lozenges in the plaster, in four groups.
    lines = []
    for c in (-3.24, -1.08, 1.08, 3.24):
        for k in range(6):
            q = c - .78 + k * .26
            lines += [LineString([(q, 4.02), (q + .26, 4.38)]), LineString([(q + .26, 4.02), (q, 4.38)])]
    m.relief(F, shapely.union_all([l.buffer(.011, cap_style="flat") for l in lines]), 0, .014, white)


def inset(d):
    """The plan with every wall but the front moved in by d."""
    c = np.array(outline().exterior.coords)[:-1]
    n = len(c)
    lines = []
    for k in range(n):
        a, b = c[k], c[(k + 1) % n]
        t = (b - a) / np.hypot(*(b - a))
        lines.append((a + np.array([-t[1], t[0]]) * (0 if k == 0 else d), t))
    out = []
    for k in range(n):
        (p, t), (q, s) = lines[k - 1], lines[k]
        out.append(p + t * np.linalg.solve(np.column_stack([t, -s]), q - p)[0])
    return np.array(out)


def roof(m, white, steel):
    """Sheet metal with standing seams, in a quarter of an ellipse from the walls inwards. The lifts' box stands in it, behind the gable."""
    wide, foot, high = 2.1, 3.46, 1.90
    a = np.linspace(0, math.pi / 2, 8)
    d, h = wide * (1 - np.cos(a)), foot + .12 + high * np.sin(a)
    rings = [inset(q) for q in d]
    prism(m, Polygon(outline().exterior.coords), foot - .1, foot + .12, white, top=False, under=False)
    c = rings[0]
    for k in range(1, len(c)):                                                             # not the front
        t = c[(k + 1) % len(c)] - c[k]
        t /= np.hypot(*t)
        out = np.array([t[1], -t[0]])
        for i in range(len(a) - 1):
            p, q = rings[i], rings[i + 1]
            j = (k + 1) % len(c)
            corners = [[*p[k], h[i]], [*p[j], h[i]], [*q[j], h[i + 1]], [*q[k], h[i + 1]]]
            normals = [np.array([*(out * math.cos(w) / wide), math.sin(w) / high]) for w in (a[i], a[i], a[i + 1], a[i + 1])]
            m.quads([corners], [[v / np.linalg.norm(v) for v in normals]], LEAD)
        long_ = np.hypot(*(c[(k + 1) % len(c)] - c[k]))
        for s in (np.arange(1, int(long_ / .62) + 1) - .5 * (int(long_ / .62) + 1)) * .62 + long_ / 2:
            for i in range(len(a) - 1):
                lo, hi = [(rings[r][k], rings[r][(k + 1) % len(c)]) for r in (i, i + 1)]
                foot_ = c[k] + t * s
                inside = lambda ends, w: (ends[0] - foot_) @ t < 0 < (ends[1] - foot_) @ t
                if not (inside(lo, 0) and inside(hi, 0)):
                    break
                p0, p1 = foot_ - out * d[i], foot_ - out * d[i + 1]
                n = np.array([*(out * (h[i + 1] - h[i])), d[i + 1] - d[i]])
                n /= np.linalg.norm(n)
                side = np.array([*t, 0]) * .018
                x0, x1 = np.array([*p0, h[i]]), np.array([*p1, h[i + 1]])
                m.quads([[x0 - side + n * .045, x0 + side + n * .045, x1 + side + n * .045, x1 - side + n * .045], [x0 + side, x1 + side, x1 + side + n * .045, x0 + side + n * .045],
                         [x1 - side, x0 - side, x0 - side + n * .045, x1 - side + n * .045]], [n, np.array([*t, 0]), -np.array([*t, 0])], LEAD)
    prism(m, Polygon(rings[-1]), h[-1] - .02, h[-1], LEAD, under=False)
    lift = box(-3.3, -2.0, -.30, 2.0)
    prism(m, lift, foot, 6.12, white, under=False)
    prism(m, box(-2.7, -1.3, -.9, 1.3), 6.12, 6.42, steel, top=False, under=False)
    prism(m, box(-2.75, -1.35, -.85, 1.35), 6.42, 6.46, steel, under=False)


def placed(name):
    """Turns places in the house into Lambert 93, and the matrix that does so for directions."""
    x, y, angle = HOUSES[name][:3]
    a = math.radians(angle)
    turn = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    return (lambda p: np.asarray(p, float) @ turn + [x, y, 0]), turn


def inside(name):
    """The walls and the ceiling around the stairs, as (quads, normals, whether it is the ceiling): Lambert 93, height above the street."""
    hand = HOUSES[name][3]
    a, b, back, high = ROOM
    low, door = -.6, DOOR
    q, n, up = [], [], []

    def wall(u0, v0, u1, v1, z0, z1, way):
        q.append([[u0, v0 * hand, z0], [u1, v1 * hand, z0], [u1, v1 * hand, z1], [u0, v0 * hand, z1]])
        n.append([way[0], way[1] * hand, 0])
        up.append(False)
    wall(-WALL, a, -back, a, low, high, (0, 1))
    wall(-WALL, b, -back, b, low, high, (0, -1))
    wall(-back, a, -back, b, low, high, (1, 0))
    for v0, v1, z0 in ((a, door[0], low), (door[1], b, low), (door[0], door[1], door[2])):
        wall(-WALL, v0, -WALL, v1, z0, high, (-1, 0))
    q.append([[-WALL, a * hand, high], [-WALL, b * hand, high], [-back, b * hand, high], [-back, a * hand, high]])
    n.append([0, 0, -1])
    up.append(True)
    to, turn = placed(name)
    return to(q), np.array(n, float) @ turn, np.array(up)


def awning_plan():
    whole = Polygon([(2.0, -6.9), (2.0, 6.9), (-3.4, 6.9), (-7.35, 3.75), (-7.35, -3.75), (-3.4, -6.9)])
    return whole.buffer(-1.3, quad_segs=5).buffer(1.3, quad_segs=5)


def stops(name):
    """Triangles that people, cars and the camera run into: the walls but for the way in, the awning, and what stands on it."""
    hand = HOUSES[name][3]
    out = []
    for shape, lo, hi in ((solid(hand), -.6, 3.1), (awning_plan().simplify(.05), 3.06, 3.50), (outline(), 3.4, 5.4)):
        for g in shapely.get_parts(shape):
            if g.geom_type != "Polygon" or g.area < .001:
                continue
            for ring in (g.exterior, *g.interiors):
                c = np.array(ring.coords)
                for p, r in zip(c[:-1], c[1:]):
                    out += [[[*p, lo], [*r, lo], [*r, hi]], [[*p, lo], [*r, hi], [*p, hi]]]
            if hi > 3.2:
                t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(g))).reshape(-1, 4, 2)[:, :3]
                for w in (lo, hi) if hi < 4 else (hi,):
                    out += np.concatenate([t, np.full((*t.shape[:2], 1), w)], axis=2).tolist()
    a, b, back, high = ROOM
    corners = [[-WALL, a * hand, high], [-WALL, b * hand, high], [-back, b * hand, high], [-back, a * hand, high]]
    out += [[corners[0], corners[1], corners[2]], [corners[0], corners[2], corners[3]]]
    return placed(name)[0](out)


def plot(name):
    """What the house takes, and that of the survey, which stands a little askew: the middle of the front and of the back, and half its width."""
    p = placed(name)[0]([[1.4, 0, 0], [-7.0, 0, 0]])
    return p[0, :2], p[1, :2], 6.2


def draw(name, bake):
    """The triangles of one of them (Lambert 93, height above its street), their normals and finishes."""
    from notre_dame import Model
    m = Model()
    house(m, name, (bake.LV.PAINT, bake.MS.CONCRETE, bake.MW.PANE, bake.ME.BRICK, bake.MS.AZURE, bake.TW.ALUMINIUM, bake.FR.GLOW, (bake.MS.AZURE, bake.HO.OCHRE)))
    p, n, f = (np.concatenate(q) for q in (m.p, m.n, m.f))
    to, turn = placed(name)
    ok = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-7
    return to(p[ok]), n[ok] @ turn, f[ok]
