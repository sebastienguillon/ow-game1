"""The two glass roofs of Guimard's that are left over stairs of the métro: at Abbesses, open below (it stood at the Hôtel de Ville until 1974), and at the Porte Dauphine, closed by panels of
orange lava. The stairs, the kerb and the sign belong to metro_entrances.py; this is what stands on the kerb.

Local coordinates: u down the stairs, v to the left of whoever goes down, w up from the street.
"""
import math

import numpy as np

import metro_entrances as MM
import palaces as PA
import monuments
from notre_dame import UP

VERDURE, LAVA, FROST = 38, 39, 40            # green iron; enamelled lava; wired glass that lets the light through
REACH = 700.0
HEIGHTS = {"metro_abbesses": ("a", 81.79), "metro_dauphine": ("b", 46.40)}        # which kind in metro_entrances.txt, and the street at the mouth (m above the sea)
PLACES = {}
for _name, (_kind, _z) in HEIGHTS.items():
    _e = next(e for e in MM.everyone() if e.kind == _kind)
    PLACES[_name] = (_e.o[0], _e.o[1], math.degrees(math.atan2(_e.d[1], _e.d[0])), _z, ())


def limb(m, points, radii, finish, n):
    monuments.limb(m, points, np.broadcast_to(np.asarray(radii, float), len(points)), finish, n)


def sheet(m, rows, finish, thick=.012):
    """Glass or a panel through a grid of points, seen from both sides."""
    p = np.asarray(rows, float)
    q = np.stack([p[:-1, :-1], p[:-1, 1:], p[1:, 1:], p[1:, :-1]], axis=2).reshape(-1, 4, 3)
    n = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    m.quads(q + n[:, None] * thick / 2, n, finish)
    m.quads(q - n[:, None] * thick / 2, -n, finish)


def fan(m, half, foot, inner, outer, forward, wings, count=15, rim=False):
    """The hood over the mouth: glass that spreads from an arch like the wings of a dragonfly. half: of the arch; inner, outer: how far both rise;
    forward: how far it leans out over the street; wings: how much wider it is than the arch."""
    t = np.linspace(-.10, math.pi + .10, count)
    a = np.column_stack([np.full(count, .10), half * np.cos(t), foot + inner * np.maximum(np.sin(t), -.05)])
    b = np.column_stack([.0 - forward * (.35 + .65 * np.maximum(np.sin(t), 0)), (half + wings) * np.cos(t), foot + .12 + outer * np.sin(t)])
    for k in range(count - 1):
        s = np.linspace(0, 1, 4)
        edge = a[k] * (1 - s[:, None]) + a[k + 1] * s[:, None]
        far = b[k] * (1 - s[:, None]) + b[k + 1] * s[:, None]
        far = far + (far - edge) * (.05 * np.sin(math.pi * s))[:, None] * (0 if rim else 1)                       # every pane ends in a bow
        sheet(m, [edge, (edge + far) / 2 + [0, 0, .05], far], FROST)
    for p, q in zip(a, b):
        limb(m, [p, (p + q) / 2 + [0, 0, .06], q + (q - p) * (.0 if rim else .07)], [.030, .024, .017], VERDURE, 5)
        if not rim:
            m.buds(q + (q - p) * .08, (.030, .030, .045), VERDURE)
    limb(m, a, .045, VERDURE, 6)
    if rim:
        limb(m, b, .040, VERDURE, 6)
        top = b[count // 2]                                                    # the ornament over the middle
        limb(m, [top + [0, -.42, -.04], top + [-.03, -.22, .10], top + [-.05, 0, .16], top + [-.03, .22, .10], top + [0, .42, -.04]], [.02, .035, .05, .035, .02], VERDURE, 5)
        m.buds(top + [-.06, 0, .17], (.05, .14, .07), VERDURE)
    limb(m, [a[0], [.10, 0, foot - .10], a[-1]], .038, VERDURE, 6)            # the bar behind the sign
    for s in (-.55, 0, .55):
        limb(m, [[.10, s * half, foot - .08], [.10, s * half * 1.02, foot + inner * math.sqrt(1 - (s * 1.02) ** 2)]], .016, VERDURE, 4)
    lower = np.array([[.10, half * math.cos(q), foot - .03 - .06 * math.sin(q)] for q in t[1:-1]])
    sheet(m, [lower, a[1:-1]], FROST)


def post(m, u, v, high, lean, thick=.075):
    """A stem that spreads at the foot and branches under the roof."""
    m.lathe((u, v, 0), [(thick * 2.1, -.05), (thick * 2.0, .34), (thick * 1.5, .48), (thick * 1.1, .80)], 8, VERDURE)
    limb(m, [(u, v, .4), (u, v * 1.0, high * .45), (u, v * 1.005, high * .8), (u, v * lean, high)], [thick * 1.15, thick * .85, thick * .75, thick * .9], VERDURE, 7)
    s = math.copysign(1, v)
    for du, dv, dz in ((.55, 0, .02), (-.45, 0, .04), (0, -.55, .10), (0, .38, .10)):
        limb(m, [(u, v * 1.004, high * .70), (u + du * .35, v + s * dv * .35, high * .86), (u + du, v + s * dv, high + dz)], [.034, .028, .018], VERDURE, 5)


def roof(m, half, u0, u1, middle, edge, over, step, valley):
    """Two sheets of glass on iron ribs. middle, edge: (height at the front, at the back)."""
    count = max(int(round((u1 - u0) / step)), 1)
    u = np.linspace(u0, u1, count + 1)
    w = lambda pair, x: pair[0] + (pair[1] - pair[0]) * (x - u0) / (u1 - u0)
    for s in (-1, 1):
        inside = np.array([[x, 0.0, w(middle, x)] for x in u])
        outside = np.array([[x, s * (half + over), w(edge, x)] for x in u])
        sheet(m, [inside, (inside + outside) / 2 + [0, 0, -.03 if valley else .03], outside], FROST)
        for p, q in zip(inside, outside):
            limb(m, [p + [0, 0, .02], (p + q) / 2 + [0, 0, -.01 if valley else .05], q + (q - p) * .04 + [0, 0, .02]], [.026, .022, .014], VERDURE, 5)
        limb(m, outside, .024, VERDURE, 5)
        at = .5 if valley else .75
        limb(m, inside * (1 - at) + outside * at - [0, 0, .04], .034, VERDURE, 5)
    limb(m, [[u0, 0, middle[0]], [u1, 0, middle[1]]], .055, VERDURE, 6)
    if valley:                                                                 # the gutter in the middle
        for s in (-1, 1):
            m.quads([[[u0, 0, middle[0] - .12], [u1, 0, middle[1] - .12], [u1, s * .16, middle[1] + .02], [u0, s * .16, middle[0] + .02]]], [[0, s * .6, -.8]], VERDURE)


def metro_abbesses(m, plans):
    e = next(e for e in MM.everyone() if e.kind == "a")
    half, long_ = e.wide / 2 - e.thick / 2, e.long
    for u in (.12, long_ - .9):
        for s in (-1, 1):
            post(m, u, s * half, 3.0 if u < 1 else 2.9, 1.02)
    fan(m, half + .05, 3.02, .55, 1.15, .95, .42, 17, rim=True)
    roof(m, half, .15, long_ - .15, (3.55, 3.25), (3.12, 2.92), .42, .52, False)
    return PA.shapely.Polygon()


def metro_dauphine(m, plans):
    e = next(e for e in MM.everyone() if e.kind == "b")
    half, long_ = e.wide / 2 - e.thick / 2, e.long
    count = int(round((long_ - .3) / 1.02))
    for s in (-1, 1):
        post(m, .12, s * half, 3.1, 1.02, .085)
        walls(m, [(u, s * (half + .10 * math.sin(math.pi * min(u / 3, 1) / 2))) for u in np.linspace(.12, long_ - .12, count + 1)], s)
    walls(m, [(long_ - .12, v) for v in np.linspace(half + .10, -half - .10, 5)], 1)
    fan(m, half + .02, 3.05, 1.05, 1.75, .85, .95, 16)
    roof(m, half, .2, long_ + .35, (3.35, 3.05), (3.75, 3.55), .75, .52, True)
    return PA.shapely.Polygon()


def walls(m, at, outward):
    """Panels between stems: orange lava inside, pale outside, glass above. outward: on which side the street is, looking along the points (1: to the left)."""
    at = np.array(at, float)
    n = len(at)
    for k, (u, v) in enumerate(at):
        limb(m, [(u, v, .30), (u, v, 1.95), (u, v, 2.45), (u, v, 3.15)], [.055, .036, .030, .034], VERDURE, 6)
        for z in (2.62, 2.80):
            d = at[min(k + 1, n - 1)] - at[max(k - 1, 0)]
            d = d / np.hypot(*d) * .22
            for w in (-1, 1):
                if 0 <= k + w < n:
                    limb(m, [(u, v, z), (*(np.array([u, v]) + d * w * .6), z + .20), (*(np.array([u, v]) + d * w * 1.6), z + .26)], [.016, .013, .009], VERDURE, 4)
    for a, b in zip(at[:-1], at[1:]):
        d = b - a
        long_ = np.hypot(*d)
        d /= long_
        o = np.array([-d[1], d[0]]) * outward
        p = lambda x, z, out: [*(a + d * x + o * out), z]
        # A panel with a rounded head, on both sides.
        x = np.linspace(.09, long_ - .09, 9)
        top = 1.92 - .16 * np.abs(np.linspace(-1, 1, 9)) ** 3
        for out, finish, way in ((-.018, LAVA, -1), (.018, FROST, 1)):
            q = [[p(x0, .42, out), p(x1, .42, out), p(x1, t1, out), p(x0, t0, out)] for x0, x1, t0, t1 in zip(x[:-1], x[1:], top[:-1], top[1:])]
            m.quads(q, np.tile([*(o * way), 0.0], (len(q), 1)), finish)
            limb(m, [p(x[0], .42, out), *[p(x0, t0, out) for x0, t0 in zip(x, top)], p(x[-1], .42, out)], .013, VERDURE, 4)
        for z0, z1, r in ((.36, .42, .022), (2.0, 2.0, .028), (3.12, 3.12, .032)):
            limb(m, [p(0, z1, 0), p(long_, z1, 0)], r, VERDURE, 5)
        for way in (-1, 1):
            m.quads([[p(.04, 2.03, .006 * way), p(long_ - .04, 2.03, .006 * way), p(long_ - .04, 3.10, .006 * way), p(.04, 3.10, .006 * way)]], [[*(o * way), 0.0]], FROST)
        for x0 in np.linspace(0, long_, 5)[1:-1]:
            limb(m, [p(x0, 2.0, 0), p(x0, 3.12, 0)], .010, VERDURE, 4)
        m.quads([[p(0, .30, w * .02), p(long_, .30, w * .02), p(long_, .42, w * .02), p(0, .42, w * .02)] for w in (-1, 1)], [[*(o * w), 0.0] for w in (-1, 1)], VERDURE)


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], globals()[name], homes, survey, part)
