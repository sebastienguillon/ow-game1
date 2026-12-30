"""Builds the people of 1984 and exports one .glb each.

  blender --background --python tools/blender/person.py -- <MakeHuman data dir> <UAL1.glb> <out dir> [--only name,name] [--preview dir] [--dress dir]

Needs Blender 5.3 with the MPFB add-on, the MakeHuman system assets and these packs of the MakeHuman community, all CC0
(static.makehumancommunity.org/assets/assetpacks.html), unpacked into the same data folder: skirts01, dress01, pants01, shirts01, shoes01,
suits01, hair01, glasses01. A few assets in them carry another licence in their own file: docs/CREDITS.md lists those in use.
A person takes 70 s: start several at once with --only. `--dress` stops before the animations and draws how the clothes sit (15 s).

Clothes and hair lose their colour here: scripts/characters/wardrobe.gd dyes them, so that one model makes many people. What a garment's
pieces are dyed with stands in GARMENTS and goes into the alpha channel of its picture (ZONES).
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
import crowd_lod
import gait

ARGS = sys.argv[sys.argv.index("--") + 1:]
DATA, MOTION, OUT = ARGS[0], ARGS[1], ARGS[2]


def option(name, default=""):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default


FPS = 30
# The library looks slightly down; people in a street look ahead.
LIFT = Quaternion((1.0, 0.0, 0.0), math.radians(-7.0))

# What the game dyes: the alpha channel of a garment's picture, and of the light copy's colours (Wardrobe, person_cloth and person_far).
# Never 0 in the picture: whatever packs it may throw away the colour there.
ZONES = dict(keep=.30, bottom=.65, top=1.0)
FAR_ZONES = dict(keep=0.0, skin=.25, hair=.5, bottom=.75, top=1.0)
NEUTRAL = .5      # linear brightness of a dyed cloth: the shaders multiply by the dye and by 1 / NEUTRAL

# Garments. pieces: what the loose parts of the mesh are dyed with, the largest first, the last one for all the rest (None: left out).
# tris: how many triangles may be left. normal: the picture with the folds. hem: a skirt that ends so far below the knee (m) and moves with both legs; skirt: which piece it is, if not "bottom". iron: see iron(). contrast: how much of the pattern stays.
GARMENTS = {
    "male_casualsuit05": dict(pieces=["top", "bottom", "keep", "top"], normal="normal", tris=6500, size=2048),      # field jacket, striped shirt, jeans
    "male_casualsuit03": dict(pieces=["top", "bottom"], normal="normal"),                                   # striped shirt, jeans
    "male_casualsuit01": dict(pieces=["top"], normal="normal", tris=5200),                                  # work shirt and trousers
    "toigo_male_suit_3": dict(pieces=["top", "bottom", "keep", "bottom", "top", "top", "keep"], normal="norm", tris=6500),      # the fourth is the tie
    "toigo_male_double-breasted_suit": dict(pieces=["bottom", "top", "keep", "keep", "keep", "top", "top", "keep"], normal="norm", tris=6500),
    "toigo_fisherman_sweater": dict(pieces=["top"], normal="NORM", tris=3200),
    "namuhekam_male_polo_shirt": dict(pieces=["top"], normal="Normal", tris=2600),
    "toigo_wool_pants": dict(pieces=["bottom"], tris=2200, iron=True),
    "female_casualsuit01": dict(pieces=[None, "bottom"], normal="normal"),                                  # only its jeans
    "female_elegantsuit01": dict(pieces=["top", "bottom"], normal="normal", hem=.05),                    # striped blouse, straight skirt
    "female_elegantsuit01:top": dict(pieces=["top", None], normal="normal"),
    "toigo_female_suit": dict(pieces=["top", "keep", "bottom", "keep"], tris=6500, hem=.06),             # pearls are the second piece
    "toigo_long_full_skirt": dict(pieces=["bottom"], tris=2600, hem=.19, contrast=.25),
    "aethelraed_flapper_dress": dict(pieces=["top", None], tris=4200, hem=.16, skirt="top", contrast=.5),
}

SHOES = {"shoes01": .38}      # how much of their light is left: these were orange

# Everything that makes one person: the body, the skin, the hair, and what they wear from the inside out. The last is the shoes.
PEOPLE = {
    "man_jacket": dict(      # the player, too
        body=dict(gender=1.0, age=0.52, muscle=0.58, weight=0.5, proportions=0.62, height=0.53),
        race=dict(caucasian=0.8, asian=0.1, african=0.1),
        skin="middleage_caucasian_male", hair="short02", wear=["male_casualsuit05", "shoes01"],
        brows="eyebrow001", eyes="brown"),
    "man_suit": dict(
        body=dict(gender=1.0, age=0.64, muscle=0.5, weight=0.58, proportions=0.55, height=0.52),
        race=dict(caucasian=1.0, asian=0.0, african=0.0),
        skin="middleage_caucasian_male", hair="short04", wear=["toigo_male_suit_3", "shoes03"],
        brows="eyebrow001", eyes="blue"),
    "man_worker": dict(
        body=dict(gender=1.0, age=0.6, muscle=0.66, weight=0.6, proportions=0.45, height=0.46),
        race=dict(caucasian=0.95, asian=0.0, african=0.05),
        skin="middleage_caucasian_male", hair="short01", wear=["male_casualsuit01", "shoes01"], moustache=True,
        brows="eyebrow012", eyes="brown"),
    "man_sweater": dict(
        body=dict(gender=1.0, age=0.47, muscle=0.5, weight=0.42, proportions=0.62, height=0.56),
        race=dict(caucasian=1.0, asian=0.0, african=0.0),
        skin="young_caucasian_male", hair="short02", wear=["toigo_wool_pants", "toigo_fisherman_sweater", "shoes05"],
        brows="eyebrow001", eyes="brownlight"),
    "man_shirt": dict(
        body=dict(gender=1.0, age=0.58, muscle=0.52, weight=0.62, proportions=0.5, height=0.48),
        race=dict(caucasian=0.95, asian=0.05, african=0.0),
        skin="middleage_caucasian_male", hair="short01", wear=["toigo_wool_pants", "namuhekam_male_polo_shirt", "shoes01"],
        brows="eyebrow012", eyes="brown"),
    "man_old": dict(
        body=dict(gender=1.0, age=0.86, muscle=0.42, weight=0.55, proportions=0.45, height=0.42),
        race=dict(caucasian=1.0, asian=0.0, african=0.0),
        skin="old_caucasian_male", hair="short04", wear=["toigo_male_double-breasted_suit", "shoes03"], cap=True, glasses=True,
        brows="eyebrow001", eyes="blue"),
    "man_african": dict(
        body=dict(gender=1.0, age=0.5, muscle=0.58, weight=0.48, proportions=0.62, height=0.50),      # not taller, or the head comes through the roofs of low cars
        race=dict(caucasian=0.0, asian=0.0, african=1.0),
        skin="young_african_male", hair="short01", wear=["male_casualsuit03", "shoes01"],
        brows="eyebrow012", eyes="brown"),
    "man_asian": dict(
        body=dict(gender=1.0, age=0.58, muscle=0.48, weight=0.5, proportions=0.55, height=0.46),
        race=dict(caucasian=0.0, asian=1.0, african=0.0),
        skin="middleage_asian_male", hair="short04", wear=["toigo_wool_pants", "namuhekam_male_polo_shirt", "shoes03"], glasses=True,
        brows="eyebrow001", eyes="brown"),
    "woman_casual": dict(
        body=dict(gender=0.0, age=0.48, muscle=0.5, weight=0.46, proportions=0.65, height=0.52),
        race=dict(caucasian=1.0, asian=0.0, african=0.0),
        skin="young_caucasian_female", hair="long01", wear=["female_casualsuit01", "toigo_fisherman_sweater", "shoes05"], socks=False,
        brows="eyebrow006", eyes="brownlight"),
    "woman_skirt": dict(
        body=dict(gender=0.0, age=0.54, muscle=0.48, weight=0.5, proportions=0.6, height=0.5),
        race=dict(caucasian=1.0, asian=0.0, african=0.0),
        skin="young_caucasian_female", hair="toigo_curled_under_bob", wear=["female_elegantsuit01:top", "toigo_long_full_skirt", "toigo_ballet_flats"],
        brows="eyebrow006", eyes="blue"),
    "woman_suit": dict(
        body=dict(gender=0.0, age=0.6, muscle=0.5, weight=0.48, proportions=0.62, height=0.53),
        race=dict(caucasian=1.0, asian=0.0, african=0.0),
        skin="middleage_caucasian_female", hair="toigo_blunt_bob", wear=["toigo_female_suit", "toigo_mj_cloth_shoes"],
        brows="eyebrow006", eyes="green"),
    "woman_dress": dict(
        body=dict(gender=0.0, age=0.6, muscle=0.48, weight=0.6, proportions=0.5, height=0.46),
        race=dict(caucasian=0.95, asian=0.05, african=0.0),
        skin="middleage_caucasian_female", hair="toigo_curled_under_bob_with_bangs", wear=["aethelraed_flapper_dress", "toigo_ballet_flats"],
        brows="eyebrow006", eyes="brown"),
    "woman_blouse": dict(
        body=dict(gender=0.0, age=0.55, muscle=0.5, weight=0.47, proportions=0.62, height=0.52),
        race=dict(caucasian=1.0, asian=0.0, african=0.0),
        skin="young_caucasian_female", hair="short02", wear=["toigo_wool_pants", "female_elegantsuit01:top", "toigo_ballet_flats"],
        brows="eyebrow006", eyes="brown"),
    "woman_old": dict(
        body=dict(gender=0.0, age=0.87, muscle=0.42, weight=0.62, proportions=0.4, height=0.38),
        race=dict(caucasian=1.0, asian=0.0, african=0.0),
        skin="old_caucasian_female", hair="afro01", wear=["toigo_long_full_skirt", "toigo_fisherman_sweater", "toigo_mj_cloth_shoes"], glasses=True,
        brows="eyebrow006", eyes="blue"),
    "woman_african": dict(
        body=dict(gender=0.0, age=0.52, muscle=0.52, weight=0.52, proportions=0.6, height=0.52),
        race=dict(caucasian=0.0, asian=0.0, african=1.0),
        skin="young_african_female", hair="afro01", wear=["female_elegantsuit01", "toigo_mj_cloth_shoes"],
        brows="eyebrow006", eyes="brown"),
    "woman_asian": dict(
        body=dict(gender=0.0, age=0.52, muscle=0.48, weight=0.45, proportions=0.6, height=0.45),
        race=dict(caucasian=0.0, asian=1.0, african=0.0),
        skin="young_asian_female", hair="toigo_blunt_bob_with_bangs", wear=["toigo_wool_pants", "female_elegantsuit01:top", "toigo_ballet_flats"],
        brows="eyebrow006", eyes="brown"),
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


def loose_parts(mesh):
    """The faces of each loose part, the largest first."""
    top = list(range(len(mesh.vertices)))

    def root(i):
        while top[i] != i:
            top[i] = top[top[i]]
            i = top[i]
        return i
    for e in mesh.edges:
        top[root(e.vertices[0])] = root(e.vertices[1])
    parts = {}
    for p in mesh.polygons:
        parts.setdefault(root(p.vertices[0]), []).append(p.index)
    return sorted(parts.values(), key=lambda f: (-len(f), f[0]))


def zones_of(obj, pieces):
    """The faces of each kind of piece."""
    kinds = {}
    for i, faces in enumerate(loose_parts(obj.data)):
        kinds.setdefault(pieces[min(i, len(pieces) - 1)], []).extend(faces)
    return kinds


def mark(obj, kinds):
    """Writes on every face which dye it takes, for the light copy. The number survives the reduction."""
    att = obj.data.attributes.new("zone", "FLOAT", "FACE")
    value = np.zeros(len(obj.data.polygons), np.float32)
    for zone, faces in kinds.items():
        value[faces] = FAR_ZONES[zone]
    att.data.foreach_set("value", value)


def leave_out(obj, faces):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[f] for f in faces], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()


def covered(mesh, faces, n):
    """Which of n x n pixels of its picture those faces use, and a little around them."""
    uv = mesh.uv_layers[0].data
    out = np.zeros((n, n), bool)
    for f in faces:
        c = np.array([uv[i].uv[:] for i in mesh.polygons[f].loop_indices]) * n
        for k in range(1, len(c) - 1):
            t = c[[0, k, k + 1]]
            lo, hi = np.clip(np.floor(t.min(0)).astype(int) - 1, 0, n - 1), np.clip(np.ceil(t.max(0)).astype(int) + 1, 0, n - 1)
            x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1) + .5, np.arange(lo[1], hi[1] + 1) + .5)
            (ax, ay), (bx, by), (cx, cy) = t
            area = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(area) < 1e-9:
                continue
            u = ((bx - x) * (cy - y) - (cx - x) * (by - y)) / area
            v = ((cx - x) * (ay - y) - (ax - x) * (cy - y)) / area
            near = 1.0 / max(math.sqrt(abs(area)), 1.0)
            out[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1] |= (u > -near) & (v > -near) & (u + v < 1 + near)
    for _ in range(max(n // 256, 1)):
        out[1:] |= out[:-1]
        out[:-1] |= out[1:]
        out[:, 1:] |= out[:, :-1]
        out[:, :-1] |= out[:, 1:]
    return out


def linear(c):
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def coded(c):
    return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)


def pixels(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(h, w, 4)


def smaller(px, size):
    """At most `size` pixels wide."""
    h, w = px.shape[:2]
    if h != w or w <= size:
        return px
    k = next(k for k in range(w // size, 0, -1) if w % k == 0)
    px = px.reshape(w // k, k, w // k, k, 4).mean(axis=(1, 3))
    n = px.shape[0]
    if n == size:
        return px
    at = np.clip((np.arange(size) + .5) * n / size - .5, 0, n - 1)
    i, f = np.minimum(at.astype(int), n - 2), (at - np.minimum(at.astype(int), n - 2)).astype(np.float32)
    rows = px[i] * (1 - f)[:, None, None] + px[i + 1] * f[:, None, None]
    return rows[:, i] * (1 - f)[None, :, None] + rows[:, i + 1] * f[None, :, None]


def neutral(px, where, contrast=1.0):
    """Takes the colour out of the cloth (or hair) there and brings its middle to NEUTRAL, so that a dye gives its own colour."""
    light = linear(px[where][:, :3]) @ np.array((.2126, .7152, .0722), np.float32)
    middle = max(float(np.median(light)), 1e-4)
    # The folds of a dark cloth would come out stronger than those of a pale one.
    even = np.clip((np.maximum(light, 1e-4) / middle) ** (contrast * min(1.0, .5 + middle * 4.0)), .12, 1.9)
    px[where, :3] = coded(np.clip(even * NEUTRAL, 0, 1))[:, None]


def picture_of(name, px, non_color=False):
    """A picture of the game from an array. The material shows it here, save_textures() writes it."""
    h, w = px.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.colorspace_settings.name = "Non-Color" if non_color else "sRGB"
    img.alpha_mode = "CHANNEL_PACKED"
    img.pixels.foreach_set(px.astype(np.float32).ravel())
    img.update()
    img.pack()
    return img


def material(obj, kind, asset, color, size, normal=None, alpha=False, rough=0.8, kinds=None, contrast=1.0):
    """The material `kind`-`asset`: the game makes its own from that name (Person._material). `kinds`: the faces of each zone."""
    name = f"{kind}-{asset}"
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = rough
    px = color if isinstance(color, np.ndarray) else smaller(pixels(color), size)
    if kinds:
        px[..., 3] = ZONES["keep"]
        for zone, faces in kinds.items():
            if zone in ("top", "bottom"):
                where = covered(obj.data, faces, px.shape[0])
                neutral(px, where, contrast)
                px[where, 3] = ZONES[zone]
    elif kind == "hair":
        strands = px[..., 3] > .4
        neutral(px, strands)
        px[~strands, :3] = coded(NEUTRAL)      # or the strands get a black fringe from afar
    elif kind == "shoes":
        px[..., :3] = coded(linear(px[..., :3]) * SHOES.get(asset, 1.0))
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.name = "color"
    tex.image = picture_of(name + "_color", px)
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
        ntex.name = "normal"
        ntex.image = picture_of(name + "_normal", smaller(pixels(normal), min(size, 1024)), True)
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.material_index = 0
    return mat


def smooth(lo, hi, x):
    t = min(max((x - lo) / (hi - lo), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def flow(obj, rig):
    """A skirt hangs from the hips and goes with both legs. As fitted, each point follows the nearest leg, and the cloth tears in the middle."""
    bones = rig.data.bones
    hip, knee = bones["thigh_l"].head_local.z, bones["calf_l"].head_local.z
    left = math.copysign(1.0, bones["thigh_l"].head_local.x)
    groups = {n: obj.vertex_groups.get(n) or obj.vertex_groups.new(name=n) for n in ("pelvis", "thigh_l", "thigh_r", "calf_l", "calf_r")}
    for v in obj.data.vertices:
        t = smooth(hip + .04, hip - .16, v.co.z)
        arm = sum(g.weight for g in v.groups if any(k in obj.vertex_groups[g.group].name for k in ("arm", "hand", "_0")) and "spine" not in obj.vertex_groups[g.group].name)
        if t <= 0.0 or arm > .1:
            continue
        old = {g.group: g.weight for g in v.groups}
        side = smooth(-.10, .10, v.co.x * left)
        shin = smooth(knee + .05, knee - .14, v.co.z) * .7
        new = {i: w * (1 - t) for i, w in old.items()}
        for name, w in (("thigh_l", side * (1 - shin)), ("thigh_r", (1 - side) * (1 - shin)), ("calf_l", side * shin), ("calf_r", (1 - side) * shin)):
            new[groups[name].index] = new.get(groups[name].index, 0.0) + w * t
        for i, w in new.items():
            obj.vertex_groups[i].add([v.index], w, "REPLACE")


def hang(obj, rig, below, faces=None):
    """Makes a skirt end `below` the knee (m): in 1984 hardly any skirt showed it."""
    bones = rig.data.bones
    hip, goal = bones["thigh_l"].head_local.z - .02, bones["calf_l"].head_local.z - below
    own = {i for f in faces for i in obj.data.polygons[f].vertices} if faces else range(len(obj.data.vertices))
    # A hem that dips here and there: most of it counts.
    low = sorted(obj.data.vertices[i].co.z for i in own)
    hem = low[len(low) // 50]
    for i in own:
        v = obj.data.vertices[i]
        if v.co.z < hip:
            v.co.z = hip + (v.co.z - hip) * (hip - goal) / (hip - hem)


def iron(obj, rig, rounds=60):
    """Smooths the front of trousers below the waist: fitted to the points of a helper shape there, the cloth stood out in a lump."""
    hip = rig.data.bones["thigh_l"].head_local.z
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    share = {}
    for v in bm.verts:
        x, y, z = v.co
        w = smooth(.085, .045, abs(x)) * smooth(hip - .17, hip - .11, z) * smooth(hip + .09, hip + .03, z) * smooth(.02, -.03, y)
        if w > 0.0 and not v.is_boundary:
            share[v] = w
    for _ in range(rounds):
        to = {v: sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) for v in share}
        for v, w in share.items():
            v.co = v.co.lerp(to[v], .6 * w)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def push_out(outer, inner, reach=.04, gap=.007):
    """Lifts cloth that lies inside the cloth it is worn over."""
    bm = bmesh.new()
    bm.from_mesh(inner.data)
    tree = BVHTree.FromBMesh(bm)
    bm.free()
    moved = {}
    normals = [v.normal.copy() for v in outer.data.vertices]
    for v, n in zip(outer.data.vertices, normals):
        flat = Vector((n.x, n.y, 0))
        if flat.length < .3:
            continue
        flat.normalize()
        hit = tree.ray_cast(v.co - flat * .001, flat, reach)
        if hit[0] is not None:
            moved[v.index] = flat * (hit[3] + gap)
    for i, d in moved.items():
        outer.data.vertices[i].co += d


def flat_cap(body, rig):
    """The cap of an old Parisian: a flat crown, wider than the head and pulled forward over a short peak."""
    group = body.vertex_groups["head"].index
    head = [v.co for v in body.data.vertices if any(g.group == group and g.weight > .5 for g in v.groups)]
    top = max(c.z for c in head)
    skull = [c for c in head if c.z > top - .085]
    front, back = min(c.y for c in skull), max(c.y for c in skull)
    wide = max(abs(c.x) for c in skull)
    middle, half = (front + back) / 2, (back - front) / 2
    bm = bmesh.new()
    around = 28
    # Rings from the band to the middle of the crown: (width, height).
    rings = []
    for r, h in ((1.05, -.072), (1.12, -.056), (1.24, -.036), (1.22, -.020), (1.0, -.002), (.6, .010), (.15, .012)):
        ring = []
        for k in range(around):
            a = 2 * math.pi * k / around
            y = middle - math.cos(a) * half * r
            # The crown leans forward.
            ring.append(bm.verts.new((math.sin(a) * wide * r, y - .016 * (h > -.06), top + h - .12 * (middle - y) * (h > -.03))))
        rings.append(ring)
    for low, high in zip(rings, rings[1:]):
        for k in range(around):
            bm.faces.new((low[k], low[(k + 1) % around], high[(k + 1) % around], high[k]))
    bm.faces.new(rings[-1])
    # The peak, seen from both sides.
    edge = []
    for k in range(-6, 7):
        a = math.pi * .5 * k / 6 * .82
        c = math.cos(a)
        root = (math.sin(a) * wide * 1.06, middle - c * half * 1.07, top - .064)
        tip = (math.sin(a) * wide * 1.02, middle - c * half * 1.07 - .052 * c ** .6, top - .080)
        edge.append([bm.verts.new(q) for q in (root, tip)] + [bm.verts.new((q[0], q[1], q[2] - .005)) for q in (tip, root)])
    for a, b in zip(edge, edge[1:]):
        for k in range(3):
            bm.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops:
            l[layer].uv = (l.vert.co.x * 5 + .5, l.vert.co.y * 5 + .5)
    me = bpy.data.meshes.new("cap")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("cap", me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = body.parent
    o.vertex_groups.new(name="head").add(range(len(me.vertices)), 1.0, "REPLACE")
    o.modifiers.new("rig", "ARMATURE").object = rig
    return o


def moustache(body, rig):
    """A trimmed moustache: a cushion on the skin above the upper lip."""
    skin = BVHTree.FromPolygons([v.co for v in body.data.vertices], [list(q.vertices) for q in body.data.polygons])
    top = max(v.co.z for v in body.data.vertices)

    def face(x, z):
        hit = skin.ray_cast(Vector((x, -1.0, z)), Vector((0.0, 1.0, 0.0)))
        return hit[0]
    # Down the middle of the face: the tip of the nose, then the upper lip.
    line = [(z, face(0.0, z).y) for z in np.arange(top - .09, top - .20, -.0005)]
    nose = min(range(len(line)), key=lambda i: line[i][1])
    lip = min(range(nose + 24, nose + 64), key=lambda i: line[i][1])
    low = line[lip][0] + .003
    high = low + .012
    wide, across, down = .029, 18, 5
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    grid = []
    for i in range(across + 1):
        u = 2 * i / across - 1
        droop = .007 * abs(u) ** 2.2
        shut = (1 - abs(u) ** 5)      # the ends are narrower
        row = []
        for j in range(down + 1):
            v = j / down
            z = high - droop + (low - high) * (.5 + (v - .5) * (.35 + .65 * shut))
            at = face(u * wide, z)
            row.append(bm.verts.new((at.x, at.y - (-.001 + .0055 * math.sin(math.pi * v) ** .7 * (.35 + .65 * shut)), z)))
        grid.append(row)
    for i in range(across):
        for j in range(down):
            f = bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
            for l, (a, b) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))):
                l[layer].uv = (a / across, 1 - b / down)
    me = bpy.data.meshes.new("moustache")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("moustache", me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = body.parent
    o.vertex_groups.new(name="head").add(range(len(me.vertices)), 1.0, "REPLACE")
    o.modifiers.new("rig", "ARMATURE").object = rig
    print("MOUSTACHE", round(top - high, 4), round(top - low, 4))
    return o


def strands():
    """Short hair combed down, for the moustache."""
    rng = np.random.default_rng(1984)
    px = np.ones((64, 128, 4), np.float32)
    tone = np.repeat(rng.normal(0, .13, (16, 128)), 4, axis=0) + rng.normal(0, .10, (1, 128))
    px[..., :3] = coded(np.clip(NEUTRAL + tone, .15, 1))[..., None]
    return px


def tweed():
    rng = np.random.default_rng(84)
    px = np.ones((128, 128, 4), np.float32)
    y, x = np.mgrid[0:128, 0:128]
    slant = np.where((x // 8) % 2 == 0, x + y, x - y)
    px[..., :3] = coded(np.clip(NEUTRAL + .035 * np.sign(np.sin(slant * math.pi / 2)) + rng.normal(0, .06, (128, 128)), .1, .95))[..., None]
    px[..., 3] = ZONES["bottom"]
    return px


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


def drop_covered(inner, layers, reach=0.05, depth=0.004, rows=2):
    """Removes skin that clothes hide, and cloth under other cloth, so it can never poke through."""
    trees = []
    for o in layers:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        trees.append(BVHTree.FromBMesh(bm))
        bm.free()
    bm = bmesh.new()
    bm.from_mesh(inner.data)
    bm.normal_update()
    hidden = set()
    for v in bm.verts:
        for t in trees:
            hit = t.ray_cast(v.co - v.normal * depth, v.normal, reach)
            if hit[0] is not None:
                hidden.add(v)
                break
    # Keep two rows of skin inside every opening (sleeves, collar), but not at the ankles: there it comes through at every step.
    for _ in range(rows):
        hidden = {v for v in hidden if v.co.z < .3 or all(e.other_vert(v) in hidden for e in v.link_edges)}
    bmesh.ops.delete(bm, geom=list(hidden), context="VERTS")
    bm.to_mesh(inner.data)
    bm.free()


def no_legs_under(body, cloth, faces):
    """Removes the legs up under a skirt (at every step a thigh came through a narrow one) or ironed trousers."""
    heights = [cloth.data.vertices[i].co.z for f in faces for i in cloth.data.polygons[f].vertices]
    low, high = min(heights) + .08, max(heights) - .04
    legs = {g.index for g in body.vertex_groups if g.name.startswith(("thigh", "calf", "pelvis"))}
    gone = [p.index for p in body.data.polygons if all(
        low < body.data.vertices[i].co.z < high and sum(g.weight for g in body.data.vertices[i].groups if g.group in legs) > .5 for i in p.vertices)]
    leave_out(body, gone)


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


def png(folder, item, part):
    d = os.path.join(DATA, folder, item)
    hits = [f for f in sorted(os.listdir(d)) if f.endswith(".png") and part.lower() in f.lower()]
    return os.path.join(d, hits[0]) if hits else None


def color_of(folder, item):
    """The picture with the colours. The makers name it as they like: none of the others."""
    d = os.path.join(DATA, folder, item)
    other = ("norm", "bump", "spec", "_ao", "rough", "height", "mask")
    hits = [f for f in sorted(os.listdir(d)) if f.lower().endswith(".png") and not any(k in f.lower() for k in other)]
    return os.path.join(d, sorted(hits, key=lambda f: "diff" not in f.lower())[0])


def build(name, spec):
    macro = TargetService.get_default_macro_info_dict()
    macro.update(spec["body"])
    macro["race"] = spec["race"]
    body = HumanService.create_human(macro_detail_dict=macro)
    rig = HumanService.add_builtin_rig(body, "game_engine")

    def add(folder, item, asset_type):
        return HumanService.add_mhclo_asset(find(folder, item, ".mhclo"), body, asset_type=asset_type, subdiv_levels=0, material_type="NONE")

    eyes, brows, lashes = add("eyes", "low-poly", "Eyes"), add("eyebrows", spec["brows"], "Eyebrows"), add("eyelashes", "eyelashes01", "Eyelashes")
    hair = add("hair", spec["hair"], "Hair")
    *garments, shoe = spec["wear"]
    worn = [(g, add("clothes", g.split(":")[0], "Clothes")) for g in garments]
    shoes = add("clothes", shoe, "Clothes")
    extras = {}
    if spec.get("glasses"):
        extras["glasses"] = add("clothes", "spamrakuen_tbm_glasses_frames_01", "Clothes")
    for o in [body, eyes, brows, lashes, hair, shoes, *extras.values(), *(o for _, o in worn)]:
        bake_shape(o)
    if spec.get("cap"):
        extras["cap"] = flat_cap(body, rig)
        # Hair that stands higher than the band of the cap would come through it.
        top = max(v.co.z for v in body.data.vertices)
        leave_out(hair, [p.index for p in hair.data.polygons if max(hair.data.vertices[i].co.z for i in p.vertices) > top - .045])
    if spec.get("moustache"):
        extras["moustache"] = moustache(body, rig)
    if not spec.get("socks", True):
        # Tight trousers and socks fight for the same place: keep the shoe only.
        leave_out(shoes, [p.index for p in shoes.data.polygons if min(shoes.data.vertices[i].co.z for i in p.vertices) > 0.095])

    # Dyes and pictures come before the reduction: both need the pieces whole.
    for g, o in worn:
        how = GARMENTS[g]
        asset = g.split(":")[0]
        if None in how["pieces"]:
            whole = GARMENTS.get(asset, how)["pieces"]
            whole = ["top" if p is None else p for p in whole]
        else:
            whole = how["pieces"]
        kinds = zones_of(o, whole)
        # The picture must be the same whoever wears which half of it: people share it.
        material(o, "cloth", asset, color_of("clothes", asset), how.get("size", 1024),
                 png("clothes", asset, how["normal"]) if how.get("normal") else None, rough=.85, kinds=kinds, contrast=how.get("contrast", 1.0))
        mark(o, kinds)
        gone = zones_of(o, how["pieces"]).get(None)
        if gone:
            leave_out(o, gone)
        if how.get("iron"):
            iron(o, rig)
        if "hem" in how:
            hang(o, rig, how["hem"], zones_of(o, how["pieces"]).get(how.get("skirt", "bottom")))
            flow(o, rig)
    if "cap" in extras:
        cap = extras["cap"]
        material(cap, "cloth", "cap", tweed(), 128, rough=.9)
        mark(cap, {"bottom": list(range(len(cap.data.polygons)))})
    skin = spec["skin"]
    material(body, "skin", skin, png("skins", skin, "diffuse"), 2048, rough=0.55)
    material(eyes, "eyes", spec["eyes"], os.path.join(DATA, "eyes", "materials", spec["eyes"] + "_eye.png"), 256, rough=0.1)
    material(brows, "brows", spec["brows"], png("eyebrows", spec["brows"], ""), 256, alpha=True)
    material(lashes, "lashes", "eyelashes01", png("eyelashes", "eyelashes01", ""), 256, alpha=True)
    material(hair, "hair", spec["hair"], color_of("hair", spec["hair"]), 1024, png("hair", spec["hair"], "normal"), True, 0.6)
    material(shoes, "shoes", shoe, color_of("clothes", shoe), 512, png("clothes", shoe, "norm"), rough=0.6)
    if "moustache" in extras:
        material(extras["moustache"], "hair", "moustache", strands(), 128, rough=0.6)
    if "glasses" in extras:
        material(extras["glasses"], "shoes", "glasses", color_of("clothes", "spamrakuen_tbm_glasses_frames_01"), 128, rough=0.4)
    for o, zone in ((body, "skin"), (hair, "hair"), (extras.get("moustache"), "hair"), (extras.get("glasses"), "keep"),
                    (eyes, "keep"), (brows, "keep"), (lashes, "keep"), (shoes, "keep")):
        if o:
            mark(o, {zone: list(range(len(o.data.polygons)))})

    parts = {"skin": body, "eyes": eyes, "brows": brows, "lashes": lashes, "hair": hair, "shoes": shoes, **extras, **{f"cloth{i}": o for i, (_, o) in enumerate(worn)}}
    before = {k: tris(o) for k, o in parts.items()}
    for i, (_, inner) in enumerate(worn[:-1]):
        for _, outer in worn[i + 1:]:
            push_out(outer, inner)
        drop_covered(inner, [o for _, o in worn[i + 1:]], reach=.06, depth=.02, rows=1)
    drop_covered(shoes, [o for _, o in worn], reach=.08, depth=.02, rows=0)
    drop_covered(body, [shoes, *(o for _, o in worn)], depth=.012)
    for g, o in worn:
        how = GARMENTS[g]
        if "hem" in how or how.get("iron"):
            kept = [p for p in how["pieces"] if p]
            no_legs_under(body, o, zones_of(o, kept)[how.get("skirt", "bottom")])
    print("SKIN LEFT", tris(body))
    reduce_body(body, 5200)
    for g, o in worn:
        reduce(o, GARMENTS[g].get("tris", 5000))
    reduce(shoes, 1300)
    reduce(hair, 3000)
    reduce(eyes, 200)
    reduce(lashes, 120)
    reduce(brows, 80)
    if "moustache" in extras:
        reduce(extras["moustache"], 200)
    if "glasses" in extras:
        reduce(extras["glasses"], 350)
    print("TRIS", name, {k: (before[k], tris(o)) for k, o in parts.items()}, "total", sum(tris(o) for o in parts.values()))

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
    wanted = [c for c in option("--clips").split(",") if c]
    for name, (clip, loop) in CLIPS.items():
        if wanted and name not in wanted:
            continue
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


def far_copy(body, target=1800, tiny=400):
    """The same person for a distance: few triangles, one material, colours stored in the vertices.
    From 50 m on `tiny` triangles do. Which ones stands in the UV: the number of each point and of the one that takes its place there (CrowdView)."""
    o = body.copy()
    o.data = body.data.copy()
    o.name = o.data.name = "far"
    bpy.context.scene.collection.objects.link(o)
    me = o.data
    small = {}
    for i, m in enumerate(me.materials):
        img = m.node_tree.nodes["color"].image
        w, h = img.size
        px = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(px)
        # Averages the colour around each vertex.
        small[i] = px.reshape(h, w, 4)[:h // 128 * 128, :w // 128 * 128].reshape(128, h // 128, 128, w // 128, 4).mean(axis=(1, 3))
    drop = [i for i, m in enumerate(me.materials) if m.name.startswith(("lashes", "brows"))]
    zone = np.empty(len(me.polygons), np.float32)
    me.attributes["zone"].data.foreach_get("value", zone)
    att = me.color_attributes.new("tint", "BYTE_COLOR", "CORNER")
    uv = me.uv_layers[0].data
    col = np.ones((len(me.loops), 4), np.float32)
    for p in me.polygons:
        px = small[p.material_index]
        for li in p.loop_indices:
            u, v = uv[li].uv
            col[li, :3] = px[int(v * 127.99) % 128, int(u * 127.99) % 128, :3]
            col[li, 3] = zone[p.index]      # what the game dyes it with
    # With few triangles the head comes through the hair here and there: it gets the colour of the hair.
    hair, skin = FAR_ZONES["hair"], FAR_ZONES["skin"]
    points = [v.co for v in me.vertices]
    strands = [p for p in me.polygons if abs(zone[p.index] - hair) < .01]
    if strands:
        tree = BVHTree.FromPolygons(points, [list(p.vertices) for p in strands])
        tone = np.median(col[[li for p in strands for li in p.loop_indices], :3], axis=0)
        for p in me.polygons:
            if abs(zone[p.index] - skin) > .01:
                continue
            if tree.ray_cast(p.center + p.normal * .0005, p.normal, .05)[0] is not None:
                for li in p.loop_indices:
                    col[li] = (*tone, hair)
    att.data.foreach_set("color_srgb", col.ravel())
    me.color_attributes.active_color = att
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in drop], context="FACES")
    bm.to_mesh(me)
    bm.free()
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    me.attributes.remove(me.attributes["zone"])
    plain = bpy.data.materials.new("far")
    me.materials.clear()
    me.materials.append(plain)
    for p in me.polygons:
        p.material_index = 0
    reduce(o, target)
    activate(o)
    bpy.ops.object.vertex_group_limit_total(limit=4)
    me = o.data
    tint = me.color_attributes["tint"].data
    faces = [tuple(p.vertices) for p in me.polygons]
    zones = [round(tint[p.loop_start].color[3] * 4) for p in me.polygons]
    points = [tuple(v.co) for v in me.vertices]
    to = crowd_lod.targets(points, faces, zones, tiny, max(p[2] for p in points) - .27)
    uv = me.uv_layers.new(name="lod").data
    for loop in me.loops:
        uv[loop.index].uv = (loop.vertex_index, 1 - to[loop.vertex_index])      # glTF turns v around
    print("FAR", tris(o), "vertices", len(me.vertices), "tiny", sum(len({int(to[v]) for v in f}) == 3 for f in faces))
    return o


def dyed(body):
    """Sample colours on what the game dyes, to look at."""
    sample = {"top": (.42, .10, .10), "bottom": (.16, .20, .34), "hair": (.16, .08, .035)}
    for m in body.data.materials:
        kind = m.name.split("-")[0]
        if kind not in ("cloth", "hair"):
            continue
        tex = m.node_tree.nodes["color"]
        w, h = tex.image.size
        px = np.empty(w * h * 4, np.float32)
        tex.image.pixels.foreach_get(px)
        px = px.reshape(h, w, 4)
        for zone in ("top", "bottom", "hair"):
            where = np.ones((h, w), bool) if kind == zone else abs(px[..., 3] - ZONES.get(zone, -9)) < .05 if kind == "cloth" else None
            if where is not None and where.any():
                px[where, :3] = coded(np.clip(linear(px[where][:, :3]) / NEUTRAL * np.array(sample[zone]), 0, 1))
        tex.image = picture_of("view", px)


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
             ("drive", "drive", 0.3, (2.6, -1.6, 1.1), (0, 0, 0.7), 55, (600, 900)),
             ("chat", "chat", 0.4, (2.6, -1.6, 1.1), (0, 0, 0.7), 55, (600, 900))]
    by = {a.name: a for a in clips}
    if not clips:
        # As built, with the arms out.
        shots = [("a", "", 0.0, (.9, -3.6, 1.2), (0, 0, .9), 55, (640, 900)), ("b", "", 0.0, (3.4, .5, 1.2), (0, 0, .9), 55, (400, 900)),
                 ("c", "", 0.0, (-.8, 3.6, 1.2), (0, 0, .9), 55, (640, 900)), ("d", "", 0.0, (.35, -1.0, 1.62), (0, -.02, 1.52), 60, (700, 900))]
    for tag, clip, at, pos, look, lens, res in shots:
        if clip:
            if clip not in by:
                continue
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
    if clips:
        rig.animation_data.action = None
    for o in (sun, cam):
        bpy.data.objects.remove(o)


def save_textures(body):
    """The game makes its own materials: it only needs the pictures, next to the models. People share them."""
    folder = os.path.join(OUT, "textures")
    os.makedirs(folder, exist_ok=True)
    for m in body.data.materials:
        for kind in ("color", "normal"):
            n = m.node_tree.nodes.get(kind)
            if not n:
                continue
            img = n.image
            path = os.path.join(folder, f"{m.name}_{kind}.webp")
            part = path + f".{os.getpid()}.webp"      # several people are built at once
            img.filepath_raw = part
            img.file_format = "WEBP"
            img.save(quality=88)
            os.replace(part, path)
            import_settings(path, TEXTURE_IMPORT % dict(normal=int(kind == "normal"), border="false" if m.name.startswith("cloth") else "true"))
            print("TEXTURE", m.name, kind, tuple(img.size))


# Settings for Godot's import, which adds the rest. Packed for the graphics card, with mipmaps. The alpha of a garment is no transparency.
TEXTURE_IMPORT = """[remap]

importer="texture"
type="CompressedTexture2D"

[params]

compress/mode=2
compress/high_quality=false
compress/normal_map=%(normal)d
mipmaps/generate=true
process/fix_alpha_border=%(border)s
detect_3d/compress_to=0
"""
MODEL_IMPORT = """[remap]

importer="scene"
importer_version=1
type="PackedScene"

[params]

meshes/ensure_tangents=true
meshes/generate_lods=true
meshes/create_shadow_meshes=true
animation/import=true
animation/fps=30
"""


def import_settings(path, text):
    if not os.path.exists(path + ".import"):
        with open(path + ".import", "w", encoding="utf-8", newline="\n") as f:
            f.write(text)


def main():
    only = [n for n in option("--only").split(",") if n]
    for name, spec in PEOPLE.items():
        if only and name not in only:
            continue
        bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=False)
        bpy.context.scene.render.fps = FPS
        body, rig = build(name, spec)
        if "--dress" in ARGS:
            dyed(body)
            preview(option("--dress"), name, body, rig, [])
            continue
        src, clips, extra = library()
        made = retarget(rig, src, clips, body)
        for o in extra:
            if o.name in bpy.data.objects:
                bpy.data.objects.remove(o, do_unlink=True)
        for a in list(clips.values()):
            bpy.data.actions.remove(a)
        ground(body, rig, made)
        rig.name = "rig"
        far = far_copy(body)
        save_textures(body)
        body.data.attributes.remove(body.data.attributes["zone"])
        activate(body, rig, far)
        os.makedirs(OUT, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", use_selection=True,
                                  export_animations=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
                                  export_optimize_animation_size=True, export_image_format="NONE",
                                  export_yup=True, export_skins=True, export_morph=False, export_vertex_color="ACTIVE", export_tangents=False)
        import_settings(os.path.join(OUT, name + ".glb"), MODEL_IMPORT)
        if "--preview" in ARGS:
            dyed(body)
            far.hide_render = True
            preview(option("--preview"), name, body, rig, made)
        print("DONE", name, os.path.getsize(os.path.join(OUT, name + ".glb")) // 1024, "KB")


main()
