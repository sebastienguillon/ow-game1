"""Packs downloaded Poly Haven textures (and the sky photo) the way the game's shaders read them.

  blender --background --python tools/blender/surfaces.py -- <texture dir, or - for the sky only> <sky .hdr> <out dir>

<name>_color.webp holds the colour, with roughness in its alpha. <name>_normal.webp is the normal map.
"""
import os, sys
import bpy
import numpy as np

SRC, SKY, OUT = sys.argv[sys.argv.index("--") + 1:][:3]
SIZE = 2048
# name in the game -> (Poly Haven name, how much of its own hue to keep, brightness)
SURFACES = {
    "brick_red": ("red_brick_03", 1.0, 1.0), "brick_brown": ("factory_brick", 0.85, 0.95),
    "plaster": ("painted_plaster_wall", 0.8, 1.0), "concrete": ("concrete_wall_008", 0.35, 1.1),
    "paving": ("concrete_pavement", 0.35, 1.0), "gravel": ("gravel_concrete_03", 0.6, 1.0),
    "asphalt": ("asphalt_04", 0.4, 1.0),
}


def load(path, color):
    img = bpy.data.images.load(path)
    if not color:
        img.colorspace_settings.name = "Non-Color"
    if img.size[0] != SIZE:
        img.scale(SIZE, SIZE)
    px = np.empty(SIZE * SIZE * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(SIZE, SIZE, 4)


def save(px, path, quality):
    img = bpy.data.images.new("out", px.shape[1], px.shape[0], alpha=True)
    img.alpha_mode = "CHANNEL_PACKED"
    img.pixels.foreach_set(px.astype(np.float32).ravel())
    img.filepath_raw = path
    img.file_format = "WEBP"
    img.save(quality=quality)
    bpy.data.images.remove(img)


bpy.ops.wm.read_homefile(use_empty=True)
os.makedirs(OUT, exist_ok=True)
for name, (src, hue, gain) in SURFACES.items() if SRC != "-" else []:
    col = load(os.path.join(SRC, src + "_diffuse.jpg"), True)
    arm = load(os.path.join(SRC, src + "_arm.jpg"), False)
    grey = col[..., :3].mean(axis=2, keepdims=True)
    # Contact shadows between bricks and slabs are baked in: they read well from a distance.
    ao = 0.55 + 0.45 * arm[..., 0:1]
    col[..., :3] = np.clip((grey + (col[..., :3] - grey) * hue) * gain * ao, 0, 1)
    print("MEAN", name, np.round((col[..., :3].reshape(-1, 3) ** 2.2).mean(axis=0), 3), "rough", round(float(arm[..., 1].mean()), 2))
    col[..., 3] = arm[..., 1]
    save(col, os.path.join(OUT, name + "_color.webp"), 88)
    nor = load(os.path.join(SRC, src + "_nor_gl.jpg"), False)
    nor[..., 3] = 1
    save(nor, os.path.join(OUT, name + "_normal.webp"), 88)

sky = bpy.data.images.load(SKY)
w, h = sky.size
px = np.empty(w * h * 4, np.float32)
sky.pixels.foreach_get(px)
px = px.reshape(h, w, 4)
lum = px[..., :3].mean(axis=2)
y, x = np.unravel_index(np.argmax(lum), lum.shape)
print("SUN at u", (x + .5) / w, "v from top", 1 - (y + .5) / h, "elevation", 90 - 180 * (1 - (y + .5) / h), "peak", float(lum.max()))
top = lum[h // 2:]
print("SKY mean", px[h // 2:, :, :3].reshape(-1, 3).mean(axis=0), "median", np.median(px[h // 2:, :, :3].reshape(-1, 3), axis=0),
      "without sun", px[h // 2:, :, :3][top < 20].mean(axis=0))
# The sun itself is a light in the game: cap it here so it is not counted twice.
px[..., :3] = np.minimum(px[..., :3], 40.0)
# Only the half above the horizon is used. Dropping the last bits of each half float
# (steps of 0.8 %) makes the lossless file much smaller.
px = np.ascontiguousarray(px[h // 2:])
bits = px.astype(np.float16).view(np.uint16)
px = ((bits + 4) & 0xFFF8).astype(np.uint16).view(np.float16).astype(np.float32)
out = bpy.data.images.new("sky", w, h // 2, float_buffer=True)
out.pixels.foreach_set(px.ravel())
s = bpy.context.scene.render.image_settings
s.file_format, s.exr_codec, s.color_mode, s.color_depth = "OPEN_EXR", "PIZ", "RGB", "16"      # Godot cannot read DWAA
bpy.context.scene.view_settings.view_transform = "Raw"
out.save_render(os.path.join(OUT, "sky.exr"))
print("SKY FILE", os.path.getsize(os.path.join(OUT, "sky.exr")) // 1024, "KB")
