"""Quarters that are gone. For ground.py and bake.py: what stood in 1984 where whole new ones were built since.

The goods stations of Austerlitz and Tolbiac: tracks and sheds between Rue du Chevaleret and the river, 8 m below the slab that carries the
Avenue de France and the national library today. The wine warehouses of Bercy: cellars with gables on cobbled alleys under old plane trees;
the last dealers left in the Eighties, and a few rows are still there.
In the west the car works of Javel, closed in 1975 and half torn down by 1984: halls in the north, waste ground with the floors of the others in the south, where a
park, offices and a hospital stand today. Beside them the goods station of Javel, and the barracks and test halls of the navy at the Porte de Sèvres.
In the north the goods stations of the Batignolles and la Chapelle, the works of Levallois, the stores of Aubervilliers and Charenton and the open ground of la Villette:
north_yards.py lists them, hall by hall, and south_yards.py those of the south: a goods station on the Petite Ceinture, the works of Ivry, the Fort d'Issy,
a bus depot and the first Stade Charléty. west_yards.py has the works of Renault at Billancourt and on the Île Seguin.
Known are the outlines, the streets, the tracks that go on below the slab, the height of the ground, and that houses covered 44% of Bercy.
Where each shed and cellar stood is made up. They are houses for the ground (homes) and landmarks for bake.py (build).

Places are written as in the game: x to the east, z to the south (m).
"""
import math

import numpy as np
import shapely
from scipy.interpolate import RBFInterpolator
from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon, box

import north_yards
import sources
import south_yards
import west_yards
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
OVER_THE_TRACKS = ("austerlitz", "tolbiac", "massena")          # today a slab covers these
QUARTERS |= {
    # The car works between the Quai André-Citroën, Rue Cauchy, Rue Balard, Rue Saint-Charles and Rue Leblanc; and the part east of Rue Balard.
    "javel": Polygon(here((-5226, 1190), (-5155, 1229), (-5030, 1300), (-5021, 1354), (-5008, 1468), (-5002, 1527), (-4977, 1722), (-4980, 1738), (-5036, 1836), (-5060, 1866), (-5098, 1845), (-5150, 1802), (-5192, 1758),
        (-5242, 1708), (-5292, 1659), (-5342, 1610), (-5404, 1557), (-5424, 1546), (-5424, 1520), (-5432, 1486), (-5386, 1410), (-5318, 1304), (-5252, 1201))),
    "javel_east": Polygon(here((-4974, 1494), (-4930, 1402), (-4906, 1396), (-4822, 1464), (-4850, 1521), (-4912, 1632), (-4948, 1692), (-4954, 1700))),
    # The goods station, 5 m below the Petite Ceinture.
    "javel_yard": Polygon(here((-5418, 1578), (-5356, 1629), (-5306, 1678), (-5256, 1727), (-5206, 1777), (-5164, 1821), (-5112, 1864), (-5062, 1888), (-5074, 1896), (-5110, 1886), (-5160, 1866), (-5200, 1846), (-5229, 1829),
        (-5313, 1795), (-5402, 1760), (-5440, 1736), (-5464, 1705), (-5483, 1660), (-5488, 1610), (-5484, 1562), (-5466, 1552), (-5440, 1562))),
    # The navy, between Boulevard Victor and the ring road.
    "navy": Polygon(here((-5512, 1885), (-5490, 1895), (-5400, 1912), (-5290, 1931), (-5262, 1914), (-5112, 1970), (-5000, 2012), (-5009, 2024), (-5049, 2143), (-5062, 2153), (-5335, 2069), (-5438, 2046), (-5500, 2012), (-5544, 1950), (-5543, 1890)))}
QUARTERS |= {
    # The station of Auteuil at the end of the line, on its terrace above the Place de la Porte d'Auteuil.
    "auteuil_station": Polygon(here((-6212, 446), (-6262, 462), (-6296, 466), (-6318, 520), (-6340, 577), (-6336, 596), (-6313, 607), (-6290, 592), (-6262, 560), (-6238, 528), (-6222, 500), (-6204, 462)))}
WEST = ("javel", "javel_east", "javel_yard", "navy", "auteuil_station")
LISTED = {**north_yards.QUARTERS, **south_yards.QUARTERS, **west_yards.QUARTERS}
QUARTERS |= {k: Polygon(here(*q)) for k, q in LISTED.items()}
YARDS = (*OVER_THE_TRACKS, *WEST, *(k for k in LISTED if k != "charenton"))                     # gravel; the others have cobbles
AREA = shapely.union_all(list(QUARTERS.values()))
AREA = AREA.union(QUARTERS["javel"].union(QUARTERS["javel_yard"]).buffer(16).buffer(-16))          # with Rue Leblanc
# Streets that were there, by their names of today.
STREETS = ("Rue du Chevaleret", "Rue de Tolbiac", "Rue Neuve Tolbiac", "Boulevard Vincent Auriol", "Boulevard Masséna", "Boulevard du Général Jean Simon", "Rue de Bercy", "Rue de Dijon",
    "Rue Joseph Kessel", "Quai de Bercy", "Quai de la Gare", "Quai François Mauriac", "Quai Panhard et Levassor", "Quai d'Austerlitz",
    "Rue Cauchy", "Rue Balard", "Rue Saint-Charles", "Rue Gutenberg", "Rue Lucien Bossoutrot", "Boulevard Victor", "Avenue de la Porte de Sèvres")
# And buildings: the mills of 1921 with the hall for their flour, the cold store, and the works that supplied the city with compressed air.
KEPT = {"BATIMENT%016d" % n for n in (241916439, 241915616, 241916521, 228017461, 241915505)}
# At la Villette the science museum in the shell of the auction hall, the sphere of its cinema, the cattle hall, what is left of the slaughterhouses' offices and laundry.
KEPT |= {"BATIMENT%016d" % n for n in (245179066, 245181632, 240771658, 245178897, 150391, 2496153746)}
# Halls at Ivry without a date in the survey, which are on the map of 1979.
KEPT |= {"BATIMENT%016d" % n for n in (244336833, 244336835, 244336837, 244336856, 244336857, 244336818, 244336731, 244336831, 244336724, 229898928, 244336481, 244336482)}
# The heights of the ground (m above the sea) at three places each: flat land by the river, wherever the scan has slabs and terraces.
PLANES = {"austerlitz": ((1600, 1598, 34.0), (1822, 2028, 33.6), (1880, 1780, 33.4)), "tolbiac": ((1844, 2213, 34.9), (2101, 2630, 35.2), (2384, 2417, 35.3)),
    "massena": ((2240, 2740, 35.0), (2700, 2800, 34.7), (2358, 3151, 32.8)), "petit_bercy": ((2417, 2016, 32.0), (2664, 2312, 32.2), (2790, 1996, 33.9)),
    "grand_bercy": ((2684, 2332, 32.2), (2918, 2146, 33.8), (2966, 2650, 32.8)), "rapee": ((2126, 1632, 32.4), (2322, 1468, 33.0), (2212, 1731, 33.8)),
    "javel_east": ((-4982, 1494, 32.2), (-4900, 1385, 31.6), (-4954, 1705, 31.5)), "auteuil_station": ((-6208, 450, 48.9), (-6300, 480, 49.2), (-6325, 595, 47.8)), "navy": ((-5512, 1885, 31.8), (-5262, 1914, 32.4), (-5049, 2143, 32.0)),
    # More than three: from one to the next. The streets around it lie so.
    "javel": ((-5143, 1001, 32.0), (-5237, 1169, 32.0), (-5300, 1270, 32.3), (-5345, 1340, 32.3), (-5400, 1425, 31.9), (-5440, 1487, 31.2), (-5217, 1181, 32.2), (-5154, 1217, 31.6), (-5018, 1294, 31.1), (-5010, 1353, 31.4),
        (-4997, 1468, 32.1), (-4990, 1527, 32.4), (-4965, 1731, 31.5), (-5029, 1845, 31.3), (-5050, 1880, 31.4), (-5105, 1853, 31.3), (-5200, 1766, 31.6), (-5350, 1618, 31.7), (-5412, 1565, 31.8), (-5435, 1553, 31.5)),
    "javel_yard": ((-5412, 1565, 31.8), (-5350, 1618, 31.7), (-5200, 1766, 31.6), (-5105, 1853, 31.3), (-5050, 1880, 31.4), (-5480, 1580, 31.6), (-5470, 1660, 31.9), (-5402, 1750, 31.9), (-5229, 1820, 31.5))}
PLANES |= north_yards.LEVELS | south_yards.LEVELS | west_yards.LEVELS
# Walls where they lie lower than the streets around them.
WALLS = [LineString(here(*q)) for q in (
    ((1964, 2526), (2006, 2550), (2068, 2602), (2101, 2630), (2137, 2684), (2160, 2733)),                    # Rue du Chevaleret
    ((1840, 2089), (1915, 2032), (1985, 1983)), ((1824, 2026.5), (1878, 1985)),                              # Boulevard Vincent-Auriol
    ((2846, 3076), (2764, 3131), (2674, 3176), (2610, 3204), (2560, 3222)),                                  # Boulevard Masséna
    ((2374, 1988), (2517, 2162), (2546, 2164), (2664, 2312), (2800, 2204)), ((2835, 2212), (2684, 2332), (2780, 2452), (2787, 2463), (2910, 2613)))]     # Quai de Bercy and Rue de Dijon
WALLS += [l for g in shapely.get_parts(_street.intersection(LineString(TOLBIAC.coords[:7]).buffer(30, cap_style="flat")).boundary.difference(
    shapely.union_all([shapely.Point(TOLBIAC.coords[k]).buffer(9.9) for k in (0, 6)]))) for l in [g] if g.length > 50]
# Below the Petite Ceinture and the line beside the river.
WALLS.append(LineString(here((-5110, 1885.6), (-5160, 1865.6), (-5200, 1845.6), (-5229, 1828.6), (-5313, 1794.6), (-5402, 1759.6), (-5440, 1735.6), (-5464.4, 1705), (-5483.4, 1660), (-5488.4, 1610), (-5484.4, 1562))))
WALLS.append(LineString(here((-6340.4, 577), (-6336.3, 596.3), (-6313, 607.5), (-6289.7, 592.3), (-6261.7, 560.3), (-6237.7, 528.3))))          # around the terrace of Auteuil

# The yards of the Batignolles and la Chapelle above the boulevards, and the station Glacière-Gentilly in its cutting.
WALLS += [LineString(here(*q)) for q in (*north_yards.WALLS, *south_yards.WALLS)]


def plane(name):
    """The outline of a quarter, and the height at places of it."""
    q = np.array(PLANES[name], float)
    if len(q) > 3:
        between = RBFInterpolator(np.array(here(*q[:, :2])) - [648000, 6860000], q[:, 2], kernel="linear")

        def at(x, y):
            xy = np.column_stack([np.ravel(x) - 648000, np.ravel(y) - 6860000])
            z = between(xy).reshape(np.shape(x))
            return z if np.ndim(x) else float(z)
        return QUARTERS[name], at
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


def outline(kind, o, u, a, b, c, d):
    """The ground plan of one of plan()'s."""
    return Point(np.array(o) + np.array(u) * (a + b) / 2 + np.array([-u[1], u[0]]) * (c + d) / 2).buffer((b - a) / 2, quad_segs=12) if kind in ("round", "tank") else lot(o, u, a, b, c, d)


def along(a, b):
    a, b = np.array(here(a, b))
    return a, (b - a) / np.hypot(*(b - a))


_plan = None


def everywhere(name):
    """The features of a layer around all quarters, whatever sources.look_at() was set to: a landmark sees 350 m around itself, and sheds were drawn over houses that it did not know."""
    old, found = sources.window, {}
    try:
        for q in QUARTERS.values():
            sources.look_at(q.bounds)
            found.update((p["cleabs"], (g, p)) for g, p in sources.layer(name))
    finally:
        sources.window = old
    return [found[k] for k in sorted(found)]


def plan():
    """[(kind, quarter, origin, direction, a, b, c, d, numbers)] of the sheds and cellars, and the sidings [LineString]."""
    global _plan
    if _plan:
        return _plan
    rng = np.random.default_rng(1984)
    lots, sidings, trees_ = [], [], []
    old = [(shapely.force_2d(shapely.geometry.shape(g)).buffer(0), p) for g, p in everywhere("batiment")]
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
    west(put, stores, sidings, trees_, rng)
    listed(put, sidings, trees_, rng)
    inside = {k: QUARTERS[k].buffer(-3) for k in YARDS}
    shut = shapely.union_all([outline(l[0], *l[2:8]).buffer(2.2) for l in lots]).union(kept)
    tracks = []
    for l in sidings:
        for g in shapely.get_parts(l.intersection(shapely.union_all(list(inside.values()))).difference(shut).difference(shapely.union_all([m.buffer(3.0) for m in main]))):
            if g.length > 40:
                tracks.append(g)
    _plan = lots, tracks, np.array(trees_)
    return _plan


# The halls of Javel stood in rows across the quay. What was left of them in 1984 lay north of this line.
ROW = np.array([.86, -.51]) / np.hypot(.86, .51)
STANDING = Polygon(here((-5424, 1492), (-5395, 1476), (-5320, 1432), (-5230, 1482), (-5120, 1552), (-5062, 1582), (-4988, 1632), (-4975, 1280), (-5240, 1160), (-5460, 1470)))


def bays(region, longest, alley, widths):
    """Places for halls in rows that fill a region: from a to b along ROW, from c to d to its left, seen from here((-5250, 1200))."""
    o = here((-5250, 1200))[0]
    t = (shapely.get_coordinates(region) - o) @ [-ROW[1], ROW[0]]
    d, k = float(t.max()) - 1, 0
    while d > t.min():
        wide = widths[k % len(widths)]
        s = np.arange(-300, 700, 2.0)
        fits = [region.contains(lot(o, ROW, a, a + 2, d - wide, d)) for a in s]
        edges = np.flatnonzero(np.diff([False, *fits, False]))
        for i, j in edges.reshape(-1, 2):
            long = 2.0 * (j - i)
            n = max(int(math.ceil(long / (longest + alley))), 1)
            if long > 22:
                for h in range(n):
                    yield s[i] + h * (long + alley) / n, s[i] + h * (long + alley) / n + (long + alley) / n - alley, d - wide, d
        d, k = d - wide - alley, k + 1


def west(put, stores, sidings, trees_, rng):
    """The works of Javel, the goods station and the navy."""
    o = here((-5250, 1200))[0]
    # Offices and workshops along the streets first, then the halls behind them.
    stores("javel", ((-5226, 1190), (-5155, 1229), (-5030, 1300)), 2, 16)
    stores("javel", ((-5030, 1300), (-5021, 1354), (-5008, 1468), (-5002, 1527), (-4992, 1605)), 2, 15)
    for a, b, c, d in bays(QUARTERS["javel"].buffer(-19).intersection(STANDING), 84, 9, (48, 36, 60)):
        if rng.random() < .9:
            put("works", "javel", o, ROW, a, b, c, d)
    for a, b, c, d in bays(QUARTERS["javel_east"].buffer(-3), 60, 7, (36, 24, 48)):
        put("works", "javel_east", o, ROW, a, b, c, d, room=2)
    # The goods station: the great shed between the tracks, and a row of them along Rue Leblanc.
    p, u = along((-5425, 1598), (-5240, 1780))
    for a, b in ((14, 98), (104, 188)):
        put("shed", "javel_yard", p, u, a, b, -34, -8)
    for a, b in ((30, 98), (108, 168), (178, 226)):
        put("shed", "javel_yard", p, u, a, b, 11, 20, room=2)
    curve = LineString(here((-5096, 1879), (-5160, 1853), (-5200, 1834), (-5300, 1791), (-5376, 1757), (-5420, 1724), (-5450, 1680), (-5468, 1636), (-5474, 1590), (-5471, 1565)))
    for k in range(5):
        sidings.append(curve.offset_curve(-5.0 * k) if k else curve)
    for t in (0.0, 5.5):
        sidings.append(LineString([p + u * s + np.array([-u[1], u[0]]) * t for s in (-10, 262)]))
    # The navy: long halls beside the boulevard, a round one for tests, offices and quarters.
    for kind, a, b, c, d, *floors in (("works", (-5457, 1916), (-5300, 1962), 0, -24), ("works", (-5262, 1922), (-5112, 1978), 0, -24), ("works", (-5162, 2018), (-5102, 2038), 0, -36), ("works", (-5090, 2036), (-5047, 2051), 0, -38),
            ("store", (-5327, 1984), (-5262, 2009), 0, -13, 2), ("store", (-5332, 2006), (-5267, 2031), 0, -13, 2), ("store", (-5520, 1925), (-5484, 1939), 0, -12, 2), ("store", (-5520, 1946), (-5484, 1960), 0, -12, 2),
            ("store", (-5463, 1948), (-5407, 1966), 0, -13, 3), ("store", (-5462, 1990), (-5410, 2008), 0, -14, 2), ("store", (-5088, 1990), (-5046, 2005), 0, -13, 3), ("store", (-5016, 2034), (-5041, 2110), 0, -13, 4),
            ("store", (-5180, 2070), (-5110, 2092), 0, -13, 3)):
        p, u = along(a, b)
        l = math.dist(a, b)
        put(kind, "navy", p, u, 0, l, d, c, room=1, **(dict(floors=floors[0], brick=False) if floors else {}))
    # The depot of Auteuil beside its tracks.
    p, u = along((-6283, 500), (-6322, 587))
    put("works", "auteuil_station", p, u, 0, 92, -17, 0, room=1)
    p, u = along((-6226, 455), (-6262, 482))
    put("shed", "auteuil_station", p, u, 0, 40, -10, 0, room=1)
    sidings += [LineString(here(*q)) for q in (((-6232, 492), (-6262, 540), (-6297, 592)), ((-6246, 494), (-6281, 547), (-6313, 594)))]
    put("round", "navy", here((-5214, 2014))[0], (1.0, 0.0), -35, 35, -35, 35)
    # Birches and willows on the waste ground.
    ground = shapely.union_all([g for g in waste() if QUARTERS["javel"].contains(g.representative_point())])
    x0, y0, x1, y1 = ground.bounds
    for x, y, r in np.column_stack([rng.uniform(x0, x1, 900), rng.uniform(y0, y1, 900), rng.random(900)]):
        if ground.contains(Point(x, y)) and r < (.75 if THICKET.contains(Point(x, y)) else .12):
            trees_.append((x, y, float(rng.uniform(5, 10))))


def listed(put, sidings, trees_, rng):
    """The yards and works of north_yards.py, south_yards.py and west_yards.py."""
    lots = north_yards.LOTS | south_yards.LOTS | west_yards.LOTS
    for quarter, those in lots.items():
        for kind, x, z, *more in those:
            if kind == "tank":
                w = more[0] / 2
                put(kind, quarter, here((x, z))[0], (1.0, 0.0), -w, w, -w, w, free=False)
                continue
            p, u = along((x, z), more[:2])
            put(kind, quarter, p, u, 0, math.dist((x, z), more[:2]), -more[2] / 2, more[2] / 2, free=False,
                **(dict(floors=more[3], brick=bool(rng.random() < .5)) if kind == "store" else {}))
    for lines in (*north_yards.TRACKS.values(), *south_yards.TRACKS.values()):
        for line, away in lines:
            # Its corners rounded off.
            l = LineString(here(*line))
            c = shapely.get_coordinates(l.interpolate(np.linspace(0, l.length, int(l.length / 4) + 2)))
            for _ in range(60):
                c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
            sidings += [g for k in away for g in shapely.get_parts(LineString(c).offset_curve(k) if k else LineString(c))]
    # Young trees between the pavilions of the hospital and the barracks of the fort, and what has come up by itself at la Villette and at Ivry.
    for quarter, share, low, high in (("claude_bernard", .5, 8, 15), ("villette_north", .1, 4, 10), ("villette_south", .1, 4, 10), ("fort_issy", .15, 7, 13), ("cormailles", .12, 3, 9), ("ivry_port", .06, 3, 7)):
        ground = QUARTERS[quarter].buffer(-4)
        if quarter in lots:
            ground = ground.difference(shapely.union_all([LineString(here(q[1:3], q[3:5])).buffer(q[5] / 2 + 3.5, cap_style="square") for q in lots[quarter] if q[0] != "tank"]))
        else:
            ground = ground.difference(BUILT)
        x0, y0, x1, y1 = ground.bounds
        n = int((x1 - x0) * (y1 - y0) / 150)
        q = np.column_stack([rng.uniform(x0, x1, n), rng.uniform(y0, y1, n), rng.random(n)])
        kept = np.zeros((0, 2))
        for x, y, r in q[shapely.contains_xy(ground, q[:, 0], q[:, 1]) & (q[:, 2] < share)]:
            if not len(kept) or np.hypot(*(kept - [x, y]).T).min() > 5:
                kept = np.vstack([kept, [x, y]])
                trees_.append((x, y, float(rng.uniform(low, high))))


# The museum of la Villette with its forecourts, the hall for concerts and the hall of 1867.
BUILT = shapely.union_all([Polygon(here(*q)) for q in (((2968, -4524), (3196, -4704), (3284, -4602), (3200, -4530), (3196, -4400), (3150, -4400), (3055, -4418)),
    ((3438, -4404), (3518, -4466), (3584, -4390), (3508, -4326)), ((3208, -4106), (3302, -4172), (3432, -3990), (3432, -3900), (3200, -3900)), ((3338, -4604), (3444, -4672), (3494, -4614), (3394, -4532)))])
THICKET = Polygon(here((-5150, 1760), (-5125, 1685), (-5095, 1690), (-5085, 1760), (-5050, 1800), (-5040, 1835), (-5100, 1840)))
_waste = None


# Before the great hall of la Villette no grass grows: too many people walk there. Without it the green ended in a line 500 m long, as straight as a ruler.
WORN = Polygon(here((3080, -4000), (3100, -4034), (3121, -4046), (3150, -4043), (3178, -4058), (3209, -4090), (3236, -4096), (3262, -4060), (3300, -4030), (3392, -4022), (3420, -4047), (3452, -4041),
    (3480, -4019), (3517, -4016), (3549, -4038), (3571, -4073), (3602, -4089), (3645, -4084), (3645, -4000)))


def waste():
    """The waste ground of Javel where grass has come up. Between it lie the floors of the halls that are gone. And that of la Villette and Ivry."""
    global _waste
    if _waste is None:
        o = here((-5250, 1200))[0]
        open_ = QUARTERS["javel"].difference(STANDING.buffer(6))
        floors = [lot(o, ROW, *q) for k, q in enumerate(bays(open_.buffer(-10), 90, 14, (48, 60, 36))) if k % 5 != 2]
        left = open_.buffer(-6).difference(shapely.union_all(floors).difference(THICKET)).buffer(-2).buffer(2)
        _waste = [g.simplify(.2) for g in shapely.get_parts(left) if g.area > 400]
        for k in ("villette_north", "villette_south", "cormailles", "ivry_port"):
            _waste += [g for g in shapely.get_parts(QUARTERS[k].buffer(-5).difference(shapely.union_all([BUILT, WORN]))) if g.area > 400]
        _waste += [LineString(here(a, b)).buffer(w) for a, b, w in south_yards.LAWNS]
    return _waste


ROWS = [((2913, 2470), (3043, 2323), (3066, 2343)), ((2866, 2451), (2944, 2366), (2966, 2387)), ((2947, 2363), (3010, 2293), (3033, 2314)),
    ((2985, 2432), (3070, 2338), (3084, 2351)), ((3049, 2403), (3147, 2323), (3164, 2345)), ((3100, 2416), (3174, 2356), (3192, 2378)), ((3122, 2454), (3201, 2389), (3219, 2411))]
OLD_ROWS = shapely.union_all([Polygon(here(*q, (q[0][0] + q[2][0] - q[1][0], q[0][1] + q[2][1] - q[1][1]))) for q in ROWS])


def rails():
    """The main tracks in these places, which today lie below the slab: [(LineString, how many)]."""
    zone = shapely.union_all([QUARTERS[k] for k in OVER_THE_TRACKS])
    out = []
    for g, p in everywhere("troncon_de_voie_ferree"):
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
        rows.setdefault((quarter, kind if kind == "cellar" else len(rows)), []).append(outline(kind, o, u, a, b, c, d))
    out = []
    for (quarter, _), lots in rows.items():
        for g in shapely.get_parts(shapely.union_all([g.buffer(.02, join_style="mitre") for g in lots])):
            out.append((g.buffer(-.02, join_style="mitre").simplify(.1), dict(cleabs="FORMER_" + quarter, nature="Industriel, agricole ou commercial", usage_1="Industriel", construction_legere=False, date_d_apparition="1900-01-01",
                altitude_minimale_sol=None, altitude_minimale_toit=None, materiaux_de_la_toiture="10", hauteur=6.0, nombre_d_etages=1)))
    # An ordinary house, but for its height.
    middle, ends, wide, high, floors = south_yards.INSEE
    wings = shapely.union_all([LineString(here(middle, q)).buffer(wide / 2, cap_style="flat") for q in ends] + [Point(here(middle)[0]).buffer(wide * .56)])
    out.append((shapely.set_precision(wings.simplify(.1), .01), dict(cleabs="INSEE", nature="Indifférenciée", usage_1="Commercial et services", construction_legere=False, date_d_apparition="1974-01-01",
        altitude_minimale_sol=None, altitude_minimale_toit=None, materiaux_de_la_toiture="40", hauteur=float(high), nombre_d_etages=floors)))
    return out


# --- The models -----------------------------------------------------------------------------------

PLACES = {"yard_" + k: k for k in OVER_THE_TRACKS} | {k: k for k in ("petit_bercy", "grand_bercy", "rapee", *WEST, *north_yards.LOTS, *south_yards.LOTS, *west_yards.LOTS)}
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


def works(m, at, x, y, u, w, l, k):
    """A hall of the car works: roofs side by side with bands of glass, and tall iron windows between brick piers. x, y: the middle of one end; u: its direction."""
    n, r = np.array([-u[0], -u[1], 0.0]), np.array([-u[1], u[0], 0.0])
    o = np.array([x, y, at(x, y)])
    high, count = (7.4, 8.6, 6.8)[k % 3], max(int(round(w / 12)), 1)
    finish = BRICK if k % 4 else STONE
    gables(m, o, r, n, w, l, high, count, w / count * .26, finish, LEAD if k % 3 else TILE)
    for e in (-1, 1):
        W = Frame(o + r * e * w / 2 - n * l / 2, r * e)
        step = l / max(int(round(l / 6.2)), 1)
        c = np.arange(-l / 2 + step / 2, l / 2, step)
        gate = (k * 5 + 2) % len(c)
        holes = [box(s - 2.0, 0, s + 2.0, 4.6) if i == gate else box(s - 2.3, 1.7, s + 2.3, high - 1.1) for i, s in enumerate(c)]
        first = len(m.f)
        wall(m, W, 0, box(-l / 2, -1.5, l / 2, high), holes, .3)
        for i in range(first, len(m.f)):
            m.f[i][:] = finish
        for i, q in enumerate(holes):
            m.relief(W, q, -.3, -.25, SMOKE if i == gate else DARK if (i * 7 + k) % 9 == 0 else GLASS, sides=False)
            if i != gate:
                for y0 in (1.7 + (high - 2.8) / 3, 1.7 + (high - 2.8) * 2 / 3):
                    m.block(W, c[i] - 2.3, c[i] + 2.3, y0 - .05, y0 + .05, -.25, -.12, IRON)
                for s in (-.8, .8):
                    m.block(W, c[i] + s - .05, c[i] + s + .05, 1.7, high - 1.1, -.25, -.12, IRON)
        for s in np.append(c - step / 2, l / 2):
            s = min(max(s, -l / 2 + .35), l / 2 - .35)
            m.block(W, s - .35, s + .35, -1.5, high - .2, 0, .22, finish)


def rotunda(m, at, x, y, r):
    """The round hall of the navy, with a flat cone of a roof and a lantern on it."""
    o, high, n = np.array([x, y, at(x, y)]), 13.0, 48
    turn = np.radians(np.arange(n + 1) * 360 / n)
    ring = lambda r, z: o + np.column_stack([np.cos(turn) * r, np.sin(turn) * r, np.full(n + 1, z)])
    half = r * math.tan(math.pi / n)
    for k in range(n):
        a = (turn[k] + turn[k + 1]) / 2
        F = Frame(o + np.array([math.cos(a), math.sin(a), 0]) * r * math.cos(math.pi / n), np.array([math.cos(a), math.sin(a), 0]))
        window = box(-half + .7, 7.6, half - .7, 11.6)
        door = [box(-1.7, 0, 1.7, 4.4)] if k % 12 == 0 else []
        first = len(m.f)
        wall(m, F, 0, box(-half, -1.5, half, high), [window, *door], .3)
        for i in range(first, len(m.f)):
            m.f[i][:] = STONE
        m.relief(F, window, -.3, -.25, GLASS, sides=False)
        for q in door:
            m.relief(F, q, -.3, -.25, SMOKE, sides=False)
        m.block(F, -half, -half + .5, -1.5, high, 0, .3, STONE)
        m.block(F, -half, half, high - .5, high + .3, 0, .5, STONE)
    for (r0, z0), (r1, z1), finish in (((r + .5, high + .3), (6.0, 19.5), LEAD), ((6.0, 19.5), (6.0, 21.8), GLASS), ((6.6, 21.8), (.05, 23.6), LEAD)):
        a, b = ring(r0, z0), ring(r1, z1)
        for k in range(n):
            quad(m, [a[k], a[k + 1], b[k + 1], b[k]], finish, UP if r0 != r1 else np.array([math.cos(turn[k]), math.sin(turn[k]), 0]))


def depot(m, at, x, y, u, w, l):
    """A warehouse of concrete with a flat roof: gates and a ramp for lorries below, bands of windows above. x, y: the middle of one end; u: its direction."""
    n, r = np.array([-u[0], -u[1], 0.0]), np.array([-u[1], u[0], 0.0])
    o = np.array([x, y, at(x, y)])
    high = 15.4
    for e, start, wide, way in ((1, o, w, n), (-1, o - n * l, w, -n), (1, o - n * l / 2 + r * w / 2, l, r), (-1, o - n * l / 2 - r * w / 2, l, -r)):
        # The ground falls away along it.
        F = Frame(start, way)
        count = max(int(round(wide / 8.6)), 1)
        step = wide / count
        c = -wide / 2 + step / 2 + step * np.arange(count)
        bands = [box(-wide / 2 + 1.2, y0, wide / 2 - 1.2, y0 + 1.5) for y0 in (7.1, 11.7)]
        gates = [box(s - 2.0, 1.1, s + 2.0, 4.7) for s in c]
        first = len(m.f)
        wall(m, F, 0, box(-wide / 2, -2.5, wide / 2, high), bands + gates, .3)
        for i in range(first, len(m.f)):
            m.f[i][:] = STONE
        for q in bands:
            m.relief(F, q, -.3, -.25, GLASS, sides=False)
        for i, q in enumerate(gates):
            m.relief(F, q, -.3, -.25, (SMOKE, LEAD, DARK, LEAD, SMOKE)[i * 3 % 5], sides=False)
        for s in np.append(c - step / 2, wide / 2):
            s = min(max(s, -wide / 2 + .3), wide / 2 - .3)
            m.block(F, s - .3, s + .3, -2.5, high - .9, 0, .35, STONE)
        m.block(F, -wide / 2, wide / 2, high - .9, high, 0, .5, STONE)
        m.block(F, -wide / 2, wide / 2, -2.5, 1.05, 0, 1.6, STONE)
        for y0, y1, z0, z1, to in ((5.0, 5.35, 3.4, 0, 1), (4.92, 5.27, 3.4, 0, -1)):
            quad(m, [F.at([-wide / 2, y0], z0), F.at([wide / 2, y0], z0), F.at([wide / 2, y1], z1), F.at([-wide / 2, y1], z1)], LEAD if to > 0 else SMOKE, UP * to)
    top = [o + r * e * w / 2 - n * s + UP * (high - .4) for e, s in ((-1, 0), (1, 0), (1, l), (-1, l))]
    quad(m, top, SMOKE)
    for s in np.arange(24, l - 20, 46):
        # What stands on the roof: the heads of stairs and lifts.
        for e in (-1, 1):
            for way in (n, -n, r, -r):
                m.relief(Frame(o - n * s + r * e * w * .22 + UP * (high - .4) + way * 3, way), box(-3, 0, 3, 3.2), -.1, 0, STONE, sides=False)
            c = o - n * s + r * e * w * .22 + UP * (high + 2.8)
            quad(m, [c - r * 3 - n * 3, c + r * 3 - n * 3, c + r * 3 + n * 3, c - r * 3 + n * 3], SMOKE)


def tank(m, at, x, y, r):
    """A tank for oil, of sheet iron: rings of plates, a flat cone for a roof and stairs around it."""
    o, high, n = np.array([x, y, at(x, y)]), 7.0 + r * .35, max(int(r * 2.2), 24)
    turn = np.radians(np.arange(n + 1) * 360 / n)
    ring = lambda q, z: o + np.column_stack([np.cos(turn) * q, np.sin(turn) * q, np.full(n + 1, z)])
    seams = np.append(np.arange(0, high - 1, 2.4), high)
    for i, (z0, z1) in enumerate(zip(np.append(-1.5, seams[1:-1]), seams[1:])):
        a, b = ring(r - .03 * (i % 2), z0), ring(r - .03 * (i % 2), z1)
        for k in range(n):
            quad(m, [a[k], a[k + 1], b[k + 1], b[k]], STONE, np.array([math.cos(turn[k]), math.sin(turn[k]), 0]))
    a, b = ring(r + .15, high), ring(.05, high + r * .09)
    for k in range(n):
        quad(m, [a[k], a[k + 1], b[k + 1], b[k]], LEAD)
    steps, z = 26, 0.0
    for k in range(steps):
        s = math.radians(20 + k * high / steps * 1.3 * 57.3 / r)
        way = np.array([math.cos(s), math.sin(s), 0.0])
        z = high * (k + 1) / steps
        F = Frame(o + way * r, way)
        m.block(F, -.34, .34, z - .06, z, 0, .8, IRON)
        m.block(F, -.03, .03, z, z + 1.0, .74, .8, IRON)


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
    plans = [outline(l[0], *l[2:8]) for l in mine]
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
        elif kind == "tank":
            tank(m, at, *(o + u * (a + b) / 2 + v * (c + d) / 2), (b - a) / 2)
        elif kind == "round":
            rotunda(m, at, *(o + u * (a + b) / 2 + v * (c + d) / 2), (b - a) / 2)
        else:
            x, y = o + u * a + v * (c + d) / 2
            if kind == "works":
                works(m, at, x, y, u, d - c, b - a, k)
            elif kind == "depot":
                depot(m, at, x, y, u, d - c, b - a)
            else:
                shed(m, at, x, y, u, d - c, b - a, k, kind == "hall")
    if quarter == "tolbiac":
        bridge(m, at)
    out = shapely.union_all([g.buffer(.02, join_style="mitre") for g in plans]).buffer(-.02, join_style="mitre")
    gone_ = [i for i, (g, *_) in enumerate(homes_) if g.intersection(out).area > .5 * g.area]
    return np.concatenate(m.p), np.concatenate(m.n), np.concatenate(m.f), out, gone_
