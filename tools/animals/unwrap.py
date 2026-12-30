"""For Blender: simplifies the halves of the animals' skins and lays them out flat for their textures. build.py calls it:

    blender --background --factory-startup --python unwrap.py -- <folder> <kind> <triangles near> <triangles far> <triangles tiny> [<kind> ...]

Reads <folder>/<kind>_skin.npz (points, squares) and writes <kind>_0.npz, _1, _2 (points, triangles, a uv for each corner). The points on the middle plane stay on it.
"""
import os
import sys

import bpy
import numpy as np


def simplified(points, squares, wanted, name):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points.tolist(), [], squares.tolist())
    mesh.validate()
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    for other in bpy.context.selected_objects:
        other.select_set(False)
    o.select_set(True)
    m = o.modifiers.new("Triangles", "TRIANGULATE")
    bpy.ops.object.modifier_apply(modifier=m.name)
    # Half of the triangles belongs to each side. The middle line must not wander.
    group = o.vertex_groups.new(name="middle")
    m = o.modifiers.new("Fewer", "DECIMATE")
    m.ratio = min(1.0, wanted / 2 / len(o.data.polygons))
    m.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=m.name)
    # Whatever is left of the rim lies on the middle plane.
    import bmesh
    b = bmesh.new()
    b.from_mesh(o.data)
    for v in b.verts:
        if any(e.is_boundary for e in v.link_edges):
            v.co.x = 0
    b.to_mesh(o.data)
    b.free()
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.25, island_margin=.004 if wanted > 3000 else .012, area_weight=.3, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh = o.data
    n = len(mesh.polygons)
    p = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", p)
    t = np.empty(n * 3, int)
    mesh.loops.foreach_get("vertex_index", t)
    uv = np.empty(n * 6)
    mesh.uv_layers.active.data.foreach_get("uv", uv)
    bpy.data.objects.remove(o)
    return p.reshape(-1, 3), t.reshape(-1, 3), uv.reshape(-1, 3, 2)


args = sys.argv[sys.argv.index("--") + 1:]
folder = args.pop(0)
while args:
    kind, *wanted = args[:4]
    args = args[4:]
    with np.load(os.path.join(folder, kind + "_skin.npz")) as d:
        points, squares = d["points"], d["squares"]
    for i, w in enumerate(wanted):
        p, t, uv = simplified(points, squares, int(w), "%s_%d" % (kind, i))
        np.savez(os.path.join(folder, "%s_%d.npz" % (kind, i)), points=p, triangles=t, uv=uv)
        print("UNWRAPPED %s %d: %d triangles on each side" % (kind, i, len(t)))
