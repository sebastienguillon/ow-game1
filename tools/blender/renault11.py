"""French five-door hatchback of the early 1980s, the sister of `renault9.py`. Run as in carkit.py.

It shares everything ahead of the rear doors with the saloon. Its own: two pairs of square lamps in a black panel, flashers in the
bumper, a glass hatch that wraps around the tail in a black surround, a black lip below it, and charcoal lower flanks.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from renault9 import *
from renault9 import top as saloon_top, warp as saloon_warp, corner as saloon_corner

AXLE = 1.2415
REAR = -1.925
PLATE_TEXT = "8027 RE 75"
CENTRE = Curve((REAR, .830), (-1.918, .870), (-1.905, .900), (-1.88, .912), (-1.80, .920), (-1.735, .936), (-1.705, .954), (-1.60, 1.026), (-1.45, 1.122), (-1.25, 1.236), (-1.11, 1.303),
               (-1.06, 1.318), (-.96, 1.330), (-.80, 1.338), *NOSE)
WIDTH = Curve((REAR, .708), (-1.80, .742), (-1.55, .756), (-1.24, .770), (-.60, .784), (0, .787), (.80, .784), (1.24, .770), (1.53, .748), (1.74, .722), (1.86, .702), (FRONT, .694))
FOLD = Curve((REAR, .828), (-1.1, .827), (-.60, .818), (0, .808), (.78, .807), (1.275, .780), (1.79, .740), (FRONT, .722))
LINES = flank(WIDTH, FOLD, (.012, .038, .064, .060, .050, .045), -1.05)


def top(x, y):
    if y > -.95:
        return saloon_top(x, y)
    # The glass is bent: towards the sides it lies further forward.
    bow = float(np.interp(y, [-1.85, -1.70, -1.55, -1.12, -.98], [0, -.16, -.17, -.17, 0]))
    return CENTRE(y + bow * x * x) - .058 * x * x * (1 - smooth(-1.05, -1.25, y)) - .020 * x * x * smooth(-1.05, -1.25, y)


def corner(y):
    return saloon_corner(y) if y > -.95 else .042 - .022 * smooth(-1.02, -1.16, y)


def warp(x, y, z):
    if y > 0:
        return saloon_warp(x, y, z)
    b, a = smooth(-1.55, -1.92, y), abs(x)
    return x, y + b * (.165 * x * x + .034 * (min(a, .72) / .72) ** 14 + .12 * max(z - .62, 0) + .3 * max(.55 - z, 0)), z


STATIONS = [*np.linspace(REAR, -1.86, 7), *np.linspace(-1.84, -1.02, 42), *AHEAD]
COACH = Coach(STATIONS, LINES, top, corner, [0, .05, .10, .15, .21, .28, .36, .45, .55, .66, .77, .89, 1], warp, .010, .012)
BACKLIGHT = mirror_x([(0, 1.291, .5), (.26, 1.288, .3), (.500, 1.270, .035), (.632, 1.090, .3), (.690, .992, .045), (.34, .982, .3), (0, .978, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [DOOR_GLASS, REAR_GLASS], SCREEN, BACKLIGHT, (-1.60, .64, .235, (-.80, .60)), .44, .310, (.030, .020), (None, None), .012, .025, (.016, .046), (PAINT, PLASTIC))
LAMPS, LAMP_Z = ((.328, .481), (.504, .655)), (.580, .700)
FLASHER = (.398, .522, .444, .484)
CORNER_B = Frame((.72, -1.85, 0), (-1, -1, 0), (-1, 1, 0))
HATCH = Curve((-1.80, .888), (-1.530, .894), (-1.46, .925), (-1.38, .982), (-1.18, 1.135), (-1.06, 1.262), (-1.0, 1.330))
BEAM_B = [(.770, -1.500), (.775, -1.700), (.768, -1.850), (.735, -1.932), (.640, -1.966), (.360, -1.984), (0, -1.990)]


def rear_beam_11(p, i, n):
    k = smooth(-1.66, -1.92, p.y)
    t = .568 + .030 * smooth(-1.50, -1.80, p.y)
    return [(t - .004, .070), (t + .002, .016), (t - .005, .003), (t - .015, 0), (.530, 0), (.526, .005), (.518, .005), (.514, 0), (.480, .002), (.440, .010 + .022 * k), (.390, .012 + .060 * k), (.360, .020 + .080 * k),
            (.352, .07 + .08 * k), (.362, .10 + .08 * k)]


def surround(c, n, z):
    """The black band between the glass of the hatch and the paint."""
    return -1.79 < c.y < -1.02 and c.z > HATCH(c.y) + .018


def lower(c, n, z):
    return -1.00 < c.y < 1.04 and z < STRIP(c.y) + .003


def hollow(skin):
    """The body is hollow behind the black panel, or its paint breaks through the grille in the simpler versions."""
    return [pocket(skin, FROM_FRONT, box_of(-.650, .650, .574, .716), .025, TRIM)] + both([pocket(skin, CORNER_F, box_of(-.058, .040, .574, .716), .025, TRIM, .03)])


def shell(parts, panes):
    skin = CAR.shell(parts, panes, hollow, dark=((TRIM, surround), (PLASTIC, lower)))
    right = doors(skin, [(-1.166, .876), (-1.152, .774), (-1.133, .695), (-1.082, .520)])
    right.append(ribbon(skin, SIDE_R, [(y, HATCH(y) + .020) for y in np.linspace(-1.775, -1.066, 30)], .046, TRIM, .002, step=.02, crown=.002))
    # A black wedge closes the row of windows.
    right.append(patch("wedge", skin, SIDE_R, [(-1.066, .878), (-1.182, .878), (-.892, 1.284), (-.836, 1.262)], TRIM, .002, .04))
    right.append(edges(COACH, skin, [(.300, 1.276), (.225, 1.308), (0, 1.322), (-.40, 1.324), (-.80, 1.312), (-1.020, 1.292)]))
    for a, b in ((.990, .820), (.803, -.124), (-.138, -1.000)):
        right += [strip(skin, SIDE_R, [(y, STRIP(y) - .010) for y in np.linspace(a, b, 5)], .030, .007, PLASTIC, .08), strip(skin, SIDE_R, [(y, STRIP(y) - .029) for y in np.linspace(a, b, 5)], .006, .002, TRIM, .08)]
    right.append(ribbon(skin, SIDE_R, [(.890, .318), (-.880, .318)], .008, CHROME, .004, step=.2, crown=.002))
    parts += both(right)
    parts += [seam(skin, SIDE_R, rounded([(-1.698, .590), (-1.500, .590), (-1.500, .712), (-1.698, .712)], .016), .0040, n=0)] + bonnet(skin)
    # Tailgate: down beside the lamps, then across above the plate; the lip lies on its upper edge.
    parts += both([seam(skin, FROM_BACK, [(.584, .905), (.566, .820), (.550, .738), (.40, .738), (.20, .738), (0, .738)], n=3)])
    half = [(.704, -1.735), (.694, -1.800), (.640, -1.852), (.360, -1.898), (0, -1.914)]

    def spoiler(p, i, n):
        deep = .070 + .130 * smooth(.70, .55, abs(p.x))
        return [(.905, .030), (.922, .004), (.944, -.006), (.958, .006), (.957, .030), (.950, deep), (.910, deep)]
    parts.append(wrap(plan(half, 4), spoiler, TRIM))
    parts += wiper(skin, ((-.04, .992, -.44, 1.010),), FROM_BACK, .0060)
    return skin


def face(parts, skin):
    ahead = on(skin, FROM_FRONT)
    parts.append(patch("panel", skin, FROM_FRONT, rounded(box_of(-.660, .660, .568, .722), .006), TRIM, .002, .05))
    for z in np.linspace(.582, .708, 9):
        parts.append(strip(skin, FROM_FRONT, [(x, z) for x in np.linspace(-.306, .306, 9)], .0060, .012, PLASTIC, .1))
    parts += badges.lozenge(badges.Place(ahead(0, .646, .012), (0, 1, .08)), .094)
    # Ribbed black corners, and a frame with a slim post between the lamps.
    right = [patch("corner", skin, CORNER_F, rounded(box_of(-.066, .048, .568, .722), .004), TRIM, .0035, .02)]
    right += [strip(skin, CORNER_F, [(-.060, z), (.040, z)], .0055, .006, PLASTIC, .03) for z in np.linspace(.582, .708, 9)]
    right += [strip(skin, FROM_FRONT, [(x, z) for x in np.linspace(.322, .658, 9)], .008, .010, PLASTIC, .1) for z in (.5735, .7075)]
    right.append(strip(skin, FROM_FRONT, [(.4925, .577), (.4925, .704)], .013, .013, PLASTIC, .03))
    for x0, x1 in LAMPS:
        right += square_lamp(ahead, box_of(x0, x1, *LAMP_Z), .012, .0045, .010, .004, 13)
    parts += both(right)


def rear(parts, skin):
    back, around = on(skin, FROM_BACK), on(skin, CORNER_B)
    right = [area(back, box_of(.545, .650, .632, .840), TRIM, .0015, 8, 6), area(back, box_of(.272, .560, .632, .718), TRIM, .0015, 10, 4)]
    for x0, x1, z0, z1, m in ((.550, .640, .778, .836, REFLECTOR), (.550, .640, .713, .774, AMBER), (.550, .640, .636, .709, TAIL), (.277, .546, .636, .714, TAIL)):
        right.append(quad_lens(lambda u, v, d: back(u, v, d + .004), box_of(x0, x1, z0, z1), m, .010, max(4, int((x1 - x0) * 44)), 5))
    for z0, z1, m in ((.778, .836, REFLECTOR), (.713, .774, AMBER), (.636, .709, TAIL)):
        right.append(quad_lens(lambda u, v, d: around(u, v, d + .004), box_of(-.052, .083, z0, z1), m, .010, 10, 5))
    parts += both(right)
    parts += number_plate(Vector((0, back(0, .664, 0).y - .008, .664)), True, TRIM, PLATE, (.480, .104), label=PLATE_TEXT)
    at = back(0, .862, 0)
    parts += [box(at, (.040, .012, .040), TRIM, .005, 1), turned([(.004, .012), (.010, .011), (.011, 0)], 18, CHROME, at, (0, -1, 0))]
    parts += badges.label(badges.spot(skin, FROM_BACK, (-.455, .764), True), .165, .021, "RENAULT 11 GTL", PLATE, TRIM, .0115, .150)
    parts.append(tube([(-.40, -1.66, .28), (-.42, -1.84, .285), (-.42, -1.91, .270)], .019, PLASTIC, 12))


def bumpers(parts):
    beam = bumper(True, line=TRIM)
    parts += [beam, bumper(False, None, BEAM_B, rear_beam_11, TRIM)] + nose_parts() + [box((0, -1.72, .385), (1.20, .26, .05), TRIM, .012, 1)]
    parts += number_plate(Vector((0, 2.004, .446)), False, TRIM, PLATE, (.480, .100), label=PLATE_TEXT)
    # The flashers sit in the drawn-back lower half, below the bright line, and stand more upright than it does.
    on_beam = on(Skin(beam), FROM_FRONT)
    x0, x1, z0, z1 = FLASHER

    def upright(u, v, d):
        return on_beam(u, v, d + .003).lerp(on_beam(u, z1, d + .003), .7) * Vector((1, 1, 0)) + Vector((0, 0, v))
    edge = [(x0, z1), (x0, z0), *((x, z0) for x in np.linspace(x0, x1, 7)[1:]), (x1, z1)]
    parts += both([quad_lens(upright, box_of(*FLASHER), AMBER, .006, 9, 4), sheet([[upright(u, v, 0), on_beam(u, v, -.003)] for u, v in edge], TRIM, (0, 0, 1))])


def wheel():
    """A flat cover with four holes and small slots along its edge."""
    t = .078
    tire = [(.058, .182), (.071, .198), (t, .218), (t, .238), (.072, .262), (.061, .276), (.047, .283), (.032, RADIUS), (.029, .278), (.024, .278), (.021, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.076, 0, None), (.077, .040, RIM), (.075, .100, RIM), (.070, .136, RIM)], 30), vents(.070, .136, .160, 10, .40, RIM, .72),
             spin([(.070, .160, None), (.066, .172, RIM), (.060, .182, RIM), (.052, .187, RIM), (-.058, .184, TRIM), (-.058, 0, TRIM)], 30)]
    for i in range(4):
        _, y, z = polar(0, .062, i * math.pi / 2)
        parts.append(spin([(.0785, 0, None), (.0785, .015, TRIM), (.074, .017, TRIM)], 12, (y, z)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def traffic(level):
    if level == "far":
        stations = [REAR, -1.90, -1.72, -1.55, -1.30, -1.12, -1.03, -.90, -.10, .20, .30, .50, .74, .84, 1.24, 1.62, 1.84, FRONT]
    else:
        stations = [REAR, -1.72, -1.50, -1.10, -1.0, .10, .28, .80, 1.30, 1.80, FRONT]
    parts, hull = CAR.light(level, stations)
    right, middle = light_front(hull, "tiny")
    for o in right + middle:
        bpy.data.objects.remove(o)
    band = [(-1.055, 1.270), (-1.18, 1.135), (-1.38, .982), (-1.53, .896), (-1.77, .890), (-1.76, .945), (-1.60, 1.030), (-1.35, 1.180), (-1.13, 1.288)]
    parts += both([decal(hull, SIDE_R, band, TRIM, .004), decal(hull, CORNER_F, box_of(-.066, .048, .570, .720), TRIM, .004)])
    parts.append(decal(hull, FROM_BACK, mirror_x([(.560, 1.296), (.745, .945), (.720, .908)]), TRIM, .003))
    parts += [decal(hull, FROM_FRONT, box_of(-.660, .660, .568, .720), TRIM, .004), decal(hull, FROM_BACK, box_of(-.24, .24, .612, .716), TRIM, .004)]
    right = [decal(hull, FROM_FRONT, box_of(x0, x1, *LAMP_Z), LAMP, .008) for x0, x1 in (LAMPS if level == "far" else ((LAMPS[0][0], LAMPS[1][1]),))]
    right += [decal(hull, FROM_BACK, box_of(.548, .690, .634, .712), TAIL, .005), decal(hull, FROM_BACK, box_of(.275, .548, .634, .714), TAIL, .005), decal(hull, FROM_BACK, box_of(.548, .690, .712, .776), AMBER, .005),
              decal(hull, FROM_BACK, box_of(.548, .690, .776, .838), REFLECTOR, .005)]
    if level == "far":
        right += [decal(hull, SIDE_R, [(b, .330), (a, .330), (a, .535), (b, .538)], PLASTIC, .004) for a, b in ((.90, -.135), (-.135, -.900))]
        right += [decal(hull, SIDE_R, [(-.160, .880), (-.250, 1.268), (-.290, 1.268), (-.200, .880)], TRIM, .004), decal(hull, SIDE_R, [(-1.060, .880), (-.850, 1.262), (-.890, 1.262), (-1.175, .880)], TRIM, .004),
                  box((.835, .470, .960), (.150, .060, .105), TRIM)]
    parts += both(right)
    return parts + [bumper(True, level), bumper(False, level, BEAM_B, rear_beam_11), box((0, 2.004, .446), (.48, .012, .100), TRIM), box((0, -1.830, .922), (1.28, .130, .050), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts, (-1.36, .872, .44))
    parts += door_mirror((.835, .470, .960), (.150, .060, .108), TRIM, (.715, .480, .905), bevel=.012)
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("renault11", AXLE, RADIUS, .156, TRACK, .187, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False), build)
