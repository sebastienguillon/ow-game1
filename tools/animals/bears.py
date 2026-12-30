"""The bears of the great rocks: the brown bear (1.1 m at the shoulder) and the polar bear (1.25 m). Proportions measured in photos; the legs are straightened."""
from anatomy import Sweep, Tube, ball
from motion import Clips, ease, least_squares, turn, wave
from paint import mix, np, rgb, rough, step
from species import WAYS, Species, traced


def paws(at):
    return [Sweep("arm", at([(500, 300, 640, 300, .1, .1), (498, 400, 642, 400, .125, .17), (503, 480, 622, 480, .11, .18), (510, 550, 602, 550, .09, .175), (514, 610, 597, 610, .08, .17), (505, 645, 598, 648, .082, .17), (478, 668, 600, 672, .09, .17), (460, 690, 598, 690, .09, .17)]),
                  [(0, "chest"), (1, "arm1"), (1.5, "arm1"), (2.5, "arm2"), (4, "arm2"), (5, "arm3"), (6.2, "arm4")], k=.1, side=True, caps=(2, .12), power=2.2),
            Sweep("leg", at([(955, 260, 1090, 280, .1, .1), (930, 370, 1098, 380, .145, .165), (925, 460, 1080, 470, .135, .175), (938, 540, 1055, 545, .105, .17), (952, 600, 1047, 605, .083, .165), (942, 640, 1050, 645, .083, .165), (910, 668, 1052, 672, .088, .165), (885, 690, 1050, 690, .088, .165)]),
                  [(0, "pelvis"), (1, "leg1"), (1.6, "leg1"), (2.6, "leg2"), (3.6, "leg2"), (4.8, "leg3"), (6.2, "leg4")], k=.12, side=True, caps=(1, .12), power=2.2)]


LIMBS = {"arm1": (548, 380, .16), "arm2": (598, 480, .18), "arm3": (557, 628, .17), "arm4": (548, 664, .17), "leg1": (1030, 325, .13), "leg2": (955, 460, .17), "leg3": (1018, 622, .165), "leg4": (985, 664, .165)}
BEAR = {**WAYS, "stride": 1.15, "duty": .66, "order": (0, .2), "lift": (.1, .08), "drop": .03, "bob": .01, "nod": 4.0, "sway": 3.0, "toe": 26.0, "run": 1.9, "foot": .15, "roll": 20.0, "glide": (.16, .08), "bend_arm": (12, 30, -58), "bend_leg": (26, -24, 14), "ear": 10.0, "look": 42.0, "raise": 8.0,
        "neck": ("neck", "head"), "chew": .8, "bow": 6.0, "lie_arm": (-18, 82, 72, 0), "low_arm": (.1, .08, .06, .0), "lie_leg": (30, -40, 84, 0), "low_leg": (.13, .08, .06, .0), "lie_neck": 4.0, "lie_head": -8.0, "lie_aside": 12.0}

b = traced(500, 680, 690, -1)
w = traced(440, 680, 690, -1)


class Brown(Species):
    name = "bear"
    size = .0115
    fine = .0025
    shade = .34
    triangles = (7000, 1800, 420)
    at = b
    parts = [
        Sweep("trunk", b([(470, 225, 500, 420, .15), (540, 195, 560, 455, .205), (620, 152, 640, 470, .24), (700, 160, 710, 478, .26, 0, 2.1, .04), (790, 172, 790, 484, .275, 0, 2.1, .08), (880, 168, 880, 484, .28, 0, 2.1, .08), (960, 170, 965, 472, .27, 0, 2.1, .04), (1040, 192, 1030, 440, .245), (1095, 238, 1075, 415, .215), (1125, 285, 1108, 385, .15)]),
              [(0, "chest"), (3, "chest"), (4.7, "spine"), (6.5, "pelvis")], k=.1, caps=(.6, .5)),
        Sweep("neck", b([(570, 178, 560, 440, .2), (480, 205, 500, 430, .178), (420, 214, 440, 418, .158)]), [(0, "chest"), (1, "neck"), (2, "head")], k=.09, caps=(1, .8)),
        Sweep("head", b([(430, 215, 440, 405, .14), (370, 215, 385, 412, .152), (320, 232, 335, 412, .135), (285, 262, 300, 416, .108), (255, 299, 275, 420, .082), (226, 326, 246, 420, .067), (201, 346, 220, 412, .054)]), [(0, "head"), (6, "head")], k=.06, caps=(.7, .6), power=2.2),
        ball("cheek", .115, b.y(345), b.f(335), .06, "head", k=.07, tint="head", stretch=(.7, 1, 1.2)),
        ball("nose", 0, b.y(360), b.f(192), .036, "head", k=.015, side=False, stretch=(1.0, .75, .8)),
        Tube("ear", [(.1, b.y(228), b.f(398), .055, .035), (.126, b.y(206), b.f(396), .064, .028), (.143, b.y(188), b.f(394), .058, .022), (.152, b.y(177), b.f(393), .038, .017), (.156, b.y(172), b.f(393), .016, .01)], [(0, "head"), (.8, "ear")], (.6, -.3, .75), k=.03, side=True, cup=-.45),
        ball("eye", .09, b.y(330), b.f(283), .012, "head", k=.005),
        Sweep("stub", b([(1105, 300, 1118, 255, .05), (1132, 306, 1146, 278, .042), (1150, 318, 1162, 302, .022)]), [(0, "pelvis")], k=.05, tint="trunk"), *paws(b)]
    joints = b.joints({"pelvis": (1010, 290), "spine": (820, 290), "chest": (650, 290), "neck": (530, 300), "head": (425, 300), "ear": (397, 225, .1), **LIMBS})
    ways = {**BEAR, "high": 1.1, "muzzle": (b.f(200), b.y(410)), "food": (b.f(225), .06), "feed": (-38, -20), "lie_drop": .39}
    coat, light, dark, face = "6d472b", "a27a4e", "3c2618", "8f6b46"

    @classmethod
    def paint(cls, s):
        at, p, f, y = cls.at, s.p, s.f, s.y
        x = np.abs(p[:, 0])
        coat, light, dark, face = map(rgb, (cls.coat, cls.light, cls.dark, cls.face))
        c = mix(coat, light, np.clip(step(.0, .95, s.n[:, 1]) * .45 + .35 * rough(p, .22), 0, 1))
        c = mix(c, dark, step(at.y(470), at.y(620), y) * .7)
        c = mix(c, dark, np.clip(s.share("arm", "leg") * .25 + .2 * rough(p * [1, .5, 1], .05), 0, 1))
        h, v = s.along("head")
        head = s.share("head")
        c = mix(c, face, head * step(2.4, 4.0, h) * .8)
        nose = np.clip(s.share("nose") * 1.6, 0, 1)
        c = mix(c, rgb("1b1615"), nose)
        lips = head * step(3.2, 3.6, h) * np.exp(-((v + .52) / .07) ** 2)
        c = mix(c, rgb("1d1614"), lips * .85)
        ear = s.share("ear")
        c = mix(c, mix(light, dark, step(.0, .6, -s.n[:, 2]) * step(.8, .4, np.abs(s.along("ear")[1])) * .6), ear)
        c, eye = s.eye(c, "3b2415", gaze=45, pupil=18, ring=55, wide=1.7)
        claw = s.share("arm", "leg") * step(.055, .04, y) * step(.55, .7, -s.n[:, 2]) * step(.45, .8, np.cos(p[:, 0] * 2 * np.pi / .037))
        c = mix(c, rgb(cls.claws), claw)
        c *= (1 + .09 * rough(p * [1, .4, .5], .025, 2))[:, None]
        skin = np.clip(1 - nose - eye, 0, 1) * (1 - .6 * head * step(2.4, 4, h))

        def relief(q):
            return (rough(q * [1.4, .5, .55], .028, 3) * .0042 + rough(q, .12) * .004) * skin - lips * .003
        return c, .08 + eye + .4 * nose, relief

    claws = "b7a88a"


class Polar(Brown):
    name = "polar"
    at = w
    parts = [
        Sweep("trunk", w([(470, 238, 500, 425, .14), (540, 214, 560, 455, .19), (620, 197, 640, 470, .23), (700, 187, 710, 478, .255, 0, 2.1, .04), (790, 173, 790, 486, .28, 0, 2.1, .08), (880, 165, 880, 486, .29, 0, 2.1, .08), (960, 170, 965, 475, .28, 0, 2.1, .04), (1040, 196, 1030, 445, .255), (1095, 243, 1075, 415, .22), (1125, 290, 1108, 387, .15)]),
              [(0, "chest"), (3, "chest"), (4.7, "spine"), (6.5, "pelvis")], k=.1, caps=(.6, .5)),
        Sweep("neck", w([(565, 208, 560, 440, .185), (470, 218, 490, 415, .15), (400, 222, 420, 392, .128), (350, 222, 365, 374, .115)]), [(0, "chest"), (1, "neck"), (2.4, "neck"), (3, "head")], k=.09, caps=(1, .8)),
        Sweep("head", w([(355, 220, 365, 370, .108), (310, 218, 322, 372, .12), (270, 232, 282, 372, .102), (235, 260, 248, 373, .076), (205, 288, 220, 373, .057), (180, 309, 194, 370, .048), (160, 324, 172, 364, .038)]), [(0, "head"), (6, "head")], k=.05, caps=(.7, .6), power=2.2),
        ball("nose", 0, w.y(334), w.f(155), .03, "head", k=.015, side=False, stretch=(1.0, .75, .8)),
        Tube("ear", [(.085, w.y(228), w.f(336), .036, .028), (.106, w.y(209), w.f(334), .045, .022), (.118, w.y(197), w.f(333), .038, .018), (.124, w.y(189), w.f(332), .02, .012)], [(0, "head"), (.8, "ear")], (.6, -.3, .75), k=.025, side=True, cup=-.4),
        ball("eye", .08, w.y(281), w.f(245), .0125, "head", k=.005),
        Sweep("stub", w([(1105, 300, 1118, 262, .05), (1132, 306, 1146, 284, .04), (1148, 318, 1158, 304, .02)]), [(0, "pelvis")], k=.05, tint="trunk"), *paws(w)]
    joints = w.joints({"pelvis": (1010, 295), "spine": (820, 295), "chest": (650, 300), "neck": (520, 310), "head": (362, 296), "ear": (336, 225, .09), **LIMBS})
    ways = {**BEAR, "high": 1.25, "stride": 1.35, "run": 2.1, "foot": .18, "muzzle": (w.f(158), w.y(366)), "food": (w.f(215), .06), "feed": (-42, -10), "lie_drop": .43, "nod": 5.0}
    coat, light, dark, face, claws = "ddd2ba", "efe8d8", "c9b893", "e6ddc9", "4a4038"


# --- the giant panda ---------------------------------------------------------------------------------------------------------------------------------------------
class Eats(Clips):
    """The panda sits upright and eats bamboo, which it holds in both paws; everywhere else the stalk is shrunk to nothing."""

    def table(self, turns, shift=(0, 0, 0), stick=None):
        out = super().table(turns, shift)
        i = self.rig.number["stick"]
        out[i] = 0
        out[i, :, 3] = [0, .3, 0]
        if stick is not None:
            r, at, large = stick
            out[i, :, :3] = r * large
            out[i, :, 3] = at - r @ self.rig.rest["stick"] * large
        return out

    def hand(self, turns, shift, side, target, prior):
        """Brings a paw to a place in the animal's space."""
        names = ["arm%d%s" % (i, side) for i in (1, 2, 3)]
        sign = 1 if side == "_R" else -1

        def set_to(a):
            turns[names[0]], turns[names[1]], turns[names[2]] = (a[0], 0, a[1] * sign), (a[2], 0, 0), (a[3], 0, 0)
            return self.rig.pose(turns, shift)["arm4" + side][1]
        prior = np.array(prior, float)
        a = least_squares(lambda a: np.concatenate([(set_to(a) - target) * 40, (a - prior) * .02]), prior).x
        set_to(a)

    def lying(self, u, t):
        got = {}
        self.table = lambda turns, shift=(0, 0, 0): got.update(turns=turns, shift=shift)       # the sitting body, before it becomes a table
        try:
            super().lying(u, t)
        finally:
            del self.table
        turns, shift = got["turns"], got["shift"]
        up = ease((u - .6) / .4)
        if up <= 0:
            return self.table(turns, shift)
        turns["head"] = (turns["head"][0] + 3 * wave(6 * t) * up, 5 * wave(t) * up, 0)
        bite = .5 + .5 * np.cos(4 * np.pi * t)                     # to the mouth and down again, twice
        r, o = self.rig.pose(turns, shift)["head"]
        mouth = o + r @ (np.array([0, self.w["muzzle"][1], -self.w["muzzle"][0] - .02]) - self.rig.rest["head"])
        at = mouth + np.array([0, -.03 - .13 * (1 - bite), -.02 + .02 * bite])
        rest = {s: turns["arm1" + s] for s in ("_R", "_L")}
        for s, sign in (("_R", 1), ("_L", -1)):
            low = self.rig.pose(turns, shift)["arm4" + s][1]
            self.hand(turns, shift, s, low * (1 - up) + (at + [sign * .13, -.02, .03]) * up, (20, -10, 50, 20))
        return self.table(turns, shift, (turn(0, 0, 14 + 5 * wave(t)), at, up))


pa = traced(640, 680, 690, -1)


class Panda(Brown):
    name = "panda"
    size = .0105
    at = pa
    clips = Eats
    parts = [
        Sweep("trunk", pa([(470, 225, 500, 430, .15), (540, 200, 560, 470, .19), (620, 188, 640, 492, .222), (700, 186, 710, 505, .245, 0, 2.1, .04), (790, 184, 790, 515, .262, 0, 2.1, .08), (880, 184, 880, 512, .265, 0, 2.1, .08), (960, 192, 965, 492, .252, 0, 2.1, .04), (1040, 218, 1030, 455, .225), (1095, 262, 1075, 425, .185), (1122, 310, 1105, 392, .125)]),
              [(0, "chest"), (3, "chest"), (4.7, "spine"), (6.5, "pelvis")], k=.09, caps=(.6, .5)),
        Sweep("neck", pa([(560, 196, 560, 445, .185), (480, 196, 500, 435, .17), (420, 190, 440, 425, .155)]), [(0, "chest"), (1, "neck"), (2, "head")], k=.09, caps=(1, .8)),
        Sweep("head", pa([(435, 185, 440, 405, .13), (380, 158, 388, 425, .172), (325, 168, 338, 428, .165), (285, 212, 300, 424, .13), (258, 268, 272, 416, .088), (236, 306, 248, 408, .064), (221, 330, 232, 396, .05)]), [(0, "head"), (6, "head")], k=.05, caps=(.7, .55), power=2.2),
        ball("cheek", .12, pa.y(330), pa.f(352), .07, "head", k=.08, tint="head", stretch=(.8, 1.1, 1.1)),
        ball("nose", 0, pa.y(338), pa.f(218), .028, "head", k=.014, side=False, stretch=(1.1, .7, .8)),
        Tube("ear", [(.1, pa.y(190), pa.f(392), .05, .035), (.128, pa.y(168), pa.f(390), .058, .028), (.146, pa.y(150), pa.f(388), .052, .022), (.156, pa.y(139), pa.f(387), .034, .017), (.16, pa.y(134), pa.f(387), .014, .01)], [(0, "head"), (.8, "ear")], (.7, -.4, .6), k=.025, side=True, cup=-.4),
        ball("eye", .09, pa.y(290), pa.f(276), .0105, "head", k=.004),
        Sweep("stub", pa([(1100, 318, 1112, 270, .05), (1126, 326, 1140, 292, .042), (1142, 338, 1154, 318, .022)]), [(0, "pelvis")], k=.05, tint="trunk"),
        Tube("stick", [(0, .5, 1.1, .013, .013), (.12, .5, 1.1, .013, .013), (.3, .5, 1.1, .01, .01), (.36, .5, 1.1, .006, .006)], [(0, "stick")], (0, 1, 0), k=.004),
        Tube("leaf", [(.24, .505, 1.1, .006, .009), (.27, .53, 1.12, .016, .009), (.3, .57, 1.14, .012, .009), (.32, .6, 1.15, .004, .006)], [(0, "stick")], (0, 0, 1), k=.004, side=True),
        Tube("leaf", [(.33, .5, 1.1, .006, .009), (.37, .49, 1.07, .015, .009), (.41, .46, 1.04, .011, .009), (.44, .43, 1.02, .004, .006)], [(0, "stick")], (0, 0, 1), k=.004, side=True), *paws(pa)]
    joints = {**pa.joints({"pelvis": (1000, 310), "spine": (820, 310), "chest": (650, 310), "neck": (530, 310), "head": (425, 300), "ear": (391, 190, .1), **LIMBS}), "stick": np.array([0, .5, -1.1])}
    ways = {**BEAR, "high": .8, "stride": .85, "run": 1.4, "foot": .11, "sway": 5.0, "nod": 5.0, "muzzle": (pa.f(222), pa.y(388)), "food": (pa.f(240), .05), "feed": (-34, -20),
            "lie_pitch": 58.0, "lie_drop": .385, "lie_neck": -20.0, "lie_head": -34.0, "lie_arm": (-10, 30, 20, 20), "low_arm": (.3, .1, .05, .0), "lie_leg": (88, 62, 100, 100), "low_leg": (.17, .11, .09, .09), "lie_aside": 26.0}

    @classmethod
    def paint(cls, s):
        at, p, f, y = cls.at, s.p, s.f, s.y
        white, black = rgb("e7e0d0"), rgb("26221f")
        c = mix(white, rgb("cdbf9f"), np.clip(.35 + .4 * rough(p, .2) + step(.35, .25, y) * .4, 0, 1))
        band = step(at.f(660), at.f(630), f + .12 * (y - at.y(190)) + .02 * rough(p, .06)) * step(at.f(470), at.f(490), f) * (1 - s.share("head"))
        dark = np.clip(s.share("arm") * step(at.y(250), at.y(300), y) + band + s.share("leg") * step(at.y(400), at.y(440), y + .02 * rough(p, .06)), 0, 1)
        dark = np.maximum(dark, step(-.5, -.85, s.n[:, 1]) * step(at.f(700), at.f(660), f) * (1 - s.share("head")))
        c = mix(c, black, dark)
        h, v = s.along("head")
        head = s.share("head")
        # The patches around the eyes hang down to the outside.
        u, w = (f - at.f(282)) + .55 * (y - at.y(296)), (y - at.y(296)) - .55 * (f - at.f(282))
        patch = head * step(1.12, .88, np.sqrt((u / .034) ** 2 + (w / .05) ** 2) + .1 * rough(p, .03)) * step(.03, .045, np.abs(p[:, 0]))
        c = mix(c, black, np.maximum(patch, s.share("ear")))
        nose = np.clip(s.share("nose") * 1.6, 0, 1)
        lips = head * step(4.0, 4.6, h) * np.exp(-((v + .5) / .07) ** 2)
        c = mix(c, rgb("171414"), np.maximum(nose, lips * .8))
        c, eye = s.eye(c, "3b2415", gaze=40, pupil=20, ring=60, rim="0f0c0b", wide=1.4)
        green = s.share("stick", "leaf")
        c = mix(c, mix(rgb("7d8a3e"), rgb("5f7f35"), s.share("leaf")), green)
        skin = np.clip(1 - nose - eye - green, 0, 1)
        c *= (1 + .08 * skin * rough(p * [1, .4, .5], .022, 2))[:, None]
        return c, .08 + eye + .4 * nose + .1 * green, lambda q: (rough(q * [1.4, .5, .55], .026, 3) * .0036 + rough(q, .1) * .003) * skin - lips * .002
