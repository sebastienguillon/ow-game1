"""Reads the files downloaded by fetch.py. All coordinates come out in Lambert 93 (EPSG:2154), in meters."""
import concurrent.futures
import glob
import json
import math
import os
import pickle
import shutil
import zipfile

import numpy as np
from lxml import etree

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
A, E2 = 6378137.0, 0.00669438002290        # GRS80 ellipsoid
E = math.sqrt(E2)


class Conic:
    """A Lambert conformal conic projection with two standard parallels, both ways."""

    def __init__(self, lat0, lat1, lat2, x0, y0, lon0=3.0):
        lat0, lat1, lat2 = (math.radians(v) for v in (lat0, lat1, lat2))
        self.lon0, self.x0 = math.radians(lon0), x0
        m = lambda a: math.cos(a) / math.sqrt(1 - E2 * math.sin(a) ** 2)
        self.n = math.log(m(lat1) / m(lat2)) / (self._iso(lat2) - self._iso(lat1))
        self.c = A * m(lat1) / self.n * math.exp(self.n * self._iso(lat1))
        self.ys = y0 + self.c * math.exp(-self.n * self._iso(lat0))

    @staticmethod
    def _iso(a):
        s = np.sin(a)
        return np.log(np.tan(np.pi / 4 + a / 2) * ((1 - E * s) / (1 + E * s)) ** (E / 2))

    def forward(self, lon, lat):
        r = self.c * np.exp(-self.n * self._iso(lat))
        t = self.n * (lon - self.lon0)
        return self.x0 + r * np.sin(t), self.ys - r * np.cos(t)

    def inverse(self, x, y):
        dx, dy = x - self.x0, self.ys - y
        iso = -np.log(np.hypot(dx, dy) / self.c) / self.n
        lat = 2 * np.arctan(np.exp(iso)) - np.pi / 2
        for _ in range(6):
            s = np.sin(lat)
            lat = 2 * np.arctan(((1 + E * s) / (1 - E * s)) ** (E / 2) * np.exp(iso)) - np.pi / 2
        return self.lon0 + np.arctan2(dx, dy) / self.n, lat


L93 = Conic(46.5, 44, 49, 700000, 6600000)
CC49 = Conic(49, 48.25, 49.75, 1700000, 8200000)


def cc49_to_l93(points):
    return np.stack(L93.forward(*CC49.inverse(points[:, 0], points[:, 1])), axis=1)


# What layer() and survey() give: only what touches this box (x0, y0, x1, y1), or everything. bake.py works in sheets, several at a
# time, and there is no room in memory for the whole city in each of them.
window = None
CELL = 500
USED = ("LimiteVoirie", "Facade", "Mur", "QuaiFluvioMaritime", "Arbre")      # the kinds of survey() that count; some others have wrong coordinates


def look_at(area, margin=60):
    global window
    window = area and (area[0] - margin, area[1] - margin, area[2] + margin, area[3] + margin)


def _bounds(c):
    """The box around nested lists of coordinates."""
    if isinstance(c[0], (int, float)):
        return c[0], c[1], c[0], c[1]
    x0, y0, x1, y1 = zip(*map(_bounds, c))
    return min(x0), min(y0), max(x1), max(y1)


def _in_window(name, path, everything):
    """The items of a file that touch the window, in their order. They are kept in squares of CELL meters, sorted into them when the file
    is newer. everything() gives them all: (box, item)."""
    folder = os.path.join(RAW, "cells", "%s-%d-%d" % (name, os.path.getmtime(path), os.path.getsize(path)))
    if not os.path.isdir(folder):
        cells = {}
        for n, (b, item) in enumerate(everything()):
            for i in range(int(b[0] // CELL), int(b[2] // CELL) + 1):
                for j in range(int(b[1] // CELL), int(b[3] // CELL) + 1):
                    cells.setdefault((i, j), []).append((n, b, item))
        mine = "%s.%d" % (folder, os.getpid())      # several processes may do this at once: the first one to finish wins
        os.makedirs(mine)
        for at, items in cells.items():
            with open(os.path.join(mine, "%d_%d.pickle" % at), "wb") as f:
                pickle.dump(items, f)
        try:
            os.rename(mine, folder)
        except OSError:
            shutil.rmtree(mine)
        for old in glob.glob(os.path.join(RAW, "cells", name + "-*-*")):
            if old != folder and "." not in os.path.basename(old):
                shutil.rmtree(old, ignore_errors=True)
    x0, y0, x1, y1 = window
    found = {}
    for i in range(int(x0 // CELL), int(x1 // CELL) + 1):
        for j in range(int(y0 // CELL), int(y1 // CELL) + 1):
            cell = os.path.join(folder, "%d_%d.pickle" % (i, j))
            if os.path.exists(cell):
                with open(cell, "rb") as f:
                    for n, b, item in pickle.load(f):
                        if b[0] <= x1 and b[2] >= x0 and b[1] <= y1 and b[3] >= y0:
                            found[n] = item
    return [found[n] for n in sorted(found)]


def layer(name):
    """The features of a BD TOPO layer in the window: a list of (geometry, properties)."""
    path = os.path.join(RAW, name + ".json")

    def everything():
        with open(path, encoding="utf-8") as f:
            return [(f["geometry"], f["properties"]) for f in json.load(f)["features"]]
    if window is None:
        return everything()
    return _in_window(name, path, lambda: ((_bounds(g["coordinates"]), (g, p)) for g, p in everything()))


def _district(path):
    """One district of the survey, in its own process."""
    kinds, points, seen = [], [], set()
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if not name.lower().endswith(".gml"):
                continue
            for _, e in etree.iterparse(z.open(name), events=("end",), tag=("{*}featureMember", "{*}member"),
                    resolve_entities=False, no_network=True, huge_tree=True):
                o = e[0]
                kind = etree.QName(o).localname.replace("PCRS", "")
                ident = o.findtext("{*}idObjet") or o.findtext("{*}idHabillage")
                if kind != "EmpriseEchange" and (kind, ident) not in seen:
                    seen.add((kind, ident))
                    extra = {k: o.findtext("{*}" + k) for k in ("libelle", "angleRotation", "typeMur", "nature", "reseau")}
                    extra = {k: v for k, v in extra.items() if v}
                    extra["date"] = (o.findtext("{*}dateLeve") or "")[:4]
                    for g in o.iter("{*}posList", "{*}pos"):
                        kinds.append((kind, ident, extra))
                        points.append(np.array(g.text.split(), float).reshape(-1, 2))
                e.clear()
    ends = np.cumsum([len(p) for p in points])[:-1]
    return kinds, np.split(cc49_to_l93(np.concatenate(points)), ends)


def survey():
    """The street survey (PCRS) in the window: {kind: [(points, extra), ...]}, without the objects that two districts share."""
    cache = os.path.join(RAW, "survey.pickle")      # written by this script
    districts = sorted(glob.glob(os.path.join(RAW, "pcrs_*.zip")))
    if not os.path.exists(cache) or any(os.path.getmtime(path) > os.path.getmtime(cache) for path in districts):
        out, seen = {}, set()
        with concurrent.futures.ProcessPoolExecutor(3) as pool:
            for kinds, points in pool.map(_district, districts):
                mine = {(k, i) for k, i, _ in kinds}
                for (kind, ident, extra), p in zip(kinds, points):
                    if (kind, ident) not in seen:
                        out.setdefault(kind, []).append((p, extra))
                seen |= mine
        with open(cache + ".part", "wb") as f:
            pickle.dump(out, f)
        os.replace(cache + ".part", cache)

    def everything():
        with open(cache, "rb") as f:
            return pickle.load(f)
    if window is None:
        return everything()
    out = {}
    for kind, item in _in_window("survey", cache, lambda: (((*p.min(axis=0), *p.max(axis=0)), (kind, (p, extra))) for kind, items in everything().items() if kind in USED for p, extra in items)):
        out.setdefault(kind, []).append(item)
    return out


def step_edges():
    """The edges of the steps outdoors, in the street survey: a list of lines."""
    cache = os.path.join(RAW, "survey.pickle")

    def everything():
        with open(cache, "rb") as f:
            return [p for p, _ in pickle.load(f)["MarcheEscalier"]]
    if window is None:
        return everything()
    return _in_window("steps", cache, lambda: (((*p.min(axis=0), *p.max(axis=0)), p) for p in everything()))


def heights(kind, box, tile=1000, per_meter=2):
    """MNT (ground) or MNH (what stands on it) for box = (x0, y0, x1, y1), with 2 pixels per meter or 1; row 0 is the north edge."""
    x0, y0, x1, y1 = box
    out = np.full(((y1 - y0) * per_meter, (x1 - x0) * per_meter), np.nan, np.float32)
    for path in glob.glob(os.path.join(RAW, kind + "_*.bil")):
        tx, ty = (int(v) for v in os.path.basename(path)[4:-4].split("_"))
        n = tile * per_meter
        gx, gy = (tx - x0) * per_meter, (y1 - ty - tile) * per_meter
        r0, r1 = max(0, gy), min(out.shape[0], gy + n)
        c0, c1 = max(0, gx), min(out.shape[1], gx + n)
        if r0 < r1 and c0 < c1:
            a = np.memmap(path, "<f4", "r").reshape(tile * 2, tile * 2)[::2 // per_meter, ::2 // per_meter]
            out[r0:r1, c0:c1] = a[r0 - gy:r1 - gy, c0 - gx:c1 - gx]
    out[(out < -90) | (out > 9000)] = np.nan
    return out
