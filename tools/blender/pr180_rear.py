"""The part of the Renault PR 180 behind the joint: see pr180.py, with which it shares section, windows and doors. Its middle lies under its axle, with the joint towards +y.
Two more objects belong to it: `bellows` lies around its own middle, the joint, and is bent by a shader; `joint` is a stiff, simpler one in its place, for the distance.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pr180 import *

REACH = 4.380               # from the axle to the joint
START = REACH - GAP
STERN_Y = -3.085
CORNER_Y = -3.020
FLAT = Curve((.300, 1.146), (1.700, 1.140), (2.300, 1.128), (2.830, 1.108))      # half the width of the flat tail
ASTERN = Frame((0, -4, 0), (1, 0, 0), (0, 1, 0))
DOOR = Door(1.335)
ARCH = Arch(0)
RIGHT_R = (Glazing(1, (-2.240, -.805, True), (-.790, .540, True)), Glazing(1, (2.140, 3.465, True)))
LEFT_R = (Glazing(-1, (-2.200, -.780, True), (-.765, .650, False), (.665, 2.070, True), (2.085, 3.465, True)),)
GLASS_B = [(1.107, 1.696, .130), (1.021, 2.748, .120), (.700, 2.796), (.350, 2.828), (0, 2.838)]


def tail_paint(zone, z):
    if zone == "side":
        return side_paint(z)
    return PAINT if zone != "tail" else LIME if .848 < z < .928 else SKIRT if .728 < z < .802 else PAINT


def body_rear(level=None):
    ys = [START - .035, 2.80, 2.00, 1.20, .40, -.40, -1.20, -2.00, -2.60] if not level else [0]
    rows = ROWS if not level else [r for r in ROWS if r[0] in ((.302, .585, .728, .802, .848, .928, 1.300, 1.840, SOFFIT, 2.692, 2.720, 2.751, 2.772) if level == "far" else (.302, .585, .728, .802, .848, .928, 1.420, SOFFIT, 2.720, 2.751))]
    end = Column(lambda z, up: (half(z), CORNER_Y), (1, 0), "end", .350)
    crease = Column(lambda z, up: (FLAT(z), STERN_Y + .012), (.6, -1), "corner", .350)
    across = (1.030, .700, .350, 0) if not level else (1.030, 0)
    flat = [Column(lambda z, up, x=x: (x, STERN_Y + .012 * (x / 1.13) ** 2), (0, -1), "tail", .350) for x in across]
    paint = tail_paint if level != "tiny" else lambda zone, z: SKIRT if zone == "side" and 2.720 < z < 2.76 else tail_paint(zone, z)
    return grid("shell", [side_column(START, .016)] + [side_column(y) for y in ys] + [end, crease] + flat, 5 if not level else 3, (False, True), paint, rows)


def back_glass():
    right = [p for p in rounded([(0, 1.696, 0)] + [(p[0], p[1], p[2] if len(p) > 2 else 0) for p in GLASS_B], 0, 6) if p.x > 1e-6]
    return tidy([Vector((0, 1.696))] + right + [Vector((0, 2.838))] + [Vector((-p.x, p.y)) for p in right[::-1]])


def shell_rear(parts, panes):
    hull = body_rear()
    skin = Skin(hull)
    glass = back_glass()
    cuts = [pocket(skin, ASTERN, inner_line(glass, .020), .120, TRIM, .12), hollow([(1.190, START + .10), (1.190, -2.950), (1.090, -3.022), (0, -3.026)])]
    for q in (ARCH, DOOR) + RIGHT_R + LEFT_R:
        cuts += q.cuts()
    parts.append(kept(carved(hull, cuts), lambda p: p.y < -2.90))
    for q in RIGHT_R + LEFT_R + (DOOR,):
        q.fit(skin, parts, panes)
    pane(skin, ASTERN, glass, parts, panes, .010, .20, .046, .012)
    parts += ARCH.fit(skin)
    return skin


def bumper_rear(level=None):
    path = mirrored_path([(1.253, -2.996), (1.252, -3.022), (1.118, -3.099), (1.080, -3.102), (.60, -3.103), (0, -3.103)] if not level else [(1.252, -2.985), (1.240, -3.090), (0, -3.102)])

    def profile(p, i, n):
        return [(.668, .060), (.669, .010), (.660, .001), (.650, 0), (.374, 0), (.362, .003), (.356, .014), (.358, .060)] if not level else [(.668, .05), (.660, 0), (.360, 0), (.360, .05)]
    return wrap(path, profile, PAINT)


def mirrored_path(half_):
    path = [Vector(p) for p in half_]
    return path + [Vector((-p.x, p.y)) for p in path[-2::-1]]


def tail(parts, skin):
    behind = on(skin, ASTERN)
    # The flap over the engine between two dark joints, with the frame for posters: nothing hangs in it.
    for s in SIDES:
        parts.append(groove(skin, ASTERN, (s * 1.032, .676), (s * 1.032, 1.566), .009))
    parts += [strip(skin, ASTERN, [(-1.040, 1.590), (1.030, 1.590)], .030, .012, TRIM, .3), groove(skin, ASTERN, (-1.032, .682), (1.032, .682), .009)]
    frame_ = slot(-.350, .730, .690, 1.545, .020, 2)
    parts += [ribbon(skin, ASTERN, frame_, .018, ENAMEL, .003, True, .3, .006, 9), groove(skin, ASTERN, (-.330, .700), (.712, .700), .004)]
    for x, z in ((-.68, 1.116),):
        parts += [box(Vector(behind(x, z, .004)), (.150, .012, .040), TRIM, .006, 1), box(Vector(behind(x, z, .016)), (.110, .020, .018), TRIM, .006, 1)]
    for x in (-.90, .90):
        parts.append(box(Vector(behind(x, 1.576, .012)), (.090, .034, .060), PAINT, .010, 1))
    parts.append(None)
    parts += line_plate(badges.spot(skin, ASTERN, (-.700, 1.337)), .338, .310) + [box(Vector(behind(-.700, 1.172, .010)), (.400, .030, .024), TRIM, .006, 1)]
    parts += fleet_number(badges.spot(skin, ASTERN, (-.658, 1.032)), .432, .088, .074, .214)
    # On the glass, seen from behind: the maker's name on the left; on the right the board's letters and the hand.
    parts += badges.renault_word(badges.spot(skin, ASTERN, (-.704, 1.805), lift=-.010), .547, .090, RIM)
    parts += big_ratp(badges.spot(skin, ASTERN, (.700, 1.872), lift=-.010), .560, .145, PLATE) + badges.ratp_hand(badges.spot(skin, ASTERN, (.825, 2.148), lift=-.010), .330)
    parts.append(bumper_rear())
    right = [box((.692, -3.108, .514), (.145, .050, .312), TRIM, .012, 2), box((.692, -3.075, .670), (.145, .090, .012), TIRE, .003, 1)]
    out = lambda u, v, d: Vector((u, -3.102 - d, v))
    for a, b, m in ((.812, .994, TAIL), (.998, 1.096, AMBER)):
        right.append(quad_lens(lambda u, v, d: out(u, v, d + .008), [(b, .418), (a, .418), (a, .556), (b, .556)], m, .010, 0, 4, 5))
    right += [tube([out(p.x, p.y, .004) for p in slot(.808, 1.100, .413, .561, .012, 3)], .007, TRIM, 5, True), box((.905, -3.114, .418 + .022), (.170, .010, .040), REFLECTOR, .002, 1)]
    parts += both(right) + [turned([(0, r), (.006, r * .94), (.008, r * .6), (.006, 0)], 14, TRIM, out(.460, z, 0), (0, -1, 0)) for z, r in ((.580, .036), (.415, .020))]
    parts += [box((0, -2.960, .390), (2.10, .10, .11), TRIM), tube([(-.860, -2.900, .330), (-.860, -3.060, .300)], .055, TIRE, 10)]


def louvres(parts, skin):
    """The grille of the engine room in the right flank, five fields of slats."""
    a, b = -2.430, -1.700
    for low, high in ((1.010, 1.120), (.873, .956), (.730, .836), (.603, .700), (.380, .565)):
        parts.append(patch("louvre", skin, SIDE_R, box_of(a, b, low, high), TIRE, .003, .4))
        n = max(2, round((high - low) / .029))
        for k in range(n):
            z = low + (k + .5) * (high - low) / n
            parts.append(box((half(z) + .005, (a + b) / 2, z), (.007, b - a, .021), PAINT, 0, rot=(0, .5, 0)))
    parts.append(ribbon(skin, SIDE_R, box_of(a - .016, b + .016, .362, 1.140), .040, PAINT, .004, True, .4, .004, 9))
    parts += [box((half(z) + .004, (a + b) / 2, z), (.010, b - a, h), PAINT) for z, h in ((.982, .054), (.855, .037), (.715, .031), (.584, .038))] + [box((half(z) + .009, a + k * (b - a) / 3, .752), (.006, .014, .76), PAINT) for k in (1, 2)]


@near
def turntable():
    """The round floor over the joint, with its posts, and the frame of the bellows seen from inside."""
    out = [turned([(-.075, PLATE_R - .01), (0, PLATE_R), (.004, PLATE_R - .012), (.004, 0)], 40, TIRE, (0, REACH, FLOOR), (0, 0, 1)),
              turned([(.0045, PLATE_R - .002), (.0060, PLATE_R - .012), (.0045, PLATE_R - .024)], 40, RIM, (0, REACH, FLOOR), (0, 0, 1)), box((0, REACH, FLOOR + .006), (2 * PLATE_R - .06, .060, .008), RIM, .002, 1)]
    out += tongue(START, 1) + curtain(REACH, -1, .905)
    return out + [tube([(s * .620, REACH, FLOOR), (s * .620, REACH, 2.560)], .018, RIM, 6) for s in SIDES] + [tube([(-1.10, REACH, 2.560), (1.10, REACH, 2.560)], .018, RIM, 6)]


def interior_rear(parts):
    # The engine lies at the tail: a raised step, and over it five seats with their backs to the rear window.
    parts += [box((0, -2.660, 1.110), (2.300, .720, .980), CABIN, .020, 1), box((0, -1.720, .790), (2.300, 1.700, .290), CABIN), box((.800, 2.830, .790), (.760, 1.400, .290), CABIN, .010, 1)]
    parts += ARCH.clear([box((-.800, 1.330, .790), (.760, 4.400, .290), CABIN, .010, 1), box((.800, -.180, .790), (.760, 1.380, .290), CABIN, .010, 1)])
    parts += bench(0, -2.590, 2.260, 1.225, count_=5, floor=1.500)
    for s in SIDES:
        parts += bench(s * .770, -1.500, .860, 1.070, floor=.930) + bench(s * .800, -.780, .800, 1.040, floor=.930) + bench(s * .800, 0, .800, 1.010, floor=1.100)
    for v in (2.62, 1.76, 1.02):
        parts += bench(-.770, v, .860, 1.010 - .036 * v, floor=.930)
    parts += bench(.770, 2.62, .860, .915, floor=.930)
    parts += DOOR.inside() + ARCH.housing()
    parts += poles([(-.42, 3.05), (.42, 3.05), (-.42, 1.45), (.42, .62), (-.42, -.42), (.42, -.42), (-.42, -1.16), (.42, -1.16)], (START - .05, -2.90))
    parts += [box((s * .62, v, 2.560), (.12, 1.10, .020), PLATE) for s in SIDES for v in (2.6, 1.0, -.6, -2.1)]
    parts += turntable() + [turned([(0, 1.110), (.02, 1.110), (.02, 0)], 32, TRIM, (0, REACH, FLOOR - .100), (0, 0, 1))]


def flanks_rear(parts, skin):
    seams_l = [(y, .310, 1.596) for y in (2.078, .657, -.772, -2.222)] + [(-2.985, .690, 2.600)]
    seams_r = [(y, .310, 1.596) for y in (2.120, -.798, -2.460)] + [(-2.985, .690, 2.600)]
    side_things(skin, parts, START - .01, -2.980, (((-3.00, -2.45), (-.83, -.60), (2.13, 3.16)), ((-2.98, -2.25), (-.83, -.60), (.60, 2.05))),
                (((-2.740, .530, .130, .080), (-.670, .530, .100, .060), (2.180, .530, .100, .060), (3.480, .530, .100, .060)), ((-2.770, .531, .130, .080), (-.670, .531, .100, .060), (2.230, .531, .100, .060), (3.480, .531, .100, .060))), (seams_r, seams_l))
    louvres(parts, skin)
    for s in SIDES:
        parts += lamp(s, -2.955, 1.362, .085, .048, RED, .020)
    parts.append(patch("vent", skin, SIDE_R, slot(-2.625, -2.495, 1.178, 1.274, .008, 2), TRIM, .002, .4))
    parts += [box((1.252, -2.560, 1.190 + .018 * k), (.006, .120, .010), PAINT) for k in range(5)]
    parts += [groove(skin, SIDE_R, a, b) for a, b in (((-1.620, .705), (-1.620, .918)), ((-.805, .705), (-.805, .918)), ((-1.620, .918), (-.805, .918)), ((-2.985, 1.600), (-2.300, 1.600)))]
    parts += notice(skin, 1, .505) + notice(skin, 1, 2.200) + lamp(1, 3.340, 1.340, .070, .070, RED, .014)
    parts += line_plate(badges.spot(skin, SIDE_R, (2.600, 1.350)), .345, .320) + [box((1.262, 2.600, 1.184), (.030, .400, .024), TRIM, .006, 1)]
    parts += [patch("flap", skin, SIDE_R, slot(3.095, 3.415, .310, .885, .012, 2), TRIM, .004, .4), box((1.262, 3.255, .60), (.012, .10, .10), TIRE, .004, 1)]
    parts += [hoop(START, 1)] + hatch(.830) + hatch(-2.300)
    parts += [box((s * .92, -.660, .250), (.30, .020, .26), TIRE, .004, 1) for s in SIDES]


# --- The bellows -----------------------------------------------------------------------------

def fold_ring(d, n):
    """The section of the bellows, d inside that of the bodies, from the middle of the bottom around and back to it. n: 2 near, 1 in the distance, 0 far away."""
    if n == 2:
        side = [(half(z) - .014 - d, z) for z in (.52, 1.20, 1.90, 2.62)]
        half_ = [(0, .345 + d), (1.02, .345 + d), (1.17 - d, .390 + d)] + side + [(1.180 - d, 2.752 - d * .4), (1.090 - d * .7, top(1.09) - .016 - d), (.800, top(.8) - .014 - d), (.400, top(.4) - .014 - d), (0, top(0) - .014 - d)]
    elif n == 1:
        half_ = [(1.12 - d, .345 + d), (half(.6) - .014 - d, .52), (half(2.62) - .014 - d, 2.62), (1.150 - d, top(1.15) - .016 - d), (.55, top(.55) - .014 - d)]
    else:
        half_ = [(1.18 - d, .345 + d), (1.200 - d, 2.70), (1.00 - d, top(1.0) - .016 - d)]
    return [(x, z) for x, z in half_] + [(-x, z) for x, z in half_[::-1] if x > 1e-6]


def cloth(name, y, folds, detail, deep=.055):
    """Folds between the two frames, from GAP before y to GAP behind it: high ones, valleys between them and a stiff hoop in the middle."""
    rings = []
    for k in range(2 * folds + 1):
        rings.append((GAP - 2 * GAP * k / (2 * folds), deep if k % 2 else 0))
    ys, vs, fs = rings, [], []
    m = len(fold_ring(0, detail))
    for at, d in ys:
        if detail == 2 and abs(at) < 1e-6:
            d = -.012
        vs += [(x, y + at, z) for x, z in fold_ring(d, detail)]
    for i in range(len(ys) - 1):
        fs += [(i * m + k, (i + 1) * m + k, (i + 1) * m + (k + 1) % m, i * m + (k + 1) % m) for k in range(m)]
    o = make(name, vs, fs, CLOTH)
    middle = Vector((0, y, 1.6))
    if sum((p.center - middle).dot(Vector((p.normal.x, 0, p.normal.z))) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    finish(o, 20)
    return o


def bellows():
    soft, stiff = cloth("bellows", 0, 27, 2), cloth("joint", REACH, 14, 2)
    print("BELLOWS", count(soft), "JOINT", count(stiff))
    return [soft, stiff]


# --- For traffic in the distance -------------------------------------------------------------

def traffic_rear(level):
    far = level == "far"
    hull = body_rear(level)
    coarse_cuts(hull, level, (ARCH,))
    parts = [hull] + light_sides(hull, level, RIGHT_R + LEFT_R, (DOOR,), (ARCH,))
    back = [(-1.06, 1.74), (1.06, 1.74), (.98, 2.70), (.45, 2.78), (-.45, 2.78), (-.98, 2.70)]
    parts += [decal(hull, ASTERN, back, GLASS, .008), decal(hull, SIDE_R, box_of(-2.43, -1.70, .38, 1.12), ENAMEL, .006), decal(hull, SIDE_R, box_of(3.095, 3.415, .310, .885), TRIM, .006)]
    parts += [box((1.252, 2.626, 1.358), (.010, .356, .315), YELLOW), box((-.688, -3.088, 1.334), (.335, .010, .302), YELLOW), box((-.643, -3.084, 1.032), (.427, .010, .093), TRIM), bumper_rear(level)]
    right = [box((.692, -3.108, .514), (.145, .050, .312), TRIM), box((.903, -3.104, .487), (.182, .024, .138), TAIL), box((1.047, -3.104, .487), (.098, .024, .138), AMBER)]
    parts += both(right) + [box((0, -2.960, .390), (2.10, .10, .11), TRIM)]
    if far:
        parts += [decal(hull, ASTERN, box_of(-1.04, 1.04, 1.558, 1.594), TRIM, .008), box((.825, -3.090, 2.148), (.330, .012, .330), PLATE), box((.755, -3.094, 2.208), (.120, .012, .120), GREEN), box((.880, -3.094, 2.098), (.130, .012, .140), TRIM), box((.70, -3.090, 1.872), (.50, .010, .110), PLATE)]
        parts += [box((1.252, 2.626, 1.352), (.016, .165, .140), TRIM), box((-.688, -3.092, 1.328), (.160, .014, .140), TRIM)] + [box((0, y, 2.940), (.66, .72, .050), PAINT) for y in (.830, -2.300)]
    parts.append(cloth("joint", REACH, 9 if far else 4, 1 if far else 0, .075))
    return [p for p in parts if p]


def build_rear():
    parts, panes = [], []
    skin = shell_rear(parts, panes)
    tail(parts, skin)
    flanks_rear(parts, skin)
    interior_rear(parts)
    return done([p for p in parts if p], panes, wheel(True))


def bright_rear(p):
    """As in front; the cloth stays dark in its valleys."""
    if abs(p.y - REACH) < GAP:
        return 0
    if min(abs(p.z - FLOOR), abs(p.z - .935)) < .012 or abs(p.y + 2.300) < .012 and p.z < 1.62:      # the floor, its step, and the wall of the engine at the end of the gangway
        return .45
    if p.y < -3.0 and .37 < p.z < 1.62 and abs(p.x) < 1.26:
        return .82
    return .82 if p.z > 2.60 or .60 < p.z and abs(p.x) > 1.205 else 0


if __name__ == "__main__":
    run(Spec("pr180_rear", 0, RADIUS, .276, 1.080, .304, lambda p: True, lift=.016, far_only=traffic_rear, disc=RIM, far_glass=False, bright=bright_rear, extra=bellows), build_rear)
