"""The scimitar oryx of the Sahara, 1.15 m at the shoulder, still wild in 1984 and bred at Vincennes. Proportions measured in a photo from the side."""
from anatomy import Sweep, Tube, ball
from paint import mix, np, rgb, rough, step
from species import WAYS, Species, traced

at = traced(332, 400, 575, 1)

BODY = [
    Sweep("trunk", at([(588, 250, 598, 340, .09), (560, 208, 580, 382, .13), (530, 197, 545, 394, .165), (490, 196, 500, 390, .19), (440, 207, 445, 393, .21, 0, 2, .06), (390, 207, 390, 392, .225, 0, 2, .08), (340, 197, 335, 375, .22, 0, 2, .06), (310, 191, 300, 345, .21), (270, 208, 268, 335, .185), (243, 232, 250, 328, .16), (232, 252, 240, 318, .12)]),
          [(0, "chest"), (4, "chest"), (5.5, "spine"), (7.5, "pelvis")], k=.05, caps=(.5, .5)),
    Sweep("neck", at([(530, 198, 590, 360, .12), (570, 204, 615, 328, .1), (605, 200, 642, 290, .085), (630, 188, 658, 262, .076), (648, 174, 662, 244, .068)]), [(0, "chest"), (1.2, "neck"), (2, "neck"), (3, "neck2"), (4, "head")], k=.05, caps=(1, .8)),
    Sweep("head", at([(655, 162, 636, 214, .055), (682, 166, 648, 238, .076), (699, 196, 665, 254, .06), (711, 226, 684, 268, .046), (720, 248, 700, 278, .041), (725, 262, 710, 282, .032)]), [(0, "head"), (5, "head")], k=.03, caps=(.7, .7), power=2.3),
    ball("brow", .05, at.y(186), at.f(672), .026, "head", k=.03, tint="head", stretch=(1, .8, 1.3)),
    Tube("horn", [(.026, at.y(172), at.f(668), .021, .023), (.032, at.y(130), at.f(652), .019, .021), (.045, at.y(100), at.f(626), .017, .019), (.062, at.y(79), at.f(592), .015, .016), (.08, at.y(68), at.f(548), .012, .013), (.098, at.y(70), at.f(500), .009, .009), (.112, at.y(86), at.f(458), .003, .003)], [(0, "head")], (1, 0, 0), k=.01, side=True),
    Tube("ear", [(.045, at.y(178), at.f(642), .02, .016), (.075, at.y(170), at.f(624), .033, .012), (.102, at.y(162), at.f(606), .034, .01), (.122, at.y(156), at.f(592), .02, .008), (.13, at.y(153), at.f(584), .006, .005)], [(0, "head"), (.8, "ear")], (0, 1, .35), k=.012, side=True, cup=.5),
    ball("eye", .07, at.y(190), at.f(672), .0165, "head", k=.005),
    Sweep("mane", at([(500, 194, 506, 206, .012), (560, 203, 564, 216, .016), (605, 197, 611, 212, .015), (640, 176, 646, 190, .011)]), [(0, "chest"), (1, "neck"), (2, "neck2"), (3, "head")], k=.02),
    Sweep("arm", at([(555, 240, 490, 235, .05, .075), (562, 310, 486, 310, .07, .105), (548, 365, 490, 365, .06, .115), (537, 395, 498, 395, .045, .11), (532, 425, 502, 425, .036, .105), (531, 455, 500, 457, .035, .105), (528, 480, 502, 482, .029, .105), (524, 505, 505, 505, .022, .1),
                     (524, 535, 505, 533, .023, .1), (528, 548, 504, 545, .028, .1), (528, 557, 508, 556, .024, .1), (535, 566, 507, 566, .029, .1), (540, 575, 506, 575, .034, .1)]),
          [(0, "chest"), (1.2, "arm1"), (1.8, "arm1"), (2.6, "arm2"), (4.2, "arm2"), (5.4, "arm3"), (8, "arm3"), (9.2, "arm4")], k=.04, side=True, caps=(2, .1)),
    Sweep("leg", at([(318, 235, 245, 235, .07, .08), (324, 295, 237, 300, .095, .11), (314, 345, 247, 352, .085, .115), (299, 385, 254, 390, .062, .11), (290, 415, 258, 420, .046, .105), (286, 442, 255, 438, .04, .1), (282, 467, 262, 467, .031, .1), (281, 500, 263, 500, .025, .097),
                     (282, 540, 264, 536, .025, .097), (287, 552, 262, 548, .029, .097), (287, 560, 267, 559, .025, .097), (294, 568, 266, 567, .03, .097), (299, 575, 265, 575, .034, .097)]),
          [(0, "pelvis"), (1, "leg1"), (1.6, "leg1"), (2.6, "leg2"), (3.8, "leg2"), (5.2, "leg3"), (8, "leg3"), (9.2, "leg4")], k=.06, side=True, caps=(.8, .1)),
    Sweep("tail", at([(248, 252, 236, 236, .024), (239, 270, 226, 260, .018), (233, 310, 222, 308, .014), (233, 350, 218, 350, .018), (235, 390, 212, 392, .03), (228, 430, 208, 432, .027), (222, 470, 212, 472, .009)]), [(0, "pelvis"), (.8, "tail1"), (2.2, "tail1"), (3.4, "tail2")], k=.02)]

JOINTS = at.joints({"pelvis": (275, 235), "spine": (370, 245), "chest": (480, 255), "neck": (560, 258), "neck2": (618, 238), "head": (652, 182), "ear": (642, 174, .05), "tail1": (240, 246), "tail2": (227, 330),
                    "arm1": (547, 300, .1), "arm2": (500, 380, .11), "arm3": (517, 464, .105), "arm4": (518, 546, .1), "leg1": (268, 262, .08), "leg2": (314, 335, .11), "leg3": (267, 434, .1), "leg4": (274, 548, .097)})


class Oryx(Species):
    name = "oryx"
    size = .0105
    fine = .002
    shade = .26
    parts, joints = BODY, JOINTS
    ways = {**WAYS, "high": 1.15, "stride": 1.3, "duty": .63, "order": (0, .22), "lift": (.09, .07), "drop": .02, "bob": .008, "nod": 3.5, "run": 2.1, "tail": 20.0, "ear": 28.0, "look": 45.0, "raise": 6.0, "foot": .05,
            "muzzle": (at.f(722), at.y(276)), "food": (1.12, .04), "feed": (-58, -30, 6), "chew": 1.5, "bow": 9.0,
            "lie_drop": .5, "lie_arm": (5, 85, -88, -95), "low_arm": (.08, .05, .04, .02), "lie_leg": (12, -36, 86, 80), "low_leg": (.15, .06, .04, .02), "lie_neck": 10.0, "lie_aside": 13.0}

    @classmethod
    def paint(cls, s):
        p, f, y, x = s.p, s.f, s.y, np.abs(s.p[:, 0])
        bend = .03 * rough(p, .14)
        white, rust, tan = rgb("e6dfd2"), rgb("8a5a42"), rgb("c4a284")
        h, _ = s.along("head")
        head = s.share("head") * step(.1, .5, h)
        # Rust on the neck and the chest, which runs out over the ribs and along the flank.
        front = step(at.f(500), at.f(585), f + (at.y(210) - y) * .55 + bend) * (1 - head) * step(at.y(420), at.y(385), y)
        flank = np.exp(-((y - at.y(352) - bend) / .07) ** 2) * step(at.f(345), at.f(420), f) * .45
        thigh = np.exp(-(((f - at.f(285)) / .16) ** 2 + ((y - at.y(330)) / .16) ** 2)) * .75
        c = mix(white, tan, np.clip(flank + thigh, 0, 1))
        c = mix(c, rust, np.clip(front * 1.1, 0, 1))
        c = mix(c, white, step(-.55, -.85, s.n[:, 1]) * (1 - front) * .7)
        # The face: a brown blaze, and a stripe through the eye.
        blaze = step(.03, .018, x + .008 * rough(p, .03)) * step(at.y(176), at.y(190), y) * 0 + step(.034, .02, x) * step(1.0, 1.4, h) * step(3.4, 2.9, h)
        stripe = np.exp(-((f - at.f(672) - .32 * (at.y(192) - y) * -1) / .013) ** 2) * step(at.y(240), at.y(228), y) * step(at.y(172), at.y(184), y)
        c = mix(c, rgb("8d6350"), head * np.clip(blaze + stripe, 0, 1) * .85)
        horn = s.share("horn")
        c = mix(c, mix(rgb("4a4038"), rgb("2b2520"), step(1.5, 5, s.along("horn")[0])), horn)
        ear = s.share("ear")
        c = mix(c, mix(white, rgb("6d5546"), np.exp(-(s.along("ear")[1] / .5) ** 2) * step(-.1, .4, s.n[:, 0]) * .6), ear)
        c = mix(c, rgb("b89a80"), s.share("mane") * .6)
        tail = s.along("tail")[0]
        c = mix(c, rgb("3b2a22"), s.share("tail") * step(3.0, 4.0, tail + .4 * rough(p, .03)))
        c = mix(c, mix(white, tan, .35), s.share("arm", "leg") * step(at.y(380), at.y(430), y) * .5)
        hoof = s.share("arm", "leg") * step(.036, .03, y)
        c = mix(c, rgb("3a3129"), hoof)
        c, eye = s.eye(c, "2a1a12", pupil=20, ring=60, wide=1.45)
        nostril = np.exp(-((x - .024) ** 2 + (f - at.f(720)) ** 2 + (y - at.y(262)) ** 2) / .011 ** 2)
        c = mix(c, rgb("1a1413"), np.clip(nostril + head * step(5.05, 5.4, h) * .4, 0, 1))
        c *= (1 + .05 * rough(p, .03))[:, None]
        t = s.along("horn")[0]

        def relief(q):
            rings = np.sin(t * 34) * horn * step(4.4, 3.4, t) * .0016
            hair = rough(q * [1, .4, .4], .012, 2) * .0004 * (1 - horn)
            return rings + hair + np.sin(q[:, 0] * 420 + q[:, 2] * 380 + 3 * rough(q, .05)) * s.share("tail") * step(3, 4, tail) * .0018 - nostril * .003
        return c, .1 + eye + .25 * horn + .1 * hoof, relief
