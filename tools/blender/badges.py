"""Makers' emblems and model lettering, as on the real cars. Traced by eye from photos of the badges (docs/CREDITS.md).

A `Place` is a spot on the car seen by somebody looking at it: x to the right, y up, z out of the surface. Every emblem is drawn
on one, in metres, from flat outlines raised a few millimetres. `spot` finds a place on a finished skin and lets long
lettering follow its curve.
Pictures of all emblems side by side:  blender --background --python tools/blender/badges.py -- - --sheet out.png
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from functools import wraps
from carkit import *

FONT = os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "fonts", "Inter.woff2")
TAU = math.tau


class Place:
    def __init__(self, at, out, up=(0, 0, 1), skin=None):
        self.at, self.out = Vector(at), Vector(out).normalized()
        self.up = (Vector(up) - self.out * self.out.dot(Vector(up))).normalized()
        self.right, self.skin = self.up.cross(self.out), skin

    def __call__(self, x, y, z=0.0):
        p = self.at + self.right * x + self.up * y
        if self.skin:
            h = self.skin.hit(p + self.out * .05, -self.out)
            if h and h[2] < .10:
                p = h[0]
        return p + self.out * z

    def moved(self, x=0.0, y=0.0, z=0.0, turn=0.0):
        """Another place on the same plane, turned by `turn` against the clock."""
        up = self.up * math.cos(turn) - self.right * math.sin(turn)
        return Place(self(x, y, z), self.out, up, self.skin if not turn else None)


def spot(skin, frame, p, bend=False, lift=0.0, out=None):
    """The place where `p` on the drawing board `frame` lies on the skin. bend: what stands there follows the skin's curve.
    The way out is the middle of a few normals around the spot, or `out`."""
    at = frame.shoot(skin, p)[0]
    if out is None:
        out = Vector()
        for u, v in ((0, 0), (.02, 0), (-.02, 0), (0, .012), (0, -.012)):
            h = frame.shoot(skin, (p[0] + u, p[1] + v))
            if h:
                out += h[1]
    place = Place(at, out, skin=skin if bend else None)
    place.at = place.at + place.out * lift
    return place


# --- Outlines --------------------------------------------------------------------------------

def circle(r, n=32, x=0.0, y=0.0, ry=None):
    return [(x + r * math.cos(TAU * i / n), y + (ry or r) * math.sin(TAU * i / n)) for i in range(n)]


def slab_of(w, h, r=.0, n=3, x=0.0, y=0.0):
    """A rectangle around (x, y), its corners rounded by r."""
    c = [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
    return [tuple(p[:2]) for p in rounded(c, r, n)] if r else c


def scaled(outline, k, x=0.0, y=0.0):
    return [(px * k + x, py * k + y) for px, py in outline]


def flipped(outline):
    """An outline with its mirror image on the left of x = 0."""
    return list(outline) + [(-x, y) for x, y in reversed(outline) if x > 1e-6]


def turning(outline):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))


def within(outline, p):
    """Says if a point lies inside an outline."""
    hit = False
    for a, b in zip(outline, outline[1:] + outline[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]):
            hit = not hit
    return hit


def grown(outline, d):
    """The outline moved outwards by d (inwards if negative)."""
    k, n, out = (1 if turning(outline) > 0 else -1), len(outline), []
    for i in range(n):
        a, b, c = (Vector(outline[j % n]) for j in (i - 1, i, i + 1))
        e, f = (b - a).normalized(), (c - b).normalized()
        nor = Vector((e.y + f.y, -e.x - f.x)) * k
        if nor.length < 1e-6:
            nor = Vector((e.y, -e.x)) * k
        nor.normalize()
        out.append(tuple(b + nor * (d / max(abs(nor.dot(Vector((e.y, -e.x)))), .55))))
    return out


# --- Raised shapes ---------------------------------------------------------------------------

def raised(place, vs, fs, material, z0, z1, name="badge"):
    """Flat faces (2D points, any winding) lifted to z1, with walls down to z0 along their open edges."""
    faces, edges = [], {}
    for f in fs:
        f = list(f) if turning([vs[i] for i in f]) > 0 else list(reversed(f))
        faces.append(f)
        for a, b in zip(f, f[1:] + f[:1]):
            edges[(a, b)] = True
    n = len(vs)
    pts = [place(x, y, z1) for x, y in vs]
    if z1 - z0 > 1e-5:
        pts += [place(x, y, z0) for x, y in vs]
        faces += [[a, a + n, b + n, b] for a, b in edges if (b, a) not in edges]
    return finish_flat(make(name, pts, faces, material))


def finish_flat(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    finish(o, 20)
    return o


def plate(place, loops, material, z0=0.0, z1=.002):
    """A flat piece with one or more outlines; an outline inside another one is a hole. A single one follows the skin."""
    if isinstance(loops[0][0], (int, float)):
        loops = [loops]
    if place.skin and len(loops) == 1:
        v, f, _ = fill([Vector(p) for p in loops[0]], .012)
        return raised(place, [tuple(p) for p in v], f, material, z0, z1)
    edges, vs = [], []
    for loop in loops:
        n = len(vs)
        vs += [Vector(p[:2]) for p in loop]
        edges += [(n + i, n + (i + 1) % len(loop)) for i in range(len(loop))]
    v, _, f, *_ = delaunay_2d_cdt(vs, edges, [], 1, 1e-7)
    if len(loops) > 1:
        f = [t for t in f if sum(within(loop, sum((v[i] for i in t), Vector((0, 0))) / 3) for loop in loops) % 2]
    return raised(place, [tuple(p) for p in v], f, material, z0, z1)


def facets(place, fans, material, z0, z1):
    """Cut like a jewel: each fan is (ridge points, edge points); the ridge stands at z1, the edges at z0."""
    vs, fs = [], []
    for ridge, a, b in fans:
        n = len(vs)
        vs += [place(*ridge[0], z1), place(*ridge[1], z1), place(*a, z0), place(*b, z0)]
        fs += [[n, n + 2, n + 1], [n, n + 1, n + 3]] if turning([ridge[0], a, ridge[1]]) > 0 else [[n, n + 1, n + 2], [n, n + 3, n + 1]]
    o = make("badge", vs, fs, material)
    return finish_flat(o)


def stroke(place, line, width, material, z0=0.0, z1=.002, closed=False):
    """A pen line of even width with mitred corners. width: a number, or one for every point."""
    p, n = [Vector(q) for q in line], len(line)
    left, right = [], []
    for i in range(n):
        a = p[i - 1] if i or closed else p[i] * 2 - p[1]
        b = p[(i + 1) % n] if i < n - 1 or closed else p[i] * 2 - p[i - 1]
        e, f = (p[i] - a).normalized(), (b - p[i]).normalized()
        nor = Vector((-(e.y + f.y), e.x + f.x))
        nor = nor.normalized() if nor.length > 1e-6 else Vector((-e.y, e.x))
        w = (width[i] if isinstance(width, (list, tuple)) else width) / 2 / max(abs(nor.dot(Vector((-e.y, e.x)))), .4)
        left.append(tuple(p[i] + nor * w))
        right.append(tuple(p[i] - nor * w))
    m = n if closed else n - 1
    return raised(place, left + right, [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(m)], material, z0, z1)


def curve2(pts, n=5):
    """A soft line through 2D points."""
    return [(p.x, p.y) for p in smooth_line([(x, y, 0) for x, y in pts], n)]


_flat = {}


def marked(kind):
    """Marks what a function draws: 1 for emblems, 2 for lettering (UV.y in the game). In the version for 16 to 68 m emblems are simplified by themselves
    and lettering, too small to see from there, is left out (`VehicleFactory._simplify_body`)."""
    def around(draw):
        @wraps(draw)
        def drawn(*args, **how):
            out = draw(*args, **how)
            for o in out if isinstance(out, list) else [out]:
                if not o.data.attributes.get("badge"):  # the letters inside an emblem stay lettering
                    o.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [kind] * len(o.data.polygons))
            return out
        return drawn
    return around


emblem = marked(1)


def letters(text, bold, spacing, slant, fine):
    """The flat mesh of a text with capitals 1 high, its base line at y = 0, starting at x = 0."""
    key = (text, bold, spacing, slant, fine)
    if key not in _flat:
        t = bpy.data.curves.new("t", "FONT")
        t.font = bpy.data.fonts.load(FONT, check_existing=True)
        t.body, t.size, t.space_character, t.shear, t.offset, t.resolution_u = text, 1.43, spacing, slant, bold, fine  # this size makes capitals 1 high
        o = bpy.data.objects.new("t", t)
        bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o)
        bpy.data.objects.remove(o)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.verts.index_update()
        x0 = min(v.co.x for v in bm.verts)
        _flat[key] = [(v.co.x - x0, v.co.y) for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]
        bm.free()
    return _flat[key]


@marked(2)
def word(place, text, height, material, width=None, z0=0.0, z1=.002, bold=.02, spacing=1.0, slant=0.0, align=0, fine=2, upright=False):
    """Raised lettering with capitals `height` tall, `width` long in all (stretched to it). align: 0 around the place, -1 from it to the right, 1 up to it."""
    vs, fs = letters(text, bold, spacing, slant, fine)
    long = max(x for x, _ in vs)
    k = width / long if width else height
    x0 = -(align + 1) / 2 * long * k
    return raised(place, [(x0 + x * k, (y - .5) * height) for x, y in vs], fs, material, z0, z1)


def shadowed(place, text, height, width, metal=CHROME, bold=.02, **how):
    """Bright lettering on a dark edge, so that it can be read on a pale car too."""
    return [word(place, text, height, TRIM, width, 0, .0022, bold + .045, **how), word(place, text, height, metal, width, .002, .0040, bold, **how)]


def label(place, w, h, text, ink=PLATE, plate_=TRIM, height=None, width=None, rim=None, lift=.003, **how):
    """Lettering on a small plate, with or without a rim."""
    out = [plate(place, slab_of(w, h, min(w, h) * .12), plate_, 0, lift)]
    if rim is not None:
        out.append(stroke(place, slab_of(w, h, h * .15), .003, rim, 0, lift + .0010, True))
    return out + [word(place, text, height or h * .56, ink, width, lift - .0002, lift + .0008, **how)]


# --- Emblems ---------------------------------------------------------------------------------

@emblem
def star(place, r, ring=CHROME, field=None, z=.004, thin=.10, n=32):
    """Mercedes-Benz: a star with three points in a ring."""
    tips = [(math.sin(TAU * i / 3) * r * .95, math.cos(TAU * i / 3) * r * .95) for i in range(3)]
    notch = [(math.sin(TAU * (i + .5) / 3) * r * .155, math.cos(TAU * (i + .5) / 3) * r * .155) for i in range(3)]
    out = [facets(place, [(((0, 0), tips[i]), notch[i - 1], notch[i]) for i in range(3)], CHROME, z * .25, z)]
    if ring is not None:
        out.append(plate(place, [circle(r, n), circle(r * (1 - thin), n)], ring, 0, z))
    if field is not None:
        out.append(plate(place, circle(r * .96, 24), field, 0, z * .25))
    return out


@emblem
def standing_star(foot, r, lean=0.0):
    """The Mercedes star on its little pedestal, seen from both sides. foot: where it stands on the bonnet."""
    middle = Vector(foot) + Vector((0, 0, r + .012))
    out = [tube([middle + Vector((math.sin(a) * r, 0, math.cos(a) * r)) for a in np.linspace(0, TAU, 24, endpoint=False)], .0026, CHROME, 5, True),
           turned([(-.004, .013), (.002, .013), (.005, .007), (.013, .0035), (.013, 0)], 14, CHROME, foot, (0, 0, 1))]
    for s in (1, -1):
        out += star(Place(middle, (0, s, 0)), r * 1.03, None, z=.0032)
    return out


@emblem
def lozenge(place, h, field=TRIM, metal=RIM, z=.004):
    """Renault, 1972: a lozenge folded from a band of four stripes."""
    def rhomb(k):
        return [(h * .385 * k, 0), (0, h * .5 * k), (-h * .385 * k, 0), (0, -h * .5 * k)]
    out = [plate(place, rhomb(1.05), field, 0, z * .5)]
    for k in (1.0, .845, .69, .535):
        out.append(plate(place, [rhomb(k), rhomb(k - .115)], metal, z * .4, z))
    return out


LION = [(0.15, 0.5), (0.188, 0.359), (0.212, 0.187), (0.232, 0.119), (0.292, 0.142), (0.264, 0.091), (0.278, 0.015), (0.272, -0.071), (0.227, -0.107), (0.172, -0.075),
        (0.192, -0.184), (0.21, -0.226), (0.25, -0.232), (0.293, -0.36), (0.288, -0.444), (0.221, -0.457), (0.177, -0.5), (0.117, -0.444), (0.129, -0.37),
        (0.208, -0.375), (0.208, -0.31), (0.136, -0.273), (0.083, -0.184), (0.049, -0.155), (-0.002, -0.248), (-0.006, -0.325), (-0.073, -0.339), (-0.093, -0.382),
        (-0.188, -0.344), (-0.194, -0.228), (-0.138, -0.204), (-0.095, -0.282), (-0.045, -0.263), (-0.065, -0.17), (0.001, -0.075), (0.016, -0.055), (-0.054, 0.008),
        (-0.157, -0.033), (-0.167, -0.087), (-0.256, -0.072), (-0.293, 0.033), (-0.25, 0.059), (-0.103, 0.03), (-0.116, 0.131), (-0.156, 0.23), (-0.191, 0.228),
        (-0.226, 0.21), (-0.285, 0.373), (-0.24, 0.422), (-0.183, 0.382), (-0.126, 0.277), (-0.067, 0.165), (-0.034, 0.254), (0.011, 0.289), (0.021, 0.357),
        (-0.028, 0.352), (-0.057, 0.419), (0.035, 0.474)]
TUFT = [(0.201, 0.319), (0.204, 0.357), (0.256, 0.399), (0.311, 0.347), (0.282, 0.307), (0.263, 0.235)]
BACK = [(0.196, 0.328), (0.209, 0.181), (0.134, 0.077), (0.12, 0.039), (0.17, -0.066)]


@emblem
def lion(place, h, body=TRIM, edge=CHROME, z=.005, rim=.016):
    """Peugeot: the lion standing on its hind legs, a dark body in a bright outline. The tuft of the tail stands behind the neck."""
    out = []
    for shape in (scaled(LION, h), scaled(TUFT, h)):
        out.append(plate(place, shape, edge, 0, z))
        if body is not None:
            out.append(plate(place, grown(shape, -h * rim), body, z - .0005, z + .0006))
    return out + [stroke(place, scaled(BACK, h), h * rim * .8, TRIM if body is None else edge, z, z + .0010)]


@emblem
def chevrons(place, w, tall=.55, gap=.37, metal=CHROME, z=.008):
    """Citroen: two chevrons, each arm a blade falling away from the ridge in the middle. tall, gap: height of one and distance of both, in widths."""
    out, high = [], tall + gap
    for k in (0, 1):
        top = w * (high / 2 - k * gap)
        a, b = (0, top), (0, top - w * tall * .46)
        vs, fs = [], []
        for s in (1, -1):
            c, d, n = (s * w * .5, top - w * tall), (s * w * .435, top - w * tall), len(vs)
            vs += [place(*a, z), place(*b, z), place(*d, z * .45), place(*c, z * .45), place(*a, 0), place(*b, 0), place(*d, 0), place(*c, 0)]
            f = [[0, 3, 2, 1], [0, 4, 7, 3], [3, 7, 6, 2], [2, 6, 5, 1]]
            fs += [[n + i for i in (g if s < 0 else g[::-1])] for g in f]
        o = make("badge", vs, fs, metal)
        if (o.data.polygons[0].normal.dot(place.out)) < 0:
            o.data.flip_normals()
        out.append(finish_flat(o))
    return out


@emblem
def vw(place, r, metal=RIM, field=TRIM, z=.005, n=40):
    """Volkswagen: a V over a W in a ring."""
    out = [plate(place, [circle(r, n), circle(r * .87, n)], metal, 0, z)]
    if field is not None:
        out.append(plate(place, circle(r * .93, 28), field, 0, z * .3))
    # V: two arms meeting on a flat foot.  W: the same twice, with a flat peak right under it.
    vees = [[(-.52, .74), (-.325, .83), (0, .17), (.325, .83), (.52, .74), (.115, .04), (-.115, .04)],
            [(-.88, .30), (-.755, .50), (-.375, -.42), (-.125, .0), (.125, .0), (.375, -.42), (.755, .50), (.88, .30), (.48, -.76), (.32, -.76), (0, -.20), (-.32, -.76), (-.48, -.76)]]
    return out + [plate(place, scaled(s, r * .985), metal, 0, z) for s in vees]


@emblem
def roundel(place, r, z=.004, fine=True):
    """BMW: blue and white quarters in a black ring with the three letters. Not `fine`: flat and without letters, for the middle of a wheel."""
    n, low = (40, 0) if fine else (16, z * .7)
    out = [plate(place, [circle(r, n), circle(r * .93, n)], CHROME, 0 if fine else z, z), plate(place, [circle(r * .94, n), circle(r * .60, n)], TRIM, low, z * .7)]
    if fine:
        out.append(plate(place, [circle(r * .625, 32), circle(r * .585, 32)], CHROME, 0, z))
    for i in range(4):
        pie = [(0, 0)] + [(r * .605 * math.cos(a), r * .605 * math.sin(a)) for a in np.linspace(TAU * i / 4, TAU * (i + 1) / 4, 8 if fine else 5)]
        out.append(plate(place, pie, PLATE if i % 2 == 0 else BLUE, low, z * .7))
    if fine:
        for a, c in ((142, "B"), (90, "M"), (38, "W")):
            t = math.radians(a)
            out.append(word(place.moved(math.cos(t) * r * .77, math.sin(t) * r * .77, 0, t - TAU / 4), c, r * .25, CHROME, z0=z * .6, z1=z * .95))
    return out


HORSE = [(-0.043, 0.493), (-0.014, 0.461), (0.043, 0.47), (0.149, 0.466), (0.105, 0.438), (0.203, 0.416), (0.141, 0.395), (0.217, 0.367), (0.132, 0.342), (0.194, 0.31),
         (0.123, 0.283), (0.203, 0.265), (0.114, 0.23), (0.203, 0.212), (0.105, 0.189), (0.189, 0.171), (0.096, 0.146), (0.149, 0.105), (0.057, 0.125), (0.096, 0.034),
         (0.185, -0.02), (0.256, -0.068), (0.301, -0.114), (0.363, -0.1), (0.407, -0.055), (0.416, 0.007), (0.381, 0.078), (0.367, 0.141), (0.399, 0.194), (0.461, 0.23),
         (0.425, 0.158), (0.452, 0.141), (0.496, 0.194), (0.47, 0.123), (0.509, 0.132), (0.496, 0.06), (0.495, -0.028), (0.47, -0.082), (0.407, -0.135), (0.416, -0.206),
         (0.377, -0.162), (0.372, -0.224), (0.327, -0.269), (0.336, -0.206), (0.301, -0.171), (0.283, -0.206), (0.203, -0.26), (0.158, -0.304), (0.189, -0.34),
         (0.176, -0.384), (0.096, -0.438), (0.043, -0.473), (0.025, -0.5), (-0.041, -0.495), (-0.02, -0.447), (0.025, -0.429), (0.078, -0.393), (0.123, -0.358),
         (0.096, -0.322), (0.06, -0.335), (-0.064, -0.304), (-0.171, -0.299), (-0.215, -0.313), (-0.267, -0.274), (-0.206, -0.26), (-0.082, -0.263), (0.025, -0.274),
         (-0.002, -0.233), (-0.055, -0.153), (-0.073, -0.117), (-0.153, -0.073), (-0.215, -0.011), (-0.313, 0.018), (-0.402, 0.028), (-0.416, 0.004), (-0.363, -0.05),
         (-0.31, -0.103), (-0.322, -0.132), (-0.367, -0.126), (-0.411, -0.064), (-0.447, -0.007), (-0.464, -0.007), (-0.477, -0.037), (-0.5, -0.028), (-0.504, 0.016),
         (-0.473, 0.078), (-0.456, 0.132), (-0.438, 0.185), (-0.375, 0.194), (-0.269, 0.158), (-0.221, 0.171), (-0.135, 0.238), (-0.082, 0.301), (-0.073, 0.336),
         (-0.153, 0.349), (-0.224, 0.336), (-0.263, 0.367), (-0.242, 0.407), (-0.171, 0.434), (-0.144, 0.47), (-0.1, 0.496), (-0.073, 0.479)]
GAP = [(-0.406, 0.132), (-0.322, 0.135), (-0.388, 0.082)]


@emblem
def horse(place, h, metal=TRIM, z0=0.0, z1=.002):
    """Ferrari: the prancing horse, looking to the left."""
    return [plate(place, [scaled(HORSE, h), scaled(GAP, h)], metal, z0, z1)]


# Letters as pen lines: (width of the pen, points), then how far on the next letter starts. Capitals are 1 high.
FEET = (.07, [(0, .035), (.35, .035)])
PEN = {"F": ([(.17, [(.18, 0), (.18, .93)]), FEET, (.07, [(.2, .50), (.42, .50)]), (.06, [(.42, .39), (.42, .61)])], .58),
       "e": ([(.15, [(.32, .68), (.17, .62), (.10, .47), (.10, .22), (.17, .08), (.32, .03)]), (.13, [(.32, .68), (.44, .61), (.48, .48), (.48, .37)]), (.06, [(.12, .37), (.54, .37)]), (.07, [(.32, .03), (.45, .08), (.52, .20)])], .66),
       "r": ([(.17, [(.17, 0), (.17, .70)]), FEET, (.07, [(.02, .665), (.17, .665)]), (.11, [(.22, .50), (.30, .62), (.42, .62), (.45, .48)])], .58),
       "a": ([(.16, [(.45, .02), (.45, .52), (.36, .66), (.20, .66), (.10, .52)]), (.12, [(.44, .42), (.20, .36), (.09, .21), (.15, .06), (.28, .05), (.44, .18)]), (.07, [(.45, .035), (.60, .035)])], .66),
       "i": ([(.17, [(.17, 0), (.17, .70)]), FEET, (.07, [(.02, .665), (.17, .665)]), (.17, [(.17, .84), (.17, 1.0)])], .36)}


def ferrari_word(place, w, metal, z0=0.0, z1=.002):
    """The maker's name under the long roof of its F."""
    long = sum(PEN[c][1] for c in "Ferrari")
    k, x, out = w / long, 0.0, []
    for c in "Ferrari":
        for pen, line in PEN[c][0]:
            out.append(stroke(place, [((x + a - long / 2) * k, (b - .5) * k) for a, b in line], pen * k, metal, z0, z1))
        x += PEN[c][1]
    return out + [plate(place, slab_of((long - .42) * k, .085 * k, x=-.21 * k, y=.4575 * k), metal, z0, z1)]


def fiat_word(place, w, h, pen, metal, z0, z1):
    """FIAT in plain narrow letters."""
    u, out = w / 4.0, []
    for i, lines in enumerate(([[(.10, 0), (.10, 1)], [(.10, .94), (.80, .94)], [(.10, .54), (.70, .54)]], [[(.45, 0), (.45, 1)]], [[(.0, 0), (.42, 1)], [(.90, 0), (.48, 1)], [(.15, .28), (.75, .28)]], [[(.0, .94), (.95, .94)], [(.47, 0), (.47, .94)]])):
        out += [stroke(place, [((i - 1.95 + x) * u, (y - .5) * h) for x, y in line], pen, metal, z0, z1) for line in lines]
    return out


@emblem
def ferrari_shield(place, h, z=.004):
    """The yellow plate on the nose: Italian stripes, horse and name in a bright frame."""
    w = h * .74
    out = [plate(place, slab_of(w, h), CHROME, 0, z), plate(place, slab_of(w * .90, h * .925), YELLOW, z - .001, z + .0004)]
    for i, m in enumerate((GREEN, PLATE, RED)):
        out.append(plate(place, slab_of(w * .90, h * .030, y=h * (.4475 - .030 * i)), m, z, z + .0008))
    return out + horse(place.moved(0, h * .070), h * .56, TRIM, z, z + .0009) + ferrari_word(place.moved(0, -h * .335), w * .74, TRIM, z, z + .0009)


def ferrari_cap(place, r, z=.001):
    """The middle of a wheel: the horse on yellow."""
    return [plate(place, circle(r, 16), YELLOW, z, z)] + horse(place, r * 1.45, TRIM, z + .0003, z + .0003)


WING = [(0, .070), (.028, .100), (.075, .085), (.16, .092), (.30, .102), (.42, .112), (.50, .128), (.478, .085), (.44, .045), (.40, .035), (.375, -.005), (.32, -.020), (.285, -.055), (.22, -.068), (.18, -.092),
        (.10, -.098), (.05, -.128), (0, -.108)]


@emblem
def wings(place, w, z=.004, lettered=True):
    """Aston Martin: spread wings with the name on a dark bar."""
    out = [plate(place, scaled(flipped(WING), w), CHROME, 0, z)]
    for s in (1, -1):
        for a, b in (((.20, .075), (.405, .045)), ((.20, .050), (.345, -.004)), ((.20, .028), (.262, -.045))):
            out.append(stroke(place, [(s * a[0] * w, a[1] * w), (s * b[0] * w, b[1] * w)], w * .006, TRIM, z, z + .0002))
    out.append(plate(place, slab_of(w * .37, w * .062, y=-.004 * w), TRIM, z, z + .0004))
    if lettered:
        out.append(word(place.moved(0, -.004 * w), "ASTON MARTIN", w * .030, CHROME, w * .33, z + .0002, z + .0007, .03, 1.1, fine=1))
    return out


@emblem
def ford(place, w, z=.004):
    """Ford: the name in one pen line on a blue oval."""
    a = w / 2
    b = a * .40
    out = [plate(place, circle(a, 40, ry=b), CHROME, 0, z), plate(place, circle(a * .955, 40, ry=b - a * .045), BLUE, z - .001, z + .0003),
           plate(place, [circle(a * .90, 40, ry=b - a * .10), circle(a * .885, 40, ry=b - a * .115)], PLATE, z, z + .0006)]
    pen = [curve2([(-.70, .02), (-.735, .10), (-.67, .19), (-.54, .20), (-.38, .165), (-.22, .17), (-.12, .225)]), curve2([(-.36, .165), (-.42, .03), (-.50, -.11), (-.60, -.185), (-.70, -.165), (-.70, -.10)]),
           curve2([(-.56, -.01), (-.44, .015), (-.32, .005)]),
           curve2([(-.13, .035), (-.215, .01), (-.25, -.07), (-.20, -.14), (-.115, -.115), (-.085, -.04), (-.13, .035), (-.06, .02), (.01, .035)]),
           curve2([(.0, .035), (.05, .03), (.035, -.05), (.015, -.135)]), curve2([(.035, -.05), (.09, .02), (.15, .035), (.18, .005)]),
           curve2([(.40, .01), (.33, .035), (.255, -.01), (.24, -.09), (.29, -.14), (.36, -.10), (.41, -.01)]), curve2([(.53, .235), (.46, .10), (.40, -.04), (.39, -.12), (.43, -.14), (.54, -.07), (.63, .02)])]
    return out + [stroke(place, scaled(line, a), a * .052, PLATE, z, z + .0008) for line in pen]


@emblem
def talbot(place, h, z=.006):
    """Talbot: a T in a ring."""
    r = h / 2
    t = [(-.86, .42), (-.90, .16), (-.17, .16), (-.17, -.90), (.17, -.90), (.17, .16), (.90, .16), (.86, .42)]
    return [plate(place, [circle(r, 36), circle(r * .84, 36)], CHROME, 0, z), plate(place, circle(r * .9, 24), INK, 0, z * .4), plate(place, scaled(t, r * .98), CHROME, 0, z * .85)]


@emblem
def lincoln(place, h, field=RED, z=.006):
    """Lincoln: a star with four points in a tall frame."""
    a, b = h * .21, h * .39
    frame = [(a * .86, -b), (a, 0), (a * .86, b), (-a * .86, b), (-a, 0), (-a * .86, -b)]
    inner = [(x * .80, y * .93) for x, y in frame]
    t, n = h * .5, h * .035
    tips = [((0, t), (n, n)), ((0, -t), (n, n)), ((h * .27, 0), (n, n)), ((-h * .27, 0), (n, n))]
    fans = [(((0, 0), (0, t)), (-n, n), (n, n)), (((0, 0), (h * .28, 0)), (n, n), (n, -n)), (((0, 0), (0, -t)), (n, -n), (-n, -n)), (((0, 0), (-h * .28, 0)), (-n, -n), (-n, n))]
    out = [plate(place, [frame, inner], CHROME, 0, z), facets(place, fans, CHROME, z * .5, z * 1.35)]
    if field is not None:
        out.append(plate(place, [(x * .96, y * .97) for x, y in frame], field, 0, z * .4))
    return out


@emblem
def standing_lincoln(foot, h):
    """The same star standing on top of the grille, open, seen from both sides."""
    middle = Vector(foot) + Vector((0, 0, h * .5 + .012))
    a, b = h * .22, h * .41
    frame = [(a * .86, -b), (a, 0), (a * .86, b), (-a * .86, b), (-a, 0), (-a * .86, -b)]
    out = [tube([middle + Vector((x, 0, z)) for x, z in frame], .0021, CHROME, 5, True), box(Vector(foot) + Vector((0, 0, .005)), (.034, .026, .010), CHROME, .003, 1)]
    for s in (1, -1):
        out.append(lincoln(Place(middle, (0, s, 0)), h, None, .003)[1])
    return out


@emblem
def fiat(place, h, z=.005):
    """Fiat 500 L: tall letters on dark red in a rounded chrome frame."""
    w = h * .74
    frame = [tuple(p[:2]) for p in rounded([(-w * .44, -h / 2), (w * .44, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], h * .16, 5)]
    out = [plate(place, frame, CHROME, 0, z), plate(place, scaled(frame, .76), RED, z - .001, z + .0004)]
    return out + fiat_word(place, w * .60, h * .60, h * .042, CHROME, z, z + .0012)


def fiat_plates(place, w, z=.004):
    """The two plates on the tail, one step apart."""
    h = w * .26
    out = []
    for x, y, t in ((-w * .15, h * .5, "FIAT"), (w * .15, -h * .5, "500 L")):
        p = place.moved(x, y)
        out += [plate(p, slab_of(w * .70, h * .98, h * .1), CHROME, 0, z), plate(p, slab_of(w * .66, h * .78), TRIM, z - .001, z + .0002)]
        out += fiat_word(p, w * .56, h * .56, h * .13, CHROME, z, z + .0012) if t == "FIAT" else [word(p, t, h * .56, CHROME, w * .54, z, z + .0012, .02, 1.15, fine=1)]
    return out


def sheet_of_all(path):
    """Every emblem on a grey wall, to look at."""
    bpy.ops.wm.read_homefile(use_empty=True)
    MATS.clear()
    draw = [lambda p: star(p, .045), lambda p: star(p, .030, CHROME, INK), lambda p: lozenge(p, .09), lambda p: lion(p, .10), lambda p: lion(p, .10, None), lambda p: chevrons(p, .09),
            lambda p: vw(p, .045), lambda p: roundel(p, .045), lambda p: ferrari_shield(p, .09), lambda p: horse(p, .09, CHROME), lambda p: ferrari_word(p, .10, CHROME), lambda p: wings(p, .105),
            lambda p: ford(p, .105), lambda p: talbot(p, .09), lambda p: lincoln(p, .10), lambda p: fiat(p, .09), lambda p: fiat_plates(p, .10), lambda p: ferrari_cap(p, .04),
            lambda p: [word(p, "SAAB", .022, CHROME, bold=.05)], lambda p: label(p, .105, .024, "RENAULT 5", PLATE, BLUE), lambda p: label(p, .105, .022, "2 CV 6", CHROME, TRIM, rim=CHROME),
            lambda p: [word(p, "PEUGEOT", .012, CHROME, .10, slant=.25, spacing=1.3)], lambda p: [word(p, "320", .030, CHROME)], lambda p: [word(p, "Lauréate", .020, CHROME, slant=.35)]]
    for i, d in enumerate(draw):
        made = d(Place((-(i % 6 - 2.5) * .12, 0, (1.5 - i // 6) * .12), (0, 1, 0)))
        print("BADGE", i, sum(count(o) for o in made))
    wall = box((0, -.012, 0), (1, .02, .7), REFLECTOR)
    wall.data.materials[0] = mat(PAINT)
    scene = bpy.context.scene
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type, cam.data.ortho_scale = "ORTHO", .74
    cam.location, cam.rotation_euler = (0, 2, 0), (math.pi / 2, 0, math.pi)
    scene.collection.objects.link(cam)
    scene.camera = cam
    for at, power in (((-.8, 1.2, 1.2), 30), ((1.0, 1.4, .3), 14)):
        light = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA"))
        light.data.energy, light.data.size, light.location = power, .8, at
        light.rotation_euler = (Vector(at)).to_track_quat("Z", "Y").to_euler()
        scene.collection.objects.link(light)
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    next(n for n in world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (.35, .4, .5, 1)
    scene.world = world
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1280
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__" and option("--sheet"):
    sheet_of_all(option("--sheet"))
