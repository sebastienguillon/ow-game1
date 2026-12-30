"""The lion (1.15 m at the shoulder) and the lioness. Proportions measured in a photo from the side, and in Muybridge's plate 728 of 1887 (public domain) for her."""
from anatomy import Sweep, Tube, ball
from paint import mix, np, rgb, rough, step
from species import WAYS, Species, traced

at = traced(430, 420, 803, 1)

TRUNK = Sweep("trunk", at([(690, 330, 700, 490, .12), (640, 292, 655, 545, .165), (580, 287, 590, 576, .205), (510, 291, 510, 586, .235, 0, 2, .04), (430, 295, 425, 590, .24, 0, 2, .08), (350, 296, 345, 574, .235, 0, 2, .06), (280, 299, 275, 532, .215), (210, 306, 215, 508, .2), (150, 324, 160, 490, .18),
                           (112, 352, 118, 470, .135), (96, 384, 100, 440, .08)]), [(0, "chest"), (3, "chest"), (4.7, "spine"), (6.5, "pelvis")], k=.05, caps=(1, .6))
HEAD = [
    Sweep("head", at([(792, 196, 800, 385, .115), (835, 182, 846, 396, .135), (878, 194, 886, 392, .13), (914, 216, 908, 392, .102), (942, 244, 930, 390, .078), (962, 272, 948, 380, .068), (974, 291, 962, 362, .046)]), [(0, "head"), (6, "head")], k=.04, caps=(.8, .4), power=2.3),
    ball("cheek", .072, at.y(340), at.f(935), .05, "head", k=.05, tint="head", stretch=(.7, .9, 1.2)),
    ball("brow", .068, at.y(228), at.f(893), .03, "head", k=.04, tint="head", stretch=(1, .7, 1.3)),
    ball("lip", .032, at.y(334), at.f(955), .036, "head", k=.03, tint="head", stretch=(.95, .9, 1.1)),
    ball("chin", 0, at.y(378), at.f(938), .034, "head", k=.04, tint="head", side=False, stretch=(1.1, .8, 1)),
    ball("nose", 0, at.y(303), at.f(973), .03, "head", k=.018, side=False, stretch=(1.15, .62, .8)),
    ball("eye", .083, at.y(249), at.f(896), .0185, "head", k=.006),
    ball("lid", .08, at.y(240), at.f(895), .02, "head", k=.02, tint="head", stretch=(.8, .5, 1.2)),
    Tube("ear", [(.095, at.y(222), at.f(812), .046, .03), (.12, at.y(204), at.f(806), .053, .02), (.137, at.y(188), at.f(801), .048, .014), (.146, at.y(177), at.f(798), .032, .011), (.149, at.y(172), at.f(797), .014, .008)], [(0, "head"), (.8, "ear")], (.75, -.5, .5), k=.02, side=True, cup=-.5)]
LEGS = [
    Sweep("arm", at([(680, 345, 575, 335, .05, .11), (690, 450, 562, 450, .1, .165), (682, 530, 578, 532, .087, .165), (672, 590, 596, 592, .071, .155), (668, 650, 606, 652, .06, .15), (669, 705, 611, 706, .055, .145), (672, 745, 610, 750, .055, .145), (690, 772, 610, 778, .066, .145),
                     (703, 789, 612, 793, .071, .145), (707, 803, 616, 803, .067, .145)]), [(0, "chest"), (1, "arm1"), (1.6, "arm1"), (2.8, "arm2"), (5, "arm2"), (6.4, "arm3"), (7.2, "arm4")], k=.05, side=True, caps=(2, .15), power=2.2),
    Sweep("leg", at([(275, 372, 125, 380, .06, .1), (277, 465, 101, 470, .12, .14), (250, 540, 112, 545, .105, .15), (225, 595, 124, 605, .08, .145), (203, 645, 121, 655, .061, .135), (194, 690, 117, 695, .05, .13), (190, 730, 129, 738, .046, .13), (201, 760, 139, 770, .052, .13),
                     (221, 778, 145, 786, .063, .13), (231, 803, 149, 803, .062, .13)]), [(0, "pelvis"), (1, "leg1"), (1.7, "leg1"), (2.8, "leg2"), (3.8, "leg2"), (5.2, "leg3"), (6.2, "leg3"), (7.6, "leg4")], k=.05, side=True, caps=(2, .15), power=2.2),
    Sweep("tail", at([(128, 398, 106, 350, .045), (94, 424, 70, 400, .032), (81, 500, 60, 498, .027), (74, 560, 54, 556, .025), (58, 606, 42, 596, .022), (38, 627, 28, 611, .02), (18, 634, 10, 612, .028), (-6, 632, -4, 616, .016)]), [(0, "pelvis"), (.8, "tail1"), (1.8, "tail2"), (2.6, "tail2"), (4, "tail3")], k=.02)]
NECK = Sweep("neck", at([(600, 300, 680, 520, .16), (690, 250, 735, 450, .145), (770, 205, 800, 400, .13)]), [(0, "chest"), (1, "neck"), (2, "head")], k=.05)
MANE = [
    Sweep("mane", at([(540, 292, 570, 330, .08), (598, 232, 625, 480, .19), (665, 186, 685, 568, .235), (738, 160, 758, 540, .238), (798, 146, 822, 470, .215), (842, 154, 852, 420, .178), (866, 172, 872, 396, .14)]), [(0, "chest"), (1, "chest"), (2.4, "neck"), (3.4, "neck"), (4.6, "head")], k=.03, caps=(1, .5), power=2.2, shag=(.036, .12, (2.2, .45, 1.6))),
    ball("ruff", .12, at.y(395), at.f(850), .075, "head", k=.06, tint="mane", stretch=(.7, 1.1, .8)),
    Sweep("belly hair", at([(655, 540, 690, 585, .05), (610, 565, 625, 600, .04), (570, 575, 580, 596, .02)]), [(0, "chest")], k=.03, tint="mane")]

JOINTS = at.joints({"pelvis": (185, 365), "spine": (330, 365), "chest": (520, 375), "neck": (660, 350), "head": (800, 290), "ear": (806, 220, .1), "tail1": (105, 372), "tail2": (72, 470), "tail3": (56, 585),
                    "arm1": (655, 420, .15), "arm2": (598, 560, .16), "arm3": (640, 738, .145), "arm4": (648, 772, .145), "leg1": (185, 420, .1), "leg2": (238, 555, .15), "leg3": (140, 692, .13), "leg4": (170, 765, .13)})

CAT = {**WAYS, "high": 1.15, "stride": 1.25, "duty": .64, "order": (0, .2), "lift": (.09, .07), "drop": .035, "bob": .006, "nod": 2.0, "sway": 1.6, "toe": 30.0, "run": 2.2, "bend_arm": (10, 34, -60), "bend_leg": (30, -26, 20), "tail": 26.0, "ear": 14.0, "look": 48.0, "raise": 6.0,
       "neck": ("neck", "head"), "muzzle": (at.f(978), at.y(335)), "food": (1.28, .42), "feed": (-40, 5), "chew": .8, "bow": 6.0,
       "lie_drop": .475, "lie_arm": (-18, 82, 72, 0), "low_arm": (.075, .06, .06, .0), "lie_leg": (24, -36, 82, 0), "low_leg": (.1, .06, .05, .0), "lie_neck": 8.0, "lie_head": -4.0, "lie_aside": 10.0}


class Lion(Species):
    name = "lion"
    size = .0105
    fine = .002
    shade = .28
    triangles = (8000, 1900, 440)
    parts, joints = [TRUNK, NECK, *HEAD, *LEGS, *MANE], JOINTS
    ways = CAT
    coat = ("b08d60", "dcc6a2", "97744a")

    @classmethod
    def paint(cls, s):
        p, f, y = s.p, s.f, s.y
        coat, pale, back = map(rgb, cls.coat)
        c = mix(coat, pale, step(-.1, -.8, s.n[:, 1]) * .8)
        c = mix(c, back, step(.4, .95, s.n[:, 1]) * .45)
        h, v = s.along("head")
        head = s.share("head")
        c = mix(c, pale, head * step(-.45, -.8, v) * .9)                       # chin and lips
        c = mix(c, rgb("efe2c8"), head * (np.exp(-(((f - at.f(893)) / 1.4) ** 2 + (y - at.y(265)) ** 2) / .017 ** 2) + np.exp(-(((f - at.f(890)) / 1.3) ** 2 + (y - at.y(232)) ** 2) / .012 ** 2)) * .55)
        lips = head * np.exp(-((y - (at.y(352) - .25 * np.maximum(0, at.f(958) - f))) / .005) ** 2) * step(at.f(890), at.f(905), f)
        c = mix(c, rgb("2a1a14"), lips * .85)
        x = np.abs(p[:, 0])
        nose = np.clip(s.share("nose") * 1.6, 0, 1) * step(at.f(958), at.f(966), f)
        groove = head * step(.005, .002, x) * step(at.y(345), at.y(340), y) * step(at.y(312), at.y(318), y) * step(at.f(960), at.f(966), f)
        c = mix(c, rgb("3c2a26"), np.maximum(nose, groove * .8))
        nostril = np.exp(-((x - .021) ** 2 + (f - at.f(972)) ** 2 * .6 + (y - at.y(307)) ** 2 * 1.6) / .0085 ** 2)
        c = mix(c, rgb("0c0807"), nostril)
        whiskers = head * step(at.f(930), at.f(940), f) * step(.1, .7, np.sin(f * 420) * np.sin(y * 420 + f * 60)) * step(at.y(345), at.y(338), y) * step(at.y(312), at.y(318), y)
        c = mix(c, rgb("5a3c28"), whiskers * .5)
        tear = head * np.exp(-((y - at.y(255) + .55 * (f - at.f(904))) / .0055) ** 2) * step(at.f(900), at.f(904), f) * step(at.f(918), at.f(910), f)
        c = mix(c, rgb("2a1a12"), tear * .8)
        ear = s.share("ear")
        c = mix(c, mix(rgb("3a2a20"), rgb("d8bc94"), step(-.2, .4, -s.n[:, 2])), ear * step(.6, 1.2, s.along("ear")[0]))
        tail = s.along("tail")[0]
        c = mix(c, rgb("3b271b"), s.share("tail") * step(4.9, 5.6, tail))
        c, eye = s.eye(c, "a8752f", gaze=38, pupil=14, ring=50)
        mane = s.share("mane")
        toes = s.share("arm", "leg") * step(.075, .05, y) * step(.35, .6, -s.n[:, 2])
        gloss = .1 + .85 * eye + .35 * nose
        c = mix(c, c * .55, toes * step(.75, .95, np.cos((p[:, 0]) * 2 * np.pi / .034)))
        if mane.any() and cls.name == "lion":
            deep = step(at.f(870), at.f(690), f + .5 * (y - at.y(330)) + .05 * rough(p, .08)) * .55 + step(at.y(330), at.y(520), y) * .5
            strand = rough(p * [9, 1.6, 4], .16, 3)
            tone = mix(rgb("c08a48"), rgb("3a2417"), np.clip(deep + .22 * strand, 0, 1))
            c = mix(c, tone, mane)
        c *= (1 + .06 * rough(p, .03))[:, None]

        def relief(q):
            fur = rough(q * [1, .5, .35], .012, 2) * .0005
            hair = rough(q * [9, 1.6, 4], .13, 3) * .0055 * mane + rough(q * [4, 1, 2.5], .1, 2) * .007 * mane
            tuft = np.sin(q[:, 0] * 500 + 3 * rough(q, .04)) * s.share("tail") * step(4.9, 5.6, tail) * .002
            return fur + hair + tuft - lips * .003 - nostril * .005 - groove * .002
        return c, gloss, relief


class Lioness(Lion):
    name = "lioness"
    parts = [TRUNK, Sweep("neck", at([(610, 292, 688, 500, .155), (690, 262, 742, 440, .13), (762, 222, 800, 400, .12), (800, 200, 825, 392, .115)]), [(0, "chest"), (1.2, "neck"), (2, "neck"), (3, "head")], k=.05), *HEAD, *LEGS]
    coat = ("b5946a", "e2d0ae", "9c7b50")
