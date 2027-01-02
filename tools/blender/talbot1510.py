"""Talbot 1510 GLS of 1981: the Simca 1307 and 1308 after its second facelift, with the front of the Solara. Run as in carkit.py.

Seven photos solved together with the 1308's own points showed that everything from the bonnet to the rear window is the same pressing, to a few millimetres. So the body,
the windows, the doors and the bonnet come from `talbot1308.py`. New are both ends: a face that leans forward below the bonnet instead of back, with lamps, grille and
amber lamps in one band whose corners are cut off at a slant, deep black bumpers, and long tail lamps that stand proud of the tail; and the black strips, the mirrors
and the wheels.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
import talbot1308 as T
import taxi as cab
from classic_wheels import polar, spin
from family import *

FRONT, REAR = T.FRONT, T.REAR
PLATE_TEXT = "614 DHR 75"
LAMP_AT = .3550, .6440, .5765, .7560      # the headlamp's glass
BAND = .5745, .7580                       # what is cut out of the nose
BARS, SLATS = (.7470, .5910), (.7210, .6950, .6690, .6430, .6170)
TAIL_X, TAIL_Z, TAIL_Y = .2915, (.6140, .7610), -2.029      # the tail lamps: inner end, heights, and where they end on the flank
FACE = Curve((.36, .060), (.45, .020), (.51, -.015), (.56, -.0293), (.60, -.0222), (.65, -.0133), (.70, -.0044), (.74, .0027), (.7565, .0056), (.7595, .0030), (.7625, 0), (.90, 0))


# --- The new corners of the nose -------------------------------------------------------------

# The rear edge of the amber lamp, above and below, as (x, y): above it is the 1308's own round corner, below a straight cut.
CUT_T, CUT_B = (.7160, 1.9895), (.7410, 1.9090)
LOW, HIGH = .585, .752                    # the heights of these two
WING = Curve((1.70, .7815), (1.78, .7718), (1.83, .7630), (1.87, .7530), (1.909, .7410))      # half width along the foot of the wing


def straight(x, s, z):
    """Where a point of the nose lies before the corner is cut."""
    return s - T.forward(s) * T.BOW_F * x * x - smooth(1.80, FRONT, s) * FACE(z)


@lru_cache(None)
def moved(s):
    """How far the foot of the wing moves (sideways, along the car) at a station."""
    x, y = T.wall(s) - .0045, T.true(s)
    end = T.wall(FRONT) - .0045
    end = end, straight(end, FRONT, LOW)
    if y <= 1.78:
        return 0, 0
    if y < CUT_T[1]:
        t = (y - 1.78) / (CUT_T[1] - 1.78)
        to = 1.78 + (CUT_B[1] - 1.78) * (1.6 * t - .6 * t * t)
        to = WING(to), to
    else:
        q = min((CUT_T[0] - T.wall(s)) / (CUT_T[0] - T.wall(FRONT)), 1)
        to = CUT_B[0] + (end[0] - CUT_B[0]) * q, CUT_B[1] + (end[1] - CUT_B[1]) * q
    return to[0] - x, to[1] - straight(x, s, LOW)


def warp(x, s, z):
    y, b = straight(x, s, z), T.aft(s)
    k = min(max((HIGH - z) / (HIGH - LOW), 0), 1)
    if k and s > 1.78:
        a, c = moved(s)
        x, y = x + math.copysign(a * k, x), y + c * k
    return x, y + b * T.BOW_B * x * x + smooth(REAR + .20, REAR, s) * T.LEAN_B(z), z


@lru_cache(None)
def station(q):
    """The station that crosses the amber lamp at the share q of the way from its rear edge to the headlamp."""
    lo, hi = 1.90, FRONT
    for _ in range(50):
        s = (lo + hi) / 2
        if T.wall(s) > CUT_T[0] + (T.wall(FRONT) - CUT_T[0]) * q:
            lo = s
        else:
            hi = s
    return hi


def corner(q, z, d=0.0):
    """A point on the amber lamp's surface: q runs from its rear edge (0) to the headlamp (1), d is how far out."""
    def at(q, z):
        s = station(round(min(max(q, 0), 1), 5))
        return Vector(warp(T.wall(s) - .0045 * smooth(HIGH, LOW, z), s, z))
    p = at(q, z)
    n = (at(q + .02, z) - at(q - .02, z)).cross(at(q, z + .004) - at(q, z - .004)).normalized()
    return p + n * (d if n.y > 0 else -d)


def ahead(x, z, d=0.0):
    """A point on the even face that lamps and grille lie in, without the lip of the bonnet above it."""
    return Vector((x, straight(abs(x), FRONT, min(z, .7565)) + d, z))


T.COACH = Coach(sorted([*T.STATIONS, *(station(q) for q in (0, .04))]), T.LINES, T.top, T.corner, T.across, warp, .006, .008, screen=T.GLASS_AT)
T.COACH.valley, T.COACH.cols = "flat", {None: 8, "far": 0, "tiny": 0}
T.CAR = CAR = Family(T.COACH, (T.ARCH_F, T.ARCH_B), [], T.GLASS_AT.outline(), T.BACKLIGHT, T.CAR.room, .46, None, (.016, .036, .034), (None, None), .012, .030, lips=(None, None), rubber=(TIRE, TIRE))


def block(rows, material=TRIM):
    """A solid from outlines with equally many points, one above the other."""
    n = len(rows[0])
    return solid(make("cut", [p for r in rows for p in r], [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(rows) - 1) for k in range(n)]
                      + [list(range(n)), list(range((len(rows) - 1) * n, len(rows) * n))], material))


def bays(skin):
    """What is cut out of both ends: a hollow for lamps and grille, one for each amber lamp, and a bed for the tail lamps."""
    z0, z1 = BAND
    out, heights = [], np.linspace(z0, z1, 8)
    xs = np.linspace(-.6440, .6440, 15)
    out.append(block([[ahead(x, z, -.064) for x in xs] + [ahead(.6440, z, .30), ahead(-.6440, z, .30)] for z in heights]))
    rows = []
    for z in np.linspace(z0 + .0004, z1 - .0044, 8):
        inner = [corner(q, z, -.018) for q in (0, .15, .35, .55, .75, .9, 1)]
        rim_ = corner(0, z)
        rows.append([rim_ + (rim_ - inner[0]) * 12] + inner + [ahead(.600, z, -.018), ahead(.600, z, .25)])
    out += both([block(rows)])
    for s in SIDES:
        out.append(prism([(s * x, y) for x, y in ((.3000, -2.3), (.95, -2.3), (.95, -2.0425), (.738, -2.0425), (.700, -2.056), (.3000, -2.066))], "z", .6225, .7525, TRIM))
    return out


# --- Sides -----------------------------------------------------------------------------------

STRIP = .5585
STRIPS = (.9760, .7795), (.7705, -.2300), (-.2370, -.9960)


def mouldings(skin):
    """Thick black strips in three pieces with a slanted edge above and below, the fold pressed into the doors above them, and the size of the engine on the front wings."""
    out = []
    for i, (y0, y1) in enumerate(STRIPS):
        out.append(T.bar(skin, y0, y1, STRIP, .0400, .0190, TRIM))
        # The cap over its front end is a piece of its own.
        a, b = (y0 + .002, y0 - .012) if i == 0 else (y0 + .0015, y0 - .040)
        out.append(T.bar(skin, a, b, STRIP, .0425, .0205, TIRE, (.80, 1), .02))
    fold = [(.980, .6000), *((y, .6005) for y in np.linspace(.90, -.90, 13)), (-1.005, .6010)]
    out.append(ribbon(skin, SIDE_R, fold, .0150, PAINT, .0003, step=.04, crown=.0022))
    return out


def side_badges(skin):
    out = []
    for frame in (SIDE_R, SIDE_L):
        out += badges.label(badges.spot(skin, frame, (.856, .4775), True), .046, .036, "1.6", TRIM, RIM, .023, .032, lift=.0022, bold=.03)
    return out


# --- Nose ------------------------------------------------------------------------------------

def headlamp():
    """A bright edge, a broad clear border around a deep bowl with round corners, and the upright lines of the pressed glass."""
    x0, x1, z0, z1 = LAMP_AT
    bulb = Vector((.5060, .6680))
    ring = lambda a, b, c, d, r: [p for p in rounded([(x0 + a, z0 + c), (x1 - b, z0 + c), (x1 - b, z1 - d), (x0 + a, z1 - d)], r, 4)]
    line, inside, edge = ring(0, 0, 0, 0, .006), ring(.0034, .0034, .0034, .0034, .004), ring(.0200, .0100, .0200, .0100, .020)
    rows = [[ahead(*a, -.022), ahead(*a, .0010), ahead(*a.lerp(b, .3), .0024), ahead(*b, .0022), ahead(*b, -.0010)] for a, b in zip(line, inside)]
    frame = sheet(rows + rows[:1], RIM, (0, -1, 0))
    finish(frame, 35)
    rows = [[ahead(*a, -.0010), ahead(*a.lerp(b, .5), -.0006), ahead(*b, -.0012)] for a, b in zip(inside, edge)]
    border = badges.marked(1)(sheet)(rows + rows[:1], PRESSED, (0, -1, 0))
    finish(border, 30)
    out = [frame, border] + T.reflector(ahead, edge, bulb, (.118, .084))
    a, b, low, high = x0 + .0200, x1 - .0100, z0 + .0200, z1 - .0100
    for i, x in enumerate(np.arange(a + .010, b - .006, .0068)):
        near = min(x - a, b - x)
        cut_ = .012 * smooth(.020, .004, near)
        out.append(T.hair(ahead, [(x, low + cut_ + .002), (x, .612)], .0022))
        out.append(T.hair(ahead, [(x + .012 * smooth(.40, .62, x) - .004, .616), (x, high - cut_ - .002)], .0015))
    out.append(T.hair(ahead, [(x, .614 + .010 * abs(x - .50)) for x in np.linspace(a + .004, b - .004, 7)], .0014))
    return out


def amber_lamp():
    """The lamp that is cut off at a slant: a smooth border around a field of fine level flutes, both of them following the corner of the car."""
    z0, z1 = BAND[0] + .0030, BAND[1] - .0060
    qs, zs = np.linspace(.012, .975, 9), np.linspace(z0, z1, 7)
    side, up = (lambda q: min(q - qs[0], qs[-1] - q) / (qs[-1] - qs[0])), (lambda z: min(z - z0, z1 - z))
    glass = [[corner(q, z, .0028 if 0 < i < 10 and 0 < k < 8 else -.012) for k, z in enumerate((z0, z0 + .0012, *zs[1:-1], z1 - .0012, z1))] for i, q in enumerate((qs[0], qs[0] + .015, *qs[1:-1], qs[-1] - .015, qs[-1]))]
    lens = sheet(glass, AMBER, (-.6, -1, 0))
    finish(lens, 35)
    # Flutes that only the car close by has.
    n, a, b = 34, z0 + .012, z1 - .014
    lines_ = badges.marked(6)(sheet)([[corner(q, a + (b - a) * k / n, .0031 + (.0007 if k % 2 else 0)) for k in range(n + 1)] for q in np.linspace(.13, .86, 6)], AMBER, (-.6, -1, 0))
    finish(lines_, 8)
    return [lens, lines_]


def face(parts, skin, taxi=False):
    parts += both(headlamp() + amber_lamp())
    # A bright bar above and below, five black slats between them.
    xs = np.linspace(-.3485, .3485, 15)
    for z in SLATS:
        slat = sheet([[ahead(x, z + h, d) for x in xs] for h, d in ((.0068, -.030), (.0062, -.004), (.0030, -.0012), (-.0045, -.0060), (-.0062, -.030))], TRIM, (0, -1, 0))
        parts.append(slat)
    xs = np.linspace(-.3450, .3450, 15)
    for z in BARS:
        parts.append(sheet([[ahead(x, z + h, d) for x in xs] for h, d in ((.0046, -.030), (.0042, -.001), (.0024, .0016), (-.0024, .0016), (-.0042, -.001), (-.0046, -.030))], RIM, (0, -1, 0)))
    if taxi:
        # Until the summer of 1980 the name stood on the grille.
        place = badges.Place(ahead(.2350, .6305, .0005), (0, 1, .17))
        parts += badges.label(place, .150, .030, "TALBOT", RIM, TRIM, .0205, .134, lift=.0050, slant=.16, bold=.05)
    else:
        parts += badges.talbot(badges.Place(ahead(0, .6700, -.0010), (0, 1, .17)), .0600, .0075, RIM)
        parts += badges.shadowed(badges.spot(skin, FROM_TOP, (-.445, 1.928), True), "TALBOT", .026, .135, slant=.16, bold=.05, metal=RIM)
    # The joint of the bonnet goes on down to the corner of the headlamp.
    parts += both([T.gap(skin, [(.6470, .7675), (.6462, .7600)], .0055, FROM_FRONT, .004)])


# --- Tail ------------------------------------------------------------------------------------

def tail(parts, skin, taxi=False):
    z0, z1 = TAIL_Z
    glass = T.Lens(skin, z0, z1, TAIL_X, TAIL_Y, -1, 41)
    long, high = glass.line(.5)[1], z1 - z0
    s = lambda x: (x - TAIL_X) / long
    lift, e = .0135, .0022 / high

    def field(a, b, material, cols, ends=(False, False), flute=0.0, rows=4):
        """A piece of the lamp with its walls above and below, and at an end where nothing follows."""
        ss = [(a, -.004)] * ends[0] + [(a, lift * .80 if ends[0] else lift)] + [(a + (b - a) * t, lift) for t in np.linspace(0, 1, cols + 1)[1:-1]] + [(b, lift * .80 if ends[1] else lift)] + [(b, -.004)] * ends[1]
        ts = [(0, -.004), (0, lift * .80), *((t, lift) for t in np.linspace(e, 1 - e, rows)), (1, lift * .80), (1, -.004)]
        o = sheet([[glass(u, t, min(d, h) + (flute if i % 2 and d == h == lift else 0)) for t, h in ts] for i, (u, d) in enumerate(ss)], material, (0, 1, 0))
        finish(o, 2 if flute else 30)
        return o
    right = [field(0, s(.3975), PRESSED, 24, (True, False), .00012), field(s(.3975), s(.4850), TAIL, 3), field(s(.4850), s(.5720), RED, 3), field(s(.5720), s(.6560), TAIL, 3), field(s(.6560), 1, AMBER, 12, (False, True))]
    # Fine upright flutes on the amber part, and the slot of the lamp for the number plate in the inner end.
    n = 40
    flutes = badges.marked(6)(sheet)([[glass(s(.6590) + (.985 - s(.6590)) * i / n, t, lift + .0004 + (.0005 if i % 2 else 0)) for t in (.04, .35, .65, .96)] for i in range(n + 1)], AMBER, (0, 1, 0))
    finish(flutes, 8)
    inner = glass(0, .5, .0040)
    right += [flutes, box((TAIL_X - .0006, inner.y, .6875), (.0022, .0125, .078), TIRE)]
    parts += both(right)
    T.tailgate(parts, skin)
    parts += badges.shadowed(badges.spot(skin, FROM_BACK, (-.5480, .8170)), "TALBOT", .0300, .165, metal=TIRE, slant=.0, bold=.05)
    place = badges.spot(skin, FROM_BACK, (.5490, .8170))
    text = "GL" if taxi else "GLS"
    parts += [badges.plate(place, badges.slab_of(.178, .0330, .003), TRIM, 0, .0032), badges.stroke(place.moved(.0550, 0), badges.slab_of(.060, .0250, .002), .0016, RIM, .0028, .0042, True),
              badges.word(place.moved(-.0340, 0), "1510", .0215, RIM, .092, .0030, .0044, .02), badges.word(place.moved(.0550, 0), text, .0165, RIM, .048 if len(text) == 3 else .034, .0030, .0044, .02)]
    T.plate_between(parts, on(skin, FROM_BACK), PLATE_TEXT)


# --- Bumpers ---------------------------------------------------------------------------------

HALF_F = [(.811, 1.583), (.802, 1.765), (.790, 1.900), (.772, 2.012), (.757, 2.068), (.722, 2.103), (.657, 2.118), (.400, 2.126), (0, 2.137)]
INNER_F = [(.711, 1.583), (.702, 1.760), (.692, 1.875), (.677, 1.955), (.661, 1.988), (.637, 2.007), (.596, 2.017), (.380, 2.025), (0, 2.036)]
HALF_B = [(.803, -1.520), (.804, -1.720), (.799, -1.860), (.791, -1.950), (.780, -2.015), (.760, -2.068), (.724, -2.100), (.655, -2.117), (.400, -2.133), (0, -2.142)]
INNER_B = [(.703, -1.520), (.704, -1.715), (.700, -1.835), (.693, -1.905), (.682, -1.953), (.663, -1.985), (.636, -2.003), (.590, -2.015), (.380, -2.033), (0, -2.042)]
END_F = Curve((.300, 1.745), (.330, 1.730), (.400, 1.685), (.457, 1.620), (.492, 1.588), (.530, 1.583), (.570, 1.583))
END_B = Curve((.385, -1.710), (.420, -1.640), (.465, -1.585), (.525, -1.548), (.572, -1.520))


def bumper(front, material, level=None):
    """A deep plastic skirt: a ledge, a slope, an upright face, and below a fold the lower part, which is drawn in, far in the middle and hardly at the sides."""
    half, inner, end = (HALF_F, INNER_F, END_F) if front else (HALF_B, INNER_B, END_B)
    if level:
        keep = [i for i in ((0, 2, 4, 6, 8) if front else (0, 2, 4, 6, 9))] if level == "far" else ((0, 3, 5, 8) if front else (0, 4, 6, 9))
        half, inner = [half[i] for i in keep], [inner[i] for i in keep]
    n = 0 if level else 3

    def profile(p, i, count):
        y = abs(p[1])
        if front:
            t = smooth(1.86, 2.06, y)
            foot = .075 + .195 * t, .050 + .130 * t
            rows_ = [(.564, .100), (.564, .046), (.561, .030), (.551, .0215), (.543, .0150), (.516, .002), (.498, 0), (.480, .001), (.472, .008), (.462, .022), (.395, foot[1]), (.318, foot[0]), (.318, foot[0] + .05)]
        else:
            t = smooth(1.90, 2.10, y)
            rows_ = [(.572, .100), (.572, .046), (.569, .030), (.560, .0215), (.553, .0150), (.533, .002), (.512, 0), (.487, .001), (.478, .008), (.468, .022), (.425, .033 + .044 * t), (.385, .046 + .067 * t), (.385, .096 + .067 * t)]
        return [rows_[k] for k in (0, 2, 5, 8, 10, 12)] if level else rows_
    o = wrap(plan(half, n), profile, material, inner=plan(inner, n))
    # The ends follow the wheel arches.
    y0, y1 = half[0][1], 1.80 if front else -1.84
    for v in o.data.vertices:
        if (v.co.y - y1) * y1 < 0:
            v.co.y = y1 + (v.co.y - y1) * (end(v.co.z) - y1) / (y0 - y1)
    return o


def bumpers(parts, skin, material):
    for front in (True, False):
        o, k, board = bumper(front, material), 1 if front else -1, FROM_FRONT if front else FROM_BACK
        parts.append(o)
        on_ = Skin(o)
        f = on(on_, board)
        parts += T.girdle(skin, 1.583 if front else -1.528, k, ((.5520, .0012), (.5735 if front else .5800, .0012)), TIRE)
        joint = [(.657, .550), (.657, .470), (.637, .400), (.615, .335)] if front else [(.655, .557), (.655, .478), (.640, .430)]
        right = [ribbon(on_, board, joint, .0032, TIRE, .0012, step=.015), ribbon(on_, FROM_TOP, [(.657, k * (2.085 if front else 2.080)), (.657, k * (2.050 if front else 2.045))], .0032, TIRE, .0012, step=.01)]
        for x, z in ((.408, .490),) if front else ((.515, .488),):
            right.append(turned([(-.002, .0145), (.0022, .0135), (.0022, .0110), (.0005, .0105), (.0005, 0)], 16, material, f(x, z, 0), (0, k, 0)))
        for y, z in ((1.795, .484), (1.850, .385)) if front else ((-1.740, .492), (-2.000, .492)):
            hit = SIDE_R.shoot(on_, (y, z))
            right.append(turned([(-.002, .0135), (.0022, .0125), (.0022, .0100), (.0005, .0095), (.0005, 0)], 16, material, hit[0], hit[1]))
        parts += both(right)
    parts += T.girdle(skin, -1.520, -1, ((.5835, -.0010), (.5910, .0024), (.5990, -.0010)), PAINT)
    *board_, text = number_plate(Vector((0, 2.106, .428)), False, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    parts += board_ + badges.marked(2)(lambda: [text])() + [box((x, 2.052, .430), (.030, .100, .050), TRIM, .004, 1) for x in (-.16, .16)]
    # What closes the view behind the bumpers, the tank and the engine from below, and the exhaust, which leaves on the left.
    parts += [box((0, 1.80, .455), (1.20, .20, .17), TIRE, .012, 1), box((0, -1.84, .480), (1.10, .22, .15), TIRE, .012, 1), box((0, -1.76, .365), (.88, .34, .12), TIRE, .03, 1), box((0, 1.36, .285), (.76, .46, .10), TIRE, .03, 1)]
    pipe = [Vector(p) for p in ((-.420, -1.700, .335), (-.470, -1.860, .372), (-.462, -1.980, .388), (-.430, -2.070, .378), (-.402, -2.120, .345))]
    way = (pipe[-1] - pipe[-2]).normalized()
    parts += badges.marked(1)(lambda: [tube(smooth_line(pipe, 3), .0205, RIM, 12), turned([(.0010, .0200), (.0014, .0180), (.0008, 0)], 14, TIRE, pipe[-1], way)])()


# --- Wheels ----------------------------------------------------------------------------------

def tyre():
    t = .083
    line = [(.064, .177), (.077, .198), (t, .228), (.078, .266), (.061, .290), (.030, T.RADIUS), (.026, .291), (.021, T.RADIUS)]
    return spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(line + [(-x, r) for x, r in line[::-1]])], 24)


def wheel():
    """The wheel of the GLS: a polished disc like a lid, held by twenty short spokes in a bright rim, with a hub that stands out and four long holes around it."""
    spokes, holes = 20, []
    parts = [tyre(),
             # Hub, disc with its rounded edge, and the dark ring behind the spokes.
             spin([(.0915, 0, None), (.0915, .0150, STEEL), (.0940, .0165, RIM), (.0935, .0215, RIM), (.0900, .0240, RIM), (.0600, .0270, RIM), (.0580, .0300, RIM), (.0580, .1000, RIM), (.0545, .1110, RIM), (.0440, .1180, RIM), (.0200, .1200, TRIM), (.0150, .1500, TIRE)], 28),
             spin([(.0150, .1500, None), (.0380, .1530, STEEL), (.0480, .1545, RIM), (.0600, .1600, RIM), (.0690, .1660, RIM), (.0735, .1735, RIM), (.0715, .1820, RIM), (-.060, .180, TRIM), (-.060, 0, TRIM)], 28)]
    for k in range(spokes):
        a = math.tau * (k + .5) / spokes
        out, side = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
        ring = lambda r, x, w: [Vector((x, 0, 0)) + out * r + side * w, Vector((x, 0, 0)) + out * r - side * w]
        a0, a1, b0, b1 = ring(.1160, .0460, .0042), ring(.1555, .0500, .0042), ring(.1160, .0180, .0042), ring(.1530, .0180, .0042)
        spoke = make("spoke", [*a0, *a1, *b0, *b1], [[0, 1, 3, 2], [0, 2, 6, 4], [1, 5, 7, 3]], RIM)
        for p in spoke.data.polygons:
            to = p.normal
            want = Vector((1, 0, 0)) if p.index == 0 else side if p.index == 1 else -side
            if to.dot(want) < 0:
                p.flip()
        parts.append(spoke)
    for k in range(4):
        a = math.tau * k / 4 + .35
        out, side = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
        ring = [out * (.0470 + .0125 * math.cos(b)) + side * .0078 * math.sin(b) + Vector((.0586, 0, 0)) for b in np.linspace(0, math.tau, 10, False)]
        hole_ = make("hole", ring, [list(range(10))], TIRE)
        if hole_.data.polygons[0].normal.x < 0:
            hole_.data.flip_normals()
        parts.append(hole_)
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def steel_wheel():
    """The plain steel wheel of the taxi: nine slots in raised pads, and a low dome in the middle with a small cap between its four nuts."""
    parts = [tyre(), T.pressing(),
             spin([(.0560, 0, None), (.0560, .0190, STEEL), (.0530, .0250, STEEL), (.0400, .0275, STEEL), (.0385, .0340, STEEL), (.0385, .0680, STEEL), (.0430, .0800, STEEL), (.0520, .0900, STEEL), (.0530, .1045, STEEL)], 24),
             spin([(.0355, .1490, None), (.0295, .1530, STEEL), (.0300, .1585, STEEL), (.0600, .1660, STEEL), (.0695, .1700, STEEL), (.0730, .1765, STEEL), (.0715, .1820, STEEL), (-.060, .180, TRIM), (-.060, 0, TRIM)], 28)]
    for k in range(4):
        parts.append(turned([(-.004, .0098), (.0095, .0092), (.0120, .0060), (.0120, 0)], 6, RIM, polar(.0385, .0540, math.tau * (k + .5) / 4), (1, 0, 0)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


# --- From afar -------------------------------------------------------------------------------

SIGN_AT = (.100, T.CENTRE(.100), .590)      # where a taxi's sign stands (see taxi.py)


def traffic(level, taxi=False):
    far = level == "far"
    stations = [REAR, -2.05, -1.95, -1.60, -1.20, -.95, -.20, .35, .96, 1.60, 1.90, station(0), FRONT] if far else [REAR, -2.03, -1.60, -1.15, -.95, .10, .96, 1.60, station(0), FRONT]
    k, arches = 3 if far else 6, [T.ROUGH_F, T.ROUGH_B] if far else [a[:1] + a[2:6] + a[7:] for a in (T.ROUGH_F, T.ROUGH_B)]
    arches = [[p for p in a[:-1] for _ in range(k)] + a[-1:] for a in arches]
    parts, hull = light(T.COACH, level, stations, arches, T.GLAZED[:2] + [[T.GLAZED[2][i] for i in ((0, 1, 3, 5, 9) if far else (0, 1, 3, 5))]], ((FROM_FRONT, T.GLASS_AT.outline(.030)), (FROM_BACK, T.BACKLIGHT)), CAR.inner + .01, CAR.sill)
    blacken(hull, lambda c, n, z: z < .56 and not -1.49 < c.y < 1.56, TIRE)
    z0, z1 = BAND
    black, (t0, t1), (x0, x1, a, b) = PLASTIC if taxi else TRIM, TAIL_Z, LAMP_AT
    parts += [decal(hull, FROM_FRONT, box_of(-x0, x0, z0, z1), TRIM, .010), decal(hull, FROM_BACK, box_of(-.235, .235, .633, .733), TRIM, .004)]
    parts += [decal(hull, FROM_FRONT, box_of(-.345, .345, z - .005, z + .005), RIM, .013) for z in BARS]
    # The lamps lie on the exact face: laid over the coarse skin, they tore where it turns the corner.
    right = [sheet([[ahead(x, z, .012) for x in (x0, (x0 + x1) / 2, x1)] for z in (a, b)], LAMP, (0, -1, 0)),
             sheet([[corner(q, z, .012) for q in (0, .33, .66, 1)] for z in (z0 + .003, z1 - .006)], AMBER, (-.6, -1, 0)),
             decal(hull, SIDE_R, box_of(-2.20, TAIL_Y, t0, t1), AMBER, .004), decal(hull, FROM_BACK, box_of(TAIL_X, .3975, t0, t1), PRESSED, .005), decal(hull, FROM_BACK, box_of(.3975, .656, t0, t1), TAIL, .005),
             decal(hull, FROM_BACK, box_of(.656, .740, t0, t1), AMBER, .005)]
    if far:
        right += [decal(hull, SIDE_R, [(.98, STRIP - .020), (-.99, STRIP - .020), (-.99, STRIP + .020), (.98, STRIP + .020)], TRIM, .006), box((.862, .505, .985), (.130, .062, .100), TRIM)]
    parts += both(right)
    return [o for o in parts if o] + [bumper(True, black, level), bumper(False, black, level), box((0, 2.106, .428), (.47, .012, .100), TRIM)] + (cab.light(*SIGN_AT, level) if taxi else [])


def build(taxi=False):
    parts, panes = [], []
    skin, screen = T.shell(parts, panes, bays, True)
    parts += both(T.sides(skin) + mouldings(skin)) + T.lid(skin, screen) + ([] if taxi else T.aerial(skin) + side_badges(skin))
    parts += door_mirror((.862, .505, .985), (.145, .070, .108), TRIM, (.750, .575, .935), turn=-.14, bevel=.020)
    parts.append(T.filler(skin))
    face(parts, skin, taxi)
    tail(parts, skin, taxi)
    bumpers(parts, skin, PLASTIC if taxi else TRIM)
    T.interior(parts, skin)
    if taxi:
        parts += cab.roof_sign(skin, *SIGN_AT) + cab.permit(skin, .880, .655, "3 186") + cab.meter(.330, .905)
    return done(parts, panes, steel_wheel() if taxi else wheel())


def export(taxi=False):
    global PLATE_TEXT
    PLATE_TEXT = "619 DHM 75" if taxi else "614 DHR 75"
    run(Spec("talbot1510_taxi" if taxi else "talbot1510", T.AXLE, T.RADIUS, .166, T.TRACK, .183, lambda p: True, lift=.016, far_only=lambda level: traffic(level, taxi), disc=STEEL if taxi else RIM, far_glass=False), lambda: build(taxi))


if __name__ == "__main__":
    export()
