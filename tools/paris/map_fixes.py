"""Idempotent post-bake map fixer for verified terrain, building, road, parking, prop, and footpath defects.

    python tools/paris/map_fixes.py      (~45 s; updates finished assets/paris/ idempotently; run overview.py if sheets changed)

Also invoked at the end of bake.py (before overview.py). Needs no raw/ data: works directly on assets/paris/
just like across.py, island.py, and pajol_station.py.
"""
import math
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import shapely
from scipy import ndimage
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

import across
import extent
import packed

CHUNK = extent.CHUNK
UP = 256
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "paris")
L93_ORIGIN = np.array([652000.0, 6861800.0, 28.0], float)

WEIR = [
    (-40000.0, -1965.0), (-8197.0, -1949.0), (-8177.0, -1934.0),
    (-8157.0, -1918.0), (-8137.0, -1908.0), (-8075.0, -1866.0),
    (-8060.0, -1833.0), (-5700.0, -3700.0),
]
UPPER, LOWER = -1.0, -4.3
DRY_RECTS = [
    (28.0, -878.0, 112.0, 117.0),
    (-4888.0, -2672.0, 72.0, 188.0),
    (3180.0, 2998.0, 42.0, 54.0),
    (3222.0, 3020.0, 70.0, 75.0),
    (-8180.0, 588.0, 575.0, 52.0),
    (-8674.0, 2620.0, 32.0, 48.0),
    (-8580.0, 2834.0, 34.0, 24.0),
    (-8566.0, 2858.0, 32.0, 22.0),
]

# Surface layers/styles (shaders/paris.gdshader)
LIMESTONE, PLASTER, ZINC, SLATE, COBBLES, GRANITE, ASPHALT, CONCRETE, GRASS, GRAVEL, BRICK, PAVING = range(12)
SURFACE, STREET = 0, 1
GROUND_THING_KINDS = {4, 5, 6, 11, 12, 13, 18, 19}   # bench, morris, kiosk, wallace, planter, menu, flowers, shrub
CAFE_THING_KINDS = {10, 12, 13}                      # cafe, planter, menu


def river_level_arr(xs, zs):
    xs = np.asarray(xs, dtype=np.float64)
    zs = np.asarray(zs, dtype=np.float64)
    thresh = np.full_like(xs, WEIR[0][1])
    for wx, wz in WEIR[1:]:
        thresh = np.where(xs >= wx, wz, thresh)
    return np.where(zs >= thresh, UPPER, LOWER)


def in_dry_arr(xs, zs):
    xs = np.asarray(xs, dtype=np.float64)
    zs = np.asarray(zs, dtype=np.float64)
    m = np.zeros(xs.shape, dtype=bool)
    for rx, rz, rw, rh in DRY_RECTS:
        m |= (xs >= rx) & (xs <= rx + rw) & (zs >= rz) & (zs <= rz + rh)
    return m


class MapFiles:
    """Caches reads and tracks modified files in assets/paris/, plus fast ground lookup & edge sync."""

    def __init__(self, out):
        self.out = out
        self.read = {}
        self.changed = set()
        mp = self.get("map.bin")
        self.corner_x = float(mp["x"])
        self.corner_z = float(mp["z"])
        self.width = float(mp["width"])
        self.depth = float(mp["depth"])
        self.sheet_x = int(mp["sheet"][1][0])
        self.sheet_z = int(mp["sheet"][1][1])
        self.across = int(self.width) // self.sheet_x
        self.down = int(self.depth) // self.sheet_z
        self.landmarks = int(mp["landmarks"])
        ck = mp["chunks"][1].reshape(-1, 2)
        self.chunks = sorted({(int(r[0]), int(r[1])) for r in ck})
        self.chunk_set = set(self.chunks)
        self._ggrid = {}   # (sx, sy) -> int16 (2*sheet_z+1, 2*sheet_x+1)
        self._gdirty = set()
        self.patch_boxes = []  # (x0, z0, x1, z1) of raised crater/chasm patches

    def exists(self, name):
        return name in self.read or os.path.exists(os.path.join(self.out, name))

    def get(self, name):
        if name not in self.read:
            self.read[name] = packed.read(os.path.join(self.out, name), kinds=True)
        return self.read[name]

    def mark(self, name):
        self.changed.add(name)

    def ground_grid(self, sx, sy):
        key = (int(sx), int(sy))
        if key not in self._ggrid:
            name = "ground_%d_%d.bin" % key
            if not self.exists(name):
                return None
            d = self.get(name)
            self._ggrid[key] = np.frombuffer(d["ground"], "<i2").reshape(self.sheet_z * 2 + 1, self.sheet_x * 2 + 1).copy()
        return self._ggrid[key]

    def mark_ground(self, sx, sy):
        key = (int(sx), int(sy))
        self._gdirty.add(key)

    def sync_ground_edges(self):
        """Mirror shared row/col borders between neighboring ground sheets (matches bake.assemble)."""
        orig_dirty = set(self._gdirty)
        for (sx, sy) in sorted(orig_dirty):
            g = self._ggrid[(sx, sy)]
            if self.exists("ground_%d_%d.bin" % (sx - 1, sy)):
                ng = self.ground_grid(sx - 1, sy)
                if ng is not None and not np.array_equal(ng[:, -1], g[:, 0]):
                    ng[:, -1] = g[:, 0]
                    self._gdirty.add((sx - 1, sy))
            if self.exists("ground_%d_%d.bin" % (sx, sy - 1)):
                ng = self.ground_grid(sx, sy - 1)
                if ng is not None and not np.array_equal(ng[-1, :], g[0, :]):
                    ng[-1, :] = g[0, :]
                    self._gdirty.add((sx, sy - 1))
            if self.exists("ground_%d_%d.bin" % (sx + 1, sy)):
                ng = self.ground_grid(sx + 1, sy)
                if ng is not None and not np.array_equal(g[:, -1], ng[:, 0]):
                    if (sx + 1, sy) not in orig_dirty:
                        ng[:, 0] = g[:, -1]
                        self._gdirty.add((sx + 1, sy))
                    else:
                        g[:, -1] = ng[:, 0]
            if self.exists("ground_%d_%d.bin" % (sx, sy + 1)):
                ng = self.ground_grid(sx, sy + 1)
                if ng is not None and not np.array_equal(g[-1, :], ng[0, :]):
                    if (sx, sy + 1) not in orig_dirty:
                        ng[0, :] = g[-1, :]
                        self._gdirty.add((sx, sy + 1))
                    else:
                        g[-1, :] = ng[0, :]
            if self.exists("ground_%d_%d.bin" % (sx - 1, sy - 1)):
                ng = self.ground_grid(sx - 1, sy - 1)
                if ng is not None and ng[-1, -1] != g[0, 0]:
                    ng[-1, -1] = g[0, 0]
                    self._gdirty.add((sx - 1, sy - 1))
        for key in sorted(self._gdirty):
            name = "ground_%d_%d.bin" % key
            d = self.get(name)
            d["ground"] = self._ggrid[key].tobytes()
            self.mark(name)

    def ground_heights(self, xs, zs):
        xs = np.asarray(xs, dtype=np.float64)
        zs = np.asarray(zs, dtype=np.float64)
        u = np.clip((xs - self.corner_x) * 2.0 - 0.5, 0.0, self.width * 2.0 - 1e-3)
        v = np.clip((zs - self.corner_z) * 2.0 - 0.5, 0.0, self.depth * 2.0 - 1e-3)
        ci = u.astype(np.int32)
        cj = v.astype(np.int32)
        du = u - ci
        dv = v - cj
        sw, sh = self.sheet_x * 2, self.sheet_z * 2
        sx = ci // sw
        sy = cj // sh
        lx = ci - sx * sw
        ly = cj - sy * sh
        out = np.full(xs.shape, np.nan, dtype=np.float64)
        keys = sx * 1000 + sy
        for k in np.unique(keys):
            sxi, syi = int(k // 1000), int(k % 1000)
            g = self.ground_grid(sxi, syi)
            if g is None:
                continue
            m = keys == k
            x_, y_, a_, b_ = lx[m], ly[m], du[m], dv[m]
            out[m] = ((g[y_, x_] * (1 - a_) + g[y_, x_ + 1] * a_) * (1 - b_) +
                      (g[y_ + 1, x_] * (1 - a_) + g[y_ + 1, x_ + 1] * a_) * b_) * 0.01
        return out

    def ground_height(self, x, z):
        return float(self.ground_heights(np.array([x]), np.array([z]))[0])

    def write_all(self, write):
        self.sync_ground_edges()
        self.sync_holodeck_cuts()
        for name in sorted(self.changed):
            write(name, self.read[name])
        return len(self.changed)

    def sync_holodeck_cuts(self):
        """Recompute holodeck.bin cuts for any perimeter chunk whose triangle or hit indices shifted."""
        if not self.exists("holodeck.bin"):
            return
        hd = self.get("holodeck.bin")
        cuts = hd["cuts"][1].reshape(-1, 6).copy()
        changed_chunks = {
            tuple(int(v) for v in name[6:-4].split("_"))
            for name in self.changed
            if name.startswith("chunk_") and name.endswith(".bin")
        }
        if not changed_chunks:
            return
        # Map each chunk key in cuts -> which perimeter sides touch it (missing 4-neighbors)
        SIDES = ((1, 0), (-1, 0), (0, 1), (0, -1))
        hd_changed = False
        for row_i, row in enumerate(cuts):
            ck = (int(row[0]), int(row[1]))
            if ck not in changed_chunks:
                continue
            cname = "chunk_%d_%d.bin" % ck
            d = self.get(cname)
            ox, oz = ck[0] * CHUNK, ck[1] * CHUNK
            # Find missing 4-neighbor sides of `ck`
            sides = []
            for d_idx, (sx_, sz_) in enumerate(SIDES):
                nbr = (ck[0] - sx_, ck[1] - sz_)
                if nbr not in self.chunk_set:
                    axis = 1 if d_idx < 2 else 0
                    at = (nbr[1 - axis] + (sx_ + sz_ > 0)) * CHUNK
                    sign = sx_ + sz_
                    sides.append((axis, at, sign))
            if not sides:
                continue
            v = d["v"][1].reshape(-1, 3).astype(float) + [ox, 0, oz]
            u = d["u"][1].reshape(-1, 2).astype(float)
            idx = d["i"][1].reshape(-1, 3)
            tri_v = v[idx]
            tri_u = u[idx]
            g_cnt = int(d["ground"])
            planks = []
            walls = []
            h = d["hit"][1].reshape(-1, 3, 3).astype(float) + [ox, 0, oz] if len(d["hit"][1]) else np.zeros((0, 3, 3))
            for axis, at, sign in sides:
                # Match holodeck.py: planks have PAINTED (u.y == 3) and sit at MARK = 1.2m inside the edge
                col_coord = tri_v[..., 2 if axis == 0 else 0]
                inside_v = (col_coord - at) * sign
                p_mask = (np.arange(len(idx)) >= g_cnt) & (np.round(tri_u[..., 1]) == 3).all(axis=1) & (np.abs(inside_v - 1.2) < 0.05).all(axis=1)
                planks.append(np.flatnonzero(p_mask))
                if len(h):
                    h_coord = h[..., 2 if axis == 0 else 0]
                    inside_h = (h_coord - at) * sign
                    w_mask = (np.abs(inside_h - 1.2) < 0.02).all(axis=1) & (h[..., 1].min(axis=1) < -4.5)
                    walls.append(np.flatnonzero(w_mask))
            p_all = np.unique(np.concatenate(planks)) if planks else np.zeros(0, int)
            w_all = np.unique(np.concatenate(walls)) if walls else np.zeros(0, int)
            new_row = [ck[0], ck[1], int(p_all[0]) if len(p_all) else 0, len(p_all), int(w_all[0]) if len(w_all) else 0, len(w_all)]
            if list(row) != new_row:
                cuts[row_i] = new_row
                hd_changed = True
        if hd_changed:
            hd["cuts"] = ("int", cuts)
            self.mark("holodeck.bin")


def _unpack_chunk(d, cx, cz):
    corner = np.array([cx * CHUNK, 0.0, cz * CHUNK], float)
    v = d["v"][1].reshape(-1, 3).astype(float) + corner
    n = d["n"][1].reshape(-1, 3).astype(float)
    c = d["c"][1].reshape(-1, 4).astype(float)
    u = d["u"][1].reshape(-1, 2).astype(float)
    rows = np.column_stack([v, n, c, u])
    idx = d["i"][1].reshape(-1, 3)
    g_cnt = int(d["ground"])
    return corner, rows[idx[:g_cnt]], rows[idx[g_cnt:]]


def _repack_chunk(d, corner, gt, nt):
    parts = [a for a in (gt, nt) if len(a)]
    if not parts:
        d["v"], d["n"], d["c"], d["u"] = ("vector3", np.zeros((0, 3))), ("vector3", np.zeros((0, 3))), ("color", np.zeros((0, 4))), ("vector2", np.zeros((0, 2)))
        d["i"], d["ground"] = ("int", np.zeros(0, np.int32)), 0
        return
    flat = np.concatenate(parts, axis=0).reshape(-1, 12)
    flat[:, :3] = np.round((flat[:, :3] - corner) * UP) / UP
    key = np.round(flat * [1000, 1000, 1000, 100, 100, 100, 500, 500, 500, 255, 10, 10]).astype(np.int64)
    _, first, number = np.unique(key, axis=0, return_index=True, return_inverse=True)
    order = np.argsort(first)
    rank = np.empty(len(order), int)
    rank[order] = np.arange(len(order))
    kept = flat[first[order]]
    d["v"] = ("vector3", kept[:, :3])
    d["n"] = ("vector3", np.round(kept[:, 3:6], 3))
    d["c"] = ("color", np.round(kept[:, 6:10], 3))
    d["u"] = ("vector2", kept[:, 10:])
    d["i"] = ("int", rank[number.ravel()])
    d["ground"] = len(gt)


def _fill_harmonic(patch, mask):
    """Exact Dirichlet harmonic inpainting on 2D float patch where `mask` is True (fixed on ~mask)."""
    h, w = patch.shape
    mask = mask.copy()
    # Boundary pixels of patch cannot be masked
    mask[0, :] = mask[-1, :] = mask[:, 0] = mask[:, -1] = False
    ys, xs = np.where(mask)
    n = len(ys)
    if n == 0:
        return patch
    idx_map = np.full((h, w), -1, np.int32)
    idx_map[ys, xs] = np.arange(n, dtype=np.int32)
    A = lil_matrix((n, n), dtype=np.float64)
    b = np.zeros(n, dtype=np.float64)
    for k, (r, c) in enumerate(zip(ys, xs)):
        A[k, k] = 4.0
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            j = idx_map[nr, nc]
            if j >= 0:
                A[k, j] = -1.0
            else:
                b[k] += patch[nr, nc]
    sol = spsolve(A.tocsr(), b)
    out = patch.copy()
    out[ys, xs] = sol
    return out


def _tri_normals_up(tris):
    """Set triangle normals from geometry and ensure clockwise-from-normal winding (Godot convention)."""
    n, area = across.normals(tris)
    # Godot chunk faces wind clockwise from the side the normal points to: cross(p1-p0, p2-p0) points OPPOSITE to n!
    # Wait: across.py line 294: wrong = einsum(normals(new)[0], new[:, 0, 3:6]) > 0 -> new[wrong] = new[wrong][:, ::-1]
    # Because cross(p1-p0, p2-p0) is CCW normal; in Godot CW front-face means cross(p1-p0, p2-p0) . normal < 0!
    up = np.where(n[:, 1:2] < 0, -n, n)
    tris[:, :, 3:6] = up[:, None, :]
    wrong = np.einsum("ij,ij->i", across.normals(tris)[0], tris[:, 0, 3:6]) > 0
    tris[wrong] = tris[wrong][:, ::-1]
    return tris


def _quad_tris(c0, c1, c2, c3, normal, color, uv):
    """Make 2 triangles (shape (2,3,12)) with correct Godot CW-from-normal winding."""
    n = np.asarray(normal, float)
    n = n / max(np.linalg.norm(n), 1e-9)
    raw = np.array([
        [(*c0, *n, *color, *uv), (*c1, *n, *color, *uv), (*c2, *n, *color, *uv)],
        [(*c0, *n, *color, *uv), (*c2, *n, *color, *uv), (*c3, *n, *color, *uv)],
    ], float)
    wrong = np.einsum("ij,ij->i", across.normals(raw)[0], raw[:, 0, 3:6]) > 0
    raw[wrong] = raw[wrong][:, ::-1]
    return raw


def _sheet_of(files, x, z):
    sx = int(math.floor((x - files.corner_x) / files.sheet_x))
    sy = int(math.floor((z - files.corner_z) / files.sheet_z))
    return sx, sy


def _update_sheet_street_h(files, sx, sy, r0, r1, c0, c1, g_new):
    """Sync 1 m/px sheet street[..., 0] height from updated 0.5 m/px ground grid in [r0:r1, c0:c1]."""
    sname = "sheet_%d_%d.bin" % (sx, sy)
    if not files.exists(sname):
        return
    sh = files.get(sname)
    st = np.frombuffer(sh["street"], "<f2").reshape(files.sheet_z, files.sheet_x, 2).copy()
    sr0, sr1 = max(0, r0 // 2), min(files.sheet_z, (r1 + 1) // 2)
    sc0, sc1 = max(0, c0 // 2), min(files.sheet_x, (c1 + 1) // 2)
    # 2x2 average of 0.5m samples -> 1m texel
    g_m = g_new[sr0 * 2:sr1 * 2, sc0 * 2:sc1 * 2].astype(np.float32) * 0.01
    h1 = g_m.reshape(sr1 - sr0, 2, sc1 - sc0, 2).mean(axis=(1, 3))
    st[sr0:sr1, sc0:sc1, 0] = h1.astype(np.float16)
    sh["street"] = st.tobytes()
    files.mark(sname)


def _lift_terrain_in_box(files, x0, z0, x1, z1, changed_world_fn, log_prefix):
    """Lift sunken chunk ground vertices, far terrain vertices, trees, and ground things inside [x0,x1]x[z0,z1]."""
    cx0, cx1 = int(math.floor(x0 / CHUNK)), int(math.floor(x1 / CHUNK))
    cz0, cz1 = int(math.floor(z0 / CHUNK)), int(math.floor(z1 / CHUNK))
    lifted_v = 0
    for cx in range(cx0, cx1 + 1):
        for cz in range(cz0, cz1 + 1):
            cname = "chunk_%d_%d.bin" % (cx, cz)
            if not files.exists(cname):
                continue
            d = files.get(cname)
            corner, gt, nt = _unpack_chunk(d, cx, cz)
            changed_c = False
            if len(gt):
                pts = gt[:, :, :3].reshape(-1, 3)
                in_b = (pts[:, 0] >= x0) & (pts[:, 0] <= x1) & (pts[:, 2] >= z0) & (pts[:, 2] <= z1)
                if in_b.any():
                    idx_in = np.where(in_b)[0]
                    target_y = changed_world_fn(pts[idx_in, 0], pts[idx_in, 2])
                    need = target_y > pts[idx_in, 1] + 0.15
                    if need.any():
                        fix_i = idx_in[need]
                        pts[fix_i, 1] = target_y[need]
                        gt_new = gt.copy()
                        gt_new[:, :, :3] = pts.reshape(-1, 3, 3)
                        # Recompute normals on touched ground triangles
                        touched_tri = np.zeros(len(gt), bool)
                        touched_tri[fix_i // 3] = True
                        gt_new[touched_tri] = _tri_normals_up(gt_new[touched_tri])
                        gt = gt_new
                        lifted_v += int(need.sum())
                        changed_c = True
            # Re-seat trees inside box
            tr = d["trees"][1].reshape(-1, 6).copy() if len(d["trees"][1]) else np.zeros((0, 6))
            if len(tr):
                tx, ty, tz = tr[:, 0] + corner[0], tr[:, 1], tr[:, 2] + corner[2]
                in_t = (tx >= x0) & (tx <= x1) & (tz >= z0) & (tz <= z1)
                if in_t.any():
                    gy = changed_world_fn(tx[in_t], tz[in_t])
                    need_t = gy > ty[in_t] + 0.25
                    if need_t.any():
                        ti = np.where(in_t)[0][need_t]
                        tr[ti, 1] = np.round(gy[need_t] * 32) / 32
                        d["trees"] = ("float", tr.ravel())
                        changed_c = True
            # Re-seat ground things inside box
            th = d["things"][1].reshape(-1, 8).copy() if len(d["things"][1]) else np.zeros((0, 8))
            if len(th):
                wx, wy, wz = th[:, 1] + corner[0], th[:, 2], th[:, 3] + corner[2]
                is_g = np.isin(th[:, 0].astype(int), list(GROUND_THING_KINDS | {0, 1, 3}))
                in_th = is_g & (wx >= x0) & (wx <= x1) & (wz >= z0) & (wz <= z1)
                if in_th.any():
                    gy = changed_world_fn(wx[in_th], wz[in_th])
                    need_th = gy > wy[in_th] + 0.25
                    if need_th.any():
                        ti = np.where(in_th)[0][need_th]
                        th[ti, 2] = np.round(gy[need_th] * UP) / UP
                        d["things"] = ("float", th.ravel())
                        changed_c = True
            if changed_c:
                _repack_chunk(d, corner, gt, nt)
                files.mark(cname)

    # Also lift sunken vertices in far_sx_sy.bin!
    sx0, sy0 = _sheet_of(files, x0, z0)
    sx1, sy1 = _sheet_of(files, x1, z1)
    for sx in range(sx0, sx1 + 1):
        for sy in range(sy0, sy1 + 1):
            fname = "far_%d_%d.bin" % (sx, sy)
            if not files.exists(fname):
                continue
            far = files.get(fname)
            orig = far["origin"][1].astype(float)
            fv = far["v"][1].reshape(-1, 3).astype(float)
            wx, wy, wz = fv[:, 0] + orig[0], fv[:, 1] + orig[1], fv[:, 2] + orig[2]
            in_b = (wx >= x0) & (wx <= x1) & (wz >= z0) & (wz <= z1)
            if in_b.any():
                idx_in = np.where(in_b)[0]
                gy = changed_world_fn(wx[idx_in], wz[idx_in])
                need = gy > wy[idx_in] + 0.25
                if need.any():
                    fv[idx_in[need], 1] = gy[need] - orig[1]
                    far["v"] = ("vector3", np.round(fv * UP) / UP)
                    files.mark(fname)
            # Also far trees
            if "trees" in far and len(far["trees"][1]):
                ftr = far["trees"][1].reshape(-1, 6).copy()
                ftx, fty, ftz = ftr[:, 0] + orig[0], ftr[:, 1] + orig[1], ftr[:, 2] + orig[2]
                in_ft = (ftx >= x0) & (ftx <= x1) & (ftz >= z0) & (ftz <= z1)
                if in_ft.any():
                    gy = changed_world_fn(ftx[in_ft], ftz[in_ft])
                    need_ft = gy > fty[in_ft] + 0.25
                    if need_ft.any():
                        ti = np.where(in_ft)[0][need_ft]
                        ftr[ti, 1] = np.round((gy[need_ft] - orig[1]) * 32) / 32
                        far["trees"] = ("float", ftr.ravel())
                        files.mark(fname)
    return lifted_v


# ================================================================================================
# 1. Deep DEM craters & flooded sinkholes (Saint-Cloud, Bellini, Pont de Sevres, Issy, Grenelle)
# ================================================================================================

def fix_deep_craters(files, log):
    # (name, x0, z0, x1, z1, threshold_m): fill pixels < threshold_m inside [x0,x1]x[z0,z1] harmonically from rim!
    ZONES = [
        ("Rue de Saint-Cloud crater",           -8996.0,  2608.0, -8928.0,  2652.0,  1.20),
        ("Rue Bellini east pit",                -7022.0, -3596.0, -6956.0, -3532.0,  1.50),
        ("Rue Bellini west pit",                -7145.0, -3632.0, -7050.0, -3512.0,  1.50),
        ("Pont de Sevres / Stalingrad craters", -8550.0,  2908.0, -8448.0,  2966.0, -3.00),
        ("Quai Bataille Stalingrad Issy pit",   -7192.0,  3595.0, -7144.0,  3625.0, -3.50),
        ("Quai de Grenelle quay pit",           -4660.0,   513.0, -4636.0,   535.0, -0.50),
    ]
    total_px = 0
    for name, x0, z0, x1, z1, thresh in ZONES:
        sx, sy = _sheet_of(files, 0.5 * (x0 + x1), 0.5 * (z0 + z1))
        g = files.ground_grid(sx, sy)
        if g is None:
            continue
        gx0 = files.corner_x + sx * files.sheet_x
        gz0 = files.corner_z + sy * files.sheet_z
        c0 = max(1, int(math.floor((x0 - gx0) * 2.0)) - 2)
        c1 = min(g.shape[1] - 1, int(math.ceil((x1 - gx0) * 2.0)) + 2)
        r0 = max(1, int(math.floor((z0 - gz0) * 2.0)) - 2)
        r1 = min(g.shape[0] - 1, int(math.ceil((z1 - gz0) * 2.0)) + 2)
        patch = g[r0:r1, c0:c1].astype(np.float64) * 0.01
        mask = patch < thresh
        # Keep patch boundary unmasked
        mask[0, :] = mask[-1, :] = mask[:, 0] = mask[:, -1] = False
        # Dilate by 1 px to clean steep bevel transitions, ONLY inside the interior
        if not mask.any():
            continue
        mask_fill = ndimage.binary_dilation(mask, iterations=1)
        mask_fill[0, :] = mask_fill[-1, :] = mask_fill[:, 0] = mask_fill[:, -1] = False
        filled = _fill_harmonic(patch, mask_fill)
        # Only raise (never lower existing rim ground!)
        updated = np.maximum(patch, filled)
        diff = updated - patch
        n_changed = int((diff > 0.05).sum())
        if n_changed == 0:
            continue
        g[r0:r1, c0:c1] = np.round(updated * 100.0).astype("<i2")
        files.mark_ground(sx, sy)
        files.patch_boxes.append((x0, z0, x1, z1))
        _update_sheet_street_h(files, sx, sy, r0, r1, c0, c1, g)
        lifted = _lift_terrain_in_box(files, x0 - 2.0, z0 - 2.0, x1 + 2.0, z1 + 2.0, files.ground_heights, name)
        total_px += n_changed
        log("  crater %-36s: filled %4d px (min %.2f -> %.2f m), lifted %d mesh verts" % (
            name, n_changed, patch[mask].min(), updated[mask].min(), lifted))
    return total_px


# ================================================================================================
# 2. Hilltop river-bed chasms (Montmartre, Avenue de Gravelle, Montreuil, etc.) + mesh cover quads
# ================================================================================================

def _chunk_has_ground_at(gt, px, pz, expected_y):
    """Return True if any ground triangle covers (px, pz) within +-3 m of expected_y."""
    if len(gt) == 0:
        return False
    bx0 = gt[:, :, 0].min(axis=1)
    bx1 = gt[:, :, 0].max(axis=1)
    bz0 = gt[:, :, 2].min(axis=1)
    bz1 = gt[:, :, 2].max(axis=1)
    by0 = gt[:, :, 1].min(axis=1)
    by1 = gt[:, :, 1].max(axis=1)
    m = (bx0 <= px + 0.05) & (bx1 >= px - 0.05) & (bz0 <= pz + 0.05) & (bz1 >= pz - 0.05) & (by1 >= expected_y - 3.0) & (by0 <= expected_y + 3.0)
    if not m.any():
        return False
    for tri in gt[m]:
        p0, p1, p2 = tri[0, [0, 2]], tri[1, [0, 2]], tri[2, [0, 2]]
        v0, v1, v2 = p1 - p0, p2 - p0, np.array([px, pz]) - p0
        den = v0[0] * v1[1] - v1[0] * v0[1]
        if abs(den) < 1e-7:
            continue
        u = (v2[0] * v1[1] - v1[0] * v2[1]) / den
        w = (v0[0] * v2[1] - v2[0] * v0[1]) / den
        if u >= -0.02 and w >= -0.02 and u + w <= 1.02:
            return True
    return False


def fix_hilltop_chasms(files, log):
    filled_chasms = 0
    covered_holes = 0
    patched_sites = []  # (cx_world, cz_world, x0, z0, x1, z1, h_fill)

    for sy in range(files.down):
        for sx in range(files.across):
            g = files.ground_grid(sx, sy)
            if g is None:
                continue
            low = g <= 10   # <= 0.10 m
            if not low.any():
                continue
            lbl, n = ndimage.label(low, np.ones((3, 3)))
            objs = ndimage.find_objects(lbl)
            gx0 = files.corner_x + sx * files.sheet_x
            gz0 = files.corner_z + sy * files.sheet_z
            sheet_changed = False
            for k, sl in enumerate(objs, 1):
                if sl is None:
                    continue
                r0, r1 = sl[0].start, sl[0].stop
                c0, c1 = sl[1].start, sl[1].stop
                if (r1 - r0) > 16 or (c1 - c0) > 16:
                    continue
                comp = lbl[r0:r1, c0:c1] == k
                if int(comp.sum()) > 25:
                    continue  # leave large canals/lakes untouched
                pr0, pr1 = max(0, r0 - 8), min(g.shape[0], r1 + 8)
                pc0, pc1 = max(0, c0 - 8), min(g.shape[1], c1 + 8)
                patch = g[pr0:pr1, pc0:pc1].astype(np.float64) * 0.01
                full_c = np.zeros_like(patch, bool)
                full_c[r0 - pr0:r1 - pr0, c0 - pc0:c1 - pc0] = comp
                ring = ndimage.binary_dilation(full_c, iterations=4) & (~ndimage.binary_dilation(full_c, iterations=1))
                if not ring.any():
                    continue
                med_ring = float(np.median(patch[ring]))
                min_in = float(patch[full_c].min())
                if med_ring > 6.0 and med_ring - min_in > 8.0:
                    # Also include any immediate steep bevel pixels < med_ring - 4.0
                    mask = full_c | (ndimage.binary_dilation(full_c, iterations=2) & (patch < med_ring - 4.0))
                    # Fill any pixels sitting directly on the sheet edge with med_ring first so harmonic solve closes them too
                    edge_bad = np.zeros_like(mask, bool)
                    if pr0 == 0:
                        edge_bad[0, :] = mask[0, :]
                    if pr1 == g.shape[0]:
                        edge_bad[-1, :] = mask[-1, :]
                    if pc0 == 0:
                        edge_bad[:, 0] = mask[:, 0]
                    if pc1 == g.shape[1]:
                        edge_bad[:, -1] = mask[:, -1]
                    if edge_bad.any():
                        patch[edge_bad] = med_ring
                        mask[edge_bad] = False
                    mask[0, :] = mask[-1, :] = mask[:, 0] = mask[:, -1] = False
                    filled = _fill_harmonic(patch, mask)
                    new_patch = np.round(np.maximum(patch, filled) * 100.0).astype("<i2")
                    if np.array_equal(new_patch, g[pr0:pr1, pc0:pc1]):
                        continue
                    g[pr0:pr1, pc0:pc1] = new_patch
                    _update_sheet_street_h(files, sx, sy, pr0, pr1, pc0, pc1, g)
                    sheet_changed = True
                    filled_chasms += 1
                    wx0, wx1 = gx0 + c0 * 0.5, gx0 + c1 * 0.5
                    wz0, wz1 = gz0 + r0 * 0.5, gz0 + r1 * 0.5
                    files.patch_boxes.append((wx0 - 1.0, wz0 - 1.0, wx1 + 1.0, wz1 + 1.0))
                    patched_sites.append((0.5 * (wx0 + wx1), 0.5 * (wz0 + wz1), wx0, wz0, wx1, wz1, med_ring))
            if sheet_changed:
                files.mark_ground(sx, sy)

    # Patch missing-triangle holes in chunk meshes at every filled hilltop chasm (incl. Rue Caulaincourt & Avenue de Gravelle!)
    by_chunk = {}
    for site in patched_sites:
        ck = (int(math.floor(site[0] / CHUNK)), int(math.floor(site[1] / CHUNK)))
        by_chunk.setdefault(ck, []).append(site)

    for (cx, cz), sites in sorted(by_chunk.items()):
        cname = "chunk_%d_%d.bin" % (cx, cz)
        if not files.exists(cname):
            continue
        d = files.get(cname)
        corner, gt, nt = _unpack_chunk(d, cx, cz)
        added = []
        for wx, wz, x0, z0, x1, z1, h_ring in sites:
            if _chunk_has_ground_at(gt, wx, wz, h_ring):
                continue
            # Sample nearest ground triangle color & material for visual seamlessness
            color = np.array([0.26, 0.26, 0.27, 0.0])
            uv = np.array([ASPHALT, SURFACE], float)
            if len(gt):
                gc = gt[:, :, :3].mean(axis=1)
                d2 = (gc[:, 0] - wx) ** 2 + (gc[:, 2] - wz) ** 2 + (gc[:, 1] - h_ring) ** 2 * 4.0
                j = int(np.argmin(d2))
                color = gt[j, 0, 6:10]
                uv = gt[j, 0, 10:12]
            pad = 0.45
            qx0 = max(cx * CHUNK + 0.02, x0 - pad)
            qx1 = min((cx + 1) * CHUNK - 0.02, x1 + pad)
            qz0 = max(cz * CHUNK + 0.02, z0 - pad)
            qz1 = min((cz + 1) * CHUNK - 0.02, z1 + pad)
            if qx1 - qx0 < 0.1 or qz1 - qz0 < 0.1:
                continue
            q0, q1, q2, q3 = (qx0, qz0), (qx1, qz0), (qx1, qz1), (qx0, qz1)
            qs = np.array([q0, q1, q2, q3], float)
            hs = files.ground_heights(qs[:, 0], qs[:, 1])
            hs = np.where(np.isfinite(hs), hs, h_ring)
            c0 = (qs[0, 0], hs[0], qs[0, 1])
            c1 = (qs[1, 0], hs[1], qs[1, 1])
            c2 = (qs[2, 0], hs[2], qs[2, 1])
            c3 = (qs[3, 0], hs[3], qs[3, 1])
            added.append(_quad_tris(c0, c1, c2, c3, (0.0, 1.0, 0.0), color, uv))
            covered_holes += 1
        if added:
            gt = np.concatenate([gt, *added], axis=0)
            _repack_chunk(d, corner, gt, nt)
            files.mark(cname)

    log("  hilltop chasms: filled %d ground chasms, patched %d missing-triangle mesh holes" % (filled_chasms, covered_holes))
    return filled_chasms


# ================================================================================================
# 3. Road & ring-road blockers (Liberation, Brechet, Serres d'Auteuil, Dauphine ceiling, 4 ring gaps)
# ================================================================================================

def fix_road_and_ring_blockers(files, log):
    # 3A. Place de la Liberation (-8961.1, 2976.1): remove the protruding concrete parapet bays sticking onto the flat intersection
    # (line from (-8954.2, 2963.2) to (-8961.15, 2976.35), keeping the flat deck triangles below y=10.35 untouched!)
    cname = "chunk_-45_14.bin"
    if files.exists(cname):
        d = files.get(cname)
        corner, gt, nt = _unpack_chunk(d, -45, 14)
        lib_wall = LineString([(-8954.2, 2963.1), (-8961.2, 2976.4)]).buffer(0.45)
        changed = False
        if len(nt):
            nc = nt[:, :, [0, 2]].mean(axis=1)
            nn = across.normals(nt)[0]
            dy = nt[:, :, 1].max(axis=1) - nt[:, :, 1].min(axis=1)
            is_parapet = (nt[:, :, 1].max(axis=1) > 10.38) | ((np.abs(nn[:, 1]) < 0.45) & (dy > 0.7))
            drop_n = is_parapet & shapely.contains_xy(lib_wall, nc[:, 0], nc[:, 1]) & (nt[:, :, 1].min(axis=1) > 7.5) & (nt[:, :, 1].max(axis=1) < 13.0)
            if drop_n.any():
                nt = nt[~drop_n]
                _repack_chunk(d, corner, gt, nt)
                changed = True
                log("  Place de la Liberation: removed %d visual barrier tris" % int(drop_n.sum()))
        hit = d["hit"][1].reshape(-1, 3, 3).astype(float) + corner if len(d["hit"][1]) else np.zeros((0, 3, 3))
        if len(hit):
            hc = hit[:, :, [0, 2]].mean(axis=1)
            nh = across.normals(hit)[0]
            dyh = hit[:, :, 1].max(axis=1) - hit[:, :, 1].min(axis=1)
            is_par_h = (hit[:, :, 1].max(axis=1) > 10.38) | ((np.abs(nh[:, 1]) < 0.45) & (dyh > 0.7))
            drop_h = is_par_h & shapely.contains_xy(lib_wall, hc[:, 0], hc[:, 1]) & (hit[:, :, 1].min(axis=1) > 7.5) & (hit[:, :, 1].max(axis=1) < 13.0)
            if drop_h.any():
                d["hit"] = ("vector3", np.round((hit[~drop_h] - corner) * UP) / UP)
                changed = True
                log("  Place de la Liberation: removed %d hit barrier tris" % int(drop_h.sum()))
        if changed:
            files.mark(cname)
        # Also remove the protruding parapet from far_sx_sy.bin so it never appears from >200 m away!
        fsx, fsy = _sheet_of(files, -8958.0, 2972.0)
        fname = "far_%d_%d.bin" % (fsx, fsy)
        if files.exists(fname):
            far = files.get(fname)
            forig = far["origin"][1].astype(float)
            fv = far["v"][1].reshape(-1, 3).astype(float) + forig
            fi = far["i"][1].reshape(-1, 3)
            ft = fv[fi]
            fc = ft[:, :, [0, 2]].mean(axis=1)
            fdrop = shapely.contains_xy(lib_wall, fc[:, 0], fc[:, 1]) & (ft[:, :, 1].max(axis=1) > 10.35) & (ft[:, :, 1].min(axis=1) > 7.5) & (ft[:, :, 1].max(axis=1) < 13.0)
            if fdrop.any():
                kept_i = fi[~fdrop]
                used, inv = np.unique(kept_i, return_inverse=True)
                for key, width in (("v", 3), ("n", 3), ("c", 4), ("u", 2)):
                    far[key] = (far[key][0], far[key][1].reshape(-1, width)[used])
                far["of"] = ("float", far["of"][1][used])
                far["i"] = ("int", inv.reshape(-1))
                files.mark(fname)
                log("  Place de la Liberation %s: removed %d far barrier tris" % (fname, int(fdrop.sum())))

    # 3B. Rue Andre Brechet (-1450, -4952): remove 3 in-lane trees + flatten 4 remaining concrete planter blocks
    cname = "chunk_-8_-25.bin"
    if files.exists(cname):
        d = files.get(cname)
        corner = np.array([-8 * CHUNK, 0.0, -25 * CHUNK], float)
        BRECHET_BAD_TREES = [(-1451.84, -4952.75), (-1447.94, -4952.53), (-1439.94, -4952.69)]
        tr = d["trees"][1].reshape(-1, 6)
        if len(tr):
            tx, tz = tr[:, 0] + corner[0], tr[:, 2] + corner[2]
            keep = np.ones(len(tr), bool)
            for bx, bz in BRECHET_BAD_TREES:
                keep &= (tx - bx) ** 2 + (tz - bz) ** 2 > 1.0
            if not keep.all():
                d["trees"] = ("float", tr[keep].ravel())
                files.mark(cname)
                log("  Rue Andre Brechet: removed %d in-lane trees from chunk" % int((~keep).sum()))
        # Also remove from far_sx_sy.bin!
        fsx, fsy = _sheet_of(files, -1447.0, -4952.6)
        fname = "far_%d_%d.bin" % (fsx, fsy)
        if files.exists(fname):
            far = files.get(fname)
            if "trees" in far and len(far["trees"][1]):
                forig = far["origin"][1].astype(float)
                ftr = far["trees"][1].reshape(-1, 6)
                ftx, ftz = ftr[:, 0] + forig[0], ftr[:, 2] + forig[2]
                fkeep = np.ones(len(ftr), bool)
                for bx, bz in BRECHET_BAD_TREES:
                    fkeep &= (ftx - bx) ** 2 + (ftz - bz) ** 2 > 1.0
                if not fkeep.all():
                    far["trees"] = ("float", ftr[fkeep].ravel())
                    files.mark(fname)
        # Flatten the 4 remaining planter boxes via across.lay-style replacement
        BRECHET_PLANTERS = [
            (-1556.6, -4950.6, -1555.4, -4949.4),
            (-1458.8, -4958.6, -1454.6, -4954.1),
            (-1445.1, -4959.2, -1440.3, -4954.4),
            (-1433.6, -4959.4, -1424.5, -4954.7),
        ]
        corner, gt, nt = _unpack_chunk(d, -8, -25)
        n_g, sz_g = across.normals(gt)
        up_g = (np.abs(n_g[:, 1]) < 0.4) & (gt[:, :, 1].max(axis=1) - gt[:, :, 1].min(axis=1) > 0.25) & (sz_g > 1e-6)
        gc = gt[:, :, [0, 2]].mean(axis=1)
        need_planters = []
        for x0, z0, x1, z1 in BRECHET_PLANTERS:
            # Check strict interior (0.35m inset) so a perimeter curb step never re-triggers idempotency!
            if (up_g & (gc[:, 0] >= x0 + 0.35) & (gc[:, 0] <= x1 - 0.35) & (gc[:, 1] >= z0 + 0.35) & (gc[:, 1] <= z1 - 0.35)).any():
                need_planters.append((x0, z0, x1, z1))
        if need_planters:
            road_y = float(np.median([files.ground_height(-1450.0, -4952.5), files.ground_height(-1430.0, -4952.5)]))
            sx, sy = _sheet_of(files, -1450.0, -4955.0)
            g = files.ground_grid(sx, sy)
            gx0 = files.corner_x + sx * files.sheet_x
            gz0 = files.corner_z + sy * files.sheet_z
            for x0, z0, x1, z1 in need_planters:
                poly = ((x0, z0), (x1, z0), (x1, z1), (x0, z1))
                gt, height_fn = across.lay(gt, across.ROAD, poly, road_y, given=False, crest=road_y)
                # Update ground_sx_sy.bin inside planter polygon
                shape = Polygon(poly)
                ix0, iz0 = int((x0 - gx0) * 2) - 1, int((z0 - gz0) * 2) - 1
                ix1, iz1 = int((x1 - gx0) * 2) + 2, int((z1 - gz0) * 2) + 2
                aa, bb = np.meshgrid(np.arange(ix0, ix1), np.arange(iz0, iz1))
                qx, qz = gx0 + (aa + 0.5) * 0.5, gz0 + (bb + 0.5) * 0.5
                on = shapely.intersects_xy(shape, qx, qz)
                if on.any():
                    g[bb[on], aa[on]] = np.round(height_fn(np.column_stack([qx[on], qz[on]])) * 100.0).astype("<i2")
                    files.mark_ground(sx, sy)
                    _update_sheet_street_h(files, sx, sy, iz0, iz1, ix0, ix1, g)
            _repack_chunk(d, corner, gt, nt)
            files.mark(cname)
            log("  Rue Andre Brechet: flattened %d remaining concrete planter blocks" % len(need_planters))

    # 3C. Serres d'Auteuil (-6744, 783): clip easternmost encroaching bay (x > -6747.0, z in [760, 804])
    serres_clip_x = -6747.0
    # Find Serres landmarks by origin near (-6822, 821)
    for lid in range(files.landmarks):
        lname = "landmark_%d.bin" % lid
        if not files.exists(lname):
            continue
        ld = files.get(lname)
        lo = ld["origin"][1].reshape(3).astype(float)
        if abs(lo[0] + 6822.0) < 20.0 and abs(lo[2] - 821.0) < 20.0:
            lv = ld["v"][1].reshape(-1, 3).astype(float) + lo
            li = ld["i"][1].reshape(-1, 3)
            tris = lv[li]
            drop = (tris[:, :, 0].max(axis=1) > serres_clip_x) & (tris[:, :, 2].mean(axis=1) >= 758.0) & (tris[:, :, 2].mean(axis=1) <= 804.0)
            if drop.any():
                kept_i = li[~drop]
                used, inv = np.unique(kept_i, return_inverse=True)
                for key, width in (("v", 3), ("n", 3), ("c", 4), ("u", 2)):
                    ld[key] = (ld[key][0], ld[key][1].reshape(-1, width)[used])
                ld["i"] = ("int", inv.reshape(-1))
                files.mark(lname)
                log("  Serres d'Auteuil %s: trimmed %d encroaching tris (x > %.1f)" % (lname, int(drop.sum()), serres_clip_x))
    # Also trim matching hit tris in chunk_-34_3.bin & chunk_-34_4.bin
    for cz in (3, 4):
        cname = "chunk_-34_%d.bin" % cz
        if not files.exists(cname):
            continue
        d = files.get(cname)
        corner = np.array([-34 * CHUNK, 0.0, cz * CHUNK], float)
        hit = d["hit"][1].reshape(-1, 3, 3).astype(float) + corner if len(d["hit"][1]) else np.zeros((0, 3, 3))
        if len(hit):
            # Only drop the Serres greenhouse hit tris (y > 9.0, x in [-6747.0, -6741.0], z in [760, 804])
            drop_h = (hit[:, :, 0].max(axis=1) > serres_clip_x) & (hit[:, :, 0].min(axis=1) < -6741.0) & (hit[:, :, 2].mean(axis=1) >= 760.0) & (hit[:, :, 2].mean(axis=1) <= 804.0) & (hit[:, :, 1].max(axis=1) > 9.5)
            if drop_h.any():
                d["hit"] = ("vector3", np.round((hit[~drop_h] - corner) * UP) / UP)
                files.mark(cname)
                log("  Serres d'Auteuil %s: trimmed %d encroaching hit tris" % (cname, int(drop_h.sum())))

    # 3D. Porte Dauphine ring tunnel low ceiling (-4823, -2677 and -4823, -2701) in chunk_-25_-14.bin
    cname = "chunk_-25_-14.bin"
    if files.exists(cname):
        d = files.get(cname)
        corner, gt, nt = _unpack_chunk(d, -25, -14)
        changed = False

        # ONLY modify downward-facing ceiling tris (cross.y / norm > 0.5 in Godot CW winding — NEVER upward road decks!)
        # plus the single vertical lip poking up into Level 0 at (-4823.3, z=-2704.8..-2699.1).
        def lift_tris(arr, is_row12):
            pts = arr[:, :, :3] if is_row12 else arr
            cr = np.cross(pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0])
            sz = np.linalg.norm(cr, axis=1)
            cy = cr[:, 1] / np.maximum(sz, 1e-9)
            cnt = 0
            # Downward-facing Level -1 ceiling tris overhanging the lanes
            ceil_tri = (cy > 0.5) & (pts[:, :, 0].mean(axis=1) >= -4827.5) & (pts[:, :, 0].mean(axis=1) <= -4815.5) & (pts[:, :, 2].mean(axis=1) >= -2708.5) & (pts[:, :, 2].mean(axis=1) <= -2667.5)
            if ceil_tri.any():
                sub = pts[ceil_tri]
                # Low southern ceiling (y=2.24..4.09 over Level -1 at y=-0.17..+0.03) -> >= 4.10m
                m1 = (sub[:, :, 1] >= 1.80) & (sub[:, :, 1] < 4.10)
                if m1.any():
                    sub[:, :, 1] = np.where(m1, 4.10, sub[:, :, 1])
                    cnt += int(m1.sum())
                # Northern portal lip (z <= -2695, y=4.50..6.34 over Level 0 at y=2.58) -> >= 6.35m
                m2 = (sub[:, :, 2] <= -2695.0) & (sub[:, :, 1] >= 4.50) & (sub[:, :, 1] < 6.35)
                if m2.any():
                    sub[:, :, 1] = np.where(m2, 6.35, sub[:, :, 1])
                    cnt += int(m2.sum())
                pts[ceil_tri] = sub
            # Stray inner-tunnel west wall lip poking UP through Level 0 asphalt at x=-4823.3, z=-2705..-2698.5
            lip_tri = (np.abs(cy) < 0.35) & (pts[:, :, 0].min(axis=1) >= -4823.7) & (pts[:, :, 0].max(axis=1) <= -4823.0) & (pts[:, :, 2].min(axis=1) >= -2705.2) & (pts[:, :, 2].max(axis=1) <= -2698.5) & (pts[:, :, 1].max(axis=1) > 2.42)
            if lip_tri.any():
                sub = pts[lip_tri]
                m3 = sub[:, :, 1] > 2.40
                if m3.any():
                    sub[:, :, 1] = np.where(m3, 2.40, sub[:, :, 1])
                    cnt += int(m3.sum())
                pts[lip_tri] = sub
            return cnt

        if len(nt):
            c_n = lift_tris(nt, True)
            if c_n:
                _repack_chunk(d, corner, gt, nt)
                changed = True
                log("  Porte Dauphine ceiling: lifted %d visual verts" % c_n)
        hit = d["hit"][1].reshape(-1, 3, 3).astype(float) + corner if len(d["hit"][1]) else np.zeros((0, 3, 3))
        if len(hit):
            c_h = lift_tris(hit, False)
            if c_h:
                d["hit"] = ("vector3", np.round((hit - corner) * UP) / UP)
                changed = True
                log("  Porte Dauphine ceiling: lifted %d hit verts" % c_h)
        if changed:
            files.mark(cname)

    # 3E. Close the 4 true open-parapet gaps on Boulevard Peripherique (no slip roads or turns near them!)
    # Each entry: (name, ring_x, ring_y, ring_z, gap_x, gap_z, tan_x, tan_z, half_len)
    RING_GAPS = [
        ("Porte Auteuil/Passy", -6715.6, 17.4,  -17.2, -6715.0,  -13.0,  0.69, -0.72, 7.0),
        ("Porte Montreuil",      5008.3, 27.4,   -1.2,  5012.0,    0.0, -0.02, -1.00, 7.0),
        ("Porte Doree",          4712.5, 12.5, 2252.9,  4709.0, 2250.0, -0.83,  0.56, 8.0),
        ("Porte d'Orleans",     -1495.7, 38.0, 3807.5, -1497.0, 3804.0, -0.94, -0.33, 9.0),
    ]
    parapet_col = np.array([0.55, 0.54, 0.51, 0.0])
    parapet_uv = np.array([CONCRETE, SURFACE], float)
    for name, rx, ry, rz, gx, gz, tx, tz, hlen in RING_GAPS:
        # Place parapet right at the gap edge (gx, gz) along tangent, well clear of the outer ring lane!
        vx, vz = gx - rx, gz - rz
        vn = math.hypot(vx, vz)
        nx, nz = vx / max(vn, 1e-6), vz / max(vn, 1e-6)
        tn = math.hypot(tx, tz)
        tx, tz = tx / tn, tz / tn
        cx_p, cz_p = gx, gz
        p0 = np.array([cx_p - tx * hlen, cz_p - tz * hlen])
        p1 = np.array([cx_p + tx * hlen, cz_p + tz * hlen])
        ck = (int(math.floor(cx_p / CHUNK)), int(math.floor(cz_p / CHUNK)))
        cname = "chunk_%d_%d.bin" % ck
        if not files.exists(cname):
            continue
        d = files.get(cname)
        corner, gt, nt = _unpack_chunk(d, ck[0], ck[1])
        hit = d["hit"][1].reshape(-1, 3, 3).astype(float) + corner if len(d["hit"][1]) else np.zeros((0, 3, 3))
        # Build a clean 0.35m thick concrete jersey parapet from ry-0.3 to ry+1.15
        y_lo, y_hi = ry - 0.3, ry + 1.15
        # Exact idempotency check using the true tangent perpendicular (-tz, tx) and our exact parapet height [y_lo, y_hi]
        if len(hit):
            hc = hit.mean(axis=1)
            along_d = np.abs((hc[:, 0] - cx_p) * tx + (hc[:, 2] - cz_p) * tz)
            perp_d = np.abs((hc[:, 0] - cx_p) * (-tz) + (hc[:, 2] - cz_p) * tx)
            already = (
                (np.abs(hit[:, :, 1].min(axis=1) - y_lo) < 0.03)
                & (np.abs(hit[:, :, 1].max(axis=1) - y_hi) < 0.03)
                & (along_d < hlen * 0.5)
                & (perp_d < 0.05)
            )
            if already.any():
                continue
        off = np.array([nx, nz]) * 0.18
        a0, a1 = p0 - off, p1 - off   # road-facing side
        b0, b1 = p0 + off, p1 + off   # outer side
        vis = np.concatenate([
            _quad_tris((a0[0], y_lo, a0[1]), (a1[0], y_lo, a1[1]), (a1[0], y_hi, a1[1]), (a0[0], y_hi, a0[1]), (-nx, 0, -nz), parapet_col, parapet_uv),
            _quad_tris((b1[0], y_lo, b1[1]), (b0[0], y_lo, b0[1]), (b0[0], y_hi, b0[1]), (b1[0], y_hi, b1[1]), (nx, 0, nz), parapet_col, parapet_uv),
            _quad_tris((a0[0], y_hi, a0[1]), (a1[0], y_hi, a1[1]), (b1[0], y_hi, b1[1]), (b0[0], y_hi, b0[1]), (0, 1, 0), parapet_col, parapet_uv),
        ], axis=0)
        # Double-sided center collision wall
        q_hit = np.array([
            [(p0[0], y_lo, p0[1]), (p1[0], y_lo, p1[1]), (p1[0], y_hi, p1[1])],
            [(p0[0], y_lo, p0[1]), (p1[0], y_hi, p1[1]), (p0[0], y_hi, p0[1])],
        ], float)
        q_hit = np.concatenate([q_hit, q_hit[:, ::-1]], axis=0)
        nt = np.concatenate([nt, vis], axis=0) if len(nt) else vis
        _repack_chunk(d, corner, gt, nt)
        d["hit"] = ("vector3", np.round((np.concatenate([hit, q_hit], axis=0) - corner) * UP) / UP)
        files.mark(cname)
        log("  ring parapet gap %-20s: closed %.0f m gap at (%.1f, %.1f, %.1f)" % (name, 2 * hlen, cx_p, ry, cz_p))


# ================================================================================================
# 4. Voie Georges Pompidou torn quay wall & fallen bouquiniste bookstalls (chunk_0_-2)
# ================================================================================================

def fix_pompidou_seam(files, log):
    cname = "chunk_0_-2.bin"
    if not files.exists(cname):
        return
    d = files.get(cname)
    corner, gt, nt = _unpack_chunk(d, 0, -2)

    # Idempotency check: check BOTH upper sidewalk (192, -252 -> ~8.35m) AND lower apron (193, -248.5 -> ~2.15m)
    need_upper = files.ground_height(192.0, -252.0) <= 7.8
    need_lower = files.ground_height(193.0, -248.5) > 2.6
    if not need_upper and not need_lower:
        return

    dx, dz = 200.0 - 180.0, -246.7 - (-255.3)
    L = math.hypot(dx, dz)
    # Outward (south-west toward Seine) normal
    nx, nz = -dz / L, dx / L   # (-8.6, 20.0)/L -> (-0.395, +0.919) pointing south-west toward Seine!
    p0_w = np.array([180.0, -255.3])
    p1_w = np.array([200.0, -246.7])
    in_off = np.array([-nx, -nz]) * 0.42  # parapet thickness inward (north-east)

    # Smooth upper sidewalk height from 8.28 (x=180) to 8.38 (x=200)
    def y_top(x):
        return 8.28 + 0.10 * ((x - 180.0) / 20.0)

    sx, sy = _sheet_of(files, 190.0, -252.0)
    g = files.ground_grid(sx, sy)
    gx0 = files.corner_x + sx * files.sheet_x
    gz0 = files.corner_z + sy * files.sheet_z
    seated = 0

    if need_upper:
        # Upper quay sidewalk quad: north edge z=-259.8 (already at y~8.3m), quay wall edge (180.0,-255.3)->(200.0,-246.7)
        poly_pts = [(180.0, -259.8), (200.0, -259.8), (200.0, -246.7), (180.0, -255.3)]
        shape = Polygon(poly_pts)
        boxes_g = across.boxes(gt)
        near = shapely.intersects(shape, boxes_g)
        gt = np.concatenate([gt[~near], across.cut(gt[near], poly_pts)], axis=0)

        # Clean sidewalk surface triangles (PAVING, matching existing sidewalk color)
        sw_col = np.array([0.46, 0.45, 0.43, 0.0])
        sw_uv = np.array([PAVING, SURFACE], float)
        c0 = (180.0, y_top(180.0), -259.8)
        c1 = (200.0, y_top(200.0), -259.8)
        c2 = (200.0, y_top(200.0), -246.7)
        c3 = (180.0, y_top(180.0), -255.3)
        top_tris = _quad_tris(c0, c1, c2, c3, (0, 1, 0), sw_col, sw_uv)

        # Clean vertical stone retaining wall along (180.0, -255.3) -> (200.0, -246.7) from y=1.90 up to parapet top (y_top + 1.02)
        wall_col = np.array([0.45, 0.44, 0.41, 0.0])
        wall_uv = np.array([LIMESTONE, SURFACE], float)
        y_bot = 1.90
        y_p0, y_p1 = y_top(180.0) + 1.02, y_top(200.0) + 1.02
        wall_tris = np.concatenate([
            _quad_tris((p0_w[0], y_bot, p0_w[1]), (p1_w[0], y_bot, p1_w[1]), (p1_w[0], y_p1, p1_w[1]), (p0_w[0], y_p0, p0_w[1]), (nx, 0, nz), wall_col, wall_uv),
            _quad_tris((p1_w[0] + in_off[0], y_top(200.0), p1_w[1] + in_off[1]), (p0_w[0] + in_off[0], y_top(180.0), p0_w[1] + in_off[1]),
                       (p0_w[0] + in_off[0], y_p0, p0_w[1] + in_off[1]), (p1_w[0] + in_off[0], y_p1, p1_w[1] + in_off[1]), (-nx, 0, -nz), wall_col, wall_uv),
            _quad_tris((p0_w[0], y_p0, p0_w[1]), (p1_w[0], y_p1, p1_w[1]),
                       (p1_w[0] + in_off[0], y_p1, p1_w[1] + in_off[1]), (p0_w[0] + in_off[0], y_p0, p0_w[1] + in_off[1]), (0, 1, 0), wall_col, wall_uv),
            _quad_tris((180.0, y_bot, -255.3), (180.0, y_top(180.0), -259.8), (180.0, y_top(180.0), -255.3), (180.0, y_bot, -255.3), (-1, 0, 0), wall_col, wall_uv)[:1],
        ], axis=0)
        hit = d["hit"][1].reshape(-1, 3, 3).astype(float) + corner if len(d["hit"][1]) else np.zeros((0, 3, 3))
        par_hit = np.array([
            [(p0_w[0], y_bot, p0_w[1]), (p1_w[0], y_bot, p1_w[1]), (p1_w[0], y_p1, p1_w[1])],
            [(p0_w[0], y_bot, p0_w[1]), (p1_w[0], y_p1, p1_w[1]), (p0_w[0], y_p0, p0_w[1])],
        ], float)
        par_hit = np.concatenate([par_hit, par_hit[:, ::-1]], axis=0)
        d["hit"] = ("vector3", np.round((np.concatenate([hit, par_hit], axis=0) - corner) * UP) / UP)
        gt = np.concatenate([gt, top_tris, wall_tris], axis=0)

        # Re-seat the fallen bouquiniste bookstalls in chunk_0_-2 neatly on top of the parapet!
        th = d["things"][1].reshape(-1, 8).copy()
        yaw_parapet = 1.117
        for i, row in enumerate(th):
            k = int(row[0])
            if k in (7, 8):
                wx, wz = row[1] + corner[0], row[3] + corner[2]
                if 180.5 <= wx <= 199.9 and -256.0 <= wz <= -245.0:
                    t = np.clip((wx - 180.0) / 20.0, 0.04, 0.96)
                    px = 180.0 + t * 20.0 + in_off[0] * 0.5
                    pz = -255.3 + t * (-246.7 - (-255.3)) + in_off[1] * 0.5
                    py = y_top(px) + 1.05
                    th[i, 1] = round((px - corner[0]) * UP) / UP
                    th[i, 2] = round(py * UP) / UP
                    th[i, 3] = round((pz - corner[2]) * UP) / UP
                    th[i, 4] = yaw_parapet
                    seated += 1
        d["things"] = ("float", th.ravel())

        c0_g, c1_g = int((180.0 - gx0) * 2) - 1, int((200.0 - gx0) * 2) + 2
        r0_g, r1_g = int((-260.0 - gz0) * 2) - 1, int((-246.0 - gz0) * 2) + 2
        aa, bb = np.meshgrid(np.arange(c0_g, c1_g), np.arange(r0_g, r1_g))
        qx, qz = gx0 + (aa + 0.5) * 0.5, gz0 + (bb + 0.5) * 0.5
        on = shapely.intersects_xy(shape, qx, qz)
        if on.any():
            g[bb[on], aa[on]] = np.round(y_top(qx[on]) * 100.0).astype("<i2")
            files.mark_ground(sx, sy)
            _update_sheet_street_h(files, sx, sy, r0_g, r1_g, c0_g, c1_g, g)

    if need_lower:
        # Flatten the leftover melted chute ramp SW of the quay wall down to the lower Voie Georges Pompidou quay road (y=2.25m)!
        out_eps = np.array([nx, nz]) * 0.06
        out_far = np.array([nx, nz]) * 5.20
        a0 = p0_w + out_eps
        a1 = p1_w + out_eps
        a2 = p1_w + out_far
        a3 = p0_w + out_far
        apron_pts = [(float(a0[0]), float(a0[1])), (float(a1[0]), float(a1[1])), (float(a2[0]), float(a2[1])), (float(a3[0]), float(a3[1]))]
        apron_shape = Polygon(apron_pts)
        # Drop any leftover vertical shards sitting right in front of the wall + cut sloped ground inside apron
        gc_all = gt[:, :, [0, 2]].mean(axis=1)
        zw_all = -255.3 + (gc_all[:, 0] - 180.0) / 20.0 * 8.6
        shards = (gc_all[:, 0] >= 180.0) & (gc_all[:, 0] <= 200.0) & (gc_all[:, 1] > zw_all + 0.05) & (gc_all[:, 1] < zw_all + 6.0) & (gt[:, :, 1].max(axis=1) > 2.45)
        if shards.any():
            gt = gt[~shards]
        boxes_g = across.boxes(gt)
        near_a = shapely.intersects(apron_shape, boxes_g)
        gt = np.concatenate([gt[~near_a], across.cut(gt[near_a], apron_pts)], axis=0)
        # Clean flat paving/asphalt apron meeting the lower quay road at y=2.25m
        y_lo_q = 2.25
        apron_col = np.array([0.46, 0.45, 0.43, 0.0])
        apron_uv = np.array([PAVING, SURFACE], float)
        apron_tris = _quad_tris((a0[0], y_lo_q, a0[1]), (a1[0], y_lo_q, a1[1]), (a2[0], y_lo_q, a2[1]), (a3[0], y_lo_q, a3[1]), (0, 1, 0), apron_col, apron_uv)
        gt = np.concatenate([gt, apron_tris], axis=0)

        c0_g, c1_g = int((178.0 - gx0) * 2) - 1, int((202.0 - gx0) * 2) + 2
        r0_g, r1_g = int((-256.0 - gz0) * 2) - 1, int((-241.0 - gz0) * 2) + 2
        aa, bb = np.meshgrid(np.arange(c0_g, c1_g), np.arange(r0_g, r1_g))
        qx, qz = gx0 + (aa + 0.5) * 0.5, gz0 + (bb + 0.5) * 0.5
        on = shapely.intersects_xy(apron_shape, qx, qz)
        if on.any():
            g[bb[on], aa[on]] = round(y_lo_q * 100.0)
            files.mark_ground(sx, sy)
            _update_sheet_street_h(files, sx, sy, r0_g, r1_g, c0_g, c1_g, g)

    _repack_chunk(d, corner, gt, nt)
    files.mark(cname)
    log("  Voie Georges Pompidou seam: rebuilt quay wall/lower apron & re-seated %d bouquiniste stalls" % seated)


# ================================================================================================
# 5. PCF HQ overlapping annex + floating canal buildings + Seine barge artifacts
# ================================================================================================

def _remove_homes_from_chunk(d, corner, bad_hids):
    """Remove homes `bad_hids` (set of int) walls, roofs/chimneys, pots, and attached cafes from chunk dict `d`."""
    walls = d["walls"][1].reshape(-1, 8)
    homes = d["homes"][1].reshape(-1, 12)
    bad_w = np.isin(walls[:, 7].astype(int), list(bad_hids))
    if not bad_w.any():
        return 0, None
    # Build 2D convex hulls of each removed home to prune roofs & pots
    polys = []
    for hid in bad_hids:
        ww = walls[walls[:, 7].astype(int) == hid]
        if len(ww) >= 2:
            pts = np.vstack([ww[:, [0, 2]], ww[:, [3, 5]]]) + corner[[0, 2]]
            polys.append(Polygon(pts).convex_hull.buffer(0.35))
    removed_poly = unary_union(polys) if polys else None

    keep_w = ~bad_w
    old_to_new = np.full(len(walls), -1, int)
    old_to_new[keep_w] = np.arange(keep_w.sum())
    d["walls"] = ("float", walls[keep_w].ravel())
    cafes = d["cafes"][1].reshape(-1, 6) if len(d["cafes"][1]) else np.zeros((0, 6))
    if len(cafes):
        mapped = old_to_new[cafes[:, 0].astype(int)]
        cafes = cafes[mapped >= 0].copy()
        cafes[:, 0] = mapped[mapped >= 0]
        d["cafes"] = ("float", cafes.ravel())
    if removed_poly is not None:
        _, gt, nt = _unpack_chunk(d, int(round(corner[0] / CHUNK)), int(round(corner[2] / CHUNK)))
        if len(nt):
            nc = nt[:, :, [0, 2]].mean(axis=1)
            # Only drop roof/chimney triangles above ground inside removed_poly (avoid cutting nearby landmark? Landmarks aren't in nt!)
            drop_nt = shapely.contains_xy(removed_poly, nc[:, 0], nc[:, 1])
            if drop_nt.any():
                _repack_chunk(d, corner, gt, nt[~drop_nt])
        pots = d["pots"][1].reshape(-1, 3) if len(d["pots"][1]) else np.zeros((0, 3))
        if len(pots):
            pw = pots[:, [0, 2]] + corner[[0, 2]]
            keep_p = ~shapely.contains_xy(removed_poly, pw[:, 0], pw[:, 1])
            if not keep_p.all():
                d["pots"] = ("vector3", pots[keep_p])
    return int(bad_w.sum()), removed_poly


def fix_pcf_hq_and_water_buildings(files, log):
    # 5A. PCF HQ (chunk_9_-13.bin + far_sx_sy + map.bin guests): remove home #37 (the 1-story plaza slab stabbing through Niemeyer's dome!)
    cname = "chunk_9_-13.bin"
    if files.exists(cname):
        d = files.get(cname)
        corner = np.array([9 * CHUNK, 0.0, -13 * CHUNK], float)
        walls = d["walls"][1].reshape(-1, 8)
        homes = d["homes"][1].reshape(-1, 12)
        # Identify PCF annex idempotently by bounding box + height (x in [1910, 1955], z in [-2583, -2526], eave < 38.0)
        bad_hids = set()
        for hid in range(len(homes)):
            ww = walls[walls[:, 7].astype(int) == hid]
            if len(ww) < 8:
                continue
            wx = np.r_[ww[:, 0], ww[:, 3]] + corner[0]
            wz = np.r_[ww[:, 2], ww[:, 5]] + corner[2]
            if wx.min() > 1909.0 and wx.max() < 1956.0 and wz.min() > -2584.0 and wz.max() < -2525.0 and homes[hid, 1] < 38.5:
                bad_hids.add(hid)
        if bad_hids:
            nw, rpoly = _remove_homes_from_chunk(d, corner, bad_hids)
            # Also drop terrace planters/menu/shrubs attached to the removed slab at (1934..1940, -2581..-2574)
            th = d["things"][1].reshape(-1, 8)
            if len(th):
                tx, tz = th[:, 1] + corner[0], th[:, 3] + corner[2]
                drop_t = shapely.contains_xy(box(1933.5, -2581.5, 1940.0, -2574.0), tx, tz) & np.isin(th[:, 0].astype(int), [10, 12, 13, 19])
                if drop_t.any():
                    d["things"] = ("float", th[~drop_t].ravel())
            files.mark(cname)
            # Drop guests inside that terrace from map.bin
            mp = files.get("map.bin")
            guests = mp["guests"][1].reshape(-1, 5)
            g_drop = (guests[:, 0] >= 1933.5) & (guests[:, 0] <= 1940.0) & (guests[:, 2] >= -2581.5) & (guests[:, 2] <= -2574.0)
            if g_drop.any():
                mp["guests"] = ("float", guests[~g_drop].ravel())
                files.mark("map.bin")
            # Remove from far_sx_sy.bin too!
            fsx, fsy = _sheet_of(files, 1930.0, -2560.0)
            fname = "far_%d_%d.bin" % (fsx, fsy)
            if files.exists(fname) and rpoly is not None:
                far = files.get(fname)
                forig = far["origin"][1].astype(float)
                fw = far["walls"][1].reshape(-1, 8)
                fmx = 0.5 * (fw[:, 0] + fw[:, 3]) + forig[0]
                fmz = 0.5 * (fw[:, 2] + fw[:, 5]) + forig[2]
                fh = far["homes"][1].reshape(-1, 12)
                feave = fh[fw[:, 7].astype(int), 1]
                fkeep = ~(shapely.contains_xy(rpoly, fmx, fmz) & (feave < 38.5))
                if not fkeep.all():
                    far["walls"] = ("float", fw[fkeep].ravel())
                    far["wall_of"] = ("int", far["wall_of"][1][fkeep])
                fv = far["v"][1].reshape(-1, 3).astype(float) + forig
                fi = far["i"][1].reshape(-1, 3)
                ft = fv[fi]
                fc = ft[:, :, [0, 2]].mean(axis=1)
                fdrop = shapely.contains_xy(rpoly, fc[:, 0], fc[:, 1]) & (ft[:, :, 1].max(axis=1) > 34.5) & (ft[:, :, 1].max(axis=1) < 39.5)
                if fdrop.any():
                    kept_i = fi[~fdrop]
                    used, inv = np.unique(kept_i, return_inverse=True)
                    for key, width in (("v", 3), ("n", 3), ("c", 4), ("u", 2)):
                        far[key] = (far[key][0], far[key][1].reshape(-1, width)[used])
                    far["of"] = ("float", far["of"][1][used])
                    far["i"] = ("int", inv.reshape(-1))
                files.mark(fname)
            log("  PCF HQ (Mathurin Moreau): removed overlapping annex (%d walls)" % nw)

    # 5B. Build STRtree of lanes, turns, walks, and metro stations so foundation-extension NEVER blocks a road/footpath/metro!
    rd = files.get("roads.bin")
    lp = rd["lane_points"][1].reshape(-1, 3)
    la = rd["lane_at"][1]
    tp = rd["turn_points"][1].reshape(-1, 3)
    ta = rd["turn_at"][1]
    wk = rd["walk"][1].reshape(-1, 2)
    lk = rd["links"][1].reshape(-1, 3)
    no_extend_lines = []
    for pts, at in ((lp, la), (tp, ta)):
        for l in range(len(at) - 1):
            p = pts[at[l]:at[l + 1]]
            if len(p) >= 2:
                no_extend_lines.append(LineString(p[:, [0, 2]]))
    # Also add walk segments (subsampled quickly as LineStrings)
    wa_p, wb_p = wk[lk[:, 0]], wk[lk[:, 1]]
    walk_lines = shapely.linestrings(np.stack([wa_p, wb_p], axis=1))
    no_ext_tree = STRtree(no_extend_lines)
    walk_tree = STRtree(walk_lines)

    # Scan chunks for:
    # (i) 100%-over-water Seine barge artifacts (low <= 4.5m tall, base < rl + 4.0m, 100% walls over gnd < rl - 0.5m) -> remove!
    # (ii) Floating canal/cliff walls (eave > low + 0.5, gnd < wall_y - 1.5, no road/walk within 3.5m) -> extend wall_a.y / wall_b.y down to gnd!
    removed_barges = 0
    extended_walls = 0
    barge_polys_by_sheet = {}
    extended_by_sheet = {}  # (sx, sy) -> list of (ax, az, bx, bz, new_ay, new_by)

    for cx, cz in files.chunks:
        cname = "chunk_%d_%d.bin" % (cx, cz)
        d = files.get(cname) if cname in files.read else packed.read(os.path.join(files.out, cname), kinds=True)
        walls = d["walls"][1].reshape(-1, 8)
        if len(walls) == 0:
            continue
        homes = d["homes"][1].reshape(-1, 12)
        ox, oz = cx * CHUNK, cz * CHUNK
        ax, ay, az = walls[:, 0] + ox, walls[:, 1], walls[:, 2] + oz
        bx, by, bz = walls[:, 3] + ox, walls[:, 4], walls[:, 5] + oz
        ga = files.ground_heights(ax, az)
        gb = files.ground_heights(bx, bz)
        mx, mz = 0.5 * (ax + bx), 0.5 * (az + bz)
        gm = files.ground_heights(mx, mz)
        rlm = river_level_arr(mx, mz)
        hi = walls[:, 7].astype(int)
        base = homes[hi, 0]
        eave = homes[hi, 1]

        # Quick check if anything interesting in this chunk
        any_float = ((eave > np.minimum(ay, by) + 0.5) & ((ga < ay - 1.5) | (gb < by - 1.5))).any()
        any_wet = ((gm < rlm - 0.5) & (base < rlm + 4.0) & (eave - base < 4.5)).any()
        if not any_float and not any_wet:
            continue

        # Load into cache now that we may modify
        d = files.get(cname)
        walls = d["walls"][1].reshape(-1, 8).copy()
        corner = np.array([ox, 0.0, oz], float)
        changed_c = False

        # (i) Detect Seine barge artifacts (all walls over river bed, low height)
        barge_hids = set()
        if any_wet:
            for hid in np.unique(hi[(gm < rlm - 0.5) & (base < rlm + 4.0) & (eave - base < 4.5)]):
                hm = hi == hid
                if (gm[hm] < rlm[hm] - 0.5).all() and (homes[hid, 1] - homes[hid, 0] < 4.5) and (homes[hid, 0] < rlm[hm].mean() + 4.0):
                    barge_hids.add(int(hid))
        if barge_hids:
            nw, bpoly = _remove_homes_from_chunk(d, corner, barge_hids)
            if nw:
                removed_barges += len(barge_hids)
                changed_c = True
                if bpoly is not None:
                    sx, sy = _sheet_of(files, bpoly.centroid.x, bpoly.centroid.y)
                    barge_polys_by_sheet.setdefault((sx, sy), []).append(bpoly)
                # Reload walls after removal
                walls = d["walls"][1].reshape(-1, 8).copy()
                if len(walls) == 0:
                    files.mark(cname)
                    continue
                ax, ay, az = walls[:, 0] + ox, walls[:, 1], walls[:, 2] + oz
                bx, by, bz = walls[:, 3] + ox, walls[:, 4], walls[:, 5] + oz
                ga = files.ground_heights(ax, az)
                gb = files.ground_heights(bx, bz)
                hi = walls[:, 7].astype(int)
                eave = homes[hi, 1]

        # (ii) Extend floating canal/river/cliff walls down to the bed (handles both Seine AND elevated canals like
        # Canal Saint-Denis / Bassin de la Villette where bed sits at -0.6..+15m while quay is at +20m!).
        # Guard against arcades/bridges by requiring no road within 3.5m of wall and no walk within 2.5m of each floating endpoint.
        rla = river_level_arr(ax, az)
        rlb = river_level_arr(bx, bz)
        drop_a = (ga < ay - 3.0) | ((ga < rla - 0.2) & (ga < ay - 1.5))
        drop_b = (gb < by - 3.0) | ((gb < rlb - 0.2) & (gb < by - 1.5))
        cand_w = np.where((drop_a | drop_b) & (eave > np.minimum(ay, by) + 0.5) & np.isfinite(ga) & np.isfinite(gb))[0]
        if len(cand_w):
            sx, sy = _sheet_of(files, ox + 100.0, oz + 100.0)
            for wi in cand_w:
                seg = LineString([(ax[wi], az[wi]), (bx[wi], bz[wi])])
                if len(no_ext_tree.query(seg.buffer(3.5), predicate="intersects")) > 0:
                    continue
                new_ay = ay[wi]
                new_by = by[wi]
                if drop_a[wi] and len(walk_tree.query(Point(ax[wi], az[wi]).buffer(2.5), predicate="intersects")) == 0:
                    new_ay = min(ay[wi], max(ga[wi], -8.0))
                if drop_b[wi] and len(walk_tree.query(Point(bx[wi], bz[wi]).buffer(2.5), predicate="intersects")) == 0:
                    new_by = min(by[wi], max(gb[wi], -8.0))
                if new_ay < ay[wi] - 0.5 or new_by < by[wi] - 0.5:
                    walls[wi, 1] = round(new_ay * UP) / UP
                    walls[wi, 4] = round(new_by * UP) / UP
                    extended_walls += 1
                    changed_c = True
                    extended_by_sheet.setdefault((sx, sy), []).append((ax[wi], az[wi], bx[wi], bz[wi], walls[wi, 1], walls[wi, 4]))
            if changed_c:
                d["walls"] = ("float", walls.ravel())

        if changed_c:
            files.mark(cname)

    # Mirror barge removals & wall extensions into far_sx_sy.bin!
    for (sx, sy) in sorted(set(barge_polys_by_sheet) | set(extended_by_sheet)):
        fname = "far_%d_%d.bin" % (sx, sy)
        if not files.exists(fname):
            continue
        far = files.get(fname)
        forig = far["origin"][1].astype(float)
        changed_f = False
        if (sx, sy) in barge_polys_by_sheet:
            bpoly = unary_union(barge_polys_by_sheet[(sx, sy)])
            fw = far["walls"][1].reshape(-1, 8)
            fmx = 0.5 * (fw[:, 0] + fw[:, 3]) + forig[0]
            fmz = 0.5 * (fw[:, 2] + fw[:, 5]) + forig[2]
            fkeep = ~shapely.contains_xy(bpoly, fmx, fmz)
            if not fkeep.all():
                far["walls"] = ("float", fw[fkeep].ravel())
                far["wall_of"] = ("int", far["wall_of"][1][fkeep])
                changed_f = True
            fv = far["v"][1].reshape(-1, 3).astype(float) + forig
            fi = far["i"][1].reshape(-1, 3)
            ft = fv[fi]
            fc = ft[:, :, [0, 2]].mean(axis=1)
            fdrop = shapely.contains_xy(bpoly, fc[:, 0], fc[:, 1]) & (ft[:, :, 1].max(axis=1) > -1.0)
            if fdrop.any():
                kept_i = fi[~fdrop]
                used, inv = np.unique(kept_i, return_inverse=True)
                for key, width in (("v", 3), ("n", 3), ("c", 4), ("u", 2)):
                    far[key] = (far[key][0], far[key][1].reshape(-1, width)[used])
                far["of"] = ("float", far["of"][1][used])
                far["i"] = ("int", inv.reshape(-1))
                changed_f = True
        if (sx, sy) in extended_by_sheet:
            fw = far["walls"][1].reshape(-1, 8).copy()
            fax, faz = fw[:, 0] + forig[0], fw[:, 2] + forig[2]
            fbx, fbz = fw[:, 3] + forig[0], fw[:, 5] + forig[2]
            for ax_, az_, bx_, bz_, nay, nby in extended_by_sheet[(sx, sy)]:
                m = (np.abs(fax - ax_) < 0.05) & (np.abs(faz - az_) < 0.05) & (np.abs(fbx - bx_) < 0.05) & (np.abs(fbz - bz_) < 0.05)
                if m.any():
                    fw[m, 1] = nay
                    fw[m, 4] = nby
                    changed_f = True
            if changed_f:
                far["walls"] = ("float", fw.ravel())
        if changed_f:
            files.mark(fname)

    log("  water/floating buildings: removed %d Seine barges, extended %d floating canal/slope walls" % (removed_barges, extended_walls))


# ================================================================================================
# 6. Parking, cafés, floating shrubs/things, floating plates/wall lamps, and blocked footpaths
# ================================================================================================

def _car_poly(p, w, L=1.85, W=0.72):
    fx, fz = w[0], w[1]
    rx, rz = -fz, fx
    cx, cz = p[0], p[2]
    return Polygon([
        (cx - fx * L - rx * W, cz - fz * L - rz * W),
        (cx + fx * L - rx * W, cz + fz * L - rz * W),
        (cx + fx * L + rx * W, cz + fz * L + rz * W),
        (cx - fx * L + rx * W, cz - fz * L + rz * W),
    ])


def fix_parking_cafes_things_and_footpaths(files, log):
    rd = files.get("roads.bin")
    lp = rd["lane_points"][1].reshape(-1, 3).astype(float)
    la = rd["lane_at"][1]
    tp = rd["turn_points"][1].reshape(-1, 3).astype(float)
    ta = rd["turn_at"][1]
    sp = rd["spaces"][1].reshape(-1, 3).astype(float).copy()
    sw = rd["space_ways"][1].reshape(-1, 2).astype(float).copy()
    sw_n = sw / np.maximum(np.hypot(sw[:, 0], sw[:, 1]), 1e-6)[:, None]

    # Build lane+turn STRtree for cafe checks
    lane_segs, lane_ys = [], []
    for pts, at in ((lp, la), (tp, ta)):
        for l in range(len(at) - 1):
            p = pts[at[l]:at[l + 1]]
            for i in range(len(p) - 1):
                if math.hypot(p[i + 1, 0] - p[i, 0], p[i + 1, 2] - p[i, 2]) > 0.05:
                    lane_segs.append(LineString([(p[i, 0], p[i, 2]), (p[i + 1, 0], p[i + 1, 2])]))
                    lane_ys.append(0.5 * (p[i, 1] + p[i + 1, 1]))
    lane_tree = STRtree(lane_segs)
    lane_ys = np.array(lane_ys)

    # 6A. Re-settle parked spaces onto ground_height (never touching under-bridge spaces where deck is >2.5m above!)
    roads_changed = False
    sp_g = files.ground_heights(sp[:, 0], sp[:, 2])
    # Under-bridge spaces have ground > space.y + 2.5m (deck above) — leave those alone!
    settle_m = np.isfinite(sp_g) & (np.abs(sp[:, 1] - sp_g) > 0.35) & (sp_g - sp[:, 1] < 2.5)
    settled_sp = int(settle_m.sum())
    if settled_sp:
        sp[settle_m, 1] = np.round(sp_g[settle_m], 3)

    # Index spaces by chunk for collision checks
    sp_by_chunk = {}
    for i, p in enumerate(sp):
        ck = (int(math.floor(p[0] / CHUNK)), int(math.floor(p[2] / CHUNK)))
        sp_by_chunk.setdefault(ck, []).append(i)

    # Build landmark 2D bboxes for floating plate/wall_lamp check
    lm_boxes = []
    for lid in range(files.landmarks):
        lname = "landmark_%d.bin" % lid
        if not files.exists(lname):
            continue
        ld = files.read[lname] if lname in files.read else packed.read(os.path.join(files.out, lname), kinds=True)
        lo = ld["origin"][1].reshape(3).astype(float)
        lv = ld["v"][1].reshape(-1, 3).astype(float) + lo
        lm_boxes.append(box(lv[:, 0].min() - 2.5, lv[:, 2].min() - 2.5, lv[:, 0].max() + 2.5, lv[:, 2].max() + 2.5))
    lm_tree = STRtree(lm_boxes)

    # First pass over chunks:
    # - collect ALL valid non-collapsed walls globally (for cross-chunk plate/wall_lamp checks + blocked footpaths!)
    # - detect bad spaces (in_tree, in_wall, in_hit)
    # - fix road-protruding cafes
    # - fix floating ground things (only when NO chunk mesh triangle is within +-0.55m vertically!)
    bad_spaces = set()
    all_walls_list = []
    all_mounts = []      # (ck, ti, kind, x, y, z)
    metro_pts = []
    cafe_trim_polys = [] # polygons where cafe guests should be dropped from map.bin
    trimmed_cafes = 0
    dropped_cafes = 0
    reseated_things = 0
    dropped_things = 0

    for cx, cz in files.chunks:
        cname = "chunk_%d_%d.bin" % (cx, cz)
        d = files.read[cname] if cname in files.read else packed.read(os.path.join(files.out, cname), kinds=True)
        ox, oz = cx * CHUNK, cz * CHUNK
        w = d["walls"][1].reshape(-1, 8)
        h = d["homes"][1].reshape(-1, 12)
        ok_w = np.zeros(len(w), bool)
        if len(w):
            hi = w[:, 7].astype(int)
            eave = h[hi, 1]
            low = np.minimum(w[:, 1], w[:, 4])
            ok_w = eave > low + 0.15
            if ok_w.any():
                wo = w[ok_w]
                all_walls_list.append(np.column_stack([wo[:, 0] + ox, wo[:, 2] + oz, wo[:, 3] + ox, wo[:, 5] + oz, low[ok_w], eave[ok_w]]))

        # Check parked spaces in 3x3 neighbor chunks against this chunk's trees, walls, hit
        cand = []
        for dx_ in (-1, 0, 1):
            for dz_ in (-1, 0, 1):
                lst = sp_by_chunk.get((cx + dx_, cz + dz_))
                if lst:
                    cand.extend(lst)
        if cand:
            c_idx = np.array(cand, int)
            c_pts = sp[c_idx]
            in_b = (c_pts[:, 0] >= ox - 4) & (c_pts[:, 0] <= ox + CHUNK + 4) & (c_pts[:, 2] >= oz - 4) & (c_pts[:, 2] <= oz + CHUNK + 4)
            c_idx, c_pts = c_idx[in_b], c_pts[in_b]
            c_ways = sw_n[c_idx]
            if len(c_idx):
                tr = d["trees"][1].reshape(-1, 6)
                if len(tr):
                    tx, ty, tz = tr[:, 0] + ox, tr[:, 1], tr[:, 2] + oz
                    for i_sp, p, w_ in zip(c_idx, c_pts, c_ways):
                        dx_ = tx - p[0]
                        dz_ = tz - p[2]
                        near = (dx_ * dx_ + dz_ * dz_ < 2.6 ** 2) & (np.abs(ty - p[1]) < 2.0)
                        if near.any():
                            along = np.abs(dx_[near] * w_[0] + dz_[near] * w_[1])
                            across_ = np.abs(-dx_[near] * w_[1] + dz_[near] * w_[0])
                            if ((along < 2.05) & (across_ < 0.92)).any():
                                bad_spaces.add(int(i_sp))
                if ok_w.any():
                    wa = np.column_stack([w[ok_w, 0] + ox, w[ok_w, 2] + oz])
                    wb = np.column_stack([w[ok_w, 3] + ox, w[ok_w, 5] + oz])
                    wlo, whi = low[ok_w], eave[ok_w]
                    wt = STRtree([LineString([a_, b_]) for a_, b_ in zip(wa, wb)])
                    for i_sp, p, w_ in zip(c_idx, c_pts, c_ways):
                        if int(i_sp) in bad_spaces:
                            continue
                        cp = _car_poly(p, w_, 1.85, 0.72)
                        for wi in wt.query(cp, predicate="intersects"):
                            if p[1] + 1.3 > wlo[wi] and p[1] + 0.25 < whi[wi]:
                                bad_spaces.add(int(i_sp))
                                break
                hit = d["hit"][1].reshape(-1, 3, 3).astype(float) + [ox, 0, oz] if len(d["hit"][1]) else np.zeros((0, 3, 3))
                if len(hit):
                    n_h = np.cross(hit[:, 1] - hit[:, 0], hit[:, 2] - hit[:, 0])
                    sz_h = np.linalg.norm(n_h, axis=1)
                    ny_h = np.abs(n_h[:, 1]) / np.maximum(sz_h, 1e-9)
                    hlo, hhi = hit[:, :, 1].min(axis=1), hit[:, :, 1].max(axis=1)
                    up = (ny_h < 0.45) & (hhi - hlo > 0.35) & (sz_h > 1e-5)
                    if up.any():
                        uh, ulo, uhi = hit[up], hlo[up], hhi[up]
                        ht = STRtree([LineString([(t[0, 0], t[0, 2]), (t[1, 0], t[1, 2]), (t[2, 0], t[2, 2])]) for t in uh])
                        for i_sp, p, w_ in zip(c_idx, c_pts, c_ways):
                            if int(i_sp) in bad_spaces:
                                continue
                            cp = _car_poly(p, w_, 1.85, 0.72)
                            for hi_ in ht.query(cp, predicate="intersects"):
                                if p[1] + 1.3 > ulo[hi_] and p[1] + 0.25 < uhi[hi_]:
                                    bad_spaces.add(int(i_sp))
                                    break

        # Check road-protruding cafes
        cafes = d["cafes"][1].reshape(-1, 6) if len(d["cafes"][1]) else np.zeros((0, 6))
        cafe_changed = False
        drop_cafe_polys_local = []
        if len(cafes):
            cafes_new = []
            BAY = (2.35, 2.5, 2.75, 3.0, 4.2, 2.9)
            for row in cafes:
                wi, b0, nb, name_i, col_i, deep = int(row[0]), int(row[1]), int(row[2]), int(row[3]), int(row[4]), float(row[5])
                if deep <= 0.1 or wi >= len(w):
                    cafes_new.append(row)
                    continue
                ww = w[wi]
                ax_, ay_, az_ = ww[0] + ox, ww[1], ww[2] + oz
                bx_, by_, bz_ = ww[3] + ox, ww[4], ww[5] + oz
                dx_, dz_ = bx_ - ax_, bz_ - az_
                L = math.hypot(dx_, dz_)
                if L < 0.5:
                    cafes_new.append(row)
                    continue
                nx_, nz_ = -dz_ / L, dx_ / L
                style = int(h[int(ww[7]), 5])
                bays = max(round(L / BAY[style]), 1)
                bay = L / bays
                u0, u1 = b0 * bay, min((b0 + nb) * bay, L)
                p0 = np.array([ax_ + dx_ * u0 / L, az_ + dz_ * u0 / L])
                p1 = np.array([ax_ + dx_ * u1 / L, az_ + dz_ * u1 / L])
                nv = np.array([nx_, nz_])
                poly = Polygon([p0, p1, p1 + nv * deep, p0 + nv * deep])
                wall_seg = LineString([p0, p1])
                min_d = 99.0
                for li in lane_tree.query(poly.buffer(0.95)):
                    if abs(lane_ys[li] - ay_) < 2.5 and lane_segs[li].distance(poly) < 0.85:
                        min_d = min(min_d, lane_segs[li].distance(wall_seg))
                if min_d < deep + 0.85:
                    new_deep = max(0.0, min_d - 1.15)
                    cafe_changed = True
                    if new_deep < 1.0:
                        dropped_cafes += 1
                        drop_cafe_polys_local.append(poly.buffer(0.6))
                        cafe_trim_polys.append(poly.buffer(0.6))
                    else:
                        trimmed_cafes += 1
                        new_row = row.copy()
                        new_row[5] = round(new_deep, 2)
                        cafes_new.append(new_row)
                        # Drop furniture/guests outside new_deep
                        outer = Polygon([p0 + nv * new_deep, p1 + nv * new_deep, p1 + nv * (deep + 0.6), p0 + nv * (deep + 0.6)])
                        drop_cafe_polys_local.append(outer)
                        cafe_trim_polys.append(outer)
                else:
                    cafes_new.append(row)
            if cafe_changed:
                d = files.get(cname)
                d["cafes"] = ("float", np.array(cafes_new, float).ravel() if cafes_new else np.zeros(0, float))
                files.mark(cname)

        # Check things: (i) drop trimmed-cafe furniture, (ii) collect plates/wall_lamps, (iii) re-seat/drop floating ground things
        th = d["things"][1].reshape(-1, 8) if len(d["things"][1]) else np.zeros((0, 8))
        if len(th):
            kinds_t = th[:, 0].astype(int)
            tx, ty, tz = th[:, 1] + ox, th[:, 2], th[:, 3] + oz
            keep_t = np.ones(len(th), bool)
            th_mod = None

            if drop_cafe_polys_local:
                u_poly = unary_union(drop_cafe_polys_local)
                in_c = np.isin(kinds_t, list(CAFE_THING_KINDS)) & shapely.contains_xy(u_poly, tx, tz)
                if in_c.any():
                    keep_t &= ~in_c
                    dropped_things += int(in_c.sum())

            # Ground things floating/sunk > 0.60m from ground_height
            g_mask = keep_t & np.isin(kinds_t, list(GROUND_THING_KINDS))
            if g_mask.any():
                g_idx = np.where(g_mask)[0]
                g_h = files.ground_heights(tx[g_idx], tz[g_idx])
                off = np.isfinite(g_h) & (np.abs(ty[g_idx] - g_h) > 0.60)
                if off.any():
                    # Verify against actual chunk mesh (ground + non_ground) so things on bridges/terraces stay put!
                    v_all = d["v"][1].reshape(-1, 3).astype(float) + [ox, 0, oz]
                    i_all = d["i"][1].reshape(-1, 3)
                    t_all = v_all[i_all]
                    bx0, bx1 = t_all[:, :, 0].min(axis=1), t_all[:, :, 0].max(axis=1)
                    bz0, bz1 = t_all[:, :, 2].min(axis=1), t_all[:, :, 2].max(axis=1)
                    by0, by1 = t_all[:, :, 1].min(axis=1), t_all[:, :, 1].max(axis=1)
                    for oi in np.where(off)[0]:
                        ti = int(g_idx[oi])
                        px, py, pz, gh = tx[ti], ty[ti], tz[ti], g_h[oi]
                        # Is there any supporting mesh triangle at (px, pz) within +-0.55m of py?
                        cand_t = np.where((bx0 <= px + 0.1) & (bx1 >= px - 0.1) & (bz0 <= pz + 0.1) & (bz1 >= pz - 0.1) & (by0 <= py + 0.55) & (by1 >= py - 0.55))[0]
                        supported = False
                        for tri in t_all[cand_t]:
                            p0, p1, p2 = tri[0, [0, 2]], tri[1, [0, 2]], tri[2, [0, 2]]
                            v0, v1, v2 = p1 - p0, p2 - p0, np.array([px, pz]) - p0
                            den = v0[0] * v1[1] - v1[0] * v0[1]
                            if abs(den) < 1e-7:
                                continue
                            u_ = (v2[0] * v1[1] - v1[0] * v2[1]) / den
                            w_ = (v0[0] * v2[1] - v2[0] * v0[1]) / den
                            if u_ >= -0.02 and w_ >= -0.02 and u_ + w_ <= 1.02:
                                ty_tri = tri[0, 1] * (1 - u_ - w_) + tri[1, 1] * u_ + tri[2, 1] * w_
                                if abs(ty_tri - py) < 0.55:
                                    supported = True
                                    break
                        if supported:
                            continue
                        # Check if underwater or on sheer cliff > 45 deg
                        rl = float(river_level_arr([px], [pz])[0])
                        g_n = files.ground_heights([px + 0.7, px - 0.7, px, px], [pz, pz, pz + 0.7, pz - 0.7])
                        slope = max(abs(g_n[0] - g_n[1]), abs(g_n[2] - g_n[3])) / 1.4
                        if th_mod is None:
                            d = files.get(cname)
                            th_mod = d["things"][1].reshape(-1, 8).copy()
                        if (gh < rl - 0.1 and not bool(in_dry_arr([px], [pz])[0])) or slope > 1.0:
                            keep_t[ti] = False
                            dropped_things += 1
                        else:
                            th_mod[ti, 2] = round(gh * UP) / UP
                            reseated_things += 1

            if th_mod is not None or not keep_t.all():
                d = files.get(cname)
                arr = th_mod if th_mod is not None else th
                d["things"] = ("float", arr[keep_t].ravel())
                files.mark(cname)
                th = arr[keep_t]
                kinds_t = th[:, 0].astype(int) if len(th) else np.zeros(0, int)
                tx, ty, tz = (th[:, 1] + ox, th[:, 2], th[:, 3] + oz) if len(th) else (np.zeros(0), np.zeros(0), np.zeros(0))

            # Collect remaining plates (9) and wall_lamps (2) for global check, plus metro entrances (>= 21)
            m_pm = (kinds_t == 9) | (kinds_t == 2)
            for ti in np.where(m_pm)[0]:
                all_mounts.append(((cx, cz), int(ti), int(kinds_t[ti]), float(tx[ti]), float(ty[ti]), float(tz[ti])))
            m_met = kinds_t >= 21
            if m_met.any():
                metro_pts.append(np.column_stack([tx[m_met], tz[m_met]]))

    # Drop cafe guests from trimmed/dropped cafes in map.bin
    removed_guests = 0
    if cafe_trim_polys:
        u_cpoly = unary_union(cafe_trim_polys)
        mp = files.get("map.bin")
        guests = mp["guests"][1].reshape(-1, 5)
        g_keep = ~shapely.contains_xy(u_cpoly, guests[:, 0], guests[:, 2])
        if not g_keep.all():
            removed_guests = int((~g_keep).sum())
            mp["guests"] = ("float", guests[g_keep].ravel())
            files.mark("map.bin")
    if trimmed_cafes or dropped_cafes:
        log("  cafes: trimmed %d, dropped %d, removed %d guests from trimmed zones" % (trimmed_cafes, dropped_cafes, removed_guests))

    # 6B. Global check for floating street plates (9) & wall lamps (2)
    W = np.vstack(all_walls_list) if all_walls_list else np.zeros((0, 6))
    w_lines = [LineString([(r[0], r[1]), (r[2], r[3])]) for r in W]
    w_tree = STRtree(w_lines)
    drop_mounts_by_chunk = {}
    for ck, ti, kind, x, y, z in all_mounts:
        pt = Point(x, z)
        ok = False
        for wi in w_tree.query(pt.buffer(2.6)):
            if w_lines[wi].distance(pt) < 2.5 and W[wi, 4] - 1.5 <= y <= W[wi, 5] + 2.0:
                ok = True
                break
        if not ok and len(lm_tree.query(pt)) > 0:
            ok = True
        if not ok:
            # Also check chunk hit barriers AND upright ground retaining walls within 2.5m!
            cname = "chunk_%d_%d.bin" % ck
            d = files.read[cname] if cname in files.read else packed.read(os.path.join(files.out, cname), kinds=True)
            ox, oz = ck[0] * CHUNK, ck[1] * CHUNK
            hit = d["hit"][1].reshape(-1, 3, 3).astype(float) + [ox, 0, oz] if len(d["hit"][1]) else np.zeros((0, 3, 3))
            if len(hit):
                hc = hit.mean(axis=1)
                if ((np.abs(hc[:, 0] - x) < 3.5) & (np.abs(hc[:, 2] - z) < 3.5) & (hit[:, :, 1].min(axis=1) <= y + 1.0) & (hit[:, :, 1].max(axis=1) >= y - 1.0)).any():
                    ok = True
            if not ok:
                v_c = d["v"][1].reshape(-1, 3).astype(float) + [ox, 0, oz]
                i_c = d["i"][1].reshape(-1, 3)[:int(d["ground"])]
                gt_c = v_c[i_c]
                if len(gt_c):
                    gc = gt_c.mean(axis=1)
                    near_g = (np.abs(gc[:, 0] - x) < 4.0) & (np.abs(gc[:, 2] - z) < 4.0) & (gt_c[:, :, 1].max(axis=1) >= y - 1.0) & (gt_c[:, :, 1].min(axis=1) <= y + 0.5)
                    if near_g.any():
                        sub = gt_c[near_g]
                        nn = np.cross(sub[:, 1] - sub[:, 0], sub[:, 2] - sub[:, 0])
                        sz = np.linalg.norm(nn, axis=1)
                        if ((np.abs(nn[:, 1]) / np.maximum(sz, 1e-9) < 0.45) & (sub[:, :, 1].max(axis=1) - sub[:, :, 1].min(axis=1) > 1.2)).any():
                            ok = True
        if not ok:
            drop_mounts_by_chunk.setdefault(ck, set()).add(ti)

    removed_mounts = 0
    for ck, drop_set in sorted(drop_mounts_by_chunk.items()):
        cname = "chunk_%d_%d.bin" % ck
        d = files.get(cname)
        th = d["things"][1].reshape(-1, 8)
        keep = np.ones(len(th), bool)
        for ti in drop_set:
            if ti < len(keep):
                keep[ti] = False
        d["things"] = ("float", th[keep].ravel())
        files.mark(cname)
        removed_mounts += int((~keep).sum())

    # 6C. Also flag any still-underwater parked spaces outside updated DRY
    rl_sp = river_level_arr(sp[:, 0], sp[:, 2])
    wet_sp = (sp[:, 1] < rl_sp - 0.05) & (~in_dry_arr(sp[:, 0], sp[:, 2]))
    for i_sp in np.where(wet_sp)[0]:
        bad_spaces.add(int(i_sp))

    # Apply parked space updates to roads.bin & remap buses.bin["free"] in lockstep!
    if bad_spaces or settled_sp:
        keep_sp = np.ones(len(sp), bool)
        for i_sp in bad_spaces:
            keep_sp[i_sp] = False
        old_to_new = np.full(len(sp), -1, np.int32)
        old_to_new[keep_sp] = np.arange(keep_sp.sum(), dtype=np.int32)
        rd["spaces"] = ("vector3", sp[keep_sp])
        rd["space_ways"] = ("vector2", sw[keep_sp])
        roads_changed = True
        if bad_spaces:
            bd = files.get("buses.bin")
            free = bd["free"][1].astype(np.int32)
            mapped = old_to_new[free]
            bd["free"] = ("int", mapped[mapped >= 0])
            files.mark("buses.bin")

    # 6D. Prune strictly wet footpath links (outside updated DRY) and links whose interior cuts straight through a tall building wall
    walk = rd["walk"][1].reshape(-1, 2).astype(float)
    links = rd["links"][1].reshape(-1, 3)
    wa = walk[links[:, 0]]
    wb = walk[links[:, 1]]
    wm = 0.5 * (wa + wb)
    ga = files.ground_heights(wa[:, 0], wa[:, 1])
    gb = files.ground_heights(wb[:, 0], wb[:, 1])
    gm = files.ground_heights(wm[:, 0], wm[:, 1])
    rlm = river_level_arr(wm[:, 0], wm[:, 1])
    dry_m = in_dry_arr(wm[:, 0], wm[:, 1])
    # Wet non-crosswalk links
    bad_l = (links[:, 2] < 0) & (~dry_m) & ((gm < rlm - 0.15) | (ga < rlm - 0.15) | (gb < rlm - 0.15))
    n_wet_l = int(bad_l.sum())

    metro_tree = STRtree(shapely.points(np.vstack(metro_pts))) if metro_pts else None

    # Check links whose middle 60% crosses a tall (> 1.5m) building wall (skip crosswalks, links < 0.8m, and metro stairs)
    n_wall_l = 0
    if len(W):
        # Tall walls only (eave > low + 1.5m)
        tall_m = W[:, 5] > W[:, 4] + 1.5
        Wt = W[tall_m]
        wt_lines = [LineString([(r[0], r[1]), (r[2], r[3])]) for r in Wt]
        wt_tree = STRtree(wt_lines)
        cand_links = np.where((~bad_l) & (links[:, 2] < 0))[0]
        # Build shortened middle-60% segments in bulk
        p_s = wa[cand_links] + 0.2 * (wb[cand_links] - wa[cand_links])
        p_e = wb[cand_links] - 0.2 * (wb[cand_links] - wa[cand_links])
        seg_len = np.hypot(p_e[:, 0] - p_s[:, 0], p_e[:, 1] - p_s[:, 1])
        long_m = seg_len > 0.5
        cand_links = cand_links[long_m]
        p_s, p_e = p_s[long_m], p_e[long_m]
        segs = shapely.linestrings(np.stack([p_s, p_e], axis=1))
        li_q, wi_q = wt_tree.query(segs, predicate="crosses")
        # Filter by vertical height: ground at link midpoint lies within wall [low - 0.3, eave - 0.3]
        if len(li_q):
            l_real = cand_links[li_q]
            yh = gm[l_real]
            vert_ok = (yh + 1.2 > Wt[wi_q, 4]) & (yh + 0.3 < Wt[wi_q, 5])
            hit_links = np.unique(l_real[vert_ok])
            if metro_tree is not None and len(hit_links):
                keep_near_metro = np.array([len(metro_tree.query(Point(wm[li, 0], wm[li, 1]).buffer(8.0))) > 0 for li in hit_links], bool)
                hit_links = hit_links[~keep_near_metro]
            bad_l[hit_links] = True
            n_wall_l = len(hit_links)

    if bad_l.any():
        # Never delete the footpath right in front of Gare de Lyon (needed by railway_people.old_paths)
        try:
            import railway as RW
            import railway_people as RP
            near_gl = np.flatnonzero(np.hypot(*(walk - (RW.back([300.0, 60.0]) - RW.ORIGIN) * [1.0, -1.0]).T) < 700)
            at_gl = np.full((len(walk), 2), -1e6)
            at_gl[near_gl] = RW.to(np.column_stack([walk[near_gl, 0] + RW.ORIGIN[0], RW.ORIGIN[1] - walk[near_gl, 1]]))
            _, before_gl = RP.old_paths(at_gl, links)
            if len(before_gl):
                bad_l[before_gl] = False
        except Exception:
            pass

    if bad_l.any():
        links2 = links[~bad_l]
        used_w = np.zeros(len(walk), bool)
        used_w[links2[:, :2]] = True
        remap = np.cumsum(used_w) - 1
        rd["walk"] = ("vector2", np.round(walk[used_w], 2))
        rd["links"] = ("int", np.column_stack([remap[links2[:, :2]], links2[:, 2]]))
        roads_changed = True

    if roads_changed:
        files.mark("roads.bin")

    log("  parking: re-settled %d, removed %d colliding/wet spaces (buses.bin remapped)" % (settled_sp, len(bad_spaces)))
    log("  things: re-seated %d floating ground things, dropped %d, removed %d floating plates/wall lamps" % (reseated_things, dropped_things, removed_mounts))
    log("  footpaths: pruned %d wet links and %d wall-crossing links" % (n_wet_l, n_wall_l))


def sync_railway_ways(files, log):
    """Keep railway.bin's Gare de Lyon walk/link indices in exact sync with roads.bin (matching railway.py:people)."""
    if not files.exists("railway.bin") or not files.exists("roads.bin"):
        return
    import railway as RW
    import railway_people as RP

    rd = files.get("roads.bin")
    rl = files.get("railway.bin")
    walk = np.asarray(rd["walk"][1], float).reshape(-1, 2)
    old = np.asarray(rd["links"][1]).reshape(-1, 3)
    front_ref = RW.back([300.0, 60.0])
    front_plan = np.array([front_ref[0] - RW.ORIGIN[0], RW.ORIGIN[1] - front_ref[1]])
    near = np.flatnonzero(np.hypot(*(walk - front_plan).T) < 700.0)
    at = np.full((len(walk), 2), -1e6)
    at[near] = RW.to(np.column_stack([walk[near, 0] + RW.ORIGIN[0], RW.ORIGIN[1] - walk[near, 1]]))
    gone, before = RP.old_paths(at, old)
    if len(before) != 1:
        raise RuntimeError("sync_railway_ways: %d footpaths before Gare de Lyon instead of 1" % len(before))
    a, b, _ = old[before[0]]
    if at[a, 1] > at[b, 1]:
        a, b = b, a
    gone_all = np.r_[gone, before]
    new_gone = np.column_stack([gone_all, old[gone_all, :2]]).astype(np.int32).ravel()
    rl_links = np.asarray(rl["links"][1], np.int32).reshape(-1, 2).copy()
    # The last two links attach the station front to endpoints (a, b) of the `before` footpath.
    assert rl_links[-2, 0] >= 0 and rl_links[-2, 1] < 0 and rl_links[-1, 0] < 0 and rl_links[-1, 1] >= 0
    new_links = rl_links.copy()
    new_links[-2, 0] = int(a)
    new_links[-1, 1] = int(b)
    cur_gone = np.asarray(rl["gone"][1], np.int32).ravel()
    if len(cur_gone) != len(new_gone) or not np.array_equal(cur_gone, new_gone) or not np.array_equal(rl_links, new_links):
        rl["gone"] = ("int", new_gone)
        rl["links"] = ("int", new_links.ravel())
        files.mark("railway.bin")
        log("  railway.bin: synced Gare de Lyon walkways (%d footpaths replaced, front=(%d, %d))" % (len(gone_all), int(a), int(b)))


def make(out, write, log=print):
    t0 = time.time()
    files = MapFiles(out)
    fix_deep_craters(files, log)
    fix_hilltop_chasms(files, log)
    fix_road_and_ring_blockers(files, log)
    fix_pompidou_seam(files, log)
    fix_pcf_hq_and_water_buildings(files, log)
    fix_parking_cafes_things_and_footpaths(files, log)
    sync_railway_ways(files, log)
    n_files = files.write_all(write)
    sheets_changed = any(name.startswith("sheet_") for name in files.changed)
    log("  map_fixes: %d files written in %.1f s" % (n_files, time.time() - t0))
    return sheets_changed


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import overview
    out_dir = sys.argv[1] if len(sys.argv) > 1 else OUT
    writer = lambda name, value: packed.save(os.path.join(out_dir, name), packed.variant(value))
    if make(out_dir, writer):
        overview.make(out_dir, writer)
