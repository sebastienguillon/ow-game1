"""The Guinea baboon, 0.6 m at the shoulder: a troop of them lived on a rock of their own. Proportions measured in a photo from the side; the legs are straightened."""
from anatomy import Sweep, Tube, ball
from paint import mix, np, rgb, rough, step
from species import WAYS, Species, traced

at = traced(600, 600, 610, -1)

BODY = [
    Sweep("trunk", at([(402, 262, 400, 330, .065), (440, 220, 420, 372, .105), (490, 218, 480, 388, .125), (540, 230, 540, 396, .128), (600, 240, 600, 403, .124), (660, 246, 665, 398, .113), (720, 250, 725, 378, .103), (770, 258, 770, 354, .1), (808, 270, 800, 345, .082)]),
          [(0, "chest"), (3, "chest"), (4.4, "spine"), (6, "pelvis")], k=.04, caps=(.6, .6)),
    Sweep("neck", at([(505, 195, 452, 320, .1), (450, 152, 415, 288, .1), (400, 122, 390, 250, .082)]), [(0, "chest"), (1, "neck"), (2, "head")], k=.04, caps=(1, .8), shag=(.012, .05, (1.6, 1, 1))),
    Sweep("head", at([(398, 120, 388, 234, .062), (355, 111, 352, 246, .07), (320, 130, 334, 262, .058), (304, 180, 328, 270, .04), (289, 214, 314, 272, .034), (278, 236, 302, 268, .028)]), [(0, "head"), (5, "head")], k=.02, caps=(.7, .6), power=2.2),
    ball("brow", .026, at.y(160), at.f(311), .02, "head", k=.02, tint="head", stretch=(1.6, .55, .8)),
    ball("nose", 0, at.y(243), at.f(276), .013, "head", k=.01, side=False, stretch=(1.1, .8, .8)),
    ball("ear", .07, at.y(152), at.f(394), .024, "head", k=.008, stretch=(.45, 1, .8)),
    ball("eye", .03, at.y(173), at.f(313), .0085, "head", k=.003),
    Sweep("arm", at([(400, 270, 480, 275, .04, .05), (402, 340, 490, 345, .052, .078), (413, 400, 484, 405, .044, .083), (421, 450, 470, 455, .035, .08), (421, 500, 460, 505, .029, .077), (419, 550, 452, 552, .025, .075), (413, 580, 448, 580, .027, .075), (398, 598, 448, 600, .03, .075), (384, 610, 448, 610, .031, .075)]),
          [(0, "chest"), (1, "arm1"), (2, "arm1"), (3.2, "arm2"), (5, "arm2"), (6, "arm3"), (7.2, "arm4")], k=.03, side=True, caps=(2, .15)),
    Sweep("leg", at([(742, 280, 832, 290, .05, .045), (712, 340, 834, 345, .066, .072), (704, 400, 815, 410, .06, .082), (715, 450, 805, 455, .046, .082), (738, 500, 808, 500, .035, .08), (757, 545, 812, 545, .028, .078), (752, 574, 815, 576, .028, .078), (715, 594, 817, 594, .032, .078), (692, 610, 816, 610, .033, .078)]),
          [(0, "pelvis"), (1, "leg1"), (2, "leg1"), (3.2, "leg2"), (4.6, "leg2"), (6, "leg3"), (7.4, "leg4")], k=.045, side=True, caps=(.5, .15)),
    Sweep("tail", at([(800, 284, 792, 255, .03), (850, 254, 842, 228, .022), (900, 240, 898, 212, .02), (960, 245, 965, 216, .019), (1018, 268, 1034, 242, .018), (1060, 310, 1082, 292, .017), (1080, 360, 1104, 352, .017), (1090, 405, 1108, 402, .013)]), [(0, "pelvis"), (.8, "tail1"), (2.2, "tail1"), (3.4, "tail2"), (4.6, "tail2"), (5.6, "tail3")], k=.02)]

JOINTS = at.joints({"pelvis": (760, 300), "spine": (650, 300), "chest": (520, 300), "neck": (450, 255), "head": (395, 200), "tail1": (808, 268), "tail2": (920, 226), "tail3": (1050, 276),
                    "arm1": (438, 305, .075), "arm2": (465, 420, .082), "arm3": (433, 562, .075), "arm4": (426, 594, .075), "leg1": (788, 312, .06), "leg2": (735, 425, .082), "leg3": (790, 570, .078), "leg4": (755, 594, .078)})


class Baboon(Species):
    name = "baboon"
    size = .0062
    fine = .0015
    shade = .17
    triangles = (6000, 1500, 380)
    parts, joints = BODY, JOINTS
    # Instead of lying down they sit, upright on their hindquarters.
    ways = {**WAYS, "high": .6, "stride": .72, "duty": .62, "order": (0, .2), "lift": (.06, .05), "drop": .012, "bob": .006, "nod": 2.5, "sway": 2.0, "toe": 26.0, "run": 1.35, "foot": .05, "roll": 22.0, "bend_arm": (10, 34, -50), "bend_leg": (30, -26, 14), "tail": 9.0, "look": 60.0, "raise": 6.0,
            "neck": ("neck", "head"), "muzzle": (at.f(284), at.y(268)), "food": (at.f(330), .06), "feed": (-45, -25), "chew": 2.0, "bow": 14.0,
            "lie_pitch": 52.0, "lie_drop": .385, "lie_neck": -22.0, "lie_head": -26.0, "lie_arm": (-10, 8, 20, 40), "low_arm": (.24, .05, .02, .0), "lie_leg": (62, -28, 30, 0), "low_leg": (.24, .05, .02, .0), "lie_aside": 12.0}

    @classmethod
    def paint(cls, s):
        p, f, y = s.p, s.f, s.y
        x = np.abs(p[:, 0])
        coat, warm, grey = rgb("83653f"), rgb("9a6b3a"), rgb("a39680")
        c = mix(coat, warm, np.clip(step(at.f(620), at.f(800), f) * .6 + .3 * rough(p, .12), 0, 1))
        c = mix(c, grey, step(.0, -.7, s.n[:, 1]) * .8)
        c = mix(c, rgb("8d7348"), s.share("neck") * .6)
        h, v = s.along("head")
        head = s.share("head", "nose")
        bare = np.clip(head * np.maximum(step(2.5, 3.0, h), step(at.f(322), at.f(316), f) * step(at.y(162), at.y(170), y)) + s.share("nose"), 0, 1)
        c = mix(c, rgb("8b734a"), s.share("head") * .8)
        c = mix(c, rgb("a8987c"), s.share("head") * step(-.2, -.7, v) * .7)
        c = mix(c, rgb("5d5254"), bare)
        c = mix(c, rgb("4a4040"), s.share("ear") * .9)
        hand = s.share("arm", "leg") * step(.05, .02, y)
        c = mix(c, rgb("40352f"), hand)
        seat = np.exp(-(((f - at.f(822)) / .05) ** 2 + ((y - at.y(300)) / .05) ** 2)) * step(-.1, .6, s.n[:, 2]) * (1 - s.share("tail"))
        c = mix(c, rgb("a8696d"), np.clip(seat * 1.8 - .4, 0, 1) * .9)
        c, eye = s.eye(c, "7a4c22", gaze=25, pupil=18, ring=48, rim="2c2322", wide=1.5)
        nostril = np.exp(-((x - .007) ** 2 + (f - at.f(274)) ** 2 + (y - at.y(243)) ** 2) / .0045 ** 2)
        mouth = s.share("head") * step(3.0, 3.4, h) * np.exp(-((v + .45) / .07) ** 2)
        c = mix(c, rgb("171112"), np.clip(nostril + mouth * .8, 0, 1))
        fur = np.clip(1 - bare - eye - hand - seat, 0, 1)
        c *= (1 + (.05 + .14 * fur) * rough(p * [1, .45, .6], .012, 2))[:, None]
        return c, .08 + eye + .15 * bare, lambda q: rough(q * [1.3, .45, .5], .014, 3) * .0024 * fur - (nostril + mouth * .5) * .002
