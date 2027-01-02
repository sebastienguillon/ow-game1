"""Peugeot 504 GL, the saloon of 1978. Run as in carkit.py.

Measured in ten photos at once (both sides, front and rear straight on, all four quarters and one from above); the wheelbase gives the scale. What makes the
shape: a long bonnet that falls towards a pointed nose, with two valleys running down it to the corners of the grille; big slanting lamps with the flashers
below; one sharp fold along the whole side; bright frames round the windows and a vent in the broad rear pillar, which flows into the wing;
and a boot lid that breaks halfway and falls to a crisp edge over an upright tail.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
import taxi as cab
from family import *

AXLE, TRACK, RADIUS = 1.37, (.710, .680), .306
SEAT_AT = (.360, -.120, .470)
FRONT, REAR = 2.064, -2.340
PLATE_TEXT = "427 CGP 75"
# Four lines across the car: the edges of the bright frames of both screens, at the middle of the car. The stations bend with them (see `swept`).
HEAD, FOOT, CROWN, SHELF = .365, .823, -1.252, -1.634
NOSE, STERN = 1.55, -1.86    # from here on the stations are swept back (or forward) towards the ends
ROOF = Curve((CROWN, 1.345), (-1.20, 1.366), (-1.12, 1.384), (-1.0, 1.403), (-.85, 1.421), (-.65, 1.434), (-.43, 1.440), (-.25, 1.440), (-.05, 1.436), (.10, 1.428), (.20, 1.417), (.30, 1.399), (HEAD, 1.378))
CROWNING = Curve((CROWN, .100), (-1.0, .080), (-.70, .066), (-.20, .066), (.10, .085), (.25, .120), (HEAD, .150))
# The bonnet, by the distance behind the front edge: heights along the middle, along the valleys and beside the lid, and where the last two lie.
MIDDLE = Curve((0, .738), (.012, .753), (.035, .770), (.075, .790), (.12, .805), (.20, .826), (.31, .852), (.46, .881), (.66, .908), (.86, .929), (1.06, .943), (1.16, .949), (1.25, .954))
VALLEY = Curve((0, .725), (.010, .742), (.030, .763), (.075, .790), (.10, .799), (.22, .832), (.30, .848), (.37, .860), (.51, .877), (.69, .893), (.90, .911), (1.1, .922), (1.25, .930))
BESIDE = Curve((0, .757), (.012, .778), (.040, .797), (.080, .809), (.12, .819), (.16, .829), (.26, .850), (.40, .868), (.54, .885), (.67, .896), (.80, .904), (.92, .909), (1.03, .913), (1.35, .925))
VALLEY_X = Curve((0, .411), (.095, .430), (.21, .449), (.30, .463), (.43, .485), (.51, .500), (.69, .533), (1.1, .560))
JOINT_X = Curve((0, .610), (.10, .618), (.156, .625), (.256, .632), (.40, .640), (.54, .648), (.67, .654), (.80, .662), (.92, .667), (1.03, .673), (1.31, .680))
# The boot by the distance from its rear edge: along the middle and beside the lid. It breaks at .42.
LID = Curve((0, .797), (.018, .810), (.065, .832), (.163, .867), (.288, .905), (.38, .932), (.42, .942), (.46, .949), (.53, .959), (.60, .970), (.66, .984), (.706, 1.010))
LID_SIDE = Curve((0, .774), (.018, .786), (.117, .822), (.242, .870), (.33, .902), (.377, .917), (.42, .925), (.462, .930), (.542, .936), (.587, .938), (.66, .945))
# Half width at the fold along the side, and where the flank ends under the windows and on the wings. The fold lies level.
WIDTH = Curve((-2.255, .730), (-2.24, .739), (-2.2, .752), (-2.14, .765), (-2.0, .783), (-1.88, .794), (-1.72, .803), (-1.6, .8085), (-1.2, .8175), (-.8, .831), (-.3, .843), (.3, .848), (.9, .846), (1.2, .842), (1.4, .835), (1.6, .816), (1.7, .799),
              (1.8, .779), (1.9, .750), (1.95, .728))
WAIST = Curve((-2.27, .686), (-2.2, .690), (-2.1, .693), (-2.0, .696), (-1.8, .706), (-1.6, .716), (-1.28, .7255), (-.3, .738), (.3, .748), (.69, .756), (1.0, .752), (1.3, .742), (1.5, .731), (1.7, .714), (1.85, .700), (1.95, .686))
BELT = Curve((-2.29, .752), (-2.2, .794), (-2.1, .836), (-2.0, .870), (-1.85, .902), (-1.6, .926), (-1.28, .9365), (-.3, .937), (.30, .927), (.69, .907), (1.0, .893), (1.2, .880), (1.4, .861), (1.6, .836), (1.8, .802), (1.9, .779), (1.97, .752))
FOLD = .685
SIDE = Curve((.70, .800), (.90, .7475), (.937, .737), (1.05, .703), (1.2, .655), (1.30, .620), (1.347, .603), (1.42, .572), (1.5, .530))
UNDER = Curve((-2.24, .425), (-2.13, .412), (-2.10, .391), (-2.07, .381), (-2.02, .366), (-1.97, .354), (-1.92, .344), (-1.87, .334), (-1.80, .322), (-1.70, .300), (-1.60, .255), (1.62, .255), (1.70, .300), (1.73, .306), (1.77, .312),
              (1.80, .322), (1.85, .332), (1.95, .340))
LEANING = Curve((0, 0), (.08, .022), (.26, .095), (.51, .310), (.72, .570), (.90, .835), (1, 1))      # share of the way in from the fold (0) to the waist (1)
HANGING = Curve((.253, .098), (.300, .075), (.345, .050), (.385, .032), (.46, .012), (.54, .005), (.62, .0022), (FOLD, 0))


def soft(t, r):
    """max(t, 0) with a rounded corner."""
    return 0 if t < -r else t if t > r else (t + r) ** 2 / (4 * r)


def beak(a):
    """How far the face lies behind its middle: the grille runs back to the lamps, which look straight ahead and turn into the wings."""
    return .083 * (min(a, .411) / .411) ** 2.5 + .003 * smooth(.411, .570, a) + .20 * soft(a - .585, .03) + 1.1 * soft(a - .716, .008)


def lean(x, z):
    """The same at every height: the face hangs back below its upper edge."""
    return beak(abs(x)) + .14 * max(.715 - z, 0) + .16 * max(.560 - z, 0)


def stern(a):
    return .108 * a ** 1.25 + .9 * soft(a - .715, .012)


def tilt(x, z):
    """How far the tail lies ahead of its middle."""
    return stern(abs(x)) + .085 * max(.72 - z, 0) + .10 * max(.50 - z, 0)


def ends(x, y, z):
    """Where a station lies once nose and tail are swept."""
    if y > NOSE:
        return y - (y - NOSE) / (FRONT - NOSE) * lean(x, z)
    return y + (STERN - y) / (STERN - REAR) * tilt(x, z) if y < STERN else y


def swept(x, y):
    """How far the skin lies behind its station beside the screens."""
    a = min(abs(x), .74)
    head, foot, crown, shelf = .290 * a ** 2.2, .340 * a ** 2.3, -.113 * a * a, -.078 * a * a
    if y > FOOT:
        return foot * (1 - smooth(FOOT, 1.40, y))
    if y > HEAD:
        return head + (foot - head) * (y - HEAD) / (FOOT - HEAD)
    if y > CROWN:
        return head * smooth(-.10, HEAD, y) + crown * smooth(-.85, CROWN, y)
    if y > SHELF:
        return crown + (shelf - crown) * (y - CROWN) / (SHELF - CROWN)
    return shelf * (1 - smooth(SHELF, -1.80, y))


def warp(x, y, z):
    return x, ends(x, y, z) - swept(x, y) * smooth(.76, .89, z), z


def BOTTOM(y):
    """The lower edge at a station. It was measured beside the wings, where nose and tail are swept."""
    return UNDER(ends(.70, y, .35))


def true(curve):
    """Half width at a station for the line x(y) that a view from above shows, although the ends of the skin are swept (see `ends`)."""
    def x(y, z):
        w = curve(y, z)
        if y < STERN or y > NOSE:
            for _ in range(14):
                w = (w + curve(ends(w, y, z), z)) / 2
        return w
    return x


FLANK = true(lambda y, z: WIDTH(y))
SHOULDER = true(lambda y, z: WAIST(y))


def down(z):
    """Half width below the fold. The wings hang straighter than the doors."""
    return lambda y: FLANK(y, at(z, y)) - HANGING(at(z, y)) * (1 - .65 * max(smooth(1.0, 1.7, y), smooth(-1.0, -1.7, y)))


def up(t):
    """A line between the fold (t = 0) and the waist (1)."""
    z = lambda y: FOLD + (BELT(ends(.7, y, .8)) - FOLD) * t
    return z, lambda y: FLANK(y, z(y)) + (SHOULDER(y, z(y)) - FLANK(y, z(y))) * LEANING(t)


def side(z):
    """Half width beside the windows."""
    return lambda y: SHOULDER(y, .8) - SIDE(BELT(y)) + SIDE(z)


def rows():
    low = lambda lift, least, share: lambda y: min(max(BOTTOM(y) + lift, least), BOTTOM(y) + (.500 - BOTTOM(y)) * share)      # the lines keep their order where the tail curves up
    out = [Line(z, down(z), n, crease, fine) for z, n, crease, fine in ((BOTTOM, 1, False, False), (low(.040, 0, .25), 1, False, True), (low(.055, .350, .5), 1, False, False), (low(.075, .392, .75), 2, False, False),
                                                                       (.500, 2, False, False), (.600, 2, False, True))]
    out.append(Line(FOLD, lambda y: FLANK(y, FOLD), 1, True))
    out += [Line(*up(t), n, fine=t != .5) for t, n in ((.12, 1), (.30, 1), (.50, 1), (.68, 1), (.86, 1))]
    return out + [Line(*up(1), 2, True), Line(1.06, side(1.06), 2), Line(1.20, side(1.20), 2), Line(1.33, side(1.33), 1), Line(1.46, side(1.46), 1)]


def bonnet(x, e):
    """Height at the distance e behind the front edge: a crowned middle, a valley on each side of it, and level from the edge of the lid to the crest of the wing."""
    a = abs(x)
    v, j = VALLEY_X(e), JOINT_X(e)
    if a < v:
        return MIDDLE(e) + (VALLEY(e) - MIDDLE(e)) * (a / v) ** 2.4
    return VALLEY(e) + (BESIDE(e) - VALLEY(e)) * smooth(0, 1, (a - v) / (j - v)) ** .85 if a < j else BESIDE(e) - 1.0 * soft(a - j - .040, .02) ** 2


def boot(x, y):
    """Height at the true place y. The pillar runs out in a low ridge beside the lid."""
    a = abs(x)
    middle, beside = LID(y - REAR), LID_SIDE(y - REAR - .046)
    ridge = .003 + float(np.interp(y, [-2.1, -1.95, -1.815, -1.71, -1.635, -1.60], [0, .001, .005, .010, .015, .016]))
    return middle + (beside - middle) * min(a / .62, 1.12) ** 2 + ridge * smooth(.600, .690, a)


def top(x, y):
    a = x * x
    place = ends(x, y, .75) - swept(x, y)
    if y < SHELF:
        return boot(x, place) + (pillar(x, SHELF) - boot(x, SHELF - swept(x, SHELF))) * smooth(-1.735, SHELF, y)
    if y < CROWN:
        return pillar(x, y)
    if y <= HEAD:
        return ROOF(y) - CROWNING(y) * a
    screen = lambda t: .954 + (1.378 - .954) * t - (.070 + (.150 - .070) * t) * a
    if y < FOOT:
        return screen((y - FOOT) / (HEAD - FOOT))
    behind_edge = lambda p: FRONT - beak(abs(x)) - p
    return bonnet(x, behind_edge(place)) + (screen(0) - bonnet(x, behind_edge(FOOT - swept(x, FOOT)))) * (1 - smooth(FOOT, .97, y))


def pillar(x, y):
    """The slope with the rear window and the pillars beside it."""
    t, a = (y - SHELF) / (CROWN - SHELF), x * x
    return 1.010 + (1.345 - 1.010) * t - (.078 + (.100 - .078) * t) * a + .016 * smooth(.600, .690, abs(x)) * smooth(.45, 0, t)


CORNER = Curve((REAR, .044), (-2.28, .044), (-2.15, .036), (-2.0, .034), (-1.70, .036), (SHELF, .026), (-1.30, .034), (CROWN, .040), (-1.0, .062), (-.2, .066), (.12, .050), (.30, .026), (HEAD, .020), (.45, .016), (FOOT, .018), (1.0, .034), (1.5, .042),
               (1.85, .040), (2.0, .026), (FRONT, .012))


def across(y):
    """Columns of the top. On the bonnet some of them follow the valley and the edge of the lid, on the boot its edge."""
    if SHELF <= y <= FOOT:
        return [0, .025, .05, .08, .12, .16, .20, .24, .32, .45, .62, .81, 1]
    x = COACH.flank(y)
    wide = x(COACH.edge(y, x)) - CORNER(y)
    if y > FOOT:
        e = FRONT - beak(.5) - ends(.5, y, .75)
        v, j = VALLEY_X(e), JOINT_X(e)
        marks = (j + .030, j + .002, (2 * j + v) / 3, (j + 2 * v) / 3, v + .016, v, v - .016, v * .86, v * .66, v * .44, v * .22)
    else:
        marks = (.668, .652, .638, .622, .600, .560, .48, .39, .29, .19, .09)
    return [0, *(max(1 - a / wide, .014 * (i + 1)) for i, a in enumerate(marks)), 1]


STATIONS = [*np.linspace(REAR, -2.24, 8), *np.linspace(-2.20, -1.98, 6), -1.955, -1.93, -1.905, *np.linspace(-1.87, -1.66, 11), SHELF, *np.linspace(-1.60, -1.28, 13), CROWN, -1.235, -1.21, -1.17, -1.12, *np.linspace(-1.06, .10, 24), .15, .20,
            .25, .295, .335, HEAD, *np.linspace(.40, .79, 16), FOOT, .84, .865, .90, .94, *np.linspace(.985, 1.60, 22), *np.linspace(1.64, 1.90, 10), *np.linspace(1.925, FRONT, 13)]
COACH = Coach(STATIONS, rows(), top, CORNER, across, warp, .010, .008)
COACH.valley = "deep"
COACH.cols = {None: ([.2, .4, .56, .69, .79, .86, .90, .93, .955, .98, 1], [.2, .38, .52, .58, .64, .74, .84, .91, .95, .98, 1]), "far": ([.6, .90, 1], [.57, .82, 1]), "tiny": ([.90, 1], [.57, 1])}

ARCH_F = smooth_line([(1.714, .24), (1.710, .338), (1.706, .395), (1.697, .460), (1.674, .534), (1.632, .607), (1.582, .656), (1.515, .690), (1.440, .7085), (1.365, .7115), (1.273, .7035), (1.189, .676), (1.122, .635), (1.055, .573), (1.004, .516),
                      (.962, .451), (.935, .391), (.915, .320), (.890, .24)], 3)
ARCH_B = smooth_line([(-.905, .24), (-.960, .315), (-.990, .385), (-1.016, .443), (-1.046, .491), (-1.091, .537), (-1.139, .565), (-1.180, .578), (-1.250, .588), (-1.338, .591), (-1.432, .587), (-1.511, .577), (-1.574, .558), (-1.628, .530),
                      (-1.675, .490), (-1.713, .443), (-1.738, .399), (-1.757, .355), (-1.775, .24)], 3)
# The outer edges of the bright window frames, from the lower front corner on.
DOOR = [(.598, .928, .010), (.454, 1.086, .3), (.300, 1.262, .040), (.250, 1.308, .050), (.184, 1.323, .10), (-.006, 1.337, .3), (-.200, 1.3425, .3), (-.345, 1.343, .022), (-.322, 1.170, .5), (-.281, .938, .006)]
BACK_DOOR = [(-.345, .938, .006), (-.362, 1.127, .5), (-.383, 1.340, .022), (-.480, 1.338, .3), (-.667, 1.326, .3), (-.854, 1.311, .10), (-.940, 1.290, .05), (-1.040, 1.212, .2), (-1.165, 1.078, .3), (-1.252, .976, .05), (-1.272, .938, .010)]


def outline(line, d):
    """A closed outline (points with their radius), moved inwards by d."""
    pts = [Vector(p[:2]) for p in line]
    n, out = len(pts), []
    turn = 1 if sum(a.cross(b) for a, b in zip(pts, pts[1:] + pts[:1])) > 0 else -1
    for i, p in enumerate(pts):
        s, t = (p - pts[i - 1]).normalized(), (pts[(i + 1) % n] - p).normalized()
        a, b = Vector((-s.y, s.x)) * turn, Vector((-t.y, t.x)) * turn
        q = (a + b).normalized()
        out.append((*(p + q * (d / max(q.dot(b), .3))), max(line[i][2] - d * .3, .004)))
    return out


BAR = (.957, -.914, 1.282, -.918)     # the bright bar before the small window: z and y of its foot, z and y of its top
GLASS_F, GLASS_B = outline(DOOR, .030), outline(BACK_DOOR[:-2] + [(-1.284, .938, .030)], .030)


def beyond(ring, y, way):
    """The part of a closed outline ahead of y (way = 1) or behind it (-1)."""
    out = []
    for p, q in zip(ring, ring[1:] + ring[:1]):
        a, b = (p[0] - y) * way, (q[0] - y) * way
        if a > 0:
            out.append(p)
        if (a > 0) != (b > 0):
            out.append((y, p[1] + (q[1] - p[1]) * a / (a - b), .004))
    return out


MAIN, SMALL = beyond(GLASS_B, -.902, 1), beyond(GLASS_B, -.930, -1)     # the rear side window, cut in two by the bar
SIDE_GLASS = [GLASS_F, MAIN, SMALL]
SCREEN = mirror_x([(0, 1.357, .5), (.30, 1.345, .3), (.525, 1.313, .050), (.602, 1.150, .5), (.650, .963, .045), (.40, .970, .3), (0, .981, .5)])
SCREEN_FRAME = mirror_x([(0, 1.372, .5), (.30, 1.3605, .3), (.546, 1.327, .055), (.620, 1.150, .5), (.678, .946, .055), (.40, .9525, .3), (0, .9635, .5)])
BACKLIGHT = mirror_x([(0, 1.324, .5), (.28, 1.315, .3), (.505, 1.296, .040), (.572, 1.180, .5), (.625, 1.006, .055), (.34, 1.030, .3), (0, 1.0365, .5)])
BACKLIGHT_FRAME = mirror_x([(0, 1.340, .5), (.28, 1.331, .3), (.523, 1.312, .045), (.592, 1.180, .5), (.650, .989, .065), (.34, 1.0145, .3), (0, 1.0215, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), SIDE_GLASS, SCREEN, BACKLIGHT, (-1.46, .74, .27, (-.84, .60)), .455, .345, (.014, 0), (None, None), .010, .02, lips=(None, None), rubber=TIRE)
LEFT = Frame((-1.2, 0, 0), (0, 1, 0), (1, 0, 0))
CORNER_B = Frame((.80, -2.40, 0), (1, 1, 0), (-1, 1, 0))


def ahead(x, z, d):
    """A point on the face, d in front of it."""
    return Vector((x, FRONT - lean(x, z) + d, z))


def astern(x, z, d):
    return Vector((x, REAR + tilt(x, z) - d, z))


def ring_of(line, material, width, proud, frame_point, crown=.003):
    """A bright frame along a closed line on the face or the tail, with a rounded back."""
    n, rows_ = len(line), []
    for i, p in enumerate(line):
        t = (Vector(line[(i + 1) % n]) - Vector(line[i - 1])).normalized()
        q = Vector((t.y, -t.x)) * width / 2
        p = Vector(p[:2])
        rows_.append([frame_point(*(p + q * u), d) for u, d in ((-1, -.004), (-1, proud), (0, proud + crown), (1, proud), (1, -.004))])
    look = Vector(frame_point(*line[0][:2], 0)) - Vector(frame_point(*line[0][:2], .05))
    return sheet(rows_ + rows_[:1], material, look)


def shell(parts, panes):
    cave = mirror_x([(0, .738), (.30, .732), (.412, .728), (.550, .7430), (.640, .7480), (.688, .7470), (.708, .7200), (.709, .560), (.404, .560), (.380, .542), (0, .554)])
    under = [(.402, .553), (.700, .553), (.700, .520), (.655, .484), (.398, .484)]
    recess = rounded(mirror_x([(0, .7215), (.306, .7185), (.300, .562), (0, .560)]), .030, 4)

    def more(skin):
        return [pocket(skin, FROM_FRONT, cave, .072, TIRE, .05, lift=.02), pocket(skin, FROM_BACK, recess, .022, TIRE, .05, lift=.01),
                *both([pocket(skin, FROM_FRONT, under, .014, TRIM, .05, lift=.02), pocket(skin, FROM_BACK, [(.500, .562), (.670, .566), (.692, .640), (.683, .728), (.650, .750), (.500, .752)], .012, TRIM, .05, lift=.02)])]
    skin = CAR.shell(parts, panes, more)
    right = windows(skin) + doors(skin) + [lip(skin, evenly(a, .056), rise=.011, width=.038, step=.08) for a in (ARCH_F, ARCH_B)]     # few, even steps: the edge survives the simplified version
    # Bright strip under the windows and along the sill, over its pressed ribs.
    right.append(ribbon(skin, SIDE_R, [(.603, .9195), (.30, .9285), (-.313, .9395)], .012, RIM, .0045, step=.05, crown=.003))
    right.append(ribbon(skin, SIDE_R, [(-.319, .9395), (-.80, .944), (-1.274, .9455)], .012, RIM, .0045, step=.05, crown=.003))
    right.append(strip(skin, SIDE_R, [(y, .3655 + .006 * (.934 - y)) for y in np.linspace(.934, -.996, 9)], .024, .009, RIM, .10))
    for z in (.275, .297, .319):
        right.append(ribbon(skin, SIDE_R, [(.86, z), (-.89, z)], .008, TRIM, .0016, step=.12))
    parts += both(right) + lids(skin) + flap_(skin)
    # Small amber repeaters behind the front wheels.
    for frame in (SIDE_R, LEFT):
        at_, nor = frame.shoot(skin, (.830, .742))[:2]
        parts += [turned([(-.002, .017), (.004, .016), (.005, .012)], 14, RIM, at_, nor), turned([(.004, .013), (.010, .010), (.013, 0)], 14, AMBER, at_, nor)]
    return skin


def drip(path, section, material):
    """A strip along a line in side view, on the flank carried on without its rounded upper edge: a drip rail stays level with the door where the pillar turns away under it.
    section: how far outside the line, how far out from the flank."""
    out, n = [], len(path)
    for i, p in enumerate(path):
        t = (Vector(path[min(i + 1, n - 1)][:2]) - Vector(path[max(i - 1, 0)][:2])).normalized()
        x = side(p[1])
        k = min(1, .25 + min(i, n - 1 - i) / 4)     # it runs out at both ends
        place = [(p[0] + t.y * u, p[1] - t.x * u, d * k if d > 0 else d) for u, d in section]
        out.append([Vector((x(p[0] + .1) + (SIDE(z) - SIDE(p[1])) + d * .946, y, z + d * .324)) for y, z, d in place])
    o = sheet(out, material, (-1, 0, 0))
    finish(o, 40)
    return o


def windows(skin):
    out = []
    for line in (DOOR, BACK_DOOR):
        out.append(ribbon(skin, SIDE_R, rounded(outline(line, .0075), .01, 4), .015, RIM, .0050, True, .06, .0035))
        out.append(ribbon(skin, SIDE_R, rounded(outline(line, .0165), .01, 4), .005, TRIM, .0040, True, .06))
        out.append(ribbon(skin, SIDE_R, rounded(outline(line, .0240), .01, 4), .011, RIM, .0036, True, .06))
    out.append(ribbon(skin, SIDE_R, [(-.916, .952), (-.917, 1.284)], .025, RIM, .0036, step=.05, crown=.003))
    # A bright drip rail over a black hollow, from the foot of the windscreen pillar over the doors and down behind them.
    rail_ = smooth_line([(.612, .917), (.525, 1.024), (.415, 1.157), (.305, 1.285), (.245, 1.334), (.180, 1.350), (0, 1.3595), (-.19, 1.3645), (-.38, 1.3590), (-.66, 1.3435), (-.84, 1.3310), (-.915, 1.3170), (-.965, 1.2920), (-1.035, 1.2390),
                         (-1.115, 1.1600), (-1.195, 1.0780), (-1.268, .9990), (-1.287, .9700), (-1.291, .9400)], 2)
    out += [drip(rail_, [(-.0170, .0020), (-.0100, .0026), (-.0030, .0020)], TIRE), drip(rail_, [(-.0050, -.002), (-.0050, .0080), (-.0015, .0108), (.0025, .0102), (.0046, .0078)], RIM), drip(rail_, [(.0046, .0078), (.0052, -.016)], TIRE)]
    # The slanting vent in the rear pillar.
    grid = [(-1.314, 1.0450), (-1.256, 1.0450), (-1.030, 1.2700), (-1.088, 1.2700)]
    out += [patch("vent", skin, SIDE_R, rounded(grid, .006, 3), TIRE, .0025, .03), ribbon(skin, SIDE_R, rounded(grid, .006, 3), .0055, TRIM, .0060, True, .04, .002)]
    for t in np.linspace(.055, .945, 17):
        a, b = [Vector(grid[i]).lerp(Vector(grid[3 - i]), t) for i in (0, 1)]
        out.append(ribbon(skin, SIDE_R, [a.lerp(b, .08), a.lerp(b, .92)], .0055, PLASTIC, .0055, step=.05))
    return out


def doors(skin):
    front = [(.669, .908), (.676, .865), (.688, .800), (.699, .730), (.707, .663), (.709, .600), (.703, .520), (.694, .452), (.686, .384)]
    post = [(-.316, .934), (-.309, .900), (-.300, .820), (-.292, .740), (-.288, .660), (-.288, .600), (-.293, .500), (-.301, .440), (-.308, .386)]
    back = [(-1.284, .934), (-1.278, .908), (-1.266, .865), (-1.250, .812), (-1.231, .750), (-1.211, .690), (-1.190, .620), (-1.177, .578)]
    out = lines(skin, SIDE_R, front, post, back, width=.005) + [seam(skin, SIDE_R, [(.932, .3795), (-.994, .3905)], .005, n=0)]
    # Flush handles: a bright lid with a turned edge, over a hollow pressed in the door.
    for y, z in ((-.156, .852), (-1.110, .863)):
        cup = rounded([(y - .068, z - .046, .022), (y + .068, z - .046, .022), (y + .078, z - .004, .006), (y - .078, z - .004, .006)], .02, 3)
        out += [patch("cup", skin, SIDE_R, cup, PAINT, .0008, .03), ribbon(skin, SIDE_R, [(y - .066, z - .0165), (y + .066, z - .0165)], .010, TRIM, .0024, step=.04)]
        at_, nor = SIDE_R.shoot(skin, (y, z))[:2]
        lean_ = (0, math.atan2(nor.z, nor.x), 0)
        out += [box(at_ + nor * .0075, (.015, .160, .025), RIM, .005, 2, rot=lean_), box(at_ + nor * .0160, (.003, .146, .006), RIM, .001, 1, rot=lean_)]
    out.append(lock(skin, -.206, .749, .012))
    return out


def lids(skin):
    """The joints of bonnet, cowl, nose and boot lid, and the slots that let air into the cabin."""
    side_ = [(.6655, .946), (.6655, 1.06), (.660, 1.18), (.654, 1.31), (.648, 1.44), (.640, 1.58), (.632, 1.72), (.626, 1.82), (.621, 1.853), (.606, 1.874), (.575, 1.885), (.500, 1.894), (.435, 1.899)]
    out = both([ribbon(skin, FROM_TOP, smooth_line(side_, 4), .0052, TRIM, .0020, step=.016), ribbon(skin, FROM_TOP, [(.6665, .946), (.672, .85), (.676, .757)], .0042, TRIM, .0016, step=.016),
                ribbon(skin, FROM_TOP, [(.571, 1.888), (.571, 1.925), (.571, 1.958), (.5705, 1.972)], .0040, TRIM, .0016, step=.012)])
    front = [(-.435, 1.899), (-.415, 1.9005), (-.33, 1.915), (-.24, 1.929), (-.12, 1.940), (0, 1.9435)]
    out.append(ribbon(skin, FROM_TOP, front + [(-x, y) for x, y in front[-2::-1]], .0052, TRIM, .0020, step=.016))
    out.append(ribbon(skin, FROM_TOP, [(x, 1.006 - .133 * x * x) for x in np.linspace(-.6655, .6655, 41)], .0060, TRIM, .0020, step=.02))
    out.append(ribbon(skin, FROM_TOP, [(x, .902 - .315 * x * x) for x in np.linspace(-.676, .676, 41)], .0040, TRIM, .0016, step=.02))
    for y0, y1 in ((.921, .944), (.950, .973)):
        for x in np.linspace(-.400, .400, 75):
            if min(abs(abs(x) - .20), abs(x)) > .004:
                bow = .20 * x * x
                out.append(ribbon(skin, FROM_TOP, [(x, y0 - bow), (x, y1 - bow)], .0048, TIRE, .0018, step=.03))
    lid = [(.6105, -2.274), (.614, -2.175), (.619, -2.05), (.6245, -1.915), (.6200, -1.830), (.6130, -1.755), (.604, -1.728), (.580, -1.7135), (.540, -1.7115), (.459, -1.7150), (.286, -1.7235), (0, -1.7330)]
    path = smooth_line(lid, 4)
    out += both([ribbon(skin, FROM_TOP, path, .0055, TRIM, .0020, step=.016)])
    out += both([seam(skin, FROM_BACK, [(.6105, .782), (.6085, .7625)], .0050, n=0)])
    out.append(ribbon(skin, FROM_BACK, [(x, .7795 - .049 * x * x) for x in np.linspace(-.609, .609, 41)], .0060, TRIM, .0018, step=.03))
    return out


def flap_(skin):
    """The fuel flap with its finger hole, on the left only."""
    line = rounded([(-1.750, .820, .018), (-1.900, .812, .030), (-1.898, .710, .022), (-1.748, .714, .018)], .02, 4)
    return [ribbon(skin, LEFT, line, .0048, TRIM, .0014, True, .02), patch("cup", skin, LEFT, rounded([(-1.862, .762), (-1.893, .772), (-1.893, .752)], .004), TIRE, .0016, .02)]


HEADLAMP = [(.402, .5745), (.703, .5745), (.702, .7450), (.4135, .7160)]
FLASHER = [(.403, .4905), (.655, .4930), (.694, .5200), (.698, .5480), (.4055, .5480)]
SLATS = np.linspace(.543, .705, 9)


def across_grille(z):
    """Half the width of the grille."""
    return .3835 + (z - .548) * .170


def grate(x, z, d):
    """A point on the slats, which lie 3 cm inside the nose in the middle and come up to the lamps at the ends."""
    return Vector((x, 2.021 + .18 * (z - .65) - .043 * (x / .4) ** 2 + d, z))


def face(parts, skin):
    # Black slats, two of them with a bright line, broken by the lion.
    for i, z in enumerate(SLATS):
        w = across_grille(z) - .003
        parts.append(sheet([[grate(u * w, z + h, d) for u in np.linspace(-1, 1, 15)] for h, d in ((.0060, -.026), (.0052, -.003), (.0015, 0), (-.0040, -.004), (-.0055, -.026))], TIRE, (0, -1, 0)))
        if i in (2, 6):
            for s in SIDES:
                parts.append(sheet([[grate(s * u, z + h, d) for u in np.linspace(.052 if i == 6 else .044, w, 11)] for h, d in ((.0062, -.010), (.0054, .0022), (.0012, .0034), (-.0008, -.003))], RIM, (0, -1, 0)))
    parts += badges.lion(badges.Place(grate(0, .628, .003), (0, 1, -.18)), .118, TIRE, RIM, .005, .028)
    # Headlamps with a slanting inner edge and a rounded outer corner, in a thin bright frame; the flashers hang below in frames of their own.
    lens = quad_lens(lambda u, v, d: ahead(u, v, d - .010), [(.4075, .5805), (.697, .5805), (.6945, .7385), (.4185, .7105)], LAMP, .012, 28, 5, 8)
    frost(lens, 5)
    around = rounded([(*HEADLAMP[0], .008), (*HEADLAMP[1], .014), (*HEADLAMP[2], .030), (*HEADLAMP[3], .008)], .01, 4)
    right = [lens, backing(ahead, [(.4075, .5805), (.697, .5805), (.6945, .7385), (.4185, .7105)], LAMP, -.013), ring_of(resample(around, .03), RIM, .011, -.0040, ahead)]
    clear = quad_lens(lambda u, v, d: ahead(u, v, d - .004), [(.4095, .4970), (.5000, .4970), (.5000, .5420), (.4110, .5420)], REFLECTOR, .005, 6, 6, 8)
    amber = quad_lens(lambda u, v, d: ahead(u, v, d - .004), [(.5015, .4970), (.6530, .4985), (.6915, .5420), (.5015, .5420)], AMBER, .005, 10, 6, 8)
    frost(clear, 6, 0)
    line = rounded([(*FLASHER[0], .005), (*FLASHER[1], .020), (*FLASHER[2], .012), (*FLASHER[3], .005), (*FLASHER[4], .005)], .01, 4)
    right += [amber, clear, backing(ahead, [(.4095, .4970), (.5000, .4970), (.5000, .5420), (.4110, .5420)], REFLECTOR, -.007), ring_of(resample(line, .03), RIM, .0075, .0010, ahead)]
    parts += both(right)
    # The number of the model stands on the nose, over the lion.
    parts += badges.shadowed(badges.spot(skin, FROM_TOP, (0, 1.988), True, .001), "504", .033, .168, CHROME, .06, slant=.22)


def rear(parts, skin, taxi=False):
    # Lamps in broad bright frames: amber and clear over red. The outer upper corner is round, the inner edge hollow.
    outer = rounded([(.492, .5535, .010), (.660, .5570, .018), (.6900, .5900, .05), (.7070, .6550, .08), (.7010, .7180, .05), (.6700, .7520, .040), (.6100, .7600, .08), (.4895, .7610, .010), (.4960, .6600, .30)], .02, 4)
    inner = rounded([(.5105, .5760, .006), (.6520, .5765, .012), (.6700, .6050, .04), (.6830, .6550, .07), (.6780, .7050, .04), (.6520, .7340, .035), (.6050, .7390, .06), (.5080, .7395, .008), (.5125, .6600, .30)], .02, 4)
    n = 52
    outer, inner = even_ring(outer, n), even_ring(inner, n)
    frame = sheet([[astern(*a, -.004), astern(*a, .0050), astern(*(a.lerp(b, .25)), .0085), astern(*(a.lerp(b, .85)), .0040), astern(*b, -.004)] for a, b in zip(outer + outer[:1], inner + inner[:1])], RIM, (0, 1, 0))
    right = [frame]
    for material, area_ in ((AMBER, (.5755, .70, .6475, .80)), (REFLECTOR, (.40, .5735, .6475, .80)), (TAIL, (.40, .70, .50, .6455))):
        right.append(lens_of(inner, area_, material))
    right.append(backing(astern, [(.5130, .6475), (.5735, .6475), (.5735, .7385), (.5090, .7385)], REFLECTOR, -.001))
    parts += both(right)
    # The number plate lies in a hollow with a bright border and a lid over its lamp.
    border = rounded(mirror_x([(0, .7205), (.3065, .7170, .030), (.2990, .5615, .030), (0, .5595)]), .030, 4)
    parts.append(ring_of(resample(border, .03), RIM, .0065, .0010, astern, .002))
    parts += number_plate(Vector((0, REAR + tilt(0, .637) + .012, .637)), True, TRIM, PLATE, (.545, .124), label=PLATE_TEXT)
    parts.append(sheet([[astern(x, z - .002, d) for x in np.linspace(-.215, .215, 13)] for z, d in ((.7240, .001), (.7225, .011), (.7175, .013), (.7135, .004))], CHROME, (0, 1, 0)))
    # The lock with its ring, the maker's name on a line, and the trim's initials.
    at_, nor, _ = FROM_BACK.shoot(skin, (0, .7475))
    parts += [turned([(-.002, .0165), (.006, .016), (.008, .012), (.005, .0095)], 20, CHROME, at_, nor), turned([(.004, .0100), (.013, .0085), (.014, 0)], 16, RIM, at_, nor), box(at_ + nor * .015, (.0025, .002, .011), TRIM)]
    place = badges.spot(skin, FROM_TOP, (0, -2.262), True, .001)
    parts += badges.shadowed(place, "PEUGEOT", .0165, .205, CHROME, .05, spacing=1.30)
    line = [(x, -2.279 + .05 * x * x) for x in np.linspace(-.112, .112, 9)]
    parts.append(ribbon(skin, FROM_TOP, line, .0045, CHROME, .0040, step=.03, crown=.002))
    parts += badges.label(badges.spot(skin, FROM_BACK, (-.406, .601), True), .118, .026, "GLD" if taxi else "GL", TIRE, PLATE, .0165, .056, rim=RIM, lift=.0035, bold=.05, slant=.25)
    # Exhaust, on the right.
    parts += [tube([(.420, -1.58, .288), (.500, -1.70, .270), (.530, -2.05, .300), (.553, -2.24, .320), (.570, -2.350, .320)], .0235, TRIM, 14), turned([(0, .0205), (.002, 0)], 14, CABIN, (.570, -2.351, .320), (.05, -1, 0))]


def evenly(line, step):
    """An open line with points about `step` apart."""
    pts = [Vector(p[:2]) for p in line]
    long = np.cumsum([0, *((q - p).length for p, q in zip(pts, pts[1:]))])
    return [Vector([float(np.interp(s, long, [p[k] for p in pts])) for k in (0, 1)]) for s in np.linspace(0, long[-1], round(long[-1] / step) + 1)]


def backing(point, corners, material, d):
    """A plain sheet behind a fluted lens. From 16 m on the frosted flutes are simplified apart from the clear ones, and the dark hollow showed between them."""
    a, b, c, e = [Vector(p) for p in corners]
    return sheet([[point(*a.lerp(b, t).lerp(e.lerp(c, t), v), d) for v in (0, 1)] for t in np.linspace(0, 1, 5)], material, Vector(point(*corners[0], 0)) - Vector(point(*corners[0], .05)))


def even_ring(line, n):
    """n points at even distances along a closed line."""
    pts = [Vector(p[:2]) for p in line]
    long = [0]
    for p, q in zip(pts, pts[1:] + pts[:1]):
        long.append(long[-1] + (q - p).length)
    pts.append(pts[0])
    out, k = [], 0
    for i in range(n):
        s = long[-1] * i / n
        while long[k + 1] < s:
            k += 1
        out.append(pts[k].lerp(pts[k + 1], (s - long[k]) / (long[k + 1] - long[k])))
    return out


def lens_of(line, area_, material):
    """The part of a lamp's glass within (x0, x1, z0, z1), with upright flutes."""
    x0, x1 = max(area_[0], min(p.x for p in line)) + .0006, min(area_[1], max(p.x for p in line)) - .0006
    cols, grid = 28, []
    for i in range(cols + 1):
        x = x0 + (x1 - x0) * i / cols
        zs = [p.y + (q.y - p.y) * (x - p.x) / (q.x - p.x) for p, q in zip(line, line[1:] + line[:1]) if min(p.x, q.x) <= x < max(p.x, q.x)]
        a, b = max(min(zs), area_[2]), min(max(zs), area_[3])
        if b - a > .001:
            grid.append([astern(x, a + (b - a) * k / 4, (.0015 if k in (0, 4) else .0030) + .0008 * (i % 2 if 0 < k < 4 else 0)) for k in range(5)])
    o = sheet(grid, material, (0, 1, 0))
    finish(o, 6)
    if material == REFLECTOR:
        frost(o, 4, 0)
    return o


# Bumpers: the sharp edge along them seen from above, its height, and the section below and above it (height, how far inside).
BEAM_F, EDGE_F = [(.784, 1.744), (.806, 1.790), (.811, 1.850), (.797, 1.915), (.757, 1.965), (.690, 1.997), (.585, 2.026), (.420, 2.056), (.220, 2.086), (0, 2.098)], .452
BEAM_B, EDGE_B = [(.768, -2.044), (.784, -2.090), (.786, -2.140), (.773, -2.202), (.747, -2.256), (.700, -2.298), (.615, -2.330), (.440, -2.352), (.220, -2.368), (0, -2.375)], .488
SECTION = [(.020, .080), (.019, .045), (.016, .022), (.009, .006), (0, 0), (-.018, .005), (-.038, .016), (-.056, .031), (-.067, .050), (-.070, .080)]


def bumper(front, level=None):
    """The ends close in a round tip that lies against the wing; what is low ends earlier."""
    half, z = (BEAM_F, EDGE_F) if front else (BEAM_B, EDGE_B)
    if level:
        return wrap(plan([half[i] for i in ((0, 2, 4, 6, 9) if level == "far" else (0, 3, 5, 9))], 0), [(z + h, d) for h, d in (SECTION[i] for i in (0, 2, 4, 7, 9))], CHROME)
    line = [Vector(p) for p in smooth_line(mirror_x(half), 5)]
    along = [0]
    for p, q in zip(line, line[1:]):
        along.append(along[-1] + (q - p).length)
    long, tips = along[-1], (0, .002, .007, .015, .026, .040)
    places = [*tips, *(s for s in along if .05 < s < long - .05), *(long - t for t in tips[::-1])]
    path = [Vector([float(np.interp(s, along, [p[k] for p in line])) for k in (0, 1)]) for s in places]
    low = min(abs(p[1]) for p in half)

    # Finer than it need be: the simplified version keeps a fixed share of all triangles, and those it can take from here are left for handles, frames and arches.
    section = [tuple(Vector(p).lerp(Vector(q), t)) for p, q in zip(SECTION, SECTION[1:]) for t in (0, .5)] + [SECTION[-1]]
    n, m, vs = len(path), len(section), []
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        q = Vector((-t.y, t.x)) if front else Vector((t.y, -t.x))
        s = min(places[i], long - places[i], .040) / .040
        k = max(math.sqrt(1 - (1 - s) ** 2), .03)
        vs += [Vector((*(p + q * (.026 + (d - .026) * k)), z - .006 + (h + .006) * k)) for h, d in section]
    o = solid(make("bumper", vs, [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)] + [list(range(m)), list(range((n - 1) * m, n * m))], CHROME))
    for v in o.data.vertices:
        far = abs(v.co.y) - low
        if far < .14:
            v.co.y += (1 if front else -1) * .038 * (max(z - v.co.z, 0) / .07) ** 1.6 * (1 - smooth(0, .14, far))
    finish(o, 28)
    return o


def soften(o, r, seg=1):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, profile=.5, affect="EDGES")
    bm.to_mesh(o.data)
    bm.free()
    finish(o, 35)
    return o


def horns(front):
    """An overrider on the right: a bright body with a thick strip of rubber down its face."""
    half, z, x, s = (BEAM_F, EDGE_F, .358, 1) if front else (BEAM_B, EDGE_B, .408, -1)
    y = float(np.interp(x, [p[0] for p in half[:-7:-1]], [p[1] for p in half[:-7:-1]]))
    metal, rubber = (([(-.060, .080), (-.012, .096), (.010, .091), (.024, .060), (.029, .010), (.020, -.028), (.006, -.046), (-.030, -.046)], [(-.004, .102), (.016, .098), (.037, .063), (.042, .009), (.032, -.034), (.014, -.054), (-.006, -.052)]) if front else
                     ([(-.060, .046), (-.012, .054), (.012, .049), (.026, .020), (.029, -.030), (.019, -.060), (.002, -.070), (-.040, -.066)], [(-.026, .061), (.0, .064), (.022, .057), (.040, .023), (.043, -.032), (.032, -.066), (.012, -.078), (-.016, -.076)]))
    return [soften(prism([(y + s * d, z + h) for d, h in line], "x", x - w, x + w, m), r, n) for line, w, m, r, n in ((metal, .031, RIM, .004, 1), (rubber, .029, TIRE, .006, 1))]


def bumpers(parts):
    parts += [bumper(True), bumper(False)] + both(horns(True) + horns(False))
    parts += number_plate(Vector((0, 2.110, .388)), False, TRIM, PLATE, (.455, .100), label=PLATE_TEXT)
    parts += [box((x, 2.060, .388), (.030, .090, .050), TRIM, .004, 1) for x in (-.16, .16)]


def wheel():
    """Pressed steel wheel with twelve windows round a wide bright cap that is domed in the middle."""
    t = .083
    tire = [(.064, .186), (.078, .206), (t, .230), (.081, .256), (.075, .279), (.065, .293), (.050, .302), (.036, RADIUS), (.033, .299), (.026, .299), (.023, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.078, 0, None), (.078, .010, CHROME), (.073, .012, CHROME), (.072, .028, CHROME), (.062, .050, CHROME), (.052, .056, CHROME), (.055, .066, CHROME), (.056, .096, CHROME), (.049, .114, CHROME), (.038, .118, TRIM)], 24),
             vents(.038, .118, .160, 12, .56, RIM, .62),
             spin([(.038, .160, None), (.036, .166, RIM), (.044, .173, RIM), (.062, .179, RIM), (.069, .191, RIM), (.063, .194, RIM), (-.062, .188, TRIM), (-.062, 0, TRIM)], 24)]
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts):
    cabin(parts, SEAT_AT, [math.pi * 7 / 6, math.pi * 11 / 6], .335, .893, .675, shelf=(-1.37, .950, .36))
    CAR.beside_wheels(parts)
    parts += looking_glass(.115, 1.272, (0, 1.345))


def wipers(skin):
    """Both turn on the cowl and rest on the driver's side of the glass."""
    p, out = on(skin, FROM_FRONT), []
    for x, y, elbow, tip in ((.170, .868, .010, (.235, -.225)), (-.420, .815, -.500, (-.190, -.625))):
        foot = FROM_TOP.shoot(skin, (x, y))[0]
        out.append(turned([(-.004, .015), (.012, .014), (.020, .010), (.022, 0)], 12, TRIM, foot, (0, .25, 1)))
        a, b = tip
        z = lambda u: .992 - .050 * u * u + (.018 if abs(u - x) > .2 else .008)
        out.append(tube([foot + Vector((0, 0, .015)), p(x - .02, z(x) - .004, .022), p((a + b) / 2, z((a + b) / 2) + .006, .024)], .0062, TRIM, 6))
        out.append(tube([p(a + (b - a) * t, z(a + (b - a) * t) + .010, .013) for t in np.linspace(0, 1, 7)], .0055, TRIM, 5))
    return out


def aerial():
    """On the front edge of the roof, leaning back."""
    return [turned([(-.004, .014), (.006, .012), (.016, .007), (.020, 0)], 12, TRIM, (0, .235, 1.414), (0, .15, 1)), tube([(0, .235, 1.428), (0, .120, 1.505), (0, -.300, 1.790)], .0026, CHROME, 5)]


SIGN_AT = (0.225, top(0, 0.225), 0.615)      # where a taxi's sign stands (see taxi.py)


def traffic(level, taxi=False):
    if level == "far":
        stations = [REAR, -2.29, -2.10, -1.92, -1.76, SHELF, CROWN, -1.10, -.70, .10, HEAD, FOOT, 1.15, 1.75, 1.92, 2.01, FRONT]
    else:
        stations = [REAR, -2.10, -1.92, SHELF, CROWN, -.90, .10, HEAD, FOOT, 1.40, 1.80, 1.98, FRONT]
    parts, hull = CAR.light(level, stations)
    lift = .006 if level == "far" else .010
    grille = mirror_x([(0, .728), (.300, .719), (.408, .708), (.384, .550), (0, .556)])
    right = [decal(hull, FROM_FRONT, [(.4075, .5790), (.703, .5790), (.700, .740), (.418, .712)], LAMP, lift), decal(hull, FROM_FRONT, [(.4075, .4950), (.501, .4950), (.501, .5450), (.4075, .5450)], REFLECTOR, lift),
             decal(hull, FROM_FRONT, [(.501, .4950), (.650, .4970), (.692, .5450), (.501, .5450)], AMBER, lift),
             decal(hull, FROM_BACK, [(.495, .575), (.655, .575), (.686, .620), (.694, .6465), (.495, .6465)], TAIL, lift), decal(hull, FROM_BACK, [(.5745, .6465), (.694, .6465), (.692, .700), (.655, .738), (.5745, .740)], AMBER, lift),
             decal(hull, FROM_BACK, [(.495, .6465), (.5745, .6465), (.5745, .740), (.495, .740)], REFLECTOR, lift)]
    if level == "far":
        for line in (DOOR, BACK_DOOR):
            big, small = [tuple(p[:2]) for p in line], [tuple(p[:2]) for p in outline(line, .026)]
            n = len(big)
            right += [decal(hull, SIDE_R, [big[i], big[(i + 1) % n], small[(i + 1) % n], small[i]], RIM, .007) for i in range(n)]
        right += [decal(hull, SIDE_R, [(-1.314, 1.045), (-1.256, 1.045), (-1.030, 1.270), (-1.088, 1.270)], TIRE, .006), decal(hull, SIDE_R, [(.934, .354), (-.996, .366), (-.996, .390), (.934, .378)], RIM, .007),
                  box((.408, -2.366, .480), (.060, .070, .140), TIRE)]
        if not taxi:      # the budget is full with its sign
            right.append(box((.358, 2.078, .476), (.060, .070, .150), TIRE))
    parts += both(right) + [decal(hull, FROM_FRONT, grille, TRIM, lift), decal(hull, FROM_BACK, box_of(-.262, .262, .580, .694), TRIM, lift), bumper(True, level), bumper(False, level), box((0, 2.110, .388), (.455, .012, .100), TRIM)]
    if level == "far" and not taxi:
        for z in (.5835, .6645):
            w = across_grille(z) - .01
            parts.append(decal(hull, FROM_FRONT, [(-w, z - .004), (w, z - .004), (w, z + .004), (-w, z + .004)], RIM, .010))
    return parts + (cab.light(*SIGN_AT, level) if taxi else [])


def build(taxi=False):
    parts, panes = [], []
    skin = shell(parts, panes)
    # Bright frames round both screens, on black rubber.
    for frame, line in ((FROM_FRONT, SCREEN_FRAME), (FROM_BACK, BACKLIGHT_FRAME)):
        ring_ = rounded(line, .012, 5)
        parts += [ribbon(skin, frame, ring_, .034, TIRE, .0022, True, .05, even=2), ribbon(skin, frame, ring_, .015, RIM, .0050, True, .05, .0035, even=2)]
    for frame, line in ((FROM_FRONT, SCREEN), (FROM_BACK, BACKLIGHT)):
        parts.append(ribbon(skin, frame, rounded(line, .012, 5), .036, TIRE, .0020, True, .05, even=2))
    face(parts, skin)
    rear(parts, skin, taxi)
    bumpers(parts)
    interior(parts)
    parts += wipers(skin) + ([] if taxi else aerial())
    # A bright round mirror on a stalk, on the driver's side.
    stalk = LEFT.shoot(skin, (.545, .895))[0]
    parts += [tube([stalk + Vector((.004, 0, 0)), stalk + Vector((-.035, -.004, .012)), (-.862, .505, .985)], .0070, CHROME, 8), turned([(-.004, .024), (.010, .020), (.014, 0)], 14, CHROME, stalk, (-1, 0, .3)),
              turned([(-.012, .055), (-.004, .060), (.014, .054), (.034, .032), (.039, 0)], 12, CHROME, (-.866, .488, 1.004), (0, 1, 0)), turned([(-.011, .054), (-.012, 0)], 16, REFLECTOR, (-.866, .488, 1.004), (0, 1, 0))]
    if taxi:
        parts += cab.roof_sign(skin, *SIGN_AT) + cab.permit(skin, 0.875, 0.690, "7 214") + cab.meter(0.330, 0.877)
    return done(parts, panes, wheel())


def export(taxi=False):
    global PLATE_TEXT
    PLATE_TEXT = "514 CGR 75" if taxi else "427 CGP 75"
    run(Spec("peugeot504_taxi" if taxi else "peugeot504", AXLE, RADIUS, .166, TRACK, .190, lambda p: True, lift=.016, far_only=lambda level: traffic(level, taxi), disc=RIM, far_glass=False), lambda: build(taxi))


if __name__ == "__main__":
    export()
