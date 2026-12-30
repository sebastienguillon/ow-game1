"""The flamingos of the lake (1.35 m, proportions measured in a photo from the side) and the Humboldt penguins (0.6 m)."""
from anatomy import Sweep, Tube, ball
from motion import Clips, ease, turn, wave
from paint import mix, np, rgb, rough, step
from species import WAYS, Species, cm, joints_cm, traced, tube_cm

at = traced(240, 820, 505, 1)


class Wader(Clips):
    """A flamingo rests on one leg, with its neck laid back over its wings."""

    def lying(self, u, t):
        a = ease(u)
        turns = {"neck2": (18 * a, 0, 0), "neck3": (62 * a, 10 * a, 0), "neck4": (78 * a, 12 * a, 0), "head": (-22 * a + 1.5 * wave(t) * a, 0, 0), "pelvis": (.6 * wave(t) * a, 0, 0)}
        shift = (.028 * a, 0, 0)
        feet = {("leg", "_L"): ((0, .42 * a, .1 * a), -70 * a, 0)}
        self.legs(turns, shift, feet)
        return self.table(turns, shift)

    def feeding(self, t):
        """The bill upside down in the water, from side to side."""
        turns = {"pelvis": (-10, 0, 0)}
        bones = ["neck", "neck2", "neck3", "neck4", "head"]
        if not hasattr(self, "_bent"):
            self._bent = self.reach(turns, (0, 0, 0), self.w["muzzle"], self.w["food"], bones, self.w["feed"])
        for b, x in zip(bones, self._bent):
            turns[b] = (x, 4 * wave(t), 0)
        turns["head"] = (self._bent[-1] + 3 * wave(5 * t), 10 * wave(2 * t), 0)
        self.legs(turns, (0, 0, 0))
        return self.table(turns)

    def looking(self, t):
        a = ease(np.sin(np.pi * t) * 1.8)
        y = a * 60 * np.tanh(2.2 * np.sin(2 * np.pi * t))
        turns = {"neck2": (4 * a, y * .15, 0), "neck3": (-6 * a, y * .15, 0), "neck4": (2 * a, y * .3, 0), "head": (0, y * .4, 0)}
        self.legs(turns, (0, 0, 0))
        return self.table(turns)


class Flamingo(Species):
    name = "flamingo"
    size = .0062
    fine = .0012
    shade = .14
    triangles = (5000, 1300, 340)
    clips = Wader
    parts = [
        Sweep("trunk", at([(882, 311, 887, 324, .03), (866, 301, 873, 332, .056), (850, 290, 856, 341, .086), (828, 286, 832, 349, .102), (800, 292, 808, 347, .1), (778, 304, 785, 343, .084), (760, 318, 766, 343, .056), (748, 330, 752, 348, .03), (739, 342, 742, 354, .012)]), [(0, "pelvis")], k=.03, caps=(.6, 1), power=2.1),
        Sweep("neck", at([(868, 333, 866, 303, .052), (884, 327, 881, 309, .033), (897, 318, 887, 306, .026), (902, 300, 889, 297, .0245), (900, 281, 887, 283, .023), (895, 263, 881, 267, .022), (887, 246, 874, 251, .021), (881, 229, 869.5, 233, .02), (878.5, 213, 867.5, 214, .02), (878, 202, 867.5, 200, .021)]),
              [(0, "pelvis"), (1, "neck"), (1.7, "neck"), (2.8, "neck2"), (3.6, "neck2"), (5, "neck3"), (5.8, "neck3"), (7.2, "neck4"), (8.2, "neck4"), (9, "head")], k=.02, caps=(.8, .8)),
        Sweep("head", at([(869, 192, 878, 204, .024), (875, 183, 880, 205, .031), (883, 182, 884, 206, .034), (890, 185, 888, 205, .031), (895, 191, 889, 204, .024)]), [(0, "head")], k=.012, caps=(.6, .5)),
        Sweep("bill", at([(893, 190, 886, 204, .021), (899, 194.5, 890, 208, .0185), (905.5, 202, 896, 214, .016), (909.5, 210, 901.5, 218.5, .0125), (909.5, 219, 904, 222, .009), (907.5, 226.5, 905.5, 225.5, .005)]), [(0, "head")], k=.008, caps=(.5, .8), power=2.3),
        ball("eye", .03, at.y(191), at.f(886.5), .0062, "head", k=.002),
        Sweep("leg", at([(836, 330, 816, 332, .024, .032), (832, 350, 822, 351, .014, .04), (829, 372, 824, 372, .0088, .042), (828, 400, 823.5, 400, .008, .043), (829.5, 420, 822.5, 420, .0118, .043), (829.5, 428, 823, 428, .0112, .043), (828.5, 440, 824, 440, .008, .043),
                         (828.5, 470, 824, 470, .0076, .043), (829.5, 492, 823.5, 492, .0095, .043), (838, 500, 822, 500, .016, .043), (847, 505, 820, 505, .034, .043)]), [(0, "pelvis"), (1, "leg2"), (3.2, "leg2"), (4.8, "leg3"), (8, "leg3"), (9, "leg4")], k=.014, side=True, caps=(1, .1))]
    joints = at.joints({"pelvis": (815, 318), "neck": (880, 317), "neck2": (893, 304), "neck3": (893, 277), "neck4": (880, 243), "head": (873, 205), "leg1": (806, 320, .032), "leg2": (834, 338, .039), "leg3": (825.5, 424, .043), "leg4": (826, 496, .043)})
    ways = {**WAYS, "high": 1.0, "stride": .72, "duty": .62, "order": (0, 0), "lift": (.1, .12), "drop": .004, "bob": .006, "nod": 0.0, "sway": 1.5, "toe": 40.0, "roll": 26.0, "foot": .06, "run": 1.1, "glide": (0, .04), "bend_leg": (24, -62, 48),
            "muzzle": (at.f(907), at.y(222)), "food": (.32, .06), "feed": (-70, -40, -30, -10, -30)}

    @classmethod
    def paint(cls, s):
        p, f, y = s.p, s.f, s.y
        white, pink, orange = rgb("eadbd2"), rgb("e6b6a6"), rgb("dc6242")
        c = mix(white, pink, np.clip(.25 + .35 * rough(p, .09) + .35 * step(at.f(800), at.f(745), f), 0, 1))
        trunk = s.share("trunk")
        # The folded wing: coral coverts, and the black edge of the flight feathers.
        feather = np.sin((f + .55 * (y - at.y(320))) * 150 + 2 * rough(p, .05))
        lower = at.y(334) + .06 * (at.f(790) - f)
        wing = step(at.f(842), at.f(815), f) * step(lower + .1, lower + .045, y + .015 * feather) * step(lower - .004, lower + .004, y)
        c = mix(c, orange, trunk * wing * np.clip(.55 + .45 * feather, 0, 1) * .95)
        edge = np.exp(-((y - lower) / .0065) ** 2) * step(at.f(805), at.f(795), f) * step(at.f(745), at.f(758), f)
        c = mix(c, rgb("2a2220"), trunk * np.clip(edge * 1.3, 0, 1))
        neck, _ = s.along("neck")
        c = mix(c, pink, s.share("neck") * step(5, 8.5, neck) * .35)
        bill, _ = s.along("bill")
        b = s.share("bill")
        c = mix(c, rgb("d97f80"), b)
        c = mix(c, rgb("1c1717"), b * step(3.0, 3.3, bill))
        c = mix(c, rgb("cf6670"), s.share("leg") * step(at.y(346), at.y(354), y))
        c = mix(c, rgb("a94a58"), s.share("leg") * np.exp(-((y - at.y(424)) / .022) ** 2) * .7)
        c, eye = s.eye(c, "d9b03a", gaze=80, pupil=26, ring=70, rim="d08a86", wide=1.3)
        return c, .1 + eye + .25 * b, lambda q: (feather * wing * .0008 + rough(q * [1, 1, .4], .012, 2) * .0004) * trunk


class Upright(Clips):
    """A penguin: it waddles, preens its chest instead of feeding, and rests on its belly."""

    def _gait(self, n, stride, duty, offsets, lift, drop, bob, nod, sway, beats):
        out = []
        for i in range(n):
            t = i / n
            roll = sway * wave(t, .02)
            turns = {"root": (-4, 0, roll), "pelvis": (0, 7 * wave(t, .1), 0), "neck": (0, -4 * wave(t, .1), -roll * .5), "head": (2, -3 * wave(t, .1), -roll * .5)}
            for s, k in (("_R", 1), ("_L", -1)):
                turns["wing1" + s] = (4 * wave(t), 0, -k * (14 + 5 * wave(t, .1 * k)))
            shift = (-.012 * wave(t, .02), -drop, 0)
            feet = {}
            for (kind, side), o in offsets.items():
                if kind == "leg":
                    f, y, tilt, _ = cycle_of(t + o, duty, stride, lift[1])
                    feet[kind, side] = ((0, y, -f), tilt, 0)
            self.legs(turns, shift, feet)
            out.append(self.table(turns, shift))
        return out

    def rest_of(self, turns, t, much=1.0):
        for s, k in (("_R", 1), ("_L", -1)):
            turns["wing1" + s] = (3 * wave(t, .1), 0, -k * much * (3 + 3 * wave(t)))

    def standing(self, t):
        turns = {"neck": (1.5 * wave(t), 3 * wave(t, .2), 0), "head": (2 * wave(2 * t), 5 * wave(t, .3), 0)}
        self.rest_of(turns, t)
        self.legs(turns, (0, 0, 0))
        return self.table(turns)

    def looking(self, t):
        a = ease(np.sin(np.pi * t) * 1.8)
        y = a * np.tanh(2.2 * np.sin(2 * np.pi * t))
        turns = {"neck": (4 * a, 20 * y, 0), "head": (12 * a, 40 * y, 0)}
        self.rest_of(turns, t, 1 + 6 * a * (.5 + .5 * wave(4 * t)))
        self.legs(turns, (0, 0, 0))
        return self.table(turns)

    def feeding(self, t):
        a = ease(np.sin(np.pi * t) * 2.2)
        turns = {"pelvis": (4 * a, 0, 0), "neck": (-34 * a, 14 * a * wave(t), 0), "head": (-66 * a + 6 * a * wave(8 * t), 10 * a * wave(t), 0)}
        self.rest_of(turns, t, 1 + 2 * a)
        self.legs(turns, (0, 0, 0))
        return self.table(turns)

    def lying(self, u, t):
        a = ease(u)
        turns = {"root": (-78 * a, 0, 0), "neck": (32 * a, 6 * a * wave(t), 0), "head": (36 * a + 2 * wave(t) * a, 10 * a * wave(t, .1), 0)}
        for s, k in (("_R", 1), ("_L", -1)):
            turns["wing1" + s] = (0, 0, -k * 22 * a)
            turns["leg1" + s] = (20 * a, 0, 0)
        # It pivots over its toes and slides back a little.
        pivot = np.array([0, 0, -.06])
        shift = pivot - turn(-78 * a) @ pivot + np.array([0, .028 * a, .22 * a])
        return self.table(turns, shift)


def cycle_of(phase, duty, stride, lift):
    from motion import cycle
    return cycle(phase, duty, stride, lift, 8, 16)


class Penguin(Species):
    name = "penguin"
    size = .0052
    fine = .0011
    shade = .12
    triangles = (4000, 1100, 300)
    clips = Upright
    parts = [
        Sweep("trunk", cm([(5.5, 4, -9, 3, 6.4), (9.3, 10, -10.5, 9, 8.8), (10.4, 18, -9.6, 17, 9.4), (10, 27, -8.6, 26.5, 8.9), (8.6, 35, -7.6, 35, 7.7), (6.5, 41, -6.4, 42, 6.1), (5.1, 46, -5.4, 47.5, 4.8)]), [(0, "pelvis"), (4, "pelvis"), (5, "neck"), (6, "neck")], k=.02, caps=(.5, .7)),
        Sweep("head", cm([(4.8, 46.5, -5.5, 48.5, 4.6), (4.9, 49, -4.6, 54.5, 4.7), (4.5, 50, -.8, 58.6, 4.7), (6.4, 50.6, 4.6, 58.2, 3.9), (8.4, 51.2, 7.6, 56, 2.5)]), [(0, "neck"), (1, "head")], k=.035, caps=(.4, .6)),
        Sweep("bill", cm([(7.6, 51.2, 7, 55.4, 1.9), (10.4, 51.4, 10, 54.8, 1.35), (13, 51.2, 12.8, 53.8, .95), (14.8, 50.2, 15.1, 52.2, .5)]), [(0, "head")], k=.008, caps=(.5, .7)),
        ball("eye", .035, .551, .045, .0055, "head", k=.002),
        Tube("wing", tube_cm([(6.6, 37, 0, 2.3, 1.4), (8.9, 32, -.3, 3.1, 1), (10.4, 25.5, -1, 3.2, .85), (11, 19.5, -1.8, 2.6, .75), (11.1, 15, -2.5, 1.2, .65)]), [(0, "pelvis"), (.8, "wing1"), (1.6, "wing1"), (3, "wing2")], (0, 0, 1), k=.012, side=True, power=2.4),
        Sweep("leg", cm([(4, 9, -4, 9, 3, 4), (3.5, 5, -3.6, 5, 2.4, 4.2), (4.5, 2.4, -3.4, 2.4, 2.3, 4.3), (8.5, 1.2, -3.2, 1.4, 2.7, 4.5), (10.5, 0, -3, 0, 3.1, 4.6)]), [(0, "pelvis"), (1, "leg3"), (2, "leg4")], k=.012, side=True, caps=(1, .1)),
        Sweep("tail", cm([(-7, 3.4, -9.8, 7.4, 3), (-10, 1.8, -12.6, 4.6, 2.4), (-13.6, .9, -14.8, 2.5, 1.2)]), [(0, "pelvis")], k=.012, tint="rump")]
    joints = joints_cm({"pelvis": (-1, 12), "neck": (-.5, 42), "head": (0, 51), "wing1": (0, 36.5, 7.2), "wing2": (-1, 26, 10.3), "leg1": (-.5, 10.5, 4), "leg2": (1.5, 7.6, 4.1), "leg3": (-1.5, 4.6, 4.2), "leg4": (-.5, 2, 4.3)})
    ways = {**WAYS, "high": .5, "stride": .26, "duty": .6, "order": (0, 0), "lift": (.02, .022), "drop": .004, "bob": .002, "nod": 0.0, "sway": 9.0, "run": .4, "quick": .5, "foot": .08, "glide": (0, .3), "bend_leg": (10, -20, 10)}

    @classmethod
    def paint(cls, s):
        p, f, y, x = s.p * 100, s.f * 100, s.y * 100, np.abs(s.p[:, 0]) * 100
        slate, white, pink = rgb("34363a"), rgb("ebe6dc"), rgb("cf8f88")
        ragged = .5 * rough(s.p, .012)
        around = np.degrees(np.arctan2(x, f - .3)) + 14 * ragged       # 0 on the belly, 180 on the back
        belly = step(112, 104, around) * step(39.5, 38.2, y + ragged)
        c = mix(slate, white, belly)
        # The black band across the chest, which runs down both flanks.
        band = np.maximum(step(36.6, 35.8, y + ragged + .035 * x * x) * step(33, 33.8, y + ragged + .035 * x * x), step(84, 88, around) * step(98, 94, around) * step(34.5, 33.5, y)) * belly
        c = mix(c, slate, band)
        c = mix(c, slate, belly * step(.62, .75, rough(s.p, .013, 1)) * .7)
        head = s.share("head")
        # A white stripe from above the eye around the cheek to the throat.
        arc = np.hypot(f - 3.4, (y - 53.6) * .95) + .4 * ragged
        c = mix(c, white, head * step(3.5, 3.9, arc) * step(5.0, 4.6, arc) * step(6.5, 5.5, f) * step(1.2, 2.0, x + .25 * (56 - y)))
        c = mix(c, white, step(42, 43, y) * step(49.5, 48, y) * step(70, 60, around) * (1 - s.share("bill")))
        c = mix(c, rgb("232426"), head * step(3.6, 3.2, arc) * .8)
        t, _ = s.along("bill")
        bill = s.share("bill")
        c = mix(c, mix(pink, rgb("2b2a2b"), step(.35, .9, t)), bill)
        c = mix(c, pink, head * step(5.4, 6.2, f + .2 * (53 - y)) * step(3.0, 2.2, np.abs(y - 53)) * .8)
        wing = s.share("wing")
        c = mix(c, mix(slate, white, step(.1, -.5, s.n[:, 0]) * .8), wing)
        c = mix(c, rgb("3b3634"), s.share("leg") * step(3.8, 3.2, y))
        c, eye = s.eye(c, "8a4a30", gaze=75, pupil=30, ring=65, wide=1.3)
        feathers = np.sin(y * 9 + 2 * rough(s.p, .02)) * np.sin(x * 7) * .0001
        return c, .2 + eye + .2 * bill, lambda q: feathers + rough(q, .006, 1) * .0002
