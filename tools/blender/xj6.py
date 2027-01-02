"""Jaguar XJ6 4.2, Series III of 1982. Run as in carkit.py. Its sister with twelve cylinders, the Sovereign H.E. (`xj12.py`), shares everything but what it changes there.

Measured in eight photos of one car at once (cameras solved together, usual error 2 to 4 pixels) and two from high up of another one. What makes the shape: no straight line anywhere. The belt
falls towards the doors and rises again over the rear wheels; both wings are soft crowns; the bonnet has a raised middle between two creases and a low crown over each inner lamp, so that
four round lamps look out of four soft lips; the roof of 1979 is long, flat and sharp at the rain gutter; and the tail sinks between two tall lamps.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import functools
import badges
from family import *
from classic_wheels import mesh, polar, spin
from audi80 import Way, band_of, gap, laid, leaning, swept
from renault20 import frame_of
from f275 import inside, soft, swell

AXLE, TRACK, RADIUS, TIRE_W, LIP = 1.4325, (.7365, .744), .325, .205, .2035
FRONT, REAR = 2.150, -2.518
PLATE_TEXT = "318 EWK 75"

# --- the skin -------------------------------------------------------------------------------------------------------------------
# All curves are in true coordinates (y as in a photo). The stations of the skin are bent at both ends and at the windscreen: `true` says where a point of a
# station really lies, and every line looks for its own place there.
SCREEN = Windscreen((.600, .285, 1.262, .034, .045), (.7275, .629, .916, .273, .043), (.700, .852, .085), pillar=((.743, .90), (.635, 1.262)), seal=.022, round=(.052, .045), tight=.014,
                    level=(.80, .90), back=.35, ahead=.60, curl=.70, reach=1.04)
BOW_NOSE = Curve((0, 0), (.20, .003), (.27, .008), (.30, .022), (.318, .041), (.335, .0435), (.40, .045), (.50, .0465), (.525, .049), (.546, .0665), (.56, .0675), (.62, .068), (.66, .069), (.70, .074), (.73, .080), (.75, .088), (.77, .100), (.80, .112), (.90, .128))
BOW_TAIL = Curve((0, 0), (.30, .001), (.47, .003), (.535, .005), (.60, .010), (.64, .022), (.66, .034), (.70, .052), (.80, .062))
# How far both ends lie behind their foremost line at each height. Under the bumpers the panels run away below the car.
LEAN_F = Curve((.215, .105), (.26, .088), (.30, .075), (.35, .060), (.39, .048), (.43, .036), (.50, .016), (.533, .008), (.57, 0), (.67, 0), (.72, .003))
LEAN_B = Curve((.38, .060), (.42, .034), (.46, .018), (.50, .006), (.54, 0), (.80, 0))


def ahead(s):
    return min(max((s - 1.00) / (FRONT - 1.00), 0), 1) ** 1.5


def behind_us(s):
    return min(max((-1.90 - s) / (-1.90 - REAR), 0), 1) ** 1.5


def ends(x, y, z):
    """The bend of nose and tail; the windscreen has already done its part."""
    a = min(abs(x), .90)
    if y > 1.00:
        lean = LEAN_F(z) * (1 + 3 * a * a)
        y -= ahead(y) * BOW_NOSE(a) + smooth(FRONT - .30 - 1.8 * lean, FRONT, y) * lean      # spread over enough stations, or they would overtake each other
    if y < -1.40:
        lean = LEAN_B(z) * (1 + .4 * a * a)
        y += behind_us(y) * BOW_TAIL(a) + smooth(REAR + .30 + 1.8 * lean, REAR, y) * lean
    return x, y, z


def true(x, s, z):
    return ends(abs(x), s - SCREEN.swept(abs(x), s) * smooth(*SCREEN.level, z), z)[1]


# The flank: a soft oval from the waist up to the crest of the wings or the belt. Its half width is measured at the thin painted line along the car, which every side photo shows.
LINE_Z = Curve((-2.45, .740), (-2.28, .749), (-2.00, .775), (-1.85, .783), (-1.60, .792), (-1.25, .800), (-.80, .7995), (0, .798), (.40, .792), (.80, .782), (1.20, .768), (1.40, .762), (1.67, .745), (1.90, .725))
LINE_X = Curve((-2.20, .745), (-2.10, .760), (-2.00, .776), (-1.90, .788), (-1.80, .799), (-1.70, .810), (-1.60, .819), (-1.40, .827), (-1.20, .829), (-1.00, .830), (-.60, .836), (-.40, .842), (-.20, .854), (0, .865), (.20, .870),
               (.40, .872), (.60, .870), (.80, .866), (1.00, .855), (1.20, .845), (1.40, .836), (1.60, .822), (1.70, .813), (1.80, .804), (1.90, .795))
WAIST = Curve((-2.50, .600), (-2.20, .630), (-1.90, .660), (-1.40, .680), (1.50, .680), (1.80, .660), (2.00, .630), (2.10, .616))
ROUND = Curve((-2.50, 2.3), (-1.60, 2.4), (-1.20, 2.2), (-.50, 2.05), (.50, 2.1), (1.00, 2.3), (1.40, 2.5), (1.90, 2.4), (2.10, 2.1))
CREST = Curve((-2.52, .777), (-2.50, .780), (-2.48, .786), (-2.45, .798), (-2.42, .808), (-2.38, .818), (-2.30, .834), (-2.15, .860), (-2.00, .883), (-1.85, .904), (-1.70, .9235), (-1.55, .934), (-1.40, .9345), (-1.25, .929), (-1.10, .924), (-.80, .919), (0, .914), (.40, .908),
              (.60, .901), (.70, .893), (.85, .885), (1.00, .873), (1.20, .8545), (1.40, .837), (1.60, .8195), (1.75, .802), (1.90, .783), (2.00, .7655), (2.05, .753), (2.08, .741), (2.10, .727), (2.112, .712))
CENTRE_X = Curve((-2.50, .585), (-2.30, .600), (-2.00, .620), (-1.70, .635), (-1.50, .645), (-1.35, .665), (-1.20, .690), (-1.00, .700), (.60, .700), (1.00, .712), (1.20, .700), (1.40, .690), (1.60, .680), (1.90, .665), (2.10, .655))
EDGE_X = Curve((-2.50, .597), (-2.00, .632), (-1.70, .648), (-1.60, .656), (-1.50, .675), (-1.44, .697), (-1.324, .728), (-1.20, .742), (-1.10, .750), (0, .752), (.60, .750), (.75, .735), (.90, .730), (1.00, .726), (1.20, .712), (1.40, .702), (1.60, .692), (1.90, .677), (2.10, .667))
BOTTOM = Curve((-2.52, .452), (-2.40, .448), (-2.34, .436), (-2.29, .402), (-2.24, .372), (-2.19, .353), (-2.06, .338), (-1.93, .322), (-1.85, .316), (-1.74, .311), (-1.68, .290), (-1.04, .270), (-.60, .265), (0, .255), (.80, .245), (1.03, .243), (1.60, .238), (1.79, .226), (1.90, .222), (2.02, .216), (FRONT, .215))
# The middle of the car: roof, rear window down to the lid of the boot; the lid; and the bonnet.
SPINE = Curve((-1.690, .935), (-1.567, 1.031), (-1.483, 1.097), (-1.400, 1.164), (-1.320, 1.233), (-1.250, 1.285), (-1.215, 1.304), (-1.190, 1.3095), (-1.140, 1.315), (-1.00, 1.332), (-.80, 1.349), (-.60, 1.360), (-.40, 1.366), (-.25, 1.366), (-.10, 1.361), (.04, 1.354), (.185, 1.341), (.30, 1.326), (.34, 1.317))
LID = Curve((-2.518, .757), (-2.517, .768), (-2.512, .781), (-2.503, .7905), (-2.488, .7985), (-2.465, .8075), (-2.44, .8165), (-2.40, .828), (-2.25, .862), (-2.15, .886), (-2.05, .906), (-1.95, .929), (-1.87, .946), (-1.80, .959), (-1.69, .970), (-1.55, .978))
LID_FALL = Curve((-2.42, -.004), (-2.35, 0), (-2.25, .012), (-2.05, .030), (-1.85, .047), (-1.70, .049), (-1.55, .046))      # how much lower it is at its side than in the middle
LID_X = Curve((-2.50, .525), (-2.42, .534), (-2.35, .542), (-2.25, .553), (-1.85, .585), (-1.69, .600))
HOOD = Curve((.88, .9265), (.92, .924), (1.10, .910), (1.20, .9035), (1.40, .889), (1.60, .868), (1.75, .843), (1.90, .8155), (2.00, .794), (2.05, .778), (2.10, .761), (2.15, .742))
# The bonnet from its middle outwards: the crease, the valley, the crown above the inner lamp, and the joint at the wing.
CREASE_X = Curve((1.00, .250), (1.20, .230), (1.40, .206), (1.60, .183), (1.75, .166), (1.90, .148), (2.00, .134), (2.10, .121))
CREASE_H = Curve((.95, .0070), (1.40, .0062), (1.75, .0050), (2.00, .0042), (2.10, .0030))
VALLEY = [Curve(*[(p[0], p[k]) for p in ((.88, .634, .9080), (1.00, .620, .8915), (1.20, .585, .8695), (1.40, .546, .853), (1.60, .499, .835), (1.75, .457, .818), (1.90, .410, .7965), (2.00, .376, .7755), (2.05, .358, .7620), (2.10, .333, .7420))]) for k in (1, 2)]
CROWN = [Curve(*[(p[0], p[k]) for p in ((.88, .664, .9050), (1.00, .655, .8870), (1.20, .620, .8645), (1.40, .575, .8490), (1.60, .530, .8345), (1.75, .500, .8210), (1.90, .473, .8010), (2.00, .460, .7845), (2.05, .450, .7680), (2.08, .440, .7550), (2.10, .430, .7420), (2.11, .425, .7310))]) for k in (1, 2)]
JOINT = [Curve(*[(p[0], p[k]) for p in ((.850, .691, .8980), (1.00, .690, .8785), (1.20, .669, .8515), (1.40, .638, .8280), (1.60, .611, .8030), (1.75, .591, .7830), (1.90, .572, .7580), (2.00, .558, .7370), (2.05, .548, .7220), (2.109, .533, .6970))]) for k in (1, 2)]

LINE_X, CENTRE_X, EDGE_X, ROUND = [soft(c, r) for c, r in ((LINE_X, .15), (CENTRE_X, .15), (EDGE_X, .15), (ROUND, .2))]
WAIST, CREST = soft(WAIST, .12), soft(CREST, .05)


def oval(w, h, c, m, e, n):
    """The flank above the waist: half width w at the height h, curving in to e at the crest c. Gives a function of the share 0 to 1, and one of the height."""
    last = math.acos(min(max((e - m) / (w - m), 0), 1) ** (n / 2))
    high = (c - h) / math.sin(last) ** (2 / n)

    def share(t):
        a = last * t
        return m + (w - m) * math.cos(a) ** (2 / n), h + high * (math.sin(a) ** (2 / n) if t else 0)

    def at_height(z):
        s = min(max((z - h) / high, 0), 1) ** (n / 2)
        return m + (w - m) * max(1 - s * s, 0) ** (1 / n)
    return share, at_height


def _half(y):
    """Half width at the waist, so that the flank passes through the measured line."""
    lo, hi = LINE_X(y), .95
    for _ in range(40):
        w = (lo + hi) / 2
        if oval(w, WAIST(y), CREST(y), CENTRE_X(y), EDGE_X(y), ROUND(y))[1](LINE_Z(y)) < LINE_X(y):
            lo = w
        else:
            hi = w
    return (w + .885 - math.sqrt((w - .885) ** 2 + 1e-4)) / 2 + .0006       # the published width, without an edge where that begins to hold


WIDTH = soft(Curve(*[(float(y), _half(float(y))) for y in np.linspace(-2.15, 1.85, 41)], (-2.50, .655), (-2.48, .672), (-2.45, .690), (-2.40, .710), (-2.30, .735), (-2.22, .7545), (1.90, .807), (1.95, .800), (2.00, .790), (2.05, .775), (2.08, .765), (2.10, .740)), .10)


# The side of the cabin is a plane that leans in. Its upper edge is the rain gutter and behind that the side of the rear window, towards which the pillar turns inwards.
RIDGE = [soft(Curve(*[(p[0], p[k]) for p in ((-1.700, .636, .9250), (-1.600, .643, .9370), (-1.524, .648, .9500), (-1.485, .655, .9700), (-1.440, .652, 1.0000), (-1.379, .638, 1.0500), (-1.324, .621, 1.1000), (-1.270, .603, 1.1500), (-1.240, .592, 1.1780), (-1.200, .577, 1.2130),
                                             (-1.160, .574, 1.2410), (-1.100, .590, 1.2590), (-1.030, .608, 1.2735), (-.950, .6215, 1.2870), (-.850, .6265, 1.2970), (-.600, .6270, 1.3030), (-.300, .6270, 1.3050), (.120, .6270, 1.2970), (.300, .6270, 1.2800))]), .05) for k in (1, 2)]


def pane(z):
    return .745 - .29 * (z - .894)


def side(y, z):
    """Half width of the cabin: even up to the line where the pillar begins to turn in, then more and more, so that it meets its upper edge."""
    foot, rx, rz = CREST(y), RIDGE[0](y), RIDGE[1](y)
    below = max(pane(foot) - EDGE_X(y) + .003, 0)
    begin = 1.05 + .87 * (y + 1.21)
    begin = min((begin + foot + math.sqrt((begin - foot) ** 2 + .0016)) / 2, rz - .05)
    u = min(max((z - begin) / (rz - begin), 0), 1)
    return pane(z) - below - (pane(rz) - rx - below) * u ** 1.8


def lid_of_boot(x, y):
    """The lid, and beside it the inner side of the wing up to its crest."""
    a, l, d, j, e = abs(x), LID(y), LID_FALL(y), LID_X(y), EDGE_X(y)
    if a <= j:
        u = a / j
        return l - d * (.5 * u * u + .5 * u ** 4)
    t, low = min((a - j) / (e - j), 1), l - d
    return low + (CREST(y) - low) * (1 - (1 - t) ** 2)


def roof(x, y):
    """Roof, rear window and boot, which meet in soft hollows. The roof is flat and falls quickly towards the gutter; the rear window is bent even less until close to its side."""
    a = abs(x)
    k = smooth(-1.02, -1.178, y)
    u = min(a / RIDGE[0](y), 1.05)
    z = SPINE(y) - 1.3 * max(-1.69 - y, 0) - (SPINE(y) - RIDGE[1](y)) * ((1 - k) * (.476 * u * u + .524 * u ** 6) + k * (.35 * u * u + .65 * u ** 8))
    if y < -1.30:
        deck = lid_of_boot(a, y)
        z = swell(z, deck, .012) if y > -1.78 else deck
    return z


@functools.lru_cache(None)
def _bonnet(y):
    xc, h, step = CREASE_X(y), HOOD(y), CREASE_H(y)
    (vx, vz), (kx, kz), (jx, jz) = [[c(y) for c in p] for p in (VALLEY, CROWN, JOINT)]
    z0 = h - .002 - step
    mid = xc + .016 + .5 * (vx - xc - .016)
    q = .5
    return Curve((xc + .016, z0), (mid, z0 + .52 * (vz - z0)), (vx, vz), (kx, kz), (kx + q * (jx - kx), kz - .30 * (kz - jz)), (kx + .8 * (jx - kx), kz - .68 * (kz - jz)), (jx, jz)), xc, h, step, (jx, jz)


def bonnet(x, y):
    a = abs(x)
    curve, xc, h, step, (jx, jz) = _bonnet(round(y, 5))
    if a >= jx:
        c, top_ = CENTRE_X(y), CREST(y)
        return top_ - (top_ - jz) * max((c - a) / max(c - jx, .004), 0) ** 1.9
    if a >= xc + .016:
        return curve(a)
    return h - .002 * min(a / xc, 1) ** 2 - step * smooth(xc - .005, xc + .016, a)


def top(x, y):
    """Seen from above. Between roof and bonnet the windscreen says where the skin lies."""
    return roof(x, y) if y < (SCREEN.y(0, x) + SCREEN.y(1, x)) / 2 else bonnet(x, y)


def place(row):
    """A line of the flank as two functions of the station. row(y) gives (x, z) at the true place."""
    @functools.lru_cache(None)
    def at_(s):
        x, z = row(s)
        for _ in range(18):
            y = true(x, s, z)
            a, b = row(y)
            x, z = (x + a) / 2, (z + b) / 2
        return x, z
    return lambda s: at_(s)[1], lambda s: at_(s)[0]


def low(t):
    """Below the waist (1) down to the lower edge (0), drawn in more and more. Ahead of the front wheel the corner of the nose is rolled in below."""
    def row(y):
        b, w, h = BOTTOM(y), WIDTH(y), WAIST(y)
        z = b + (h - b) * t
        return w - .075 * ((h - z) / .43) ** 1.75 - .060 * smooth(1.50, 1.78, y) * max((.365 - z) / .14, 0) ** 1.8, z
    return row


def shoulder(t):
    """From the waist (0) up to the crest (1)."""
    return lambda y: oval(WIDTH(y), WAIST(y), CREST(y), CENTRE_X(y), EDGE_X(y), ROUND(y))[0](t)


def sail(t):
    """The side of the cabin from the belt (0) up to the gutter or the rear window (1), and on beyond it. Beside bonnet and boot these rows only carry the crest of the wing on."""
    def row(y):
        foot, e = CREST(y) + .0006, EDGE_X(y)
        rx, rz = RIDGE[0](y), RIDGE[1](y)
        flat_ = max(smooth(-1.55, -1.70, y), smooth(.35, .55, y))
        rx, rz = rx + (e - .012 - rx) * flat_, max(rz + (foot + .0014 - rz) * flat_, foot + .0014)
        z = foot + (rz - foot) * t
        x = side(y, min(z, rz)) - max(t - 1, 0) * .012
        return x + (e - .0015 - .0105 * t - x) * flat_, z
    return row


LOW, SHOULDER = (0, .06, .13, .22, .32, .45, .60, .73, .87), (0, .12, .24, .36, .48, .60, .70, .79, .87, .94, 1)
SAIL = (0, .14, .29, .44, .58, .71, .84, 1.0, 1.2)
LINES = [Line(*place(low(t)), 1, fine=t in (.06, .13, .22, .32, .60, .87)) for t in LOW] + [Line(*place(shoulder(t)), 1, fine=t in (.12, .36, .60, .79, .94)) for t in SHOULDER]
EDGE_ROW, RIDGE_ROW = len(LINES) - 1, len(LINES) + len(SAIL) - 2


def above(line, crest, t):
    """A row of the sail panel. On a bent station it lies further back than the crest of the wing, which falls there: it must stay above it all the same."""
    return Line(lambda s: max(line.z(s), crest(s) + .0006 + .0014 * t), line.x, 1, fine=t in (.14, .29, .44, .71))


LINES += [above(Line(*place(sail(t))), LINES[EDGE_ROW].z, t) for t in SAIL]


def corner(s):
    """The roof turns sharply into the gutter; behind it the pillar turns softly into the rear window. The crests of the wings are drawn by the lines."""
    if s > .35 or s < -1.60:
        return .010, .0010
    k = smooth(-1.00, -1.15, s)
    return .030 - .012 * k, min(.011 + .002 * k, max((LINES[RIDGE_ROW].z(s) - LINES[EDGE_ROW].z(s)) * .7, .0010))


def station_top(x, s):
    """`top` as a function of the station."""
    x = abs(x)
    y = s
    if s > 1.00:
        y -= ahead(s) * BOW_NOSE(x)
    if s < -1.90:
        y += behind_us(s) * BOW_TAIL(x)
    return top(x, y)


PLAIN = (0, .012, .026, .042, .062, .086, .114, .146, .182, .222, .268, .318, .372, .43, .49, .555, .625, .70, .775, .85, .925, 1)


def across(s):
    """The columns of the bonnet lie where its crowns, creases and joints are; roof and boot have theirs closer together towards the side."""
    k = smooth(SCREEN.foot, SCREEN.sill, s)
    if not k:
        return PLAIN
    y = s - ahead(s) * BOW_NOSE(.45)
    far = EDGE_X(y) - .010
    xc, vx, kx, jx = CREASE_X(y), VALLEY[0](y), CROWN[0](y), JOINT[0](y)
    own = [far] + [jx + (far - jx) * t for t in (.78, .56, .36, .18, .05)] + [jx] + [kx + (jx - kx) * t for t in (.94, .80, .60, .35)] + [kx, (kx + vx) / 2, vx] + [xc + .016 + (vx - xc - .016) * t for t in (.72, .44, .18)] + [xc + .016, xc + .005, xc - .006, xc * .5, 0]
    return [a + (1 - x / far - a) * k for a, x in zip(PLAIN, own)]


STATIONS = [*np.linspace(REAR, -2.40, 8), *np.linspace(-2.35, -1.72, 11), *np.linspace(-1.68, -1.02, 20), *np.linspace(-.95, .12, 9), *np.linspace(1.00, 1.84, 13), *np.linspace(1.89, 2.07, 8), *np.linspace(2.086, FRONT, 8)]


class Body(Coach):
    """The top runs so evenly over the crest of a wing that no search finds the edge between flank and top there: the lines say where it is."""
    def edge(self, y, x):
        return at(LINES[EDGE_ROW].z, y) if y > SCREEN.sill + .03 else at(LINES[RIDGE_ROW].z, y) if y < SCREEN.head - .40 else super().edge(y, x)


COACH = Body(STATIONS, LINES, station_top, corner, across, ends, .012, .012, screen=SCREEN)
COACH.valley = "level"
COACH.cols.update({None: [.10, .20, .30, .365, .405, .432, .46, .56, .665, .700, .722, .742, .80, .87, .92, .96, 1]})

ARCH_F = [(1.022, .150), (1.030, .240), (1.044, .352), (1.065, .455), (1.100, .532), (1.150, .602), (1.200, .645), (1.250, .674), (1.300, .693), (1.370, .704), (1.435, .709), (1.500, .704), (1.550, .693), (1.600, .675), (1.655, .641), (1.704, .600), (1.748, .538), (1.774, .476), (1.788, .393), (1.791, .300), (1.786, .150)]
ARCH_B = [(-1.030, .150), (-1.042, .272), (-1.057, .350), (-1.068, .425), (-1.087, .490), (-1.121, .545), (-1.168, .586), (-1.226, .622), (-1.284, .643), (-1.363, .658), (-1.447, .6615), (-1.532, .658), (-1.590, .651), (-1.652, .635), (-1.710, .607), (-1.758, .573), (-1.785, .533), (-1.785, .476), (-1.768, .397), (-1.735, .315), (-1.690, .150)]
ARCH_F, ARCH_B = ([tuple(p) for p in smooth_line(a[::-1], 2)] for a in (ARCH_F, ARCH_B[::-1]))

# --- openings ------------------------------------------------------------------------------------------------------------------
# The side windows: the outer and the inner edge of their bright frames, and the lower edge of the strip along the belt.
FRONT_OUT = [(-.250, 1.293), (-.098, 1.290), (.024, 1.287), (.110, 1.282), (.171, 1.273), (.207, 1.262), (.244, 1.241), (.280, 1.211), (.329, 1.168), (.402, 1.106), (.500, 1.021), (.590, .9380)]
FRONT_IN = [(-.250, 1.278), (-.098, 1.276), (.024, 1.270), (.110, 1.262), (.171, 1.248), (.207, 1.229), (.244, 1.205), (.293, 1.162), (.390, 1.077), (.500, .979), (.5686, .9150)]
REAR_OUT = [(-1.207, .927), (-1.226, .946), (-1.240, .998), (-1.229, 1.034), (-1.183, 1.085), (-1.098, 1.156), (-1.012, 1.229), (-.963, 1.263), (-.915, 1.277), (-.768, 1.287), (-.524, 1.293), (-.317, 1.299)]
REAR_IN = [(-1.185, .944), (-1.201, .956), (-1.217, .998), (-1.207, 1.028), (-1.165, 1.077), (-1.073, 1.156), (-.988, 1.226), (-.933, 1.251), (-.894, 1.258), (-.768, 1.271), (-.524, 1.280), (-.320, 1.283)]
BELT = Curve((-1.215, .937), (-.80, .923), (0, .918), (.60, .908))
WINDOW_F = [(-.193, BELT(-.19) + .010, .006), (-.250, 1.277, .006), *FRONT_IN[1:-1], (.560, BELT(.56) + .010, .010)]
WINDOW_B = [(-1.170, BELT(-1.17) + .010, .012), *REAR_IN[2:-1], (-.325, 1.282, .006), (-.300, BELT(-.30) + .010, .006)]
BACK_OUT = [(0, -1.215), (.20, -1.212), (.40, -1.203), (.50, -1.195), (.532, -1.1925), (.553, -1.196), (.568, -1.208), (.580, -1.228), (.602, -1.277), (.621, -1.324), (.638, -1.379), (.652, -1.440), (.6555, -1.485), (.647, -1.524), (.625, -1.560), (.580, -1.592), (.500, -1.622), (.400, -1.650), (.300, -1.669), (.200, -1.681), (0, -1.690)]
# The rear window is drawn on a board that faces it.
SLOPE = Frame((0, -2, 2), (1, 0, 0), (0, .62, -.785), (0, .785, .62))


def on_board(points):
    """(x, y) on the car to the board of the rear window."""
    out = []
    for x, y in points:
        p = Vector((x, y, roof(x, y))) - SLOPE.o
        out.append((p.dot(SLOPE.u), p.dot(SLOPE.v)))
    return out


def drawn_in(outline, by):
    """A closed outline moved inwards, without the loops that this makes in corners tighter than the way."""
    pts = [Vector(p[:2]) for p in outline]

    def far(q):
        return min((q - a - (b - a) * min(max((q - a).dot(b - a) / max((b - a).length_squared, 1e-12), 0), 1)).length for a, b in zip(pts, pts[1:] + pts[:1]))
    return [tuple(q) for q in badges.grown([tuple(p) for p in pts], -by) if far(Vector(q)) > by * .985]


BACK_FRAME = [tuple(p) for p in mirror_x(on_board([p[:2] for p in smooth_line(BACK_OUT, 2)]))]
BACKLIGHT = drawn_in(BACK_FRAME, .022)
CAR = Family(COACH, (ARCH_F, ARCH_B), [WINDOW_F, WINDOW_B], SCREEN.outline(), BACKLIGHT, room=(-1.55, .70, .250, (-.86, .560)), inner=.54, sill=None, seal=(.014, .022), round_glass=.02, round_screen=.05, foot=.225, bowed=True)


def oval_of(x, z, a, b, n):
    return [(x + a * math.cos(math.tau * i / n), z + b * math.sin(math.tau * i / n)) for i in range(n)]


def wider(path, d=.017):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, high = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, high, p[1]))) for p in path]


def evenly(pts, step):
    """The same line with points at even distances."""
    long = [0]
    for a, b in zip(pts, pts[1:]):
        long.append(long[-1] + (b - a).length)
    return [Vector([float(np.interp(s, long, [p[k] for p in pts])) for k in range(len(pts[0]))]) for s in np.linspace(0, long[-1], int(long[-1] / step) + 2)]


def flare(skin, path, foot, high):
    """The lip over a wheel: a rounded edge three centimetres wide that stands off the flank and falls to it in a soft hollow. high: how far it stands out above the wheel."""
    pts, rows = evenly([p for p in smooth_line(path, 24) if p[1] > foot], .050), []
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        k = high * (.35 + .65 * smooth(.30, .58, p[1]))
        row = []
        for u, h in ((0, -.045), (0, .10), (0, .55), (.0022, .86), (.0065, 1.0), (.015, .93), (.024, .60), (.032, .24), (.041, .05), (.050, -.05)):
            hit = SIDE_R.shoot(skin, p + out * u)
            if hit:
                row.append(hit[0] + Vector((h * k if h > -.04 else h, 0, 0)))
        if len(row) == 10:
            rows.append(row)
    o = sheet(rows, PAINT, SIDE_R.d)
    o.data.materials.append(mat(TIRE))
    for i, f in enumerate(o.data.polygons):
        if i % 9 == 0:     # the metal is folded in by a finger's breadth, and behind that it is black
            f.material_index = 1
    finish(o, 60)
    return o


# The four lamps: middle (x, z), radius of the painted opening and of the glass, and where the lip stands. The outer ones lie a little further back, as the nose does.
LAMPS = ((.660, .612, .1030, .0880, 2.0870), (.4245, .620, .0870, .0710, 2.1090))
# The chrome shell of the grille, from the middle of its upper side around the corner to the middle of the foot (x, z): outer edge, opening.
SHELL_OUT = [(0, .7480), (.120, .7455), (.250, .7320), (.2850, .7200), (.3030, .7030), (.3110, .6800), (.3130, .6420), (.3050, .5790), (.3010, .5260), (.2960, .5080), (.2850, .4945), (.2630, .4840), (.120, .4805), (0, .4800)]
SHELL_IN = [(0, .7120), (.120, .7100), (.245, .7025), (.2680, .6960), (.2810, .6850), (.2885, .6690), (.2915, .6320), (.2860, .5600), (.2830, .5330), (.2780, .5200), (.2690, .5105), (.2550, .5060), (.120, .5050), (0, .5050)]


def shell_y(z):
    """The front of the grille leans back towards its foot; the upper side of the shell runs back to the bonnet."""
    return 2.190 + .33 * (z - .70) - .034 * smooth(.708, .750, z) ** 1.5


# The bumpers seen from above, from the middle to their ends at the wheels.
BUMP_F = [(0, 2.295), (.120, 2.2945), (.200, 2.292), (.262, 2.2862), (.276, 2.2846), (.290, 2.2828), (.400, 2.262), (.570, 2.215), (.660, 2.190), (.720, 2.165), (.770, 2.125), (.805, 2.070), (.825, 2.000), (.838, 1.900), (.842, 1.830)]
BUMP_B = [(0, -2.6340), (.150, -2.6325), (.310, -2.6250), (.437, -2.613), (.600, -2.585), (.670, -2.555), (.715, -2.510), (.745, -2.440), (.775, -2.300), (.805, -2.120), (.830, -1.980), (.845, -1.840), (.845, -1.800)]
FOGS = (.311, .436, .453, .503)      # the red fog lamps: x and z of both ends
LAMP_B = [(.530, .7415), (.550, .7432), (.566, .7500), (.580, .7580), (.594, .7635), (.604, .7600), (.614, .7490), (.6240, .7330), (.6325, .7060), (.6370, .6800), (.6390, .6520), (.6395, .6240), (.6390, .5960), (.6370, .5670), (.6320, .5620), (.4720, .5620), (.4670, .5660), (.4490, .5960), (.4760, .6260), (.4985, .6485), (.5145, .6700), (.5255, .6925), (.5290, .7140), (.5300, .7300)]
PANEL_B = (.264, .607, .743)       # the recess for the plate: half its width, and its heights


# The painted aprons below the bumpers, from the middle of the car outwards: the height of their upper edge, hidden by the rubber, then at each place the upper edge (x, y) and the
# lower one (x, y, z), and at the end the places where they go over into the flank (y, z of the lower edge). Measured in the photos from the side, from in front, from behind and in the quarter photos.
APRON_F = (.412, [(0, 2.155, 0, 2.015, .246), (.150, 2.153, .150, 2.013, .245), (.300, 2.145, .290, 2.003, .243), (.450, 2.120, .430, 1.980, .239), (.580, 2.072, .545, 1.945, .238), (.680, 2.012, .632, 1.918, .241),
                  (.745, 1.950, .692, 1.892, .248), (.782, 1.892, .719, 1.866, .256)], [(1.843, .258), (1.800, .258)])
APRON_B = (.452, [(0, -2.525, 0, -2.485, .343), (.250, -2.520, .250, -2.480, .344), (.450, -2.505, .440, -2.465, .346), (.580, -2.475, .565, -2.435, .349), (.660, -2.420, .645, -2.385, .352), (.715, -2.330, .698, -2.300, .352),
                  (.740, -2.220, .727, -2.205, .350)], [(-2.125, .345), (-2.085, .341)])


def apron(skin, table, power):
    """A panel that stands upright below the bumper and curls under the car at its foot."""
    top_, cols, flank = table
    s = 1 if cols[0][1] > 0 else -1
    ts = (0, .2, .4, .58, .74, .87, .96, 1)
    curves = [Curve(*[(i, c[k]) for i, c in enumerate(cols)]) for k in range(5)]
    rows = []
    for u in np.linspace(0, len(cols) - 1, 2 * len(cols) - 1):
        xt, yt, xb, yb, zb = [c(float(u)) for c in curves]
        rows.append([Vector((xt + (xb - xt) * t ** power, yt + (yb - yt) * t ** power, top_ + (zb - top_) * t)) for t in ts])
    for y, zb in flank:
        rows.append([SIDE_R.shoot(skin, (y, top_ + (zb - top_) * t))[0] + Vector((.0006, 0, 0)) for t in ts])
    for i, r in enumerate(rows):
        way = (rows[min(i + 1, len(rows) - 1)][7] - rows[max(i - 1, 0)][7])
        q = Vector((-way.y, way.x, 0)).normalized()
        q = q if q.dot(Vector((-r[7].x, s * 1.4 - r[7].y, 0))) > 0 else -q
        r += [r[7] + q * .012 + Vector((0, 0, .002)), r[7] + q * .050 + Vector((0, 0, .016))]
    o = sheet([[Vector((-p.x, p.y, p.z)) for p in r] for r in rows[:0:-1]] + rows, PAINT, (0, -s, 0))
    o.data.materials.append(mat(TIRE))
    for i, f in enumerate(o.data.polygons):
        if i % 9 == 8:
            f.material_index = 1
    finish(o, 60)
    return o


def shell(parts, panes):
    hull = COACH.hull()
    skin, screen = Skin(hull), behind(hull, lambda x: SCREEN.y(1, min(abs(x), .7275)) + .010)
    front = rounded(SCREEN.outline(), .05)
    cuts = [pocket(screen, FROM_FRONT, front, .20, TRIM, .08), pocket(skin, SLOPE, BACKLIGHT, .12, TRIM, .08), CAR.space(wider(ARCH_B))]
    for arch in (wider(ARCH_F), wider(ARCH_B)):
        cuts += [prism([(arch[0][0], .05), *arch, (arch[-1][0], .05)], "x", s * CAR.inner, s * 1.2, TIRE) for s in SIDES]     # black rubber: plastic shines pale in the sun
    for line in CAR.glass:
        cuts += hole(rounded(line, .02))
    cuts += both([solid(turned([(0, 0), (0, r + .004), (.20, r + .004), (.20, 0)], 32, TIRE, (x, 2.010, z), (0, 1, 0))) for x, z, r, _, _ in LAMPS])
    cuts.append(pocket(skin, FROM_FRONT, mirror_x(SHELL_OUT), .085, TIRE, .05))
    # Below the bumpers the body ends; the aprons there are panels of their own.
    cuts += [prism([(a, .10), (a, z), (b, z), (b, .10)], "x", -.95, .95, TIRE) for a, b, z in ((1.835, 2.50, APRON_F[0]), (-2.115, -2.80, APRON_B[0]))]
    cuts += both([pocket(skin, FROM_BACK, drawn_in(LAMP_B, -.0115), .030, TIRE, .03)])
    cuts.append(pocket(skin, FROM_BACK, rounded(box_of(-PANEL_B[0], PANEL_B[0], *PANEL_B[1:]), .010, 3), .016, TIRE, .06))
    carve(hull, cuts, None, -.93, "round")
    parts.append(hull)
    g, seal = glaze(screen, FROM_FRONT, front, .019, None, .08, rubber=TIRE)
    panes.append(g)
    parts += seal
    g, seal = glaze(skin, SLOPE, BACKLIGHT, .020, None, .08, rubber=TIRE)
    panes.append(g)
    parts += seal
    panes += both([patch("pane", skin, SIDE_R, rounded(line, .02), GLASS, -.008, .08) for line in CAR.glass])
    lips = [flare(skin, ARCH_F, .249, .0115), flare(skin, ARCH_B, .276, .0105)]
    # The joint above the sill runs on over both lips.
    over = Skin(*lips)
    over.trees += skin.trees
    parts += both(lips + [gap(over, [(1.0455, .3515), (1.0300, .3520), (1.0100, .3525), (.9900, .3530)], .0050, SIDE_R), gap(over, [(-1.0570, .3785), (-1.0400, .3785), (-1.0200, .3783), (-1.0050, .3780)], .0050, SIDE_R)])
    ahead_, behind_ = apron(skin, APRON_F, 1.7), apron(skin, APRON_B, 1.5)
    # One wide slot for the air in the front one, from under the rubber down to a hand's breadth above its foot, and dark openings in the rear one where the pipes come out.
    p = on(Skin(ahead_), FROM_FRONT)
    slot = sheet([[p(half * t, z, .0040) for t in np.linspace(-1, 1, 17)] for z, half in ((.2820, .4160), (.2860, .4340), (.2960, .4500), (.3120, .4610), (.3400, .4670), (.3780, .4680))], TIRE, FROM_FRONT.d)
    EDGE = [(.4685, .3700), (.4675, .3400), (.4620, .3130), (.4510, .2955), (.4350, .2850), (.4160, .2812), (.3000, .2812), (0, .2812)]
    if SLOT_EDGE:
        parts.append(laid(Skin(ahead_), FROM_FRONT, smooth_line([(s * x, z) for s, row in ((-1, EDGE), (1, EDGE[-2::-1])) for x, z in row], 2), .0045, SLOT_EDGE, .0056, step=.06))
    parts += [ahead_, behind_, slot] + both([patch("way out", Skin(behind_), FROM_BACK, oval_of(.447, .384, .046, .036, 12), TIRE, .0016, .03)])
    return skin, screen


# --- nose ------------------------------------------------------------------------------------------------------------------------
def collar(skin, x, z, r, ahead_):
    """The body comes forward around each lamp in a soft rolled lip. Its crest lies in one plane, a finger's breadth outside the opening. From there every ray runs outwards and back until it
    meets the skin: in front of a flat place at a low angle, beside the falling wing at a steep one. A curve that leaves the crest level and arrives along the skin joins the two."""
    n, last, roll = 38, 89.0, .0070
    outs = [Vector((math.cos(math.tau * k / n), 0, math.sin(math.tau * k / n))) for k in range(n)]
    edge = [Vector((x, ahead_, z)) + o * (r + roll) for o in outs]

    def ray(k, deg):
        b = math.radians(deg)
        h = skin.hit(edge[k] + outs[k] * .002, outs[k] * math.cos(b) - Vector((0, math.sin(b), 0)))
        return h if h and h[2] < .120 else None
    lean = [next((float(d) for d in range(20, 90, 2) if ray(k, d) and ray(k, d)[2] < .060), last) for k in range(n)]
    for _ in range(5):
        lean = [(lean[k - 1] + 2 * lean[k] + lean[(k + 1) % n]) / 4 for k in range(n)]
    rows = []
    for k in range(n):
        h = next((ray(k, d) for d in np.arange(lean[k], 91, 1.0) if ray(k, d)), None)
        end, nor = (h[0], h[1]) if h else (edge[k] - Vector((0, .05, 0)), outs[k])
        way = end - edge[k]
        long = way.length
        along = (way - nor * way.dot(nor)).normalized()
        a, b, c, d = edge[k], edge[k] + outs[k] * min(long * .30, .0075) + way * .06, end - along * long * .50, end - nor * .0008
        row = [edge[k] - outs[k] * (roll - o) - Vector((0, y, 0)) for o, y in ((0, .050), (0, .0110), (.0012, .0064), (.0042, .0019))]
        rows.append(row + [a * (1 - t) ** 3 + b * 3 * t * (1 - t) ** 2 + c * 3 * t * t * (1 - t) + d * t ** 3 for t in (0, .20, .42, .68, 1)])
    o = sheet(rows + rows[:1], PAINT, (0, -1, 0))
    finish(o, 60)
    return o


def headlamp(at_, r, n=22, bulge=.017):
    """A round lamp: a smooth dome, and on it, from close by, the upright edges of its pressed flutes. Flutes with a depth of their own tear the mirrored street into stripes."""
    lines_ = []
    for i in range(1, n):
        u = math.sin((i / n - .5) * math.pi) * .985
        half = math.sqrt(1 - u * u) * .94
        lines_.append(sheet([[at_ + Vector((u * r + a, bulge * (1 - u * u - (v * half) ** 2) + .0006, v * half * r)) for a in (-.00045, .00045)] for v in (-1, -.5, 0, .5, 1)], PRESSED, (0, -1, 0)))
    dome = [(bulge * (1 - k * k), r * k) for k in (1, .86, .66, .36)] + [(bulge, 0)]
    return [badges.marked(1)(turned)([(-.004, r + .0008), (.0024, r - .0002), (.0008, r - .0018)], 24, CHROME, at_, (0, 1, 0)), turned(dome, 24, LAMP, at_, (0, 1, 0))] + badges.marked(6)(lambda: lines_)()


def lamps(parts, skin):
    right, lips = [], []
    for x, z, r, g, y in LAMPS:
        at_ = Vector((x, y - .0105, z))
        lips.append(collar(skin, x, z, r, y))
        # Marked like badges: counted with the body, the simplified version leaves ragged rings of them.
        right += badges.marked(1)(lambda: [turned([(-.0100, r + .0005), (-.0010, r - .0004), (.0004, r - .0018), (-.0010, r - .0034), (-.0170, g + .0056)], 28, CHROME, at_, (0, 1, 0)), turned([(-.0160, g + .0060), (-.0300, g + .0046), (-.0300, g - .0040)], 24, TIRE, at_, (0, 1, 0))])()
        right += headlamp(at_ - Vector((0, .0150, 0)), g)
    # The joint between bonnet and wing runs on between the lamps, over what their lips leave of the skin.
    over = Skin(*lips)
    over.trees += skin.trees
    right += lips + [gap(over, smooth_line([(.5368, .7075), (.5335, .6900), (.5290, .6600), (.5235, .6120), (.5170, .5500), (.5120, .5050)], 3), .0055, FROM_FRONT)]
    parts += both(right)


def at_x(outline, x):
    """The extent in z of an outline at the place x."""
    return between([(p[1], p[0]) for p in outline], x)


@badges.emblem
def growler(place, high, material=RIM, ground=TIRE):
    """The cat's face of the maker on a dark shield: ears, brow, cheeks and muzzle, with open eyes and mouth."""
    k = high / 2
    s = lambda pts: [(x * k, y * k) for x, y in pts]
    half = [(0, .72), (.20, .76), (.32, .92), (.50, .95), (.66, .80), (.68, .52), (.80, .20), (.78, -.10), (.63, -.42), (.50, -.62), (.42, -.86), (.22, -1.0), (0, -1.0)]
    face_ = half + [(-x, y) for x, y in half[-2:0:-1]]
    eye = [(.18, .20), (.46, .38), (.50, .24), (.28, .11)]
    mouth = [(-.27, -.46), (0, -.38), (.27, -.46), (.22, -.78), (-.22, -.78)]
    nose = [(-.16, -.06), (.16, -.06), (.05, -.26), (-.05, -.26)]
    return [badges.plate(place, [s(face_), s(eye), s([(-x, y) for x, y in eye[::-1]]), s(mouth), s(nose)], material, 0, .0022)]


def grille(parts):
    smooth_half = lambda line: mirror_x(line)
    outer, inner = smooth_half(SHELL_OUT), smooth_half(SHELL_IN)
    f = lambda d: (lambda p: shell_y(p.y) + d)
    shell_ = ring(outer, inner, CHROME, ((0, lambda p: shell_y(p.y) - .035 - .035 * (1 - smooth(.715, .745, p.y))), (0, f(-.0030)), (.06, f(.0005)), (.20, f(.0026)), (.55, f(.0034)), (.88, f(.0016)), (1, f(-.0030)), (1, f(-.060))))
    finish(shell_, 62)
    parts.append(shell_)
    # Twelve upright blades on each side of the bar in the middle, each with a sharp bright edge.
    step = .0227
    for k in range(1, 13):
        for s in SIDES:
            x = s * (.0005 + step * k)
            span = at_x(SHELL_IN, abs(x))
            if not span:
                continue
            vane = sheet([[Vector((x + dx, shell_y(min(z, .705)) - .012 + d, z)) for dx, d in ((-.0030, -.040), (-.0030, -.0026), (-.0014, 0), (.0014, 0), (.0030, -.0026), (.0030, -.040))] for z in (span[0] - .004, span[1] + .004)], RIM, (0, -1, 0))
            vane.data.materials.append(mat(TRIM))      # only the edge in front is bright, the sides lie in the dark of the grille
            for i in (0, 4):
                vane.data.polygons[i].material_index = 1
            finish(vane, 30)
            parts.append(vane)
    # The bar in the middle, which widens below the shield.
    rows = []
    for z, w, d in ((.500, .0052, -.004), (.560, .0054, -.002), (.630, .0068, 0), (.672, .0095, .003), (.694, .0140, .006), (.708, .0170, .008)):
        rows.append([Vector((x, shell_y(min(z, .705)) + y, z)) for x, y in ((-w, -.030), (-w, d - .0020), (-w * .45, d + .0035), (w * .45, d + .0035), (w, d - .0020), (w, -.030))])
    bar_ = sheet(rows, RIM, (0, -1, 0))
    bar_.data.materials.append(mat(TRIM))
    for i, f in enumerate(bar_.data.polygons):
        if i % 5 in (0, 4):
            f.material_index = 1
    finish(bar_, 40)
    parts.append(bar_)
    # The block with the shield on top of it.
    lean = Vector((0, 1, .42)).normalized()
    at_ = Vector((0, shell_y(.708) + .0085, .7280))
    up = Vector((0, -lean.z, lean.y))
    rows = []
    for h, w, d in ((-.0195, .0195, -.030), (-.0195, .0195, -.003), (-.0165, .0215, .0020), (.0155, .0235, .0020), (.0195, .0222, -.003), (.0195, .0222, -.030)):
        rows.append([at_ + up * h + lean * d + Vector((x, 0, 0)) for x in (-w, w)])
    block = sheet(rows, CHROME, -lean)
    parts.append(block)
    for s in (0, 1):
        o = make("cheek", [r[s] for r in rows], [list(range(6))], CHROME)
        if o.data.polygons[0].normal.x * (1 if s else -1) < 0:
            o.data.flip_normals()
        parts.append(o)
    place = badges.Place(at_ + lean * .0021, lean)
    parts += badges.marked(1)(lambda: [badges.plate(place, [(-.0165, .0143), (.0165, .0143), (.0169, .0017), (.0130, -.0104), (0, -.0160), (-.0130, -.0104), (-.0169, .0017)], TIRE, 0, .0010)])() + growler(place.moved(0, 0, .0008), .0250, CAT)


CAT = RIM       # the face on the grille is silver, on the cars with twelve cylinders too: only the foot below their shield is golden


def row_ends(line, i):
    """The way inwards at a point of a bumper's path, as `wrap` takes it."""
    t = Vector(line[min(i + 1, len(line) - 1)]) - Vector(line[max(i - 1, 0)])
    q = Vector((-t.y, t.x)).normalized()
    return q if q.dot(-Vector(line[i])) > 0 else -q


def bumper(skin, half, rubber, chrome, height, split, lower, slant, sink=lambda x: 0):
    """Black rubber with a chrome blade on top of it, whose level upper side reaches back to the body. Both have a piece of their own around each corner.
    rubber, chrome: (height, how far inside). height: where the blade meets the body; sink(x): how much lower that is before the grille. lower(y): how much higher the lower edge of the rubber lies there. slant: how its end is cut."""
    s = 1 if half[0][1] > 0 else -1
    line = [Vector(p) for p in smooth_line(half, 2)]
    y = float(np.interp(split, [p.x for p in line], [p.y for p in line]))
    middle, side = [p for p in line if p.x < split - .006] + [Vector((split - .0015, y))], [Vector((split + .0015, y - s * .0015))] + [p for p in line if p.x > split + .006 or abs(p.y) < abs(y) - .02]
    whole = [Vector((-p.x, p.y)) for p in middle[:0:-1]] + middle
    made = {}
    along = (side[1] - middle[-2]).normalized()
    inside_ = Vector((-along.y, along.x)) * (-1 if Vector((-along.y, along.x)).y * s > 0 else 1)
    # A black strip behind the joint between the pieces, or one looks through it at the street.
    filler = sheet([[Vector((*(Vector((split, y)) + inside_ * .0060 + along * t), z)) for z in (rubber[-2][0] + .016, height - .006)] for t in (-.009, .009)], TIRE, (0, -s, 0))
    for name, path in (("whole", whole), ("side", side)):
        def under(p, i, n):
            return [(z + lower(abs(p.y)) * smooth(.445, .385, z) if s > 0 else z + lower(abs(p.y)), d) for z, d in rubber]

        deep = []
        for i, p in enumerate(path):
            q = row_ends(path, i)
            h = skin.hit(Vector((p.x, p.y, height - .004)), (q.x, q.y, 0))
            deep.append(min(h[2], .22) + .010 if h else .05)
        for _ in range(2):
            deep = [max(deep[i], (deep[max(i - 1, 0)] + deep[i] * 2 + deep[min(i + 1, len(deep) - 1)]) / 4) for i in range(len(deep))]

        def over(p, i, n):
            drop = lower(abs(p.y)) if s < 0 else 0
            far_, low_ = max(deep[i], .05), sink(abs(p.x))
            return [(z + drop - low_ * max(d / far_, 0) ** .75, d) for z, d in chrome[1:]] + [(height - low_, far_), (height - low_ - .012, far_), (chrome[0][0] - low_ * .5, chrome[0][1])]
        a, b = wrap(path, under, TIRE), wrap(path, over, CHROME)
        # The level part of the blade lies right under the body and mirrors its paint, as every photo shows. Chrome would show the street there, so it is painted, a little darker than the body.
        # Before the grille the blade lies lower and shows its slots: there it stays bright.
        inwards = lambda c: min((c - p.lerp(q, min(max((c - p).dot(q - p) / (q - p).length_squared, 0), 1))).length for p, q in zip(path, path[1:]))
        level = b.copy()
        level.data = b.data.copy()
        bpy.context.collection.objects.link(level)
        for o, keep in ((b, False), (level, True)):
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bm.normal_update()
            far_in = {f: f.normal.z > .55 and inwards(f.calc_center_median().xy) > .012 and not (s > 0 and abs(f.calc_center_median().x) < .2895) for f in bm.faces}
            bmesh.ops.delete(bm, geom=[f for f, v in far_in.items() if v != keep], context="FACES")
            bm.to_mesh(o.data)
            bm.free()
        level.data.materials[0] = mat(PAINT)
        for o in (a, b, level):
            finish(o, 38)
        dimmed(level, .62)
        if name == "side":
            end = abs(half[-1][1])
            for o in (a, b, level):
                for v in o.data.vertices:         # the free end is cut at a slant
                    v.co.y += s * (rubber[0][0] - v.co.z) * slant * smooth(end + .10, end, abs(v.co.y))
        made[name] = (a, b, level)
    made["side"] += (filler,)
    return made


RUBBER_F = [(.4870, .016), (.4848, .0020), (.4815, -.0008), (.4710, -.0012), (.4655, .0022), (.3800, .0042), (.3690, .0110), (.3640, .0280), (.3660, .070)]
CHROME_F = [(.4850, .030), (.4856, .0025), (.4878, -.0010), (.4925, -.0025), (.5000, -.0020), (.5050, .0012), (.5072, .0100), (.5090, .0300)]
RUBBER_B = [(.5430, .016), (.5410, .0020), (.5375, -.0008), (.5265, -.0012), (.5210, .0022), (.4450, .0032), (.4340, .0090), (.4290, .0260), (.4310, .070)]
CHROME_B = [(.5412, .030), (.5418, .0025), (.5440, -.0010), (.5485, -.0025), (.5540, -.0020), (.5578, .0012), (.5592, .0100), (.5600, .0300)]


def window_in(parts, beam, way, area_, lens, out, tint):
    """A lamp set into the rubber of a bumper on both sides: a recess with black walls, and in it a sheet of fluted glass."""
    x0, x1, z0, z1 = area_
    a, b = way.of_x(x0), way.of_x(x1)
    for s in SIDES:
        line = [way(s * u, 0, d).xy for u, d in ((a, .03), (b, .03), (b, -.0145), (a, -.0145))]
        cut(beam, [leaning(line, line, z0, z1, TIRE)])
    us = np.linspace(a + .0015, b - .0015, 25)
    glass = sheet([[way(u, z, -.0105 + (.0009 if i % 2 else 0)) for z in (z0 + .0012, z1 - .0012)] for i, u in enumerate(us)], lens, (0, -way.ahead, 0))
    finish(glass, 8)
    parts += both([badges.marked(6)(lambda: [dimmed(glass, tint)])()[0], dimmed(sheet([[way(u, z, -.0120) for z in (z0 + .0005, z1 - .0005)] for u in np.linspace(a + .0005, b - .0005, 4)], lens, (0, -way.ahead, 0)), tint)])


def indicators(parts, beam):
    """The indicators lie deep in the rubber. Six photos agree that the glass runs almost straight across while the bumper bends away: 4 cm deep at its inner end and 2.5 cm at its outer one,
    with black walls around it, a ledge below and a small screw at each end."""
    a, b, c, d = Vector((.5580, 2.2175)), Vector((.7360, 2.1530)), Vector((.5650, 2.1775)), Vector((.7175, 2.1385))
    z0, z1 = .3880, .4480
    for s in SIDES:
        line = [(s * x, y) for x, y in ((a.x - .001, 2.260), (b.x + .001, 2.260), (b.x + .001, b.y), (d.x + .002, d.y - .002), (c.x - .002, c.y - .002))]
        cut(beam, [leaning(line, line, z0 - .0010, z1 + .0010, TIRE)])
    at_ = lambda t, z, o=0: Vector((*(c.lerp(d, t) + Vector((.249, .969)) * o), z))
    # The back of the rubber is open up there, so the niche has walls of its own.
    front, back = [(a.x, a.y - .004), (b.x, b.y - .004)], [(c.x, c.y), (d.x, d.y)]
    ring = lambda ends_, lo, hi: [Vector((*ends_[0], lo)), Vector((*ends_[1], lo)), Vector((*ends_[1], hi)), Vector((*ends_[0], hi))]
    outer, inner = ring(front, z0, z1), ring(back, z0 + .002, z1 - .001)
    middle = Vector((.643, 2.175, .419))
    walls = make("walls", outer + inner, [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[4, 5, 6, 7]], TIRE)
    for f in walls.data.polygons:
        if f.normal.dot(middle - f.center) < 0:
            f.flip()
    lo, hi = z0 + .0030, z1 - .0022
    glass = sheet([[at_(t, z, .0016 + (.0008 if i % 2 else 0)) for z in np.linspace(lo, hi, 4)] for i, t in enumerate(np.linspace(.003, .997, 29))], AMBER, (0, -1, 0))
    # Lit from the bowl behind it, the glass is brightest above its middle and darker towards its ends, where the screws are.
    glow = lambda p: max(1.0 - 1.5 * ((abs(p.x) - .630) / .0760) ** 2 * .35 - ((p.z - .424) / .030) ** 2 * .30, .30)
    finish(glass, 8)
    screws = [turned([(0, .0030), (.0016, .0026), (.0018, 0)], 6, RIM, at_(t, z, .0022), (.249, .969, 0)) for t, z in ((.065, .4200), (.945, .4170))]
    parts += both([walls, badges.marked(6)(lambda: [dimmed(glass, glow)])()[0], dimmed(sheet([[at_(t, z, .0008) for z in (lo - .0005, hi + .0005)] for t in np.linspace(0, 1, 4)], AMBER, (0, -1, 0)), .66)] + badges.marked(2)(lambda: screws)())


def front_bumper(parts, skin):
    made = bumper(skin, BUMP_F, RUBBER_F, CHROME_F, .5110, .745, lambda y: .034 * smooth(2.10, 1.86, y), .45, lambda x: .037 * (1 - smooth(.2625, .2895, x)))
    beam, blade, level = made["whole"]
    way = Way(BUMP_F, 1)
    indicators(parts, beam)
    parts += [beam, blade, level] + both(list(made["side"]))
    # The slots for the air in the level part of the blade before the grille.
    top_ = Skin(blade, level)
    edge = lambda x, k: (x, float(np.interp(abs(x), [p[0] for p in BUMP_F], [p[1] for p in BUMP_F])) - .016 - .108 * k)
    parts.append(patch("slots", top_, FROM_TOP, [edge(x, 0) for x in np.linspace(-.254, .254, 9)] + [edge(x, 1) for x in np.linspace(.250, -.250, 9)], TIRE, .0014, .06))
    for x in np.linspace(-.246, .246, 30):
        parts.append(badges.marked(2)(patch)("slat", top_, FROM_TOP, [edge(x - .0032, .03), edge(x + .0032, .03), edge(x + .0032, .97), edge(x - .0032, .97)], CHROME, .0040, .2))
    parts += plate_at(Vector((0, 2.3080, .3890)), False, (.455, .100))


def rear_bumper(parts, skin):
    made = bumper(skin, BUMP_B, RUBBER_B, CHROME_B, .5575, .622, lambda y: -.006 * smooth(2.40, 1.90, y), .30)
    beam, blade, level = made["whole"]
    window_in(parts, beam, Way(BUMP_B, -1), FOGS, RED, -1, .30)
    parts += [beam, blade, level] + both(list(made["side"]))


def plate_at(centre, back, size):
    *board, text = number_plate(centre, back, TRIM, PLATE, size, RIM, PLATE_TEXT)
    return board + badges.marked(2)(lambda: [text])()


# --- tail ------------------------------------------------------------------------------------------------------------------------
def sparse(pts, wide, bend=.09):
    """A closed line without the points that its straight pieces can do without."""
    out = [pts[0]]
    for p, q in zip(pts[1:], pts[2:] + pts[:1]):
        if (p - out[-1]).angle(q - p) > bend or (q - out[-1]).length > wide:
            out.append(p)
    return out


def tail(parts, skin):
    p = on(skin, FROM_BACK)
    back = lambda x, z, d: FROM_BACK.shoot(skin, (x, z))[0] + Vector((0, -d, 0))
    right = []
    outline = [tuple(q) for q in LAMP_B]
    # One bright frame around the lamp, and three panes in it: red with a plain upper part, orange, and a narrow clear one for the reversing lamp.
    right.append(badges.marked(1)(frame_of)(lambda x, z, d: back(x, z, d), sparse([Vector(q) for q in evenly([Vector(q) for q in drawn_in(outline, -.0078)] + [Vector(drawn_in(outline, -.0078)[0])], .024)[:-1]], .070), ((0, -.024), (0, -.0010), (.0012, .0022), (.0040, .0030), (.0066, .0018), (.0082, -.0060)), CHROME))
    def pane_(z0, z1, n, material, light_, deep=.0008, rows=2, d=-.0020):
        out = []
        for m, fine in ((1, False), (n, True)):
            grid = []
            for i in range((2 * m + 1) if fine else 7):
                t = i / (2 * m if fine else 6)
                row = []
                for k in range(rows + 1):
                    z = z0 + (z1 - z0) * k / rows
                    a, b = between(outline, min(max(z, .5625), .7630))
                    row.append(back(a + .0012 + (b - a - .0024) * t, z, d + (deep * (i % 2) + .0007 if fine else 0)))
                grid.append(row)
            o = sheet(grid, material, (0, 1, 0))
            finish(o, 8 if fine else 30)
            out.append(dimmed(o, light_))
        return [out[0], badges.marked(6)(lambda: [out[1]])()[0]]
    right += pane_(.7022, .7630, 11, TAIL, .30, .0003, 4) + pane_(.6548, .7012, 17, TAIL, .34, .0006) + pane_(.6030, .6538, 19, AMBER, .30) + pane_(.5620, .6020, 22, PRESSED, .75, .0010)
    parts += both(right)
    # The lid: a bright line under its edge, and the joint beside the lamps and above the bumper.
    joint = [(.5225, .7415), (.5215, .7150), (.5175, .6915), (.5065, .6690), (.4900, .6465), (.4670, .6235), (.4400, .5960), (.4170, .5740), (.4045, .5675), (.3850, .5655), (.3000, .5650), (0, .5650)]
    parts += both([badges.marked(1)(gap)(skin, smooth_line(joint, 2), .0050, FROM_BACK)])
    parts.append(strip(skin, FROM_BACK, [(x, .7487) for x in np.linspace(-.5245, .5245, 15)], .0062, .0048, CHROME, .10))
    parts += [gap(skin, [(x, .7545) for x in np.linspace(-.5245, .5245, 15)], .0055, FROM_BACK), gap(skin, [(x, .7440) for x in np.linspace(-.5245, .5245, 15)], .0026, FROM_BACK)]
    # The recess for the plate with its bright edge.
    w, z0, z1 = PANEL_B
    parts.append(frame_of(lambda x, z, d: back(x, z, d), [Vector(q) for q in resample(rounded(box_of(-w - .003, w + .003, z0 - .003, z1 + .0005), .012, 3), .06, True)], ((0, -.003), (0, .0022), (.0012, .0034), (.0036, .0030), (.0046, -.0050), (.0048, -.0160)), CHROME))
    parts += plate_at(Vector((0, REAR + .0020, (z0 + z1) / 2)), True, (.500, .108))
    # The bright handle across the edge of the lid: one plate above, one below, with a hump for the lock in the middle; both ends are cut at a slant and run back into the metal.
    rows = []
    for x in [s * v for s in (-1, 1) for v in ((.2905, .2680, .2450, .2400, .0360, .0300, .0240, .0170, .0090, 0) if s < 0 else (.0090, .0170, .0240, .0300, .0360, .2400, .2450, .2680, .2905))]:
        e = 1 - max(abs(x) - .2450, 0) / .0455
        hump = .0075 * smooth(.0340, .0110, abs(x))
        rows.append([Vector((x, REAR + .006 + (d - .006) * (.06 + .94 * e) - hump * smooth(.02, -.01, d), .7740 + (z - .7740) * (.72 + .28 * e) + hump * .8 * smooth(.765, .785, z))) for z, d in ((.7990, .0260), (.7980, .0090), (.7930, -.0140), (.7850, -.0370), (.7795, -.0475), (.7725, -.0520), (.7650, -.0510), (.7590, -.0420), (.7570, -.0250), (.7580, .0080))])
    handle_ = sheet(rows, CHROME, (0, 1, 0))
    finish(handle_, 33)
    parts += [handle_, box((0, REAR + .012, .7760), (.560, .026, .026), TIRE, .004, 1)]
    out = Vector((0, -.86, .50)).normalized()
    at_ = Vector((0, REAR - .0535, .7820))
    parts += [turned([(-.006, .0130), (.0020, .0125), (.0034, .0100), (.0020, .0088)], 18, CHROME, at_, out), turned([(.0021, .0090), (.0026, 0)], 14, TRIM, at_, out), box(at_ + out * .0026, (.0020, .0014, .0090), TIRE)]
    names(parts, skin)


def names(parts, skin):
    """The maker's name on the left, the model on the right."""
    at_ = lambda x, z: badges.Place(p_back(skin, x, z), (0, -1, 0))
    parts += maker(at_, -.3945, .6960)
    for text, x, z, high, wide in (("XJ6", .3600, .7010, .0260, .087), ("4.2", .3600, .6510, .0260, .066)):
        parts += outlined(at_(x, z), text, high, wide)


def maker(at_, x, z, high=.0162, wide=.153):
    """JAGUAR in low, wide letters. The first one hangs a quarter below the line of the others. x, z: the middle of the whole word."""
    return outlined(at_(x - .395 * wide, z - .135 * high), "J", high * 1.27, wide * .205) + outlined(at_(x + .108 * wide, z), "AGUAR", high, wide * .785)


def outlined(place, text, high, wide):
    """Bright letters on a broad black edge, as they stand on the car: the edge is what one reads on pale paint."""
    return [faces_of(badges.word(place, text, high * 1.06, TIRE, wide * 1.03, -.0020, .0026, .105, fine=1), (0, -1, 0), -.5), faces_of(badges.word(place, text, high, RIM, wide, .0024, .0042, .012, fine=1), (0, -1, 0), -.5)]


def faces_of(o, out, least):
    """Letters without their backs, and small ones without their sides too, which nobody sees."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(Vector(out)) < least], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    return o


def p_back(skin, x, z):
    return FROM_BACK.shoot(skin, (x, z))[0]


def exhausts():
    """A pipe on each side that turns outwards behind the bumper's corner."""
    line = [Vector((.400, -1.95, .330))] + [Vector(p) for p in smooth_line([(.400, -2.25, .372), (.415, -2.38, .386), (.460, -2.48, .386), (.515, -2.545, .380), (.571, -2.601, .373)], 2)]
    out = (line[-1] - line[-2]).normalized()
    b = line[-1]
    rows = []
    for i, q in enumerate(line):
        t = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        side_ = t.cross(Vector((0, 0, 1))).normalized()
        up = side_.cross(t)
        rows.append([q + (side_ * math.cos(a) + up * math.sin(a)) * .0270 for a in np.linspace(0, math.tau, 13)])
    pipe = solid(sheet(rows, CHROME, (0, 0, 1)))
    finish(pipe, 50)
    return both(badges.marked(1)(lambda: [dimmed(pipe, .45), turned([(-.001, .0273), (.0010, .0262), (-.001, .0248)], 16, CHROME, b, out), turned([(-.004, .0247), (-.055, .0244), (-.055, 0)], 16, TIRE, b, out)])())


# --- flanks ------------------------------------------------------------------------------------------------------------------------
DOOR_F = [(.660, .903), (.700, .895), (.735, .872), (.752, .835), (.763, .790), (.767, .720), (.767, .640), (.764, .555), (.757, .455), (.754, .354)]
DOOR_M = [(-.253, .920), (-.249, .850), (-.247, .714), (-.250, .605), (-.256, .518), (-.264, .427), (-.2725, .364)]
DOOR_B = [(-1.200, .933), (-1.216, .887), (-1.233, .829), (-1.248, .766), (-1.254, .722), (-1.243, .692), (-1.212, .668), (-1.168, .645), (-1.118, .612), (-1.073, .564), (-1.039, .512), (-1.018, .448), (-1.0095, .378)]
SILL = [(1.040, .352), (.756, .354), (.300, .358), (-.270, .364), (-.800, .369), (-1.010, .378)]
COACHLINE = WALNUT
AERIAL = ((TIRE, [(-.004, .0190), (.0085, .0182), (.0100, .0135)]), (CHROME, [(.0085, .0148), (.0130, .0132), (.0180, .0076), (.0185, .0056), (.0300, .0056), (.0312, .0040), (.0314, 0)]))
SLOT_EDGE = None      # the bright line around the slot below the bumper, which the cars with twelve cylinders have


def bar(foot, head, wide, material, out=(.0, .010)):
    """An upright bar in the plane of the windows. foot, head: (y, z) of its middle. wide: below and above. out: how far its back and its face lie outside that plane."""
    w = wide if isinstance(wide, tuple) else (wide, wide)
    vs = [Vector((pane(z) + d, y + e * u / 2, z)) for (y, z), u in ((foot, w[0]), (head, w[1])) for d, e in ((out[0], -1), (out[0], 1), (out[1], 1), (out[1], -1))]
    return solid(make("bar", vs, [[0, 1, 2, 3], [4, 5, 6, 7], *[[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)]], material))


def handle(skin, y, z):
    """The flush door handle: a dark frame with slanted upper corners, and in it a bright flap above the hollow for the fingers."""
    p = on(skin, SIDE_R)
    frame_ = rounded([(-.0785, -.019, .012), (-.069, -.0288, .012), (.069, -.0288, .012), (.0785, -.019, .012), (.0785, .010, .012), (.064, .0288, .012), (-.064, .0288, .012), (-.0785, .010, .012)], .010, 2)
    out = [frame_of(lambda a, b, d: p(y + a, z + b, d), [Vector(q) for q in frame_], ((0, -.003), (0, .0035), (.0020, .0052), (.0060, .0052), (.0075, .0020)), TIRE)]
    inner = [Vector(q) for q in badges.grown(frame_, -.0070)]
    out.append(patch("hollow", skin, SIDE_R, [q + Vector((y, z)) for q in inner], TIRE, .0016, .05))
    rows = [[p(y + a * w, z + b, d) for a in (-1, -.5, 0, .5, 1)] for b, w, d in ((-.0045, .0640, .0015), (-.0030, .0640, .0044), (.0090, .0625, .0050), (.0175, .0560, .0044), (.0205, .0520, .0020))]
    flap = sheet(rows, RIM, SIDE_R.d)
    finish(flap, 40)
    return out + [dimmed(flap, .5)]


# How much of the sky the bright frames beside the windows give back. Chrome would mirror the street there and look black, and in the open the satin metal is whiter than in any photo.
GLEAM = .72


def sides(skin):
    out = [badges.marked(1)(laid)(skin, SIDE_R, smooth_line(q, 4), .0050, TIRE) for q in (DOOR_F, DOOR_M, DOOR_B, SILL)]
    # The bright frames of the windows, with a dark line around them, and the strip at their foot.
    for a, b in ((FRONT_OUT, FRONT_IN), (REAR_OUT[1:], REAR_IN[1:])):
        a, b = ([Vector(q[:2]) for q in smooth_line(line, 2)] for line in (a, b))
        frame_ = band_of(skin, a, b, ((-.06, -.003), (.02, .0050), (.25, .0078), (.70, .0070), (.97, .0035), (1.06, -.008)), RIM, 40)
        finish(frame_, 50)
        out.append(dimmed(frame_, GLEAM))
        away = [q + Vector((0, .0)) for q in a]
        n = len(away)
        line = []
        for i, q in enumerate(away):
            t = (away[min(i + 1, n - 1)] - away[max(i - 1, 0)]).normalized()
            o = Vector((t.y, -t.x))
            o = o if o.dot(a[i] - b[min(int(i * len(b) / n), len(b) - 1)]) > 0 else -o
            line.append(q + o * .0030)
        out.append(laid(skin, SIDE_R, line, .0065, TIRE, .0014))
    out.append(patch("foot", skin, SIDE_R, [(.5650, .9135), (.6130, .9110), (.6120, .9160), (.5905, .9390), (.5800, .9290)], RIM, .0066, .02))
    dimmed(out[-1], GLEAM)
    out.append(dimmed(strip(skin, SIDE_R, [(y, BELT(y) + .0055) for y in np.linspace(-1.186, .612, 24)], .0115, .0062, RIM, .08), GLEAM))
    # The bright post between the doors with two grooves, and the one before the rear quarter pane.
    foot, head = BELT(-.25) + .006, 1.2860
    out.append(bar((-.2465, foot), (-.2885, head), (.1120, .0800), TIRE, (-.006, .0022)))
    for (a0, a1), (b0, b1) in (((-.255, -.196), (-.285, -.252)), ((-.278, -.2585), (-.302, -.2885)), ((-.300, -.2815), (-.325, -.3055))):
        out.append(dimmed(bar(((a0 + a1) / 2, foot), ((b0 + b1) / 2, head), (a1 - a0, b1 - b0), RIM, (-.004, .0075)), GLEAM))
    out += [bar((-.9070, .9270), (-.9210, 1.2600), .0270, TIRE, (-.008, .0005)), dimmed(bar((-.9070, .9270), (-.9210, 1.2600), .0135, RIM, (-.006, .0055)), GLEAM)]
    # The thin painted line, which is gone from 16 m on.
    out.append(badges.marked(2)(laid)(skin, SIDE_R, [(y, LINE_Z(y)) for y in np.linspace(1.900, -2.280, 60)], .0030, COACHLINE, .0010))
    for y, z in ((-.1155, .8455), (-1.0710, .8485)):
        out += handle(skin, y, z)
    at_, nor, _ = SIDE_R.shoot(skin, (-.162, .7580))
    out += [turned([(-.004, .0115), (.0025, .0112), (.0042, .0090), (.0042, 0)], 16, CHROME, at_, nor), turned([(.0040, .0050), (.0050, .0045), (.0050, 0)], 10, TIRE, at_, nor)]
    # The small repeater on the wing, and the plate of the coachbuilder behind the wheel.
    drop = [tuple(q[:2]) for q in rounded(box_of(1.8695, 1.9505, .6355, .6655), .0145, 4)]
    out += [badges.marked(2)(patch)("repeater", skin, SIDE_R, drop, TIRE, .0022, .03), dimmed(badges.marked(1)(patch)("repeater", skin, SIDE_R, [Vector(q) for q in badges.grown(drop, -.0018)], AMBER, .0060, .03), .75)]
    out += [patch("plate", skin, SIDE_R, rounded(box_of(.8600, .9640, .3935, .4330), .004, 2), RIM, .0022, .05), patch("plate", skin, SIDE_R, rounded(box_of(.8622, .9618, .3957, .4308), .003, 2), TIRE, .0032, .05)]
    return both(out) + builder(skin)


def builder(skin):
    """The coachbuilder's name on his plate, once for each side: mirrored, it would read backwards."""
    out = []
    for frame in (SIDE_R, SIDE_L):
        place = badges.spot(skin, frame, (.9120, .4150))
        out += badges.marked(2)(lambda: [faces_of(badges.word(place.moved(.003, -.0060, .0032), "pininfarina", .0105, RIM, .078, 0, .0008, bold=.02, slant=.3, fine=1), -frame.d, .5), badges.plate(place.moved(-.030, .0085, .0032), [(-.010, -.004), (.010, -.004), (.010, .004), (-.010, .004)], RIM, 0, .0008)])()
    return out


def lids(skin, screen):
    """The bonnet and the lid of the boot with their joints, the frames of both screens, the wipers in their bright grille, fuel caps and aerial."""
    joint = [(JOINT[0](y), y) for y in (.858, .93, 1.00, 1.10, 1.20, 1.30, 1.40, 1.50, 1.60, 1.70, 1.80, 1.90, 1.98, 2.04, 2.075, 2.092)]
    out = both([gap(skin, joint, .0055)])
    rear = [(x, SCREEN.y(2, x)) for x in np.linspace(-.690, .690, 41)]
    out.append(gap(skin, rear, .0055))
    lid_ = [(0, -1.7180), (.200, -1.7090), (.300, -1.6990), (.400, -1.6840), (.480, -1.6680), (.530, -1.6640), (.562, -1.6790), (.5800, -1.7100), (.5860, -1.7500), (.5850, -1.8500), (.5700, -2.0800), (.5530, -2.2500), (.5420, -2.3500), (.5340, -2.4200), (.5300, -2.4600), (.5272, -2.4880), (.5262, -2.5000)]
    # It stands 3 mm proud: the simplified version cuts its corners through the crown of the wing, and a lower line sinks in there.
    out += both([badges.marked(1)(laid)(skin, FROM_TOP, smooth_line(lid_, 2), .0055, TIRE, .0030, step=.03), gap(skin, [(.5262, .7900), (.5258, .7800), (.5252, .7680), (.5246, .7545)], .0055, FROM_BACK)])
    # The bright frames around both screens, a finger's breadth wide, each with a thin dark line outside.
    line, r = [Vector(q) for q in BACKLIGHT], .0205
    point = lambda a, b, d: shot(skin, SLOPE, a, b, d)
    out += [frame_of(point, [Vector(q) for q in resample(badges.grown(line, r + .0035), .06, True)], ((0, -.001), (.0003, .0012), (.0060, .0012)), TIRE),
            frame_of(point, [Vector(q) for q in resample(badges.grown(line, r), .045, True)], ((0, -.002), (.0006, .0028), (.0035, .0048), (.0090, .0046), (.0112, .0026), (.0122, -.0020)), RIM)]
    out += screen_frame(skin, screen)
    # The grille before the screen: bright metal with slots between the two wipers.
    at_ = lambda x, t: Vector((x, SCREEN.y(1, x) + (SCREEN.y(2, x) - SCREEN.y(1, x)) * t))
    xs = np.linspace(-.285, .285, 11)
    out.append(patch("cowl", skin, FROM_TOP, [at_(x, .36) for x in xs] + [at_(x, .97) for x in xs[::-1]], CHROME, .0022, .06))
    for i in range(48):
        x = -.2726 + .0116 * i
        out.append(badges.marked(2)(patch)("slot", skin, FROM_TOP, [at_(x - .0031, .46), at_(x + .0031, .46), at_(x + .0031, .88), at_(x - .0031, .88)], TIRE, .0034, .05))
    q = on(screen, FROM_FRONT)
    for foot, x0, x1 in ((.205, .185, .655), (-.205, -.270, .185)):
        at_f, nor, _ = FROM_TOP.shoot(skin, tuple(at_(foot, .62))[:2])
        out.append(turned([(-.004, .0140), (.016, .0130), (.022, .0100), (.024, 0)], 12, TIRE, at_f, (0, -.12, 1)))
        blade = [(x, SCREEN.z(1, x) + .030 + .012 * (x - x0) / (x1 - x0)) for x in np.linspace(x0, x1, 7)]
        start, end = at_f + Vector((0, -.004, .016)), q(blade[3][0], blade[3][1] + .003, .020)
        rows = []
        for t, wide, thick in ((0, .0115, .008), (.15, .0110, .008), (.45, .0075, .006), (.62, .0050, .005), (1, .0035, .004)):
            m, b = start.lerp(end, t) + Vector((0, .010 * math.sin(math.pi * t), .012 * math.sin(math.pi * t))), Vector((0, -.62, .78))
            rows.append([m + b * a * wide + Vector((0, .78, .62)) * c * thick for a, c in ((-1, -.6), (-1, .6), (-.6, 1), (.6, 1), (1, .6), (1, -.6))])
        out += [sheet(rows, TIRE, (0, -.78, -.62)), tube([q(x, z, .007) for x, z in blade], .0040, TIRE, 5), tube([q(x, z + .003, .014) for x, z in blade[1:6]], .0045, TIRE, 5)]
    # A bright hinged cap over each of the two tanks.
    for s in SIDES:
        out += tank(skin, s)
    at_a, _, _ = FROM_TOP.shoot(skin, (.5670, -2.4070))
    # The aerial is drawn in: a bright cone on a ring of rubber, with the head of the mast in its middle.
    out += [turned(rows, 14, m, at_a, (.10, -.05, 1)) for m, rows in AERIAL]
    return out


def screen_frame(skin, screen):
    """The frame of the windscreen. At its sides it goes on in the plane of the glass, at the foot it lies on the metal before it: seen from the front that is almost level, so the way outwards is found on the skin."""
    line = [Vector(q[:2]) for q in resample(rounded(SCREEN.outline(), .05), .045, True)]
    n, rings = len(line), [[], []]
    for i, q in enumerate(line):
        t = (line[(i + 1) % n] - line[i - 1]).normalized()
        o = Vector((t.y, -t.x))
        o = o if o.dot(q - Vector((0, 1.08))) > 0 else -o
        e, nor, _ = FROM_FRONT.shoot(screen, q - o * .004)
        plane = Vector((o.x, 0, o.y))
        plane = (plane - nor * plane.dot(nor)).normalized()
        down = smooth(.55, .95, -o.y)
        if down:
            far_ = FROM_TOP.shoot(skin, (e.x, e.y + .030))[0]
            plane = plane.lerp((far_ - e).normalized(), down).normalized()
        up = (nor - plane * nor.dot(plane)).lerp(Vector((0, .15, 1)), down * .5)
        up = (up - plane * up.dot(plane)).normalized()
        rings[0].append([e + plane * (a + .004) + up * h for a, h in ((.0245, -.002), (.0240, .0010), (.0180, .0012))])
        rings[1].append([e + plane * (a + .004) + up * h for a, h in ((.0205, -.003), (.0200, .0028), (.0170, .0048), (.0115, .0046), (.0092, .0026), (.0082, -.0020))])
    made = [sheet(r + r[:1], m, FROM_FRONT.d) for r, m in zip(rings, (TIRE, RIM))]
    for o in made:
        finish(o, 35)
    return made


def shot(s, frame, a, b, d):
    h = frame.shoot(s, (a, b))
    return h[0] + h[1] * d


def tank(skin, s):
    """The fuel cap on one rear wing: a round bright lid with a lever over its hinge, which points to the middle of the car."""
    at_, nor, _ = FROM_TOP.shoot(skin, (s * .6350, -1.7000))
    side_ = Vector((s, 0, 0)) - nor * nor.x * s
    side_.normalize()
    along = nor.cross(side_).normalized()
    out = [turned([(-.006, .0300), (.0035, .0295), (.0060, .0260), (.0110, .0240), (.0140, .0180), (.0145, 0)], 22, CHROME, at_, nor)]
    rows = []
    for t, w, h in ((-.040, .0080, .012), (-.030, .0120, .0185), (0, .0135, .0215), (.040, .0110, .0195), (.070, .0080, .0150), (.076, .0050, .0110)):
        m = at_ - side_ * t
        rows.append([m + along * w * a + nor * (h + b) for a, b in ((-1, -.007), (-1, -.002), (-.6, .0015), (.6, .0015), (1, -.002), (1, -.007))])
    lever = sheet(rows, CHROME, -nor)
    finish(lever, 40)
    return out + [lever]


def mirror():
    """A bright square housing, round at the front and open towards the driver, on a stem with a round foot."""
    out, rows = [], []
    cx, cz = .8470, .9860
    for y, a, b, r in ((.4560, .018, .010, .008), (.4530, .046, .026, .018), (.4440, .067, .040, .022), (.4280, .0780, .0490, .022), (.4050, .0830, .0530, .020), (.3900, .0835, .0535, .018), (.3885, .0820, .0520, .017), (.3885, .0760, .0460, .014), (.3960, .0745, .0445, .013)):
        rows.append([Vector((q[0], y - .010 - .16 * (q[0] - cx), q[1])) for q in rounded([(cx - a, cz - b), (cx + a, cz - b), (cx + a, cz + b), (cx - a, cz + b)], r, 3)])
    n = len(rows[0])
    vs, fs = [v for r in rows for v in r], [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(rows) - 1) for k in range(n)]
    o = solid(make("mirror", vs, fs + [list(range(n)), list(range((len(rows) - 1) * n, len(rows) * n))], CHROME))
    o.data.materials.append(mat(TIRE))
    for p in o.data.polygons:
        if (len(rows) - 3) * n <= p.index < (len(rows) - 1) * n:      # the rim towards the driver is black
            p.material_index = 1
    finish(o, 40)
    glass = make("glass", [v + Vector((0, -.0055, 0)) for v in rows[-1]], [list(range(n))], REFLECTOR)
    if glass.data.polygons[0].normal.y > 0:
        glass.data.flip_normals()
    return [o, glass]


def mirror_foot(skin):
    """The round foot on the corner of the door, and a stout stem that leans outwards from it into the lower corner of the housing."""
    at_, nor, _ = SIDE_R.shoot(skin, (.4150, .9060))
    foot = at_ + Vector((-.008, 0, 0))
    rows = []
    for (x, y, z), a, b in (((foot.x - .002, .4150, .9020), .0215, .0235), ((foot.x + .004, .4150, .9100), .0200, .0220), ((foot.x + .010, .4150, .9180), .0150, .0170), ((foot.x + .020, .4160, .9330), .0125, .0140), ((foot.x + .034, .4170, .9480), .0140, .0130), ((foot.x + .046, .4170, .9600), .0190, .0130)):
        rows.append([Vector((x + math.cos(t) * a, y + math.sin(t) * b, z)) for t in np.linspace(0, math.tau, 13)])
    n = len(rows[0]) - 1
    stem = solid(make("stem", [v for r in rows for v in r[:n]], [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(rows) - 1) for k in range(n)] + [list(range(n)), list(range((len(rows) - 1) * n, len(rows) * n))], CHROME))
    finish(stem, 50)
    return [stem]


# --- cabin and wheels ----------------------------------------------------------------------------------------------------------------
SEAT_AT, HIDE = (.370, -.180, .400), TRIM


def interior(parts):
    """Pleated leather, a face of polished walnut from door to door under a black roll, round instruments, and a wheel with two spokes."""
    new, face_ = [], .345
    seats(new, SEAT_AT, 6, -.240)
    for o in (new[2], new[7]):      # the head restraints of this car are narrower and stand higher
        mid = sum((v.co.x for v in o.data.vertices)) / len(o.data.vertices)
        for v in o.data.vertices:
            v.co.x, v.co.z = mid + (v.co.x - mid) * .84, v.co.z + .016
    hide = mat(SEAT), mat(HIDE)
    if HIDE != SEAT:
        for o in new:
            for i, m in enumerate(o.data.materials):
                if m == hide[0]:
                    o.data.materials[i] = hide[1]
    steering(new, SEAT_AT, [math.pi * 7 / 6, math.pi * 11 / 6])
    new += [box((0, face_ + .150, .905), (1.380, .400, .050), CABIN, .022, 2), dimmed(box((0, face_ + .070, .838), (1.360, .140, .098), WALNUT, .008, 1), .60), box((0, face_ + .075, .745), (1.360, .200, .090), CABIN, .030, 1),
            box((0, face_ + .030, .630), (.270, .190, .180), CABIN, .024, 1), box((0, face_ - .066, .640), (.240, .010, .130), TRIM, .004, 1), box((0, -.02, .290), (1.300, 1.45, .02), CABIN), box((0, -1.440, .905), (1.220, .300, .024), CABIN, .008, 1)]
    for x_, z_, r in ((-.475, .840, .047), (-.300, .840, .047), (-.180, .862, .024), (-.110, .862, .024), (-.040, .862, .024), (.030, .862, .024)):
        new += [dimmed(turned([(0, r + .0025), (.0045, r + .0015), (.0050, r - .0005), (.0010, r - .0025)], 14, RIM, (x_, face_, z_), (0, -1, 0)), .35), turned([(.0015, r - .004), (.0015, 0)], 12, TIRE, (x_, face_, z_), (0, -1, 0))]
    CAR.beside_wheels(new, wider(ARCH_B))
    parts += new + looking_glass(.220, 1.222, (0, 1.298))


def under(parts):
    """What one sees of the underside from low down."""
    parts += [box((0, -2.03, .405), (.92, .54, .11), TIRE, .03, 1), box((0, 1.60, .290), (.84, .70, .10), TIRE, .03, 1), box((0, 0, .262), (1.20, 2.1, .03), TIRE)]


def slotted(x0, r0, x1, r1, n, share, deep, material, seat_=.006):
    """A bright sloping ring from (x0, r0) outwards to (x1, r1) with n holes that grow wider outwards. Their edges slope down into the dark. share: how much of the way around is open."""
    verts, faces, materials = [], [], []
    at_ = lambda r, d=0: x0 + (x1 - x0) * (r - r0) / (r1 - r0) - d
    for k in range(n):
        a, h = math.tau * (k + .5) / n, math.pi / n
        s = len(verts)
        e, lo, hi = h * share, r0 + seat_, r1 - seat_ * .8
        verts += [polar(at_(r), r, a + b) for r, b in [(r0, -h), (r1, -h), (r1, -e), (r1, e), (r1, h), (r0, h), (r0, e), (r0, -e)]]
        slot = [(lo, -e), (hi, -e), (hi, 0), (hi, e), (lo, e), (lo, 0)]
        for d, t in ((0, 0), (deep * .4, .0035), (deep, .0045)):
            verts += [polar(at_(r, d), r + (t if r == lo else -t), a + b * (1 - t / (r * e))) for r, b in slot]
        # Around the hole: the field of the ring, cut at the same angles.
        field = [(s + 0, s + 1, s + 9, s + 8, s + 7)[:4], (s + 0, s + 8, s + 7), (s + 1, s + 2, s + 9), (s + 2, s + 3, s + 10, s + 9), (s + 3, s + 11, s + 10), (s + 3, s + 4, s + 11), (s + 4, s + 5, s + 12, s + 11), (s + 5, s + 6, s + 12), (s + 6, s + 7, s + 13, s + 12), (s + 7, s + 8, s + 13)]
        faces += field
        materials += [material] * len(field)
        for j in range(2):
            for i in range(6):
                p, q = s + 8 + j * 6 + i, s + 8 + j * 6 + (i + 1) % 6
                faces.append((p, q, q + 6, p + 6))
                materials.append(material if not j else TIRE)
        faces.append(tuple(range(s + 20, s + 26)))
        materials.append(TIRE)
    o = mesh(verts, faces, materials)
    if sum(f.normal.x * f.area for f in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def tyre(wide, n=28):
    w = wide / 2
    half = [(w * .78, LIP - .006), (w * .93, LIP + .006), (w * .985, LIP + .024), (w, RADIUS * .800), (w * .965, RADIUS * .895), (w * .86, RADIUS * .965), (w * .71, RADIUS * .995), (w * .30, RADIUS)]
    half += [(-a, r) for a, r in reversed(half)]
    return spin([(a, r, TIRE if i else None) for i, (a, r) in enumerate(half)], n)


def wheel():
    """The bright steel wheel: a deep barrel, twelve slots, a raised ring around the five nuts, and a tall cap with the maker's cat."""
    parts = [tyre(TIRE_W), spin([(-.084, LIP + .008, None), (-.084, 0, TRIM)], 24)]
    parts.append(spin([(.0470, .1725, None), (.0520, .1775, RIM), (.0640, .1840, RIM), (.0800, .1905, RIM), (.0845, .1945, RIM), (.0860, .2010, RIM), (.0830, LIP + .0015, RIM)], 30))
    parts.append(slotted(.0600, .1150, .0470, .1725, 12, .50, .016, RIM))
    parts.append(spin([(.0480, .0850, None), (.0500, .0905, RIM), (.0640, .1020, RIM), (.0690, .1085, RIM), (.0675, .1130, RIM), (.0600, .1150, RIM)], 30))
    parts.append(spin([(.0480, .0330, None), (.0480, .0850, STEEL)], 20))
    for k in range(5):
        a = math.tau * (k + .25) / 5
        nut = spin([(.0780, 0, None), (.0780, .0070, RIM), (.0740, .0095, RIM), (.0480, .0110, RIM)], 6)
        nut.data.transform(Matrix.Translation(Vector(polar(0, .0605, a))))
        parts.append(nut)
    parts.append(spin([(.0975, 0, None), (.0975, .0235, TIRE), (.1000, .0245, RIM), (.1000, .0285, RIM), (.0960, .0305, RIM), (.0560, .0365, RIM), (.0480, .0375, RIM)], 20))
    for o in parts:
        finish(o, 36)
    cat = growler(badges.Place((.0977, 0, 0), (1, 0, 0)), .0330, RIM)
    return join("wheel", parts + cat)


ROUGH_F = [(1.786, .20), (1.788, .40), (1.742, .548), (1.640, .655), (1.435, .715), (1.235, .668), (1.105, .540), (1.046, .36), (1.026, .20)]
ROUGH_B = [(-1.034, .20), (-1.057, .36), (-1.098, .520), (-1.226, .628), (-1.447, .668), (-1.660, .636), (-1.776, .555), (-1.768, .397), (-1.720, .25)]


def traffic(level):
    """The car for the distance, from the same lines with few points: glass, lamps and bright parts lie on the paint."""
    far = level == "far"
    stations = [REAR, -2.44, -2.28, -1.78, -1.44, -1.22, -1.08, .12, 1.03, 1.44, 1.80, 2.03, FRONT] if far else [REAR, -2.36, -1.76, -1.24, -1.06, .12, 1.03, 1.70, 2.02, FRONT]
    k, arches = 3 if far else 6, [ROUGH_F, ROUGH_B] if far else [[a[i] for i in (0, 2, 3, 5, 6, 8)] for a in (ROUGH_F, ROUGH_B)]
    arches = [[p for p in a[:-1] for _ in range(k)] + a[-1:] for a in arches]
    parts, hull = light(COACH, level, stations, arches, [], [], CAR.inner + .01)
    # The painted aprons below the bumpers stand just before the coarse skin.
    under_, aprons = Skin(hull), []
    for (high, cols, _), frame in ((APRON_F, FROM_FRONT), (APRON_B, FROM_BACK)):
        s, rows = -frame.d.y, []
        for c in [cols[i] for i in ((0, 4, 7 if s > 0 else 6) if far else (4, 7 if s > 0 else 6))]:
            row = []
            for x, y, z in ((c[0], c[1], high), (c[2], c[3], c[4])):
                h = frame.shoot(under_, (x, z))
                row.append(Vector((x, max(s * y, s * h[0].y + .012 if h else -9) * s, z)))
            rows.append(row)
        whole = [[Vector((-p.x, p.y, p.z)) for p in r] for r in rows[::-1] if r[0].x > .01] + rows
        aprons.append(sheet(whole, PAINT, frame.d))
    thin = lambda line, n: [line[round(i * len(line) / n) % len(line)] for i in range(n)]
    # The bright frames first, then the glass on them.
    around = [(.612, .908), (.329, 1.168), (.226, 1.255), (.110, 1.284), (-.600, 1.296), (-.960, 1.266), (-1.183, 1.088), (-1.242, .998), (-1.205, .922)]
    front, rear = [(-.200, .930), (-.256, 1.272), (.100, 1.262), (.205, 1.230), (.556, .925)], [(-.312, .930), (-.338, 1.276), (-.890, 1.257), (-1.165, 1.074), (-1.212, 1.000), (-1.172, .936)]
    right = [decal(hull, SIDE_R, around, RIM, .007)] + [decal(hull, SIDE_R, p, GLASS, .011) for p in (front, rear)]
    screen_ = [Vector(q[:2]) for q in rounded(SCREEN.outline(), .05, 2 if far else 1)]
    parts += [decal(hull, FROM_FRONT, screen_, GLASS, .010), decal(hull, SLOPE, thin(BACKLIGHT, 20 if far else 8), GLASS, .010)]
    n = 10 if far else 6
    for x, z, r, g, y in LAMPS:
        disc_ = lambda k_, y_, m: turned([(y_, r * k_), (y_ + .001, 0)], n, m, (x, y, z), (0, 1, 0))
        right += ([turned([(-.060, r + .016), (-.002, r + .010), (-.002, r)], n, PAINT, (x, y, z), (0, 1, 0)), disc_(1.02, -.004, TIRE)] if far else [turned([(-.050, r + .012), (0, r * .9)], n, PAINT, (x, y, z), (0, 1, 0))]) + [make("lamp", [Vector((x + math.cos(a) * r * .90, y + .001, z + math.sin(a) * r * .90)) for a in np.linspace(0, math.tau, n + 1)[:-1]], [list(range(n))[::-1]], LAMP)]
    pane_ = lambda z0, z1: [(a, z) for z in (z0, z1) for a in between(LAMP_B, z)]
    for z0, z1, m, light_ in ((.6550, .7560, TAIL, .45), (.6030, .6550, AMBER, .6), (.5640, .6030, PRESSED, .75)):
        a, b, c, d = pane_(z0, z1)
        mid = [] if m != TAIL else [(between(LAMP_B, .715)[0], .715)]
        right.append(dimmed(decal(hull, FROM_BACK, [a, b, d, c] + mid, m, .008), light_))
    right.append(box((.8470, .4180, .9860), (.160, .060, .100), CHROME))
    if far:
        right.append(decal(hull, SIDE_R, [(1.8695, .636), (1.9505, .636), (1.9505, .665), (1.8695, .665)], AMBER, .007))
    for q in right:
        if q and q.name.startswith("lamp") and q.data.polygons[0].normal.y < 0:
            q.data.flip_normals()
    parts += both(right)
    # The shell of the grille as a bright block with a black front and a few bright bars.
    half = [(.262, .484), (.300, .520), (.3130, .650), (.3010, .704), (.250, .7320)]
    edge_ = half + [(0, .7480)] + [(-x, z) for x, z in half[::-1]]
    n, face, rear_ = len(edge_), [Vector((x, shell_y(min(z, .705)), z)) for x, z in edge_], [Vector((x, 2.040, z)) for x, z in edge_]
    parts.append(solid(make("shell", face + rear_, [[i, n - 1 - i, n - 2 - i, i + 1] for i in range(4)] + [[4, 6, 5]] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], CHROME)))
    hole_ = [(.258, .508), (.281, .530), (.2900, .640), (.2800, .688), (.235, .7040), (0, .7110)]
    dark = hole_ + [(-x, z) for x, z in hole_[-2::-1]]
    o = make("grille", [Vector((x, shell_y(z) + .002, z)) for x, z in dark], [list(range(len(dark)))], TIRE)
    bars_ = [make("bar", [Vector((x + d, shell_y(z) + .004, z)) for d, z in ((-w, .510), (w, .510), (w, .705 - .03 * abs(x)), (-w, .705 - .03 * abs(x)))], [[0, 1, 2, 3]], RIM) for x, w in (((0, .010), (.055, .0045), (.110, .0045), (.165, .0045), (.220, .0045), (-.055, .0045), (-.110, .0045), (-.165, .0045), (-.220, .0045)) if far else ((.125, .014), (-.125, .014)))]
    for q in [o] + bars_:
        if q.data.polygons[0].normal.y < 0:
            q.data.flip_normals()
    parts += [o] + bars_
    # Both bumpers: black below, bright above.
    for path, rubber, chrome in (((((0, 2.295), (.280, 2.284), (.570, 2.215), (.725, 2.162), (.805, 2.070), (.842, 1.830)) if far else ((0, 2.295), (.590, 2.208), (.775, 2.115), (.842, 1.830))), (.486, .366), .510),
                                 ((((0, -2.634), (.437, -2.613), (.670, -2.555), (.745, -2.440), (.845, -1.800)) if far else ((0, -2.634), (.610, -2.590), (.740, -2.450), (.845, -1.800))), (.542, .431), .5585)):
        whole = [Vector((-x, y)) for x, y in path[:0:-1]] + [Vector(p) for p in path]
        deep = [.050 + .135 * smooth(.84, .60, abs(p.x)) for p in whole]
        parts += [wrap(whole, lambda p, i, n_: [(rubber[0], 0), (rubber[1] + .004, .002), (rubber[1], .055)], TIRE), wrap(whole, lambda p, i, n_: [(rubber[0] - .004, .004), (chrome - .012, -.003), (chrome, .010), (chrome, deep[i])], CHROME)]
    way = Way(BUMP_F, 1)
    plates = [box((0, 2.308, .389), (.455, .014, .100), TRIM), decal(hull, FROM_BACK, box_of(-.258, .258, .611, .739), TRIM, .008)]
    if far:
        plates += [box((0, REAR - .018, .778), (.560, .060, .036), CHROME)] + both([make("turn", [Vector((x, way(way.of_x(x), z, .004).y, z)) for x, z in ((.563, .392), (.712, .392), (.712, .434), (.563, .434))], [[0, 1, 2, 3]], AMBER)])
        for q in plates[-2:]:
            if q.data.polygons[0].normal.y < 0:
                q.data.flip_normals()
    return [q for q in parts + plates if q] + aprons


def everything():
    """All parts but the wheel: the sister with twelve cylinders adds her own to them."""
    parts, panes = [], []
    skin, screen = shell(parts, panes)
    lamps(parts, skin)
    grille(parts)
    front_bumper(parts, skin)
    rear_bumper(parts, skin)
    tail(parts, skin)
    parts += sides(skin) + lids(skin, screen) + both(mirror() + mirror_foot(skin)) + exhausts()
    interior(parts)
    under(parts)
    return parts, panes, skin


def build():
    parts, panes, _ = everything()
    return done([o for o in parts if o], panes, wheel())


def bright_at(p):
    """The painted lips around the lamps and the hollow beside them get light from their own walls."""
    if p.y > 2.06 and abs(p.x) < .30 and .49 < p.z < .71:
        return .60 if p.y > shell_y(min(p.z, .705)) - .018 else 0
    if p.y > 2.10 and .55 < abs(p.x) < .72 and .38 < p.z < .45:      # the indicators in their recesses
        return .9
    if p.z < .42 and (p.y > 1.80 or p.y < -2.08):      # the aprons below the bumpers
        return .62 if p.y > 0 else .50
    if p.y > 1.98 and abs(p.x) < .80 and p.z > .46:
        return .70
    if p.y < -2.44 and .44 < abs(p.x) < .70 and p.z > .54:
        return .55
    if p.y < -1.78 and .535 < p.z < .62:      # the blade of the rear bumper, and the paint right above it
        return .70
    if p.y < .36 and .78 < p.z < .90 and abs(p.x) < .70:      # the polished wood before the seats: its corners lie in the dark of the doors
        return .58
    return .58 if abs(p.x) < .66 and -1.50 < p.y < .36 and .35 < p.z < 1.25 else 0


if __name__ == "__main__":
    run(Spec("xj6", AXLE, RADIUS, TIRE_W, TRACK, LIP, lambda p: True, lift=.016, far_only=traffic, far_glass=False, bright=bright_at), build)
