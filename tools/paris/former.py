"""Quarters that are gone. For ground.py and bake.py: what stood in 1984 where whole new ones were built since.

The goods stations of Austerlitz and Tolbiac: tracks and sheds between Rue du Chevaleret and the river, 8 m below the slab that carries the
Avenue de France and the national library today. The wine warehouses of Bercy: cellars with gables on cobbled alleys under old plane trees;
the last dealers left in the Eighties, and a few rows are still there.
Known are the outlines, the streets, the tracks that go on below the slab, the height of the ground, and that houses covered 44% of Bercy.
Where each shed and cellar stood is made up. They are houses for the ground (homes) and landmarks for bake.py (build).

Places are written as in the game: x to the east, z to the south (m).
"""
import math

import numpy as np
import shapely
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box

import sources
from churches import TILE
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, Model, wall

BRICK, SMOKE = 20, 16
here = lambda *q: [(652000 + x, 6861800 - z) for x, z in q]
# Rue de Tolbiac crosses the tracks on an embankment and a bridge, high above them.
TOLBIAC = LineString(here((2150, 2752), (2237, 2681), (2253, 2668), (2309, 2621), (2360, 2580), (2387, 2557), (2420, 2531), (2441, 2514), (2462, 2497), (2486, 2477)))
_street = TOLBIAC.buffer(9.6, cap_style="flat", join_style="mitre")
_shore = Polygon(here((1832, 2094), (1915, 2032), (2036, 1948), (2064, 1990), (2099, 2047), (2137, 2110), (2250, 2254), (2384, 2417), (2456, 2502), (2528, 2590), (2588, 2661), (2654, 2744), (2700, 2800), (2716, 2817),
    (2762, 2874), (2828, 2964), (2874, 3030), (2846, 3076), (2764, 3131), (2674, 3176), (2610, 3204), (2550, 3226), (2400, 3246), (2362, 3150), (2333, 3098), (2296, 3029), (2260, 2952), (2240, 2902), (2215, 2845),
    (2171, 2757), (2137, 2684), (2101, 2630), (2068, 2602), (2006, 2550), (1950, 2516), (2001, 2483), (1844, 2213), (1820, 2150))).difference(_street)
_north, _south = sorted((g for g in shapely.get_parts(_shore) if g.area > 5000), key=lambda g: -g.centroid.y)
QUARTERS = {
    # Between the tracks and the old streets by the river.
    "austerlitz": Polygon(here((1566, 1440), (1536, 1466), (1548, 1510), (1566, 1536), (1576, 1562), (1572, 1570), (1582, 1592), (1586, 1612), (1600, 1622), (1784, 1958), (1822, 2028), (1878, 1985), (1847, 1946), (1815, 1868), (1811, 1846), (1822, 1831), (1880, 1793), (1914, 1775), (1761, 1597), (1674, 1504), (1633, 1458), (1597, 1417))),
    # From Boulevard Vincent-Auriol to Rue de Tolbiac, and on to Boulevard Masséna.
    "tolbiac": _north, "massena": _south,
    # The wine warehouses on both sides of Rue de Dijon.
    "petit_bercy": Polygon(here((2368, 1980), (2360, 1962), (2520, 1925), (2580, 1835), (2612, 1828), (2616.5, 1834), (2644.5, 1875), (2676, 1914), (2718, 1967), (2746, 1945), (2856, 2046), (2905, 2090), (2924, 2107), (2902, 2124), (2664, 2312), (2546, 2164), (2517, 2162))),
    "grand_bercy": Polygon(here((2684, 2332), (2918, 2146), (3044, 2290), (3120, 2330), (3142, 2317), (3197, 2384), (3222, 2415), (3266, 2470), (3223, 2530), (3138, 2613), (3041, 2710), (3008, 2733), (2994, 2712), (2971, 2680), (2957, 2663), (2926, 2633), (2787, 2463), (2780, 2452))),
    # More stores beside the Boulevard de Bercy, where the ministry of finance was built from 1984 on.
    "rapee": Polygon(here((2126, 1632), (2322, 1468), (2396, 1557), (2396, 1580), (2212, 1731), (2194, 1722)))}
YARDS = ("austerlitz", "tolbiac", "massena")          # gravel between the tracks; the others have cobbles
AREA = shapely.union_all(list(QUARTERS.values()))
# Streets that were there, by their names of today.
STREETS = ("Rue du Chevaleret", "Rue de Tolbiac", "Rue Neuve Tolbiac", "Boulevard Vincent Auriol", "Boulevard Masséna", "Boulevard du Général Jean Simon", "Rue de Bercy", "Rue de Dijon",
    "Rue Joseph Kessel", "Quai de Bercy", "Quai de la Gare", "Quai François Mauriac", "Quai Panhard et Levassor", "Quai d'Austerlitz")
# And buildings: the mills of 1921 with the hall for their flour, the cold store, and the works that supplied the city with compressed air.
KEPT = {"BATIMENT%016d" % n for n in (241916439, 241915616, 241916521, 228017461, 241915505)}
# The heights of the ground (m above the sea) at three places each: flat land by the river, wherever the scan has slabs and terraces.
PLANES = {"austerlitz": ((1600, 1598, 34.0), (1822, 2028, 33.6), (1880, 1780, 33.4)), "tolbiac": ((1844, 2213, 34.9), (2101, 2630, 35.2), (2384, 2417, 35.3)),
    "massena": ((2240, 2740, 35.0), (2700, 2800, 34.7), (2358, 3151, 32.8)), "petit_bercy": ((2417, 2016, 32.0), (2664, 2312, 32.2), (2790, 1996, 33.9)),
    "grand_bercy": ((2684, 2332, 32.2), (2918, 2146, 33.8), (2966, 2650, 32.8)), "rapee": ((2126, 1632, 32.4), (2322, 1468, 33.0), (2212, 1731, 33.8))}
# Walls where they lie lower than the streets around them.
WALLS = [LineString(here(*q)) for q in (
    ((1964, 2526), (2006, 2550), (2068, 2602), (2101, 2630), (2137, 2684), (2160, 2733)),                    # Rue du Chevaleret
    ((1840, 2089), (1915, 2032), (1985, 1983)), ((1824, 2026.5), (1878, 1985)),                              # Boulevard Vincent-Auriol
    ((2846, 3076), (2764, 3131), (2674, 3176), (2610, 3204), (2560, 3222)),                                  # Boulevard Masséna
    ((2374, 1988), (2517, 2162), (2546, 2164), (2664, 2312), (2800, 2204)), ((2835, 2212), (2684, 2332), (2780, 2452), (2787, 2463), (2910, 2613)))]     # Quai de Bercy and Rue de Dijon
WALLS += [l for g in shapely.get_parts(_street.intersection(LineString(TOLBIAC.coords[:7]).buffer(30, cap_style="flat")).boundary.difference(
    shapely.union_all([shapely.Point(TOLBIAC.coords[k]).buffer(9.9) for k in (0, 6)]))) for l in [g] if g.length > 50]


def plane(name):
    """The outline of a quarter, and the height at places of it."""
    q = np.array(PLANES[name], float)
    a = np.linalg.solve(np.column_stack([q[:, 0] + 652000 - 654000, 6861800 - q[:, 1] - 6859000, np.ones(3)]), q[:, 2])
    return QUARTERS[name], lambda x, y: a[0] * (x - 654000) + a[1] * (y - 6859000) + a[2]


def gone(g, p):
    """Whether a building of the survey came later."""
    c = g.representative_point()
    if p["cleabs"] in KEPT or not AREA.contains(c):
        return False
    year = int((p.get("date_d_apparition") or "0")[:4])
    return not 0 < year < 1984 or year == 0


def closed(line, name):
    """Whether a street did."""
    return name not in STREETS and line.intersection(AREA).length > .6 * line.length


# --- Where things stood ---------------------------------------------------------------------------

cross = lambda a, b: a[0] * b[1] - a[1] * b[0]


def lot(o, u, a, b, c, d):
    """A rectangle in a frame: from a to b along the unit vector u, from c to d to its left."""
    o, u = np.array(o, float), np.array(u, float)
    v = np.array([-u[1], u[0]])
    return Polygon([tuple(o + u * s + v * t) for s, t in ((a, c), (b, c), (b, d), (a, d))])


def along(a, b):
    a, b = np.array(here(a, b))
    return a, (b - a) / np.hypot(*(b - a))


_plan = None


def plan():
    """[(kind, quarter, origin, direction, a, b, c, d, numbers)] of the sheds and cellars, and the sidings [LineString]."""
    global _plan
    if _plan:
        return _plan
    rng = np.random.default_rng(1984)
    lots, sidings, trees_ = [], [], []
    old = [(shapely.force_2d(shapely.geometry.shape(g)).buffer(0), p) for g, p in sources.layer("batiment")]
    kept = shapely.union_all([g for g, p in old if AREA.contains(g.representative_point()) and not gone(g, p)]).buffer(7)
    # The tracks that go on below the slab.
    main = [l for l, _ in rails()]
    beds = shapely.union_all([l.buffer(3.4) for l in main])

    def put(kind, quarter, o, u, a, b, c, d, **more):
        g = lot(o, u, a, b, c, d)
        if more.pop("free", True) and not (QUARTERS[quarter].buffer(-more.pop("room", 5)).contains(g) and not g.intersects(kept) and not g.intersects(beds)):
            return False
        more.pop("room", 0)
        lots.append((kind, quarter, np.array(o, float), np.array(u, float), a, b, c, d, more))
        return True

    def stores(quarter, line, near, far, side=1):
        """A row of them, that far to the right of a line (to the left if side is -1)."""
        for p, q in zip(line[:-1], line[1:]):
            o, u = along(p, q) if side > 0 else along(q, p)
            s = 5.0
            while s < math.dist(p, q) - 21:
                w = float(rng.uniform(22, 42))
                put("store", quarter, o, u, s, s + w, -far - float(rng.uniform(0, 3)), -near, floors=int(rng.integers(1, 4)), brick=bool(rng.random() < .6), room=1.5)
                s += w + float(rng.choice([1.5, 1.5, 8, 12]))

    # Austerlitz: a long shed for parcels, in three pieces along the tracks, and a smaller one behind it.
    o, u = along((1600, 1598), (1784, 1958))
    for a, b in ((4, 118), (128, 242), (252, 330)):
        put("shed", "austerlitz", o, u, a, b, 24, 42)
    for a, b in ((30, 100), (112, 176), (190, 236)):
        put("shed", "austerlitz", o, u, a, b, 58, 71)
    sidings += [LineString([o + u * a + [-u[1] * t, u[0] * t], o + u * b + [-u[1] * t, u[0] * t]]) for a, b, t in ((-20, 392, 6), (-40, 380, 11), (0, 360, 16.5), (0, 250, 50.5))]
    # Tolbiac: the great hall of 1950 with five roofs side by side, sheds with canopies, and stores of brick along the quay.
    o, u = along((1862, 2140), (2110, 2580))
    for a, b in ((60, 150), (150, 240), (240, 330)):
        put("hall", "tolbiac", o, u, a, b, 70, 130, free=False)
    put("shed", "tolbiac", o, u, 60, 196, 158, 174)
    put("shed", "tolbiac", o, u, 210, 352, 158, 174)
    put("shed", "tolbiac", o, u, 250, 360, 196, 210)
    sidings += [LineString([o + u * a + [-u[1] * t, u[0] * t], o + u * b + [-u[1] * t, u[0] * t]]) for a, b, t in
        ((-10, 420, 26), (0, 440, 31), (0, 440, 36), (10, 450, 41), (20, 455, 46), (30, 455, 51), (40, 455, 56), (50, 455, 61), (60, 455, 66), (40, 440, 134.5), (40, 440, 139.5), (50, 380, 178.5), (200, 385, 191.5))]
    stores("tolbiac", ((2064, 1990), (2099, 2047), (2137, 2110), (2250, 2254), (2384, 2417), (2438, 2481)), 7, 26)
    stores("austerlitz", ((1914, 1775), (1761, 1597), (1674, 1504)), 6, 22, -1)
    # From Rue de Tolbiac on, between the tracks and the mills.
    o, u = along((2222, 2740), (2530, 3205))
    for a, b, c, d in ((-20, 100, 46, 62), (112, 240, 46, 62), (252, 380, 46, 62), (30, 130, 84, 98), (142, 236, 84, 98), (250, 372, 84, 98), (240, 330, 122, 138), (344, 420, 122, 138)):
        put("shed", "massena", o, u, a, b, c, d)
    sidings += [LineString([o + u * a + [-u[1] * t, u[0] * t], o + u * b + [-u[1] * t, u[0] * t]]) for a, b, t in
        ((-50, 480, 13), (-40, 480, 18), (-40, 480, 23), (-30, 480, 28), (-30, 480, 33), (-20, 470, 38), (-20, 470, 67), (-10, 470, 72), (20, 460, 103), (20, 460, 108))]
    stores("massena", ((2528, 2590), (2588, 2661), (2654, 2744)), 7, 25)
    stores("massena", ((2716, 2817), (2762, 2874), (2828, 2964)), 7, 25)
    stores("massena", ((2716, 2817), (2762, 2874), (2828, 2964)), 40, 56)

    # Beside the Boulevard de Bercy: stores on the edge, sheds in the yard.
    stores("rapee", ((2126, 1632), (2194, 1722)), 2, 20, -1)
    stores("rapee", ((2212, 1731), (2396, 1580)), 2, 20, -1)
    stores("rapee", ((2126, 1632), (2322, 1468)), 2, 20)
    o, u = along((2160, 1650), (2338, 1503))
    for a, b, c, d in ((4, 96, -52, -34), (108, 200, -52, -34), (20, 110, -20, -6), (122, 206, -20, -6)):
        put("shed", "rapee", o, u, a, b, c, d)

    # Bercy: blocks of cellars, each one with its gable to an alley. The blocks run along the river.
    o, u = along((2671, 2326), (3022, 2759))             # upstream: the land is on the left
    for quarter, first, last in (("petit_bercy", -472, -14), ("grand_bercy", 14, 640)):
        for c, d in ((18, 52), (62, 96), (106, 140), (150, 184), (194, 228), (238, 272), (282, 316)):
            s = float(first)
            n = 0
            while s < last:
                w = round(float(rng.uniform(8.6, 12.4)), 2)
                n += 1
                if n % 7 == 0:
                    s += float(rng.uniform(8, 13))          # an alley across
                    continue
                if rng.random() < (.17 if quarter == "petit_bercy" else .06):
                    s += w                                  # a gap with trees and barrels
                    continue
                if quarter == "grand_bercy" and lot(o, u, s, s + w, c, d).distance(OLD_ROWS) < 7:
                    s += w
                    continue
                front = float(rng.uniform(0, 5)) if quarter == "petit_bercy" else 0.0
                put("cellar", quarter, o, u, s, s + w, c + front, d, high=round(float(rng.uniform(3.9, 5.6)), 2), pitch=round(float(rng.uniform(.62, .84)), 2), tone=int(rng.integers(6)))
                s += w
    # The rows that are still there: Cour Saint-Émilion and the Pavillons.
    for row in ROWS:
        q = np.array(here(*row))
        o, u = q[0], (q[1] - q[0]) / np.hypot(*(q[1] - q[0]))
        long, deep = np.hypot(*(q[1] - q[0])), abs(cross(u, q[2] - q[0]))
        n = max(int(round(long / 9.4)), 1)
        side = np.sign(cross(u, q[2] - q[0]))
        for i in range(n):
            c, d = sorted((0.0, side * deep))
            put("cellar", "grand_bercy", o, u, i * long / n, (i + 1) * long / n, c, d, free=False, high=4.7, pitch=.62, tone=0 if row in ROWS[:4] else 5)
    # Plane trees in the alleys, on the side of the backs, and where a cellar is missing.
    shut = shapely.union_all([lot(*l[2:8]) for l in lots])
    o, u = along((2671, 2326), (3022, 2759))
    v = np.array([-u[1], u[0]])
    bercy = QUARTERS["petit_bercy"].union(QUARTERS["grand_bercy"]).buffer(-4)
    for t in (12, 54.6, 74, 98.6, 118, 142.6, 162, 186.6, 206, 230.6, 250, 274.6, 292, 318.6):
        for s in np.arange(-470, 640, 11.5):
            p = o + u * (s + rng.uniform(-2, 2)) + v * (t + rng.uniform(-.4, .4))
            if rng.random() < .62 and bercy.contains(shapely.Point(p)) and shut.distance(shapely.Point(p)) > 1.9:
                trees_.append((*p, float(rng.uniform(11, 19))))
    inside = {k: QUARTERS[k].buffer(-3) for k in YARDS}
    shut = shapely.union_all([lot(*l[2:8]).buffer(2.2) for l in lots]).union(kept)
    tracks = []
    for l in sidings:
        for g in shapely.get_parts(l.intersection(shapely.union_all(list(inside.values()))).difference(shut).difference(shapely.union_all([m.buffer(3.0) for m in main]))):
            if g.length > 40:
                tracks.append(g)
    _plan = lots, tracks, np.array(trees_)
    return _plan


ROWS = [((2913, 2470), (3043, 2323), (3066, 2343)), ((2866, 2451), (2944, 2366), (2966, 2387)), ((2947, 2363), (3010, 2293), (3033, 2314)),
    ((2985, 2432), (3070, 2338), (3084, 2351)), ((3049, 2403), (3147, 2323), (3164, 2345)), ((3100, 2416), (3174, 2356), (3192, 2378)), ((3122, 2454), (3201, 2389), (3219, 2411))]
OLD_ROWS = shapely.union_all([Polygon(here(*q, (q[0][0] + q[2][0] - q[1][0], q[0][1] + q[2][1] - q[1][1]))) for q in ROWS])


def rails():
    """The main tracks in these places, which today lie below the slab: [(LineString, how many)]."""
    zone = shapely.union_all([QUARTERS[k] for k in YARDS])
    out = []
    for g, p in sources.layer("troncon_de_voie_ferree"):
        if p["nature"] == "Voie ferrée principale" and p["position_par_rapport_au_sol"] in ("-1", "-2"):
            for part in shapely.get_parts(shapely.force_2d(shapely.geometry.shape(g)).intersection(zone)):
                if part.geom_type == "LineString" and part.length > 5:
                    out.append((part, p["nombre_de_voies"]))
    return out


def tracks():
    """All of them, for bake.station_tracks."""
    return rails() + [(l, 1) for l in plan()[1]]


def trees():
    """The old planes of Bercy: x, y, how tall (m)."""
    return plan()[2]


def homes():
    """[(Polygon, properties)] like those of the survey. Cellars in a row are one."""
    rows = {}
    for kind, quarter, o, u, a, b, c, d, more in plan()[0]:
        rows.setdefault((quarter, kind if kind == "cellar" else len(rows)), []).append(lot(o, u, a, b, c, d))
    out = []
    for (quarter, _), lots in rows.items():
        for g in shapely.get_parts(shapely.union_all([g.buffer(.02, join_style="mitre") for g in lots])):
            out.append((g.buffer(-.02, join_style="mitre").simplify(.1), dict(cleabs="FORMER_" + quarter, nature="Industriel, agricole ou commercial", usage_1="Industriel", construction_legere=False, date_d_apparition="1900-01-01",
                altitude_minimale_sol=None, altitude_minimale_toit=None, materiaux_de_la_toiture="10", hauteur=6.0, nombre_d_etages=1)))
    return out


# --- The models -----------------------------------------------------------------------------------

PLACES = {"yard_" + k: k for k in YARDS} | {k: k for k in ("petit_bercy", "grand_bercy", "rapee")}
PLASTER = (STONE, STONE, STONE, BRICK, STONE, STONE)


def quad(m, p, finish, to=UP):
    """A flat face through four places, seen from the side `to`."""
    p = np.array(p, float)
    n = np.cross(p[1] - p[0], p[2] - p[0])
    m.quads([p], [n / max(np.linalg.norm(n), 1e-9) * (1 if n @ to > 0 else -1)], finish)


def front(m, F, w, high, top, k, finish):
    """A gable: a big door of planks under a lamp, a window on each side or a round one above."""
    door = box(-1.5, 0, 1.5, min(high - .5, 3.3))
    holes = [door]
    if w > 9.5:
        holes += [box(e * w * .33 - .55, 1.3, e * w * .33 + .55, 2.7) for e in (-1, 1)]
    holes.append(shapely.Point(0, high + (top - high) * .32).buffer(.62, quad_segs=3) if k % 3 else box(-.6, high - .1, .6, high + 1.25))
    first = len(m.f)
    wall(m, F, 0, Polygon([(-w / 2, -1.2), (w / 2, -1.2), (w / 2, high), (0, top), (-w / 2, high)]), holes, .3)
    for i in range(first, len(m.f)):
        m.f[i][:] = finish
    m.relief(F, door, -.3, -.24, WOOD if k % 4 else DARK, sides=False)
    for q in holes[1:]:
        m.relief(F, q, -.3, -.26, GLASS, sides=False)
    m.block(F, -1.7, 1.7, 3.3, 3.55, 0, .1, STONE)


def cellar(m, at, x, y, u, w, l, high, pitch, tone, k, left, right):
    """x, y: the middle of the front; u: along the front; l: depth. left, right: whether another one stands there."""
    top = high + w / 2 * pitch
    z = at(x, y)
    n = np.array([u[1], -u[0], 0.0])                    # out of the front
    r = np.array([u[0], u[1], 0.0])
    o = np.array([x, y, z])
    finish = PLASTER[tone]
    front(m, Frame(o, n), w, high, top, k, finish)
    front(m, Frame(o - n * l, -n), w, high, top, k + 1, finish)
    eave = high - .25 * pitch
    for e in (-1, 1):
        a, b = o + r * e * (w / 2 + (0 if (left if e < 0 else right) else .25)), o
        h = high if (left if e < 0 else right) else eave
        p = [a + n * .3 + UP * (h + .12), a - n * (l + .3) + UP * (h + .12), b - n * (l + .3) + UP * (top + .12), b + n * .3 + UP * (top + .12)]
        quad(m, p, TILE if tone != 3 else LEAD)
        # The edge of the roof, and the wall below it on the free side.
        for s, way in ((.3, 1), (-(l + .3), -1)):
            q = [a + n * s + UP * (h - .08), b + n * s + UP * (top - .08), b + n * s + UP * (top + .12), a + n * s + UP * (h + .12)]
            quad(m, q, WOOD, n * way)
        if not (left if e < 0 else right):
            W = Frame(o + r * e * w / 2 - n * l / 2, r * e)
            m.relief(W, box(-l / 2, -1.2, l / 2, high), -.3, 0, finish, sides=False)
            for s in np.arange(-l / 2 + 4, l / 2 - 3, 6.5):
                m.relief(W, box(s - .5, 1.9, s + .5, 2.9), 0, .03, GLASS, sides=False)


def gables(m, o, r, n, w, l, high, count, rise, finish, roof):
    """Walls, and `count` roofs side by side across the width w. o: the middle of the front, r along it, n out of it."""
    step = w / count
    for e, start in ((1, o), (-1, o - n * l)):
        F = Frame(start, n * e)
        shape = [(-w / 2, -1.5), (w / 2, -1.5)]
        for i in range(count):
            x = w / 2 - i * step
            shape += [(x, high), (x - step / 2, high + rise)]
        shape += [(-w / 2, high)]
        doors = [box(-w / 2 + (i + .5) * step - 1.9, 0, -w / 2 + (i + .5) * step + 1.9, 4.1) for i in range(count)]
        first = len(m.f)
        wall(m, F, 0, Polygon(shape), doors, .4)
        for i in range(first, len(m.f)):
            m.f[i][:] = finish
        for i, d in enumerate(doors):
            m.relief(F, d, -.4, -.34, (WOOD, SMOKE, DARK)[i % 3], sides=False)
            c = d.centroid.x
            m.relief(F, box(c - step * .28, high - 1.0, c + step * .28, high + rise * .35), 0, .05, GLASS, sides=False)
    for i in range(count):
        for e in (-1, 1):
            x = -w / 2 + (i + .5) * step
            a, b = o + r * (x + e * step / 2) + UP * high, o + r * x + UP * (high + rise)
            low = .35 if (i, e) in ((0, -1), (count - 1, 1)) else 0
            a = a + r * e * low - UP * low * rise / step * 2
            p = [a + n * .4, a - n * (l + .4), b - n * (l + .4), b + n * .4]
            quad(m, p, roof)
            # A band of glass in the roof.
            s, t = a + (b - a) * .45 + UP * .06, a + (b - a) * .8 + UP * .06
            p = [s - n * 3, s - n * (l - 3), t - n * (l - 3), t - n * 3]
            quad(m, p, GLASS)


def shed(m, at, x, y, u, w, l, k, hall=False):
    """A shed for goods, l long and w wide, with a platform and a canopy on each long side. x, y: the middle of one end; u: its direction."""
    n, r = np.array([-u[0], -u[1], 0.0]), np.array([-u[1], u[0], 0.0])
    o = np.array([x, y, at(x, y)])
    high = 8.2 if hall else 5.6
    count = 5 if hall else 1
    finish = BRICK if k % 3 == 0 and not hall else STONE
    gables(m, o, r, n, w, l, high, count, w / count * .24, finish, LEAD if hall or k % 2 else TILE)
    for e in (-1, 1):
        W = Frame(o + r * e * w / 2 - n * l / 2, r * e)
        step = 7.6
        c = np.arange(-l / 2 + step / 2, l / 2 - step / 3, step)
        doors = [box(s - 1.6, 1.1, s + 1.6, 4.2) for s in c]
        first = len(m.f)
        wall(m, W, 0, box(-l / 2, -1.5, l / 2, high), doors, .3)
        for i in range(first, len(m.f)):
            m.f[i][:] = finish
        for i, d in enumerate(doors):
            m.relief(W, d, -.3, -.25, (WOOD, DARK, WOOD, SMOKE)[(i * 5 + k) % 4], sides=False)
            if hall:
                m.relief(W, box(c[i] - 2.4, 5.2, c[i] + 2.4, 7.2), 0, .03, GLASS, sides=False)
        # The platform and its canopy on iron brackets.
        m.block(W, -l / 2, l / 2, -1.5, 1.05, 0, 2.2, STONE)
        m.quads([[W.at([-l / 2, 1.05], 0), W.at([-l / 2, 1.05], 2.2), W.at([l / 2, 1.05], 2.2), W.at([l / 2, 1.05], 0)]], [UP], STONE)
        for y0, y1, z0, z1, way in ((4.5, 4.9, 3.6, 0, 1), (4.42, 4.82, 3.6, 0, -1)):
            p = [W.at([-l / 2, y0], z0), W.at([l / 2, y0], z0), W.at([l / 2, y1], z1), W.at([-l / 2, y1], z1)]
            quad(m, p, LEAD if way > 0 else SMOKE, UP * way)
        for s in np.arange(-l / 2 + .4, l / 2, step):
            m.block(W, s - .06, s + .06, 3.0, 4.5, 0, .1, IRON)
            m.block(W, s - .05, s + .05, 4.36, 4.48, 0, 3.4, IRON)


def store(m, at, x, y, u, w, l, floors, brick, k):
    """Three storeys at most, with arched windows between piers and a gate for carts. x, y: the middle of the front."""
    from churches import round_top
    n, r = np.array([u[1], -u[0], 0.0]), np.array([u[0], u[1], 0.0])
    o = np.array([x, y, at(x, y)])
    high = .9 + 4.0 * floors
    finish = BRICK if brick else STONE
    step = w / max(int(round(w / 4.2)), 1)
    for e, start, wide in ((1, o, w), (-1, o - n * l, w)):
        F = Frame(start, n * e)
        c = -wide / 2 + step / 2 + step * np.arange(int(round(wide / step)))
        holes = [round_top(1.7, 2.5, s, .9 + 4.0 * f + .3, 4) for f in range(floors) for s in c]
        gate = len(c) // 2
        holes[gate] = box(c[gate] - 1.6, 0, c[gate] + 1.6, 3.6)
        first = len(m.f)
        wall(m, F, 0, box(-wide / 2, -1.5, wide / 2, high + .5), holes, .3)
        for i in range(first, len(m.f)):
            m.f[i][:] = finish
        for i, q in enumerate(holes):
            m.relief(F, q, -.3, -.25, WOOD if i == gate else GLASS if (i * 7 + k) % 5 else DARK, sides=False)
        for s in np.append(c - step / 2, wide / 2):
            s = min(max(s, -wide / 2 + .3), wide / 2 - .3)
            m.block(F, s - .3, s + .3, -1.5, high, 0, .16, STONE)
        for f in range(floors):
            m.block(F, -wide / 2, wide / 2, 4.0 * f + 4.35, 4.0 * f + 4.6, 0, .12, STONE)
        m.ledge(F, -wide / 2, wide / 2, high, .5, 0, .35, STONE)
    for e in (-1, 1):
        W = Frame(o + r * e * w / 2 - n * l / 2, r * e)
        m.relief(W, Polygon([(-l / 2, -1.5), (l / 2, -1.5), (l / 2, high + .5), (0, high + l * .16), (-l / 2, high + .5)]), -.3, 0, finish, sides=False)
        for f in range(floors):
            for s in (-l * .25, l * .25):
                m.relief(W, box(s - .6, 1.6 + 4 * f, s + .6, 3.2 + 4 * f), 0, .03, GLASS, sides=False)
    for e in (1, -1):
        a = o - n * l / 2 + n * e * (l / 2 + .3)
        b = o - n * l / 2 + UP * (high + l * .16 + .1)
        a = a + UP * (high + .42)
        p = [a - r * w / 2 * e, a + r * w / 2 * e, b + r * w / 2 * e, b - r * w / 2 * e]
        quad(m, p, TILE if brick else LEAD)


def bridge(m, at):
    """Rue de Tolbiac over the tracks: the lattice girders of 1895 on both sides of the road, and the openings below it."""
    a, b = np.array(here((2181, 2727), (2253, 2667)))
    l = math.dist(a, b)
    d = np.append((b - a) / l, 0)
    n = np.array([d[1], -d[0], 0])
    deck = 43.9
    for e in (-1, 1):
        o = np.append((a + b) / 2, deck) + n * e * 9.3
        F = Frame(o, n * e)
        for z in (-.2, .12):
            for y0, y1 in ((-.9, -.35), (3.1, 3.5)):
                m.relief(F, box(-l / 2, y0, l / 2, y1), z, z + .1, IRON, back=True)
        count = int(l / 3.6)
        step = l / count
        for i in range(count + 1):
            s = -l / 2 + i * step
            m.block(F, s - .16, s + .16, -.9, 3.5, -.2, .22, IRON)
            if i < count:
                for y0, y1 in ((-.4, 3.1), (3.1, -.4)):
                    bar = LineString([(s, y0), (s + step, y1)]).buffer(.11, cap_style="flat")
                    m.relief(F, bar, -.12 if y0 > y1 else 0, -.04 if y0 > y1 else .08, IRON, back=True)
        # What one sees of the tracks below it: dark openings between piers.
        W = Frame(np.append(a if e < 0 else b, 0) * [0, 0, 0] + np.append((a + b) / 2, 34.9) + n * e * 10.62, n * e)
        for i in range(4):
            s = -l / 2 + (i + .5) * l / 4
            m.relief(W, box(s - l / 8 + .9, 0, s + l / 8 - .9, 7.2), 0, .05, DARK)
            m.block(W, s - l / 8 - .1, s - l / 8 + .8, -1, 8.2, 0, .35, STONE)
        m.block(W, -l / 2, l / 2, 7.2, 8.3, 0, .3, IRON)


def build(name, homes_, survey):
    quarter = PLACES[name]
    m = Model()
    at = plane(quarter)[1]
    mine = [l for l in plan()[0] if l[1] == quarter]
    plans = [lot(*l[2:8]) for l in mine]
    tree = shapely.STRtree(plans)
    for k, ((kind, _, o, u, a, b, c, d, more), g) in enumerate(zip(mine, plans)):
        v = np.array([-u[1], u[0]])
        if kind == "cellar":
            beside = [any(j != k and plans[j].intersection(translate(g, *(u * e * .5))).area > 2 for j in tree.query(translate(g, *(u * e * .5)))) for e in (-1, 1)]
            x, y = o + u * (a + b) / 2 + v * c
            cellar(m, at, x, y, u, b - a, d - c, more["high"], more["pitch"], more["tone"], k, *beside)
        elif kind == "store":
            # The quay is on the side of d.
            x, y = o + u * (a + b) / 2 + v * d
            store(m, at, x, y, -u, b - a, d - c, more["floors"], more["brick"], k)
        else:
            x, y = o + u * a + v * (c + d) / 2
            shed(m, at, x, y, u, d - c, b - a, k, kind == "hall")
    if quarter == "tolbiac":
        bridge(m, at)
    out = shapely.union_all([g.buffer(.02, join_style="mitre") for g in plans]).buffer(-.02, join_style="mitre")
    gone_ = [i for i, (g, *_) in enumerate(homes_) if g.intersection(out).area > .5 * g.area]
    return np.concatenate(m.p), np.concatenate(m.n), np.concatenate(m.f), out, gone_
