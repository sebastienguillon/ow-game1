"""French front-wheel-drive panel van of 1965 to 1980, with sliding cab doors. Run as in carkit.py.

Traced from six photos (three front quarters, one from ahead, the side and the back). What makes the shape: a bowed, raked face in one
sweep from the grille to the roof, small round lamps in pods that grow out of the bowed corners, a hatch around the painted grille,
a wide band of pressed ribs below the belt, sides that lean in above it, and a roof with a peak over the screen.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, TRACK, RADIUS = 1.250, .800, .320
SEAT_AT = (.470, 1.250, .965)
FRONT, REAR = 2.325, -2.175
PLATE_TEXT = "1639 FG 93"
FLOOR, EAVE = .80, 2.050
WIDTH = Curve((REAR, .940), (-1.90, .954), (-1.0, .983), (0, .994), (1.0, .991), (1.60, .977), (2.05, .958), (FRONT, .946))
# How far the face leans back over the height, and the tail.
RAKE = Curve((.32, .030), (.45, .012), (.62, .003), (.80, 0), (.93, .003), (1.005, .009), (1.105, .026), (1.20, .053), (1.32, .093), (1.377, .117), (1.55, .190), (1.75, .275), (1.982, .374), (2.06, .406))
LEAN = Curve((.32, .008), (.45, 0), (1.10, .042), (1.345, .078), (1.65, .108), (2.06, .152))


def w(inward, ends=0.0):
    """ends: how much less the side leans in at the face, where the screen is almost as wide as the van."""
    return lambda y: WIDTH(y) - inward + ends * smooth(.9, 2.2, y) + ends * .4 * smooth(-1.4, REAR, y)


LINES = [Line(.330, w(.034), 1), Line(.345, w(.020), 1, fine=True), Line(.44, w(.008), 2), Line(.62, w(.002), 3), Line(.95, w(0), 2), Line(1.095, w(.006), 1, True),
         Line(1.20, w(.026, .010), 2), Line(1.345, w(.056, .040), 3), Line(1.65, w(.099, .046), 4), Line(1.97, w(.142, .046), 1), Line(2.10, w(.160, .046), 1)]


def bow(x):
    """The face seen from above."""
    a = abs(x)
    return .200 * a * a + .080 * (a / .93) ** 10


def warp(x, y, z):
    a = abs(x)
    y -= smooth(.50, FRONT, y) * (bow(x) + RAKE(z))
    y += smooth(-1.25, REAR, y) * (.015 * a * a + .110 * (min(a, .95) / .93) ** 12 + LEAN(z))
    return x, y, z


STATIONS = [*np.linspace(REAR, -1.95, 7), *np.linspace(-1.85, .50, 20), *np.linspace(.58, 2.10, 20), *np.linspace(2.15, FRONT, 7)]
COACH = Coach(STATIONS, LINES, lambda x, y: EAVE - .004 * x * x, lambda y: .012, [0, .2, .4, .6, .8, 1], warp, .034, .030)
COACH.cols = {None: 14, "far": 4, "tiny": 3}

ARCH_F = smooth_line([(1.632, .305), (1.612, .395), (1.572, .478), (1.500, .545), (1.400, .584), (1.250, .600), (1.060, .597), (.930, .577), (.838, .520), (.776, .420), (.746, .305)], 3)
ARCH_B = smooth_line([(-.800, .310), (-.826, .420), (-.885, .508), (-.975, .574), (-1.100, .600), (-1.250, .602), (-1.385, .578), (-1.475, .522), (-1.530, .435), (-1.556, .310)], 3)
DOOR_GLASS = rounded([(1.834, 1.366), (1.640, 1.955), (1.066, 1.957), (1.069, 1.358)], .062, 7)
SCREEN = rounded([(-.872, 1.394), (.872, 1.394), (.803, 1.966), (-.803, 1.966)], .080, 8)
BACK_GLASS = rounded([(.090, 1.356), (.592, 1.356), (.580, 1.928), (.086, 1.928)], .085, 7)
CORNER_F = Frame((.870, 2.12, 0), (-1, .50, 0), (-.50, -1, 0))
CORNER_B = Frame((.780, -2.10, 0), (-1, -.55, 0), (-.55, 1, 0))
LAMP_AT = (.748, .772)
HATCH = rounded([(-.520, .505), (.520, .505), (.546, .800), (.546, .935), (.505, 1.100), (-.505, 1.100), (-.546, .935), (-.546, .800)], .030, 4)
GRILLE = rounded(box_of(-.466, .466, .664, .888), .046)
SLOT = rounded(box_of(-.250, .250, .532, .594), .026)
CORNER = [(1.996, .335), (2.016, .585), (2.028, .779), (2.032, .911), (2.027, .985), (1.979, 1.209), (1.918, 1.371), (1.797, 1.688), (1.721, 1.898), (1.678, 2.030)]
RIBS = np.linspace(.640, .926, 9)
RIB = [(-.0130, -.006), (-.0070, .0105), (.0070, .0105), (.0130, -.006)]


def dish(r0, r1, y0, y1, material=PAINT):
    """Cuts the hollow around a lamp."""
    ring = [(math.cos(a), math.sin(a)) for a in np.linspace(0, math.tau, 40, False)]
    vs = [(LAMP_AT[0] + c * r, y, LAMP_AT[1] + s * r) for r, y in ((r0, y0), (r1, y1)) for c, s in ring]
    n = len(ring)
    o = solid(make("cut", vs, [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], material))
    return [o] + mirrored([o])


def shell(parts, panes):
    hull = COACH.hull()
    skin = Skin(hull)
    cuts = [COACH.room(-2.06, 2.18, FLOOR, close=True, bowed=True)] + tub(ARCH_F, .60) + tub(ARCH_B, .60) + hole(DOOR_GLASS)
    screens = [(FROM_FRONT, SCREEN), (FROM_BACK, BACK_GLASS), (FROM_BACK, [(-p[0], p[1]) for p in BACK_GLASS])]
    cuts += [pocket(skin, f, line, .24, TRIM, .09) for f, line in screens]
    cuts += [pocket(skin, FROM_FRONT, line, .060, TRIM, .09) for line in (GRILLE, SLOT)] + dish(.120, .172, 2.150, 2.262)
    carve(hull, cuts)
    parts.append(hull)
    for f, line in screens:
        g, seal = glaze(skin, f, line, .036 if f is FROM_FRONT else .030, None, .12, crown=.006)
        panes.append(g)
        parts += seal
    g, seal = glaze(skin, SIDE_R, DOOR_GLASS, .034, .008, crown=.005)
    panes += both([g])
    parts += both(seal + [lip(skin, a, rise=.007, width=.034) for a in (ARCH_F, ARCH_B)])
    return skin


def ribs(skin, frame, a, b, step=.08):
    """The pressed band: raised ribs with soft edges."""
    return [sweep(skin, frame, [(a, z), (b, z)], RIB, PAINT, False, step) for z in RIBS]


def crease(skin, frame, line, closed=True, step=.10):
    """The pressed outline of a blank window or a panel."""
    return sweep(skin, frame, line, [(-.020, -.003), (-.011, .0065), (.011, .0065), (.020, -.003)], PAINT, closed, step)


def flanks(parts, skin):
    right = ribs(skin, SIDE_R, 1.980, 1.045) + ribs(skin, SIDE_R, .985, -.400) + ribs(skin, SIDE_R, -.440, -1.800) + ribs(skin, SIDE_R, -1.835, -2.010, .05)
    # Blank panels where other versions have windows. The seam of the pressings between them.
    for y0, y1, low in ((-.330, .940, .038), (-1.760, -.470, .040)):
        right.append(crease(skin, SIDE_R, rounded([(y0 - .115, 1.345), (y1 + .02, 1.345), (y1, 1.960), (y0, 1.960)], .075)))
    right += lines(skin, SIDE_R, [(-.425, .345), (-.420, 1.10), (-.402, 1.50), (-.385, 2.03)], n=0)
    # Sliding cab door: gaps, rail under the gutter, handle in its recess, vertical bar of the window.
    right += lines(skin, SIDE_R, CORNER, width=.012) + lines(skin, SIDE_R, [(1.012, .602), (1.015, 1.10), (1.010, 1.60), (1.006, 2.030)], width=.009, n=0)
    right += [box((.872, .665, 2.008), (.030, .690, .046), TRIM, .006), box((.880, .665, 2.034), (.034, .700, .014), PAINT, .004, 1)]
    right.append(ribbon(skin, SIDE_R, [(1.470, 1.352), (1.330, 1.962)], .020, TRIM, .002, step=.1))
    right.append(ribbon(skin, SIDE_R, [(1.470, 1.352), (1.330, 1.962)], .009, RIM, .005, step=.1, crown=.002))
    recess = rounded([(1.812, 1.100), (1.956, 1.104), (1.940, 1.290), (1.808, 1.290)], .036)
    right += [patch("recess", skin, SIDE_R, rounded([(1.824, 1.112), (1.944, 1.116), (1.930, 1.278), (1.820, 1.278)], .028), PAINT, .0010, .04),
              sweep(skin, SIDE_R, recess, [(-.010, -.002), (-.002, .0065), (.004, .0065), (.012, -.002)], PAINT)]
    foot, nor = SIDE_R.shoot(skin, (1.918, 1.165))[:2]
    head = SIDE_R.shoot(skin, (1.872, 1.262))[0]
    right += [turned([(0, .024), (.014, .022), (.020, .012), (.020, 0)], 14, TRIM, foot, nor),
              tube(smooth_line([foot + nor * .016, foot + nor * .034 + Vector((0, -.030, .008)), SIDE_R.shoot(skin, (1.876, 1.205))[0] + nor * .036, head + nor * .024], 4), .0085, CHROME)]
    right.append(box((.800, -1.700, .275), (.200, .022, .200), TRIM, .008, 1))
    parts += both(right)
    # The filler is on the right only.
    at, out = SIDE_R.shoot(skin, (-1.715, .700))[:2]
    parts += [turned([(-.004, .058), (.006, .056), (.009, .048), (.004, .044)], 28, PAINT, at, out), turned([(.004, .044), (.016, .036), (.020, 0)], 28, TRIM, at, out)]


def roof(parts):
    """A pressed roof: a smooth peak over the screen, then ribs from side to side, in three lengths with a step at each joint."""
    def edge(u):
        a = abs(u)
        return -2.085 + .010 * a * a + .060 * a ** 14, 2.080 - .160 * a * a - .115 * a ** 9

    def point(u, y, lift=0.0):
        a = abs(u)
        lo, hi = edge(u)
        x = u * .893 * (1 - .030 * smooth(1.0, 2.0, y) - .012 * smooth(-1.4, -2.05, y))
        crown = .186 - .044 * smooth(-.2, 1.7, y) - .030 * smooth(-.8, -2.0, y)
        ends = (1 - (1 - min(max((hi - y) / .46, 0), 1)) ** 2.6) * (1 - (1 - min(max((y - lo) / .30, 0), 1)) ** 2.6)
        across = .42 * (1 - a * a) + .58 * (1 - a ** 9)
        return Vector((x, y, EAVE + .010 + crown * across * ends + lift * (1 - a ** 10) * min(1, ends * 1.3)))

    us = np.sign(np.linspace(-1, 1, 25)) * np.abs(np.linspace(-1, 1, 25)) ** .82
    ys, lifts = [], []
    # (y, height of the rib). The peak has none.
    for y in np.arange(-1.775, 1.36, .1118):
        for d, h in ((-.026, 0), (-.012, .0085), (.012, .0085), (.026, 0)):
            ys.append(y + d)
            lifts.append(h)
    rows = []
    for t in (0, .012, .035, .075, .13, .19):
        rows.append([point(u, edge(u)[0] + t * (1 if t < .02 else 1 - .1 * abs(u))) for u in us])
    for y, h in zip(ys, lifts):
        step = .010 * (smooth(-.80, -.79, y) - smooth(.53, .54, y))
        rows.append([point(u, y, h + step) for u in us])
    for t in (.60, .48, .38, .29, .21, .14, .085, .045, .018, .004, 0):
        rows.append([point(u, edge(u)[1] - t * (1 - .35 * abs(u) ** 8 * smooth(.2, .6, t))) for u in us])
    parts.append(sheet(rows, ENAMEL, (0, 0, -1)))
    border = rows[0] + [r[-1] for r in rows[1:-1]] + rows[-1][::-1] + [r[0] for r in rows[-2:0:-1]]
    n = len(border)
    lower = [p + Vector((0, 0, -.016)) for p in border]
    inner = [Vector((p.x * .86, p.y * .86 if p.y > 0 else p.y * .95, p.z - .006)) for p in lower]
    fs = [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]
    parts.append(make("roof edge", border + lower, fs, ENAMEL))
    parts.append(make("under", lower + inner, fs, PAINT))
    # The two ribs on the peak.
    top = Skin(parts[-3])
    above = Frame((0, 0, 3), (1, 0, 0), (0, 0, -1), (0, 1, 0))
    for x in (-.300, .300):
        parts.append(sweep(top, above, [(x, 1.960), (x, 1.480)], [(-.018, -.002), (-.008, .008), (.008, .008), (.018, -.002)], ENAMEL, False, .05))


def face(parts, skin):
    ahead = on(skin, FROM_FRONT)
    parts.append(seam(skin, FROM_FRONT, HATCH + HATCH[:1], .007, n=0))
    for line, rise in ((GRILLE, .014), (SLOT, .006)):
        parts.append(sweep(skin, FROM_FRONT, line, [(-.030, -.002), (-.018, rise), (-.004, rise), (.003, rise * .4), (.004, -.030)], PAINT, True, .05))
    bar = [(-.0075, -.020), (-.0065, .001), (-.0030, .004), (.0030, .004), (.0065, .001), (.0075, -.020)]
    for z in np.linspace(.689, .863, 8):
        half = between(GRILLE, z)[1] + .002
        parts.append(sweep(skin, FROM_FRONT, [(-half, z), (half, z)], bar, PAINT, False, .08))
    for x in (-.212, .212):
        parts.append(sweep(skin, FROM_FRONT, [(x, .668), (x, .884)], [(p, d - .003) for p, d in bar], PAINT, False, .06))
    # The maker's name with a line under it, and the lion on the grille.
    name = badges.spot(skin, FROM_FRONT, (0, 1.006), True)
    parts += [badges.word(name, "PEUGEOT", .027, CHROME, .270, z1=.007, slant=.25, spacing=1.35), badges.plate(name.moved(-.006, -.0215), badges.slab_of(.262, .0045), CHROME, 0, .006)]
    parts += badges.lion(badges.Place(ahead(0, .776, .003), (0, 1, .08)), .150, TRIM, RIM, .007)
    parts += [turned([(0, .008), (.004, .006), (.005, 0)], 10, CHROME, FROM_FRONT.shoot(skin, (x, .975))[0], (0, 1, 0)) for x in (-.505, .505)]
    at = Vector((LAMP_AT[0], 2.206, LAMP_AT[1]))
    right = [turned([(-.130, .150), (-.085, .1385), (-.040, .1265), (-.006, .1175), (.006, .1130), (.010, .1070), (-.012, .1030)], 40, PAINT, at, (0, 1, 0))]
    right += round_lamp(at + Vector((0, .006, 0)), .090, bulge=.026, rim=.010)
    # The panel around the lamp ends in a seam above and in a small ledge below.
    right.append(seam(skin, FROM_FRONT, [(x, .936) for x in np.linspace(.552, .932, 14)], .006, n=0))
    right.append(sweep(skin, FROM_FRONT, [(x, .628) for x in np.linspace(.556, .800, 8)], [(-.014, -.002), (-.004, .007), (.004, .007), (.018, -.002)], PAINT, False))
    around = on(skin, CORNER_F)
    right.append(sweep(skin, CORNER_F, rounded(box_of(-.078, .074, .528, .608), .016), [(-.006, -.003), (-.004, .012), (.006, .012)], RIM, True, .04))
    right.append(quad_lens(lambda u, v, d: around(u, v, d + .006), box_of(-.072, .002, .533, .603), REFLECTOR, .010, 6, 5))
    right.append(quad_lens(lambda u, v, d: around(u, v, d + .006), box_of(.002, .068, .533, .603), AMBER, .010, 6, 5))
    parts += both(right)
    # Wipers pivot below the screen, to the left of the blades.
    for foot, a, b in (((.191, 1.322), (.640, 1.478), (.310, 1.418)), ((-.639, 1.316), (.000, 1.488), (-.450, 1.420))):
        hub, nor = FROM_FRONT.shoot(skin, foot)[:2]
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        parts += [turned([(-.004, .018), (.014, .016), (.022, .010), (.022, 0)], 14, TRIM, hub, nor), tube([ahead(*foot, .016), ahead(foot[0] * .5 + mid[0] * .5, foot[1] * .5 + mid[1] * .5, .024), ahead(*mid, .020)], .0060, TRIM, 6),
                  tube([ahead(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, .011) for t in np.linspace(0, 1, 7)], .0068, TRIM, 6)]
    hub = FROM_FRONT.shoot(skin, (-.190, 1.324))
    parts.append(turned([(-.002, .016), (.004, .014), (.008, .006), (.008, 0)], 14, TRIM, hub[0], hub[1]))


def tail(parts, skin):
    """Two full-height doors."""
    back = on(skin, FROM_BACK)
    parts += lines(skin, FROM_BACK, [(0, .352), (0, 2.012)], width=.010, n=0) + [seam(skin, FROM_BACK, [(x, 2.012) for x in np.linspace(-.678, .678, 9)], .008, n=0)]
    right = lines(skin, FROM_BACK, [(.688, .352), (.688, 1.10), (.678, 2.012)], width=.010, n=0)
    right += [sweep(skin, FROM_BACK, [(.045, z), (.645, z)], RIB, PAINT, False, .15) for z in RIBS]
    for z in (.612, 1.700):
        at = Vector(back(.700, z, .006))
        right += [box(at, (.140, .020, .030), RIM, .005), tube([at + Vector((-.012, -.012, d)) for d in (-.030, .030)], .010, RIM)]
    # The grips stand in rounded hollows on either side of the gap.
    cup = rounded([(.030, 1.165), (.100, 1.165), (.170, 1.262), (.150, 1.300), (.030, 1.300)], .040)
    right += [patch("cup", skin, FROM_BACK, cup, PAINT, .0012, .04), sweep(skin, FROM_BACK, cup, [(-.010, -.002), (-.003, .006), (.003, .006), (.010, -.002)], PAINT),
              box(back(.066, 1.283, .016), (.050, .034, .026), RIM, .007), tube([back(.062, 1.278, .028), back(.062, 1.240, .034), back(.066, 1.190, .026)], .0085, CHROME)]
    # Lamps on the corner posts: amber over red, a round reflector below.
    side = on(skin, CORNER_B)
    right.append(sweep(skin, CORNER_B, rounded(box_of(.004, .102, .716, .872), .012), [(-.006, -.003), (-.005, .022), (.004, .022)], TRIM, True, .05))
    right += [quad_lens(lambda u, v, d: side(u, v, d + .018), box_of(.008, .098, a, b), m, .014, 7, 6) for a, b, m in ((.798, .868, AMBER), (.720, .795, TAIL))]
    at, nor = CORNER_B.shoot(skin, (.044, .432))[:2]
    right += [turned([(0, .042), (.012, .041), (.016, .036)], 24, RIM, at, nor), turned([(.012, .036), (.020, .028), (.023, 0)], 24, TAIL, at, nor)]
    tube_ = smooth_line([(.900, -1.900, .345), (.972, -2.020, .343), (.966, -2.170, .341), (.850, -2.245, .339), (.600, -2.255, .337), (.450, -2.245, .325), (.415, -2.215, .285), (.480, -2.175, .250), (.700, -2.140, .242)], 4)
    right.append(tube(tube_, .017, RIM, 10))
    parts += both(right)
    name = badges.spot(skin, FROM_BACK, (.420, 1.205), True)
    parts += [badges.word(name, "PEUGEOT", .027, CHROME, .270, z1=.006, slant=.25, spacing=1.35), badges.plate(name.moved(-.006, -.0215), badges.slab_of(.262, .0045), CHROME, 0, .005),
              badges.word(badges.spot(skin, FROM_BACK, (.500, 1.130), True), "J7", .036, CHROME, z1=.006, slant=.25)]
    y = back(-.349, .483, .008).y
    parts += [box((-.349, y, .483), (.290, .012, .196), TRIM, .004, 1), box((-.349, y - .003, .483), (.300, .006, .206), PLATE, .003, 1), box((-.349, y - .0045, .483), (.284, .006, .190), TRIM, .003, 1)]
    parts += [lettering(t, Vector((-.349, y - .0085, .483 + dz)), True, PLATE, .098) for t, dz in (("1639", .046), ("FG 93", -.046))]
    parts.append(box(back(-.349, .618, .022), (.090, .046, .030), TRIM, .010, 2))
    parts.append(tube([(-.440, -1.70, .245), (-.440, -2.05, .240), (-.440, -2.130, .222)], .022, RIM, 12))


BEAM = [(.985, 2.030), (.972, 2.120), (.925, 2.205), (.800, 2.300), (.600, 2.385), (.330, 2.434), (0, 2.450)]


def bumper(level=None):
    """A deep pressed blade, bowed with the face, whose upper side runs back to it."""
    prof = [(.500, .125), (.522, .100), (.522, .030), (.512, .008), (.490, 0), (.440, 0), (.415, .006), (.372, .034), (.340, .064), (.326, .076), (.318, .100), (.322, .130)]
    half = BEAM
    if level:
        half = [BEAM[i] for i in ((0, 2, 3, 4, 6) if level == "far" else (0, 2, 4, 6))]
        prof = [prof[i] for i in ((1, 3, 5, 7, 10) if level == "far" else (1, 3, 6, 10))]
    return wrap(plan(half, 0 if level else 4), prof, RIM)


def bumpers(parts):
    parts.append(bumper())
    parts += [turned([(-.002, .016), (.002, .016), (.003, 0)], 14, TRIM, (0, 2.450, .468), (0, 1, 0)), box((0, 0, .290), (1.40, 3.90, .090), TRIM, .020, 1), box((0, 2.050, .345), (1.30, .40, .040), TRIM, .010, 1)]
    parts += number_plate(Vector((0, 2.400, .332)), False, TRIM, PLATE, (.480, .100), label=PLATE_TEXT)


def interior(parts):
    x, y, z = SEAT_AT
    parts += [box((0, 1.880, 1.215), (1.700, .300, .200), CABIN, .050, 3), box((-x, 1.790, 1.325), (.420, .170, .100), TRIM, .030, 3), box((-x, 1.702, 1.325), (.360, .008, .064), INK, .004, 1),
              box((0, 1.500, .900), (.420, .800, .240), CABIN, .050, 2)]
    for k in (-x, x):
        parts += [box((k, y, z - .032), (.510, .470, .130), SEAT, .050, 3), box((k, y, z - .110), (.400, .380, .100), TRIM, .010, 1), box((k, y - .250, z + .245), (.500, .140, .550), SEAT, .050, 3, rot=(.205, 0, 0)),
                  box((k, y - .318, z + .570), (.280, .110, .150), SEAT, .040, 3)]
    steering(parts, SEAT_AT, [math.pi / 6, math.pi * 5 / 6, math.pi * 1.5])
    parts += looking_glass(1.800, 1.880, (0, 1.985))


def wheel():
    """A painted disc wheel with five bolts around an open hub."""
    t = .088
    tire = [(.062, .206), (.078, .222), (t, .244), (t, .268), (.080, .294), (.066, .309), (.050, .317), (.034, RADIUS), (.031, .312), (.026, .312), (.023, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.062, 0, None), (.061, .030, TRIM), (.054, .050, TRIM), (.018, .056, TRIM), (.018, .104, ENAMEL), (.030, .124, ENAMEL), (.031, .150, ENAMEL), (.008, .166, ENAMEL), (.010, .180, ENAMEL),
                   (.050, .192, ENAMEL), (.066, .196, ENAMEL), (.072, .203, ENAMEL), (.068, .210, ENAMEL), (.060, .212, ENAMEL), (-.064, .204, TRIM), (-.064, 0, TRIM)], 36)]
    for i in range(5):
        _, y, z = polar(0, .080, (i + .5) * math.tau / 5)
        parts.append(spin([(.044, 0, None), (.044, .010, TRIM), (.018, .0125, TRIM)], 6, (y, z)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def traffic(level):
    far = level == "far"
    stations = [REAR, -2.0, -1.45, -.6, .6, 1.2, 1.65, 2.0, 2.2, FRONT] if far else [REAR, -1.6, 0, 1.3, 1.9, FRONT]
    back = [(-p[0], p[1]) for p in BACK_GLASS]
    parts, hull = light(COACH, level, stations, (ARCH_F, ARCH_B), [DOOR_GLASS], ((FROM_FRONT, SCREEN), (FROM_BACK, BACK_GLASS), (FROM_BACK, back)), .60)
    # The roof, with its peak.
    us = (-1, -.90, -.45, .45, .90, 1) if far else (-1, -.85, .85, 1)
    rows = []
    for y, k in ((-2.085, 0), (-1.90, .85), (0, 1), (1.45, .90), (1.86, .62), (2.080, 0)) if far else ((-2.085, 0), (-1.85, .90), (1.55, .90), (2.080, 0)):
        rows.append([Vector((u * .893, y - (.275 * u * u if y > 1.5 else 0), EAVE + .008 + k * (.186 if y < 1 else .160) * (.42 * (1 - u * u) + .58 * (1 - abs(u) ** 9)))) for u in us])
    parts.append(sheet(rows, ENAMEL, (0, 0, -1)))
    border = rows[0] + [r[-1] for r in rows[1:-1]] + rows[-1][::-1] + [r[0] for r in rows[-2:0:-1]]
    n = len(border)
    parts.append(make("under", border + [p - Vector((0, 0, .018)) for p in border], [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)], ENAMEL))
    parts.append(make("shade", [p - Vector((0, 0, .018)) for p in border], [list(range(n))], TRIM))
    if parts[-1].data.polygons[0].normal.z > 0:
        parts[-1].data.flip_normals()
    ring = [(LAMP_AT[0] + .098 * math.cos(a), LAMP_AT[1] + .098 * math.sin(a)) for a in np.linspace(0, math.tau, 10 if far else 6, False)]
    pod = lambda r0, r1, y0, y1, m: turned([(y0, r0), (y1, r1), (y1, 0)], 10 if far else 6, m, (LAMP_AT[0], 0, LAMP_AT[1]), (0, 1, 0))
    right = [pod(.150, .116, 2.09, 2.226, PAINT), pod(.096, .090, 2.19, 2.250, LAMP)]
    right += [decal(hull, CORNER_F, box_of(-.070, .066, .533, .603), AMBER, .006), decal(hull, FROM_BACK, box_of(.692, .772, .720, .796), TAIL, .006), decal(hull, FROM_BACK, box_of(.692, .772, .798, .866), AMBER, .006)]
    if far:
        right += [decal(hull, SIDE_R, [(y + .006, z0), (y1 + .006, z1), (y1 - .006, z1), (y - .006, z0)], TRIM, .004) for y, z0, y1, z1 in ((1.012, .60, 1.006, 2.02), (1.985, .55, 1.690, 2.00))]
        right += [decal(hull, FROM_BACK, box_of(-.005, .005, .36, 2.0), TRIM, .004)]
    parts += both(right)
    for z in np.linspace(.692, .860, 5) if far else ():
        parts.append(decal(hull, FROM_FRONT, box_of(-.450, .450, z - .011, z + .011), TRIM, .005))
    if not far:
        parts.append(decal(hull, FROM_FRONT, box_of(-.450, .450, .680, .872), TRIM, .005))
    parts += [bumper(level), box((0, 2.400, .332), (.480, .012, .100), TRIM), decal(hull, FROM_BACK, box_of(-.490, -.208, .388, .578), TRIM, .005)]
    return parts + both([box((1.045, 1.660, 1.840), (.160, .050, .245), TRIM)])


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    flanks(parts, skin)
    roof(parts)
    face(parts, skin)
    tail(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += door_mirror((1.045, 1.660, 1.840), (.165, .046, .250), TRIM, None, bevel=.022)
    parts += both([tube(smooth_line([(.868, 1.702, 1.880), (.930, 1.730, 1.872), (1.035, 1.690, 1.850)], 4), .0085, TRIM, 7), box((.862, 1.690, 1.880), (.030, .050, .070), TRIM, .006, 1)])
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("j7", AXLE, RADIUS, .170, TRACK, .205, lambda p: True, lift=.016, far_only=traffic, disc=ENAMEL, far_glass=False), build)
