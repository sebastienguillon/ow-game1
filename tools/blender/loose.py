"""Lists the parts of the finished cars that hang in the air: pieces of the body that touch neither the rest of it nor the glass. From eye level nobody sees them, but from low down
one looks between a bumper and what should hang on it (the Rancho's mud flaps and exhaust, until 2026-12-30).

    blender --background --factory-startup --python tools/blender/loose.py -- [car ...] [--gap=0.012] [--below=0.5] [--from=folder]

Without names it takes every car in assets/vehicles (2 to 5 s each). A line gives the size of the piece in cm, its place (x to the right, y ahead, z up, in m), how far away and in which direction the nearest other part is, and its material (see carkit.py).
--below leaves out what lies higher. In the cabin much hangs free on purpose, such as looking glasses, seats and shelves, and nobody can see it.
"""
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTIONS = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--"))
GAP = float(OPTIONS.get("gap", .012))       # m; parts closer than this count as touching
BELOW = float(OPTIONS.get("below", 99))
FOLDER = OPTIONS.get("from", os.path.join(os.path.dirname(__file__), "..", "..", "assets", "vehicles"))


class Groups:
    def __init__(self, n):
        self.of = list(range(n))

    def find(self, i):
        while self.of[i] != i:
            self.of[i] = self.of[self.of[i]]
            i = self.of[i]
        return i

    def join(self, a, b):
        self.of[self.find(a)] = self.find(b)


def loose(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    points, faces, material = [], [], []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.split(".")[0] in ("body", "glass"):
            base, uv = len(points), o.data.uv_layers[0].data
            points += [o.matrix_world @ v.co for v in o.data.vertices]
            faces += [tuple(base + i for i in p.vertices) for p in o.data.polygons]
            material += [round(uv[p.loop_start].uv.x) for p in o.data.polygons]
    # Pieces: triangles that share a corner. The file has a corner once for each normal.
    pieces, known = Groups(len(points)), {}
    for i, p in enumerate(points):
        pieces.join(i, known.setdefault(tuple(round(c, 4) for c in p), i))
    for f in faces:
        for i in f[1:]:
            pieces.join(i, f[0])
    piece = [pieces.find(i) for i in range(len(points))]
    # Clusters: pieces that touch. Those that go through each other come first: a flap that sticks in the floor of a bus has no corner near it.
    # Then corners and the middles of edges are held against the triangles of all others.
    tree, clusters = BVHTree.FromPolygons(points, faces, epsilon=0), Groups(len(points))
    for i, k in tree.overlap(tree):
        clusters.join(piece[faces[i][0]], piece[faces[k][0]])
    # Of the largest cluster, the body itself, only what lies near one of the others can matter.
    root = [clusters.find(piece[f[0]]) for f in faces]
    body = max(set(root), key=root.count)
    at, boxes = np.array(points), {}
    for f, r in zip(faces, root):
        if r != body:
            boxes.setdefault(r, set()).update(f)
    near = np.zeros(len(faces), bool)
    corners = at[np.array(faces)]
    low_, high_ = corners.min(axis=1) - GAP, corners.max(axis=1) + GAP
    for own in boxes.values():
        own = at[list(own)]
        near |= ((low_ <= own.max(axis=0)) & (high_ >= own.min(axis=0))).all(axis=1)
    for f, r, close in zip(faces, root, near):
        if r == body and not close:
            continue
        me = piece[f[0]]
        for a, b in zip(f, f[1:] + f[:1]):
            for p in (points[a], (points[a] + points[b]) / 2):
                for _, _, other, _ in tree.find_nearest_range(p, GAP):
                    if clusters.find(piece[faces[other][0]]) != clusters.find(me):
                        clusters.join(piece[faces[other][0]], me)
    members = {}
    for k, f in enumerate(faces):
        members.setdefault(clusters.find(piece[f[0]]), []).append(k)
    ranked = sorted(members.values(), key=len, reverse=True)
    for part in ranked[1:]:
        own = {i for k in part for i in faces[k]}
        low, high = (Vector([pick(points[i][c] for i in own) for c in range(3)]) for pick in (min, max))
        if (low.z + high.z) / 2 > BELOW:
            continue
        rest = BVHTree.FromPolygons(points, [f for f in faces if f[0] not in own], epsilon=0)
        away, corner, other = min(((hit[3], points[i], hit[0]) for i in own for hit in [rest.find_nearest(points[i])]), key=lambda h: h[0])
        way = (other - corner) * 100
        size, middle = (high - low) * 100, (low + high) / 2
        yield f"{size.x:5.1f} x {size.y:5.1f} x {size.z:5.1f} cm at ({middle.x:+.3f}, {middle.y:+.3f}, {middle.z:.3f}), {away * 100:.1f} cm off ({way.x:+.1f}, {way.y:+.1f}, {way.z:+.1f}), material {sorted({material[k] for k in part})}, {len(part)} triangles"


names = [a for a in ARGS if not a.startswith("--")] or sorted(f[:-4] for f in os.listdir(FOLDER) if f.endswith(".glb"))
for name in names:
    found = list(loose(os.path.join(FOLDER, name + ".glb")))
    print(f"LOOSE {name}: {len(found)}")
    for line in found:
        print("LOOSE     " + line)
