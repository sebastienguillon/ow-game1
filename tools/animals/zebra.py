"""Grévy's zebra, named after the president of France who was given one in 1882: narrow stripes, a white belly, round ears. 1.5 m at the shoulder. Proportions measured in a photo from the side."""
from anatomy import Sweep, Tube, ball
from paint import mix, np, rgb, rough, step
from species import WAYS, Species, traced

at = traced(300, 300, 595, 1)

NECK = [(0, "chest"), (1.2, "neck"), (2, "neck"), (3, "neck2"), (4, "head")]
BODY = [
    Sweep("trunk", at([(518, 258, 530, 325, .1), (500, 215, 520, 350, .15), (472, 180, 495, 368, .195), (430, 152, 455, 374, .235), (380, 156, 400, 372, .27, 0, 2.2, .04), (330, 158, 335, 382, .30, 0, 2.2, .08), (280, 146, 275, 378, .31, 0, 2.2, .1), (230, 129, 232, 352, .30, 0, 2.2, .06), (180, 113, 197, 335, .27),
                       (130, 113, 152, 330, .25), (88, 134, 104, 320, .2), (58, 160, 78, 295, .14), (46, 185, 62, 260, .08)]), [(0, "chest"), (5, "chest"), (6.5, "spine"), (8.5, "pelvis")], k=.06, caps=(.5, .5)),
    Sweep("neck", at([(405, 162, 540, 318, .14), (452, 136, 574, 270, .115), (502, 108, 597, 232, .095), (550, 87, 610, 205, .085), (592, 72, 625, 172, .078)]), NECK, k=.06, caps=(1, .8)),
    Sweep("head", at([(618, 72, 582, 118, .07), (662, 102, 602, 162, .092), (686, 141, 632, 189, .074), (705, 181, 667, 214, .054), (723, 207, 690, 237, .054), (729, 221, 703, 244, .042)]), [(0, "head"), (5, "head")], k=.04, caps=(.8, .8), power=2.3),
    ball("brow", .07, at.y(112), at.f(652), .03, "head", k=.035, tint="head", stretch=(.8, 1, 1.2)),
    Tube("ear", [(.045, at.y(76), at.f(606), .025, .02), (.062, at.y(58), at.f(602), .045, .014), (.08, at.y(36), at.f(598), .052, .012), (.095, at.y(18), at.f(596), .036, .01), (.1, at.y(9), at.f(595), .012, .008)], [(0, "head"), (.8, "ear")], (1, -.3, .45), k=.012, side=True, cup=-.5),
    ball("eye", .083, at.y(121), at.f(652), .0185, "head", k=.006),
    Sweep("mane", at([(402, 150, 410, 166, .015), (442, 112, 460, 142, .022), (492, 80, 510, 114, .024), (542, 56, 558, 94, .024), (584, 42, 598, 82, .022), (618, 46, 616, 80, .016)]), [(0, "chest"), (1.2, "neck"), (2.2, "neck"), (3.2, "neck2"), (4.4, "head")], k=.01, power=2.6),
    Sweep("arm", at([(524, 235, 440, 230, .06, .1), (540, 315, 436, 315, .085, .14), (520, 365, 447, 365, .08, .15), (508, 400, 457, 400, .064, .145), (504, 440, 464, 440, .051, .14), (503, 474, 466, 476, .046, .14), (500, 493, 470, 495, .04, .14), (498, 520, 474, 520, .033, .135),
                     (500, 547, 475, 545, .034, .135), (505, 560, 474, 556, .041, .135), (508, 572, 482, 571, .036, .135), (517, 582, 480, 581, .045, .135), (524, 595, 478, 595, .055, .135)]),
          [(0, "chest"), (1.2, "arm1"), (1.8, "arm1"), (2.6, "arm2"), (4.4, "arm2"), (5.6, "arm3"), (8, "arm3"), (9.2, "arm4")], k=.05, side=True, caps=(2, .1)),
    Sweep("leg", at([(185, 185, 85, 185, .08, .1), (200, 268, 63, 270, .115, .14), (184, 325, 82, 325, .10, .15), (150, 365, 89, 365, .07, .145), (124, 396, 66, 398, .054, .135), (112, 428, 60, 424, .048, .13), (104, 460, 68, 460, .039, .13), (100, 500, 70, 500, .034, .125),
                     (100, 540, 72, 536, .036, .125), (106, 556, 72, 551, .042, .125), (108, 570, 81, 569, .037, .125), (117, 582, 80, 581, .045, .125), (124, 595, 78, 595, .053, .125)]),
          [(0, "pelvis"), (1, "leg1"), (1.6, "leg1"), (2.6, "leg2"), (3.6, "leg2"), (5, "leg3"), (8, "leg3"), (9.2, "leg4")], k=.05, side=True, caps=(2, .1)),
    Sweep("tail", at([(64, 182, 47, 158, .032), (36, 208, 20, 196, .024), (22, 255, 7, 250, .019), (17, 300, 2, 298, .02), (16, 335, -6, 335, .033), (12, 375, -6, 375, .026), (6, 410, -2, 410, .008)]), [(0, "pelvis"), (.8, "tail1"), (2.2, "tail1"), (3.2, "tail2")], k=.02)]

JOINTS = at.joints({"pelvis": (140, 175), "spine": (270, 190), "chest": (400, 205), "neck": (470, 215), "neck2": (550, 150), "head": (600, 105), "ear": (606, 74, .05), "tail1": (52, 170), "tail2": (12, 270),
                    "arm1": (512, 285, .13), "arm2": (463, 368, .15), "arm3": (484, 484, .14), "arm4": (490, 556, .135), "leg1": (125, 215, .1), "leg2": (182, 320, .15), "leg3": (88, 412, .135), "leg4": (90, 552, .125)})


class Zebra(Species):
    name = "zebra"
    size = .0125
    fine = .002
    shade = .3
    parts, joints = BODY, JOINTS
    ways = {**WAYS, "high": 1.5, "stride": 1.6, "duty": .63, "order": (0, .24), "lift": (.11, .08), "drop": .025, "bob": .01, "nod": 4.0, "run": 2.6, "tail": 22.0, "ear": 30.0, "look": 42.0, "raise": 6.0,
            "muzzle": (at.f(728), at.y(232)), "food": (1.42, .05), "feed": (-62, -30, 10), "chew": 1.5, "bow": 9.0, "lie_aside": 13.0,
            "lie_drop": .68, "lie_arm": (5, 85, -88, -95), "low_arm": (.1, .06, .05, .03), "lie_leg": (12, -36, 86, 80), "low_leg": (.2, .07, .05, .03), "lie_neck": 10.0}

    @classmethod
    def paint(cls, s):
        p, f, y = s.p, s.f, s.y
        bend = .012 * rough(p, .16, 2)
        fr = lambda px: at.f(px)
        wave = lambda x, period: np.cos(2 * np.pi * x / period)
        # Upright stripes on the barrel, level ones on the legs, and where the two meet they run into each other as chevrons.
        rump = step(fr(205), fr(135), f + (y - at.y(200)) * .26)
        thigh = np.maximum(rump, s.share("leg") * step(at.y(300), at.y(345), y))
        arm = s.share("arm") * step(at.y(262), at.y(330), y + (f - fr(490)) * .3)
        body = wave(f + bend + .06 * (y - at.y(250)) * step(fr(330), fr(470), f), .058)
        level = wave(y + bend + (f - fr(120)) * .22 * step(at.y(330), at.y(180), y) + .5 * np.maximum(0, fr(70) - f), .052 - .014 * step(at.y(330), at.y(430), y))
        front = wave(y + bend * .8 - np.abs(f - fr(488)) * .35 * step(at.y(420), at.y(300), y), .04 - .008 * step(at.y(400), at.y(500), y))
        t, _ = s.along("neck")
        neck = wave(t * .098 + bend * .6, .062)
        h, v = s.along("head")
        head = wave(np.where(h < 2.4, h * .075 + v * .03, h * .02 + v * .055) + bend * .3 + np.abs(p[:, 0]) * .35, .023)
        w = body * (1 - thigh) + level * thigh
        w = w * (1 - arm) + front * arm
        on_neck = step(.25, .75, s.share("neck") + s.share("mane"))
        w = w * (1 - on_neck) + neck * on_neck
        on_head = step(.35, .75, s.share("head", "brow"))
        w = w * (1 - on_head) + head * on_head
        black = step(-.32, .02, w)
        # The belly and the inside of the legs are white, a dark line runs along the back.
        edge = at.y(318) + .02 * np.cos(f * 108) + .06 * step(fr(300), fr(210), f)
        belly = step(edge - .02, edge + .035, y) + thigh + arm + on_neck + on_head
        black = black * np.clip(belly, 0, 1) * (1 - .8 * step(-.5, -.85, s.n[:, 1]))
        spine = step(.014, .008, np.abs(p[:, 0])) * step(.3, .8, s.n[:, 1]) * step(fr(420), fr(400), f)
        rear = step(fr(66), fr(58), f + .04 * rough(p, .08)) * step(at.y(330), at.y(300), y) * step(.05, .03, np.abs(p[:, 0]))
        black = np.maximum(black * (1 - rear), spine)
        white, dark = rgb("e9e2d4"), rgb("221b17")
        c = mix(white, dark, black)
        c = mix(c, rgb("8c6f56"), on_head * step(3.35, 3.7, h) * step(4.3, 3.8, h) * step(-.2, .5, v) * .7)
        c = mix(c, rgb("5a5049"), on_head * step(3.9, 4.35, h + .25 * rough(p, .03)))
        ear = s.share("ear")
        inner = step(.1, .5, -s.n[:, 2])
        tip = step(2.7, 3.2, s.along("ear")[0])
        c = mix(c, mix(mix(white, dark, step(1.0, 1.5, s.along("ear")[0]) * step(2.9, 2.4, s.along("ear")[0])), rgb("b8a894") * .8, inner), ear)
        c = mix(c, white, ear * tip)
        c = mix(c, dark, s.share("mane") * step(.3, .8, s.along("mane")[1]) * .8)
        tail = s.along("tail")[0]
        c = mix(c, mix(white, dark, step(-.2, .2, wave(tail * .17, .05))), s.share("tail") * step(2.8, 2.4, tail))
        c = mix(c, dark, s.share("tail") * step(2.8, 3.4, tail))
        hoof = s.share("arm", "leg") * step(.05, .044, y)
        c = mix(c, rgb("3a332c"), hoof)
        c = mix(c, rgb("0d0a09"), s.share("eye"))
        nostril = np.exp(-((np.abs(p[:, 0]) - .03) ** 2 + (f - at.f(722)) ** 2 + (y - at.y(222)) ** 2) / .012 ** 2)
        c = mix(c, rgb("120e0d"), nostril)
        c *= (1 + .05 * rough(p, .03))[:, None]
        gloss = .14 + .8 * s.share("eye") + .15 * hoof

        def relief(q):
            mane = np.sin(t * 60 + 2 * rough(q, .03)) * s.share("mane") * .0025
            return rough(q * [1, .4, 1], .012, 2) * .0004 + mane - nostril * .004
        return c, gloss, relief
