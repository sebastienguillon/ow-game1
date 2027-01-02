"""Takes away walls and curbs that stand right across a street, and lays ramps where it jumps (a change to the chunks, the heights to stand on and roads.bin in assets/paris/).

  python across.py        (a minute, and 20 s on a finished map; bake.py does it at the end of every bake, after circles.py and before straight.py, clear_lanes.py, walks.py, stops.py, merges.py, groups.py,
                          lights.py and buses.py, which have to follow)

The survey is a plan, seen from above. Where the ring road crosses a street on a viaduct, it draws the parapets of the viaduct and the gap between its two decks, and the bake took them for
things on the street below: a wall 1.1 m high and a strip of sidewalk lay across all lanes. ground.open_streets() opens such a wall only where the middle line of the street crosses it, so all
four lanes at the Porte de Bercy squeezed through one gap. Where the wall had no gap at all, cars got stuck.

PLACES lists what lies there instead, by hand: pieces of ground, convex, in the game's x and z. Each takes its height from the ground of the same kind around it. Later pieces lie on top of
earlier ones: sidewalk first, then the curb, the roadway last. An edge should not run along a wall or a curb, but a few centimetres beside it.

RAMPS lists where the ground of a street jumps: at the end of a bridge whose deck lies higher than the street, or where the scan had a hole or a lump. A piece there runs evenly from the heights at
its four corners, which are those of the street right beside it (`even`), or are given after the corners where a deck above or a wall beside confuses that. So the corners belong on good ground, in the
order of the outline. Lanes and turns take their heights from the new ground.

A finished map stays as it is. At its end the script lists every wall that still stands across a lane or a turn: look there after a bake, and add a place here or correct the table that put it there.
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import shapely
from scipy.interpolate import RBFInterpolator

import extent
from circles import Ground, Network, curve
from packed import read

ROAD, WALK, CURB = (6, 1), (6, 0), (5, 0)       # the material in the chunk's mesh: ASPHALT with STREET or SURFACE, GRANITE with SURFACE (bake.py)
PAINT = 6, 9                                    # ASPHALT, MARKING
STONE = (0, 0), (.183, .183, .183, 0)           # the side of a wall
CHUNK = 200
AROUND = 6.0            # The ground up to so far away says how high a piece lies (m).
HIGH = 2.0              # Whatever begins higher than this above the street is a deck (m).
WALL = .25              # Steeper than this beside the corner of a ramp is no street.
BELOW = 4.0             # A corner of a ramp that is higher than this above its lowest one is that of a deck above it (m).
EDGE, SAME = .5, .08    # On a ramp that was there before, a lane may be so far off the ground (m), and this close to its edge nobody looks (m).
PROUD = .016            # Paint lies so far above the roadway (m).
OVER = .45              # A wall that is higher than this stops a car (m).
UP = 256                # The points of a chunk lie on a grid of 1/256 m.

PLACES = {
    "Rue du Général de Langle de Cary": [                       # also the step beside the slip road, which joins the street here
        (WALK, ((3429.5, 2987.45), (3434.2, 2987.3), (3434.2, 2988.45), (3430.0, 2988.5))),
        (CURB, ((3429.55, 2987.4), (3430.35, 2987.4), (3431.65, 2989.4), (3431.35, 2990.05), (3430.9, 2990.05))),
        (ROAD, ((3420.6, 2989.8), (3424.3, 2989.8), (3425.8, 2999.5), (3422.5, 3003.3), (3421.0, 3001.5))),
        (ROAD, ((3419.7, 2987.5), (3429.7, 2987.5), (3431.75, 2991.6), (3421.0, 2991.6)))],
    "Porte de Saint-Ouen, to the south": [                      # the parapet, and the gap between the two decks
        (CURB, ((-1087.4, -5168.15), (-1086.8, -5168.15), (-1086.6, -5165.5), (-1087.3, -5165.5))),
        (ROAD, ((-1098.6, -5168.2), (-1087.2, -5168.2), (-1087.15, -5165.5), (-1100.9, -5164.9), (-1101.2, -5165.5))),
        (CURB, ((-1089.95, -5152.25), (-1089.45, -5152.1), (-1090.07, -5150.0), (-1090.42, -5148.85), (-1090.75, -5148.65))),
        (ROAD, ((-1103.15, -5152.1), (-1089.9, -5152.5), (-1090.7, -5148.55), (-1103.15, -5148.3)))],
    "Porte de Saint-Ouen, to the north": [
        (WALK, ((-1139.9, -5167.1), (-1133.5, -5167.3), (-1133.5, -5166.1), (-1139.9, -5166.1))),
        (CURB, ((-1135.1, -5168.1), (-1134.0, -5168.1), (-1136.2, -5164.55), (-1137.2, -5164.55))),
        (CURB, ((-1119.5, -5165.2), (-1119.0, -5164.75), (-1121.5, -5163.65), (-1121.95, -5164.15))),
        (ROAD, ((-1134.5, -5168.2), (-1119.4, -5165.1), (-1121.75, -5164.1), (-1136.7, -5164.5)))],
    "Porte de Clignancourt": [
        (WALK, ((-714.6, -5142.8), (-710.5, -5142.8), (-710.5, -5142.0), (-714.6, -5142.0))),
        (CURB, ((-715.2, -5142.8), (-714.6, -5142.8), (-714.3, -5141.8), (-714.9, -5141.8))),
        (ROAD, ((-720.2, -5142.6), (-715.1, -5142.7), (-714.8, -5141.8), (-720.2, -5141.9)))],
    "Canal Saint-Denis": [                                      # railings of bridges over the canals that go on into the street
        (WALK, ((2812.4, -4575.35), (2817.5, -4577.55), (2817.5, -4576.5), (2812.4, -4574.3))),
        (CURB, ((2812.3, -4575.55), (2811.62, -4573.95), (2812.2, -4573.95), (2812.87, -4575.55))),
        (ROAD, ((2805.9, -4572.65), (2812.35, -4575.55), (2811.7, -4573.95), (2806.2, -4571.75)))],
    "Canal de l'Ourcq, Pantin": [
        (WALK, ((4712.7, -4505.0), (4714.1, -4504.9), (4714.0, -4502.5), (4712.7, -4502.5))),
        (CURB, ((4712.7, -4505.57), (4714.1, -4505.38), (4714.1, -4504.83), (4712.7, -4505.04))),
        (ROAD, ((4712.6, -4510.2), (4714.3, -4510.2), (4714.2, -4505.3), (4712.6, -4505.48)))],
    "Rue André Bréchet": [                                      # today's planters, in the middle of the lane
        (ROAD, ((x0, z0), (x1, z0), (x1, z1), (x0, z1))) for x0, z0, x1, z1 in ((-1476.9, -4953.3, -1473.65, -4950.6), (-1470.4, -4954.9, -1467.5, -4951.75), (-1518.5, -4953.8, -1515.85, -4951.2),
            (-1514.55, -4953.8, -1511.75, -4951.2), (-1510.95, -4952.7, -1509.9, -4949.8), (-1561.65, -4952.9, -1557.95, -4949.75), (-1556.55, -4951.55, -1553.45, -4950.35), (-1546.7, -4953.2, -1544.0, -4950.1),
            (-1533.65, -4953.6, -1530.05, -4950.45), (-1556.6, -4950.6, -1555.4, -4949.4), (-1458.8, -4958.6, -1454.6, -4954.1), (-1445.1, -4959.2, -1440.3, -4954.4), (-1433.6, -4959.4, -1424.5, -4954.7))],
    "Rue de la Poterne des Peupliers": [(ROAD, ((536.2, 4103.9), (538.0, 4104.0), (538.0, 4106.9), (536.2, 4106.4)))],
}

# Where the ground jumps in the middle of a street, mostly at the end of a bridge: pieces with four corners that lead evenly from one end (the first two corners) to the other (the last two). Each
# end takes its height from the ground beyond it, unless the four heights are given. An end should lie a little beyond the step. A piece may begin where the one before it ends.
RAMPS = {
    "Rue Gabriel Péri, Porte de Gentilly": [                    # the end of the bridge over the ring road stood up to 1.4 m above the street
        (ROAD, ((464.2, 4681.3), (476.2, 4671.3), (482.1, 4678.3), (470.3, 4688.4))),
        (ROAD, ((464.2, 4681.3), (470.0, 4688.05), (466.0, 4691.1), (460.5, 4684.5)))],
    "Porte de Gentilly, the other end": [(ROAD, ((445.2, 4685.8), (449.4, 4690.6), (455.9, 4685.8), (451.5, 4680.8)))],
    "Quai Auguste Deshaies": [
        (ROAD, ((3899.8, 3977.0), (3899.8, 3964.5), (3904.0, 3968.0), (3902.9, 3976.5)), (9.23, 9.80, 10.15, 8.85)),
        (WALK, ((3903.9, 3968.6), (3902.95, 3976.3), (3906.5, 3976.3), (3906.5, 3970.2)))],
    "Avenue Cartellier": [
        (ROAD, ((4989.3, -1030.5), (4996.3, -1030.5), (4997.2, -1013.5), (4990.6, -1013.5))),
        (WALK, ((4996.35, -1030.3), (4998.4, -1030.3), (4998.9, -1013.0), (4997.25, -1013.0)), (47.95, 47.95, 47.32, 47.32))],
    "Quai de Bercy, below the ring road": [(ROAD, ((4038.4, 3743.4), (4029.1, 3757.5), (4043.2, 3762.7), (4051.8, 3751.2)))],
    "Rue des Arbustes": [(ROAD, ((-2606.0, 2929.7), (-2606.0, 2925.4), (-2594.0, 2928.4), (-2594.0, 2933.4)), (34.95, 34.95, 34.72, 34.98))],
    "Quai de Bercy, a hollow at the end of a turn": [(ROAD, ((2504.0, 2188.8), (2507.2, 2186.7), (2510.7, 2192.1), (2507.6, 2194.1)))],
    "Quai Jean Compagnon": [(ROAD, ((3779.4, 3898.8), (3779.4, 3891.5), (3797.0, 3899.7), (3793.3, 3906.0)), (3.17, 3.29, 4.12, 4.17))],                         # the foot of a bank lay in it
    "Rue Joseph et Marie Hackin": [(ROAD, ((-4849.0, -2585.9), (-4847.0, -2590.9), (-4838.7, -2586.8), (-4838.0, -2582.2)))],
    "Boulevard de Port-Royal, the lane beside": [(ROAD, ((235.5, 1953.2), (236.6, 1948.8), (246.6, 1951.0), (245.9, 1955.0)))],                 # a planter of today
    "Boulevard Anatole France, Boulogne": [(ROAD, ((-5599.4, 2127.7), (-5599.4, 2117.8), (-5587.0, 2116.6), (-5587.0, 2126.5)))],
    "Place Skanderbeg": [(ROAD, ((1934.6, -5174.4), (1937.9, -5177.9), (1942.6, -5172.4), (1937.6, -5168.7)))],
    "Avenue des Canadiens": [(ROAD, ((8507.0, 4036.5), (8515.0, 4046.5), (8532.5, 4021.8), (8522.3, 4021.8)))],
    "The road to the Pont de Suresnes": [                       # a ditch right across it
        (ROAD, ((-8535.6, -874.0), (-8539.3, -864.4), (-8518.8, -856.6), (-8515.2, -866.2))),
        (WALK, ((-8534.3, -877.5), (-8535.6, -874.0), (-8515.2, -866.2), (-8513.8, -869.7))),
        (WALK, ((-8539.3, -864.4), (-8540.5, -861.3), (-8520.0, -853.5), (-8518.8, -856.6)))],
    "Rue Élisée Reclus, Porte d'Italie": [(ROAD, ((746.0, 4338.5), (750.0, 4338.5), (747.3, 4349.8), (744.8, 4350.0)))],                # a hole beside the end of a slip road
    "Quai du Maréchal Joffre, Courbevoie": [                    # the corner of a sidewalk, so that two lanes fit beside the pier of the railway bridge
        (CURB, ((-5053.3, -5204.6), (-5037.2, -5210.9), (-5035.5, -5207.9), (-5045.0, -5205.1)), (.27, .19, .19, .26)),
        (ROAD, ((-5052.5, -5204.95), (-5037.2, -5210.9), (-5035.7, -5208.25), (-5045.0, -5205.4)), (.16, .05, .05, .12))],
    "Rue Maurice Gunsbourg": [(ROAD, ((4556.0, 4483.6), (4556.0, 4486.9), (4576.0, 4488.9), (4576.0, 4484.2)))],
    "Avenue de la Porte du Pré-Saint-Gervais": [(ROAD, ((4104.6, -2787.8), (4111.3, -2787.8), (4113.6, -2775.5), (4103.6, -2775.5)))],
    "Avenue de la Porte du Pré-Saint-Gervais, a lump": [(ROAD, ((4112.8, -2749.4), (4116.2, -2749.4), (4116.0, -2745.4), (4113.0, -2745.4)))],
    "Quai Jean Compagnon, the other end of the bridge": [(ROAD, ((3809.7, 3905.7), (3806.3, 3912.3), (3814.0, 3916.0), (3817.4, 3910.0)))],
    "Quai Auguste Deshaies, the other end of the bridge": [(ROAD, ((3900.2, 3951.9), (3896.3, 3957.7), (3889.7, 3953.1), (3893.4, 3947.6)))],
    "Quai de Bercy, a bridge": [(ROAD, ((3926.8, 3672.9), (3918.6, 3688.8), (3925.7, 3692.9), (3931.6, 3679.5)))],
    "Quai de Bercy, a slope beside a lane": [(ROAD, ((3921.5, 3668.3), (3925.8, 3670.4), (3926.9, 3665.4), (3923.6, 3663.6)), (11.0, 11.14, 10.65, 10.75))],
    "Place des Insurgés de Varsovie": [(ROAD, ((-3916.2, 3006.4), (-3918.6, 3013.4), (-3913.2, 3014.8), (-3910.9, 3008.1)))],
    "Avenue du Président Kennedy": [(ROAD, ((-4344.0, -262.6), (-4339.9, -256.4), (-4343.9, -252.0), (-4348.0, -258.2)), (.66, .55, .22, .26))],
    "Quai Henri Pourchasse, the other end of the bridge": [(ROAD, ((4621.7, 4464.2), (4627.2, 4464.2), (4627.0, 4455.5), (4620.9, 4455.5)))],
    "Rue Gustave Charpentier": [(ROAD, ((-4705.1, -2851.9), (-4703.3, -2847.0), (-4697.2, -2845.8), (-4697.8, -2854.4)), (9.91, 9.91, 9.69, 9.68))],
    "Avenue Michelet": [(ROAD, ((-90.6, -5215.1), (-86.8, -5215.1), (-86.0, -5220.5), (-92.5, -5220.5)))],
    "Quai d'Ivry": [(ROAD, ((2808.5, 3353.2), (2805.4, 3361.3), (2814.0, 3364.6), (2815.2, 3355.4)))],
    "Avenue Cartellier, a hollow": [(ROAD, ((4994.0, -1114.5), (4990.8, -1114.5), (4991.2, -1106.8), (4995.4, -1106.8)))],
    "Quai Henri Pourchasse": [(ROAD, ((4621.0, 4483.6), (4627.3, 4483.6), (4626.8, 4490.0), (4621.2, 4490.0)))],
    "Place de la Porte de Montreuil": [(ROAD, ((5034.0, 30.0), (5029.5, 36.5), (5035.5, 42.5), (5040.5, 36.0)))],
    "Rue du Professeur Hyacinthe Vincent": [(ROAD, ((-1219.3, 3885.3), (-1224.2, 3887.2), (-1222.2, 3892.0), (-1217.0, 3892.4)))],
    "Porte de Gentilly, beside the first ramp": [(ROAD, ((462.5, 4681.9), (464.0, 4688.5), (471.3, 4687.6), (470.5, 4682.0)))],
    "Boulevard de la Somme": [(ROAD, ((-3986.6, -3678.9), (-3983.4, -3676.2), (-3979.1, -3683.7), (-3981.9, -3685.6)))],
    "Boulevard Adolphe Pinard": [(ROAD, ((-3303.2, 3217.4), (-3304.8, 3223.8), (-3296.2, 3226.4), (-3294.4, 3220.3)))],
    "Avenue Cartellier, a hole": [(ROAD, ((4939.8, -1040.3), (4941.2, -1040.5), (4943.1, -1038.0), (4942.0, -1037.2)))],
    "Avenue Pierre de Coubertin, a hole": [(ROAD, ((-175.7, 4260.1), (-174.7, 4260.1), (-174.7, 4261.3), (-175.7, 4261.3)))],
    "Avenue de la Porte des Poissonniers, a notch in the deck": [(ROAD, ((499.6, -5185.2), (502.05, -5185.3), (502.15, -5183.3), (499.6, -5183.3)))],
    "Quai de l'Horloge": [(ROAD, ((-28.5, -238.3), (-26.5, -231.6), (-15.4, -225.3), (-11.0, -228.2)))],
    "Rue Henry de la Vaulx": [(ROAD, ((-6299.1, 2125.6), (-6299.1, 2134.2), (-6291.0, 2135.6), (-6291.0, 2126.7)))],
    "Quai Louis Blériot, a bridge": [(ROAD, ((-5228.4, 767.3), (-5222.6, 771.1), (-5219.4, 766.3), (-5225.2, 762.5)))],
    "Quai Louis Blériot, its other end": [(ROAD, ((-5239.2, 784.1), (-5233.8, 787.7), (-5237.0, 792.7), (-5242.4, 789.1)))],
    "Avenue de Gravelle": [(ROAD, ((7986.3, 4138.9), (7990.3, 4136.7), (7991.5, 4137.9), (7988.2, 4139.9)))],         # over the gap between the two decks of the road below: only the height to stand on had a slit there
    "Below the viaduct beside the Pont de Sèvres": [            # the floor under its end lay up to 0.45 m above the quay
        (ROAD, ((-8940.2, 2967.4), (-8943.3, 2973.1), (-8933.6, 2978.3), (-8930.5, 2972.5)), (3.61, 3.59, 3.12, 3.72)),
        (ROAD, ((-8943.3, 2973.1), (-8945.0, 2976.4), (-8935.3, 2981.5), (-8933.6, 2978.3)), (3.59, 3.57, 3.14, 3.12))],
    "Avenue du Général Lemonnier": [
        (ROAD, ((-1128.7, -749.2), (-1139.2, -749.6), (-1144.0, -735.0), (-1133.5, -733.8))),
        (WALK, ((-1125.2, -747.8), (-1128.6, -749.2), (-1133.4, -733.8), (-1131.8, -733.6)))],
}

# Where the turns of a junction squeezed through such a gap: a line across the street, from its right side to the left. Whoever turns into the first lane from the right passes its beginning, into
# the last one its end. lanes: moved aside, by a place where the lane passes, how far to the right there (m), and over how many metres to both sides.
GATES = {
    "Rue du Général de Langle de Cary": dict(gate=((3425.4, 2988.0), (3416.1, 2988.0)), lanes=(((3422.85, 3003.2), .9, 7.0), ((3425.9, 3002.6), .5, 7.0), ((3428.8, 3001.7), .2, 7.0))),
}


def cut(corners, polygon, inner=None):
    """What is left of triangles outside a convex polygon, as triangles. corners: places (x and z first and third) with everything that belongs to them. inner: a list that gets what lies inside."""
    ring = np.array(polygon, float)
    assert shapely.Polygon(ring).equals(shapely.convex_hull(shapely.Polygon(ring))), "a piece of ground is not convex"
    if shapely.Polygon(ring).exterior.is_ccw:
        ring = ring[::-1]
    out = []
    for t in corners:
        rest = list(t)
        for a, b in zip(ring, np.roll(ring, -1, axis=0)):
            way = b - a
            side = [way[1] * (q[0] - a[0]) - way[0] * (q[2] - a[1]) for q in rest]          # positive inside
            on, off = [], []
            for i, q in enumerate(rest):
                j = (i + 1) % len(rest)
                if side[i] >= 0:
                    on.append(q)
                if side[i] <= 0:
                    off.append(q)
                if side[i] * side[j] < 0:
                    # Always from the same end, so that both triangles beside an edge get the same point.
                    (p, u), (r, v) = sorted(((q, side[i]), (rest[j], side[j])), key=lambda e: tuple(e[0][:3]))
                    m = p + (r - p) * (u / (u - v))
                    m[:3] = np.round(m[:3] * UP) / UP
                    on.append(m), off.append(m)
            out += [(off[0], off[i], off[i + 1]) for i in range(1, len(off) - 1)]
            rest = on
            if len(rest) < 3:
                break
        else:
            if inner is not None:
                inner += [(rest[0], rest[i], rest[i + 1]) for i in range(1, len(rest) - 1)]
    out = np.array(out).reshape(-1, 3, corners.shape[2])
    return out[normals(out)[1] > 1e-6]


def boxes(t):
    """The rectangles around triangles, seen from above."""
    q = t[:, :, [0, 2]]
    return shapely.box(*q.min(axis=1).T, *q.max(axis=1).T)


def normals(t):
    n = np.cross(t[:, 1, :3] - t[:, 0, :3], t[:, 2, :3] - t[:, 0, :3])
    size = np.linalg.norm(n, axis=1)
    return n / np.maximum(size, 1e-12)[:, None], size / 2


def rim(out, polygon):
    """Where the flat triangles outside a polygon touch its sides: pieces of a side, from one place (x, height, z) to another."""
    ring = np.array(polygon, float)
    a = out[:, :, :3].reshape(-1, 3)
    b = np.roll(out[:, :, :3], -1, axis=1).reshape(-1, 3)
    found = []
    for p, q in zip(ring, np.roll(ring, -1, axis=0)):
        long = np.hypot(*(q - p))
        way = (q - p) / long
        off = [abs((v[:, [0, 2]] - p) @ (-way[1], way[0])) for v in (a, b)]
        s, e = ((v[:, [0, 2]] - p) @ way for v in (a, b))
        first, last = np.clip(np.minimum(s, e), 0, long), np.clip(np.maximum(s, e), 0, long)
        for k in np.flatnonzero((off[0] < .006) & (off[1] < .006) & (last - first > .004)):
            at = (np.array([first[k], last[k]]) - s[k]) / (e[k] - s[k])
            found.append(a[k] + (b[k] - a[k]) * at[:, None])
    return np.array(found).reshape(-1, 2, 3)


def even(polygon, edge, given):
    """The height of a ramp: from its first side evenly to the third one. edge: pieces of ground that touch its sides, given: the heights of its corners, or None."""
    a, b, c, d = np.array(polygon, float)

    def end(p, q, some):
        way = (q - p) / np.hypot(*(q - p))
        if some is None:
            on = edge[(abs((edge[:, :, [0, 2]] - p) @ (-way[1], way[0])) < .006).all(axis=1)].reshape(-1, 3)
            assert len(on), "no ground beyond the end of a ramp"
            s, long = (on[:, [0, 2]] - p) @ way, np.hypot(*(q - p))
            k = np.argsort(s, kind="stable")
            inner = k[(s[k] > .3) & (s[k] < long - .3)]
            if len(inner) > 1:                                                                      # a corner may lie at the foot of a wall
                l, r = inner[0], inner[-1]
                k = np.r_[[i for i in k if s[i] <= .3 and abs(on[i, 1] - on[l, 1]) < WALL * (s[l] - s[i])], inner,
                          [i for i in k if s[i] >= long - .3 and abs(on[i, 1] - on[r, 1]) < WALL * (s[i] - s[r])]].astype(int)
            return s[k] / long, on[k, 1]
        return np.array([0.0, 1.0]), np.array(some, float)
    first, last = end(a, b, given and given[:2]), end(d, c, given and (given[3], given[2]))

    def far(q, p, r):
        return ((r - p)[0] * (q - p)[:, 1] - (r - p)[1] * (q - p)[:, 0]) / np.hypot(*(r - p))

    def height(q):
        q = np.asarray(q, float).reshape(-1, 2)
        share = lambda u, v: np.clip(abs(u) / np.maximum(abs(u) + abs(v), 1e-9), 0, 1)
        along, beside = share(far(q, a, b), far(q, d, c)), share(far(q, a, d), far(q, b, c))
        return np.interp(beside, *first) * (1 - along) + np.interp(beside, *last) * along
    return height


def lying(t, polygon, street, crest):
    """The height of a ramp that is there already, from its own triangles: what one stands on may be a deck above it."""
    n, foot = normals(t)[0], t[:, :, 1].min(axis=1)
    inside = shapely.intersects_xy(shapely.Polygon(polygon).buffer(.01), t[:, :, [0, 2]].reshape(-1, 2)).reshape(-1, 3).all(axis=1)
    k = inside & (abs(n[:, 1]) > .3) & (foot < crest + HIGH) & (foot > street - HIGH)
    t, n = t[k], n[k]
    tree = shapely.STRtree(shapely.polygons(t[:, :, [0, 2]]))

    def height(q):
        k = tree.nearest(shapely.points(q))
        return t[k, 0, 1] - ((q - t[k, 0][:, [0, 2]]) * n[k][:, [0, 2]]).sum(axis=1) / n[k, 1]
    return height


def lay(t, kind, polygon, street, given=False, crest=None):
    """Lays one piece of ground. t: triangles of the ground near it (corners with place, normal, colour and material), street: about how high the street is, crest: how high at its highest corner if that is
    another height, given: False for a piece as high as the
    ground around it, or what even() wants for a ramp. Returns them anew, and the height of the piece."""
    shape = shapely.Polygon(polygon)
    foot = t[:, :, 1].min(axis=1)
    near = (foot < (crest or street) + HIGH) & (foot > street - HIGH) & shapely.intersects(shape, boxes(t))
    out = cut(t[near], polygon)
    rest = np.concatenate([t[~near], out])
    # The ground of the same kind around it.
    q = rest[(rest[:, 0, 10:] == kind).all(axis=1) & (abs(normals(rest)[0][:, 1]) > .3)].reshape(-1, 12)
    q = q[(shapely.distance(shape, shapely.points(q[:, [0, 2]])) < AROUND) & (q[:, 1] < (crest or street) + HIGH) & (q[:, 1] > street - HIGH)]
    places, first, of = np.unique(np.round(q[:, [0, 2]], 2), axis=0, return_index=True, return_inverse=True)
    heights = np.bincount(of.ravel(), q[:, 1]) / np.bincount(of.ravel())
    edge = rim(out[abs(normals(out)[0][:, 1]) > .3], polygon)
    height = RBFInterpolator(places, heights, kernel="linear", neighbors=min(60, len(places))) if given is False else even(polygon, edge, given)
    color = q[first[np.argmin(np.hypot(*(places - np.mean(polygon, axis=0)).T))], 6:10]
    # New triangles between all points on its edge, with one every metre inside.
    x0, z0, x1, z1 = shape.bounds
    inner = np.stack(np.meshgrid(np.arange(x0 + .5, x1), np.arange(z0 + .5, z1)), axis=-1).reshape(-1, 2)
    points = np.concatenate([np.array(polygon, float), edge[:, :, [0, 2]].reshape(-1, 2), inner[shapely.contains_xy(shape.buffer(-.3), inner)]])
    points = np.unique(np.round(points * UP) / UP, axis=0)
    flat = shapely.get_coordinates(shapely.get_parts(shapely.delaunay_triangles(shapely.MultiPoint(points)))).reshape(-1, 4, 2)[:, :3]
    sides = shapely.linestrings(np.stack([polygon, np.roll(polygon, -1, axis=0)], axis=1))
    flat = flat[(shapely.distance(shapely.points(flat)[:, :, None], sides).max(axis=1) > .006).all(axis=1)]                  # none that is a sliver along an edge
    corners = flat.reshape(-1, 2)
    slope = np.stack([(height(corners + s) - height(corners - s)) / .4 for s in np.array([[.2, 0], [0, .2]])], axis=1)
    up = np.column_stack([-slope[:, 0], np.ones(len(slope)), -slope[:, 1]])
    up /= np.linalg.norm(up, axis=1)[:, None]
    new = [np.column_stack([corners[:, 0], np.round(height(corners) * UP) / UP, corners[:, 1], up, np.tile([*color, *kind], (len(corners), 1))]).reshape(-1, 3, 12)]
    # What is higher or lower than the ground beyond its edge gets an upright side.
    for a, b in edge:
        now = height(np.array([a, b])[:, [0, 2]])
        was = np.array([a[1], b[1]])
        if abs(was - now).max() < .006:
            continue
        low, high = np.minimum(was, now), np.maximum(was, now)
        c = np.array([[a[0], low[0], a[2]], [b[0], low[1], b[2]], [b[0], high[1], b[2]], [a[0], high[0], a[2]]])
        face = np.array([(b - a)[2], 0, -(b - a)[0]]) / np.hypot(*(b - a)[[0, 2]])
        if ((np.mean(polygon, axis=0) - a[[0, 2]]) @ face[[0, 2]] < 0) == (was.mean() > now.mean()):         # it looks to where the ground is lower
            face = -face
        u, tint = STONE if (high - low).max() > .3 else (CURB, (.25, .25, .25, 0))
        side = np.array([[(*v, *face, *tint, *u) for v in c[list(three)]] for three in ((0, 1, 2), (0, 2, 3))])
        new.append(side[normals(side)[1] > 1e-6])
    new = np.concatenate(new)
    # Clockwise from the side that the normal points to.
    wrong = np.einsum("ij,ij->i", normals(new)[0], new[:, 0, 3:6]) > 0
    new[wrong] = new[wrong][:, ::-1]
    return np.concatenate([rest, new]), height


class Files:
    """Files of the map that several places change. They are written at the end, once each: write() may take its time."""

    def __init__(self, out):
        self.out, self.read, self.changed, self.stand = out, {}, set(), Ground(out)

    def __call__(self, name):
        if name not in self.read:
            self.read[name] = read(os.path.join(self.out, name), kinds=True)
        return self.read[name]

    def write(self, write):
        for name in sorted(self.changed):
            write(name, self.read[name])


def chunks_of(pieces):
    """The chunks that the pieces of a place lie in."""
    corners = np.concatenate([p for _, p, *_ in pieces])
    (x0, z0), (x1, z1) = (np.floor(q / CHUNK).astype(int) for q in (corners.min(axis=0), corners.max(axis=0)))
    return [(i, j) for i in range(x0, x1 + 1) for j in range(z0, z1 + 1)]


def opened(name, pieces, files, log, ramps=False):
    """Lays the pieces of one place in its chunks and in the heights to stand on. Returns whether there was anything to do, or for ramps what `follow` needs."""
    stand = files.stand
    level = np.concatenate([given[0] if given else [stand(*p) for p in piece] for kind, piece, *given in pieces if ramps or kind == ROAD])
    street = level.min() if ramps else np.median(level)             # a ramp may lie below a viaduct
    crest = level[level < street + BELOW].max() if ramps else street
    corners = np.concatenate([p for _, p, *_ in pieces])
    box = shapely.box(*corners.min(axis=0) - AROUND - 2, *corners.max(axis=0) + AROUND + 2)
    # Only what is near changes. The other triangles keep their order.
    chunks, here = {}, []
    for at in chunks_of(pieces):
        d = files("chunk_%d_%d.bin" % at)
        rows = np.column_stack([d[k][1].reshape(-1, width).astype(float) for k, width in (("v", 3), ("n", 3), ("c", 4), ("u", 2))])
        rows[:, :3] += at[0] * CHUNK, 0, at[1] * CHUNK
        index = d["i"][1].reshape(-1, 3)
        near = np.zeros(len(index), bool)
        near[:d["ground"]] = shapely.intersects(box, boxes(rows[index[:d["ground"]]]))
        chunks[at] = rows, index, near
        here.append(rows[index[near]])
    here = np.concatenate(here)
    before = len(here)
    # A finished map has nothing upright in the middle of its roadway, and points at the corners of its ramps.
    if ramps and all((np.hypot(*(here[:, :, [0, 2]].reshape(-1, 2) - p).T) < .005).any() for p in corners):
        return [(shapely.Polygon(p).buffer(-EDGE), lying(here, p, street, crest), street, crest, False) for _, p, *_ in pieces]
    n, size = normals(here)
    foot, top = here[:, :, 1].min(axis=1), here[:, :, 1].max(axis=1)
    upright = (abs(foot - street) < HIGH) & (top - foot > .1) & (abs(n[:, 1]) < .3) & (size > 1e-6)
    road = shapely.union_all([shapely.Polygon(p) for kind, p, *_ in pieces if kind == ROAD])
    if not ramps and shapely.length(shapely.intersection(road.buffer(-.4), shapely.linestrings(here[upright][:, :, [0, 2]]))).sum() < .5:
        return False
    laid = []
    for kind, polygon, *given in pieces:
        here, height = lay(here, kind, polygon, street, (given or [None])[0] if ramps else False, crest)
        shape = shapely.Polygon(polygon)
        laid.append((shape, height, street, crest, True))
        if kind == ROAD:
            for rows, _, _ in chunks.values():
                s = (rows[:, 10:] == PAINT).all(axis=1) & (rows[:, 1] < crest + HIGH) & (rows[:, 1] > street - HIGH) & shapely.intersects_xy(shape, rows[:, [0, 2]])
                if s.any():
                    rows[s, 1] = height(rows[s][:, [0, 2]]) + PROUD
        # The heights to stand on: a point every half metre.
        w, h = extent.SHEET
        left, north = extent.AREA[0] - 652000, 6861800 - extent.AREA[3]
        i, j = int((polygon[0][0] - left) // w), int((polygon[0][1] - north) // h)
        sheet = files("ground_%d_%d.bin" % (i, j))
        g = np.frombuffer(sheet["ground"], "<i2").reshape(h * 2 + 1, w * 2 + 1).copy()
        x0, z0, x1, z1 = (np.array(shape.bounds) - (left + i * w, north + j * h) * 2) * 2
        a, b = np.meshgrid(np.arange(int(x0) - 1, int(x1) + 2), np.arange(int(z0) - 1, int(z1) + 2))
        x, z = left + i * w + (a + .5) / 2, north + j * h + (b + .5) / 2
        s = shapely.intersects_xy(shape, x, z)
        if ramps:                                                                                   # not what lies above it
            s &= g[np.clip(b, 0, h * 2), np.clip(a, 0, w * 2)] * .01 < crest + HIGH
        g[b[s], a[s]] = np.round(height(np.column_stack([x[s], z[s]])) * 100)
        sheet["ground"], stand.sheets[i, j] = g.tobytes(), g
        files.changed.add("ground_%d_%d.bin" % (i, j))
    # Back into one mesh per chunk: the ground first, as before.
    of = np.floor(here[:, :, [0, 2]].mean(axis=1) / CHUNK)
    for at, (rows, index, near) in chunks.items():
        d = files("chunk_%d_%d.bin" % at)
        mine = here[(of == at).all(axis=1)]
        ground = np.arange(len(index)) < d["ground"]
        flat = np.concatenate([rows[index[ground & ~near]], mine, rows[index[~ground]]]).reshape(-1, 12)
        flat[:, :3] = np.round((flat[:, :3] - (at[0] * CHUNK, 0, at[1] * CHUNK)) * UP) / UP
        _, first, number = np.unique(np.round(flat * [1000, 1000, 1000, 100, 100, 100, 500, 500, 500, 255, 10, 10]).astype(np.int64), axis=0, return_index=True, return_inverse=True)
        order = np.argsort(first)
        rank = np.empty(len(order), int)
        rank[order] = np.arange(len(order))
        kept = flat[first[order]]
        d["v"], d["n"], d["c"], d["u"] = ("vector3", kept[:, :3]), ("vector3", np.round(kept[:, 3:6], 3)), ("color", np.round(kept[:, 6:10], 3)), ("vector2", kept[:, 10:])
        d["i"], d["ground"] = ("int", rank[number.ravel()]), int((ground & ~near).sum() + len(mine))
        files.changed.add("chunk_%d_%d.bin" % at)
    log("  %s: %d triangles of the ground instead of %d" % (name, len(here), before))
    return laid if ramps else True


def follow(net, laid):
    """Lays the lanes and turns on the ramps, with a place every metre: also on those that were there before, because a bake of other sheets makes all lanes anew and leaves the chunks here as they are.
    Returns how many had to move."""
    count = 0
    for ways in (net.lanes, net.turns):
        tree = shapely.STRtree(shapely.linestrings(np.concatenate(ways)[:, [0, 2]], indices=np.repeat(np.arange(len(ways)), [len(q) for q in ways])))
        for shape, height, street, crest, new in laid:
            for k in tree.query(shape, predicate="intersects"):
                q = ways[k]
                long = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, [0, 2]], axis=0).T))]
                inside = shapely.intersection(shapely.LineString(q[:, [0, 2]]), shape)
                if inside.is_empty or inside.length < .1:
                    continue
                line = shapely.LineString(q[:, [0, 2]])
                ends = shapely.line_locate_point(line, shapely.points(shapely.get_coordinates(inside)))
                s = np.unique(np.round(np.r_[long, np.linspace(ends.min(), ends.max(), max(int(np.ptp(ends)), 1) + 1)], 2))
                s = s[np.r_[True, np.diff(s) > .1]]
                s[-1] = long[-1]
                p = np.column_stack([np.interp(s, long, q[:, i]) for i in range(3)])
                on = shapely.intersects_xy(shape.buffer(.02), p[:, [0, 2]]) & (p[:, 1] < crest + HIGH) & (p[:, 1] > street - HIGH)
                if on.any():
                    y = height(p[on][:, [0, 2]])
                    if new or abs(y - p[on, 1]).max() > SAME:
                        p[on, 1] = y
                        ways[k] = p
                        count += 1
    if len(net.spaces):
        for shape, height, street, crest, new in laid:
            on = shapely.intersects_xy(shape.buffer(.02), net.spaces[:, [0, 2]]) & (net.spaces[:, 1] < crest + HIGH) & (net.spaces[:, 1] > street - HIGH)
            if on.any():
                y = height(net.spaces[on][:, [0, 2]])
                if new or abs(y - net.spaces[on, 1]).max() > SAME:
                    net.spaces[on, 1] = y
                    count += int(on.sum())
    return count


def settle(net, out):
    """Lays lanes and turns that were moved since on the ramps they lead over now. Returns how many had to move."""
    files = Files(out)
    return follow(net, [piece for name, pieces in RAMPS.items() for piece in opened(name, pieces, files, lambda text: None, ramps=True)])


def through(net, height, name, gate, lanes, log):
    """Lays the turns of a junction through an even row of places across the street, and moves lanes aside. Returns whether there was anything to do."""
    gate = np.array(gate, float)
    line, middle = shapely.LineString(gate), gate.mean(axis=0)
    street = height(*middle)
    reach = np.hypot(*(gate[1] - gate[0]))
    close = lambda ways: [k for k, q in enumerate(ways) if abs(q[0, 0] - middle[0]) < 60 and abs(q[0, 2] - middle[1]) < 60]
    turns = [t for t in close(net.turns) for q in [net.turns[t]] if np.hypot(*(q[len(q) // 2][[0, 2]] - middle)) < reach and abs(q[:, 1] - street).max() < HIGH and shapely.LineString(q[:, [0, 2]]).intersects(line.buffer(.6))]
    to = sorted({net.b[t] for t in turns}, key=lambda l: (net.lanes[l][0][[0, 2]] - gate[0]) @ (gate[1] - gate[0]))
    # Ask the turns, not the wall: a bake of other sheets makes the lanes anew, but leaves the chunks here as they are, without their wall. Ask most of them: clear_lanes.py may have led one around something
    # since, and until 2027-01-01 that was enough to lay them all again, and to move the lanes here aside a second time.
    row = {t: gate[0] + (gate[1] - gate[0]) * to.index(net.b[t]) / (len(to) - 1) for t in turns}
    if turns and np.median([shapely.distance(shapely.LineString(net.turns[t][:, [0, 2]]), shapely.Point(m)) for t, m in row.items()]) < .1:
        return False
    for place, far, along in lanes:
        l = min(close(net.lanes), key=lambda l: 1e9 if abs(net.lanes[l][:, 1] - street).min() > HIGH else shapely.distance(shapely.LineString(net.lanes[l][:, [0, 2]]), shapely.Point(place)))
        q = net.lanes[l][:, [0, 2]]
        long = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        at = shapely.LineString(q).project(shapely.Point(place))
        s = np.unique(np.r_[long, np.linspace(max(at - along, 0), min(at + along, long[-1]), 9)])
        p = np.column_stack([np.interp(s, long, q[:, k]) for k in (0, 1)])
        way = np.gradient(p, axis=0)
        way /= np.hypot(*way.T)[:, None]
        p += np.column_stack([-way[:, 1], way[:, 0]]) * (far * np.cos(np.clip((s - at) / along, -1, 1) * np.pi / 2) ** 2)[:, None]
        net.lanes[l] = np.column_stack([p[:, 0], [height(*v) for v in p], p[:, 1]])
    ways = []
    for t in turns:
        a, b = net.lanes[net.a[t]][:, [0, 2]], net.lanes[net.b[t]][:, [0, 2]]
        p, q = a[-1], b[0]
        d, e = (a[-1] - a[-2]) / np.hypot(*(a[-1] - a[-2])), (b[1] - b[0]) / np.hypot(*(b[1] - b[0]))
        m = row[t]
        f = (m - p) / np.hypot(*(m - p)) + (q - m) / np.hypot(*(q - m))
        f /= np.hypot(*f)
        w = np.concatenate([curve(p, d, m, f), curve(m, f, q, e)[1:]])
        ways.append((net.a[t], net.b[t], net.kind[t], np.column_stack([w[:, 0], [height(*v) for v in w], w[:, 1]])))
    # They keep their numbers.
    fresh = Network.__new__(Network)
    fresh.a, fresh.b, fresh.kind, fresh.turns, fresh.against, fresh.end, fresh.start = [], [], [], [], [], net.end, net.start
    fresh.lead(ways, lambda q: q)
    for k, t in enumerate(turns):
        net.turns[t] = ways[k][3]
        net.against[t] = sorted([u for u in net.against[t] if u not in turns] + [turns[i] for i in fresh.against[k]])
    log("  %s: %d turns through the street that is open now" % (name, len(turns)))
    return True


def warn(r, files, log):
    """Lists the walls of the ground that stand across lanes and turns of ordinary streets. Houses are not looked at, and the ring road has a test of its own (tests/ring_check.gd)."""
    plain = lambda d: {k: np.asarray(v[1]) if isinstance(v, tuple) else v for k, v in d.items()}         # without the kinds that write() wants
    r = plain(r)
    fast = np.frombuffer(r["lane_fast"], np.uint8) != 0
    ways = []
    for kind, some in (("lane", ~fast), ("turn", ~(fast[r["turn_from"]] | fast[r["turn_to"]]))):
        p, at = r[kind + "_points"].reshape(-1, 3).astype(float), r[kind + "_at"]
        of = np.repeat(np.arange(len(at) - 1), np.diff(at))
        s = np.flatnonzero((of[1:] == of[:-1]) & some[of[1:]])
        ways.append(np.stack([p[s], p[s + 1]], axis=1))
    ways = np.concatenate(ways)
    tree = shapely.STRtree(shapely.linestrings(ways[:, :, [0, 2]]))

    def look(name):
        i, j = map(int, name[6:-4].split("_"))
        d = plain(files.read[name]) if name in files.read else read(os.path.join(files.out, name))
        t = np.concatenate([d["v"].reshape(-1, 3)[d["i"].reshape(-1, 3)[:d["ground"]]], d["hit"].reshape(-1, 3, 3)]).astype(float) + (i * CHUNK, 0, j * CHUNK)
        n, size = normals(t)
        low, high = t[:, :, 1].min(axis=1), t[:, :, 1].max(axis=1)
        t = t[(abs(n[:, 1]) < .5) & (high - low > .35) & (size > 1e-6)]
        if not len(t):
            return np.empty((0, 2))
        k, w = tree.query(shapely.linestrings(np.concatenate([t, t[:, :1]], axis=1)[:, :, [0, 2]]), predicate="intersects")
        # Does the triangle cut the way, OVER the street?
        t, p, q = t[k], ways[w][:, 0] + (0, OVER, 0), ways[w][:, 1] + (0, OVER, 0)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        dot = lambda a, b: np.einsum("ij,ij->i", a, b)
        with np.errstate(divide="ignore", invalid="ignore"):
            at = p + (q - p) * (dot(n, t[:, 0] - p) / dot(n, q - p))[:, None]
        inside = [dot(np.cross(t[:, (e + 1) % 3] - t[:, e], at - t[:, e]), n) >= 0 for e in range(3)]
        return at[np.all(inside, axis=0) & (dot(at - p, at - q) <= 0)][:, [0, 2]]

    with ThreadPoolExecutor(os.cpu_count()) as pool:
        found = np.concatenate(list(pool.map(look, sorted(name for name in os.listdir(files.out) if name.startswith("chunk_") and name.endswith(".bin")))))
    places = np.unique(found // 10 * 10, axis=0).astype(int)
    if len(places):
        log("  WALLS ACROSS A STREET at %d places: %s" % (len(places), "  ".join("%d, %d" % (*p,) for p in places)))


def make(out, write, log=print):
    """Changes the finished map in the folder `out`."""
    files = Files(out)
    done = [name for name, pieces in PLACES.items() if opened(name, pieces, files, log)]
    laid = [piece for name, pieces in RAMPS.items() for piece in opened(name, pieces, files, log, ramps=True)]
    roads = read(os.path.join(out, "roads.bin"))
    net = Network(roads)
    moved = follow(net, laid)
    if moved:
        log("  %d lanes and turns laid on ramps" % moved)
    if any([through(net, files.stand, name, log=log, **how) for name, how in GATES.items()]) or moved:
        roads = net.packed()
        write("roads.bin", roads)
    files.write(write)
    log("  walls and curbs across a street taken away at %d of %d places, %d new ramps" % (len(done), len(PLACES), sum(new for *_, new in laid)))
    warn(roads, files, log)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import bake
    make(bake.OUT, bake.write)
    bake.written()
