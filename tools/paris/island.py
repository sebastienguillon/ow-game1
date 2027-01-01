"""The two ways down to the Île aux Cygnes: the stairs at the Pont de Bir-Hakeim and the footbridge with its stairs at the Pont de Grenelle.

  python island.py                 (a minute; every bake ends with it, after across.py and before clear_lanes.py and walks.py)

Without them nobody gets onto the island, or off it. The survey has both, but the map lost them: it took the terrace below the Pont de Bir-Hakeim for ground as high as the alley, so that the stairs led to
nothing and were left out, and it knows nothing of a footbridge. Here both ends are drawn by hand from the lines of the street survey (the outlines, every edge of a step, the heights at their ends) and photos.

It works on the finished map, and a second run gives the same again:
* The ground of the map goes inside the outline of each end, with what one runs into there (`clear`).
* What is drawn instead are famous buildings like any other (landmark_N.bin, behind those of the bake), one for near and one for far. Their origin tells them from the others (`Place.origin`).
* Floors and walls to run into go into the chunks, the heights to stand on into ground_i_j.bin. On steps one walks on a ramp through their middle. The light gets the height of the same floors as its street, or
  the landings would lie in the brown shade of a tunnel (sheet_i_j.bin and the picture from above in far_i_j.bin).
* The railings of both bridges get a gap (`gates`): there the bake knows of no way out.
* Trees in there stand as high as the new ground, and the footpaths lead over the stairs (roads.bin): people take them too.

Each end has axes of its own: u towards the bridge, w to the left of that, both in m, and z is the height in the game.
Guessed: the shape of the pier under the footbridge and how thick its deck is, how far the walls reach below the water, and the railings of the stairs. Lamps and benches of the terrace are left out.
"""
import glob
import os
import sys
import zlib

import numpy as np
import shapely
from shapely import LineString, Point, Polygon

import bake as B
import packed
from across import cut, normals
from walks import Ground, steep

CHUNK = B.CHUNK
LIMESTONE, CONCRETE, GRASS, GRAVEL, ASPHALT, GRANITE, PAVING = B.LIMESTONE, B.CONCRETE, B.GRASS, B.GRAVEL, B.ASPHALT, B.GRANITE, B.PAVING
FINISH = {          # surface or roughness, tint or colour, style
    "stone": (LIMESTONE, (.56, .545, .51), B.SURFACE), "joint": (LIMESTONE, (.36, .345, .315), B.SURFACE), "tread": (LIMESTONE, (.50, .475, .425), B.SURFACE), "riser": (LIMESTONE, (.40, .38, .34), B.SURFACE),
    "rubble": (B.COBBLES, (.80, .66, .48), B.SURFACE), "concrete": (CONCRETE, (.62, .61, .58), B.SURFACE), "slab": (CONCRETE, (.50, .49, .46), B.SURFACE),
    "lawn": (GRASS, (.70, .88, .50), B.SURFACE), "gravel": (GRAVEL, (1.35, 1.18, .92), B.SURFACE), "walk": (ASPHALT, (.35, .345, .33), B.SURFACE), "paint": (.5, (.25, .33, .38), B.PAINTED)}
PLAIN = (8 + .4) / 255          # no floodlights (night.py)
NEAR, FAR = (0, 260), (260, 1500)
BED = -3.0                      # How deep the walls reach (m): the Seine lies at -2.5.
UP = 256                        # Heights and places are kept to 1/256 m.
HIGH = 1.05                     # How high one runs into a railing above its floor (m).


def box(u0, u1, w0, w1):
    return shapely.box(min(u0, u1), min(w0, w1), max(u0, u1), max(w0, w1))


def level(z):
    """A height as a function of the place: a number stays the same everywhere."""
    return z if callable(z) else lambda q: np.full(len(q), float(z))


def plane(a, za, b, zb):
    """A height that runs evenly from za at a to zb at b, and stays the same square to that way and beyond both ends."""
    a, b = np.array(a, float), np.array(b, float)
    way = (b - a) / ((b - a) @ (b - a))
    return lambda q: za + (zb - za) * np.clip((np.asarray(q, float).reshape(-1, 2) - a) @ way, 0, 1)


class Place:
    """One end of the island: what is drawn there, what one runs into and what one stands on."""

    def __init__(self, name, origin, along):
        self.name, self.at = name, np.array(origin, float)
        self.u = np.array(along, float) / np.hypot(*along)
        self.w = np.array([self.u[1], -self.u[0]])
        self.origin = np.array([round(origin[0]) + .25, .25, round(origin[1]) + .25])                # all others lie on whole metres
        self.drawn, self.solid, self.floors, self.cleared, self.lawn = [], [], [], [], None

    def local(self, q):
        """Places (x, z) of the game in the axes of this end."""
        return (np.asarray(q, float).reshape(-1, 2) - self.at) @ np.column_stack([self.u, self.w])

    def game(self, q):
        """Points (..., u w z) as the game has them: x, height, z."""
        q = np.asarray(q, float)
        p = self.at + q[..., :1] * self.u + q[..., 1:2] * self.w
        return np.stack([p[..., 0], q[..., 2], p[..., 1]], axis=-1)

    # --- Drawing. Corners run counterclockwise as seen from outside. finish None: one only runs into it. ---

    def face(self, points, finish, solid=False, fine=False, smooth=None):
        p = np.asarray(points, float)
        t = np.stack([np.repeat(p[:1], len(p) - 2, axis=0), p[1:-1], p[2:]], axis=1)
        self.add(t, finish, solid, fine, None if smooth is None else np.stack([np.repeat(np.asarray(smooth)[:1], len(p) - 2, axis=0), np.asarray(smooth)[1:-1], np.asarray(smooth)[2:]], axis=1))

    def add(self, t, finish, solid=False, fine=False, normal=None):
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        size = np.linalg.norm(n, axis=1)
        ok = size > 1e-6
        t, n = t[ok], n[ok] / size[ok][:, None]
        if finish is not None:
            self.drawn.append((t, np.repeat(n[:, None], 3, axis=1) if normal is None else normal[ok], finish, fine))
        if solid:
            self.solid.append(t)

    def flat(self, shape, z, finish, solid=False, under=False, every=None):
        """A floor or a slope, seen from above (or from below). every: with a place every so many metres, for ground that is not a plane."""
        z = level(z)
        for part in shapely.get_parts(shape):
            if part.area < 1e-4:
                continue
            pieces = [part]
            if every:
                x0, y0, x1, y1 = part.bounds
                pieces = [q for a in np.arange(x0, x1, every) for b in np.arange(y0, y1, every) for q in shapely.get_parts(part.intersection(shapely.box(a, b, a + every, b + every))) if q.geom_type == "Polygon" and q.area > 1e-4]
            t = np.array([np.array(q.exterior.coords)[:3] for p in pieces for q in shapely.get_parts(shapely.constrained_delaunay_triangles(p))])
            a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
            turned = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0] < 0
            turned ^= under
            t[turned] = t[turned][:, ::-1]
            self.add(np.dstack([t, z(t.reshape(-1, 2)).reshape(-1, 3)]), finish, solid)

    def sides(self, line, low, high, finish, solid=False):
        """Upright faces along a line, seen from its right side."""
        q = np.asarray(line, float)
        a, b = (level(z)(q) for z in (low, high))
        for k in range(len(q) - 1):
            self.face([(*q[k], a[k]), (*q[k + 1], a[k + 1]), (*q[k + 1], b[k + 1]), (*q[k], b[k])], finish, solid)

    def block(self, shape, low, high, finish, solid=False, under=False, top=True):
        shape = shapely.orient_polygons(shape)
        for part in shapely.get_parts(shape):
            self.sides(part.exterior.coords, low, high, finish, solid)
        if top:
            self.flat(shape, high, finish, solid)
        if under:
            self.flat(shape, low, finish, under=True)

    def run(self, path, profile, finish, fine=False, round_=False, out=1):
        """A profile (to the right, up) drawn along a path of points (u, w, z), counterclockwise as one looks along it. out -1: to the left instead."""
        p, k = np.asarray(path, float), np.asarray(profile, float)
        if out < 0:
            k = k[::-1] * (-1, 1)
        way = np.diff(p[:, :2], axis=0)
        way /= np.hypot(*way.T)[:, None]
        right = np.column_stack([way[:, 1], -way[:, 0]])
        first, last = np.vstack([right[:1], right]), np.vstack([right, right[-1:]])
        mitre = first + last
        mitre /= np.maximum((mitre * first).sum(axis=1), .4)[:, None]
        q = np.dstack([p[:, None, :2] + mitre[:, None] * k[:, :1], p[:, None, 2] + k[:, 1]])          # place along the path, point of the profile
        off = k - k.mean(axis=0)
        off /= np.linalg.norm(off, axis=1)[:, None]
        for i in range(len(p) - 1):
            for a in range(len(k)):
                b = (a + 1) % len(k)
                smooth = [(*(right[i] * off[c, 0]), off[c, 1]) for c in (a, a, b, b)] if round_ else None
                self.face([q[i, a], q[i + 1, a], q[i + 1, b], q[i, b]], finish, fine=fine, smooth=smooth)
        self.face(q[0], finish, fine=fine)
        self.face(q[-1][::-1], finish, fine=fine)

    def turned(self, p, outline, finish, sides=6):
        """Something turned on a lathe: outline (radius, height) from the foot p up."""
        r, h = np.array(outline, float).T
        a = np.arange(sides + 1) * 2 * np.pi / sides
        ring = np.column_stack([np.cos(a), np.sin(a)])
        slope = np.gradient(r) / np.maximum(np.gradient(h), 1e-3)
        t, n = [], []
        for k in range(len(r) - 1):
            for i in range(sides):
                c = [(k, i), (k, i + 1), (k + 1, i + 1), (k + 1, i)]
                q = [np.array([p[0] + ring[j, 0] * r[m], p[1] + ring[j, 1] * r[m], p[2] + h[m]]) for m, j in c]
                f = [np.array([ring[j, 0], ring[j, 1], -slope[m]]) / np.sqrt(1 + slope[m] ** 2) for m, j in c]
                t += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
                n += [(f[0], f[1], f[2]), (f[0], f[2], f[3])]
        self.add(np.array(t), finish, fine=True, normal=np.array(n))

    # --- What one walks on ---

    def tuck(self, a, b, z, finish):
        """A strip that leads from the edge of a floor (a to b) below the ground of the map, on the right side: both never meet to the millimetre."""
        q = np.array([a, b], float)
        way = (q[1] - q[0]) / np.hypot(*(q[1] - q[0]))
        out = q + np.array([way[1], -way[0]]) * .1
        y = level(z)(q)
        self.face([(*q[0], y[0]), (*out[0], y[0] - .07), (*out[1], y[1] - .07), (*q[1], y[1])], finish)

    def floor(self, shape, z, storey=0, ramp=False, every=None):
        """A floor to stand on. A ramp goes before the flat floors around it, a storey above those below."""
        self.floors.append((shape, level(z), storey, ramp, every))

    def flight(self, first, last, n, low, high, finish=("tread", "riser"), nose=.03):
        """Steps: first and last are the edges of the lowest and the highest riser (two places each, in the same order). The ramp through their middle reaches half a tread beyond both.
        Returns the height of the line along the front edges of the steps."""
        first, last = np.array(first, float), np.array(last, float)
        tread = (last - first) / (n - 1)
        rise = (high - low) / n
        way = tread.mean(axis=0)
        across = first[1] - first[0]
        up = np.array([-across[1], across[0]]) / np.hypot(*across)
        up *= np.sign(up @ way)
        flip = across[0] * up[1] - across[1] * up[0] > 0      # so that every face is seen from the foot of the stairs
        deep = up @ way
        for k in range(n):
            a, b = first + tread * k
            z = low + rise * (k + 1)
            if flip:
                a, b = b, a
            lip = -up * nose
            # Seen from below, b lies to the left of a when the steps go up ahead.
            self.face([(*b, z - rise), (*a, z - rise), (*a, z - .05), (*b, z - .05)], finish[1])
            self.face([(*(b + lip), z - .05), (*(a + lip), z - .05), (*(a + lip), z), (*(b + lip), z)], finish[0])
            self.face([(*(b + lip), z - .05), (*b, z - .05), (*a, z - .05), (*(a + lip), z - .05)], finish[1], fine=True)
            if k < n - 1:
                c, d = first + tread * (k + 1)
                if flip:
                    c, d = d, c
                self.face([(*(a + lip), z), (*c, z), (*d, z), (*(b + lip), z)], finish[0])
            else:
                e = up * .02
                self.face([(*(a + lip), z), (*(a + e), z), (*(b + e), z), (*(b + lip), z)], finish[0])
        ramp = Polygon([*(first - tread / 2), *(last + tread / 2)[::-1]])
        middle = first[0]
        line = lambda extra: lambda q: np.clip(low + extra + rise * ((np.asarray(q, float).reshape(-1, 2) - middle) @ up / deep), low, high)
        self.floor(ramp, line(rise / 2), ramp=True)
        return line(rise)


# --- The Pont de Bir-Hakeim --------------------------------------------------------------------------

# One wide flight of 22 steps from the alley to the terrace under the gate, between two balustrades of stone that turn outwards at the top and end at two large pillars beside the bridge.
# The stairs follow the alley, the edges of their steps the bridge: that is why everything is askew. Places x, z from the survey, each balustrade from its foot to the bridge: its left side, then its right one.
ALLEY, TERRACE = 4.03, 7.55
NORTH = {"foot": [(-4287.33, -153.67), (-4288.02, -152.94), (-4288.93, -153.77), (-4288.15, -154.57)], "inner": [(-4287.36, -154.27), (-4282.83, -159.10)], "outer": [(-4287.67, -154.56), (-4283.14, -159.38)],
         "posts": [(-4285.92, -155.82), (-4284.29, -157.54)], "top": [(-4281.87, -160.10), (-4282.50, -159.45), (-4283.09, -160.03), (-4282.44, -160.69)],
         "bend": [(-4281.96, -160.84), (-4281.72, -161.34), (-4281.53, -161.92), (-4281.47, -162.34), (-4281.57, -162.94), (-4281.77, -163.40), (-4282.96, -165.27)],
         "end": [(-4284.53, -167.17), (-4283.11, -168.68), (-4281.94, -166.90), (-4283.36, -165.40)]}
SOUTH = {"foot": [(-4282.07, -145.84), (-4282.81, -145.05), (-4283.51, -145.72), (-4282.77, -146.50)], "inner": [(-4282.39, -146.58), (-4277.78, -151.34)], "outer": [(-4282.09, -146.29), (-4277.48, -151.05)],
         "posts": [(-4280.90, -148.12), (-4279.28, -149.80)], "top": [(-4276.25, -151.79), (-4276.87, -151.11), (-4277.47, -151.69), (-4276.81, -152.38)],
         "bend": [(-4276.04, -152.28), (-4275.71, -152.42), (-4275.35, -152.45), (-4274.84, -152.30), (-4274.30, -151.94), (-4272.96, -149.88)],
         "end": [(-4272.50, -149.56), (-4271.42, -150.71), (-4270.27, -148.97), (-4271.75, -147.39)]}
EDGE = 11.12                    # Where the side of the bridge stands. Its deck begins at DECK, as high as WALK says (place across, height).
DECK = 11.19
WALK = [(-8.0, 7.55), (-4.5, 7.58), (4.6, 7.62), (8.0, 7.62), (12.3, 7.60)]
WIDE = .42                      # the balustrades (m)


def balustrade(p, path, posts=(), out=0):
    """A balustrade of stone on a path of points (u, w, height of its foot): a curb, turned balusters, a rail. posts: how far along it a solid piece stands."""
    path, h = np.array(path, float), WIDE / 2
    p.run(path, [(-h, -.10), (h, -.10), (h, .14), (-h, .14)], "stone")
    p.run(path, [(-h - .02, .80), (h + .02, .80), (h + .02, .93), (h - .05, 1.0), (-h + .05, 1.0), (-h - .02, .93)], "stone")
    long = np.r_[0, np.cumsum(np.hypot(*np.diff(path[:, :2], axis=0).T))]
    at = lambda s: np.array([np.interp(s, long, path[:, k]) for k in range(3)])
    ends = [0.0] + [e for s in posts for e in (s - .22, s + .22)] + [long[-1]]
    for s in posts:
        a, b = at(s - .22), at(s + .22)
        way = (b - a)[:2] / np.hypot(*(b - a)[:2])
        side = np.array([way[1], -way[0]]) * (h - .01)
        p.block(Polygon([a[:2] + side, b[:2] + side, b[:2] - side, a[:2] - side]), lambda q, f=plane(a[:2], a[2], b[:2], b[2]): f(q) + .1, lambda q, f=plane(a[:2], a[2], b[:2], b[2]): f(q) + .82, "stone", top=False)
    r = .088
    for a, b in zip(ends[::2], ends[1::2]):
        n = max(int((b - a) / .27), 1)
        for s in a + (np.arange(n) + .5) * (b - a) / n:
            p.turned(at(s) + (0, 0, .13), [(r * 1.05, .0), (r * 1.05, .05), (r * .68, .09), (r * 1.28, .22), (r * 1.15, .30), (r * .55, .47), (r * .95, .58), (r * 1.05, .68)], "stone")


def pillar(p, corners, low, floor, high):
    """A pillar of a balustrade with its cap, on a pier of large blocks with deep joints that stands on the bed of the river (low None: it has none)."""
    shape = shapely.orient_polygons(Polygon(corners))
    grown = lambda by: shape.buffer(by, join_style="mitre")
    p.block(grown(.04), floor - (.3 if low is None else .02), floor + .22, "stone")
    p.block(shape, floor + .2, high - .2, "stone", top=False)
    p.block(grown(.08), high - .22, high - .05, "stone", under=True)
    p.block(grown(-.02), high - .05, high + .03, "stone")
    p.block(grown(.04), floor if low is None else low, high, None, solid=True)
    if low is None:
        return
    top = floor - .40
    p.block(grown(.05), low, top, "joint", top=False)
    each = (top - low - .9) / round((top - low - .9) / .46)
    for z in np.arange(low + .9, top - .1, each):
        p.block(grown(.10), z + .035, z + each - .035, "stone", under=True)
    foot, head = grown(.42), grown(.14)
    a, b = np.array(foot.exterior.coords), np.array(head.exterior.coords)
    for k in range(len(a) - 1):                              # its foot leans inwards
        p.face([(*a[k], low), (*a[k + 1], low), (*a[k + 1], low + .55), (*a[k], low + .55)], "stone")
        p.face([(*a[k], low + .55), (*a[k + 1], low + .55), (*b[k + 1], low + .93), (*b[k], low + .93)], "stone")


def bir_hakeim():
    p = Place("Pont de Bir-Hakeim", (-4285.065, -150.065), (.8411, -.5409))
    sides = [{k: p.local(v) for k, v in s.items()} for s in (NORTH, SOUTH)]
    n = 22
    # The edges of the steps: on the lines along the insides of both balustrades, a little below the stone.
    line = lambda s, t: s["inner"][0] + (s["inner"][1] - s["inner"][0]) * ((t - s["inner"][0][0]) / (s["inner"][1][0] - s["inner"][0][0]))
    inside = [[line(s, t) + (0, d) for s, d in zip(sides, (.06, -.06))] for t in (0.0, 6.69)]
    nose = p.flight(inside[0], inside[1], n, ALLEY, TERRACE)
    # The terrace, from the last step to the sidewalk of the bridge.
    north, south = sides
    rim = [*[north["outer"][1]], north["top"][2], *north["bend"], north["end"][3], north["end"][0]]
    rim_s = [*[south["outer"][1]], south["top"][1], *south["bend"][1:], south["end"][0], south["end"][3]]
    back = [(DECK + .02, north["end"][1][1]), (DECK + .02, south["end"][2][1])]
    terrace = shapely.union_all([Polygon([*rim, *back, *rim_s[::-1]]), shapely.MultiPoint([*inside[1], rim[0], rim_s[0]]).convex_hull])
    edge = np.array(WALK)

    def high(q):
        q = np.asarray(q, float).reshape(-1, 2)
        return TERRACE + (np.interp(q[:, 1], *edge.T) - TERRACE) * np.clip((q[:, 0] - 6.69) / (DECK - 6.69), 0, 1)
    upper = terrace.difference(shapely.box(-50, -50, 6.69, 50))
    p.flat(upper, high, "walk", every=3)
    p.floor(terrace.intersection(shapely.box(6.0, -50, DECK, 50)), high)
    for s, left in ((north, 1), (south, -1)):
        # The wall under the balustrade beside the steps, its top just above their edges.
        a, b = s["inner"], s["outer"]
        early = (a[1] - a[0]) * .05                          # it begins inside the pillar at its foot
        string = Polygon([a[0] - early, a[1], b[1], b[0] - early])
        p.block(shapely.orient_polygons(string), BED, lambda q: nose(q) + .05, "stone")
        middle = (a + b) / 2
        path = np.column_stack([middle, nose(middle) + .15])
        long = np.hypot(*(middle[1] - middle[0]))
        balustrade(p, path, [(q - middle[0]) @ (middle[1] - middle[0]) / long for q in s["posts"]])
        p.block(shapely.orient_polygons(string), BED, lambda q: nose(q) + HIGH, None, solid=True)
        # Around the terrace.
        bend = np.array([(a[1] + b[1]) / 2, s["top"].mean(axis=0), *s["bend"]])
        last = s["end"].mean(axis=0)
        bend = np.array([*bend, bend[-1] + (last - bend[-1]) * .35])
        wall = shapely.orient_polygons(LineString(bend).buffer(WIDE / 2, cap_style="flat", join_style="mitre"))
        p.block(wall, TERRACE - .2, TERRACE + HIGH, None, solid=True)
        outer = np.array(LineString(bend).offset_curve(left * WIDE / 2, join_style="mitre").coords)
        if (outer[0] - bend[0]) @ (bend[-1] - bend[0]) > (outer[-1] - bend[0]) @ (bend[-1] - bend[0]):
            outer = outer[::-1]
        walled = outer[::-1] if left > 0 else outer
        p.sides(walled, BED, TERRACE + .02, "stone", solid=True)
        p.run(np.column_stack([outer, np.full(len(outer), TERRACE)]), [(-.05, -.42), (.06, -.42), (.10, -.30), (.20, -.14), (.20, -.03), (-.05, 0)], "stone", out=-left)
        rail = np.array(s["bend"])
        balustrade(p, np.column_stack([rail, np.full(len(rail), TERRACE + .1)]))
        pillar(p, s["foot"], None, ALLEY - .1, ALLEY + 1.35)
        pillar(p, s["top"], BED, TERRACE, TERRACE + 1.28)
        pillar(p, s["end"], BED, TERRACE, TERRACE + 1.95)
    body = shapely.union_all([terrace, Polygon([*inside[0], *inside[1][::-1]]), *(Polygon([s["inner"][0], s["inner"][1], s["outer"][1], s["outer"][0]]) for s in sides)]).buffer(.3).buffer(-.3)
    p.cleared = [body.intersection(shapely.box(0, -50, EDGE, 50))]
    p.gates = [(shapely.box(10.6, -8.1, 12.2, 13.2), TERRACE - .2)]
    p.gone = [(12.03, -6.99), (11.69, -6.32), (11.43, -6.27)]
    top = (12.6, 1.4)
    p.paths = [[(-6.25, 1.80), (-1.2, 2.0), (-.16, 2.3), (6.85, 4.0), (9.4, 3.2), top], [(-1.90, 4.70), (-1.2, 2.0)], [(-1.67, -4.65), (-1.2, -2.2), (-.16, -2.0), (6.85, -.4), (9.4, -.2), top],
               [(12.01, -98.93), (12.1, -18.0), (12.6, -11.5), top, (12.6, 17.0), (12.1, 24.0), (12.0, 120.0), (12.05, 125.72)]]          # along the sidewalk, clear of both pillars
    return p


# --- The Pont de Grenelle ----------------------------------------------------------------------------

# The mound behind the statue's terrace ends in a platform. From there a footbridge rises to the sidewalk of the bridge, one flight of stairs leads down to each side of the island and its alley, and two more from
# there to the low terrace around the statue. u runs along the middle of the island, w to the south-east.
TOP, LANDING, LOW, FOOT = 6.97, 3.85, 1.35, .68
SPAN = (1.07, 35.22)            # from the platform to the sidewalk of the bridge
BRIDGE = 9.37
STAIRS = {1: {"upper": (3.11, 10.29), "u": (-4.12, .55), "landing": (-4.29, 4.30, 10.29, 15.05), "low": (4.30, 10.38, 19), "wall": (9.92, 10.48), "quay": (15.05, 15.72)},
          -1: {"upper": (-2.28, -9.42), "u": (-4.12, .55), "landing": (-4.10, 4.10, -9.36, -13.88), "low": (4.10, 10.47, 20), "wall": (-8.80, -9.36), "quay": (-13.88, -14.50)}}
LONG = (24.18, 22.76, 5)        # the five long steps across the whole terrace
SHORE = [(-14.04, .43), (-13.49, .46), (-.74, .69), (.94, .70), (11.4, .59), (15.15, .41), (15.86, .37)]       # the ground at the foot of the bridge
SHORE_AT = 35.18
LAWNS = [[(8.94, 2.64), (8.15, 5.15), (7.16, 7.58), (5.96, 9.92), (10.81, 9.9), (22.34, 10.14), (22.38, 2.76)], [(8.61, -1.63), (7.93, -4.08), (7.09, -6.47), (6.08, -8.8), (10.9, -8.76), (22.42, -8.78), (22.39, -1.39)]]
LOWER_LAWNS = [[(24.5, 2.8), (30.87, 2.8), (30.87, 10.27), (24.5, 10.27)], [(24.5, -1.35), (24.5, -8.83), (30.94, -8.83), (30.94, -1.35)]]
PIERS = [box(33.3, 35.3, 10.9, 14.1), box(33.3, 35.3, -13.75, -10.55)]          # the noses of the bridge's own piers
MOUND = -12.67                  # where the parapet along the alley ends in the north-west, and how high the mound is there: w, height
NORTH_WEST = [(-9.42, 4.82), (-8, 5.18), (-6, 5.68), (-4, 6.17), (-1.1, 6.46)]
SOUTH_EAST = [(2.07, 6.50), (3, 6.48), (4, 6.22), (5, 5.97), (6, 5.71), (7, 5.47), (8, 5.17), (9, 4.89), (10.4, 4.62)]


MOUND_LAWN = [(-4.85, 10.4), (-20, 9.9), (-29.4, 8.96), (-36.2, 7.57), (-41.5, 5.65), (-46.6, 2.1), (-46.7, -1.55), (-43.9, -4.1), (-37.4, -6.8), (-30.8, -8.2), (-18.4, -9.13), (-4.85, -9.37)]
TARMAC = (.117, .115, .11, ASPHALT)            # what the map has there, on both sides of the path along its crest (colour, surface)


def railing(p, path, every=.115, high=1.05, solid=None):
    """Upright bars between two rails, pale blue: path of points (u, w, height of the floor). solid: how deep one runs into it below that."""
    path = np.array(path, float)
    p.run(path, [(-.03, high - .05), (.03, high - .05), (.03, high), (-.03, high)], "paint")
    p.run(path, [(-.015, .08), (.015, .08), (.015, .12), (-.015, .12)], "paint")
    for a, b in zip(path[:-1], path[1:]):
        long = np.hypot(*(b - a)[:2])
        way = (b - a)[:2] / long
        side = np.array([way[1], -way[0]])
        n = max(int(round(long / every)), 1)
        for k in range(n + 1):
            post = k % 16 == 0
            if k == n and not post:
                continue
            c = a + (b - a) * k / n
            x, y = way * (.02 if post else .018), side * (.03 if post else .006)
            foot, top = c[2] + (-.05 if post else .1), c[2] + high - .04
            ring = [c[:2] - x + y, c[:2] + x + y, c[:2] + x - y, c[:2] - x - y]
            for i in range(4):
                e, f = ring[i], ring[(i + 1) % 4]
                p.face([(*e, foot), (*f, foot), (*f, top), (*e, top)], "paint", fine=not post)
    if solid is not None:
        for a, b in zip(path[:-1], path[1:]):
            quad = [(*a[:2], a[2] - solid), (*b[:2], b[2] - solid), (*b[:2], b[2] + high), (*a[:2], a[2] + high)]
            p.face(quad, None, solid=True)
            p.face(quad[::-1], None, solid=True)


def between(rows, w):
    return np.interp(w, *np.array(rows).T)


def grenelle():
    p = Place("Pont de Grenelle", (-4795.0, 384.0), (-.6945, .7195))
    deck = plane((SPAN[0], 0), TOP, (SPAN[1], 0), BRIDGE)
    shore = lambda q: FOOT + (between(SHORE, np.asarray(q)[:, 1]) - FOOT) * np.clip((np.asarray(q)[:, 0] - LONG[0]) / (SHORE_AT - LONG[0]), 0, 1)
    platform = box(-4.85, SPAN[0], -2.28, 3.11)
    flat = plane((-4.85, 0), 6.92, (-3.5, 0), TOP)
    p.flat(platform, flat, "walk")
    p.tuck((-4.85, 2.3), (-4.85, -1.3), flat, "walk")
    p.floor(platform, flat)
    # --- The footbridge: a slab on a beam that grows deeper towards its one pier.
    west, east = -2.25, 3.30
    slab = box(SPAN[0], SPAN[1], west, east)
    p.flat(box(SPAN[0], SPAN[1], west + .28, east - .28), deck, "walk")
    for a, b in ((west, west + .28), (east - .28, east)):     # the curb that the railing stands on
        p.block(box(SPAN[0], SPAN[1], a, b), lambda q: deck(q) - .34, lambda q: deck(q) + .08, "concrete")
    p.floor(box(SPAN[0], SPAN[1], west, east), deck, storey=1)
    pier = 28.0
    deep = lambda u: np.interp(u, [SPAN[0], 14, pier - 1, pier + 1, SPAN[1]], [.55, .72, 1.15, 1.15, .75])
    at = np.array([SPAN[0], 8, 14, 20, pier - 1, pier + 1, 31.5, SPAN[1]])
    for a, b in zip(at[:-1], at[1:]):
        za, zb = deck([(a, 0)])[0], deck([(b, 0)])[0]
        da, db = za - deep(a), zb - deep(b)
        inner = (west + 1.0, east - 1.0)
        for w, v, s in ((west + .02, inner[0], -1), (east - .02, inner[1], 1)):
            quad = [(a, w, za - .33), (b, w, zb - .33), (b, v, db), (a, v, da)]
            p.face(quad if s > 0 else quad[::-1], "slab")
        p.face([(a, inner[1], da), (b, inner[1], db), (b, inner[0], db), (a, inner[0], da)], "slab")
    # The pier: two legs that lean apart.
    under = deck([(pier, 0)])[0] - 1.13
    base = shore(np.array([(pier, .5)]))[0]
    for s in (-1, 1):
        a, b = .525 + s * .15, .525 + s * 1.75
        low = [(pier - .45, a - .35), (pier + .45, a - .35), (pier + .45, a + .35), (pier - .45, a + .35)]
        top = [(pier - .45, b - .35), (pier + .45, b - .35), (pier + .45, b + .35), (pier - .45, b + .35)]
        for k in range(4):
            m = (k + 1) % 4
            p.face([(*low[k], base - .3), (*low[m], base - .3), (*top[m], under), (*top[k], under)], "slab", solid=True)
    for w in (-2.10, 3.15):
        railing(p, [(SPAN[0] - .3, w, TOP + .08), (SPAN[0], w, TOP + .08), (SPAN[1] - .02, w, BRIDGE + .08)], solid=.5)
    # --- Both sides of the island.
    terrace = box(SPAN[0], LONG[1], -13.88, 15.05)
    for s, d in STAIRS.items():
        u0, u1 = d["u"]
        # From the platform down to the landing. The lowest edge lies outside.
        high, low = d["upper"]
        nose = p.flight([(u0, low), (u1, low)], [(u0, high), (u1, high)], 22, LANDING, TOP)
        a, b, c, e = d["landing"]
        stop = d["low"]
        landing = box(a, stop[0], c, e)
        p.flat(landing, LANDING, "walk")
        p.floor(landing, LANDING)
        # Two low steps from there to the alley.
        alley = 4.12 if s > 0 else 4.10
        p.flight([(a, c), (a, e)], [(a - .51, c), (a - .51, e)], 2, LANDING, alley)
        # Down to the terrace.
        foot = d["low"][1]
        lower = p.flight([(foot, d["wall"][1]), (foot, e)], [(stop[0], d["wall"][1]), (stop[0], e)], stop[2], LOW, LANDING)
        # The walls: above the terrace beside the upper flight (the abutment), beside the landing and the lower flight, and on the side of the mound.
        shoulder = box(.55, SPAN[0], high, d["wall"][1])
        p.block(shoulder, LOW - .2, lambda q, f=nose: f(q) + .38, "rubble", solid=True)
        p.run([(.81, high, nose([(0, high)])[0] + .36), (.81, low, nose([(0, low)])[0] + .36), (.81, d["wall"][1], nose([(0, low)])[0] + .36)], [(-.32, 0), (.32, 0), (.32, .12), (-.32, .12)], "concrete")
        railing(p, [(.81, high, nose([(0, high)])[0] + .46), (.81, low, nose([(0, low)])[0] + .46), (.81, d["wall"][1] - s * .28, nose([(0, low)])[0] + .46)], high=.75, solid=.5)
        inner = box(SPAN[0], foot + .25, *d["wall"])
        for piece in (inner.intersection(shapely.box(-9, -50, stop[0], 50)), inner.intersection(shapely.box(stop[0], -50, 50, 50))):
            p.block(piece, LOW - .2, lambda q, f=lower: f(q) + .30, "rubble", solid=True)
        w = sum(d["wall"]) / 2
        kerb = [(SPAN[0] - .2, w, LANDING + .28), (stop[0], w, LANDING + .28), (foot + .25, w, lower([(foot + .25, w)])[0] + .28)]
        p.run(kerb, [(-.33, 0), (.33, 0), (.33, .12), (-.33, .12)], "concrete")
        railing(p, [(q[0], q[1], q[2] + .1) for q in kerb], high=.75, solid=.5)
        p.block(box(foot + .2, foot + .75, d["wall"][0] - s * .04, d["wall"][1] + s * .04), LOW - .2, LOW + .95, "concrete", solid=True)
        mound = box(-4.85, u0, high, low + s * .15)
        p.block(mound, LANDING - .3, lambda q, f=nose: f(q) + .22, "concrete", solid=True)
        railing(p, [(-4.48, high, nose([(0, high)])[0] + .2), (-4.48, low, nose([(0, low)])[0] + .2)], high=.85, solid=.5)
        # The wall of the quay.
        q0, q1 = d["quay"]
        m = (q0 + q1) / 2
        start = (-7.5, 13.1, 13.6) if s > 0 else (MOUND, -13.58, -14.06)
        rim = [(start[0], alley + .03), (-4.81, alley), (a, alley), (a + .3, LANDING), (stop[0], LANDING), (foot, LOW), (LONG[1], LOW), (LONG[0], FOOT), (SHORE_AT, None)]
        height = lambda q: np.array([between([(u, h if h is not None else between(SHORE, m)) for u, h in rim], x) for x in np.asarray(q)[:, 0]])
        inside = [(start[0], start[1]), (-4.81, q0)] + [(u, q0) for u, _ in rim[2:]]
        outside = [(start[0], start[2]), (-4.81, q1)] + [(u, q1) for u, _ in rim[2:]]
        for i, o, i2, o2 in zip(inside[:-1], outside[:-1], inside[1:], outside[1:]):
            piece = Polygon([i, i2, o2, o])
            p.block(piece, BED, lambda q: height(q) + .14, "stone")
            p.block(piece, BED, lambda q: height(q) + HIGH, None, solid=True)
        along = [((i[0] + o[0]) / 2, (i[1] + o[1]) / 2) for i, o in zip(inside, outside)]
        railing(p, [(*q, h) for q, h in zip(along, height(along) + .14)], high=.95)
        # The mound beside the stairs: a lawn that falls from the platform to the alley.
        rows = SOUTH_EAST if s > 0 else NORTH_WEST
        crest, edge = (2.07, 10.4) if s > 0 else (-1.1, -9.42)
        top = lambda w, r=rows: between(r, w)
        end = lambda w, f=nose, x=alley: np.maximum(np.minimum(f(np.column_stack([0 * w, w])) + .12, 6.9), x)
        slope = lambda q, t=top, f=end: t(np.asarray(q)[:, 1]) + (f(np.asarray(q)[:, 1]) - t(np.asarray(q)[:, 1])) * np.clip((np.asarray(q)[:, 0] - MOUND) / (-4.85 - MOUND), 0, 1)
        lawn = box(MOUND, -4.85, crest, edge)
        p.flat(lawn, slope, "lawn", every=1.5)
        p.floor(lawn, slope, every=1.5)
        u, near = start[0], a - .51
        path = Polygon([(u, edge), (near - .005, edge), (near - .005, q0), (-4.81, q0), inside[0]]) if s < 0 else Polygon([(u, edge), (near - .005, edge), (near - .005, q0), inside[0]])
        beside = slope([(u, edge)])[0]                       # as high as the lawn there
        relay = lambda q, g=sorted([(edge, beside), ((edge + q0) / 2, 4.22), (q0, 4.18)]), x=alley, u=u, n=near: between(g, np.asarray(q)[:, 1]) + (x - between(g, np.asarray(q)[:, 1])) * np.clip((np.asarray(q)[:, 0] - u) / (n - u), 0, 1)
        p.flat(path, relay, "walk", every=1.5)
        ends = [(MOUND, edge), (MOUND, crest)], [(u, q0 if s < 0 else start[1]), (u, edge)]
        for (a0, b0), z, of in zip(ends, (slope, relay), ("lawn", "walk")):
            for w0, w1 in zip(*(np.linspace(a0[1], b0[1], 7)[k] for k in (slice(None, -1), slice(1, None)))):
                e, f = (a0[0], max(w0, w1)), (a0[0], min(w0, w1))
                p.tuck(e, f, z, of)
        p.floor(path, relay, every=1.5)
        # The parapet along the alley ends at a post.
        post = box(u - .22, u + .22, start[1] + s * -.06, start[2] + s * .06)
        p.block(post, BED, (5.22 if s > 0 else 5.56), "stone", solid=True)
        p.cleared += [lawn, Polygon([(u, edge), (-4.81, edge), (-4.81, q1), outside[0]])]
    # The end wall under the platform, up to the slab of the footbridge.
    front = box(.55, SPAN[0], -2.28, 3.11)
    p.block(front, LOW - .2, TOP - .02, "rubble", solid=True)
    # --- The low terrace, its long steps and the ground that runs out under the bridge.
    stairs = shapely.union_all([box(0, d["low"][1] + .3, d["wall"][0], d["landing"][3]) for d in STAIRS.values()])
    lawns = shapely.union_all([Polygon(q) for q in LAWNS])
    p.flat(terrace.difference(shapely.union_all([stairs, lawns])), LOW, "gravel")
    p.flat(shapely.union_all([box(d["low"][1] - .02, d["low"][1] + .3, d["wall"][1], d["landing"][3]) for d in STAIRS.values()]), LOW, "gravel")
    p.flat(lawns, LOW + .02, "lawn")
    p.floor(terrace.difference(shapely.union_all([box(0, d["low"][1] + .16, d["wall"][0], d["landing"][3]) for d in STAIRS.values()])), LOW)
    p.flight([(LONG[0], -13.88), (LONG[0], 15.05)], [(LONG[1], -13.88), (LONG[1], 15.05)], LONG[2], FOOT, LOW)
    beach = box(LONG[0], SHORE_AT, -13.88, 15.05).difference(shapely.union_all(PIERS))
    grass = shapely.union_all([Polygon(q) for q in LOWER_LAWNS])
    p.flat(beach.difference(grass), shore, "gravel", every=3)
    p.flat(grass, lambda q: shore(q) + .015, "lawn", every=3)
    p.floor(beach, shore, every=3)
    p.cleared += [box(-4.85, SHORE_AT, -14.5, 15.72).difference(shapely.union_all(PIERS))]
    p.lawn = Polygon(MOUND_LAWN)
    p.gates = [(box(34.2, 36.6, west + .02, east - .02), BRIDGE - .2)]
    p.gone = []
    west, east = (36.09, -.65), (36.08, 1.65)                # on the sidewalk of the bridge
    p.paths = [[(-13.45, -12.69), (-5.4, -12.4), (-4.69, -12.35), (-3.9, -12.3), (-2.9, -11.6), (-1.8, -9.6), (-1.8, -2.1), (-1.7, -1.2), (.6, -.65), (34.9, -.65), west], [(-14.91, -10.25), (-5.4, -12.4)],
               [(-28.84, 11.65), (-7.6, 11.8), (-4.9, 12.5), (-4.1, 12.5), (-2.9, 12.3), (-1.8, 10.5), (-1.8, 2.9), (-1.7, 2.2), (.6, 1.65), (34.9, 1.65), east], [(-28.61, 9.30), (-7.6, 11.8)],
               # Down to the terrace. Nobody can be sent across it: under the footbridge the height to stand on is that of the bridge.
               [(-2.9, 12.3), (4.1, 12.8), (10.6, 12.8), (22.6, 12.6), (24.4, 12.6), (31.5, 12.0)], [(-2.9, -11.6), (3.9, -11.6), (10.7, -11.6), (22.6, -11.3), (24.4, -11.3), (31.5, -10.0)],
               # Along the crest of the mound to the alley at its other end.
               [(-1.7, 2.2), (-3.6, .5), (-20.0, .45), (-47.5, .45), (-53.0, .5), (-59.70, 3.03)], [(-1.7, -1.2), (-3.6, .5)]]
    return p


# --- Into the finished map ---------------------------------------------------------------------------

class Files:
    """Files of the map, read once and written at the end."""

    def __init__(self, out):
        self.out, self.read, self.changed = out, {}, set()

    def __call__(self, name, change=True):
        if name not in self.read:
            self.read[name] = packed.read(os.path.join(self.out, name), kinds=True)
        if change:
            self.changed.add(name)
        return self.read[name]


def mesh(p, fine):
    """What is drawn, as bake.shared() wants it: corners from the origin of the place, normals, colours, materials."""
    t, n, c, u = [], [], [], []
    for points, normal, finish, small in p.drawn:
        if small and not fine:
            continue
        surface, tint, style = FINISH[finish]
        t.append(p.game(points) - p.origin)
        flat = normal[..., :1] * p.u + normal[..., 1:2] * p.w
        n.append(np.stack([flat[..., 0], normal[..., 2], flat[..., 1]], axis=-1))
        c.append(np.tile([*(np.array(tint) / (3 if style == B.SURFACE else 1)), PLAIN], (len(points), 1)))
        u.append(np.tile([surface, style], (len(points), 1)))
    return B.shared(*map(np.concatenate, (t, n, c, u)))


def laid(p):
    """The floors, each without what lies before it in the same storey: (shape, height, storey, every), and as triangles to stand on."""
    out = []
    for shape, height, storey, ramp, every in p.floors:
        if not ramp:
            over = [s for s, _, b, r, _ in p.floors if r and b == storey]
            shape = shape.difference(shapely.union_all(over)) if over else shape
        out.append((shape, height, storey, every))
    return out


def origins(out):
    """Where every famous building has its origin, from the first bytes of its file: {number: (x, height, z)}."""
    found = {}
    for path in glob.glob(os.path.join(out, "landmark_*.bin")):
        with open(path, "rb") as f:
            head = zlib.decompressobj().decompress(f.read(2000)[4:], 44)
        assert head[16:22] == b"origin", path
        found[int(os.path.basename(path)[9:-4])] = np.frombuffer(head, "<f4", 3, 32)
    return found


def landmarks(p, files, at, log):
    """Draws the place, in the files it had before or behind all others. at: from origins()."""
    mine = sorted(k for k, o in at.items() if np.allclose(o, p.origin, atol=.01))
    for fine, reach in ((True, NEAR), (False, FAR)):
        k = mine.pop(0) if mine else max(at) + 1
        at[k] = p.origin
        m = mesh(p, fine)
        files.read["landmark_%d.bin" % k] = {"origin": ("vector3", [p.origin]), "reach": ("float", reach), **B.mesh_table(m, 512)}
        files.changed.add("landmark_%d.bin" % k)
        log("  %s: landmark_%d.bin, %d triangles from %d to %d m" % (p.name, k, len(m[4]) // 3, *reach))


def clear(p, files, log):
    """Takes the ground of the map out of the place, and what one runs into, and puts ours there. Opens the railing of the bridge."""
    area = shapely.union_all(p.cleared)
    floors = laid(p)
    # What one stands on and runs into.
    q = Place("", p.at, p.u)
    for shape, height, _, every in floors:
        q.flat(shape, height, None, solid=True, every=every)
    solid = p.game(np.concatenate(p.solid + q.solid))
    n = np.cross(solid[:, 1] - solid[:, 0], solid[:, 2] - solid[:, 0])
    assert (n[-len(np.concatenate(q.solid)):, 1] > 0).all()
    solid = solid[:, ::-1]                                   # clockwise from the side one runs into
    around = shapely.union_all([area, *(s for s, *_ in floors)] + [shapely.MultiPoint(t[:, :2]).convex_hull for t in np.concatenate(p.solid)]).buffer(.03)
    home = np.floor(solid.mean(axis=1)[:, [0, 2]] / CHUNK).astype(int)
    lo, hi = (np.floor(f(p.game(np.column_stack([np.array(around.envelope.exterior.coords), np.zeros(5)]))[:, [0, 2]].reshape(-1, 2), axis=0) / CHUNK).astype(int) for f in (np.min, np.max))
    for i in range(lo[0], hi[0] + 1):
        for j in range(lo[1], hi[1] + 1):
            name = "chunk_%d_%d.bin" % (i, j)
            if not os.path.exists(os.path.join(files.out, name)):
                continue
            d, corner = files(name), np.array([i * CHUNK, 0, j * CHUNK], float)
            v, n, c, u = (d[k][1].reshape(-1, w).astype(float) for k, w in (("v", 3), ("n", 3), ("c", 4), ("u", 2)))
            rows = np.column_stack([v + corner, n, c, u])
            index = d["i"][1].reshape(-1, 3)
            ground = np.arange(len(index)) < d["ground"]
            t = rows[index[ground]]
            new = t
            if not finished(p, new, area):
                near = touching(p, new, area)
                new = np.concatenate([new[~near], without(p, new[near], area)])
            if p.lawn is not None:
                s = (np.abs(new[:, 0, 6:9] - TARMAC[:3]).max(axis=1) < .01) & (new[:, 0, 10] == TARMAC[3]) & touching(p, new, p.lawn)
                if not finished(p, new[s], p.lawn):
                    green = []
                    left = without(p, new[s], p.lawn, green)
                    green = np.array(green).reshape(-1, 3, 12)
                    green[:, :, 6:9], green[:, :, 10] = np.array(FINISH["lawn"][1]) / 3, GRASS
                    new = np.concatenate([new[~s], left, green])
            if new is not t:
                flat = np.concatenate([new, rows[index[~ground]]]).reshape(-1, 12)
                flat[:, :3] = np.round((flat[:, :3] - corner) * UP) / UP
                _, first, number = np.unique(np.round(flat * [1000, 1000, 1000, 100, 100, 100, 500, 500, 500, 255, 10, 10]).astype(np.int64), axis=0, return_index=True, return_inverse=True)
                order = np.argsort(first)
                rank = np.empty(len(order), int)
                rank[order] = np.arange(len(order))
                kept = flat[first[order]]
                d["v"], d["n"], d["c"], d["u"] = ("vector3", kept[:, :3]), ("vector3", np.round(kept[:, 3:6], 3)), ("color", np.round(kept[:, 6:10], 3)), ("vector2", kept[:, 10:])
                d["i"], d["ground"] = ("int", rank[number.ravel()]), len(new)
            # What one runs into: ours from the last time go whole, those of the map are cut.
            hit = d["hit"][1].reshape(-1, 3, 3).astype(float) + corner
            inside = lambda t: shapely.contains_xy(around, p.local(t[:, :, [0, 2]].reshape(-1, 2))).reshape(-1, 3).all(axis=1)
            before, hit = len(hit), hit[~inside(hit)]
            if not finished(p, hit, area):
                touch = touching(p, hit, area)
                hit = np.concatenate([hit[~touch], without(p, hit[touch], area)])
            for gate, over in p.gates:
                hit = opened(p, hit, gate, over - .25)       # what one runs into begins below the deck
            hit = hit[~inside(hit)]                          # pieces of what was cut
            mine = solid[(home == (i, j)).all(axis=1)]
            d["hit"] = "vector3", B.fine(np.concatenate([hit, mine]) - corner)
            log("  %s: %d triangles of the ground instead of %d, %d to run into instead of %d" % (name, d["ground"], ground.sum(), len(hit) + len(mine), before))
    return floors, area


def finished(p, t, shape):
    """Whether triangles were cut along a shape of the place before: what is left of them touches its edge. Cut once more, they would be others after every run."""
    return not touching(p, t, shape.buffer(-.03)).any()


def touching(p, t, shape):
    """Which triangles of the game (corners, x height z first) lie over a shape of the place."""
    q = p.local(t[:, :, [0, 2]].reshape(-1, 2)).reshape(-1, 3, 2)
    return shapely.intersects(shape, shapely.convex_hull(shapely.multipoints(q)))


def without(p, t, shape, inner=None):
    """Triangles without what lies over a shape of the place. inner: a list that gets that."""
    for piece in shapely.get_parts(shapely.constrained_delaunay_triangles(shape.simplify(.01))):
        s = touching(p, t, piece.buffer(-.001))
        if s.any():
            ring = p.game(np.column_stack([np.array(piece.exterior.coords)[:3], np.zeros(3)]))[:, [0, 2]]
            t = np.concatenate([t[~s], cut(t[s], ring, inner)])
    # Splinters of a few millimetres stay between two pieces.
    left = np.flatnonzero(touching(p, t, shape.buffer(-.002)))
    flat = shapely.convex_hull(shapely.multipoints(p.local(t[left][:, :, [0, 2]].reshape(-1, 2)).reshape(-1, 3, 2)))
    size = lambda f: np.where(shapely.area(flat) > 1e-7, shapely.area(f), shapely.length(f))
    inside = np.zeros(len(t), bool)
    inside[left] = size(shapely.intersection(flat, shape.buffer(-.002))) > .5 * size(flat)
    if inner is not None:
        inner += [*t[inside]]
    t = t[~inside]
    return t[normals(t)[1] > 2e-4]


def opened(p, t, gate, over, flat=False):
    """Triangles without those of a railing that stand in a gate. flat: the level ones as well, if they lie well above the floor."""
    low = t[:, :, 1].min(axis=1)
    s = (low > over) & ((np.abs(normals(t)[0][:, 1]) < .7) | flat) & touching(p, t, gate)
    return t if finished(p, t[s], gate) else np.concatenate([t[~s], without(p, t[s], gate)])


def railings(p, files, at, log):
    """Opens the railing that the bridge is drawn with."""
    for k, o in at.items():
        if np.hypot(o[0] - p.at[0], o[2] - p.at[1]) > 400 or np.allclose(o, p.origin, atol=.01):
            continue
        name = "landmark_%d.bin" % k
        d = files(name, change=False)
        rows = np.column_stack([d[key][1].reshape(-1, w).astype(float) for key, w in (("v", 3), ("n", 3), ("c", 4), ("u", 2))])
        rows[:, :3] += d["origin"][1]
        t = rows[d["i"][1].reshape(-1, 3)]
        iron = t[:, 0, 11] == B.PAINTED                      # the gate of stone above stays
        q = t[iron]
        for gate, over in p.gates:
            q = opened(p, q, gate, over, flat=True)
        if len(q) == iron.sum() and np.array_equal(q, t[iron]):
            continue
        t = np.concatenate([t[~iron], q])
        m = B.shared(t[..., :3] - d["origin"][1], t[..., 3:6], t[:, 0, 6:10], t[:, 0, 10:])
        files.read[name] = {"origin": d["origin"], "reach": d["reach"], **B.mesh_table(m, 512)}
        files.changed.add(name)
        log("  %s: the railing of the %s is open, %d triangles of it instead of %d" % (name, p.name, len(q), iron.sum()))


def heights(p, floors, area, files, log):
    """The heights to stand on, and the light's: every half metre and every metre."""
    w, h = B.SHEET
    left, north = B.AREA[0] - B.ORIGIN[0], B.ORIGIN[1] - B.AREA[3]
    i, j = int((p.at[0] - left) // w), int((p.at[1] - north) // h)
    x0, z0 = left + i * w, north + j * h
    whole = shapely.union_all([s for s, *_ in floors])
    corners = p.game(np.column_stack([np.array(whole.envelope.exterior.coords), np.zeros(5)]))[:, [0, 2]]
    assert (corners.min(axis=0) > (x0, z0)).all() and (corners.max(axis=0) < (x0 + w, z0 + h)).all(), "the place lies in two sheets"

    def drawn(each, storeys):
        """The heights at a grid of places, NAN where there is none of the floors."""
        a0, b0 = ((corners.min(axis=0) - (x0, z0)) / each).astype(int) - 1
        a1, b1 = ((corners.max(axis=0) - (x0, z0)) / each).astype(int) + 2
        a, b = np.meshgrid(np.arange(a0, a1), np.arange(b0, b1))
        q = p.local(np.column_stack([(x0 + (a + .5) * each).ravel(), (z0 + (b + .5) * each).ravel()]))
        y = np.full(len(q), np.nan)
        for storey in storeys:
            # A little beyond the edge too: between two places the height is that of both.
            for by in (.3, 0.0):
                for shape, height, s, _ in floors:
                    if s == storey:
                        on = shapely.contains_xy(shape.buffer(by), q)
                        on &= (np.isnan(y) | (by == 0)) | (storey > 0)
                        y[on] = height(q[on])
        inside = shapely.contains_xy(area.buffer(.1), q)
        y[~inside] = np.nan
        return (slice(b0, b1), slice(a0, a1)), y.reshape(a.shape)
    name = "ground_%d_%d.bin" % (i, j)
    d = files(name)
    g = np.frombuffer(d["ground"], "<i2").reshape(h * 2 + 1, w * 2 + 1).copy()
    at, y = drawn(.5, (0, 1))
    on = np.isfinite(y)
    g[at][on] = np.round(y[on] * 100)
    d["ground"] = g.tobytes()
    log("  %s: %d heights to stand on" % (name, on.sum()))
    # The light: the floors are its street, with nothing above them.
    at, y = drawn(1.0, (0,))
    on = np.isfinite(y)
    name = "sheet_%d_%d.bin" % (i, j)
    d = files(name)
    street = np.frombuffer(d["street"], "<f2").reshape(h, w, 2).copy()
    street[..., 0][at][on] = y[on]
    d["street"] = street.tobytes()
    d = files("far_%d_%d.bin" % (i, j))
    pictures = np.frombuffer(d["pictures"], np.uint8).reshape(-1, CHUNK, CHUNK, 4).copy()
    rows, cols = np.nonzero(on)
    rows, cols = rows + at[0].start, cols + at[1].start
    for k, number in enumerate(d["numbers"][1].tolist()):
        a, b = cols + int(x0) - (number % 1000 - 500) * CHUNK, rows + int(z0) - (number // 1000 - 500) * CHUNK
        s = (a >= 0) & (a < CHUNK) & (b >= 0) & (b < CHUNK)
        pictures[k][b[s], a[s], 0] = 0
    d["pictures"] = pictures.tobytes()
    return lambda q: np.array([next((height(np.array([v]))[0] for shape, height, s, _ in floors if s == 0 and shape.buffer(.05).contains(Point(v))), np.nan) for v in p.local(q)])


def footpaths(p, net, ground, log):
    """Leads the footpaths over the stairs: those of the map that end there go, and p.paths come instead. A place on one of them is a point of the map within 0.4 m, or lies on a link, or is new."""
    walk, links = net
    q = p.local(walk)
    gone = shapely.contains_xy(shapely.union_all(p.cleared), q)
    for v in p.gone:
        gone |= np.hypot(*(q - v).T) < .05
    links = links[~(gone[links[:, 0]] | gone[links[:, 1]])]
    points, new = [*walk], []
    far = np.hypot(*q.T)
    near = np.flatnonzero(~gone & (far < 200))
    if p.gone:                                               # the old way along the sidewalk, and the new one of the last time
        ours = np.array([v for way in p.paths for v in way])
        mine = np.zeros(len(walk), bool)
        mine[near] = np.hypot(*(q[near][:, None] - ours[None]).transpose(2, 0, 1)).min(axis=1) < .05
        links = links[~(mine[links[:, 0]] & mine[links[:, 1]])]
    at = {}

    def number(v):
        v = tuple(v)
        if v in at:
            return at[v]
        k = near[np.argmin(np.hypot(*(q[near] - v).T))]
        if np.hypot(*(q[k] - v)) < .1:
            at[v] = k
            return k
        points.append(p.game([(*v, 0)])[0, [0, 2]])
        at[v] = len(points) - 1
        return at[v]
    for way in p.paths:
        these = [number(v) for v in way]
        new += [(a, b, -1) for a, b in zip(these[:-1], these[1:])]
    have = {(min(a, b), max(a, b)) for a, b in links[:, :2].tolist()}
    new = [v for v in dict.fromkeys((min(a, b), max(a, b), c) for a, b, c in new) if v[:2] not in have]
    links = np.concatenate([links, np.array(new, int).reshape(-1, 3)])
    points = np.array(points)
    # A point that lies on a link of the map divides it.
    for v, k in at.items():
        a, b = points[links[:, 0]], points[links[:, 1]]
        way = b - a
        s = ((points[k] - a) * way).sum(axis=1) / np.maximum((way ** 2).sum(axis=1), 1e-9)
        off = np.abs((points[k] - a)[:, 0] * way[:, 1] - (points[k] - a)[:, 1] * way[:, 0]) / np.maximum(np.hypot(*way.T), 1e-9)
        for m in np.flatnonzero((off < .06) & (s > .001) & (s < .999) & (links[:, 2] < 0) & (links[:, 0] != k) & (links[:, 1] != k))[:1]:
            links = np.concatenate([np.delete(links, m, axis=0), [(links[m, 0], k, -1), (k, links[m, 1], -1)]])
    used = np.zeros(len(points), bool)
    used[links[:, :2]] = True
    long = np.hypot(*(points[[a for a, _, _ in new]] - points[[b for _, b, _ in new]]).T).sum() if new else 0
    a, b = (np.array([points[v[k]] for v in new]).reshape(-1, 2) for k in (0, 1))
    bad = steep(a, b, ground) if new else []
    log("  %s: %d pieces of footpath, %.0f m, %d of them over a wall" % (p.name, len(new), long, len(bad)))
    for k, start, end in bad:
        log("    from %s to %s, %.1f m from its start" % (*np.round(p.local([a[int(k)], b[int(k)]]), 2).tolist(), start))
    now = points[used], np.column_stack([(np.cumsum(used) - 1)[links[:, :2]], links[:, 2]])
    # From a map that had them already comes the same net with other numbers: leave it as it was.
    drawn = lambda walk, links: {(*sorted((tuple(a), tuple(b))), c) for a, b, c in zip(np.round(walk, 2)[links[:, 0]].tolist(), np.round(walk, 2)[links[:, 1]].tolist(), links[:, 2].tolist())}
    return net if drawn(*net) == drawn(*now) else now


def planted(p, stand, area, files, log):
    """Trees and things in there stand on the new ground."""
    count = 0
    for name in [n for n in files.changed if n.startswith("chunk_")]:
        d = files(name)
        i, j = map(int, name[6:-4].split("_"))
        trees = d["trees"][1].reshape(-1, 6).copy()
        q = trees[:, [0, 2]] + (i * CHUNK, j * CHUNK)
        for k in np.flatnonzero(shapely.contains_xy(area, p.local(q))) if len(q) else ():
            y = stand(q[k:k + 1])[0]
            if np.isfinite(y):
                trees[k, 1] = y - .05
                count += 1
        d["trees"] = d["trees"][0], trees
    log("  %s: %d trees stand on the new ground" % (p.name, count))


def make(out, write, log=print):
    files, at, ground = Files(out), origins(out), Ground(out)
    r = files("roads.bin", change=False)
    before = net = r["walk"][1].reshape(-1, 2).astype(float), r["links"][1].reshape(-1, 3)
    for p in (bir_hakeim(), grenelle()):
        landmarks(p, files, at, log)
        floors, area = clear(p, files, log)
        planted(p, heights(p, floors, area, files, log), area, files, log)
        railings(p, files, at, log)
        w, h = B.SHEET
        for name in files.changed:
            if name.startswith("ground_"):
                i, j = map(int, name[7:-4].split("_"))
                ground.sheets[i, j] = np.frombuffer(files(name)["ground"], "<i2").reshape(h * 2 + 1, w * 2 + 1)
        net = footpaths(p, net, ground, log)
    if net is not before:
        r["walk"], r["links"] = ("vector2", np.round(net[0], 2)), ("int", net[1])
        files.changed.add("roads.bin")
    if files("map.bin", change=False)["landmarks"] != max(at) + 1:
        files("map.bin")["landmarks"] = max(at) + 1
    for name in sorted(files.changed):
        write(name, files.read[name])


if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else B.OUT
    make(OUT, lambda name, value: packed.save(os.path.join(OUT, name), packed.variant(value)))
