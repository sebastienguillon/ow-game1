"""Walking and running, made from how people really move. Used by person.py.

Each gait is one cycle: the left foot lands at 0, the right one at 0.5. While a foot is on the ground it is
locked to it: it rolls from the heel to the ball and moves back at exactly the walking speed. While it swings,
it follows joint angles close to those measured on real people. The hips ride as high as the legs allow.

Blender axes: people face -Y, their left is +X. Angles are in degrees, forward and toes-up positive.
"""
import math
import numpy as np
from mathutils import Matrix, Quaternion, Vector

SWING = (.3, .5, .72)       # moments of the swing that follow the measured angles
FRAMES = 40           # of every cycle: the game sets the pace, from the speed
X = Vector((1, 0, 0))


class Curve:
    """Smooth closed curve through the given points {% of the cycle: value}."""
    def __init__(self, points):
        self.t = np.array(sorted(points), float) / 100.0
        self.v = np.array([points[k] for k in sorted(points)], float)
        n = len(self.t)
        h = np.append(np.diff(self.t), 1.0 - self.t[-1] + self.t[0])
        d = (np.roll(self.v, -1) - self.v) / h
        a = np.zeros((n, n))
        b = np.zeros(n)
        for i in range(n):
            p = (i - 1) % n
            a[i, p] += h[p]
            a[i, i] += 2 * (h[p] + h[i])
            a[i, (i + 1) % n] += h[i]
            b[i] = 6 * (d[i] - d[p])
        self.h, self.m = h, np.linalg.solve(a, b)

    def __call__(self, t):
        t = (t - self.t[0]) % 1.0 + self.t[0]
        i = int(np.searchsorted(self.t, t, "right")) - 1
        j, h = (i + 1) % len(self.t), self.h[i]
        u, w = t - self.t[i], self.t[i] + h - t
        return float((self.m[i] * w ** 3 + self.m[j] * u ** 3) / (6 * h)
                     + (self.v[i] / h - self.m[i] * h / 6) * w + (self.v[j] / h - self.m[j] * h / 6) * u)


def path(knots, via, v0, v1, t):
    """Smooth path through the points `via`, with the given speeds at its ends."""
    n = len(knots)
    k, p = np.array(knots), np.array([v[:] for v in via])
    h, a, b = np.diff(k), np.zeros((n, n)), np.zeros((n, 3))
    a[0, 0] = a[-1, -1] = 1.0
    b[0], b[-1] = v0[:], v1[:]
    for i in range(1, n - 1):
        a[i, i - 1], a[i, i], a[i, i + 1] = h[i], 2 * (h[i - 1] + h[i]), h[i - 1]
        b[i] = 3 * (h[i] * (p[i] - p[i - 1]) / h[i - 1] + h[i - 1] * (p[i + 1] - p[i]) / h[i])
    m = np.linalg.solve(a, b)
    i = min(int(np.searchsorted(k, t, "right")) - 1, n - 2)
    u = (t - k[i]) / h[i]
    at = (2 * u ** 3 - 3 * u ** 2 + 1) * p[i] + (3 * u ** 2 - 2 * u ** 3) * p[i + 1]
    return Vector(at + h[i] * ((u ** 3 - 2 * u ** 2 + u) * m[i] + (u ** 3 - u ** 2) * m[i + 1]))


class Gait:
    def __init__(self, step, stance, under, thigh, knee, foot, bob, peak, reach, width, toe_out,
                 lean, yaw, twist, drop, sway, arm, elbow, inward):
        self.step = step            # length of a step, for a leg of 1 m
        self.stance = stance        # part of the cycle a foot is on the ground
        self.under = under          # when the ankle passes under the hips
        self.thigh, self.knee, self.foot = Curve(thigh), Curve(knee), Curve(foot)
        self.bob, self.peak = bob, peak             # rise and fall of the hips (m, from the middle), and when they are highest
        self.reach = reach          # how straight the leg on the ground may get (1 = fully)
        self.width, self.toe_out = width, toe_out   # ankle to middle line (m)
        self.lean, self.yaw, self.twist = lean, yaw, twist      # chest forward; hips and chest around the vertical
        self.drop, self.sway = drop, sway           # hips towards the free leg (degrees) and over the other one (m)
        self.arm, self.elbow = arm, elbow           # middle and swing
        self.inward = inward        # forearms across the body


WALK_THIGH = {0: 24, 10: 20, 20: 11, 30: 1, 40: -8, 50: -14, 56: -13, 62: -5, 70: 10, 80: 23, 88: 27, 95: 26}
WALK_KNEE = {0: 5, 7: 13, 15: 18, 25: 13, 40: 6, 50: 13, 62: 42, 72: 62, 80: 50, 90: 18, 96: 5}
WALK_FOOT = {0: 20, 7: 1, 12: 0, 26: 0, 40: -4, 50: -19, 62: -63, 70: -52, 80: -14, 90: 13, 96: 21}
GAITS = {
    "walk": Gait(step=.82, stance=.623, under=.219, thigh=WALK_THIGH, knee=WALK_KNEE, foot=WALK_FOOT,
                 bob=.0156, peak=.281, reach=.9984, width=.072, toe_out=6, lean=2, yaw=4, twist=4, drop=3, sway=.018,
                 arm=(0, 15), elbow=(18, 6), inward=4),
    "brisk": Gait(step=.95, stance=.58, under=.223, thigh=WALK_THIGH, knee=WALK_KNEE, foot=WALK_FOOT,
                  bob=.025, peak=.26, reach=.9967, width=.065, toe_out=5, lean=4, yaw=6, twist=6, drop=3.5, sway=.015,
                  arm=(-1, 24), elbow=(28, 10), inward=5),
    "jog": Gait(step=1.62, stance=.29, under=.092,
                thigh={0: 27, 8: 20, 16: 5, 24: -13, 30: -22, 36: -23, 46: -8, 56: 16, 66: 35, 76: 43, 86: 39, 94: 31},
                knee={0: 15, 7: 31, 13: 38, 20: 31, 29: 18, 36: 28, 46: 65, 56: 92, 64: 94, 74: 72, 86: 27, 94: 12},
                foot={0: 8, 4: 1, 7: 0, 12: 0, 18: -14, 24: -42, 30: -68, 40: -92, 52: -100, 64: -76, 76: -30, 88: 4, 95: 9},
                bob=.034, peak=.40, reach=.988, width=.045, toe_out=4, lean=6, yaw=7, twist=9, drop=3, sway=.006,
                arm=(-12, 30), elbow=(84, 8), inward=20),
    "sprint": Gait(step=2.15, stance=.235, under=.070,
                   thigh={0: 32, 7: 20, 15: -4, 23: -25, 30: -28, 40: -10, 50: 20, 60: 48, 70: 62, 80: 60, 90: 45},
                   knee={0: 20, 6: 32, 11: 35, 17: 25, 24: 14, 30: 26, 40: 75, 50: 115, 58: 121, 68: 104, 80: 58, 92: 18},
                   foot={0: 3, 3: 0, 8: 0, 13: -14, 19: -46, 25: -72, 34: -98, 46: -112, 58: -92, 72: -42, 86: -4, 95: 4},
                   bob=.024, peak=.375, reach=.99, width=.040, toe_out=3, lean=11, yaw=9, twist=13, drop=3, sway=.004,
                   arm=(-10, 48), elbow=(88, 12), inward=16),
}


def turn(axis, degrees):
    return Quaternion({"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis], math.radians(degrees))


def head(rig, bone):
    return rig.data.bones[bone].head_local.copy()


def rest(rig, bone):
    return rig.data.bones[bone].matrix_local.to_quaternion()


def hinge_frame(direction):
    """Axes of a limb that bends like a knee: sideways, along, front."""
    d = direction.normalized()
    k = (X - X.dot(d) * d).normalized()
    return Matrix((k, d, d.cross(k))).transposed()


def point(rig, bone, to, direction):
    """Rotation that makes the limb `bone` (up to the joint `to`) point in `direction`, without twisting it."""
    was = head(rig, to) - head(rig, bone)
    return (hinge_frame(direction) @ hinge_frame(was).transposed()).to_quaternion() @ rest(rig, bone)


class Body:
    """What the gait needs to know of someone's shape."""
    def __init__(self, rig, mesh):
        co = np.array([(mesh.matrix_world @ v.co)[:] for v in mesh.data.vertices])
        self.sole = float(co[:, 2].min())
        foot = co[(co[:, 2] < self.sole + .035) & (co[:, 0] > 0)]
        self.heel = float(foot[:, 1].max()) - .012          # its round edge
        self.l1 = (head(rig, "calf_l") - head(rig, "thigh_l")).length
        self.l2 = (head(rig, "foot_l") - head(rig, "calf_l")).length


def cycle(rig, mesh, name):
    """For each frame: the world rotation of the bones, and how far the pelvis moved from its rest place."""
    g, body = GAITS[name], Body(rig, mesh)
    leg = body.l1 + body.l2
    stride = 2 * g.step * leg
    ankle0, ball0 = head(rig, "foot_l"), head(rig, "ball_l")
    heel = Vector((0, ankle0.y - body.heel, ankle0.z - body.sole))       # ankle, seen from the heel
    toes = Vector((0, ankle0.y - ball0.y, ankle0.z - ball0.z))           # ankle, seen from the ball of the foot
    pelvis0 = head(rig, "pelvis")

    def pelvis(t):
        a = 2 * math.pi * t
        r = turn("z", -g.yaw * math.cos(a)) @ turn("y", -g.drop * math.sin(a + .4)) @ turn("x", g.lean * .5)
        return r, Vector((g.sway * math.sin(a), 0, g.bob * math.cos(2 * (a - 2 * math.pi * g.peak))))

    def hip(t, side, height):
        r, at = pelvis(t)
        return r @ (head(rig, "thigh_" + side) - pelvis0) + at + Vector((0, pelvis0.y, height))

    def planted(t, side):
        """Ankle of a foot on the ground (z = 0), which landed at t = 0."""
        s = 1 if side == "l" else -1
        y = ankle0.y - stride * (g.under - t)
        p = g.foot(t)
        if p >= 0:
            at = Vector((0, y - heel.y, 0)) + turn("x", -p) @ heel
        else:
            at = Vector((0, y - toes.y, ball0.z - body.sole)) + turn("x", -p) @ toes
        flat = Vector((0, y, 0))
        at = flat + turn("z", s * g.toe_out) @ (at - flat)
        at.x += s * g.width
        return at

    def free(t, t_body, side, height):
        """Ankle according to the joint angles alone."""
        a, b = math.radians(g.thigh(t)), math.radians(g.thigh(t) - g.knee(t))
        at = hip(t_body, side, height)
        at += Vector((0, -math.sin(a) * body.l1 - math.sin(b) * body.l2, -math.cos(a) * body.l1 - math.cos(b) * body.l2))
        at.x = g.width if side == "l" else -g.width
        return at

    def ankle(t_body, side, height):
        t = (t_body + (0 if side == "l" else .5)) % 1.0
        if t <= g.stance:
            return planted(t, side)
        # From where the foot leaves the ground to where it lands, through the poses of the free swing.
        off, e = g.stance, .004
        knots = [off] + [off + (1.0 - off) * u for u in SWING] + [1.0]
        via = [planted(off, side)] + [free(k, k + t_body - t, side, height) for k in knots[1:-1]] + [planted(0.0, side)]
        # Relative to the hips, as these move too.
        via = [v - hip(k + t_body - t, side, height) for v, k in zip(via, knots)]

        def speed(k, planted_at):
            return ((planted(planted_at + e, side) - hip(k + e + t_body - t, side, height))
                    - (planted(planted_at - e, side) - hip(k - e + t_body - t, side, height))) / (2 * e)

        return path(knots, via, speed(off, off), speed(1.0, 0.0), t) + hip(t_body, side, height)

    # As tall as the leg on the ground allows, all along the step.
    height = 9.0
    for i in range(101):
        t = g.stance * i / 100
        a, h = planted(t, "l"), hip(t, "l", 0.0)
        flat = (a.x - h.x) ** 2 + (a.y - h.y) ** 2
        height = min(height, a.z + math.sqrt(max((g.reach * leg) ** 2 - flat, 0.0)) - h.z)

    out, knees = [], []
    for f in range(FRAMES + 1):
        t = f / FRAMES
        a = 2 * math.pi * t
        world = {}
        r, at = pelvis(t)
        world["pelvis"] = r @ rest(rig, "pelvis")
        chest = turn("z", g.twist * math.cos(a)) @ turn("y", g.drop * .35 * math.sin(a + .4)) @ turn("x", g.lean)
        for i, b in enumerate(("spine_01", "spine_02", "spine_03")):
            world[b] = r.slerp(chest, (i + 1) / 3) @ rest(rig, b)
        look = turn("x", -1.0 + .8 * math.cos(2 * (a - 2 * math.pi * g.peak)))
        world["neck_01"] = chest.slerp(look, .5) @ rest(rig, "neck_01")
        world["head"] = look @ rest(rig, "head")
        for side, s in (("l", 1), ("r", -1)):
            ts = (t + (0 if s > 0 else .5)) % 1.0
            h, foot = hip(t, side, height), ankle(t, side, height)
            v = foot - h
            d = min(v.length, .9995 * leg)
            u = v.normalized()
            k = (X - X.dot(u) * u).normalized()
            along = (d * d + body.l1 ** 2 - body.l2 ** 2) / (2 * d)
            knee = h + u * along + u.cross(k) * math.sqrt(max(body.l1 ** 2 - along ** 2, 0.0))
            world["thigh_" + side] = point(rig, "thigh_" + side, "calf_" + side, knee - h)
            world["calf_" + side] = point(rig, "calf_" + side, "foot_" + side, foot - knee)
            p = g.foot(ts)
            out_ = turn("z", s * g.toe_out)
            world["foot_" + side] = out_ @ turn("x", -p) @ rest(rig, "foot_" + side)
            # The toes stay flat while the heel lifts, then follow the foot.
            toe = max(p, 0.0)
            if ts > g.stance:
                w = min((ts - g.stance) / .12, 1.0)
                toe += min(p, 0.0) * w * w * (3 - 2 * w)
            world["ball_" + side] = out_ @ turn("x", -toe) @ rest(rig, "ball_" + side)
            if s > 0:
                knees.append(round(180 - math.degrees((h - knee).angle(foot - knee))))
            # Arms swing against the legs, from a chest that turns with them.
            swing = -math.cos(2 * math.pi * (ts - .03))
            arm = g.arm[0] + g.arm[1] * swing
            bend = math.radians(arm + g.elbow[0] + g.elbow[1] * swing)
            arm = math.radians(arm)
            base = turn("z", g.twist * math.cos(a))
            upper = base @ Vector((s * math.sin(math.radians(9)), -math.sin(arm), -math.cos(arm)))
            fore = base @ Vector((-s * math.sin(math.radians(g.inward)), -math.sin(bend), -math.cos(bend)))
            world["clavicle_" + side] = chest @ rest(rig, "clavicle_" + side)
            world["upperarm_" + side] = point(rig, "upperarm_" + side, "lowerarm_" + side, upper)
            world["lowerarm_" + side] = point(rig, "lowerarm_" + side, "hand_" + side, fore)
            world["hand_" + side] = world["lowerarm_" + side] @ rest(rig, "lowerarm_" + side).inverted() @ rest(rig, "hand_" + side)
        out.append((world, at + Vector((0, 0, height + body.sole - pelvis0.z))))
    print("GAIT %-7s stride %.2f m, hips at %.3f (standing: %.3f), knee %s" % (
        name, stride, height, pelvis0.z - body.sole, knees[::4]))
    return out
