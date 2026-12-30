"""The white rhinoceros, a bull of 1.7 m at the shoulder. Sizes from the literature, forms after photos."""
from anatomy import Sweep, Tube, ball
from paint import mix, np, rgb, rough, step
from species import WAYS, Species, cm, joints_cm, tube_cm

BODY = [
    Sweep("trunk", cm([(108, 150, 112, 78, 28), (86, 166, 90, 62, 40), (55, 170, 60, 52, 51), (20, 158, 20, 45, 59, 0, 2.1, .04), (-20, 155, -20, 42, 63, 0, 2.1, .1), (-60, 161, -60, 46, 61, 0, 2.1, .06), (-95, 164, -95, 60, 53), (-120, 152, -115, 74, 44), (-138, 128, -132, 90, 30)]),
          [(0, "chest"), (3, "chest"), (4.4, "spine"), (6, "pelvis")], k=.1, caps=(.5, .5)),
    Sweep("neck", cm([(74, 168, 92, 64, 40), (106, 169, 114, 70, 34), (132, 156, 130, 78, 27)]), [(0, "chest"), (1, "neck"), (2, "head")], k=.1, caps=(1, .8)),
    Sweep("head", cm([(134, 153, 118, 90, 22), (156, 146, 132, 74, 21.5), (174, 124, 145, 61, 19), (190, 100, 160, 50, 17), (203, 80, 174, 43, 16), (210, 63, 185, 39, 15.5)]), [(0, "head"), (5, "head")], k=.06, caps=(.7, .35), power=2.6),
    Sweep("lips", cm([(206, 62, 186, 46, 14), (210, 54, 190, 38, 15.5), (208, 46, 192, 34, 14)]), [(0, "head")], k=.05, tint="head", power=2.8, caps=(.5, .3)),
    ball("brow", .165, 1.12, 1.68, .055, "head", k=.05, tint="head", stretch=(.8, .8, 1.3)),
    Tube("horn", tube_cm([(0, 82, 196, 8.5, 12), (0, 96, 208, 7, 9.5), (0, 111, 216, 5.2, 7), (0, 126, 219.5, 3.6, 4.8), (0, 139, 219, 2, 2.6), (0, 146, 217.5, .7, .8)]), [(0, "head")], (1, 0, 0), k=.03),
    Tube("horn", tube_cm([(0, 104, 178, 7.5, 11), (0, 116, 185, 5.6, 7.5), (0, 126, 188, 3.2, 4), (0, 133, 188.5, 1, 1.2)]), [(0, "head")], (1, 0, 0), k=.03),
    Tube("ear", tube_cm([(12, 148, 138, 5, 4.4), (16, 159, 136, 8, 3.4), (19.5, 170, 134, 8, 2.8), (22, 179, 132.5, 4.4, 2.2), (23, 184, 132, 1.2, 1.4)]), [(0, "head"), (.8, "ear")], (.75, -.2, .65), k=.03, side=True, cup=-.6),
    ball("eye", .18, 1.05, 1.7, .021, "head", k=.008),
    Sweep("arm", cm([(95, 125, 45, 125, 10, 15), (102, 95, 47, 95, 18, 27), (98, 72, 55, 72, 16, 29), (91, 50, 60, 50, 13, 28), (89, 34, 62, 34, 12, 28), (89, 22, 62, 22, 12, 28), (92, 10, 61, 10, 13.5, 28), (95, 0, 60, 0, 15, 28)]),
          [(0, "chest"), (1, "arm1"), (1.7, "arm1"), (2.7, "arm2"), (3.7, "arm2"), (4.8, "arm3"), (5.6, "arm3"), (6.6, "arm4")], k=.1, side=True, caps=(1, .1), power=2.2),
    Sweep("leg", cm([(-60, 125, -128, 125, 10, 16), (-54, 98, -140, 96, 21, 24), (-61, 74, -138, 74, 20, 28), (-75, 54, -128, 55, 15, 28), (-87, 38, -123, 39, 12, 27), (-89, 26, -120, 26, 11, 27), (-85, 12, -121, 12, 13, 27), (-81, 0, -122, 0, 14.5, 27)]),
          [(0, "pelvis"), (1, "leg1"), (1.7, "leg1"), (2.7, "leg2"), (3.4, "leg2"), (4.4, "leg3"), (5.6, "leg3"), (6.6, "leg4")], k=.12, side=True, caps=(1, .1), power=2.2),
    Sweep("tail", cm([(-126, 118, -134, 136, 5), (-138, 107, -145, 113, 3.2), (-142, 90, -147.5, 91, 2.6), (-142.5, 70, -147, 70, 2.3), (-141, 59, -148, 59, 2.9), (-142.5, 49, -146, 49, 1.4)]), [(0, "pelvis"), (.8, "tail1"), (2, "tail1"), (3, "tail2")], k=.05)]

JOINTS = joints_cm({"pelvis": (-85, 120), "spine": (-30, 118), "chest": (45, 118), "neck": (98, 122), "head": (128, 128), "ear": (137, 148, 12), "tail1": (-134, 122), "tail2": (-145, 85),
                    "arm1": (78, 95, 25), "arm2": (62, 66, 28), "arm3": (76, 28, 28), "arm4": (76, 9, 28), "leg1": (-95, 100, 22), "leg2": (-72, 70, 28), "leg3": (-112, 36, 27), "leg4": (-104, 10, 27)})


class Rhino(Species):
    name = "rhino"
    size = .018
    fine = .003
    shade = .45
    parts, joints = BODY, JOINTS
    ways = {**WAYS, "high": 1.7, "stride": 1.55, "duty": .68, "order": (0, .2), "lift": (.1, .08), "drop": .02, "bob": .01, "nod": 2.5, "sway": 1.2, "toe": 20.0, "run": 2.5, "foot": .15, "roll": 14.0, "glide": (.16, .08), "bend_arm": (18, 16, -48), "bend_leg": (24, -26, 14), "tail": 16.0, "ear": 40.0, "look": 30.0, "raise": 6.0,
            "neck": ("neck", "head"), "muzzle": (2.0, .35), "food": (1.9, .05), "feed": (-16, -10), "chew": .8, "bow": 3.0,
            "lie_drop": .39, "lie_arm": (10, 80, -80, -85), "low_arm": (.18, .15, .13, .06), "lie_leg": (24, -40, 80, 75), "low_leg": (.25, .16, .13, .06), "lie_neck": 2.0, "lie_head": 6.0, "lie_aside": 16.0}

    @classmethod
    def paint(cls, s):
        p, y = s.p, s.y
        c = mix(rgb("8f8880"), rgb("a99a85"), np.clip(step(-.4, 1.2, rough(p, .5)) * .5 + step(.8, 1.6, y) * .3, 0, 1))
        c = mix(c, rgb("6d6257"), np.clip(step(.75, .3, y + .12 * rough(p, .25)) * .7, 0, 1))
        c = c * (1 + .06 * rough(p, .05))[:, None]
        horn = s.share("horn")
        c = mix(c, mix(rgb("5a5148"), rgb("8a7f70"), step(.8, 1.3, y)), horn)
        ear = s.share("ear")
        c = mix(c, rgb("8a7468"), ear * step(.0, .6, -s.n[:, 2]) * .6)
        c = mix(c, rgb("4a3f38"), ear * step(3.2, 3.8, s.along("ear")[0]) * .7)
        nails = (s.share("arm", "leg") > .5) & (y < .1) & (s.n[:, 2] < -.2) & (np.abs((np.degrees(np.arctan2(s.n[:, 0], -s.n[:, 2])) + 22) % 44 - 22) < 15)
        c[nails] = rgb("7d7062")
        x = np.abs(p[:, 0])
        nostril = np.exp(-(((x - .095) / .02) ** 2 + ((s.f - 2.05) / .035) ** 2 + ((y - .62) / .02) ** 2)) * s.share("head")
        mouth = s.share("head") * np.exp(-((y - .455 - .25 * (2.1 - s.f)) / .008) ** 2) * step(1.72, 1.78, s.f)
        c = mix(c, rgb("2c2522"), np.clip(nostril * 1.4 + mouth * .8, 0, 1))
        c, eye = s.eye(c, "2a1c14", gaze=65, pupil=20, ring=60, wide=1.5)
        hide = 1 - np.clip(eye * 1.6 + horn, 0, 1)

        def relief(q):
            """Folds behind the shoulder, before the hind legs and on the neck, rings on the legs, and a net of cracks."""
            f, h = -q[:, 2], q[:, 1]
            fold = np.exp(-((f - .42 - .12 * (h - 1.0)) / .025) ** 2) * step(.55, .8, h) * step(1.5, 1.25, h) + np.exp(-((f + .5 + .25 * (h - .9)) / .025) ** 2) * step(.5, .7, h) * step(1.35, 1.1, h)
            neck = (np.sin((f - .25 * h) * 42) * .5 + .5) ** 6 * step(.98, 1.08, f) * step(1.42, 1.3, f) * (s.share("neck", "trunk"))
            legs = np.sin(h * 90 + 5 * rough(q, .2)) * s.share("arm", "leg") * .0008
            net = np.abs(rough(q, .05)) * .003 + rough(q, .18) * .003
            return (net + legs - fold * .014 - neck * .008) * hide + np.sin(h * 160 + 6 * rough(q * [3, .5, 3], .1)) * horn * .0012 - nostril * .01 - mouth * .003
        return c, .12 + eye + .15 * horn, relief
