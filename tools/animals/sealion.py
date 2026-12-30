"""The Californian sea lion, 1.8 m long, propped up on its front flippers. Forms after photos."""
from anatomy import Sweep, Tube, ball
from motion import Clips, ease, turn, wave
from paint import mix, np, rgb, rough, step
from species import WAYS, Species, cm, joints_cm, tube_cm


class Swims(Clips):
    """It walks on its flippers by throwing its body forwards, and swims with them as with wings (clip "swim": its back at height 0, in the water)."""

    def list(self):
        w = self.w
        return {"walk": lambda: ([self.hop(i / 20) for i in range(20)], w["stride"]), "run": lambda: ([self.hop(i / 12) for i in range(12)], w["run"]),
                "stand": lambda: self.slow(6, self.standing), "look": lambda: self.slow(7, self.looking), "feed": lambda: self.slow(6, self.begging),
                "lie": lambda: self.slow(8, lambda t: self.lying(1.0, t)), "down": lambda: ([self.lying(i / 15, 0) for i in range(16)], 0),
                "swim": lambda: ([self.swim(i / 30) for i in range(30)], w["swim"])}

    def planted(self, turns, shift=(0, 0, 0), feet=None, low=None):
        """The front flippers stay where they are, whatever the chest does."""
        for s, k in (("_R", 1), ("_L", -1)):
            foot, tilt = (feet or {}).get(s, ((0, 0, 0), 0))
            self.rig.leg(turns, shift, "arm", s, foot, tilt)
        return self.table(turns, shift)

    def standing(self, t):
        b = wave(2 * t)
        return self.planted({"spine": (.8 * b, 0, 0), "chest": (.8 * b, 2 * wave(t), 0), "neck": (2 * wave(t), 4 * wave(t, .1), 0), "head": (3 * wave(t, .2), 5 * wave(t, .2), 0)})

    def looking(self, t):
        a = ease(np.sin(np.pi * t) * 1.8)
        y = a * np.tanh(2.2 * np.sin(2 * np.pi * t))
        return self.planted({"spine": (2 * a, 0, 0), "chest": (5 * a, 10 * y, 0), "neck": (10 * a, 24 * y, 0), "head": (2 * a, 28 * y, 0)})

    def begging(self, t):
        """Nose up, and a bark now and then."""
        a = ease(np.sin(np.pi * t) * 2.2)
        bark = max(0.0, np.sin(2 * np.pi * 5 * t)) ** 3 * a
        return self.planted({"spine": (3 * a, 0, 0), "chest": (6 * a, 0, 0), "neck": (22 * a + 5 * bark, 6 * a * wave(t), 0), "head": (24 * a + 9 * bark, 6 * a * wave(t), 0)})

    def hop(self, t):
        """Both flippers forwards at once, then the hindquarters follow."""
        w = self.w
        swing = max(0.0, np.sin(2 * np.pi * t))
        f = .5 * w["stride"] * .55 * -np.cos(2 * np.pi * t) if t < .5 else .5 * w["stride"] * .55 * (1 - 4 * (t - .5))
        turns = {"pelvis": (3 * wave(t, .1), 0, 0), "spine": (6 * swing - 2, 0, 0), "chest": (6 * swing - 4, 0, 0), "neck": (-9 * swing + 4, 0, 0), "head": (-3 * swing, 0, 0)}
        for s in ("_R", "_L"):
            turns["leg1" + s] = (0, 6 * wave(t, .3) * (1 if s == "_R" else -1), 0)
        return self.planted(turns, (0, .035 * swing + .02 * max(0.0, -np.sin(2 * np.pi * t)), 0), {s: ((0, .07 * swing, -f), -30 * swing) for s in ("_R", "_L")})

    def lying(self, u, t):
        a = ease(u)
        b = wave(t)
        turns = {"spine": (-13 * a, 0, 0), "chest": (-24 * a + .8 * b * a, 6 * a, 0), "neck": (-14 * a, 10 * a, 0), "head": (32 * a, 8 * a + 6 * a * b, 0)}
        for s, k in (("_R", 1), ("_L", -1)):
            turns["arm1" + s] = (20 * a, 0, -k * 20 * a)
            turns["arm2" + s] = (-10 * a, 0, -k * 35 * a)
        shift = (0, -.015 * a, 0)
        # The flippers lie flat on the ground beside the chest.
        for s, k in (("_R", 1), ("_L", -1)):
            low = self.rig.pose(turns, shift)["arm1" + s][1]
            turns["arm1" + s] = np.asarray(turn(35 * a, 0, -k * 30 * a))
            up = self.rig.pose(turns, shift)["arm1" + s][0]
            turns["arm2" + s] = up.T @ turn(-55 * a, 0, -k * 48 * a)
            up = up @ turns["arm2" + s]
            turns["arm3" + s] = up.T @ turn(-20 * a, 0, -k * 8 * a)
            up = up @ turns["arm3" + s]
            turns["arm4" + s] = up.T
        return self.table(turns, shift)

    def swim(self, t):
        s1 = wave(t)
        turns = {"root": (-14 + 3 * wave(t, .5), 0, 0), "spine": (-14 + 3 * wave(t, .3), 0, 0), "chest": (-20 + 3 * wave(t, .15), 0, 0), "neck": (14 + 3 * wave(t), 5 * wave(t), 0), "head": (20, 4 * wave(t), 0)}
        for s, k in (("_R", 1), ("_L", -1)):
            turns["arm1" + s] = (-20 - 25 * s1, 0, k * (-6 + 26 * wave(t, .25)))
            turns["arm2" + s] = (-25, 0, k * (-8 + 20 * wave(t, .15)))
            turns["leg1" + s] = (18 + 10 * wave(t, .4), 0, 0)
        return self.table(turns, (0, -.62, 0))


class SeaLion(Species):
    name = "sealion"
    size = .0105
    fine = .002
    shade = .24
    triangles = (6000, 1500, 380)
    clips = Swims
    parts = [
        Sweep("trunk", cm([(52, 77, 74, 56, 15.5), (33, 68, 61, 38, 20.5), (11, 57, 37, 17, 24), (-14, 45, 0, 6, 24.5), (-38, 34, -34, 3, 20.5), (-58, 24, -56, 2.5, 14.5), (-74, 16, -73, 3, 9), (-85, 11, -85, 3.5, 5)]), [(0, "chest"), (1.2, "chest"), (2.4, "spine"), (3.2, "spine"), (4.4, "pelvis")], k=.05, caps=(.6, 1)),
        Sweep("neck", cm([(38, 71, 66, 46, 18.5), (51, 81, 75, 62, 14), (59, 92, 80, 76, 11)]), [(0, "chest"), (1, "neck"), (2, "head")], k=.12, caps=(.6, .5)),
        Sweep("head", cm([(60, 94, 77, 78, 10), (71, 103, 82, 84, 9.6), (81, 104.5, 87, 86, 7.8), (90, 100.5, 91.5, 87, 6), (97, 96.5, 96.5, 87.5, 4.9), (101.5, 94, 100, 88.8, 3.4)]), [(0, "head"), (5, "head")], k=.06, caps=(.5, .7)),
        ball("nose", 0, .935, 1.022, .016, "head", k=.01, side=False, stretch=(1.1, .8, .8)),
        Tube("ear", tube_cm([(7.8, 93, 71, 1.2, 1.2), (9.6, 91.5, 68.5, 1, 1), (10.6, 89.5, 66.5, .5, .5)]), [(0, "head")], (0, 0, 1), k=.008, side=True, tint="head"),
        ball("eye", .07, .965, .865, .0165, "head", k=.005),
        Tube("arm", tube_cm([(15, 42, 41, 9, 6), (19, 29, 39, 8.5, 5.2), (21.5, 16, 35.5, 7.5, 4), (23, 7, 32, 8, 2.8), (28, 3, 28, 10, 1.9), (38, 1.6, 20, 9.5, 1.5), (48, 1.4, 11, 6, 1.3), (54, 1.3, 5, 2.4, 1.1)]), [(0, "chest"), (.6, "arm1"), (1.2, "arm2"), (2, "arm2"), (2.8, "arm3"), (3.6, "arm4")], (.35, 0, 1), k=.05, side=True),
        Tube("flipper", tube_cm([(4.5, 8, -74, 5.5, 3.6), (8, 5, -82, 6, 2.6), (12, 2.6, -90, 8, 1.7), (17, 1.7, -99, 8.5, 1.3), (22, 1.4, -108, 4, 1.1)]), [(0, "pelvis"), (.8, "leg1")], (1, 0, .3), k=.03, side=True)]
    joints = joints_cm({"pelvis": (-42, 18), "spine": (-6, 29), "chest": (26, 45), "neck": (52, 64), "head": (68, 88), "arm1": (40, 41, 15), "arm2": (38, 26, 19.5), "arm3": (32, 7, 23), "arm4": (28, 3, 28), "leg1": (-75, 8, 5)})
    ways = {**WAYS, "high": .9, "stride": .62, "run": .8, "swim": 1.5}

    @classmethod
    def paint(cls, s):
        p, y = s.p, s.y
        c = mix(rgb("3e332c"), rgb("66523f"), np.clip(step(-.1, -.8, s.n[:, 1]) * .5 + .35 * rough(p, .2) + .2, 0, 1))
        flat = s.share("arm") * step(.14, .05, y) + s.share("flipper")
        c = mix(c, rgb("2a2422"), np.clip(flat, 0, 1) * .85)
        h, v = s.along("head")
        head = s.share("head")
        c = mix(c, rgb("6e5a47"), head * step(2.8, 4.2, h) * .5)
        nose = np.clip(s.share("nose") * 1.6, 0, 1)
        mouth = head * step(3.2, 3.6, h) * np.exp(-((v + .42) / .06) ** 2)
        c = mix(c, rgb("14110f"), np.maximum(nose, mouth * .8))
        spots = head * step(3.6, 4.0, h) * step(.3, .8, np.sin(s.f * 520) * np.sin(y * 520)) * step(-.35, -.2, v) * step(.4, .2, v)
        c = mix(c, rgb("201a16"), spots * .7)
        c, eye = s.eye(c, "1f1510", gaze=60, pupil=30, ring=70, wide=1.25)
        toes = np.sin(np.arctan2(np.abs(p[:, 0]) - .2, s.f + .2) * 26) * np.clip(flat, 0, 1)
        # Wet: it shines.
        return c, .5 + .4 * eye + .2 * nose, lambda q: rough(q * [1, .5, .5], .02, 2) * .0005 + toes * .0008 - mouth * .002
