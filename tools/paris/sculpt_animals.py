"""Horses and lions for sculptor.py. The horse is Poly Haven's rearing horse (CC0), whose joints are read off its side view and bent into other poses. The lion wears Poly Haven's lion head (CC0) on a body of its own."""
import json
import math
import os
import subprocess

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw", "sculpt", "polyhaven")
HAVEN = "https://dl.polyhaven.org/file/ph-assets/Models/gltf/1k/"

# Centimetres in the model: x to the horse's tail, y up. z is looked up beside each place.
SPINE = dict(tail=(6.2, 9.0), rump=(4.8, 8.9), loin=(3.0, 10.1), chest=(.2, 12.0), neck=(-1.2, 14.4), nape=(-1.3, 17.0), poll=(-2.7, 18.9), nose=(-5.6, 17.3))
LEGS = {("fore", 1): ((-1.2, 13.4), (-3.0, 12.7), (-5.7, 13.6), (-6.85, 11.5), (-6.7, 10.0)), ("fore", -1): ((-1.2, 13.4), (-3.2, 12.6), (-5.7, 14.8), (-7.75, 13.4), (-8.2, 12.2)),
    ("hind", 1): ((3.9, 9.2), (2.1, 7.6), (3.4, 4.9), (1.75, 3.1), (.75, 2.1)), ("hind", -1): ((3.9, 9.2), (2.2, 7.4), (2.7, 4.7), (.05, 3.4), (-.8, 2.3))}
TAIL = ((6.2, 9.0), (7.2, 7.4), (7.5, 5.3), (6.3, 3.4), (3.4, 2.5))
WIDE = dict(rump=2.4, loin=2.2, chest=2.5, neck=2.1, nape=1.5, head=1.25, fore=(1.3, .75, .45, .5), hind=(1.7, .85, .5, .55), tail=(.55, .8, 1.3, 1.5))
SCALE = .135                                         # metres per centimetre: 1.6 m at the withers


def gltf(name):
    """Points and triangles of a model without its materials."""
    os.makedirs(RAW, exist_ok=True)
    path = os.path.join(RAW, name + ".gltf")
    if not os.path.exists(path):
        subprocess.run(["curl", "-s", "-f", "-A", "asset-check/1.0", HAVEN + "%s/%s_1k.gltf" % (name, name), "-o", path], check=True)
        subprocess.run(["curl", "-s", "-f", "-A", "asset-check/1.0", HAVEN + "%s/%s.bin" % (name, name), "-o", os.path.join(RAW, name + ".bin")], check=True)
    g = json.load(open(path))
    data = open(os.path.join(RAW, os.path.basename(g["buffers"][0]["uri"])), "rb").read()

    def read(i):
        a = g["accessors"][i]
        b = g["bufferViews"][a["bufferView"]]
        kind = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a["componentType"]]
        k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        return np.frombuffer(data, kind, a["count"] * k, b.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    p = g["meshes"][0]["primitives"][0]
    v, f = read(p["attributes"]["POSITION"]).astype(float) * 100, read(p["indices"]).reshape(-1, 3).astype(int)
    u, i = np.unique(np.round(v, 3), axis=0, return_inverse=True)
    f = i.ravel()[f]
    return u, f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]


def without(v, f, gone):
    """Takes points away and closes the holes."""
    keep = np.flatnonzero(~gone)
    new = np.full(len(v), -1)
    new[keep] = np.arange(len(keep))
    v, f = v[keep], new[f[~gone[f].any(axis=1)]]
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    e = e[~np.isin(e[:, 0] * len(v) + e[:, 1], e[:, 1] * len(v) + e[:, 0])]
    after = {}
    for a, b in e:
        after.setdefault(a, []).append(b)
    more, caps = [], []
    while after:
        a = next(iter(after))
        ring = [a]
        while ring[-1] in after:
            b = after[ring[-1]].pop()
            if not after[ring[-1]]:
                after.pop(ring[-1])
            ring.append(b)
            if b == a:
                break
        c = len(v) + len(more)
        more.append(v[ring].mean(axis=0))
        caps += [(b, a, c) for a, b in zip(ring[:-1], ring[1:])]
    return np.vstack([v, *more]), np.vstack([f, *caps])


class Horse:
    def __init__(self, C):
        v, f = gltf("horse_statue_01")
        # The base: its smaller piece, and what lies as low as its upper side, away from the hooves.
        z = {k: self._side(v, p, k[1]) for k, p in LEGS.items()}
        tail = self._along(v, TAIL)
        low = v[:, 1] < 2.35
        for k in (("hind", 1), ("hind", -1)):
            a = np.column_stack([np.array(LEGS[k])[3:], z[k][3:]])
            low &= self._far(v, a[0], a[1])[0] > .75
        rope = np.min([self._far(v, a, b)[0] for a, b in zip(tail[:-1], tail[1:])], axis=0)
        low &= ~((v[:, 0] > 1) & (v[:, 2] > 0) & (v[:, 1] > 1.75) & (rope < 1.9) & (v[:, 1] > 2.0))
        v, f = without(v, f, low | (v[:, 1] < 1.25))
        self.v, self.f = v, f
        s = {k: np.array([*p, self._middle(v, p) if k != "nose" else 0.0]) for k, p in SPINE.items()}
        near = np.linalg.norm(v[:, :2] - SPINE["nose"], axis=1) < .8
        s["nose"][2] = v[near, 2].mean()
        self.bones = [("rump", None, s["tail"], s["loin"], WIDE["rump"]), ("loin", "rump", s["loin"], s["chest"], WIDE["loin"]), ("chest", "loin", s["chest"], s["neck"], WIDE["chest"]),
            ("neck", "chest", s["neck"], s["nape"], WIDE["neck"]), ("nape", "neck", s["nape"], s["poll"], WIDE["nape"]), ("head", "nape", s["poll"], s["nose"], WIDE["head"])]
        for (kind, side), p in LEGS.items():
            q = np.column_stack([np.array(p), z[kind, side]])
            q[0, 2] = side * .9
            for i in range(4):
                self.bones.append(("%s%d%+d" % (kind, i, side), "%s%d%+d" % (kind, i - 1, side) if i else ("chest" if kind == "fore" else "rump"), q[i], q[i + 1], WIDE[kind][i]))
        for i in range(4):
            self.bones.append(("tail%d" % i, "tail%d" % (i - 1) if i else "rump", tail[i], tail[i + 1], WIDE["tail"][i]))
        d = np.empty((len(v), len(self.bones)))
        for i, (name, _, a, b, r) in enumerate(self.bones):
            d[:, i] = self._far(v, a, b)[0] / r
            if name.startswith(("fore", "hind")):
                side = 1 if "+" in name else -1
                d[:, i] += np.clip(-v[:, 2] * side - .1, 0, None) * 4
                d[:, i] += 9 * (v[:, 0] > 6.3)
            if name.startswith("tail"):
                d[:, i] += 9 * ((v[:, 2] < -.6) | ((v[:, 0] < 6.0) & (v[:, 1] > 6.2)) | (v[:, 0] < .3))
            if name in ("head", "nape"):             # the mane goes with the neck
                d[:, i] += 9 * (v[:, 0] > (.6 if name == "nape" else -1.6))
        self.which = np.argmin(d, axis=1)
        W = np.eye(len(self.bones))[self.which]
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
        n = np.bincount(e[:, 0], minlength=len(v)) + np.bincount(e[:, 1], minlength=len(v))
        thin = np.array([b[4] < 1 for b in self.bones])[self.which]
        for turn in range(26):
            q = np.zeros_like(W)
            np.add.at(q, e[:, 0], W[e[:, 1]])
            np.add.at(q, e[:, 1], W[e[:, 0]])
            q = .5 * W + .5 * q / np.maximum(n, 1)[:, None]
            W = np.where((thin & (turn > 4))[:, None], W, q)
        self.w = W / W.sum(axis=1, keepdims=True)
        # Its forelegs are a little short once it stands on all fours.
        index = {b[0]: i for i, b in enumerate(self.bones)}
        for side in ("+1", "-1"):
            for part, much in ((1, .45), (2, .35)):
                i = index["fore%d%s" % (part, side)]
                name, parent, a, b, r = self.bones[i]
                way = (b - a) / np.linalg.norm(b - a) * much
                t = np.clip((v - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
                below = [index["fore%d%s" % (k, side)] for k in range(part + 1, 4)]
                v += (self.w[:, i] * t + self.w[:, below].sum(axis=1))[:, None] * way
                self.bones[i] = (name, parent, a, b + way, r)
                for k in below:
                    q = self.bones[k]
                    self.bones[k] = (q[0], q[1], q[2] + way, q[3] + way, q[4])
        # How far a point of the mane stands off the neck.
        path = np.array([s["chest"] + [0, 1.5, 0], s["neck"], s["nape"], s["poll"], s["nose"]])
        far = [self._far(v, a, b) for a, b in zip(path[:-1], path[1:])]
        k = np.argmin([q[0] for q in far], axis=0)
        self.foot, self.off = np.array([q[1] for q in far])[k, np.arange(len(v))], np.array([q[0] for q in far])[k, np.arange(len(v))]
        name = np.array([b[0] for b in self.bones])[self.which]
        self.mane = np.isin(name, ["neck", "nape", "head"]) & (v[:, 0] > -4.9) & (v[:, 1] > 15)
        self.name = name

    @staticmethod
    def _far(v, a, b):
        """The distance of points from a line between two places, and the nearest places on it."""
        d = b - a
        t = np.clip((v - a) @ d / (d @ d), 0, 1)
        q = a + t[:, None] * d
        return np.linalg.norm(v - q, axis=1), q

    @staticmethod
    def _middle(v, p):
        q = v[np.linalg.norm(v[:, :2] - p, axis=1) < 1.0, 2]
        return (q.min() + q.max()) / 2 if len(q) else 0.0

    @staticmethod
    def _side(v, places, side):
        out = []
        for i, p in enumerate(places):
            q = v[(np.linalg.norm(v[:, :2] - p, axis=1) < (.9 if i < 2 else .55)) & (v[:, 2] * side > .4) & (v[:, 2] * side < 3.2), 2]
            out.append(np.median(q) if len(q) else side * 1.6)
        return np.array(out)

    @staticmethod
    def _along(v, places):
        out = []
        for p in places:
            q = v[(np.linalg.norm(v[:, :2] - p, axis=1) < .8) & (v[:, 2] > -.7), 2]
            out.append([*p, q.mean() if len(q) else 1.0])
        return np.array(out)

    def bent(self, C, pose):
        """The skin in a pose, standing on the ground and looking along z, in metres. Returns also the way from the model to it for points beside a bone."""
        G, H = {}, {}
        for name, parent, a, b, r in self.bones:
            if name in pose:
                want = pose[name]
                if np.ndim(want):                    # a direction: forward, up, and to its own side
                    s = -1 if name.endswith("-1") else 1
                    d = np.array([-want[0], want[1], (want[2] if len(want) > 2 else 0) * s], float)
                    R = C.onto(b - a, d)
                else:                                # degrees by which it turns up behind
                    R = C.about(C.Z, want)
                if name in ("nape", "head", "neck") and "look" in pose:
                    R = C.about(C.Y, pose["look"] * {"neck": .3, "nape": .65, "head": 1}[name]) @ R
            else:
                R = G[parent] if parent else np.eye(3)
            G[name] = R
            H[name] = a if parent is None else G[parent] @ (a - self.at[parent]) + H[parent]
            self.at[name] = a
        v = self.v.copy()
        if pose.get("calm", 1):
            flat = 1.75 * np.interp(self.foot[:, 1], [15, 17, 19], [1.15, 1.0, .85])
            over = self.mane & (self.off > flat)
            out = (v - self.foot) / np.maximum(self.off, 1e-6)[:, None]
            v[over] = (self.foot + out * (flat + (self.off - flat) * (1 - .90 * pose.get("calm", 1)))[:, None])[over]
        tuft = pose.get("tail", 1)
        if tuft != 1:                                # a tail that hangs is narrower than one that streams
            on = np.char.startswith(self.name.astype(str), "tail")
            line = np.array([b[2] for b in self.bones if b[0].startswith("tail")] + [self.bones[-1][3]])
            far = [self._far(v, a, b) for a, b in zip(line[:-1], line[1:])]
            k = np.argmin([q[0] for q in far], axis=0)
            foot, off = np.array([q[1] for q in far])[k, np.arange(len(v))], np.array([q[0] for q in far])[k, np.arange(len(v))]
            v[on] = (foot + (v - foot) * (np.minimum(1, (.35 + (off - .35) * tuft) / np.maximum(off, .35)))[:, None])[on]
        p = np.zeros_like(v)
        for i, (name, *_ ) in enumerate(self.bones):
            p += self.w[:, i:i + 1] * ((v - self.at[name]) @ G[name].T + H[name])
        hoofs = []
        for name, _, a, b, r in self.bones:          # hooves of its own: two of the model's stand in the base
            if name.startswith(("fore3", "hind3")):
                q = G[name] @ (b - a) + H[name]
                hoofs.append((H[name], q))
        level = np.eye(3)
        if pose.get("level"):                        # both ends on the ground
            fore, hind = (min((q for n, q in zip([b[0] for b in self.bones if b[0].startswith(("fore3", "hind3"))], [h[1] for h in hoofs]) if n.startswith(k)), key=lambda q: q[1]) for k in ("fore", "hind"))
            tilt = math.degrees(math.atan2(fore[1] - hind[1], hind[0] - fore[0]))
            print("  tilted by %.1f degrees" % tilt)
            level = C.about(C.Z, tilt)
            hoofs = [(a @ level.T, b @ level.T) for a, b in hoofs]
        p = p @ level.T
        low = min(q[1] for _, q in hoofs)
        turn = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)
        to = lambda q: (np.asarray(q, float) - [2.0, low, 0]) @ turn.T * SCALE
        p[:, 1] = np.maximum(p[:, 1], low + .15)
        parts = [(to(p), self.f)]
        core = {"fore1": (.045, .032), "fore2": (.030, .027), "hind1": (.055, .038), "hind2": (.033, .029)}
        for name, _, a, b, r in self.bones:          # where the skin twists it gets thin
            if name[:5] in core:
                parts.append(C.rod(to((H[name]) @ level.T), to((G[name] @ (b - a) + H[name]) @ level.T), *core[name[:5]]))
        for a, b in hoofs:
            a, b = to(a), to(b)
            d = C.unit(b - a)
            parts.append(C.rod(b - d * .07, b + d * .012, .050, .072, 10))
        place = lambda bone, q: to((G[bone] @ (np.array(q, float) - self.at[bone]) + H[bone]) @ level.T)
        return parts, place, G

    at = {}


STAND = dict(fore=((.2, -1), (.02, -1), (.0, -1), (.55, -.8)), hind=((.62, -.8), (-.55, -.85), (.02, -1), (.6, -.75)))


def legs(**k):
    """The bones of the legs from short lists: fore_l=((forward, up, out), ...) for upper arm, forearm, cannon and hoof."""
    out = {}
    for name, dirs in k.items():
        kind, side = name.split("_")
        for i, d in enumerate(dirs):
            out["%s%d%+d" % (kind, i, 1 if side == "l" else -1)] = d
    return out


HANG = dict(tail0=(-.80, -.35), tail1=(-.45, -.9), tail2=(-.12, -1), tail3=(.10, -1))
POSES = {
    # As kings ride: one foreleg raised, the neck arched.
    "walk": dict(level=1, tail=.5, rump=27, loin=27, chest=28, neck=20, nape=12, head=18, look=8, **HANG,
        **legs(fore_l=((-.35, -1), (.05, -1), (-.04, -1), (.45, -.85)), fore_r=((.35, -1), (.95, -.42), (-.40, -.95), (.25, -1)), hind_l=((.55, -.85), (-1, -.75), (-.22, -1), (.45, -.8)), hind_r=((.95, -.68), (-.55, -.9), (.16, -1), (.6, -.75)))),
    "stand": dict(level=1, tail=.45, rump=27, loin=27, chest=28, neck=17, nape=8, head=8, look=-8, **HANG,
        **legs(fore_l=((-.3, -1), (.06, -1), (.02, -1), (.5, -.85)), fore_r=((-.3, -1), (.14, -1), (.06, -1), (.5, -.85)), hind_l=((.62, -.85), (-.82, -.82), (-.04, -1), (.5, -.8)), hind_r=((.72, -.78), (-.72, -.85), (.06, -1), (.55, -.8)))),
    "rear": dict(calm=.35),
    "levade": dict(calm=.6, rump=-2, loin=-2, chest=-2, neck=4, nape=2, head=8),
}


def horse(C, pose):
    global HORSE
    if HORSE is None:
        HORSE = Horse(C)
    return HORSE.bent(C, POSES[pose] if isinstance(pose, str) else pose)


HORSE = None


# --- Lions -----------------------------------------------------------------------------------------------------------------------------------
# Metres, looking along z: the trunk as (y, z, radius), each leg as (x, y, z, radius) from the shoulder to the wrist, and the paw's (x, y, z). `head`: where it sits, how far it turns and nods.
LIONS = {
    "walk": dict(trunk=[(.86, -.78, .23), (.84, -.42, .225), (.86, .0, .27), (.98, .34, .30)], head=((0, 1.22, .56), 0, 6),
        legs=[[(.17, .74, -.76, .185), (.19, .47, -.52, .125), (.19, .27, -.86, .075), (.19, .10, -.80, .07)], [(-.17, .74, -.80, .185), (-.19, .47, -.80, .125), (-.19, .30, -1.22, .075), (-.19, .10, -1.22, .07)],
            [(.19, .84, .26, .18), (.21, .54, .16, .125), (.21, .30, .0, .08), (.21, .10, -.10, .075)], [(-.19, .84, .30, .18), (-.21, .56, .34, .125), (-.21, .30, .62, .08), (-.21, .10, .70, .075)]],
        tail=[(0, .88, -1.0), (.06, .70, -1.28), (.10, .36, -1.36), (.10, .16, -1.56)]),
    "lie": dict(trunk=[(.36, -1.18, .29), (.42, -.72, .29), (.48, -.25, .32), (.64, .06, .34)], head=((0, 1.00, .30), 0, 4), haunch=[(.27, .31, -.98)],
        legs=[[(.31, .16, -1.28, .10), (.36, .10, -.74, .08)], [(-.31, .16, -1.28, .10), (-.36, .10, -.74, .08)], [(.25, .50, .04, .19), (.27, .20, -.10, .125), (.27, .13, .50, .09)], [(-.25, .50, .04, .19), (-.27, .20, -.10, .125), (-.27, .13, .50, .09)]],
        tail=[(0, .30, -1.44), (.30, .10, -1.58), (.58, .07, -1.22), (.60, .07, -.82)]),
    "sit": dict(trunk=[(.27, -.52, .27), (.52, -.36, .28), (.86, -.12, .29), (1.02, .05, .29)], head=((0, 1.36, .22), 0, 4), haunch=[(.23, .30, -.36)],
        legs=[[(.27, .14, -.52, .10), (.30, .10, -.02, .08)], [(-.27, .14, -.52, .10), (-.30, .10, -.02, .08)], [(.18, .92, .06, .18), (.20, .58, .08, .12), (.19, .28, .22, .085), (.19, .12, .26, .08)], [(-.18, .92, .06, .18), (-.20, .58, .08, .12), (-.19, .28, .22, .085), (-.19, .12, .26, .08)]],
        tail=[(0, .14, -.78), (.30, .08, -.84), (.52, .07, -.50), (.48, .07, -.14)]),
    # As Bartholdi has him: down on his hindquarters, the chest raised on one straight leg, the head turned to the enemy.
    "belfort": dict(trunk=[(.34, -1.22, .29), (.46, -.80, .29), (.74, -.36, .31), (1.00, -.02, .33)], head=((.10, 1.40, .16), 40, 2), haunch=[(.27, .30, -1.04)],
        legs=[[(.31, .16, -1.34, .10), (.37, .10, -.80, .08)], [(-.31, .16, -1.34, .10), (-.37, .10, -.80, .08)], [(.24, .84, .0, .19), (.26, .46, -.02, .125), (.26, .14, .42, .09)], [(-.24, .84, .0, .19), (-.27, .48, -.04, .125), (-.26, .24, .10, .09), (-.26, .12, .14, .085)]],
        tail=[(0, .30, -1.48), (-.26, .10, -1.62), (-.52, .07, -1.30), (-.56, .07, -.90)]),
}


def lion(C, pose):
    """The parts of a lion, 1.6 m high standing."""
    s = LIONS[pose]
    parts = [C.path_rod([(0, y, z) for y, z, _ in s["trunk"]], [r for *_, r in s["trunk"]], 16)]
    y, z, r = s["trunk"][0]
    parts.append(C.blob([0, y, z], (r, r, r)))
    for x, y, z in s.get("haunch", ()):
        parts += [C.blob([e * x, y, z], (.15, .27, .36), C.about(C.X, -18), 12) for e in (-1, 1)]
    for leg in s["legs"]:
        parts.append(C.path_rod([p[:3] for p in leg], [p[3] for p in leg], 12))
        parts.append(C.blob(leg[0][:3], (leg[0][3],) * 3))
        x, y, z, r = leg[-1]
        ahead = C.unit([leg[-1][0] - leg[-2][0], 0, leg[-1][2] - leg[-2][2]]) if abs(leg[-1][2] - leg[-2][2]) > .3 else np.array([0, 0, 1.0])
        q = np.array([x, .075, z]) + ahead * (.13 if len(leg) < 4 or pose == "belfort" else .06)
        parts.append(C.blob(q, (.105, .078, .135)))
        parts += [C.blob(q + [k * .052, -.012, .105 - abs(k) * .012], (.034, .055, .055), n=8) for k in (-1.5, -.5, .5, 1.5)]
    t = np.array(s["tail"])
    parts.append(C.path_rod(list(t), [.05, .04, .035, .035], 8))
    d = C.unit(t[-1] - t[-2])
    parts.append(C.blob(t[-1] + d * .10, (.065, .16, .065), C.onto(C.Y, d), 10, strands=.2, many=9))
    v, f = gltf("lion_head")
    v, f = without(v, f, v[:, 1] < 4.2)
    at, turn, nod = s["head"]
    R = C.about(C.Y, turn) @ C.about(C.X, nod)
    v = (v - [0, 25, -1.0]) * .0185
    parts.append((v @ R.T + at, f))
    # The mane goes on over neck and shoulders.
    y1, z1, _ = s["trunk"][-1]
    back = np.array([0, y1 + .10, z1 - .06])
    parts.append(C.blob((np.array(at) + back) / 2 + R @ np.array([0, .0, -.12]), (.31, .40, .30), R, strands=.16, many=17))
    parts.append(C.blob(np.array([0, y1 - .06, z1 + .02]), (.30, .38, .30), C.about(C.X, 14), strands=.16, many=19, seed=2))
    return parts, at, R
