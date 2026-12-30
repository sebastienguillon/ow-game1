"""The giraffe, emblem of the zoo: 3 m at the shoulder, 4.4 m to its horns. Its coat is that of West Africa: tan patches on cream, white below the knees. Proportions measured in a photo from the side."""
from scipy.spatial import cKDTree

from anatomy import Sweep, Tube, ball
from paint import mix, np, rgb, rough, step
from species import WAYS, Species, traced

at = traced(265, 330, 1315, 1)

BODY = [
    Sweep("trunk", at([(552, 690, 562, 800, .13), (532, 630, 552, 850, .19), (500, 578, 530, 882, .235), (445, 545, 470, 892, .30), (380, 588, 410, 885, .36, 0, 2.2, .06), (310, 642, 330, 893, .40, 0, 2.2, .1), (250, 668, 270, 882, .38, 0, 2.2, .08), (197, 692, 215, 860, .33), (163, 732, 174, 850, .25), (150, 770, 152, 838, .14)]),
          [(0, "chest"), (4, "chest"), (5.5, "spine"), (7, "pelvis")], k=.12, caps=(.5, .5)),
    Sweep("neck", at([(440, 560, 550, 755, .24), (500, 505, 572, 690, .175), (555, 458, 612, 618, .142), (608, 396, 655, 530, .125), (655, 325, 695, 435, .11), (692, 262, 733, 352, .1), (704, 215, 748, 300, .092)]),
          [(0, "chest"), (1.6, "neck"), (3, "neck"), (4.2, "neck2"), (5, "neck2"), (6, "head")], k=.09, caps=(1, .7)),
    Sweep("head", at([(708, 192, 722, 288, .082), (742, 186, 748, 294, .1), (775, 206, 772, 299, .088), (806, 232, 795, 303, .066), (836, 252, 820, 313, .056), (860, 272, 842, 325, .056), (874, 292, 858, 330, .043)]), [(0, "head"), (6, "head")], k=.05, caps=(.7, .8), power=2.3),
    ball("brow", .068, at.y(214), at.f(752), .04, "head", k=.05, tint="head", stretch=(1, .8, 1.5)),
    ball("bump", 0, at.y(192), at.f(772), .04, "head", k=.06, tint="head", side=False, stretch=(1, .9, 1.3)),
    Tube("horn", [(.05, at.y(200), at.f(728), .026, .028), (.056, at.y(172), at.f(720), .021, .021), (.06, at.y(150), at.f(714), .022, .022), (.061, at.y(140), at.f(712), .027, .027)], [(0, "head")], (1, 0, 0), k=.025, side=True),
    Tube("ear", [(.07, at.y(212), at.f(712), .02, .016), (.115, at.y(208), at.f(704), .038, .013), (.18, at.y(204), at.f(698), .044, .011), (.235, at.y(203), at.f(695), .026, .009), (.265, at.y(203), at.f(694), .007, .007)], [(0, "head"), (.8, "ear")], (0, 1, .35), k=.015, side=True, cup=.5),
    ball("eye", .099, at.y(218), at.f(753), .021, "head", k=.008),
    Sweep("mane", at([(452, 532, 462, 552, .02), (500, 484, 512, 512, .022), (550, 437, 566, 468, .022), (598, 380, 616, 408, .022), (645, 308, 663, 334, .022), (682, 244, 700, 270, .02), (704, 196, 714, 222, .015)]), [(0, "chest"), (1.6, "neck"), (3, "neck"), (4.2, "neck2"), (5, "neck2"), (6, "head")], k=.012),
    Sweep("arm", at([(545, 700, 445, 690, .07, .13), (554, 790, 448, 780, .115, .185), (540, 870, 452, 872, .108, .2), (524, 930, 460, 932, .087, .19), (513, 1005, 469, 1005, .066, .18), (513, 1060, 467, 1062, .062, .17), (513, 1095, 466, 1092, .062, .17), (506, 1135, 474, 1135, .046, .17),
                     (505, 1220, 476, 1220, .042, .17), (511, 1260, 471, 1256, .05, .17), (508, 1281, 476, 1279, .044, .17), (517, 1299, 471, 1298, .054, .17), (523, 1315, 469, 1315, .062, .17)]),
          [(0, "chest"), (1.3, "arm1"), (2, "arm1"), (3, "arm2"), (4.8, "arm2"), (6.2, "arm3"), (8.4, "arm3"), (9.6, "arm4")], k=.09, side=True, caps=(2, .1)),
    Sweep("leg", at([(275, 700, 180, 715, .08, .12), (290, 795, 152, 800, .14, .18), (283, 880, 160, 882, .135, .19), (262, 935, 170, 940, .105, .18), (240, 990, 166, 995, .075, .17), (227, 1040, 159, 1045, .058, .16), (219, 1080, 167, 1085, .052, .155), (212, 1130, 178, 1130, .042, .15),
                     (212, 1220, 181, 1220, .04, .15), (217, 1260, 177, 1256, .048, .15), (214, 1281, 182, 1279, .043, .15), (223, 1299, 177, 1298, .053, .15), (229, 1315, 175, 1315, .06, .15)]),
          [(0, "pelvis"), (1.2, "leg1"), (1.8, "leg1"), (2.8, "leg2"), (4.2, "leg2"), (5.6, "leg3"), (8.4, "leg3"), (9.6, "leg4")], k=.09, side=True, caps=(2, .1)),
    Sweep("tail", at([(192, 752, 172, 716, .06), (158, 778, 138, 764, .036), (143, 840, 127, 838, .026), (141, 910, 128, 910, .02), (145, 975, 134, 980, .018), (152, 1010, 130, 1012, .03), (158, 1070, 120, 1072, .045), (152, 1135, 124, 1135, .038), (145, 1190, 134, 1190, .012)]),
          [(0, "pelvis"), (1, "tail1"), (3, "tail1"), (4.5, "tail2"), (8, "tail2")], k=.035)]

JOINTS = at.joints({"pelvis": (205, 755), "spine": (330, 745), "chest": (440, 710), "neck": (515, 640), "neck2": (632, 468), "head": (715, 250), "ear": (712, 210, .075), "tail1": (160, 750), "tail2": (136, 900),
                    "arm1": (520, 760, .16), "arm2": (482, 885, .195), "arm3": (490, 1085, .17), "arm4": (490, 1260, .17), "leg1": (205, 780, .13), "leg2": (262, 890, .18), "leg3": (190, 1058, .16), "leg4": (196, 1260, .15)})


def patches(s, points, spacing, seed=7):
    """The skin in cells, as dried mud: the distance of each place to the edge of its cell, and the number of the cell. spacing: how wide the cells are at given places."""
    rng = np.random.default_rng(seed)
    q = points[rng.permutation(len(points))]
    size = spacing(q)
    keep = []
    tree_of = {}
    for i in range(len(q)):                                    # no two seeds closer than the smaller of their cells wants
        cell = tuple(np.floor(q[i] / .1).astype(int))
        near = [j for a in range(-2, 3) for b in range(-2, 3) for c in range(-2, 3) for j in tree_of.get((cell[0] + a, cell[1] + b, cell[2] + c), ())]
        if all(np.sum((q[i] - q[j]) ** 2) > (.78 * min(size[i], size[j])) ** 2 for j in near):
            keep.append(i)
            tree_of.setdefault(cell, []).append(i)
    seeds, size = q[keep], size[keep]
    d, k = cKDTree(seeds).query(s.p, k=8)
    w = d / size[k]
    order = np.argsort(w, axis=1)[:, :2]
    w = np.take_along_axis(w, order, axis=1)
    k = np.take_along_axis(k, order, axis=1)
    return (w[:, 1] - w[:, 0]) * size[k[:, 0]] * .5, k[:, 0]


class Giraffe(Species):
    name = "giraffe"
    size = .02
    shade = .5
    triangles = (7600, 1900, 460)
    parts, joints = BODY, JOINTS
    ways = {**WAYS, "high": 3.0, "stride": 2.9, "duty": .66, "order": (0, .12), "lift": (.2, .16), "drop": .05, "bob": .02, "nod": 3.5, "sway": 1.2, "run": 4.2, "bend_arm": (14, 24, -60), "bend_leg": (24, -22, 18), "tail": 16.0, "ear": 25.0, "look": 34.0, "raise": 3.0,
            "muzzle": (at.f(872), at.y(312)), "food": (2.45, 3.7), "feed": (6, 4, 8), "chew": 1.2,
            "lie_drop": 1.52, "lie_arm": (5, 88, -88, -95), "low_arm": (.16, .1, .08, .04), "lie_leg": (12, -36, 86, 80), "low_leg": (.22, .12, .08, .04), "lie_aside": 14.0, "lie_neck": 14.0, "lie_head": -10.0}

    @classmethod
    def paint(cls, s):
        p, y = s.p, s.y
        points = s.body.points
        t, _ = s.along("neck")

        def spacing(q):
            f, h = -q[:, 2], q[:, 1]
            leg = step(1.75, 1.2, h)
            neck = step(2.5, 3.6, h)
            return .245 - .125 * leg - .055 * neck - .05 * step(2.0, 1.7, h) * (1 - leg) - .02 * step(-.35, -.62, f)
        edge, cell = patches(s, points, spacing)
        luck = np.random.default_rng(3).uniform(-1, 1, 5000)[cell % 5000]
        cream, tan, deep = rgb("e3cfa6"), rgb("b57d46"), rgb("94602f")
        line = .013 + .006 * step(1.9, 1.3, y) + .003 * luck
        inside = step(line - .004, line + .005, edge + .004 * rough(p, .035))
        inside *= step(1.0, 1.18, y + .08 * rough(p, .12))         # white stockings
        inside *= 1 - .85 * step(-.25, -.75, s.n[:, 1]) * step(1.35, 1.6, y)     # pale under the belly
        patch = mix(tan * (1 + .13 * luck)[:, None], deep, step(.01, .1, edge) * .45)
        c = mix(cream, patch, inside)
        c = mix(c, rgb("ece3cf"), step(1.12, .85, y))
        head = s.share("head", "brow") * step(.6, 2.0, s.along("head")[0])
        c = mix(c, mix(rgb("b89468"), rgb("d8c3a0"), step(.0, -.7, s.n[:, 1])), head * .9)
        c = mix(c, rgb("6b5644"), s.share("head") * step(4.9, 6.0, s.along("head")[0] + .5 * rough(p, .03)) * .75)
        c = mix(c, rgb("8a5a34"), s.share("mane") * .9)
        c = mix(c, mix(rgb("a98254"), rgb("2a2019"), step(.55, .8, s.along("horn")[0] / 3)), s.share("horn"))
        c = mix(c, mix(rgb("e8dcc4"), rgb("b48f62"), step(-.2, .5, -s.n[:, 2] * -1)), s.share("ear"))
        c = mix(c, rgb("241a14"), s.share("tail") * step(4.2, 5.2, s.along("tail")[0]))
        hoof = s.share("arm", "leg") * step(.085, .075, y)
        c = mix(c, rgb("4a3a2c"), hoof)
        c = mix(c, rgb("0f0b09"), s.share("eye"))
        c *= (1 + .05 * rough(p, .05))[:, None]
        nostril = np.exp(-((np.abs(p[:, 0]) - .03) ** 2 + (s.f - at.f(868)) ** 2 * 1.4 + (y - at.y(292)) ** 2) / .011 ** 2)
        c = mix(c, rgb("1c1411"), nostril)
        gloss = .1 + .85 * s.share("eye") + .15 * hoof

        def relief(q):
            hair = rough(q * [1, .35, 1], .02, 2) * .0008
            mane = np.sin(q[:, 1] * 230 + 3 * rough(q, .06)) * s.share("mane") * .003 + np.sin((q[:, 0] + q[:, 2]) * 420 + 2 * rough(q * [1, .2, 1], .05)) * s.share("tail") * step(4.2, 5.2, s.along("tail")[0]) * .0022
            return hair + mane - nostril * .004
        return c, gloss, relief
