"""How the animals move: worked out joint by joint, for every picture of every clip, and stored as one matrix per bone (animal.gdshader reads them from a texture).

The feet are the fixed points: a foot on the ground stays where it is, and `Rig.leg` bends the joints above it. Angles are in degrees and measured in the world, against the pose the animal is drawn in:
pitch lifts what lies ahead of a joint (for a leg: swings the foot forwards), yaw turns it to the left, roll leans it to the right.
"""
import numpy as np
from scipy.optimize import least_squares

PARENT = {"root": None, "pelvis": "root", "spine": "pelvis", "chest": "spine", "neck": "chest", "neck2": "neck", "neck3": "neck2", "neck4": "neck3", "head": "neck4", "ear": "head",
          "nose1": "head", "nose2": "nose1", "nose3": "nose2", "nose4": "nose3", "tail1": "pelvis", "tail2": "tail1", "tail3": "tail2",
          "arm1": "chest", "arm2": "arm1", "arm3": "arm2", "arm4": "arm3", "leg1": "pelvis", "leg2": "leg1", "leg3": "leg2", "leg4": "leg3", "wing1": "chest", "wing2": "wing1", "wing3": "wing2",
          "stick": "root"}
SIDES = {"ear", "arm1", "arm2", "arm3", "arm4", "leg1", "leg2", "leg3", "leg4", "wing1", "wing2", "wing3"}


def turn(pitch=0, yaw=0, roll=0):
    a, b, c = np.radians([pitch, yaw, -roll])
    x = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return y @ x @ z


class Rig:
    def __init__(self, joints):
        self.rest, self.parent, self.names = {"root": np.zeros(3)}, {"root": None}, ["root"]
        have = set(joints) | {"root"}
        for name in PARENT:                                       # parents come first in there
            if name not in joints:
                continue
            up = PARENT[name]
            while up not in have:
                up = PARENT[up]
            for s in ("_R", "_L") if name in SIDES else ("",):
                p = np.array(joints[name], float) * [-1 if s == "_L" else 1, 1, 1]
                self.rest[name + s] = p
                self.parent[name + s] = up + (s if up in SIDES else "")
                self.names.append(name + s)
        self.number = {n: i for i, n in enumerate(self.names)}

    def pose(self, turns, shift=(0, 0, 0)):
        """turns: {bone: (pitch, yaw, roll) against its parent, or a matrix}. Gives {bone: (matrix, place)} in the animal's space."""
        out = {"root": (np.eye(3) if "root" not in turns else self._m(turns["root"]), np.asarray(shift, float))}
        for n in self.names[1:]:
            r, o = out[self.parent[n]]
            at = o + r @ (self.rest[n] - self.rest[self.parent[n]])
            if n + "+" in turns:                                  # a shoulder blade glides over the ribs
                at = at + turns[n + "+"]
            out[n] = (r @ self._m(turns[n]) if n in turns else r, at)
        return out

    @staticmethod
    def _m(a):
        return a if isinstance(a, np.ndarray) and a.shape == (3, 3) else turn(*a)

    def table(self, pose):
        """What moves a point of the skin: 3 rows of 4 numbers for each bone."""
        out = np.empty((len(self.names), 3, 4))
        for i, n in enumerate(self.names):
            r, o = pose[n]
            out[i, :, :3] = r
            out[i, :, 3] = o - r @ self.rest[n]
        return out

    def leg(self, turns, shift, kind, side, foot, tilt=0.0, prior=(0, 0, 0), stiff=(1, 1, 1), toe=0.0):
        """Bends a leg so that its foot comes to `foot` (against its place in the drawing), turned by `tilt` around its toe (so far ahead of its last joint). prior: how far its three upper bones would like to turn (degrees, in the world)."""
        names = [kind + str(i) + side for i in (1, 2, 3, 4)]
        base = self.pose(turns, shift)
        r0, o0 = base[self.parent[names[0]]]
        hip = o0 + r0 @ (self.rest[names[0]] - self.rest[self.parent[names[0]]]) + turns.get(names[0] + "+", 0)
        v = [self.rest[names[i + 1]] - self.rest[names[i]] for i in range(3)]
        ground = self.rest[names[3]] * [1, 0, 1] - [0, 0, toe if tilt < 0 else 0]
        ankle = ground + np.asarray(foot, float) + turn(tilt) @ (self.rest[names[3]] - ground)
        way = ankle - hip
        full = self.rest[names[3]] - self.rest[names[0]]
        swing = np.degrees(np.arctan2(-way[2], -way[1]) - np.arctan2(-full[2], -full[1]))
        prior, stiff = np.asarray(prior, float), np.asarray(stiff, float)

        def ends(a):
            p, q = np.array([0.0, 0.0]), []
            for k in range(3):
                c, s = np.cos(np.radians(a[k])), np.sin(np.radians(a[k]))
                p = p + [c * v[k][1] - s * v[k][2], s * v[k][1] + c * v[k][2]]
                q.append(p)
            return p

        def miss(a):
            return np.concatenate([(ends(a) - way[1:]) * 400, (a - swing - prior) * stiff * .02])
        a = least_squares(miss, swing + prior, method="lm").x
        lean = np.degrees(np.arctan2(way[0] - full[0] * 1.0, -way[1]))     # the hips sway above the feet
        world = [turn(a[0], 0, -lean), turn(a[1], 0, -lean), turn(a[2], 0, -lean), turn(tilt)]
        up = r0
        for n, w in zip(names, world):
            turns[n] = up.T @ w
            up = w
        return float(np.linalg.norm(ends(a) - way[1:]))


wave = lambda t, shift=0.0: np.sin(2 * np.pi * (t + shift))


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def cycle(phase, duty, stride, lift, roll, toe):
    """Where a foot is at `phase` of a step: (forwards, up, tilt, how far the leg is bent). On the ground for `duty` of the time, where it moves back evenly and at last rolls over its toe (by `roll` degrees)."""
    phase %= 1.0
    reach = stride * duty / 2
    if phase < duty:
        return reach - 2 * reach * phase / duty, 0.0, -roll * ease((phase / duty - .62) / .38), 0.0
    s = (phase - duty) / (1 - duty)
    # Leaves the ground and comes back to it as fast as the ground moves.
    v = -2 * reach / duty * (1 - duty)
    h00, h10, h01, h11 = 2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s, -2 * s ** 3 + 3 * s ** 2, s ** 3 - s ** 2
    tilt = -roll * (1 - ease(s * 2.5)) - toe * np.sin(np.pi * min(1, s * 1.25)) ** 2
    return h00 * -reach + h10 * v + h01 * reach + h11 * v, lift * np.sin(np.pi * s ** .85) ** 1.5, tilt, np.sin(np.pi * s ** .8)


# --- clips ---------------------------------------------------------------------------------------------------------------------------------------------------------
IDLE = 8                                                        # pictures per second of the slow clips: the graphics card goes over smoothly from one to the next


class Clips:
    """The clips of a four-legged kind. `k.ways` holds its measures (see Species.ways)."""

    def __init__(self, k):
        self.k, self.rig, self.w = k, Rig(k.joints), k.ways
        self.worst = 0.0
        self.on = [kind for kind in ("arm", "leg") if kind + "4" in k.joints]      # a bird has no front legs

    def legs(self, turns, shift, feet=None):
        """All four on the ground, or where `feet` says: {(kind, side): (foot, tilt, bend)}."""
        for kind in self.on:
            for side in ("_R", "_L"):
                foot, tilt, bend = (feet or {}).get((kind, side), ((0, 0, 0), 0, 0))
                prior = np.array(self.w["bend_" + kind]) * bend
                if foot[2]:
                    turns[kind + "1" + side + "+"] = np.array([0, 0, foot[2] * self.w["glide"][kind == "leg"]])
                self.worst = max(self.worst, self.rig.leg(turns, shift, kind, side, foot, tilt, prior, toe=self.w["foot"]))

    def table(self, turns, shift=(0, 0, 0)):
        return self.rig.table(self.rig.pose(turns, shift))

    def gait(self, n, stride, duty, offsets, lift, drop, bob, nod, sway, beats=2):
        """A step of all four feet. The body sinks as far as it must for every foot to reach its place."""
        so_far, high = self.worst, self.w["high"]
        for _ in range(14):
            self.worst = 0.0
            out = self._gait(n, stride, duty, offsets, lift, drop, bob, nod, sway, beats)
            if self.worst < .006 * high:
                break
            drop += .008 * high
        self.worst = max(self.worst, so_far)
        return out

    def _gait(self, n, stride, duty, offsets, lift, drop, bob, nod, sway, beats):
        out = []
        for i in range(n):
            t = i / n
            turns = {"pelvis": (0, 2.0 * sway * wave(t), 1.5 * sway * wave(t, .25)), "chest": (0, -2.5 * sway * wave(t), 0), "neck": (nod * np.cos(2 * np.pi * beats * t + .6), 1.0 * sway * wave(t), 0),
                     "head": (-nod * .6 * np.cos(2 * np.pi * beats * t + .6), 0, 0)}
            self.extras(turns, t, 1.0)
            shift = (sway * .012 * self.w["high"] * wave(t, .1), -drop + bob * np.cos(2 * np.pi * beats * t), 0)
            feet = {}
            for (kind, side), o in offsets.items():
                if kind not in self.on:
                    continue
                f, y, tilt, bend = cycle(t + o, duty, stride, lift[0 if kind == "arm" else 1], self.w["roll"], self.w["toe"])
                feet[kind, side] = ((0, y, -f), tilt, bend)
            self.legs(turns, shift, feet)
            out.append(self.table(turns, shift))
        return out

    def extras(self, turns, t, much=1.0, times=1):
        """What goes on by itself: ears, tail, trunk. t runs from 0 to 1 over the clip."""
        have = self.rig.number
        for i, n in enumerate(("tail1", "tail2", "tail3")):
            if n in have:
                turns[n] = (2 * wave(2 * times * t, .1 * i), self.w["tail"] * much * wave(times * t, -.12 * i), 0)
        if "ear_R" in have:
            a = self.w["ear"] * much
            flap = max(0.0, wave(2 * times * t)) ** 3
            turns["ear_R"], turns["ear_L"] = (0, a * flap, 0), (0, -a * max(0.0, wave(2 * times * t, .07)) ** 3, 0)
        for i in range(1, 5):
            if "nose%d" % i in have:
                turns["nose%d" % i] = (3 * wave(times * t, -.12 * i), 5 * wave(times * t, -.1 * i), 0)

    def reach(self, turns, shift, muzzle, target, bones, prior):
        """Bends the neck until the muzzle comes to `target` (f, y)."""
        prior = np.array(prior, float)

        def at(a):
            t = dict(turns)
            for b, x in zip(bones, a):
                t[b] = (x, 0, 0)
            r, o = self.rig.pose(t, shift)[bones[-1]]
            return o + r @ (np.array([0, muzzle[1], -muzzle[0]]) - self.rig.rest[bones[-1]])

        def miss(a):
            p = at(a)
            return np.concatenate([[(-p[2] - target[0]) * 30, (p[1] - target[1]) * 60], (a - prior) * .04])
        return least_squares(miss, prior).x

    def fold(self, turns, shift, kind, want, low, aside=0.0, pull=.5):
        """Lays a pair of legs down: `want` are the angles its four bones would like in the world, `low` how high each of its lower joints and the toe must stay above the ground."""
        for side, sign in (("_R", 1), ("_L", -1)):
            names = [kind + str(i) + side for i in (1, 2, 3, 4)]
            base = self.rig.pose(turns, shift)
            r0, o0 = base[self.rig.parent[names[0]]]
            rest = self.rig.rest
            hip = o0 + r0 @ (rest[names[0]] - rest[self.rig.parent[names[0]]])
            v = [rest[names[i + 1]] - rest[names[i]] for i in range(3)] + [rest[names[3]] * [1, 0, 1] - rest[names[3]]]

            def ys(a):
                y, out = hip[1], []
                for k in range(4):
                    y += np.cos(np.radians(a[k])) * v[k][1] - np.sin(np.radians(a[k])) * v[k][2]
                    out.append(y)
                return np.array(out)

            def miss(a):
                h = ys(a) - low
                return np.concatenate([np.where(h < 0, h * 60, h * pull), (a - want) * .03])
            a = least_squares(miss, np.array(want, float)).x
            up = r0
            for i, (n, x) in enumerate(zip(names, a)):
                w = turn(x, 0, -aside * sign * (1 if i < 2 else .4))
                turns[n] = up.T @ w
                up = w

    def all(self, only=None):
        """{clip: (its poses, how far a step goes)}. only: the names of those wanted, to try things out."""
        out = {}
        for name, make in self.list().items():
            if only is None or name in only:
                out[name] = make()
        return out

    def list(self):
        w = self.w
        R, L = "_R", "_L"
        order = w.get("order", (0, .25))                         # when the hind foot and the front foot of the right side set down
        walk = {("leg", R): -order[0], ("arm", R): -order[1], ("leg", L): -order[0] - .5, ("arm", L): -order[1] - .5}
        run = {("leg", R): 0, ("arm", L): .03, ("leg", L): .5, ("arm", R): .53}
        out = {"walk": lambda: (self.gait(24, w["stride"], w["duty"], walk, w["lift"], w["drop"], w["bob"], w["nod"], w["sway"]), w["stride"]),
               "run": lambda: (self.gait(16, w["run"], w["quick"], run, [x * 1.7 for x in w["lift"]], w["drop"] * 1.3, w["bob"] * 2.2, w["nod"], w["sway"] * .6), w["run"]),
               "stand": lambda: self.slow(6, self.standing), "look": lambda: self.slow(7, self.looking), "feed": lambda: self.slow(6, self.feeding)}
        if w["lies"]:
            out["lie"] = lambda: self.slow(7, lambda t: self.lying(1.0, t))
            out["down"] = lambda: ([self.lying(i / 15, 0) for i in range(16)], 0)
        return out

    def slow(self, seconds, pose):
        n = seconds * IDLE
        return [pose(i / n) for i in range(n)], 0

    def standing(self, t):
        turns = {"neck": (1.5 * wave(t), 0, 0), "head": (1.5 * wave(2 * t, .2), 2 * wave(t, .3), 0)}
        self.extras(turns, t, 1, 2)
        shift = (self.w["high"] * .008 * wave(t), 0, 0)
        self.legs(turns, shift)
        return self.table(turns, shift)

    def looking(self, t):
        """Raises its head and looks to one side, then to the other."""
        a = ease(np.clip(np.sin(np.pi * t) * 1.8, 0, 1))
        y = a * self.w["look"] * np.tanh(2.2 * np.sin(2 * np.pi * t))
        turns = {"neck": (self.w["raise"] * a, y * .4, 0), "neck2": (0, y * .3, 0), "head": (-self.w["raise"] * .7 * a, y * .5, 0)}
        self.extras(turns, t, .8, 2)
        self.legs(turns, (0, 0, 0))
        return self.table(turns)

    def feeding(self, t):
        w = self.w
        bones = [b for b in w["neck"] if b in self.rig.number]
        turns = {}
        if w.get("bow"):
            turns["pelvis"], turns["chest"] = (-w["bow"] * .5, 0, 0), (-w["bow"] * .5, 0, 0)
        if not hasattr(self, "_bent"):
            self._bent = self.reach(turns, (0, 0, 0), w["muzzle"], w["food"], bones, w["feed"])
        a = self._bent
        chew = wave(6 * t)
        for b, x in zip(bones, a):
            turns[b] = (x, 3 * wave(t), 0)
        turns[bones[-1]] = (a[-1] + 2.5 * chew * w["chew"], 6 * wave(t, .2), 0)
        self.extras(turns, t, 1, 2)
        self.legs(turns, (0, 0, 0))
        return self.table(turns)

    def lying(self, u, t):
        w = self.w
        e = ease(u)
        front, back = ease(u * 1.35), ease(u * 1.35 - .35)         # the front goes down first
        turns = {"root": (w["lie_pitch"] * e + 9 * (back - front), 0, w["lie_roll"] * e), "neck": (w["lie_neck"] * e + 1.5 * wave(t), 5 * e * wave(t, .1), -w["lie_roll"] * .6 * e), "head": (w["lie_head"] * e + 1.5 * wave(2 * t), 6 * e * wave(t), 0)}
        self.extras(turns, t, .7, 2)
        if "tail1" in self.rig.number:                             # the tail comes to lie on the ground behind it
            tip = next(np.array([0, *(q.a[-1] + q.b[-1])[::-1] / 2]) * [1, 1, -1] for q in self.k.parts if q.name == "tail") - self.rig.rest["tail1"]
            body = turn(w["lie_pitch"])
            hip = self.rig.rest["pelvis"]
            base = (hip + body @ (self.rig.rest["tail1"] - hip))[1] - w["lie_drop"]
            hangs = [tip] + [self.rig.rest[n] - self.rig.rest["tail1"] for n in ("tail2", "tail3") if n in self.rig.rest]
            lift = next((a for b in range(0, 120, 3) for a in (-b, b) if min(base + (body @ turn(a) @ v)[1] for v in hangs) > .035 * w["high"] ** .5), 0)
            turns["tail1"] = (turns["tail1"][0] + lift * e, *turns["tail1"][1:])
        # The body turns around its hindquarters.
        hip = self.rig.rest["pelvis"]
        shift = hip - turn(*turns["root"]) @ hip - np.array([0, w["lie_drop"] * (front + back) / 2, 0])
        for kind in ("arm", "leg"):
            want = np.array(w["lie_" + kind], float)
            g = front if kind == "arm" else back
            self.fold(turns, shift, kind, want * g, np.array(w["low_" + kind]) * [1, 1, 1, 0] * g, w["lie_aside"] * g, w["lie_down"] * g)
        return self.table(turns, shift)
