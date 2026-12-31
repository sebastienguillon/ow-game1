"""The parts of the Louvre that are drawn one by one, for louvre.py: the two gates that streets lead through (the Grands Guichets on the Quai des Tuileries and the Pavillon de Rohan on the Rue de Rivoli), and the front of the
Cour Carree on the Rue de Rivoli, with the gables of that court.

Each gate is drawn as a whole, because nothing in it follows the bays of the wings beside it: arches, windows and piers stand on the same axes, and the arches where the curbs of the survey lead through (`G.PASSAGES`).
Coordinates of a gate (m): u along the palace, v across it to the left of u; x on its fronts to the right of whoever looks at them, from the middle of the gate. Heights above louvre.GROUND: from the photos, with cornices, roofs and
tips checked in the laser scan.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Polygon, box

import ground as G
import louvre as LV
from churches import SLATE, column, round_top
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, Frame, disc, wall

VERDIGRIS = LV.BRONZE


class Gate:
    """A gate with its axes. u0: where the x of its fronts begins."""

    def __init__(self, axes, u0, zone):
        c, angle = axes
        a = np.radians(angle)
        self.c, self.U = np.array(c) - LV.O, np.array([np.cos(a), np.sin(a)])
        self.V, self.u0 = np.array([-self.U[1], self.U[0]]), u0
        self.zone = shapely.union_all([Polygon([self.xy(u, v) for u, v in q.exterior.coords]) for q in zone]).buffer(0)

    def xy(self, u, v):
        return self.c + self.U * u + self.V * v

    def board(self, v, side):
        """The front at v that looks along side × V. Its x runs along u if it looks to −v, against u if it looks to +v."""
        return Frame((*self.xy(self.u0, v), 0), (*(self.V * side), 0))

    def area(self, u0, u1, v0, v1):
        return Polygon([self.xy(*q) for q in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]).buffer(0)


GUICHETS = Gate(G.GUICHETS, .75, [box(-27.75, -11.4, 29.25, 9.8)])
ROHAN = Gate(G.ROHAN, 4.2, [box(-24.2, -13.2, 25.0, 11.9), box(25.0, 3.0, 31.7, 11.9)])
ZONE = shapely.union(GUICHETS.zone, ROHAN.zone)


# --- Parts of a front -----------------------------------------------------------------------------

def rustic(m, F, shape, z=0.0, out=.14, step=.62, joint=.07):
    """Courses of rough stone with open joints between them, over a shape."""
    x0, y0, x1, y1 = shape.bounds
    n = max(int(round((y1 - y0) / step)), 1)
    s = (y1 - y0) / n
    m.relief(F, shapely.union_all([box(x0, y0 + i * s + joint / 2, x1, y0 + (i + 1) * s - joint / 2) for i in range(n)]).intersection(shape), z, z + out)


def ring(m, F, x, w, spring, thick, n=15, z=0.0, out=.26, joint=.05):
    """The wedge-shaped stones around a round arch, each long one between two short ones. The one at the top stands out."""
    r = w / 2
    a = np.linspace(0, np.pi, n + 1)
    for i in range(n):
        long = r + thick * (1.0 if i % 2 == 0 else .82)
        b, c = a[i] + joint / r / 2, a[i + 1] - joint / r / 2
        at = np.linspace(b, c, 3)
        q = np.array([*[(r * np.cos(t), r * np.sin(t)) for t in at], *[(long * np.cos(t), long * np.sin(t)) for t in at[::-1]]]) + [x, spring]
        m.relief(F, Polygon(q), z, z + out * (1.7 if i == n // 2 else 1.0))


def around(m, F, y, thick, out, x0, x1, deep, finish=STONE):
    """A moulding around a part that stands out by `deep`: along its front and both its sides."""
    m.ledge(F, x0 - out, x1 + out, y, thick, 0, out, finish)
    for x, way in ((x0, -1), (x1, 1)):
        E = Frame(F.at([x, 0], -deep / 2), F.r * way)
        m.ledge(E, -deep / 2, deep / 2, y, thick, 0, out, finish)


def body(m, F, x0, x1, low, top, holes, deep):
    """A part that stands out: its front with holes, and its two sides."""
    wall(m, F, 0, box(x0, low, x1, top), holes, .5)
    for x, way in ((x0, -1), (x1, 1)):
        E = Frame(F.at([x, 0], -deep / 2), F.r * way)
        m.relief(E, box(-deep / 2, low, deep / 2, top), -.3, 0, sides=False)
        rustic(m, E, box(-deep / 2, .8, deep / 2 + .1, 10.0), out=.1)


def dentils(m, F, x0, x1, y, z, step=.85, size=(.32, .42, .5)):
    """The small consoles under a cornice."""
    n = int((x1 - x0) / step)
    for i in range(n):
        x = x0 + (i + .5) * (x1 - x0) / n
        q = F.at(np.array([[x - size[0] / 2, y], [x + size[0] / 2, y], [x + size[0] / 2, y + size[1]], [x - size[0] / 2, y + size[1]]]), np.array([.12, .12, size[2], size[2]]) + z)
        m.quads([q], [F.n * .9 - UP * .43], STONE)
        for e in (-1, 1):
            t = F.at(np.array([[x + e * size[0] / 2, y], [x + e * size[0] / 2, y + size[1]], [x + e * size[0] / 2, y + size[1]]]), np.array([.12, size[2], 0]) + z)
            m.add([t], [F.r * e], STONE)


def railing(m, F, x0, x1, y, z):
    """The iron railing of a balcony, before the ledge that carries it."""
    at = np.arange(x0 + .1, x1, .17)
    bars = [box(x - .014, y, x + .014, y + .95) for x in at]
    circles = [disc(x, y + .52, .13, 2).difference(disc(x, y + .52, .09, 2)) for x in at[::4] + .085]
    m.relief(F, shapely.union_all([box(x0, y + .92, x1, y + 1.0), box(x0, y + .08, x1, y + .13), box(x0, y + .72, x1, y + .75), *bars, *circles]), z - .01, z + .01, IRON, back=True, sides=False)


def carved(m, F, x, y0, y1, w, z=0.0):
    """A long field with a hanging garland in it."""
    q = box(x - w / 2, y0, x + w / 2, y1)
    m.relief(F, q.difference(q.buffer(-.1, join_style="mitre")), z, z + .1)
    n = max(int((y1 - y0) / .3), 2)
    y = y0 + (np.arange(n) + .5) * (y1 - y0) / n
    m.buds(F.at(np.column_stack([np.full(n, x), y]), np.full(n, z + .04)), np.column_stack([np.where(np.arange(n) % 2, w * .2, w * .34), np.full(n, .13), np.full(n, .19)])[:, [0, 0, 2]] * [1, .55, 1])


def bowed(x, y, half, rise, n=12):
    """A flat arc of a circle over a line."""
    r = (half * half + rise * rise) / (2 * rise)
    a = np.linspace(-1, 1, n + 1) * np.arcsin(half / r)
    return Polygon(np.column_stack([x + r * np.sin(a), y + rise - r + r * np.cos(a)]))


def curved_gable(m, F, x, y, half, rise, z, thick, luck=0, people=2.0):
    """A gable that follows an arc: a moulding, and reliefs in its field."""
    whole = bowed(x, y, half, rise)
    m.relief(F, whole, z - thick, z)
    inner = bowed(x, y, half - .75, rise - .62)
    m.relief(F, whole.difference(inner.union(box(x - half + .75, y - .1, x + half - .75, y + .01))), z, z + .3)
    m.relief(F, whole.difference(bowed(x, y, half - .28, rise - .25)).difference(box(x - half - 1, y - 1, x + half + 1, y + .02)), z + .3, z + .5)
    if people:
        import figures
        r = ((half - .75) ** 2 + (rise - .62) ** 2) / (2 * (rise - .62))
        figures.pediment(m, F, half - 1.0, y + .02, lambda q: max(rise - .7 - r + (max(r * r - q * q, 0)) ** .5, .05), STONE, luck, z + .1, unit=people)


def eye(m, F, x, y, r, z):
    """A round window with its wreath."""
    hole = disc(x, y, r, 6)
    m.relief(F, hole, z - .3, z - .28, GLASS, sides=False)
    m.relief(F, shapely.union_all([box(x - .05, y - r, x + .05, y + r), box(x - r, y - .05, x + r, y + .05)]).intersection(hole), z - .26, z - .24, LV.PAINT, sides=False)
    m.relief(F, disc(x, y, r + .42, 6).difference(hole), z, z + .22)
    a = np.arange(16) * np.pi / 8
    m.buds(F.at(np.column_stack([x + (r + .22) * np.cos(a), y + (r + .22) * np.sin(a)]), np.full(16, z + .22)), (.17, .17, .17))
    return hole


def eye_dormer(m, F, x, y, z, deep, half=1.75, high=4.0, r=.85):
    """The round window that the pavilions of the gates have on their cornice, between two pieces of a broken gable."""
    hole = eye(m, F, x, y + high * .48, r, z)
    m.relief(F, box(x - half, y, x + half, y + high).difference(hole), z - deep, z)
    m.ledge(F, x - half - .3, x + half + .3, y + high, .45, z, .4)
    m.relief(F, bowed(x, y + high + .45, half + .2, .95), z - deep, z + .3)
    m.buds(F.at([[x, y + high + 1.1], [x - 1.0, y + high + .75], [x + 1.0, y + high + .75], [x, y + high + 1.9]], z + .3), (.45, .3, .4))
    for e in (-1, 1):
        # A half of the gable, whose slope ends beside the window, with a scroll.
        a, b = x + e * (half + 3.0), x + e * (half - .1)
        t = Polygon([(a, y), (b, y), (b, y + 1.75), (b - (b - a) * .18, y + 1.75)]).buffer(0)
        m.relief(F, t, z - deep, z + .1)
        m.relief(F, t.difference(t.buffer(-.3, join_style="mitre")), z + .1, z + .45)
        m.buds(F.at([[x + e * (half + .8), y + .75], [x + e * (half + 1.6), y + .5]], z + .15), (.45, .28, .3))


def slope(m, F, x0, x1, profile, finish=SLATE):
    m.strip(F, x0, x1, profile, finish, ends=False)


def lantern(m, at, r, high):
    """The small open tower on a roof: a drum of lead with volutes, eight columns, a dome and a weather vane."""
    p = np.array(at, float)
    m.lathe(p, [(r * 1.75, 0), (r * 1.75, .3), (r * 1.35, .5), (r * 1.2, high * .2), (r * 1.45, high * .23), (r * 1.45, high * .27), (r * 1.05, high * .28)], 8, LEAD, True)
    y0, y1 = high * .28, high * .68
    for a in np.arange(8) * np.pi / 4:
        m.lathe(p + [r * np.cos(a), r * np.sin(a), y0], [(.17, 0), (.13, .15), (.12, y1 - y0 - .25), (.19, y1 - y0)], 6, LEAD)
        q = p + [r * 1.55 * np.cos(a), r * 1.55 * np.sin(a), high * .10]
        m.buds(q, (.16, .16, high * .1), LEAD)
    m.lathe(p + UP * y0, [(.32, 0), (.32, y1 - y0)], 6, LEAD)
    c = high - y1
    m.lathe(p + UP * y1, [(r * .9, -.02), (r * 1.4, .05), (r * 1.4, .3), (r * 1.12, .35), (r * 1.08, c * .3), (r * .85, c * .55), (r * .42, c * .75), (r * .3, c * .8), (r * .34, c * .9), (.05, c)], 12, LEAD)
    m.lathe(p + UP * high, [(.05, 0), (.03, 3.2)], 4, IRON)
    m.buds(p + UP * (high + .5), .17, LEAD)
    for d in (np.array([1.0, 0, 0]), np.array([0, 1.0, 0])):
        W = Frame(p + UP * (high + 2.3), np.cross(d, UP))
        m.relief(W, shapely.union_all([box(-.55, -.02, .55, .02), box(-.62, -.09, -.5, .09), box(.5, -.09, .62, .09)]), -.012, .012, IRON, back=True, sides=False)


def tall_roof(m, g, u0, u1, v0, v1, low0, low1, u2, v2, v3, top):
    """The steep roof of a pavilion: feet at v0 (height low0) and v1 (low1), and a flat top from ±u2 and v2 to v3."""
    c = (u0 + u1) / 2
    foot = [(u0, v0, low0), (u1, v0, low0), (u1, v1, low1), (u0, v1, low1)]
    head = [(c - u2, v2, top), (c + u2, v2, top), (c + u2, v3, top), (c - u2, v3, top)]
    P = lambda q: np.array([*g.xy(q[0], q[1]), q[2]])
    middle = P((c, (v0 + v1) / 2, low0))
    for i in range(4):
        a, b, d, e = P(foot[i]), P(foot[(i + 1) % 4]), P(head[(i + 1) % 4]), P(head[i])
        for t in ((a, b, d), (a, d, e)):
            n = np.cross(t[1] - t[0], t[2] - t[0])
            n /= np.linalg.norm(n)
            if n @ (t[0] - middle) < 0 and n[2] < 0 or n[2] < 0:
                n = -n
            m.add([t], [n], SLATE)
        out = (a + b) / 2 - middle
        out = np.array([*(a - middle)[:2], 0]) / np.linalg.norm((a - middle)[:2])
        side = np.array([-out[1], out[0], 0]) * .2
        m.quads([[a - side + out * .06, a + side + out * .06, e + side + out * .06, e - side + out * .06]], [out * .9 + UP * .43], LEAD)
    flat = shapely.Polygon([g.xy(q[0], q[1]) for q in head]).buffer(0)
    LV.flat(m, flat.buffer(.25, join_style="mitre"), top + .3)
    k = np.array(shapely.geometry.polygon.orient(flat, 1.0).exterior.coords)
    for a, b in zip(k[:-1], k[1:]):
        F, l = LV.between(a, b)
        m.ledge(F, -l / 2 - .25, l / 2 + .25, top - .1, .4, 0, .25, LEAD)
        m.relief(F, shapely.union_all([box(-l / 2, top + .78, l / 2, top + .86), *[box(x - .04, top + .3, x + .04, top + 1.05) for x in np.arange(-l / 2 + .15, l / 2, .4)]]), -.03, .03, LEAD, back=True)


def stack(m, F, x, z, half, deep, y0, y1):
    """One of the chimneys: a slab of stone under a round lid."""
    m.block(F, x - half, x + half, y0, y1, z - deep, z)
    B = Frame(F.at([x, 0], z - deep), -F.n)
    m.relief(B, box(-half, y0, half, y1), -.01, 0, sides=False)
    around(m, Frame(F.at([x, 0], z), F.n), y1 - .5, .45, .28, -half, half, deep)
    E = Frame(F.at([x, 0], z - deep / 2), F.r)
    m.relief(E, bowed(0, y1, deep / 2 + .2, deep * .3, 8), -half - .15, half + .15, back=True)


def ends(m, g, u, side, profile, low):
    """The bare wall at an end of the gate, where the next wing is lower. profile: [(v, height)...]."""
    F = Frame((*g.xy(u, 0), 0), (*(g.U * side), 0))
    s = float(np.sign(F.r[:2] @ g.V))                                     # which way its x runs
    q = Polygon([(profile[0][0] * s, low), *[(v * s, h) for v, h in profile], (profile[-1][0] * s, low)]).buffer(0)
    m.relief(F, q, -.02, 0, sides=False)


def ways(g, rows, front, back):
    """Vaults: rows of (u at the front, u at the back, width, crown)."""
    for a, b, w, crown in rows:
        LV.passage(m_of[0], g.xy(a, front), g.xy(b, back), w, crown + 1.5)


m_of = [None]


# --- The Grands Guichets --------------------------------------------------------------------------

BAY, WAY, SPRING = 11.9, 7.8, 4.85                       # from arch to arch; how wide they are; where they begin to bend
CROWN = SPRING + WAY / 2
SIDE, HALF = 23.6, 4.85                                  # the pavilions at both ends
FOOT = (2.7, 7.6)


def guichets(m, low):
    """Lefuel, 1861 to 1868: three wide arches for the traffic between two pavilions. The quay side has the horseman and a steep roof, the court side a third storey and the glass roof of the gallery."""
    g = GUICHETS
    arches = [round_top(WAY, CROWN - low, x, low, 12) for x in (-BAY, 0, BAY)]
    small = [round_top(FOOT[0], FOOT[1] - low, x, low, 8) for x in (-SIDE, SIDE)]
    clear = shapely.union_all([round_top(WAY + 2.0, CROWN + 1.0 - low, x, low, 12) for x in (-BAY, 0, BAY)])
    edge = SIDE - HALF
    for v, side, out in ((-8.5, -1, 2.4), (7.0, 1, 2.2)):
        F = g.board(v, side)
        quay = side < 0
        top = 21.4 if quay else 25.6
        holes = list(arches)
        for i, x in enumerate((-BAY, 0, BAY)):
            holes.append(LV.opening(m, F, x, 2.15, (11.9, 4.9, "flat", "" if quay else "gable", 1), 0))
            if not quay:
                holes.append(LV.opening(m, F, x, 1.35, (19.9, 2.3, "arch", "", 1), 0))
            ring(m, F, x, WAY, SPRING, 1.0)
        wall(m, F, 0, box(-edge - .05, low, edge + .05, top), holes, .5)
        rustic(m, F, box(-edge, .9, edge, 10.0).difference(clear))
        m.relief(F, box(-edge, low, edge, .9).difference(clear.buffer(-.75)), 0, .3)
        for x in (-BAY * 1.5 + .35, -BAY / 2, BAY / 2, BAY * 1.5 - .35):
            # What the arches rest on, and the chain of rough stones up to the cornice.
            w = 1.2 if abs(x) < BAY else .8
            m.relief(F, box(x - 2.0 if abs(x) < BAY else min(x - 1.6, x + .8), SPRING - .45, x + 2.0 if abs(x) < BAY else max(x + 1.6, x - .8), SPRING).difference(shapely.union_all(arches)).intersection(box(-edge, 0, edge, 9)), 0, .34)
            rustic(m, F, box(x - w, 11.1, x + w, 17.1 if quay else 24.0))
        around(m, F, 10.1, .95, .95, -edge, edge, 0.01)
        dentils(m, F, -edge, edge, 9.75, 0, 1.0, (.36, .5, .8))
        railing(m, F, -edge, edge, 11.05, .85)
        if quay:
            for x in (-BAY, 0, BAY):
                for e in (-1, 1):
                    carved(m, F, x + e * 2.35, 12.0, 16.6, 1.15)
                    LV.pilaster(m, F, x + e * 3.95, .85, 11.1, 17.2, .3)
            m.ledge(F, -edge, edge, 17.2, .45, 0, .22)
            m.ledge(F, -edge, edge, 18.7, 1.5, 0, 1.0)
            dentils(m, F, -edge, edge, 18.55, 0)
            m.ledge(F, -edge, edge, 21.0, .5, 0, .3)
            for x in (-BAY, BAY):
                q = box(x - 3.2, 20.35, x + 3.2, 20.95)
                m.relief(F, q.difference(q.buffer(-.1, join_style="mitre")), 0, .08)
            slope(m, F, -edge, edge, [(-.05, 21.42), (-.7, 21.5), (-.75, 21.8), (-3.2, 26.2), (-5.4, 30.1)])
            m.strip(F, -edge, edge, [(-5.4, 30.1), (-5.35, 30.45), (-5.7, 30.55), (-8.4, 30.7)], LEAD, ends=False)
            for x in (-15.6, -10.4, -5.6, 5.6, 10.4, 15.6):
                m.relief(F, disc(x, 24.1, .42, 4), -3.2, -1.5, GLASS, back=False)
                m.relief(F, disc(x, 24.1, .62, 4).difference(disc(x, 24.1, .42, 4)), -3.2, -1.35, LEAD)
            horseman(m, F)
            for x in (-BAY / 2, BAY / 2):
                pair(m, F, x)
        else:
            m.ledge(F, -edge, edge, 18.5, .5, 0, .28)
            m.ledge(F, -edge, edge, 24.1, 1.5, 0, 1.0)
            dentils(m, F, -edge, edge, 23.95, 0)
            LV.balustrade(m, F, -edge, edge, top, 1.25, -.05, BAY / 2)
            for x in (-BAY / 2, BAY / 2):
                m.figure_at(F, "river" if x < 0 else "river_woman", x, top + 1.25, -.2, 2.1)
            LV.flat(m, g.area(-27.7, 29.2, 5.0, 7.0), top)
            # The glass over the great gallery.
            slope(m, F, -edge, edge, [(-1.9, top), (-2.0, top + .7)], LEAD)
            slope(m, F, -edge, edge, [(-2.0, top + .7), (-4.7, 30.4)], GLASS)
            for x in np.arange(-edge + .5, edge, 1.25):
                m.strip(F, x - .05, x + .05, [(-1.93, top + .76), (-4.63, 30.46)], LEAD, ends=False)
            m.strip(F, -edge, edge, [(-4.7, 30.4), (-4.65, 30.6), (-4.9, 30.7), (-7.1, 30.7)], LEAD, ends=False)
            for x in np.arange(-edge + .7, edge, 1.4):
                m.buds(F.at([x, 30.95], -4.8), (.1, .1, .3), LEAD)
        for x, hole in zip((-SIDE, SIDE), small):
            end_pavilion(m, g, F, x, hole, out, quay, low)
    for e in (-1, 1):
        u = g.u0 + e * SIDE
        tall_roof(m, g, u - HALF, u + HALF, -7.9, 5.2, 21.6, 25.7, 2.9, -3.9, 1.6, 33.0)
        lantern(m, (*g.xy(u, -1.1), 33.3), .95, 7.2)
        for way in (-1, 1):
            edge_u = u + way * HALF
            ends(m, g, edge_u, way, [(-8.4, 21.5), (5.2, 25.6), (7.0, 25.6)], 12.0 if way * e < 0 else low)
    m_of[0] = m
    ways(g, [(g.u0 + x, g.u0 + x, WAY, CROWN) for x in (-BAY, 0, BAY)], -8.5, 7.0)
    ways(g, [(g.u0 + x, g.u0 + x, *FOOT) for x in (-SIDE, SIDE)], -10.9, 9.2)
    solid = [g.area(g.u0 - edge, g.u0 + edge, -8.5, 7.0), *[g.area(g.u0 + x - HALF, g.u0 + x + HALF, -10.9, 9.2) for x in (-SIDE, SIDE)], *[g.area(g.u0 + x - 1.5, g.u0 + x + 1.5, -10.6, -8.5) for x in (-BAY / 2, BAY / 2)]]
    return shapely.union_all(solid)


def end_pavilion(m, g, F0, x, hole, out, quay, low):
    """One of the two pavilions, as far as it stands out of the front."""
    F = F0.moved(x=x, z=out)
    hole = shapely.affinity.translate(hole, -x)
    window = LV.opening(m, F, 0, 2.15, (11.9, 5.2, "flat", "", 1), 0)
    body(m, F, -HALF, HALF, low, 18.6 if quay else 17.4, [hole, window], out + .1)
    rustic(m, F, box(-HALF, .9, HALF, 9.2).difference(hole.buffer(.75)))
    m.relief(F, box(-HALF, low, HALF, .9).difference(hole), 0, .3)
    ring(m, F, 0, FOOT[0], FOOT[1] - FOOT[0] / 2, .7, 11)
    q = box(-2.3, 9.25, 2.3, 9.95)
    m.relief(F, q.difference(q.buffer(-.1, join_style="mitre")), 0, .12)
    around(m, F, 10.1, .95, .8, -HALF, HALF, out)
    railing(m, F, -HALF - .6, HALF + .6, 11.05, .7)
    for e in (-1, 1):
        carved(m, F, e * 1.85, 12.0, 16.4, .8)
        for q in (2.85, 4.05):
            LV.pilaster(m, F, e * q, .85, 11.1, 16.6 if not quay else 17.2, .3)
    top = 20.1 if quay else 18.0
    around(m, F, 17.2 if quay else 16.6, .45, .22, -HALF, HALF, out)
    around(m, F, top - 1.5 if quay else top - 1.0, 1.5 if quay else 1.0, .95, -HALF, HALF, out)
    dentils(m, F, -HALF, HALF, top - 1.65 if quay else top - 1.15, 0)
    LV.flat(m, _under(F, -HALF - .3, HALF + .3, -out - .2, .3), top, LEAD)
    if quay:
        eye_dormer(m, F, 0, top, -.35, 3.4)
        m.relief(F, box(-HALF, top - .1, HALF, 21.5), -out, -.9)
    else:
        # The wall goes on above, level with the storeys beside it.
        eye_dormer(m, F, 0, top, -.5, out - .4, 1.7, 3.6)
        wall(m, F0, 0, box(x - HALF, 17.0, x + HALF, 25.6), [], .4)
        for e in (-1, 1):
            rustic(m, F0, box(x + e * (HALF - .75) - .75, top, x + e * (HALF - .75) + .75, 24.0))
        m.ledge(F0, x - HALF, x + HALF, 24.1, 1.5, 0, 1.0)
        dentils(m, F0, x - HALF, x + HALF, 23.95, 0)
        LV.balustrade(m, F0, x - HALF, x + HALF, 25.6, 1.25, -.05, HALF)
        m.figure_at(F0, "gown_rest", x + (HALF if x < 0 else -HALF), 26.85, -.2, 2.8)


def _under(F, x0, x1, z0, z1):
    """The strip of a plan below a board."""
    return Polygon([F.at([x, 0], z)[:2] for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]).buffer(0).buffer(.001)


def horseman(m, F):
    """The middle dormer towards the river: Mercié's Genius of the Arts of 1877, a bronze horseman in a round niche."""
    y, half, z, deep = 20.2, 3.7, .35, 5.6
    niche = round_top(4.7, 5.2, 0, y + .5, 10)
    m.relief(F, box(-half, y, half, y + 6.3).difference(niche), z - deep, z)
    m.relief(F, niche, z - 1.6, z - 1.5, STONE, sides=False)
    c = np.array(niche.exterior.coords)
    m.relief(F, niche.buffer(.35).difference(niche).intersection(box(-9, y + .5, 9, y + 9)), z, z + .16)
    for e in (-1, 1):
        LV.pilaster(m, F, e * 3.2, .7, y + .1, y + 5.6, .25, z)
        m.figure_at(F, "gown_rest", e * 5.0, y + 1.3, -.2, 2.0)
        m.relief(F, Polygon([(e * half, y), (e * (half + 1.9), y), (e * (half + 1.6), y + 1.0), (e * (half + .6), y + 1.6), (e * half, y + 3.6)]).buffer(0), z - 1.4, z - .3)
    m.ledge(F, -half - .3, half + .3, y + 5.6, .35, z, .2)
    m.ledge(F, -half - .5, half + .5, y + 6.3, .6, z, .6)
    curved_gable(m, F, 0, y + 6.9, half + .5, 2.1, z + .2, 2.6, people=1.35)
    m.buds(F.at([[0, y + 9.4], [-.8, y + 9.0], [.8, y + 9.0], [0, y + 9.9]], z - .1), (.6, .4, .45))
    m.figure_at(F, "ride_robe", 0, y + .55, z - .75, 2.6, VERDIGRIS, turn=72)


def pair(m, F, x):
    """Jouffroy's groups of 1868 on the two piers: the navy of war and that of trade, each a tall woman between two sitting figures."""
    m.block(F, x - 1.5, x + 1.5, -1.5, .5, 0, 2.1)
    m.block(F, x - 1.35, x + 1.35, .5, 3.0, 0, 1.9)
    m.ledge(F, x - 1.4, x + 1.4, 3.0, .35, 1.9, .2)
    for e in (-1, 1):
        E = Frame(F.at([x + e * 1.35, 0], .95), F.r * e)
        m.ledge(E, -.95, .95, 3.0, .35, 0, .2)
    LV.flat(m, _under(F, x - 1.4, x + 1.4, 0, 2.0), 3.33, STONE)
    m.block(F, x - .8, x + .8, 3.3, 4.7, 0, 1.1)
    m.figure_at(F, "gown_raise" if x < 0 else "gown_step", x, 4.7, .75, 4.3, version="whole")
    for e, name in ((-1, "genius"), (1, "youth")):
        m.figure_at(F, name, x + e * .95, 3.35, 1.25, 2.2, version="light")


# --- The Pavillon de Rohan ------------------------------------------------------------------------

DOORS = G.ROHAN_WAYS                                     # u on the street, u on the court, width
HIGH = 8.9                                               # their crowns


def rohan(m, low):
    """Percier and Fontaine's plain front on the Rue de Rivoli (1816 to 1824) with the marshals in its niches, and Lefuel's front on the Carrousel (1854 and later), rich on the left and in the pavilion."""
    g = ROHAN
    street(m, g, low)
    court(m, g, low)
    # The roof: slates from the street to the ridge, the same towards the court on the right of the pavilion, steeper on its left.
    S, C = g.board(11.0, 1), g.board(-9.6, -1)
    for x0, x1 in ((-20.8, -5.2), (5.2, 28.4)):
        slope(m, S, x0, x1, [(-1.3, 25.9), (-3.0, 26.6), (-6.0, 27.6), (-11.0, 28.3)], LEAD)
    slope(m, S, -27.5, -20.8, [(-1.3, 25.9), (-3.0, 26.6), (-6.0, 27.6), (-8.0, 27.9)], LEAD)
    LV.flat(m, g.area(-24.2, 31.7, 9.6, 11.0), 25.9)
    slope(m, C, 5.2, 20.8, [(-1.3, 25.9), (-3.0, 26.6), (-6.0, 27.6), (-9.6, 28.3)], LEAD)
    LV.flat(m, g.area(9.4, 25.0, -9.6, -8.2), 25.9)
    slope(m, C, -28.4, -5.2, [(-.05, 20.42), (-.5, 20.5), (-.6, 20.9), (-4.6, 26.4)])
    slope(m, C, -28.4, -5.2, [(-4.6, 26.4), (-4.65, 26.6), (-9.6, 28.3)], LEAD)
    for x in (-12.55, -20.7):
        stack(m, C, x, -2.9, .85, 2.2, 23.0, 29.6)
    for x in (-10.4, -18.6, 13.0):
        stack(m, S, -x, -4.2, .8, 1.8, 26.6, 29.2)
    stack(m, C, 13.6, -4.2, .8, 1.8, 26.6, 29.2)
    profile = [(-9.6, 20.4), (-5.0, 26.4), (0, 28.3), (8.0, 26.6), (9.7, 25.9), (11.0, 25.9)]
    ends(m, g, -24.2, -1, profile, 12.0)
    ends(m, g, 25.0, 1, [(-9.6, 25.9), (-8.0, 26.6), (0, 28.3), (8.0, 26.6), (9.7, 25.9), (11.0, 25.9)], 12.0)
    ends(m, g, 31.7, 1, [(3.0, 27.8), (8.0, 26.6), (9.7, 25.9), (11.0, 25.9)], 12.0)
    B = Frame((*g.xy(28.35, 3.0), 0), (*(-g.V), 0))
    m.relief(B, box(-3.35, 12, 3.35, 27.8), -.02, 0, sides=False)
    # The pavilion above the roofs.
    for x, way in ((-5.2, -1), (5.2, 1)):
        E = Frame((*g.xy(g.u0 + x, -2.3), 0), (*(g.U * way), 0))
        m.relief(E, box(-9.9, 19.0, 9.9, 27.6), -.3, 0)
        m.ledge(E, -9.9, 9.9, 26.4, 1.2, 0, .6)
    N = g.board(7.6, 1)
    m.relief(N, box(-5.2, 25.0, 5.2, 27.6), -.3, 0)
    m.ledge(N, -5.6, 5.6, 26.4, 1.2, 0, .6)
    LV.flat(m, g.area(g.u0 - 5.4, g.u0 + 5.4, -12.0, 7.7), 27.55)
    tall_roof(m, g, g.u0 - 4.7, g.u0 + 4.7, -8.6, 7.0, 27.6, 27.6, 3.3, -6.0, 4.4, 33.0)
    for x in (-3.9, 3.9):
        stack(m, C, x, .1, .95, 2.4, 27.5, 33.6)
        stack(m, N, x, -.6, .95, 2.4, 27.5, 33.6)
    lantern(m, (*g.xy(g.u0, -.8), 33.3), 1.05, 7.6)
    m_of[0] = m
    ways(g, [(a, b, w, HIGH) for a, b, w in DOORS[:3] + DOORS[4:]], 11.0, -9.6)
    ways(g, [(DOORS[3][0], DOORS[3][1], DOORS[3][2], HIGH)], 11.5, -12.4)
    return shapely.union_all([g.area(-24.2, 25.0, -9.6, 11.0), g.area(25.0, 31.7, 3.0, 11.0), g.area(g.u0 - 4.7, g.u0 + 4.7, 11.0, 11.5), g.area(g.u0 - 5.2, g.u0 + 5.2, -12.4, -9.6)])


def street(m, g, low):
    import fronts as FR
    F = g.board(11.0, 1)
    x_of = [-(a - g.u0) for a, _, _ in DOORS] + [-24.4]                          # the last one is shut
    x0, x1 = -27.5, 28.4
    holes, arches = [], []
    for x, (_, _, w) in zip(x_of, [*DOORS, DOORS[-1]]):
        middle = abs(x) < 1
        B = F.moved(z=.5) if middle else F
        hole = round_top(w, HIGH - low, x, low, 10)
        arches.append(hole)
        ring(m, B, x, w, HIGH - w / 2, .55, 13, out=.2)
        if x == -24.4:
            m.relief(F, hole, -.5, -.48, DARK, sides=False)
        for e in (-1, 1):
            m.relief(B, box(x + e * (w / 2 + .5) - .5, HIGH - w / 2 - .4, x + e * (w / 2 + .5) + .5, HIGH - w / 2), 0, .22)
        window = LV.opening(m, B, x, 2.3, (11.9, 5.7, "flat", "", 1), 0)
        attic = LV.opening(m, B, x, 1.45, (20.3, 2.2, "arch" if not middle else "flat", "", 1), 0)
        holes += [] if middle else [hole, window, attic]
        for e in (-1, 1):
            m.block(B, x + e * 1.55 - .16, x + e * 1.55 + .16, 12.0, 18.4, 0, .16)
        if middle:
            wall(m, B, 0, box(-4.7, low, 4.7, 25.9), [hole, window, attic], .6)
            rustic(m, B, box(-2.9, .9, 2.9, 10.0).difference(hole.buffer(.62)), out=.1)
            for e in (-1, 1):
                rustic(m, B, box(e * 3.8 - .9, 0, e * 3.8 + .9, 24.2), out=.22, step=.58)
                S = Frame(F.at([e * 4.7, 0], .25), F.r * e)
                m.relief(S, box(-.25, low, .25, 25.9), -.1, 0, sides=False)
            m.buds(B.at([[0, HIGH + .25], [-.45, HIGH + .15], [.45, HIGH + .15]], .3), (.36, .3, .34))
            for y, thick, out in LINES:
                around(m, B, y, thick, out, -4.7, 4.7, .5)
            dentils(m, B, -4.7, 4.7, 24.2, 0)
            dentils(m, B, -4.7, 4.7, 18.3, 0)
            LV.balustrade(m, B, -4.7, 4.7, 25.9, 1.3, -.05, 4.7)
            name(m, B)
    every = shapely.union_all(arches)
    niches = []
    for i, x in enumerate((-20.4, -12.4, 12.4, 20.6)):
        for y, high in ((2.7, 3.9), (12.5, 3.9)):
            q = round_top(1.55, high, x, y, 6)
            niches.append(q)
            m.relief(F, q, -.75, -.73, sides=False)
            m.relief(F, q.buffer(.2).difference(q), -.76, -.5, front=False)                  # the wall is only .5 thick
            m.relief(F, q.buffer(.16).difference(q).intersection(box(x - 2, y, x + 2, y + 9)), 0, .1)
            m.block(F, x - .55, x + .55, y, y + .3, -.6, .1)
            m.figure_at(F, SOLDIERS[(i * 2 + (y > 5)) % len(SOLDIERS)], x, y + .3, -.2, 2.55, version="light", flip=i % 2 == 1)
        # Arms among flags, between the small windows.
        FR.trophy(m, F, x, 20.0, .05, 3.3)
    for a, b in ((x0, -4.7), (4.7, x1)):
        part = box(a, low, b, 25.9)
        wall(m, F, 0, part, [q for q in holes + niches if q.intersects(part)], .5)
        rustic(m, F, box(a, .9, b, 10.0).difference(shapely.union_all([every.buffer(.62), *[q.buffer(.25) for q in niches]])), out=.1)
        m.relief(F, box(a, low, b, .9).difference(every), 0, .25)
        for y, thick, out in LINES:
            m.ledge(F, a, b, y, thick, 0, out)
        dentils(m, F, a, b, 24.2, 0)
        dentils(m, F, a, b, 18.3, 0)
        LV.balustrade(m, F, a, b, 25.9, 1.3, -.05, 4.1)


LINES = ((11.0, .55, .28), (18.7, .75, .7), (24.5, 1.4, 1.0))                     # sill, cornice of the first floor, cornice
SOLDIERS = ("marshal", "soldier", "coat_stand", "sabre", "coat_point", "marshal", "soldier", "coat_stand")


def name(m, F):
    import lettering as LE
    LE.word(m, F, "cinzel", "PAVILLON DE ROHAN", 0, 10.15, .52, .0, .03, DARK, fit=5.4)


def court(m, g, low):
    F = g.board(-9.6, -1)
    left = [b - g.u0 for _, b, _ in DOORS[:3]]
    right = [b - g.u0 for _, b, _ in DOORS[4:]]
    # Left of the pavilion: one order of tall pilasters in pairs, and a wide round gable over every second arch.
    holes = []
    for x, w in zip(left, [w for _, _, w in DOORS[:3]]):
        hole = round_top(w, HIGH - low, x, low, 10)
        holes += [hole, LV.opening(m, F, x, 2.0, (12.7, 5.6, "flat", "", 1), 0)]
        m.relief(F, hole.buffer(.45).difference(hole).intersection(box(x - 4, HIGH - w / 2, x + 4, 12)), 0, .18)
        for e in (-1, 1):
            m.relief(F, box(x + e * (w / 2 + .3) - .3, HIGH - w / 2 - .4, x + e * (w / 2 + .3) + .3, HIGH - w / 2), 0, .24)
        m.block(F, x - 1.5, x + 1.5, 12.2, 12.6, 0, .3)
    wall(m, F, 0, box(-28.4, low, -5.2, 20.4), holes, .5)
    for x in ((left[1] + left[2]) / 2, (left[0] + left[1]) / 2):
        m.block(F, x - 2.1, x + 2.1, low, 2.0, 0, .5)
        m.ledge(F, x - 2.1, x + 2.1, 2.0, .3, .5, .12)
        for e in (-1, 1):
            LV.pilaster(m, F, x + e * 1.15, 1.05, 2.3, 17.2, .42)
        around(m, F.moved(z=.45), 17.2, 1.3, .16, x - 1.75, x + 1.75, .45)
        m.block(F, x - 1.75, x + 1.75, 17.2, 19.0, 0, .45)
    LV.pilaster(m, F, -5.95, .95, 2.3, 17.2, .42)
    LV.pilaster(m, F, -27.9, .95, 2.3, 17.2, .42)
    m.ledge(F, -28.4, -5.2, 19.0, 1.4, 0, 1.0)
    dentils(m, F, -28.4, -5.2, 18.85, 0)
    curved_gable(m, F, left[1], 20.4, 6.6, 3.3, .3, 3.0, people=1.9)
    # Right of it: three plain storeys as on the street, with small gables.
    holes = []
    for x, w in zip(right, [w for _, _, w in DOORS[4:]]):
        hole = round_top(w, HIGH - low, x, low, 10)
        holes += [hole, LV.opening(m, F, x, 1.95, (12.7, 4.6, "flat", "gable", 1), 0), LV.opening(m, F, x, 1.35, (20.3, 2.2, "arch", "", 1), 0)]
        ring(m, F, x, w, HIGH - w / 2, .6, 13)
        m.buds(F.at([[x - w * .55, HIGH - .2], [x + w * .55, HIGH - .2]], .1), (.5, .3, .5))
    wall(m, F, 0, box(5.2, low, 20.8, 25.9), holes, .5)
    m.relief(F, box(5.2, low, 20.8, .9).difference(shapely.union_all(holes)), 0, .25)
    for y, thick, out in ((9.6, .4, .2), (11.0, .7, .5), (18.8, .5, .3), (24.5, 1.4, 1.0)):
        m.ledge(F, 5.2, 20.8, y, thick, 0, out)
    dentils(m, F, 5.2, 20.8, 24.2, 0)
    x = (right[0] + right[1]) / 2
    for e in (-1, 1):
        LV.pilaster(m, F, x + e * .95, .75, 1.0, 9.5, .3)
    m.relief(F, disc(x, 7.2, .5, 4), 0, .2)
    LV.balustrade(m, F, 5.2, 20.8, 25.9, 1.3, -.05, 5.2)
    m.figure_at(F, "gown_rest", 6.4, 27.2, -.2, 2.4)
    m.figure_at(F, "gown_rest", x, 27.2, -.2, 2.4)
    # The pavilion.
    P = g.board(-12.4, -1)
    w, half, deep = DOORS[3][2], 5.2, 2.8
    c = DOORS[3][1] - g.u0
    hole = round_top(w, HIGH - low, c, low, 10)
    window = LV.opening(m, P, 0, 2.3, (12.2, 5.7, "flat", "", 1), 0)
    body(m, P, -half, half, low, 19.2, [hole, window], deep + .1)
    rustic(m, P, box(-half, .9, half, 9.3).difference(hole.buffer(.75)), out=.12)
    m.relief(P, box(-half, low, half, .9).difference(hole), 0, .3)
    ring(m, P, c, w, HIGH - w / 2, .7, 13)
    m.buds(P.at([[c, HIGH + .5], [c - 1.5, HIGH - .1], [c + 1.5, HIGH - .1]], .3), (.55, .3, .45))
    q = box(-2.3, 9.95, 2.3, 10.75)
    m.relief(P, q.difference(q.buffer(-.1, join_style="mitre")), 0, .1)
    import lettering as LE
    LE.word(m, P, "cinzel", "PAVILLON DE ROHAN", 0, 10.17, .34, .0, .03, DARK, fit=3.7)
    around(m, P, 11.0, .9, .8, -half, half, deep)
    railing(m, P, -half - .6, half + .6, 11.9, .7)
    for e in (-1, 1):
        carved(m, P, e * 1.9, 12.4, 17.2, .75)
        for q in (2.95, 4.2):
            LV.pilaster(m, P, e * q, .85, 11.9, 17.9, .3)
    around(m, P, 17.9, .4, .2, -half, half, deep)
    around(m, P, 19.0, 1.4, .95, -half, half, deep)
    dentils(m, P, -half, half, 18.85, 0)
    LV.flat(m, _under(P, -half - .3, half + .3, -deep - .2, .3), 20.4, LEAD)
    # Its upper storey: a round window between columns in pairs, under a round gable with the arms of the emperor.
    T = P.moved(z=-1.5)
    e_ = eye(m, T, 0, 22.5, 1.0, .5)
    m.relief(T, box(-1.8, 20.4, 1.8, 24.6).difference(e_), -.6, .5)
    m.relief(T, box(-half + .4, 20.4, half - .4, 27.6).difference(box(-1.7, 20.4, 1.7, 24.5)), -1.4, 0)
    m.ledge(T, -2.2, 2.2, 24.6, .4, .5, .35)
    m.relief(T, bowed(0, 25.0, 1.9, .8), 0, .8)
    for e in (-1, 1):
        for q in (2.95, 4.15):
            m.block(T, e * q - .5, e * q + .5, 20.4, 21.1, 0, 1.05)
            column(m, T.at([e * q, 21.1], .55), .38, 5.1)
        m.block(T, e * 3.55 - 1.2, e * 3.55 + 1.2, 26.2, 27.3, 0, 1.05)
        t = Polygon([(e * (half + .4), 20.4), (e * 1.6, 20.4), (e * 1.6, 22.1), (e * 2.4, 22.1)]).buffer(0)
        m.relief(P, t, -1.4, .1)
        m.relief(P, t.difference(t.buffer(-.28, join_style="mitre")), .1, .4)
    m.block(T, -half + .4, half - .4, 26.6, 27.3, 0, .55)
    m.ledge(T, -half, half, 27.1, .5, .75, .6)
    curved_gable(m, T, 0, 27.6, half, 2.7, .9, 4.2, people=2.3)
    m.figure_at(T, "gown_rest", 0, 25.8, 1.1, 1.9)


# --- The Cour Carree ------------------------------------------------------------------------------

CARREE = Gate(((651475.0, 6862466.0), -18.9), 0.0, [box(0, 0, 1, 1)])           # only its axes are used
STOREYS = {"low": ((2.0, 4.6, "arch", "", 1), 1.75), "main": ((9.9, 4.9, "flat", "gable", 1), 1.75), "up": ((18.9, 2.9, "arch", "", 1), 1.5)}
MOULDINGS = ((.0, .8, .25), (7.9, .9, .5), (17.0, .4, .2), (22.9, .4, .2), (24.7, 1.9, 1.0))


def where(q):
    """A place of louvre.py in the axes of the court."""
    d = np.array(q) - CARREE.c
    return float(d @ CARREE.U), float(d @ CARREE.V)


def medallion(m, F, x, y, r=1.05):
    m.relief(F, disc(x, y, r, 6), 0, .08)
    m.relief(F, disc(x, y, r, 6).difference(disc(x, y, r - .22, 6)), .08, .26)
    # A head in it, and a ribbon tied above.
    m.lathe(F.at([x, y - r * .5], .1), [(r * .5, 0), (r * .42, r * .2), (r * .16, r * .32), (r * .2, r * .45), (r * .3, r * .7), (r * .24, r * .95), (.02, r * 1.05)], 8, wide=(1.0, .5), along=F.n)
    for e in (-1, 1):
        m.relief(F, Polygon([(x, y + r), (x + e * r * .45, y + r * 1.32), (x + e * r * .5, y + r * 1.02)]), 0, .14)


def on_the_street(m, a, b, top, gates, low):
    """A piece of the front on the Rue de Rivoli, as Le Vau and Perrault left it and Blondel engraved it in 1756: plain walls with five windows between parts that stand out, which have chains of rough stone at their corners and three windows
    each. In the middle a door and a tall window under a gable. The block at the eastern corner belongs to the colonnade already: pilasters, and medallions for the upper windows."""
    F, l = LV.between(a, b)
    half = l / 2
    u, v = where((np.array(a) + b) / 2)
    block, middle = l < 22 and u > 61 or v < 0, 21.6 < l < 25
    if l > 30:
        xs, chains = (-.44 * l, -.22 * l, 0, .22 * l, .44 * l), []
    elif middle:
        xs, chains = (-5.6, 5.6), [(-half, -half + 3.3), (half - 3.3, half)]
    elif l < 18:
        xs, chains = (-3.95, 0, 3.95), [(-half, -half + 1.35), (half - 1.35, half)]
    else:
        xs, chains = (-4.9, 0, 4.9), [] if block else [(-half, -half + 1.9), (half - 1.9, half)]
    holes = []
    for i, x in enumerate(xs):
        for k in ("low", "main") if block or middle else ("low", "main", "up"):
            floor, w = STOREYS[k]
            holes.append(LV.opening(m, F, x, w, floor, i))
        if block or middle:
            medallion(m, F, x, 20.6)
    if middle:
        for (at, w, high) in gates:
            x = float((np.array(at) - F.o[:2]) @ F.r[:2])
            door = round_top(w, high, x, -1.5, 10)
            holes.append(door)
            ring(m, F, x, w, high - 1.5 - w / 2, .75, 13, out=.22)
            rustic(m, F, box(x - 3.4, .9, x + 3.4, 7.7).difference(door.buffer(.8)), out=.1)
        holes.append(LV.opening(m, F, 0, 3.2, (9.6, 9.6, "arch", "", 1), 0))
        m.relief(F, round_top(4.3, 10.4, 0, 9.4, 10).difference(round_top(3.6, 9.9, 0, 9.5, 10)), 0, .3)
        for e in (-1, 1):
            carved(m, F, e * 2.75, 10.2, 18.6, .8)
        medallion(m, F, 0, 20.7, .62)
    wall(m, F, 0, box(-half - .02, low, half + .02, top), holes, .36)
    for x0, x1 in chains:
        for y0, y1 in ((.9, 7.8), (8.9, 22.8)):
            rustic(m, F, box(x0, y0, x1, y1), out=.2, step=.66, joint=.12)
    if block:
        for x in (-9.5, -7.35, -2.45, 2.45, 7.35, 9.5):
            if abs(x) < half - .4:
                LV.pilaster(m, F, x, 1.1, 8.9, 22.6, .4)
    clear = shapely.union_all([q for q in holes if q.area > 20]).buffer(.3) if middle else Polygon()
    for y, thick, out in MOULDINGS:
        if y == 17.0 and block:
            continue
        for q in shapely.get_parts(LineString([(-half - out * .4, y + .2), (half + out * .4, y + .2)]).difference(clear)):
            m.ledge(F, q.bounds[0], q.bounds[2], y, thick, 0, out)
    dentils(m, F, -half, half, 24.45, 0, .9)
    if not middle:
        LV.balustrade(m, F, -half, half, top, 1.5, -.05, l / max(round(l / 4.9), 1))


def gables(m, top):
    """The gables over the middles of the court's sides, and of its fronts on the river and on the street."""
    import figures
    g = CARREE
    U, V = g.U, g.V
    for u, v, n, half in ((-1.9, 79.25, V, 11.6), (-3.0, -93.85, -V, 9.9), (-2.0, 54.65, -V, 10.1), (-2.85, -63.2, V, 10.1), (56.4, -5.15, -U, 10.2)):
        F = Frame((*g.xy(u, v), 0), (*n, 0))
        high, z = 4.3, .15
        t = Polygon([(-half - .5, top), (half + .5, top), (0, top + high)])
        m.relief(F, t, z - 1.1, z)
        for e in (-1, 1):
            # Its slopes, with their moulding.
            d = np.array([half + .5, high]) / np.hypot(half + .5, high)
            q = np.array([[-half - .9, top], [0, top + high + .37], [0, top + high - .75], [-half + 1.9, top]])
            m.relief(F, Polygon(q * [-e, 1]), z - 1.1, z + .75)
        m.ledge(F, -half - .5, half + .5, top - .35, .35, z, .75)
        figures.pediment(m, F, half - 2.2, top + .02, lambda x: max(high - .95 - abs(x) * high / (half + .5), .05), STONE, int(abs(u) * 7), z + .05, middle=("seated_gown",))
        # The roof behind it, back to that of the wing.
        a, b, c = (Frame(F.o, F.n).at(np.array(k, float), z - 1.05) for k in ((-half - .9, top), (0, top + high + .37), (half + .9, top)))
        back = F.at(np.array([0, top + high - .6]), z - 9.5)
        for p, q in ((a, b), (b, c)):
            low = p if p is a else q
            foot = low - F.n * 9
            tri = [(p, q, back), (low, back, foot)]
            for w in tri:
                k = np.cross(w[1] - w[0], w[2] - w[0])
                k /= max(np.linalg.norm(k), 1e-9)
                m.add([w], [k if k[2] > 0 else -k], LEAD)


def draw(m, part_of):
    """Both gates. part_of: says which part of the palace something belongs to, by its name. Returns what stands on the ground, with the ways still closed."""
    import figures
    m.figure_at = lambda F, name, x, y, z, high, finish=STONE, **more: figures.put(m, F, name, x, y, z, high, finish, **{"version": "light", **more})
    out = []
    for which, part in ((guichets, "denon"), (rohan, "marsan")):
        m.part = part_of(part)
        out.append(which(m, -1.5))
    del m.figure_at
    return shapely.union_all(out)
