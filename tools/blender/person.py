"""Builds the people and exports one .glb each.

  blender --background --python tools/blender/person.py -- <MPFB data dir> <UAL1.glb> <out dir> [--only name,name] [--preview dir]

Needs Blender 5.3 with the MPFB add-on and the MakeHuman system assets (clothes, skins, hair).
Walking and running are made in gait.py. The other clips come from Quaternius' Universal Animation
Library, moved onto the MakeHuman skeleton here.
"""
import math, os, sys
import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gait

ARGS = sys.argv[sys.argv.index("--") + 1:]
DATA, MOTION, OUT = ARGS[0], ARGS[1], ARGS[2]


def option(name, default=""):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default


FPS = 30
# The library looks slightly down; people in a street look ahead.
LIFT = Quaternion((1.0, 0.0, 0.0), math.radians(-7.0))

# Everything that makes one person: body shape, then the files to dress it with.
PEOPLE = {
    "man_jacket": dict(
        body=dict(gender=1.0, age=0.52, muscle=0.58, weight=0.5, proportions=0.62, height=0.53),
        race=dict(caucasian=0.8, asian=0.1, african=0.1),
        skin="middleage_caucasian_male", hair="short02", clothes=["male_casualsuit05", "shoes01"],
        brows="eyebrow001", eyes="brown"),
    "man_tee": dict(
        body=dict(gender=1.0, age=0.48, muscle=0.62, weight=0.5, proportions=0.65, height=0.55),
        race=dict(caucasian=0.05, asian=0.0, african=0.95),
        skin="young_african_male", hair="short01", clothes=["male_casualsuit06", "shoes05"],
        cover=[(400, 235, 600, 335), (912, 250, 1275, 418), (1505, 315, 1535, 362)],
        brows="eyebrow006", eyes="brown"),
    "man_suit": dict(
        body=dict(gender=1.0, age=0.62, muscle=0.5, weight=0.58, proportions=0.55, height=0.5),
        race=dict(caucasian=0.1, asian=0.9, african=0.0),
        skin="middleage_asian_male", hair="short04", clothes=["male_elegantsuit01", "shoes03"],
        brows="eyebrow001", eyes="brown"),
    "woman_casual": dict(
        body=dict(gender=0.0, age=0.5, muscle=0.5, weight=0.48, proportions=0.65, height=0.52),
        race=dict(caucasian=0.7, asian=0.2, african=0.1),
        skin="young_caucasian_female", hair="long01", clothes=["female_casualsuit01", "shoes05"],
        cover=[(1466, 328, 1776, 622, -345)], dye=(0.46, 0.13, 0.16), socks=False,
        brows="eyebrow010", eyes="brownlight"),
    "woman_sport": dict(
        body=dict(gender=0.0, age=0.47, muscle=0.58, weight=0.46, proportions=0.68, height=0.54),
        race=dict(caucasian=0.1, asian=0.1, african=0.8),
        skin="young_african_female", hair="ponytail01", clothes=["female_sportsuit01", "shoes06"],
        brows="eyebrow010", eyes="brown", socks=False),
}

# Game name -> clip in the library, and whether it loops. Those in gait.GAITS only take their fingers from it.
CLIPS = {
    "idle": ("Idle_Loop", True), "talk": ("Idle_Talking_Loop", True), "walk": ("Walk_Loop", True),
    "brisk": ("Walk_Loop", True), "jog": ("Jog_Fwd_Loop", True), "sprint": ("Sprint_Loop", True),
    "jump": ("Jump_Loop", True), "fall": ("Death01", False), "drive": ("Driving_Loop", True),
    "sit": ("Sitting_Idle_Loop", True), "chat": ("Sitting_Talking_Loop", True),
}

BONES = {"pelvis": "DEF-hips", "spine_01": "DEF-spine.001", "spine_02": "DEF-spine.002", "spine_03": "DEF-spine.003",
         "neck_01": "DEF-neck", "head": "DEF-head"}
for side in "lr":
    S = side.upper()
    BONES.update({f"clavicle_{side}": f"DEF-shoulder.{S}", f"upperarm_{side}": f"DEF-upper_arm.{S}",
                  f"lowerarm_{side}": f"DEF-forearm.{S}", f"hand_{side}": f"DEF-hand.{S}",
                  f"thigh_{side}": f"DEF-thigh.{S}", f"calf_{side}": f"DEF-shin.{S}",
                  f"foot_{side}": f"DEF-foot.{S}", f"ball_{side}": f"DEF-toe.{S}"})
    for i in (1, 2, 3):
        BONES[f"thumb_0{i}_{side}"] = f"DEF-thumb.0{i}.{S}"
        for f in ("index", "middle", "ring", "pinky"):
            BONES[f"{f}_0{i}_{side}"] = f"DEF-f_{f}.0{i}.{S}"
# Bones whose rest direction is lined up with the source before copying. The torso, neck, clavicles
# and feet keep their own rest shape: the two skeletons place those joints differently inside the
# same body, and lining them up would bend the body.
FINGERS = ("index", "middle", "ring", "pinky", "thumb")
ALIGN = ("upperarm", "lowerarm", "hand", "thigh", "calf", "index", "middle", "ring", "pinky", "thumb")


def activate(obj, *others):
    bpy.ops.object.select_all(action="DESELECT")
    for o in (obj, *others):
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj


def tris(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def find(folder, name, ext):
    d = os.path.join(DATA, folder, name)
    return os.path.join(d, next(f for f in os.listdir(d) if f.endswith(ext)))


def image(path, size, non_color=False):
    img = bpy.data.images.load(path, check_existing=True)
    if img.size[0] > size:
        img.scale(size, size)
    if non_color:
        img.colorspace_settings.name = "Non-Color"
    img.pack()
    return img


def paint_over(img, areas, dye=None):
    """Covers printed logos, and dyes a blue shirt another colour.

    An area is (x0, y0, x1, y1) in pixels from the top left. The print takes the colour around it, or
    the cloth found `shift` pixels to the side when a fifth number is given.
    """
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    for x0, y0, x1, y1, *shift in areas:
        a = px[h - y1:h - y0, x0:x1, :3]
        edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
        base = np.median(edge, axis=0)
        printed = np.abs(a - base).max(axis=2) > 0.035
        for _ in range(3):
            printed[1:] |= printed[:-1]
            printed[:-1] |= printed[1:]
            printed[:, 1:] |= printed[:, :-1]
            printed[:, :-1] |= printed[:, 1:]
        if shift:
            a[printed] = px[h - y1:h - y0, x0 + shift[0]:x1 + shift[0], :3][printed]
        else:
            a[printed] = base
    if dye:
        # The shirt sits above the trousers in the picture; its sleeves are at the lower right.
        zone = np.zeros((h, w), bool)
        zone[h - 890:, :] = True
        zone[:h - 1290, 1480:] = True
        r, g, b = px[..., 0], px[..., 1], px[..., 2]
        cloth, stripe = zone & (b > r * 1.3), zone & (r > b * 1.8)
        shade = (g[cloth] / 0.35)[:, None]
        px[cloth, :3] = np.clip(shade * np.array(dye, np.float32), 0, 1)
        px[stripe, :3] = (0.80, 0.76, 0.68)
    img.pixels.foreach_set(px.ravel())
    img.pack()


def material(obj, name, diffuse, size, normal=None, alpha=False, rough=0.8, cover=(), dye=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = rough
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image(diffuse, size)
    if cover or dye:
        paint_over(tex.image, cover, dye)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if alpha:
        # A round-to-cut keeps leaf-like edges crisp and lets the engine skip sorting.
        cut = nt.nodes.new("ShaderNodeMath")
        cut.operation = "GREATER_THAN"
        cut.inputs[1].default_value = 0.3
        nt.links.new(tex.outputs["Alpha"], cut.inputs[0])
        nt.links.new(cut.outputs[0], bsdf.inputs["Alpha"])
        mat.use_backface_culling = False
    if normal:
        ntex = nt.nodes.new("ShaderNodeTexImage")
        ntex.image = image(normal, min(size, 1024), True)
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.material_index = 0
    return mat


def bake_shape(obj):
    """Shape keys and every modifier but the skeleton become plain geometry."""
    activate(obj)
    if obj.data.shape_keys:
        bpy.ops.object.shape_key_remove(all=True, apply_mix=True)
    for m in list(obj.modifiers):
        if m.type == "ARMATURE":
            continue
        if m.type == "SUBSURF" or not m.show_viewport:
            obj.modifiers.remove(m)
        else:
            bpy.ops.object.modifier_apply(modifier=m.name)


def reduce(obj, target):
    n = tris(obj)
    if n <= target:
        return
    activate(obj)
    m = obj.modifiers.new("reduce", "DECIMATE")
    m.ratio = target / n
    m.use_collapse_triangulate = True
    while obj.modifiers[0] != m:
        bpy.ops.object.modifier_move_up(modifier=m.name)
    bpy.ops.object.modifier_apply(modifier=m.name)


def drop_covered(body, layers):
    """Removes skin that clothes hide, so it can never poke through them."""
    trees = []
    for o in layers:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        trees.append(BVHTree.FromBMesh(bm))
        bm.free()
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bm.normal_update()
    hidden = set()
    for v in bm.verts:
        for t in trees:
            hit = t.ray_cast(v.co - v.normal * 0.004, v.normal, 0.05)
            if hit[0] is not None:
                hidden.add(v)
                break
    # Keep two rows of skin inside every opening (sleeves, collar).
    for _ in range(2):
        hidden = {v for v in hidden if all(e.other_vert(v) in hidden for e in v.link_edges)}
    bmesh.ops.delete(bm, geom=list(hidden), context="VERTS")
    bm.to_mesh(body.data)
    bm.free()


def reduce_body(obj, target):
    """Reduces the body but leaves the face alone: that is what people look at."""
    n = tris(obj)
    if n <= target:
        return
    head = obj.vertex_groups.get("head")
    keep = obj.vertex_groups.new(name="_reduce")
    top = max(v.co.z for v in obj.data.vertices)
    for v in obj.data.vertices:
        w = 1.0
        if head and any(g.group == head.index and g.weight > 0.5 for g in v.groups):
            w = 0.25 if v.co.y < 0.0 and v.co.z > top - 0.24 else 0.75
        keep.add([v.index], w, "REPLACE")
    activate(obj)
    m = obj.modifiers.new("reduce", "DECIMATE")
    m.ratio = target / n
    m.vertex_group = keep.name
    m.vertex_group_factor = 2.0
    m.use_collapse_triangulate = True
    while obj.modifiers[0] != m:
        bpy.ops.object.modifier_move_up(modifier=m.name)
    bpy.ops.object.modifier_apply(modifier=m.name)
    obj.vertex_groups.remove(obj.vertex_groups["_reduce"])


def build(name, spec):
    macro = TargetService.get_default_macro_info_dict()
    macro.update(spec["body"])
    macro["race"] = spec["race"]
    body = HumanService.create_human(macro_detail_dict=macro)
    rig = HumanService.add_builtin_rig(body, "game_engine")
    parts = {"skin": body}

    def add(kind, folder, item, asset_type):
        parts[kind] = HumanService.add_mhclo_asset(find(folder, item, ".mhclo"), body, asset_type=asset_type,
                                                   subdiv_levels=0, material_type="NONE")

    add("eyes", "eyes", "low-poly", "Eyes")
    add("brows", "eyebrows", spec["brows"], "Eyebrows")
    add("lashes", "eyelashes", "eyelashes01", "Eyelashes")
    add("hair", "hair", spec["hair"], "Hair")
    for i, c in enumerate(spec["clothes"]):
        add("cloth" if i == 0 else "shoes", "clothes", c, "Clothes")

    for o in parts.values():
        bake_shape(o)
    if not spec.get("socks", True):
        # Tight trousers and socks fight for the same place: keep the shoe only.
        bm = bmesh.new()
        bm.from_mesh(parts["shoes"].data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.105], context="VERTS")
        bm.to_mesh(parts["shoes"].data)
        bm.free()
    before = {k: tris(o) for k, o in parts.items()}
    drop_covered(body, [parts["cloth"], parts["shoes"]])
    print("SKIN LEFT", tris(body))

    reduce_body(body, 5200)
    reduce(parts["cloth"], 6500)
    reduce(parts["shoes"], 1300)
    reduce(parts["hair"], 3000)
    reduce(parts["eyes"], 200)
    reduce(parts["lashes"], 120)
    reduce(parts["brows"], 80)
    print("TRIS", name, {k: (before[k], tris(o)) for k, o in parts.items()}, "total", sum(tris(o) for o in parts.values()))

    def png(folder, item, part):
        d = os.path.join(DATA, folder, item)
        hits = [f for f in sorted(os.listdir(d)) if f.endswith(".png") and part in f]
        return os.path.join(d, hits[0]) if hits else None

    material(body, "skin", png("skins", spec["skin"], "diffuse"), 2048, rough=0.55)
    material(parts["eyes"], "eyes", os.path.join(DATA, "eyes", "materials", spec["eyes"] + "_eye.png"), 256, rough=0.1)
    material(parts["brows"], "brows", png("eyebrows", spec["brows"], ""), 256, alpha=True)
    material(parts["lashes"], "lashes", png("eyelashes", "eyelashes01", ""), 256, alpha=True)
    material(parts["hair"], "hair", png("hair", spec["hair"], "diffuse"), 1024, png("hair", spec["hair"], "normal"), True, 0.6)
    material(parts["cloth"], "cloth", png("clothes", spec["clothes"][0], "diffuse"), 2048,
             png("clothes", spec["clothes"][0], "normal"), rough=0.85, cover=spec.get("cover", ()), dye=spec.get("dye"))
    material(parts["shoes"], "shoes", png("clothes", spec["clothes"][1], "diffuse"), 512,
             png("clothes", spec["clothes"][1], "normal"), rough=0.6)

    for k, o in parts.items():
        o.name = o.data.name = k
        for uv in list(o.data.uv_layers)[1:]:
            o.data.uv_layers.remove(uv)
        o.data.uv_layers[0].name = "UVMap"
        for a in list(o.data.color_attributes):
            o.data.color_attributes.remove(a)
        for g in list(o.vertex_groups):
            if g.name not in rig.data.bones:
                o.vertex_groups.remove(g)
        for p in o.data.polygons:
            p.use_smooth = True
    activate(body, *[o for o in parts.values() if o is not body])
    bpy.ops.object.join()
    body.name = body.data.name = "person"
    activate(body)
    bpy.ops.object.vertex_group_limit_total(limit=4)
    bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    for m in list(body.modifiers):
        if m.type != "ARMATURE":
            body.modifiers.remove(m)
    print("MODS", [(m.name, m.type) for m in body.modifiers], "parent", body.parent, "dims", tuple(round(v, 3) for v in body.dimensions))
    return body, rig


def library():
    before = set(bpy.data.objects)
    actions = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=MOTION)
    new = [o for o in bpy.data.objects if o not in before]
    src = next(o for o in new if o.type == "ARMATURE")
    clips = {a.name: a for a in bpy.data.actions if a not in actions}
    return src, clips, new


def rest_rot(bone):
    return bone.matrix_local.to_quaternion()


def direction(bone):
    return (bone.tail_local - bone.head_local).normalized()


# Where the limbs point when someone just stands there: (outward, back, up), and how much of it to use.
STAND = {"thigh_l": ((.06, -.05, -1), .9), "calf_l": ((.02, .05, -1), .9), "foot_l": (None, .9),
         "thigh_r": ((.02, .0, -1), .9), "calf_r": ((.01, .03, -1), .9), "foot_r": (None, .9),
         "pelvis": (None, .6), "spine_01": (None, .7), "spine_02": (None, .7), "spine_03": (None, .7), "neck_01": (None, .6)}
ARMS_DOWN = {"upperarm": ((.13, .03, -1), .75), "lowerarm": ((.04, -.16, -1), .75), "hand": ((-.02, -.12, -1), .75)}


def standing(b, now, arms):
    """Eases bone rotation `now` towards a relaxed stance."""
    goal = STAND.get(b.name) or (ARMS_DOWN.get(b.name[:-2]) if arms else None)
    if not goal:
        return now
    to = rest_rot(b)
    if goal[0]:
        out, back, up = goal[0]
        to = direction(b).rotation_difference(Vector((math.copysign(out, b.head_local.x) if out > 0 else -math.copysign(-out, b.head_local.x), back, up)).normalized()) @ to
    return now.slerp(to, goal[1])


def retarget(rig, src, clips, body):
    """Copies how far each bone turned from its rest pose, in world directions."""
    sb, tb = src.data.bones, rig.data.bones
    print("REST", {n: [round(x, 2) for x in direction(tb[n])] for n in ("pelvis", "spine_01", "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l", "thigh_l", "calf_l", "foot_l")})
    order = [b for b in tb if b.name in BONES]
    order.sort(key=lambda b: len(b.parent_recursive))
    lined = {}
    for b in order:
        s = sb[BONES[b.name]]
        q = Quaternion()
        if b.name.startswith(ALIGN):
            q = direction(b).rotation_difference(direction(s))
        lined[b.name] = q
    hip_t = tb["thigh_l"].head_local.z
    hip_s = sb["DEF-thigh.L"].head_local.z
    scale = hip_t / hip_s
    pelvis_rest = tb["pelvis"].head_local.copy()
    hips_rest = sb["DEF-hips"].head_local.copy()
    if not rig.animation_data:
        rig.animation_data_create()
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
    out = []
    scene = bpy.context.scene
    for name, (clip, loop) in CLIPS.items():
        act = clips[clip]
        calm = name in ("idle", "talk")
        src.animation_data_create()
        src.animation_data.action = act
        src.animation_data.action_slot = act.slots[0]
        first, last = act.frame_range
        steps = gait.cycle(rig, body, name) if name in gait.GAITS else None
        frames = gait.FRAMES if steps else max(1, round(last - first))
        new = bpy.data.actions.new(name)
        rig.animation_data.action = new
        for pb in rig.pose.bones:
            pb.matrix_basis = Matrix()
        prev = {}
        lowest = []
        for f in range(frames + 1):
            t = first if steps else first + (last - first) * f / frames
            scene.frame_set(int(t), subframe=t - int(t))
            world = {}
            for b in order:
                s = src.pose.bones[BONES[b.name]]
                turned = s.matrix.to_quaternion() @ rest_rot(s.bone).inverted()
                world[b.name] = turned @ lined[b.name] @ rest_rot(b)
                # The library stands and walks like an action hero: feet apart, fists closed.
                if calm:
                    world[b.name] = standing(b, world[b.name], name == "idle")
                if b.name == "head":
                    world[b.name] = LIFT @ world[b.name]
            if steps:
                for side in "lr":
                    hand = steps[f][0]["hand_" + side] @ world["hand_" + side].inverted()
                    for finger in world:
                        if finger.startswith(FINGERS) and finger.endswith(side):
                            world[finger] = hand @ world[finger]
                world.update(steps[f][0])
            for b in order:
                pb = rig.pose.bones[b.name]
                if b.parent and b.parent.name in world:
                    parent_now = world[b.parent.name]
                    parent_rest = rest_rot(b.parent)
                else:
                    parent_now = parent_rest = rest_rot(b.parent) if b.parent else Quaternion()
                local_rest = parent_rest.inverted() @ rest_rot(b)
                q = local_rest.inverted() @ parent_now.inverted() @ world[b.name]
                if b.name.startswith(FINGERS):
                    q = q.slerp(Quaternion(), 0.55 if name not in ("jog", "sprint") else 0.2)
                if b.name in prev and prev[b.name].dot(q) < 0.0:
                    q.negate()
                prev[b.name] = q
                pb.rotation_quaternion = q
                pb.keyframe_insert("rotation_quaternion", frame=f, group=b.name)
                if b.name == "pelvis":
                    moved = steps[f][1] if steps else (src.pose.bones["DEF-hips"].head - hips_rest) * scale
                    pb.location = rest_rot(b).inverted() @ moved
                    pb.keyframe_insert("location", frame=f, group=b.name)
        out.append(new)
        track = rig.animation_data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, 0, new)
        strip.name = name
        track.mute = True
        rig.animation_data.action = None
    return out


def ground(body, rig, clips):
    """Slides each clip up or down so the lowest foot touches the ground (jumps and falls excepted)."""
    scene = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    for act in clips:
        rig.animation_data.action = act
        rig.animation_data.action_slot = act.slots[0]
        first, last = act.frame_range
        low = []
        for f in range(int(first), int(last) + 1, 2):
            scene.frame_set(f)
            dg.update()
            ev = body.evaluated_get(dg)
            me = ev.to_mesh()
            co = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", co)
            low.append(float(co.reshape(-1, 3)[:, 2].min()))
            ev.to_mesh_clear()
        shift = -float(np.percentile(low, 30))
        print("GROUND", act.name, "lowest", round(min(low), 3), round(max(low), 3), "shift", round(shift, 3))
        if act.name not in ("jump", "drive") and act.name not in gait.GAITS:
            axis = rest_rot(rig.data.bones["pelvis"]).inverted() @ Vector((0, 0, shift))
            for fc in fcurves(act):
                if fc.data_path == 'pose.bones["pelvis"].location':
                    for k in fc.keyframe_points:
                        k.co.y += axis[fc.array_index]
                    fc.update()
        rig.animation_data.action = None
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix()


def fcurves(act):
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                yield from bag.fcurves


def far_copy(body, target=1800):
    """The same person for a distance: few triangles, one material, colours stored in the vertices."""
    o = body.copy()
    o.data = body.data.copy()
    o.name = o.data.name = "far"
    bpy.context.scene.collection.objects.link(o)
    me = o.data
    small = {}
    for i, m in enumerate(me.materials):
        img = next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image.colorspace_settings.name != "Non-Color").image
        w, h = img.size
        px = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(px)
        # Averages the colour around each vertex.
        small[i] = px.reshape(h, w, 4)[:h // 128 * 128, :w // 128 * 128].reshape(128, h // 128, 128, w // 128, 4).mean(axis=(1, 3))
    drop = [i for i, m in enumerate(me.materials) if m.name.startswith(("lashes", "brows"))]
    wear = next(i for i, m in enumerate(me.materials) if m.name.startswith("cloth"))
    att = me.color_attributes.new("tint", "BYTE_COLOR", "CORNER")
    uv = me.uv_layers[0].data
    col = np.ones((len(me.loops), 4), np.float32)
    for p in me.polygons:
        px = small[p.material_index]
        for li in p.loop_indices:
            u, v = uv[li].uv
            col[li, :3] = px[int(v * 127.99) % 128, int(u * 127.99) % 128, :3]
            col[li, 3] = 1.0 if p.material_index == wear else 0.0      # clothes can be dyed in the game
    # With few triangles the head comes through the hair here and there: it gets the colour of the hair.
    is_hair = [m.name.startswith("hair") for m in me.materials]
    points = [v.co for v in me.vertices]
    strands = [p for p in me.polygons if is_hair[p.material_index]]
    if strands:
        tree = BVHTree.FromPolygons(points, [list(p.vertices) for p in strands])
        tone = np.median(col[[li for p in strands for li in p.loop_indices], :3], axis=0)
        for p in me.polygons:
            if is_hair[p.material_index] or p.material_index in drop or p.material_index == wear:
                continue
            if tree.ray_cast(p.center + p.normal * .0005, p.normal, .05)[0] is not None:
                for li in p.loop_indices:
                    col[li, :3] = tone
    att.data.foreach_set("color_srgb", col.ravel())
    me.color_attributes.active_color = att
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in drop], context="FACES")
    bm.to_mesh(me)
    bm.free()
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    plain = bpy.data.materials.new("far")
    me.materials.clear()
    me.materials.append(plain)
    for p in me.polygons:
        p.material_index = 0
    reduce(o, target)
    activate(o)
    bpy.ops.object.vertex_group_limit_total(limit=4)
    print("FAR", tris(o), "vertices", len(o.data.vertices))
    return o


def preview(folder, name, body, rig, clips):
    scene = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except TypeError:
            pass
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.62, 0.72, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    scene.world = world
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.view_settings.view_transform = "AgX"
    shots = [("face", "idle", 0.0, (0.35, -1.0, 1.68), (0, -0.02, 1.62), 70, (700, 700)),
             ("body", "idle", 0.0, (1.1, -3.4, 1.35), (0, 0, 0.92), 55, (500, 900)),
             ("walk", "walk", 0.25, (2.6, -2.4, 1.3), (0, 0, 0.92), 55, (500, 900)),
             ("walk2", "walk", 0.5, (3.4, -0.3, 1.1), (0, 0, 0.92), 55, (500, 900)),
             ("sprint", "sprint", 0.3, (3.4, -0.6, 1.1), (0, 0, 0.92), 55, (600, 900)),
             ("back", "walk", 0.7, (-1.2, 3.3, 1.4), (0, 0, 0.92), 55, (500, 900)),
             ("sit", "sit", 0.3, (2.6, -1.6, 1.1), (0, 0, 0.7), 55, (600, 900)),
             ("chat", "chat", 0.4, (2.6, -1.6, 1.1), (0, 0, 0.7), 55, (600, 900))]
    by = {a.name: a for a in clips}
    for tag, clip, at, pos, look, lens, res in shots:
        act = by[clip]
        rig.animation_data.action = act
        rig.animation_data.action_slot = act.slots[0]
        scene.frame_set(int(act.frame_range[0] + (act.frame_range[1] - act.frame_range[0]) * at))
        cam.location = pos
        cam.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        scene.render.resolution_x, scene.render.resolution_y = res
        scene.render.filepath = os.path.join(folder, f"{name}_{tag}.png")
        bpy.ops.render.render(write_still=True)
    rig.animation_data.action = None
    for o in (sun, cam):
        bpy.data.objects.remove(o)


def save_textures(body, name):
    """The game makes its own materials: it only needs the pictures, next to the model."""
    folder = os.path.join(OUT, "textures")
    os.makedirs(folder, exist_ok=True)
    for m in body.data.materials:
        part = m.name.split(".")[0]
        for n in m.node_tree.nodes:
            if n.type != "TEX_IMAGE":
                continue
            kind = "normal" if n.image.colorspace_settings.name == "Non-Color" else "color"
            # A copy would go back to the original file: take the pixels as they are now.
            w, h = n.image.size
            px = np.empty(w * h * 4, np.float32)
            n.image.pixels.foreach_get(px)
            img = bpy.data.images.new("out", w, h, alpha=True)
            img.colorspace_settings.name = n.image.colorspace_settings.name
            img.alpha_mode = "CHANNEL_PACKED"
            img.pixels.foreach_set(px)
            img.filepath_raw = os.path.join(folder, f"{name}_{part}_{kind}.webp")
            img.file_format = "WEBP"
            img.save(quality=88)
            print("TEXTURE", name, part, kind, tuple(img.size))


def main():
    only = [n for n in option("--only").split(",") if n]
    for name, spec in PEOPLE.items():
        if only and name not in only:
            continue
        bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=False)
        bpy.context.scene.render.fps = FPS
        body, rig = build(name, spec)
        src, clips, extra = library()
        made = retarget(rig, src, clips, body)
        for o in extra:
            if o.name in bpy.data.objects:
                bpy.data.objects.remove(o, do_unlink=True)
        for a in list(clips.values()):
            bpy.data.actions.remove(a)
        ground(body, rig, made)
        rig.name = "rig"
        if "--preview" in ARGS:
            preview(option("--preview"), name, body, rig, made)
        far = far_copy(body)
        save_textures(body, name)
        activate(body, rig, far)
        os.makedirs(OUT, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", use_selection=True,
                                  export_animations=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
                                  export_optimize_animation_size=True, export_image_format="NONE",
                                  export_yup=True, export_skins=True, export_morph=False, export_vertex_color="ACTIVE", export_tangents=False)
        print("DONE", name, os.path.getsize(os.path.join(OUT, name + ".glb")) // 1024, "KB")


main()
