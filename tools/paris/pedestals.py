"""What statues and fountains stand on and in: moulded pedestals, steps, basins with water, jets, railings, chains, busts, vases, letters. For monuments_statues.py and monuments_fountains.py.

Local coordinates as everywhere: z up from the ground, a statue looks along u unless somebody turned it. FOUR are the boards on the four sides: front, left, back, right.
"""
import math

import numpy as np
import shapely
from shapely.geometry import Polygon, box

import figures
import monuments_centre as MC
import towers as TW
from louvre import BRONZE
from monuments import limb
from notre_dame import IRON, STONE, UP, Frame

WATER, SPRAY, GRANITE, CAST = 34, 35, 36, 37          # still water; falling water, seen from afar; dark red granite; green cast iron
FRONT, LEFT, BACK, RIGHT = FOUR = [Frame((0, 0, 0), d) for d in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))]
SQUARE, HIGHER = 1.0, 1.35


def turned(angle, o=(0.0, 0.0), z=0.0):
    """A board through a place that looks in a direction (degrees from u)."""
    a = math.radians(angle)
    return Frame((*o, z), (math.cos(a), math.sin(a), 0))


def circle(r, n=32, o=(0.0, 0.0), wide=1.0):
    a = np.arange(n) * 2 * math.pi / n + math.pi / n
    return Polygon(np.column_stack([o[0] + r * wide * np.cos(a), o[1] + r * np.sin(a)]))


def slab(a, b, cut=0.0, o=(0.0, 0.0)):
    """A rectangle of 2a by 2b, its corners cut off."""
    c = [(a - cut, -b), (a, -b + cut), (a, b - cut), (a - cut, b), (-a + cut, b), (-a, b - cut), (-a, -b + cut), (-a + cut, -b)] if cut else [(a, -b), (a, b), (-a, b), (-a, -b)]
    return Polygon(np.array(c) + o)


def _corners(shape):
    c = np.array(shapely.geometry.polygon.orient(shape, 1.0).exterior.coords)[:-1]
    d = np.roll(c, -1, axis=0) - c
    d /= np.hypot(*d.T)[:, None]
    n = np.column_stack([d[:, 1], -d[:, 0]])                    # of each side, outwards
    before = np.roll(n, 1, axis=0)
    return c, n, (n + before) / (1 + (n * before).sum(axis=1))[:, None]


def moulded(m, shape, profile, finish=STONE, top=True, soft=None):
    """A convex ground plan pulled up along a profile [(how far out, height), ...]. soft: the sides are one round wall (found out by itself)."""
    c, n, out = _corners(shape)
    soft = len(c) >= 12 if soft is None else soft
    rings = [np.column_stack([c + out * o, np.full(len(c), float(z))]) for o, z in profile]
    side = np.stack([out / np.linalg.norm(out, axis=1)[:, None], np.roll(out / np.linalg.norm(out, axis=1)[:, None], -1, axis=0)], axis=1) if soft else np.stack([n, n], axis=1)
    for (a, (oa, za)), (b, (ob, zb)) in zip(zip(rings, profile), zip(rings[1:], profile[1:])):
        dz, do = zb - za, ob - oa
        l = math.hypot(dz, do)
        if l < 1e-6:
            continue
        q = np.stack([a, np.roll(a, -1, axis=0), np.roll(b, -1, axis=0), b], axis=1)
        k = np.concatenate([side * dz / l, np.full((len(c), 2, 1), -do / l)], axis=2)
        k = k[:, [0, 1, 1, 0]]
        m.add(np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), np.concatenate([k[:, [0, 1, 2]], k[:, [0, 2, 3]]]), finish)
    if top:
        lid(m, Polygon(rings[-1][:, :2]), profile[-1][1], finish)


def lid(m, shape, z, finish=STONE, up=True):
    t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(shape))).reshape(-1, 4, 2)[:, :3]
    m.add(np.concatenate([t, np.full((*t.shape[:2], 1), z)], axis=2), np.tile([0, 0, 1.0 if up else -1.0], (len(t), 1)), finish)


def steps(m, shape, n, high=.16, deep=.36, z=0.0, finish=STONE):
    """n steps around a ground plan, going up to it. Returns the outermost one and the height."""
    for k in range(n):
        moulded(m, shape, [((n - k - 1) * deep, z + k * high - (.9 if not k else 0)), ((n - k - 1) * deep, z + (k + 1) * high)], finish)
    return grown(shape, (n - 1) * deep), z + n * high


def grown(shape, out):
    c, _, o = _corners(shape)
    return Polygon(c + o * out)


def pedestal(m, shape, z0, z1, finish=STONE, out=.2, base=.62, cap=.5, low=None):
    """The usual one: a foot, a block, a cornice."""
    s = out / .2
    moulded(m, shape, [(out, z0 - .9 if low is None else low), (out, z0 + base * .45), (out * .72, z0 + base * .52), (out * .85, z0 + base * .66), (out * .5, z0 + base * .8), (.04 * s, z0 + base * .9), (0, z0 + base),
        (0, z1 - cap), (.05 * s, z1 - cap * .92), (.05 * s, z1 - cap * .8), (out * .6, z1 - cap * .6), (out, z1 - cap * .46), (out, z1 - cap * .14), (out * .8, z1)], finish)


def boards(a, b, o=(0.0, 0.0)):
    """The four sides of a block 2a deep (along u) and 2b wide: (board, half its width)."""
    return [(Frame((o[0] + a * d[0], o[1] + b * d[1], 0), (*d, 0)), b if d[0] else a) for d in ((1, 0), (0, 1), (-1, 0), (0, -1))]


def panel(m, F, half, y0, y1, finish=BRONZE, luck=0, frame=None, deep=.10, step=None, people=True):
    """A relief full of people in a frame."""
    m.block(F, -half, half, y0, y1, -.02, .02, finish)
    m.relief(F, box(-half, y0, half, y1).difference(box(-half + .06, y0 + .06, half - .06, y1 - .06)), .02, .075, finish if frame is None else frame)
    if people:
        first = len(m.f)
        TW.frieze(m, F.moved(z=.02), -half + .06, half - .06, y0 + .07, y1 - .10, deep, step or max((y1 - y0) / 38, .03), 1700 + luck)
        for k in range(first, len(m.f)):
            m.f[k][:] = finish


def field(m, F, half, y0, y1, finish=STONE, bar=.05):
    """A frame around a plain field."""
    m.relief(F, box(-half, y0, half, y1).difference(box(-half + bar, y0 + bar, half - bar, y1 - bar)), -.01, .035, finish)


def words(m, F, lines, y, high=.16, out=0.0, finish=BRONZE, gap=1.7):
    """Lines of letters, the first at the height y, 1 cm before the stone: lettering draws their faces 4 cm ahead of the place it gets, and small ones hung in the air."""
    for k, word in enumerate(lines):
        MC.letters(m, F, word, 0, y - k * high * gap, high, out - .03, finish)


def basin(m, shape, rim=.45, high=.5, water=.34, finish=STONE, low=-.6, inside=None):
    """A stone rim around still water."""
    c, _, o = _corners(shape)
    pool = Polygon(c - o * rim)
    r = rim * .18
    moulded(m, shape, [(r, low), (r, .1), (0, .16), (0, high * .72), (r, high * .84), (r, high - .03), (r - .03, high), (-rim - .04, high), (-rim - .04, high - .08), (-rim, high - .1), (-rim, min(water, 0) - .1)], finish, top=False)
    lid(m, pool if inside is None else pool.difference(inside), water, WATER)
    return pool


def jet(m, a, b, high, r=.03, n=9, spread=1.8):
    """Water from a to b, `high` above the higher of the two."""
    a, b = np.array(a, float), np.array(b, float)
    t = np.linspace(0, 1, n)
    top = max(a[2], b[2]) + high
    # A parabola through both ends with this top.
    p, q = math.sqrt(max(top - a[2], 1e-6)), math.sqrt(max(top - b[2], 1e-6))
    z = top - ((p + q) * t - p) ** 2
    limb(m, np.column_stack([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z]), r * (1 + (spread - 1) * t), SPRAY, 5)


def plume(m, at, high, r=.06, finish=None):
    """A jet that goes straight up and falls back."""
    at = np.array(at, float)
    m.lathe(at, [(r, 0), (r * 1.1, high * .5), (r * 1.7, high * .8), (r * 2.4, high * .93), (r * 1.5, high * .99), (0, high)], 7, SPRAY if finish is None else finish)
    for k in range(6):
        a = k * math.pi / 3 + .4
        e = np.array([math.cos(a), math.sin(a), 0])
        limb(m, [at + e * r * 1.6 + UP * high * .93, at + e * r * 3.6 + UP * high * .82, at + e * r * 5.0 + UP * high * .5, at + e * r * 5.8], (r * .7, r * .7, r * .55, r * .35), SPRAY, 4)


def sheet(m, ring_top, ring_low, folds=1, finish=SPRAY):
    """Water falling from an edge."""
    a, b = np.array(ring_top, float), np.array(ring_low, float)
    q = np.stack([a[:-1], a[1:], b[1:], b[:-1]], axis=1)
    n = np.cross(q[:, 1] - q[:, 0], q[:, 3] - q[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    m.quads(q, n, finish)


def fence(m, points, high=1.1, step=.15, finish=IRON, z=0.0, tips=True, posts=None, rails=(.12, .86), gates=()):
    """An iron railing along a line of points: bars with tips between two rails."""
    p = np.array(points, float)
    for k, (a, b) in enumerate(zip(p[:-1], p[1:])):
        l = np.hypot(*(b - a))
        d = (b - a) / l
        F = Frame((*((a + b) / 2), z), (d[1], -d[0], 0))
        for y in rails:
            m.block(F, -l / 2, l / 2, high * y - .02, high * y + .02, -.02, .02, finish)
        for x in np.arange(-l / 2 + step / 2, l / 2, step):
            m.block(F, x - .011, x + .011, .03, high * (.95 if tips else rails[-1]), -.011, .011, finish)
        if posts is not None:
            m.lathe((*a, z), [(.05, -.1), (.05, high * 1.0), (.075, high * 1.03), (.05, high * 1.08), (0, high * 1.16)], 6, finish)


def around(shape, step=2.0):
    """The outline as points for a railing."""
    c = np.array(shapely.geometry.polygon.orient(shape).exterior.coords)
    return c


def chains(m, points, high=.8, r=.13, finish=STONE, chain=IRON, sag=.28, closed=True):
    """Stone posts with chains hanging between them."""
    p = np.array(points, float)
    for q in p:
        m.lathe((*q, 0), [(r * 1.25, -.4), (r * 1.25, .12), (r, .16), (r * .88, high * .78), (r * 1.1, high * .82), (r * 1.1, high * .9), (r * .5, high), (0, high)], 10, finish)
    for a, b in zip(p, np.roll(p, -1, axis=0) if closed else p[1:]):
        t = np.linspace(0, 1, 9)
        limb(m, np.column_stack([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, high * .84 - sag * 4 * t * (1 - t)]), np.full(9, .02), chain, 4)


def sliced(p, n, way, far):
    """The triangles on the near side of a plane (way @ q < far), cut along it, and a lid over the cut."""
    way = np.array(way, float) / np.linalg.norm(way)
    d = p @ way - far
    ins = d <= 0
    many = ins.sum(axis=1)
    out_p, out_n, edges = [p[many == 3]], [n[many == 3]], []
    for k in (1, 2):
        q = many == k
        first = (ins[q] if k == 1 else ~ins[q]).argmax(axis=1)                               # the corner that is alone on its side
        roll = (first[:, None] + np.arange(3)) % 3
        P, N, D = (np.take_along_axis(a[q], roll if a.ndim == 2 else roll[..., None], axis=1) for a in (p, n, d))
        t = (D[:, :1] / (D[:, :1] - D[:, 1:]))[..., None]
        C, M = P[:, :1] + (P[:, 1:] - P[:, :1]) * t, N[:, :1] + (N[:, 1:] - N[:, :1]) * t
        if k == 1:
            out_p.append(np.concatenate([P[:, :1], C], axis=1))
            out_n.append(np.concatenate([N[:, :1], M], axis=1))
        else:
            for out, X, Y in ((out_p, P, C), (out_n, N, M)):
                out += [np.stack([Y[:, 0], X[:, 1], X[:, 2]], axis=1), np.stack([Y[:, 0], X[:, 2], Y[:, 1]], axis=1)]
        edges.append(C)
    e = np.concatenate(edges)
    u = np.cross(way, (0, 1.0, 0) if abs(way[1]) < .9 else (0, 0, 1.0))
    u /= np.linalg.norm(u)
    v = np.cross(way, u)
    line = np.round(np.stack([e @ u, e @ v], axis=-1), 4)
    line = line[np.abs(line[:, 0] - line[:, 1]).max(axis=1) > 0]
    if len(line):
        faces = shapely.get_parts(shapely.polygonize([shapely.union_all(shapely.linestrings(line))]))
        lid, whole = shapely.union_all([Polygon(f.exterior) for f in faces]), shapely.convex_hull(shapely.multipoints(line.reshape(-1, 2)))
        lid = lid if lid.area > .55 * whole.area else whole                                  # the cloth of some hangs open
        for g in shapely.get_parts(lid):
            t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(g))).reshape(-1, 4, 2)[:, :3]
            q = t[..., :1] * u + t[..., 1:] * v + way * far
            turn = np.einsum("ij,j->i", np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), way) < 0
            q[turn] = q[turn][:, ::-1]
            out_p.append(q)
            out_n.append(np.broadcast_to(way, q.shape))
    return np.concatenate(out_p), np.concatenate(out_n)


def bust(m, F, x, y, z, high, name="coat_stand", finish=BRONZE, flip=False, foot=True):
    """Head and shoulders of one of the statues, cut off as sculptors do: narrower towards the foot. high: from the chest to the top of the head. foot=False: they grow out of something."""
    p, n = figures.shape(name)
    head = p[..., 1].max()
    cut = head - .47
    p = p - [0, cut, 0]
    ok = p[..., 1].max(axis=1) > -.05
    p, n = p[ok], n[ok]
    p, n = sliced(p, n, (0, 0, 1), .22)
    for e in (-1, 1):
        lean, wide = (.62, .145) if foot else (0, .20)
        p, n = sliced(p, n, (e, -lean, 0), wide / np.hypot(1, lean))
    p, n = sliced(p, n, (0, -1, 0), 0)
    s = high / .47
    e = -1 if flip else 1
    put = lambda a: a[..., :1] * e * F.r + a[..., 1:2] * UP + a[..., 2:3] * F.n
    m.add(F.at([x, y], z) + put(p * s), put(n), finish)
    if foot:
        m.lathe(F.at([x, y], z + .02 * s), [(.10 * s, -.24 * s), (.13 * s, -.2 * s), (.06 * s, -.12 * s), (.07 * s, -.05 * s), (.115 * s, -.02 * s), (.115 * s, -.005 * s), (0, 0)], 12, finish, wide=(1, 1))


def vase(m, at, high, finish=STONE, flowers=None):
    h = high
    at = np.array(at, float)
    m.lathe(at, [(.2 * h, 0), (.2 * h, .05 * h), (.09 * h, .12 * h), (.08 * h, .2 * h), (.2 * h, .3 * h), (.31 * h, .48 * h), (.3 * h, .66 * h), (.23 * h, .8 * h), (.25 * h, .88 * h), (.36 * h, .97 * h), (.34 * h, 1.0 * h), (.2 * h, .94 * h), (0, .93 * h)], 14, finish)
    if flowers is not None:
        a = np.arange(9) * 2.4
        r = .24 * h * np.sqrt((np.arange(9) + .5) / 9)
        m.buds(at + np.column_stack([r * np.cos(a), r * np.sin(a), np.full(9, 1.08 * h) - r * .4]), (.16 * h, .16 * h, .17 * h), flowers)


def lion_head(m, F, x, y, z, high, finish=BRONZE, water=None):
    """A mask that spouts. water: how far below the water lies, and how far out it falls."""
    first = len(m.f)
    m.lathe(F.at([x, y - .42 * high], z + .05 * high), [(.2 * high, 0), (.46 * high, .16 * high), (.55 * high, .45 * high), (.46 * high, .78 * high), (.2 * high, .98 * high), (0, high)], 12, finish, wide=(1, 1))
    m.buds(F.at([x, y - .10 * high], z + .5 * high), (.2 * high, .2 * high, .2 * high), finish)
    m.buds(F.at([[x - .18 * high, y + .12 * high], [x + .18 * high, y + .12 * high]], z + .48 * high), (.08 * high, .08 * high, .07 * high), finish)
    if water:
        p = F.at([x, y - .15 * high], z + .62 * high)
        jet(m, p, p + F.n * water[1] - UP * water[0], .02, .022, 7, 1.6)
    return first


def boulder(m, shape, high, finish, luck=0, rough=.22, n=5):
    """A rough block of rock on a ground plan."""
    r = np.random.default_rng(luck)
    c = np.array(shapely.geometry.polygon.orient(shapely.segmentize(shape, 1.0)).exterior.coords)[:-1]
    middle = c.mean(axis=0)
    rings = []
    for k in range(n + 1):
        t = k / n
        s = 1 - .28 * t ** 1.6 + r.uniform(-rough, rough, len(c)) * .35
        rings.append(np.column_stack([middle + (c - middle) * s[:, None], np.full(len(c), high * t) + (r.uniform(-.12, .12, len(c)) * high / n if 0 < k < n else 0) - (.6 if not k else 0)]))
    for a, b in zip(rings[:-1], rings[1:]):
        a2, b2 = np.roll(a, -1, axis=0), np.roll(b, -1, axis=0)
        for t in (np.stack([a, a2, b2], axis=1), np.stack([a, b2, b], axis=1)):
            k = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
            m.add(t, k / np.maximum(np.linalg.norm(k, axis=1), 1e-9)[:, None], finish)
    lid(m, Polygon(rings[-1][:, :2]).buffer(0), high, finish)


def tall(name, high):
    """What `high` a figure needs to be this tall itself, with all it holds up."""
    return high * figures.TALL / np.ptp(figures.shape(name, "light")[0][..., 1])


def group(m, F, rows, finish=BRONZE, z=0.0):
    """Several figures: (name, x, y, z, high, turn[, flip])."""
    for name, x, y, out, high, turn, *more in rows:
        figures.put(m, F, name, x, y, z + out, high, finish, turn=turn, flip=bool(more and more[0]))


# --- For fountains -------------------------------------------------------------------------------------------------------------------

def half(r, n=18, back=0.0, wide=1.0):
    """Half a disc on the side of u, its straight side at -back."""
    a = np.linspace(-math.pi / 2, math.pi / 2, n)
    return Polygon([(-back, -r * wide), *list(zip(r * np.cos(a), r * wide * np.sin(a)))[1:-1], (-back, r * wide)] if back else list(zip(r * np.cos(a), r * wide * np.sin(a))))


def rim_of(shape, front=None):
    """The outline as points; front: only where u is larger."""
    c = np.array(shapely.geometry.polygon.orient(shape).exterior.coords)
    return c if front is None else c[c[:, 0] > front]


def bowl(m, at, r, high, z, foot, finish=STONE, lip=.12, n=36, water=True, ribs=0):
    """A round bowl: its edge at the height z, `high` deep, on a foot of the radius foot."""
    at = np.array([*at[:2], 0.0])
    m.lathe(at, [(foot, z - high), (foot * 1.25, z - high * .92), (r * .62, z - high * .62), (r * .88, z - high * .30), (r * .97, z - lip * 1.6), (r, z - lip), (r, z - .02), (r - .05, z), (r - lip * 1.6, z), (r - lip * 1.8, z - .1)], n, finish)
    if ribs:                                                                                          # carved leaves below the edge
        a = np.arange(ribs) * 2 * math.pi / ribs
        m.buds(at + np.column_stack([r * .80 * np.cos(a), r * .80 * np.sin(a), np.full(ribs, z - high * .42)]), (r * 1.4 / ribs, r * 1.4 / ribs, high * .22), finish)
    if water:
        lid(m, circle(r - lip * 1.7, n, tuple(at[:2])), z - .05, WATER)


def curtain(m, r, z0, z1, o=(0.0, 0.0), out=.12, share=.55, n=48, luck=0):
    """Water that falls over the edge of a round bowl, in strips with gaps."""
    k = np.random.default_rng(luck + int(r * 10))
    n = int(n * 1.5)
    a = (np.arange(n) + k.uniform(-.42, .42, n)) * 2 * math.pi / n
    w = math.pi / n * share * k.uniform(.25, 1.5, n)
    e = lambda t, q: np.column_stack([o[0] + q * np.cos(t), o[1] + q * np.sin(t)])
    p = lambda t, q, z: np.column_stack([e(t, q), np.full(n, z)])
    mid = (z0 * .25 + z1 * .75)
    for (q0, a0), (q1, a1) in zip(((r, z1), (r + out * .6, mid)), ((r + out * .6, mid), (r + out, z0))):
        s = np.stack([p(a - w, q0, a0), p(a + w, q0, a0), p(a + w, q1, a1), p(a - w, q1, a1)], axis=1)
        c = np.column_stack([np.cos(a), np.sin(a), np.zeros(n)])
        m.quads(s, c, SPRAY)
        m.quads(s[:, ::-1], -c, SPRAY)


def alcove(m, F, x, y, w, high, z=0.0, finish=STONE, n=12):
    """The inside of a round niche with half a dome. Returns the hole."""
    from churches import round_top
    r, top = w / 2, y + high - w / 2
    a = np.linspace(0, math.pi, n + 1)
    c, s = np.cos(a), np.sin(a)
    levels = [(y, r, 0.0), (top, r, 0.0), *((top + r * math.sin(b), r * math.cos(b), b) for b in np.linspace(0, math.pi / 2, 6)[1:])]
    for (y0, r0, b0), (y1, r1, b1) in zip(levels[:-1], levels[1:]):
        p = lambda q, h: F.at(np.column_stack([x + q * c, np.full(n + 1, h)]), z - q * s)
        k = lambda b: -(c[:, None] * math.cos(b)) * F.r + (s[:, None] * math.cos(b)) * F.n - math.sin(b) * UP
        A, B, na, nb = p(r0, y0), p(r1, y1), k(b0), k(b1)
        m.quads(np.stack([A[1:], A[:-1], B[:-1], B[1:]], axis=1), np.stack([na[1:], na[:-1], nb[:-1], nb[1:]], axis=1), finish)
    lid(m, Polygon([*F.at(np.column_stack([x + r * c, np.zeros(n + 1)]), z - r * s)[:, :2]]).buffer(0), F.o[2] + y, finish)
    return round_top(w, high, x, y, n // 2)


def ellipsoid(m, at, size, finish=BRONZE, n=10):
    """A smooth lump."""
    t = np.linspace(-math.pi / 2, math.pi / 2, 7)
    m.lathe(np.array(at, float), [(math.cos(k), size[2] * math.sin(k)) for k in t], n, finish, wide=(size[0], size[1]))


def sphinx(m, F, x, y, z, long, finish=STONE, water=None):
    """A lying lion with the head of a woman. x, y, z: under its middle. water: like lion_head."""
    s = long / 2.4
    p = lambda *q: np.array([F.at([x + a * s, y + b * s], z + c * s) for a, b, c in q])
    limb(m, p((0, .40, -1.05), (0, .46, -.6), (0, .46, 0), (0, .55, .36), (0, .84, .50)), np.array([.26, .34, .32, .35, .27]) * s, finish, 12)
    for e in (-1, 1):
        limb(m, p((e * .22, .34, .35), (e * .22, .13, .55), (e * .22, .12, .95), (e * .22, .10, 1.18)), np.array([.17, .13, .12, .13]) * s, finish, 8)
        limb(m, p((e * .24, .42, -.95), (e * .32, .40, -.55), (e * .34, .14, -.35), (e * .34, .10, .02)), np.array([.20, .27, .13, .10]) * s, finish, 9)
    limb(m, p((0, .35, -1.15), (.25, .12, -1.25), (.42, .08, -.9), (.44, .10, -.5)), np.array([.07, .06, .05, .08]) * s, finish, 6)
    bust(m, F, x, y + .68 * s, z + .50 * s, .78 * s, "gown_rest", finish, foot=False)
    for e in (-1, 1):                                                                                 # the cloth beside her face
        limb(m, p((e * .10, 1.40, .50), (e * .19, 1.18, .50), (e * .20, .88, .62)), np.array([.09, .10, .07]) * s, finish, 7)
    if water:
        a = p((0, 1.13, .72))[0]
        jet(m, a, a + F.n * water[1] - UP * water[0], .03, .025, 7, 1.6)


def turtle(m, at, angle, long, finish=BRONZE):
    """It swims along a direction (degrees), its head up."""
    F, s = turned(angle, at[:2], at[2]), long / 1.2
    t = np.linspace(0, math.pi / 2, 5)
    m.lathe(F.at([0, .05 * s], 0), [(math.cos(k) * 1.0, .26 * s * math.sin(k)) for k in t], 12, finish, wide=(.46 * s, .36 * s), along=F.r)
    limb(m, F.at([[0, .12 * s], [0, .22 * s], [0, .34 * s]], np.array([.36, .52, .64]) * s), np.array([.10, .09, .10]) * s, finish, 7)
    for e in (-1, 1):
        for a, b in ((.30, .62), (-.25, -.50)):
            limb(m, F.at([[e * .25 * s, .10 * s], [e * .52 * s, .06 * s]], np.array([a, b]) * s), np.array([.10, .05]) * s, finish, 5)


def dolphin(m, F, x, y, z, high, finish=BRONZE, n=9):
    """The dolphin of the sculptors: a big head below, its tail curled up."""
    s = high
    pts = F.at([[x, y + .16 * s], [x, y + .17 * s], [x, y + .24 * s], [x, y + .45 * s], [x, y + .68 * s], [x, y + .88 * s]], z + np.array([.42, .22, -.02, -.16, -.10, .06]) * s)
    limb(m, pts, np.array([.07, .16, .19, .14, .08, .035]) * s, finish, n)
    for e in (-1, 1):
        limb(m, F.at([[x, y + .88 * s], [x + e * .12 * s, y + .98 * s], [x + e * .22 * s, y + .94 * s]], z + np.array([.06, .10, .16]) * s), np.array([.035, .05, .012]) * s, finish, 5)
        limb(m, F.at([[x + e * .14 * s, y + .22 * s], [x + e * .30 * s, y + .14 * s]], z + np.array([.02, -.06]) * s), np.array([.06, .015]) * s, finish, 5)
    m.buds(F.at([[x - .12 * s, y + .27 * s], [x + .12 * s, y + .27 * s]], z + .22 * s), (.035 * s, .035 * s, .035 * s), finish)


def wing(m, F, x, y, z, high, side, finish=BRONZE, turn=35):
    """A spread wing: feathers fanned out from the shoulder, seen from both sides."""
    for k in range(9):
        a = math.radians(turn + 12 * k)
        l = high * (1.0 - .055 * k)
        o = np.array([x + side * .02 * k * high, y + .14 * high - .03 * k * high])
        d = np.array([side * math.sin(a), math.cos(a)])
        q = np.array([d[1], -d[0]]) * side
        w = .085 * high
        m.relief(F.moved(z=z - .012 * k * high), Polygon([o - q * w * .5, o + q * w * .5, o + d * l * .8 + q * w, o + d * l, o + d * l * .8 - q * w * .6]).buffer(0), -.02, .02, finish, back=True)


def rocks(m, places, finish=STONE, luck=0):
    """Rough blocks: (u, v, z, radius, height) each."""
    for k, (u, v, z, r, h) in enumerate(places):
        g = np.random.default_rng(luck + k)
        a = np.sort(g.uniform(0, 2 * math.pi, 7) * .35 + np.arange(7) * 2 * math.pi / 7 * .65 + .3 * k)
        c = np.column_stack([np.cos(a), np.sin(a)]) * r * g.uniform(.8, 1.12, 7)[:, None]
        rings = [np.column_stack([c * s + [u, v], np.full(7, z + h * t) + g.uniform(-.06, .06, 7) * h]) for s, t in ((1, 0), (1.05, .4), (.86, .8), (.5, 1))]
        for A, B in zip(rings[:-1], rings[1:]):
            A2, B2 = np.roll(A, -1, axis=0), np.roll(B, -1, axis=0)
            for t in (np.stack([A, A2, B2], axis=1), np.stack([A, B2, B], axis=1)):
                n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
                m.add(t, n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None], finish)
        T = rings[-1]
        t = np.stack([np.repeat(T[:1], 5, axis=0), T[1:-1], T[2:]], axis=1)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        m.add(t, n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None], finish)


def falls(m, F, x0, x1, y0, y1, z, luck=0, share=.62):
    """Water that falls over a straight edge, in strips with gaps, seen from the front."""
    r = np.random.default_rng(luck + int(abs(x0 * 7 + y1 * 31) * 10))
    n = max(int((x1 - x0) / .11), 3)
    x = np.linspace(x0, x1, n + 1)
    w = (x1 - x0) / n / 2 * share * r.uniform(.4, 1.5, n)
    c = (x[:-1] + x[1:]) / 2
    q = np.array([[(a - b, y0), (a + b, y0), (a + b * .7, y1), (a - b * .7, y1)] for a, b in zip(c, w)])
    m.quads(F.at(q, np.tile([z + .06, z + .06, z, z], (n, 1))), np.tile(F.n, (n, 1)), SPRAY)
