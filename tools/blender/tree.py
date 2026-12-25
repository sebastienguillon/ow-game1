"""Grows the trees and exports them as tree.glb, plus a "bush" and the texture of the leafy twigs.

Three trees: the slender one of narrow sidewalks ("near", 7 m), the round one of the parks, like a chestnut ("round_near",
11 m), and the tall plane tree of the boulevards ("plane_near", 15 m). Each also as "far", "tiny" and "speck", for the
distance, and as "shade" and "far_shade": solid leaves that throw its shadow.

  blender --background --python tools/blender/tree.py -- <out dir or -> [--preview file.png]

Read by shaders/leaves.gdshader and bark.gdshader. Each mesh has two materials,
"bark" and "leaves". On leaves, normals point away from the crown's middle, which lights it as
one soft volume; UV2 = (floor(open sky * 31) + colour * 0.9, sway in the wind). On bark, UV2.x = how dark and rough
it is: 0 peels off in patches, as a plane tree's.
"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
rng = np.random.default_rng(11)


class Shape:
    """A kind of tree. crown: height of the crown's middle; size: its half width and half height; fork: height of the
    first branches; trunk: its radius; points: more make more branches; step: length of a piece of branch; flat: how
    boxy the crown is (2: an egg); lumps: how much its outline goes in and out; tone: its range of greens; dark: rough dark bark; cards: number and size of the
    leafy twigs of near, far, tiny, speck."""

    def __init__(self, crown, size, fork, trunk, points, step, flat, lumps, tone, dark, cards):
        self.crown, self.size, self.fork, self.trunk = Vector((0, 0, crown)), Vector((size[0], size[0], size[1])), fork, trunk
        self.points, self.step, self.flat, self.lumps, self.tone, self.dark, self.cards = points, step, flat, lumps, tone, dark, cards


SHAPES = {
    "": Shape(4.75, (1.95, 2.4), 2.35, .125, 620, .22, 2.0, 0.0, (0.0, 1.0), 0, ((460, .96), (110, 1.56), (44, 2.15), (20, 2.65))),
    "round_": Shape(6.75, (3.5, 4.25), 2.9, .24, 700, .36, 2.5, .10, (0.0, .55), 1, ((540, 1.58), (150, 2.38), (68, 3.25), (30, 4.35))),
    "plane_": Shape(9.6, (4.2, 5.4), 4.6, .30, 640, .42, 2.2, .28, (.45, 1.0), 0, ((580, 1.85), (165, 2.72), (76, 3.70), (32, 4.90)))}
S = SHAPES[""]                        # the one being made


# --- Texture: four leafy twigs, each half as wide as the image ----------------------------------------

def draw_twig(n):
    """RGBA picture (n x n, bottom row first) of a twig growing up from the middle of the lower edge."""
    img = np.zeros((n, n, 4), np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
    leaves, lines = [], []

    def grow(x, y, ang, length, order):
        steps = max(3, int(length / .045))
        turn = 1 if rng.random() < .5 else -1
        side = 1 if rng.random() < .5 else -1
        for k in range(steps):
            nx, ny = x + math.sin(ang) * length / steps, y + math.cos(ang) * length / steps
            lines.append((x, y, nx, ny, .0055 if order == 0 else .0035))
            x, y = nx, ny
            ang += rng.normal(0, .07) - ang * .02
            side = -side
            if order == 0 and .10 < k / steps < .88 and rng.random() < .8:
                turn = -turn
                grow(x, y, ang + turn * rng.uniform(.6, 1.05), length * rng.uniform(.30, .48) * (1.18 - k / steps), 1)
            if k > 0 or order:
                leaves.append((x, y, ang + side * rng.uniform(.7, 1.25), rng.uniform(.08, .12)))
                if order and rng.random() < .35:
                    leaves.append((x, y, ang - side * rng.uniform(.5, 1.3), rng.uniform(.07, .11)))
        for s in (-.5, 0, .5):
            leaves.append((x, y, ang + s + rng.normal(0, .1), rng.uniform(.085, .12)))

    grow(.5, .0, rng.normal(0, .05), .82, 0)
    for x0, y0, x1, y1, w in lines:
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        m = np.hypot(xx - x0 - t * dx, yy - y0 - t * dy) < w
        img[m] = (.20, .15, .09, 1)
    rng.shuffle(leaves)
    for x, y, ang, size in leaves:
        s, c = math.sin(ang), math.cos(ang)
        x0, y0 = x + s * size * .12, y + c * size * .12      # the stalk
        lo = np.array([min(x, x + s * size * 1.2) - size * .5, min(y, y + c * size * 1.2) - size * .5])
        hi = np.array([max(x, x + s * size * 1.2) + size * .5, max(y, y + c * size * 1.2) + size * .5])
        a, b = np.clip((lo * n).astype(int), 0, n), np.clip((hi * n).astype(int) + 1, 0, n)
        X, Y = xx[a[1]:b[1], a[0]:b[0]] - x0, yy[a[1]:b[1], a[0]:b[0]] - y0
        if X.size == 0:
            continue
        u, v = (X * s + Y * c) / size, (X * c - Y * s) / size
        v = v - .10 * rng.normal(0, 1) * u * u               # leaves bend
        w = np.where((u > 0) & (u < 1), .30 * np.sin(np.pi * np.clip(u, 0, 1) ** .78) ** .85, 0)
        w = w * (1 + .07 * (np.abs((u * 11) % 1 - .5) * 2 - .5))      # toothed edge
        inside = np.abs(v) < w
        near = (np.hypot(u - .5, v * 1.4) < .62) & ~inside
        part = img[a[1]:b[1], a[0]:b[0]]
        part[near, :3] *= .80                                # soft shade on what lies underneath
        tone = rng.uniform(.75, 1.2)
        base = np.array([.225, .345, .085]) * tone + np.array([.05, .02, -.01]) * rng.normal(0, .6)
        shade = (1.06 if rng.random() < .5 else .92) + .10 * np.sign(v) - .12 * np.abs(v) / .3
        vein = np.abs(((u * 7 - np.abs(v) * 6) % 1) - .5) < .06
        rib = np.abs(v) < .014
        col = base[None, None, :] * shade[..., None] * (1 + .18 * rib[..., None] + .07 * vein[..., None])
        part[inside, :3] = np.clip(col[inside], 0, 1)
        part[inside, 3] = 1
        stalk = (np.abs(v) < .012) & (u > -.13) & (u <= 0)
        part[stalk] = (.24, .27, .10, 1)
    return img


def outline(a):
    """The corners of an eight-sided shape around what is not empty in a picture, counterclockwise: x from -.5 to .5
    across, y from 0 to 1 up. Leafy cards are cut to it: empty parts cost as much as leaves."""
    y, x = np.nonzero(a > .2)
    p = np.column_stack([x + .5, y + .5]) / len(a) - (.5, 0)
    way = np.arange(8) * math.pi / 4 + .2
    n = np.column_stack([np.cos(way), np.sin(way)])
    far = (p @ n.T).max(axis=0) + .006
    out = []
    for i in range(8):
        j = (i + 1) % 8
        out.append(np.linalg.solve(np.array([n[i], n[j]]), np.array([far[i], far[j]])))
    return np.clip(out, (-.5, 0), (.5, 1))


TILES = []        # the outline of each twig, from its foot


def twig_texture(final=512, over=3):
    n = final * over
    tiles = [draw_twig(n) for _ in range(4)]
    TILES[:] = [outline(t[..., 3]) for t in tiles]
    print("TWIGS leaves %s cards %s" % ([round(float(t[..., 3].mean()), 2) for t in tiles], [round(float(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) / 2), 2) for q in TILES]))
    big = np.concatenate([np.concatenate(tiles[:2], 1), np.concatenate(tiles[2:], 1)], 0)
    m = final * 2
    parts = big.reshape(m, over, m, over, 4)
    a = parts[..., 3].mean(axis=(1, 3))
    rgb = (parts[..., :3] * parts[..., 3:4]).sum(axis=(1, 3)) / np.maximum(parts[..., 3].sum(axis=(1, 3)), 1e-3)[..., None]
    # Empty pixels get the average leaf colour, so that no dark rims appear at a distance.
    mean = (rgb * a[..., None]).sum((0, 1)) / a.sum()
    rgb = np.where(a[..., None] > .02, rgb, mean)
    return np.dstack([rgb, a]).astype(np.float32)


# --- Wood: branches grow towards free space inside the crown -------------------------------------------

def skeleton():
    step, reach, kill = S.step, S.step * 5.9, S.step * 1.9
    big = S.step / .22                  # how much larger than the slender tree
    lumps = [Vector(rng.normal(0, 1, 3)).normalized() for _ in range(11)] if S.lumps else []
    pts = []
    while len(pts) < S.points:
        p = Vector(rng.uniform(-1, 1, 3))
        r = sum(abs(v) ** S.flat for v in p) ** (1 / S.flat)
        if S.lumps:
            r /= 1.05 - S.lumps + S.lumps * max(max(p.normalized().dot(q), 0) ** 5 for q in lumps)
        # More points near the surface, where the light is.
        if r < 1 and rng.random() < .25 + .75 * r * r:
            pts.append(Vector((p.x * S.size.x, p.y * S.size.y, p.z * S.size.z)) + S.crown)
    nodes, parent = [Vector((0, 0, 0))], [-1]
    while nodes[-1].z < S.fork:
        nodes.append(nodes[-1] + Vector((rng.normal(0, .014 * big), rng.normal(0, .014 * big), step)))
        parent.append(len(nodes) - 2)
    free = np.array([tuple(p) for p in pts])
    for _ in range(120):
        if len(free) == 0:
            break
        N = np.array([tuple(p) for p in nodes])
        d = np.linalg.norm(free[:, None] - N[None], axis=2)
        near = d.argmin(1)
        dist = d.min(1)
        lim = reach if len(nodes) > 30 else 4.0 * big
        pull = {}
        for i, (k, e) in enumerate(zip(near, dist)):
            if e < lim:
                pull.setdefault(int(k), []).append((free[i] - N[k]) / e)
        if not pull:
            break
        for k, v in pull.items():
            g = Vector(np.mean(v, 0)) + Vector(rng.normal(0, .12, 3)) + Vector((0, 0, .12))
            nodes.append(nodes[k] + g.normalized() * step)
            parent.append(k)
        N = np.array([tuple(p) for p in nodes])
        free = free[np.linalg.norm(free[:, None] - N[None], axis=2).min(1) > kill]
    kids = [[] for _ in nodes]
    for i, p in enumerate(parent):
        if p >= 0:
            kids[p].append(i)
    radius = [0.0] * len(nodes)
    for i in reversed(range(len(nodes))):
        radius[i] = .011 if not kids[i] else sum(radius[k] ** 2.35 for k in kids[i]) ** (1 / 2.35)
    scale = S.trunk / radius[0]
    radius = [max(r * scale, .006) for r in radius]
    return nodes, parent, kids, radius


class Builder:
    def __init__(self):
        self.v, self.f, self.n, self.uv, self.uv2, self.m = [], [], [], [], [], []

    def tube(self, path, radii, sides, sway):
        base = len(self.v)
        side = None
        run = 0.0
        for i, p in enumerate(path):
            t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            side = t.orthogonal() if side is None else side - t * side.dot(t)
            side.normalize()
            up = t.cross(side)
            run += (p - path[i - 1]).length if i else 0
            for k in range(sides + 1):
                a = 2 * math.pi * k / sides
                out = side * math.cos(a) + up * math.sin(a)
                r = radii[i]
                if p.z < .5:
                    r *= 1 + .55 * (1 - max(p.z, 0) / .5) ** 3 * (1 + .25 * math.sin(a * 4))      # roots
                self.v.append(p + out * r)
                self.n.append(out)
                self.uv.append((k / sides * max(1, round(radii[i] * 2 * math.pi / .5)), run))
                self.uv2.append((S.dark, sway[i]))
        w = sides + 1
        for i in range(len(path) - 1):
            for k in range(sides):
                a = base + i * w + k
                self.f.append((a, a + 1, a + w + 1, a + w))
                self.m.append(0)

    def card(self, p, along, width, height, tile, sky, tone, bend=.25, plain=False):
        """A twig, folded a little along the middle. plain: a rectangle, not cut to its outline."""
        side = along.cross(Vector(rng.normal(0, 1, 3))).normalized()
        face = side.cross(along)
        base = len(self.v)
        u0, v0 = (tile % 2) * .5, (tile // 2) * .5
        halves = [[], []]
        corners = [(-.5, 0.0), (.5, 0.0), (.5, 1.0), (-.5, 1.0)] if plain else [tuple(q) for q in TILES[tile]]
        for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]):
            for k, way in enumerate((-1, 1)):
                if x0 * way >= 0:
                    halves[k].append((x0, y0))
                if x0 * x1 < 0:
                    halves[k].append((0.0, y0 + (y1 - y0) * x0 / (x0 - x1)))
        index = {}
        for half in halves:
            for x, y in half:
                if (x, y) in index:
                    continue
                index[x, y] = len(self.v)
                q = p + along * height * y + side * width * x + face * (abs(x) * 2 * bend * width * .5 - .10 * height * y * y)
                q.z -= .10 * height * y * y
                self.v.append(q)
                out = q - (S.crown - Vector((0, 0, S.size.z * .375)))
                n = Vector((out.x / S.size.x, out.y / S.size.y, out.z / S.size.z)).normalized()
                self.n.append((n + Vector(rng.normal(0, .12, 3)) + Vector((0, 0, .15))).normalized())
                self.uv.append((u0 + (x + .5) * .5, v0 + y * .497 + .0015))
                self.uv2.append((math.floor(sky * 31) + tone * .9, .55 + .45 * y))
        for half in halves:
            if len(half) > 2:
                self.f.append([index[q] for q in half])
                self.m.append(1)

    def shade(self, p, along, width, height, tile, pieces):
        """What throws the shadow of a twig: a few solid leaves instead of a picture, which costs much less."""
        side = along.cross(Vector(rng.normal(0, 1, 3))).normalized()
        face = side.cross(along)
        q = TILES[tile]
        grow = .48 / math.sqrt(pieces)
        for _ in range(pieces):
            at = rng.dirichlet(np.ones(len(q)) * .6) @ q
            c = p + along * height * at[1] + side * width * at[0]
            a = rng.uniform(0, 6.3)
            u = (side * math.cos(a) + along * math.sin(a) + face * rng.uniform(-.4, .4)) * width * grow
            v = (along * math.cos(a) - side * math.sin(a) + face * rng.uniform(-.4, .4)) * width * grow * .56
            base = len(self.v)
            for corner in (c - u, c - v, c + u, c + v):
                self.v.append(corner)
                self.n.append(face)
                self.uv.append((0, 0))
                self.uv2.append((0, 0))
            self.f.append((base, base + 1, base + 2, base + 3))
            self.m.append(1)

    def finish(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in self.v], [], self.f)
        for m in ("bark", "leaves"):
            me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        me.polygons.foreach_set("material_index", self.m)
        me.polygons.foreach_set("use_smooth", [True] * len(self.f))
        for layer, data in (("UVMap", self.uv), ("Extra", self.uv2)):
            uv = me.uv_layers.new(name=layer)
            for loop in me.loops:
                u, v = data[loop.vertex_index]
                # glTF flips V: keep the texture upright, and store the sway as 1 - v.
                uv.data[loop.index].uv = (u, v if layer == "UVMap" else 1 - v)
        me.normals_split_custom_set_from_vertices([tuple(n) for n in self.n])
        me.update()
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        print("TRIS", name, sum(len(p.vertices) - 2 for p in me.polygons), "leafy faces", sum(self.m))
        return o


def open_sky(p):
    d = p - S.crown
    r = sum(abs(v) ** S.flat for v in (d.x / S.size.x, d.y / S.size.y, d.z / S.size.z)) ** (1 / S.flat)
    return min(max(.22 + .62 * r ** 2.2 + .16 * d.z / S.size.z, .12), 1.0)


def grow(name, sk, sides, thin, cards, size):
    """sides: of trunk, limbs, twigs. thin: branches below this radius are left out."""
    wide = S.trunk / .125
    nodes, parent, kids, radius = sk
    b = Builder()
    stack = [(0, None)]
    while stack:
        start, before = stack.pop()
        path = [before] if before is not None else []
        i = start
        while True:
            path.append(i)
            if not kids[i]:
                break
            order = sorted(kids[i], key=lambda k: -radius[k])
            for k in order[1:]:
                if radius[k] >= thin:
                    stack.append((k, i))
            if radius[order[0]] < thin:
                break
            i = order[0]
        if len(path) < 2:
            continue
        keep = path[:1] + [q for j, q in enumerate(path[1:-1]) if j % (2 if radius[q] > .02 * wide else 3) == 0] + path[-1:]
        big = radius[path[1]]
        n = sides[0] if big > .07 * wide else sides[1] if big > .02 * wide else sides[2]
        rr = [min(radius[q], radius[path[1]] * 1.15) for q in keep]
        b.tube([nodes[q] for q in keep], rr, n, [min(max((nodes[q].z - S.fork + .35) / 9 + (.03 / max(radius[q], .01)) * .05, 0), .5) if nodes[q].z > S.fork * .65 else 0 for q in keep])
    ends = [i for i in range(len(nodes)) if radius[i] < .022 * wide and nodes[i].z > S.fork]
    rng.shuffle(ends)
    for c in range(cards):
        i = ends[c % len(ends)]
        p = nodes[i]
        d = p - nodes[parent[i]]
        out = p - (S.crown - Vector((0, 0, S.size.z * .2)))
        along = (d.normalized() * .6 + out.normalized() * .6 + Vector(rng.normal(0, .55, 3))).normalized()
        h = size * rng.uniform(.8, 1.2)
        tip = p + along * h * .6
        if name.endswith("shade"):
            b.shade(p, along, h, h, int(rng.integers(4)), 2 if "far" in name else 4)
            continue
        b.card(p, along, h, h, int(rng.integers(4)), open_sky(tip), S.tone[0] + (S.tone[1] - S.tone[0]) * rng.random(), plain=name.endswith("speck"))
    return b.finish(name)


def bush(cards=48):
    """A round shrub, 1.2 m wide and 1 m high. It has no wood: leaves hide it."""
    global S
    S = Shape(.27, (.6, .66), 0, 0, 0, 0, 2.0, 0, (0, 1), 0, ())
    b = Builder()
    for c in range(cards):
        # Evenly spread directions, none pointing down into the soil.
        z = 1 - 1.12 * (c + .5) / cards
        a = c * math.pi * (3 - math.sqrt(5))
        r = math.sqrt(max(1 - z * z, 0))
        out = Vector((r * math.cos(a), r * math.sin(a), z))
        p = S.crown + Vector((out.x * S.size.x, out.y * S.size.y, out.z * S.size.z)) * rng.uniform(.25, .62)
        along = (out * .8 + Vector((0, 0, .45 * max(z, 0))) + Vector(rng.normal(0, .3, 3))).normalized()      # the lowest lie on the ground
        h = .56 * rng.uniform(.8, 1.2)
        b.card(p, along, h, h, int(rng.integers(4)), min(max(.35 + .55 * (p.z + along.z * h * .6), .2), 1.0), rng.random())
    return b.finish("bush")


def main():
    global S
    bpy.ops.wm.read_homefile(use_empty=True)
    tex = twig_texture()
    img = bpy.data.images.new("twigs", tex.shape[1], tex.shape[0], alpha=True)
    img.alpha_mode = "CHANNEL_PACKED"
    img.pixels.foreach_set(tex.ravel())
    trees = []
    for name, S in SHAPES.items():
        sk = skeleton()
        print("NODES", len(sk[0]))
        for which, sides, thin, (cards, size) in zip(("near", "far", "tiny", "shade"), ((12, 7, 4), (6, 4, 3), (4, 3, 3), (5, 3, 3)), (0, .028, .075, .028), (*S.cards[:3], S.cards[1])):
            trees.append(grow(name + which, sk, sides, thin * S.trunk / .125, cards, size))
        luck = rng.bit_generator.state
        trees.append(grow(name + "far_shade", sk, (4, 3, 3), .075 * S.trunk / .125, *S.cards[2]))
        trees.append(grow(name + "speck", sk, (3, 3, 3), .1 * S.trunk / .125, *S.cards[3]))
        rng.bit_generator.state = luck
        if not name:
            shrub = bush()              # here: the same chance as ever
    if "--preview" in ARGS:
        path = ARGS[ARGS.index("--preview") + 1]
        img.filepath_raw = path.replace(".png", "_twigs.png")
        img.file_format = "PNG"
        img.save()
        bark, leaf = bpy.data.materials["bark"], bpy.data.materials["leaves"]
        for m in (bark, leaf):
            m.use_nodes = True
            m.use_backface_culling = False
        bb = next(n for n in bark.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bb.inputs["Base Color"].default_value = (.16, .14, .11, 1)
        lb = next(n for n in leaf.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        t = leaf.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = img
        leaf.node_tree.links.new(t.outputs[0], lb.inputs["Base Color"])
        leaf.node_tree.links.new(t.outputs[1], lb.inputs["Alpha"])
        scene = bpy.context.scene
        scene.render.engine = "BLENDER_EEVEE"
        scene.world = bpy.data.worlds.new("w")
        scene.world.use_nodes = True
        scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.5, .6, .75, 1)
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sun.data.energy = 4
        sun.rotation_euler = (math.radians(48), 0, math.radians(-35))
        scene.collection.objects.link(sun)
        x = 0
        for o in trees:
            if o.name.endswith("shade") and "--shades" not in ARGS:
                o.hide_render = True
                continue
            x += o.dimensions.x / 2
            o.location.x = x
            x += o.dimensions.x / 2 + .8
        shrub.location = (3, -8, 0)
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        scene.collection.objects.link(cam)
        scene.camera = cam
        cam.location = (x / 2, -50, 1.7)
        cam.rotation_euler = (Vector((x / 2, 0, 7)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = 36 * 50 / x
        scene.render.resolution_x, scene.render.resolution_y = 2000, 620
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        for o in (*trees, shrub):
            o.location = (0, 0, 0)
    if OUT != "-":
        os.makedirs(OUT, exist_ok=True)
        img.filepath_raw = os.path.join(OUT, "twigs.webp")
        img.file_format = "WEBP"
        img.save(quality=92)
        for o in (*trees, shrub):
            o.select_set(True)
        path = os.path.join(OUT, "tree.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_animations=False,
                                  export_materials="EXPORT", export_image_format="NONE", export_apply=False)
        print("DONE", os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    main()
