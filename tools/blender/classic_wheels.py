"""Turned and slotted parts of wheels. The outside of a wheel is +X."""
import math
from carkit import TIRE, TRIM, make, mat


def polar(x, r, a):
    return (x, r * math.cos(a), r * math.sin(a))


def spin(profile, steps=36, center=(0, 0)):
    """Revolve from the hub outwards, closing the centre with a triangle fan.
    Each station names the material for the strip leading to that station.
    """
    verts, faces, materials = [], [], []
    for x, r, material in profile:
        ring = []
        for i in range(steps if r else 1):
            _, y, z = polar(x, r, math.tau*i/steps)
            ring.append(len(verts))
            verts.append((x, center[0]+y, center[1]+z))
        if material is not None:
            for i in range(steps):
                j = (i+1) % steps
                if len(prev) == 1:
                    faces.append((prev[0], ring[i], ring[j]))
                elif not r:
                    faces.append((prev[i], ring[0], prev[j]))
                else:
                    faces.append((prev[i], ring[i], ring[j], prev[j]))
                materials.append(material)
        prev = ring
    return mesh(verts, faces, materials)


def mesh(verts, faces, materials):
    obj = make("rim", verts, faces, materials[0])
    ids = list(dict.fromkeys(materials))
    for material in ids[1:]:
        obj.data.materials.append(mat(material))
    for face, material in zip(obj.data.polygons, materials):
        face.material_index = ids.index(material)
    return obj


def vents(x, inner, outer, count, fraction, material, corner):
    """Stamp rounded slots into one annular band. Each slot has a folded
    metal edge, a dark return and an inset backing to hide the brake drum.
    """
    verts, faces, materials = [], [], []
    half = math.pi/count
    mid, span = (inner+outer)/2, (outer-inner)/2
    for k in range(count):
        a = (2*k+1)*half
        start = len(verts)
        # Match the three divisions per sector of the neighbouring profiles.
        for dr, da in [(-1,-1), (1,-1), (1,-1/3), (1,1/3),
                       (1,1), (-1,1), (-1,1/3), (-1,-1/3)]:
            verts.append(polar(x, mid+span*dr, a+half*da))
        for depth, radius, angle in [(0, span*.82, half*fraction),
                                     (-.008, span*.69, half*fraction*.92)]:
            for dr, da in [(-corner,-1), (corner,-1), (1,-corner), (1,corner),
                           (corner,1), (-corner,1), (-1,corner), (-1,-corner)]:
                verts.append(polar(x+depth, mid+radius*dr, a+angle*da))
        for i in range(8):
            u, v = start+i, start+(i+1)%8
            faces.extend([(u,v,v+8,u+8), (u+8,v+8,v+16,u+16)])
            materials.extend([material, TRIM])
        faces.append(list(range(start+16, start+24)))
        materials.append(TIRE)
    return mesh(verts, faces, materials)
