"""Jaguar Sovereign H.E. of 1984: the XJ6 (`xj6.py`) with the twelve-cylinder engine. Run as in carkit.py.

The body is the same to the last panel: cameras solved for eight photos of a car with this engine fit the points measured on the six-cylinder car to 1 to 3 pixels of 2048. What is its own: the
cast wheels full of round holes ("Pepperpot") with wider tyres, wipers on the outer headlamps, yellow fog lamps below the bumper, the gold foot under the shield, the names on the lid, and pale
leather with polished walnut along the doors.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xj6
from xj6 import *
from mathutils.geometry import tessellate_polygon

RADIUS, TIRE_W = .331, .215
LIME = 30       # the light green of the buses: as thin lines it turns the gold of an emblem into the lemon of a French fog lamp
xj6.RADIUS, xj6.TIRE_W, xj6.PLATE_TEXT, xj6.HIDE, xj6.COACHLINE, xj6.SLOT_EDGE = RADIUS, TIRE_W, "5127 YA 75", CREAM, CREAM, RIM
# This car has a shorter aerial, a flat bright disc with the tip of the mast in its middle.
xj6.AERIAL = ((TIRE, [(-.004, .0192), (.0034, .0190), (.0044, .0172)]), (CHROME, [(.0036, .0176), (.0056, .0172), (.0086, .0094), (.0100, .0078), (.0136, .0070), (.0146, .0050), (.0156, 0)]))


# --- names ---------------------------------------------------------------------------------------------------------------------------
def names(parts, skin):
    """Measured in the photo from straight behind: the model's name is as wide as the plate's recess is high, and the two letters below it are half as tall again."""
    at_ = lambda x, z: badges.Place(p_back(skin, x, z), (0, -1, 0))
    parts += xj6.maker(at_, -.3915, .7050, .0158)
    for text, x, z, high, wide in (("Sovereign", .3680, .7060, .0165, .130), ("H.E.", .3650, .6680, .0240, .074)):
        parts += outlined(at_(x, z), text, high, wide)


xj6.names = names


# --- nose ----------------------------------------------------------------------------------------------------------------------------
def crest(parts):
    """A small foot of three golden ribs below the block with the shield, as on the red car of 1984."""
    y = shell_y(.700)
    for k, (z, w) in enumerate(((.7065, .0190), (.7030, .0178), (.6995, .0164))):
        parts += badges.marked(1)(lambda: [box((0, y + .0050 - .001 * k, z), (2 * w, .0200, .0030), YELLOW)])()


def lamp_wipers(parts, skin):
    """A wiper for each outer headlamp. Its motor sits at the lower inner corner of the lamp, the arm reaches up and outwards across the lip, and the blade rests on the lower half of the glass."""
    x, z, _, g, y = LAMPS[0]
    glass = lambda a, b: y - .0255 + .017 * max(1 - ((a - x) ** 2 + (b - z) ** 2) / g ** 2, 0)
    foot, joint, ends_ = (.5572, .5257), (.6861, .5654), ((.7417, .6129), (.6280, .5233))
    on_skin = lambda a, b: FROM_FRONT.shoot(skin, (a, b))[0].y
    front = y + .0120
    out = [turned([(on_skin(*foot) - .010, .0165), (front - .0060, .0155), (front + .0030, .0125), (front + .0045, 0)], 10, TIRE, (foot[0], 0, foot[1]), (0, 1, 0)),
           turned([(on_skin(.5574, .5531) - .010, .0100), (on_skin(.5574, .5531) + .0080, .0090), (on_skin(.5574, .5531) + .0120, .0060), (on_skin(.5574, .5531) + .0125, 0)], 8, TIRE, (.5574, 0, .5531), (0, 1, 0))]
    rows, a, b = [], Vector((foot[0], front, foot[1])), Vector((joint[0], glass(*joint) + .0125, joint[1]))
    way = (b - a).normalized()
    up = Vector((-way.z, 0, way.x))
    for t, wide, thick in ((-.06, .0056, .0030), (0, .0070, .0038), (.34, .0058, .0034), (.36, .0042, .0028), (.90, .0032, .0024), (.92, .0054, .0032), (1.07, .0050, .0028)):
        m = a.lerp(b, t) + Vector((0, .0050 * math.sin(math.pi * min(max(t, 0), 1)), .0035 * math.sin(math.pi * min(max(t, 0), 1))))
        rows.append([m + up * u * wide + Vector((0, v * thick, 0)) for u, v in ((-1, -1), (-1, .4), (-.5, 1), (.5, 1), (1, .4), (1, -1))])
    arm = solid(make("arm", [v for r in rows for v in r], [[i * 6 + k, i * 6 + (k + 1) % 6, (i + 1) * 6 + (k + 1) % 6, (i + 1) * 6 + k] for i in range(len(rows) - 1) for k in range(6)] + [list(range(6)), list(range(len(rows) * 6 - 6, len(rows) * 6))], TIRE))
    finish(arm, 30)
    p, q = Vector(ends_[0]), Vector(ends_[1])
    blade = [p.lerp(q, t) for t in np.linspace(0, 1, 5)]
    at_ = lambda v, d: Vector((v.x, glass(v.x, v.y) + d, v.y))
    out += [tube([at_(v, .0025) for v in blade], .0026, TIRE, 4)]
    parts += both(out + badges.marked(1)(lambda: [arm, tube([at_(v, .0072) for v in blade[1:4]], .0030, TIRE, 4)])())


def fog_lamp():
    """An oblong lamp in a black housing that hangs under the bumper. In France its glass is yellow. It stays dark: it has a switch of its own.
    Seen from two photos at once it lies 2 cm behind the face of the bumper, with its upper edge tucked under the rubber."""
    x0, x1, z0, z1, y = .2850, .4320, .2900, .3680, 2.2200
    edge = [Vector(p) for p in rounded([(x0 + .004, z0), (x1 - .004, z0), (x1, (z0 + z1) / 2), (x1 - .004, z1), (x0 + .004, z1), (x0, (z0 + z1) / 2)], .014, 2)]
    grow = lambda d: [Vector(p) for p in badges.grown(edge, d)]
    at_ = lambda p, d: Vector((p.x, y + d, p.y))
    # How far forward the glass stands: it is bowed both ways and falls off at its rim.
    face = lambda u, z: .0045 * (1 - ((2 * z - z0 - z1) / (z1 - z0)) ** 2) + .0025 * (1 - ((2 * u - x0 - x1) / (x1 - x0)) ** 4) - .0035
    lines = [grow(-.006), grow(.0022), grow(.0022), grow(-.0008)]
    shell_ = sheet([[at_(a[i % len(edge)], d) for a, d in zip(lines, (-.065, -.030, -.0050, -.0036))] for i in range(len(edge) + 1)], TIRE, (0, -1, 0))
    finish(shell_, 30)
    back = make("back", [at_(p, -.065) for p in lines[0]], [list(range(len(edge)))], TIRE)
    if back.data.polygons[0].normal.y > 0:
        back.data.flip_normals()
    # The yellow glass with its upright flutes: with green between them it is lemon and not the gold of an emblem.
    inner = grow(-.0006)
    span = lambda u: between([tuple(p.yx) for p in inner], min(max(u, min(p.x for p in inner) + .0002), max(p.x for p in inner) - .0002))
    us = sorted({round(p.x, 4) for p in inner})
    us = [u for i, u in enumerate(us) if not i or u - us[i - 1] > .0008]
    us = us[:len(us) // 2] + [x0 + .05, x1 - .05] + us[len(us) // 2:]
    lens = sheet([[Vector((u, y + face(u, z), z)) for z in np.linspace(*span(u), 4)] for u in us], YELLOW, (0, -1, 0))
    finish(lens, 50)
    flutes = []
    for i, u in enumerate(np.linspace(x0 + .0055, x1 - .0055, 30)):
        a, b = span(u)
        flutes.append(sheet([[Vector((u + d, y + face(u, z) + .0009, z)) for d in (-.0008, .0008)] for z in np.linspace(a + .002, b - .002, 5)], LIME if i % 2 else PRESSED, (0, -1, 0)))
    return [shell_, back] + badges.marked(1)(lambda: [lens])() + badges.marked(6)(lambda: flutes)() + [box(((x0 + x1) / 2, y - .030, z1 + .008), (.030, .030, .030), TIRE)]


# --- cabin ---------------------------------------------------------------------------------------------------------------------------
def cappings(parts):
    """Polished walnut along the top of each door, with a thin bright line below it. The inner walls are where a ray from the middle of the car meets them."""
    walls, z = Skin(parts[0]), .8850
    for a, b in ((-.215, .440), (-1.100, -.305)):
        for s in SIDES:
            row = []
            for y in np.linspace(a, b, 4):
                h = walls.hit(Vector((0, y, z)), (s, 0, 0))
                row.append(abs(h[0].x) if h else None)
            xs = [x for x in row if x]
            if len(xs) < 4:
                raise RuntimeError(f"No inner wall beside the door from {a} to {b}: {row}")
            line = lambda d, h: [Vector((s * (x - d), y, z + h)) for x, y in zip(row, np.linspace(a, b, 4))]
            strip_ = sheet([line(d, h) for d, h in ((-.004, -.030), (.012, -.030), (.016, -.026), (.018, -.004), (.014, .018), (.008, .024), (-.004, .026))], WALNUT, (s, 0, 0))
            finish(strip_, 40)
            bright = sheet([line(d, h) for d, h in ((-.002, -.037), (.013, -.037), (.013, -.031), (-.002, -.031))], RIM, (s, 0, 0))
            parts += [dimmed(strip_, .70), bright]


# --- wheels --------------------------------------------------------------------------------------------------------------------------
def holes(face, row, n, turned_by, r, hole, borders, deep):
    """One ring of round holes in a plate: each has a field of its own, cut out of the plate at the angles in the middle between two holes, and a wall that runs into the dark.
    face(r): how far out the plate lies. row: its two radii. borders: how many pieces its inner and its outer edge have within a field."""
    verts, faces, materials = [], [], []
    half, k = math.pi / n, 8
    for i in range(n):
        a0 = turned_by + math.tau * i / n
        outline = [(row[0], a0 - half + 2 * half * j / borders[0]) for j in range(borders[0] + 1)] + [(row[1], a0 + half - 2 * half * j / borders[1]) for j in range(borders[1] + 1)]
        m = len(outline)
        mid = Vector((r * math.cos(a0), r * math.sin(a0)))
        circle_ = [mid + Vector((math.cos(a0 + math.tau * (j + .5) / k), math.sin(a0 + math.tau * (j + .5) / k))) * hole for j in range(k)]
        flat = [Vector((q * math.cos(a), q * math.sin(a), 0)) for q, a in outline] + [Vector((p.x, p.y, 0)) for p in circle_]
        s = len(verts)
        verts += [(face(p.length), p.x, p.y) for p in flat] + [(face(p.length) - deep, *(mid + (p.xy - mid) * .97)) for p in flat[m:]]
        for t in tessellate_polygon([flat[:m], flat[m:][::-1]]):
            # The second loop was handed over backwards: its numbers run the other way round.
            ids = [q if q < m else m + (k - 1 - (q - m)) for q in t]
            p, q, w = (flat[v] for v in ids)
            if (q - p).cross(w - p).z < 0:
                ids.reverse()
            faces.append(tuple(s + v for v in ids))
            materials.append(RIM)
        for j in range(k):
            a, b = s + m + j, s + m + (j + 1) % k
            faces.append((a, b, b + k, a + k))
            materials.append(STEEL)
    o = mesh(verts, faces, materials)
    for p in o.data.polygons:      # the walls look at the middle of their hole
        if p.index % (len(faces) // n) >= len(faces) // n - k:
            i = p.index // (len(faces) // n)
            a0 = turned_by + math.tau * i / n
            if p.normal.dot(Vector((0, r * math.cos(a0), r * math.sin(a0))) - Vector((0, *p.center.yz))) < 0:
                p.flip()
    return o


def wheel():
    """The cast wheel: a broad flat lip, a plate with two staggered rings of twenty holes each, and a raised hub with the five nuts in deep pockets around a black cap.
    The name promises more, but the photo from straight ahead shows forty."""
    w = TIRE_W / 2
    half = [(w * .78, LIP - .006), (w * .94, LIP + .007), (w, RADIUS * .775), (w * .975, RADIUS * .885), (w * .87, RADIUS * .965), (w * .71, RADIUS * .995), (0, RADIUS), (-w * .71, RADIUS * .995), (-w, RADIUS * .90), (-w * .86, LIP)]
    parts = [spin([(a, r, TIRE if i else None) for i, (a, r) in enumerate(half)], 28), spin([(-.084, LIP + .008, None), (-.084, 0, TRIM)], 24)]      # the disc behind it reaches into the tyre, or one could look past it
    parts.append(spin([(.0585, .1600, None), (.0620, .1735, RIM), (.0800, .1825, RIM), (.0868, .2005, RIM), (.0850, LIP + .0015, RIM)], 28))
    plate_ = lambda r: .0610 + .0110 * (.1605 - r) / (.1605 - .0810)
    parts += [holes(plate_, (.0790, .1307), 20, 0, .1180, .0115, (1, 2), .0150), holes(plate_, (.1307, .1605), 20, math.pi / 20, .1435, .0117, (2, 2), .0150)]
    parts.append(spin([(.0440, .0780, None), (.0440, .1630, TIRE)], 16))
    hub = solid(turned([(.0500, 0), (.0500, .0806), (.0745, .0806), (.0765, .0600), (.1065, .0435), (.1108, .0400), (.1108, 0)], 20, RIM, (0, 0, 0), (1, 0, 0)))
    at_ = lambda k: polar(0, .0603, math.tau * (k + .25) / 5)
    cut(hub, [solid(turned([(.0690, 0), (.0690, .0172), (.1300, .0172), (.1300, 0)], 10, STEEL, at_(k), (1, 0, 0))) for k in range(5)])
    bm = bmesh.new()
    bm.from_mesh(hub.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x < .0501 or f.calc_center_median().yz.length < .010], context="FACES")      # the back, and what lies under the cap
    bm.to_mesh(hub.data)
    bm.free()
    parts.append(hub)
    for k in range(5):
        nut = spin([(.0850, 0, None), (.0835, .0080, RIM), (.0690, .0100, RIM)], 6)
        nut.data.transform(Matrix.Translation(Vector(at_(k))))
        parts.append(nut)
    parts.append(spin([(.1118, 0, None), (.1116, .0190, TIRE), (.1138, .0205, TIRE), (.1138, .0238, TIRE), (.1095, .0258, TIRE)], 16))
    for o in parts:
        finish(o, 50)      # the walls of the holes are shaded round
    return join("wheel", parts + [faces_of(o, (1, 0, 0), .5) for o in growler(badges.Place((.1120, 0, 0), (1, 0, 0)), .0300, RIM)])


def light_of(p):
    """The wood along the doors lies in the dark of the baked light, but the sky shines on it through the windows."""
    return .58 if .60 < abs(p.x) < .80 and .84 < p.z < .92 and -1.12 < p.y < .46 else bright_at(p)


def build():
    parts, panes, skin = xj6.everything()
    crest(parts)
    lamp_wipers(parts, skin)
    parts += both(fog_lamp())
    cappings(parts)
    return done([o for o in parts if o], panes, wheel())


if __name__ == "__main__":
    run(Spec("xj12", AXLE, RADIUS, TIRE_W, TRACK, LIP, lambda p: True, lift=.016, far_only=traffic, far_glass=False, bright=light_of), build)
