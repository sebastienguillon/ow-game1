"""Talbot Solara 1.6 GLS of 1983. Run as in carkit.py.

Measured in fifteen photos at once (the side, front and rear straight on, and all four quarters); sizes from number plates and the published
wheelbase and width. What makes the shape: a long low wedge of a nose with an even, almost upright face, lamps and a slatted grille in one band, bright
straight frames around every window, a small three-cornered window before a broad sloping pillar, a sharp fold along the
whole side, a flat boot with a crisp edge, and dark plastic bumpers that reach down and around to the wheels.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, TRACK, RADIUS = 1.302, .706, .298
SEAT_AT = (.350, -.12, .46)
FRONT, REAR = 2.070, -2.203
PLATE_TEXT = "5246 QH 75"
# Four lines across the car: the edges of the bright frames of both screens, at the middle of the car. The stations bend with them (see `swept`).
HEAD, FOOT, CROWN, SHELF = .296, .860, -1.132, -1.556
NOSE, STERN = 1.60, -1.70    # from here on the stations are swept back (or forward) towards the ends
ROOF = Curve((CROWN, 1.347), (-1.10, 1.363), (-1.027, 1.3775), (-.899, 1.3875), (-.643, 1.3965), (-.387, 1.3995), (-.131, 1.3955), (.074, 1.3885), (.203, 1.3785), (.25, 1.3675), (HEAD, 1.350))
HOOD = Curve((.736, .975), (.784, .966), (.86, .948), (.90, .941), (.95, .9325), (1.042, .918), (1.126, .907), (1.287, .889), (1.451, .870), (1.612, .847), (1.776, .821), (1.945, .790), (2.02, .770), (FRONT, .752))
BOOT = Curve((-2.20, .872), (-2.147, .893), (-2.11, .901), (-2.013, .922), (-1.861, .951), (-1.71, .972), (-1.60, .984), (SHELF, .987))
# Half width at the fold along the side, and its height. Above it the flank leans in to the foot of the windows (BELT), below it hangs almost straight
# to a second fold just above the rubbing strip.
WIDTH = Curve((-2.138, .763), (-2.0, .7765), (-1.85, .788), (-1.55, .805), (-1.2, .816), (-.8, .824), (-.22, .831), (.30, .829), (.79, .822), (1.2, .811), (1.45, .7995), (1.585, .790), (1.70, .7755), (1.80, .7565),
              (1.90, .728), (1.97, .703))
FOLD = Curve((REAR, .761), (-1.5, .767), (-1.065, .769), (-.22, .763), (.79, .7465), (1.29, .739), (1.66, .729), (1.907, .711), (FRONT, .700))
SECOND = Curve((REAR, .593), (-1.545, .588), (-.221, .585), (1.0, .573), (1.612, .562), (FRONT, .558))
BELT = Curve((REAR, .874), (-2.14, .890), (-1.9, .918), (-1.6, .930), (-1.386, .935), (.60, .927), (.80, .920), (1.0, .886), (1.3, .851), (1.6, .812), (1.9, .772), (FRONT, .738))
SHOULDER = Curve((REAR, .698), (-2.14, .706), (-1.9, .737), (-1.6, .757), (-1.386, .7645), (-.25, .7675), (.677, .7575), (1.0, .755), (1.3, .741), (1.6, .722), (1.9, .698), (1.985, .672))
BOTTOM = Curve((REAR, .36), (-1.68, .36), (-1.58, .272), (1.52, .272), (1.66, .33), (FRONT, .33))


def true(curve):
    """Half width at a station for the line x(y) that a view from above shows: the ends of the skin are swept towards the middle of the car (see `ends`),
    and without this the line would bend where the sweep begins."""
    def x(y, z):
        w = curve(y, z)
        if y < STERN or y > NOSE:
            for _ in range(14):
                w = curve(ends(w, y, z), z)
        return w
    return x


FLANK = true(lambda y, z: WIDTH(y) + .019 * smooth(1.58, 1.925, y) * min(max((.70 - z) / .15, 0), 1))     # it flares out in front down to the bumper
WAIST = true(lambda y, z: SHOULDER(y))


def down(z, inward):
    """Half width at a line below the fold."""
    return lambda y: FLANK(y, at(z, y)) - inward


def up(t, share):
    """A line between the fold (t = 0) and the foot of the windows (1)."""
    z = lambda y: FOLD(y) + (BELT(y) - FOLD(y)) * t
    return z, lambda y: FLANK(y, z(y)) * (1 - share) + WAIST(y, z(y)) * share


def side(z):
    """Half width beside the windows: a plane that leans in."""
    return lambda y: WAIST(y, BELT(y)) - .4363 * (z - BELT(y))


def rows():
    out = []
    for z, inward, n, crease, fine in ((BOTTOM, .115, 1, False, False), (lambda y: BOTTOM(y) + .022, .070, 1, False, False), (lambda y: max(.340, BOTTOM(y) + .045), .045, 1, True, False),
                                       (.405, .024, 2, False, False), (.480, .009, 2, False, False), (lambda y: SECOND(y) - .002, .0020, 1, True, True), (lambda y: SECOND(y) + .008, .0075, 1, True, False),
                                       (.660, .0045, 2, False, True), (lambda y: FOLD(y) - .005, .0040, 1, True, True)):
        out.append(Line(z, down(z, inward), n, crease, fine))
    out.append(Line(FOLD, down(FOLD, 0), 1, True))
    out += [Line(*up(t, share), 1, fine=t != .5) for t, share in ((.25, .17), (.5, .42), (.75, .70))]
    return out + [Line(*up(1, 1), 3), Line(1.10, side(1.10), 3), Line(1.27, side(1.27), 2), Line(1.42, side(1.42), 1)]


def swept(x, y):
    """How far the skin lies behind its station."""
    a = min(abs(x), .74) ** 2
    head, foot, crown, shelf = .0832 * a, .2327 * a, -.025 * a, -.023 * a
    if y > FOOT:
        return foot * (1 - smooth(FOOT, 1.35, y))
    if y > HEAD:
        return head + (foot - head) * (y - HEAD) / (FOOT - HEAD)
    if y > CROWN:
        return head * smooth(-.40, HEAD, y) + crown * smooth(-.80, CROWN, y)
    if y > SHELF:
        return crown + (shelf - crown) * (y - CROWN) / (SHELF - CROWN)
    return shelf * (1 - smooth(SHELF, -1.80, y))


def soft(t, r):
    """max(t, 0) with a rounded corner."""
    return 0 if t < -r else t if t > r else (t + r) ** 2 / (4 * r)


def lean(x, z):
    """How far the face lies behind the middle of its lower edge. It is almost flat between two upright folds beside the headlamps, where the flashers begin;
    the bonnet ends in a lip that stands a finger's breadth ahead of lamps and grille."""
    a = abs(x)
    rake = .151 * (min(z, .722) - .55) if z > .55 else .25 * (.55 - z)
    rake += (.010 - rake) * smooth(.7235, .738, z)
    return rake + .062 * a * a + (.57 + 2.7 * (.70 - min(max(z, .54), .75))) * soft(a - .640, .008)


def tilt(x, z):
    """The same for the tail: the panel under the edge of the boot slopes down to the lamps, which stand upright."""
    a = abs(x)
    return .40 * max(z - .762, 0) + .28 * max(.60 - z, 0) + .042 * a * a + .42 * (1 - .6 * smooth(.76, .89, z)) * soft(a - .660, .015)


def ends(x, y, z):
    """Where a station lies once nose and tail are swept."""
    if y > NOSE:
        return y - (y - NOSE) / (FRONT - NOSE) * lean(x, z)
    return y + (STERN - y) / (STERN - REAR) * tilt(x, z) if y < STERN else y


def warp(x, y, z):
    return x, ends(x, y, z) - swept(x, y) * smooth(.77, .90, z), z


def bonnet(x, y):
    """Nearly flat between two pressed lines, a little lower at the joint with the wings, and rounded off from there."""
    a = abs(x)
    return HOOD(y) - .030 * a * a - .15 * soft(a - .590, .005) * (1 - smooth(1.55, 1.95, y)) - .25 * soft(a - .690, .02)


def top(x, y):
    a = x * x
    if y < SHELF:
        b = min(max((STERN - y) / (STERN - REAR), 0), 1)
        true = y + b * .40 * max(BOOT(y) - .762, 0)
        return BOOT(true) - (.012 + .014 * smooth(-1.80, SHELF, y)) * a
    if y < CROWN:
        t = (y - SHELF) / (CROWN - SHELF)
        return .987 + (1.347 - .987) * t - (.026 + (.093 - .026) * t) * a
    if y <= HEAD:
        return ROOF(y) - (.105 - .012 * smooth(-.9, CROWN, y) - .022 * smooth(-.1, HEAD, y)) * a
    if y < FOOT:
        t = (y - FOOT) / (HEAD - FOOT)
        return .948 + (1.350 - .948) * t - (.017 + (.083 - .017) * t) * a
    foot = FOOT - swept(x, FOOT)
    return bonnet(x, y - swept(x, y)) + (.948 - .017 * a - bonnet(x, foot)) * (1 - smooth(FOOT, .97, y))


CORNER = Curve((REAR, .014), (-2.12, .016), (-1.70, .022), (SHELF, .018), (-1.25, .022), (CROWN, .030), (-1.0, .040), (0, .040), (.18, .028), (HEAD, .017), (.40, .013), (FOOT, .013), (1.0, .024), (1.5, .032),
               (1.9, .026), (FRONT, .016))


def across(y):
    """Columns of the top. On the bonnet some of them follow the pressed line and the joint."""
    if y <= FOOT:
        return [0, .025, .05, .08, .12, .16, .20, .24, .32, .45, .62, .81, 1]
    x = COACH.flank(y)
    wide = x(COACH.edge(y, x)) - CORNER(y)
    return [0, *(max(1 - a / wide, .014 * (i + 1)) for i, a in enumerate((.712, .690, .668, .630, .5955, .5900, .5845, .520, .40, .27, .14))), 1]


STATIONS = [*np.linspace(REAR, -2.09, 8), *np.linspace(-2.05, -1.60, 13), SHELF, *np.linspace(-1.52, -1.16, 11), CROWN, -1.115, -1.095, -1.06, -1.02, *np.linspace(-.96, .13, 17), .17, .21, .245, .272, HEAD,
            *np.linspace(.33, .82, 15), FOOT, .878, .90, .925, .95, *np.linspace(.985, 1.56, 14), *np.linspace(1.6, FRONT, 18)]
COACH = Coach(STATIONS, rows(), top, CORNER, across, warp, .016, .010)
# The end panels have an upright fold beside the lamps.
COACH.cols = {None: ([.25, .5, .7, .80, .845, .865, .885, .91, .955, 1], [.25, .5, .7, .80, .85, .868, .885, .902, .92, .96, 1]), "far": ([.865, 1], [.60, .89, 1]), "tiny": ([.865, 1], [.89, 1])}


def inside(corners, *gaps):
    """The corners moved inwards by a distance of its own for every edge (the first runs from the first corner to the second)."""
    pts = [Vector(p[:2]) for p in corners]
    n, mid = len(pts), sum(pts, Vector((0, 0))) / len(pts)
    edges = []
    for i, p in enumerate(pts):
        d = (pts[(i + 1) % n] - p).normalized()
        out = Vector((d.y, -d.x))
        edges.append((p - out * gaps[i % len(gaps)] * (1 if (mid - p).dot(out) < 0 else -1), d))
    new = []
    for i in range(n):
        (p, d), (q, e) = edges[i - 1], edges[i]
        new.append(tuple(p + d * ((q - p).cross(e) / d.cross(e))))
    return new


ARCH_F = smooth_line([(1.692, .20), (1.683, .262), (1.660, .350), (1.625, .435), (1.586, .505), (1.543, .574), (1.492, .621), (1.418, .659), (1.332, .674), (1.246, .663), (1.160, .627), (1.099, .571), (1.050, .498),
                      (1.012, .412), (.983, .314), (.970, .262), (.962, .20)], 3)
ARCH_B = smooth_line([(-.955, .20), (-.962, .290), (-.970, .358), (-.984, .419), (-1.021, .502), (-1.067, .564), (-1.120, .611), (-1.195, .647), (-1.292, .659), (-1.377, .649), (-1.453, .619), (-1.514, .580),
                      (-1.554, .532), (-1.584, .464), (-1.604, .396), (-1.618, .335), (-1.632, .262), (-1.640, .20)], 3)
# The outer edges of the bright window frames, from the foot of the front edge on.
DOOR = [(.677, .927), (.225, 1.319), (-.253, 1.332), (-.197, .924)]
BACK_DOOR = [(-.257, .924), (-.302, 1.332), (-.915, 1.320), (-1.007, .928)]
QUARTER = [(-1.023, .929), (-.934, 1.320), (-1.006, 1.319), (-1.386, .935)]
FRAMES = (DOOR, BACK_DOOR, QUARTER)
SIDE_GLASS = [[(*p, .014) for p in inside(f, .029, .027, .029, .019)] for f in FRAMES]
SCREEN = mirror_x([(0, 1.332, .5), (.30, 1.326, .3), (.531, 1.3075, .024), (.699, .957, .024), (.40, .964, .3), (0, .967, .5)])
SCREEN_FRAME = mirror_x([(0, 1.3425, .5), (.30, 1.335, .3), (.548, 1.3175, .012), (.7170, .9465, .012), (.40, .9525, .3), (0, .955, .5)])
BACKLIGHT = mirror_x([(0, 1.327, .5), (.28, 1.320, .3), (.500, 1.303, .020), (.657, .994, .020), (.34, 1.003, .3), (0, 1.006, .5)])
BACKLIGHT_FRAME = mirror_x([(0, 1.339, .5), (.28, 1.331, .3), (.517, 1.3135, .012), (.676, .981, .012), (.34, .990, .3), (0, .993, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), SIDE_GLASS, SCREEN, BACKLIGHT, (-1.44, .77, .27, (-.82, .60)), .455, None, (.014, .014), (None, None), .014, .02, (.007, .034), foot=.30, rubber=TIRE)
CORNER_F = Frame((.80, 1.95, 0), (-1, 1, 0), (-1, -1, 0))
CORNER_B = Frame((.80, -2.40, 0), (1, 1, 0), (-1, 1, 0))
HEADLAMP = [(.346, .546), (.6335, .546), (.6335, .7205), (.346, .7205)]
FLASHER = [(.030, .548), (.1795, .548), (.1640, .7195), (.0860, .7090)]     # seen from CORNER_F
SLATS = (.690, .6655, .641, .616, .591)
BARS = (.7155, .5665)
LAMP_Z = (.606, .753)
STRIP = .5405


def shell(parts, panes):
    dark = [(TRIM, lambda c, n, z: c.y > 1.55 and z < .548), (TRIM, lambda c, n, z: c.y < -1.60 and z < .575)]     # behind the bumpers
    panel = front_panel()

    def more(skin):
        return [pocket(panel, FROM_FRONT, mirror_x([(0, .7225), (.638, .7225), (.638, .5385), (0, .5385)]), .040, TRIM, .05),
                pocket(skin, FROM_BACK, rounded(mirror_x([(0, .757), (.292, .757), (.292, .601), (0, .601)]), .006), .022, PAINT, .06)]
    skin = CAR.shell(parts, panes, more, dark)
    right = []
    for f, gaps in zip(FRAMES, ((.0115, .0105, .0115, .0075),) * 3):
        right.append(ribbon(skin, SIDE_R, rounded(inside(f, *gaps), .006, 2), .019, RIM, .0035, True, .05, .0035))
        right.append(ribbon(skin, SIDE_R, rounded(inside(f, .0215, .020, .0215, .0145), .010, 2), .008, TRIM, .0025, True, .05))
    # A bright gutter above the doors, from the windscreen pillar to the rear pillar.
    gutter = [(.214, 1.3300), (.190, 1.3360), (-.25, 1.3475), (-.70, 1.3440), (-1.010, 1.3340)]
    right += [ribbon(skin, SIDE_R, gutter, .013, TRIM, .002, step=.04), ribbon(skin, SIDE_R, [(y, z + .003) for y, z in gutter], .0085, RIM, .0065, step=.04, crown=.004)]
    # Doors, the pressed panel on the rear pillar, and the handles.
    right += lines(skin, SIDE_R, [(.674, .925), (.707, .903), (.751, .843), (.778, .782), (.787, .708), (.790, .586), (.784, .488), (.774, .390), (.760, .333)],
                   [(-.229, 1.336), (-.227, .926), (-.225, .76), (-.222, .52), (-.221, .345)],
                   [(-.926, 1.325), (-1.014, .930), (-1.030, .900), (-1.050, .859), (-1.062, .780), (-1.063, .701), (-1.054, .647), (-1.025, .612), (-.994, .566), (-.953, .468), (-.918, .350)], width=.005)
    right.append(seam(skin, SIDE_R, [(.760, .336), (-.918, .347)], .005, n=0))
    right.append(ribbon(skin, SIDE_R, rounded([(-1.398, .926), (-1.489, .927, .016), (-1.489, .946, .016), (-1.114, 1.306)], .001, 4), .0075, PAINT, .0004, step=.015, crown=.0022))
    for y in (-.055, -.910):
        right += handle(skin, y, .849)
    right.append(lock(skin, -.138, .795, .012))
    # Rubbing strip: dark, with a cap at every end, below the second fold.
    for a, b in ((1.008, .799), (.778, -.212), (-.232, -.960)):
        right += [strip(skin, SIDE_R, [(y, STRIP) for y in np.linspace(a, b, 5)], .038, .010, TRIM, .1)]
        for y, s in ((a, -1), (b, 1)):
            right.append(strip(skin, SIDE_R, [(y + s * t, STRIP) for t in (-.0015, .012, .024)], .040, .0115, PLASTIC, .1))
    # Bright straight frames around both screens.
    for frame, line in ((FROM_FRONT, SCREEN_FRAME), (FROM_BACK, BACKLIGHT_FRAME)):
        parts.append(ribbon(skin, frame, rounded(line, .012, 3), .022, RIM, .0035, True, .04, .0035))
    # Joint of the bonnet, from the corner of the windscreen to the headlamp.
    joint = smooth_line([(.700, .768), (.694, .790), (.685, .95), (.6825, 1.15), (.677, 1.40), (.669, 1.65), (.653, 1.85), (.643, 1.96), (.637, 2.012)], 6)
    right.append(ribbon(skin, FROM_TOP, joint, .0052, TRIM, .0018, step=.014))
    right.append(ribbon(skin, FROM_TOP, [(.6805, -1.575), (.6835, -1.76), (.6855, -1.98), (.6845, -2.115)], .005, TRIM, .0016, step=.02))
    parts += both(right)
    parts.append(ribbon(skin, FROM_TOP, [(x, 1.006 - .135 * x * x) for x in np.linspace(-.683, .683, 41)], .0035, TRIM, .0014, step=.03))
    # Fuel flap on the right rear wing.
    parts.append(ribbon(skin, SIDE_R, rounded([(-1.578, .630), (-1.732, .630), (-1.732, .751), (-1.578, .751)], .024), .0048, TRIM, .0014, True, .02))
    vents_ = []
    for x0, x1 in ((.188, .479),):
        slot = [(x0, .892), (x0, .984), (x1, .947), (x1, .855)]
        vents_.append(patch("vent", skin, FROM_TOP, slot, TIRE, .0015, .04))
        for k in range(1, 6):
            t = k / 6
            vents_.append(ribbon(skin, FROM_TOP, [(x0 + .006, .892 + .092 * t), (x1 - .006, .855 + .092 * t)], .0060, TIRE, .0045, step=.06, crown=.002))
    parts += both(vents_)
    parts += wipers(skin) + side_badges(skin)
    return skin


def handle(skin, y, z):
    """A bright bar with a paler inlay, over a hollow in the colour of the car."""
    at_, nor = SIDE_R.shoot(skin, (y, z))[:2]
    cup = rounded([(y - .046, z - .037), (y + .044, z - .037), (y + .052, z - .006), (y - .054, z - .006)], .012)
    tip = (0, .42, 0)     # the bar leans with the flank
    return [patch("cup", skin, SIDE_R, cup, TRIM, .0012, .03), ribbon(skin, SIDE_R, [(y - .042, z - .035), (y + .040, z - .035)], .006, PAINT, .0040, step=.03, crown=.002),
            box(at_ + nor * .012, (.020, .150, .026), CHROME, .006, 2, rot=tip), box(at_ + nor * .0225, (.003, .128, .010), RIM, .001, 1, rot=tip)]


def side_badges(skin):
    """The size of the engine on a small plate behind the front wheels."""
    out = []
    for frame in (SIDE_R, SIDE_L):
        out += badges.label(badges.spot(skin, frame, (.880, .459), True), .046, .034, "1.6", TRIM, RIM, .022, .032, lift=.0022, bold=.03)
    return out


def wipers(skin):
    """Both turn before the foot of the windscreen and rest on the same side of the glass."""
    p, out = on(skin, FROM_FRONT), []
    for x, y, elbow, blade in ((-.004, .900, .150, (.600, .345, .080)), (-.520, .835, -.330, (.105, -.150, -.385))):
        foot = FROM_TOP.shoot(skin, (x, y))[0]
        a, b, c = blade
        out += [turned([(-.004, .017), (.012, .016), (.021, .011), (.023, 0)], 12, TRIM, foot, (0, .25, 1)),
                tube([foot + Vector((0, 0, .017)), p(x + .05, .962, .024), p(elbow, .974, .030), p(b, .995, .026)], .0065, TRIM, 6),
                tube([p(a, .985, .011), p((a + b) / 2, .994, .017), p(b, .996, .019), p((b + c) / 2, .992, .017), p(c, .979, .012)], .0055, TRIM, 5)]
    return out


def front_panel():
    """The even face that lamps and grille lie in, without the lip of the bonnet."""
    xs, zs = np.linspace(-.70, .70, 57), np.linspace(.52, .7220, 8)
    o = sheet([[(x, FRONT - lean(x, z), z) for z in zs] + [(x, FRONT - lean(x, .7220), .75)] for x in xs], TRIM, (0, -1, 0))
    panel = Skin(o)
    bpy.data.objects.remove(o)
    return panel


def face(parts, skin):
    ahead = lambda x, z, d: Vector((x, FRONT - lean(x, min(z, .7220)) + d, z))
    around = on(skin, CORNER_F)
    # Bright bar above and below, five dark slats with a lit upper edge between them.
    xs = np.linspace(-.3385, .3385, 15)
    for z in SLATS:
        parts.append(sheet([[ahead(x, z + h, d) for x in xs] for h, d in ((.0065, -.026), (.0060, -.010), (.0035, -.0085), (-.0055, -.013), (-.0065, -.026))], PLASTIC, (0, -1, 0)))
    for z in BARS:
        parts.append(sheet([[ahead(x, z + h, d) for x in xs] for h, d in ((.0050, -.026), (.0046, -.007), (.0025, -.0045), (-.0025, -.0045), (-.0046, -.007), (-.0050, -.026))], RIM, (0, -1, 0)))
    parts += badges.talbot(badges.Place(ahead(0, .640, -.006), (0, 1, .15)), .062, .008, RIM)
    # Headlamp: a pale frame and fluted glass, flush with the face. The flasher joins it and turns around the corner.
    right = square_lamp(lambda x, z, d: ahead(x, z, d - .012), HEADLAMP, .012, .011, .010, .006, 26, RIM)
    right.append(area(around, [(.024, .543), (.1815, .543), (.1660, .7225), (.0830, .7130)], TRIM, .0012, 18, 5))
    lens = quad_lens(lambda u, v, d: around(u, v, d + .003), FLASHER, AMBER, .005, 13, 6, 10)
    right.append(lens)
    parts += both(right)
    # The maker's name stands on the edge of the bonnet, on the left.
    parts += badges.shadowed(badges.spot(skin, FROM_TOP, (-.445, 1.958), True), "TALBOT", .026, .130, slant=.16, bold=.05, metal=RIM)


def rear(parts, skin):
    back, around = on(skin, FROM_BACK), on(skin, CORNER_B)
    low, high = LAMP_Z
    # Lamps: clear, red in three fields, and amber around the corner; the clear one ends in a grey box beside the number plate.
    right = [area(back, box_of(.288, .661, low - .004, high + .004), TRIM, .0015, 14, 3), area(around, [(.050, low - .004), (.1650, low - .004), (.1650, high + .004), (.050, high + .004)], TRIM, .0015, 10, 3)]
    for a, b, m, f in ((.306, .3985, REFLECTOR, 12), (.4015, .4835, TAIL, 7), (.4850, .5700, TAIL, 7), (.5715, .6550, TAIL, 7)):
        lens = quad_lens(lambda u, v, d: back(u, v, d + .005), box_of(a, b, low, high), m, .004, f, 6, 12)
        if m == REFLECTOR:
            frost(lens, 6, 0)
            right.append(area(back, box_of(a + .001, b - .001, low + .001, high - .001), m, .0040, 6, 2))    # behind the milky flutes, which are gone from 16 m on
        right.append(lens)
    right.append(quad_lens(lambda u, v, d: around(u, v, d + .004), [(.0530, low), (.1625, low), (.1625, high), (.0530, high)], AMBER, .004, 9, 6, 12))
    inner = back(.297, .6795, 0)
    right.append(box((.2965, inner.y - .001, .6795), (.016, .030, high - low), PLASTIC, .003, 1))
    parts += both(right)
    # Joint of the boot lid: down beside the edge and along the top of the lamps.
    parts += both(lines(skin, FROM_BACK, [(.6845, .885), (.6830, .762)], width=.005, n=0))
    parts.append(seam(skin, FROM_BACK, [(-.683, .762), (.683, .762)], .005, n=0))
    at_, nor, _ = FROM_BACK.shoot(skin, (0, .846))
    parts += [turned([(-.002, .017), (.007, .0165), (.009, .013), (.006, .0095)], 18, CHROME, at_, nor), turned([(.006, .0100), (.009, .008), (.009, 0)], 14, RIM, at_, nor)]
    parts += badges.shadowed(badges.spot(skin, FROM_BACK, (-.563, .8085), True), "TALBOT", .031, .160, slant=.16, bold=.05, metal=RIM)
    parts += badges.shadowed(badges.spot(skin, FROM_BACK, (.442, .8085), True), "Solara", .033, .158, slant=.16, bold=.035, metal=RIM)
    parts += badges.label(badges.spot(skin, FROM_BACK, (.5715, .8085), True), .082, .036, "GLS", TRIM, RIM, .024, .062, rim=TRIM, lift=.0028, bold=.05, slant=.10)
    parts += number_plate(Vector((0, back(0, .6775, 0).y - .012 + .022, .6775)), True, TRIM, PLATE, (.500, .105), label=PLATE_TEXT)


def bumper(front, level=None):
    """A plastic skirt: a flat ledge, a bright strip on the edge, an upright face and a lower part that is drawn in, deep in the middle and hardly at the sides."""
    if front:
        half = [(.817, 1.580), (.810, 1.760), (.797, 1.900), (.780, 2.005), (.760, 2.062), (.722, 2.095), (.655, 2.108), (.400, 2.116), (0, 2.120)]
        inner = [(.717, 1.580), (.710, 1.755), (.699, 1.872), (.685, 1.952), (.668, 1.984), (.640, 1.999), (.595, 2.007), (.380, 2.013), (0, 2.017)]
        keep = (0, 2, 4, 6, 8) if level == "far" else (0, 3, 5, 8)
    else:
        half = [(.827, -1.548), (.820, -1.800), (.808, -1.990), (.788, -2.110), (.756, -2.172), (.700, -2.203), (.650, -2.212), (.400, -2.240), (0, -2.258)]
        inner = [(.727, -1.548), (.720, -1.795), (.710, -1.965), (.694, -2.055), (.668, -2.090), (.632, -2.105), (.592, -2.112), (.380, -2.138), (0, -2.155)]
        keep = (0, 2, 4, 6, 8) if level == "far" else (0, 3, 5, 8)
    if level:
        half, inner = [half[i] for i in keep], [inner[i] for i in keep]
    n = 0 if level else 3
    path = plan(half, n)

    def profile(p, i, count):
        y = abs(p[1])
        if front:
            t = smooth(1.86, 2.06, y)
            low, foot = .262, (.075 + .195 * t, .050 + .130 * t)
            rows_ = [(.531, .100), (.531, .046), (.528, .030), (.519, .0215), (.512, .0150), (.492, .002), (.470, 0), (.447, .001), (.430, .008), (.412, .022), (.334, foot[1]), (low, foot[0]), (low, foot[0] + .05)]
        else:
            t = smooth(1.95, 2.17, y)
            low, mid = .312 + .043 * smooth(1.7, 2.17, y), .397
            rows_ = [(.560, .100), (.560, .046), (.557, .030), (.548, .0215), (.541, .0150), (.522, .002), (.500, 0), (.468, .001), (.449, .008), (.431, .022), (mid, .033 + .044 * t), (low, .046 + .067 * t), (low, .096 + .067 * t)]
        if level:
            rows_ = [rows_[k] for k in (0, 2, 5, 8, 10, 12)]
        return rows_
    o = wrap(path, profile, TRIM, inner=plan(inner, n))
    # The ends follow the wheel arches.
    end = Curve((.262, 1.690), (.35, 1.664), (.435, 1.628), (.505, 1.592), (.55, 1.580)) if front else Curve((.30, -1.632), (.396, -1.612), (.464, -1.592), (.532, -1.560), (.57, -1.548))
    y0, y1 = half[0][1], 1.80 if front else -1.84
    for v in o.data.vertices:
        if (v.co.y - y1) * y1 < 0:
            v.co.y = y1 + (v.co.y - y1) * (end(v.co.z) - y1) / (y0 - y1)
    return o, path


def bumpers(parts):
    for front in (True, False):
        o, path = bumper(front)
        parts.append(o)
        skin = Skin(o)
        z = .5235 if front else .5525
        # The bright strip lies in the edge between ledge and face.
        line = []
        for p, q in zip(path, plan([(a, b) for a, b in ([(.717, 1.580), (.710, 1.755), (.699, 1.872), (.685, 1.952), (.668, 1.984), (.640, 1.999), (.595, 2.007), (.380, 2.013), (0, 2.017)] if front else
                                                        [(.727, -1.548), (.720, -1.795), (.710, -1.965), (.694, -2.055), (.668, -2.090), (.632, -2.105), (.592, -2.112), (.380, -2.138), (0, -2.155)])], 3)):
            line.append((p, (q - p) / INNER))
        line = line[1:-1]
        parts.append(sheet([[Vector((p.x + q.x * d, p.y + q.y * d, z + h)) for p, q in line] for h, d in ((.0065, .0320), (.0080, .0265), (.0030, .0200), (-.0045, .0160), (-.0065, .0190))], RIM, (0, -1 if front else 1, 0)))
        f = on(skin, FROM_FRONT if front else FROM_BACK)
        joint = [(z, zz) for z, zz in (((.655, .515), (.655, .43), (.628, .36), (.600, .29)) if front else ((.661, .545), (.661, .45), (.640, .39)))]
        right = [ribbon(skin, FROM_FRONT if front else FROM_BACK, joint, .0035, TRIM, .0014, step=.02)]
        for x, h in ((.435, .447), ) if front else ((.500, .452), ):
            right.append(turned([(-.002, .0145), (.0022, .0135), (.0022, .0110), (.0005, .0105), (.0005, 0)], 16, TRIM, f(x, h, 0), FROM_FRONT.d * (-1 if front else 1)))
        for y, h in ((1.79, .447), ) if front else ((-1.74, .452), (-2.02, .452)):
            hit = SIDE_R.shoot(skin, (y, h))
            right.append(turned([(-.002, .0135), (.0022, .0125), (.0022, .0100), (.0005, .0095), (.0005, 0)], 16, TRIM, hit[0], hit[1]))
        parts += both(right)
    parts += number_plate(Vector((0, 2.052, .338)), False, TRIM, PLATE, (.480, .100), label=PLATE_TEXT)
    parts += [box((x, 2.000, .338), (.030, .100, .060), TRIM, .004, 1) for x in (-.16, .16)]
    # Exhaust on the left, and a towing eye at either end.
    parts += [badges.marked(1)(tube)([(-.380, -1.80, .285), (-.380, -2.02, .318), (-.384, -2.110, .345), (-.388, -2.178, .327)], .021, TRIM, 14), turned([(0, .0185), (.002, 0)], 14, CABIN, (-.388, -2.179, .327), (0, -1, -.26))]
    for x, y, floor in ((.53, 1.80, .330), (-.53, -1.93, .360)):
        parts.append(box((x, y, (floor + .294) / 2), (.010, .026, floor - .280), TRIM))
        parts.append(tube([(x, y + .023 * math.cos(t), .268 + .023 * math.sin(t)) for t in np.linspace(0, math.tau, 12, False)], .0055, TRIM, 5, True))


def wheel():
    """Pressed steel wheel, a ring of round holes near the edge, and a cap over its middle with four holes for the bolts."""
    t = .083
    tire = [(.062, .176), (.076, .194), (t, .230), (.080, .262), (.070, .282), (.058, .292), (.036, RADIUS), (.032, .291), (.027, .291), (.024, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.057, 0, None), (.057, .021, RIM), (.050, .026, RIM), (.045, .034, RIM)], 24),
             vents(.045, .034, .072, 4, .42, RIM, .60),
             spin([(.045, .072, None), (.050, .080, RIM), (.057, .092, RIM), (.055, .096, TRIM), (.058, .100, RIM), (.056, .110, RIM), (.047, .119, RIM), (.044, .124, RIM)], 32),
             vents(.044, .124, .149, 16, .52, RIM, .60),
             spin([(.044, .149, None), (.034, .156, RIM), (.034, .164, RIM), (.060, .170, RIM), (.069, .176, RIM), (.067, .182, CHROME), (.056, .181, RIM), (-.060, .176, TRIM), (-.060, 0, TRIM)], 32)]
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts):
    cabin(parts, SEAT_AT, [-.20, math.pi + .20], .31, .905, .665, shelf=(-1.36, .925, .34), pod=.235, pleats=6)
    CAR.beside_wheels(parts)
    parts += looking_glass(.155, 1.252, (0, 1.322))
    foot = FROM_TOP.shoot(Skin(parts[0]), (0, .262))[0]
    parts += [turned([(-.004, .020), (.004, .018), (.014, .011), (.018, 0)], 12, CHROME, foot, (0, .2, 1)), tube([foot + Vector((0, 0, .012)), foot + Vector((0, -.70, .345))], .0024, CHROME, 5)]


def traffic(level):
    if level == "far":
        stations = [REAR, -2.12, -1.90, SHELF, CROWN, -1.04, -.40, .12, HEAD, FOOT, 1.10, 1.45, 1.75, 1.92, FRONT]
    else:
        stations = [REAR, -2.10, SHELF, CROWN, -.45, HEAD, FOOT, 1.45, 1.80, FRONT]
    parts, hull = CAR.light(level, stations)
    blacken(hull, lambda c, n, z: (c.y > 1.60 and z < .548) or (c.y < -1.62 and z < .575))
    band = mirror_x([(0, .7205), (.340, .7205), (.340, .545), (0, .545)])
    right = [decal(hull, FROM_FRONT, HEADLAMP, LAMP, .006), decal(hull, CORNER_F, FLASHER, AMBER, .006), decal(hull, FROM_BACK, box_of(.402, .656, *LAMP_Z), TAIL, .006),
             decal(hull, FROM_BACK, box_of(.296, .400, *LAMP_Z), REFLECTOR, .006), decal(hull, CORNER_B, [(.0530, LAMP_Z[0]), (.1600, LAMP_Z[0]), (.1600, LAMP_Z[1]), (.0530, LAMP_Z[1])], AMBER, .006)]
    if level == "far":
        # The bright frames are what one sees of the windows from afar.
        for f in FRAMES:
            right += [decal(hull, SIDE_R, [f[i], f[(i + 1) % 4], g[(i + 1) % 4], g[i]], RIM, .007) for g in (inside(f, .024, .020, .024, .016),) for i in range(4)]
        right.append(decal(hull, SIDE_R, [(1.00, STRIP - .019), (-.96, STRIP - .019), (-.96, STRIP + .019), (1.00, STRIP + .019)], TRIM, .006))
    parts += both(right) + [decal(hull, FROM_FRONT, band, TRIM, .005)]
    for z in BARS:
        parts.append(decal(hull, FROM_FRONT, [(-.338, z - .005), (.338, z - .005), (.338, z + .005), (-.338, z + .005)], RIM, .008))
    parts += [bumper(front, level)[0] for front in (True, False)]
    parts += [box((0, 2.052, .338), (.48, .012, .100), TRIM), decal(hull, FROM_BACK, box_of(-.25, .25, .625, .730), TRIM, .008)]
    if level == "far":
        parts.append(box((-.859, .548, .965), (.145, .072, .118), TRIM))
    return parts


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += door_mirror((.859, .548, .965), (.148, .075, .122), TRIM, (.745, .575, .930), turn=-.20, bevel=.020, sides=(-1,))
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("solara", AXLE, RADIUS, .166, TRACK, .180, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False), build)
