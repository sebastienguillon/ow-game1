"""The Asian elephant, a bull of 2.9 m at the shoulder. Drawn after Muybridge's plates 732 and 733 of 1887 (public domain)."""
from anatomy import Sweep, Tube, ball
from motion import Clips, wave
from paint import mix, np, rgb, rough, step
from species import WAYS, Species, traced

at = traced(228, 650, 752, -1)                                 # pixels per metre, the pixel of f = 0, that of the ground, which way the animal on the photo looks

BODY = [
    Sweep("trunk", at([(500, 92, 452, 400, .36), (560, 92, 500, 470, .47), (640, 75, 600, 500, .59, 0, 2.2, .06), (720, 70, 700, 522, .66, 0, 2.2, .1), (800, 78, 795, 512, .65, 0, 2.2, .1), (880, 97, 870, 500, .58, 0, 2.2, .06), (955, 142, 935, 490, .50),
                       (1005, 200, 985, 465, .40), (1030, 255, 1016, 420, .28)]), [(0, "chest"), (2, "chest"), (4, "spine"), (6, "pelvis")], k=.12, caps=(1, .35)),
    Sweep("head", at([(505, 95, 440, 370, .33), (455, 62, 415, 330, .35), (400, 38, 392, 318, .38, 0, 2.3), (335, 46, 350, 320, .37, 0, 2.4), (283, 92, 302, 322, .33, 0, 2.4), (242, 160, 268, 335, .25), (214, 225, 254, 350, .19), (202, 310, 249, 395, .155), (198, 380, 243, 420, .135),
                       (196, 470, 235, 480, .108), (194, 550, 228, 560, .092), (183, 610, 216, 610, .08), (173, 655, 204, 650, .07), (170, 690, 196, 690, .06)]),
          [(0, "neck"), (1.2, "head"), (6, "head"), (7.2, "nose1"), (8.6, "nose1"), (9.4, "nose2"), (10, "nose2"), (11, "nose3"), (12, "nose3"), (13, "nose4")], k=.1, caps=(.6, .5)),
    ball("dome", .14, at.y(78), at.f(385), .19, "head", k=.16, tint="head"),
    ball("cheek", .24, at.y(235), at.f(345), .17, "head", k=.22, tint="head", stretch=(.8, 1.1, 1.2)),
    ball("brow", .27, at.y(155), at.f(300), .1, "head", k=.12, tint="head", stretch=(.8, .8, 1.3)),
    Sweep("ear", at([(446, 128, 440, 300, .04, .36), (470, 100, 458, 322, .034, .43), (500, 98, 492, 300, .03, .49), (532, 116, 530, 262, .028, .54), (556, 150, 556, 228, .026, .57), (566, 172, 566, 204, .022, .585)]), [(0, "head"), (.6, "head"), (1.8, "ear")], k=.03, side=True, caps=(1, 1), power=2.6),
    Sweep("arm", at([(500, 180, 610, 260, .1, .3), (470, 290, 604, 330, .17, .38), (455, 390, 598, 410, .185, .4), (450, 480, 575, 490, .175, .39), (452, 560, 550, 560, .16, .38), (453, 630, 535, 630, .15, .37), (448, 690, 532, 690, .15, .37), (434, 728, 540, 728, .175, .37), (431, 752, 544, 752, .185, .37)]),
          [(0, "chest"), (1.2, "arm1"), (3, "arm1"), (4, "arm2"), (5, "arm2"), (5.7, "arm3"), (6.4, "arm3"), (7.2, "arm4")], k=.14, side=True, caps=(2, .1), power=2.2),
    Sweep("leg", at([(900, 190, 1000, 230, .1, .2), (874, 310, 1030, 310, .22, .3), (868, 410, 1035, 400, .24, .34), (868, 490, 1014, 500, .215, .36), (874, 560, 988, 575, .185, .36), (882, 625, 975, 635, .155, .36), (880, 685, 972, 688, .15, .36), (867, 730, 980, 730, .17, .36), (864, 752, 984, 752, .18, .36)]),
          [(0, "pelvis"), (1.2, "leg1"), (2.6, "leg1"), (3.8, "leg2"), (4.8, "leg2"), (5.6, "leg3"), (6.4, "leg3"), (7.2, "leg4")], k=.14, side=True, caps=(2, .1), power=2.2),
    Sweep("tail", at([(985, 215, 1012, 185, .07), (1028, 250, 1056, 232, .055), (1052, 330, 1077, 322, .038), (1080, 420, 1100, 415, .028), (1092, 500, 1110, 500, .022), (1090, 565, 1104, 568, .018), (1080, 620, 1108, 625, .024), (1078, 660, 1098, 664, .014)]), [(0, "pelvis"), (1, "pelvis"), (1.8, "tail1"), (3, "tail1"), (4, "tail2")], k=.08),
    Tube("tusk", [(.13, 1.9, 1.62, .045, .045), (.15, 1.72, 1.8, .043, .043), (.175, 1.6, 1.98, .037, .037), (.185, 1.55, 2.15, .028, .028), (.18, 1.57, 2.27, .013, .013)], [(0, "head")], (1, 0, 0), k=.02, side=True),
    ball("eye", .355, at.y(186), at.f(306), .034, "head", k=.012)]

JOINTS = at.joints({
    "pelvis": (930, 260), "spine": (800, 250), "chest": (640, 260), "neck": (505, 220), "head": (430, 200), "nose1": (235, 285), "nose2": (218, 430), "nose3": (212, 540), "nose4": (198, 620), "ear": (445, 190, .39), "tail1": (1035, 250), "tail2": (1090, 440),
    "arm1": (545, 320, .37), "arm2": (512, 480, .39), "arm3": (492, 640, .37), "arm4": (488, 700, .37), "leg1": (960, 330, .3), "leg2": (905, 490, .36), "leg3": (930, 640, .36), "leg4": (925, 700, .36)})


GREY, PINK, DUST = rgb("6f6862"), rgb("a58674"), rgb("93836f")


class Trunk(Clips):
    """An elephant eats and drinks with its trunk: down to the ground, up to the mouth and back."""

    # When (0 to 1), and how far the head and the four pieces of the trunk are turned (+: forwards).
    MEAL = np.array([(0, 0, 4, 2, 6, 14), (.14, -5, 8, 10, 10, -12), (.26, -5, -4, 6, 16, 22), (.38, -4, 2, -10, -22, -30), (.5, 3, 14, -46, -78, -58), (.6, 5, 12, -62, -84, -62), (.7, 5, 12, -60, -84, -58), (.84, 1, 12, -26, -36, -18), (1, 0, 4, 2, 6, 14)], float)

    def feeding(self, t):
        a = [np.interp((t + d) % 1.0, self.MEAL[:, 0], self.MEAL[:, 1 + i]) for i in range(5) for d in (-.04, 0, .04)]
        a = np.mean(np.reshape(a, (5, 3)), axis=1)
        turns = {}
        self.extras(turns, t, 1, 2)
        turns["head"] = (a[0], 2 * wave(t), 0)
        for i in range(4):
            turns["nose%d" % (i + 1)] = (a[1 + i], 5 * wave(t, .1 * i), 0)
        self.legs(turns, (0, 0, 0))
        return self.table(turns)


class Elephant(Species):
    name = "elephant"
    size = .022
    shade = .6
    parts, joints = BODY, JOINTS
    ways = {**WAYS, "high": 2.9, "stride": 1.9, "duty": .68, "order": (0, .2), "lift": (.2, .13), "drop": .05, "bob": .012, "nod": 2.0, "toe": 22.0, "run": 2.6, "bend_arm": (22, 10, -45), "bend_leg": (22, -22, 6), "tail": 14.0, "ear": 26.0, "look": 22.0, "raise": 5.0,
            "foot": .16, "roll": 18.0, "glide": (.12, .05), "lies": False}
    clips = Trunk

    @classmethod
    def paint(cls, s):
        p = s.p
        c = mix(GREY, DUST, step(-.6, 1.4, rough(p, .5)) * .4 + step(1.6, 2.7, s.y) * .25)
        c = c * (1 + .06 * rough(p, .06))[:, None]
        # Without colour on the trunk, the ears and the cheeks, as old Asian elephants are.
        t, _ = s.along("head")
        pale = s.share("ear") * step(-.2, 1.2, rough(p, .09) + 1.2 * step(1.75, 1.35, s.y)) + s.share("head") * step(.1, 1.3, rough(p, .11) + .9 * step(5.0, 7.5, t) - 1.2 * step(8.5, 10, t)) * .7
        c = mix(c, PINK, np.clip(pale, 0, .8))
        c = mix(c, GREY * .62, step(.35, .0, s.y) * .5)
        nails = (s.share("arm", "leg") > .5) & (s.y < .11) & (s.n[:, 2] < -.25) & (np.abs((np.degrees(np.arctan2(s.n[:, 0], -s.n[:, 2])) + 11) % 22 - 11) < 7.5)
        c[nails] = rgb("b3a184")
        c = mix(c, rgb("d8ccb0"), s.share("tusk"))
        c = mix(c, rgb("1a1310"), s.share("eye"))
        gloss = .12 + .75 * s.share("eye") + .4 * s.share("tusk")
        hide = 1 - s.share("eye", "tusk")

        def relief(q):
            """Wrinkles: rings around trunk and legs, a net everywhere else."""
            ring = np.sin(q[:, 1] * 140 + 2.5 * rough(q, .22)) * s.share("head") * step(6.0, 8.0, t) * .0014
            legs = np.sin(q[:, 1] * 120 + 7 * rough(q, .16)) * s.share("arm", "leg") * .0005
            net = np.abs(rough(q, .045)) * .0022 + rough(q, .16) * .0025
            return (ring + legs + net) * hide
        return c, gloss, relief
