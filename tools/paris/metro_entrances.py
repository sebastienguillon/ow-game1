"""The stairs of the métro in the sidewalks, some 600 of them, as they were in 1984.

`metro_entrances.txt` lists them: what kind, where, which way one goes down, how large. The places come from the street survey, which draws the low wall around each as a U, and the
laser scan, which sees down into the opening. A few were measured on the photo by hand. The kinds:
    g   Guimard's railing of 1900, with two red lamps and his sign (where they stood in 1984: the one at Bolivar was still at Barbès, the one at Châtelet is of 2000)
    a b the two of his with a glass roof that are left, at Abbesses and at the Porte Dauphine (metro_roofs.py draws the roof)
    s   a stone balustrade, on the great squares
    n   the Nord-Sud company of 1910 (today's lines 12 and 13)
    v d a plain railing with a mast: the Val d'Osne's of about 1920, or Dervaux's of 1924
    m   the 1970s: a yellow M. Mostly long and narrow ones, which got an escalator later
    p   a railing and nothing else: underpasses, and stairs far from a station
    h   no ironwork at all, because they are inside a house (plumet.py)

The stone, the steps and a bit of the corridor go into the mesh of the chunk, which has a hole there (`cut`). The ironwork is instanced (metro_ironwork.py). One walks down on a ramp, as on all
stairs, to a folding gate that is closed. Nothing else may stand there: `plans` belongs to what paths, parked cars, trees and street furniture keep clear of.
"""
import math
import os

import numpy as np
import shapely

import ground as G
import metro_ironwork as MI

TABLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "metro_entrances.txt")
KERB = .34                          # how high the stone stands above the highest ground around it (m)
RISE, DEEP = .165, 3.3              # of a step, and of the corridor's floor
LINTEL = .62                        # from the street down to the ceiling
CORRIDOR = 2.6                      # how far it goes on behind the opening
STONE, TILES, PLAIN, CEILING, IRON, NOSING = range(6)
COLOR = {STONE: (.50, .48, .43), TILES: (.66, .655, .61), PLAIN: (.30, .29, .27), CEILING: (.55, .54, .50), IRON: (.014, .045, .024), NOSING: (.075, .07, .065)}
TILED = 14                          # a style of paris.gdshader; its first number: 0 white tiles, 1 plain, 2 the ceiling. The deeper, the more light of the lamps; alpha: which share of it gets there
_read = []


class Entrance:
    def __init__(self, line):
        kind, x, y, angle, wide, long_, self.station = line.rstrip("\n").split(";")
        self.kind, self.wide, self.long = kind, float(wide), float(long_)
        a = math.radians(float(angle))
        self.o, self.d = np.array([float(x), float(y)]), np.array([math.cos(a), math.sin(a)])
        self.r = np.array([self.d[1], -self.d[0]])                       # to the right of whoever goes down
        self.thick = .30 if self.wide > 2.4 else .22
        self.inner = self.wide / 2 - self.thick
        self.plan = shapely.Polygon([self.xy(-self.wide / 2, 0), self.xy(self.wide / 2, 0), self.xy(self.wide / 2, self.long), self.xy(-self.wide / 2, self.long)])
        self.mouth = shapely.Polygon([self.xy(-self.inner, -2.2), self.xy(self.inner, -2.2), self.xy(self.inner, 0), self.xy(-self.inner, 0)])

    def xy(self, x, s):
        """A place: x to the right, s along the way down."""
        return self.o + self.r * x + self.d * s

    def at(self, x, s, z):
        x, s, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(s, float), np.asarray(z, float))
        return np.stack([self.o[0] + self.r[0] * x + self.d[0] * s, self.o[1] + self.r[1] * x + self.d[1] * s, z], axis=-1)

    def turned(self, x, s):
        """A direction."""
        return np.array([*(self.r * x + self.d * s), 0.0])


def everyone():
    if not _read:
        with open(TABLE, encoding="utf-8") as f:
            _read.extend(Entrance(l) for l in f if l.strip() and not l.startswith("#"))
    return _read


def near(frame):
    return [e for e in everyone() if e.plan.intersects(frame)]


def plans(frame=None):
    """What nobody else may use: the stone and what is inside it."""
    return shapely.union_all([e.plan for e in everyone() if frame is None or e.plan.intersects(frame)])


def mouths(frame):
    """Where people come and go: no bench, lamp or tree right before the stairs."""
    return shapely.union_all([e.mouth for e in near(frame)])


# --- The hole in the ground ---------------------------------------------------------------------------

def cut(t, here, stairs):
    """The finished ground without what lies inside these entrances. The low walls that the survey draws there go: the stone kerb takes their place, and what was under them beside it is paved."""
    if not here:
        return t
    low = np.isin(t["kind"], (G.WALL,))
    p = t["pos"]
    at = p[:, :, :2].mean(axis=1)
    small = np.flatnonzero(low & shapely.contains_xy(shapely.union_all([e.plan.buffer(.40) for e in here]), *at.T))
    under = shapely.union_all(shapely.polygons(p[small][:, :, :2])) if len(small) else shapely.Polygon()
    keep = np.ones(len(p), bool)
    keep[small] = False
    t = {**t, "pos": p[keep], "kind": t["kind"][keep]}
    q = shapely.contains_xy(shapely.union_all([e.plan.buffer(.45) for e in here]), *t["quad"][:, :, :2].mean(axis=1).T)
    t = {**t, **{k: t[k][~q] for k in ("quad", "quad_normal", "quad_kind")}}
    t = stairs.cut(t, [e.plan for e in here], (*stairs.WALKED, G.STREET, G.GUTTER, G.CURB, G.WALL))
    # What lay under those walls outside the kerb.
    rest = under.difference(shapely.union_all([e.plan.buffer(-.01, join_style="mitre") for e in here]))
    rest = [g for g in shapely.get_parts(rest) if g.geom_type == "Polygon" and g.area > 1e-4]
    if rest:
        c = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(np.array(rest, dtype=object)))).reshape(-1, 4, 2)[:, :3]
        a = (c[:, 1, 0] - c[:, 0, 0]) * (c[:, 2, 1] - c[:, 0, 1]) - (c[:, 1, 1] - c[:, 0, 1]) * (c[:, 2, 0] - c[:, 0, 0])
        c[a < 0] = c[a < 0][:, ::-1]
        c = c[np.abs(a) > 1e-6]
        ok = np.isin(t["kind"], stairs.WALKED) & shapely.intersects_xy(shapely.union_all([e.plan.buffer(2.5) for e in here]), *t["pos"][:, :, :2].mean(axis=1).T)
        if ok.any() and len(c):
            from scipy.spatial import cKDTree
            v = t["pos"][ok].reshape(-1, 3)
            far, k = cKDTree(v[:, :2]).query(c.reshape(-1, 2), k=3)
            w = 1 / np.maximum(far, .02)
            z = (v[k, 2] * w).sum(axis=1) / w.sum(axis=1)
            more = np.column_stack([c.reshape(-1, 2), z]).reshape(-1, 3, 3)
            t = {**t, "pos": np.concatenate([t["pos"], more.astype(t["pos"].dtype)]), "kind": np.concatenate([t["kind"], np.full(len(more), G.SIDEWALK, t["kind"].dtype)])}
    return t


# --- What is built there ------------------------------------------------------------------------------

class Works:
    """The stone, the tiles and what stops people, of one entrance."""

    def __init__(self, e, street, lowest, highest, deep=DEEP, corridor=CORRIDOR):
        """street: the height at the mouth; lowest, highest: of the ground around."""
        self.e, self.q, self.n, self.c, self.f = e, [], [], [], []
        self.ramp, self.solid, self.rows = [], [], []
        self.street, self.top = street, highest + KERB
        a, b, L, T = e.inner, e.wide / 2, e.long, e.thick
        floor, ceiling = street - deep, min(street, lowest) - LINTEL
        # The steps. Under the lintel there must be room for a head.
        run = L - T - .30
        count = int(round(deep / RISE))
        inside = min(count, max(int(math.ceil((deep - .75) / RISE)), 1))
        tread = float(np.clip(run / inside, .235, .315))
        s0 = .30 if run / inside > .235 else .12
        steps = s0 + tread * np.arange(count + 1)
        end = max(L + corridor, steps[-1] + .9)
        level = lambda k: street - RISE * k                                   # of the tread behind riser k
        for k in range(count):                                                # riser k drops from level k to level k + 1
            z0, z1 = level(k), max(level(k + 1), floor)
            self.quad([(-a, steps[k], z1), (a, steps[k], z1), (a, steps[k], z0), (-a, steps[k], z0)], (0, 1), PLAIN, .8)
            s1 = steps[k + 1] if k < count - 1 else end
            self.quad([(-a, steps[k], z1), (a, steps[k], z1), (a, s1, z1), (-a, s1, z1)], None, PLAIN)
            if k < count - 1:                                                  # the rough strip along its edge, or all steps run into each other from above
                self.quad([(-a, s1 - .055, z1 + .002), (a, s1 - .055, z1 + .002), (a, s1 - .015, z1 + .002), (-a, s1 - .015, z1 + .002)], None, NOSING)
        self.quad([(-a, 0, street), (a, 0, street), (a, steps[0], street), (-a, steps[0], street)], None, STONE)
        # Its sides: stone above, tiles below, in strips that follow the steps.
        cuts = np.unique(np.round(np.concatenate([[0, L - T, end], steps[1:][steps[1:] < end]]), 4))
        lip = min(street, lowest) - .12
        foot = lambda s: street if s < steps[0] else max(level(int(np.searchsorted(steps, s, "right"))), floor)
        for x, way in ((-a, 1), (a, -1)):
            self.quad([(x, 0, lip), (x, L - T, lip), (x, L - T, self.top), (x, 0, self.top)], (way, 0), STONE)
            for u, v in zip(cuts[:-1], cuts[1:]):
                z0, z1 = foot((u + v) / 2) - .03, lip if v <= L - T + 1e-6 else ceiling
                if z1 - z0 > .01:
                    self.quad([(x, u, z0), (x, v, z0), (x, v, z1), (x, u, z1)], (way, 0), TILES)
        # The kerb around it.
        base = min(lowest, street) - .35
        for x0, x1 in ((-b, -a), (a, b)):
            self.level(x0, x1, 0, L, self.top)
            self.quad([(x0, 0, base), (x1, 0, base), (x1, 0, self.top), (x0, 0, self.top)], (0, -1), STONE)
        self.level(-a, a, L - T, L, self.top)
        for x, way in ((-b, -1), (b, 1)):
            self.quad([(x, 0, base), (x, L, base), (x, L, self.top), (x, 0, self.top)], (way, 0), STONE)
        self.quad([(-b, L, base), (b, L, base), (b, L, self.top), (-b, L, self.top)], (0, 1), STONE)
        # The lintel curves back under the street. The corridor behind it.
        curve = [(L - T, self.top), (L - T, ceiling + .52), (L - T + .03, ceiling + .30), (L - T + .12, ceiling + .10), (L - T + .28, ceiling)]
        for (s_, z_), (s1, z1) in zip(curve[:-1], curve[1:]):
            d = np.array([z1 - z_, -(s1 - s_)])                               # out of the stone: towards the mouth, and down
            self.quad([(-a, s_, z_), (a, s_, z_), (a, s1, z1), (-a, s1, z1)], (0, d[0] / math.hypot(*d), d[1] / math.hypot(*d)), STONE)
        self.quad([(-a, L - T + .28, ceiling), (a, L - T + .28, ceiling), (a, end, ceiling), (-a, end, ceiling)], (0, 0, -1), CEILING)
        gate, high = min(a - .12, 1.35), 2.2
        for x0, x1, z0, z1 in ((-a, -gate, floor, ceiling), (gate, a, floor, ceiling), (-gate, gate, floor + high, ceiling)):
            if x1 - x0 > .01 and z1 - z0 > .01:
                self.quad([(x0, end, z0), (x1, end, z0), (x1, end, z1), (x0, end, z1)], (0, -1), TILES)
        back = end + 1.7                                                       # it goes on in the dark
        for x, way in ((-gate, 1), (gate, -1)):
            self.quad([(x, end, floor), (x, back, floor), (x, back, floor + high), (x, end, floor + high)], (way, 0), TILES, .35)
        self.quad([(-gate, end, floor), (gate, end, floor), (gate, back, floor), (-gate, back, floor)], None, PLAIN, .4)
        self.quad([(-gate, end, floor + high), (gate, end, floor + high), (gate, back, floor + high), (-gate, back, floor + high)], (0, 0, -1), CEILING, .2)
        self.quad([(-gate, back, floor), (gate, back, floor), (gate, back, floor + high), (-gate, back, floor + high)], (0, -1), TILES, .12)
        # Handrails.
        last = steps[-1]
        rails = [(-a + .07, 0), (a - .07, 0)] + ([(0.0, 1)] if e.wide > 3.5 else []) + ([(-a / 2, 1), (a / 2, 1)] if e.wide > 7 else [])
        for x, posts in rails:
            p, q = np.array([x, .15, street + .88]), np.array([x, last + .1, floor + .88])
            self.bar(p, q, .021)
            for s in (np.arange(.45, last, 1.7) if posts else np.arange(.9, last, 1.9)):
                z = street + .88 - (street - floor) * (s - .15) / (last - .05)
                self.bar(np.array([x, s, foot(s) - .02]), np.array([x, s, z]), .016) if posts else self.bar(np.array([x, s, z]), np.array([math.copysign(a, x), s, z - .05]), .012)
        # What stops people, and what they walk on.
        h = self.top + .98
        for x0, s_, x1, s1, z0 in ((-b, 0, -b, L, base), (b, 0, b, L, base), (-b, L, b, L, base), (-a, 0, -a, end, floor), (a, 0, a, end, floor), (-a, end, a, end, floor), (-a, L - T, a, L - T, ceiling), (-b, 0, -a, 0, base), (a, 0, b, 0, base)):
            up = h if s1 <= L else ceiling
            self.solid.append(e.at([x0, x1, x1, x0], [s_, s1, s1, s_], [z0, z0, up, up]))
            if s1 > L and s_ < L:                                             # above the ceiling, as far as the opening goes
                self.solid.append(e.at([x0, x1, x1, x0], [0, L, L, 0], [ceiling, ceiling, h, h]))
        self.solid.append(e.at([-a, a, a, -a], [L - T, L - T, end, end], ceiling))
        self.ramp = [e.at([-a, a, a, -a], [s0 - .3, s0 - .3, last, last], [street, street, floor, floor]), e.at([-a, a, a, -a], [last, last, end, end], floor)]
        s1 = L - T - .1                                                        # as far as one sees the sky: this goes into the heights to stand on
        z1 = street - deep * min((s1 - s0 + .3) / (last - s0 + .3), 1)
        self.slope = e.at([.2 - a, a - .2, a - .2, .2 - a], [s0, s0, s1, s1], [street, street, z1, z1])
        self.lead = e.at([-a, a, a, -a], [s0 - .3, s0 - .3, -.5, -.5], [street, street, street - .15, street - .15])
        self.end, self.gate, self.floor, self.ceiling = end, gate, floor, ceiling
        self.furnish()

    def quad(self, q, way, finish, light=1.0):
        """way: the normal (x, s[, z]), or None for up."""
        q = np.array(q, float)
        n = np.array([0.0, 0, 1]) if way is None else self.e.turned(*way[:2]) + [0, 0, way[2] if len(way) > 2 else 0]
        self.q.append(self.e.at(q[:, 0], q[:, 1], q[:, 2]))
        self.n.append(n)
        self.c.append((*COLOR[finish], light if finish in (TILES, PLAIN, CEILING, NOSING) else 0.0))
        self.f.append(finish)

    def level(self, x0, x1, s0, s1, z):
        self.quad([(x0, s0, z), (x1, s0, z), (x1, s1, z), (x0, s1, z)], None, STONE)

    def bar(self, a, b, r):
        d = (b - a) / np.linalg.norm(b - a)
        u = np.cross(d, [0, 0, 1.0]) if abs(d[2]) < .9 else np.array([1.0, 0, 0])
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        for m, k in ((u, v), (v, -u), (-u, -v), (-v, u)):
            self.quad([a + (m + k) * r, b + (m + k) * r, b + (m - k) * r, a + (m - k) * r], tuple(m), IRON)

    def put(self, kind, x, s, z, way, size=1.0):
        """way: the direction (x, s) its front looks."""
        w = self.e.turned(*way)
        self.rows.append((kind, (*self.e.xy(x, s), z, math.atan2(w[1], w[0]), 0.0, size, 0.0)))

    def line(self, kind, a, b, way):
        """Bays from a to b (x, s)."""
        a, b = np.array(a, float), np.array(b, float)
        long_ = math.dist(a, b)
        n = max(int(round(long_)), 1)
        for k in range(n):
            self.put(kind, *(a + (b - a) * (k + .5) / n), self.top, way, long_ / n)

    def furnish(self):
        e, L, T, top = self.e, self.e.long, self.e.thick, self.top
        m = e.wide / 2 - T / 2                                                # the middle of the kerb
        for x in np.linspace(-1, 1, 4 if e.inner > 1.1 else 2) * (e.inner - .38):
            self.put("metro_lamp", x, L - T + .035, self.ceiling + .32, (0, -1))
        for x in (-.5, .5):
            self.put("metro_grille", x * self.gate, self.end + .02, self.floor, (0, -1), self.gate)
        if e.kind in "ab":
            self.put("guimard_sign", 0, -.22, self.street - .05, (0, -1))
        if e.kind in "bh":
            return
        bay = {"g": "guimard_bay", "a": "guimard_bay", "n": "nord_sud_bay", "s": "metro_balusters"}.get(e.kind, "metro_rail")
        first = .25 if e.kind == "g" else .12
        for x in (-m, m):
            self.line(bay, (x, first), (x, L - T / 2), (1 if x > 0 else -1, 0))
        self.line(bay, (-m, L - T / 2), (m, L - T / 2), (0, 1))
        if e.kind == "g":
            for x in (-m, m):                                                 # both lean over the stairs, so the right one is turned around
                self.put("guimard_stalk", x, .10, top, (0, -1 if x < 0 else 1))
                self.put("guimard_arm", x, .10, top, (0, -1 if x < 0 else 1), max(m - .78, .1))
            self.put("guimard_sign", 0, .10, top, (0, -1))
        elif e.kind == "n":
            self.put("nord_sud_sign", 0, L - T / 2, top, (0, -1), min(1.0, m / 1.05))
        elif e.kind in "vds":
            self.put("osne_mast" if e.kind == "v" else "dervaux_mast", m if e.kind != "s" else -m, .16 if e.kind != "s" else L - T / 2, top, (0, -1))
        elif e.kind == "m":
            self.put("m_mast", m, .2, top, (0, -1))
        if e.kind in "gavdm" and e.wide > 2.6:
            self.put("metro_map", 0 if e.wide < 6 else m / 2, L - T / 2, top, (0, -1))


def works(t, frame, tarmac, log=None):
    """The entrances of a sheet on its finished ground (from before `cut`). tarmac: the class of bake.py that knows heights."""
    out = []
    here = near(frame)
    if not here:
        return out
    ground = tarmac(t, (G.STREET, G.SIDEWALK, G.COURT, G.LANE, G.PATH, G.LAWN, G.GARDEN, G.GUTTER, G.BRIDGE_WALK, G.CURB))
    for e in here:
        ring = shapely.get_coordinates(shapely.segmentize(e.plan.buffer(.30, join_style="mitre").exterior, .8))
        z = ground.at(ring, None)
        door = ground.at(np.array([e.xy(x, -.1) for x in np.linspace(-e.inner, e.inner, 5)]), None)
        if np.isnan(z).mean() > .4 or np.isnan(door).all():
            if log and frame.buffer(-150).contains(shapely.Point(e.o)):              # further out it is the neighbouring sheet's
                log("  WARNING: no ground around the entrance of %s at %.0f, %.0f" % (e.station, *e.o))
            continue
        # Not through the wall of a quay: what is above the corridor must be the street.
        over = ground.at(np.array([e.xy(x, e.long + s) for x in (-e.inner, 0, e.inner) for s in (.5, 1.5, 2.5, 3.5, 4.4)]), None)
        street = float(np.nanmedian(door))
        short = np.nanmin(over) < street - 1.2 if np.isfinite(over).any() else False
        out.append(Works(e, street, float(np.nanmin(z)), float(np.nanmax(z)), corridor=.4 if short else CORRIDOR))
    return out


def build(done, bake, out):
    """Adds what `works` made to the mesh of the sheet. Returns what one walks on (quads, counterclockwise from above), the ends of that in the street, and what stops people."""
    none = np.zeros((0, 4, 3))
    if not done:
        return none, none, none
    q, n, c, f = (np.concatenate([np.array(getattr(w, k), float) for w in done]) for k in "qncf")
    p = bake.quads(bake.to_game(q))
    n = np.repeat(np.stack([n[:, 0], n[:, 2], -n[:, 1]], axis=1), 2, axis=0)
    c, f = c.repeat(2, axis=0), f.repeat(2)
    k = bake.chunk_of(p.mean(axis=1)[:, [0, 2]])
    for finish, uv2, scale in ((STONE, (bake.LIMESTONE, bake.SURFACE), 3.0), (TILES, (0, TILED), 1.0), (PLAIN, (1, TILED), 1.0), (NOSING, (1, TILED), 1.0), (CEILING, (2, TILED), 1.0), (IRON, (.4, bake.PAINTED), 1.0)):
        s = f == finish
        if s.any():
            out.add(p[s], np.repeat(n[s][:, None], 3, axis=1), 0, uv2, k[s])
            out.c[-1] = c[s] / [scale, scale, scale, 1]
    up = lambda a: np.array([v if (v[1, 0] - v[0, 0]) * (v[2, 1] - v[0, 1]) - (v[1, 1] - v[0, 1]) * (v[2, 0] - v[0, 0]) > 0 else v[::-1] for v in a])
    return up([v for w in done for v in w.ramp]), up([w.lead for w in done]), np.concatenate([w.solid for w in done])


def things(done):
    """kind -> rows for the street furniture."""
    out = {k: [] for k in MI.KINDS}
    for w in done:
        for kind, row in w.rows:
            out[kind].append(row)
    return out
