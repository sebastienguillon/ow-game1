"""Renault 12 TL, the saloon of 1978, and the body of the estate (`renault12_police.py`). Run as in carkit.py.

Measured in twelve photos of eight cars at once. What makes the shape: a nose that leans over a face drawn in one piece, with the lamps deep in
silver bowls on either side of the grille; one crisp line along a flank that bulges above and below it; a bonnet and a boot that slope away from
the cabin; and behind it a rear window that curves inwards, down to a tail with a black band between bright edges.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, TRACK, RADIUS = 1.2205, .656, .284
SEAT_AT = (.335, -.150, .455)
FRONT = 2.022
PLATE_TEXT = "612 CQX 75"
BOW_F = .26   # how far the nose bends back, times the square of the distance from the middle

WIDTH = Curve((-2.20, .724), (-2.09, .737), (-1.90, .749), (-1.73, .759), (-1.55, .768), (-1.31, .776), (-1.06, .784), (-.60, .795), (-.20, .800), (.30, .800), (.74, .796), (1.0, .793), (1.30, .787), (1.55, .776), (1.78, .764), (1.88, .757))
STEP = Curve((-2.12, .649), (-1.82, .658), (-1.57, .668), (-1.32, .681), (-1.09, .693), (-.21, .711), (.77, .720), (1.25, .726), (1.86, .732))
BOTTOM = Curve((-2.15, .425), (-2.054, .391), (-1.939, .337), (-1.81, .303), (-1.66, .289), (-1.50, .262), (-.90, .250), (.90, .250), (1.50, .330), (1.617, .361), (1.711, .380), (1.859, .447), (1.885, .478))
LEAN_F = Curve((.46, .040), (.50, .024), (.56, .016), (.792, .013), (.801, 0), (.830, 0))   # the lip of the bonnet stands ahead of the face
VENTS = (-.365, .365)


class Body:
    """The numbers in which saloon and estate differ, and what follows from them."""

    def __init__(self, estate, black=None):
        self.estate, self.black = estate, black   # black: the material of the bonnet, the doors and the tailgate if they have a colour of their own
        nose = [(-.648, 1.441), (-.392, 1.441), (-.132, 1.436), (-.005, 1.431), (.126, 1.422), (.243, 1.407), (.316, 1.388), (.60, 1.12), (.7635, 1.000), (.868, .985), (1.007, .966), (1.061, .954), (1.167, .945), (1.296, .936), (1.425, .927), (1.554, .912),
                (1.683, .894), (1.809, .869), (1.939, .848), (1.980, .833), (2.012, .822), (FRONT, .816)]
        if estate:
            self.rear, self.bow = -2.245, .09
            tail = [(self.rear, .742), (-2.236, .757), (-2.165, .864), (-2.138, .904), (-2.120, .925), (-1.95, 1.129), (-1.785, 1.327), (-1.765, 1.354), (-1.752, 1.374), (-1.738, 1.386), (-1.68, 1.402), (-1.50, 1.419), (-1.20, 1.433), (-.90, 1.439)]
            self.lean = Curve((.40, .120), (.47, .092), (.60, .046), (.719, .006), (.745, 0))
            belt = [(-2.30, .910), (.70, .910)]
            sill = [(-2.30, .930), (.70, .930)]
            wide = [(-2.15, .678), (-1.866, .682), (-1.15, .690), (-.50, .700), (.70, .698)]
        else:
            self.rear, self.bow = -2.240, .177
            tail = [(self.rear, .776), (-2.228, .790), (-2.20, .808), (-2.127, .833), (-1.997, .869), (-1.867, .906), (-1.768, .934), (-1.678, .963), (-1.591, .990), (-1.545, 1.014), (-1.489, 1.050), (-1.42, 1.106), (-1.364, 1.161),
                    (-1.294, 1.234), (-1.238, 1.292), (-1.17, 1.363), (-1.150, 1.384), (-1.124, 1.399), (-1.005, 1.417), (-.938, 1.426), (-.912, 1.434), (-.78, 1.438)]
            self.lean = Curve((.40, .072), (.52, .038), (.60, .018), (.673, .004), (.690, 0), (.760, .008), (.790, .012))
            belt = [(-2.16, .752), (-2.10, .786), (-2.00, .822), (-1.87, .858), (-1.77, .882), (-1.50, .904), (-1.25, .908), (.70, .910)]
            sill = [(-2.16, .772), (-2.10, .806), (-2.00, .842), (-1.87, .878), (-1.77, .902), (-1.50, .925), (-1.25, .930), (.70, .930)]
            wide = [(-2.16, .674), (-1.80, .679), (-1.50, .689), (-1.15, .692), (-.50, .700), (.70, .698)]
        self.centre = Curve(*tail, *nose)
        front = [(.780, .915), (.90, .912), (1.04, .904), (1.132, .893), (1.256, .879), (1.379, .863), (1.503, .846), (1.627, .829), (1.748, .809), (1.874, .782)]
        self.belt = Curve(*belt, *front)
        self.sill = Curve(*sill, *[(y, z + .020) for y, z in front])   # it goes on as the edge of the wings
        self.wide = Curve(*wide, (.80, .674), (.90, .667), (1.10, .666), (1.66, .669), (1.79, .659), (1.874, .650))
        for name, curve in (("belt", self.belt), ("sill", self.sill)):
            setattr(self, name, curve)

        def w(inward):
            return lambda s: self.wall(s) - inward

        def share(t, d):
            """A point of the bulge above the crisp line: at the share t of the way up to the belt, and of the way in from the crisp line to it."""
            return Line(lambda s: STEP(self.true(s)) * (1 - t) + self.belt(self.true(s)) * t, lambda s: self.wall(s) * (1 - d) + self.shoulder(s) * d, 2)

        def up(z, inward):
            """The sides of the cabin lean in from the edge below the windows."""
            return Line(lambda s: z, lambda s: self.wide(self.true(s)) - self.turn(s) - inward, 2)
        low = lambda s: BOTTOM(self.true(s))
        step = lambda d: lambda s: STEP(self.true(s)) + d
        self.lines = [Line(low, w(.066), 1), Line(lambda s: low(s) + .012, w(.055), 1, fine=True), Line(lambda s: max(low(s) + .045, .300), w(.047), 1), Line(lambda s: max(low(s) + .070, .370), w(.033), 2), Line(lambda s: max(low(s) + .11, .50), w(.014), 2),
                      Line(lambda s: max(low(s) + .17, .61), w(.0045), 2), Line(step(-.006), w(.0016), 1, True, fine=True), Line(step(0), w(0), 1, True), Line(step(.010), w(.0030), 1, fine=True), share(.40, .22), share(.72, .58),
                      Line(lambda s: self.belt(self.true(s)), self.shoulder, 1, True), Line(lambda s: self.sill(self.true(s)), lambda s: self.wide(self.true(s)) - self.turn(s), 1, True), up(1.05, .020), up(1.18, .048), up(1.30, .076), up(1.46, .115)]
        self.lines[-1].n = 1
        # The screen: two slightly bowed edges, a scuttle, and the straight rear edge of the bonnet.
        self.glass_at = Windscreen((.597, .245, 1.341, .069, .047), (.655, .693, .980, .0685, .0205), (.626, 1.039, .003), ((.688, .975), (.622, 1.335)), .030, (.060, .075), reach=1.06)
        if estate:
            stations = [*np.linspace(self.rear, -2.10, 13), *np.linspace(-2.05, -1.80, 6), *np.linspace(-1.78, -1.71, 8), *np.linspace(-1.64, .08, 21)]
        else:
            stations = [*np.linspace(self.rear, -2.12, 11), *np.linspace(-2.07, -1.66, 8), *np.linspace(-1.62, -1.08, 28), *np.linspace(-1.04, -.86, 7), *np.linspace(-.78, .08, 11)]
        stations += [*np.linspace(.13, .92, 34), *np.linspace(.98, 1.50, 11), *np.linspace(1.55, FRONT - .045, 15), *np.linspace(FRONT - .036, FRONT, 6)]
        self.coach = Coach(stations, self.lines, self.top, self.corner, [0, .04, .08, .13, .19, .27, .36, .48, .62, .80, 1], self.warp, .016, .012, screen=self.glass_at)
        self.coach.valley = "flat"
        glass = [FRONT_GLASS, REAR_GLASS] + ([SIDE_GLASS] if estate else [])
        if estate:
            light = mirror_x([(0, 1.309, .5), (.25, 1.308, .3), (.494, 1.304, .030), (.534, .930, .030), (.26, .927, .3), (0, .926, .5)])
            room = (-2.02, .60, .235, (-.80, .565))
        else:
            light = mirror_x([(0, 1.350, .5), (.26, 1.342, .3), (.544, 1.313, .060), (.627, .969, .014), (.33, .996, .3), (0, 1.003, .5)])
            room = (-1.40, .60, .235, (-.80, .565))
        self.backlight = light
        self.car = Family(self.coach, (ARCH_F, ARCH_B), glass, self.glass_at.outline(), light, room, .45, .262, (.014, .030, .036 if estate else .032), (None, None), .014, .030, (.012, .042),
                          rubber=(TIRE, TIRE))

    def true(self, s):
        """Where the flank of a station lies along the car: both ends bend towards the middle."""
        return s - .146 * smooth(1.30, FRONT, s) + self.bow * .53 * self.behind(s)

    def turn(self, s):
        """The flank turns softly around the corner of the nose: how much narrower the last stations are."""
        t = min(max((s - FRONT + .040) / .040, 0), 1)
        return .022 * (1 - math.sqrt(1 - t * t))

    def wall(self, s):
        return WIDTH(self.true(s)) - self.turn(s)

    def behind(self, s):
        return smooth(-1.45, -1.75, s) if self.estate else smooth(-1.60, self.rear, s)

    def shoulder(self, s):
        """Half width at the edge below the windows, and just below the edge of wings and boot."""
        y = self.true(s)
        out = .014 + .020 * smooth(.72, .92, y)
        return self.wide(y) - self.turn(s) + (out if self.estate else out + .012 * smooth(-1.15, -1.50, y))

    def top(self, x, s):
        a = min(abs(x), .80)
        if s > .9:   # the bonnet falls away towards the edges of the wings
            c = self.centre(s)
            return c - (c - self.sill(self.true(s))) * (a / .664) ** 2.2
        if self.estate:
            crown = float(np.interp(s, [-2.24, -2.13, -1.80, -1.74, -1.60, .20, .36, .85], [.03, .03, .04, .12, .13, .13, .06, .05]))
            return self.centre(s) - crown * a * a
        # Behind the roof the lines across the car bend forward at the sides, less and less down to the boot.
        bend = float(np.interp(s, [-1.75, -1.58, -1.17, -1.00, -.80], [0, -.17, -.235, -.12, 0]))
        roof = float(np.interp(s, [-1.62, -1.50, -1.17, -.95, .20, .36, .85], [0, .085, .120, .130, .130, .06, .05]))
        c = self.centre(s + bend * a * a) - roof * a * a
        boot = smooth(-1.50, -1.62, s)
        return c - boot * (c - max(self.sill(self.true(s)), 0)) * (a / .680) ** 2.4 * smooth(-1.45, -1.64, s)

    def corner(self, s):
        roof = smooth(.45, .10, s) * (smooth(-1.76, -1.66, s) if self.estate else smooth(-1.18, -.98, s))
        edge = .022 - .008 * smooth(1.60, 1.95, s)
        return edge + (.075 - edge) * roof, edge + (.055 - edge) * roof

    def warp(self, x, y, z):
        f, b = smooth(1.30, FRONT, y), self.behind(y)
        return x, y - f * BOW_F * x * x - smooth(1.90, FRONT, y) * LEAN_F(z) + b * self.bow * x * x + smooth(self.rear + .12, self.rear, y) * self.lean(z), z

    def tail(self, u, v, d):
        """A point on the rear panel, d behind it."""
        return Vector((u, self.rear + self.bow * u * u + self.lean(v) - d, v))


def nose(u, v, d):
    """A point on the face, d ahead of it."""
    return Vector((u, FRONT - .013 - BOW_F * u * u + d, v))


ARCH_F = smooth_line([(1.545, .235), (1.538, .379), (1.525, .443), (1.494, .504), (1.445, .565), (1.383, .612), (1.313, .638), (1.231, .647), (1.149, .640), (1.066, .615), (.999, .576), (.937, .527), (.898, .471), (.881, .402), (.880, .313), (.880, .235)], 2)
ARCH_B = smooth_line([(-.883, .235), (-.885, .335), (-.894, .374), (-.923, .430), (-.973, .485), (-1.046, .524), (-1.127, .541), (-1.231, .547), (-1.327, .539), (-1.408, .513), (-1.487, .470), (-1.533, .417), (-1.553, .361), (-1.555, .296), (-1.555, .235)], 2)
FRONT_GLASS = [(.599, .971, .012), (.481, .934, .05), (-.166, .931, .012), (-.197, 1.307, .012), (-.007, 1.307, .15), (.183, 1.282, .12), (.259, 1.247, .04)]
REAR_GLASS = [(-.290, .931, .012), (-.310, 1.311, .012), (-.822, 1.307, .035), (-1.058, .947, .012), (-.972, .928, .03)]
SIDE_GLASS = [(-1.151, .944, .035), (-.990, 1.316, .035), (-1.590, 1.300, .045), (-1.850, .948, .030)]

LAMP_RIM = [(.391, .600, .004), (.722, .601, .088), (.722, .797, .092), (.391, .801, .004)]
BOWL = [(.408, .621, .012), (.701, .621, .074), (.701, .773, .074), (.408, .775, .014)]
LENS = [(.449, .642, .028), (.664, .640, .018), (.662, .759, .052), (.445, .751, .030)]
GRILLE = [(-.384, .620, .012), (.384, .620, .012), (.384, .786, .012), (-.384, .786, .012)]


def rim_of(outline, n=6):
    """An outline with rounded corners as points of even number: loops of the same corners can be joined to a surface."""
    line, out = rounded(outline, .01, n), []
    for i, p in enumerate(line):
        a = line[i - 1]
        k = 6 if i % (n + 1) == 0 else 1
        out += [a.lerp(p, j / k) for j in range(1, k + 1)]
    return out


def loft(loops, material, look):
    """A surface through closed loops with equally many points, facing against `look`."""
    return sheet([line + line[:1] for line in loops], material, look)


def shell(body, parts, panes):
    def cuts(skin):
        # One dark hollow behind lamps and grille together.
        ends = rounded([(.391, .604), (.716, .604, .084), (.716, .794, .088), (.391, .797)], .004, 6)[7:21]
        out = [pocket(skin, FROM_FRONT, mirror_x([(0, .604), (.30, .604), *[tuple(p) for p in ends], (.30, .798), (0, .800)]), .11, TRIM, .06, lift=.03)]
        if body.estate:
            out.append(pocket(skin, FROM_BACK, rounded(box_of(-.606, .606, .492, .738), .012), .020, body.black or PAINT, .08, lift=.03))
        return out
    return body.car.shell(parts, panes, cuts, paint=(lambda hull: livery(body, hull)) if body.black else None)


FRONT_DOOR = [(.706, .905), (.711, .892), (.739, .868), (.756, .827), (.768, .765), (.772, .714), (.764, .544), (.758, .362)]
MIDDLE = [(-.238, .926), (-.225, .786), (-.214, .712), (-.210, .538), (-.209, .362)]
REAR_DOOR = [(-1.092, .908), (-1.116, .868), (-1.112, .795), (-1.092, .694), (-1.081, .635), (-1.054, .569), (-.974, .549), (-.909, .507), (-.867, .456), (-.841, .400), (-.835, .362)]
GUTTER = [(.728, .910), (.274, 1.275), (.233, 1.300), (.169, 1.324), (.054, 1.338), (-.111, 1.349), (-.365, 1.351), (-.649, 1.344), (-.903, 1.333), (-1.107, 1.314)]
GUTTER_E = GUTTER[:7] + [(-.649, 1.350), (-.903, 1.349), (-1.30, 1.346), (-1.713, 1.337)]


def livery(body, hull, light=0):
    """The black half of a police car: scuttle and bonnet, doors with their frames, the sides around the third window, and the tailgate.
    light: with fewer corners, for the versions for afar, whose faces are joined again where they bend by less than this (in degrees)."""
    g, k = body.glass_at, body.black
    head = [(x, g.y(0, x) + .006) for x in np.linspace(-.64, .64, 4 if light else 21)]
    bonnet = [(.735, .60), (.711, .706), (.664, .780), (.615, .804), (.627, 1.040), (.606, 1.10), (.606, 1.40), (.605, 1.70), (.607, 1.85), (.618, 1.915), (.618, 2.10)]
    front, back, roof = smooth_line(FRONT_DOOR, 4), smooth_line(REAR_DOOR[::-1], 4), [(y, z + .004) for y, z in GUTTER_E[:0:-1]]
    if light:
        bonnet = [(.735, .60), (.711, .706), (.615, .804), (.615, 2.10)]
        front, back, roof = [FRONT_DOOR[i] for i in (0, 5, 7)], [REAR_DOOR[i] for i in (10, 5, 1)], [(-1.713, 1.341), (.05, 1.342)]
    painted(hull, FROM_TOP, head + [(.735, .26)] + bonnet + [(-x, y) for x, y in bonnet[::-1]] + [(-.735, .26)], k)
    side = front + back + [(-1.098, .927), (-2.060, .922), (-2.095, .912), (-2.40, .60), (-2.40, 1.341)] + roof + [(.262, 1.300), (.262, 1.36), (.90, 1.36), (.90, .935), (.804, .940), (.780, .936)]
    for f in (SIDE_R, SIDE_L):
        painted(hull, f, side, k)
    gate = [(.600, .40), (.612, .500), (.623, .749), (.622, .908), (.568, 1.337), (.30, 1.363), (0, 1.374)]
    if light:
        gate = [(.606, .46), (.623, .749), (.622, .908), (.568, 1.340), (0, 1.370)]
    painted(hull, FROM_BACK, gate + [(-x, z) for x, z in gate[-2::-1]], k)
    names = [m.name for m in hull.data.materials]
    white, black = names.index("m0"), names.index(f"m{k}")
    for p in hull.data.polygons:   # the panel under the lamps leans back a little, so it was seen from above
        if p.material_index == black and p.center.y > 1.80 and p.center.z < .78:
            p.material_index = white
    if light:   # the splitting left many more faces than the shape needs. Joined panes would mirror the sky askew.
        bm = bmesh.new()
        bm.from_mesh(hull.data)
        metal = [e for e in bm.edges if all(f.material_index in (white, black) for f in e.link_faces)]
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(light), verts=list({v for e in metal for v in e.verts if all(f.material_index in (white, black) for f in v.link_faces)}), edges=metal, delimit={"MATERIAL"})
        bm.to_mesh(hull.data)
        bm.free()


def lamps(parts, body):
    """A silver frame in one piece around lamps and grille. Each lamp stands upright in a satin bowl, deep on its inner side and almost flush on its outer one, with a dark gap around the glass."""
    outer, bowl, lens = (rim_of(o) for o in (LAMP_RIM, BOWL, LENS))
    upright = 1.884
    mid = Vector(((LENS[0][0] + LENS[1][0]) / 2, .700))
    back = [Vector((p.x + (.003 if p.x > mid.x else -.007), upright - .014, p.y + (.003 if p.y > mid.y else -.006))) for p in lens]
    rows = [[nose(p.x, p.y, -.030) for p in outer], [nose(p.x, p.y, .003) for p in outer], [nose(*p.lerp(q, .12), .007) for p, q in zip(outer, bowl)], [nose(*p.lerp(q, .72), .007) for p, q in zip(outer, bowl)],
            [nose(*p.lerp(q, .80), .0105) for p, q in zip(outer, bowl)], [nose(*p.lerp(q, .97), .0105) for p, q in zip(outer, bowl)], [nose(p.x, p.y, .003) for p in bowl]]   # a lip runs around the opening
    frame = loft(rows, RIM, (0, -1, 0))
    cup = loft([[nose(p.x, p.y, .003) for p in bowl], [nose(p.x, p.y, -.004).lerp(q, .12) for p, q in zip(bowl, back)], back, [q - Vector((0, .03, 0)) for q in back]], RIM, (0, -1, 0))
    finish(frame, 40)
    finish(cup, 50)

    def reach(x, high):
        """Height of the glass's lower or upper edge at x."""
        zs = [a.y + (b.y - a.y) * (x - a.x) / (b.x - a.x) for a, b in zip(pane, pane[1:] + pane[:1]) if abs(b.x - a.x) > 1e-6 and min(a.x, b.x) - 1e-6 <= x <= max(a.x, b.x) + 1e-6]
        return max(zs) if high else min(zs)
    pane, inner = (rim_of([(x + (d if x < mid.x else -d), z + (d if z < mid.y else -d), r - d) for x, z, r in LENS]) for d in (.0015, .0045))
    x0, x1, cols, high = min(p.x for p in pane), max(p.x for p in pane), 48, 8
    grid = []   # its edge lies under the ring
    for i in range(cols + 1):
        x = x0 + (x1 - x0) * i / cols
        lo, hi = reach(x, False), reach(x, True)
        grid.append([Vector((x, upright + .002 + .011 * (1 - abs(2 * i / cols - 1) ** 4) * (1 - abs(2 * k / high - 1) ** 4) + (.0011 * (i % 2) if 0 < k < high else 0), lo + (hi - lo) * k / high)) for k in range(high + 1)])
    glass = sheet(grid, LAMP, (0, -1, 0))
    finish(glass, 6)
    frost(glass, high, 1)
    ring = loft([[Vector((p.x, upright + d, p.y)) for p in line] for line, d in ((lens, -.020), (lens, .004), (inner, .0055))], RIM, (0, -1, 0))
    # The slot of the adjuster in the narrow strip beside the glass.
    slot = tube([(.6795, 1.8815, .655), (.6795, 1.8815, .690)], .0022, TRIM, 6)
    right = [frame, cup, glass, ring, slot, turned([(-.002, .0055), (.002, .0055), (.003, 0)], 8, CHROME, nose(.7115, .708, .007), (.35, 1, 0))]
    parts += both(right)


def grille(parts):
    # The frame between the lamps, with a bright edge around the bars.
    line = rim_of(GRILLE, 5)
    wide = rim_of([(-.389, .600, .002), (.389, .600, .002), (.389, .801, .002), (-.389, .801, .002)], 5)

    def fine(loop):
        """More points along the bowed top and bottom."""
        out = []
        for a, b in zip(loop, loop[1:] + loop[:1]):
            out += [a.lerp(b, j / 3) for j in range(3)] if abs(a.x - b.x) > .05 else [a]
        return out
    line, wide = fine(line), fine(wide)
    inner = [p + Vector((-.008 if p.x > 0 else .008, -.008 if p.y > .70 else .008)) for p in line]
    frame = loft([[nose(p.x, p.y, d) for p in loop] for loop, d in ((wide, -.02), (wide, .003), ([a.lerp(b, .1) for a, b in zip(wide, line)], .007), ([a.lerp(b, .9) for a, b in zip(wide, line)], .007), (line, .004))], RIM, (0, -1, 0))
    edge = loft([[nose(p.x, p.y, d) for p in loop] for loop, d in ((line, .004), (line, .010), ([a.lerp(b, .7) for a, b in zip(line, inner)], .010), (inner, .002), (inner, -.03))], RIM, (0, -1, 0))
    for o in (frame, edge):
        finish(o, 40)
    parts += [frame, edge]
    parts.append(area(nose, box_of(-.378, .378, .626, .780), TRIM, -.028, 16, 2))
    for z in np.linspace(.638, .768, 11):
        parts.append(sheet([[nose(u, z - .0040, -.016), nose(u, z - .0036, -.004), nose(u, z + .0030, -.006), nose(u, z + .0040, -.018)] for u in np.linspace(-.378, .378, 13)], PLASTIC, (0, -1, 0)))
    for u in np.linspace(-.315, .315, 8):
        parts.append(box(nose(u, .703, -.014), (.004, .012, .146), PLASTIC))
    parts += badges.lozenge(badges.Place(nose(0, .700, .002), (0, 1, 0)), .060, TRIM, RIM, .008)


def front_beam(p, i, n):
    """An upright face with a little crown and a wide sloping shelf above it."""
    return [(.474, .040), (.476, .010), (.486, .002), (.518, 0), (.549, .002), (.556, .006), (.572, .046), (.572, .070)]


def rear_beam(p, i, n):
    return [(.398, .040), (.400, .010), (.410, .002), (.440, 0), (.469, .002), (.476, .006), (.496, .046), (.496, .075)]


BEAM_F = [(.778, 1.690), (.785, 1.800), (.777, 1.870), (.745, 1.925), (.690, 1.965), (.545, 2.025), (.300, 2.070), (0, 2.0905)]
BEAM_B = [(.764, -1.855), (.771, -1.980), (.761, -2.070), (.725, -2.130), (.650, -2.170), (.400, -2.225), (0, -2.2575)]


def bumper(front, level=None):
    half, prof = (BEAM_F, front_beam) if front else (BEAM_B, rear_beam)
    if level:
        half = [half[i] for i in ((0, 2, 4, 5, -1) if level == "far" else (0, 3, -1))]
        full = prof
        prof = lambda p, i, n: [full(p, i, n)[j] for j in (0, 2, 4, 6, 7)]
    line = plan(half, 0 if level else 4)
    # Its inside runs on to the ends without crowding together in the corners.
    end, turn = (1.74, 1.965) if front else (1.91, 2.130)
    inner = [Vector((p.x - math.copysign(INNER * min(1, abs(p.x) / .70), p.x), p.y - math.copysign(INNER * smooth(end, turn, abs(p.y)), p.y))) for p in line]
    return wrap(line, prof, RIM if level else CHROME, inner=inner)


def on_beam(half, u, z, d):
    """A point on the upright face of a bumper, d ahead of it."""
    line = plan(half, 6)
    for a, b in zip(line, line[1:]):
        if min(a.x, b.x) <= u <= max(a.x, b.x) and abs(a.x - b.x) > 1e-6:
            p, t = a.lerp(b, (u - a.x) / (b.x - a.x)), (b - a).normalized()
            q = Vector((-t.y, t.x))
            q = q if q.dot(p) > 0 else -q
            return Vector((p.x + q.x * d, p.y + q.y * d, z)), Vector((q.x, q.y, 0))


def milky(lens, rows=6):
    """Clear ribbed glass, which would only mirror the dark road."""
    frost(lens, rows, 0)
    for i, p in enumerate(lens.data.polygons):
        if i % rows == 0:
            p.material_index = 1
    return lens


def bumpers(parts, body):
    parts += [bumper(True), bumper(False)]
    parts += [box((0, 1.76, .45), (1.20, .30, .06), TRIM, .012, 1), box((0, body.rear + .20, .415), (1.20, .30, .05), TRIM, .012, 1)]
    beam = lambda u, v, d: on_beam(BEAM_F, u, v, d)[0]
    right = [area(beam, box_of(.523, .672, .496, .550), TRIM, .0015, 8, 1)]
    for a, b, m in ((.589, .668, AMBER), (.528, .586, REFLECTOR)):
        o = quad_lens(lambda u, v, d: beam(u, v, d + .003), box_of(a, b, .500, .546), m, .006, 8, 6)
        right.append(milky(o) if m == REFLECTOR else o)
    # The black blocks between the lamps and the number plate.
    at, out = on_beam(BEAM_F, .415, .514, .012)
    right.append(box(at, (.155, .032, .056), PLASTIC, .008, 1, rot=(0, 0, math.atan2(-out.x, out.y))))
    for u in (.300, .640):
        at, out = on_beam(BEAM_B, u, .440, 0)
        right.append(turned([(-.002, .008), (.002, .008), (.004, 0)], 10, CHROME, at, out))
    parts += both(right)
    parts += number_plate(Vector((0, 2.1035, .452)), False, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)


def sides(body, skin):
    """Joints, window frames, gutter, handles and the trim of the sills, for the right side."""
    door = body.black or PAINT
    out = lines(skin, SIDE_R, FRONT_DOOR, MIDDLE, REAR_DOOR, [(.757, .362), (0, .362), (-.834, .362)])
    # The doors end above in frames of bare metal, with a rubber in the gap around them.
    front = [(.690, .913), (.246, 1.270), (.200, 1.297), (.120, 1.319), (.020, 1.330), (-.150, 1.334), (-.199, 1.330), (-.222, 1.310), (-.220, 1.275), (-.207, 1.10), (-.191, .941)]
    back = [(-.265, .942), (-.274, 1.12), (-.280, 1.300), (-.292, 1.326), (-.330, 1.332), (-.70, 1.328), (-.820, 1.318), (-.872, 1.290), (-.947, 1.146), (-1.030, 1.015), (-1.075, .954), (-1.092, .915)]
    out += [seam(skin, SIDE_R, path, .0075, TIRE, n=3) for path in (front, back)]
    out.append(seam(skin, SIDE_R, [(-.232, .926), (-.246, 1.322)], .0045, n=4))
    if body.estate:
        out.append(ribbon(skin, SIDE_R, rounded(SIDE_GLASS, .035), .036, TIRE, .0045, True, .035, .004))
    rail = eaves(body.coach, smooth_line(GUTTER_E if body.estate else GUTTER, 6), .012)
    k = next(i for i, p in enumerate(rail) if p[0] < .262)
    out.append(ribbon(skin, SIDE_R, rail[k:], .012, PAINT, .006, step=.018, crown=.004))
    out.append(ribbon(skin, SIDE_R, body.coach.post(.010, .06, .97), .012, door, .005, step=.018, crown=.004))
    # Bright handles without a recess, with the button at their rear end.
    for y, z in ((-.103, .853), (-.975, .838)):
        a, b = (SIDE_R.shoot(skin, (y + s, z)) for s in (.098, -.092))
        p, q, nor = a[0], b[0], a[1]
        grip = [p + nor * .002, p + nor * .018 + (q - p) * .10, p.lerp(q, .5) + nor * .026, q + nor * .022 - (q - p) * .10, q + nor * .002]
        out.append(tube(smooth_line(grip, 4), .0085, RIM, 8))
        out += [box(p + nor * .004, (.008, .034, .026), RIM, .003, 1), box(q + nor * .006, (.014, .040, .030), RIM, .004, 2), lock(skin, y - .100, z, .008)]
    out.append(lock(skin, -.110, .800, .009))
    if not body.estate:
        out.append(strip(skin, SIDE_R, [(y, .353 - .013 * (.80 - y) / 1.65) for y in np.linspace(.835, -.830, 14)], .014, .007, RIM, .08))
        # The outlet of the cabin's air in the rear pillar.
        vent = [(-1.150, 1.017), (-1.313, 1.015), (-1.372, .948), (-1.176, .952)]
        out.append(patch("vent", skin, SIDE_R, rounded(vent, .004, 2), TRIM, .0022, .03))
        for t in np.linspace(.12, .88, 6):
            a, b = (Vector(vent[i]).lerp(Vector(vent[j]), t) for i, j in ((3, 0), (2, 1)))
            out.append(strip(skin, SIDE_R, [a.lerp(b, .04), a.lerp(b, .96)], .0055, .006, PLASTIC, .08))
        # The pressing around the door runs up the pillar as a soft ridge.
        out.append(ribbon(skin, SIDE_R, smooth_line([(-.985, 1.270), (-1.077, 1.120), (-1.150, 1.005), (-1.166, .972), (-1.152, .946), (-1.122, .929)], 5), .016, PAINT, -.0006, step=.02, crown=.0032))
    return out


def gap(skin, line, width=.0065):
    """A joint across rounded metal: a little proud and in short steps, or it sinks into the facets and looks dashed."""
    return ribbon(skin, FROM_TOP, line, width, TRIM, .0020, step=.012)


def lid(body, skin):
    """The bonnet with its joints and the pressing in its middle, the scuttle with its vents, the wipers."""
    g = body.glass_at
    side = [(.664, .775), (.640, .793), (.615, .804), (.622, .95), (.6265, 1.036), (.616, 1.060), (.606, 1.10), (.606, 1.40), (.605, 1.70), (.607, 1.85), (.618, 1.905)]
    out = both([gap(skin, smooth_line(side[:5], 4), .0045), gap(skin, smooth_line(side[4:], 4), .0075), gap(skin, smooth_line([(.664, .775), (.690, .738), (.711, .706)], 4), .0045)])
    out.append(gap(skin, [g.between(1, x) for x in np.linspace(-.624, .624, 25)], .0060))
    raised = [(0, 1.108), (.060, 1.112), (.082, 1.130), (.087, 1.20), (.089, 1.55), (.090, 1.890), (.084, 1.930), (.064, 1.948), (0, 1.952)]
    line = smooth_line(raised, 5)
    out.append(ribbon(skin, FROM_TOP, line + [Vector((-p.x, p.y)) for p in line[-2:0:-1]], .020, body.black or PAINT, .0004, True, .018, crown=.0030))
    for x in np.linspace(VENTS[0], VENTS[1], 27):
        y = g.y(1, x) + .118
        out.append(patch("slot", skin, FROM_TOP, [(x - .0045 - .010, y - .017), (x + .0045 - .010, y - .017), (x + .0045 + .010, y + .017), (x - .0045 + .010, y + .017)], TRIM, .0010, .05))
    for x in (-.298, .298):
        at, nor, _ = FROM_TOP.shoot(skin, (x, 1.005))
        out.append(turned([(-.002, .011), (.005, .010), (.009, .006), (.010, 0)], 12, PLASTIC, at, nor))
    out += wiper(skin, ((-.416, .998, .040, 1.030), (.110, 1.012, .560, 1.022)), size=.0055)
    return out


def saloon_tail(body, parts, skin):
    """A black band between bright edges under the lid of the boot, and square lamps in three colours."""
    tail = body.tail
    edge = [(u, .7885 - .0245 * (u / .680) ** 2) for u in np.linspace(-.684, .684, 25)]
    parts.append(sheet([[tail(u, z + dz, d) for dz, d in ((.004, -.010), (.0045, .004), (.001, .009), (-.010, .010), (-.014, .006), (-.014, -.004))] for u, z in edge], RIM, (0, 1, 0)))
    parts.append(sheet([[tail(u, z - .013 + (.700 - z + .013) * t, .003) for t in (0, .33, .67, 1)] for u, z in edge], TRIM, (0, 1, 0)))
    parts.append(sheet([[tail(u, .6985 + dz, d) for dz, d in ((.003, .000), (.003, .006), (-.003, .006), (-.004, -.002))] for u, _ in edge[1:-1]], TRIM, (0, 1, 0)))
    ends = [(.668, .764), (.700, .760), (.7235, .688), (.655, .688), (.655, .697), (.686, .698), (.676, .752), (.668, .753)]
    cap_ = [raised_plate(tail, ends, RIM, .002, .010)]
    back = [area(tail, box_of(.342, .706, .514, .679), TRIM, .0015, 10, 4)]

    def inner(z):
        return .376 - .030 * (z - .520) / .153
    for x0, x1, z0, z1, m in ((None, .512, .588, .672, REFLECTOR), (.515, .701, .588, .672, AMBER), (None, .701, .520, .585, TAIL)):
        box4 = [(x0 or inner(z0), z0), (x1, z0), (x1, z1), (x0 or inner(z1), z1)]
        o = quad_lens(lambda u, v, d: tail(u, v, d + .008), box4, m, .008, 12 if m == TAIL else 7, 6)
        back.append(milky(o) if m == REFLECTOR else o)
    parts += both(cap_ + back)
    parts += number_plate(tail(0, .600, .010), True, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    at = tail(.300, .600, .001)
    parts += [turned([(.001, .043), (.004, .041), (.0045, .035), (.001, .034)], 24, PAINT, at, (.10, -1, 0)), turned([(.0012, .035), (.0016, 0)], 24, TRIM, at, (.10, -1, 0)), turned([(.001, .027), (.012, .026), (.015, .022), (.015, 0)], 20, PLASTIC, at, (.10, -1, 0))]
    parts.append(turned([(-.002, .013), (.008, .012), (.013, .008), (.014, 0)], 16, CHROME, tail(0, .745, .003), (0, -1, 0)))
    place = lambda u, v: badges.Place(tail(u, v, .0035), (2 * body.bow * u, -1, 0))
    parts += badges.lozenge(place(-.612, .731), .036, TRIM, RIM, .003)
    parts.append(badges.word(place(-.478, .731), "RENAULT 12 TL", .0235, RIM, .222, .0, .0025, .03, slant=.12))
    # Boot lid: its gaps run back along the edges of the rear window and down to the band.
    parts += both([gap(skin, smooth_line([(.637, -1.530), (.650, -1.63), (.669, -1.80), (.675, -1.94), (.675, -2.04), (.671, -2.11), (.662, -2.153)], 5), .0075)])
    parts.append(gap(skin, [(x, -1.622 + .17 * x * x) for x in np.linspace(-.638, .638, 25)], .0045))
    parts.append(tube([(-.42, -1.75, .300), (-.45, -1.98, .345), (-.47, -2.10, .350), (-.49, -2.225, .322)], .019, PLASTIC, 12))


def raised_plate(point, outline, material, d0, d1):
    """A flat piece with upright edges on a panel given by point(u, v, d)."""
    vs = [Vector(p) for p in outline]
    out, _, faces, *_ = delaunay_2d_cdt(vs, [], [list(range(len(vs)))], 1, 1e-7)
    n = len(out)
    pts = [point(p.x, p.y, d1) for p in out] + [point(p.x, p.y, d0) for p in out]
    ring = []
    for a, b in zip(range(len(vs)), [*range(1, len(vs)), 0]):
        ring.append([a, b, b + n, a + n])
    o = solid(make("plate", pts, [list(t) for t in faces] + ring, material))
    finish(o, 25)
    return o


def estate_tail(body, parts, skin):
    """A tailgate from the roof down to the bumper, with the number plate in a recess, between slim lamps that turn around the corners."""
    tail, dark = body.tail, body.black or PAINT
    gate = [(.568, 1.337), (.622, .908), (.623, .749), (.612, .500)]
    parts += both(lines(skin, FROM_BACK, gate[:2], [gate[1], gate[2]], [gate[2], gate[3]], width=.007, n=0))
    parts.append(ribbon(skin, FROM_BACK, rounded(body.backlight, .03), .046, TIRE, .0050, True, .035, .004))
    right = []
    for loop, m in (([(.632, .472), (.712, .478), (.724, .625), (.632, .625)], TAIL), ([(.632, .629), (.724, .629), (.722, .672), (.703, .716), (.634, .719)], AMBER)):
        small = badges.grown([p[:2] for p in loop], -.006)
        n = len(loop)
        pts = [tail(*p, -.040) for p in loop] + [tail(*p, .010) for p in loop] + [tail(*p, .016) for p in small]
        fs = [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)] + [[i + n, (i + 1) % n + n, (i + 1) % n + 2 * n, i + 2 * n] for i in range(n)] + [[i + 2 * n for i in range(n)]]
        o = solid(make("lamp", pts, fs, m))
        finish(o, 20)
        right.append(o)
    right.append(raised_plate(tail, [(.627, .466), (.718, .472), (.730, .627), (.728, .674), (.707, .722), (.629, .725)], TRIM, -.040, .004))
    right += [box(tail(.335, .655, -.004), (.085, .034, .036), TRIM, .005, 1)]
    parts += both(right)
    parts += number_plate(tail(0, .645, -.008), True, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    parts.append(turned([(-.002, .014), (.012, .013), (.018, .009), (.019, 0)], 16, CHROME, tail(0, .545, -.014), (0, -1, 0)))
    for text, x, wide in (("RENAULT 12 TL", -.470, .200),):
        spot = badges.spot(skin, FROM_BACK, (x, .800), True)
        parts.append(badges.word(spot, text, .0225, RIM, wide, .0, .0035, .04, slant=.12))
    parts += badges.lozenge(badges.spot(skin, FROM_BACK, (-.590, .800), True), .034, TRIM, RIM, .0035)
    # One wiper, parked across the foot of the glass.
    p = on(skin, FROM_BACK)
    parts += [turned([(-.004, .016), (.010, .014), (.014, 0)], 12, PLASTIC, p(-.265, .868, 0), (0, -1, .6)), tube([p(-.265, .868, .012), p(-.10, .945, .030), p(.055, .985, .034)], .0055, TRIM, 6), tube([p(x, z, .026) for x, z in ((-.13, .962), (.05, .985), (.235, .992))], .0060, TRIM, 6)]
    parts += cap(skin, SIDE_L, (-1.841, .740), .040, PAINT, PAINT)
    parts.append(tube([(-.42, -1.75, .300), (-.45, -1.98, .345), (-.47, -2.10, .350), (-.49, -2.215, .330)], .019, PLASTIC, 12))


def wheel():
    """A pressed steel wheel: ten slots outside a round shoulder, a dished middle with three nuts and a black cap."""
    t = .0675
    tire = [(.052, .178), (.064, .196), (t, .218), (t, .242), (.063, .262), (.054, .275), (.040, .282), (.028, RADIUS), (.025, .278), (.020, .278), (.017, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.040, 0, None), (.040, .034, TRIM), (.030, .036, TRIM), (.018, .060, RIM), (.016, .084, RIM), (.030, .096, RIM), (.040, .104, RIM), (.041, .114, RIM), (.034, .123, RIM)], 32),
             vents(.034, .123, .152, 10, .50, RIM, .72),
             spin([(.034, .152, None), (.031, .158, RIM), (.040, .165, RIM), (.052, .170, RIM), (.058, .180, RIM), (.052, .183, RIM), (-.052, .180, TRIM), (-.052, 0, TRIM)], 32)]
    for a in np.linspace(math.pi / 2, math.pi / 2 + math.tau, 3, False):
        parts.append(turned([(0, .0100), (.020, .0100), (.024, .007), (.024, 0)], 8, RIM, (.017, .068 * math.cos(a), .068 * math.sin(a)), (1, 0, 0)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts + badges.lozenge(badges.Place((.0402, 0, 0), (1, 0, 0)), .042, TRIM, RIM, .0015))


def interior(parts, body):
    cabin(parts, SEAT_AT, [math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6], .270, .915, .640, shelf=None if body.estate else (-1.27, .905, .30))
    body.car.beside_wheels(parts)
    parts += looking_glass(.150, 1.262, (0, 1.345))


@badges.emblem   # not lettering: that is left out from 16 m on, and this can be read from far away
def word_police(place, h, slant=.07):
    """POLICE in the plain painted capitals of the period, their strokes drawn after the photos: 1.04 m long, leaning a little."""
    t = .052

    def arc(x, z, a, b, r0, r1, n):
        return [(x + a * math.cos(u), z + b * math.sin(u)) for u in np.linspace(math.radians(r0), math.radians(r1), n)]
    k, out = t / 2, []
    strokes = [([(k, 0), (k, h)], 0), ([(k, h - k), (.088, h - k), *arc(.088, h - .058, .046, .058 - k, 80, -80, 8), (.088, h - .116 + k), (k, h - .116 + k)], 0),
               (arc(.281, h / 2, .091 - k, h / 2 + .003 - k, 0, 345, 24), 1), ([(.410 + k, h), (.410 + k, k), (.546, k)], 0), ([(.596 + k, 0), (.596 + k, h)], 0),
               ([(.862, h - k + .002), *arc(.794, h / 2, .092 - k, h / 2 + .003 - k, 78, 282, 16), (.862, k - .002)], 0), ([(.890 + k, 0), (.890 + k, h)], 0)]
    strokes += [([(.890 + k, z), (x, z)], 0) for x, z in ((1.040, h - k * .86), (1.022, h / 2 + .004), (1.040, k * .86))]
    for i, (line, closed) in enumerate(strokes):
        pts = [(x - .520 + slant * (z - h / 2), z - h / 2) for x, z in line]
        wide = t * (.86 if i > 6 else 1)
        out.append(badges.stroke(place, [q for a, b in zip(pts, pts[1:]) for q in (a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))] + [pts[-1]] if not closed else pts, wide, PLATE, .0003, .0022 + .00012 * (i % 3), bool(closed)))
    return out


def police(parts, skin, body):
    """The word on the doors, the blue lamp on the roof, and two short aerials."""
    for f in (SIDE_R, SIDE_L):
        # The joint between the doors falls between two letters.
        parts += word_police(badges.spot(skin, f, (-.2275, .605), True), .190)
    x, y = 0, -.03
    z = FROM_TOP.shoot(skin, (x, y))[0].z
    parts += [turned([(-.012, .092), (.004, .090), (.016, .074), (.028, .070), (.034, .064)], 24, IVORY, (x, y, z), (0, 0, 1)), turned([(.030, .067), (.040, .067), (.042, .060)], 24, RIM, (x, y, z), (0, 0, 1)),
              turned([(.040, .060), (.120, .055), (.136, .046), (.143, .026), (.145, 0)], 20, BLUE, (x, y, z), (0, 0, 1))]
    z = FROM_TOP.shoot(skin, (0, .235))[0].z
    parts += [turned([(-.002, .016), (.010, .012), (.022, .006), (.022, 0)], 12, TRIM, (0, .235, z), (0, .2, 1)), tube([(0, .235, z + .01), (0, .215, z + .26)], .0028, TRIM, 5)]
    z = FROM_TOP.shoot(skin, (0, -1.50))[0].z
    parts += [turned([(-.002, .022), (.012, .018), (.030, .009), (.040, 0)], 12, TRIM, (0, -1.50, z), (0, 0, 1))]


def traffic(body, level):
    if body.estate:
        stations = [body.rear, -2.135, -1.765, -1.72, -1.30, -.10, .15, .56, .92, 1.10, 1.45, 1.80, FRONT] if level == "far" else [body.rear, -2.135, -1.765, -1.72, .10, .90, 1.45, FRONT]
    else:
        stations = [body.rear, -2.10, -1.80, -1.60, -1.45, -1.30, -1.16, -1.00, -.10, .15, .56, .92, 1.10, 1.45, 1.80, FRONT] if level == "far" else [body.rear, -1.95, -1.58, -1.36, -1.14, -.95, .10, .90, 1.45, FRONT]
    parts, hull = body.car.light(level, stations)
    if body.black:
        livery(body, hull, 2.5 if level == "far" else 4)
    far = level == "far"
    parts += [decal(hull, FROM_FRONT, mirror_x([(0, .602), (.66, .602), (.715, .64), (.715, .75), (.65, .796), (0, .800)]), RIM, .004), decal(hull, FROM_FRONT, box_of(-.378, .378, .626, .780), TRIM, .008)]
    right = [decal(hull, FROM_FRONT, [(x + (.010 if x > .55 else -.010), z + (.008 if z > .70 else -.010)) for x, z, _ in LENS], TRIM, .007), decal(hull, FROM_FRONT, [p[:2] for p in LENS], LAMP, .011)]
    if body.estate:
        parts.append(decal(hull, FROM_BACK, box_of(-.24, .24, .598, .692), TRIM, .004))
        right += [raised_plate(body.tail, [(.632, .472), (.712, .478), (.724, .625), (.632, .625)], TAIL, -.010, .016),
                  raised_plate(body.tail, [(.632, .629), (.724, .629), (.722, .672), (.703, .716), (.634, .719)], AMBER, -.010, .016)]
    else:
        parts += [decal(hull, FROM_BACK, box_of(-.24, .24, .552, .648), TRIM, .004), decal(hull, FROM_BACK, box_of(-.700, .700, .696, .768), TRIM, .004)]
        right += [decal(hull, FROM_BACK, box_of(.365, .704, .520, .586), TAIL, .005), decal(hull, FROM_BACK, box_of(.350, .514, .586, .672), REFLECTOR, .005), decal(hull, FROM_BACK, box_of(.514, .704, .586, .672), AMBER, .005)]
        if far:
            right.append(decal(hull, SIDE_R, [(-1.150, 1.017), (-1.313, 1.015), (-1.372, .948), (-1.176, .952)], TRIM, .004))
    parts += both(right)
    if far:
        parts += [box((s * .760, .47, 1.012), (.130, .040, .080), RIM) for s in (SIDES if body.estate else (-1,))]
    if body.black:
        parts += word_far(far)
        z = 1.436
        parts += [turned([(-.01, .080), (.035, .066), (.140, .052), (.140, 0)], 8 if far else 5, BLUE, (0, -.03, z), (0, 0, 1))]
    return [o for o in parts if o] + [bumper(True, level), bumper(False, level), box((0, 2.104, .452), (.47, .012, .100), TRIM)]


def word_far(far):
    """POLICE for the traffic in the distance: strokes of even width, or six pale blocks."""
    glyphs = {"P": [((0, 0), (0, 1)), ((0, .92), (.62, .92)), ((0, .45), (.62, .45)), ((.62, .45), (.62, 1))], "O": [((0, 0), (0, 1)), ((.72, 0), (.72, 1)), ((0, .08), (.72, .08)), ((0, .92), (.72, .92))], "L": [((0, 0), (0, 1)), ((0, .08), (.60, .08))],
              "I": [((0, 0), (0, 1))], "C": [((0, 0), (0, 1)), ((0, .08), (.66, .08)), ((0, .92), (.66, .92))], "E": [((0, 0), (0, 1)), ((0, .08), (.60, .08)), ((0, .5), (.55, .5)), ((0, .92), (.60, .92))]}
    at, h, w, out = {"P": 0, "O": .175, "L": .385, "I": .565, "C": .660, "E": .860}, .190, .175, []
    for s in SIDES:
        for c, x in at.items():
            strokes = glyphs[c] if far else [((.30 if c != "I" else 0, 0), (.30 if c != "I" else 0, 1))]
            for (x0, z0), (x1, z1) in strokes:
                t = .036 if far else .055 if c != "I" else .036
                y0, y1 = x + x0 * w, x + x1 * w + t
                lo, hi = (.510 + z0 * h, .510 + z1 * h) if z0 != z1 else (.510 + z0 * h - .016, .510 + z0 * h + .016)
                a, b = (-.745 + y0, -.745 + y1) if s > 0 else (.290 - y0, .290 - y1)
                pts = [Vector((s * (WIDTH(y) - (.0125 if z < .56 else .002) + .006), y, z)) for y, z in ((a, lo), (b, lo), (b, hi), (a, hi))]
                out.append(sheet([[pts[0], pts[3]], [pts[1], pts[2]]], PLATE, (-s, 0, 0)))
    return out


def build(body):
    parts, panes = [], []
    skin = shell(body, parts, panes)
    parts += both(sides(body, skin)) + lid(body, skin)
    lamps(parts, body)
    grille(parts)
    # A bright strip lies in the rubber around the screens. (In CHROME it would mirror the street and look black.)
    for f, line in ((FROM_FRONT, body.glass_at.outline()), (FROM_BACK, body.backlight)):
        if f is FROM_FRONT or not body.estate:
            parts.append(ribbon(skin, f, rounded(line, .030), .010, RIM, .0042, True, .035, .003))
    # A row of slots in the panel below the grille.
    parts += [area(nose, box_of(x - .052, x + .052, .580, .590), TRIM, .0025, 4, 1) for x in np.linspace(-.30, .30, 6)]
    (estate_tail if body.estate else saloon_tail)(body, parts, skin)
    bumpers(parts, body)
    interior(parts, body)
    parts += door_mirror((.762, .470, 1.012), (.150, .046, .086), CHROME, (.700, .600, .928), sides=SIDES if body.estate else (-1,), bevel=.013)
    if body.black:
        police(parts, skin, body)
    else:
        parts += [tube([(0, .290, 1.392), (0, .276, 1.410), (0, .240, 1.416), (0, -.480, 1.560)], .0028, TRIM, 5)]
    return done(parts, panes, wheel())


def export(name, estate=False, black=None):
    global PLATE_TEXT
    PLATE_TEXT = "418 CPN 75" if black else "612 CQX 75"
    body = Body(estate, black)
    run(Spec(name, AXLE, RADIUS, .135, TRACK, .180, lambda p: True, lift=.016, far_only=lambda level: traffic(body, level), disc=RIM, far_glass=False,
             # The bumpers' ends leave no dark blots on the flanks.
             bright=lambda p: .80 if abs(p.x) > .70 and p.z > .50 and (p.y > 1.60 or p.y < -1.75) else 0), lambda: build(body))


if __name__ == "__main__":
    export("renault12")
