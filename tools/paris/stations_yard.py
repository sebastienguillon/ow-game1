"""Fire stations behind a gateway, where one drives through the house into a yard, for bake.py. The tools and the garage come from the other scripts.

Rousseau (21 rue du Jour and 70 rue Jean-Jacques-Rousseau, 1st): E. Perronne, 1895 to 1897. The engines leave through two gateways on rue du Jour. The third is a passage into the yard, and a second passage
leads on to rue Jean-Jacques-Rousseau. A ship's prow stands over both. Around the yard: the wing of the men with its open stairs, the wing of the officers, a low row of sheds under a terrace. Measured in the
street survey, the laser scan, the photos the Union Photographique took when it was new and photos of 2019.
Local coordinates as in fire_stations.py: u along the street to the right of whoever looks at the front, v away from the street, z up from the floor of the garage.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import fire_stations as FS
import louvre as LV
from churches import SLATE, TILE, between, plane, round_top
from fire_stations import GATE_GREEN, chimney, segment
from louvre import CLAY, PAINT
from monuments import lettering
from monuments_east import BRICK
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, Frame, disc, wall
from palaces import placed
from stations_brick import courses
from stations_stone import fan, over_gates, panes, party, rect, tall_window, there, upright, zinc_dormer


# --- Tools --------------------------------------------------------------------------------------------------------------------

def tunnel(m, u0, u1, v0, v1, top, base=0.0):
    """The walls and the ceiling of a passage along v."""
    for u, s in ((u0, 1), (u1, -1)):
        G = Frame((u, (v0 + v1) / 2, base), (s, 0, 0))
        l = (v1 - v0) / 2
        m.relief(G, box(-l, -.6, l, top), 0, 0, PAINT, sides=False)
        m.block(G, -l, l, -.6, 1.3, 0, .05)
        m.block(G, -l, l, top - .35, top - .2, 0, .08)
        n = max(int(2 * l / 3.2), 1)
        for i in range(n + 1):
            x = -l + .25 + i * (2 * l - .5) / n
            m.block(G, x - .25, x + .25, 1.3, top - .35, 0, .04)
    m.quads([[(u0, v0, base + top), (u1, v0, base + top), (u1, v1, base + top), (u0, v1, base + top)]], [-UP], PAINT)
    for v in np.arange(v0 + 2.5, v1 - 1, 4.5):
        m.lathe(((u0 + u1) / 2, v, base), [(.0, top - .75), (.13, top - .7), (.16, top - .45), (.05, top - .35), (.02, top)], 8, PAINT)


def arched_gate(m, F, x, w, spring, rise, state, finish=GATE_GREEN, n=4, z=0.0):
    """A gateway under a flat arch: shut, open (its leaves folded back inside) or free. The light in the arch stays. Returns the hole."""
    hole = segment(w, spring + rise, rise, x, 0, 10)
    leaf, top = w / n, spring - .12
    if state != "free":
        m.block(F, x - w / 2, x + w / 2, top, top + .16, z - .5, z - .36, finish)
        light = hole.intersection(rect(x - w, x + w, top + .16, 99))
        m.relief(F, light, z - .46, z - .455, GLASS, sides=False)
        m.relief(F, shapely.union_all([light.difference(light.buffer(-.05)), *[rect(x + d * w - .02, x + d * w + .02, 0, 99) for d in np.arange(-.375, .4, .125)]]).intersection(light), z - .455, z - .42, finish)

    def one(G, c, k):
        m.relief(G, rect(c - leaf / 2 + .01, c + leaf / 2 - .01, .04, top), k - .05, k, finish, back=True)
        panes(m, G, c - leaf / 2 + .1, c + leaf / 2 - .1, top * .54, top - .14, 2, 3, k, .035, finish)
        for y0, y1 in ((.2, top * .24), (top * .28, top * .5)):
            q = rect(c - leaf / 2 + .1, c + leaf / 2 - .1, y0, y1)
            m.relief(G, q.difference(q.buffer(-.05, join_style="mitre")), k, k + .03, finish)
    if state == "shut":
        m.relief(F, hole, z - .52, z - .51, DARK, sides=False)
        for i in range(n):
            one(F, x - w / 2 + (i + .5) * leaf, z - .42)
    elif state == "open":
        for s in (-1, 1):
            for k in range(n // 2):
                one(Frame(F.at([x + s * (w / 2 + .07 + k * .07), 0], z - .84 - leaf / 2), -s * F.r), 0, 0)
    return hole


def chips(m, F, p, luck, z):
    """What the mason's point left standing on rough stone, around these places."""
    out = []
    for q in p:
        a = np.sort(luck.uniform(0, 2 * math.pi, 5))
        out.append(Polygon(q + np.column_stack([np.cos(a), np.sin(a) * .6]) * luck.uniform(.05, .13, (5, 1))).convex_hull)
    m.relief(F, shapely.union_all(out, grid_size=1e-4), z - .005, z + .022)


def prow(m, F, x, y, z=0.0):
    """The ship of Paris as the key of an arch: its bow, two towers and a bird's head under a helmet."""
    c = F.at([x, 0], z + .10)
    m.lathe(c, [(.03, y - .95), (.22, y - .80), (.38, y - .5), (.50, y - .1), (.56, y + .22), (.60, y + .26), (.58, y + .34), (.40, y + .36)], 12, STONE)
    for h in (-.35, 0):
        m.lathe(c, [(.44 + h * .25 + .04, y + h), (.47 + h * .25 + .05, y + h + .05)], 12, STONE)
    m.relief(F.cut(x), Polygon([(z + .3, y - .85), (z + .72, y + .1), (z + .78, y + .42), (z + .55, y + .40), (z + .3, y + .2)]), -.05, .05)
    for s in (-1, 1):
        m.lathe(F.at([x + s * .42, 0], z + .2), [(.13, y + .3), (.13, y + .68), (.17, y + .72), (.17, y + .82), (.12, y + .84), (0, y + .9)], 9, STONE)
        m.buds(F.at([[x + s * (.62 + i * .07), y - .55 + i * .2] for i in range(5)], z + .08), (.10, .12, .10))
    m.lathe(F.at([x, 0], z + .36), [(.24, y + .3), (.17, y + .6), (.13, y + .82), (.15, y + .95), (.21, y + 1.02), (.15, y + 1.08), (.10, y + 1.2), (0, y + 1.25)], 10, STONE)


def console(m, F, x, low, high, w=.42, z=0.0):
    """The key of an arch in the shape of a bracket."""
    h = high - low
    m.relief(F.cut(x), Polygon([(z, low), (z + .12, low + .02), (z + .16, low + h * .4), (z + .36, low + h * .75), (z + .42, high), (z, high)]), -w / 2, w / 2)
    for s in (-1, 0, 1):
        m.relief(F.cut(x + s * w * .3), Polygon([(z + .1, low + .05), (z + .19, low + h * .4), (z + .40, low + h * .75), (z + .1, low + h * .75)]), -.03, .03)


def quoins(m, F, x, y0, y1, s, out=.03, z=0.0, wide=(.52, .30), row=.42):
    n = max(int(round((y1 - y0) / row)), 1)
    h = (y1 - y0) / n
    for i in range(n):
        m.block(F, *sorted((x, x + s * wide[i % 2])), y0 + i * h + .008, y0 + (i + 1) * h - .008, z - .01, z + out)


def balusters(m, F, x0, x1, y, high=.95, z=0.0, back=True):
    """A balustrade of stone, .3 m thick, with a post every 3 m."""
    m.block(F, x0, x1, y, y + .15, z - .3, z)
    m.block(F, x0 - .03, x1 + .03, y + high - .16, y + high, z - .34, z + .04)
    if back:
        B = Frame(F.at([0, 0], z - .3), -F.n)
        m.block(B, -x1, -x0, y, y + .15, -.02, 0)
        m.block(B, -x1, -x0, y + high - .16, y + high, -.02, .04)
    n = max(int(round((x1 - x0) / 3.0)), 1)
    for i in range(n + 1):
        x = x0 + i * (x1 - x0) / n
        m.block(F, max(x - .2, x0), min(x + .2, x1), y + .1, y + high - .1, z - .3, z + .01)
        if back:
            m.block(B, -min(x + .2, x1), -max(x - .2, x0), y + .1, y + high - .1, -.02, .01)
        if i < n:
            for t in np.arange(x + .38, x + (x1 - x0) / n - .25, .26):
                m.lathe(F.at([t, 0], z - .15), [(.07, y + .15), (.10, y + .32), (.045, y + .58), (.075, y + high - .16)], 6, STONE)


# --- Caserne Rousseau ---------------------------------------------------------------------------------------------------------

ROUSSEAU = (651936.6, 6862853.98, 37.46, 33.70, ("0000000245185532", "0000000245185527", "0000000245185528", "0000000245185526"))
W, SPRING, RISE = 2.86, 4.65, .55
WAY, GATES = -4.11, (2.43, 10.35)           # the passage, and the gateways of the garage
THIN, HALL = .8, 17.95                      # the walls, and how deep the house on rue du Jour is
ROOM = (.1, .8, 12.9, 11.4)
CEILING = 5.5
OUT = 8.0                                   # the passage to rue Jean-Jacques-Rousseau
NORTH = (52.6, 63.35)
EAST, WING = 13.5, (38.0, 52.6)             # the officers' wing
MEN = (-3.3, 30.5, 2.5, 42.8)               # the wing of the men
RISEN = .55                                 # how much higher the far end of the yard lies


def upper_windows(m, F, groups, z=0.0):
    """Two floors of large windows with small panes, with tiles of baked clay below them. groups: (middle, how many, width, distance)."""
    holes = []
    for c, n, w, d in groups:
        for i in range(n):
            x = c + (i - (n - 1) / 2) * d
            low, high = rect(x - w / 2, x + w / 2, 7.7, 10.44), segment(w, 2.95, .28, x, 11.85, 8)
            holes += [low, high]
            for q, y0, light, top in ((low, 7.7, 9.7, 10.44), (high, 11.85, 13.75, 14.8)):
                k = 4 if w > 1.5 else 2
                bars = [q.difference(q.buffer(-.07, join_style="mitre")), rect(x - .05, x + .05, y0, top), rect(x - w, x + w, light - .05, light + .05)]
                bars += [rect(x - w / 2 + w * t / (2 * k) - .014, x - w / 2 + w * t / (2 * k) + .014, y0, top) for t in range(1, 2 * k, 2 if k == 2 else 1)]
                bars += [rect(x - w, x + w, y0 + (light - y0) * t / 4 - .014, y0 + (light - y0) * t / 4 + .014) for t in (1, 2, 3)]
                m.relief(F, shapely.union_all(bars).intersection(q), z - .36, z - .31, PAINT)
                m.relief(F, q, z - .37, z - .36, GLASS, sides=False)
            for y in (7.05, 11.2):                              # three tiles with a knob in each, and the sill
                holes.append(rect(x - w / 2, x + w / 2, y, y + .5))
                m.relief(F, holes[-1], z - .13, z - .12, CLAY, sides=False)
                t = (w - .16) / 3
                for j in range(3):
                    a = x - w / 2 + j * (t + .08)
                    e = (a + t / 2, y + .25)
                    m.relief(F, shapely.union_all([LineString([(a, y), (a + t, y + .5)]).buffer(.035), LineString([(a, y + .5), (a + t, y)]).buffer(.035), disc(*e, .16, 4).difference(disc(*e, .11, 4))]).intersection(rect(a, a + t, y, y + .5)), z - .12, z - .07, CLAY)
                    m.buds(F.at([e], z - .07), (.06, .06, .05), DARK)
                    if j:
                        m.block(F, a - .08, a, y, y + .5, z - .13, z)
                m.block(F, x - w / 2 - .06, x + w / 2 + .06, y + .5, y + .65, z - .1, z + .07)
            m.relief(F, Polygon([(x - w * .32, 10.6), (x + w * .32, 10.6), (x + w * .26, 10.78), (x - w * .26, 10.78)]), z, z + .06)
            m.block(F, x - .25, x + .25, 14.82, 15.02, z, z + .09)
    return holes


def frieze(m, F, x0, x1, words=None, z=0.0):
    """Small windows between brackets under a wide cornice."""
    n = max(int(round((x1 - x0) / 1.29)), 1)
    d = (x1 - x0) / n
    holes = []
    for i in range(n + 1):
        x = x0 + i * d
        named = words and words[1] - 3.3 < x < words[1] + 3.3
        if not named:
            m.relief(F.cut(min(max(x, x0 + .13), x1 - .13)), Polygon([(z, 15.55), (z + .10, 15.6), (z + .16, 15.95), (z + .42, 16.2), (z + .46, 16.62), (z, 16.62)]), -.13, .13)
        if i < n:
            c = x + d / 2
            if words and abs(c - words[1]) < 3.3:
                continue
            q = rect(c - d / 2 + .22, c + d / 2 - .22, 15.6, 16.3)
            if i % 7 in (2, 3):
                m.relief(F, q.buffer(-.04, join_style="mitre"), z - .02, z + .02, BRICK)
            else:
                holes.append(q)
                m.relief(F, q, z - .25, z - .24, GLASS, sides=False)
                m.relief(F, q.difference(q.buffer(-.05, join_style="mitre")).union(rect(c - .03, c + .03, 15.6, 16.3)), z - .24, z - .2, PAINT)
    if words:
        m.block(F, words[1] - 3.0, words[1] + 3.0, 15.62, 16.32, z - .01, z + .03)
        lettering(m, words[0], words[1], 15.78, z + .034, .36, LEAD, F)
    m.block(F, x0, x1, 15.16, 15.26, z, z + .07)
    m.block(F, x0, x1, 15.26, 15.36, z, z + .12)
    m.ledge(F, x0, x1, 16.6, .55, z, .85)
    return holes


def du_jour(m, F, yard=False):
    """The front on rue du Jour, or the one at the yard: rough stone below, stone around large windows above, with fields of pale brick between them."""
    s = -1 if yard else 1
    x0, x1 = sorted((s * -15.45, s * 15.45))
    holes = []
    for x, state in ((WAY, "free"), *[(g, "shut" if yard else "open") for g in GATES]):
        holes.append(arched_gate(m, F, s * x, W, SPRING, RISE, state))
    if not yard:
        for x, w, y, high in ((-14.25, .62, 1.45, 4.6), (-11.75, 1.5, 1.45, 4.6), (-9.25, 1.5, 1.45, 4.6), (13.72, .72, 2.05, 3.6)):
            holes.append(tall_window(m, F, x, w, y, high, light=True, rail=False, deep=.45))
            if x < 0:                                           # a basket of iron before it
                for t in np.arange(x - w / 2 + .05, x + w / 2, .13):
                    m.lathe(F.at([t, 0], .16), [(.012, y + .05), (.012, y + 2.4)], 4, IRON)
                for h in (.05, 1.2, 2.4):
                    m.block(F, x - w / 2 - .06, x + w / 2 + .06, y + h, y + h + .035, .13, .19, IRON)
        for x in (-12.2, -11.3, -9.7, -8.8):
            m.relief(F, rect(x - .25, x + .25, .35, .62), .10, .105, DARK, sides=False)
    arches = [s * x for x in (WAY, *GATES)]
    frames = [segment(W + .56, SPRING + RISE + .28, RISE + .05, x, 0, 10) for x in arches]
    outer = [segment(W + 2.1, SPRING + RISE + .75, RISE + .25, x, SPRING - .1, 10).intersection(rect(x0, x1, SPRING - .1, 6.1)) for x in arches]
    wall(m, F, 0, rect(x0, x1, -1.5, 6.7), holes, THIN)
    cut = [*holes, *frames, *outer]
    low = rect(x0, x1, -1.2, 1.42).difference(shapely.union_all([*frames, *holes]))
    m.relief(F, low, -.01, .10)
    courses(m, F, x0, x1, 1.45, 6.08, cut, 0.0, .58, .07)
    luck = np.random.default_rng(1897 + yard)
    p = np.column_stack([luck.uniform(x0 + .1, x1 - .1, 900), luck.integers(0, 8, 900) * .579 + 1.45 + luck.uniform(.12, .46, 900)])
    p = p[~shapely.contains_xy(shapely.union_all(cut).buffer(.12), *p.T)]
    chips(m, F, p, luck, .07)
    for x, q in zip(arches, frames):
        m.relief(F, q.difference(shapely.union_all(holes)), 0, .06)
        r = (W * W / 4 + RISE * RISE) / (2 * RISE)
        c = SPRING + RISE - r
        half = math.asin((W / 2 + .1) / r)
        for i in range(8):                                      # the rough stones of the arch
            a, b = (-half + 2 * half * (i + k) / 8 for k in (.02, .98))
            q = Polygon([(x + math.sin(t) * h, c + math.cos(t) * h) for t, h in ((a, r + .30), (b, r + .30), (b, r + 1.02), (a, r + 1.02))])
            m.relief(F, q.intersection(rect(x0, x1, 1.45, 6.1)), 0, .11)
        if x == s * WAY and not yard:
            prow(m, F, x, 6.0, .05)
        else:
            console(m, F, x, SPRING + RISE - .05, 6.1, .46, .05)
        for d in (-1, 1):                                       # posts of iron before the jambs
            m.lathe(F.at([x + d * (W / 2 + .02), 0], .16), [(.17, -.4), (.17, .22), (.10, .30), (.10, .62), (.06, .74), (0, .8)], 9, IRON)
    m.ledge(F, x0, x1, 6.1, .62, 0, .34)
    m.block(F, x0, x1, 6.7, 7.0, -.1, .05)
    # Two floors above it.
    groups = [(s * -14.35, 0, 0, 0), (s * -10.5, 2, 1.36, 2.5), (s * -4.1, 1, 1.45, 0), (s * 2.43, 2, 1.6, 2.48), (s * 10.35, 2, 1.86, 2.55)]
    up = upper_windows(m, F, [g for g in groups if g[1]])
    fields = [sorted((s * a, s * b)) for a, b in ((-15.0, -13.3), (-7.65, -5.4), (-2.75, -.2), (5.1, 7.35), (13.1, 14.9))]
    for x, a in ((s * -14.2, 0), (s * 13.95, 0)):
        for y, high in ((8.35, 1.7), (12.5, 1.75)):
            up.append(tall_window(m, F, x, .62, y, high, rail=False))
            fan(m, F, x, .62, y + high, 0, y + high + .3, 0, 5, .03, .1)
            m.block(F, x - .42, x + .42, y - .13, y, -.1, .08)
    up += frieze(m, F, x0, x1, None if yard else ("SAPEURS POMPIERS", -4.1))
    wall(m, F, 0, rect(x0, x1, 6.6, 16.7), up, .42)
    for a, b in fields:                                         # the brick, with stones reaching into it from both sides
        q = rect(a, b, 7.3, 15.0).difference(shapely.union_all(up))
        m.relief(F, q, .0, .012, PAINT)
        m.relief(F, rect(a, b, 7.22, 7.3), 0, .02, BRICK)
        for x, d in ((a, 1), (b, -1)):
            quoins(m, F, x, 7.3, 15.0, d, .022, 0, (.24, .06))
    for a, b in zip([x0, *sorted(v for f in fields for v in f), x1][::2], [x0, *sorted(v for f in fields for v in f), x1][1::2]):
        if b - a > .3:                                          # the joints of the stones
            for i in range(1, 19):
                y = 7.3 + i * .42
                m.relief(F, rect(a, b, y - .006, y + .006).difference(shapely.union_all(up).buffer(.02)), .001, .003, DARK, sides=False)


def barracks(m, F, x0, x1, bays, ground, top=19.2, pair=False, free=(), deep=.4, low=4.55):
    """A side of the houses at the yard: arches of stone below, three floors of pale brick between bands of stone, and low windows under a wide roof. ground: how the gateways of the ground floor stand
    (one for each bay: "shut", "free" or None), bays: middles of the windows, pair: two narrow windows together."""
    holes = []
    for x, state in zip(bays, ground):
        w = W if state == "free" else 1.9
        if state:
            holes.append(arched_gate(m, F, x, w, low - .75 if state != "free" else SPRING, .45 if state != "free" else RISE, state, n=2 if w < 2 else 4))
            if state != "free":
                console(m, F, x, low - .32, low + .68, .3, .02)
    base = low + .7
    wall(m, F, 0, rect(x0, x1, -1.5, base), holes, THIN if "free" in ground else .5)
    courses(m, F, x0, x1, .85, base - .15, [q.buffer(.16, join_style="mitre") for q in holes], 0, .62, .035)
    m.relief(F, rect(x0, x1, -1.2, .82).difference(shapely.union_all(holes).buffer(.05)) if holes else rect(x0, x1, -1.2, .82), -.01, .07)
    m.ledge(F, x0, x1, base, .32, 0, .22)
    up = []
    step = (top - 1.9 - base) / 4
    for k in range(4):
        y = base + .95 + k * step
        high = min(step - 1.15, 2.2)
        for x in bays:
            for c, w in (((x - .42, .62), (x + .42, .62)) if pair else ((x, 1.1),)):
                q = segment(w, high, .10, c, y, 4)
                up.append(tall_window(m, F, c, w, y, high, rail=not pair))
                fan(m, F, c, w, y + high, 0, y + high + .32, 0, 5, .035, .12)
            half = .85 if pair else .62
            m.block(F, x - half, x + half, y - .15, y, -.1, .09)
        if k:
            m.block(F, x0, x1, y - .55, y - .35, 0, .07)
            m.block(F, x0, x1, y - .35, y - .28, 0, .11)
        for x, d in ((x0, 1), (x1, -1)):
            quoins(m, F, x, y - .25, y + step - .56, d, .025)
    m.ledge(F, x0, x1, top - 1.85, .45, 0, .32)
    for x in bays:                                              # the low windows under the roof
        for c in ((x - .42, x + .42) if pair else (x - .3, x + .3)):
            q = rect(c - .25, c + .25, top - 1.15, top - .3)
            up.append(q)
            m.relief(F, q, -.2, -.19, GLASS, sides=False)
            m.relief(F, q.difference(q.buffer(-.05, join_style="mitre")), -.19, -.16, PAINT)
    wall(m, F, 0, rect(x0, x1, base, top), up, .36, PAINT)


def shut_side(m, p, q, top, low=-1.5, finish=PAINT):
    F, l = between(p, q)
    m.relief(F, box(-l / 2, low, l / 2, top), -.2, 0, finish, sides=False)


def gable_roof(m, u0, u1, v0, v1, eave, ridge, over=.7, finish=TILE, ends=(True, True), base=0.0, up=.55):
    """A roof with its ridge along u, between walls that stand higher than it."""
    c = (v0 + v1) / 2
    s = (ridge - eave) / (c - v0)
    for v, w in ((v0, -1), (v1, 1)):
        e = (v + w * over, base + eave - s * over)
        plane(m, [(u0, *e), (u1, *e), (u1, c, base + ridge), (u0, c, base + ridge)], finish)
        G = Frame((0, v + w * over, base), (0, w, 0))
        k = 1 if G.r[0] > 0 else -1
        m.block(G, *sorted((k * u0, k * u1)), eave - s * over - .16, eave - s * over + .02, -.1, .10, LEAD)
    for u, w, on in ((u0, -1, ends[0]), (u1, 1, ends[1])):
        if on:
            G = Frame((u, c, base), (w, 0, 0))
            h = (v1 - v0) / 2
            m.relief(G, Polygon([(-h, eave - 1.2), (h, eave - 1.2), (h, eave + up), (0, ridge + up), (-h, eave + up)]), -.4, 0, STONE, back=True)


def jj_front(m, F, x0, x1):
    """The officers' house on rue Jean-Jacques-Rousseau: windows behind bars under rough arches, four floors, a cornice full of leaves."""
    gate = -OUT_AT[0]
    bays = [gate - 11.0, gate - 7.4, gate - 3.75, gate, gate + 3.75]
    holes = [arched_gate(m, F, gate, W, 3.95, RISE, "free")]
    luck = np.random.default_rng(70)
    for x in bays:
        if x != gate:
            q = segment(1.25, 3.0, .3, x, 1.3, 6)
            holes.append(q)
            m.relief(F, q, -.4, -.39, GLASS, sides=False)
            m.relief(F, q.difference(q.buffer(-.07)).union(rect(x - .04, x + .04, 1.3, 4.25)).intersection(q), -.39, -.34, PAINT)
            m.relief(F, shapely.union_all([rect(x + d - .013, x + d + .013, 1.3, 4.3) for d in np.arange(-.54, .55, .12)]).intersection(q), -.1, -.075, IRON)
            m.block(F, x - .8, x + .8, 1.14, 1.3, -.1, .12)
            m.relief(F, rect(x - .35, x + .35, .3, .6), .08, .085, DARK, sides=False)
        w = W if x == gate else 1.25
        crown = 4.5 if x == gate else 4.3
        r = (w * w / 4 + .09) / .6 if x != gate else (W * W / 4 + RISE * RISE) / (2 * RISE)
        half = math.asin((w / 2 + .05) / r)
        c = crown - r
        for i in range(7 if x == gate else 5):
            k = 7 if x == gate else 5
            a, b = (-half * 1.15 + 2.3 * half * (i + e) / k for e in (.03, .97))
            q = Polygon([(x + math.sin(t) * h, c + math.cos(t) * h) for t, h in ((a, r + .02), (b, r + .02), (b, r + .72), (a, r + .72))])
            m.relief(F, q.intersection(rect(x0, x1, 0, 5.25)), 0, .10)
        if x == gate:
            prow(m, F, x, 5.15, .05)
        else:
            console(m, F, x, 4.3, 5.2, .32, .06)
            m.buds(F.at([[x, 4.95], [x, 4.75]], .3), (.12, .13, .10))
    ring = [segment((W if x == gate else 1.25) + 1.3, 1.3, .5, x, 3.95, 6) for x in bays]
    wall(m, F, 0, rect(x0, x1, -1.5, 5.5), holes, THIN)
    m.relief(F, rect(x0, x1, -1.2, 1.1).difference(shapely.union_all(holes)), -.01, .08)
    courses(m, F, x0, x1, 1.15, 5.2, [*[q.buffer(.12) for q in holes], *ring], 0, .5, .07)
    for x in [(a + b) / 2 for a, b in zip(bays[:-1], bays[1:])]:                    # shells and leaves between the arches
        m.relief(F, disc(x, 4.85, .3, 6), .05, .14)
        m.buds(F.at([[x + d * .17, 4.85 + .1 * math.sin(d * 2)] for d in range(-5, 6)], np.full(11, .13)), (.10, .10, .07))
    m.ledge(F, x0, x1, 5.25, .4, 0, .42)
    up = []
    floors = ((5.95, 2.65, 0), (9.65, 2.35, .16), (12.75, 2.25, .16))
    for k, (y, high, rise) in enumerate(floors):
        for x in bays:
            up.append(FS.window(m, F, x, 1.2, y, high, rise, 0, 2, sill=True, key=False))
            FS.balcony(m, F, x, 1.2, y - .02)
            for d in (-1, 1):
                quoins(m, F, x + d * .6, y, y + high - rise, d, .05, 0, (.42, .26), .40)
            if rise:
                q = segment(1.9, high + .32 - rise * .3, rise + .1, x, y, 6).difference(segment(1.2, high, rise, x, y, 6)).intersection(rect(x - 2, x + 2, y + high - rise, 99))
                m.relief(F, q, 0, .09)
        for i in range(int(round(high / .8))):                  # bands of rougher stone
            h = y + .1 + i * .8
            free = shapely.union_all([rect(x - 1.05, x + 1.05, 0, 99) for x in bays])
            m.relief(F, rect(x0 + .1, x1 - .1, h, h + .36).difference(free), 0, .035)
    m.ledge(F, x0, x1, 9.0, .35, 0, .25)
    p = np.array([(x, 15.35 + .14 * math.sin(x * 3.1)) for x in np.arange(x0 + .3, x1 - .3, .17)])
    m.buds(F.at(p, np.full(len(p), .06)), (.12, .11, .09))
    for x in [(a + b) / 2 for a, b in zip(bays[:-1], bays[1:])]:
        q = np.array([(x + luck.normal(0, .3), 15.2 - abs(luck.normal(0, .32))) for _ in range(26)])
        m.buds(F.at(q, np.full(len(q), .07)), (.10, .11, .10))
        m.lathe(F.at([x, 0], .12), [(.03, 14.3), (.12, 14.6), (.16, 15.1), (.10, 15.5)], 8, STONE)
    for x in np.arange(x0 + .2, x1, .52):
        m.block(F, x - .11, x + .11, 15.62, 15.82, 0, .38)
    m.ledge(F, x0, x1, 15.8, .4, 0, .62)
    wall(m, F, 0, rect(x0, x1, 5.5, 16.0), up, .4)
    G = Frame(F.at([0, 0], -.55), F.n)                          # the floor under the roof, set back
    top = []
    for x in bays:
        top.append(FS.window(m, G, x, 1.0, 16.75, 1.5, 0, 0, 2, sill=False, key=False))
        m.relief(G, rect(x - .72, x + .72, 16.55, 18.45).difference(top[-1]), 0, .05)
    wall(m, G, 0, rect(x0, x1, 15.9, 18.8), top, .3, PAINT)
    LV.flat(m, Polygon([F.at([x, 0], z)[:2] for x, z in ((x0, .1), (x1, .1), (x1, -.6), (x0, -.6))]), 16.2 + RISEN + .25, LEAD)


OUT_AT = (0.0,)                             # the passage in the axes of that front, set below


def open_stairs(m, base):
    """The stairs before the wing of the men, under a roof of tiles on posts of stone."""
    u0, v1, u1 = MEN[0], MEN[1], MEN[2]
    w = 1.55
    F = Frame((0, v1 - w, base), (0, -1, 0))
    n = 22
    run, rise = (u1 - u0 - 1.1) / n, 4.3 / n
    for i in range(n):                                          # up from the right to the left
        x = u1 - .2 - i * run
        q = [(x, v1 - w, base + (i + 1) * rise), (x, v1, base + (i + 1) * rise), (x - run, v1, base + (i + 1) * rise), (x - run, v1 - w, base + (i + 1) * rise)]
        m.quads([q], [UP], STONE)
        m.block(Frame((x, v1 - w / 2, base), (1, 0, 0)), -w / 2, w / 2, i * rise, (i + 1) * rise, -.02, 0)
    end = u1 - .2 - n * run
    m.quads([[(end, v1 - w, base + 4.3), (end, v1, base + 4.3), (u0, v1, base + 4.3), (u0, v1 - w, base + 4.3)]], [UP], STONE)
    slope = lambda x: 4.3 * min(max((u1 - .2 - x) / (n * run), 0), 1)
    side = Polygon([(u1 - .2, -.6), (u1 - .2, .15), (end, 4.45), (u0, 4.45), (u0, -.6)])
    arches = [segment(1.35, 2.3 if x < 0 else 1.0, .4, x, 0, 6) for x in (-2.35, -.55)]
    m.relief(F, side.difference(shapely.union_all(arches)), -.2, 0, back=True)
    for a in arches:
        m.relief(F, a, -.6, -.59, DARK, sides=False)
    for x in (u1 - .25, .55, -1.45, u0 + .2):                   # posts with leaves on them, arches between them
        y = slope(x)
        m.block(F, x - .17, x + .17, y, y + 2.55, -.34, .02)
        m.block(Frame(F.at([0, 0], -.34), -F.n), -x - .17, -x + .17, y, y + 2.55, -.02, 0)
        m.block(F, x - .24, x + .24, y + 2.05, y + 2.25, -.38, .08)
        m.buds(F.at([[x, y + 2.7], [x - .12, y + 2.5], [x + .12, y + 2.5]], .06), (.13, .16, .13))
    for a, b in ((u1 - .42, .72), (.38, -1.28), (-1.62, u0 + .37)):
        for t in np.linspace(0, 1, max(int((a - b) / .24), 2) + 1)[1:-1]:
            x = a + (b - a) * t
            m.lathe(F.at([x, 0], -.12), [(.06, slope(x) + .12), (.08, slope(x) + .3), (.04, slope(x) + .55), (.06, slope(x) + .8)], 6, STONE)
        m.relief(F, Polygon([(a, slope(a) + .8), (a, slope(a) + .95), (b, slope(b) + .95), (b, slope(b) + .8)]), -.24, .02, back=True)
        t = np.linspace(0, 1, 9)
        q = [(a + (b - a) * k, slope(a + (b - a) * k) + 2.0 + .3 * math.sin(math.pi * k)) for k in t]
        m.relief(F, Polygon([*q, (b, slope(b) + 2.6), (a, slope(a) + 2.6)]).buffer(0), -.3, 0, PAINT, back=True)
    eave = [(u1 + .1, 2.62), (end, 6.95), (u0 - .25, 6.95)]
    for (a, y), (b, z) in zip(eave[:-1], eave[1:]):
        plane(m, [(a, v1 - w - .35, base + y), (b, v1 - w - .35, base + z), (b, v1, base + z + .85), (a, v1, base + y + .85)], TILE)
        m.relief(F, Polygon([(a, y - .14), (a, y + .02), (b, z + .02), (b, z - .14)]), .3, .36, CLAY, back=True)


def terrace(m, base):
    """The sheds along the yard: five gateways under a terrace with a balustrade and a clock."""
    v0, v1 = 24.55, WING[0]
    F = Frame((EAST, (v0 + v1) / 2, base), (-1, 0, 0))
    l = (v1 - v0) / 2
    k = 1 if F.r[1] > 0 else -1
    holes, xs = [], []
    for i in range(5):
        x = k * (v0 + 1.45 + i * 2.62 - (v0 + v1) / 2)
        xs.append(x)
        holes.append(arched_gate(m, F, x, 1.75, 3.05, .35, "shut", n=2))
        console(m, F, x, 3.4, 4.2, .34)
    wall(m, F, 0, rect(-l, l, -1.4, 4.5), holes, .5)
    courses(m, F, -l, l, .85, 4.1, [q.buffer(.18, join_style="mitre") for q in holes], 0, .54, .04)
    m.relief(F, rect(-l, l, -1.2, .82).difference(shapely.union_all(holes).buffer(.05)), -.01, .07)
    m.ledge(F, -l, l, 4.15, .4, 0, .3)
    balusters(m, F, -l, l, 4.55)
    c = xs[2]
    m.relief(F, segment(1.2, 1.55, .35, c, 4.5, 6), -.34, .06, back=True)
    m.relief(F, disc(c, 5.3, .40, 9), .06, .10)
    m.relief(F, disc(c, 5.3, .33, 9), .10, .105, PAINT, sides=False)
    m.relief(F, LineString([(c, 5.53), (c, 5.3), (c + .16, 5.2)]).buffer(.018), .105, .115, DARK)
    LV.flat(m, Polygon([(EAST, v0), (19.3, v0), (19.65, v1), (EAST, v1)]), base + 4.6, LEAD)
    for x in (xs[1], xs[3]):
        y = F.at([x + 1.31, 0], .25)
        m.lathe(y, [(.0, 3.35), (.14, 3.42), (.17, 3.75), (.05, 3.9), (.02, 4.0)], 6, IRON)


def caserne_rousseau(m, plans):
    F, B = Frame((0, 0, 0), (0, -1, 0)), Frame((0, HALL, .25), (0, 1, 0))
    du_jour(m, F)
    du_jour(m, B, True)
    house = Polygon([(-15.45, 0), (15.45, 0), (15.45, 2.7), (14.6, 10.4), (15.9, HALL), (-15.3, HALL)])
    party(m, (15.45, 0), (15.45, 2.7), 17.0)
    party(m, (15.45, 2.7), (14.7, 2.8), 17.0)
    party(m, (14.7, 2.8), (14.6, 10.4), 17.0)
    party(m, (14.6, 10.4), (15.45, HALL), 17.0)
    party(m, (-15.45, HALL), (-15.45, 0), 17.0)
    gable_roof(m, -15.45, 15.45, 0, HALL, 17.0, 21.3, .75)
    for u in (-9, -2.5, 5.0, 11.0):                             # lights in the roof
        for v, w in ((5.5, -1), (12.5, 1)):
            y = 17.0 + (21.3 - 17.0) * (1 - abs(v - HALL / 2) / (HALL / 2))
            s = (21.3 - 17.0) / (HALL / 2)
            c = [(u - .9, v - 1.0, y - w * -1.0 * s + .16), (u + .9, v - 1.0, y - w * -1.0 * s + .16), (u + .9, v + 1.0, y - w * 1.0 * s + .16), (u - .9, v + 1.0, y - w * 1.0 * s + .16)]
            plane(m, c, GLASS)
    for u, v in ((-6.6, 6.5), (6.2, 6.0), (0, 12.0), (13.5, 8.5), (-13.0, 9.0)):
        chimney(m, u, v, 17.5, 23.2, 1.6, .7)
    FS.garage(m, ROOM, GATES, lambda x: segment(W, SPRING + RISE, RISE, x, 0, 10), CEILING, (6.4,), (6.4,), (6.4, 9.9), 8.6, GATE_GREEN, THIN)
    tunnel(m, WAY - W / 2, WAY + W / 2, THIN, HALL - THIN, CEILING)
    # The low house on the left of the yard and the small one on its right.
    left = Polygon([(-6.5, HALL), (-6.5, 30.8), (-14.8, 30.9), (-15.0, HALL)])
    G = Frame((-6.5, (HALL + 30.8) / 2, .3), (1, 0, 0))
    l = (30.8 - HALL) / 2
    holes = []
    for x in (-4.3, 0, 4.3):
        holes.append(arched_gate(m, G, x, 2.6, 3.2, .4, "shut"))
        holes.append(tall_window(m, G, x, 2.2, 4.7, 1.3, rail=False))
    wall(m, G, 0, rect(-l, l, -1.5, 7.0), holes, .4, PAINT)
    m.ledge(G, -l, l, 6.75, .35, 0, .25)
    for x in (-l, -2.15, 2.15, l):
        m.block(G, max(x - .4, -l), min(x + .4, l), -1.2, 6.75, 0, .05)
    party(m, (-6.5, 30.8), (-14.8, 30.9), 7.4)
    party(m, (-14.8, 30.9), (-15.0, HALL), 7.4)
    LV.flat(m, left, 7.4, LEAD)
    right = Polygon([(13.5, HALL), (15.9, HALL), (16.9, 24.5), (13.5, 24.5)])
    G = Frame((13.5, (HALL + 24.5) / 2, .3), (-1, 0, 0))
    l = (24.5 - HALL) / 2
    q = [rect(-1.9, -.9, 0, 2.7), rect(.3, 1.3, 0, 2.7)]
    for a in q:
        m.relief(G, a, -.3, -.29, GATE_GREEN, sides=False)
    small = [rect(x - .2, x + .2, 3.15, 3.85) for x in np.arange(-2.7, 2.8, .6)]
    m.relief(G, shapely.union_all(small), -.2, -.19, GLASS, sides=False)
    wall(m, G, 0, rect(-l, l, -1.5, 4.6), [*q, *small], .35)
    m.ledge(G, -l, l, 4.3, .35, 0, .3)
    plane(m, [(13.35, HALL, 4.95), (13.35, 24.6, 4.95), (14.1, 24.6, 7.7), (14.1, HALL, 7.7)], SLATE)
    LV.flat(m, Polygon([(14.1, HALL), (15.9, HALL), (16.9, 24.6), (14.1, 24.6)]), 7.7, LEAD)
    zinc_dormer(m, G, 0, 5.2, -.15)
    party(m, (16.9, 24.6), (13.5, 24.6), 7.7)
    # The wing of the men.
    u0, v0, u1, v1 = MEN
    b = .40
    G = Frame((u1, (v0 + v1) / 2, b), (1, 0, 0))
    l = (v1 - v0) / 2
    barracks(m, G, -l, l, [-l + 1.6 + i * (2 * l - 3.2) / 3 for i in range(4)], ("shut",) * 4)
    barracks(m, Frame(((u0 + u1) / 2, v0, b), (0, -1, 0)), -(u1 - u0) / 2, (u1 - u0) / 2, (-.6,), (None,), pair=True)
    party(m, (u1, v1), (u0, v1), 20.0)
    party(m, (u0, v1), (u0, v0), 20.0)
    hip = [(u0 - .1, u1 + .8), (v0 - .8, v1 + .1)]
    c = (u0 + u1) / 2
    a = [(hip[0][0], hip[1][0]), (hip[0][1], hip[1][0]), (hip[0][1], hip[1][1]), (hip[0][0], hip[1][1])]
    e, r = 19.15 + b, 21.6 + b
    p, q = (c, v0 + 3.2, r), (c, v1 + .1, r)
    for face in ([(*a[0], e), (*a[1], e), p], [(*a[1], e), (*a[2], e), q, p], [(*a[3], e), (*a[0], e), p, q]):
        plane(m, face, TILE)
    m.relief(Frame((c, v1, b), (0, 1, 0)), Polygon([(-2.9, 18), (2.9, 18), (2.9, 20), (0, 22.4), (-2.9, 20)]), -.35, 0, STONE, back=True)
    chimney(m, c - 1.0, v0 + 5, 20.5, 24.0, 1.3, .7)
    open_stairs(m, b)
    # The lift in its frame of iron beside it.
    L = box(.95, 46.0, 3.1, 49.5)
    ring = np.array(shapely.geometry.polygon.orient(L, 1.0).exterior.coords)
    for p, q in zip(ring[:-1], ring[1:]):
        G, l = between(p, q)
        G = Frame((*G.o[:2], .5), G.n)
        q_ = rect(-l / 2, l / 2, -.5, 18.6)
        m.relief(G, q_, -.12, -.11, GLASS, sides=False)
        m.relief(G, shapely.union_all([rect(-l / 2, -l / 2 + .12, -.5, 18.6), rect(l / 2 - .12, l / 2, -.5, 18.6), *[rect(-l / 2, l / 2, y, y + .14) for y in np.arange(0, 18.6, 1.85)]]), -.11, 0, IRON)
    LV.flat(m, L.buffer(.25, join_style="mitre"), 19.1, LEAD)
    # The sheds and the officers' wing.
    terrace(m, .40)
    b = .48
    a, c = WING
    G = Frame((EAST, (a + c) / 2, b), (-1, 0, 0))
    l = (c - a) / 2
    barracks(m, G, -l, l, [-l + 1.7 + i * (2 * l - 3.4) / 4 for i in range(5)], ("shut",) * 5, 18.9)
    barracks(m, Frame(((EAST + 19.65) / 2, a, b), (0, -1, 0)), -(19.65 - EAST) / 2, (19.65 - EAST) / 2, (-1.0,), (None,), 18.9)
    party(m, (19.65, a), (20.2, c), 21.0)
    plane(m, [(EAST - .7, a - .7, 18.75 + b), (EAST - .7, c, 18.75 + b), (20.2, c, 21.3 + b), (19.7, a - .7, 21.3 + b)], TILE)
    m.relief(Frame((16.6, a, b), (0, -1, 0)), Polygon([(-3.05, 18.6), (3.05, 18.6), (3.05, 21.2), (-3.05, 19.0)]), -.3, 0, PAINT, back=True)
    chimney(m, 18.4, a + 2.5, 20, 23.5, 1.8, .7)
    # The house on rue Jean-Jacques-Rousseau.
    v0, v1 = NORTH
    b = RISEN + .05
    G = Frame(((1.55 + EAST) / 2, v0, b), (0, -1, 0))
    w = (EAST - 1.55) / 2
    mid = OUT - (1.55 + EAST) / 2
    barracks(m, G, -w, w, (mid - 4.1, mid, mid + 3.9), ("shut", "free", "shut"), 18.9)
    m.ledge(G, mid - 1.9, mid + 1.9, 5.25, .35, 0, 1.0)         # the balcony over the passage
    H = Frame(G.at([0, 0], .95), G.n)
    balusters(m, Frame((H.o[0], H.o[1], b), G.n), mid - 1.85, mid + 1.85, 5.6, .85)
    p, q = (21.05, 63.85), (2.6, 63.3)
    S, l = between(p, q)
    S = Frame((*S.o[:2], RISEN + .25), S.n)
    global OUT_AT
    OUT_AT = (-float((np.array([OUT, 63.5]) - S.o[:2]) @ S.r[:2]),)
    jj_front(m, S, -l / 2, l / 2)
    tunnel(m, OUT - W / 2, OUT + W / 2, v0 + THIN - .05, 62.75, 4.62, b)
    party(m, (20.2, v0), (21.05, 63.85), 20.0)
    party(m, (2.6, 63.3), (1.55, v0), 20.0)
    gable_roof(m, 1.6, 20.9, v0, 62.9, 18.75, 21.6, .6, base=RISEN + .1)
    for u in (3.4, 11.5, 14.0, 19.4):
        chimney(m, u, 58.5, 20.0, 24.4, 2.0, .7)
    yards = shapely.union_all([box(*ROOM), *[box(x - W / 2, -1, x + W / 2, 2) for x in GATES], box(WAY - W / 2, -1, WAY + W / 2, HALL + 1), box(OUT - W / 2, 50, OUT + W / 2, 65)])
    north = Polygon([(1.55, v0), (20.2, v0), (21.05, 63.85), (2.6, 63.3)])
    wing = Polygon([(EAST, 24.5), (19.3, 24.5), (20.2, v0 + .1), (EAST, v0 + .1)])
    return shapely.union_all([house, left, right, box(*MEN), box(MEN[0], MEN[1] - 1.55, MEN[2], MEN[1] + .1), wing, north, L]).buffer(.01).difference(yards)


# --- All of them --------------------------------------------------------------------------------------------------------------

PLACES = {"caserne_rousseau": ROUSSEAU}
YARD = Polygon([(-6.4, HALL - .1), (13.4, HALL - .1), (13.4, 52.7), (3.2, 52.7), (3.2, 45.9), (2.6, 45.9), (2.6, 28.9), (-6.4, 28.9)])
FS.register("caserne_rousseau", ROUSSEAU, shapely.union_all([box(ROOM[0], -.02, ROOM[2], ROOM[3] + .1), box(WAY - W / 2 - .05, -.02, WAY + W / 2 + .05, HALL), YARD, box(OUT - W / 2 - .05, 52.6, OUT + W / 2 + .05, 63.5)]),
    [[(WAY - 1.4, -.1), (GATES[1] + 1.4, -.1)], [(OUT - 1.4, 63.6), (OUT + 1.4, 63.6)]], [])


def walks(name):
    """What stops a car or a person besides the houses. Quads in Lambert 93."""
    q = over_gates([(x, W, SPRING + .2) for x in GATES], ROOM, CEILING)
    q += over_gates([(WAY, W, SPRING + .2)], (WAY - W / 2, .75, WAY + W / 2, HALL), CEILING)
    q += [[(OUT - W / 2, v, 4.75), (OUT + W / 2, v, 4.75), (OUT + W / 2, v, 15.0), (OUT - W / 2, v, 15.0)] for v in (NORTH[0], 63.4)]
    q.append([(OUT - W / 2, NORTH[0], 5.2), (OUT + W / 2, NORTH[0], 5.2), (OUT + W / 2, 63.4, 5.2), (OUT - W / 2, 63.4, 5.2)])
    return there(q, PLACES[name])


def build(name, homes, survey, part=0):
    return placed(PLACES[name], globals()[name], homes, survey, part)
