"""The statues that sculptor.py carves, one line each. Directions of limbs: the first number points away from the body (to its own side), the second up, the third to whoever looks at it."""
import math

import numpy as np

STAND_F = dict(leg_r=((.06, -1, .0), (.03, -1, -.04)), leg_l=((.14, -1, .16), (.10, -1, -.22)), hips=(0, 3, 6), chest=(-2, -5, -8), head=(4, 3, 14))
STAND_M = dict(leg_r=((.10, -1, .02), (.06, -1, -.04)), leg_l=((.20, -1, .18), (.16, -1, -.12)), hips=(0, 2, 5), chest=(-2, -3, -6), head=(2, 0, 12))
STEP = dict(leg_r=((.08, -1, .32), (.05, -1, .02)), leg_l=((.10, -1, -.18), (.06, -1, -.42)), hips=(3, 0, -4), chest=(-2, 0, 8), head=(-2, 0, 8))
SIT = dict(leg_r=((.14, -.10, 1), (.04, -1, .12)), leg_l=((.22, -.04, 1), (.10, -1, -.22)), hips=(0, 0, 0), chest=(4, 0, 6), head=(5, 0, -10))
RIDE = dict(leg_r=((.62, -.62, .62), (-.02, -1, -.22)), leg_l=((.62, -.62, .62), (-.02, -1, -.22)), foot_r=(.15, -.12, 1), foot_l=(.15, -.12, 1), hips=(0, 0, 0), chest=(0, 0, 0), head=(2, 0, 0))
RECLINE = dict(hips=(-12, 58, 0), chest=(8, -30, 0), head=(8, -18, 12), leg_l=((1, -.02, .22), (1, -.16, .02)), leg_r=((-.86, .42, .42), (-.72, -.75, .12)))
# Under the clothes the body is a little larger, with folds.
GOWN = dict(cover=[("trunk", .010, .004), ("arms", .014, .006)], blouse=[dict(low=1.02, high=1.27)], skirts=[dict(top=1.03, length=1.12, full=2.6, hem=1.15, flare=30)])
CHITON = dict(cover=[("trunk", .010, .004), ("arms", .016, .007)], blouse=[dict(low=1.02, high=1.27)], skirts=[dict(top=1.03, length=1.12, full=2.6, hem=1.15, flare=30), dict(top=.99, length=.62, full=2.1, hem=1.3, flare=45, folds=11, seed=4, tilt=(.35, 0))])
ROBE = dict(cover=[("trunk", .016, .006), ("arms", .024, .010), ("fore", .020, .008)], skirts=[dict(top=1.12, length=1.12, full=2.4, hem=1.15, flare=25)])
MANTLE = dict(line=[("shoulder01.R", (-.10, .055, -.02)), ("shoulder01.R", (-.02, .075, -.07)), ("neck01", (0, .02, -.09)), ("shoulder01.L", (.02, .075, -.07)), ("shoulder01.L", (.10, .055, -.02))], long=1.38, full=2.1, hem=1.5)
TOGA = dict(line=[("shoulder01.L", (.10, .05, -.03)), ("shoulder01.L", (.03, .08, .02)), ("spine01", (.03, .02, .15)), ("spine03", (-.12, .0, .15)), ("spine04", (-.20, -.02, .04))], long=.95, full=1.8, hem=1.4, way=(0, -1, .25), puff=(0, 0, 1))
UNIFORM = dict(cover=[("trunk", .016, .002), ("arms", .013, .004), ("fore", .012, .003), ("legs", .012, .004), ("boots", .014, .003)])
COAT = dict(cover=[("trunk", .018, .003), ("arms", .017, .005), ("fore", .015, .004), ("legs", .014, .006), ("boots", .010, .002)])
ARMOUR = dict(cover=[("trunk", .022, 0), ("arms", .016, 0), ("fore", .014, 0), ("legs", .015, 0), ("boots", .014, 0)])


# --- Things ------------------------------------------------------------------------------------------------------------------------------

def fist(c, s):
    """The middle of a fist, and the way a stick lies in it, up from the little finger."""
    a, b, k = (c["H"]["finger%d-1.%s" % (i, s)] for i in (2, 5, 3))
    w = c["H"]["wrist." + s]
    d = c["C"].unit(a - b)
    palm = c["C"].unit(np.cross(k - w, d))
    side = c["G"]["wrist." + s] @ c["C"].palm_of(c["C"].RIG.shaped("man")[1], s)
    palm = palm if palm @ side > 0 else -palm
    return k + palm * .035, d


def stick(s, up, down, r=.012, way=None, tip=None):
    def make(c):
        p, d = fist(c, s)
        d = d if way is None else c["C"].unit(way)
        parts = [c["C"].rod(p - d * down, p + d * up, r)]
        if tip == "ball":
            parts.append(c["C"].blob(p + d * (up + r * 2), (r * 2.6,) * 3))
        if tip == "lily":
            for a in range(6):
                q = np.array([math.cos(a * math.pi / 3), 0, math.sin(a * math.pi / 3)])
                parts.append(c["C"].path_rod([p + d * up, p + d * (up + .07) + q * .035, p + d * (up + .13) + q * .012], [.018, .016, .004]))
        if tip == "cross":
            q = c["C"].unit(np.cross(d, c["C"].Z))
            parts += [c["C"].rod(p + d * (up - .08) - q * .10, p + d * (up - .08) + q * .10, r * 1.2)]
        if tip == "spear":
            parts.append(c["C"].rod(p + d * up, p + d * (up + .22), .035, .002, 6))
        if tip == "crook":
            q = c["C"].unit(np.cross(d, c["C"].Z))
            a = np.linspace(-.3, 4.6, 12)
            path = [p + d * (up + .09 + .09 * math.sin(t - .6)) + q * (.02 + .09 * (1 - math.cos(t - .6)) * .5 * (1 - t * .1)) for t in a]
            parts.append(c["C"].path_rod([p + d * up] + path, [r * 1.3] * 13))
        if tip == "torch":
            parts += [c["C"].rod(p + d * up * .6, p + d * up, r, .05), c["C"].blob(p + d * (up + .09), (.05, .11, .05), n=9, rough=.25)]
        if tip == "branch":
            for i in range(18):
                q = np.array([(-1) ** i * .5, .55, .25 * math.sin(i * 2.1)])
                b = p + d * up * (.35 + .65 * i / 17)
                parts.append(c["C"].rod(b, b + c["C"].unit(q) * .10, .016, .004, 5))
        return c["C"].joined(parts)
    return make


def sword(s, long=.85, way=None, broad=.028):
    def make(c):
        C = c["C"]
        p, d = fist(c, s)
        d = d if way is None else C.unit(way)
        q = C.unit(np.cross(d, C.Z if abs(d[2]) < .8 else C.X))
        n = np.cross(q, d)
        R = np.column_stack([q, d, n])
        return C.joined([C.rod(p - d * .08, p + d * .07, .017), C.blob(p - d * .09, (.026,) * 3), C.slab_(p + d * .08, (.22, .022, .03), R), C.slab_(p + d * (.08 + long / 2), (broad * 2, long, .016), R), C.rod(p + d * (.08 + long), p + d * (.14 + long), broad, .003, 4)])
    return make


def box_at(bone, offset, size, turn=(0, 0, 0)):
    """Something in or beside a hand: a book, a tablet, a hat."""
    def make(c):
        C = c["C"]
        return C.slab_(c["H"][bone] + np.array(offset), size, C.about(C.Y, turn[1]) @ C.about(C.X, turn[0]) @ C.about(C.Z, turn[2]))
    return make


def round_at(bone, offset, size, rough=0.0):
    return lambda c: c["C"].blob(c["H"][bone] + np.array(offset), size, n=14, rough=rough)


def scroll(s, long=.34):
    def make(c):
        p, d = fist(c, s)
        return c["C"].rod(p - d * long / 2, p + d * long / 2, .028, n=9)
    return make


def hat(kind):
    """On the head: measured from its joint, as the hair is."""
    def make(c):
        C, R, at = c["C"], c["head"], c["H"]["head"]
        to = lambda *q: at + R @ np.array(q, float)
        ring = lambda y, r, z=.015, n=20: [to(math.sin(t) * r, y, z + math.cos(t) * r * 1.18) for t in np.arange(n) * 2 * math.pi / n]
        if kind == "crown":
            pts = ring(.092, .088)
            parts = [C.path_rod(pts + [pts[0]], [.017] * (len(pts) + 1), 6)]
            for i, (a, b) in enumerate(zip(ring(.092, .088), ring(.145, .097))):
                if i % 2 == 0:
                    parts += [C.rod(a, b, .016, .010, 6), C.blob(b, (.016,) * 3, n=6)]
            return C.joined(parts)
        if kind == "kepi":
            return C.joined([C.rod(to(0, .085, .012), to(0, .175, .03), .103, .088, 18), C.slab_(to(0, .088, .135), (.13, .010, .07), R @ C.about(C.X, 24))])
        if kind == "helmet":                         # of 1915
            return C.joined([C.blob(to(0, .085, .01), (.108, .085, .13), R, 14), C.blob(to(0, .082, .01), (.135, .014, .165), R @ C.about(C.X, 6), 14), C.slab_(to(0, .165, -.005), (.018, .035, .17), R)])
        if kind == "antique":                        # with a crest
            crest = C.path_rod([to(0, .13, .12), to(0, .20, .07), to(0, .225, -.01), to(0, .19, -.10), to(0, .09, -.15), to(0, -.02, -.15)], [.016, .026, .032, .032, .028, .012])
            return C.joined([C.blob(to(0, .075, .008), (.100, .092, .125), R, 14), C.slab_(to(0, .10, .12), (.15, .012, .06), R @ C.about(C.X, 18)), crest])
        if kind == "bicorne":
            return C.joined([C.blob(to(0, .125, .01), (.10, .07, .115), R, 12), C.blob(to(0, .135, .05), (.19, .095, .022), R @ C.about(C.X, -8), 14), C.blob(to(0, .145, -.04), (.18, .11, .022), R @ C.about(C.X, 8), 14)])
        if kind == "soft":                           # a flat velvet cap
            return C.joined([C.blob(to(-.01, .125, .0), (.135, .045, .14), R @ C.about(C.Z, 6), 12), C.rod(to(0, .085, .01), to(0, .12, .01), .10, .105, 16)])
        if kind == "hat":                            # brimmed, felt
            return C.joined([C.blob(to(0, .12, .005), (.092, .085, .112), R, 12), C.blob(to(0, .088, .01), (.155, .012, .185), R @ C.about(C.X, 4), 14)])
        if kind == "mitre":
            out = [(.075, .100, .118), (.13, .106, .122), (.19, .104, .095), (.25, .078, .060), (.31, .038, .030), (.345, .006, .008)]
            t = np.arange(24) * math.pi / 12
            v = np.array([to(math.sin(a) * w, y, .012 + math.cos(a) * d) for y, w, d in out for a in t] + [to(0, .075, .012), to(0, .35, .012)])
            i = np.arange(24)
            j = (i + 1) % 24
            f = [np.column_stack(q) for k in range(5) for q in ((i + 24 * k, j + 24 * k, j + 24 * k + 24), (i + 24 * k, j + 24 * k + 24, i + 24 * k + 24))]
            return v, np.concatenate(f + [np.column_stack([np.full(24, 144), j, i]), np.column_stack([np.full(24, 145), i + 120, j + 120])])
        if kind == "veil":
            return C.joined([C.blob(to(0, .07, -.012), (.102, .098, .122), R, 14), C.path_rod([to(0, .04, -.045), to(0, -.08, -.055), to(0, -.24, -.075)], [.095, .098, .11], 14)])
        if kind == "phrygian":
            return C.joined([C.blob(to(0, .095, .0), (.10, .085, .122), R, 14), C.path_rod([to(0, .15, .0), to(0, .20, .045), to(0, .185, .10)], [.075, .055, .030], 12)])
        if kind == "star":
            parts = []
            for i, b in enumerate(ring(.11, .10)):
                if i % 2 == 0:
                    parts.append(C.rod(b, to(0, .11, .015) + (b - to(0, .11, .015)) * 1.7 + R @ np.array([0, .10, 0]), .014, .002, 5))
            pts = ring(.092, .088)
            return C.joined(parts + [C.path_rod(pts + [pts[0]], [.015] * (len(pts) + 1), 6)])
        raise KeyError(kind)
    return make


def wings(span=1.25, open_=.55, lift=.85):
    def make(c):
        C = c["C"]
        back = c["G"]["spine01"]
        return C.joined([C.wing(c["H"]["spine01"] + back @ np.array([e * .07, .02, -.12]), back @ np.array([e * open_, .12, -.45]), back @ np.array([e * .22, lift, -.28]), span) for e in (-1, 1)])
    return make


def reins(s="L"):
    def make(c):
        C = c["C"]
        p, _ = fist(c, s)
        parts = []
        for z in (-.55, .55):
            a = c["place"]("head", (-5.0, 17.5, 1.0 + z))
            b = c["place"]("neck", (-2.7, 15.2, z * 3.6))
            parts.append(C.path_rod([a, (a + b) / 2 + [0, -.05, 0], (b + p) / 2 + [0, -.02, 0], p], [.012] * 4, 5))
        return C.joined(parts)
    return make


def banner(s, high=1.7, wide=.85, down=.45):
    def make(c):
        C = c["C"]
        p, _ = fist(c, s)
        d = C.unit([-.08, 1, .10])
        parts = [C.rod(p - d * down, p + d * high, .015), C.rod(p + d * high, p + d * (high + .16), .03, .003, 6)]
        n, k = 26, 12
        t, u = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k))
        a = p + d * (high - .06)
        P = a + (-t * wide)[..., None] * np.array([.35, 0, .94]) - (u * .62 * (1 - .55 * t))[..., None] * d + (np.sin(t * 9 + u * 2) * .06 * t)[..., None] * np.array([.94, .1, -.35]) - (t ** 2 * .16)[..., None] * C.Y
        return C.joined(parts + [C.sheet_solid(P, .022)])
    return make


def collar(c):
    C, R, at = c["C"], c["G"]["neck01"], c["H"]["neck01"]
    return C.rod(at + R @ np.array([0, .0, .005]), at + R @ np.array([0, .065, .02]), .080, .072, 14)


def ruff(c):
    C, R, at = c["C"], c["G"]["neck01"], c["H"]["neck02"]
    pts = [at + R @ np.array([math.sin(t) * .10, .012 * (-1) ** i, .015 + math.cos(t) * .11]) for i, t in enumerate(np.arange(28) * math.pi / 14)]
    return C.path_rod(pts + [pts[0]], [.018] * 29, 6)


def lapels(c):
    C, R, at = c["C"], c["G"]["spine01"], c["H"]["spine01"]
    out = [collar(c)]
    for e in (-1, 1):
        out.append(C.path_rod([c["H"]["neck01"] + R @ np.array([e * .06, .03, .03]), at + R @ np.array([e * .075, -.02, .135]), at + R @ np.array([e * .02, -.24, .165])], [.020, .026, .012], 7))
    return C.joined(out)


def seat(size=(.62, .46, .55), back=0.0):
    """What a seated figure sits on."""
    def make(c):
        C = c["C"]
        q = (c["H"]["upperleg01.L"] + c["H"]["upperleg01.R"]) / 2
        top = q[1] - .085
        parts = [C.slab_([q[0], top / 2, q[2] + .02], (size[0], top, size[2]))]
        if back:
            parts.append(C.slab_([q[0], back / 2, q[2] - .235], (size[0], back, .08)))
        return C.joined(parts)
    return make


def rock(size=(.5, .3, .4), offset=(0, 0, 0), bone="root", rough=.35):
    def make(c):
        q = c["H"][bone] + np.array(offset, float)
        v, f = c["C"].blob([q[0], q[1], q[2]], size, n=13, rough=rough, seed=3)
        v[:, 1] = np.maximum(v[:, 1], 0)
        return v, f
    return make


def urn(bone, offset, r=.15, way=(0, 1, 0)):
    def make(c):
        C = c["C"]
        p, d = c["H"][bone] + np.array(offset, float), C.unit(way)
        q = [(-1.35, .42), (-1.0, .75), (-.3, 1.0), (.3, .95), (.8, .55), (1.05, .42), (1.35, .62)]
        return C.joined([C.rod(p + d * a[0] * r, p + d * b[0] * r, a[1] * r, b[1] * r, 14) for a, b in zip(q[:-1], q[1:])])
    return make


def alone(pose):
    def make(C):
        import sculpt_animals as A
        parts, place, _ = A.horse(C, pose)
        V, F = C.joined(parts)
        V, F = C.skin_of(V, F, .010, 9000, [(place("head", (-4.4, 18, 0)), .45, .35)])
        print("horse", pose, len(F), np.ptp(V, axis=0).round(2))
        return V, F, np.zeros((5, 3))
    return make


TUNIC = dict(top="spine04", length=.34, full=1.9, hem=1.3, flare=60, folds=9)
def beast(pose):
    def make(C):
        import sculpt_animals as A
        parts, at, R = A.lion(C, pose)
        V, F = C.joined(parts)
        V, F = C.skin_of(V, F, .009, 11000, [(np.array(at) + R @ np.array([0, 0, .1]), .42, .12)], 3)
        print("lion", pose, len(F), np.ptp(V, axis=0).round(2))
        return V, F, np.zeros((5, 3))
    return make


KING = dict(MANTLE, long=1.05, way=(0, -.55, -.85), full=2.3)

FIGURES = {
    "horse_walk": alone("walk"), "horse_stand": alone("stand"), "horse_rear": alone("rear"),
    "lion_walk": beast("walk"), "lion_lie": beast("lie"), "lion_sit": beast("sit"), "lion_belfort": beast("belfort"),
    # On horseback.
    "ride_louis14": dict(body="man", hair="allonge", horse=dict(calm=.8, look=-12), saddle=(2.0, 12.7, 0), skirts=[TUNIC], cover=[("trunk", .020, 0), ("arms", .018, .007), ("boots", .014, .002)], things=[reins()], cloaks=[dict(KING, wind=(0, 0, -4))],
        pose=dict(RIDE, hips=(12, 0, 0), chest=(-4, 0, -8), head=(-4, 0, -14), leg_r=((.66, -.62, .5), (.02, -1, -.30)), leg_l=((.66, -.62, .5), (.02, -1, -.30)), arm_r=((.75, -.15, .55), (.35, .2, .95)), arm_l=((.35, -1, .25), (-.35, .25, 1)), grip_r=.35, grip_l=.95)),
    "ride_henri": dict(body="man", hair="short beard", horse="walk", **ARMOUR, skirts=[dict(TUNIC, length=.24)], things=[reins(), ruff, stick("R", .22, .16, .018)], cloaks=[dict(line=[("shoulder01.R", (-.08, .06, .03)), ("spine01", (0, .02, -.13)), ("spine03", (.12, -.05, -.10)), ("spine05", (.17, -.04, .02))], long=.45, full=1.6, way=(0, -.8, -.5))],
        pose=dict(RIDE, chest=(0, 0, -10), head=(0, 0, -12), arm_r=((.55, -.75, .35), (.15, -.35, 1)), arm_l=((.35, -1, .20), (-.30, .15, 1)), grip_r=.95, grip_l=.95)),
    "ride_louis13": dict(body="man", hair="wreath goatee", horse="walk", skirts=[TUNIC], cover=[("trunk", .020, 0), ("arms", .018, .007), ("boots", .014, .002)], things=[reins()], cloaks=[KING],
        pose=dict(RIDE, chest=(0, 0, 4), head=(0, 0, 10), arm_r=((.65, -.35, .65), (.30, .10, 1)), arm_l=((.35, -1, .20), (-.30, .15, 1)), grip_r=.2, grip_l=.95)),
    "ride_jeanne": dict(body="woman", hair="wreath", horse="walk", **ARMOUR, skirts=[dict(TUNIC, length=.26)], things=[reins(), banner("R")], cloth_low=.2,
        pose=dict(RIDE, head=(-4, 0, 0), leg_r=((.52, -.72, .55), (.0, -1, .10)), leg_l=((.52, -.72, .55), (.0, -1, .10)), arm_r=((.55, .05, .75), (.10, .85, .45)), arm_l=((.35, -1, .20), (-.30, .15, 1)), grip_r=.95, grip_l=.95)),
    "ride_jeanne_sword": dict(body="woman", hair="short", horse="levade", **ARMOUR, skirts=[dict(TUNIC, length=.26)], things=[reins(), sword("R", .9, (-.1, 1, .25))],
        pose=dict(RIDE, hips=(4, 0, 0), chest=(-8, 0, 0), head=(-14, 0, 0), arm_r=((.45, .75, .35), (.05, 1, .25)), arm_l=((.35, -1, .30), (-.30, .15, 1)), grip_r=.95, grip_l=.95)),
    "ride_charlemagne": dict(body="man", hair="long beard moustache", horse="walk", cover=[("trunk", .020, .005), ("arms", .024, .008), ("fore", .014, .003), ("boots", .016, .003)], things=[hat("crown"), stick("R", .95, .55, .016, (-.1, 1, .15), "lily"), reins()],
        skirts=[dict(top="spine04", length=.62, full=2.2, hem=1.3, flare=60)], cloaks=[KING], pose=dict(RIDE, head=(6, 0, 8), arm_r=((.55, -.55, .60), (.05, .30, 1)), arm_l=((.35, -1, .20), (-.30, .15, 1)), grip_r=.95, grip_l=.95)),
    "ride_marshal": dict(body="man", hair="short moustache", horse="stand", **UNIFORM, things=[hat("kepi"), collar, reins()], skirts=[dict(top="spine04", length=.36, full=1.4, hem=1.2, flare=50, folds=5)], cloth_low=.22,
        pose=dict(RIDE, head=(0, 0, 12), arm_r=((.35, -1, .10), (.10, -.55, .85)), arm_l=((.35, -1, .20), (-.30, .10, 1)), grip_r=.7, grip_l=.95)),
    "ride_sword": dict(body="man", hair="wig", horse="walk", **UNIFORM, things=[hat("bicorne"), collar, reins(), sword("R", .85, (-.15, 1, .30))], skirts=[dict(top="spine04", length=.42, full=1.5, hem=1.3, flare=55, folds=6)], cloaks=[dict(MANTLE, long=.8, way=(0, -.6, -.8))],
        pose=dict(RIDE, head=(-4, 0, 6), arm_r=((.35, .85, .30), (.05, 1, .15)), arm_l=((.35, -1, .20), (-.30, .10, 1)), grip_r=.95, grip_l=.95)),
    "ride_robe": dict(body="man", hair="short beard", horse="walk", cover=[("trunk", .022, .006), ("arms", .026, .010), ("fore", .022, .006), ("boots", .014, .003)], things=[hat("soft"), scroll("R"), reins()], skirts=[dict(top="spine03", length=.85, full=2.4, hem=1.3, flare=60)],
        pose=dict(RIDE, head=(0, 0, 6), arm_r=((.55, -.45, .70), (.10, .35, 1)), arm_l=((.35, -1, .20), (-.30, .15, 1)), grip_r=.95, grip_l=.95)),
    # Women in long gowns, for allegories on squares and buildings.
    "gown_raise": dict(body="woman", hair="wreath", **CHITON, pose=dict(STAND_F, arm_r=((.35, .85, .25), (.1, 1, .15)), arm_l=((.45, -1, .05), (.25, -.75, .75)), grip_r=.8, grip_l=.4)),
    "gown_rest": dict(body="woman", hair="bun", **GOWN, pose=dict(STAND_F, arm_r=((.30, -1, .10), (-.35, .15, 1)), arm_l=((.35, -1, .0), (.10, -1, .22)), grip_r=.5, grip_l=.5)),
    "gown_step": dict(body="woman", hair="bun", **CHITON, pose=dict(STEP, arm_r=((.75, .10, .60), (.45, .35, .8)), arm_l=((.45, -1, -.25), (.35, -.8, .25)), grip_r=.2, grip_l=.4)),
    "seated_gown": dict(body="woman", hair="bun", cover=GOWN["cover"], blouse=[dict(low=.76, high=1.0)], base=False, skirts=[dict(top=.77, length=.98, full=2.7, hem=1.15, flare=80)], things=[seat()],
        pose=dict(SIT, arm_r=((.5, -.9, .2), (-.1, -.35, 1)), arm_l=((.6, -1, -.15), (.2, -.8, .5)))),
    "seated_raise": dict(body="woman", hair="wreath", cover=GOWN["cover"], blouse=[dict(low=.76, high=1.0)], base=False, skirts=[dict(top=.77, length=.98, full=2.7, hem=1.15, flare=80, seed=5)], things=[seat()],
        pose=dict(SIT, head=(0, 0, 14), chest=(2, 0, -6), arm_r=((.45, .60, .40), (.05, 1, .25)), arm_l=((.45, -1, .25), (.0, -.40, 1)), grip_r=.9, grip_l=.6)),
    "victory": dict(body="woman", hair="bun", **CHITON, things=[wings(), lambda c: c["C"].joined([wreath_at(c, e) for e in "LR"])],
        pose=dict(STEP, leg_r=((.05, -1, .06), (.03, -1, -.05)), leg_l=((.08, -1, -.05), (.05, -1, -.35)), arm_r=((.55, .75, .20), (.35, 1, .10)), arm_l=((.55, .75, .20), (.35, 1, .10)), grip_r=.8, grip_l=.8)),
}

FROCK = dict(top="spine04", length=.62, full=1.5, hem=1.25, flare=14, folds=6)          # the skirts of a coat, to the knee
KILT = dict(top="spine05", length=.44, full=1.9, hem=1.3, flare=30, folds=11)
LOIN = dict(top="upperleg01.L", up=.075, length=.36, full=1.7, hem=1.3, flare=22, folds=7, tilt=(.12, 0))
FIGURES.update({
    # Men in robes and mantles.
    "king": dict(body="man", hair="long beard moustache", **ROBE, cloaks=[MANTLE], things=[hat("crown"), stick("R", .40, .26, .014, (-.10, 1, .10), "lily"), round_at("finger3-1.L", (0, .07, .02), (.055,) * 3)],
        pose=dict(STAND_M, arm_r=((.40, -.9, .25), (.25, .35, .95)), arm_l=((.35, -1, .15), (.0, -.05, 1)), palm_l=(0, 1, 0), grip_r=.95, grip_l=.3)),
    "saint": dict(body="man", hair="short beard moustache", **ROBE, cloaks=[TOGA], things=[box_at("wrist.L", (-.02, .06, .10), (.17, .24, .05), (-25, 15, 0))],
        pose=dict(STAND_M, arm_r=((.35, -.95, .20), (.05, .75, .75)), arm_l=((.25, -1, .12), (-.35, .05, 1)), grip_r=.25, grip_l=.6)),
    "bishop": dict(body="man", hair="short", **ROBE, cloaks=[MANTLE], things=[hat("mitre"), stick("L", .85, .95, .014, (.05, 1, .05), "crook")],
        pose=dict(STAND_M, arm_r=((.35, -.9, .30), (.0, .85, .70)), arm_l=((.45, -.8, .35), (.15, .40, .90)), grip_r=.35, grip_l=.95)),
    "thinker": dict(body="man", hair="short beard", **ROBE, cloaks=[TOGA], things=[scroll("L")],
        pose=dict(STAND_M, head=(8, 0, -14), arm_r=((.20, -1, .30), (-.35, .85, .55)), arm_l=((.30, -1, .05), (.05, -.45, .9)), grip_r=.6, grip_l=.9)),
    "queen": dict(body="woman", hair="bun", **GOWN, cloaks=[MANTLE], things=[hat("crown"), stick("R", .45, .30, .012, (-.25, 1, .25), "lily")],
        pose=dict(STAND_F, arm_r=((.30, -1, .15), (.05, .05, 1)), arm_l=((.35, -1, -.05), (-.45, -.25, .85)), grip_r=.95, grip_l=.5)),
    "saint_woman": dict(body="woman", hair="bun", **GOWN, cloaks=[MANTLE], things=[hat("veil")],
        pose=dict(STAND_F, head=(10, 0, 6), arm_r=((.20, -1, .25), (-.42, .75, .75)), arm_l=((.20, -1, .25), (-.42, .75, .75)), hand_r=(-.2, 1, .3), hand_l=(-.2, 1, .3), grip_r=.1, grip_l=.1)),
    "madonna": dict(body="woman", hair="bun", **GOWN, cloaks=[MANTLE], things=[hat("crown"), lambda c: infant(c)],
        pose=dict(STAND_F, head=(8, 0, 22), hips=(0, -5, 4), arm_r=((.30, -1, .10), (.05, .10, 1)), arm_l=((.25, -1, .10), (-.15, .10, 1)), grip_r=.4, grip_l=.5)),
    # Coats and uniforms.
    "coat_point": dict(body="man", hair="wig", **COAT, skirts=[FROCK], things=[lapels], pose=dict(STEP, arm_r=((.75, .20, .65), (.35, .35, .9)), arm_l=((.55, -.85, -.10), (-.35, -.45, .75)), grip_r=.15, grip_l=.6)),
    "coat_stand": dict(body="man", hair="short whiskers", **COAT, skirts=[FROCK], things=[lapels, box_at("finger3-1.L", (.01, -.05, .02), (.04, .20, .15), (15, 0, 0))],
        pose=dict(STAND_M, arm_r=((.30, -1, .10), (-.40, .15, .95)), arm_l=((.30, -1, .0), (.10, -1, .22)), grip_r=.5, grip_l=.6)),
    "coat_wig": dict(body="man", hair="wig", **COAT, skirts=[FROCK], things=[lapels, stick("R", .12, .80, .010, (-.25, 1, -.12), "ball")],
        pose=dict(STAND_M, arm_r=((.45, -.95, .10), (.35, -.70, .50)), arm_l=((.40, -1, -.15), (-.40, -.25, .85)), grip_r=.95, grip_l=.5)),
    "coat_wide": dict(body="man", hair="allonge", **COAT, skirts=[dict(FROCK, length=.66, full=1.9, flare=24)], cloaks=[dict(MANTLE, long=1.0, full=1.6)], things=[scroll("R")],
        pose=dict(STAND_M, arm_r=((.45, -.90, .25), (.20, .10, 1)), arm_l=((.45, -1, -.15), (-.35, -.35, .80)), grip_r=.95, grip_l=.5)),
    "coat_worker": dict(body="hero", hair="short moustache", **COAT, skirts=[dict(FROCK, length=.22)], things=[lapels, stick("R", .30, .55, .016), box_at("finger3-1.R", (0, .30, .0), (.10, .07, .24))], pose=dict(STEP, arm_r=((.30, -1, .15), (.10, -.55, .85)), arm_l=((.40, -1, -.15), (.15, -.85, .45)), grip_r=.95, grip_l=.7)),
    "greatcoat": dict(body="man", hair="moustache", **COAT, skirts=[dict(FROCK, length=.86, full=1.5, flare=16)], things=[lapels, hat("hat"), stick("R", .10, .82, .011, (-.10, 1, -.30))],
        pose=dict(STEP, chest=(6, 0, 6), arm_r=((.35, -1, .20), (.20, -.85, .45)), arm_l=((.35, -1, -.25), (.10, -.95, .15)), grip_r=.95, grip_l=.8)),
    "marshal": dict(body="man", hair="short moustache", **UNIFORM, skirts=[dict(FROCK, length=.36)], things=[hat("kepi"), collar, stick("R", .22, .18, .015)], pose=dict(STAND_M, arm_r=((.40, -.95, .20), (.10, -.35, .95)), arm_l=((.40, -1, -.10), (-.25, -.55, .60)), grip_r=.95, grip_l=.7)),
    "sabre": dict(body="man", hair="short", **UNIFORM, skirts=[dict(FROCK, length=.40)], things=[collar, hat("bicorne"), sword("R", .80, (.25, .9, .30), .020)], pose=dict(STEP, head=(-12, 0, 26), chest=(-6, 0, -10), arm_r=((.55, .70, .35), (.30, .95, .20)), arm_l=((.45, -1, .0), (.05, -.80, .55)), grip_r=.95, grip_l=.9)),
    "soldier": dict(body="man", hair="moustache", **UNIFORM, skirts=[dict(FROCK, length=.60, full=1.4)], things=[hat("helmet"), collar, stick("R", .50, .95, .020, (-.06, 1, .05))], pose=dict(STAND_M, arm_r=((.35, -.95, .25), (.10, .10, 1)), arm_l=((.30, -1, .05), (.05, -1, .15)), grip_r=.95, grip_l=.7)),
    "zouave": dict(body="man", hair="moustache goatee", cover=[("trunk", .018, .003), ("arms", .017, .005), ("fore", .012, .003), ("boots", .012, .002)], skirts=[dict(top="spine04", length=.62, full=2.4, hem=.85, flare=22, folds=12)], things=[hat("phrygian"), collar, stick("R", .50, .95, .020, (-.06, 1, .05))],
        pose=dict(STAND_M, arm_r=((.35, -.95, .25), (.10, .10, 1)), arm_l=((.55, -.80, -.10), (-.40, -.35, .70)), grip_r=.95, grip_l=.8)),
    "knight": dict(body="man", hair="short", **ARMOUR, skirts=[KILT], things=[hat("antique"), stick("L", 1.15, .95, .016, (.05, 1, .05), "spear")], cloaks=[dict(MANTLE, long=1.05)],
        pose=dict(STAND_M, arm_r=((.40, -1, .05), (.05, -.75, .55)), arm_l=((.45, -.85, .30), (.15, .20, 1)), grip_r=.7, grip_l=.95)),
    "maid_armour": dict(body="woman", hair="short", **ARMOUR, skirts=[dict(KILT, length=.34)], things=[collar, sword("R", .85, (-.05, -1, .22)), banner("L", 1.35, .7, .7)], pose=dict(STAND_F, head=(-8, 0, 10), arm_r=((.35, -1, .05), (.10, -.70, .60)), arm_l=((.45, -.55, .55), (.10, .65, .75)), grip_r=.95, grip_l=.95)),
    # The large ones that rule a square: finer than the others.
    "liberty": dict(body="woman", hair="bun", fine=2.2, **GOWN, cloaks=[dict(TOGA, long=1.18, full=2.0)], things=[hat("star"), stick("R", .20, .22, .024, (.02, 1, .05), "torch"), box_at("wrist.L", (.05, .13, .05), (.23, .37, .045), (6, -28, -14))],
        pose=dict(STAND_F, head=(-2, 0, 4), arm_r=((.22, 1, .12), (.02, 1, .04)), arm_l=((.42, -1, .02), (-.05, -.10, 1)), grip_r=.95, grip_l=.7)),
    "marianne": dict(body="woman", hair="long", fine=2.0, **GOWN, cloaks=[dict(MANTLE, wind=(0, 0, -2))], things=[hat("phrygian"), stick("R", .42, .12, .012, (-.1, 1, .15), "branch"), box_at("wrist.L", (.05, -.24, .05), (.28, .56, .06), (-4, 10, 0))],
        pose=dict(STAND_F, head=(-2, 0, -4), arm_r=((.55, .85, .15), (.20, 1, .15)), arm_l=((.40, -1, .10), (.12, -.55, .80)), grip_r=.95, grip_l=.2)),
    "athena": dict(body="woman", hair="long", **CHITON, cloaks=[dict(MANTLE, long=1.0)], things=[hat("antique"), stick("R", .62, 1.75, .018, (0, 1, .03), "spear"), lambda c: c["C"].joined([c["C"].blob(c["H"]["wrist.L"] + np.array([.10, -.36, .10]), (.07, .40, .40), n=20), c["C"].blob(c["H"]["wrist.L"] + np.array([.16, -.36, .10]), (.05, .10, .10), n=10)])],
        pose=dict(STAND_F, head=(0, 0, 0), arm_r=((.60, .45, .35), (.10, 1, .30)), arm_l=((.50, -1, .02), (.12, -1, .10)), grip_r=.95, grip_l=.5)),
    # More kings, so that a row of them isn't one man twenty times.
    "king_b": dict(body="man", hair="long moustache", **ROBE, cloaks=[MANTLE], things=[hat("crown"), stick("L", .34, .22, .013, (.12, 1, .12), "lily")], pose=dict(STAND_M, head=(2, 0, -14), arm_r=((.35, -1, .10), (-.35, .10, .95)), arm_l=((.40, -.95, .20), (.10, .30, 1)), grip_r=.4, grip_l=.95)),
    "king_c": dict(body="old", hair="long beard moustache", **ROBE, cloaks=[TOGA], things=[hat("crown"), sword("R", .72, (-.03, -1, .12))], pose=dict(STAND_M, head=(6, 0, 8), arm_r=((.35, -1, .10), (.06, -.60, .75)), arm_l=((.35, -1, .05), (-.40, -.10, .9)), grip_r=.95, grip_l=.4)),
    # Angels.
    "archangel": dict(body="hero", hair="curls", cover=[("trunk", .020, 0), ("arms", .012, .004), ("boots", .014, .003)], skirts=[KILT], things=[wings(1.35), sword("R", .95, (-.75, .62, .25))], cloaks=[dict(MANTLE, long=1.0, wind=(5, 1, -4), way=(.5, -.6, -.7))],
        pose=dict(leg_r=((.14, -1, .10), (.05, -1, -.10)), leg_l=((.30, -.75, .62), (.10, -1, -.20)), hips=(0, 2, 0), chest=(6, -4, -10), head=(10, 4, 8), arm_r=((.55, .75, .10), (-.20, 1, .15)), arm_l=((.75, -.10, .55), (.35, -.35, .85)), grip_r=.95, grip_l=.3)),
    "angel": dict(body="woman", hair="long", **CHITON, things=[wings(1.15, .35, .95)], pose=dict(STAND_F, arm_r=((.30, -1, .15), (-.40, .60, .85)), arm_l=((.30, -1, .15), (-.40, .60, .85)), hand_r=(-.3, .9, .3), hand_l=(-.3, .9, .3), grip_r=.1, grip_l=.1)),
    "angel_trumpet": dict(body="woman", hair="long", **CHITON, things=[wings(1.15, .35, .95), lambda c: c["C"].joined([c["C"].rod(fist(c, "R")[0], fist(c, "R")[0] + np.array([-.35, .35, .62]), .012, .018), c["C"].rod(fist(c, "R")[0] + np.array([-.35, .35, .62]), fist(c, "R")[0] + np.array([-.42, .42, .74]), .02, .075, 12)])],
        pose=dict(STEP, head=(-14, 0, -20), arm_r=((.45, -.15, .75), (-.30, .75, .55)), arm_l=((.45, -1, -.05), (.25, -.75, .45)), grip_r=.9, grip_l=.4)),
    # Nudes, with a cloth where stone has one.
    "genius": dict(body="hero", hair="curls", base=False, skirts=[dict(top="spine05", up=.02, length=.50, full=2.0, hem=1.2, flare=70, folds=9)], things=[stick("R", .16, .20, .022, (.05, 1, .10), "torch")],
        pose=dict(leg_r=((.55, -.50, .70), (.10, -.80, -.62)), leg_l=((.55, -.62, .20), (.12, -.70, -.75)), hips=(18, 0, 0), chest=(16, 0, 10), head=(-16, 0, 12), arm_r=((.62, .55, .60), (.30, .80, .60)), arm_l=((.55, -.70, .40), (.0, -.75, .55)), grip_r=.95, grip_l=.3)),
    "push": dict(body="hero", hair="short beard", skirts=[dict(KILT, length=.60, full=1.5)], things=[lambda c: c["C"].path_rod([fist(c, "L")[0] + np.array(q) for q in ([0, .16, 0], [.02, -.40, -.06], [.03, -.62, -.09])], [.014, .016, .016], 7)],
        pose=dict(leg_r=((.08, -.85, .62), (.05, -1, -.10)), leg_l=((.12, -.85, -.55), (.08, -.90, -.62)), hips=(16, 0, 0), chest=(12, 0, -10), head=(-8, 0, 0), arm_r=((.35, -.05, 1), (.05, .15, 1)), arm_l=((.50, -.85, .10), (.20, -.75, .45)), hand_r=(-.1, .9, .4), grip_r=.1, grip_l=.95)),
    "youth": dict(body="hero", hair="curls", skirts=[LOIN], pose=dict(STAND_M, arm_r=((.35, -1, -.05), (.05, -1, .35)), arm_l=((.55, -.9, .1), (-.2, .6, .7)), grip_r=.6, grip_l=.6)),
    "hercules": dict(body="hero", hair="curls beard moustache", skirts=[LOIN], things=[lambda c: c["C"].path_rod([fist(c, "R")[0] + np.array(q) for q in ([0, .10, 0], [-.02, -.35, .03], [-.04, -.72, .05])], [.025, .050, .075], 9)],
        pose=dict(STAND_M, arm_r=((.45, -1, .0), (.12, -.95, .15)), arm_l=((.50, -.90, -.10), (-.35, -.15, .85)), grip_r=.9, grip_l=.8)),
    "groom": dict(body="hero", hair="curls", skirts=[dict(LOIN, length=.42)], pose=dict(leg_r=((.30, -.80, .45), (.15, -1, -.15)), leg_l=((.45, -.95, -.35), (.35, -.95, -.40)), hips=(0, -4, -20), chest=(-8, -8, -20), head=(-16, 0, -10), arm_r=((.35, .85, .35), (.10, 1, .30)), arm_l=((.55, .45, .60), (-.10, .75, .65)), grip_r=.95, grip_l=.95)),
    "atlas": dict(body="hero", hair="curls beard moustache", skirts=[dict(LOIN, length=.62)], pose=dict(STAND_M, chest=(10, 0, 0), head=(26, 0, 10), arm_r=((.80, .25, -.05), (-.40, .90, -.20)), arm_l=((.80, .25, -.05), (-.40, .90, -.20)), hand_r=(-.6, .5, -.3), hand_l=(-.6, .5, -.3), grip_r=.2, grip_l=.2)),
    "caryatid": dict(body="woman", hair="bun", **CHITON, pose=dict(STAND_F, head=(0, 0, 0), chest=(0, -3, 0), arm_r=((.45, .80, .05), (-.55, .75, -.05)), arm_l=((.45, .80, .05), (-.55, .75, -.05)), hand_r=(-.3, 1, 0), hand_l=(-.3, 1, 0), grip_r=.1, grip_l=.1)),
    "nymph_globe": dict(body="woman", hair="bun", skirts=[dict(LOIN, length=.52, full=1.9)], cover=[("trunk", .011, .005)], pose=dict(STEP, head=(-14, 0, 12), chest=(-6, 4, 10), arm_r=((.40, .85, .15), (.15, 1, .0)), arm_l=((.40, .85, .15), (.15, 1, .0)), hand_r=(.0, .8, -.5), hand_l=(.0, .8, -.5), grip_r=.1, grip_l=.1)),
    "nymph_urn": dict(body="woman", hair="bun", **GOWN, things=[urn("shoulder01.R", (-.13, .17, .02), .12, (.35, .9, .1))], pose=dict(STAND_F, head=(4, 0, 18), arm_r=((.55, .55, .20), (-.20, .95, .05)), arm_l=((.35, -1, .05), (-.25, -.55, .75)), grip_r=.3, grip_l=.4)),
    "putto": dict(body="child", hair="curls", skirts=[dict(LOIN, length=.24, full=1.6)], pose=dict(STAND_M, arm_r=((.55, .55, .30), (.10, 1, .15)), arm_l=((.60, -.75, .15), (.15, -.55, .80)), grip_r=.7, grip_l=.4)),
    # Seated and lying.
    "seated_coat": dict(body="man", hair="short", **COAT, base=False, skirts=[dict(top="spine03", length=.52, full=1.6, hem=1.2, flare=70, folds=6)], things=[lapels, seat((.66, .46, .60), .98)], pose=dict(SIT, chest=(8, 0, -6), head=(6, 0, 10), arm_r=((.45, -.95, .25), (-.10, -.15, 1)), arm_l=((.50, -.95, .05), (.10, -.10, 1)), grip_r=.4, grip_l=.6)),
    "seated_wig": dict(body="man", hair="wig", **COAT, base=False, skirts=[dict(top="spine03", length=.52, full=1.7, hem=1.2, flare=70, folds=6)], things=[lapels, seat((.66, .46, .60), .98), box_at("wrist.L", (-.02, .06, .08), (.17, .03, .23), (15, 10, 0))], pose=dict(SIT, chest=(10, 0, -6), head=(2, 0, 16), arm_r=((.50, -.75, .45), (-.05, .35, 1)), arm_l=((.45, -.95, .15), (-.15, -.10, 1)), grip_r=.3, grip_l=.3)),
    "seated_robe": dict(body="man", hair="long beard moustache", cover=ROBE["cover"], base=False, skirts=[dict(top="spine02", length=1.15, full=2.5, hem=1.15, flare=80)], things=[seat((.70, .46, .62), 1.15)], pose=dict(SIT, chest=(2, 0, 0), head=(4, 0, 0), arm_r=((.45, -.75, .45), (.0, .60, .90)), arm_l=((.45, -.95, .15), (-.10, -.15, 1)), grip_r=.3, grip_l=.4)),
    "seated_nude": dict(body="hero", hair="curls beard moustache", base=False, things=[rock((.36, .34, .36), (0, -.42, -.10)), rock((.42, .14, .45), (0, -.62, .10))], skirts=[dict(top="spine05", up=.02, length=.62, full=2.0, hem=1.2, flare=80, folds=9)],
        pose=dict(SIT, chest=(14, 0, 8), head=(10, 0, -16), arm_r=((.45, -.80, .45), (-.10, .10, 1)), arm_l=((.65, -.85, -.20), (.20, -.80, .45)), grip_r=.6, grip_l=.5)),
    "river": dict(body="hero", hair="long beard moustache", base=False, things=[lambda c: urn("lowerarm01.R", (-.02, -.13, .0), .17, (-.9, .15, .35))(c), lambda c: c["C"].slab_([.35, .02, .02], (2.1, .10, .78))],
        drapes=[dict(at=("upperleg01.L", (.04, .26, .06)), size=(.95, 1.0), tight=.72, slope=-22)], pose=dict(RECLINE, arm_r=((.45, -.85, .05), (.10, -.20, 1)), arm_l=((.45, -.75, .45), (.75, -.30, .45)), grip_r=.4, grip_l=.5)),
    "river_woman": dict(body="woman", hair="long", base=False, cover=[("trunk", .012, .005)], things=[lambda c: urn("lowerarm01.R", (-.02, -.13, .0), .16, (-.9, .15, .35))(c), lambda c: c["C"].slab_([.35, .02, .02], (2.0, .10, .78))],
        drapes=[dict(at=("upperleg01.L", (.08, .26, .06)), size=(1.20, 1.0), tight=.75, slope=-18)], pose=dict(RECLINE, arm_r=((.45, -.85, .05), (.10, -.20, 1)), arm_l=((.45, -.75, .45), (.75, -.30, .45)), grip_r=.4, grip_l=.5)),
    # Balzac by Rodin: a great cloak without hands, and the head thrown back.
    "balzac": dict(body="man", hair="long moustache", cover=[("trunk", .05, .010), ("arms", .035, .010), ("fore", .035, .008)], skirts=[dict(top="spine01", length=1.36, full=1.75, hem=1.05, flare=8, folds=5)],
        cloaks=[dict(line=[("shoulder01.R", (-.13, .03, .06)), ("shoulder01.R", (-.05, .085, -.05)), ("neck01", (0, .05, -.11)), ("shoulder01.L", (.05, .085, -.05)), ("shoulder01.L", (.13, .03, .06))], long=1.50, full=1.35, hem=1.25, way=(0, -1, -.12), thick=.03)],
        things=[lapels, lambda c: c["C"].rod(c["H"]["neck01"] + np.array([0, -.03, .0]), c["H"]["neck02"] + np.array([0, .02, .0]), .105, .085, 14)], pose=dict(leg_r=((.10, -1, -.06), (.06, -1, -.10)), leg_l=((.12, -1, .12), (.08, -1, -.04)), hips=(-8, 0, 0), chest=(-4, 0, 0), head=(-16, 0, 16), arm_r=((.20, -1, .22), (-.65, .05, .75)), arm_l=((.20, -1, .22), (-.65, .10, .75)), grip_r=.7, grip_l=.7)),
})


# For the cemeteries: those who mourn, and those who lie on their tombs (their heads towards -x, on their backs).
WEEP = dict(arm_r=((.20, -.70, .62), (-.30, .88, .20)), arm_l=((.20, -.70, .62), (-.30, .88, .20)), hand_r=(-.15, 1, -.1), hand_l=(-.15, 1, -.1), grip_r=.15, grip_l=.15)
KNEEL = dict(leg_r=((.10, -1, .16), (.04, -.10, -1)), leg_l=((.12, -1, .10), (.05, -.10, -1)))
LONG = dict(top="spine05", up=.02, length=.80, full=2.2, hem=1.3, flare=35, folds=11)
LIE = dict(leg_r=((-1, .02, .05), (-1, -.03, -.03)), leg_l=((1, .02, -.05), (1, -.03, .03)), foot_r=(-.45, 1, .05), foot_l=(.45, 1, -.05), hips=(-90, 0, 90), chest=(0, 0, 0), head=(0, 10, 0))
FOLDED = dict(arm_r=((-.80, .02, .42), (-.35, .30, -.75)), arm_l=((.80, .02, -.42), (.35, .30, .75)), grip_r=.2, grip_l=.2)
FIGURES.update({
    "mourn_stand": dict(body="woman", hair="bun", **GOWN, cloaks=[MANTLE], things=[hat("veil")], pose=dict(STAND_F, hips=(2, 0, 4), chest=(14, 0, 0), head=(34, 0, 0), **WEEP)),
    "mourn_bend": dict(body="hero", hair="curls", skirts=[dict(LONG, length=.95, full=1.8, flare=15)], pose=dict(leg_r=((.06, -1, .30), (.04, -1, -.10)), leg_l=((.12, -1, -.10), (.08, -1, -.35)), hips=(26, 0, 0), chest=(26, 0, 0), head=(20, 0, 0), arm_r=((.20, -1, .30), (-.15, -.35, 1)), arm_l=((.20, -1, .25), (-.20, .45, .9)), grip_r=.4, grip_l=.5)),
    "mourn_kneel": dict(body="woman", hair="long", base=False, cover=[("trunk", .016, .012), ("arms", .012, .006)], skirts=[LONG], pose=dict(KNEEL, hips=(12, 0, 0), chest=(20, 0, 0), head=(30, 0, 0), **WEEP)),
    "mourn_crouch": dict(body="hero", hair="short beard", base=False, skirts=[dict(LONG, length=.62, flare=60)], pose=dict(leg_r=((.16, .10, 1), (.04, -1, -.12)), leg_l=((.22, -.88, .55), (.06, -.18, -1)), hips=(22, 0, 0), chest=(34, 0, 0), head=(24, 0, 0),
        arm_r=((-.02, -.48, .88), (-.42, .88, -.02)), arm_l=((.25, -1, .35), (-.45, -.10, .9)), hand_r=(-.2, 1, -.2), grip_r=.3, grip_l=.5)),
    "mourn_sit": dict(body="woman", hair="bun", cover=GOWN["cover"], blouse=[dict(low=.76, high=.96)], base=False, skirts=[dict(top=.77, length=.98, full=2.7, hem=1.15, flare=80)], things=[seat()],
        pose=dict(SIT, chest=(24, 0, 4), head=(26, 0, 8), arm_r=((.12, -.72, .72), (-.18, .95, .10)), arm_l=((.45, -1, .15), (-.10, -.55, .85)), hand_r=(-.1, 1, -.2), grip_r=.3, grip_l=.4)),
    "kneel_spread": dict(body="woman", hair="long", base=False, cover=[("trunk", .016, .012)], skirts=[LONG], pose=dict(KNEEL, hips=(-4, 0, 0), chest=(6, 0, 0), head=(22, 6, 14), arm_r=((1, .16, .10), (1, .06, .08)), arm_l=((1, .16, .10), (1, .06, .08)), grip_r=.1, grip_l=.1)),
    "lie_robe": dict(body="man", hair="short beard", base=False, cover=[("trunk", .016, .006), ("arms", .024, .010), ("fore", .020, .008), ("legs", .012, .004)], drapes=[dict(at=("upperleg01.L", (.38, .34, .0)), size=(1.35, 1.05), tight=.92)],
        pose=dict(LIE, arm_r=((-.75, .06, .26), (.05, .62, -1.05)), arm_l=((.75, .06, -.26), (-.05, .62, 1.05)), hand_r=(.15, 1, -.05), hand_l=(-.15, 1, .05), grip_r=.05, grip_l=.05)),
    "lie_gown": dict(body="woman", hair="long", base=False, cover=[("trunk", .016, .012), ("arms", .018, .010), ("legs", .012, .004)], drapes=[dict(at=("upperleg01.L", (.38, .34, .0)), size=(1.35, 1.05), tight=.92)], pose=dict(LIE, **FOLDED)),
    "lie_shroud": dict(body="hero", hair="short beard moustache", base=False, drapes=[dict(at=("upperleg01.L", (.20, .36, .0)), size=(1.95, 1.35), tight=.86)], pose=dict(LIE, head=(0, 6, 14), arm_r=((-.95, -.05, .45), (-.90, .05, .10)), arm_l=((.95, -.05, -.45), (.40, .20, .60)), grip_r=.4, grip_l=.4)),
    "lie_coat": dict(body="man", hair="short moustache", base=False, **COAT, things=[lapels], drapes=[dict(at=("upperleg01.L", (-.02, .22, .0)), size=(.55, .95), tight=.95)], pose=dict(LIE, head=(0, 4, 16), leg_r=((-1, .02, .14), (-1, -.03, -.10)), leg_l=((1, .02, -.14), (1, -.03, .12)),
        arm_r=((-.80, -.05, .55), (-.85, .0, .35)), arm_l=((.80, -.05, -.55), (.85, .0, -.35)), grip_r=.4, grip_l=.4)),
})


def infant(c):
    """A child on the left arm: a small body from round shapes."""
    C = c["C"]
    p = c["H"]["wrist.L"] + np.array([-.01, .08, -.09])
    return C.joined([C.blob(p + [0, .08, 0], (.065, .10, .06)), C.blob(p + [-.01, .235, .01], (.05, .058, .055)), C.path_rod([p, p + [-.06, -.01, .10], p + [-.05, -.12, .13]], [.045, .036, .02]), C.path_rod([p, p + [.05, -.01, .10], p + [.05, -.12, .13]], [.045, .036, .02]),
        C.path_rod([p + [-.05, .14, 0], p + [-.12, .10, .07], p + [-.14, .16, .12]], [.026, .02, .016]), C.path_rod([p + [.05, .14, 0], p + [.10, .07, .05], p + [.06, .06, .10]], [.026, .02, .016])])


def wreath_at(c, s):
    C = c["C"]
    p, _ = fist(c, s)
    c0 = p + np.array([0, .13, 0])
    out = []
    for i in range(24):
        t = i * math.pi / 12
        q = c0 + np.array([math.cos(t) * .125, math.sin(t) * .13, 0])
        d = np.array([-math.sin(t), math.cos(t), .35 * (-1) ** i])
        out.append(C.rod(q - d * .03, q + d * .05, .022, .006, 5))
    return C.joined(out)
