"""Draws the triangles that lab.py leaves in a folder. Runs inside Blender."""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

folder = sys.argv[sys.argv.index("--") + 1]
data = np.load(os.path.join(folder, "m.npz"))
with open(os.path.join(folder, "views.json")) as f:
    todo = json.load(f)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
p, n, c, rough = data["p"], data["n"], data["c"], data["r"]
turn = np.einsum("ij,ij->i", np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), n[:, 0]) < 0
p[turn], n[turn] = p[turn][:, ::-1], n[turn][:, ::-1]
scene = bpy.context.scene


def shape(name, p, n, c, rough):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(p) * 3)
    me.vertices.foreach_set("co", p.ravel())
    me.loops.add(len(p) * 3)
    me.loops.foreach_set("vertex_index", np.arange(len(p) * 3))
    me.polygons.add(len(p))
    me.polygons.foreach_set("loop_start", np.arange(len(p)) * 3)
    me.update()
    me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    a = me.color_attributes.new("c", "FLOAT_COLOR", "CORNER")
    a.data.foreach_set("color", np.column_stack([np.repeat(c, 3, axis=0), np.repeat(rough, 3)]).astype(np.float32).ravel())
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    t = mat.node_tree
    b = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED")
    v = t.nodes.new("ShaderNodeVertexColor")
    v.layer_name = "c"
    t.links.new(v.outputs["Color"], b.inputs["Base Color"])
    t.links.new(v.outputs["Alpha"], b.inputs["Roughness"])
    me.materials.append(mat)


shape("model", p, n, c, rough)
bpy.ops.mesh.primitive_plane_add(size=1800, location=(0, 0, float(os.environ.get("FLOOR", 0))))         # FLOOR=-12: for what stands on a slope
floor = bpy.context.object
mat = bpy.data.materials.new("floor")
mat.use_nodes = True
b = next(q for q in mat.node_tree.nodes if q.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.10, .10, .10, 1), .95
floor.data.materials.append(mat)
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.data.angle, sun.data.color = 4.2, .01, (1, .95, .86)
scene.collection.objects.link(sun)
world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
back = next(q for q in world.node_tree.nodes if q.type == "BACKGROUND")
back.inputs[0].default_value, back.inputs[1].default_value = (.55, .68, .9, 1), .75
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.engine = next(e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items if "EEVEE" in e.identifier) if len(bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items) else "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 24
for k, v in (("use_raytracing", True), ("use_shadows", True)):
    if hasattr(scene.eevee, k):
        setattr(scene.eevee, k, v)
scene.render.resolution_x, scene.render.resolution_y = todo["size"]
scene.view_settings.view_transform = "AgX"
low, high = p.reshape(-1, 3).min(axis=0), p.reshape(-1, 3).max(axis=0)
for i, v in enumerate(todo["views"]):
    az, el, size = math.radians(v[0]), math.radians(v[1]), v[2]
    at = Vector(v[3:6]) if len(v) >= 6 else Vector(((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, max(high[2], 0) * .45))
    away = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
    fov = math.radians(38)
    d = size / 2 / math.tan(fov / 2)
    if len(v) > 6:                       # from a place inside a building: `size` metres away, with a lens that sees v[6] degrees
        fov, d = math.radians(v[6]), size
    cam.location = at + away * d
    cam.location.z = max(cam.location.z, 1.7)
    cam.rotation_euler = (at - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.angle, cam.data.clip_end, cam.data.clip_start = fov, 5000, .5
    sun.rotation_euler = (Vector((0, 0, 0)) - Vector((math.cos(az + .75) * .8, math.sin(az + .75) * .8, .75))).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(folder, "%d.png" % i)
    bpy.ops.render.render(write_still=True)
