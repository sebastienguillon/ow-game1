"""Period wheel trims and pressed-steel wheels. The outside of a wheel is +X."""
import math
from carkit import CHROME, ENAMEL, PAINT, RIM, TIRE, TRIM, finish, join, make, mat, tube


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


def wheel(c):
    r, w = c.radius, .266*c.radius
    # Rim radius over the rolled flange, number, width and corner shape of
    # the ventilation slots, finish, exposed wheel bolts and bolt circle.
    rim, slots, width, corner, metal, bolts, circle = {
        "w123":      (.192, 12, .68, .69, CHROME, 0, 0),
        "j7":        (.211,  8, .54, .71, ENAMEL, 5, .070),
        "renault5":  (.175, 12, .66, .72, ENAMEL, 3, .075),
        "renault9":  (.176, 12, .52, .43, RIM, 4, .050),
        "renault11": (.176, 16, .57, .68, RIM, 0, 0),
        "saab99":    (.201, 12, .77, .60, RIM, 0, 0),
        "golf1":     (.176,  9, .65, .71, RIM, 4, .050),
    }[c.name]
    tire = [(w*.79,rim-.005), (w*.96,r*.722), (w,r*.82), (w*.95,r*.90),
            (w*.84,r*.964), (w*.67,r), (.033,r), (.029,r-.008), (.025,r)]
    profile = tire + [(-x, z) for x, z in reversed(tire)]
    profile[2:2] = [(w*.99,r*.762), (w*1.012,r*.772), (w*.995,r*.782)]
    parts = [spin([(x, z, TIRE if i else None) for i,(x,z) in enumerate(profile)], 24)]
    # From the centre to the inner edge of the pierced steel band.
    dish = w*.52
    inner, outer = rim*.667, rim*.86
    if c.name == "w123":
        dish, inner, outer = w*.88, .136, .170
        cap = [(w+.014,0,None), (w+.013,.067,PAINT), (w+.017,.069,CHROME),
               (w+.016,.074,CHROME), (w+.011,.076,CHROME), (w+.005,.109,PAINT),
               (w,.114,CHROME), (w-.001,.126,CHROME), (dish,inner,CHROME)]
        for i in range(3):
            a = i*math.tau/3 + math.pi/2
            parts.append(tube([(w+.019,0,0), polar(w+.017,.070,a)],.005,CHROME,6))
    elif c.name == "saab99":
        cap = [(w+.011,0,None), (w+.009,.039,TRIM), (w+.014,.043,CHROME),
               (w+.011,.049,CHROME), (w+.006,.081,CHROME), (w-.002,.103,CHROME),
               (w-.017,.113,CHROME), (w-.022,.113,TRIM), (dish,inner,metal)]
    elif c.name == "renault11":
        dish, inner, outer = w*.88, .105, .151
        cap = [(w,0,None), (w,.031,TRIM), (w+.005,.035,RIM), (w,.073,RIM),
               (w-.003,.077,TRIM), (w-.005,.092,RIM), (dish,inner,RIM)]
    else:
        boss = .049 if c.name == "j7" else .053 if c.name == "renault5" else .033
        finish_cap = CHROME if c.name == "renault5" else TRIM
        cap = [(w+.007,0,None), (w+.005,boss*.75,finish_cap), (w,boss,finish_cap),
               (w*.74,boss,TRIM), (w*.74,circle+.019,metal),
               (w*.77,circle+.029,metal), (dish,inner,metal)]
    if c.name.startswith("renault") and c.name != "renault5":
        parts.append(tube([(w+.011,y,z) for y,z in [(0,.022),(.016,0),(0,-.022),(-.016,0)]],
                          .0035, CHROME, 5, True))
    if c.name == "golf1":
        parts.append(spin([(w+.008,.021,None), (w+.009,.024,RIM), (w+.004,.026,RIM)],20))
        for line in [[(-.009,.020), (0,.003), (.009,.020)],
                     [(-.022,.006), (-.010,-.020), (0,-.002), (.010,-.020), (.022,.006)]]:
            parts.append(tube([(w+.009,y,z) for y,z in line],.0018,RIM,5))
    for i in range(bolts):
        _, y, z = polar(0,circle,(i+.5)*math.tau/bolts)
        parts.append(spin([(w*.91,0,None), (w*.91,.009,CHROME), (w*.88,.012,CHROME),
                           (w*.791,.012,TRIM), (w*.79,.016,TRIM), (w*.71,.018,RIM)],6,(y,z)))
    parts.append(spin(cap, 3*slots))
    parts.append(vents(dish, inner, outer, slots, width, metal, corner))
    parts.append(spin([(dish,outer,None), (w*.78,rim-.012,metal), (w*.865,rim-.010,metal),
                       (w*.89,rim-.004,CHROME), (w*.81,rim,metal), (-w*.80,rim,TRIM),
                       (-w*.80,0,TRIM)],3*slots))
    for obj in parts:
        finish(obj,36)
    return join("wheel",parts)
