"""Makes a famous building anew in the finished map, without a bake: after a change to the script that draws it.

  python again.py liberty                  (20 s; then look at it in the game, and run overview.py)
  python again.py liberty --to folder      leaves the map alone and writes the changed files there

Only for one that stands on open ground and replaces no house (a statue, a fountain, a monument), and only where it stood before: its meshes take the place of the old ones, file by file, so
there must be as many. A full bake gives the same result and needs the raw data of the whole map, which not every machine has.

It writes the meshes (landmark_N.bin), what one runs into (the chunks), the heights to stand on (ground_i_j.bin) and the pictures that the light works with: the one from above (far_i_j.bin)
and, where ground.DAYLIGHT says so, the height of the street (sheet_i_j.bin). What the ground has inside the outline of the building goes if it sticks out above the street around: that is paving laid over a hole in the survey.
Footpaths, trees and parked cars keep their places: a building that has grown across one of them needs the bake.
"""
import os
import sys
from glob import glob

import numpy as np
import shapely

import bake as B
import packed

CHUNK, NEAR = B.CHUNK, 1.5
CLEAR = .6          # Ground that stands so high above the street around the building is none (m).
WATER = -1.5        # Nothing so low is land here: the Seine lies at -2.5 (m).
AROUND = 3.0        # The ground up to so far from the building says how high the street is (m).


def plan_of(v):
    """The outline of points (x, up, z) from above."""
    return shapely.MultiPoint(np.asarray(v)[:, [0, 2]]).convex_hull


class Again:
    def __init__(self, name, to=None):
        self.name, self.to, self.read, self.changed = name, to or B.OUT, {}, set()
        module = next(m for m, k in B.to_build() if k == name)
        place = np.array([*module.PLACES[name][:2], 28.0])
        self.middle = B.to_game(place)[[0, 2]]
        street = self.street(shapely.Point(self.middle).buffer(12))
        self.new = B.make_landmark(name, [], lambda q: np.full(len(q), street + 28.0), {}, print)
        if any(gone for _, gone, _ in self.new["floors"]):
            raise SystemExit("%s replaces a house: that needs a bake" % name)
        self.plan = shapely.union_all([plan_of(t.reshape(-1, 3)) for t in (B.to_game(self.new["triangles"]),)])
        self.feet = shapely.union_all([shapely.Polygon(B.to_game(np.column_stack([*g.exterior.xy, np.zeros(len(g.exterior.coords))]))[:, [0, 2]]) for shape, _, _ in self.new["floors"] for g in shapely.get_parts(shape)])

    def file(self, name):
        if name not in self.read:
            self.read[name] = packed.read(os.path.join(B.OUT, name), kinds=True)
        return self.read[name]

    def street(self, shape):
        """How high the ground lies there, in the middle of all its heights that are no water."""
        x0, z0, x1, z1 = shape.bounds
        x, z = (a.ravel() for a in np.meshgrid(np.arange(x0, x1, .5), np.arange(z0, z1, .5)))
        on = shapely.contains_xy(shape, x, z)
        h = np.array([self.height(a, b) for a, b in zip(x[on], z[on])])
        return float(np.median(h[h > h.min() + 1.5])) if np.ptp(h) > 3 else float(np.median(h))

    def sheet(self, x, z):
        """The number of the sheet there and its corner."""
        left, top = B.AREA[0] - B.ORIGIN[0], B.ORIGIN[1] - B.AREA[3]
        i, j = int((x - left) // B.SHEET[0]), int((z - top) // B.SHEET[1])
        return (i, j), (left + i * B.SHEET[0], top + j * B.SHEET[1])

    def height(self, x, z):
        at, (x0, z0) = self.sheet(x, z)
        g = np.frombuffer(self.file("ground_%d_%d.bin" % at)["ground"], "<i2").reshape(B.SHEET[1] * 2 + 1, B.SHEET[0] * 2 + 1)
        return g[int((z - z0) * 2), int((x - x0) * 2)] * .01

    def meshes(self):
        """Puts the new meshes in the place of the old ones. Returns the outline of what stood there."""
        origins = {tuple(np.round(o).astype(int)) for o, _, _ in self.new["meshes"]}
        old = []
        for path in glob(os.path.join(B.OUT, "landmark_*.bin")):
            d = packed.read(path)
            if any(np.hypot(d["origin"][0] - o[0], d["origin"][2] - o[2]) <= NEAR for o in origins):
                old.append((int(os.path.basename(path)[9:-4]), d))
        old.sort(key=lambda q: q[0])
        if len(old) != len(self.new["meshes"]):
            raise SystemExit("%d meshes stand there and %d are new: that needs a bake" % (len(old), len(self.new["meshes"])))
        for (q, d), (origin, mesh, reach) in zip(old, self.new["meshes"]):
            print("  landmark_%d.bin: %d triangles instead of %d, from %d to %d m" % (q, len(mesh[4]) // 3, len(d["i"]) // 3, *reach))
            self.read["landmark_%d.bin" % q] = {"origin": ("vector3", [origin]), "reach": ("float", reach), **B.mesh_table(mesh, 512)}
            self.changed.add("landmark_%d.bin" % q)
        q, d = old[0]
        return plan_of(d["v"].reshape(-1, 3) + d["origin"])

    def chunks(self, old):
        """What one runs into, and the ground under it."""
        solid = self.new["solid"]
        here = shapely.union_all([old, self.plan, self.feet]).buffer(.3)
        x0, z0, x1, z1 = here.bounds
        street = self.street(self.feet.buffer(AROUND).difference(self.feet.buffer(.6)))
        home = np.floor(solid.mean(axis=1)[:, [0, 2]] / CHUNK).astype(int)
        for i in range(int(x0 // CHUNK), int(x1 // CHUNK) + 1):
            for j in range(int(z0 // CHUNK), int(z1 // CHUNK) + 1):
                name = "chunk_%d_%d.bin" % (i, j)
                if not os.path.exists(os.path.join(B.OUT, name)):
                    continue
                d, corner = self.file(name), np.array([i * CHUNK, 0, j * CHUNK], float)
                hit = d["hit"][1].reshape(-1, 3, 3).astype(float)
                stood = shapely.contains_xy(here, *(hit + corner)[..., [0, 2]].reshape(-1, 2).T).reshape(-1, 3).all(axis=1)
                mine = solid[(home == (i, j)).all(axis=1)] - corner
                v, t = d["v"][1].reshape(-1, 3).astype(float), d["i"][1].reshape(-1, 3)
                p = v[t[:d["ground"]]] + corner
                wrong = shapely.contains_xy(self.feet.buffer(.3), *p[..., [0, 2]].reshape(-1, 2).T).reshape(-1, 3).all(axis=1) & (p[..., 1].min(axis=1) > street + CLEAR)
                print("  %s: %d triangles to run into instead of %d, %d of its ground inside the building go" % (name, len(mine), stood.sum(), wrong.sum()))
                d["hit"] = "vector3", B.fine(np.concatenate([hit[~stood], mine]))
                keep = np.ones(len(t), bool)
                keep[:len(wrong)] = ~wrong
                used, new = np.unique(t[keep], return_inverse=True)          # the points that nobody needs any more go as well
                for key, width in (("v", 3), ("n", 3), ("c", 4), ("u", 2)):
                    d[key] = d[key][0], d[key][1].reshape(-1, width)[used]
                d["i"], d["ground"] = ("int", new.reshape(-1)), int(d["ground"] - wrong.sum())
                self.changed.add(name)
        return street

    def heights(self, street):
        """The heights to stand on inside the building, where they are those of the paving that is gone."""
        (i, j), (x, z) = self.sheet(*self.middle)
        name = "ground_%d_%d.bin" % (i, j)
        w, h = B.SHEET
        g = np.frombuffer(self.file(name)["ground"], "<i2").reshape(h * 2 + 1, w * 2 + 1).copy()
        x0, z0, x1, z1 = self.feet.buffer(1).bounds
        a, b, c, e = int((x0 - x) * 2), int((z0 - z) * 2), int((x1 - x) * 2) + 1, int((z1 - z) * 2) + 1
        u, v = np.meshgrid(x + np.arange(a, c) / 2, z + np.arange(b, e) / 2)
        on = shapely.contains_xy(self.feet.buffer(.3), u, v) & (g[b:e, a:c] > (street + CLEAR) * 100)
        g[b:e, a:c][on] = round(street * 100)
        print("  %s: %d heights" % (name, on.sum()))
        self.file(name)["ground"] = g.tobytes()
        self.changed.add(name)

    def light(self):
        """Low ground with open sky above it is no tunnel: the light gets its own height instead of the street's (ground.DAYLIGHT)."""
        (i, j), (x, z) = self.sheet(*self.middle)
        name = "sheet_%d_%d.bin" % (i, j)
        w, h = B.SHEET
        u, v = np.meshgrid(x + .5 + np.arange(w), z + .5 + np.arange(h))
        street = np.frombuffer(self.file(name)["street"], "<f2").reshape(h, w, 2).copy()
        own = np.frombuffer(self.file("ground_%d_%d.bin" % (i, j))["ground"], "<i2").reshape(h * 2 + 1, w * 2 + 1)[1:-1:2, 1:-1:2] * .01
        here = shapely.Point(B.ORIGIN[0] + self.middle[0], B.ORIGIN[1] - self.middle[1])
        near = np.hypot(u - self.middle[0], v - self.middle[1]) < 250
        for shape in B.G.DAYLIGHT:
            if not shapely.dwithin(shape, here, 100):
                continue
            on = np.zeros((h, w), bool)
            on[near] = shapely.contains_xy(shape, u[near] + B.ORIGIN[0], B.ORIGIN[1] - v[near])
            on &= (own > WATER) & (own < street[..., 0] - .3)
            if on.any():
                print("  %s: the light gets the own height of %d m2 of low ground" % (name, on.sum()))
                street[on, 0] = own[on]
                self.file(name)["street"] = street.tobytes()
                self.changed.add(name)

    def picture(self, old):
        """The picture from above: how high everything stands above the street, and its colour."""
        (i, j), (x, z) = self.sheet(*self.middle)
        name = "far_%d_%d.bin" % (i, j)
        d = self.file(name)
        numbers = d["numbers"][1].tolist()
        w, h = B.SHEET
        base = np.frombuffer(self.file("sheet_%d_%d.bin" % (i, j))["street"], "<f2").reshape(h, w, 2)[..., 0].astype(float)
        whole = np.zeros((h, w, 4), np.uint8)
        pictures = np.frombuffer(d["pictures"], np.uint8).reshape(-1, CHUNK, CHUNK, 4).copy()
        places = {k: ((number % 1000 - 500) * CHUNK - int(x), (number // 1000 - 500) * CHUNK - int(z)) for k, number in enumerate(numbers)}
        for k, (a, b) in places.items():
            whole[b:b + CHUNK, a:a + CHUNK] = pictures[k]
        here = shapely.union_all([old, self.plan, self.feet]).buffer(1)
        u, v = np.meshgrid(x + .5 + np.arange(w), z + .5 + np.arange(h))
        near = np.hypot(u - self.middle[0], v - self.middle[1]) < 60
        on = np.zeros((h, w), bool)
        on[near] = shapely.contains_xy(here, u[near], v[near])
        stood = on & (whole[..., 0] > 0)
        ring = near & ~on & (whole[..., 0] == 0) & (np.hypot(u - self.middle[0], v - self.middle[1]) < np.sqrt(here.area) + 2)
        whole[stood] = (0, *np.median(whole[ring][:, 1:], axis=0).astype(int))
        q = B.to_game(B.spread_over(self.new["triangles"], 24, B.AREA))
        at = (q[:, 2] - z).astype(int), (q[:, 0] - x).astype(int)
        tall = np.zeros((h, w))
        np.maximum.at(tall, at, q[:, 1])
        s = tall > 0
        whole[s] = np.column_stack([np.clip(np.round(tall[s] - base[s]), 0, 255), np.full((s.sum(), 3), np.sqrt((.23, .22, .20)) * 255 + .5)]).astype(np.uint8)
        print("  %s: %d pixels of the picture from above instead of %d, up to %d m high" % (name, s.sum(), stood.sum(), whole[s][:, 0].max()))
        for k, (a, b) in places.items():
            pictures[k] = whole[b:b + CHUNK, a:a + CHUNK]
        d["pictures"] = pictures.tobytes()
        self.changed.add(name)

    def write(self):
        for name in sorted(self.changed):
            packed.save(os.path.join(self.to, name), packed.variant(self.read[name]))
        print("  %d files written to %s" % (len(self.changed), self.to))


def main(name, to=None):
    a = Again(name, to)
    old = a.meshes()
    a.heights(a.chunks(old))
    a.light()
    a.picture(old)
    a.write()


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[3] if sys.argv[2:3] == ["--to"] else None)
