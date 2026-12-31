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
    and lettering, too small to see from there, is left out (`VehicleFactory._simplify_body`). 6 is left out there too, but is no lettering: fine flutes that lie
    over a smooth sheet of the same lamp. 7 is for panes: clear glass without the tint of the windows, for the cover of a headlamp. 8 is a lamp in a housing that rises (popup.py) and stays dark at night."""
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


# The bird of the postal service, per metre of its length: nose at +x. A dart for the body, and two wings in two parts each.
SWIFT = [[(.496, .002), (-.482, -.200), (-.410, -.092), (-.320, .000), (-.385, .115), (-.482, .222)],
         [(.355, .267), (.324, .171), (.293, .082), (.016, .146), (-.031, .192), (-.058, .275)],
         [(.370, .346), (.367, .303), (-.070, .299), (-.137, .377), (.342, .377)],
         [(.253, -.075), (.230, -.163), (.206, -.250), (-.156, -.238), (-.044, -.124)],
         [(.184, -.278), (.182, -.321), (.160, -.349), (-.271, -.335), (-.212, -.269)]]


@emblem
def swift(place, w, material=BLUE, z=.0012):
    """The French postal service, 1960: a flying bird as paint on the door."""
    return [plate(place, [(x * w, y * w) for x, y in part], material, 0, z) for part in SWIFT]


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
def chevrons(place, w, tall=.55, gap=.37, metal=CHROME, z=.008, blade=.46):
    """Citroen: two chevrons, each arm a blade falling away from the ridge in the middle. tall, gap: height of one and distance of both, in widths. blade: how broad an arm is, in heights."""
    out, high = [], tall + gap
    for k in (0, 1):
        top = w * (high / 2 - k * gap)
        a, b = (0, top), (0, top - w * tall * blade)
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


def ferrari_word(place, w, metal, z0=0.0, z1=.002, tall=1.0):
    """The maker's name under the long roof of its F. tall: how much higher or lower than drawn."""
    long = sum(PEN[c][1] for c in "Ferrari")
    k, x, out = w / long, 0.0, []
    for c in "Ferrari":
        for pen, line in PEN[c][0]:
            out.append(stroke(place, [((x + a - long / 2) * k, (b - .5) * k * tall) for a, b in line], pen * k, metal, z0, z1))
        x += PEN[c][1]
    return out + [plate(place, slab_of((long - .42) * k, .085 * k, x=-.21 * k, y=.4575 * k * tall), metal, z0, z1)]


def fiat_word(place, w, h, pen, metal, z0, z1):
    """FIAT in plain narrow letters."""
    u, out = w / 4.0, []
    for i, lines in enumerate(([[(.10, 0), (.10, 1)], [(.10, .94), (.80, .94)], [(.10, .54), (.70, .54)]], [[(.45, 0), (.45, 1)]], [[(.0, 0), (.42, 1)], [(.90, 0), (.48, 1)], [(.15, .28), (.75, .28)]], [[(.0, .94), (.95, .94)], [(.47, 0), (.47, .94)]])):
        out += [stroke(place, [((i - 1.95 + x) * u, (y - .5) * h) for x, y in line], pen, metal, z0, z1) for line in lines]
    return out


@emblem
def ferrari_shield(place, h, z=.004, wide=.74):
    """The yellow plate on the nose: Italian stripes, horse and name in a bright frame. wide: its width by its height."""
    w = h * wide
    out = [plate(place, slab_of(w, h), CHROME, 0, z), plate(place, slab_of(w * .90, h * .925), YELLOW, z - .001, z + .0004)]
    for i, m in enumerate((GREEN, PLATE, RED)):
        out.append(plate(place, slab_of(w * .90, h * .030, y=h * (.4475 - .030 * i)), m, z, z + .0008))
    return out + horse(place.moved(0, h * .070), min(h * .56, w * .85), TRIM, z, z + .0009) + ferrari_word(place.moved(0, -h * .335), w * .74, TRIM, z, z + .0009)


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


WING_B = [(0, .150), (.085, .138), (.140, .122), (.250, .128), (.380, .142), (.500, .156), (.478, .116), (.448, .094), (.428, .064), (.386, .044), (.352, .012), (.298, -.006), (.252, -.036), (.186, -.056), (.128, -.092), (.070, -.142), (0, -.158)]


@emblem
def winged_b(place, w, z=.0030):
    """Bentley: spread wings, and in their middle the letter B in a ring on a black oval. w: from tip to tip."""
    out = [plate(place, scaled(flipped(WING_B), w), RIM, 0, z)]
    for s in (1, -1):
        for a, b in (((.150, .086), (.448, .094)), ((.152, .050), (.386, .044)), ((.150, .014), (.298, -.006)), ((.142, -.022), (.190, -.054))):
            out.append(stroke(place, [(s * a[0] * w, a[1] * w), (s * b[0] * w, b[1] * w)], w * .009, TRIM, z, z + .0003))
    out += [plate(place, circle(w * .118, 28, ry=w * .128), TRIM, z, z + .0006), plate(place, [circle(w * .104, 28, ry=w * .113), circle(w * .092, 28, ry=w * .101)], RIM, z, z + .0010)]
    return out + [word(place, "B", w * .150, RIM, None, z + .0002, z + .0012, bold=.03)]


@emblem
def flying_b(foot, h):
    """Bentley's mascot: a B that is seen from the side, on a short stem, with two wings that sweep back from it. h: from the foot of the base to the tips of the wings."""
    foot, mm = Vector(foot), h / 100
    p = lambda x, y, z: foot + Vector((x, y, z)) * mm
    out = [turned([(-4 * mm, 17 * mm), (3 * mm, 17 * mm), (6 * mm, 13 * mm), (10 * mm, 7 * mm), (36 * mm, 5 * mm), (36 * mm, 0)], 16, CHROME, foot, (0, 0, 1))]
    for s in (1, -1):
        out.append(word(Place(p(0, 20, 60), (s, 0, 0), (0, -.10, 1)), "B", 58 * mm, CHROME, None, -.1 * mm, 4.4 * mm, bold=.07))
        top = [p(s * x, y, z) for x, y, z in ((3, 18, 86), (5, -4, 89), (8, -26, 92), (11, -46, 95), (14, -64, 100))]
        low = [p(s * x, y, z) for x, y, z in ((3, 10, 50), (5, -8, 58), (8, -28, 72), (11, -46, 84), (13.6, -61, 96))]
        n, off = len(top), Vector((s * 1.6 * mm, 0, 0))
        vs = [v + d for d in (off * 0, off) for v in top + low]
        fs = [[k * 2 * n + i, k * 2 * n + i + 1, k * 2 * n + n + i + 1, k * 2 * n + n + i] for k in (0, 1) for i in range(n - 1)]
        edge = [*range(n), *range(2 * n - 1, n - 1, -1)]
        fs += [[a, b, b + 2 * n, a + 2 * n] for a, b in zip(edge, edge[1:] + edge[:1])]
        out.append(solid(make("wing", vs, fs, CHROME)))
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
def talbot(place, h, z=.006, metal=CHROME, field=INK):
    """Talbot: a T in a ring."""
    r = h / 2
    t = [(-.86, .42), (-.90, .16), (-.17, .16), (-.17, -.90), (.17, -.90), (.17, .16), (.90, .16), (.86, .42)]
    return [plate(place, [circle(r, 36), circle(r * .84, 36)], metal, 0, z), plate(place, circle(r * .9, 24), field, 0, z * .4), plate(place, scaled(t, r * .98), metal, 0, z * .85)]


@emblem
def pentastar(place, r, size, z=.0016):
    """Chrysler: a pentagon of five triangles, parted by the points of a star, on a square plaque with a thin bright edge."""
    out = [stroke(place, slab_of(size - .002, size - .002, size * .06), .0024, RIM, -.002, .0030, True)]
    corner = [Vector((math.sin(TAU * k / 5), math.cos(TAU * k / 5))) * r for k in range(5)]
    for a, b in zip(corner, corner[1:] + corner[:1]):
        side, mid = (b - a).normalized(), (a + b) / 2
        tip = mid * .17
        # The gaps are widest at the middle and run out at the corners.
        out += [facets(place, [((tuple(tip), tuple(mid)), tuple(a + side * r * .055), tuple(b - side * r * .055))], RIM, z, z + .0012)]
    return out


def simca_1308(place, z=.0034):
    """Two small plates side by side: 1308 in white on black, GT in black on silver."""
    return [*emblem(lambda: [plate(place.moved(-.0305), slab_of(.095, .034), TRIM, 0, z), plate(place.moved(.0475), slab_of(.061, .034), RIM, 0, z)])(),
            word(place.moved(-.0300), "1308", .0225, PLATE, .077, z - .0002, z + .0008, .0), word(place.moved(.0475), "GT", .0235, TRIM, .046, z - .0002, z + .0008, .012)]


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


# The serpent of Milan as a pen line in the right half of the emblem, and the frame around the bars of the shield, per half of its width.
SERPENT = [(.115, .290), (.190, .335), (.300, .320), (.350, .240), (.270, .180), (.200, .115), (.330, .070), (.400, .020), (.250, -.040), (.190, -.095), (.330, -.130), (.310, -.190), (.215, -.225), (.200, -.290), (.250, -.350)]
CUORE = [(0, .845), (.45, .845), (.80, .842), (.90, .815), (.965, .745), (.990, .640), (.975, .500), (.925, .270), (.830, -.030), (.690, -.310), (.500, -.580), (.340, -.735), (.170, -.820), (0, -.845)]


@emblem
def alfa(place, r, z=.0035, fine=True):
    """Alfa Romeo, 1972: the red cross and the serpent of Milan inside a blue ring with the name. Not `fine`: for the middle of a wheel."""
    n, low = (40, 0) if fine else (16, 0)
    half = [(r * .60 * math.sin(a), r * .60 * math.cos(a)) for a in np.linspace(0, math.pi, 17 if fine else 9)]
    out = [plate(place, [circle(r, n), circle(r * .90, n)], RIM, 0, z), plate(place, [circle(r * .91, n), circle(r * .58, n)], BLUE, low, z * .7),
           plate(place, [(-x, y) for x, y in half], PLATE, low, z * .7), plate(place, half, REFLECTOR, low, z * .7)]
    for bar in ([(-.415, -.42), (-.255, -.54), (-.255, .54), (-.415, .42)], [(-.585, -.080), (0, -.080), (0, .080), (-.585, .080)]):
        out.append(plate(place, scaled(bar, r), RED, z * .6, z * .82))
    snake = [(x * r, y * r) for x, y in (curve2(SERPENT, 2) if fine else SERPENT[::2])]
    out.append(stroke(place, snake, [r * (.125 - .075 * i / len(snake)) for i in range(len(snake))], GREEN, z * .6, z * .85))
    if fine:
        out += [stroke(place, [(r * x, r * y) for x, y in ((.030, .215), (.085, .265), (.150, .285))], r * .060, RED, z * .6, z * .95), stroke(place, [(r * .004, -r * .59), (r * .004, r * .59)], r * .022, RIM, z * .6, z * .95)]
        for i, c in enumerate("ALFA ROMEO"):
            if c != " ":
                a = math.radians(176 - 172 * i / 9)
                out.append(word(place.moved(math.cos(a) * r * .745, math.sin(a) * r * .745, 0, a - TAU / 4), c, r * .185, PLATE, z0=z * .6, z1=z * .85, bold=.03, fine=1))
    return out


@emblem
def alfa_shield(place, w, z=.022):
    """The shield in the grille: a round bright frame, five bars and the collar around the emblem. w: its width."""
    k = w / 2
    line = scaled(flipped(CUORE), k)
    if turning(line) < 0:
        line.reverse()
    n, vs, fs = len(line), [], []
    profile = ((0, -z), (.012, z * .35), (-.020, z * .80), (-.050, z), (-.080, z * .85), (-.100, z * .45), (-.108, -z * .5))
    for d, h in profile:
        vs += [place(x, y, h) for x, y in grown(line, d * k)]
    for j in range(len(profile) - 1):
        fs += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
    frame = make("badge", vs, fs, RIM)
    finish(frame, 50)
    out, edge = [frame], [(y, x) for x, y in CUORE[::-1]]
    top, seat, hole = (.845 - .100), (0, .540), .300

    def half(y):
        return float(np.interp(y, [e[0] for e in edge[:12]], [e[1] for e in edge[:12]])) - .085

    for y, high in ((.500, .055), (.210, .060), (-.090, .060), (-.375, .060)):
        for s in (1, -1):
            inner = math.sqrt(max(hole ** 2 - (y - seat[1]) ** 2, 0)) - .010 if abs(y - seat[1]) < hole else 0
            rows = [[place(s * k * x, k * (y + dy), h) for dy, h in ((-high / 2, -z * .4), (-high / 2, z * .30), (-high * .30, z * .42), (high * .30, z * .42), (high / 2, z * .30), (high / 2, -z * .4))] for x in (inner, half(y))]
            bar = sheet(rows, RIM, place.out * -1)
            finish(bar, 25)
            out.append(bar)
    # The collar that carries the emblem reaches up into the frame.
    collar = [plate(place, circle(hole * k, 28, seat[0], seat[1] * k), RIM, -z * .4, z * .50), plate(place, slab_of(hole * 2 * k, (top - seat[1] + .06) * k, y=(top + seat[1] + .06) / 2 * k), RIM, -z * .4, z * .46)]
    return out + collar


ALFASUD = [([(300, 165), (250, 158), (190, 165), (132, 205), (104, 250), (113, 285), (150, 301), (195, 290), (240, 248), (275, 200), (302, 163), (270, 222), (242, 280), (255, 301), (285, 285), (330, 250), (380, 200), (392, 168), (376, 160), (346, 190), (312, 250),
             (300, 288), (318, 300), (352, 282), (405, 245), (460, 200), (478, 170), (462, 162), (430, 190), (397, 255), (366, 320), (335, 364), (300, 377), (274, 362)], 27),
           ([(392, 248), (428, 268), (452, 270)], 20),
           ([(560, 238), (520, 229), (480, 240), (455, 270), (463, 300), (495, 303), (532, 278), (562, 234), (541, 283), (553, 307), (582, 294), (625, 255), (667, 202), (672, 238), (682, 278), (665, 305), (635, 308), (612, 292)], 26),
           ([(680, 292), (715, 262), (746, 233), (723, 280), (732, 305), (762, 293), (806, 235), (790, 283), (801, 305), (828, 292)], 25),
           ([(902, 236), (866, 232), (835, 255), (824, 288), (845, 309), (880, 294), (918, 248), (969, 196), (940, 258), (930, 294), (946, 310), (975, 295), (994, 272)], 26)]


@marked(2)
def alfasud_script(place, w, metal=RIM, z=.0032, tall=1.22):
    """The name in one flowing pen line, on a dark edge."""
    k = w / 910
    out = []
    for line, wide in ALFASUD:
        pts = [((x - 548) * k, (270 - y) * k * tall) for x, y in curve2(line, 2)]
        for material, more, low, high in ((TRIM, .0016, 0, z * .55), (metal, -.0002, z * .4, z)):
            out.append(stroke(place, pts, wide * k + more, material, low, high))
    return out


@marked(2)
def alfa_side(place, w, h):
    """The band across the rear pillar of the Super: black with bright ribs, and the word on a wider piece in its middle."""
    out = [plate(place, slab_of(w, h), RIM, 0, .0026), plate(place, slab_of(w - .004, h - .004), TRIM, .002, .0031)]
    for s in (1, -1):
        for x in (-.27, -.13, .13, .27):
            out.append(plate(place, slab_of(.0022, h * .24, x=x * w, y=s * h * .355), RIM, .003, .0037))
    wide = [(-.62, -.17), (-.50, -.24), (.50, -.24), (.62, -.17), (.62, .17), (.50, .24), (-.50, .24), (-.62, .17)]
    return out + [plate(place, [(x * w, y * h) for x, y in wide], RIM, .002, .0048), word(place, "SUPER", h * .17, TRIM, w * .96, .0045, .0056, .05, fine=1)]


# The shield of Porsche, half of it, per metre of its height, from the top around to the point.
CREST = [(0, .500), (.13, .497), (.27, .484), (.395, .458), (.378, .412), (.366, .355), (.366, .270), (.374, .170), (.376, .060), (.362, -.050), (.326, -.165), (.268, -.275), (.190, -.375), (.100, -.448), (0, -.500)]


@emblem
def porsche_crest(place, h, z=.0035, fine=True):
    """Porsche: a gold shield with the name, antlers and stripes in quarters, and the horse in the middle. Not `fine`: flat and without letters and antlers, for the middle of a wheel."""
    low, high = (z, z + .0006) if fine else (z, z)
    inner = [(x * .925, y * .945 - .002) for x, y in CREST]
    ys, xs = [-y for _, y in inner[3:]], [x for x, _ in inner[3:]]

    def side(y):
        return float(np.interp(-y, ys, xs))

    def bar(s, y0, y1, x0, gap=.012):
        """A stripe from x0 out to the edge of the shield."""
        line = [(x0, y0), *[(side(y) - gap, y) for y in np.linspace(y0, y1, 4)], (x0, y1)]
        return [(s * x * h, y * h) for x, y in line]

    top, middle, foot, heart = .318, -.030, -.395, .148
    out = [plate(place, scaled(flipped(CREST), h), YELLOW, 0, z)]
    if fine:
        out += [plate(place, [scaled(flipped(inner), h), scaled(flipped([(x * .97, y * .975) for x, y in inner]), h)], TRIM, z, z + .0003),
                word(place.moved(0, .404 * h), "PORSCHE", h * .078, TRIM, h * .56, z, high, .03, 1.1, fine=1)]
    # Red and black stripes: at the top on the right, at the foot on the left.
    for s, a, b in ((1, top, middle + .010), (-1, middle - .010, foot)):
        pitch = (a - b) / 6
        for k in range(6):
            out.append(plate(place, bar(s, a - pitch * (k + 1), a - pitch * k, .010), RED if k % 2 == 0 else TRIM, low, high))
    # The antlers of Wuerttemberg in the two others: a beam with points that stand up, three times.
    if fine:
        for s, a, b in ((-1, top, middle + .010), (1, middle - .010, foot)):
            pitch = (a - b) / 3
            for k in range(3):
                y = a - pitch * (k + .78)
                x1 = side(y) - .030
                x0 = max(.030, heart + .022 if abs(y + .035) < .205 else .030)
                if x1 - x0 < .05:
                    continue
                beam = [(x0, y + .012), (x0 + (x1 - x0) * .35, y - .006), (x0 + (x1 - x0) * .72, y + .004), (x1, y + .034)]
                out.append(stroke(place, [(s * u * h, v * h) for u, v in beam], [h * w for w in (.020, .022, .018, .007)], TRIM, low, high))
                for t in (.16, .44, .70):
                    u = x0 + (x1 - x0) * t
                    v = float(np.interp(u, [p[0] for p in beam], [p[1] for p in beam]))
                    out.append(stroke(place, [(s * u * h, v * h), (s * (u + .016) * h, (v + .058) * h)], [h * .017, h * .006], TRIM, low, high))
    # The arms of Stuttgart.
    arms = flipped([(0, .165), (heart, .165), (heart, -.075), (heart * .82, -.150), (heart * .45, -.205), (0, -.235)])
    out += [plate(place, scaled(arms, h), TRIM, low, high + .0002), plate(place, scaled(grown(arms, -.011), h), YELLOW, low, high + .0005)]
    return out + horse(place.moved(0, -.030 * h), h * .262, TRIM, high + (.0003 if fine else .0006), high + .0009)


HAND = [(-.150, .115), (-.118, .148), (.018, -.020), (.045, -.022), (.042, .030), (.075, .054), (.114, .020), (.130, -.018), (.143, .055), (.180, .076), (.220, .040), (.232, -.012), (.250, .038), (.290, .050),
        (.324, .010), (.372, -.140), (.390, -.250), (.356, -.360), (.278, -.444), (.178, -.482), (.090, -.454), (0, -.360), (-.110, -.178), (-.104, -.132), (-.060, -.122), (.012, -.200), (.016, -.150), (-.112, .035)]


@emblem
def ratp_hand(place, w, z=.0015):
    """The sign for a bus one enters with a ticket to stamp, 1983: a hand that touches a green spot."""
    h = w * 1.02
    out = [plate(place, slab_of(w, h, w * .20, 5), TRIM, 0, z), plate(place, slab_of(w * .965, h * .965, w * .185, 5), PLATE, 0, z * 1.4)]
    return out + [plate(place, circle(w * .205, 24, -w * .215, h * .185), GREEN, 0, z * 1.9), plate(place, scaled(HAND, w * .86, w * .02, h * .010), TRIM, 0, z * 2.5)]


@marked(2)
def ratp_word(place, w, h, material, z=.0015):
    """The mark of the Paris transport board, 1976: heavy leaning letters that grow into each other. The leg of the R runs into the A, whose right side is the stem of the T;
    thin slits part the rest. Each piece is a clean outline in heights of the letters, stretched to the width and leant afterwards."""
    k = (w / h - .30) / 2.875

    def piece(*rings):
        out = []
        for ring in rings:
            pts = rounded([p if len(p) > 2 else (*p, 0) for p in ring], 0, 5)
            pts = [p for n, p in enumerate(pts) if (p - pts[n - 1]).length > 1e-6]
            out.append([(p.x * k * h + (.42 * p.y - .5 * w / h) * h, (p.y - .5) * h) for p in pts])
        return plate(place, out if len(out) > 1 else out[0], material, 0, z)
    return [piece([(0, 0), (.29, 0), (.29, .44), (0, .44)]), piece([(0, .43), (.77, .43, .22), (.77, 1, .26), (0, 1)], [(.29, .62), (.49, .62, .04), (.49, .75, .04), (.29, .75)]),
            piece([(.533, 0), (1.05, 0), (1.10, .15), (1.50, .15), (1.50, .40), (.95, .40), (.845, .12), (.79, .12), (.63, .44), (.29, .44)]),
            piece([(.965, .455), (1.15, .455), (1.25, .64), (1.32, .455), (1.46, .455), (1.46, .685), (1.30, .685), (1.30, 1), (1.09, 1)]),
            piece([(1.49, 0), (1.82, 0), (1.82, .74), (1.49, .74)]), piece([(1.345, .73), (2.30, .73), (2.30, 1), (1.345, 1)]), piece([(2.02, 0), (2.31, 0), (2.31, .685), (2.02, .685)]),
            piece([(2.30, .27), (2.875, .27, .26), (2.875, 1, .30), (2.345, 1), (2.345, .73), (2.57, .73, .05), (2.57, .52, .05), (2.30, .52)])]


@marked(2)
def renault_word(place, w, h, material, z=.0015):
    """RENAULT as the maker wrote it in the eighties: tall capitals with heavy stems and hairlines. Each letter in heights of its own, beginning at x = 0."""
    t = .055
    def bar(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    def stem(x): return bar(x, x + .25, 0, 1)
    def beak(x, y, out, up): return [(x, y), (x + out * .035, y + up * .27), (x - out * .010, y + up * .27), (x - out * .13, y + up * t), (x - out * .13, y)][::1 if out * up > 0 else -1]
    bowl = [[(.29, 1), (.50, 1), (.63, .96), (.71, .87), (.72, .76), (.70, .64), (.62, .54), (.50, .49), (.29, .49)], [(.29, 1 - t), (.41, 1 - t), (.46, .89), (.47, .76), (.46, .61), (.41, .49 + t), (.29, .49 + t)]]
    cup = [(.06, 1), (.31, 1), (.31, .24), (.34, .12), (.42, .065), (.53, .07), (.62, .14), (.655, .26), (.655, 1), (.71, 1), (.71, .25), (.66, .09), (.56, .005), (.41, -.015), (.23, .01), (.11, .09), (.06, .22)]
    word_ = [(.88, [stem(.06), bowl, bar(0, .10, 1 - t, 1), bar(0, .40, 0, t), [(.36, .52), (.60, .52), (.88, 0), (.61, 0)]]),
             (.70, [stem(.06), bar(0, .62, 1 - t, 1), bar(0, .64, 0, t), bar(.30, .50, .48, .48 + t), bar(.47, .51, .36, .65), beak(.62, 1, 1, -1), beak(.65, 0, 1, 1)]),
             (.86, [[(0, 1), (.29, 1), (.76, 0), (.71, 0), (.50, 0)], bar(.09, .09 + t, 0, .84), bar(0, .25, 0, t), bar(.705, .76, 0, 1), bar(.60, .86, 1 - t, 1)]),
             (.98, [[(.35, 1), (.50, 1), (.92, 0), (.65, 0)], [(.35, 1), (.42, .94), (.145, 0), (.09, 0)], bar(.18, .56, .30, .30 + t), bar(0, .25, 0, t), bar(.57, .98, 0, t)]),
             (.82, [cup, bar(0, .38, 1 - t, 1), bar(.56, .82, 1 - t, 1)]),
             (.68, [stem(.06), bar(0, .38, 1 - t, 1), bar(0, .62, 0, t), beak(.63, 0, 1, 1)]),
             (.78, [bar(.265, .515, 0, 1), bar(.04, .74, 1 - t, 1), bar(.17, .61, 0, t), beak(.74, 1, 1, -1), beak(.04, 1, -1, -1)])]
    gap = .035
    k = w / (sum(long for long, _ in word_) + gap * (len(word_) - 1))
    out, x = [], -w / 2
    for long, pieces in word_:
        for piece in pieces:
            rings = piece if isinstance(piece[0], list) else [piece]
            rings = [[(x + a * k, (b - .5) * h) for a, b in ring] for ring in rings]
            out.append(plate(place, rings if len(rings) > 1 else rings[0], material, 0, z))
        x += (long + gap) * k
    return out


@emblem
def bus_lozenge(place, h, z=.012):
    """Renault's lozenge as the buses of 1983 wore it: an open band of dark plastic with bright lines, and the paint in its middle."""
    ring = [(0, -h / 2), (h * .41, 0), (0, h / 2), (-h * .41, 0)]
    out = [stroke(place, scaled(ring, .775), h * .150, TRIM, 0, z, True)]
    return out + [stroke(place, scaled(ring, k), h * .012, RIM, z, z + .0012, True) for k in (.93, .775, .62)]


# Pen lines of the figures on the boot lid of a Mercedes of the 1970s, wide and upright: (points, closed); 0 to 1 across and upwards.
MB_TWO = [(.085, .660), (.095, .780), (.170, .860), (.300, .893), (.660, .893), (.810, .865), (.885, .770), (.885, .660), (.810, .565), (.560, .460), (.260, .330), (.140, .220), (.108, .107), (.990, .107)], False
MB_ZERO = [(.095, .320), (.150, .185), (.290, .115), (.710, .115), (.850, .185), (.905, .320), (.905, .680), (.850, .815), (.710, .885), (.290, .885), (.150, .815), (.095, .680)], True
MB_D = [(.095, .112), (.640, .112), (.800, .165), (.890, .300), (.905, .500), (.890, .700), (.800, .835), (.640, .888), (.095, .888)], True


@marked(2)
def type_220d(place, w=.227, h=.0232, metal=CHROME, z=.0046):
    """The type on the boot lid of the W115: wide figures standing on a thin bar."""
    out = []
    for (line, closed), x0, x1 in ((MB_TWO, .054, .222), (MB_TWO, .283, .451), (MB_ZERO, .513, .681), (MB_D, .765, .930)):
        pts = [((x0 + (x1 - x0) * x - .5) * w, y * h) for x, y in line]
        n, wide = len(pts), []
        for i in range(n):
            a, b = (pts[i - 1], pts[(i + 1) % n]) if closed else (pts[max(i - 1, 0)], pts[min(i + 1, n - 1)])
            steep = abs(b[1] - a[1]) / max(math.hypot(b[0] - a[0], b[1] - a[1]), 1e-9)
            wide.append(.0047 + .0014 * steep)
        out += [stroke(place, pts, [e + .0012 for e in wide], TRIM, 0, z * .35, closed), stroke(place, pts, wide, metal, z * .30, z * .72, closed), stroke(place, pts, [e * .42 for e in wide], metal, z * .70, z, closed)]
    y = -.0034
    out += [plate(place, slab_of(w + .0010, .0066, y=y), TRIM, 0, z * .35), plate(place, slab_of(w, .0054, y=y), metal, z * .30, z * .75), plate(place, slab_of(w - .001, .0022, y=y), metal, z * .72, z)]
    return out


# The script "VW 1300" upright, in heights of its letters: V, W, 1, 3 and the two noughts (outline, hole), and the line that ties their feet together.
VW_1300 = [[[(0, 0), (.42, 0), (1.02, 1), (.87, 1), (.47, .30), (.26, 1), (-.31, 1)]],
           [[(1.55, 0), (1.94, 0), (2.21, .46), (2.42, 0), (2.90, 0), (3.32, 1), (3.17, 1), (2.82, .30), (2.59, 1), (2.04, 1), (1.93, .32), (1.71, 1), (1.14, 1)]],
           [[(4.42, 0), (5.05, 0), (5.03, 1), (4.40, 1)]],
           [[(5.65, 0), (6.10, -.06), (6.60, -.08), (7.10, -.05), (7.44, 0), (7.38, .45), (7.24, .52), (7.36, .59), (7.30, .98), (6.85, 1.06), (6.37, 1.08), (5.95, 1.05), (5.57, .97), (5.57, .64), (6.20, .64), (6.20, .84), (6.76, .84),
             (6.76, .61), (6.38, .61), (6.38, .43), (6.78, .43), (6.78, .16), (6.23, .16), (6.23, .36), (5.67, .36)]],
           *[[[(x, 0), (x + .40, -.06), (x + .85, -.08), (x + 1.35, -.05), (x + 1.74, 0), (x + 1.72, 1), (x + 1.30, 1.06), (x + .85, 1.08), (x + .40, 1.06), (x, 1)], [(x + .60, .14), (x + 1.16, .14), (x + 1.16, .87), (x + .60, .87)]] for x in (7.98, 10.24)],
           *[[[(a, .02), (b, .02), (b, .18), (a, .18)]] for a, b in ((.44, 1.57), (2.88, 4.43), (5.04, 5.66), (7.40, 7.99), (9.70, 10.25))]]


@marked(2)
def vw_1300(place, w, h, lean=.36, material=CHROME, z=.0050, edge=.0022):
    """The script on the engine's lid, w long along its foot and with letters h tall. A black edge, wider below, sets it off from pale paint: its
    normals point into the car, so that no light falls on it."""
    k = w / 11.98
    put = lambda line: [(x * k + lean * (y - .5) * h - w / 2, (y - .5) * h) for x, y in line]
    out = []
    for loops in VW_1300:
        loops = [put(line) for line in loops]
        dark = [[(x + edge * .15, y - edge * .45) for x, y in grown(line, -edge if i else edge)] for i, line in enumerate(loops)]
        for lines, m, low, high in ((dark, TRIM, 0, z * .42), (loops, material, z * .36, z)):
            vs = [Vector(p) for line in lines for p in line]
            n = [0] + [len(line) for line in lines]
            v, _, f, *_ = delaunay_2d_cdt(vs, [(sum(n[:i + 1]) + j, sum(n[:i + 1]) + (j + 1) % len(line)) for i, line in enumerate(lines) for j in range(len(line))], [], 1, 1e-7)
            f = [t for t in f if sum(within(line, sum((v[i] for i in t), Vector((0, 0))) / len(t)) for line in lines) % 2]
            out.append(raised(place, [tuple(p) for p in v], f, m, low, high))
            if m == TRIM:
                out[-1].data.normals_split_custom_set([tuple(-q.vector) for q in out[-1].data.corner_normals])
    return out


# The slab letters of the name and the square figures of the type, in heights of a capital: (outline, holes) from the left, and how wide each stands.
VOLVO = {"V": (1.10, [(0, 1), (.62, 1), (.62, .85), (.53, .85), (.715, .40), (.90, .85), (.81, .85), (.81, 1), (1.20, 1), (1.20, .85), (1.10, .85), (.74, 0), (.48, 0), (.10, .85), (0, .85)]),
         "L": (1.02, [(0, 0), (1.02, 0), (1.02, .42), (.87, .42), (.80, .16), (.52, .16), (.52, .85), (.65, .85), (.65, 1), (0, 1), (0, .85), (.14, .85), (.14, .15), (0, .15)]), "O": (1.06, None)}
TYPE_245 = [(0, [[(0, .67), (.21, .71), (.21, .80), (.93, .80), (.93, .60), (0, .60, .10), (0, 0), (1.14, 0), (1.14, .20), (.21, .20), (.21, .40), (1.14, .40, .12), (1.14, 1, .14), (0, 1, .10)]]),
            (1.21, [[(0, .15), (.70, .15), (.70, 0), (.92, 0), (.92, .15), (1.06, .15), (1.06, .33), (.92, .33), (.92, 1), (.68, 1), (0, .34)], [(.29, .33), (.70, .33), (.70, .73)]]),
            (2.35, [[(0, 0), (1.10, 0, .14), (1.10, .60, .12), (.21, .60), (.21, .80), (1.06, .80), (1.06, 1), (0, 1, .05), (0, .41), (.89, .41), (.89, .20), (0, .20)]]),
            (3.80, [[(0, 0), (1.20, 0, .26), (1.20, 1, .26), (0, 1)], [(.21, .19), (.98, .19, .08), (.98, .81, .08), (.21, .81)]]), (5.12, [[(0, 0, .05), (1.08, 0), (1.08, .19), (.21, .19), (.21, 1), (0, 1)]])]


def with_edge(place, loops, metal, z, edge=.0010):
    """A letter with a bright face on a dark body that shows around it. loops: its outline, then its holes."""
    flat = [[tuple(p[:2]) for p in loop] for loop in loops]
    outer = [grown(loop, edge if i == 0 else -edge) for i, loop in enumerate(flat)]
    return [plate(place, outer if len(outer) > 1 else outer[0], TRIM, 0, z * .62), plate(place, flat if len(flat) > 1 else flat[0], metal, z * .5, z)]


@marked(2)
def volvo_name(place, w, tall=.176, metal=RIM, z=.0040, edge=.0010, n=16):
    """VOLVO in the maker's slab letters. w: its width, tall: its height as a share of that."""
    out, x, long = [], 0, 2 * VOLVO["V"][0] + 2 * VOLVO["O"][0] + VOLVO["L"][0] + .02
    kx, ky = w / long, w * tall
    for c in "VOLVO":
        step, line = VOLVO[c]
        loops = [line] if line else [circle(.53, n, .52, .5, .52), circle(.19, n, .52, .5, .35)]
        out += with_edge(place, [[((x + p[0] - long / 2) * kx, (p[1] - .5) * ky) for p in loop] for loop in loops], metal, z, edge)
        x += step
    return out


@marked(2)
def volvo_245(place, w, z=.0045):
    """245 DL as the cars of 1981 on wore it: square figures, bright on a dark body, joined by a low bar."""
    k = w / 6.20
    out = [plate(place, slab_of(5.6 * k, .17 * k, x=.12 * k, y=-.24 * k), TRIM, 0, z * .45)]
    for x, loops in TYPE_245:
        out += with_edge(place, [[((x + p.x - 3.10) * k, (p.y - .5) * k) for p in rounded([(*q[:2], q[2] if len(q) > 2 else .012) for q in loop], .012, 3)] for loop in loops], RIM, z)
    return out


@emblem
def iron_mark(place, size=.076, z=.006):
    """The old sign for iron with the name across it, bright lines on a square black plate, as in the middle of the grille."""
    k = size / .076
    out = [plate(place, [slab_of(size, size * .97, .0060 * k), slab_of(size - .0048 * k, size * .97 - .0048 * k, .0042 * k)], RIM, -.004, z), plate(place, slab_of(size - .003 * k, size * .97 - .003 * k, .005 * k), TIRE, -.004, z - .0012)]
    low, high = z - .0013, z - .0004
    for r, a, b in ((.0225, 40, -300), (.0158, 0, -360)):
        out.append(stroke(place, [(r * k * math.cos(t), r * k * math.sin(t)) for t in np.linspace(math.radians(a), math.radians(b), 31)][:31 if r > .02 else 30], .0010 * k, RIM, low, high, r < .02))
    out.append(stroke(place, [(x * k * .001, y * k * .001) for x, y in ((11.4, 19.4), (15.0, 22.9), (11.6, 26.5), (23.6, 26.5), (23.6, 14.5), (19.9, 18.1), (17.2, 14.5))], .0010 * k, RIM, low, high))
    band = lambda d: slab_of((.0560 - d) * k, (.0166 - d) * k, (.0082 - d / 2) * k, 5)
    return out + [plate(place, [band(0), band(.0018)], RIM, low, high + .0004), plate(place, band(.0017), TIRE, low, high + .0002)] + volvo_name(place.moved(0, 0, high), .0465, .215, RIM, .0008, .0001, 12)


@emblem
def volvo_hub(place, r, z=.0012):
    """The V with serifs in the middle of the hubcap, its left arm the broad one."""
    v = [(-.72, .54), (-.72, .42), (-.58, .40), (-.08, -.58), (.10, -.58), (.54, .40), (.72, .42), (.72, .54), (.18, .54), (.18, .42), (.32, .40), (.12, -.10), (-.14, .40), (-.02, .42), (-.02, .54)]
    return [plate(place, scaled(v, r), RIM, 0, z)]


@emblem
def audi_rings(place, r, step, metal=RIM, z=.005, n=36, thick=.0062, flat=False):
    """Audi: four rings in a row, each hooked into the next. r: their outer radius; step: from one middle to the next. flat: pressed into sheet metal."""
    out = []
    for k in range(4):
        x, up = (k - 1.5) * step, (k % 2) * z * .10
        rows = [(r, z), (r - thick, z)] if flat else [(r, 0), (r - thick * .12, z * .65 + up), (r - thick * .5, z + up), (r - thick * .88, z * .65 + up), (r - thick, 0)]
        out.append(finish_flat(sheet([[place(x + a * math.cos(TAU * i / n), a * math.sin(TAU * i / n), h) for a, h in rows] for i in range(n + 1)], metal, -place.out)))
    return out


# The lettering of the 1970s and 80s in millimetres from its lower left corner: (outline, holes), or an oval or an eight.
AUDI_NAME = [([(0, 0), (10, 0), (16.5, 2.6), (44, 2.6), (48.5, 0), (63.5, 0), (32.5, 23.4), (17, 23.4), (20.5, 19.6)], [[(22.5, 8), (38, 8), (28.3, 15.4)]]),
             ([(54.5, 16), (65, 16), (66.4, 9.2), (69, 6.7), (74, 5.5), (79, 6.1), (82.4, 8.6), (83, 16), (94, 16), (94, 8.4), (91, 3.4), (85, .7), (76, 0), (67, .8), (60, 3.6), (56.4, 8.6)], []),
             ("oval", 115, 9.6, 18.4, 9.8, 9.2, 4.6), ([(98.3, 24.2), (115.5, 23.8), (125, 18.6), (133.4, 10.6), (125, 10.2), (109, 19.2), (103.5, 20.0)], []),
             ([(136, 17.8), (146.5, 17.8), (147.5, 0), (137, 0)], [])]
AUDI_80 = [("eight", 186), ("oval", 227.5, 12.4, 21.5, 12.8, 12.6, 6.6)]
AUDI_GL = [([(41.5, 22.6), (41.5, 17.6), (22, 17.8), (14, 15.8), (9.8, 11.8), (14, 8.2), (22, 6.0), (33, 5.6), (33, 8.8), (21.5, 8.8), (21.5, 12.4), (41.5, 12.4), (41.5, .4), (33, .2), (22, .2), (10, 2.2), (2.4, 7), (0, 11.8), (2.4, 16.8), (10, 21.4), (22, 23.4)], []),
           ([(50.5, 22.6), (57.2, 22.6), (57.2, 5.2), (75.5, 5.2), (75.5, .4), (50.5, .4)], [])]


def audi_letters(place, shapes, long, high, metal, z):
    """Satin letters on a dark edge."""
    out, mm = [], .001
    for shape in shapes:
        if shape[0] == "oval":
            _, x, y, rx, ry, qx, qy = shape
            loops = [circle(rx, 28, x, y, ry), circle(qx, 20, x, y, qy)]
        elif shape[0] == "eight":
            x = shape[1]
            side = [(0, 25), (8, 24.6), (15, 22.6), (18.6, 18.6), (17.6, 15.2), (14.6, 12.9), (18.6, 10.4), (20.2, 6.8), (17.6, 2.9), (10, .2), (0, -.4)]
            loops = [[(x + a, b) for a, b in side] + [(x - a, b) for a, b in side[-2:0:-1]], circle(5.6, 14, x, 18.2, 2.7), circle(6.4, 14, x, 6.7, 2.9)]
        else:
            loops = [shape[0]] + shape[1]
        loops = [[((x - long / 2) * mm, (y - high / 2) * mm) for x, y in loop] for loop in loops]
        wide = [grown(loops[0], .0014)] + [grown(loop, -.0009) for loop in loops[1:]]
        out += [plate(place, wide, TRIM, 0, z * .55), plate(place, loops, metal, z * .5, z)]
    return out


@marked(2)
def audi_80(place, metal=RIM, z=.0042):
    """The name on the boot lid: 249 mm long, the A 23 mm high. place: the middle of it."""
    return audi_letters(place, AUDI_NAME + AUDI_80, 249, 23.4, metal, z)


@marked(2)
def audi_gl(place, metal=RIM, z=.0042):
    """The trim at the other end of the lid."""
    return audi_letters(place, AUDI_GL, 75.5, 23.4, metal, z)


def rr_pair(place, h, material, z0, z1):
    """The two letters R that share their middle: the second one stands a little lower and to the right. h: from the top of the first to the foot of the second."""
    k = h / 1.26
    stem, bowl = [(.02, 0), (.30, 0), (.30, .05), (.235, .07), (.235, .93), (.30, .95), (.30, 1), (.02, 1), (.02, .95), (.085, .93), (.085, .07), (.02, .05)], []
    outer = [(.23, 1), (.42, 1), (.55, .965), (.625, .885), (.645, .77), (.625, .655), (.55, .575), (.42, .54), (.23, .54)]
    inner = [(.23, .945), (.38, .945), (.455, .915), (.49, .85), (.495, .77), (.485, .685), (.445, .62), (.38, .595), (.23, .595)]
    leg = [(.315, .56), (.455, .56), (.655, .06), (.71, .045), (.71, 0), (.53, 0)]
    out = []
    for dx, dy in ((-.475, -.37), (-.235, -.63)):
        at_ = lambda ring: [((x + dx) * k, (y + dy) * k) for x, y in ring]
        out += [plate(place, at_(stem), material, z0, z1), plate(place, [at_(outer), at_(inner)], material, z0, z1), plate(place, at_(leg), material, z0, z1)]
    return out


@emblem
def rolls(place, h, z=.0022):
    """Rolls-Royce: the upright plate of the radiator, with the two letters between the names."""
    w = h * .47
    out = [plate(place, slab_of(w, h, w * .03, 2), CHROME, 0, z)]
    ink = (z - .0002, z + .0003)
    out.append(plate(place, [slab_of(w * .93, h * .955), slab_of(w * .88, h * .925)], TRIM, *ink))
    for y in (.325, -.325):
        out.append(plate(place, slab_of(w * .88, h * .012, 0, 0, 0, y * h), TRIM, *ink))
    out += rr_pair(place, h * .50, TRIM, *ink)
    return out + [word(place.moved(0, s * h * .393), t, h * .085, TRIM, w * .70, *ink, bold=.03) for s, t in ((1, "ROLLS"), (-1, "ROYCE"))]


@emblem
def rolls_hub(place, r, z=.0014):
    """The two letters in the middle of a wheel cover, on a black disc that belongs to the wheel."""
    return rr_pair(place, r * 1.30, RIM, 0, z)


@emblem
def corniche(place, w, h):
    """The name on the boot: thin dark capitals on a silver plate with a fine frame line."""
    out = [plate(place, slab_of(w, h, h * .12, 3), RIM, 0, .0030), plate(place, [slab_of(w * .962, h * .84, h * .07, 2), slab_of(w * .940, h * .742, h * .05, 2)], BLACK, .0028, .0034)]
    return out + [word(place, "CORNICHE", h * .54, BLACK, w * .85, .0028, .0036, bold=.008)]


@emblem
def spirit(foot, h):
    """The Spirit of Ecstasy: a woman who leans into the wind with her head low, her arms stretched back inside the gown, which stands up behind her like two wings.
    She is on a stepped round base over a thin square plate. h: from the foot of the base to the tips of the wings. Drawn in 120ths of it: x to the side, y ahead, z up from her feet."""
    foot, mm = Vector(foot), h / 120

    def p(x, y, z):
        return foot + Vector((x, y, z + 15)) * mm

    def loft(rings, sides):
        """Ovals above each other: height, middle, half width, how far they reach ahead and back, and how far the front stands higher."""
        vs = [p(w * math.cos(a), y + (f if math.sin(a) > 0 else b) * math.sin(a), z + tilt * math.sin(a)) for z, y, w, f, b, tilt in rings for a in np.linspace(0, TAU, sides, False)]
        fs = [[j * sides + i, j * sides + (i + 1) % sides, (j + 1) * sides + (i + 1) % sides, (j + 1) * sides + i] for j in range(len(rings) - 1) for i in range(sides)]
        return solid(make("figure", vs, fs + [list(range(sides)), list(range((len(rings) - 1) * sides, len(rings) * sides))], CHROME))
    out = [loft([(-1, 0, 11, 11, 11, 0), (2.5, 0, 8.2, 8, 8.5, 0), (6, 0, 5.6, 5.6, 6.4, 0), (14, .4, 4.9, 5.2, 6, 0), (24, 1.6, 5.4, 5.6, 6.2, 0), (31, .8, 5.7, 5.4, 6.8, 0), (38, -1.6, 6.6, 6, 9.4, 0), (45, -3.4, 7.6, 6.8, 10.4, 1), (51, -1.2, 6.9, 6.4, 8, 2.5),
                 (56, 4, 5.9, 5.8, 6.4, 3.5), (61, 10.5, 6.8, 6.4, 6.4, 3.5), (65.5, 17, 7.8, 5.8, 6.2, 2), (69, 22, 5.0, 4, 4.6, 0), (70.5, 26, 2.6, 2.8, 3, -1)], 10),
           loft([(64.5, 33, 1.8, 2, 2, 0), (67, 33, 3.8, 4.6, 4.2, 0), (71, 32.4, 4.7, 5.6, 6.2, 0), (75, 31, 4.6, 4.6, 6.6, 0), (78, 29.4, 2.6, 2.4, 4.2, 0)], 9)]
    arm = smooth_line([(5.5, 17, 67), (11, 8.5, 73), (17, -1, 82), (23, -13, 94), (28.5, -26, 104), (30, -31, 105)], 2)
    hem = smooth_line([(3, 0, 50), (7.5, -10, 55), (13, -18.5, 63), (20, -26, 77), (26, -31.5, 93), (30, -32, 104.5)], 2)
    m, k = len(arm), 7
    for s in (1, -1):
        front, back_ = [], []
        for i in range(m):
            for j in range(k):
                u = j / (k - 1)
                q = arm[i].lerp(hem[i], u)
                belly = 4.6 * math.sin(math.pi * u) * math.sin(math.pi * min(1, .12 + i / m))
                fold = 1.0 * math.cos(j * math.pi) * min(1, i / 2) * (0 if j in (0, k - 1) else 1) * (1 - .5 * i / m)
                push = Vector((.62, -.42, -.66))
                q = q + push * (belly + fold)
                front.append(q - push * .9)
                back_.append(q + push * .9)
        a, cell = len(front), lambda i, j: i * k + j
        fs = [[cell(i, j), cell(i, j + 1), cell(i + 1, j + 1), cell(i + 1, j)] for i in range(m - 1) for j in range(k - 1)]
        fs += [[v + a for v in reversed(f)] for f in fs]
        edge = [cell(i, 0) for i in range(m)] + [cell(m - 1, j) for j in range(1, k)] + [cell(i, k - 1) for i in range(m - 2, -1, -1)] + [cell(0, j) for j in range(k - 2, 0, -1)]
        fs += [[u, v, v + a, u + a] for u, v in zip(edge, edge[1:] + edge[:1])]
        out.append(solid(make("wing", [p(s * v.x, v.y, v.z) for v in front + back_], fs, CHROME)))
        out.append(tube([p(s * v.x, v.y, v.z) for v in arm[:-1:2]], 2.3 * mm, CHROME, 5))
    out.append(turned([(-15 * mm, 24 * mm), (-10 * mm, 25 * mm), (-8.8 * mm, 22 * mm), (-6.4 * mm, 21 * mm), (-5.2 * mm, 23 * mm), (-2.8 * mm, 22 * mm), (-1.6 * mm, 17 * mm), (-.4 * mm, 11 * mm)], 18, CHROME, p(0, 0, 0), (0, 0, 1)))
    out.append(box(p(0, 0, -9.4), (46 * mm, 46 * mm, 1.6 * mm), CHROME, 0, rot=(0, 0, math.pi / 4)))
    for o in out:
        finish(o, 48)
    return out


def _bar(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _egg(x, y, rx, ry, n=16):
    return [(x + rx * math.cos(TAU * i / n), y + ry * math.sin(TAU * i / n)) for i in range(n)]


# The letters of "Trafic", in heights of the capital: (width, pieces). A piece is an outline, or an outline with a hole.
TRAFIC = [(.90, [_bar(.30, .60, 0, .90), _bar(.16, .74, 0, .13), [(0, 1), (0, .66), (.10, .66), (.16, .84), (.74, .84), (.80, .66), (.90, .66), (.90, 1)]]),
          (.66, [_bar(.08, .34, 0, .70), _bar(0, .44, 0, .12), _bar(0, .34, .58, .70), [(.34, .36), (.40, .50), (.47, .50), (.50, .42), (.62, .42), (.65, .56), (.60, .68), (.50, .72), (.40, .67), (.34, .58)]]),
          (.72, [_bar(.38, .62, .06, .52), [(.38, .52), (.62, .52), (.59, .64), (.50, .71), (.34, .73), (.16, .70), (.06, .60), (.06, .48), (.22, .48), (.27, .58), (.34, .60), (.38, .57)], [(.56, .10), (.62, .11), (.72, .11), (.72, 0), (.52, -.02), (.42, .06)],
                 [[(.38, .44), (.20, .42), (.05, .34), (0, .20), (.04, .06), (.15, -.02), (.28, -.01), (.38, .06)], [(.38, .34), (.29, .31), (.25, .22), (.27, .13), (.33, .11), (.38, .15)]]]),
          (.52, [_bar(.10, .36, 0, .78), _bar(.02, .48, 0, .12), _bar(0, .54, .58, .70), [(.10, .76), (.36, .76), (.38, .87), (.44, .90), (.52, .84), (.66, .84), (.68, .96), (.58, 1.03), (.40, 1.04), (.22, .99), (.13, .90)]]),
          (.46, [_bar(.10, .36, 0, .70), _bar(.02, .44, 0, .12), _bar(.02, .36, .58, .70), _egg(.23, .87, .145, .115, 12)]),
          (.62, [[(.60, .24), (.55, .08), (.42, -.01), (.28, -.02), (.12, .04), (.02, .18), (0, .35), (.03, .53), (.13, .67), (.30, .73), (.46, .71), (.58, .61), (.59, .47), (.42, .45), (.39, .58), (.33, .61), (.28, .56), (.26, .36), (.28, .19), (.35, .12), (.44, .14), (.50, .25)]])]


@marked(2)
def trafic_word(place, w, h, metal=RIM, z=.0060, edge=.0030):
    """The name on the tail: heavy letters with square feet, satin on a dark outline that holds them together."""
    gap = .035
    k = w / (sum(long for long, _ in TRAFIC) + gap * (len(TRAFIC) - 1))
    out, x = [], -w / 2
    for long, pieces in TRAFIC:
        for piece in pieces:
            rings = piece if isinstance(piece[0], list) else [piece]
            rings = [[(x + a * k, (b - .5) * h) for a, b in ring] for ring in rings]
            out += [plate(place, grown(rings[0], edge), TRIM, -.002, z * .60), plate(place, rings if len(rings) > 1 else rings[0], metal, z * .50, z)]
        x += (long + gap) * k
    return out


@marked(1)
def renault_plate(place, w, h, paper=RIM, ink=TRIM, rim=None, z=.0050):
    """RENAULT on a long plate with a thin raised frame."""
    rim = paper if rim is None else rim
    outer = slab_of(w, h, h * .16)
    out = [plate(place, grown(outer, .0012), TRIM, -.003, z * .55), plate(place, outer, paper, 0, z), stroke(place, slab_of(w - .0040, h - .0040, h * .13), .0022, rim, z, z + .0009, True)]
    return out + renault_word(place, w * .875, h * .64, ink, z + .0010)


@marked(1)
def trafic_payload(place, w, h, text="1000", z=.0045):
    """T1000: narrow leaning letters with heavy stems on a satin plate."""
    lean, high = .16, h * .66

    def put(pieces, x):
        rings = pieces if isinstance(pieces[0], list) else [pieces]
        return [[(x + (a + lean * (b - .5)) * high, (b - .5) * high) for a, b in ring] for ring in rings]
    tee = [_bar(.16, .36, 0, 1), _bar(.06, .46, 0, .06), [(0, 1), (0, .74), (.04, .74), (.10, .93), (.42, .93), (.48, .74), (.52, .74), (.52, 1)]]
    one = [_bar(.12, .32, 0, 1), _bar(.03, .41, 0, .06), [(.12, 1), (.02, .88), (.02, .83), (.12, .86)]]
    zero = [[_egg(.27, .5, .27, .52, 20), _egg(.27, .5, .075, .45, 20)]]
    glyphs, widths = [tee] + [one if c == "1" else zero for c in text], [.66] + [.46 if c == "1" else .585 for c in text]
    x = -sum(widths) * high / 2 + .02 * high
    out = [plate(place, slab_of(w + .0016, h + .0016, h * .14), TRIM, -.003, z * .7), plate(place, slab_of(w, h, h * .13), RIM, 0, z)]
    for glyph, long in zip(glyphs, widths):
        for piece in glyph:
            rings = put(piece, x)
            out.append(plate(place, rings if len(rings) > 1 else rings[0], TRIM, z, z + .0008))
        x += long * high
    return out


# The shield of Abarth, right half, per its height: the outer edge and the white line inside it.
ABARTH = [(0, .500), (.060, .495), (.117, .483), (.175, .459), (.223, .430), (.262, .436), (.315, .446), (.372, .404), (.425, .357), (.405, .290), (.386, .228), (.408, .182), (.425, .143), (.402, .080), (.400, .010), (.405, -.050), (.394, -.145),
          (.352, -.250), (.300, -.313), (.234, -.368), (.117, -.424), (0, -.500)]
ABARTH_IN = [(0, .451), (.060, .446), (.128, .430), (.180, .404), (.236, .366), (.287, .411), (.387, .342), (.347, .262), (.338, .208), (.372, .143), (.343, .057), (.350, -.060), (.334, -.140), (.300, -.215), (.234, -.283), (.106, -.357), (0, -.412)]
CLAW = [(.052, .213), (.190, .172), (.234, .036), (.092, .008), (.092, .036), (.192, .064), (.186, .106), (.096, .110), (.048, .142), (.110, .152)]


def bent_word(place, text, height, width, radius, material, z0, z1, bold=.03):
    """Raised lettering along an arch: `place` is the middle of its middle line."""
    vs, fs = letters(text, bold, 1.0, 0.0, 1)
    long = max(x for x, _ in vs)
    turned = []
    for x, y in vs:
        a, r = (x / long - .5) * width / radius, radius + (y - .5) * height
        turned.append((math.sin(a) * r, math.cos(a) * r - radius))
    return raised(place, turned, fs, material, z0, z1)


@emblem
def abarth(place, h, z=.0045, edge=TRIM):
    """The shield of Abarth: blue head with the name, gold and red field, and the scorpion."""
    whole = lambda half, k=h: [(x * k, y * k) for x, y in half] + [(-x * k, y * k) for x, y in half[-2:0:-1]]
    field = grown(whole(ABARTH_IN), -h * .017)
    arch = lambda x: h * .300 - 1.05 * x * x / h
    slope = lambda x: h * -.012 + .585 * x
    head = clipped(field, lambda p: p[1] - arch(p[0]) - h * .006)
    body = clipped(field, lambda p: arch(p[0]) - h * .006 - p[1])
    out = [plate(place, whole(ABARTH), edge, 0, z), plate(place, whole(ABARTH_IN), PLATE, z - .001, z + .0002),
           plate(place, head, BLUE, z, z + .0005), plate(place, clipped(body, lambda p: p[1] - slope(p[0]) - h * .004), YELLOW, z, z + .0005), plate(place, clipped(body, lambda p: slope(p[0]) - p[1] - h * .004), RED, z, z + .0005)]
    up = z + .0005
    out.append(bent_word(place.moved(0, h * .374), "ABARTH", h * .090, h * .470, h * .50, PLATE, up, up + .0004))
    beast = [[(x * h, y * h) for x, y in CLAW], [(-x * h, y * h) for x, y in reversed(CLAW)], [(x * h, y * h) for x, y in ((-.050, .030), (.050, .030), (.058, -.018), (-.058, -.018))],
             [(x * h, y * h) for x, y in ((-.052, -.034), (.052, -.034), (.030, -.150), (-.012, -.160))]]
    for part in beast:
        out += [plate(place, grown(part, h * .010), PLATE, up, up + .0003), plate(place, part, BLUE, up, up + .0006)]
    sting = curve2([(x * h, y * h) for x, y in ((.006, -.168), (-.010, -.225), (-.060, -.262), (-.122, -.262), (-.172, -.222), (-.196, -.160))], 2)
    n = len(sting) - 1
    pen = [h * (.044 - .022 * i / n) for i in range(n + 1)]
    out += [stroke(place, sting, [w + h * .020 for w in pen], PLATE, up, up + .0003), stroke(place, sting, pen, BLUE, up, up + .0006)]
    for s in (-1, 1):
        for i in range(4):
            y = -.050 - .025 * i
            out.append(stroke(place, [(s * h * .056, y * h), (s * h * .100, (y + .014) * h), (s * h * .118, (y - .014) * h)], h * .010, PLATE, up, up + .0004))
    return out


def clipped(outline, keep):
    """The part of an outline where `keep` is positive. The line between is followed in short steps."""
    out, n = [], len(outline)
    for i in range(n):
        a, b = outline[i], outline[(i + 1) % n]
        m = 4
        for j in range(m):
            p, q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (j / m, (j + 1) / m)]
            f, g = keep(p), keep(q)
            if f >= 0 and j == 0:
                out.append(p)
            if (f < 0) != (g < 0):
                t = f / (f - g)
                out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    # where the cut runs through the inside, bring its points onto the curve of `keep`
    cuts = [i for i in range(len(out)) if abs(keep(out[i])) < 1e-4 and abs(keep(out[(i + 1) % len(out)])) < 1e-4]
    for i in reversed(cuts):
        a, b = out[i], out[(i + 1) % len(out)]
        if math.dist(a, b) < .004:
            continue
        more = []
        for t in np.linspace(0, 1, 7)[1:-1]:
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            lo, hi = y - .02, y + .02
            sign = keep((x, hi)) > keep((x, lo))
            for _ in range(24):
                mid = (lo + hi) / 2
                if (keep((x, mid)) > 0) == sign:
                    hi = mid
                else:
                    lo = mid
            more.append((x, (lo + hi) / 2))
        out[i + 1:i + 1] = more
    return out


def slanted(place, letter, w, h, ink, z):
    """A letter of FIAT on its tile; the I is a plain bar, as the font would put serifs on it."""
    if letter == "I":
        return stroke(place, [(-h * .055, -h / 2), (h * .055, h / 2)], h * .27, ink, z + .0002, z + .0012)
    return word(place, letter, h, ink, w * (.56 if letter == "A" else .46), z + .0002, z + .0012, .045, 1.0, .10, fine=1)


def fiat_tiles(place, w, h, z=.004, rim=RIM, bars=5, ink=PLATE):
    """FIAT on blue tiles with bright slanted bars between them, as on the cars of 1968 to 1999."""
    lean, u = .20, w * .94 / 4
    out = [plate(place, slab_of(w, h, h * .10), rim, 0, z), plate(place, slab_of(w - h * .16, h * .84), BLUE, z - .001, z + .0004)]
    for i in range(5):
        x = (i - 2) * u
        if i < bars:
            out.append(stroke(place, [(x - lean * h * .42, -h * .42), (x + lean * h * .42, h * .42)], h * .065, ink, z, z + .0010))
        if i < 4:
            out.append(slanted(place.moved(x + u / 2, 0), "FIAT"[i], u, h * .54, ink, z))
    return out


def fiat_abarth(place, w, h, z=.0035):
    """The plate on the tail: the blue tiles, and ABARTH on red beside them, in one black frame."""
    half = w * .475
    out = [plate(place, slab_of(w, h, h * .12), TRIM, 0, z), plate(place, slab_of(half, h * .80, x=-half / 2 + w * .006), BLUE, z - .001, z + .0004), plate(place, slab_of(half - w * .006, h * .80, x=half / 2 + w * .010), RED, z - .001, z + .0004)]
    u = half / 4.1
    for i in range(4):
        x = -half + w * .012 + i * u
        if i:
            out.append(stroke(place, [(x - h * .07, -h * .38), (x + h * .07, h * .38)], h * .05, PLATE, z, z + .0010))
        out.append(slanted(place.moved(x + u * .52, 0), "FIAT"[i], u, h * .50, PLATE, z))
    return out + [word(place.moved(half / 2 + w * .010, 0), "ABARTH", h * .52, PLATE, half * .90, z + .0002, z + .0012, .05, 1.0, .06, fine=1)]


def ritmo_130(place, w, h, z=.0036):
    """"Ritmo 130 TC" on the hatch: fat black letters leaning forward, in a bright edge. h: height of the figures."""
    out = []
    for text, x0, x1, tall, y in (("Ritmo", 0, .512, .95, -.025), ("130", .505, .820, 1.0, 0), ("TC", .815, 1.0, .64, -.18)):
        p = place.moved((x0 + x1) / 2 * w - w / 2, y * h)
        for grow, material, low, high in ((.090, RIM, 0, z), (.028, TRIM, z - .0008, z + .0006)):
            extra = (grow - .028) * h * 1.2
            out.append(word(p, text, h * tall, material, (x1 - x0) * w - .0035 + extra, low, high, grow, .90, .30, fine=1 if grow > .05 else 2))
    return out


def abarth_cap(place, r, z=.001):
    """The middle of a wheel: a red disc with a thin dark edge, level with the metal around it, and a small shield on it."""
    h = r * 1.04
    whole = lambda half: [(x * h, y * h) for x, y in half] + [(-x * h, y * h) for x, y in half[-2:0:-1]]
    shield = [(0, .47), (.24, .40), (.38, .36), (.37, .05), (.24, -.30), (0, -.45)]
    inner = whole([(x * .84, y * .84) for x, y in shield])
    slope = lambda p: p[1] - .55 * p[0]
    return [plate(place, circle(r, 16), TRIM, 0, z), plate(place, circle(r * .955, 16), RED, z, z + .0004), plate(place, whole(shield), PLATE, z + .0007, z + .0007),
            plate(place, clipped(inner, slope), YELLOW, z + .0010, z + .0010), plate(place, clipped(inner, lambda p: -slope(p) - h * .03), RED, z + .0010, z + .0010)]


@emblem
def lion_81(place, h, metal=RIM, z=.0060):
    """Peugeot from 1980 on: the standing lion as nothing but its outline, one angular bright line with claws, through which one sees the grille."""
    k = h / 157
    at = lambda line: [((x - 56) * k * 1.01, (78 - y + .028 * (x - 56)) * k) for x, y in line]
    body = [(72, 5.5), (79, 9), (82, 29), (81, 45), (79, 61.5), (73.5, 61.5), (72, 71), (77, 87), (81, 100), (85, 112.5), (93.5, 113), (92, 138), (85, 153), (65, 153), (63.5, 136), (79, 135), (79, 124), (66, 123), (62, 118),
            (53, 103), (43, 109), (42, 126), (25, 124), (14, 118), (14, 105), (19, 102), (23, 107), (27, 113), (33, 113), (32, 99), (36, 93), (45.5, 87), (37, 72), (27, 79), (20, 84), (11, 85), (5, 79), (5, 67), (8, 65), (15, 66),
            (18, 69), (23, 68), (28.5, 60), (20, 43), (13, 36), (5, 35), (3, 25), (3, 18), (11, 18), (16, 22), (38, 53), (44.5, 41.5), (51.5, 41.5), (52, 22.5), (41, 22.5), (41, 12), (50, 11.5), (53, 5.5)]
    tail = [(81, 97), (88, 96), (93, 89), (94, 79), (92, 67), (88, 54), (87, 39), (89, 27), (95, 23), (101, 25), (104, 32)]
    claws = [((52, 31), (35, 29)), ((4, 20), (-1, 21)), ((4, 33), (-1, 34)), ((8, 36), (6, 42)), ((6, 67), (0, 68)), ((6, 79), (1, 82)), ((12, 85), (12, 91)), ((23, 82), (26, 89)), ((15, 105), (10, 107)), ((15, 117), (10, 120)),
             ((24, 124), (23, 129)), ((41, 126), (43, 130)), ((64, 136), (59, 138)), ((65, 152), (61, 154)), ((68, 153), (66, 158)), ((84, 152), (86, 158)), ((91, 139), (97, 139)), ((92, 113), (98, 110)), ((72, 5), (72, 0)), ((92, 68), (85, 70)),
             ((92, 67), (100, 66))]
    wide = 4.6 * k
    out = [stroke(place, at(body), wide, metal, 0, z, closed=True), stroke(place, at(tail), wide * .85, metal, 0, z), plate(place, at([(100, 32), (105, 31), (109, 40), (105, 48), (96, 58), (96, 48)]), metal, 0, z)]
    return out + [stroke(place, at(line), [wide * 1.1, wide * .25], metal, 0, z * .97) for line in claws]


def peugeot_81(place, w, z=.0042):
    """The maker's name in wide silver letters on a black ground whose edge follows them."""
    a, b = w / 2 - .007, .0165
    return [word(place, "PEUGEOT", .0385, TRIM, w, 0, z * .50, .150, spacing=1.17), plate(place, [(-a, -b), (a, -b), (a, b), (-a, b)], TRIM, 0, z * .52),
            word(place, "PEUGEOT", .0315, RIM, w - .0170, z * .5, z, .042, spacing=1.27)]


def j9(place, w, z=.0045):
    """The model's name: two heavy slanted characters in front of a short black bar."""
    k = w / 1.98
    lean = lambda line: [((x + .24 * y - .84) * k, (y - .5) * k * .86) for x, y in line]
    letter_j = [(.36, 1, .03), (.70, 1, .03), (.70, 0, .27), (0, 0, .22), (0, .37, .03), (.30, .37, .03), (.30, .22, .035), (.36, .22, .035)]
    nine = [(.80, 1, .27), (1.50, 1, .27), (1.50, 0, .27), (.80, 0, .22), (.80, .30, .03), (1.10, .30, .03), (1.10, .20, .035), (1.17, .20, .035), (1.17, .41, .02), (.80, .41, .24)]
    eye = [(1.10, .80, .04), (1.17, .80, .04), (1.17, .60, .04), (1.10, .60, .04)]
    shape = lambda line, n=4: lean([tuple(p) for p in rounded(line, .03, n)])
    a, b, c = shape(letter_j), shape(nine), shape(eye, 2)
    bar = lean([(-.24, .27), (1.72, .27), (1.72, .73), (-.24, .73)])
    return [marked(1)(plate)(place, bar, TRIM, 0, z * .50)] + [marked(1)(plate)(place, grown(q, .0062), TRIM, 0, z * .52) for q in (a, b)] + [
        marked(1)(plate)(place, a, RIM, z * .5, z), marked(1)(plate)(place, [b, c[::-1]], RIM, z * .5, z)]


@emblem
def saviem(items, h, z=.0062):
    """The maker's name on the bars of a grille: six wide separate letters with a dark edge. items: (letter's place, its width) from left to right.
    Their solid bodies are lettering, which goes from 16 m on. The flat faces in front of them stay: with walls the game would simplify them away."""
    out = []
    for letter, (_, w, place) in zip("SAVIEM", items):
        if letter == "I":   # a plain bar: the font's has feet
            draw = lambda d, m, a, b: plate(place, slab_of(w + d, h + d), m, a, b)
        else:
            tall = h / .867   # what `word` needs for bold capitals of this height, and they stand low
            draw = lambda d, m, a, b: word(place.moved(0, tall * .1365), letter, tall + d, m, w + d, a, b, .070, fine=1)
        front = draw(0, RIM, z + .0003, z + .0003)
        if front.data.attributes.get("badge"):   # `word` marks what it draws as lettering
            front.data.attributes["badge"].data.foreach_set("value", [1] * len(front.data.polygons))
        out += [marked(2)(draw)(.0028, TRIM, 0, z * .62), marked(2)(draw)(0, RIM, z * .5, z), front]
    return out


@emblem
def sg2(place, w, z=.0062):
    """The model's name in heavy square characters that touch each other."""
    k = w / 550
    letter_s = [(328, 440), (215, 443), (178, 453), (160, 474), (155, 502), (170, 520), (246, 527), (258, 535), (246, 543), (155, 545), (158, 577), (288, 577), (320, 564), (333, 538), (325, 512), (300, 501), (240, 495), (229, 485), (241, 475), (322, 472)]
    letter_g = [(510, 437), (405, 440), (365, 453), (346, 480), (341, 510), (347, 542), (370, 564), (420, 571), (500, 567), (509, 490), (440, 491), (437, 511), (462, 512), (460, 535), (428, 536), (413, 525), (410, 502), (418, 480), (440, 470), (505, 468)]
    two = [(528, 441), (530, 478), (618, 472), (632, 480), (622, 491), (560, 513), (530, 532), (528, 568), (700, 561), (704, 520), (622, 523), (688, 492), (704, 468), (696, 440), (652, 430)]
    out = []
    for glyph in (letter_s, letter_g, two):
        line = [((x - 430) * k, (505 - y) * k) for x, y in glyph]
        out += [marked(2)(plate)(place, grown(line, .0016), TRIM, 0, z * .62), marked(2)(plate)(place, line, RIM, z * .5, z), plate(place, line, RIM, z + .0003, z + .0003)]
    return out


@emblem
def opel(place, r, metal=RIM, z=.0060, thick=.150, rise=None):
    """Opel: a flash of lightning lying across a ring. rise: how far the flash stands above the ring's foot."""
    top = z if rise is None else rise
    flash = [(-1.85, .085), (.62, .20), (.13, -.005), (1.85, -.085), (-.62, -.20), (-.13, .005)]
    return [stroke(place, circle(r * (1 - thick / 2), 32), r * thick, metal, 0, z, True), plate(place, scaled(flash, r), metal, 0, top + .0012)]


def _pen(line, thick):
    """The outline of a pen stroke along a line with square corners."""
    p, left, right = [Vector(q) for q in line], [], []
    for i in range(len(p)):
        e = (p[i] - p[i - 1]).normalized() if i else (p[1] - p[0]).normalized()
        f = (p[i + 1] - p[i]).normalized() if i < len(p) - 1 else e
        nor = Vector((-(e.y + f.y), e.x + f.x)).normalized()
        w = thick / 2 / max(nor.dot(Vector((-e.y, e.x))), .5)
        left.append(tuple(p[i] + nor * w))
        right.append(tuple(p[i] - nor * w))
    return left + right[::-1]


# GT/E of the Manta: letters drawn as contours, in heights of the capital. The bar of the T leans on the G, and the stroke cuts through between T and E.
GTE = [_pen([(1.12, .885), (.27, .885), (.115, .72), (.115, .28), (.27, .115), (.965, .115), (.965, .47), (.50, .47)], .21),
       [(1.20, 1), (2.02, 1), (1.97, .79), (1.72, .79), (1.72, 0), (1.49, 0), (1.49, .79), (1.20, .79)],
       [(1.85, -.10), (1.95, -.10), (2.23, 1.10), (2.13, 1.10)],
       [(2.31, 1), (3.10, 1), (3.10, .79), (2.52, .79), (2.52, .605), (3.02, .605), (3.02, .395), (2.52, .395), (2.52, .21), (3.10, .21), (3.10, 0), (2.29, 0)]]


@emblem
def gte(place, w, h, material, pen=.075, slant=0.0, z0=0.0, z1=.0010, edge=None):
    """The letters around the place, w long and h high. pen: width of their lines per height. edge: how far a black edge stands out around them."""
    out = []
    for i, line in enumerate(GTE):
        ring = [((x / 3.10 - .5) * w + slant * (y - .5) * h, (y - .5) * h) for x, y in line]
        if edge:
            out.append(plate(place, grown(ring, edge), TRIM, 0, z1 * .5))
        out.append(plate(place, ring, material, z0, z1) if i == 2 else stroke(place, grown(ring, -pen * h / 2), pen * h, material, z0, z1, True))
    return out


@emblem
def ray(place, w, material=TRIM, z=.0035, flip=1):
    """The manta: a ray with its wings spread, nose ahead, its tail trailing behind. w: from nose to tail. flip: -1 where the front of the car lies to the left."""
    half = [(.27, 0), (.22, .040), (.17, .110), (.115, .260), (.045, .420), (.010, .415), (.015, .260), (-.03, .110), (-.12, .040), (-.70, .012)]
    ring = half + [(x, -y) for x, y in half[::-1] if y > 0]
    return [plate(place, [(x * w * flip, y * w) for x, y in ring], material, 0, z)]


BULL = [(355, 1036), (385, 1034), (415, 1040), (448, 1050), (462, 1085), (473, 1120), (479, 1153), (513, 1158), (506, 1174), (480, 1183), (490, 1207), (497, 1235), (517, 1250), (510, 1266), (495, 1262), (480, 1228), (465, 1212), (455, 1230), (441, 1256), (438, 1280),
        (406, 1280), (394, 1256), (386, 1270), (388, 1296), (368, 1301), (361, 1288), (357, 1312), (358, 1346), (340, 1352), (333, 1340), (340, 1302), (334, 1272), (315, 1270), (302, 1292), (297, 1335), (293, 1371), (272, 1375), (270, 1356), (283, 1320), (283, 1275),
        (275, 1235), (283, 1180), (287, 1120), (296, 1080), (320, 1050)]
BULL_TAIL = [(410, 1042), (418, 1028), (417, 1012), (396, 1002), (342, 1005), (300, 1006), (288, 998), (300, 990), (330, 985), (368, 978)]


def bull(place, h, material=TRIM, z0=0.0, z1=.0015):
    """Lamborghini: the bull with its head down, its tail over its back. h: from the hoof to the tail."""
    at = lambda line: [((x - 390) / 397 * h, (1177 - y) / 397 * h) for x, y in line]
    return [plate(place, at(BULL), material, z0, z1), stroke(place, at(BULL_TAIL), [.030 * h] * 5 + [.026 * h, .020 * h, .026 * h, .040 * h, .008 * h], material, z0, z1)]


@emblem
def lamborghini_shield(place, h, z=.0035):
    """A black shield with a bright rim: the name on a golden band, the golden bull below."""
    half = [(0, .500), (.16, .487), (.30, .450), (.430, .385), (.428, .20), (.395, .02), (.325, -.17), (.215, -.335), (.10, -.440), (0, -.500)]
    ring = [(x * h, y * h) for x, y in half] + [(-x * h, y * h) for x, y in half[-2:0:-1]]
    band = [(-.355, .285), (-.18, .345), (0, .365), (.18, .345), (.355, .285), (.362, .365), (.19, .425), (0, .447), (-.19, .425), (-.362, .365)]
    return [plate(place, ring, CHROME, 0, z), plate(place, scaled(ring, .87), TRIM, z - .001, z + .0004), plate(place, scaled(band, h * .93), YELLOW, z, z + .0008)] + \
        bull(place.moved(.02 * h, -.055 * h), h * .56, YELLOW, z, z + .0010) + [bent_word(place.moved(0, .368 * h), "LAMBORGHINI", h * .058, h * .60, h * .95, TRIM, z + .0006, z + .0011, .02)]


def lamborghini_cap(place, r, z=.001):
    """The middle of a wheel: the black bull on bright metal, in a black ring."""
    return [plate(place, circle(r, 16), RIM, z, z), stroke(place, circle(r * .86, 16), r * .05, TRIM, z + .0003, z + .0003, True)] + bull(place, r * 1.25, TRIM, z + .0003, z + .0003)


_C = [[(.74, .74), (.63, .89), (.24, .89), (.12, .76), (.12, .24), (.24, .11), (.63, .11), (.74, .26)]]
_N = [[(.12, 0), (.12, 1)], [(.12, .89), (.50, .89), (.64, .74), (.64, 0)]]
COUNTACH = [(.86, _C), (.86, [[(.12, .24), (.12, .76), (.24, .89), (.60, .89), (.72, .76), (.72, .24), (.60, .11), (.24, .11), (.12, .24)]]), (.78, [[(.12, 1), (.12, .24), (.24, .11), (.64, .11)], [(.64, 1), (.64, 0)]]), (.62, _N[:1] + [[(.12, .89), (.95, .89)], [(.54, .89), (.54, 0)]]),
            (.40, [[(.22, 1.52), (.22, 0)], [(-.10, 1.18), (.55, 1.18)], [(.22, .89), (.62, .89)]]), (.80, [[(.12, .89), (.52, .89), (.64, .76), (.64, 0)], [(.64, .11), (.24, .11), (.12, .22), (.12, .40), (.24, .51), (.64, .51)]]), (.86, _C), (.76, [[(.12, 0), (.12, 1.52)]] + _N[1:])]


@marked(2)
def countach(place, w, h, material=TRIM, z=.0040):
    """The name in its own round letters, whose n and t hold hands. h: the height of the small letters."""
    long, out, x = sum(a for a, _ in COUNTACH), [], 0.0
    u = w / (long + .20)
    for step, pens in COUNTACH:
        for line in pens:
            out.append(stroke(place, [((x + a - long / 2) * u + (b - .5) * h * .22, (b - .5) * h) for a, b in line], .215 * h, material, 0, z))
        x += step
    return out


@marked(2)
def countach_5000(place, w, h, material=TRIM, z=.0035):
    """The number in slanted boxes."""
    out, step = [], w / 4.35
    lean = lambda i, x, y: ((i - 1.95) * step + (x - .5) * step * .80 + (y - .5) * h * .80, (y - .5) * h)
    for i in range(4):
        line = [(1.06, .90), (.10, .90), (.10, .55), (.95, .55), (.95, .10), (0, .10)] if i == 0 else [(.06, .10), (.06, .90), (.94, .90), (.94, .10), (.06, .10)]
        out.append(stroke(place, [lean(i, *q) for q in line], h * .19, material, 0, z))
    return out


@emblem
def countach_s(place, h, material=TRIM, z=.0040):
    """The S of 1982: a flash of two blades."""
    ring = [(657, -2), (553, 97), (559, 110), (614, 114), (570, 180), (571, 205), (579, 205), (663, 99), (658, 90), (600, 88), (630, 58), (655, 45)]
    return [plate(place, [((x - 608) / 207 * h, (101 - y) / 207 * h) for x, y in ring[::-1]], material, 0, z)]


@marked(2)
def bertone(place, w, h, z=.0040):
    """The coachbuilder's plate: "disegno" on black, his name on a bright field."""
    return [plate(place, slab_of(w, h, h * .08), TRIM, 0, z), plate(place, slab_of(w * .535, h * .60, h * .04, x=w * .205), RIM, z - .001, z + .0004), word(place.moved(-w * .265), "disegno", h * .44, PLATE, w * .34, z - .0002, z + .0005, .005),
            word(place.moved(w * .205), "BERTONE", h * .36, TRIM, w * .44, z, z + .0008, .03)]


TESTAROSSA = [(110, [[(145, 148), (145, 26), (152, 7), (171, 0), (215, 0)], [(118, 110), (215, 110)]]), (262, [[(262, 55), (365, 55), (365, 84), (358, 103), (339, 110), (288, 110), (269, 103), (262, 84), (262, 26), (269, 7), (288, 0), (365, 0)]]),
              (412, [[(512, 110), (432, 110), (416, 103), (412, 88), (421, 74), (506, 36), (515, 22), (511, 7), (495, 0), (412, 0)]]), (540, [[(568, 148), (568, 26), (575, 7), (594, 0), (640, 0)], [(540, 110), (640, 110)]]),
              (690, [[(690, 110), (761, 110), (780, 103), (787, 84), (787, 0), (716, 0), (695, 7), (690, 28), (695, 49), (716, 56), (787, 56)]]), (832, [[(832, 0), (832, 84), (839, 103), (858, 110), (890, 110)]]),
              (930, [[(956, 110), (937, 103), (930, 84), (930, 26), (937, 7), (956, 0), (1004, 0), (1023, 7), (1030, 26), (1030, 84), (1023, 103), (1004, 110), (956, 110)]]),
              (1075, [[(1182, 110), (1095, 110), (1079, 103), (1075, 88), (1084, 74), (1176, 36), (1185, 22), (1181, 7), (1165, 0), (1075, 0)]]), (1225, [[(1327, 110), (1245, 110), (1229, 103), (1225, 88), (1234, 74), (1321, 36), (1330, 22), (1326, 7), (1310, 0), (1225, 0)]]),
              (1375, [[(1375, 110), (1449, 110), (1468, 103), (1475, 84), (1475, 0), (1401, 0), (1380, 7), (1375, 28), (1380, 49), (1401, 56), (1475, 56)]])]


@marked(2)
def testarossa(place, w, metal=RIM, dark=TRIM):
    """The name in letters of one pen line, bright with a dark channel along the middle."""
    k, out = w / 1377, []
    for _, pens in TESTAROSSA:
        for line in pens:
            at = [((x - 798.5) * k, (y - 74) * k) for x, y in line]
            out += [stroke(place, at, 39 * k, metal, 0, .0035), stroke(place, at, 13 * k, dark, .0030, .0039)]
    return out


@emblem
def leyland(place, r, z0, z, ground=BLUE, wheel=PLATE):
    """British Leyland: a disc that seven curved spokes turn into a wheel, with a ring around it."""
    out = [plate(place, circle(r, 24), wheel, 0, z0), plate(place, [circle(r, 24), circle(r * .84, 24)], ground, 0, z)]
    for k in range(6):
        a = TAU * k / 6
        out.append(plate(place, [(r * d * math.cos(a + b), r * d * math.sin(a + b)) for d, b in ((.24, -.30), (.78, -.02), (.78, .52), (.52, .66), (.24, .60))], ground, 0, z))
    return out


@emblem
def mini_shield(place, h, z=.0032):
    """The shield on a Mini's bonnet: a bright edge, a dark field with the maker's wheel, and the name above that."""
    w = h * .76
    line = [(-w * .50, h * .46), (-w * .30, h * .50), (w * .30, h * .50), (w * .50, h * .46), (w * .46, -h * .22), (w * .34, -h * .37), (0, -h * .50), (-w * .34, -h * .37), (-w * .46, -h * .22)]
    inner = grown(line, -h * .055)
    return [plate(place, grown(line, .0008), TRIM, -.004, z * .6), plate(place, [line, inner], CHROME, 0, z), plate(place, line, INK, 0, z * .7), *leyland(place.moved(0, -h * .10), h * .235, z * .8, z), word(place.moved(0, h * .295), "MINI", h * .15, PLATE, w * .60, z * .6, z * .95, .03)]


def mini_1000(place, w, h, z=.0040):
    """The name on the boot: MINI in white on black behind the maker's wheel, the size of the engine in black on silver."""
    return [*emblem(lambda: [plate(place, slab_of(w + .0024, h + .0024, .0016), RIM, -.002, z * .8), plate(place.moved(-w * .245), slab_of(w * .50, h, .001), TRIM, 0, z), plate(place.moved(w * .25), slab_of(w * .49, h, .001), RIM, 0, z)])(),
            *leyland(place.moved(-w * .435), h * .30, z + .0002, z + .0006, TRIM), word(place.moved(-w * .215), "MINI", h * .52, PLATE, w * .27, z - .0002, z + .0008, .035), word(place.moved(w * .25), "1000", h * .52, TRIM, w * .36, z - .0002, z + .0008, .02)]


def sheet_of_all(path):
    """Every emblem on a grey wall, to look at."""
    bpy.ops.wm.read_homefile(use_empty=True)
    MATS.clear()
    draw = [lambda p: star(p, .045), lambda p: star(p, .030, CHROME, INK), lambda p: lozenge(p, .09), lambda p: lion(p, .10), lambda p: lion(p, .10, None), lambda p: chevrons(p, .09),
            lambda p: vw(p, .045), lambda p: roundel(p, .045), lambda p: ferrari_shield(p, .09), lambda p: horse(p, .09, CHROME), lambda p: ferrari_word(p, .10, CHROME), lambda p: wings(p, .105),
            lambda p: ford(p, .105), lambda p: talbot(p, .09), lambda p: lincoln(p, .10), lambda p: fiat(p, .09), lambda p: fiat_plates(p, .10), lambda p: ferrari_cap(p, .04), lambda p: swift(p, .10),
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
