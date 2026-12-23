"""Reads the files downloaded by fetch.py. All coordinates come out in Lambert 93 (EPSG:2154), in meters."""
import concurrent.futures
import glob
import json
import math
import os
import pickle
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


def layer(name):
    """The features of a BD TOPO layer: a list of (geometry, properties)."""
    with open(os.path.join(RAW, name + ".json"), encoding="utf-8") as f:
        return [(f["geometry"], f["properties"]) for f in json.load(f)["features"]]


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
    """The street survey (PCRS): {kind: [(points, extra), ...]}, without the objects that two districts share."""
    cache = os.path.join(RAW, "survey.pickle")      # written by this script
    if not os.path.exists(cache):
        out, seen = {}, set()
        with concurrent.futures.ProcessPoolExecutor(4) as pool:
            for kinds, points in pool.map(_district, sorted(glob.glob(os.path.join(RAW, "pcrs_*.zip")))):
                mine = {(k, i) for k, i, _ in kinds}
                for (kind, ident, extra), p in zip(kinds, points):
                    if (kind, ident) not in seen:
                        out.setdefault(kind, []).append((p, extra))
                seen |= mine
        with open(cache + ".part", "wb") as f:
            pickle.dump(out, f)
        os.replace(cache + ".part", cache)
    with open(cache, "rb") as f:
        return pickle.load(f)


def heights(kind, box, tile=1000, per_meter=2):
    """MNT (ground) or MNH (what stands on it) for box = (x0, y0, x1, y1); row 0 is the north edge."""
    x0, y0, x1, y1 = box
    out = np.full(((y1 - y0) * per_meter, (x1 - x0) * per_meter), np.nan, np.float32)
    for path in glob.glob(os.path.join(RAW, kind + "_*.bil")):
        tx, ty = (int(v) for v in os.path.basename(path)[4:-4].split("_"))
        n = tile * per_meter
        a = np.fromfile(path, "<f4").reshape(n, n)
        gx, gy = (tx - x0) * per_meter, (y1 - ty - tile) * per_meter
        r0, r1 = max(0, gy), min(out.shape[0], gy + n)
        c0, c1 = max(0, gx), min(out.shape[1], gx + n)
        if r0 < r1 and c0 < c1:
            out[r0:r1, c0:c1] = a[r0 - gy:r1 - gy, c0 - gx:c1 - gx]
    out[(out < -90) | (out > 9000)] = np.nan
    return out
