"""Statues: a CC0 body (MakeHuman) is posed, dressed in cloth that falls on it, and turned into one skin of a few thousand triangles.

    blender --background --python tools/paris/sculptor.py -- [names, or all] [--sheet OUT.png]

Writes figures.npz, which the landmark scripts read through figures.py. x runs to the right of whoever looks at the statue, y up, z towards them; heights in metres of a body of 1.7 m.
The sources lie in raw/sculpt (see SOURCES, fetched the first time). A figure is a line in FIGURES: a body, a pose given by the directions of its limbs, and what it wears and holds.
"""
import json
import math
import os
import subprocess
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw", "sculpt")
OUT = os.path.join(HERE, "figures.npz")
MAKEHUMAN = "https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/"
SOURCES = {"base.obj": "3dobjs/base.obj", "default.mhskel": "rigs/default.mhskel", "default_weights.mhw": "rigs/default_weights.mhw",
    **{k + ".target": "targets/macrodetails/" + k + ".target" for k in ("caucasian-male-young", "caucasian-female-young", "universal-male-young-averagemuscle-averageweight",
        "universal-female-young-averagemuscle-averageweight", "universal-male-young-maxmuscle-averageweight", "caucasian-male-child", "caucasian-male-baby", "caucasian-male-old")},
    "male-ideal.target": "targets/macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions.target",
    "female-ideal.target": "targets/macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions.target"}
BODIES = {"woman": [("caucasian-female-young", 1), ("female-ideal", .8)], "man": [("caucasian-male-young", 1), ("universal-male-young-maxmuscle-averageweight", .35), ("male-ideal", .7)],
    "hero": [("caucasian-male-young", 1), ("universal-male-young-maxmuscle-averageweight", .8), ("male-ideal", 1)], "child": [("caucasian-male-child", .45), ("caucasian-male-baby", .55)], "old": [("caucasian-male-old", 1)]}
X, Y, Z = np.eye(3)


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def about(axis, angle):
    """A turn by that many degrees."""
    a, t = unit(axis), math.radians(angle)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K


def onto(a, b):
    """The shortest turn from a to b."""
    a, b = unit(a), unit(b)
    c = np.cross(a, b)
    if np.linalg.norm(c) < 1e-6:
        return np.eye(3) if a @ b > 0 else about(np.cross(a, X if abs(a[0]) < .9 else Y), 180)
    return about(c, math.degrees(math.atan2(np.linalg.norm(c), a @ b)))


def between_(A, B, t):
    """A turn part of the way from A to B."""
    R = B @ A.T
    angle = math.degrees(math.acos(np.clip((np.trace(R) - 1) / 2, -1, 1)))
    if angle < 1e-3:
        return A
    return about([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]], angle * t) @ A


# --- The body ----------------------------------------------------------------------------------------------------------------------------

def fetched():
    os.makedirs(os.path.join(RAW, "mh"), exist_ok=True)
    for name, place in SOURCES.items():
        path = os.path.join(RAW, "mh", name)
        if not os.path.exists(path):
            subprocess.run(["curl", "-s", "-f", "-A", "asset-check/1.0", MAKEHUMAN + place, "-o", path], check=True)


class Rig:
    def __init__(self):
        fetched()
        at = lambda name: os.path.join(RAW, "mh", name)
        verts, faces, group = [], {}, None
        for line in open(at("base.obj")):
            w = line.split()
            if not w:
                continue
            if w[0] == "v":
                verts.append([float(v) for v in w[1:4]])
            elif w[0] == "g":
                group = w[1]
            elif w[0] == "f":
                faces.setdefault(group, []).append([int(v.split("/")[0]) - 1 for v in w[1:]])
        self.rest = np.array(verts) * .1
        tris = lambda fs: np.array([t for f in fs for t in ((f[0], f[1], f[2]), *(((f[0], f[2], f[3]),) if len(f) > 3 else ()))])
        self.body, self.hair = tris(faces["body"]), tris(faces["helper-hair"])
        self.moves = {}
        for name in SOURCES:
            if name.endswith(".target"):
                q = np.array([[float(v) for v in l.split()] for l in open(at(name)) if l.strip() and not l.startswith("#")]).reshape(-1, 4)
                self.moves[name[:-7]] = (q[:, 0].astype(int), q[:, 1:] * .1)
        rig = json.load(open(at("default.mhskel")))
        self.joints, self.bones = rig["joints"], rig["bones"]
        self.weights = json.load(open(at("default_weights.mhw")))["weights"]
        order, left = [], dict(self.bones)
        while left:
            for k in [k for k, b in left.items() if b["parent"] is None or b["parent"] in order]:
                order.append(k)
                left.pop(k)
        self.order = order

    def shaped(self, kind):
        v = self.rest.copy()
        for name, much in BODIES[kind]:
            i, d = self.moves[name]
            v[i] += d * much
        head = {k: v[self.joints[b["head"]]].mean(axis=0) for k, b in self.bones.items()}
        return v, head


RIG = None


def posed(kind, pose):
    """The skin of a body in a pose. Returns its points, the bones' places and turns."""
    v, h = RIG.shaped(kind)
    G, H = {}, {}
    turn = lambda p: about(Y, p[2] if len(p) > 2 else 0) @ about(Z, p[1]) @ about(X, p[0])
    hips = turn(pose.get("hips", (0, 0, 0)))
    chest = turn(pose.get("chest", (0, 0, 0))) @ hips
    head = turn(pose.get("head", (0, 0, 0))) @ chest
    limb = {}
    for s, e in (("L", 1), ("R", -1)):
        s_ = "_" + s.lower()
        for part, a, b, c, bend, base in (("arm", "upperarm01", "lowerarm01", "wrist", Z, chest), ("leg", "upperleg01", "lowerleg01", "foot", -Z, hips)):
            r1, r2 = unit(h[b + "." + s] - h[a + "." + s]), unit(h[c + "." + s] - h[b + "." + s])
            d1, d2 = pose.get(part + s_, (base @ r1, base @ r2))
            d1, d2 = unit(np.array(d1) * [e, 1, 1]) if part + s_ in pose else d1, unit(np.array(d2) * [e, 1, 1]) if part + s_ in pose else d2        # the first number: away from the body
            rest = unit(np.cross(r1, bend))
            hinge = np.cross(d1, d2)
            usual = onto(base @ r1, d1) @ base @ rest
            if np.linalg.norm(hinge) < .14:
                hinge = usual
            hinge = unit(hinge - d1 * (hinge @ d1))
            A = np.column_stack([r1, rest, np.cross(r1, rest)])
            B = np.column_stack([d1, hinge, np.cross(d1, hinge)])
            up = B @ A.T
            low = onto(up @ r2, d2) @ up
            limb[part, s] = (up, low, d1, d2)
    for k in RIG.order:
        b = RIG.bones[k]
        p, (name, _, s) = b["parent"], k.partition(".")
        if k == "root":
            G[k], H[k] = hips, h[k]
            continue
        g = G[p]
        if name.startswith("spine"):
            g = between_(hips, chest, {"spine05": .15, "spine04": .4, "spine03": .65, "spine02": .85, "spine01": 1}[name])
        elif name.startswith("neck"):
            g = between_(chest, head, {"neck01": .3, "neck02": .55, "neck03": .8}[name])
        elif name == "head":
            g = head
        elif name in ("clavicle", "shoulder01"):
            up, _, d1, _ = limb["arm", s]
            lift = max(d1 @ (chest @ Y) + .55, 0) * (16 if name == "clavicle" else 26)
            g = about(chest @ Z, lift * (1 if s == "L" else -1)) @ chest
        elif name.startswith("upperarm"):
            g = between_(G["shoulder01." + s], limb["arm", s][0], .75 if name.endswith("01") else 1)
            if name.endswith("01"):
                g = limb["arm", s][0]
        elif name.startswith("lowerarm"):
            g = limb["arm", s][1]
        elif name == "wrist":
            g = limb["arm", s][1]
            to = pose.get("hand_" + s.lower())
            if to is not None:
                e = 1 if s == "L" else -1
                r = unit(h["finger3-1." + s] - h["wrist." + s])
                g = onto(g @ r, unit(np.array(to) * [e, 1, 1])) @ g
            palm = pose.get("palm_" + s.lower())
            if palm is not None:
                e = 1 if s == "L" else -1
                along = g @ unit(h["finger3-1." + s] - h["wrist." + s])
                flat = lambda q: unit(q - along * (q @ along))
                now, want = flat(g @ palm_of(h, s)), flat(unit(np.array(palm) * [e, 1, 1]))
                g = about(along, math.degrees(math.atan2(np.cross(now, want) @ along, now @ want))) @ g
        elif name.startswith("finger"):
            grip = pose.get("grip_" + s.lower(), .25)
            r = unit(np.mean([h[q] for q in (k.replace("-1.", "-2."),)], axis=0) - h[k]) if "-1." in k else unit(h[k] - h[p])
            axis = np.cross(r, palm_of(h, s))
            g = g @ about(axis, grip * (30 if name.startswith("finger1") else 72))
        elif name.startswith("upperleg"):
            g = limb["leg", s][0]
        elif name.startswith("lowerleg"):
            g = limb["leg", s][1]
        elif name == "foot":
            d = pose.get("foot_" + s.lower())
            yaw = math.degrees(math.atan2(*(limb["leg", s][0] @ Z)[[0, 2]]))
            g = about(Y, np.clip(yaw, -50, 50))
            if d is not None:
                g = onto(g @ Z, unit(np.array(d) * [1 if s == "L" else -1, 1, 1])) @ g
        G[k] = g
        H[k] = G[p] @ (h[k] - h[p]) + H[p]
    out, total = np.zeros_like(v), np.zeros(len(v))
    for k, w in RIG.weights.items():
        if not len(w):
            continue
        i, much = np.array([int(q[0]) for q in w]), np.array([q[1] for q in w])
        out[i] += much[:, None] * ((v[i] - h[k]) @ G[k].T + H[k])
        total[i] += much
    ok = total > 1e-6
    out[ok] /= total[ok][:, None]
    # What the weights don't know (the helper geometry) goes with the head.
    out[~ok] = (v[~ok] - h["head"]) @ G["head"].T + H["head"]
    return out, H, G, h


def palm_of(h, s):
    """The way the palm looks at rest."""
    w = h["wrist." + s]
    n = unit(np.cross(h["finger5-1." + s] - w, h["finger2-1." + s] - w))
    return n if n @ -Y > 0 else -n


# --- Cloth ---------------------------------------------------------------------------------------------------------------------------------

class Solid:
    """How far a point is from a skin, negative inside, on a grid."""

    def __init__(self, v, f, cell=.02, room=.12):
        tree = BVHTree.FromPolygons(v.tolist(), f.tolist())
        used = v[np.unique(f)]
        self.o, self.cell = used.min(axis=0) - room, cell
        n = np.ceil((used.max(axis=0) + room - self.o) / cell).astype(int) + 1
        g = np.stack(np.meshgrid(*(np.arange(k) for k in n), indexing="ij"), axis=-1).reshape(-1, 3) * cell + self.o
        d = np.empty(len(g))
        for i, p in enumerate(g):
            q, m, _, l = tree.find_nearest(Vector(p))
            d[i] = l if (Vector(p) - q).dot(m) > 0 else -l
        self.d = d.reshape(n)

    def at(self, p):
        """Distance, and the way out."""
        q = (p - self.o) / self.cell
        i = np.clip(np.floor(q).astype(int), 0, np.array(self.d.shape) - 2)
        t = np.clip(q - i, 0, 1)
        c = [[[self.d[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c] for c in (0, 1)] for b in (0, 1)] for a in (0, 1)]
        mix = lambda a, b, w: a + (b - a) * w
        x0, x1 = [[mix(c[a][b][0], c[a][b][1], t[:, 2]) for b in (0, 1)] for a in (0, 1)]
        d = mix(mix(x0[0], x0[1], t[:, 1]), mix(x1[0], x1[1], t[:, 1]), t[:, 0])
        gx = mix(x1[0], x1[1], t[:, 1]) - mix(x0[0], x0[1], t[:, 1])
        gy = mix(x0[1], x1[1], t[:, 0]) - mix(x0[0], x1[0], t[:, 0])
        gz = mix(mix(c[0][0][1] - c[0][0][0], c[0][1][1] - c[0][1][0], t[:, 1]), mix(c[1][0][1] - c[1][0][0], c[1][1][1] - c[1][1][0], t[:, 1]), t[:, 0])
        n = np.column_stack([gx, gy, gz])
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        outside = np.any((q < 0) | (q > np.array(self.d.shape) - 1), axis=1)
        d = np.where(outside, 1.0, d)
        return d, n


def fall(P, across, down, pinned, solids, closed=True, steps=260, wind=(0, 0, 0), thick=.012, floor=0.0, stiff=.35, rub=.55):
    """Lets a net of cloth fall. P: rows x columns x 3, across: the length of a step along each row, down: of a step from row to row, pinned: rows x columns, what stays in place."""
    nv, nu = P.shape[:2]
    P, Q = P.copy(), P.copy()
    across = np.broadcast_to(np.asarray(across, float).reshape(-1, 1) if np.ndim(across) else across, (nv, nu))
    down = np.broadcast_to(np.asarray(down, float).reshape(-1, 1) if np.ndim(down) else down, (nv, nu))
    free = (~pinned).astype(float)
    index = np.arange(nv * nu).reshape(nv, nu)
    sets = []

    def link(i, j, l, much):
        sets.append((i.ravel(), j.ravel(), np.broadcast_to(l, i.shape).ravel(), much))
    right = np.roll(index, -1, axis=1)
    last = nu if closed else nu - 1
    for s in (0, 1):
        c = np.arange(s, last, 2)
        link(index[:, c], right[:, c], across[:, c], 1.0)
        r = np.arange(s, nv - 1, 2)
        link(index[r], index[r + 1], down[r], 1.0)
    two = np.roll(index, -2, axis=1)
    for s in range(4):
        c = np.arange(s, last if closed else nu - 2, 4)
        link(index[:, c], two[:, c], across[:, c] * 2, stiff * .5)
        r = np.arange(s, nv - 2, 4)
        link(index[r], index[r + 2], down[r] * 2, stiff)
    for s in (0, 1):
        for t in (0, 1):
            r, c = np.arange(s, nv - 1, 2), np.arange(t, last, 2)
            l = np.sqrt(across[r][:, c] ** 2 + down[r][:, c] ** 2)
            link(index[r][:, c], right[r + 1][:, c], l, .25)
            link(right[r][:, c], index[r + 1][:, c], l, .25)
    P, Q, free = P.reshape(-1, 3), Q.reshape(-1, 3), free.ravel()
    g = np.array([0, -9.8, 0]) + np.array(wind)
    dt = 1 / 60
    # Where the cloth begins wider than it is, it draws together slowly, or it would jump through an arm or a knee.
    sets = [(i, j, l, much, np.maximum(np.linalg.norm(P[j] - P[i], axis=1) - l, 0)) for i, j, l, much in sets]
    for step in range(steps):
        ease = max(1 - step / (steps * .55), 0) ** 1.5
        damp = .985 if step < steps * .7 else .93
        new = P + (P - Q) * damp + g * dt * dt * free[:, None]
        move = new - P
        far = np.linalg.norm(move, axis=1)
        new = P + move * np.minimum(1, .03 / np.maximum(far, 1e-9))[:, None]
        Q, P = P, np.where(free[:, None] > 0, new, P)
        for turn in range(9):
            for i, j, l, much, more in sets:
                d = P[j] - P[i]
                r = np.sqrt((d * d).sum(axis=1)) + 1e-9
                w = free[i] + free[j]
                k = (much * (r - l - more * ease) / r / np.maximum(w, 1))[:, None] * d
                P[i] += k * free[i][:, None]
                P[j] -= k * free[j][:, None]
            if turn % 3 == 2:                        # in between too, or a fold is pulled through an arm
                for s in solids:
                    d, n = s.at(P)
                    hit = (d < thick) & (free > 0)
                    P[hit] += n[hit] * (thick - d[hit])[:, None]
                    if turn == 8:
                        Q[hit] += (P[hit] - Q[hit]) * rub
        low = P[:, 1] < floor + .006
        P[low, 1] = floor + .006
        Q[low] += (P[low] - Q[low]) * .8
    return P.reshape(nv, nu, 3)


def ring_around(v, f, height, count, out=.012, tilt=(0, 0), only=None):
    """The outline of a skin at a height, as evenly spaced points, seen from above counterclockwise. tilt: how much higher the plane lies per metre to the right and to the front."""
    level = height + v[:, 0] * tilt[0] + v[:, 2] * tilt[1]
    d = v[:, 1] - level
    t = f if only is None else f[only[f].all(axis=1)]
    pts = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        p, q = t[:, a], t[:, b]
        s = d[p] * d[q] < 0
        w = (d[p[s]] / (d[p[s]] - d[q[s]]))[:, None]
        pts.append(v[p[s]] * (1 - w) + v[q[s]] * w)
    pts = np.concatenate(pts)
    c = pts.mean(axis=0)
    a = np.arange(count) * 2 * np.pi / count
    # As a belt lies: around the outermost points.
    ray = np.column_stack([np.cos(a), np.sin(a)])
    support = (pts[:, [0, 2]] - c[[0, 2]]) @ ray.T
    s = support.max(axis=0)
    r = np.min(s[None] / np.maximum(np.cos(a[:, None] - a[None]), .05), axis=1, where=np.cos(a[:, None] - a[None]) > .05, initial=9) + out
    x, z = c[0] + ray[:, 0] * r, c[2] + ray[:, 1] * r
    q = np.column_stack([x, height + x * tilt[0] + z * tilt[1], z])
    # Evenly spaced along it.
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))])
    at = np.linspace(0, l[-1], count, endpoint=False)
    q = np.vstack([q, q[:1]])
    return np.column_stack([np.interp(at, l, q[:, k]) for k in range(3)]), l[-1]


def skirt(v, f, solids, top, length, full=2.2, hem=1.25, flare=35, count=120, tilt=(0, 0), wind=(0, 0, 0), folds=15, seed=1, steps=240, only=None, floor=0.0):
    """A tube of cloth from a belt at the height `top`. full: how much more cloth the belt gathers than it is long, hem: how much wider the lower edge is than the gathered top."""
    rng = np.random.default_rng(seed)
    ring, around = ring_around(v, f, top, count, .014, tilt, only)
    nv = max(int(length / .022), 6)
    c = ring.mean(axis=0)
    out = ring - c
    out[:, 1] = 0
    out /= np.linalg.norm(out, axis=1)[:, None]
    a = np.arange(count) * 2 * np.pi / count
    wave = sum(np.sin(a * (folds + k) + rng.uniform(0, 6)) for k in (-3, 0, 2)) / 3
    s = np.arange(nv) * length / (nv - 1)
    lean = np.radians(flare)
    P = ring[None] + out[None] * (s[:, None] * np.sin(lean) * (1 + .10 * wave[None]))[..., None]
    P[..., 1] -= s[:, None] * np.cos(lean)
    P[..., 1] = np.maximum(P[..., 1], floor + .01 + .02 * rng.random(P.shape[:2]))
    across = around * full / count * np.linspace(1, hem, nv)
    pinned = np.zeros((nv, count), bool)
    pinned[0] = True
    return fall(P, across, length / (nv - 1), pinned, solids, True, steps, wind, floor=floor)


def tube_solid(P, bottom=True, top=True):
    """A closed tube of cloth as a filled body."""
    nv, nu = P.shape[:2]
    i = np.arange(nv * nu).reshape(nv, nu)
    r = np.roll(i, -1, axis=1)
    q = np.stack([i[:-1], i[1:], r[1:], r[:-1]], axis=-1).reshape(-1, 4)
    f = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    v = np.concatenate([P.reshape(-1, 3), P[0].mean(axis=0)[None], P[-1].mean(axis=0)[None]])
    a, b = nv * nu, nv * nu + 1
    f = np.concatenate([f, np.column_stack([np.full(nu, a), i[0], r[0]]), np.column_stack([np.full(nu, b), r[-1], i[-1]])])
    return v, f


def sheet_solid(P, thick=.02):
    """An open sheet of cloth with a thickness."""
    nv, nu = P.shape[:2]
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0)
    n = np.cross(du, dv)
    n /= np.maximum(np.linalg.norm(n, axis=-1), 1e-9)[..., None]
    v = np.concatenate([(P + n * thick / 2).reshape(-1, 3), (P - n * thick / 2).reshape(-1, 3)])
    i = np.arange(nv * nu).reshape(nv, nu)
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], axis=-1).reshape(-1, 4)
    k = nv * nu
    rim = np.concatenate([i[0], i[1:, -1], i[-1, ::-1][1:], i[::-1, 0][1:]])
    a, b = rim[:-1], rim[1:]
    s = np.stack([a, b, b + k, a + k], axis=-1)
    q = np.concatenate([q[:, ::-1], q + k, s])
    return v, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])


# --- Things ----------------------------------------------------------------------------------------------------------------------------------

def rod(a, b, r0, r1=None, n=8):
    a, b = np.array(a, float), np.array(b, float)
    r1 = r0 if r1 is None else r1
    d = unit(b - a)
    u = unit(np.cross(d, X if abs(d[0]) < .8 else Z))
    w = np.cross(d, u)
    t = np.arange(n) * 2 * np.pi / n
    c = np.cos(t)[:, None] * u + np.sin(t)[:, None] * w
    v = np.concatenate([a + c * r0, b + c * r1, a[None], b[None]])
    i = np.arange(n)
    j = (i + 1) % n
    return v, np.concatenate([np.column_stack([i, j, j + n]), np.column_stack([i, j + n, i + n]), np.column_stack([np.full(n, 2 * n), j, i]), np.column_stack([np.full(n, 2 * n + 1), i + n, j + n])])


def blob(at, size, turn=np.eye(3), n=10, rough=0.0, seed=0, strands=0.0, many=13):
    """An ellipsoid. strands: how deep the locks of hair are that run from its top down."""
    n = 30 if strands else n
    a, b = np.linspace(0, np.pi, n), np.arange(2 * n) * np.pi / n
    s = np.stack([np.outer(np.sin(a), np.cos(b)), np.outer(np.cos(a), np.ones(2 * n)), np.outer(np.sin(a), np.sin(b))], axis=-1)
    if rough:
        rng = np.random.default_rng(seed)
        k = rng.normal(size=(7, 3)) * 5
        s = s * (1 + rough * np.sin(s @ k.T + rng.uniform(0, 6, 7)).mean(axis=-1) * 2)[..., None]
    if strands:
        wave = 1.1 * np.sin(a * 5 + seed)[:, None] + .5 * np.sin(b * 3 + seed)[None]
        s = s * (1 + strands * (np.abs(np.sin(b[None] * many / 2 + wave)) - .5) * np.sin(a)[:, None] ** .5)[..., None]
    v = (s * np.array(size)).reshape(-1, 3) @ np.asarray(turn).T + at
    i = np.arange(n * 2 * n).reshape(n, 2 * n)
    r = np.roll(i, -1, axis=1)
    q = np.stack([i[:-1], r[:-1], r[1:], i[1:]], axis=-1).reshape(-1, 4)
    return v, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])


def slab_(at, size, turn=np.eye(3)):
    """A box."""
    s = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * np.array(size) / 2
    q = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
    return s @ np.asarray(turn).T + at, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])


def path_rod(points, radii, n=8):
    """A tube through points."""
    out = [rod(a, b, r, s, n) for a, b, r, s in zip(points[:-1], points[1:], radii[:-1], radii[1:])]
    return joined(out + [blob(p, (r, r, r), n=6) for p, r in zip(points[1:-1], radii[1:-1])])


def joined(parts):
    v, f, k = [], [], 0
    for a, b in parts:
        v.append(a)
        f.append(np.asarray(b) + k)
        k += len(a)
    return np.concatenate(v), np.concatenate(f)


def wing(at, out, up, span=1.25, n=12):
    """Three rows of feathers on an arm that bends. out: the way it opens, up: the way its tip points."""
    out, up = unit(out), unit(up)
    face = unit(np.cross(out, up))
    bend = [(0, 0), (.20, .26), (.42, .52), (.60, .62), (.80, .60)]
    arm = np.array([at + (out * a + up * b) * span for a, b in bend])
    l = np.linspace(0, 1, len(arm))
    on = lambda t: np.array([np.interp(t, l, arm[:, k]) for k in range(3)])
    parts = [path_rod(list(arm), [.07, .075, .065, .05, .03])]
    # What the feathers cover, as one sheet, so that no light falls through between them.
    tip = lambda t, long: on(t) + unit(-up * (1.0 - .72 * t ** 1.6) + out * (.10 + .80 * t ** 1.4)) * long * span * (.50 + .55 * math.sin(math.pi * min(t * .62 + .12, 1)))
    t = np.linspace(0, 1, 24)
    P = np.stack([[on(a) for a in t], [on(a) * .45 + tip(a, .62) * .55 for a in t], [tip(a, .56) for a in t]])
    parts.append(sheet_solid(P, .024))
    for row, (count, long, wide, lift) in enumerate(((n + 4, .72, .058, 0), (n + 2, .46, .052, .020), (n, .24, .046, .040))):
        for i in range(count):
            a = (i + .5 * (row % 2)) / (count - .5)
            root, end = on(a), tip(a, long)
            d, size = unit(end - root), np.linalg.norm(end - root)
            R = np.column_stack([np.cross(d, face), d, face])
            for side in (-1, 1):
                parts.append(blob(root + d * size * .5 + face * side * lift, (wide * span * (.75 + .3 * a), size * .54, .018), R, 7))
    return joined(parts)


# --- One figure ------------------------------------------------------------------------------------------------------------------------------

def normals(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    n = np.cross(b - a, c - a)
    out = np.zeros_like(v)
    for k in range(3):
        np.add.at(out, f[:, k], n)
    return out / np.maximum(np.linalg.norm(out, axis=1), 1e-12)[:, None]


def carve(name, s, triangles=4500, voxel=.006):
    """A line of FIGURES as one closed skin."""
    v, H, G, h = posed(s["body"], s["pose"])
    used = np.unique(RIG.body)
    down = v[used, 1].min() - s.get("lift", 0)
    v[:, 1] -= down
    H = {k: p - [0, down, 0] for k, p in H.items()}
    mount = None
    if s.get("horse"):
        import sculpt_animals as A
        beast, place, _ = A.horse(sys.modules[__name__], s["horse"])
        mount = joined(beast)
        seat = place("loin", s.get("saddle", (2.0, 12.45, 0)))
        seat[0] = 0
        move = seat + [0, .085, 0] - (H["upperleg01.L"] + H["upperleg01.R"]) / 2
        v += move
        H = {k: p + move for k, p in H.items()}
    n = normals(v, RIG.body)
    part = np.array([""] * len(v), object)
    best = np.zeros(len(v))
    for k, w in RIG.weights.items():
        for i, much in w:
            if much > best[int(i)]:
                best[int(i)], part[int(i)] = much, k
    starts = lambda *names: np.array([p.startswith(names) for p in part])
    trunk = starts("spine", "clavicle", "shoulder", "breast", "root", "pelvis", "neck01")
    legs = starts("upperleg", "lowerleg", "root", "pelvis")
    arms = starts("upperarm")
    not_arms = ~starts("upperarm", "lowerarm", "wrist", "metacarpal", "finger")
    solid = [Solid(v, RIG.body, .02)]
    seats = s.get("seat", [])
    for box_ in seats:
        solid.append(Solid(*box_, .03))
    parts = []
    if mount:
        solid.append(Solid(*mount, .04))
        parts.append(mount)
        if s.get("cloth", True):                     # a saddle cloth
            hv, hf = mount
            c = place("loin", (2.0, 11.5, 0))
            m = hv.copy()
            nn = normals(hv, hf)
            on = (np.abs(hv[:, 2] - c[2]) < s.get("cloth_long", .36)) & (hv[:, 1] > c[1] - s.get("cloth_low", .33)) & (hv[:, 1] < c[1] + .4)
            t = hf[on[hf].all(axis=1)]
            m += nn * .022
            i = np.unique(t)
            k = np.full(len(hv), -1)
            k[i] = np.arange(len(i))
            parts.append((np.vstack([m[i], hv[i] - nn[i] * .03]), np.vstack([k[t], k[t][:, ::-1] + len(i)])))
    skin = v.copy()
    rng = np.random.default_rng(len(name) * 7 + 1)
    # A shirt or a chiton: the skin itself, a little further out, with folds.
    for where, out, deep in s.get("cover", ()):
        on = {"trunk": trunk, "legs": legs, "arms": arms, "fore": starts("lowerarm"), "boots": starts("lowerleg", "foot", "toe")}[where] & np.isin(np.arange(len(v)), used)
        k = rng.normal(size=(5, 3)) * [22, 7, 22]
        fold = np.sin(v @ k.T + rng.uniform(0, 6, 5)).mean(axis=1)
        skin[on] += n[on] * (out + deep * fold[on])[:, None]
    parts.append((skin, RIG.body))
    for g in s.get("skirts", ()):
        g = dict(g)
        g["top"] = (g["top"] if not isinstance(g["top"], str) else H[g["top"]][1]) + g.pop("up", 0)
        parts.append(tube_solid(skirt(v, RIG.body, solid, only=not_arms, **g)))
    for g in s.get("blouse", ()):                    # from the armpits to the belt, with more cloth than there is room for
        lo, hi, much = g["low"], g["high"], g.get("much", 1.25)
        count, nv = 110, 22
        a, la = ring_around(v, RIG.body, hi, count, .02, only=not_arms)
        b, lb = ring_around(v, RIG.body, lo, count, .014, only=not_arms)
        t = np.linspace(0, 1, nv)[:, None, None]
        P = a * (1 - t) + b * t
        c = P.mean(axis=1, keepdims=True)
        w = np.sin(np.arange(count) * 2 * np.pi / count * 13 + 2 * np.sin(np.arange(count) * .11))
        P += (P - c) * (np.sin(t * np.pi) * (.10 + .05 * w[None, :, None]))
        pin = np.zeros((nv, count), bool)
        pin[0] = pin[-1] = True
        parts.append(tube_solid(fall(P, max(la, lb) * g.get("full", 1.5) / count, (hi - lo) * much / (nv - 1), pin, solid, True, 160)))
    for g in s.get("cloaks", ()):                    # hangs from a line of points on the body
        line = np.array([p if not isinstance(p, tuple) else H[p[0]] + np.array(p[1]) for p in g["line"]], float)
        l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        count, long = g.get("count", 70), g["long"]
        top = np.column_stack([np.interp(np.linspace(0, l[-1], count), l, line[:, k]) for k in range(3)])
        nv = int(long / .024)
        way = unit(g.get("way", (0, -.75, -.65)))
        t = np.arange(nv)[:, None, None] * long / (nv - 1)
        w = np.sin(np.arange(count) * g.get("folds", .62) + 1.3 * np.sin(np.arange(count) * .17))
        P = top[None] + way * t + np.array(g.get("puff", (0, 0, -1))) * (.05 * w[None, :, None] * np.minimum(t * 3, 1))
        P[..., 1] = np.maximum(P[..., 1], .012)
        pin = np.zeros((nv, count), bool)
        pin[0] = True
        more = np.linspace(g.get("full", 1.5), g.get("full", 1.5) * g.get("hem", 1.3), nv)
        parts.append(sheet_solid(fall(P, l[-1] * more / (count - 1), long / (nv - 1), pin, solid, False, g.get("steps", 220), g.get("wind", (0, 0, 0))), g.get("thick", .022)))
    for g in s.get("drapes", ()):                    # a sheet dropped on the body
        w, d = g["size"]
        c = H[g["at"][0]] + np.array(g["at"][1])
        R = about(Y, g.get("turn", 0)) @ about(Z, g.get("slope", 0))
        nv, nu = int(d / .026), int(w / .026)
        a, b = np.meshgrid(np.linspace(-w / 2, w / 2, nu), np.linspace(-d / 2, d / 2, nv))
        P = c + np.stack([a, np.zeros_like(a), b], axis=-1) @ R.T
        rough = np.sin(a * 23 + np.sin(b * 9)) * .03 + np.sin(b * 17 + a * 8) * .02
        P[..., 1] += rough
        tight = g.get("tight", .82)                  # drawn together, so that it lies in folds
        P[..., 0] = c[0] + (P[..., 0] - c[0]) * tight
        parts.append(sheet_solid(fall(P, w / (nu - 1), d / (nv - 1), np.zeros((nv, nu), bool), solid, False, g.get("steps", 200), rub=.9), .024))
    head = G["head"]
    at = lambda bone, x=0, y=0, z=0: H[bone] + G[bone] @ np.array([x, y, z], float)
    tree = BVHTree.FromPolygons(v.tolist(), RIG.body.tolist())
    for style in s.get("hair", "").split():
        parts += grown(tree, H["head"], head, style, len(name))
    ctx = dict(H=H, G=G, at=at, v=v, n=n, head=head, tree=tree, place=place if mount else None, C=sys.modules[__name__])
    for thing in s.get("things", ()):
        parts.append(thing(ctx))
    if s.get("base", True) and not s.get("lift") and not mount:
        foot = v[used][v[used, 1] < .08]
        parts.append(blob([foot[:, 0].mean(), .0, foot[:, 2].mean()], (np.ptp(foot[:, 0]) / 2 + .12, .05, np.ptp(foot[:, 2]) / 2 + .10), n=12))
    V, F = joined(parts)
    dear = [(H["head"] + head @ [0, .035, .05], .13, .15)] + [(H["finger3-1." + e], .11, .5) for e in "LR"]
    if mount:
        dear.append((place("head", (-4.4, 18, 0)), .4, .4))
    V, F = skin_of(V, F, voxel * s.get("grain", 1.4 if mount else 1), triangles * s.get("fine", 2.6 if mount else 1), dear + s.get("dear", []))
    joints = np.array([at("wrist.R"), at("wrist.L"), at("head"), at("finger3-1.R"), at("finger3-1.L")])
    print("%-14s %5d triangles, %.2f m high" % (name, len(F), np.ptp(V[:, 1])))
    return V, F, joints


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def grown(tree, at, R, style, seed=0):
    """Hair, a beard or a wig: the skin of the head itself, pushed out where they grow, with its locks. Measured from the joint of the head: x to the side, y up (eyes .04, crown .135, chin -.06), z forward (forehead .10)."""
    rng = np.random.default_rng(seed + len(style))
    na, nb = 90, 150
    a, b = np.linspace(.02, np.pi - .02, na), np.arange(nb) * 2 * np.pi / nb
    c = np.array([0, .045, .015])
    d = np.stack([np.outer(np.sin(a), np.sin(b)), np.outer(np.cos(a), np.ones(nb)), np.outer(np.sin(a), np.cos(b))], axis=-1).reshape(-1, 3)
    r = np.empty(len(d))
    centre = at + R @ c
    for i, q in enumerate(d @ R.T):
        hit = tree.ray_cast(Vector(centre + q * .35), Vector(-q), .35)[0]
        r[i] = .08 if hit is None else np.linalg.norm(np.array(hit) - centre)
        if r[i] > .135:                              # it met a shoulder: the neck counts
            hit = tree.ray_cast(Vector(centre), Vector(q), .16)[0]
            r[i] = .06 if hit is None else np.linalg.norm(np.array(hit) - centre) - .01
    p = c + d * r[:, None]
    x, y, z = p.T
    # How far down it grows: above the forehead, before and behind the ears, down to the neck.
    line = np.interp(z, [-.06, -.03, .015, .035, .055, .075, .10], [-.055, -.04, .035, .035, .07, .088, .096])
    grows = smooth(y - line, -.002, .012)
    angle, high = np.arctan2(x, z), y
    lock = lambda n, bend: np.abs(np.sin(angle * n / 2 + bend)) ** .7
    more = []
    if style == "short":                             # locks combed from the crown
        out = grows * (.010 + .010 * lock(17, 9 * np.sin(high * 38)))
    elif style == "curls":
        k = rng.normal(size=(6, 3))
        k = k / np.linalg.norm(k, axis=1)[:, None] * 190
        out = grows * (.012 + .016 * np.clip(np.sin(p @ k.T + rng.uniform(0, 6, 6)).mean(axis=1) * 2, -.6, 1))
    elif style in ("bun", "long", "wreath"):         # parted in the middle, drawn back over the ears
        wave = np.arctan2(np.abs(x), y - .02)
        out = smooth(y - np.minimum(line, np.interp(z, [-.05, .04, .07], [-.03, .0, .2])), -.002, .012) * (.010 + .012 * np.abs(np.sin(wave * 9 + z * 60)) ** .7 + .008 * smooth(np.abs(x), .0, .05))
        out *= 1 - .5 * np.exp(-(x / .006) ** 2) * (z > .02)
        if style != "long":
            more.append(blob(at + R @ [0, .035, -.095], (.043, .043, .045), R @ about(X, 90), 9, 0, 4, .25, 9))
        else:
            for i in range(9):
                e = (i - 4) * .021
                more.append(path_rod([at + R @ [e, .03, -.06 + abs(e) * .3], at + R @ [e * 1.35, -.10, -.085 + abs(e) * .3], at + R @ [e * 1.6, -.22, -.08 + .015 * (i % 2)], at + R @ [e * 1.5, -.30, -.075]], [.026, .026, .022, .008]))
        if style == "wreath":                        # leaves of laurel
            for i in range(40):
                t = (i // 2 + .5) * np.pi / 10
                q = np.array([math.sin(t) * .083, .075 + .035 * math.cos(t), .02 + math.cos(t) * .10])
                more.append(blob(at + R @ (q + [0, .012 * (-1) ** i, 0]), (.008, .024, .014), R @ about(Y, math.degrees(t)) @ about(Z, 0) @ about(X, 30 * (-1) ** i), 6))
    elif style == "wig":                             # powdered: smooth on top, rolls beside the ears, a tail
        out = grows * (.014 + .004 * lock(30, 3 * np.sin(high * 30)))
        for e in (-1, 1):
            for i in range(3):
                more.append(rod(at + R @ [e * .088, .052 - i * .027, -.045], at + R @ [e * .096, .052 - i * .027, .025], .0145))
        more.append(path_rod([at + R @ q for q in ([0, -.01, -.075], [0, -.10, -.085], [0, -.20, -.08])], [.026, .022, .010]))
    elif style == "allonge":                         # the great wig of 1700, in curls down over the shoulders
        out = grows * (.030 + .012 * lock(15, 12 * np.sin(high * 30)))
        for i in range(44):
            t = -2.5 + (i % 11) * .5
            q = np.array([math.sin(t) * .10, -.01 - (i // 11) * .062, -math.cos(t) * .10 - .005])
            if q[2] < .06 or abs(q[0]) > .085:
                more.append(blob(at + R @ q, (.034, .046, .034), R, 7, .15, i))
    elif style in ("beard", "goatee", "whiskers"):
        low = np.interp(np.abs(x), [0, .02, .032, .05, .075, .09], [-.038, -.036, -.018, .0, .045, .06])
        on = smooth(low - y, -.004, .008) * smooth(z, .0, .03) * smooth(y, -.085, -.07)
        lip = np.exp(-((y + .010 + .30 * np.abs(x)) / .007) ** 2) * (np.abs(x) < .038) * (z > .06)
        if style == "goatee":
            on *= np.abs(x) < .03
        if style == "whiskers":
            on *= smooth(np.abs(x), .025, .04)
        out = on * (.010 + .010 * np.abs(np.sin(x * 210 + 5 * np.sin(y * 60)))) + lip * .012
        grows = np.maximum(on, lip)
        if style == "beard":
            for i in range(11):
                e = (i - 5) * .011
                long = .085 - 6 * e * e
                more.append(path_rod([at + R @ [e, -.052, .088 - 6 * e * e], at + R @ [e * 1.2, -.052 - long * .55, .098 - 5 * e * e + .006 * (i % 2)], at + R @ [e * .9, -.052 - long, .088 - 3 * e * e]], [.0095, .009, .003]))
    elif style == "moustache":
        out = np.exp(-((y + .012 + .30 * np.abs(x)) / .008) ** 2) * (np.abs(x) < .05) * (z > .05) * .016
        grows = out / .016
    else:
        raise KeyError(style)
    if style not in ("beard", "goatee", "whiskers", "moustache"):
        grows = np.maximum(grows, out > .004)
    r = r + np.where(grows > .02, out, 0) - .012 * (1 - smooth(grows, 0, .3))
    q = (centre + (d * r[:, None]) @ R.T)
    i = np.arange(na * nb).reshape(na, nb)
    j = np.roll(i, -1, axis=1)
    quad = np.stack([i[:-1], i[1:], j[1:], j[:-1]], axis=-1).reshape(-1, 4)
    q = np.concatenate([q, q[i[0]].mean(axis=0)[None], q[i[-1]].mean(axis=0)[None]])
    f = np.concatenate([quad[:, [0, 1, 2]], quad[:, [0, 2, 3]], np.column_stack([np.full(nb, na * nb), i[0], j[0]]), np.column_stack([np.full(nb, na * nb + 1), j[-1], i[-1]])])
    return [(q, f)] + more


def mesh_of(V, F, name="m"):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], np.asarray(F).tolist())
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def skin_of(V, F, voxel, triangles, dear=(), even=1):
    """One skin around everything. dear: (place, how far around it, what a small triangle there costs: 1 as elsewhere, less keeps more of them)."""
    ob = mesh_of(V, F)
    m = ob.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size, m.adaptivity = "VOXEL", voxel, 0
    m = ob.modifiers.new("s", "SMOOTH")
    m.factor, m.iterations = .3, even
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    ob = bpy.data.objects.new("m", me)
    bpy.context.scene.collection.objects.link(ob)
    many = len(me.polygons) * 2
    m = ob.modifiers.new("d", "DECIMATE")
    if dear:
        q = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", q)
        q = q.reshape(-1, 3)
        w = np.ones(len(q))
        for p, r, much in dear:
            w = np.minimum(w, much + (1 - much) * np.clip(np.linalg.norm(q - p, axis=1) / r - .8, 0, .4) / .4)
        g = ob.vertex_groups.new(name="g")
        for much in np.unique(np.round(w, 1)):
            g.add(np.flatnonzero(np.round(w, 1) == much).tolist(), float(much), "REPLACE")
        m.vertex_group, m.vertex_group_factor = "g", 1.0
    m.ratio = min(1, triangles / max(many, 1))
    m.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", v)
    t = np.empty(len(me.loop_triangles) * 3, int)
    me.loop_triangles.foreach_get("vertices", t)
    bpy.data.objects.remove(ob)
    return v.reshape(-1, 3), t.reshape(-1, 3)


def lighter(V, F, triangles):
    """The same for a house front, where it stands high up and often."""
    ob = mesh_of(V, F)
    m = ob.modifiers.new("d", "DECIMATE")
    m.ratio, m.use_collapse_triangulate = min(1, triangles / len(F)), True
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    me.calc_loop_triangles()
    v, t = np.empty(len(me.vertices) * 3), np.empty(len(me.loop_triangles) * 3, int)
    me.vertices.foreach_get("co", v)
    me.loop_triangles.foreach_get("vertices", t)
    bpy.data.objects.remove(ob)
    return v.reshape(-1, 3), t.reshape(-1, 3)


sys.path.insert(0, HERE)
from sculptures import FIGURES                       # noqa: E402  the lines themselves


def sheet(path, found, close=False):
    """A picture of figures side by side, from the front and from a quarter. close: only their heads."""
    sc = bpy.context.scene
    x, y, wide, tall = 0.0, 0.0, 0.0, 0.0
    for name, (V, F) in found.items():
        if x > 8.5:
            x, y, tall = 0.0, y - tall - .25, 0.0
        tall = max(tall, V[:, 1].max())
        if close:
            top = V[:, 1].max()
            V = (V - [0, top - .5, 0]) * 1.0
            F = F[(V[F][..., 1] > 0).all(axis=1)]
            V, F = V[np.unique(F)], np.unique(F, return_inverse=True)[1].reshape(-1, 3)
            found = {**found, name: (V, F)}
        for k, turn in enumerate((0, 55)):
            R = about(Y, turn)
            P = V @ R.T
            w = np.ptp(P[:, 0])
            P = P - [P[:, 0].min(), 0, 0] + [x, 0, 0]
            x += w + .15
            ob = mesh_of(P[:, [0, 2, 1]] * [1, -1, 1] + [0, 0, y], F)
            ob.data.shade_smooth()
        x += .25
        wide = max(wide, x)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    sc.collection.objects.link(cam)
    top = max(V[:, 1].max() for V, _ in found.values()) + .1
    high = top - y + .1
    cam.data.type, cam.data.ortho_scale = "ORTHO", max(wide, high)
    cam.location, cam.rotation_euler = (wide / 2 - .1, -20, (top + y - .1) / 2), (math.pi / 2, 0, 0)
    sc.camera = cam
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.show_cavity, sh.cavity_type, sh.show_shadows = "STUDIO", True, "BOTH", True
    sh.color_type, sh.single_color = "SINGLE", (.72, .70, .66)
    sc.render.resolution_x, sc.render.resolution_y = 2000, max(int(2000 * high / wide), 100)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    """Each figure gets a file of its own in raw/sculpt/out, and the last one to finish joins them all. With several names, up to JOBS copies of Blender work side by side."""
    global RIG
    words = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    picture = words.pop(words.index("--sheet") + 1) if "--sheet" in words else None
    close, alone = "--close" in words, "--alone" in words
    words = [w for w in words if not w.startswith("--")]
    names = [k for k in FIGURES if not words or "all" in words or k in words]
    done = os.path.join(RAW, "out")
    os.makedirs(done, exist_ok=True)
    if len(names) > 1 and not alone:
        jobs = int(os.environ.get("JOBS", 4))
        run = [subprocess.Popen([bpy.app.binary_path, "--background", "--python", os.path.abspath(__file__), "--", *names[i::jobs], "--alone"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for i in range(min(jobs, len(names)))]
        for p in run:
            for line in p.communicate()[0].splitlines():
                if line.strip() and not line.startswith(("Blender", "Fra", "Saved")):
                    print(line)
            if p.returncode:
                sys.exit("one of them failed")
    else:
        RIG = Rig()
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob)
        for k in names:
            s = FIGURES[k]
            V, F, J = s(sys.modules[__name__]) if callable(s) else carve(k, s)
            v, f = lighter(V, F, len(F) * .24)
            np.savez(os.path.join(done, k + ".npz"), v=np.round(V * 1000).astype(np.int16), f=F.astype(np.uint16), w=np.round(v * 1000).astype(np.int16), g=f.astype(np.uint16), j=J.astype(np.float32))
        if alone:
            return
    data = {}
    for k in sorted(FIGURES):
        path = os.path.join(done, k + ".npz")
        if os.path.exists(path):
            with np.load(path) as q:
                data.update({k + "/" + part: q[part] for part in "vfwgj"})
        else:
            print("not carved yet:", k)
    np.savez_compressed(OUT, **data)
    if picture:
        names = [k for k in words if k in data or k + "/v" in data] or names
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob)
        sheet(picture, {k: (data[k + "/v"] / 1000, data[k + "/f"].astype(int)) for k in names}, close)


if __name__ == "__main__":
    main()
