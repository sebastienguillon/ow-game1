"""Small delivery van on the economy car of `renault4.py`, the F4 of 1978 to 1984. Run as in carkit.py.

As far as the rear edge of the doors it is the car. Behind them the sides step out by 10 cm and the roof goes up by 16 cm, with a gutter
all around, three shallow ribs over the roof and a flap above the single rear door, for ladders. Measured in six photos of four vans
at once; the points of the nose came from the car. `renault4_ptt.py` builds the same van for the postal service.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import renault4 as car
from renault4 import *

REAR, HIGH = -1.822, 1.672
BOTTOM = Curve((REAR, .455), (-1.70, .442), (-1.60, .405), (-1.52, .372), (-.95, .346), (-.77, .342), (.04, .298), (.60, .285), (.76, .282), (1.50, .340), (FRONT, .372))
GUTTER = Curve((REAR, 1.456), (-1.50, 1.4545), (-1.11, 1.443), (-.75, 1.428), (-.40, 1.4125), (-.25, 1.405), (-.05, 1.398))
BELT = Curve((REAR, .994), (-1.50, .992), (-.95, .977), (-.30, .957), (.42, .938), (.60, .930), (1.60, .870))
EDGE = Curve((REAR, .842), (-1.66, .838), (-1.356, .826), (-.945, .811), (-.478, .796), (-.29, .788), (.60, .756), (1.54, .703), (FRONT, .694))
# The panel pressed into the lower side: where it starts, and the radius of its front corner.
PANEL, TURN = -.470, .045
# The roof falls from its highest line towards the gutter (by the share of the half width), the front and the tail (by the distance).
OVER = Curve((0, 0), (.30, .002), (.50, .012), (.67, .028), (.78, .055), (.853, .083), (.907, .120), (.957, .162), (.985, .190), (1, .216))
AHEAD = Curve((0, .22), (.016, .173), (.038, .129), (.061, .095), (.107, .063), (.177, .042), (.294, .026), (.411, .014), (.646, .002), (.80, 0), (3, 0))
BEHIND = Curve((0, .216), (.012, .175), (.030, .140), (.055, .108), (.090, .075), (.130, .050), (.190, .030), (.280, .015), (.400, .006), (.550, 0), (4, 0))
STEP = -.235
RIBS = ((-.706, -.432), (-1.039, -.762), (-1.365, -1.101))


def wide(y):
    """0 as far as the door, 1 on the box."""
    return smooth(-.285, -.395, y)


def aft(y):
    """The rear corners are round, and the sides draw in a little on the way there."""
    t = min(max(1 - (y - REAR) / .12, 0), 1)
    return .115 * (1 - math.sqrt(1 - t * t)) + .010 * smooth(-.90, -1.55, y)


def wall(cab, box):
    return lambda y: (at(cab, y) - FORE(y - .036 * smooth(1.35, FRONT, y))) * (1 - wide(y)) + (at(box, y) - aft(y)) * wide(y)


def sunk(half):
    """The lower side is pressed in between the doors and the tail."""
    return lambda y: half - .0055 * smooth(PANEL + .001, PANEL - .003, y) * smooth(-1.64, -1.40, y)


def edge(y):
    """The upper edge of that panel, with a round corner behind the door."""
    q = (y - PANEL + TURN) / TURN
    return EDGE(y) - TURN * (0 if q <= 0 else 1 - math.sqrt(1 - q * q) if q < 1 else smooth(PANEL + .065, PANEL, y))


def lower(height):
    return lambda y: WIDEST(height(y))


mid = lambda y: min(max(.500, BOTTOM(y) + .14), .552)
LINES = [Line(BOTTOM, wall(.712, .712), 1), Line(above(BOTTOM, .012), wall(.730, .732), 1), Line(above(BOTTOM, .045), wall(lower(above(BOTTOM, .045)), .7435), 1, True, True),
         Line(above(BOTTOM, .049), wall(lower(above(BOTTOM, .049)), sunk(.7440)), 1, True, True),
         Line(above(BOTTOM, .056), wall(lower(above(BOTTOM, .056)), sunk(.7443)), 2, False, True), Line(mid, wall(lower(mid), sunk(.7455)), 2), Line(.600, wall(.7285, sunk(.7435)), 2),
         # Narrow rows on both sides of the crease keep its slope out of the shading of the panels.
         Line(lambda y: min(.690, edge(y) - .035), wall(.7195, sunk(.7405)), 2), Line(lambda y: edge(y) - .0135 + .008 * wide(y), wall(.7130, sunk(.7381)), 1, False, True),
         Line(lambda y: edge(y) - .010 + .0088 * wide(y), wall(.7125, sunk(.7378)), 1, True),
         Line(lambda y: edge(y) + .001 - .0002 * wide(y), wall(lambda y: .7120 + .004 * smooth(1.54, 1.10, y), .7375), 1, True),
         Line(lambda y: edge(y) + .006, wall(lambda y: .7106 + .0036 * smooth(1.54, 1.10, y), .7371), 2, False, True), Line(lambda y: edge(y) + .040, wall(.7010, .7350), 2),
         Line(lambda y: (EDGE(y) + BELT(y)) / 2 + .014, wall(.6770, .7290), 2), Line(above(BELT, -.022), wall(.6460, .7220), 2), Line(BELT, wall(.6300, .7145), 2),
         Line(above(BELT, .022), wall(.6210, .7050), 3), Line(1.16, wall(.5930, .6895), 3), Line(1.36, wall(.5625, .6645), 2), Line(1.50, wall(.5410, .6470), 1)]
RAIL_HALF = wall(.5535, .6530)


def tail(x, z):
    """How far the tail stands ahead of its hindmost point: bowed, raked, and set in above the shoulder."""
    return .200 * x * x + .082 * min(max(z - .51, 0), .95) + .010 * smooth(.980, 1.006, z) + .012 * smooth(.490, .450, z)


def leaning(y):
    return smooth(-1.30, -1.74, y)


def rib(x, y, z, slope):
    """Depth of the ribs over the roof: rectangles with round corners that begin 5 cm above the gutter."""
    up, r = z - GUTTER(y) - .048, .050
    for a, b in RIBS:
        u, v = abs(y - (a + b) / 2) - ((b - a) / 2 - r), r - up
        d = math.hypot(max(u, 0), max(v, 0)) + min(max(u, v), 0) - r
        if d < .006:
            return .0045 * smooth(.006, -.006, d) * min(3, math.hypot(1, slope))
    return 0


def top(x, y):
    a, z = abs(x), car.top(x, y) if y > -1.2 else 0
    if y < STEP:
        side, low = RAIL_HALF(y), GUTTER(y)
        s, k = min(a / side, 1), (HIGH - low) / .216
        lean = tail(min(a, .62), 1.60)
        e = y - REAR - lean * (1 - leaning(y))
        up = HIGH - math.hypot(((OVER(s) * k) ** 1.25 + AHEAD(STEP - y) ** 1.25) ** .8, BEHIND(max(e, 0)))
        up -= rib(x, y, up, (OVER(min(s + .01, 1)) - OVER(max(s - .01, 0))) * k / .02 / side)
        z = max(z, up, low)
    return z - .0008 * smooth(.09, 0, a) * smooth(REAR + .024, REAR + .003, y)


def corner(y):
    return car.corner(y) * (1 - wide(y)) + .005 * wide(y)


def warp(x, y, z):
    if y > 0:
        return car.warp(x, y, z)
    return x, y + leaning(y) * tail(x, z), z


def around(y, *d):
    return [y + s * q for q in d for s in SIDES]


STATIONS = [y for y in car.STATIONS if y > -.20] + [-.215, -.228, -.236, -.243, -.251, -.262, -.273, -.284, -.296, -.310, -.325, -.342, -.362, -.385, -.408, -.450]
STATIONS += [PANEL + d for d in (.012, .001, -.003, -.007, -.013, -.022, -.045)] + [y for a, b in RIBS for c, s in ((a, 1), (b, -1)) for y in (c - s * .006, c, c + s * .006, c + s * .018, c + s * .040)]
STATIONS += [-.57, -.66, -.735, -.90, -1.07, -1.23, -1.42, -1.46, -1.50, -1.535, -1.57, -1.60, -1.63, -1.655, *np.linspace(-1.68, REAR, 11)]
STATIONS = [y for i, y in enumerate(sorted(STATIONS)) if not i or y - sorted(STATIONS)[i - 1] > .0025]
ACROSS = [0, .012, .030, .055, .085, .125, .18, .25, .30, .36, .42, .46, .50, .54, .60, .72, .85, .925, .955, 1]
COACH = Coach(STATIONS, LINES, top, corner, ACROSS, warp, .020, .016)
COACH.cols, COACH.valley = {None: 9, "far": 0, "tiny": 0}, True
COACH.few = {"far": [0, .06, .20, .50, 1], "tiny": [0, .16, 1]}

ARCH_B = smooth_line([(-.850, .31), (-.862, .360), (-.884, .425), (-.924, .492), (-.984, .543), (-1.066, .568), (-1.17, .578), (-1.29, .580), (-1.381, .570), (-1.452, .538),
                      (-1.496, .483), (-1.528, .440), (-1.575, .39)], 3)
BACKLIGHT = mirror_x([(0, 1.402, .5), (.24, 1.399, .3), (.384, 1.388, .075), (.398, 1.062, .070), (.24, 1.064, .3), (0, 1.065, .5)])
PRESSED = [(-1.533, 1.028), (-.418, 1.000), (-.412, 1.343), (-1.508, 1.383)]   # the panel in the upper side
WINDOW = [(-.950, 1.040), (-.428, 1.028), (-.436, 1.335), (-.940, 1.345)]      # on the right only, to see at slanting crossings
RECESS = [(-.222, .572), (.222, .572), (.232, .915), (-.232, .915)]
SLOT = [(.424, .775), (.490, .775), (.490, .968), (.424, .968)]
DOOR, DOOR_LOW, DOOR_HIGH = .518, .512, 1.443
CORNER = Frame((.6, -1.6, 0), (1, 1, 0), (-1, 1, 0))
SEAL = (.022, .026)
FAMILY = Family(COACH, (ARCH_F, ARCH_B), GLASS_LINES[:1], SCREEN, BACKLIGHT, (-1.68, .46, .375, (-.62, .52)), inner=.50, seal=SEAL, round_glass=.05, lip=(.0045, .026))


def openings(skin):
    cuts = front_openings(skin) + side_pocket(skin, *HANDLES[0])
    cuts += both([pocket(skin, SIDE_R, rounded(PRESSED, .035), .005, PAINT, .08, draft=.008, lift=.002)])
    cuts.append(pocket(skin, FROM_BACK, rounded(RECESS, .040), lambda p: .010 + .014 * smooth(.62, .88, p[1]), PAINT, .05, draft=.016, lift=.002))
    cuts += both([pocket(skin, FROM_BACK, rounded(SLOT, .030), .004, PAINT, .05, draft=.007, lift=.002)])
    cuts.append(pocket(skin, FROM_BACK, rounded([(-.262, 1.506), (.262, 1.506), (.246, 1.608), (-.246, 1.608)], .014), .004, PAINT, .06, draft=.008, lift=.002))
    cuts += hole(rounded(WINDOW, .045), 1)
    return cuts


def shell(parts, panes):
    skin = FAMILY.shell(parts, panes, openings)
    glass, seal = glaze(skin, SIDE_R, rounded(WINDOW, .045), SEAL[0])
    panes.append(glass)
    parts += seal
    right = cab(skin)
    # The lower edge of the door runs on to the arch.
    right.append(seam(skin, SIDE_R, [(.592, .322), (-.284, .368), (-.455, .375)], .0040, n=0))
    # The gutter: from the foot of the windscreen along the cab, out to the box and around the tail, with a dark joint below it on the box.
    path = smooth_line(RAIL_CAB + [(0, 1.397), (-.15, 1.4005), (-.26, 1.4035), (-.34, 1.408), (-.45, 1.4135), (-.75, 1.4265), (-1.11, 1.4415), (-1.50, 1.453), (-1.60, 1.4545)], 5)
    right.append(strip(skin, SIDE_R, path, .013, .013, PAINT, .03))
    right.append(ribbon(skin, SIDE_R, [(y, GUTTER(y) - .0125) for y in np.linspace(-.42, -1.60, 16)], .007, TRIM, .0015, step=.05))
    turn = np.linspace(.095, -.150, 14)
    right.append(strip(skin, CORNER, [(u, 1.4545) for u in turn], .013, .013, PAINT, .02))
    right += handle(skin, *HANDLES[0])
    parts += both(right)
    parts.append(strip(skin, FROM_BACK, across([(.575, 1.4545), (.30, 1.4550), (0, 1.4550)]), .013, .013, PAINT, .04))
    nose(parts, skin)
    # The rear door, and the joint of the flap above it that runs forward over the roof.
    door = smooth_line([(DOOR, DOOR_HIGH), (DOOR + .002, 1.00), (DOOR, DOOR_LOW + .03)], 4) + bend(Vector((DOOR, DOOR_LOW + .1)), Vector((DOOR, DOOR_LOW)), Vector((0, DOOR_LOW)), .018, 4) + [Vector((0, DOOR_LOW))]
    parts.append(ribbon(skin, FROM_BACK, across(door), .0065, TRIM, .0012, step=.02))
    parts.append(ribbon(skin, FROM_BACK, [(-DOOR, DOOR_HIGH), (DOOR, DOOR_HIGH)], .008, TRIM, .0012, step=.05))
    flap = [(.514, -1.640), (.513, -1.615), (.511, -1.585), (.503, -1.550), (.483, -1.489), (.455, -1.420), (.436, -1.391), (.405, -1.374), (.36, -1.370), (0, -1.370)]
    parts.append(ribbon(skin, FROM_TOP, smooth_line(across(flap), 4), .0075, TRIM, .0012, step=.02))
    parts += both([ribbon(skin, FROM_BACK, [(.515, z) for z in (1.462, 1.49, 1.52, 1.545)], .0075, TRIM, .0012, step=.02)])
    return skin


def tail_end(parts, skin):
    back = on(skin, FROM_BACK)
    parts += both(tail_lamp(back, lambda p: -1.757 + .06 * (p[1] - .70) + .54 * max(p[0] - .611, 0), (.066, .017), (TAIL, TAIL, AMBER)))
    square_plate(parts, back, .722, .866, -.085)
    # Two hinges on the left, with the pads for a door hung on the other side.
    for z, x in ((1.316, -.430), (.681, -.470)):
        parts.append(slab(back, rounded([(x - .125, z - .022), (x, z - .022), (x, z + .022), (x - .125, z + .022)], .004), .007, PAINT, .03, edge=.002))
        parts.append(slab(back, rounded([(-x, z - .026), (-x + .062, z - .026), (-x + .062, z + .026), (-x, z + .026)], .006), .003, PAINT, .03, edge=.003))
        a = back(-DOOR - .012, z, .010)
        parts.append(tube([a - Vector((0, 0, .030)), a + Vector((0, 0, .030))], .008, PAINT, 8))
    # The handle: a lever hanging from a round boss with the lock in it.
    p, nor, _ = FROM_BACK.shoot(skin, (.462, .940))
    parts += [turned([(-.004, .021), (.010, .020), (.020, .017), (.022, 0)], 18, CHROME, p, nor), turned([(.021, .007), (.0235, .006), (.0235, 0)], 10, TRIM, p, nor)]
    parts.append(tube([back(x, z, d) for x, z, d in ((.462, .945, .012), (.470, .915, .026), (.468, .880, .030), (.461, .840, .028), (.457, .810, .020), (.457, .797, .010))], .0095, CHROME, 9))
    parts += badges.label(badges.spot(skin, FROM_BACK, (-.308, .945), True), .206, .027, "RENAULT 4 F4", PLATE, TRIM, .0155, .176)
    # Hinges of the roof flap.
    for s in SIDES:
        at_, nor, _ = FROM_TOP.shoot(skin, (s * .303, -1.405))
        parts += [box(at_ + Vector((0, 0, .008)), (.085, .165, .026), PAINT, .010, 3, rot=(-.03, 0, 0), taper=(.70, .55)), tube([at_ + Vector((d, 0, .020)) for d in (-.030, .030)], .009, PAINT, 8)]
    # Filler cap on the right.
    p, nor, _ = SIDE_R.shoot(skin, (-1.672, .777))
    parts += filler_cap(p, nor)


def rear_bar(parts):
    """A grey tube around the tail on two brackets."""
    half = [(.735, -1.690, .492), (.727, -1.728, .482), (.700, -1.772, .478), (.640, -1.806, .477), (.55, -1.828, .477), (.38, -1.852, .477), (.18, -1.868, .477), (0, -1.872, .477)]
    path = [Vector(p) for p in half] + [Vector((-x, y, z)) for x, y, z in half[-2::-1]]
    fine = []
    for i in range(len(path) - 1):
        a, b, c, d = path[max(i - 1, 0)], path[i], path[i + 1], path[min(i + 2, len(path) - 1)]
        fine += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (0, .25, .5, .75)]
    parts.append(tube(fine + [path[-1]], .0165, ENAMEL, 10))
    for s in SIDES:
        parts += [box((s * .300, -1.858, .432), (.040, .050, .116), ENAMEL, .014, 3, rot=(.10, 0, 0)), box((s * .300, -1.74, .424), (.034, .24, .066), TRIM, .006, 1)]


def interior(parts):
    first = len(parts)
    car.interior(parts)
    # No bench: a flat floor behind a low partition.
    for o in parts[first:]:
        if max(v.co.y for v in o.data.vertices) < -.55:
            parts.remove(o)
            bpy.data.objects.remove(o)
    parts += [box((0, -1.13, .535), (1.18, 1.02, .02), CABIN), box((0, -.615, .640), (1.16, .02, .24), CABIN)]


def postal(parts, skin):
    """The bird on both doors, and the initials on the left of the raised roof."""
    parts += both(badges.swift(badges.spot(skin, SIDE_R, (.150, .565), True), .270))
    parts.append(badges.word(badges.spot(skin, FROM_FRONT, (-.330, 1.585), True), "PTT", .042, BLUE, .125, slant=.3, z1=.0012))


def traffic(level, livery):
    if level == "far":
        stations = [REAR, -1.79, -1.72, -1.60, -1.40, -.42, -.33, -.27, -.236, .16, .30, .50, .55, .90, 1.36, 1.53, 1.62, FRONT]
    else:
        stations = [REAR, -1.75, -1.55, -.42, -.30, -.236, .20, .34, .54, 1.30, 1.54, FRONT]
    parts, hull = FAMILY.light(level, stations)
    right = light_nose(parts, hull, level, TRIM)
    for low, high, m in ((.587, .724, TAIL), (.724, .799, AMBER)) if level == "far" else ((.587, .799, TAIL),):
        right.append(decal(hull, FROM_BACK, box_of(.568, .650, low, high), m, .012))
    if livery:
        for part in badges.SWIFT[:1] if level == "tiny" else badges.SWIFT:
            right.append(decal(hull, SIDE_R, [(.150 + x * .270, .565 + y * .270) for x, y in part], BLUE, .008))
    parts += both(right)
    parts.append(decal(hull, SIDE_R, rounded(WINDOW, .045, 1), GLASS))
    parts += [bumper(True, level), box((0, -1.850, .470), (1.42, .034, .034), ENAMEL)]
    return parts + [box((0, 1.722, .352), (.470, .012, .092), TRIM), box(on(Skin(hull), FROM_BACK)(0, .722, .006), (.290, .010, .200), TRIM, rot=(-.085, 0, 0))]


def build(livery):
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin, TRIM, RIM)
    tail_end(parts, skin)
    if livery:
        postal(parts, skin)
    bumpers(parts, (True,))
    rear_bar(parts)
    interior(parts)
    parts += mirrors(2)
    return done(parts, panes, wheel())


def export(livery=False):
    car.PLATE_TEXT = "728 CPN 75" if livery else "614 CKB 75"
    run(Spec("renault4_ptt" if livery else "renault4_f4", AXLE, RADIUS, .135, TRACK, .178, lambda p: True, lift=.016, far_only=lambda level: traffic(level, livery), disc=RIM, far_glass=False),
        lambda: build(livery))


if __name__ == "__main__":
    export()
