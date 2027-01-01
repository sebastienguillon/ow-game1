"""Streets that go on below another one, as in 1984, where a painted arch closed them until 2027-01-01: for outer_towns.py, which hands them to passages.py (`Underpass`).

Each place is a line of `PLACES`: the width of its sidewalks (m), the streets of the register one after the other with the width of their roadway, and both openings. An opening is the middle line of the wall above it, 0.8 m thick, with the open street on its left.
Everything between the two lies under the street above, as far out to the sides as `extra` says. All the rest follows from that: shape, floor, ceiling.

The register has the part below as level -1 (`ON_TOP` brings it back). Heights come from the scan, which is right in all these ramps: `SURE` keeps terrain.py from taking them for building sites.
Still closed: the tunnel at the Porte de Pantin (480 m, below the ring road and right over line 5 of the metro), the garages under the slab of La Défense, and the A6b, which leaves the map below the ground.

Places as in the game: x to the east, z to the south (m).
"""
import numpy as np
import shapely
from shapely import ops
from shapely.geometry import LineString, Polygon

import west

here = west.here
# name: (width of the sidewalks, ((street, width, line), ...), first opening, last opening, how much wider the street above is on both sides)
PLACES = {
    # Rue Pascal below Boulevard de Port-Royal.
    "pascal": (1.6, (
        (201962, 5.0, ((235.3, 1871.6), (229.1, 1890.1), (221.8, 1913.0))),
        (201966, 5.0, ((210.0, 1951.9), (216.5, 1929.7), (221.8, 1913.0))),
        (201959, 5.0, ((210.0, 1951.9), (202.0, 1977.0), (180.1, 2043.5), (177.7, 2053.5))),
    ), ((213.5, 1912.1), (230.0, 1914.8)), ((217.5, 1953.4), (201.0, 1951.0)), 3.0),
    # Rue Broca, beside it.
    "broca": (1.2, (
        (201961, 4.5, ((84.9, 1888.6), (86.2, 1884.3), (86.5, 1883.6), (95.9, 1864.1), (109.2, 1845.9))),
        (201964, 4.5, ((80.1, 1904.1), (84.9, 1888.6))),
        (201965, 4.5, ((72.8, 1926.9), (80.1, 1904.1))),
        (201960, 4.5, ((72.8, 1926.9), (71.7, 1929.9), (66.8, 1946.6), (45.8, 2043.4))),
    ), ((77.0, 1886.8), (95.0, 1890.8)), ((80.0, 1928.5), (64.0, 1925.1)), 3.0),
    # Rue du Chevaleret below Rue de Tolbiac.
    "chevaleret": (1.6, (
        (204922, 5.0, ((2123.7, 2691.4), (2135.8, 2712.9), (2147.7, 2737.8))),
        (204920, 5.0, ((2147.7, 2737.8), (2160.5, 2762.8))),
        (229901734, 5.0, ((2160.5, 2762.8), (2181.4, 2804.4), (2189.2, 2820.2), (2198.2, 2840.1), (2202.7, 2849.8))),
    ), ((2143.3, 2744.7), (2153.7, 2736.8)), ((2164.3, 2753.8), (2153.7, 2763.0)), 3.0),
    # Rue de Rambouillet below the tracks of the Gare de Lyon, from Rue de Bercy. No survey has its openings: they are where the scan steps down.
    "rambouillet": (1.2, (
        (198483, 4.6, ((2431.8, 1251.6), (2435.4, 1249.2), (2462.9, 1234.0), (2482.8, 1223.0))),
        (198499, 4.6, ((2422.9, 1256.6), (2431.8, 1251.6))),
        (351733121, 4.6, ((2422.9, 1256.6), (2402.6, 1270.5))),
        (199313, 6.0, ((2402.6, 1270.5), (2258.5, 1365.7))),
        (199315, 6.5, ((2233.6, 1389.9), (2243.2, 1379.3), (2250.7, 1372.0), (2258.5, 1365.7))),
    ), ((2427.3, 1243.0), (2431.8, 1255.5)), ((2268.2, 1371.9), (2254.4, 1358.3)), 3.0),
    # Boulevard Exelmans below the Avenue de Versailles.
    "exelmans": (0.9, (
        (199773, 11.6, ((-6042.8, 1391.0), (-6052.2, 1384.6), (-6123.7, 1335.1), (-6151.2, 1315.9))),
        (200661, 11.6, ((-5918.7, 1477.8), (-6042.8, 1391.0))),
        (200671, 11.6, ((-5918.7, 1477.8), (-5843.8, 1530.3), (-5820.3, 1546.7), (-5798.7, 1561.5))),
    ), ((-6045.9, 1399.1), (-6036.6, 1385.5)), ((-5915.7, 1470.1), (-5925.5, 1484.0)), 3.0),
    # Quai André Citroën below a slip road of the ring road.
    "citroen": (0.4, (
        (202227, 3.6, ((-5614.9, 1690.2), (-5604.6, 1677.0), (-5586.4, 1655.8), (-5568.3, 1636.1), (-5564.3, 1631.0), (-5560.7, 1626.1), (-5546.2, 1603.0), (-5520.0, 1559.9), (-5511.1, 1545.5), (-5507.5, 1540.3), (-5504.5, 1537.2), (-5499.9, 1534.4))),
    ), ((-5586.7, 1659.3), (-5585.7, 1652.0)), ((-5571.0, 1635.7), (-5571.9, 1643.3)), 3.0),
    # Quai d'Issy below the next one.
    "issy": (0.4, (
        (2276050880, 3.6, ((-5727.6, 1923.8), (-5714.5, 1901.7), (-5698.7, 1876.5), (-5691.2, 1863.5), (-5683.5, 1849.3), (-5677.6, 1837.1), (-5667.4, 1814.9), (-5658.8, 1796.8), (-5654.3, 1787.0), (-5652.4, 1782.1), (-5651.1, 1777.7), (-5649.3, 1770.6), (-5642.9, 1749.9), (-5640.8, 1742.7), (-5637.3, 1732.7), (-5634.1, 1724.3), (-5627.7, 1710.8), (-5623.7, 1704.0), (-5614.9, 1690.2))),
    ), ((-5643.6, 1743.3), (-5637.1, 1736.9)), ((-5643.6, 1761.4), (-5650.7, 1768.3)), 3.0),
    # The quay of Levallois below the junction at the Pont de Levallois, both roadways in one cutting.
    "levallois": (0.7, (
        (518254, 6.0, ((-4650.7, -5121.3), (-4685.4, -5099.0), (-4702.8, -5088.2), (-4717.9, -5079.2), (-4742.3, -5066.1), (-4786.8, -5043.9), (-4832.1, -5020.9))),
        (518281, 6.0, ((-4832.1, -5020.9), (-4843.3, -5015.0), (-4847.2, -5013.1), (-4864.6, -5004.2), (-4883.1, -4994.7), (-4892.0, -4990.4), (-4896.7, -4988.0), (-4907.2, -4983.3))),
        (518329, 6.0, ((-4907.2, -4983.3), (-4931.4, -4969.9), (-4991.5, -4933.6), (-5000.7, -4928.3), (-5011.0, -4923.0), (-5073.7, -4890.9), (-5082.8, -4888.4))),
        (518268, 6.0, ((-4828.2, -5014.0), (-4753.7, -5051.7), (-4739.3, -5059.1), (-4718.1, -5069.4), (-4698.6, -5077.7), (-4679.7, -5085.9), (-4662.8, -5093.8), (-4651.8, -5097.2))),
        (518282, 6.0, ((-4903.3, -4976.5), (-4828.2, -5014.0))),
        (518305, 6.0, ((-4903.3, -4976.5), (-4925.4, -4964.2), (-4946.9, -4951.6), (-5006.7, -4915.4), (-5051.9, -4884.7), (-5060.9, -4878.7))),
    ), ((-4836.1, -5023.5), (-4829.6, -5008.7)), ((-4898.9, -4974.3), (-4908.1, -4987.4)), 3.0),
    # The quay at the Pont de Courbevoie, a passage for each roadway.
    "courbevoie": (0.4, (
        (519426, 6.2, ((-5885.6, -4786.7), (-5806.3, -4826.9), (-5779.2, -4840.2), (-5772.0, -4843.7))),
        (519487, 6.2, ((-5969.1, -4733.8), (-5949.1, -4748.9), (-5937.8, -4756.3), (-5928.1, -4762.4), (-5916.4, -4769.2), (-5885.6, -4786.7))),
        (519496, 6.2, ((-5969.1, -4733.8), (-5981.4, -4724.1), (-6005.3, -4702.9), (-6020.8, -4688.9), (-6031.2, -4678.4), (-6040.0, -4669.7), (-6054.5, -4653.3), (-6064.7, -4641.1), (-6072.8, -4630.8), (-6095.1, -4601.1), (-6104.0, -4592.4))),
    ), ((-5889.7, -4789.2), (-5885.9, -4782.0)), ((-5965.4, -4731.5), (-5970.4, -4737.9)), 3.0),
    # and the one on the river's side.
    "courbevoie_river": (0.4, (
        (519493, 6.2, ((-5776.0, -4822.2), (-5805.2, -4805.7), (-5825.5, -4794.8), (-5892.8, -4760.9))),
        (519485, 6.2, ((-5892.8, -4760.9), (-5918.0, -4746.5), (-5934.6, -4735.5), (-5944.5, -4728.3))),
        (519501, 6.2, ((-5944.5, -4728.3), (-5958.8, -4717.2), (-5992.7, -4688.7), (-6041.2, -4641.3), (-6077.2, -4603.2), (-6105.2, -4570.9))),
    ), ((-5896.9, -4763.5), (-5893.1, -4756.1)), ((-5940.8, -4726.0), (-5945.8, -4732.4)), 3.0),
    # Boulevard Bourdon and Boulevard du Général Leclerc at Neuilly.
    "bourdon": (0.3, (
        (519405, 5.8, ((-5497.4, -4562.4), (-5522.0, -4541.9), (-5547.7, -4522.4), (-5675.0, -4430.0))),
        (520624, 5.8, ((-5675.0, -4430.0), (-5705.4, -4406.4), (-5734.4, -4384.0))),
        (520646, 5.8, ((-5734.4, -4384.0), (-5747.2, -4373.5), (-5838.3, -4300.0), (-5901.1, -4252.0), (-5916.0, -4239.9))),
        (519404, 5.8, ((-5670.2, -4423.0), (-5603.0, -4471.3), (-5569.4, -4496.0), (-5542.1, -4515.3), (-5516.8, -4534.1), (-5506.8, -4541.8), (-5491.7, -4554.6), (-5484.5, -4559.5))),
        (520623, 5.8, ((-5670.2, -4423.0), (-5691.3, -4407.8), (-5700.9, -4400.1), (-5721.6, -4383.8), (-5729.1, -4377.6))),
        (520643, 5.8, ((-5908.5, -4234.9), (-5896.4, -4245.7), (-5833.8, -4292.6), (-5802.5, -4317.7), (-5738.6, -4369.7), (-5729.1, -4377.6))),
    ), ((-5679.5, -4431.8), (-5669.4, -4418.5)), ((-5725.2, -4375.5), (-5736.3, -4387.7)), 3.0),
    # Rue des Pommiers at Les Lilas below Rue Jules Auffret.
    "pommiers": (1.6, (
        (2769885, 5.0, ((4752.5, -3378.9), (4791.6, -3394.1), (4803.8, -3399.6), (4813.9, -3402.7))),
        (2769883, 5.0, ((4813.9, -3402.7), (4815.9, -3403.3), (4825.7, -3405.1))),
    ), ((4798.3, -3391.8), (4794.9, -3402.2)), ((4809.4, -3407.0), (4812.8, -3396.6)), 3.0),
    # The quay at the end of the Pont de Neuilly.
    "neuilly": (0.8, (
        (521836, 7.0, ((-6782.9, -3754.8), (-6775.3, -3763.3), (-6757.7, -3782.6), (-6731.8, -3810.1), (-6730.8, -3814.0))),
        (521841, 7.0, ((-6812.6, -3712.5), (-6809.5, -3717.6), (-6800.7, -3731.2), (-6794.9, -3739.7), (-6790.9, -3745.1), (-6782.9, -3754.8))),
        (521876, 7.0, ((-6827.3, -3679.0), (-6825.3, -3686.1), (-6821.5, -3694.8), (-6817.4, -3703.3), (-6812.6, -3712.5))),
        (521869, 7.0, ((-6854.9, -3610.6), (-6851.9, -3612.5), (-6846.4, -3622.3), (-6843.4, -3628.5), (-6839.9, -3637.6), (-6832.2, -3661.5), (-6827.3, -3679.0))),
    ), ((-6787.0, -3759.0), (-6778.6, -3751.0)), ((-6824.5, -3676.0), (-6845.0, -3682.6)), 8.0),
    # Boulevard Pershing below the Porte Maillot to Boulevard Thierry de Martel, two roadways.
    "maillot": (0.4, (
        (2004410885, 5.3, ((-4517.1, -2980.2), (-4523.3, -2966.9), (-4529.8, -2956.9), (-4554.3, -2927.6), (-4576.3, -2902.4), (-4600.8, -2874.2), (-4622.3, -2849.2), (-4637.5, -2832.1))),
        (2004410746, 5.3, ((-4731.6, -2685.7), (-4713.5, -2720.0), (-4713.4, -2720.4), (-4686.9, -2770.6), (-4681.3, -2780.0), (-4676.2, -2787.2), (-4661.2, -2806.7), (-4637.5, -2832.1))),
        (2004410747, 5.3, ((-4731.6, -2685.7), (-4811.9, -2527.1))),
        (2004410745, 5.3, ((-4901.5, -2347.6), (-4901.1, -2352.5), (-4899.3, -2359.0), (-4891.0, -2375.3), (-4873.8, -2408.3), (-4859.9, -2434.5), (-4844.9, -2462.8), (-4827.0, -2498.0), (-4811.9, -2527.1))),
        (182122, 5.3, ((-4503.9, -2972.6), (-4515.7, -2961.9), (-4525.7, -2951.8), (-4550.4, -2923.4), (-4572.4, -2898.2), (-4596.9, -2870.0), (-4618.1, -2844.9), (-4632.6, -2827.9))),
        (182752, 5.3, ((-4725.9, -2682.8), (-4708.5, -2715.8), (-4708.4, -2716.2), (-4681.9, -2766.4), (-4676.4, -2775.4), (-4671.0, -2783.3), (-4656.2, -2802.5), (-4632.6, -2827.9))),
        (183507, 5.3, ((-4725.9, -2682.8), (-4806.1, -2524.3))),
        (184278, 5.3, ((-4806.1, -2524.3), (-4819.6, -2499.0), (-4837.5, -2463.8), (-4852.5, -2435.5), (-4866.4, -2409.3), (-4880.7, -2382.1), (-4890.8, -2362.6), (-4893.4, -2355.6))),
    ), ((-4640.5, -2833.5), (-4631.1, -2825.2)), ((-4802.3, -2521.7), (-4815.0, -2528.4)), 3.0),
}
THROUGH = tuple(streets for _, streets, *_ in PLACES.values())
WALKS = {streets[0][0]: walks for walks, streets, *_ in PLACES.values()}              # by the first street of a row
ON_TOP = {name for streets in THROUGH for name, *_ in streets}


def _between(walks, streets, first, last, extra):
    """What carries the street above, from the outer face of one wall to that of the other."""
    wide = shapely.union_all([LineString(here(*line)).buffer(w / 2 + .3 + walks + extra, cap_style="flat") for _, w, line in streets]).buffer(1.5).buffer(-1.5)
    for a, b in (first, last):
        wall = LineString(here(a, b))
        outside = wall.parallel_offset(.4, "left")
        (x0, y0), (x1, y1) = outside.coords
        long = 30 / wall.length                                                 # 30 m to both sides and 70 m out
        x0, y0, x1, y1 = x0 - (x1 - x0) * long, y0 - (y1 - y0) * long, x1 + (x1 - x0) * long, y1 + (y1 - y0) * long
        dx, dy = (x1 - x0) / LineString([(x0, y0), (x1, y1)]).length * 70, (y1 - y0) / LineString([(x0, y0), (x1, y1)]).length * 70
        wide = wide.difference(Polygon([(x0, y0), (x1, y1), (x1 - dy, y1 + dx), (x0 - dy, y0 + dx)]))
    middle = LineString([LineString(here(*q)).centroid for q in (first, last)])
    return min(shapely.get_parts(wide), key=lambda g: g.distance(middle.centroid))


DECKS = {name: _between(*place) for name, place in PLACES.items()}
CARRIED = shapely.union_all(list(DECKS.values()))
ENDS = [LineString(here(*q)) for _, _, first, last, _ in PLACES.values() for q in (first, last)]
_line = {name: LineString(here(*line)) for streets in THROUGH for name, _, line in streets}


def _beside(name, a, b, off):
    """A wall along a ramp, from a to b (m along its line, from the end if negative), on its left (+) or its right."""
    l = _line[name]
    return ops.substring(l, a + l.length if a < 0 else a, b + l.length if b <= 0 else b).offset_curve(off, join_style="mitre")


# Around the cutting at Levallois, which was filled before, beside the ramp at Neuilly, where Rue de Rambouillet comes out on Rue de Bercy, and beside the mouth of a slip road at the Porte Maillot.
WALLS = ENDS + [_beside(518254, -106, 0, -5.0), _beside(518268, 0, 92, -4.9), _beside(518329, 0, 78, -5.0), _beside(518305, 0, 76, 4.9),
    LineString(here((2254.4, 1358.3), (2250.2, 1355.4), (2246.0, 1351.6), (2241.3, 1347.3))),
    LineString(here((-4816.2, -2540.0), (-4815.0, -2528.4))), _beside(521836, 33, 60, -4.8)]
# Beside the Quai André Citroën and the Quai d'Issy right before the end of the Pont du Garigliano, where the ground sloped from the street on top into the lane.
GARIGLIANO = ((-5605.5, 1681.5), (-5604.3, 1679.0), (-5602.0, 1675.6), (-5595.6, 1675.9)), ((-5620.5, 1702.4), (-5621.0, 1706.0), (-5620.6, 1710.0))
WALLS += [LineString(here(*q)) for q in GARIGLIANO]
# The ramp at Neuilly, which the scan has as a slope up to the street beside it. The streets on top where the scan of the ground guesses between them and the one below: the slab at the southern end of the Porte Maillot, and the slip road above the Quai André Citroën.
_ramp = ops.substring(_line[521836], 30, 62)
PLANES = [(_ramp.buffer(4.8, cap_style="flat"), lambda x, y: np.interp(shapely.line_locate_point(_line[521836], shapely.points(x, y)), (30, 40, 50, 62), (28.75, 28.95, 29.15, 29.25))),
    (Polygon(here((-4815.4, -2529.0), (-4802.5, -2522.2), (-4798.0, -2530.0), (-4804.0, -2534.0), (-4816.4, -2540.4))), lambda x, y: np.full(np.shape(x), 40.6)),
    (Polygon(here((-5587.0, 1655.5), (-5588.6, 1664.0), (-5576.0, 1664.0), (-5575.0, 1655.5))), lambda x, y: np.interp(6861800 - np.asarray(y, float), (1655, 1664), (40.3, 40.9)))]
PLANES += [(Polygon(here(*GARIGLIANO[i], *q)), lambda x, y, h=h: np.full(np.shape(x), h)) for i, h, q in ((0, 31.85, ((-5604.0, 1674.5), (-5609.5, 1676.5), (-5610.0, 1678.3))), (0, 41.8, ((-5595.6, 1684.0), (-5601.5, 1684.3))),
    (1, 31.85, ((-5625.0, 1711.0), (-5625.0, 1699.2))), (1, 41.65, ((-5622.5, 1716.0), (-5617.0, 1716.0), (-5617.0, 1704.8))))]
KEPT = ENDS + WALLS[-3:]                                                        # nobody opens these, though there is roadway on both sides
# The ramps of the suburbs, where no survey has their roadway, and the last metres of Rue de Rambouillet before its opening.
PAVING = [_line[name].buffer(w / 2, cap_style="flat") for place in ("levallois", "courbevoie", "courbevoie_river", "bourdon", "pommiers", "neuilly") for name, w, _ in PLACES[place][1]]
PAVING.append(LineString(here((2424.0, 1256.0), (2431.8, 1251.6), (2435.4, 1249.2), (2446.0, 1243.3))).buffer(2.3, cap_style="flat"))
PAVING = [g for q in PAVING for g in shapely.get_parts(q.difference(CARRIED.buffer(.4, join_style="mitre"))) if g.area > 1]
SCRUBBED = [PAVING[-1].buffer(.3)]
SURE = [(part, w / 2 + 2.0) for streets in THROUGH for name, w, _ in streets for part in shapely.get_parts(_line[name].difference(CARRIED)) if part.length > 1]
