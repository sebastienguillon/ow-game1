"""The okapi of the forests of the Congo, 1.55 m at the shoulder: the zoo of Vincennes was known for breeding them. Proportions measured in a photo from the side."""
from anatomy import Sweep, Tube, ball
from paint import mix, np, rgb, rough, step
from species import WAYS, Species, traced

at = traced(103, 125, 286, 1)

BODY = [
    Sweep("trunk", at([(189, 146, 190, 178, .1), (180, 131, 184, 192, .16), (165, 126, 168, 204, .215), (145, 128, 145, 208, .25, 0, 2, .04), (125, 132, 125, 211, .27, 0, 2, .08), (105, 133, 103, 205, .265, 0, 2, .06), (88, 134, 90, 194, .25), (74, 139, 78, 188, .205), (64, 149, 68, 184, .17), (59.5, 157, 62.5, 180, .12)]),
          [(0, "chest"), (3, "chest"), (4.7, "spine"), (6.5, "pelvis")], k=.07, caps=(.5, .5)),
    Sweep("neck", at([(168, 125, 187, 186, .17), (185, 125.5, 197, 172, .125), (201, 124, 210, 161, .1), (216, 120, 222, 152, .086), (229, 116, 233, 144, .076)]), [(0, "chest"), (1.2, "neck"), (2, "neck"), (3, "neck2"), (4, "head")], k=.07, caps=(1, .8)),
    Sweep("head", at([(236, 113, 233, 141, .068), (250, 112.5, 245, 143, .088), (262, 118.5, 256, 147, .076), (273, 128.5, 266, 148.5, .055), (283, 137.5, 276, 149.5, .044), (289.5, 142.5, 284, 150, .034)]), [(0, "head"), (5, "head")], k=.04, caps=(.7, .8), power=2.3),
    ball("brow", .062, at.y(122), at.f(258), .032, "head", k=.04, tint="head", stretch=(1, .8, 1.4)),
    Tube("ear", [(.05, at.y(119), at.f(237), .032, .022), (.082, at.y(113), at.f(231.5), .058, .017), (.11, at.y(107), at.f(227.5), .06, .013), (.13, at.y(102), at.f(225), .037, .01), (.137, at.y(99.5), at.f(224), .012, .008)], [(0, "head"), (.8, "ear")], (.55, .35, -.8), k=.018, side=True, cup=-.5),
    ball("eye", .08, at.y(126), at.f(260), .019, "head", k=.006),
    Sweep("arm", at([(184, 150, 160, 150, .07, .1), (183, 180, 156, 180, .1, .14), (178, 201, 157, 202, .08, .145), (174.5, 217, 158, 217, .06, .14), (172, 228, 159, 228, .05, .135), (171.5, 237, 159, 237, .048, .13), (169.5, 247, 160, 247, .04, .13), (168, 258, 160, 258, .032, .125),
                     (168, 268, 160, 267, .034, .125), (169, 272, 160, 271, .039, .125), (168.5, 276, 161, 275.5, .035, .125), (171, 281, 160.5, 281, .043, .125), (173, 286, 160, 286, .05, .125)]),
          [(0, "chest"), (1.2, "arm1"), (1.8, "arm1"), (2.6, "arm2"), (4.2, "arm2"), (5.5, "arm3"), (8, "arm3"), (9.2, "arm4")], k=.055, side=True, caps=(2, .1)),
    Sweep("leg", at([(95, 150, 66, 150, .1, .11), (98, 172, 61, 175, .135, .145), (92, 195, 62.5, 198, .11, .15), (82, 210, 62, 213, .08, .145), (77, 222, 60, 224, .062, .14), (74, 233, 57.5, 231, .055, .135), (70, 244, 59, 244, .043, .13), (67.5, 258, 58.5, 258, .035, .125),
                     (67, 269, 58, 267.5, .036, .125), (68, 273, 57.5, 271.5, .041, .125), (67.5, 276.5, 59, 276, .036, .125), (70, 281.5, 58.5, 281, .043, .125), (72, 286, 58, 286, .05, .125)]),
          [(0, "pelvis"), (1, "leg1"), (1.6, "leg1"), (2.6, "leg2"), (3.8, "leg2"), (5.2, "leg3"), (8, "leg3"), (9.2, "leg4")], k=.08, side=True, caps=(.7, .1)),
    Sweep("tail", at([(68, 158, 61, 149, .035), (61, 166, 55.5, 161, .024), (58.5, 180, 54.5, 180, .017), (58.5, 192, 53.5, 192, .024), (57, 204, 55, 204, .01)]), [(0, "pelvis"), (.8, "tail1"), (1.6, "tail1"), (2.4, "tail2")], k=.03)]

JOINTS = at.joints({"pelvis": (78, 152), "spine": (110, 157), "chest": (150, 160), "neck": (180, 154), "neck2": (208, 143), "head": (235, 127), "ear": (237, 118, .055), "tail1": (61, 155), "tail2": (56.5, 178),
                    "arm1": (178, 174, .13), "arm2": (160, 200, .145), "arm3": (165.5, 237, .13), "arm4": (165, 272, .125), "leg1": (78, 163, .11), "leg2": (93, 190, .145), "leg3": (63, 230, .135), "leg4": (63, 272.5, .125)})


class Okapi(Species):
    name = "okapi"
    size = .0125
    fine = .0022
    shade = .3
    parts, joints = BODY, JOINTS
    ways = {**WAYS, "high": 1.55, "stride": 1.55, "duty": .65, "order": (0, .15), "lift": (.1, .08), "drop": .03, "bob": .01, "nod": 3.0, "run": 2.5, "tail": 18.0, "ear": 34.0, "look": 48.0, "raise": 18.0, "foot": .06,
            "muzzle": (at.f(287), at.y(148)), "food": (1.75, .9), "feed": (-20, -10, 0), "chew": 1.5,
            "lie_drop": .67, "lie_arm": (5, 85, -88, -95), "low_arm": (.1, .06, .05, .03), "lie_leg": (12, -36, 86, 80), "low_leg": (.2, .07, .05, .03), "lie_neck": 18.0, "lie_aside": 13.0}

    @classmethod
    def paint(cls, s):
        p, f, y, x = s.p, s.f, s.y, np.abs(s.p[:, 0])
        coat, red, black, white = rgb("43261d"), rgb("6b3a26"), rgb("241815"), rgb("e4ddd0")
        c = mix(coat, red, step(.1, .9, s.n[:, 1]) * .55 + .25 * step(at.f(160), at.f(110), f) + .12 * rough(p, .2))
        c = mix(c, rgb("5e3b2e"), s.share("neck") * .6)
        # The hindquarters: white lines on black, which taper off towards the flank.
        edge = at.f(107) - .16 * step(at.y(165), at.y(205), y) + .05 * rough(p, .05)
        rump = step(edge + .06, edge - .06, f) * step(at.y(152), at.y(157), y) * step(at.y(224), at.y(220), y)
        legs = s.share("leg")
        phase = (y + .35 * np.maximum(0, f - at.f(85)) * .4 + .015 * rough(p, .15)) / .058
        lines = step(-.05 - .55 * step(edge - .3, edge, f), .22 - .55 * step(edge - .3, edge, f), np.cos(2 * np.pi * phase) - .25)
        c = mix(c, black, rump * .9)
        c = mix(c, white, rump * lines)
        # Below: black, with white stockings between hock or knee and a black band above the hooves.
        def bands(share, table):
            nonlocal c
            for top, low, colour in table:
                on = share * step(at.y(top) + .008, at.y(top) - .008, y + .012 * rough(p, .06)) * step(at.y(low) - .008, at.y(low) + .008, y + .012 * rough(p, .06))
                c = mix(c, colour, on)
        bands(legs, [(213, 216, black), (220, 227, black), (227, 270, white), (270, 281, black), (281, 283.5, white)])
        arm = s.share("arm")
        ring = step(-.1, .2, np.cos(2 * np.pi * (y - .5 * np.abs(f - at.f(167)) ** 2 * 6) / .042))
        c = mix(c, black, arm * step(at.y(196), at.y(204), y) * step(at.y(224), at.y(222), y))
        c = mix(c, white, arm * step(at.y(201), at.y(202.5), y) * step(at.y(219), at.y(218), y) * ring)
        bands(arm, [(222, 234, white), (234, 247, black), (247, 268, white), (268, 281, black), (281, 283.5, white)])
        hoof = s.share("arm", "leg") * step(.03, .02, y)
        c = mix(c, rgb("4b4038"), hoof)
        # The face: pale cheeks, a rusty forehead, a dark muzzle.
        h, v = s.along("head")
        head = s.share("head", "brow") * step(.0, .5, h + .15 * rough(p, .04))
        c = mix(c, rgb("cfc7bd"), head)
        c = mix(c, rgb("7c4128"), head * step(.35, .7, v + .1 * rough(p, .04)) * step(3.2, 2.4, h))
        c = mix(c, rgb("2a201e"), s.share("head") * step(2.6, 3.7, h + .3 * v + .2 * rough(p, .04)))
        ear = s.share("ear")
        c = mix(c, mix(rgb("4a2c22"), rgb("a48671"), step(-.1, .5, -s.n[:, 2]) * step(.95, .6, np.abs(s.along("ear")[1]))), ear)
        c = mix(c, black, s.share("tail") * step(2.3, 3.0, s.along("tail")[0]))
        c, eye = s.eye(c, "2b1a12", gaze=62, pupil=20, ring=60, wide=1.4)
        nostril = np.exp(-((x - .02) ** 2 + (f - at.f(289)) ** 2 + (y - at.y(144)) ** 2) / .011 ** 2)
        c = mix(c, rgb("0e0a0a"), nostril)
        c *= (1 + .05 * rough(p, .04))[:, None]
        return c, .22 + eye - .1 * hoof, lambda q: rough(q * [1, .4, .4], .014, 2) * .0004 - nostril * .003
