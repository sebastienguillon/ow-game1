"""Builds the street furniture and exports it as props.glb, one mesh per object.

  blender --background --python tools/blender/props.py -- <out dir or -> [--preview file.png]

Blender axes: Z = 0 is the sidewalk and -Y the front of each object (+Z in Godot).
Read by shaders/prop_real.gdshader: COLOR.rgb = square root of the colour, COLOR.a = open
sky (baked), UV = (roughness, 1 - metal), a roughness of 2 marks lamps that shine at night.
"""
import math, os, sys
import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import car
from car import OUT, option, solid

# name: (linear colour, metal, roughness)
LOOKS = {
    "pole": ((.028, .034, .032), .0, .42), "steel": ((.42, .43, .44), .9, .42), "dark": ((.012, .012, .013), 0, .6),
    "red": ((.42, .012, .012), 0, .35), "white": ((.78, .78, .76), 0, .4), "green": ((.010, .085, .035), 0, .4),
    "signgreen": ((.004, .16, .062), 0, .35), "hydrant": ((.50, .045, .018), 0, .38), "cap": ((.55, .52, .42), .2, .4),
    "wood": ((.17, .085, .038), 0, .6), "iron": ((.022, .022, .023), .3, .5), "blue": ((.014, .045, .13), 0, .35),
    "paper": ((.55, .52, .45), 0, .8), "stone": ((.24, .23, .21), 0, .85), "soil": ((.045, .03, .02), 0, .95),
    "lamp": ((.85, .82, .75), 0, 2.0), "yellow": ((.55, .32, .02), 0, .4),
}
NAMES = list(LOOKS)


def look(i):
    """Stands in for car.mat: a material for each entry of LOOKS."""
    name = NAMES[i]
    m = bpy.data.materials.get(name)
    if m is None:
        col, metal, rough = LOOKS[name]
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Metallic"].default_value = metal
        b.inputs["Roughness"].default_value = min(rough, 1)
    return m


car.mat = look
ID = {n: i for i, n in enumerate(NAMES)}


def box(c, s, m, bevel=0.0, seg=2, rot=None, taper=None):
    return car.box(c, s, ID[m], bevel, seg, rot, taper)


def tube(points, r, m, n=10):
    """A bent pipe. Each ring is turned as little as possible from the last, so it never twists."""
    pts = [Vector(p) for p in points]
    vs, fs, side = [], [], None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = t.orthogonal() if side is None else side - t * side.dot(t)
        side.normalize()
        up = t.cross(side)
        vs += [p + (side * math.cos(2 * math.pi * k / n) + up * math.sin(2 * math.pi * k / n)) * r for k in range(n)]
    for i in range(len(pts) - 1):
        fs += [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for k in range(n)]
    fs += [list(range(n)), [(len(pts) - 1) * n + k for k in reversed(range(n))]]
    return solid(car.make("tube", vs, fs, ID[m]))


def turned(profile, n, m, at=(0, 0, 0), axis="Z"):
    """A shape turned on a lathe. profile: (height, radius), from the bottom up."""
    o = car.lathe([(p[0], max(p[1], .0005)) for p in profile], n, lambda i: ID[m])
    turn = {"X": Matrix(), "Z": Matrix.Rotation(-math.pi / 2, 4, "Y"), "Y": Matrix.Rotation(math.pi / 2, 4, "Z")}[axis]
    o.data.transform(Matrix.Translation(at) @ turn)
    return solid(o)


def plate(outline, y0, y1, m):
    """A flat sheet facing the viewer; outline in (x, z)."""
    n = len(outline)
    vs = [(p[0], y0, p[1]) for p in outline] + [(p[0], y1, p[1]) for p in outline]
    fs = [list(range(n)), [n + k for k in reversed(range(n))]] + [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)]
    return solid(car.make("plate", vs, fs, ID[m]))


def ring(n, r, z, turn=0.0, x=0.0):
    return [(x + r * math.cos(2 * math.pi * k / n + turn), z + r * math.sin(2 * math.pi * k / n + turn)) for k in range(n)]


def text(s, size, at, m, back=False):
    c = bpy.data.curves.new("t", "FONT")
    c.body = s
    c.size = size
    c.align_x, c.align_y = "CENTER", "CENTER"
    c.resolution_u = 3
    c.offset = size * .018
    t = bpy.data.objects.new("t", c)
    bpy.context.scene.collection.objects.link(t)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t)
    me.materials.clear()
    me.materials.append(look(ID[m]))
    for p in me.polygons:
        p.material_index = 0
    turn = Matrix.Rotation(math.pi / 2, 4, "X")
    if back:
        turn = Matrix.Rotation(math.pi, 4, "Z") @ turn
    me.transform(Matrix.Translation(at) @ turn)
    o = bpy.data.objects.new("text", me)
    bpy.context.scene.collection.objects.link(o)
    return o


# --- The objects --------------------------------------------------------------------------------

def lamp():
    """Street lamp, 8 m; the arm reaches over the road (-Y)."""
    arm = [(0, 0, 7.35)] + [(0, -2.1 * math.sin(a), 7.35 + .75 * (1 - math.cos(a))) for a in np.linspace(.12, math.pi / 2, 10)]
    return [turned([(0, .19), (.05, .19), (.07, .165), (.75, .15), (.80, .12), (.84, .115)], 16, "pole"),
            turned([(.8, .098), (4.0, .084), (7.6, .062), (7.66, .072), (7.70, .05), (7.72, 0)], 14, "pole"),
            box((0, -.151, .42), (.13, .02, .26), "pole", .006),
            tube(arm, .036, "pole", 10),
            tube([(0, -.02, 6.7), (0, -.9, 7.42)], .016, "pole", 6),
            box((0, -2.42, 8.10), (.30, .74, .11), "pole", .04, 3, taper=(.7, .85)),
            box((0, -2.45, 8.042), (.22, .5, .012), "lamp", .003)]


def stop():
    """Stop sign on its post, with the names of both streets on top."""
    z = 2.35
    oct_ = ring(8, .38, z, math.pi / 8)
    inner = ring(8, .352, z, math.pi / 8)
    out = [turned([(0, .032), (3.12, .032), (3.14, .02), (3.15, 0)], 10, "steel"),
           plate(oct_, -.040, -.036, "white"), plate(inner, -.0425, -.039, "red"),
           plate(oct_, -.036, -.034, "steel"),
           text("STOP", .30, (0, -.0445, z), "white"),
           box((0, -.036, z + .2), (.05, .01, .05), "steel"), box((0, -.036, z - .2), (.05, .01, .05), "steel")]
    for k, name in enumerate(("PARK ST", "3RD AVE")):
        h = 2.93 + k * .20
        parts = [box((0, 0, h), (.92, .012, .17), "signgreen", .004, 1),
                 text(name, .125, (0, -.0075, h), "white"), text(name, .125, (0, .0075, h), "white", True)]
        if k:
            for o in parts:
                o.data.transform(Matrix.Rotation(math.pi / 2, 4, "Z"))
        out += parts
    return out


def hydrant():
    out = [turned([(0, .16), (.035, .16), (.04, .125), (.10, .118), (.11, .10), (.48, .10), (.50, .135), (.54, .135), (.55, .115),
                   (.60, .108), (.66, .085), (.70, .045), (.705, .03), (.75, .028), (.755, 0)], 20, "hydrant"),
           turned([(-.20, .052), (-.19, .058), (-.15, .058), (-.148, .045), (.148, .045), (.15, .058), (.19, .058), (.20, .052), (.201, 0)], 12, "hydrant", (0, 0, .41), "X"),
           turned([(-.215, 0), (-.214, .02), (-.20, .02), (.20, .02), (.214, .02), (.215, 0)], 5, "cap", (0, 0, .41), "X"),
           turned([(-.185, 0), (-.184, .068), (-.14, .072), (-.13, .055), (0, .055)], 14, "hydrant", (0, 0, .38), "Y"),
           turned([(-.205, 0), (-.204, .022), (-.18, .022)], 5, "cap", (0, 0, .38), "Y")]
    for a in range(8):
        w = a * math.pi / 4 + .2
        out.append(turned([(0, .013), (.018, .013), (.019, 0)], 6, "cap", (.142 * math.cos(w), .142 * math.sin(w), .035)))
        out.append(turned([(0, .011), (.016, .011), (.017, 0)], 6, "cap", (.122 * math.cos(w), .122 * math.sin(w), .54)))
    return out


def bin_():
    """Slatted steel litter bin."""
    out = [turned([(.05, .0), (.051, .24), (.09, .255), (.10, .24)], 20, "green"),
           turned([(.80, .245), (.80, .30), (.83, .305), (.86, .29), (.87, .20), (.862, .19), (.80, .19)], 24, "green"),
           turned([(.06, .20), (.84, .225), (.84, .215), (.07, .19), (.069, 0)], 18, "dark"),
           turned([(0, .10), (.05, .10)], 12, "green")]
    for k in range(26):
        a = 2 * math.pi * k / 26
        c, s = math.cos(a), math.sin(a)
        o = box((0, 0, 0), (.034, .006, .74), "green")
        o.data.transform(Matrix.Rotation(a + math.pi / 2, 4, "Z") @ Matrix.Translation((0, 0, 0)))
        for v in o.data.vertices:
            r = .255 + .03 * (v.co.z + .37) / .74
            v.co += Vector((c * r, s * r, .45))
        out.append(o)
    return out


def bench():
    out = []
    # Side frames of cast iron.
    for x in (-.78, 0, .78):
        out += [tube([(x, .20, 0), (x, .19, .24), (x, .16, .42), (x, .24, .84)], .021, "iron", 8),
                tube([(x, -.24, 0), (x, -.22, .22), (x, -.20, .405), (x, .16, .415)], .021, "iron", 8),
                box((x, -.24, .01), (.07, .10, .02), "iron", .004, 1), box((x, .20, .01), (.07, .10, .02), "iron", .004, 1)]
        if x:
            out.append(tube([(x, -.21, .40), (x, -.23, .62), (x, -.17, .655), (x, .19, .645)], .017, "iron", 8))
    for k in range(5):
        out.append(box((0, -.20 + k * .083, .435), (1.75, .068, .028), "wood", .007, 2))
    for k in range(4):
        z = .53 + k * .092
        out.append(box((0, .163 + (z - .42) * .19, z), (1.75, .026, .072), "wood", .007, 2, rot=(-.19, 0, 0)))
    return out


def mailbox():
    body = [(-.26, .30), (.26, .30), (.26, 1.02)] + [(.26 * math.cos(a), 1.02 + .26 * math.sin(a)) for a in np.linspace(.12, math.pi - .12, 12)] + [(-.26, 1.02)]
    # Rounded top seen from the side: make it facing X, then turn it.
    o = plate(body, -.27, .27, "blue")
    o.data.transform(Matrix.Rotation(math.pi / 2, 4, "Z"))
    m = o.modifiers.new("b", "BEVEL")
    m.width, m.segments, m.limit_method, m.angle_limit = .012, 2, "ANGLE", math.radians(50)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=m.name)
    out = [o, box((0, -.262, 1.03), (.42, .02, .15), "blue", .006), box((0, -.276, 1.09), (.36, .016, .016), "steel", .004),
           box((0, -.264, .66), (.30, .006, .34), "white", .002, 1), box((0, -.268, .74), (.24, .004, .05), "blue"),
           box((0, -.268, .64), (.24, .004, .012), "dark"), box((0, -.268, .60), (.24, .004, .012), "dark"), box((0, -.268, .56), (.17, .004, .012), "dark")]
    for x in (-.22, .22):
        for y in (-.21, .21):
            out.append(box((x, y, .15), (.05, .05, .32), "blue", .004, 1))
            out.append(box((x, y, .008), (.09, .09, .016), "blue", .003, 1))
    return out


def newsbox():
    """A free-paper box."""
    out = [box((0, 0, .72), (.46, .40, .62), "yellow", .02, 3), box((0, 0, 1.045), (.48, .42, .05), "yellow", .018, 3),
           box((0, -.203, .82), (.37, .012, .32), "dark", .01), box((0, -.210, .82), (.32, .006, .27), "paper", .003, 1),
           box((0, -.214, .92), (.29, .003, .045), "dark"), box((-.07, -.214, .80), (.13, .003, .13), "blue"),
           box((.08, -.214, .84), (.12, .003, .012), "dark"), box((.08, -.214, .81), (.12, .003, .012), "dark"), box((.08, -.214, .78), (.12, .003, .012), "dark"),
           box((0, -.225, .64), (.14, .02, .02), "steel", .005), box((0, 0, .24), (.09, .09, .40), "dark", .005, 1), box((0, 0, .02), (.42, .36, .04), "dark", .01)]
    return out


def bikerack():
    arc = [(-.38, 0, 0), (-.38, 0, .55)] + [(-.38 * math.cos(a), 0, .55 + .30 * math.sin(a)) for a in np.linspace(.2, math.pi - .2, 11)] + [(.38, 0, .55), (.38, 0, 0)]
    return [tube(arc, .026, "steel", 12), turned([(0, .06), (.012, .06), (.013, 0)], 14, "steel", (-.38, 0, 0)), turned([(0, .06), (.012, .06), (.013, 0)], 14, "steel", (.38, 0, 0))]


def pit():
    """The square of soil around a street tree, with its iron grate."""
    s, h = .75, .10
    out = [box((0, 0, .004), (2 * s, 2 * s, .012), "soil")]
    for k in range(-5, 6):
        w = k * .126
        for a, b in ((-s + .04, -h * 2), (h * 2, s - .04)) if abs(w) < .22 else ((-s + .04, s - .04),):
            out.append(box(((a + b) / 2, w, .012), (b - a, .048, .012), "iron"))
    for x, y, sx, sy in ((-s, 0, .07, 2 * s + .07), (s, 0, .07, 2 * s + .07), (0, -s, 2 * s, .07), (0, s, 2 * s, .07)):
        out.append(box((x, y, .012), (sx, sy, .02), "iron", .004, 1))
    for y in (-.36, .36):
        out.append(box((0, y, .014), (2 * s - .1, .05, .014), "iron"))
    return out


PROPS = {"lamp": lamp, "stop": stop, "hydrant": hydrant, "bin": bin_, "bench": bench, "mailbox": mailbox,
         "newsbox": newsbox, "bikerack": bikerack, "pit": pit}


# --- Export -------------------------------------------------------------------------------------

def store(o):
    """Writes colour, finish and open sky into the vertices."""
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    floor = [bm.verts.new(p) for p in ((-4, -4, -.001), (4, -4, -.001), (4, 4, -.001), (-4, 4, -.001))]
    bm.faces.new(floor)
    tree = BVHTree.FromBMesh(bm)
    bm.free()
    rng = np.random.default_rng(3)
    d = rng.normal(size=(40, 3))
    dirs = [Vector(v).normalized() for v in d]
    names = [m.name for m in me.materials]
    nor = me.corner_normals
    rgba = np.ones((len(me.loops), 4), np.float32)
    uv = np.zeros((len(me.loops), 2), np.float32)
    cache = {}
    for p in me.polygons:
        col, metal, rough = LOOKS[names[p.material_index]]
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index
            n = Vector(nor[li].vector)
            key = (vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
            if key not in cache:
                start = me.vertices[vi].co + n * .004
                got = tot = 0.0
                for q in dirs:
                    c = q.dot(n)
                    tot += abs(c)
                    if tree.ray_cast(start, q if c > 0 else -q, .8)[0] is None:
                        got += abs(c)
                cache[key] = got / tot
            rgba[li] = (*(math.sqrt(v) for v in col), cache[key])
            uv[li] = (rough, metal)      # glTF flips V: the game reads 1 - metal
    for layer in list(me.uv_layers):
        me.uv_layers.remove(layer)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.ravel())
    att = me.color_attributes.new("look", "FLOAT_COLOR", "CORNER")
    att.data.foreach_set("color", rgba.ravel())
    me.color_attributes.active_color = att
    one = bpy.data.materials.get("prop") or bpy.data.materials.new("prop")
    me.materials.clear()
    me.materials.append(one)
    for p in me.polygons:
        p.material_index = 0


def main():
    bpy.ops.wm.read_homefile(use_empty=True)
    made = []
    for name, fn in PROPS.items():
        o = car.join(name, fn())
        o.name = o.data.name = name
        car.finish(o, 35)
        print("TRIS", name, car.count(o))
        made.append(o)
    if "--preview" in car.ARGS:
        x = 0.0
        for o in made:
            x += o.dimensions.x / 2 + .25
            o.location.x = x
            x += o.dimensions.x / 2 + .25
        scene = bpy.context.scene
        scene.render.engine = "BLENDER_EEVEE"
        scene.world = bpy.data.worlds.new("w")
        scene.world.use_nodes = True
        scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.5, .6, .75, 1)
        scene.world.node_tree.nodes["Background"].inputs[1].default_value = .8
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sun.data.energy = 4
        sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
        scene.collection.objects.link(sun)
        floor = car.make("floor", [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [[0, 1, 2, 3]], ID["stone"])
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        scene.collection.objects.link(cam)
        scene.camera = cam
        cam.location = (x / 2 - 1.5, -9.5, 2.4)
        cam.rotation_euler = (Vector((x / 2, 0, 1.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = 42
        scene.render.resolution_x, scene.render.resolution_y = 1920, 760
        scene.view_settings.view_transform = "AgX"
        scene.render.filepath = option("--preview")
        bpy.ops.render.render(write_still=True)
        for o in made:
            o.location.x = 0
        bpy.data.objects.remove(floor)
    if OUT != "-":
        for o in made:
            store(o)
        bpy.ops.object.select_all(action="DESELECT")
        for o in made:
            o.select_set(True)
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, "props.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_animations=False,
                                  export_vertex_color="ACTIVE", export_materials="PLACEHOLDER", export_apply=False)
        print("DONE", os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    main()
