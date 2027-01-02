"""French four-door saloon of the early 1980s. Run as in carkit.py.

Traced from a side photo and from front and rear three-quarter ones. What makes the shape: straight, folded lines, a bonnet that
closes on the flank, black window frames, rear wheels half covered by a flat arch, lamps that turn around the corners,
deep charcoal bumpers, and a black lip on the boot. `renault11.py` takes everything ahead of the rear doors from here.

The nose is measured in thirteen photos of both cars at once. Heights are those of the drawing: `raised` lifts the finished body by `RIDE`.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, TRACK, RADIUS = 1.2385, .682, .285
SEAT_AT = (.339, -.100, .465)
RIDE = .042   # the body stands this much higher on its wheels than it is drawn
FRONT, REAR = 1.905, -2.062
PLATE_TEXT = "615 ERL 75"
NOSE = [(-.40, 1.350), (0, 1.349), (.13, 1.338), (.22, 1.322), (.275, 1.303), (.32, 1.274), (.50, 1.132), (.70, .974), (.77, .920), (.80, .906), (.84, .904), (.95, .898), (1.19, .869), (1.40, .839),
        (1.57, .808), (1.74, .770), (1.82, .748), (1.865, .730), (1.892, .713), (FRONT, .696)]
CENTRE = Curve((REAR, .800), (-2.056, .832), (-2.042, .856), (-2.00, .870), (-1.75, .889), (-1.52, .906), (-1.45, .918), (-1.415, .938), (-1.36, .988), (-1.20, 1.130), (-1.03, 1.282),
               (-1.00, 1.302), (-.95, 1.317), (-.80, 1.334), *NOSE)
WIDTH = Curve((REAR, .716), (-1.98, .724), (-1.70, .744), (-1.24, .770), (-.60, .784), (0, .787), (.80, .784), (1.24, .770), (1.53, .750), (1.74, .728), (1.86, .714), (FRONT, .708))


def warp(x, y, z):
    f, b = smooth(1.45, FRONT, y), smooth(-1.65, -2.06, y)
    a = abs(x)
    y -= f * (.130 * x * x + .034 * (min(a, .70) / .70) ** 12 + .07 * max(z - .55, 0) + .25 * max(.50 - z, 0))
    y += b * (.050 * x * x + .032 * (min(a, .72) / .72) ** 14 + .3 * max(.55 - z, 0))
    return x, y, z


def drawn(*pts):
    """Points of the flank as measured, (y, z), taken back to where `warp` starts from."""
    out = []
    for y, z in pts:
        lo, hi = y, y + .15
        for _ in range(30):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if warp(.70, mid, z)[1] < y else (lo, mid)
        out.append((min(lo, FRONT), z))
    return out


# The flank: a thin moulding, a step that runs through from lamp to lamp, and the fold on which the bonnet closes (`GAP`: ahead of the doors).
GAP = [(.78, .797), (1.00, .789), (1.15, .780), (1.28, .768), (1.45, .749), (1.63, .724), (1.72, .708), (1.795, .691)]
STRIP = Curve((REAR, .545), (-1.1, .541), (.81, .533), (FRONT, .536))
STEP = Curve((REAR, .716), (-1.52, .715), (-1.10, .712), (-.17, .693), (.76, .675), (1.17, .673), *drawn((1.48, .658), (1.77, .637)), (FRONT, .634))
FOLD = Curve((REAR, .800), (-2.03, .822), (-1.98, .828), (-1.1, .827), (-.60, .818), (0, .808), *drawn(*GAP))


BOTTOM = Curve((REAR, .47), (-1.86, .40), (-1.70, .345), (-1.56, .300), (-1.50, .238), (1.50, .238), (1.555, .340), (1.61, .440), (1.68, .470), (FRONT, .475))   # ahead of the wheels the bumper covers what lies below


def flank(width, fold, tails, start=-1.30):
    """The feature lines. tails: how much less the upper ones lean in behind `start`."""
    def w(inward, tail=0.0, nose=0.0, front=0.0):
        return lambda y: width(y) - inward + tail * smooth(start, start - .30, y) + nose * smooth(1.30, 1.80, y) - front * smooth(-.10, .65, y)
    a, b, c, d, e, f = tails
    return [Line(BOTTOM, w(.090), 1), Line(lambda y: BOTTOM(y) + .012, w(.058), 1, fine=True), Line(lambda y: max(BOTTOM(y) + .03, .312), w(.034), 2),
            Line(lambda y: max(BOTTOM(y) + .05, .430), w(.012), 2), Line(STRIP, w(.002), 2), Line(lambda y: STEP(y) - .009, w(.0075), 1, True, fine=True), Line(STEP, w(0), 2, True),
            Line(fold, w(.014), 1, True), Line(lambda y: fold(y) + .022, w(.032, a, .012), 2), Line(lambda y: max(fold(y) + .045, min(.880, fold(y) + .072)), w(.068, b, .030), 2),
            Line(1.00, w(.098, c, 0, .016), 2), Line(1.10, w(.128, d, 0, .026), 2), Line(1.20, w(.160, e, 0, .034), 2), Line(1.29, w(.196, f, 0, .040), 1), Line(1.42, w(.262, f, 0, .040), 1)]


LINES = flank(WIDTH, FOLD, (.010, .028, .010, 0, 0, 0))


def top(x, y):
    a = abs(x)
    bow = float(np.interp(y, [.18, .30, .76, .84, 1.0], [0, .06, .10, .08, 0]))
    z = CENTRE(y + bow * x * x)
    hood, boot = smooth(.80, .90, y), smooth(-1.36, -1.50, y)
    nose = smooth(1.55, 1.90, y)
    return z - (1 - max(hood, boot)) * .058 * x * x - hood * (.030 * x * x + .010 * smooth(.45, .70, a)) * (1 - nose) - boot * .020 * x * x


def corner(y):
    return .042 + .030 * smooth(.75, 1.0, y) - .064 * smooth(1.45, 1.89, y) + .010 * smooth(-1.36, -1.6, y) - .026 * smooth(-1.8, -2.02, y)


AHEAD = [*np.linspace(-.92, .10, 13), *np.linspace(.15, .90, 34), *np.linspace(.96, 1.62, 12), *np.linspace(1.66, FRONT, 18)]
STATIONS = [*np.linspace(REAR, -1.96, 9), *np.linspace(-1.90, -1.52, 8), *np.linspace(-1.48, -.97, 26), *AHEAD]
COACH = Coach(STATIONS, LINES, top, corner, [0, .05, .10, .15, .21, .28, .36, .45, .55, .66, .77, .89, 1], warp, .010, .012)

# Its front edge leans forward and lies behind the end of the bumper.
ARCH_F = smooth_line([(1.660, .222), (1.600, .290), (1.573, .345), (1.546, .440), (1.506, .538), (1.420, .592), (1.300, .611), (1.150, .602), (1.040, .572), (.977, .487), (.912, .351), (.902, .222)], 3)
ARCH_B = smooth_line([(-.898, .222), (-.904, .335), (-.930, .392), (-.998, .446), (-1.10, .474), (-1.242, .483), (-1.360, .476), (-1.460, .450), (-1.512, .400), (-1.526, .330), (-1.530, .222)], 3)
DOOR_GLASS = [(.652, .892, .018), (.222, 1.254, .030), (.165, 1.266, .040), (-.228, 1.264, .012), (-.140, .890, .012)]
REAR_GLASS = [(-.214, .892, .012), (-.306, 1.264, .012), (-.824, 1.256, .014), (-1.054, .914, .022), (-1.046, .892, .016)]
SCREEN = mirror_x([(0, 1.290, .5), (.26, 1.288, .3), (.486, 1.274, .025), (.654, .924, .030), (.34, .918, .3), (0, .917, .5)])
BACKLIGHT = mirror_x([(0, 1.276, .5), (.26, 1.275, .3), (.446, 1.268, .030), (.622, .954, .035), (.34, .948, .3), (0, .947, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [DOOR_GLASS, REAR_GLASS], SCREEN, BACKLIGHT, (-1.30, .64, .235, (-.80, .60)), .44, .310, (.030, .020), (None, .007), .012, .025, (.016, .046), (None, PAINT))
CORNER_F = Frame((.66, 1.86, 0), (-1, 1, 0), (-1, -1, 0))
CORNER_B = Frame((.68, -2.0, 0), (-1, -1, 0), (-1, 1, 0))
TURN = [(-.071, .547), (.014, .547), (.014, .686), (-.071, .686)]
PANEL = (.545, .688)   # height of the lamps and the grille


def doors(skin, back):
    """Shut lines, window posts, handles and mouldings. back: rear edge of the rear door."""
    front = [(.722, .874), (.752, .800), (.776, .674), (.780, .533), (.740, .345), (.732, .312)]
    post = [(-.178, .872), (-.166, .688), (-.164, .537), (-.168, .334), (-.168, .312)]
    out = lines(skin, SIDE_R, front, post, back, [(.732, .314), (-.880, .314)])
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
    out = both([seam(skin, SIDE_R, [(y, z + .003) for y, z in GAP[::-1]], n=0)])
    for a, b, c, d in ((.112, .425, .988, 1.056), (-.425, -.112, .988, 1.056)):
        s = 1 if a > 0 else -1
        near, far = (a, b) if s > 0 else (b, a)
        out.append(patch("intake", skin, FROM_TOP, rounded([(near + .03 * s, c), (far - .05 * s, c), (far, d), (near + .06 * s, d)], .006), TIRE, .0015, .03))   # TRIM would mirror the sky
        for k in range(3):
            y = c + (k + .5) * (d - c) / 3
            out.append(ribbon(skin, FROM_TOP, [(near + .05 * s, y), (far - .03 * s, y)], .006, PLASTIC, .003))
    return out + wiper(skin, ((.070, .930, .470, .944), (-.600, .930, -.125, .946)), size=.0060)


def edges(coach, skin, drip):
    """The bright rail above the doors."""
    return ribbon(skin, SIDE_R, eaves(coach, smooth_line(drip, 6), .030), .010, RIM, .005, step=.018, crown=.004)


def shade(skin, tail):
    """The shaded underside of the step in the flank: the light of the game does not reach into it."""
    return seam(skin, SIDE_R, [(y, STEP(y) - .005) for y in np.linspace(tail, 1.30, 12)] + [(1.48, .653), (1.77, .632)], .0032, n=0, step=.08)


def front_lip(skin, foot=0):
    """The folded edge of the front arch from the bumper round to the height `foot`."""
    return lip(skin, [p for p in ARCH_F if p[1] > (foot if p[0] < 1.30 else .52)], rise=.016, width=.046)


def shell(parts, panes):
    # The body is hollow behind the grille, or its paint breaks through the bars in the simpler versions.
    skin = CAR.shell(parts, panes, lambda skin: [pocket(skin, FROM_FRONT, box_of(-.374, .374, .552, .682), .025, TRIM)])
    right = doors(skin, [(-1.158, .874), (-1.150, .774), (-1.131, .695), (-1.080, .520)])
    right += [patch("quarter", skin, SIDE_R, [(-1.066, .878), (-1.116, .878), (-.850, 1.284), (-.836, 1.262)], TRIM, .002, .04)]
    right.append(edges(COACH, skin, [(.300, 1.276), (.225, 1.308), (0, 1.322), (-.40, 1.324), (-.80, 1.312), (-1.000, 1.292)]))
    right += moulding(skin, (.975, .790), (.770, -.156), (-.172, -1.078), (-1.090, -1.700))
    right += [front_lip(skin), shade(skin, -1.93)]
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


def under_bonnet(skin):
    """The dark gap between the edge of the bonnet and what lies below it."""
    return ribbon(skin, FROM_FRONT, [(x, PANEL[1] + .0015) for x in np.linspace(-.690, .690, 31)], .006, TRIM, .0025)


def face(parts, skin):
    """Lamps that turn around the corners, and a black grille between them."""
    ahead, around = on(skin, FROM_FRONT), on(skin, CORNER_F)
    parts.append(patch("panel", skin, FROM_FRONT, rounded(box_of(-.380, .380, *PANEL), .004), TRIM, .002, .05))
    parts.append(under_bonnet(skin))
    for z in np.linspace(.556, .677, 10):
        parts.append(strip(skin, FROM_FRONT, [(x, z) for x in np.linspace(-.374, .374, 9)], .0055, .012, PLASTIC, .1))
    parts += badges.lozenge(badges.Place(ahead(0, .619, .012), (0, 1, .08)), .060)
    right = [area(ahead, box_of(.383, .627, *PANEL), RIM, .0025, 8, 4), lamp(ahead, .390, .619, .553, .681)]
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
    parts += [badges.marked(1)(tube)([(-.34, -1.48, .285), (-.34, -1.80, .28), (-.36, -1.98, .285), (-.36, -2.06, .268)], .019, PLASTIC, 12)]


def front_beam(p, i, n):
    """A band that stands proud, a groove with a strip in it, and a deep skirt that draws back all around."""
    k = smooth(1.55, 1.90, p.y)
    return [(.545, .078), (.549, .046), (.548, .030), (.541, .008), (.528, 0), (.486, 0), (.478, .004), (.474, .016 + .006 * k), (.470, .012 + .010 * k), (.4505, .013 + .014 * k), (.4475, .016 + .015 * k),
            (.4445, .013 + .017 * k), (.427, .014 + .024 * k), (.4235, .018 + .026 * k), (.419, .015 + .026 * k), (.390, .034 + .012 * k), (.356, .054 + .004 * k), (.322, .080), (.288, .106),
            (.268, .118 + .016 * k), (.254, .136 + .045 * k), (.262, .200 + .050 * k), (.470, .105)]


def slanted(beam):
    """The ends of the front bumper lean forward along the wheel arches."""
    end = Curve((.250, 1.610), (.300, 1.585), (.350, 1.558), (.440, 1.532), (.530, 1.490))
    for v in beam.data.vertices:
        if v.co.y < 1.86:
            v.co.y = 1.86 - (1.86 - v.co.y) * (1.86 - end(v.co.z)) / .370
    return beam


def rear_beam(p, i, n):
    k = smooth(-1.80, -2.06, p.y)
    t = .546 + .034 * smooth(-1.70, -1.95, p.y)
    return [(t - .004, .070), (t + .002, .016), (t - .005, .003), (t - .015, 0), (.514, 0), (.511, .003), (.503, .003), (.500, 0), (.480, .002), (.440, .010 + .022 * k), (.385, .012 + .060 * k), (.352, .020 + .080 * k), (.345, .07 + .08 * k), (.355, .10 + .08 * k)]


BEAM_F = [(.757, 1.490), (.763, 1.640), (.756, 1.770), (.735, 1.852), (.686, 1.912), (.590, 1.955), (.320, 1.980), (0, 1.987)]
INSIDE_F = [(.657, 1.490), (.664, 1.620), (.652, 1.712), (.628, 1.765), (.585, 1.808), (.510, 1.846), (.300, 1.878), (0, 1.886)]
BEAM_B = [(.750, -1.700), (.756, -1.850), (.750, -1.985), (.716, -2.062), (.620, -2.098), (.360, -2.118), (0, -2.126)]


def bumper(front, level=None, half=None, prof=None, line=RIM):
    if front:
        keep = {None: range(23), "far": (0, 4, 5, 14, 18, 21), "tiny": (0, 4, 14, 19, 21)}[level]
        path, inner = ([line_[i] for i in {None: range(8), "far": (0, 2, 4, 5, 7), "tiny": (0, 3, 5, 7)}[level]] for line_ in (BEAM_F, INSIDE_F))
        n = 0 if level else 4
        # Dark joints beside the strip; the bright ones run along the top as well.
        bands = {**dict.fromkeys((7, 9, 10, 12, 13), TRIM), **({1: line, 8: line} if line == RIM else {})}
        return slanted(wrap(plan(path, n), lambda p, i, n: [front_beam(p, i, n)[j] for j in keep], PLASTIC, bands=None if level else bands, inner=plan(inner, n)))
    half, prof = half or BEAM_B, prof or rear_beam
    if level:
        half = [half[i] for i in ((0, 2, 4, 6) if level == "far" else (0, 3, 6))]
        full, keep = prof, (0, 2, 4, 8, 10, 11) if level == "far" else (0, 2, 4, 9, 11)
        prof = lambda p, i, n: [full(p, i, n)[j] for j in keep]
    return wrap(plan(half, 0 if level else 4), prof, PLASTIC, bands=None if level else {5: line})


def nose_parts():
    """What lies behind the bumper in front."""
    return [box((0, 1.64, .36), (1.10, .34, .10), TRIM, .012, 1)]


def intake(beam):
    """The wide opening low in the front bumper: open in the middle, closed at both ends, with bars all along."""
    skin = Skin(beam)
    out = [patch("intake", skin, FROM_FRONT, box_of(-.405, .405, .291, .354), TRIM, .0012, .06)]
    out += [strip(skin, FROM_FRONT, [(x, z) for x in np.linspace(-.612, .612, 13)], .0045, .006, PLASTIC, .1) for z in (.290, .311, .333, .355)]
    return out + [ribbon(skin, FROM_FRONT, [(x, .291), (x, .322), (x, .354)], .0045, PLASTIC if abs(x) < .42 else TRIM, .004, step=.05) for x in np.linspace(-.606, .606, 14)]


def bumpers(parts):
    beam = bumper(True)
    parts += [beam, bumper(False)] + intake(beam) + nose_parts() + [box((0, -1.86, .385), (1.20, .26, .05), TRIM, .012, 1)]
    parts += number_plate(Vector((0, 1.972, .417)), False, TRIM, PLATE, (.480, .100), label=PLATE_TEXT)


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


def mirrors():
    return door_mirror((.828, .580, .930), (.172, .062, .112), TRIM, (.708, .572, .888), bevel=.012)


def mirror_box():
    return box((.828, .580, .930), (.172, .062, .110), TRIM)


def raised(*objs):
    """Lifts what is finished to the height at which it stands on its wheels."""
    for o in objs:
        o.data.transform(o.matrix_world.inverted() @ Matrix.Translation((0, 0, RIDE)) @ o.matrix_world)
    return objs


def light_front(hull, level):
    """Lamps, grille and flank lines of the light versions: (both sides, middle)."""
    right = [decal(hull, FROM_FRONT, box_of(.386, .624, .549, .684), LAMP, .005), decal(hull, CORNER_F, TURN, AMBER, .005)]
    if level == "far":
        right += [decal(hull, SIDE_R, [(b, STRIP(b) - .013), (a, STRIP(a) - .013), (a, STRIP(a) + .013), (b, STRIP(b) + .013)], TRIM, .004) for a, b in ((.97, -.16), (-.16, -1.68))]
        right += [decal(hull, SIDE_R, [(-.160, .880), (-.250, 1.268), (-.290, 1.268), (-.200, .880)], TRIM, .004), mirror_box()]
    return right, [decal(hull, FROM_FRONT, box_of(-.380, .380, .546, .687), TRIM, .004)]


def traffic(level):
    if level == "far":
        stations = [REAR, -2.02, -1.75, -1.47, -1.40, -1.04, -.94, -.10, .20, .30, .50, .74, .84, 1.24, 1.62, 1.82, FRONT]
    else:
        stations = [REAR, -2.0, -1.44, -1.02, -.90, .10, .28, .80, 1.30, 1.80, FRONT]
    parts, hull = CAR.light(level, stations)
    right, middle = light_front(hull, level)
    parts += middle + [decal(hull, FROM_BACK, box_of(-.24, .24, .624, .728), TRIM, .004)]
    right += [decal(hull, FROM_BACK, box_of(.372, .692, .584, .695), TAIL, .005), decal(hull, FROM_BACK, box_of(.372, .500, .695, .756), REFLECTOR, .005), decal(hull, FROM_BACK, box_of(.500, .692, .695, .756), AMBER, .005)]
    parts += both(right)
    return list(raised(*parts, bumper(True, level), bumper(False, level), box((0, 1.972, .417), (.48, .012, .100), TRIM), box((0, -1.995, .862), (1.30, .075, .052), TRIM)))


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    CAR.beside_wheels(parts)
    parts += mirrors()
    body, glass, wheels = done(parts, panes, wheel())
    return *raised(body, glass), wheels


if __name__ == "__main__":
    run(Spec("renault9", AXLE, RADIUS, .156, TRACK, .187, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False), build)
