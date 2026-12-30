"""Volvo 245 DL, the five-door estate of the 240 series, model year 1982. Run as in carkit.py.

Measured in nine photos of six cars at once. What makes the shape: a long upright box with a flat roof and an almost level belt; a long bonnet
with a flat, raised middle that runs on from the grille; upright lamps in one line with the grille, bent around the corners; arches with a wide
rolled lip; and a tail that leans in a straight line from the belt up to the roof, with tall lamps beside the tailgate.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from classic_wheels import mesh
from family import *

AXLE, TRACK, RADIUS = 1.32, (.685, .680), .315
FRONT, REAR = 2.165, -2.460
SEAT_AT = (.360, -.080, .480)
PLATE_TEXT = "3518 TA 75"
BOW_F, BOW_B = .185, .070   # how far both ends bend towards the middle, times the square of the distance from it

ROOF = Curve((-2.20, 1.420), (-2.16, 1.429), (-2.10, 1.437), (-1.80, 1.446), (-1.40, 1.452), (-1.00, 1.455), (-.50, 1.457), (-.12, 1.449), (.09, 1.437), (.20, 1.423), (.265, 1.408), (.297, 1.388), (.60, 1.10))
HOOD = Curve((.55, .975), (.70, .964), (.86, .955), (.99, .943), (1.10, .934), (1.24, .920), (1.40, .903), (1.60, .879), (1.80, .853), (1.95, .834), (2.05, .8245), (2.09, .8215), (2.122, .8175))
FALL = Curve((.70, .046), (.90, .041), (1.10, .035), (1.40, .027), (1.60, .022), (1.80, .018), (2.00, .015), (2.12, .012))   # how much lower the bonnet lies at its joint with the wing
RIDGE = Curve((.88, .370), (1.50, .345), (2.10, .306))   # where the flat middle of the bonnet ends
JOINT = .641
# The half width of the painted flank at the height of the rubbing strip.
WIDTH = Curve((-2.42, .7485), (-2.38, .7515), (-2.20, .765), (-1.80, .793), (-1.40, .813), (-1.00, .827), (-.60, .836), (-.25, .840), (.10, .841), (.40, .836), (.66, .827), (.90, .814), (1.10, .802), (1.30, .789), (1.50, .778), (1.70, .764), (1.88, .741), (1.95, .731), (2.02, .720))
STRIP = Curve((-2.40, .780), (-1.98, .790), (-1.50, .799), (-1.08, .804), (-.25, .804), (.665, .793), (.997, .787), (1.413, .7675), (1.663, .752), (1.878, .7365), (1.912, .7310), (2.02, .725))
BOTTOM = Curve((-2.46, .405), (-2.13, .401), (-2.013, .394), (-1.833, .367), (-1.688, .353), (-1.62, .245), (1.60, .245), (1.68, .330), (1.80, .345), (1.87, .385), (2.17, .400))
WIDE = Curve((-2.42, .712), (-2.33, .718), (-1.80, .727), (-1.00, .7315), (-.25, .7295), (.30, .728), (.57, .727), (.75, .726))   # the foot of the windows
FOOT = Curve((-2.42, .977), (-2.20, .972), (-1.00, .964), (.45, .963), (.54, .9615), (.62, .955), (.70, .945), (.80, .930), (.90, .916), (1.00, .905))
LEAN_F = Curve((.40, 0), (.58, 0), (.789, .039), (.830, .046))
LEAN_B = Curve((.40, .030), (.52, .008), (.60, .002), (.68, 0), (.88, .006), (.915, .014), (.995, .035), (1.104, .083), (1.204, .136), (1.314, .191), (1.396, .235), (1.43, .266), (1.46, .280))


def forward(s):
    return smooth(1.45, 2.00, s)


def aft(s):
    return smooth(-1.70, -2.30, s)


def upper(s):
    """How much of its rake the tail has taken on at a station: over a long way, or the skin would fold."""
    return smooth(-1.80, REAR, s)


def true(s):
    """Where the flank of a station lies along the car: both ends bend towards the middle."""
    return s - .56 * BOW_F * forward(s) + .55 * BOW_B * aft(s) - .020 * smooth(1.85, FRONT, s)


def turn(s):
    """The flank turns softly around the corners of nose and tail: how much narrower the last stations are."""
    a, b = min(max((s - 2.055) / (FRONT - 2.055), 0), 1), min(max((-2.385 - s) / (-2.385 - REAR), 0), 1)
    return .064 * (1 - math.sqrt(1 - a * a)) + .046 * (1 - math.sqrt(1 - b * b))


def wing(s):
    """0 beside the cabin, 1 along the bonnet, where the shoulder rolls over into the top."""
    return smooth(.36, 1.00, s)


def edge_z(y):
    """The height of the wing outside the bonnet."""
    return HOOD(y) - FALL(y) - .016


def plane(z):
    """How far the side windows lean in above their foot."""
    return .008 + (z - .968) * .325 - .006 * max(0, 1 - ((z - 1.17) / .20) ** 2)


def wall(s):
    return WIDTH(true(s)) - turn(s)


def w(inward):
    return lambda s: wall(s) - inward


def shoulder(below, inward, share, inward_f, far=None):
    """`inward` is meant for the middle of the car, where the shelf under the windows is 111 mm wide: towards the tail it gets narrow and has to
    keep its shape, or the lines cross. There it also reaches lower (`far`) and fades into the pillar. A line `below` the foot of the windows beside the cabin, and beside the bonnet at a share of the way from the strip up to the edge of the wing."""
    def height(s):
        y = true(s)
        under = below if far is None else below + (far - below) * smooth(-1.70, -2.40, s)
        return (FOOT(y) - under) * (1 - wing(s)) + (STRIP(y) + (edge_z(y) - STRIP(y)) * share) * wing(s)

    def half(s):
        a = wall(s) - inward / .111 * (WIDTH(true(s)) - WIDE(true(s))) if not callable(inward) else inward(s)
        return a * (1 - wing(s)) + (wall(s) - inward_f) * wing(s)
    return height, half


def foot_x(d):
    return lambda s: WIDE(true(s)) - turn(s) + d


def up(z, more=0.0):
    return Line(lambda s: z, lambda s: WIDE(true(s)) - turn(s) - plane(z) - more, 2)


low = lambda s: BOTTOM(true(s))
strip_z = lambda d: lambda s: STRIP(true(s)) + d
LINES = [Line(low, w(.058), 1), Line(lambda s: low(s) + .012, w(.050), 1, fine=True), Line(lambda s: max(low(s) + .040, .325), w(.043), 1), Line(lambda s: max(low(s) + .080, .430), w(.024), 2),
         Line(lambda s: max(low(s) + .13, .560), w(.009), 2), Line(lambda s: max(low(s) + .19, .680), w(.0015), 2), Line(strip_z(0), w(0), 2),
         Line(*shoulder(.099, .0085, .35, .0025, .112), 2), Line(*shoulder(.060, .0215, .62, .006, .081), 2), Line(*shoulder(.029, .046, .82, .012, .052), 2), Line(*shoulder(.008, .097, .95, .024, .022), 1, fine=True),
         Line(*shoulder(0, foot_x(.002), 1.15, .040), 1, True), Line(*shoulder(-.010, foot_x(-.0085), 1.30, .050), 1, fine=True), up(1.10), up(1.22), up(1.34), up(1.40), up(1.50, .030)]
LINES[-1].n = 1


class Screen(Windscreen):
    """The pillar keeps its straight edge, but only close to the screen: further down lies the door, which knows nothing of it."""

    def flank(self, x, y):
        straight, (_, _, zh, _, _), (_, _, zf, _, _) = super().flank(x, y), *self.lines[:2]
        if straight is x:
            return x
        z0 = zh + (zf - zh) * min(max((y - self.head) / (self.foot - self.head), 0), 1)
        return lambda z: x(z) + (straight(z) - x(z)) * smooth(z0 - .17, z0 - .04, z)


GLASS_AT = Screen((.607, .262, 1.345, .035, .043), (.718, .648, .968, .160, .020), (.645, .735, .921, .125, .035), ((.7345, .968), (.6165, 1.345)), .030, (.040, .045), reach=1.05, tight=.010)


def top(x, s):
    a = min(abs(x), .84)
    if s > .58:
        y = s - smooth(1.85, FRONT, s) * .042
        r = RIDGE(y)
        out = max(a - r, 0) / (JOINT - r)
        return HOOD(y) + .003 * min(a / r, 1) ** 2 - (FALL(y) + .003) * out ** 1.45
    y = s + .262 * upper(s)
    crown = float(np.interp(y, [-2.20, -2.0, .10, .28, .80], [.070, .080, .080, .060, .050]))
    return ROOF(y) - crown * a * a


def corner(s):
    f = smooth(.80, 1.10, s)
    nose = smooth(1.60, 2.05, s)
    return .090 * (1 - f) + (.052 - .020 * nose) * f, .044 * (1 - f) + (.036 - .012 * nose) * f


def warp(x, y, z):
    return x, y - forward(y) * BOW_F * x * x - smooth(1.85, FRONT, y) * LEAN_F(z) + aft(y) * BOW_B * x * x + upper(y) * LEAN_B(z), z


def across(s):
    """Columns of the top, some of them close to the ridge of the bonnet."""
    if s < .95:
        return [0, .06, .13, .21, .29, .36, .39, .48, .59, .72, .86, 1]
    half = wall(s) - .014 - corner(s)[0]
    r = min(max(1 - RIDGE(s) / half, .20), .60)
    return [0, r * .22, r * .45, r * .68, r - .06, r - .02, r + .02, r + .06, r + .16, .72, .86, 1]


arc = np.sin(np.linspace(0, math.pi / 2, 8))
STATIONS = [*(REAR + .105 * (1 - arc)), *np.linspace(-2.32, -1.80, 10), *np.linspace(-1.70, .12, 13), *np.linspace(.17, .29, 5), *np.linspace(.88, .98, 4), *np.linspace(1.05, 1.95, 12), *(FRONT - .170 * (1 - np.sin(np.linspace(0, math.pi / 2, 13))))]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .008, .010, screen=GLASS_AT)
COACH.valley = "flat"
COACH.cols = {None: 8, "far": 0, "tiny": 0}

ARCH_F = smooth_line([(1.671, .235), (1.664, .324), (1.660, .332), (1.651, .378), (1.639, .428), (1.619, .478), (1.593, .528), (1.550, .586), (1.491, .635), (1.424, .667), (1.357, .682), (1.290, .685), (1.215, .677), (1.158, .660), (1.100, .626), (1.051, .588), (1.018, .550), (.986, .496), (.945, .433), (.905, .368), (.876, .329), (.850, .235)], 2)
ARCH_B = smooth_line([(-.972, .235), (-.990, .348), (-.999, .389), (-1.016, .451), (-1.041, .501), (-1.075, .546), (-1.116, .583), (-1.166, .612), (-1.224, .632), (-1.291, .637), (-1.365, .632), (-1.423, .617), (-1.480, .587), (-1.530, .549), (-1.579, .499), (-1.620, .444), (-1.653, .398), (-1.682, .356), (-1.725, .235)], 2)
LIP_F = Curve((.85, .772), (.88, .778), (.93, .802), (1.00, .816), (1.10, .820), (1.30, .819), (1.43, .806), (1.53, .790), (1.60, .775), (1.67, .764))
LIP_B = Curve((-1.72, .785), (-1.68, .790), (-1.61, .815), (-1.53, .832), (-1.44, .841), (-1.30, .845), (-1.15, .844), (-1.05, .832), (-.99, .805), (-.97, .800))

FRONT_DOOR = [(.602, .945), (.631, .929), (.652, .897), (.658, .847), (.662, .791), (.660, .662), (.656, .552), (.650, .442), (.643, .330)]
MIDDLE = [(-.272, .958), (-.261, .942), (-.256, .893), (-.252, .816), (-.253, .744), (-.254, .601), (-.259, .469), (-.265, .339)]
REAR_DOOR = [(-1.032, .962), (-1.072, .942), (-1.082, .911), (-1.079, .804), (-1.078, .709), (-1.075, .672), (-1.060, .642), (-1.024, .605), (-.993, .568), (-.965, .505), (-.938, .430), (-.921, .345)]
FRAME_F = [(-.264, 1.358, .012), (-.14, 1.357, .1), (.007, 1.355, .1), (.125, 1.350, .05), (.199, 1.340, .03), (.236, 1.326, .02), (.272, 1.297, .05), (.338, 1.231, .1), (.410, 1.152, .1), (.496, 1.054, .1), (.569, .970, .008), (-.257, .970, .008)]
GLASS_F = [(-.230, 1.322, .012), (-.140, 1.322, .1), (.007, 1.318, .1), (.140, 1.311, .06), (.199, 1.299, .03), (.228, 1.280, .03), (.300, 1.198, .1), (.373, 1.114, .1), (.490, .985, .008), (-.194, .985, .008)]
FRAME_B = [(-.297, 1.361, .010), (-.929, 1.359, .020), (-1.027, .970, .010), (-.298, .970, .008)]
GLASS_B = [(-.335, 1.328, .012), (-.900, 1.319, .022), (-.985, .985, .010), (-.330, .985, .008)]
FRAME_Q = [(-.996, 1.364, .012), (-2.111, 1.350, .05), (-2.160, 1.339, .03), (-2.197, 1.308, .04), (-2.324, 1.012, .03), (-2.315, .987, .02), (-2.283, .977, .03), (-1.095, .974, .012)]
GLASS_Q = [(-1.020, 1.341, .010), (-2.103, 1.332, .05), (-2.153, 1.321, .03), (-2.184, 1.293, .04), (-2.292, 1.032, .03), (-2.284, 1.006, .02), (-2.262, .997, .02), (-1.114, .994, .010)]
GUTTER = [(.584, .969), (.494, 1.057), (.380, 1.175), (.283, 1.274), (.234, 1.327), (.184, 1.351), (.083, 1.364), (-.120, 1.375), (-.430, 1.382), (-1.040, 1.384), (-1.560, 1.380), (-1.970, 1.375), (-2.170, 1.367)]
BACKLIGHT = mirror_x([(0, 1.351, .5), (.25, 1.349, .3), (.461, 1.333, .050), (.520, 1.130, .3), (.541, .968, .045), (.25, .944, .3), (0, .942, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [GLASS_F, GLASS_B, GLASS_Q], GLASS_AT.outline(), BACKLIGHT, (-2.408, .66, .250, (-.930, .690)), .46, .325, (0, .030, .030), (None, None), .020, .045, lips=(None, None), rubber=(TIRE, TIRE))


def wider(path, d=.018):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


def flare(skin, path, half):
    """The wide rolled lip of a wheel arch: it stands out by the measured half width and runs out softly into the flank."""
    rows, pts = [], resample(path, .034, False)
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        row = []
        for u, k, back in ((0, 1, -.055), (0, 1, -.004), (.0015, 1, 0), (.006, .97, 0), (.013, .84, 0), (.022, .60, 0), (.032, .35, 0), (.043, .15, 0), (.055, .03, 0), (.068, -.03, 0)):
            hit, edge = SIDE_R.shoot(skin, p + out * max(u, .002)), SIDE_R.shoot(skin, p + out * .002)
            if hit and edge:
                rise = max(half(p.x) - edge[0].x, .004)
                row.append(hit[0] + Vector((rise * k + back, 0, 0)))
        if len(row) == 10:
            rows.append(row)
    return sheet(rows, PAINT, SIDE_R.d)


def band(skin, frame, outer, inner, material, d=.0020, step=.05):
    """A flat piece between two outlines on the skin, such as the black frame around a window."""
    out, ins = resample(outer, step), resample(inner, step)
    n, m = len(out), len(ins)
    vs, _, fs, *_ = delaunay_2d_cdt(out + ins, [(i, (i + 1) % n) for i in range(n)] + [(n + i, n + (i + 1) % m) for i in range(m)], [], 1, 1e-6)
    a, b = [tuple(p[:2]) for p in out], [tuple(p[:2]) for p in ins]
    fs = [f for f in fs if (lambda c: badges.within(a, c) and not badges.within(b, c))(sum((vs[i] for i in f), Vector((0, 0))) / len(f))]
    hits = [frame.shoot(skin, p) for p in vs]
    o = make("band", [h[0] + h[1] * d if h else Vector((0, 0, -9)) for h in hits], [list(f) for f in fs if all(hits[i] for i in f)], material)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.normal_update()
    if sum(f.normal.dot(frame.d) * f.calc_area() for f in bm.faces) > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def screen_frame(skin, frame, line, inset, width, clips):
    """The bright frame in the rubber of a screen, with a clip over the joints in the middle of its long sides."""
    ring = badges.grown([tuple(p[:2]) for p in line], -inset)
    out = [ribbon(skin, frame, ring, width, RIM, .0050, True, .030, .0030)]
    for z in clips:
        near = min(ring, key=lambda p: (abs(p[0]) > .05) * 9 + abs(p[1] - z))
        h = frame.shoot(skin, (0, near[1]))
        if h:
            out.append(badges.plate(badges.Place(h[0], h[1]), badges.slab_of(.030, width + .003), RIM, .004, .0100))
    return out


def coarse(line, r, grow=.0085, off=.004):
    """The opening behind a window: a little wider than the rounded line, under its rubber, and with as few points as that allows. The version for
    16 to 68 m moves the points of round corners and long curves by a centimetre, and paint stood in the glass."""
    ring = badges.grown([tuple(p[:2]) for p in rounded(line, r)], grow)
    ring = [Vector(p[:2]) for i, p in enumerate(ring) if (Vector(p[:2]) - Vector(ring[i - 1][:2])).length > 1e-4]

    def thin(part):
        a, b = part[0], part[-1]
        n = Vector((b.y - a.y, a.x - b.x)).normalized()
        k = max(range(len(part)), key=lambda i: abs((part[i] - a).dot(n)))
        return [a, b] if abs((part[k] - a).dot(n)) < off else thin(part[:k + 1])[:-1] + thin(part[k:])

    i = min(range(len(ring)), key=lambda j: ring[j].x + ring[j].y)
    ring = ring[i:] + ring[:i]
    j = max(range(len(ring)), key=lambda j: (ring[j] - ring[0]).length)
    return thin(ring[:j + 1])[:-1] + thin(ring[j:] + ring[:1])[:-1]


def shell(parts, panes):
    """As `Family.shell`, but the foot of the screen lies lower than the bonnet before it: rays from the front would lay its rubber and glass on the bonnet."""
    hull = COACH.hull()
    skin, screen = Skin(hull), behind(hull, lambda x: GLASS_AT.y(1, x) + .015)
    front, rear = rounded(CAR.screen, CAR.round_screen), rounded(CAR.backlight, CAR.round_screen)
    sides_ = [rounded(line, CAR.round_glass) for line in CAR.glass]
    # The screens come first: after the room they delete the whole body.
    cuts = [pocket(screen, FROM_FRONT, coarse(CAR.screen, CAR.round_screen), .20, TRIM, .09), pocket(skin, FROM_BACK, coarse(CAR.backlight, CAR.round_screen), .20, TRIM, .09), CAR.space(wider(ARCH_B))] + tub(wider(ARCH_F), CAR.inner) + tub(wider(ARCH_B), CAR.inner)
    for line in CAR.glass:
        cuts += hole(coarse(line, CAR.round_glass))
    cuts.append(pocket(skin, FROM_FRONT, rounded(box_of(-.290, .290, .594, .779), .004), .060, TIRE, .05))
    cuts.append(pocket(skin, FROM_BACK, rounded(RECESS, .040, 3), .030, PAINT, .04, draft=.024, lift=.004))
    for s in SIDES:
        cuts.append(pocket(skin, FROM_FRONT, [(s * x, z) for x, z in badges.grown(WINDOW, .003)][::s], .092, TRIM, .05))
    carve(hull, cuts, CAR.sill, under=-.9)
    parts.append(hull)
    right = [flare(skin, [p for p in a if p[1] > .325], half) for a, half in ((ARCH_F, LIP_F), (ARCH_B, LIP_B))]
    for line, frame in zip(sides_, (FRAME_F, FRAME_B, FRAME_Q)):
        g, seal = glaze(skin, SIDE_R, line, CAR.seal[0], rubber=TIRE)
        panes += both([g])
        right += seal + [band(skin, SIDE_R, rounded(frame, .02), badges.grown([tuple(p[:2]) for p in line], -.0035), TIRE)]
    for s, f, line, wide, inset, clips in ((screen, FROM_FRONT, front, CAR.seal[1], .003, (.99, 1.38)), (skin, FROM_BACK, rear, CAR.seal[2], .002, (.95, 1.34))):
        g, seal = glaze(s, f, line, wide, None, .12, rubber=TIRE)
        panes.append(g)
        parts += seal + screen_frame(s, f, line, inset, .0135, clips)
    parts += both(right)
    return skin, screen


def gap(skin, line, width=.0060, frame=FROM_TOP, proud=.0018, step=.015, off=.0006):
    """A joint across rounded metal: a little proud and in short steps, or it sinks into the facets. Where it runs straight on for `off` it needs
    no points: the version for 16 to 68 m keeps every point of an open strip."""
    hits = [h for h in (frame.shoot(skin, p) for p in resample(line, step, False)) if h]

    def thin(a, b):
        p, along = hits[a][0], (hits[b][0] - hits[a][0]).normalized()
        k = max(range(a, b + 1), key=lambda i: (hits[i][0] - p).cross(along).length)
        return [a, b] if (hits[k][0] - p).cross(along).length < off and (hits[b][0] - p).length < .25 else thin(a, k)[:-1] + thin(k, b) if a < k < b else thin(a, (a + b) // 2)[:-1] + thin((a + b) // 2, b)

    m = len(hits) // 2
    keep = [hits[i] for i in thin(0, m)[:-1] + thin(m, len(hits) - 1)]
    rows = []
    for i, (p, nor, _) in enumerate(keep):
        side = (keep[min(i + 1, len(keep) - 1)][0] - keep[max(i - 1, 0)][0]).cross(nor).normalized() * width / 2
        rows.append([p - side + nor * proud, p + side + nor * proud])
    return sheet(rows, TIRE, frame.d)


def handle(skin, y0, y1, z0, z1):
    """A black frame around a hollow, with a bright flap in its upper half."""
    at, nor = SIDE_R.shoot(skin, ((y0 + y1) / 2, (z0 + z1) / 2))[:2]
    place, w_, h = badges.Place(at, nor), y1 - y0, z1 - z0
    out = [badges.plate(place, [badges.slab_of(w_, h, .010), badges.slab_of(w_ - .015, h - .015, .005)], TIRE, -.004, .0055), badges.plate(place, badges.slab_of(w_ - .004, h - .004, .004), TIRE, -.003, .0012)]
    # The flap is a mirror that looks up a little: white under an open sky, dark grey beside other cars. Its upper edge is always bright.
    ends = (-w_ / 2 + .0095, 0, w_ / 2 - .0095)
    flap = sheet([[place(x, y, d) for y, d in ((.0160, .0055), (.0145, .0068), (.0020, .0078), (.0000, .0060), (-.0005, .001))] for x in ends], REFLECTOR, -nor)
    return out + [flap, sheet([[place(x, y, d) for y, d in ((.0178, .001), (.0176, .0056), (.0160, .0060))] for x in ends], RIM, -nor)]


def sides(skin):
    out = lines(skin, SIDE_R, FRONT_DOOR, MIDDLE, REAR_DOOR, [(.643, .331), (-.265, .337), (-.921, .345)])
    out.append(gap(skin, [(.598, .948), (.617, .938), (.631, .929), (.646, .908)], .0050, SIDE_R, .0040, .006))
    # The drip rail over the doors and down the pillar, with a cap where it ends at the tail.
    rail = eaves(COACH, smooth_line(GUTTER, 5), .010)
    out.append(ribbon(skin, SIDE_R, [p + Vector((-.002, -.0085)) for p in rail if p.y > 1.0], .008, TIRE, .0040, step=.05))
    out.append(ribbon(skin, SIDE_R, rail, .011, RIM, .0085, step=.030, crown=.004))
    end = [SIDE_R.shoot(skin, (y, z))[0] + Vector((d, 0, 0)) for y, z, d in ((-2.150, 1.366, .008), (-2.178, 1.368, .010), (-2.196, 1.384, .008), (-2.200, 1.398, .006))]
    out.append(tube(end, .0110, RIM, 6))
    # The post between the doors is black too.
    out.append(patch("post", skin, SIDE_R, [(-.250, 1.356), (-.312, 1.359), (-.312, .972), (-.250, .972)], TRIM, .0008, .05))
    out += [seam(skin, SIDE_R, [(-.281, 1.357), (-.279, 1.15), (-.274, .958)], .006, TIRE, n=0)]
    # Bright strips at the foot of the windows.
    for a, b, wide in (((.560, .9715), (-.256, .9715), .013), ((-.300, .9715), (-1.020, .9715), .013), ((-1.128, .9835), (-2.262, .9860), .015)):
        out.append(strip(skin, SIDE_R, [Vector(a).lerp(Vector(b), t) for t in np.linspace(0, 1, 14)], wide, .0065, RIM, .08))
    # The rubbing strip: black, with a bright line along its upper half, and small end caps at the joints.
    for a, b in ((1.909, .6665), (.6545, -.2475), (-.2595, -1.0745), (-1.0865, -2.392)):
        ys = np.linspace(a, b, max(4, round(abs(a - b) / .10)))
        ys[1], ys[-2] = a - .010, b + .010
        out.append(strip(skin, SIDE_R, [(y, STRIP(y) - .0045) for y in ys], .0190, .0105, TIRE, .10))
        out.append(strip(skin, SIDE_R, [(y, STRIP(y) + .0085) for y in ys[1:-1]], .0095, .0115, RIM, .10))
        for y in (a, b):
            at, nor = SIDE_R.shoot(skin, (y, STRIP(y)))[:2]
            out.append(box(at + nor * .0045, (.013, .012, .029), TIRE, .003, 1))
    out += handle(skin, -.206, -.063, .843, .900) + handle(skin, -1.029, -.891, .844, .901) + [lock(skin, -.191, .752, .0105, material=RIM)]
    # Mud flaps behind both wheels.
    for (y0, z0), (y1, z1), (x0, x1) in (((.888, .345), (.768, .125), (.545, .775)), ((-1.700, .372), (-1.775, .125), (.500, .735))):
        a = math.atan2(y0 - y1, z0 - z1)
        out.append(box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, .008, math.hypot(y0 - y1, z0 - z1)), TIRE, .003, 1, rot=(-a, 0, 0)))
    return out


def lid(skin, screen):
    """The bonnet: straight joints, and before the screen a row of slanted slots with the washer jets ahead of it."""
    side = [(.637, 2.052), (.640, 1.95), (.641, 1.60), (.643, 1.20), (.645, .90), (.645, .735)]
    out = both([gap(skin, side, .0065), gap(skin, [(.645, .735), (.668, .716), (.694, .688), (.716, .656)], .0050, proud=.0040, step=.006)])
    edge = lambda x: GLASS_AT.y(2, x)
    out.append(gap(skin, [(x, edge(x)) for x in np.linspace(-.645, .645, 31)], .0055))
    for x in np.linspace(-.365, .365, 40):
        out.append(ribbon(skin, FROM_TOP, [(x + .014 * t * t - .004, edge(x) + .010 + .044 * t) for t in (0, .35, .7, 1)], .0088, TIRE, .0014, step=.05))
    for x in (-.315, .315):
        at, nor, _ = FROM_TOP.shoot(skin, (x, .985))
        out.append(turned([(-.002, .0105), (.004, .0100), (.0085, .007), (.0095, 0)], 12, TRIM, at, nor))
    q = on(screen, FROM_FRONT)
    # Wipers that lie towards the right of the car, on a painted cowl.
    for foot, mid, blade in (((.209, .816), (.545, 1.046), ((.668, 1.012), (.545, 1.046), (.330, 1.036))), ((-.541, .757), (-.145, 1.046), ((.075, 1.036), (-.145, 1.046), (-.350, 1.024)))):
        at, nor, _ = FROM_TOP.shoot(skin, foot)
        top_, end = at + Vector((0, .002, .026)), q(*mid, .022)
        out += [turned([(-.004, .0165), (.006, .0155), (.010, .011), (.024, .010), (.030, .006), (.030, 0)], 12, TIRE, at, (0, .25, 1)), tube([top_ + Vector((-.012, 0, 0)), top_, top_.lerp(end, .30) + Vector((0, .004, .010)), end], .0060, TIRE, 6)]
        rubber = smooth_line([(*p, 0) for p in blade], 4)
        out += [tube([q(p.x, p.y, .010) for p in rubber], .0062, TIRE, 5), tube([q(p.x, p.y + .003, .019) for p in rubber[2:-2]], .0040, TIRE, 4)]
    return out


def nose(x, z, d=0.0):
    """A point on the even face of the car, which grille and headlamps belong to, d ahead of it."""
    return Vector((x, FRONT - BOW_F * x * x - LEAN_F(z) + d, z))


class Bend:
    """A drawing board bent around a corner of the car: (angle in degrees around an upright axis, height). 0 looks along the car, 90 sideways."""

    def __init__(self, x, y, side):
        self.x, self.y, self.side = x, y, side

    def of(self, p):
        return Vector((math.degrees(math.atan2(p[0] - self.x, self.side * (p[1] - self.y))), p[2]))

    def on(self, skin):
        def point(a, z, d=0.0):
            a = math.radians(a)
            v = Vector((math.sin(a), self.side * math.cos(a), 0))
            h = skin.hit(Vector((self.x, self.y, z)) + v * .5, -v)
            return h[0] + h[1] * d
        return point


CORNER_F, CORNER_B = Bend(.615, 1.900, 1), Bend(.655, -2.350, -1)


def lamp(point, left, right, low, high, material, ribs=24, lift=.006, dome=.005, relief=.00012, skirt=.010):
    """Pressed glass on a bent board, between two edges (angle over height) and two heights, with fine upright flutes: pairs of faces that differ
    by a few degrees only, so that one guesses them near by and nothing flickers from afar. On pale glass they are marked like lettering, which the version
    for 16 to 68 m leaves out, and smooth glass marked like an emblem lies right behind them: that version loses small things in grey or white.
    Coloured glass counts as a lamp and stays as it is; marked as lettering, it would be a badge that shines with the brakes."""
    us = np.linspace(.02, .98, 2 * ribs + 1)
    v0, v1 = low + (high - low) * .035, high - (high - low) * .035
    at = lambda u, z, d: point(left(z) + (right(z) - left(z)) * u, z, d)
    height = lambda u: lift + dome * (1 - abs(2 * u - 1) ** 3)
    look = -(at(.5, (low + high) / 2, .05) - at(.5, (low + high) / 2, 0))
    pale = material == CLEAR
    flutes = badges.marked(2 if pale else 0)(sheet)([[at(u, z, height(u) + relief * (1 if i % 2 else -1)) for z in (v0, v1)] for i, u in enumerate(us)], material, look)
    finish(flutes, 1.5)
    kept = badges.marked(1 if pale else 0)(sheet)
    smooth_ = us[::4]
    glass = [kept([[at(u, z, height(u) - .0007) for z in (v0, v1)] for u in smooth_], material, look)] if pale else []
    # The edge all around, down to the body.
    ring = [(u, v0, u, low) for u in smooth_] + [(us[-1], z, 1, z) for z in (v0, v1)] + [(u, v1, u, high) for u in smooth_[::-1]] + [(us[0], z, 0, z) for z in (v1, v0)]
    ring.append(ring[0])
    edge = kept([[at(u, z, height(u)), at(a, b, -skirt)] for u, z, a, b in ring], material, look)
    for o in (*glass, edge):
        finish(o, 40)
    return join("lens", [flutes, *glass, edge])


CLEAR = PRESSED
HEAD_X, HEAD_Z = (.3195, .6325), (.5905, .7765)
WINDOW = [(.3495, .6020), (.5790, .6020), (.5850, .7580), (.3495, .7580)]


def headlamp():
    """One glass for the whole lamp: a pale border with flutes so flat that one only guesses them, a small step, and far behind the clear window
    the bowl, whose corners are rounder, with the bulb in its middle. The fine moulded lines stand where the glass is."""
    (x0, x1), (z0, z1) = HEAD_X, HEAD_Z
    window = [Vector(p) for p in WINDOW]
    marks, xs = [x0, .3495, .5790, .5850, x1], [x0]
    for a, b in zip(marks, marks[1:]):
        n = 2 * max(1, round((b - a) / .0050))
        xs += [a + (b - a) * (k + 1) / n for k in range(n)]
    points, faces = [], []
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        d = [.0085 + .00011 * (1 if k % 2 else -1) for k in (i, i + 1)]
        inside_ = a > .3494 and b < .5851
        limits = [bounds(window, min(max(x, .34951), .58499)) for x in (a, b)] if inside_ else None
        for (la, ha), (lb, hb) in ([((z0, limits[0][0]), (z0, limits[1][0])), ((limits[0][1], z1), (limits[1][1], z1))] if inside_ else [((z0, z1), (z0, z1))]):
            faces.append([len(points) + k for k in range(4)])
            points += [nose(a, la, d[0]), nose(b, lb, d[1]), nose(b, hb, d[1]), nose(a, ha, d[0])]
    border = mesh(points, faces, [CLEAR] * len(faces))
    if sum(p.normal.y * p.area for p in border.data.polygons) < 0:
        border.data.flip_normals()
    bm = bmesh.new()
    bm.from_mesh(border.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(border.data)
    bm.free()
    finish(border, 1.5)
    border.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [2] * len(border.data.polygons))
    w0, w1 = .6020, .7580
    across_ = np.linspace(x0, x1, 7)
    grids = [[[(x, z) for z in zs] for x in across_] for zs in ((z0, w0), (w1, z1))] + [[[(x0, w0), (x0, w1)], [(.3495, w0), (.3495, w1)]], [[(.5790, w0), (.5850, w1)], [(x1, w0), (x1, w1)]]]
    plain = [badges.marked(1)(sheet)([[nose(*p, .0078) for p in row] for row in grid], CLEAR, (0, -1, 0)) for grid in grids]
    rim = [(x, z) for x, z in [(x, z0) for x in np.linspace(x0, x1, 9)] + [(x, z1) for x in np.linspace(x1, x0, 9)]]
    out = [border, *plain, sheet([[nose(x, z, .0085), nose(x + math.copysign(.0008, x - .476), z + math.copysign(.0008, z - .68), .0012)] for x, z in rim + rim[:1]], CLEAR, (0, -1, 0))]

    # Rings around the middle of the window, from its edge inwards.
    c = Vector((.4650, .6800))
    bowl = rounded([(.3535, .6055, .034), (.5720, .6055, .042), (.5765, .7540, .046), (.3535, .7540, .022)], .03, 6)
    angles = sorted([math.atan2(p.y - c.y, p.x - c.x) for p in window] + [math.pi * (k / 18 - 1) for k in range(36)])

    def ring(outline, d, share=1.0, inset=0.0):
        row = []
        for a in angles:
            e, best = Vector((math.cos(a), math.sin(a))), None
            for p, q in zip(outline, list(outline[1:]) + [outline[0]]):
                p, q = Vector(p[:2]) - c, Vector(q[:2]) - c
                k = e.x * (q - p).y - e.y * (q - p).x
                if abs(k) > 1e-12:
                    t, u = (p.x * (q - p).y - p.y * (q - p).x) / k, (p.x * e.y - p.y * e.x) / k
                    if t > 0 and -1e-6 <= u <= 1 + 1e-6:
                        best = t if best is None else min(best, t)
            at = c + e * (best * share - inset)
            row.append(nose(at.x, at.y, d))
        return row + row[:1]

    step = sheet([ring(window, .0085), ring(window, -.0030, 1, .0022)], CLEAR, (0, -1, 0))
    house = sheet([ring(window, -.0030, 1, .0022), ring(bowl, -.0170)], PRESSED, (0, -1, 0))
    dish = sheet([ring(bowl, -.0170 - .056 * (1 - r * r), r) for r in (1, .93, .84, .72, .55, .38, .24, .10)], LAMP, (0, -1, 0))
    finish(step, 30)
    finish(house, 30)
    finish(dish, 80)
    out += [step, house, dish, turned([(-.004, .0100), (.018, .0098), (.024, .0070), (.0260, 0)], 14, LAMP, nose(c.x, c.y, -.0725), (0, 1, .1))]
    # The lines, measured in the photo of one of them.
    for line in ([(.5560, .7540), (.5560, .7035), (.5455, .6405), (.4760, .6660), (.4180, .6660), (.3570, .6490)], [(.5560, .7035), (.4770, .7035)], [(.4770, .7500), (.4770, .6660)], [(.4400, .7500), (.4400, .6660)],
                 [(.3520, .6350), (.3660, .6240), (.3790, .6040)], [(.3520, .6220), (.3600, .6160), (.3680, .6040)]):
        for p, q in zip(line, line[1:]):
            p, q = Vector(p), Vector(q)
            side = Vector((p.y - q.y, q.x - p.x)).normalized() * .00055
            out.append(sheet([[nose(*(p.lerp(q, t) + side * s), .0070) for s in (-1, 1)] for t in (0, 1)], CLEAR, (0, -1, 0)))
    return out


def bounds(outline, x):
    """The lowest and the highest point of an outline at x."""
    zs = [p.y + (q.y - p.y) * (x - p.x) / (q.x - p.x) for p, q in zip(outline, outline[1:] + outline[:1]) if abs(q.x - p.x) > 1e-7 and min(p.x, q.x) - 1e-7 <= x <= max(p.x, q.x) + 1e-7]
    return min(zs), max(zs)


def face(parts, skin):
    board = CORNER_F.on(skin)
    a_of = lambda f, p: CORNER_F.of(f.shoot(skin, p)[0]).x
    # The dark gaps: under the lip of the bonnet, around the lamps, and behind them.
    right = [area(nose, box_of(*b), TIRE, .0012, *n) for b, n in (((.300, .640, .5830, .5980), (10, 1)), ((.300, .640, .7650, .7900), (10, 2)), ((.300, .335, .5980, .7650), (2, 5)), ((.600, .640, .5980, .7650), (2, 5)))]
    first = a_of(FROM_FRONT, (.6365, .68))
    heights = [.582, .600, .622, .673, .732, .771, .787]
    back = [a_of(SIDE_R, (y, z)) for y, z in zip((1.950, 1.936, 1.937, 1.944, 1.951, 1.961, 1.966), heights)]
    rear = Curve(*zip(heights, back))
    front = lambda z: first
    right.append(sheet([[board(a, z, .0012) for a in np.linspace(first - 1, rear(z) + 1.2, 12)] for z in (.5815, .60, .64, .68, .72, .76, .789)], TIRE, (-1, -1, 0)))
    right += [lamp(board, front, rear, .5865, .6735, AMBER), lamp(board, front, rear, .6750, .7705, CLEAR, lift=.0075)]
    # A bright strip over both lamps and down beside the grille.
    top_ = [nose(x, .7835 - .012 * (x - .31), .006) for x in np.linspace(.3125, .634, 14)]
    right.append(sheet([[p + Vector((0, d, h)) for h, d in ((-.0062, -.006), (-.0060, .0055), (-.0030, .0080), (.0030, .0080), (.0056, .0050), (.0058, -.006))] for p in top_], RIM, (0, -1, 0)))
    right.append(sheet([[nose(.3135 + u, z, d) for u, d in ((-.0050, 0), (-.0048, .0115), (-.0024, .0140), (.0024, .0140), (.0046, .0110), (.0048, 0))] for z in np.linspace(.590, .789, 8)], RIM, (0, -1, 0)))
    arc_ = [(a, .7785) for a in np.linspace(first + .3, rear(.779) - .5, 11)]
    right.append(sheet([[board(a, z + h, d) for h, d in ((-.0068, 0), (-.0064, .0095), (-.0030, .0120), (.0030, .0115), (.0058, .0080), (.0062, 0))] for a, z in arc_], RIM, (-1, -1, 0)))
    parts += both(right) + both(headlamp())
    # Under the lip of the bonnet.
    parts.append(sheet([[nose(x, .7860, .0013), nose(x, .8045 - .033 * x * x, .0013)] for x in np.linspace(-.637, .637, 33)], TIRE, (0, -1, 0)))
    # The plugs where dearer models have the wipers of their headlamps.
    for s in SIDES:
        parts.append(turned([(-.002, .0085), (.010, .0080), (.014, .0050), (.0145, 0)], 10, TIRE, nose(s * .330, .5735, 0), (0, 1, .1)))
    grille(parts)


def grille(parts):
    """Twelve by seven dark fields in a bright frame, and across them the slanted strip with the maker's sign."""
    x1, z0, z1 = .2905, .5930, .7800
    for z in np.linspace(z0, z1, 8)[1:-1]:
        parts.append(sheet([[nose(x, z + dz, d) for dz, d in ((-.0060, -.040), (-.0016, -.0035), (.0010, -.0030), (.0016, -.0060), (-.0030, -.040))] for x in np.linspace(-x1, x1, 13)], PLASTIC, (0, -1, 0)))
    for x in np.linspace(-x1, x1, 13)[1:-1]:
        parts.append(sheet([[nose(x + dx, z, d) for dx, d in ((-.0012, -.040), (-.0013, -.0050), (.0013, -.0050), (.0012, -.040))] for z in (z0, (z0 + z1) / 2, z1)], PLASTIC, (0, -1, 0)))
    # The frame: a rounded bar along the top and the sides, a sloping shelf at the bottom.
    ring = rounded([(-.2965, .5840), (.2965, .5840), (.3040, .7890), (-.3040, .7890)], .010, 4)
    ring = resample([tuple(p) for p in ring], .05)
    rows = []
    for d, h in ((0, -.012), (.0004, .0080), (.0028, .0110), (.0080, .0110), (.0108, .0080), (.0116, -.010)):
        rows.append([nose(x, z, h) for x, z in badges.grown([tuple(p) for p in ring], -d)])
    rows = [r + r[:1] for r in rows]
    frame = sheet(rows, RIM, (0, -1, 0))
    finish(frame, 40)
    parts.append(frame)
    a, b = Vector((.1330, .5930)), Vector((-.1375, .7805))
    along = (b - a).normalized()
    across_ = Vector((-along.y, along.x))
    for off, wide in ((.0074, .0088), (-.0074, .0088)):
        rows = []
        for t in np.linspace(0, 1, 9):
            mid = a.lerp(b, t) + across_ * off
            rows.append([nose(*(mid + across_ * u), d) for u, d in ((-wide / 2, -.006), (-wide / 2, .0050), (-wide * .22, .0072), (wide * .22, .0072), (wide / 2, .0050), (wide / 2, -.006))])
        parts.append(sheet(rows, RIM, (0, -1, 0)))
    parts.append(sheet([[nose(*(a.lerp(b, t) + across_ * u), .0025) for u in (-.004, .004)] for t in np.linspace(0, 1, 9)], TIRE, (0, -1, 0)))
    at = nose(0, .6915, .0125)
    parts += badges.iron_mark(badges.Place(at, (0, 1, .19)), .076)


def tail_at(x, z, d=0.0):
    """A point on the tail, d behind it."""
    return Vector((x, REAR + BOW_B * x * x + LEAN_B(z) - d, z))


RECESS = [(-.303, .668), (.303, .668), (.303, .874), (-.303, .874)]
GATE = [(.541, 1.386), (.594, 1.184), (.621, 1.059), (.637, .977), (.6385, .900), (.627, .800), (.611, .705), (.600, .650), (.588, .612), (.566, .588), (.535, .578), (.45, .576), (0, .575)]


def tail(parts, skin):
    board = CORNER_B.on(skin)
    a_of = lambda f, p: CORNER_B.of(f.shoot(skin, p)[0]).x
    heights = (.570, .590, .69, .80, .895, .915)
    inner = Curve(*[(z, a_of(FROM_BACK, (x, z))) for z, x in zip(heights, (.609, .614, .632, .653, .671, .674))])
    outer = Curve(*[(z, a_of(SIDE_R, (y, z))) for z, y in zip(heights, (-2.408, -2.404, -2.400, -2.398, -2.398, -2.400))])
    right = [sheet([[board(inner(z) + (outer(z) - inner(z)) * t + (4 * t - 2), z, .0014) for t in np.linspace(0, 1, 12)] for z in (.579, .60, .66, .73, .80, .87, .905)], TIRE, (-1, 1, 0))]
    # The white one must not shine with the others, so it is no LAMP.
    right += [lamp(board, inner, outer, low, high, material, 16, .010, .004) for low, high, material in ((.8095, .9005, TAIL), (.7555, .8080, CLEAR), (.6915, .7540, AMBER), (.5840, .6900, TAIL))]
    # The reflector in the lower lamp.
    right.append(sheet([[board(inner(z) + (outer(z) - inner(z)) * t, z, .0142 + .0020 * smooth(0, .3, t)) for t in np.linspace(.06, .62, 6)] for z in (.594, .615, .636)], RED, (-1, 1, 0)))
    parts += both(right)
    parts += both([gap(skin, smooth_line(GATE, 4), .0070, FROM_BACK)])
    # The hinges on the roof, and the rubber stop beside the tailgate.
    for s in SIDES:
        at, nor, _ = FROM_TOP.shoot(skin, (s * .505, -2.128))
        parts += [box(at + nor * .006 + Vector((0, .040, .001)), (.046, .076, .020), RIM, .007, 2, rot=(-.03, 0, 0)), box(at + nor * .005 + Vector((0, -.040, -.004)), (.040, .082, .018), RIM, .007, 2, rot=(.10, 0, 0))]
    at, nor, _ = FROM_BACK.shoot(skin, (.592, 1.290))
    parts.append(turned([(-.004, .0125), (.010, .0110), (.014, .007), (.015, 0)], 12, TIRE, at, nor))
    # The hollow for the plate, with two lamps under its upper edge.
    parts += number_plate(tail_at(0, .755, -.012), True, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    for s in SIDES:
        parts += [box(tail_at(s * .114, .8640, -.010), (.066, .036, .017), TIRE, .004, 1), box(tail_at(s * .114, .8560, -.008), (.046, .020, .006), PLATE, .002, 1)]
    # The grip with the latch below it, and the lock.
    grip = [(-.166, .010), (-.160, .017), (-.12, .0215), (-.045, .023), (-.030, .027), (.030, .027), (.045, .023), (.12, .0215), (.160, .017), (.166, .010)]
    parts.append(sheet([[tail_at(x, .6640 + h * (1.25 if abs(x) < .04 else 1) + (.004 if abs(x) < .04 else 0), dd) for h, dd in ((-.0085, .002), (-.0085, d - .004), (-.0050, d), (.0050, d), (.0085, d - .005), (.0085, .002))] for x, d in grip], CHROME, (0, 1, 0)))
    parts += [box(tail_at(0, .6420, .006), (.040, .020, .016), TIRE, .003, 1), box(tail_at(0, .6360, .015), (.030, .010, .009), RIM, .002, 1)]
    parts += [lock(skin, .192, .6420, .0165, FROM_BACK, RIM), turned([(.003, .0060), (.0065, .0055), (.0065, 0)], 10, TRIM, tail_at(.192, .6420, .002), (0, -1, 0))]
    # One wiper, lying along the foot of the window to the car's left.
    p = lambda x, z, d: FROM_BACK.shoot(skin, (x, z))[0] + Vector((0, -d, d * .4)) if FROM_BACK.shoot(skin, (x, z)) else tail_at(x, z, d)
    at, nor, _ = FROM_BACK.shoot(skin, (0, .9060))
    parts += [turned([(-.004, .0165), (.008, .0155), (.014, .010), (.024, .009), (.025, 0)], 12, TIRE, at, nor), tube([p(.010, .904, .026), p(0, .906, .028), p(-.11, .928, .026), p(-.245, .960, .020)], .0060, TIRE, 6),
              tube([p(x, z, .016) for x, z in ((-.450, .980), (-.34, .974), (-.245, .967), (-.13, .961), (-.040, .959))], .0062, TIRE, 5)]
    # The dark strip under the window, and the names.
    low_ = [p for p in badges.grown([tuple(p) for p in rounded(BACKLIGHT, .05)], .0180)]
    k = max(range(len(low_)), key=lambda i: low_[i][1])
    foot = [p for p in low_[k:] + low_[:k] if p[1] < 1.030]
    parts.append(ribbon(skin, FROM_BACK, foot, .013, TIRE, .0011, step=.03))
    parts += badges.volvo_name(badges.spot(skin, FROM_BACK, (-.445, .6660), True, out=(0, -1, 0)), .203, .172)
    parts += badges.volvo_245(badges.spot(skin, FROM_BACK, (.4150, .6550), True, out=(0, -1, 0)), .200)


BEAM_F = [(.7605, 1.735), (.7690, 1.790), (.7725, 1.880), (.7705, 1.980), (.7620, 2.060), (.7420, 2.120), (.7060, 2.165), (.640, 2.198), (.480, 2.213), (.260, 2.226), (0, 2.232)]
BEAM_B = [(.7980, -2.085), (.8040, -2.150), (.8060, -2.260), (.8020, -2.360), (.7850, -2.430), (.7480, -2.475), (.690, -2.500), (.560, -2.513), (.330, -2.529), (0, -2.535)]


def inside(line):
    """The second path of a bumper: at the ends it lies close to the wing, at the front a hand further in."""
    out = []
    for p in line:
        side = min(1, abs(p.x) / .70)
        t = smooth(1.98, 2.18, abs(p.y)) if p.y > 0 else smooth(2.30, 2.49, abs(p.y))
        out.append(Vector((p.x - math.copysign(INNER * side * (.26 + .30 * t * (1 - t) * 4), p.x), p.y - math.copysign(INNER * (.10 + .90 * t), p.y))))
    return out


# Heights and depths of the section: a step on top, a beam with a shallow groove and a ridge in it, and an edge drawn in at the bottom.
BEAM = [(.388, .100), (.390, .050), (.404, .020), (.4110, .0085), (.4150, .0100), (.4178, .0045), (.4500, 0), (.4758, 0), (.4776, .0038), (.4790, -.0008), (.4820, -.0008), (.4834, .0038), (.4852, 0), (.4975, .0010), (.5005, .0055), (.5040, .0025), (.5125, .0090), (.5230, .100)]
STEP_TOP = [(.515, .100), (.515, .0480), (.5570, .0520), (.5650, .0580), (.5675, .0680), (.5680, .110)]


def bumper(front, level=None):
    half = BEAM_F if front else BEAM_B
    high = 0 if front else .004
    if level:
        half = [half[i] for i in ((0, 3, 5, 7, 10) if level == "far" else (0, 4, 7, 10))] if front else [half[i] for i in ((0, 2, 4, 6, 9) if level == "far" else (0, 3, 6, 9))]
        line = plan(half, 0)
        return [wrap(line, [(.392, .08), (.412, .004), (.508, .002), (.516, .014), (.564, .074), (.566, .12)], TIRE, inner=inside(line))]
    line = plan(half, 2)
    within_ = inside(line)
    k = 1 if front else .80   # the rear one lies closer to the body
    # Marked like an emblem at the front, or the version for 16 to 68 m lets the paint through the step and bends the corners.
    skin = badges.marked(1 if front else 0)(wrap)
    out = [skin(line, [(z + high, d) for z, d in BEAM], TIRE, inner=within_), skin(line, [(z + high, d * k) for z, d in STEP_TOP], TIRE, inner=within_)]
    end = -BEAM_B[0][1] if not front else BEAM_F[0][1]
    for o in out:
        for v in o.data.vertices:
            t = max(0, 1 - (abs(v.co.y) - end) / .09) if abs(v.co.x) > .60 and abs(v.co.y) < end + .09 else 0
            v.co.y += math.copysign(t * .32 * max(0, .53 - v.co.z), v.co.y)
        finish(o, 32)
    # The joints of the caps in the step.
    for s in SIDES:
        i = min((i for i, p in enumerate(line) if p.x * s > 0), key=lambda i: abs(abs(line[i].x) - .640))
        p, q, along = line[i], (within_[i] - line[i]) / INNER, (line[i + 1] - line[i - 1]).normalized()
        out.append(sheet([[Vector((*(p + along * u + q * (d * k - h)), z + high)) for z, d in STEP_TOP[1:5]] for u, h in ((-.0035, 0), (-.0022, .0018), (.0022, .0018), (.0035, 0))], TIRE, (0, -1 if front else 1, 0)))
    return out


def bumpers(parts):
    parts += bumper(True) + bumper(False)
    parts += number_plate(Vector((0, 2.250, .447)), False, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    parts.append(box((0, 2.232, .447), (.500, .024, .116), TIRE, .004, 1))
    # The apron below the front bumper, and the dark things under the car.
    path = plan([(.735, 1.800), (.742, 1.900), (.728, 2.000), (.680, 2.070), (.560, 2.105), (.300, 2.128), (0, 2.135)], 2)
    parts.append(sheet([[Vector((p.x * k, p.y - d, z)) for z, d, k in ((.420, .020, 1), (.385, .012, 1), (.330, .020, .995), (.302, .034, .985), (.300, .060, .97))] for p in path], TIRE, (0, -1, 0)))
    parts += [box((0, 1.78, .400), (1.20, .50, .060), TRIM, .012, 1), box((0, -2.28, .430), (1.30, .34, .060), TRIM, .012, 1)]
    for s in SIDES:
        parts.append(box((s * .480, -2.120, .365), (.400, .400, .150), TRIM, .050, 2))
    parts.append(box((0, -.35, .235), (.34, 2.2, .050), TRIM, .015, 1))
    parts.append(tube([(.330, -1.62, .330), (.350, -1.95, .325), (.385, -2.22, .315), (.410, -2.500, .290)], .0215, TIRE, 12))
    parts.append(turned([(-.004, .0190), (.0005, .0185), (-.030, .0170), (-.030, 0)], 12, TRIM, (.4102, -2.501, .2899), (.09, -1, -.09)))




def openings(x0, x1, inner, outer, count, material):
    """The band of a steel wheel with rounded openings that get wider outwards: each has a folded edge and darkness behind it."""
    rs = [inner, inner + .0115, inner + .0160, (inner + outer) / 2 + .004, outer - .0090, outer - .0035, outer]
    half = {1: 10.5, 2: 13.5, 3: 16.5, 4: 19.3, 5: 18.0}
    verts, faces, ms = [], [], []
    sector = 360 / count
    cols = 9   # steps across a sector: a rib of two, an opening of six, and half a rib again
    ids = {}

    def deep(r):
        return x0 + (x1 - x0) * (r - inner) / (outer - inner)

    for s in range(count):
        for j, r in enumerate(rs):
            h = half.get(j, 17.5)
            angles = [-sector / 2, -(h + sector / 2) / 2, -h, -h * .5, 0, h * .5, h, (h + sector / 2) / 2]
            for i, a in enumerate(angles):
                ids[(s * 8 + i, j)] = len(verts)
                verts.append(polar(deep(r), r, math.radians(a + s * sector)))
    n = count * 8
    for i in range(n):
        for j in range(len(rs) - 1):
            if i % 8 in (2, 3, 4, 5) and 1 <= j < 5:
                continue
            faces.append((ids[(i, j)], ids[((i + 1) % n, j)], ids[((i + 1) % n, j + 1)], ids[(i, j + 1)]))
            ms.append(material)
    for s in range(count):
        ring_ = [(s * 8 + i, 1) for i in (2, 3, 4, 5, 6)] + [(s * 8 + 6, j) for j in (2, 3, 4)] + [(s * 8 + i, 5) for i in (6, 5, 4, 3, 2)] + [(s * 8 + 2, j) for j in (4, 3, 2)]
        top_ = [ids[(i % n, j)] for i, j in ring_]
        base = len(verts)
        verts += [(verts[k][0] - .014, verts[k][1], verts[k][2]) for k in top_]
        m = len(top_)
        for k in range(m):
            faces.append((top_[k], top_[(k + 1) % m], base + (k + 1) % m, base + k))
            ms.append(TRIM)
        faces.append(tuple(range(base, base + m)))
        ms.append(TIRE)
    o = mesh(verts, faces, ms)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for f in bm.faces:
        if f.normal.x < -.3:
            f.normal_flip()
    bm.to_mesh(o.data)
    bm.free()
    return o


def wheel():
    """The steel wheel of the DL: five openings around a broad satin hubcap with stepped rings and the maker's mark in its middle."""
    t = .088
    tire = [(.062, .192), (.076, .206), (t, .232), (.0865, .258), (.078, .286), (.066, .303), (.052, .3125), (.032, RADIUS), (.029, .309), (.022, .309), (.019, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 24),
             spin([(.0545, 0, None), (.0545, .0355, TRIM), (.0580, .0372, CHROME), (.0590, .0420, CHROME), (.0550, .0490, CHROME), (.0545, .0700, RIM), (.0568, .0730, RIM), (.0565, .0960, RIM), (.0535, .1030, CHROME), (.0440, .1075, RIM), (.034, .1080, TRIM)], 30),
             openings(.036, .030, .1075, .1560, 5, STEEL),
             spin([(.030, .1555, None), (.0285, .1590, TRIM), (.0320, .1625, TRIM), (.0400, .1650, STEEL), (.0520, .1680, STEEL), (.0640, .1740, STEEL), (.0770, .1870, STEEL), (.0790, .1935, STEEL), (.0740, .1960, STEEL), (-.066, .188, TRIM), (-.066, 0, TRIM)], 32)]
    for o in parts:
        finish(o, 34)
        o.data.transform(Matrix.Rotation(.07, 4, "X"))   # or the baked shade gets a dark line where the rings are closed
    return join("wheel", parts + badges.volvo_hub(badges.Place((.0546, 0, 0), (1, 0, 0)), .0335))


def interior(parts):
    """As `cabin`, but with the fixed headrests of this car, which one can see through, and a load bay behind the bench."""
    before = len(parts)
    x, y, z = SEAT_AT
    cabin(parts, SEAT_AT, [.12, math.pi - .12, -.95, math.pi + .95], .330, .905, .655)
    CAR.beside_wheels(parts, wider(ARCH_B))
    # `seats` puts a cushion on two rods on top of each back: number 2 to 4 of the five parts of a seat.
    for k in (9, 8, 7, 4, 3, 2):
        bpy.data.objects.remove(parts.pop(before + k))
    for u in (-x, x):
        low, high = Vector((u, y - .312, z + .455)), Vector((u, y - .352, z + .700))
        at = lambda dx, t, d=0.0: low.lerp(high, t) + Vector((dx, d, 0))
        for s in SIDES:
            parts.append(tube([at(s * .105, -.05), at(s * .118, .25), at(s * .116, .80), at(s * .100, .97)], .021, SEAT, 7))
        parts += [tube([at(-.105, t), at(0, t, .008), at(.105, t)], r, SEAT, 7) for t, r in ((.22, .019), (.57, .022), (.95, .026))]
    # The back of the bench and the floor of the load bay.
    parts += [box((0, -1.088, .770), (1.262, .022, .340), CABIN, .008, 1, rot=(.239, 0, 0)), box((0, -1.72, .696), (.900, 1.20, .012), CABIN, 0)]
    parts += looking_glass(.175, 1.268, (0, 1.350))
    # Sun visors, 1.5 cm lower than they really hang: from 16 m on they came through the roof.
    for s in SIDES:
        parts.append(box((s * .315, .215, 1.338), (.400, .135, .014), PLATE, .005, 1, rot=(-.42, 0, 0)))


def traffic(level):
    far = level == "far"
    stations = [REAR, -2.42, -2.20, -1.20, .60, .95, 1.45, 1.90, 2.08, FRONT] if far else [REAR, -2.40, -1.90, .10, .95, 1.60, 2.06, FRONT]
    # The black frames of the windows count as glass out there, and the third window stays in the smallest version too: it makes the estate.
    front_ = [(-.264, 1.358), (.125, 1.350), (.236, 1.326), (.338, 1.231), (.569, .972), (-.257, .972)] if far else [(-.264, 1.358), (.220, 1.334), (.538, 1.000), (-.257, 1.000)]
    foot = .972 if far else 1.000   # above the shoulder: its flat facets take no glass
    windows = [front_, [(-.297, 1.361), (-.929, 1.359), (-1.020, foot), (-.298, foot)], [(-.996, 1.364), (-2.150, 1.345), (-2.314, max(foot, .998)), (-1.088, foot + .004)]]
    parts, hull = light(COACH, level, stations, CAR.arches, [], ((FROM_FRONT, CAR.screen), (FROM_BACK, CAR.backlight)), CAR.inner + .01, CAR.sill)
    parts += [decal(hull, FROM_FRONT, box_of(-.292, .292, .594, .779), TRIM, .004), decal(hull, FROM_FRONT, [(.120, .594), (.146, .594), (-.124, .779), (-.150, .779)], RIM, .008), decal(hull, FROM_FRONT, box_of(-.038, .038, .655, .729), RIM, .010),
              decal(hull, FROM_BACK, box_of(-.24, .24, .705, .805), TRIM, .004)]
    # The facets of the left side are not those of the right one mirrored, so each side gets patches of its own.
    for s, f in ((1, SIDE_R), (-1, SIDE_L)):
        flat = lambda frame, outline, material, d: parts.append(decal(hull, frame, [(p[0] * s, p[1]) for p in outline], material, d))
        for line in windows:
            parts.append(decal(hull, f, rounded(line, .02, 2 if far else 1), GLASS))
        for x0, x1, z0, z1, material in ((.316, .634, .589, .786, HEAD), (.638, .725, .586, .675, AMBER), (.638, .725, .675, .776, PRESSED)):
            flat(FROM_FRONT, box_of(x0, x1, z0, z1), material, .005)
        parts += [decal(hull, f, [(2.06, .586), (1.938, .586), (1.944, .675), (2.06, .675)], AMBER, .004), decal(hull, f, [(2.06, .675), (1.944, .675), (1.962, .776), (2.06, .776)], PRESSED, .004)]
        for z0, z1, material in ((.584, .691, TAIL), (.691, .755, AMBER), (.755, .809, PRESSED), (.809, .901, TAIL)):
            x0, x1 = .614 + (z0 - .587) * .19, .614 + (z1 - .587) * .19
            flat(FROM_BACK, [(x0, z0), (.727, z0), (.727, z1), (x1, z1)], material, .007 if z0 < .8 else .014)
            parts.append(decal(hull, f, [(-2.47, z0), (-2.402, z0), (-2.402, z1), (-2.47, z1)], material, .007 if z0 < .8 else .014))
        if far:
            parts += [decal(hull, f, [(-.262, 1.357), (-.262, .972), (-.299, .972), (-.299, 1.359)], TRIM, .010), decal(hull, f, [(y, STRIP(y) + d) for y, d in ((1.878, -.014), (.3, -.014), (-2.39, -.014), (-2.39, .014), (.3, .014), (1.878, .014))], TRIM, .004)]
    return [o for o in parts if o] + bumper(True, level) + bumper(False, level) + [box((0, 2.250, .447), (.47, .012, .100), TRIM)]


def build():
    parts, panes = [], []
    skin, screen = shell(parts, panes)
    parts += both(sides(skin)) + lid(skin, screen)
    # The tank's flap is on the right only.
    flap_ = rounded([(-1.833, .602), (-1.676, .602), (-1.676, .777), (-1.833, .777)], .022, 4)
    parts.append(gap(skin, flap_ + flap_[:1], .0045, SIDE_R))
    parts.append(patch("notch", skin, SIDE_R, [(-1.830 + .011 * math.sin(a), .690 + .024 * math.cos(a)) for a in np.linspace(0, math.pi, 9)], TRIM, .0012, .02))
    face(parts, skin)
    tail(parts, skin)
    bumpers(parts)
    interior(parts)
    for f, s in ((SIDE_R, 1), (SIDE_L, -1)):
        parts += badges.volvo_name(badges.spot(skin, f, (.759, .7305), True, out=(s, 0, 0)), .126, .172, z=.0035, edge=.0018)
    # Black mirrors on black triangles in the corners of the front windows.
    parts += door_mirror((.8110, .466, 1.0170), (.148, .052, .106), TIRE, None, turn=-.07, bevel=.015)
    parts += both([badges.plate(badges.spot(skin, SIDE_R, (.470, 1.010)), [(-.052, -.033), (.080, -.033), (.012, .050), (-.040, .050)], TIRE, -.004, .0060), tube([(.712, .492, 1.004), (.745, .490, 1.000), (.775, .485, 1.004)], .0170, TIRE, 8)])
    # Flat strips whose faces each have their own normals keep all their points in the version for 16 to 68 m.
    for o in parts:
        if len(o.data.polygons) > 3 and not any(p.use_smooth for p in o.data.polygons):
            finish(o, 40)
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("volvo245", AXLE, RADIUS, .176, TRACK, .190, lambda p: True, lift=.016, far_only=traffic, disc=STEEL, far_glass=False,
             # The hollow for the plate lights itself, and so do the bowls of the headlamps.
             bright=lambda p: .62 if abs(p.x) < .33 and p.y < -2.36 and .64 < p.z < .88 else .42 if .34 < abs(p.x) < .59 and p.y > 1.95 and .595 < p.z < .765 else 0), build)
