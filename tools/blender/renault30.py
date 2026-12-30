"""Renault 30 TX of 1983: the body of the Renault 20 (renault20.py) with four round headlamps, bright window frames, wide bumpers without overriders,
alloy wheels and a black lip on the hatch. Run as in carkit.py.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import renault20 as base
from renault20 import *

RADIUS, TRACK = .291, (.722, .719)
base.PLATE_TEXT = "7302 HB 75"
SILL_AT = .300                   # below this the sill is black


# --- Windows ---------------------------------------------------------------------------------

def pillar_plate(skin, a, b):
    """A bright plate between the frames of two windows, with the joint of the doors in its middle. a, b: two lines from below upwards."""
    at = on(skin, SIDE_R)
    rows = [[at(*Vector(p).lerp(Vector(q), t), .0022) for t in (0, .5, 1)] for p, q in zip(resample(a, .06, False), resample(b, .06, False))]
    o = sheet(rows, RIM, SIDE_R.d)
    finish(o, 40)
    return o


def frames(skin):
    """The bright frames of the side windows, right side."""
    at, out = on(skin, SIDE_R), []
    for line in WINDOWS:
        inner = [Vector(p) for p in rounded(line, .012, 4)]
        outer = [Vector(p) for p in badges.grown(inner, .0275)]
        rows = [[at(*a.lerp(b, t), d) for t, d in ((0, .0004), (.04, .0052), (.52, .0060), (.60, .0030))] for a, b in zip(outer, inner)]
        o = sheet(rows + rows[:1], RIM, SIDE_R.d)
        finish(o, 40)
        out.append(o)
    out.append(pillar_plate(skin, [(-.1645, .935), (-.200, 1.348)], [(-.1255, .935), (-.1540, 1.348)]))
    return out


# --- Nose ------------------------------------------------------------------------------------

LAMPS = [(.5020, .6865, .5550), (.6605, .6900, .7180)]      # x and z of each lamp, and where the skin says how far forward it stands
LAMP_R = .0700
GRILLE = .4270


def round_headlamp(at, r):
    """A lamp behind clear glass: a pale edge, a deep bowl that mirrors, the bulb, and a few lines of the glass. at: the middle of its edge."""
    x, y, z = at
    front = (0, 1, 0)
    n = 32
    out = [turned([(-.040, r + .0010), (-.0030, r + .0010), (-.0008, r + .0004), (.0012, r - .0016), (.0026, r - .0042), (.0010, r - .0058)], n, PRESSED, at, front),
           turned([(-.0480 + .0440 * (q / (r - .005)) ** 2, q) for q in ((r - .005) * k for k in (1, .92, .82, .70, .57, .43, .28, .14, 0))], n, LAMP, at, front),
           turned([(-.044, .0125), (-.026, .0120), (-.020, .0085), (-.018, 0)], 12, LAMP, at, front)]
    finish(out[1], 80)
    for k in range(-5, 6):
        u = k * .0110
        half = math.sqrt((r - .006) ** 2 - u * u)
        lo, hi = (-half, half) if k % 2 == 0 else (-half, -.10 * r - .06 * abs(u))
        grid = []
        for v in np.linspace(lo, hi, 5):
            d = .0030 + .0105 * (1 - (u * u + v * v) / (r * r))
            grid.append([Vector((x + u - .0006, y + d, z + v)), Vector((x + u + .0006, y + d, z + v))])
        out.append(badges.marked(2)(sheet)(grid, PRESSED, (0, -1, 0)))
    return out


def panel(skin, depths):
    """The satin panel around both lamps of a side, which steps back beside the outer one."""
    at = on(skin, FROM_FRONT)
    edge = [Vector(p) for p in resample(rounded([(GRILLE + .003, .6005, .004), (.4400, .6010, .3), (.7440, .6275, .022), (.7400, .7655, .036), (.4400, .7735, .3), (GRILLE + .003, .7735, .004)], .01, 5), .030, True)]
    rings = [[Vector((x + (LAMP_R + .0045) * math.cos(math.tau * i / 28), z + (LAMP_R + .0045) * math.sin(math.tau * i / 28))) for i in range(28)] for x, z, _ in LAMPS]

    def y(p):
        a, b = (d - .0080 for d in depths)
        k = smooth(.574, .606, p.x)
        return min(at(p.x, p.y, -.0045).y, a + (b - a) * k)
    inside = lambda q: all((q - Vector(c[:2])).length > LAMP_R + .0045 for c in LAMPS)
    more = [Vector((x, z)) for x in np.arange(.440, .738, .016) for z in np.arange(.606, .770, .013)]
    more = [q for q in more if inside(q) and min((q - p).length for r in [edge, *rings] for p in r) > .006 and limits(edge, q.x)[0] < q.y < limits(edge, q.x)[1]]
    pts, edges = [], []
    for r in [edge, *rings]:
        m = len(pts)
        pts += r
        edges += [(m + i, m + (i + 1) % len(r)) for i in range(len(r))]
    v, _, f, *_ = delaunay_2d_cdt(pts + more, edges, [], 1, 1e-6)
    f = [t for t in f if inside(sum((v[i] for i in t), Vector((0, 0))) / 3)]
    o = make("panel", [Vector((p.x, y(p), p.y)) for p in v], [list(t) for t in f], RIM)
    if sum(p.normal.y * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    finish(o, 60)
    out = [o]
    # Around each lamp a dark gap.
    for r, (x, z, _), d in zip(rings, LAMPS, depths):
        rows = [[Vector((p.x, y(p), p.y)), Vector((p.x, y(p) - .012, p.y)), Vector((x, 0, z)).lerp(Vector((p.x, 0, p.y)), .93) + Vector((0, y(p) - .013, 0))] for p in r]
        gap = sheet(rows + rows[:1], TIRE, (0, -1, 0))
        out.append(gap)
    return out


def nose(parts, skin):
    at = on(skin, FROM_FRONT)
    # The bright line around the whole face.
    whole = [Vector(p) for p in resample(rounded(FACE, .01, 6), .045, True)]
    parts.append(frame_of(at, whole, ((-.0010, .0002), (-.0002, .0032), (.0052, .0036), (.0066, .0008), (.0068, -.012)), RIM))
    depths = [at(probe, z, 0).y + .0010 for _, z, probe in LAMPS]
    right = panel(skin, depths)
    for (x, z, _), y in zip(LAMPS, depths):
        right += round_headlamp(Vector((x, y, z)), LAMP_R)
    bars = lambda x, z, d: Vector((x, 2.1440 + .150 * (z - EMBLEM) + d, z))
    parts += both(right)
    outline = [Vector(p) for p in resample(rounded(mirror_x([(0, .6060, .5), (GRILLE + .006, .6060, .006), (GRILLE + .006, .7690, .006), (0, .7690, .5)]), .006, 3), .12, True)]
    parts.append(frame_of(bars, outline, ((0, -.030), (0, .0030), (.0012, .0044), (.0072, .0044), (.0084, .0020), (.0086, -.020)), RIM))
    parts.append(sheet([[bars(x, z, -.024) for z in (.606, .769)] for x in (-GRILLE, 0, GRILLE)], TIRE, (0, -1, 0)))
    for z in np.linspace(.6235, .7515, 8):
        xs = (-GRILLE + .002, -.14, .14, GRILLE - .002)
        parts += [sheet([[bars(x, z + .0014, .0004), bars(x, z - .0014, .0004)] for x in xs], RIM, (0, -1, 0)), sheet([[bars(x, z + .0018, -.014), bars(x, z + .0014, .0004)] for x in xs], TRIM, (0, 0, -1)),
                  sheet([[bars(x, z - .0018, -.014), bars(x, z - .0014, .0004)] for x in xs], TRIM, (0, 0, 1))]
    place = badges.Place(bars(0, EMBLEM, .0014), (0, 1, -.15))
    parts += badges.lozenge(place, .092)
    parts += badges.label(badges.Place(bars(.305, .6510, .0010), (0, 1, -.15)), .108, .0205, "Injection", RIM, TRIM, .0150, .094, slant=.16, bold=.03)
    lower(parts, 2.2220, -.0150)
    *board, text = number_plate(Vector((0, 2.176, .352)), False, TRIM, PLATE, (.505, .104), label=base.PLATE_TEXT)
    parts += straps(parts, (0, 2.176, .352)) + board + badges.marked(2)(lambda: [text])()


# --- Bumpers ---------------------------------------------------------------------------------

SHIELD_F = [(.862, 1.700), (.864, 1.850), (.861, 1.950), (.853, 2.020), (.838, 2.080), (.810, 2.135), (.770, 2.178), (.720, 2.208), (.650, 2.228), (.550, 2.243), (.400, 2.257), (.200, 2.268), (0, 2.272)]
SHIELD_B = [(.868, -1.660), (.866, -1.770), (.863, -1.865), (.855, -1.945), (.838, -2.015), (.810, -2.070), (.770, -2.115), (.720, -2.150), (.650, -2.178), (.550, -2.205), (.400, -2.222), (.200, -2.232), (0, -2.235)]
# (height, how far inside the plan, material of the strip that begins here): a bright shelf, and below its lip a black face with five grooves.
SHIELD = [(.594, .110, CHROME), (.590, .066, CHROME), (.580, .034, CHROME), (.565, .0130, CHROME), (.553, .0062, CHROME), (.5440, .0060, TIRE), (.5425, .0012, TIRE), (.5330, 0, TIRE)]
for _z in (.5180, .5055, .4930, .4805, .4680):
    SHIELD += [(_z + .0026, 0, TIRE), (_z, .0028, TIRE), (_z - .0026, .0002, TIRE)]
SHIELD += [(.4560, .0012, TIRE), (.4470, .0090, TIRE), (.4430, .0300, TIRE), (.4430, .110, TIRE)]


def shield(half, front):
    line = plan(half, 3)
    end = abs(half[0][1])

    def drop(p):
        y = abs(p.y)
        return 0 if front else .017 * smooth(2.16, 1.98, y)

    def at(p, i, _):
        deeper = .012 * smooth(2.05, 2.26, abs(p.y)) if front else 0
        k = smooth(end, end + .030, abs(p.y)) if abs(p.x) > .5 else 1
        return [(z - drop(p) - deeper * smooth(.53, .45, z), d + (1 - k) * (.010 if d < .03 else 0)) for z, d, _ in SHIELD]
    far_in = [Vector((p.x * (1 - INNER / .87), p.y - math.copysign(INNER * smooth(abs(half[4][1]) - .06, abs(half[8][1]), abs(p.y)), p.y))) for p in line]
    o = wrap(line, at, TIRE, True, {k: CHROME for k, (_, _, m) in enumerate(SHIELD) if m == CHROME}, far_in)
    # Its ends follow the edge of the wheel arch.
    for v in o.data.vertices:
        k = smooth(end + .22, end, abs(v.co.y)) * (abs(v.co.x) > .5)
        v.co.y += k * (.517 * (.543 - v.co.z) if front else -.29 * (.526 - v.co.z))
    finish(o, 50)
    return o


def bumpers_tx(parts):
    parts += [shield(SHIELD_F, True), shield(SHIELD_B, False)]
    parts += plate_light(.5600)
    pipe = [Vector(p) for p in ((-.500, -1.700, .300), (-.555, -1.880, .335), (-.580, -1.950, .350), (-.582, -2.160, .350))]
    parts += [tube(smooth_line(pipe[:3], 3), .0240, STEEL, 12), tube(pipe[2:], .0255, RIM, 14), turned([(.0010, .0250), (.0014, .0225), (.0008, 0)], 14, TIRE, pipe[-1], (0, -1, 0))]


# --- Tail ------------------------------------------------------------------------------------

def lip_panel(skin):
    """The black lip between the rear window and the bright strip: it rises towards its lower edge and falls back steeply."""
    rows = []
    y0, y1 = -1.868, -2.052
    for t, d in ((0, .0005), (.03, .0060), (.45, .0105), (.78, .0190), (.90, .0215), (.95, .0190), (1, .0008)):
        y = y0 + (y1 - y0) * t
        half = .632 + .046 * t
        row = []
        for u in (-1, -.985, -.96, -.80, -.55, -.28, 0, .28, .55, .80, .96, .985, 1):
            hit = FROM_TOP.shoot(skin, (half * u, y))
            row.append(hit[0] + hit[1] * (d * (0 if abs(u) == 1 else .85 if abs(u) == .985 else 1) + .0004))
        rows.append(row)
    o = sheet(rows, TIRE, (0, 0, -1))
    finish(o, 35)
    return o


def rear_wiper(skin):
    at = lambda u, v, d: HATCH.shoot(skin, (u, v))[0] - HATCH.d * d
    foot = at(.134, -.0300, 0)
    out = [turned([(-.004, .0165), (.022, .0155), (.028, .0120), (.029, 0)], 12, TIRE, foot, -HATCH.d)]
    a, b = Vector((-.555, .052)), Vector((-.110, .060))
    m = a.lerp(b, .5)
    start, end = foot - HATCH.d * .022, at(m.x, m.y + DISH * 0, 0) - HATCH.d * .020
    rows, along = [], (end - start).normalized()
    side = along.cross(HATCH.d).normalized()
    for t, w, h in ((0, .0125, .008), (.12, .0115, .008), (.45, .0070, .006), (1, .0045, .004)):
        c = start.lerp(end, t) - HATCH.d * .010 * math.sin(math.pi * t)
        rows.append([c - side * w - HATCH.d * -h, c - side * w * .8 - HATCH.d * h, c + side * w * .8 - HATCH.d * h, c + side * w - HATCH.d * -h])
    out.append(sheet(rows, TIRE, HATCH.d))
    line = [a.lerp(b, t) for t in np.linspace(0, 1, 7)]
    return out + [tube([at(p.x, p.y, .006) for p in line], .0045, TIRE, 5), tube([at(p.x, p.y + .003, .014) for p in line[1:6]], .0050, TIRE, 5)]


# --- Wheel -----------------------------------------------------------------------------------

def alloy():
    """The alloy plate: a cross with broad arms, and on each arm four bright ribs around dark slots."""
    w, tip, foot = .0600, .1255, .0580
    ribs = [(-w, -.0450), (-.0230, -.0110), (.0110, .0230), (.0450, w)]
    comb, cross = [], []
    for k in range(4):
        a = math.tau * k / 4
        turn = lambda u, v: Vector((v * math.cos(a) - u * math.sin(a), v * math.sin(a) + u * math.cos(a)))
        # From one inner corner to the next, counterclockwise.
        line = [(-w, w)]
        for i, (u0, u1) in enumerate(ribs):
            line += [(u0, foot)] * (i > 0) + [(u0, tip), (u1, tip)] + [(u1, foot)] * (i < 3)
        comb += [turn(*p) for p in line]
        cross += [turn(*p) for p in ((-w, w), (-w, tip - .001), (w, tip - .001))]
    high = lambda p: .0560 - .55 * (p.x * p.x + p.y * p.y)
    out = []
    for line, up, down, top_, side in ((comb, 0, .0100, RIM, STEEL), (cross, .0088, .0300, STEEL, TRIM)):
        inner = [Vector(p) for p in badges.grown(line, -.0016)] if line is comb else line
        v, _, f, *_ = delaunay_2d_cdt(inner, [(i, (i + 1) % len(inner)) for i in range(len(inner))], [], 1, 1e-6)
        if len(v) != len(line):
            raise SystemExit("the plate of the wheel is not whole")
        n = len(line)
        vs = [Vector((high(p) - up, p.x, p.y)) for p in v] + [Vector((high(p) - up - (.0014 if line is comb else 0), p.x, p.y)) for p in line] + [Vector((high(p) - down, p.x, p.y)) for p in line]
        fs = [list(t) for t in f] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i] for i in range(n)]
        o = make("plate", vs, fs, top_)
        o.data.materials.append(mat(side))
        for i, p in enumerate(o.data.polygons):
            p.material_index = 1 if i >= len(f) + n else 0
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if sum(q.normal.x * q.calc_area() for q in bm.faces) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(o.data)
        bm.free()
        out.append(o)
    return out


TIRE_TX = [(.0640, .1945), (.0790, .1990), (.0860, .226), (.0815, .260), (.0650, .283), (.034, RADIUS), (.030, .285), (.024, RADIUS)]


def wheel_tx():
    parts = [tire(TIRE_TX), *alloy(), spin([(.0150, 0, None), (.0150, .1300, TIRE), (.0110, .1500, TIRE), (.0200, .1560, SLATE), (.0600, .1790, SLATE), (.0700, .1830, RIM), (.0755, .1865, RIM), (.0755, .1925, RIM), (.0700, .1960, RIM), (-.062, .186, TRIM), (-.062, 0, TRIM)], 28)]
    for k in range(4):
        a = math.tau * k / 4
        parts.append(turned([(-.008, .0088), (.0010, .0082), (.0022, .0050), (.0022, 0)], 6, RIM, polar(.0480, .0700, a), (1, 0, 0)))
    parts.append(turned([(-.004, .0310), (.0040, .0305), (.0058, .0280), (.0058, 0)], 8, TRIM, (.0560, 0, 0), (1, 0, 0)))
    place = badges.Place((.0620, 0, 0), (1, 0, 0))
    parts += [badges.plate(place, [[(.0130 * k, 0), (0, .0170 * k), (-.0130 * k, 0), (0, -.0170 * k)] for k in (1, .62)], RIM, 0, .0012)]
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


# --- All of it -------------------------------------------------------------------------------

base.LIGHT_TX = ((SHIELD_F, 0), (SHIELD_B, .010))


def build():
    parts, panes = [], []
    skin, screen = shell(parts, panes, openings(True), .0110, SILL_AT)
    parts += both(sides(skin, True) + frames(skin)) + lid(skin, screen) + mirror()
    # The door joints run on over the bright frames.
    parts += both([laid(skin, SIDE_R, [(-.1770, 1.348), (-.1450, .935)], .0045, TIRE, .0036), laid(skin, SIDE_R, [(-.8115, 1.350), (-.9635, .945)], .0045, TIRE, .0075)])
    parts.append(laid(skin, SIDE_R, FLAP + FLAP[:1], .0042, TIRE))
    nose(parts, skin)
    tail(parts, skin, True)
    parts += [lip_panel(skin), *rear_wiper(skin)]
    parts += badges.label(badges.spot(skin, FROM_BACK, (-.5550, .7890), True), .250, .0310, "RENAULT 30 TX", RIM, TRIM, .0180, .232, bold=.02)
    parts += badges.label(badges.spot(skin, FROM_BACK, (.6100, .7990), True), .118, .0300, "V6", RIM, TRIM, .0230, .044, slant=.10, bold=.05)
    parts += badges.label(badges.spot(skin, FROM_BACK, (.6100, .7755), True), .118, .0150, "Injection", RIM, TRIM, .0100, .070, slant=.14, bold=.02)
    bumpers_tx(parts)
    floor(parts)
    interior(parts)
    return done(parts, panes, wheel_tx())


if __name__ == "__main__":
    run(Spec("renault30", AXLE, RADIUS, .172, TRACK, .186, lambda p: True, lift=.016, far_only=lambda level: traffic(level, True), disc=STEEL), build)
