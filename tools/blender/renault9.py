"""French four-door saloon of the early 1980s. Run as in carkit.py.

Traced from a side photo and from front and rear three-quarter ones. What makes the shape: straight, folded lines, a bonnet that
closes on the flank, black window frames, rear wheels half covered by a flat arch, lamps that turn around the corners,
deep charcoal bumpers, and a black lip on the boot. `renault11.py` takes everything ahead of the rear doors from here.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, TRACK, RADIUS = 1.2385, .682, .285
SEAT_AT = (.339, -.100, .465)
FRONT, REAR = 1.925, -2.062
PLATE_TEXT = "6153 RL 75"
NOSE = [(-.40, 1.350), (0, 1.349), (.13, 1.338), (.22, 1.322), (.275, 1.303), (.32, 1.274), (.50, 1.132), (.70, .974), (.77, .920), (.80, .906), (.84, .904), (.95, .898), (1.19, .869), (1.40, .840),
        (1.57, .814), (1.74, .784), (1.84, .761), (1.89, .747), (FRONT, .734)]
CENTRE = Curve((REAR, .800), (-2.056, .832), (-2.042, .856), (-2.00, .870), (-1.75, .889), (-1.52, .906), (-1.45, .918), (-1.415, .938), (-1.36, .988), (-1.20, 1.130), (-1.03, 1.282),
               (-1.00, 1.302), (-.95, 1.317), (-.80, 1.334), *NOSE)
WIDTH = Curve((REAR, .716), (-1.98, .724), (-1.70, .744), (-1.24, .770), (-.60, .784), (0, .787), (.80, .784), (1.24, .770), (1.53, .748), (1.74, .722), (1.86, .702), (FRONT, .694))
# The flank: a thin moulding, a step that runs through from lamp to lamp, and the fold on which the bonnet closes.
STRIP = Curve((REAR, .545), (-1.1, .541), (.81, .533), (FRONT, .536))
STEP = Curve((REAR, .708), (-1.52, .706), (-1.13, .697), (.80, .686), (FRONT, .674))
FOLD = Curve((REAR, .800), (-2.03, .822), (-1.98, .828), (-1.1, .827), (-.60, .818), (0, .808), (.78, .807), (1.275, .780), (1.79, .740), (FRONT, .722))


BOTTOM = Curve((REAR, .47), (-1.86, .40), (-1.70, .345), (-1.56, .300), (-1.50, .238), (1.50, .238), (1.60, .300), (1.75, .38), (FRONT, .46))


def flank(width, fold, tails, start=-1.30):
    """The feature lines. tails: how much less the upper ones lean in behind `start`."""
    def w(inward, tail=0.0, nose=0.0, front=0.0):
        return lambda y: width(y) - inward + tail * smooth(start, start - .30, y) + nose * smooth(1.30, 1.80, y) - front * smooth(-.10, .65, y)
    a, b, c, d, e, f = tails
    return [Line(BOTTOM, w(.090), 1), Line(lambda y: BOTTOM(y) + .012, w(.058), 1, fine=True), Line(lambda y: max(BOTTOM(y) + .03, .312), w(.034), 2),
            Line(lambda y: max(BOTTOM(y) + .05, .430), w(.012), 2), Line(STRIP, w(.002), 2), Line(lambda y: STEP(y) - .005, w(.004), 1, True, fine=True), Line(STEP, w(0), 2, True),
            Line(fold, w(.014), 1, True), Line(lambda y: fold(y) + .022, w(.032, a, .012), 2), Line(lambda y: max(fold(y) + .045, min(.880, fold(y) + .072)), w(.068, b, .030), 2),
            Line(1.00, w(.098, c, 0, .016), 2), Line(1.10, w(.128, d, 0, .026), 2), Line(1.20, w(.160, e, 0, .034), 2), Line(1.29, w(.196, f, 0, .040), 1), Line(1.42, w(.262, f, 0, .040), 1)]


LINES = flank(WIDTH, FOLD, (.010, .028, .010, 0, 0, 0))


def top(x, y):
    a = abs(x)
    bow = float(np.interp(y, [.18, .30, .76, .84, 1.0], [0, .06, .10, .08, 0]))
    z = CENTRE(y + bow * x * x)
    hood, boot = smooth(.80, .90, y), smooth(-1.36, -1.50, y)
    nose = smooth(1.45, 1.86, y)
    return z - (1 - max(hood, boot)) * .058 * x * x - hood * (.030 * x * x + .010 * smooth(.45, .70, a)) * (1 - .8 * nose) - boot * .020 * x * x


def corner(y):
    return .042 + .030 * smooth(.75, 1.0, y) - .050 * smooth(1.50, 1.84, y) + .010 * smooth(-1.36, -1.6, y) - .026 * smooth(-1.8, -2.02, y)


def warp(x, y, z):
    f, b = smooth(1.45, FRONT, y), smooth(-1.65, -2.06, y)
    a = abs(x)
    y -= f * (.105 * x * x + .040 * (min(a, .70) / .70) ** 12 + .08 * max(z - .57, 0) + .25 * max(.55 - z, 0))
    y += b * (.050 * x * x + .032 * (min(a, .72) / .72) ** 14 + .3 * max(.55 - z, 0))
    return x, y, z


AHEAD = [*np.linspace(-.92, .10, 13), *np.linspace(.15, .90, 34), *np.linspace(.96, 1.62, 12), *np.linspace(1.66, FRONT, 18)]
STATIONS = [*np.linspace(REAR, -1.96, 9), *np.linspace(-1.90, -1.52, 8), *np.linspace(-1.48, -.97, 26), *AHEAD]
COACH = Coach(STATIONS, LINES, top, corner, [0, .05, .10, .15, .21, .28, .36, .45, .55, .66, .77, .89, 1], warp, .010, .012)

ARCH_F = smooth_line([(1.556, .222), (1.552, .347), (1.540, .447), (1.503, .540), (1.415, .596), (1.300, .609), (1.150, .602), (1.040, .572), (.977, .487), (.912, .351), (.902, .222)], 3)
ARCH_B = smooth_line([(-.898, .222), (-.904, .335), (-.930, .392), (-.998, .446), (-1.10, .474), (-1.242, .483), (-1.360, .476), (-1.460, .450), (-1.512, .400), (-1.526, .330), (-1.530, .222)], 3)
DOOR_GLASS = [(.652, .892, .018), (.222, 1.254, .030), (.165, 1.266, .040), (-.228, 1.264, .012), (-.140, .890, .012)]
REAR_GLASS = [(-.214, .892, .012), (-.306, 1.264, .012), (-.824, 1.256, .014), (-1.054, .914, .022), (-1.046, .892, .016)]
SCREEN = mirror_x([(0, 1.290, .5), (.26, 1.288, .3), (.486, 1.274, .025), (.654, .924, .030), (.34, .918, .3), (0, .917, .5)])
BACKLIGHT = mirror_x([(0, 1.276, .5), (.26, 1.275, .3), (.446, 1.268, .030), (.622, .954, .035), (.34, .948, .3), (0, .947, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [DOOR_GLASS, REAR_GLASS], SCREEN, BACKLIGHT, (-1.30, .64, .235, (-.80, .60)), .44, .310, (.030, .020), (None, .007), .012, .025, (.016, .046))
CORNER_F = Frame((.66, 1.86, 0), (-1, 1, 0), (-1, -1, 0))
CORNER_B = Frame((.68, -2.0, 0), (-1, -1, 0), (-1, 1, 0))
TURN = [(-.068, .572), (.036, .572), (.036, .717), (-.068, .717)]


def doors(skin, back):
    """Shut lines, window posts, handles and mouldings. back: rear edge of the rear door."""
    front = [(.750, .874), (.787, .800), (.808, .674), (.812, .533), (.770, .345), (.762, .312)]
    post = [(-.178, .872), (-.142, .688), (-.131, .537), (-.143, .334), (-.143, .312)]
    out = lines(skin, SIDE_R, front, post, back, [(.762, .314), (-.880, .314)])
    # Black posts between the windows, and the bars in front of the quarter lights.
    out.append(patch("post", skin, SIDE_R, [(-.200, .874), (-.152, .874), (-.238, 1.282), (-.296, 1.282)], TRIM, .0025, .04))
    out.append(seam(skin, SIDE_R, [(-.178, .876), (-.268, 1.282)], .004, CABIN, n=4))
    out.append(ribbon(skin, SIDE_R, [(-.803, 1.248), (-.806, .898)], .016, TRIM, .0, step=.04, crown=.004))
    for y, z in ((-.047, .782), (-.955, .787)):
        at, nor = SIDE_R.shoot(skin, (y, z))[:2]
        out += [box(at + nor * .007, (.014, .158, .040), PLASTIC, .005, 2), patch("cup", skin, SIDE_R, rounded([(y - .046, z - .058), (y + .046, z - .058), (y + .062, z - .016), (y - .062, z - .016)], .008), TRIM, .0012, .03)]
    out.append(lock(skin, -.054, .672))
    return out


def moulding(skin, *spans):
    out = []
    for a, b in spans:
        path = [(y, STRIP(y)) for y in np.linspace(a, b, 6)]
        out += [strip(skin, SIDE_R, path, .028, .006, TRIM, .08), ribbon(skin, SIDE_R, [(y, z + .009) for y, z in path], .006, CHROME, .0065, step=.08, crown=.002)]
    return out


def bonnet(skin):
    """Its gap on the flank and below the screen, the two intakes and the wipers."""
    out = both([seam(skin, SIDE_R, [(y, FOLD(y) + .003) for y in np.linspace(1.80, .800, 14)], n=0)])
    for a, b, c, d in ((.020, .300, .878, .930), (-.500, -.250, .878, .930)):
        s = 1 if a > 0 else -1
        near, far = (a, b) if s > 0 else (b, a)
        out.append(patch("intake", skin, FROM_TOP, rounded([(near + .03 * s, c), (far - .05 * s, c), (far, d), (near + .06 * s, d)], .006), TRIM, .0015, .03))
        for k in range(3):
            y = c + (k + .5) * (d - c) / 3
            out.append(ribbon(skin, FROM_TOP, [(near + .05 * s, y), (far - .03 * s, y)], .006, PLASTIC, .003))
    return out + wiper(skin, ((-.200, .930, .330, .944), (-.590, .930, -.110, .946)), size=.0060)


def edges(coach, skin, drip):
    """The bright rail above the doors."""
    return ribbon(skin, SIDE_R, eaves(coach, smooth_line(drip, 6), .030), .010, RIM, .005, step=.018, crown=.004)


def shell(parts, panes):
    # The body is hollow behind the grille, or its paint breaks through the bars in the simpler versions.
    skin = CAR.shell(parts, panes, lambda skin: [pocket(skin, FROM_FRONT, box_of(-.368, .368, .574, .716), .025, TRIM)])
    right = doors(skin, [(-1.158, .874), (-1.150, .774), (-1.131, .695), (-1.080, .520)])
    right += [patch("quarter", skin, SIDE_R, [(-1.066, .878), (-1.116, .878), (-.850, 1.284), (-.836, 1.262)], TRIM, .002, .04)]
    right.append(edges(COACH, skin, [(.300, 1.276), (.225, 1.308), (0, 1.322), (-.40, 1.324), (-.80, 1.312), (-1.000, 1.292)]))
    right += moulding(skin, (.975, .820), (.803, -.124), (-.138, -1.078), (-1.090, -1.700))
    right.append(ribbon(skin, SIDE_R, [(.890, .318), (-.880, .318)], .008, CHROME, .004, step=.2, crown=.002))
    parts += both(right)
    parts += [seam(skin, SIDE_R, rounded([(-1.666, .562), (-1.482, .562), (-1.482, .676), (-1.666, .676)], .016), .0040, n=0)] + bonnet(skin)
    # Boot lid: gaps along its sides and down to the lamps, and the black lip.
    side = [(.648, -1.425), (.654, -1.70), (.660, -1.98)]
    parts += both(lines(skin, FROM_TOP, side) + lines(skin, FROM_BACK, [(.658, .842), (.658, .764)], n=0))
    parts.append(seam(skin, FROM_BACK, [(x, .764) for x in np.linspace(-.658, .658, 21)], n=0))
    lip_ = [(.664, -1.995), (.600, -2.022), (.360, -2.040), (0, -2.048)]
    parts.append(wrap(plan(lip_, 3), lambda p, i, n: [(.846, -.004), (.884 + .008 * (1 - abs(p.x)), -.012), (.898 + .008 * (1 - abs(p.x)), -.002), (.900 + .008 * (1 - abs(p.x)), .020), (.872 + .004, .085), (.850, .085)], TRIM))
    return skin


def lamp(ahead, x0, x1, z0, z1):
    lens = quad_lens(lambda u, v, d: ahead(u, v, d + .005), [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], LAMP, .012, 14)
    frost(lens, 6)
    return lens


def face(parts, skin):
    """Lamps that turn around the corners, and a black grille between them."""
    ahead, around = on(skin, FROM_FRONT), on(skin, CORNER_F)
    parts.append(patch("panel", skin, FROM_FRONT, rounded(box_of(-.374, .374, .568, .722), .006), TRIM, .002, .05))
    for z in np.linspace(.582, .708, 9):
        parts.append(strip(skin, FROM_FRONT, [(x, z) for x in np.linspace(-.368, .368, 9)], .0060, .012, PLASTIC, .1))
    parts += badges.lozenge(badges.Place(ahead(0, .646, .012), (0, 1, .08)), .094)
    right = [area(ahead, box_of(.376, .622, .566, .722), RIM, .0015, 8, 4), lamp(ahead, .381, .612, .574, .716)]
    right.append(quad_lens(lambda u, v, d: around(u, v, d + .003), TURN, AMBER, .008, 12, 6))
    parts += both(right)


def rear(parts, skin):
    back, around = on(skin, FROM_BACK), on(skin, CORNER_B)
    right = [area(back, box_of(.370, .680, .582, .758), TRIM, .0015, 14, 6)]
    for x0, x1, z0, z1, m in ((.375, .498, .697, .754, REFLECTOR), (.502, .662, .697, .754, AMBER), (.375, .662, .586, .693, TAIL)):
        right.append(quad_lens(lambda u, v, d: back(u, v, d + .004), box_of(x0, x1, z0, z1), m, .010, max(5, int((x1 - x0) * 44)), 6))
    # They reach around the corner.
    right += [quad_lens(lambda u, v, d: around(u, v, d + .004), box_of(-.052, .040, z0, z1), m, .010, 9, 6) for z0, z1, m in ((.697, .754, AMBER), (.586, .693, TAIL))]
    right.append(quad_lens(lambda u, v, d: back(u, v, d + .014), box_of(.490, .580, .620, .664), TAIL, .003, 7, 3))
    parts += both(right)
    parts += number_plate(Vector((0, back(0, .676, 0).y - .008, .676)), True, TRIM, PLATE, (.480, .104), label=PLATE_TEXT)
    at = back(0, .806, 0)
    parts.append(turned([(-.004, .017), (.004, .017), (.008, .013), (.010, 0)], 20, CHROME, at, (0, -1, 0)))
    parts += badges.label(badges.spot(skin, FROM_BACK, (-.545, .797), True), .165, .021, "RENAULT 9 GTL", PLATE, TRIM, .0115, .148)
    parts += [tube([(-.34, -1.80, .28), (-.36, -1.98, .285), (-.36, -2.06, .268)], .019, PLASTIC, 12)]


def front_beam(p, i, n):
    """Upright at the sides; ahead it draws back below the bright line."""
    k = smooth(1.60, 1.92, p.y)
    return [(.572, .070), (.578, .016), (.571, .003), (.560, 0), (.506, 0), (.503, .003), (.495, .003), (.492, 0), (.482, .001), (.440, .010 + .030 * k), (.385, .012 + .080 * k), (.318, .018 + .150 * k), (.300, .05 + .16 * k), (.306, .10 + .16 * k)]


def rear_beam(p, i, n):
    k = smooth(-1.80, -2.06, p.y)
    t = .546 + .034 * smooth(-1.70, -1.95, p.y)
    return [(t - .004, .070), (t + .002, .016), (t - .005, .003), (t - .015, 0), (.514, 0), (.511, .003), (.503, .003), (.500, 0), (.480, .002), (.440, .010 + .022 * k), (.385, .012 + .060 * k), (.352, .020 + .080 * k), (.345, .07 + .08 * k), (.355, .10 + .08 * k)]


BEAM_F = [(.755, 1.535), (.760, 1.680), (.753, 1.810), (.722, 1.892), (.640, 1.945), (.360, 1.984), (0, 1.996)]
BEAM_B = [(.750, -1.700), (.756, -1.850), (.750, -1.985), (.716, -2.062), (.620, -2.098), (.360, -2.118), (0, -2.126)]


def bumper(front, level=None, half=None, prof=None, line=RIM):
    half, prof = half or (BEAM_F if front else BEAM_B), prof or (front_beam if front else rear_beam)
    if level:
        half = [half[i] for i in ((0, 2, 4, 6) if level == "far" else (0, 3, 6))]
        full, keep = prof, (0, 2, 4, 8, 10, 11) if level == "far" else (0, 2, 4, 9, 11)
        prof = lambda p, i, n: [full(p, i, n)[j] for j in keep]
    return wrap(plan(half, 0 if level else 4), prof, PLASTIC, bands=None if level else {5: line})


def nose_parts():
    """What the bumper in front carries."""
    return [box((0, 1.64, .36), (1.10, .34, .10), TRIM, .012, 1)] + [box((0, 1.952 - i * .034, .395 - i * .020), (.62, .012, .007), TRIM, .002, 1) for i in range(4)]


def bumpers(parts):
    parts += [bumper(True), bumper(False)] + nose_parts() + [box((0, -1.86, .385), (1.20, .26, .05), TRIM, .012, 1)]
    parts += number_plate(Vector((0, 2.004, .452)), False, TRIM, PLATE, (.480, .100), label=PLATE_TEXT)


def wheel():
    """A flat grey cover with slots along its edge."""
    t = .078
    tire = [(.058, .182), (.071, .198), (t, .218), (t, .238), (.072, .262), (.061, .276), (.047, .283), (.032, RADIUS), (.029, .278), (.024, .278), (.021, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.074, 0, None), (.073, .020, TRIM), (.076, .024, RIM), (.076, .070, RIM), (.074, .110, RIM), (.070, .132, RIM)], 36),
             vents(.070, .132, .160, 12, .74, RIM, .72),
             spin([(.070, .160, None), (.066, .172, RIM), (.060, .182, RIM), (.052, .187, RIM), (-.058, .184, TRIM), (-.058, 0, TRIM)], 36)]
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts, shelf=(-1.18, .885, .30)):
    cabin(parts, SEAT_AT, [math.pi * 7 / 6, math.pi * 11 / 6], .32, .885, .64, shelf=shelf)
    parts += looking_glass(.190, 1.205, (0, 1.272))


def light_front(hull, level):
    """Lamps, grille and flank lines of the light versions: (both sides, middle)."""
    right = [decal(hull, FROM_FRONT, box_of(.378, .614, .572, .718), LAMP, .005), decal(hull, CORNER_F, TURN, AMBER, .005)]
    if level == "far":
        right += [decal(hull, SIDE_R, [(b, STRIP(b) - .013), (a, STRIP(a) - .013), (a, STRIP(a) + .013), (b, STRIP(b) + .013)], TRIM, .004) for a, b in ((.97, -.13), (-.13, -1.68))]
        right += [decal(hull, SIDE_R, [(-.160, .880), (-.250, 1.268), (-.290, 1.268), (-.200, .880)], TRIM, .004), box((.835, .470, .960), (.150, .060, .105), TRIM)]
    return right, [decal(hull, FROM_FRONT, box_of(-.374, .374, .568, .720), TRIM, .004)]


def traffic(level):
    if level == "far":
        stations = [REAR, -2.02, -1.75, -1.47, -1.40, -1.04, -.94, -.10, .20, .30, .50, .74, .84, 1.24, 1.62, 1.84, FRONT]
    else:
        stations = [REAR, -2.0, -1.44, -1.02, -.90, .10, .28, .80, 1.30, 1.80, FRONT]
    parts, hull = CAR.light(level, stations)
    right, middle = light_front(hull, level)
    parts += middle + [decal(hull, FROM_BACK, box_of(-.24, .24, .624, .728), TRIM, .004)]
    right += [decal(hull, FROM_BACK, box_of(.372, .692, .584, .695), TAIL, .005), decal(hull, FROM_BACK, box_of(.372, .500, .695, .756), REFLECTOR, .005), decal(hull, FROM_BACK, box_of(.500, .692, .695, .756), AMBER, .005)]
    parts += both(right)
    return parts + [bumper(True, level), bumper(False, level), box((0, 2.004, .452), (.48, .012, .100), TRIM), box((0, -1.995, .862), (1.30, .075, .052), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += door_mirror((.835, .470, .960), (.150, .060, .108), TRIM, (.715, .480, .905), bevel=.012)
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("renault9", AXLE, RADIUS, .156, TRACK, .187, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False), build)
