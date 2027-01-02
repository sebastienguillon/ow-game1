"""Porsche 911 SC Targa of 1981 to 1983, in the European version. Run as in carkit.py.

Measured in thirteen photos of five cars at once, with their cameras solved together. What makes the shape: round lamps that lean back in the
ends of two tunnels, which run along the wings and stand high above the bonnet; a valley between each of them and the bonnet; haunches that swell
over the rear wheels; a tail that falls away in one slope to a red band between the lamps; and a wide black hoop with a rear window that wraps around to it.

`porsche911_open.py` exports the same car with the roof panel taken out (`lifted`): folded in half it lies under the bonnet, so nothing of it shows. The windows
are wound down, but the quarter lights stand in frames of their own. One looks into the cabin then, so it is furnished after photos of such cars (`open_cabin`).
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import functools
import badges
from family import *
from classic_wheels import mesh
from grand_touring import cockpit

AXLE, TRACK, RADIUS, TIRE_W, LIP = 1.136, (.685, .697), .318, .195, .206
FRONT, REAR = 1.885, -2.056


# --- the skin -------------------------------------------------------------------------------------------------------------------
# Measured in true coordinates (y as in a photo). The stations of the skin are bent at both ends, so that the front edge of the bonnet and the
# tail with its lamps are bowed: `true` says where a point of a station really lies.
BOW_TAIL = Curve((0, 0), (.30, .008), (.42, .018), (.48, .030), (.54, .050), (.60, .083), (.64, .118), (.67, .170), (.69, .250), (.72, .330))


def ahead(s):
    return min(max((s - 1.45) / (FRONT - 1.45), 0), 1) ** 1.5


def behind_us(s):
    return min(max((-1.50 - s) / (-1.50 - REAR), 0), 1) ** 1.5


def true(x, s):
    x = abs(x)
    if s > 1.45:
        return s - ahead(s) * .26 * x * x
    return s + behind_us(s) * BOW_TAIL(x) if s < -1.50 else s


def warp(x, y, z):
    return x, true(x, y), z


# Half width at the waist; where the shoulder starts to bend over, and how square it is.
WIDTH = Curve((-1.786, .689), (-1.70, .709), (-1.60, .729), (-1.50, .755), (-1.40, .781), (-1.30, .803), (-1.15, .817), (-1.00, .811), (-.90, .801), (-.75, .790), (-.55, .782), (.30, .783),
              (.72, .785), (.90, .792), (1.10, .797), (1.25, .797), (1.40, .790), (1.50, .775), (1.60, .747), (1.70, .714), (1.78, .684))
DROP = Curve((REAR, .090), (-1.90, .150), (-1.70, .220), (-1.40, .270), (-1.00, .240), (-.55, .230), (.40, .240), (.80, .250), (1.30, .220), (1.65, .180), (FRONT, .100))
SQUARE = Curve((1.65, 2.0), (1.80, 3.5), (FRONT, 5))
FLAT = Curve((-1.90, 3), (-1.75, .8), (-1.60, .28), (-1.45, .15), (-1.20, .15), (-1.05, .32), (-.90, .8), (-.70, 3), (1.65, 3))
HOLLOW = Curve((REAR, .20), (-1.99, .31), (-1.90, .47), (-1.75, .78), (-1.60, 1.0), (-1.45, 1.10), (-1.25, 1.10), (-1.10, .98), (-.90, .72), (-.70, .50), (.40, .47), (1.00, .50), (1.65, .50))
# The upper edge of the flank: the foot of the hoop and of the rear window, the belt below the side windows, the crest of the front wing.
BELT_X = Curve((REAR, .545), (-1.90, .525), (-1.75, .512), (-1.60, .494), (-1.50, .502), (-1.40, .526), (-1.30, .556), (-1.20, .583), (-1.10, .605), (-1.00, .624), (-.90, .640), (-.82, .648), (-.70, .658), (-.56, .676), (.08, .680), (.435, .666),
               (.60, .650), (.80, .633), (1.00, .622), (1.20, .612), (1.40, .605), (1.64, .600), (FRONT, .598))
BELT_Z = Curve((-1.20, .856), (-1.10, .849), (-1.00, .844), (-.90, .840), (-.82, .839), (-.56, .844), (.10, .848), (.435, .850), (.55, .849))
CREST = Curve((.55, .849), (.70, .847), (.83, .843), (1.00, .834), (1.17, .824), (1.335, .811), (1.47, .795), (1.585, .776), (1.66, .761))
SHAFT = Curve((-2.056, .564), (-2.01, .600), (-1.97, .630), (-1.90, .681), (-1.80, .749), (-1.70, .815), (-1.60, .870), (-1.50, .912), (-1.40, .942), (-1.30, .962), (-1.20, .971), (-.80, .985))
ROOF = Curve((REAR, .30), (-1.60, .840), (-1.455, .934), (-1.40, .964), (-1.30, 1.022), (-1.20, 1.076), (-1.10, 1.126), (-1.00, 1.165), (-.90, 1.195), (-.80, 1.218), (-.70, 1.234), (-.55, 1.249), (-.35, 1.259), (-.15, 1.263),
             (-.02, 1.262), (.06, 1.258), (.12, 1.250), (.30, 1.17), (.63, .95))
BONNET = Curve((.55, .905), (.635, .887), (.723, .872), (.80, .861), (1.00, .832), (1.20, .793), (1.40, .731), (1.555, .676), (1.725, .604), (1.83, .548), (FRONT, .497))
LAMP_AT = Vector((.599, 1.713, .654))
LEAN = Vector((0, .943, .334))    # the way a head lamp looks


def soft(curve, r=.05, lo=-1.96, hi=-.45):
    """The same curve without the small jumps of its bend, which show as creases in dark paint: averaged over a stretch, between lo and hi."""
    ts = [(k * r / 3, math.exp(-(k / 3) ** 2)) for k in range(-6, 7)]
    total = sum(w for _, w in ts)

    @functools.lru_cache(None)
    def f(s):
        share = smooth(lo, lo + .12, s) * smooth(hi, hi - .12, s)
        return curve(s) if share <= 0 else curve(s) * (1 - share) + share * sum(curve(s + t) * w for t, w in ts) / total
    return f


BELT_X, WIDTH, DROP, FLAT, HOLLOW, BELT_Z = [soft(c) for c in (BELT_X, WIDTH, DROP, FLAT, HOLLOW, BELT_Z)]
SHAFT = soft(SHAFT, .035)


def deck(x, s):
    """The tail: engine lid and haunches, on below the rear window."""
    c2, c4 = .06 - .08 * smooth(-1.80, REAR, s), .80 * smooth(REAR, -1.70, s)
    return SHAFT(s) - c2 * x * x - c4 * x ** 4


def roof(x, s):
    """Roof and rear window."""
    k = smooth(-.80, -1.10, s)
    return ROOF(s) - (.10 - .00 * k) * x * x - (.46 + .54 * k) * x ** 4


def bonnet(x, s):
    a = abs(x)
    rise = .011 * smooth(1.34, .80, s) * (1 - smooth(.250, .272, a))
    return BONNET(s) - .14 * (1 - smooth(1.55, FRONT, s) ** 1.5) * x * x + rise


def tunnel(x, y):
    """The wing on the side of the bonnet, cut off by the ring of the head lamp."""
    d = max(at(BELT_X, y) - x, 0)
    z = CREST(y) - 4.0 * d * d - 250 * smooth(.8, 1.3, y) * d ** 4
    return min(z, LAMP_AT.z - (y - LAMP_AT.y + .034) * LEAN.y / LEAN.z)


def swell(a, b, k):
    """The higher of two heights, with a soft fillet between."""
    return (a + b + math.sqrt((a - b) ** 2 + k * k)) / 2


def top(x, s):
    x = abs(x)
    if s < -.80:
        x = min(x, edge(s)[0])      # level beyond the edge, or the skin would look for its edge out on the shoulder
        return swell(deck(x, s), roof(x, s), .006)
    if s < .45:
        return roof(x, s)
    k = smooth(.45, .60, s)
    front = swell(bonnet(x, s), tunnel(x, true(x, s)), .012 + .012 * smooth(.9, 1.3, s))
    return front if k == 1 else roof(x, s) * (1 - k) + front * k


@functools.lru_cache(None)
def edge(s):
    """The upper edge of the flank at a station: (x, z), and how high it would be if the lamp did not cut the wing off."""
    x = BELT_X(true(.6, s))
    if s < .55:
        k = smooth(-1.32, -1.02, s)
        z = BELT_Z(s) * k + deck(x, s) * (1 - k) if k < 1 else BELT_Z(s)
        return x, z, z
    return x, top(x, s), max(CREST(true(x, s)), top(x, s))


def width(s):
    x = .75
    for _ in range(12):
        x = (x + WIDTH(true(x, s))) / 2
    return x


def bend(h, s):
    """How far out the shoulder is at a share h of its height: a slope that rounds into the waist. FLAT: how soon it turns into a straight slope;
    HOLLOW: above 1 the slope starts steep and swells out, as below the rear window; .5 is a quarter of an ellipse."""
    if s > 1.65:
        n = SQUARE(s)
        return max(1 - h ** n, 0) ** (1 / n)
    e = FLAT(s)
    return max(1 - (math.sqrt(h * h + e * e) - e) / (math.sqrt(1 + e * e) - e), 0) ** HOLLOW(s)


SHARES = (1, .62, .38, .20, .085, .024, 0)      # heights of the lines over the shoulder: shares of its drop below the edge


def shoulder(i):
    def z(s):
        _, low, high = edge(s)
        return min(high - DROP(s) * SHARES[i], low - .0011 * (len(SHARES) - 1 - i))

    def x(s):
        inner, outer = edge(s)[0], width(s)
        return inner + (outer - inner) * bend(1 - SHARES[i], s)
    return z, x


BOTTOM = Curve((REAR, .345), (-1.885, .330), (-1.69, .285), (-1.53, .248), (-1.44, .185), (1.44, .180), (1.50, .222), (1.60, .245), (1.72, .275), (FRONT, .320))


def low(z, inset):
    """A line below the waist: its height, and how far it lies inside the greatest width."""
    def height(s):
        return max(BOTTOM(s) + (z - .180) * .4, min(z, shoulder(0)[0](s) - .05 * (.62 - z) / .17))
    # Behind the bumpers the body is a little narrower.
    return height, lambda s: width(s) - inset - (.018 * smooth(-1.77, -1.90, s) + .020 * smooth(1.56, 1.70, s)) * (z < .5)


def side(dz, dx, bulge):
    """A line of the side windows, the hoop and the wrapped glass behind it."""
    return (lambda s: edge(s)[1] + dz), (lambda s: edge(s)[0] - dx + bulge * smooth(-.55, -.86, s))


LINES = [Line(BOTTOM, lambda s: width(s) - .060, 1), Line(*low(.250, .014), 1), Line(*low(.300, .008), 2), Line(*low(.450, .002), 2), Line(*shoulder(0), 2), Line(*shoulder(1), 2), Line(*shoulder(2), 2),
         Line(*shoulder(3), 2), Line(*shoulder(4), 2), Line(*shoulder(5), 1, fine=True), Line(*shoulder(6), 2),
         Line(*side(.055, .021, .009), 2), Line(*side(.105, .041, .018), 2), Line(*side(.155, .064, .024), 2), Line(*side(.205, .088, .026), 2), Line(*side(.255, .108, .022), 2), Line(*side(.305, .127, .010), 1),
         Line(*side(.345, .140, .004), 1)]


def corner(s):
    """How round the skin turns from the side of the cabin into the roof and the rear window; the crests of the wings are drawn by the lines."""
    if s > .50:
        return .010, .002
    ridge = max(roof(.56, s) - edge(s)[1], 0)
    return min(.012 + ridge * .20, .055), min(.003 + ridge * .15, .045)


SCREEN = Windscreen((.500, .045, 1.205, .075, .044), (.640, .475, .852, .160, .035), (.587, .650, .085), pillar=((.687, .870), (.562, 1.150)), seal=.026, round=(.050, .055), tight=.012,
                    level=(.80, .87), back=.20, ahead=.18)
STATIONS = [*np.linspace(REAR, -1.86, 10), *np.linspace(-1.83, -1.50, 10), *np.linspace(-1.47, -1.16, 13), *np.linspace(-1.12, -.80, 11), *np.linspace(-.75, .05, 11), *np.linspace(.72, 1.60, 24),
            *np.linspace(1.63, 1.80, 20), 1.815, 1.83, 1.845, 1.86, 1.873, FRONT]
COACH = Coach(STATIONS, LINES, top, corner, [0, .03, .065, .10, .14, .18, .22, .26, .30, .345, .395, .45, .505, .55, .565, .58, .62, .70, .80, .90, 1], warp, .012, .008, screen=SCREEN)
COACH.valley = "flat"
COACH.cols.update({None: ([.2, .4, .55, .65, .73, .79, .84, .885, .92, .95, .975, 1], 8)})

ARCH_F = smooth_line([(.725, .150), (.732, .202), (.758, .317), (.789, .409), (.836, .501), (.894, .575), (.967, .627), (1.041, .654), (1.115, .664), (1.188, .659), (1.262, .639), (1.326, .605), (1.386, .546),
                      (1.425, .487), (1.448, .410), (1.464, .333), (1.472, .220)], 2)[::-1]
ARCH_B = smooth_line([(-.715, .150), (-.721, .233), (-.755, .314), (-.784, .401), (-.818, .487), (-.878, .560), (-.951, .614), (-1.025, .641), (-1.114, .648), (-1.203, .640), (-1.281, .620), (-1.347, .585),
                      (-1.402, .538), (-1.444, .480), (-1.467, .429), (-1.480, .377), (-1.490, .220)], 2)
SIDE_GLASS = [[(.098, .864, .015), (-.018, 1.166, .012), (.034, 1.148, .020), (.300, .884, .020), (.292, .864, .015)],
              [(.066, .864, .012), (-.055, 1.170, .012), (-.30, 1.172, .3), (-.636, 1.150, .020), (-.552, .862, .020)]]


class Dome(Frame):
    """A drawing board around a point, for a window that wraps around: (u, v) = the direction from there, sideways and up."""

    def __init__(self, middle, size):
        self.o, self.size, self.d = Vector(middle), size, Vector((0, .85, -.5)).normalized()

    def ray(self, p):
        a, b = p[0] / self.size, p[1] / self.size
        return Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))

    def shoot(self, skin, p):
        r = self.ray(p)
        return skin.hit(self.o + r * 2, -r)

    def spot(self, p):
        q = (Vector(p) - self.o).normalized()
        return Vector((math.atan2(q.x, -q.y) * self.size, math.asin(q.z) * self.size))

    def pocket(self, skin, outline, depth, material, step=.05, out=.10):
        v, f, n = fill(outline, step)
        far, near = [], []
        for p in v:
            h, r = self.shoot(skin, p)[0], self.ray(p)
            far.append(h + r * out)
            near.append(h - r * depth)
        m = len(v)
        return solid(make("cut", far + near, [list(t) for t in f] + [[i + m for i in reversed(t)] for t in f] + [[i, (i + 1) % n, (i + 1) % n + m, i + m] for i in range(n)], material))


# The rear window: the middle of its seal, from the middle of the upper edge down the right side and around to the middle below.
DOME = Dome((0, -.70, .74), .7)
WRAP = [(0, -.905, 1.19), (.20, -.900, 1.18), (.36, -.888, 1.165), (.450, -.878, 1.145), (.505, -.866, 1.115), (.545, -.856, 1.075), (.590, -.843, 1.01), (.615, -.833, .955), (.632, -.826, .905), (.640, -.832, .872),
        (.636, -.880, .857), (.628, -.98, .857), (.613, -1.10, .862), (.591, -1.19, .872), (.556, -1.275, .888), (.50, -1.345, .903), (.42, -1.392, .916), (.30, -1.424, .928), (.15, -1.443, .936), (0, -1.446, .940)]


# What the roof leaves open: the edge along the quarter light and the header, and that of the hoop, in side view from the door up.
HOOP = [(-.552, .8635), (-.636, 1.150), (-.688, 1.262)]
OPENING = HOOP + [(-.688, 1.40), (-.050, 1.40), (-.050, 1.205), (-.012, 1.176), (.108, .8635)]
HEADER = Curve((0, .012), (.25, .000), (.40, -.022), (.50, -.050))      # its rear edge from above: bowed like the screen


def opening():
    half = [(x, HEADER(x)) for x in np.linspace(0, .50, 9)]
    return [prism(OPENING, "x", -1.2, 1.2, TRIM), prism(mirror_x(half) + [(-.50, -.30), (.50, -.30)], "z", 1.10, 1.40, TRIM)]


def reveal(skin, around):
    """The black frame around the rear window on the inside: down the edge of the opening, then away from it. Without the roof one sees how rough the metal is cut there."""
    middle, rows = sum(around, Vector((0, 0))) / len(around), []
    for p in around:
        far = (DOME.shoot(skin, p)[0] - DOME.o).length
        deep, out = .125 - .042 * smooth(.20, .50, p.y / DOME.size), (p - middle).normalized()
        rows.append([DOME.o + DOME.ray(p + out * u) * (far - d) for u, d in ((-.004, .010), (-.006, deep), (.004, deep + .010), (.050, deep - .004), (.090, .055), (.110, .026))])
    return sheet(rows + rows[:1], CABIN, -DOME.d)


def shell(parts, panes, lifted):
    hull = COACH.hull()
    skin, screen = Skin(hull), behind(hull, lambda x: SCREEN.y(1, x) + .05)
    # Smoothed in space: on the board the lines bend more and more towards its pole, which is close to the upper edge.
    around = WRAP + [(-x, y, z) for x, y, z in WRAP[-2:0:-1]] + WRAP[:1]
    around = [DOME.spot(p) for p in smooth_line(around, 4)[:-1]]
    front = rounded(SCREEN.outline(), .04)
    cuts = [pocket(screen, FROM_FRONT, front, .20, TRIM, .09, .03), DOME.pocket(skin, around, .14, TRIM, .07)]
    room = COACH.room(-1.20, .42, .215, wall=.045, shelf=(-.72, .66))
    cut(room, wheel_houses(ARCH_B, .50, CABIN))
    cuts += [room] + tub(ARCH_F, .50) + tub(ARCH_B, .50)
    if lifted:
        cuts += opening()
    windows = SIDE_GLASS[:1] if lifted else SIDE_GLASS
    for line in windows:
        cuts += hole(rounded(line, .02))
    # Air for the cabin in the rear edge of the bonnet, the engine's grille, and the recess behind the door handles.
    cuts += [pocket(skin, f, DISH, .017, PAINT, .02, draft=.012, lift=.001) for f in (SIDE_R, SIDE_L)]
    cuts += [pocket(skin, FROM_TOP, SLOT, .022, TIRE, .04, lift=.002), pocket(skin, FROM_TOP, rounded(GRILLE, .03), .030, TIRE, .05, lift=.002)]
    # Hoop and roof panel are black, and so is the rubber behind the painted header.
    painted(hull, FROM_TOP, mirror_x([(0, .066), (.30, .052), (.47, .012 if lifted else .030), (.560, -.022 if lifted else .012), (.600, -.20), (.655, -.50), (.671, -.560), (.6655, -.700), (.654, -.795), (.640, -.87), (.55, -.93), (.30, -.96), (0, -.97)]), SATIN)
    carve(hull, cuts)
    parts.append(hull)
    clear, right = [], []
    for line in windows:
        g, seal = glaze(skin, SIDE_R, rounded(line, .02), .020, sunk=.006)
        clear.append(g)
        right += seal
    g, seal = glaze(screen, FROM_FRONT, front, .026, None, .10, rubber=TIRE)
    panes.append(g)
    parts += seal
    g, seal = glaze(skin, DOME, around, .026, None, .07, rubber=TIRE)
    panes.append(g)
    parts += seal
    if lifted:
        parts.append(reveal(skin, around))
    panes += both(clear)
    right += [fold(skin, ARCH_F, .005, .026), fold(skin, ARCH_B, .006, .028)]
    parts += both(right) + joints(skin) + trim(skin, screen, lifted)
    return skin


# --- joints and trim -----------------------------------------------------------------------------------------------------------------
SLOT = [Vector((x, SCREEN.y(2, x) + .010)) for x in np.linspace(-.254, .254, 13)] + [Vector((x, SCREEN.y(2, x) + .050)) for x in np.linspace(.246, -.246, 13)]
GRILLE = mirror_x([(0, -1.548, .5), (.25, -1.547, .3), (.424, -1.538, .050), (.420, -1.722, .050), (.25, -1.737, .3), (0, -1.742, .5)])
DOOR_F = [(.440, .846), (.512, .834), (.572, .815), (.608, .769), (.626, .691), (.630, .601), (.627, .500), (.617, .385), (.609, .304)]
DOOR_B = [(-.545, .849), (-.567, .816), (-.573, .754), (-.560, .681), (-.519, .570), (-.466, .447), (-.431, .373), (-.401, .334), (-.364, .311), (-.310, .304)]


def fold(skin, path, rise, width):
    """The folded edge of a wheel arch, like `lip`, but it runs out softly at both ends too."""
    pts = resample([p for p in path if p.y > .255], .025, False)
    long = [0]
    for a, b in zip(pts, pts[1:]):
        long.append(long[-1] + (b - a).length)
    rows = []
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        k = smooth(-.01, .12, min(long[i], long[-1] - long[i]))
        row = [SIDE_R.shoot(skin, p + out * u) for u in (-.0015, -.0015, .002, width * .3, width * .7, width)]
        if all(row):
            rows.append([h[0] - SIDE_R.d * (d if d < 0 else d * k) for h, d in zip(row, (-.02, rise * .7, rise, rise, rise * .65, -.0045))])
    return sheet(rows, PAINT, SIDE_R.d)


DISH = [(-.431 + .043 * math.cos(b), .724 + .032 * math.sin(b)) for b in np.linspace(0, math.tau, 24, False)]


def panel():
    """The roof panel between the screen and the hoop: grained, and a finger's breadth proud of the hoop behind it."""
    rows, n = [], 14
    ys = [.058, .050, *np.linspace(.02, -.655, 11), -.683, -.690]
    for j, y in enumerate(ys):
        s, row = min(y, .0), []
        x = COACH.flank(s)
        wide = x(COACH.edge(s, x)) - .009
        rim = j in (0, len(ys) - 1)
        for i in range(-n, n + 1):
            u = math.sin(i / n * math.pi / 2) if abs(i) < n else math.copysign(1, i)
            q = u * wide
            back = .030 * (1 - u * u)               # both edges are bowed a little
            yy = y + (back if y > 0 else -back * .6) * min(abs(y - (-.32)) / .36, 1)
            row.append(Vector((q, yy, COACH.top(abs(q), yy) + (-.004 if rim or abs(i) == n else .0085))))
        rows.append(row)
    o = sheet(rows, TIRE, (0, 0, -1))
    finish(o, 50)
    return o


def joints(skin):
    right = [seam(skin, SIDE_R, DOOR_F), seam(skin, SIDE_R, DOOR_B),
             # Bonnet, engine lid, and the joint between the wings and the bumpers.
             seam(skin, FROM_TOP, [(.587, .652), (.578, .72), (.564, .80), (.530, 1.0), (.495, 1.2), (.463, 1.4), (.438, 1.55), (.413, 1.70), (.397, 1.80), (.388, 1.850)]),
             seam(skin, FROM_TOP, [(.488, -1.500), (.480, -1.60), (.470, -1.70), (.452, -1.80), (.437, -1.90), (.427, -1.97), (.423, -2.028)]),
             seam(skin, SIDE_R, [(1.418, .507), (1.522, .511), (1.60, .515)], n=0), seam(skin, SIDE_R, [(-1.462, .463), (-1.536, .483), (-1.628, .492), (-1.765, .497)], n=3),
             seam(skin, FROM_TOP, [(.652, .452), (.640, .50), (.622, .58), (.587, .652)], n=3)]
    out = both(right)
    out.append(seam(skin, FROM_TOP, SCREEN.across(1, -.587), n=0))
    out.append(seam(skin, FROM_TOP, [(-.488, -1.500), (-.468, -1.497), (-.40, -1.499), (-.25, -1.502), (0, -1.503), (.25, -1.502), (.40, -1.499), (.468, -1.497), (.488, -1.500)], .0065, n=2))
    return out


def trim(skin, screen, lifted):
    along = np.linspace(.748, -.775, 14)
    right = [strip(skin, SIDE_R, [(y, .2755) for y in along], .050, .010, TRIM, .10)]
    # Black rail under the side windows, and the two posts of the quarter light.
    right.append(ribbon(skin, SIDE_R, [(y, .8555) for y in np.linspace(.300, -.545, 12)], .010, TIRE, .003, step=.08, crown=.002))
    if lifted:      # the frame of the quarter light stands by itself
        post = [(-.012, -.018), (-.012, .002), (-.007, .006), (.007, .006), (.012, .002), (.012, -.018), (-.012, -.018)]
        right.append(sweep(skin, SIDE_R, [(.086, .852), (-.036, 1.180)], post, TIRE, False, .06))
    else:
        right.append(ribbon(skin, SIDE_R, [(.083, .862), (-.036, 1.170)], .020, TIRE, .005, step=.05, crown=.003))
    # Door handle: a round recess behind a black lever, with the lock in its rear end.
    p = on(skin, SIDE_R)
    right += [box(p(-.440, .727, .014), (.014, .185, .017), TRIM, .005, 2), box(p(-.510, .727, .009), (.020, .050, .032), TRIM, .008, 2)]
    right.append(turned([(-.002, .0085), (.006, .008), (.007, 0)], 12, CHROME, p(-.515, .727, .018), (1, 0, 0)))
    # Side repeater.
    right.append(patch("bed", skin, SIDE_R, rounded([(.698, .678), (.742, .678), (.742, .702), (.698, .702)], .004), TIRE, .002, .03))
    right.append(quad_lens(on(skin, SIDE_R), [(.739, .680), (.701, .680), (.701, .700), (.739, .700)], AMBER, .010, 0, 4))
    # Three slots in the hoop.
    for k in range(3):
        d = -.0213 * k
        right.append(ribbon(skin, SIDE_R, [(-.692 + d, 1.112), (-.664 + d, 1.022), (-.637 + d, .934)], .009, TIRE, .0016, step=.04))
        right.append(ribbon(skin, SIDE_R, [(-.698 + d, 1.112), (-.670 + d, 1.022), (-.643 + d, .934)], .003, RIM, .0016, step=.04))
    out = both(right)
    if lifted:
        # The rubbers along the hoop and behind the header.
        out += [rim(skin, lambda x, z: float(np.interp(z, [p[1] for p in HOOP], [p[0] for p in HOOP])), (.700, HOOP[0][1]), 25), rim(skin, lambda x, z: HEADER(x), (.545, 1.190), 19)]
    else:
        out.append(panel())
    # The mesh in the bonnet's slot and the slats of the engine's grille.
    for k in range(3):
        out.append(ribbon(skin, FROM_TOP, [(x, SCREEN.y(2, x) + .019 + .011 * k) for x in np.linspace(-.246, .246, 9)], .003, TRIM, -.008, step=.2))
    for k in range(13):
        y = -1.5585 - .0146 * k
        half = .414 - (.018 if k in (0, 12) else .004 if k in (1, 11) else 0)
        out.append(ribbon(skin, FROM_TOP, [(x, y - .004 * (x / .4) ** 2) for x in np.linspace(-half, half, 11)], .0075, SATIN, -.003, step=.2, crown=.003))
    # Wipers lying to the left, their jets, the aerial and the filler flap on the left wing.
    glass_ = on(screen, FROM_FRONT)
    for foot, middle, a, b in ((.177, (-.085, .938), (.095, .913), (-.300, .951)), (-.171, (-.435, .934), (-.250, .910), (-.612, .938))):
        base = FROM_TOP.shoot(skin, (foot, .634))[0]
        out += [turned([(-.004, .013), (.012, .012), (.024, .009), (.027, 0)], 12, TIRE, base, (0, .25, 1)),
                tube([base + Vector((0, 0, .020)), base + Vector((-.030, -.012, .034)), glass_(*middle, .022)], .0055, TRIM, 6),
                tube([glass_(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, .011) for t in np.linspace(0, 1, 7)], .0058, TIRE, 6)]
    for x, y in ((.305, .646), (-.284, .646)):
        at, nor, _ = FROM_TOP.shoot(skin, (x, y))
        out.append(turned([(-.002, .009), (.007, .007), (.010, 0)], 10, TRIM, at, nor))
    at, nor, _ = FROM_TOP.shoot(skin, (.668, .742))
    out += [turned([(-.004, .014), (.008, .013), (.016, .007), (.024, .006), (.026, 0)], 14, TIRE, at, nor)]
    flap_ = Frame((-.72, .86, .80), (0, 1, 0), (.6, 0, -.8), (.8, 0, .6))
    ring_ = [(.074 * math.cos(b), .010 + .066 * math.sin(b)) for b in np.linspace(math.radians(-218), math.radians(38), 26)]
    out.append(seam(skin, flap_, ring_ + [ring_[0]], n=0))
    return out


# --- lamps ---------------------------------------------------------------------------------------------------------------------------
LENS_X, LENS_Z = .0945, .1085      # half width and half height of the glass
SIDEWAYS, UPWARDS = Vector((1, 0, 0)), Vector((0, -LEAN.z, LEAN.y)).normalized()


def lamp_place(a, grow, d, middle=LAMP_AT):
    return middle + SIDEWAYS * ((LENS_X + grow) * math.cos(a)) + UPWARDS * ((LENS_Z + grow) * math.sin(a)) + LEAN.normalized() * d


def oval(profile, material, n=36):
    """A ring around a head lamp. profile: (how far outside the glass, how far ahead) from the back round the face to the inside."""
    rows = [[lamp_place(a, *p) for p in profile] for a in np.linspace(0, math.tau, n + 1)]
    o = sheet(rows, material, -LEAN)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum((f.calc_center_median() - LAMP_AT).dot(f.normal) * f.calc_area() for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    finish(o, 45)
    return o


def head_lamp():
    out = [oval([(.0155, -.075), (.0175, -.030), (.0175, -.008), (.0155, .000), (.0110, .0035), (.0055, .0025), (.0030, -.003)], PAINT),
           oval([(.0045, -.002), (.0020, .0015), (-.0020, -.001), (-.0030, -.012)], TRIM, 30)]
    cols, rows, grid = 48, 6, []
    for i in range(cols + 1):
        u = math.sin((i / cols - .5) * math.pi)
        half = math.sqrt(max(0, 1 - u * u))
        row = []
        for k in range(rows + 1):
            v = (2 * k / rows - 1) * half
            d = -.002 + .021 * (1 - (u * u + v * v)) + (.0011 * (i % 2) if 0 < k < rows else 0)
            row.append(LAMP_AT + SIDEWAYS * (u * LENS_X) + UPWARDS * (v * LENS_Z) + LEAN.normalized() * d)
        grid.append(row)
    glass = sheet(grid[1:-1], LAMP, -LEAN)
    finish(glass, 6)
    frost(glass, rows)
    screw = turned([(-.002, .0055), (.0015, .005), (.002, 0)], 8, RIM, lamp_place(-math.pi / 2, .0100, .0035), LEAN)
    return out + [glass, screw]


def tail_place(u, v, d):
    """A point of the panel with the lamps at the tail, u metres along it from the middle, d ahead of it."""
    k = min(max(u if u >= 0 else -u, 0), TAIL_LONG[-1])
    x = float(np.interp(k, TAIL_LONG, TAIL_XS))
    y = REAR + BOW_TAIL(x)
    slope = (BOW_TAIL(x + .002) - BOW_TAIL(x - .002)) / .004
    nor = Vector((slope, -1, 0)).normalized()
    p = Vector((x, y, v)) + nor * d
    return Vector((math.copysign(p.x, u if u else 1), p.y, p.z))


TAIL_XS = np.concatenate([np.linspace(0, .55, 23), np.linspace(.555, .705, 61)])
_ys = [BOW_TAIL(float(x)) for x in TAIL_XS]
TAIL_LONG = np.concatenate([[0], np.cumsum(np.hypot(np.diff(TAIL_XS), np.diff(_ys)))])


def arc(x):
    return float(np.interp(x, TAIL_XS, TAIL_LONG))


def tail_lamps(parts, skin):
    lo, hi = .478, .5595
    end_low, end_high = arc(.6925), arc(.679)
    right = [area(tail_place, [(arc(.4245), lo - .008), (end_low + .010, lo - .008), (end_high + .008, hi + .008), (arc(.4245), hi + .008)], TIRE, .004, 26, 1)]
    edge_ = lambda u, v, d: tail_place(u, v, d + .005)
    a, b, c = arc(.434), arc(.503), arc(.531)
    right += [quad_lens(edge_, [(a, lo), (b - .001, lo), (b - .001, hi), (a, hi)], TAIL, .006, 6, 5), quad_lens(edge_, [(b + .001, lo), (c - .001, lo), (c - .001, hi), (b + .001, hi)], REFLECTOR, .006, 5, 5),
              quad_lens(edge_, [(c + .001, lo), (end_low, lo), (end_high, hi), (c + .001, hi)], AMBER, .006, 12, 5)]
    parts += both(right)
    # The red band between them: a reflector, not a lamp.
    parts.append(area(tail_place, [(-arc(.4255), lo - .008), (arc(.4255), lo - .008), (arc(.4255), hi + .008), (-arc(.4255), hi + .008)], TIRE, .003, 16, 1))
    band = area(tail_place, [(-.330, lo + .001), (.330, lo + .001), (.330, hi - .001), (-.330, hi - .001)], RED, .008, 16, 1)
    parts.append(band)
    parts += both([quad_lens(lambda u, v, d: tail_place(u, v, d + .005), [(.333, lo + .001), (.4195, lo + .001), (.4195, hi - .001), (.333, hi - .001)], RED, .004, 7, 5)])
    parts += porsche_word(badges.spot(Skin(band), FROM_BACK, (0, (lo + hi) / 2), True))


def softened(pen):
    """Pen points, some with a radius as their third number: those corners become curves."""
    out = []
    for i, (x, y, *r) in enumerate(pen):
        p = Vector((x, y))
        if r:
            a, b = [p + (Vector(q[:2]) - p).normalized() * r[0] for q in (pen[i - 1], pen[(i + 1) % len(pen)])]
            out += [tuple(a.lerp(p, t).lerp(p.lerp(b, t), t)) for t in (0, .33, .67, 1)]
        else:
            out.append((x, y))
    return out


@badges.marked(2)
def porsche_word(place, h=.035, pen=.0095, wide=2.0):
    """PORSCHE in the broad square letters of the red band. They are drawn half as wide and then stretched, which makes the upright strokes twice as thick as the level ones."""
    out, t = [], pen / 2
    b, m, u, r = t, h * .43, h - t, .0075
    q = .0058  # the S has two curves on each short upright: larger ones would overlap
    for a, z, letter in ((-.3240, -.2401, "P"), (-.2331, -.1473, "O"), (-.1354, -.0482, "R"), (-.0426, .0426, "S"), (.0482, .1368, "C"), (.1438, .2324, "H"), (.2436, .3240, "E")):
        a, z = a / wide, z / wide
        l, k = a + t, z - t
        bowl = [(l, 0), (l, u), (k, u, r), (k, m, r), (l, m)]
        pens = {"P": [bowl], "R": [bowl, [(k - .013, m), (k - .001, m * .80, .005), (k, 0)]], "S": [[(z - .0015, u), (l, u, q), (l, h / 2, q), (k, h / 2, q), (k, b, q), (a, b)]],
                "C": [[(z, u), (l, u, r), (l, b, r), (z, b)]], "H": [[(l, 0), (l, h)], [(k, 0), (k, h)], [(l, h / 2), (k, h / 2)]], "E": [[(z, u), (l, u, .004), (l, b, .004), (z, b)], [(l, h / 2), (z - .001, h / 2)]],
                "O": [[(l, u, r), (k, u, r), (k, b, r), (l, b, r)]]}[letter]
        out += [badges.stroke(lambda x, y, d: place(x * wide, y - h / 2, d), softened(p), pen, TIRE, 0, .0016, letter == "O") for p in pens]
    return out


# --- bumpers -------------------------------------------------------------------------------------------------------------------------
NOSE_PLAN = [(.7440, 1.676), (.7240, 1.760), (.676, 1.842), (.606, 1.898), (.526, 1.938), (.40, 1.977), (.20, 2.011), (0, 2.023)]
TAIL_PLAN = [(.7200, -1.872), (.7120, -1.925), (.692, -1.975), (.654, -2.025), (.600, -2.068), (.530, -2.099), (.46, -2.112), (.30, -2.120), (0, -2.126)]


def bumper_shape(front):
    if front:
        return [(.462, .120), (.473, .080), (.473, .062), (.468, .034), (.459, .014), (.447, .004), (.438, .002), (.392, .002), (.380, .003), (.368, .009), (.358, .024), (.354, .050), (.354, .120)]

    def shape(p, i, n):
        low = .250 + .092 * smooth(.40, .67, abs(p.x))
        return [(.462, .120), (.474, .085), (.473, .060), (.468, .030), (.459, .012), (.447, .003), (.434, .001), (.372, .001), (.360, .002), (low + .030, .006), (low + .010, .014), (low, .034), (low, .120)]
    return shape


def bumpers(parts, skin):
    nose, tail = [plan(p, 3) for p in (NOSE_PLAN, TAIL_PLAN)]
    parts += [wrap(nose, bumper_shape(True), PAINT), wrap(tail, bumper_shape(False), PAINT)]
    rubber = [(.3925, .010), (.3925, -.004), (.396, -.010), (.402, -.0125), (.433, -.0125), (.439, -.010), (.4425, -.004), (.4425, .010)]
    front_strip = wrap(nose, rubber, TRIM)
    parts.append(front_strip)
    # The strip behind runs from the horns outwards.
    half = [p for p in tail if p.x > .425]
    parts += both([wrap(half, [(z - .0195, d) for z, d in rubber], TRIM)])
    # Rubber on top of the front bumper, up to the bonnet and around the lamps.
    seal = plan([(.7180, 1.640), (.7030, 1.695), (.6730, 1.752), (.627, 1.805), (.563, 1.848), (.490, 1.879), (.382, 1.910), (.19, 1.939), (0, 1.950)], 3)
    parts.append(wrap(seal, [(.466, .000), (.474, .004), (.481, .020), (.487, .045), (.489, .085), (.470, .095), (.466, .050)], TIRE))
    # Indicators in the strip.
    p = on(Skin(front_strip), FROM_FRONT)
    right = [patch("bed", Skin(front_strip), FROM_FRONT, box_of(.516, .686, .3925, .4425), TIRE, .001, .03),
             quad_lens(lambda u, v, d: p(u, v, d + .003), box_of(.521, .680, .3955, .4395), AMBER, .006, 10, 5)]
    at = Vector((.600, 1.862, .470))
    right.append(turned([(-.004, .013), (.004, .013), (.008, .008), (.009, 0)], 12, TRIM, at, (0, .35, 1)))
    # Apron.
    high = [(.7440, 1.556), (.7360, 1.640), (.7120, 1.735), (.660, 1.822), (.590, 1.876), (.515, 1.913), (.393, 1.951), (.20, 1.984), (0, 1.996)]
    foot = [(.7340, 1.482), (.7240, 1.570), (.6900, 1.650), (.625, 1.712), (.555, 1.752), (.480, 1.782), (.365, 1.824), (.19, 1.868), (0, 1.888)]
    low = Curve((0, .212), (.25, .205), (.48, .198), (.62, .205), (.72, .222))
    rows = []
    for a, b in zip(plan(high, 3), plan(foot, 3)):
        a, b = Vector((a.x, a.y, .362)), Vector((b.x, b.y, low(abs(b.x))))
        out = Vector((a.x * .5, 1, 0)).normalized()
        rows.append([a.lerp(b, t) + out * (.016 * 4 * t * (1 - t)) for t in (0, .12, .3, .5, .7, .86, 1)] + [b + Vector((0, -.05, .012)) * (1 if abs(b.x) < .6 else .4)])
    parts.append(sheet(rows, PAINT, (0, -1, 0)))
    right += bellows(skin)
    parts += both(right)
    horns(parts)
    parts += number_plate(Vector((0, 2.012, .300)), False, TRIM, PLATE, (.500, .106), label=PLATE_TEXT)
    parts += number_plate(Vector((0, -2.139, .351)), True, TRIM, PLATE, (.500, .106), label=PLATE_TEXT)


PLATE_TEXT = "911 ESC 75"


def bellows(skin):
    """The folded rubber between the bumpers and the wings."""
    out = []
    for y0, y1, z0, z1, x0, x1, n in ((1.538, 1.692, .362, .505, .7790, .7480, 6), (-1.768, -1.884, .345, .490, .7180, .7230, 6)):
        rows = []
        for i in range(2 * n + 1):
            t = i / (2 * n)
            y, x = y0 + (y1 - y0) * t, x0 + (x1 - x0) * t + (.004 if i % 2 else -.004)
            lean = (.012 if y > 0 else -.004)      # the folds lean a little
            rows.append([Vector((x - .050, y - lean, z1 + .002)), Vector((x - .012, y - lean, z1)), Vector((x, y - lean * .7, z1 - .014)), Vector((x + .001, y, (z0 + z1) / 2)), Vector((x, y + lean * .7, z0 + .014)), Vector((x - .012, y + lean, z0)),
                         Vector((x - .050, y + lean, z0 - .002))])
        rows = [[p - Vector((.045, 0, 0)) for p in rows[0]]] + rows + [[p - Vector((.045, 0, 0)) for p in rows[-1]]]
        o = sheet(rows, TIRE, (-1, 0, 0))
        finish(o, 12)
        out.append(o)
    return out


def solid_block(corners, material, bevel, seg=2):
    """A block between two four-sided faces, with rounded edges."""
    o = solid(make("block", corners, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], material))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, profile=.5, affect="EDGES")
    bm.to_mesh(o.data)
    bm.free()
    finish(o, 40)
    return o


def horns(parts):
    """Rubber horns beside the plate, with its lamps in their slanted inner sides."""
    face = [(.355, -2.200, .318), (.432, -2.200, .318), (.432, -2.200, .440), (.355, -2.200, .440)]
    root = [(.283, -2.085, .286), (.440, -2.085, .286), (.440, -2.085, .466), (.283, -2.085, .466)]
    right = [solid_block([Vector(p) for p in face + root], TRIM, .010)]
    look = Vector((-.84, -.54, 0)).normalized()
    right.append(turned([(-.008, .019), (.004, .018), (.012, .011), (.014, 0)], 14, REFLECTOR, (.3245, -2.150, .384), look))
    parts += both(right)
    # One tail pipe, on the left.
    parts += [tube([(-.50, -1.86, .290), (-.555, -1.97, .286), (-.560, -2.085, .284)], .031, RIM, 16), tube([(-.560, -2.088, .284), (-.559, -2.07, .284)], .026, TIRE, 12)]


# --- the rest ------------------------------------------------------------------------------------------------------------------------
def mirrors():
    out = []
    for s in SIDES:
        out += [box((s * .838, .262, .893), (.162, .085, .110), PAINT, .026, 4, rot=(0, 0, -.10 * s)), box((s * .833, .2165, .893), (.146, .006, .094), TIRE, .003, 1, rot=(0, 0, -.10 * s)),
                box((s * .833, .2125, .893), (.136, .004, .084), REFLECTOR, .002, 1, rot=(0, 0, -.10 * s)), box((s * .752, .300, .838), (.060, .080, .040), PAINT, .012, 2, rot=(0, -.35 * s, 0))]
    return out


# The script on the hoop, as pen lines: heights in small letters.
TARGA = [[(.20, 1.75), (.14, 1.0), (.10, .35), (.22, .03), (.42, .10), (.66, .45)], [(-.22, 1.12), (.12, 1.16), (.48, 1.24)],
         [(1.27, .88), (1.0, 1.0), (.72, .75), (.68, .3), (.85, .02), (1.10, .2), (1.25, .65), (1.32, .98), (1.28, .35), (1.40, .03), (1.58, .2), (1.78, .75), (1.86, 1.08), (1.98, .90), (2.20, .92), (2.30, .80), (2.24, .35), (2.36, .03), (2.58, .28)],
         [(3.17, .88), (2.92, 1.0), (2.64, .75), (2.60, .32), (2.78, .05), (3.0, .2), (3.16, .65), (3.22, .98), (3.18, .1), (3.06, -.65), (2.78, -.82), (2.66, -.60), (2.95, -.20), (3.42, .25)],
         [(4.05, .88), (3.8, 1.0), (3.52, .75), (3.48, .3), (3.65, .02), (3.9, .2), (4.06, .65), (4.12, .98), (4.08, .35), (4.2, .03), (4.45, .20), (4.75, .55)]]


@badges.marked(2)
def script(place):
    return [badges.stroke(place, badges.curve2([((x - 2.3) * .0285, (y - .3) * .022) for x, y in pen], 3), .0032, RIM, 0, .0018) for pen in TARGA]


# The badge on the engine lid, whose figures touch each other: outlines to the right and down from its upper left corner (.183 and .215 mm to a unit).
NUMBER = [(0, 9), (9, 0), (250, 0), (264, 12), (290, 21), (320, 6), (328, 0), (500, 0), (506, 12), (532, 21), (562, 6), (570, 0), (740, 0), (747, 8), (747, 49), (640, 49), (630, 56), (630, 82), (570, 82), (562, 74), (562, 45), (506, 45),
          (506, 88), (330, 88), (322, 80), (322, 45), (264, 45), (264, 76), (250, 88), (0, 88), (0, 72), (160, 67), (160, 51), (9, 49), (0, 42)]
LETTER_S = [(633, 62), (643, 54), (998, 54), (1000, 73), (765, 73), (765, 81), (1000, 83), (1000, 142), (992, 150), (640, 150), (633, 142), (633, 124), (870, 119), (870, 108), (642, 107), (633, 98)]
LETTER_C = [(1010, 62), (1018, 54), (1372, 54), (1379, 60), (1379, 84), (1142, 84), (1131, 92), (1131, 117), (1142, 125), (1382, 125), (1382, 143), (1376, 150), (1018, 150), (1010, 142)]


@badges.marked(2)
def number(place):
    return [badges.plate(place, [((x - 691) * .000183, (75 - y) * .000215) for x, y in line], TIRE, 0, .0035) for line in (NUMBER, LETTER_S, LETTER_C)]


def emblems(parts, skin):
    parts += badges.porsche_crest(badges.spot(skin, FROM_TOP, (0, 1.772), out=None), .078, .003)
    parts += number(badges.spot(skin, FROM_TOP, (-.006, -1.793)))
    for frame in (SIDE_R, SIDE_L):
        place = badges.spot(skin, frame, (-.706, .888), True)
        parts += script(place)


def interior(parts, lifted):
    if lifted:
        parts += open_cabin()
        return
    x, y, z = SEAT_AT
    cockpit(parts, x, y, z, False, .66)
    parts += [box((0, -.30, .222), (1.36, 1.55, .02), CABIN), box((0, .478, .842), (1.06, .16, .020), CABIN, .006, 1),
              # The small seats behind, and the shelf under the rear window.
              box((0, -.86, .560), (1.02, .30, .20), SEAT, .05, 3), box((0, -1.045, .740), (1.02, .09, .26), SEAT, .035, 3, rot=(.45, 0, 0)), box((0, .010, 1.165), (.19, .026, .054), TRIM, .012, 3),
              tube([(0, .02, 1.185), (0, .075, 1.225)], .007, TRIM, 6)]


SEAT_AT = (.345, -.235, .365)


# --- the cabin, for the car without its roof -----------------------------------------------------------------------------------------
def pad(x, rings, stripes=9):
    """A cushion or a back with raised bolsters and a grey cloth panel with pale pinstripes. rings: from one end to the other, (y, z, the way it faces (y, z),
    half width, how high the bolsters and the middle stand, how deep it is behind, whether the cloth runs on to the next ring)."""
    across = np.linspace(-.64, .64, 9)
    verts, faces, materials, cloth, n = [], [], [], [], len(across) + 13
    for j, (y, z, look, half, high, middle, deep, clothed) in enumerate(rings):
        out = Vector((0, *look)).normalized()
        edge_ = [(-.97, -.45 * deep), (-1, high * .35), (-.97, high * .78), (-.88, high), (-.76, high * .92)]
        row = edge_ + [(u, middle + (.003 if i % 2 else 0)) for i, u in enumerate(across)] + [(-u, d) for u, d in edge_[::-1]] + [(.82, -deep), (0, -deep * 1.1), (-.82, -deep)]
        at_ = [Vector((x + u * half, y, z)) + out * d for u, d in row]
        verts += at_
        if clothed or j and rings[j - 1][-1]:
            cloth.append((Vector((x, y, z)) + out * (middle + .0045), half, out))
        if j:
            for i in range(n):
                k = (i + 1) % n
                faces.append(((j - 1) * n + i, (j - 1) * n + k, j * n + k, j * n + i))
                materials.append(SLATE if rings[j - 1][-1] and 4 < i < 5 + len(across) - 1 else SEAT)
    faces += [tuple(range(n))[::-1], tuple(range((len(rings) - 1) * n, len(rings) * n))]
    o = solid(mesh(verts, faces, materials + [SEAT] * 2))
    finish(o, 50)
    return [o] + pinstripes(cloth, stripes)


@badges.marked(2)
def pinstripes(cloth, stripes):
    """cloth: for each ring its middle, just above the cloth, the half width and the way it faces."""
    look = -cloth[len(cloth) // 2][2]
    return [sheet([[mid + Vector((u * half + d, 0, 0)) for d in (-.0035, .0035)] for mid, half, _ in cloth], ENAMEL, look) for u in np.linspace(-.56, .56, stripes)]


def seat(x):
    """The seat of the SC: the head rest is one piece with the back."""
    _, y, z = SEAT_AT
    lean, face = Vector((-.27, 1)).normalized(), (1, .27)
    back = [(.00, .225, .050, .040, .045, False), (.05, .240, .095, .045, .055, True), (.18, .250, .120, .048, .060, True), (.33, .247, .115, .048, .060, True), (.42, .232, .085, .046, .055, True), (.475, .200, .058, .046, .050, False),
            (.53, .160, .050, .048, .046, False), (.60, .143, .046, .048, .042, False), (.67, .134, .040, .042, .036, False), (.695, .118, .026, .028, .026, False), (.703, .095, .010, .012, .012, False)]
    parts = pad(x, [(y - .150 + lean.x * h, z - .030 + lean.y * h, face, w, b, m, d, c) for h, w, b, m, d, c in back])
    # The cushion, from behind to the front, where it rolls down.
    base = [(-.150, -.055, (0, 1), .225, .040, .030, .080, False), (-.110, -.050, (-.05, 1), .240, .050, .030, .085, True), (.020, -.046, (-.10, 1), .250, .062, .030, .085, True), (.170, -.026, (-.12, 1), .250, .058, .030, .085, True),
            (.262, -.018, (.05, 1), .248, .046, .028, .080, True), (.300, -.030, (.55, 1), .244, .036, .026, .060, False), (.320, -.062, (1, .35), .236, .020, .016, .040, False)]
    return parts + pad(x, [(y + a, z + b, *rest) for a, b, *rest in base]) + [box((x, y + .06, z - .155), (.40, .40, .07), TRIM, .010, 1)]


def dash():
    """Five round gauges under one hood, which rises from a flat, padded top; a shelf of padding for the knees below."""
    xs = [-.622, -.600, *np.linspace(-.580, -.090, 11), -.060, -.030, .10, .35, .622]
    rows = []
    for x in xs:
        k = smooth(-.615, -.545, x) * smooth(-.035, -.135, x)
        rows.append([Vector((x, y, z)) for y, z in ((.425, .848), (.36, .860), (.27, .866 + .018 * k), (.222, .864 + .022 * k), (.203, .853 + .022 * k), (.206, .842 + .022 * k), (.226, .838 + .021 * k), (.216, .738), (.206, .734),
                                                    (.204, .712), (.180, .708), (.170, .694), (.176, .670), (.212, .640), (.29, .590), (.30, .40), (.425, .40))])
    m = len(rows[0])
    faces = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(len(rows) - 1) for k in range(m)]
    o = solid(mesh([p for r in rows for p in r], faces + [tuple(range(m)), tuple(range((len(rows) - 1) * m, len(rows) * m))], [TRIM if f % m in (7, 8) else CABIN for f in range(len(faces))] + [CABIN] * 2))
    finish(o, 40)
    parts, look = [o], Vector((0, -1, .11)).normalized()
    for u, r in ((-.198, .037), (-.108, .047), (0, .057), (.108, .047), (.198, .037)):
        at_ = Vector((-SEAT_AT[0] + u, .220, .796))
        parts += [turned([(-.012, r), (.004, r), (.006, r - .002), (.004, r - .005)], 20, SLATE, at_, look), turned([(.001, r - .004), (.002, 0)], 20, TIRE, at_, look), dial(at_, look, r, u)]
    # The lid of the glove box, the radio with its two knobs, and the levers of the heating.
    parts += [box((.335, .2075, .790), (.420, .010, .078), TRIM, .004, 1), box((.035, .2095, .790), (.150, .010, .048), TIRE, .003, 1), turned([(-.004, .006), (.003, .006), (.004, 0)], 10, CHROME, (.500, .202, .812), look)]
    parts += [turned([(-.004, .009), (.012, .008), (.013, 0)], 10, SLATE, (x, .204, .790), look) for x in (-.022, .092)]
    parts += [box((x, .1985, .723), (.040, .008, .012), SLATE, .002, 1) for x in (-.055, .035, .125)]
    return parts


@badges.marked(2)
def dial(at_, look, r, u):
    """The scale and the needle of a gauge."""
    up = Vector((0, look.z, -look.y))
    a = .9 + 3 * u
    way = Vector((math.cos(a), 0, 0)) + up * math.sin(a)
    side_ = way.cross(look)
    mid = at_ + look * .0035
    line = [mid + Vector((math.cos(b), 0, 0)) * (r - .009) + up * math.sin(b) * (r - .009) for b in np.linspace(math.radians(-50), math.radians(230), 15)]
    scale = [sheet([[p, p + (mid - p) * .05] for p in line], PLATE, -look), sheet([[mid + way * d + side_ * w, mid + way * d - side_ * w] for d, w in ((-.010, .0016), (r - .010, .0007))], ORANGE, -look)]
    return join("dial", scale)


def steering_wheel():
    """The leather wheel of the SC, with three spokes and a broad horn button."""
    x, y, z = SEAT_AT
    place = Matrix.Translation((-x, y + .303, z + .379)) @ Matrix.Rotation(1.121, 4, "X")
    parts = [tube([(.166 * math.cos(a), .166 * math.sin(a), 0) for a in np.linspace(0, math.tau, 36, False)], .0155, TRIM, 8, True),
             turned([(-.185, .040), (-.030, .040), (-.022, .058), (.004, .056), (.012, .046), (.014, 0)], 20, CABIN, (0, 0, 0), (0, 0, 1))]
    parts += [box((.100 * math.cos(a), .100 * math.sin(a), -.006), (.120, .042, .012), TRIM, .005, 2, rot=(0, 0, a)) for a in (.10, math.pi - .10, -math.pi / 2)]
    for o in parts:
        o.data.transform(place)
    face = badges.Place(place @ Vector((0, 0, .0145)), place.to_3x3() @ Vector((0, 0, 1)))
    return parts + badges.porsche_crest(face, .040, .001, False)


def door():
    """The inside of the right-hand door: a padded ledge along the window, a grey cloth panel, the arm rest with its handle."""
    line = [(.652, .30, 0), (.650, .47, 0), (.648, .49, 1), (.640, .700, 1), (.634, .755, 0), (.624, .800, 0), (.612, .836, 0), (.606, .853, 0), (.611, .867, 0), (.628, .874, 0), (.655, .8695, 0), (.660, .862, 0)]
    ys, m = [-.548, -.53, -.30, 0, .25, .40], len(line)
    faces = [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(len(ys) - 1) for k in range(m - 1)]
    o = mesh([(x, y, z) for y in ys for x, z, _ in line], faces, [SLATE if line[k][2] and line[k + 1][2] else CABIN for _ in range(len(ys) - 1) for k in range(m - 1)])
    if sum(p.normal.x * p.area for p in o.data.polygons) > 0:
        o.data.flip_normals()
    finish(o, 40)
    return [o, box((.618, -.180, .560), (.075, .480, .045), SEAT, .016, 3), box((.630, -.140, .440), (.050, .560, .110), CABIN, .016, 2), tube([(.625, .055, .560), (.590, .075, .600), (.592, .098, .680), (.632, .112, .735)], .013, SEAT, 8),
            box((.628, .165, .660), (.018, .075, .022), CHROME, .005, 1), turned([(-.004, .006), (.012, .005), (.022, .007), (.026, 0)], 8, TRIM, (.634, -.470, .872), (0, 0, 1)),
            # The small seat behind, and the sun visor folded up against the header.
            box((.285, -.870, .675), (.470, .290, .080), SEAT, .034, 3), box((.285, -1.045, .765), (.470, .075, .240), SEAT, .030, 3, rot=(.42, 0, 0)), box((.270, -.040, 1.196), (.400, .130, .016), TIRE, .006, 2, rot=(-.10, .10, 0))]


def parcel_shelf():
    """The carpet between the small seats and the foot of the rear window."""
    foot, rows = [p for p in WRAP if p[0] <= .60 and p[1] < -1.0][::-1], []
    for x in np.linspace(-.575, .575, 17):
        y, z = [float(np.interp(abs(x), [p[0] for p in foot], [p[k] for p in foot])) for k in (1, 2)]
        high = roof(abs(x), -1.20) - .098
        rows.append([Vector(p) for p in ((x, y - .012, z - .010), (x, (y - 1.15) / 2, (z + high) / 2 + .006), (x, -1.150, high), (x, -1.138, high - .008), (x, -1.130, .72))])
    return sheet(rows, CABIN, (0, -.5, -1))


def open_cabin():
    """What one looks into without the roof."""
    parts = seat(-SEAT_AT[0]) + seat(SEAT_AT[0]) + dash() + steering_wheel() + both(door())
    parts += [box((0, -.30, .222), (1.36, 1.55, .02), CABIN), box((0, .478, .842), (1.06, .16, .020), CABIN, .006, 1), box((0, -.215, .270), (.150, .980, .120), CABIN, .030, 2),
              box((0, .010, 1.165), (.19, .026, .054), TRIM, .012, 3), tube([(0, .02, 1.185), (0, .075, 1.225)], .007, TRIM, 6), parcel_shelf(),
              # Gear lever and hand brake.
              turned([(0, .048), (.012, .047), (.020, .038), (.034, .036), (.040, .029), (.052, .027), (.058, .020), (.072, .012), (.074, 0)], 14, TIRE, (0, .010, .328), (0, -.12, 1)), tube([(0, .002, .395), (0, -.040, .505)], .007, TRIM, 8),
              turned([(-.020, .010), (-.006, .021), (.012, .023), (.024, .016), (.028, 0)], 14, TRIM, (0, -.042, .512), (0, -.33, 1)), tube([(.020, -.330, .335), (.020, -.250, .350), (.020, -.120, .400)], .011, TRIM, 8),
              tube([(.020, -.120, .400), (.020, -.040, .430)], .014, SEAT, 8)]
    return parts


def underside():
    """What shows under the tail: the engine and the silencer."""
    return [box((0, -1.62, .300), (.62, .52, .15), CABIN, .03, 1), box((.02, -1.93, .285), (.86, .15, .13), TRIM, .05, 2)]


def fuchs():
    """The forged five-leaf wheel: black leaves in front of dark windows, a polished barrel and lip."""
    w = TIRE_W / 2
    tire = [(w * .77, LIP - .005), (w * .94, LIP + .008), (w * .987, LIP + .021), (w, RADIUS * .820), (w * .956, RADIUS * .905), (w * .819, RADIUS * .982), (w * .685, RADIUS), (.032, RADIUS), (.029, RADIUS - .006), (.025, RADIUS)]
    tire += [(-x, r) for x, r in reversed(tire)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire)], 24)]
    disc = .040
    parts.append(spin([(disc - .050, 0, None), (disc - .050, .150, CABIN), (disc - .006, .1545, TIRE), (disc - .002, .158, RIM), (w * .66, .176, RIM), (w * .76, .1865, RIM), (w * .775, .190, TRIM), (w * .80, .193, RIM), (w * .86, LIP - .004, RIM),
                       (w * .855, LIP + .001, RIM), (-w * .83, LIP + .001, TRIM), (-w * .83, 0, TRIM)], 24))
    # One fifth: angles from the middle of a leaf to the middle of a window, and radii from the cap to the rim.
    angles, radii = (0, 9, 14.0, 16.5, 23.5, 27.0, 36), (.030, .050, .066, .094, .103, .110, .143, .1505, .1550)
    turn = [a for k in range(5) for a in [72 * k + b for b in angles] + [72 * k + 72 - b for b in angles[-2:0:-1]]]
    verts, faces, materials = [], [], []

    def depth(r, a):
        b = min(a % 72, 72 - a % 72)
        leaf = 14.0 + 7.0 * max(0, (.110 - r) / .06) ** 1.2          # leaves widen towards the cap, seen as an angle
        face = disc + .004 * math.sin(min(max((r - .03) / .11, 0), 1) * math.pi) - .010 * smooth(.128, .155, r)
        k = smooth(leaf + 3.2, leaf - .4, b)
        arm = face - .011
        x = arm + (face + .001 - arm) * k
        if .100 < r < .147 and b > 26:
            x -= .038
        return x

    n = len(turn)
    for r in radii:
        verts += [(depth(r, a), r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in turn]
    for j in range(len(radii) - 1):
        for i in range(n):
            q = (j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n)
            faces.append(q)
            deep = sum(verts[k][0] < disc - .030 for k in q) >= 2
            side_ = max(verts[k][0] for k in q) - min(verts[k][0] for k in q) > .006
            materials.append(TIRE if deep else TRIM if side_ else PLASTIC)
    parts.append(mesh(verts, faces, materials))
    parts.append(spin([(disc + .0145, 0, None), (disc + .0130, .024, PLASTIC), (disc + .0150, .026, PLASTIC), (disc + .0140, .034, PLASTIC), (disc + .010, .0385, TRIM), (disc - .006, .040, TRIM)], 16))
    for k in range(5):
        a = math.radians(72 * k + 36)
        parts.append(spin([(disc + .012, 0, None), (disc + .010, .006, ENAMEL), (disc + .004, .0098, ENAMEL), (disc - .010, .0102, ENAMEL)], 8, (.0605 * math.cos(a), .0605 * math.sin(a))))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def traffic(level, lifted):
    """The car in the distance, from the same lines."""
    far = level == "far"
    COACH.few = {"far": [0, .10, .22, 1], "tiny": [0, .20, 1]}
    COACH.cols.update({"far": ([.62, .86, .95, 1], 2), "tiny": ([.80, 1], 1)})
    if far:
        stations = [REAR, -1.88, -1.70, -1.44, -1.28, -1.10, -.86, .80, 1.15, 1.50, 1.68, 1.76, FRONT]
    else:
        stations = [REAR, -1.80, -1.44, -1.20, -.86, .80, 1.35, 1.70, 1.77, FRONT]
    if lifted:      # the faces of the opening take the place of these
        stations = [y for y in stations if y not in ((-1.28, 1.15) if far else (-1.20, 1.35))]
    parts, hull = light(COACH, level, stations, (ARCH_F, ARCH_B), [], [], .50)
    if lifted:
        side_ = [(-.552, .8635), (-.688, 1.262), (-.688, 1.40), (-.030, 1.40), (-.030, 1.176), (.108, .8635)]
        cut(hull, [prism(side_, "x", -1.2, 1.2, CABIN)])
        if not far:     # open down to the floor: it casts the shadow of the near car too, and would keep the sun off its seats
            cut(hull, [prism(box_of(-.620, .620, .222, .870), "y", -.550, .260, CABIN)])
    blacken(hull, lambda c, n, z: c.z > BELT_Z(c.y) + .010 and -.87 < c.y < (-.40 if lifted else .05), SATIN)
    blacken(hull, lambda c, n, z: -1.44 < c.y < -.86 and c.z > .010 + deck(min(abs(c.x), edge(c.y)[0]), c.y), GLASS)
    if lifted:
        blacken(hull, lambda c, n, z: c.z > 1.20 and -.10 < c.y < .045, SATIN)
        blacken(hull, lambda c, n, z: n.y < -.7 and -.04 < c.y < .11 and .88 < c.z < 1.18, GLASS)       # one looks through the windscreen from behind
        panes = [[(.292, .866), (.034, 1.148), (-.018, 1.160), (.112, .866)]]
        # The seats stand a little behind the real ones, whose front they would shade.
        parts += both([box((SEAT_AT[0], -.500, .930), (.260, .060, .230), SEAT)] if far else [box((SEAT_AT[0], -.500, .620), (.360, .060, .800), SEAT)])
    else:
        panes = SIDE_GLASS if far else [[(.296, .864), (-.02, 1.166), (-.62, 1.150), (-.545, .864)]]
    right = [decal(hull, SIDE_R, [Vector(p[:2]) for p in pane], GLASS, .008) for pane in panes]
    parts.append(decal(hull, FROM_FRONT, rounded(SCREEN.outline(), .04, 1), GLASS, .008))
    n = 9 if far else 7
    turn = [math.tau * (i + .5) / n for i in range(n)]
    for grow, d, material in ((.016, .001, PAINT), (0, .006, LAMP)):
        right.append(make("lamp", [lamp_place(a, grow, d) for a in turn], [list(range(n))[::-1]], material))
    if far:
        right.append(sheet([[lamp_place(a, .016, d) for d in (.001, -.07)] for a in np.linspace(0, math.tau, n + 1)], PAINT, -LEAN))
    lo, hi = .474, .563
    k = 3 if far else 1
    right += [area(tail_place, [(arc(.424), lo), (arc(.515), lo), (arc(.515), hi), (arc(.424), hi)], TAIL, .010, 1 + far, 1), area(tail_place, [(arc(.515), lo), (arc(.6925), lo), (arc(.679), hi), (arc(.515), hi)], AMBER, .010, 2 * k, 1)]
    parts.append(area(tail_place, [(-arc(.420), lo), (arc(.420), lo), (arc(.420), hi), (-arc(.420), hi)], RED, .010, 2 * k, 1))
    parts.append(decal(hull, FROM_TOP, [Vector(p[:2]) for p in GRILLE], TIRE, .005))
    right.append(decal(hull, SIDE_R, [(-.775, .245), (.748, .245), (.748, .302), (-.775, .302)], TRIM, .005))
    nose = plan([NOSE_PLAN[i] for i in ((0, 2, 4, 7) if far else (0, 3, 7))], 0)
    tail = plan([TAIL_PLAN[i] for i in ((0, 2, 4, 8) if far else (0, 4, 8))], 0)
    parts += [wrap(nose, [(.480, .07), (.468, .02), (.440, 0), (.362, .002), (.354, .04)], PAINT), wrap(tail, [(.474, .06), (.450, 0), (.350, .002), (.262, .06)], PAINT),
              wrap(nose, [(.4425, .004), (.4425, -.012), (.3925, -.012), (.3925, .004)], TRIM), wrap(tail, [(.428, .004), (.428, -.012), (.373, -.012), (.373, .004)], TRIM),
              wrap(plan([(.738, 1.55), (.60, 1.83), (.36, 1.92), (0, 1.99)] if far else [(.738, 1.55), (.50, 1.86), (0, 1.99)], 0), [(.365, 0), (.210, .070)], PAINT)]
    right += [box((.755, 1.612, .433), (.050, .150, .140), TIRE), box((.704, -1.825, .418), (.040, .120, .142), TIRE), box((.385, -2.140, .378), (.085, .120, .130), TRIM),
              quad([(.522, 1.955, .394), (.672, 1.867, .394), (.672, 1.867, .441), (.522, 1.955, .441)], AMBER)]
    if far:
        right.append(box((.838, .262, .893), (.162, .085, .110), PAINT))
    # The black centres of the wheels.
    for x, y in ((TRACK[0], AXLE), (TRACK[1], -AXLE)):
        k = 8 if far else 6
        right.append(make("hub", [(x + TIRE_W / 2 - .014, y + .152 * math.cos(math.tau * i / k), RADIUS + .152 * math.sin(math.tau * i / k)) for i in range(k)], [list(range(k))], TIRE))
    parts += both(right)
    parts += [box((0, 2.018, .300), (.50, .012, .106), TRIM), box((0, -2.142, .351), (.50, .012, .106), TRIM)]
    return parts


def quad(corners, material):
    return make("quad", [Vector(c) for c in corners], [[3, 2, 1, 0]], material)


def build(lifted):
    parts, panes = [], []
    skin = shell(parts, panes, lifted)
    parts += both(head_lamp())
    tail_lamps(parts, skin)
    bumpers(parts, skin)
    emblems(parts, skin)
    interior(parts, lifted)
    beside_wheels(parts, ARCH_B, .50)
    parts += mirrors() + underside()
    return done(parts, panes, fuchs())


def export(name, lifted=False):
    global PLATE_TEXT
    PLATE_TEXT = "912 ESD 75" if lifted else "911 ESC 75"
    def bright(p):
        # Without the roof the sky lights the seats. Their corners lie inside each other and know nothing of it.
        return .60 + .25 * smooth(.20, .80, p.z) if lifted and abs(p.x) < .655 and -.62 < p.y < .30 and p.z < .90 else 0

    run(Spec(name, AXLE, RADIUS, TIRE_W, TRACK, LIP, lambda p: True, lift=.016, bright=bright if lifted else None, far_only=lambda level: traffic(level, lifted), far_glass=False), lambda: build(lifted))


if __name__ == "__main__":
    export("porsche911")
