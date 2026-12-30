"""The north and the east of the city as they were in 1984, from Courbevoie over Clichy, la Chapelle, la Villette, the Porte des Lilas and Montreuil to the Porte de Bercy. Tables
for ground.py, of the same kinds as those of west.py.

Places are written as in the game: x to the east, z to the south (m). What stood here is known from the map 1:25,000 of 1979 and the aerial photos of about
1968 at the IGN, which are only to look at.
"""
import numpy as np
import shapely
from shapely import ops
from shapely.geometry import LineString, Polygon, box

import west

here = west.here

# --- The ring road --------------------------------------------------------------------------------
# From the Porte de Clichy to the Porte de Bercy: no traffic on its slip roads here either.
OPEN = shapely.union_all([box(645500, 6865750, 656000, 6867500), box(655500, 6862000, 658000, 6867500), box(655700, 6858400, 658000, 6862000)])
DUG = Polygon()
BRIDGES = [(*here(a, b), w, *ends) for a, b, w, *ends in (
    ((-3245, -4220), (-3211, -4186), 50.8),                                       # Porte d'Asnieres
    ((4947, -1034.8), (5020, -964.7), 27.0, (78.2, 75.1)), ((4935, -1324.3), (5002, -1404.1), 25.5),     # the interchange of Bagnolet
    ((4985, -340.4), (5033, -338), 6.0),                                          # a footbridge at Rue Lucien Lambeau
    ((4972, 19), (5022, 19), 38.0), ((4985, 144), (5035, 144), 37.0),               # Porte de Montreuil
    ((5040, 612.5), (5102, 613.5), 20.0), ((4990, 890.3), (5071, 901.3), 109.0, (53.8, 53.8)), ((4962, 1198.5), (5016, 1207.3), 41.5))]      # Rue de Lagny, Cours de Vincennes, Avenue Courteline
# Where the scan falls to the rails below a street, or keeps the embankment above one: from, to, width, and the heights of the ends.
BRIDGES += [(*here(a, b), *more) for a, b, *more in (
    ((1039, -5056), (1043, -5098), 20.0, (45.2, 45.2)),                                                           # over a slip road west of the Porte de la Chapelle
    ((4797.5, -3428), (4805.5, -3396), 8.5, (75.3, 77.15)),                                                       # Rue Jules Auffret, over Rue des Pommiers
    ((5106.6, -1026.2), (5177.6, -1082.2), 9.6, (73.35, 72.9)),                                                           # below the terrace at Bagnolet
    ((-4892.4, -5021.1), (-4887.5, -5014.2), 12.0, (32.55, 32.2)),                                                      # the end of the Pont de Levallois
    ((-4829, -5007), (-4803, -5019.5), 7.0, (30.9, 30.1)), ((-4808, -2571), (-4785, -2571), 12.0, (40.0, 39.9)),          # beside the cuttings on the quay of Levallois and at the Porte Maillot
    ((3762, 2577), (3676, 2627.5), 33.0, (48.2, 46.0)), ((3757, 2517), (3783, 2544), 36.0, (49.2, 49.0)), ((3761, 2541), (3768, 2566), 10.0, (49.05, 48.55)),         # Boulevard Poniatowski and Rue de Charenton, over the tracks of the Gare de Lyon
    ((5506, 1109.5), (5545, 1139.5), 17.0),                                                                       # Avenue Foch at Saint-Mande, over the line to Vincennes
    ((3863.5, -4866), (3903, -4823.5), 23.0, (54.8, 56.6)), ((3903, -4823.5), (3942, -4781.6), 23.0, (56.6, 55.3)),       # Avenue Edouard Vaillant, over the yards of Pantin
    ((1852, -4800), (1853.4, -4747), 20.0, (51.4, 52.2)),                                                         # Rue d'Aubervilliers, over the Petite Ceinture
    ((4913, -1066), (4947, -1034.8), 24.0, (79.5, 78.2)), ((4924, -1311), (4942, -1332.4), 25.5, (86.8, 87.3)),   # the interchange of Bagnolet: the western ends of its bridges,
    ((4979.4, -1352.3), (5008.3, -1386.8), 10.0, (88.1, 89.0)),                                                   # and where the buses turn,
    ((5006, -991), (4991, -1037), 9.0, (75.7, 75.9)), ((4991, -1037), (4991, -1080), 9.0, (75.9, 74.1)),            # and a street above a slip road there
    ((-4352, -5561), (-4306.5, -5594), 40.0, (28.4, 28.5)), ((-4179, -5399.4), (-4131.4, -5432.5), 38.0, (29.5, 29.4)),   # the quays on both sides of the railway bridge of Asnieres
    ((4498, -4841), (4555, -4883.7), 34.0, (44.1, 43.9)), ((4555, -4883.7), (4605, -4920.6), 34.0, (43.9, 44.8)),        # Pantin, below the main line to the east
    ((4676, 639.3), (4711, 638.6), 14.0, (51.3, 52.1)), ((-3372, -4771), (-3348, -4787), 10.0, (30.0, 30.0)),            # Rue de Lagny, and the tunnel below the yard at Levallois
    ((4799.2, -3412.7), (4810.7, -3378.2), 14.6, (76.2, 78.2)))]                                                  # Rue Jules Auffret, over Rue des Pommiers
_walls = [
    ([(4537.0, -2692.8), (4543.8, -2696.9), (4550.7, -2701.0)], [(4543.8, -2696.9, 7.6, 106.2)]),        # and one at the Porte des Lilas
    ([(4574.1, -2655.3), (4566.8, -2652.0), (4559.5, -2648.8)], [(4566.8, -2652.0, 7.6, 108.8)]),
    ([(1824.4, -5112.8), (1824.7, -5122.3), (1825.2, -5138.9), (1825.5, -5148.4)], [(1824.7, -5122.3, 13.0, 38.1), (1825.2, -5138.9, 13.0, 38.1)]),
    ([(1945.5, -5145.1), (1945.0, -5135.6), (1944.8, -5119.1), (1944.1, -5104.6)], [(1945.0, -5135.6, 13.0, 38.7), (1944.8, -5119.1, 13.0, 38.4)]),
    ([(-4835.5, -5022.0), (-4834.3, -5019.8), (-4831.3, -5012.4), (-4830.4, -5010.6)], [(-4834.3, -5019.8, 6.8, 25.1), (-4831.3, -5012.4, 6.8, 25.1)]),
    ([(-4899.1, -4974.1), (-4901.1, -4977.7), (-4905.9, -4984.0), (-4906.9, -4985.8)], [(-4901.1, -4977.7, 6.8, 25.7), (-4905.9, -4984.0, 6.8, 25.7)]),
    ([(-5889.4, -4788.7), (-5887.8, -4785.6), (-5886.2, -4782.5)], [(-5887.8, -4785.6, 6.8, 29.1)]),
    ([(-5897.1, -4763.8), (-5895.0, -4759.8), (-5892.8, -4755.3)], [(-5895.0, -4759.8, 6.8, 28.7)]),
    ([(-5965.8, -4732.0), (-5967.9, -4734.7), (-5970.1, -4737.5)], [(-5967.9, -4734.7, 6.8, 29.0)]),
    ([(-5940.9, -4726.1), (-5943.3, -4729.2), (-5945.8, -4732.4)], [(-5943.3, -4729.2, 6.8, 28.4)]),
    ([(-5679.1, -4431.4), (-5677.0, -4428.5), (-5671.8, -4421.8), (-5669.8, -4419.0)], [(-5677.0, -4428.5, 6.8, 26.4), (-5671.8, -4421.8, 6.8, 26.3)]),
    ([(-5725.3, -4375.3), (-5727.9, -4378.6), (-5733.6, -4384.6), (-5734.6, -4385.8)], [(-5727.9, -4378.6, 6.8, 26.3), (-5733.6, -4384.6, 6.8, 26.4)]),
    ([(-3227.7, -4238.6), (-3217.8, -4228.7), (-3204.0, -4215.0), (-3197.0, -4208.0)], [(-3217.8, -4228.7, 13.0, 30.2), (-3204.0, -4215.0, 13.0, 30.3)]),
    ([(-3235.3, -4174.4), (-3241.3, -4180.4), (-3255.5, -4194.6), (-3264.3, -4203.4)], [(-3241.3, -4180.4, 13.0, 29.8), (-3255.5, -4194.6, 13.0, 29.9)]),
    ([(-3392.0, -4092.3), (-3387.8, -4087.8), (-3379.9, -4078.2), (-3366.2, -4063.4), (-3358.0, -4054.4), (-3354.4, -4050.5)], [(-3379.9, -4078.2, 13.0, 28.8), (-3366.2, -4063.4, 13.0, 28.6), (-3387.8, -4087.8, 5.6, 28.9), (-3358.0, -4054.4, 5.6, 28.7)]),
    ([(4772.2, -2157.2), (4793.2, -2168.8), (4808.0, -2177.7), (4815.9, -2182.1)], [(4793.2, -2168.8, 13.0, 112.2), (4808.0, -2177.7, 13.0, 112.0)]),
    ([(4958.2, -1897.6), (4948.1, -1894.6), (4930.8, -1889.7), (4921.6, -1887.0)], [(4948.1, -1894.6, 13.0, 101.9), (4930.8, -1889.7, 13.0, 101.4)]),
    ([(4942.5, -1353.1), (4954.4, -1367.2), (4970.4, -1386.3), (4976.2, -1393.2)], [(4954.4, -1367.2, 13.0, 81.5), (4970.4, -1386.3, 13.0, 82.3)]),
    ([(4975.6, -1352.8), (4969.8, -1345.9), (4953.5, -1326.5), (4947.7, -1319.6)], [(4969.8, -1345.9, 13.0, 80.8), (4953.5, -1326.5, 13.0, 80.2)]),
    ([(4951.0, -1043.8), (4957.8, -1037.8), (4975.0, -1022.6), (4981.7, -1016.6)], [(4957.8, -1037.8, 13.0, 71.3), (4975.0, -1022.6, 13.0, 70.7)]),
    ([(4985.4, -977.3), (4978.6, -983.3), (4961.4, -998.6), (4954.6, -1004.5)], [(4978.6, -983.3, 13.0, 69.4), (4961.4, -998.6, 13.0, 69.8)]),
    ([(4992.1, -343.0), (5009.1, -342.2), (5026.4, -341.3), (5035.4, -340.9)], [(5009.1, -342.2, 13.0, 59.8), (5026.4, -341.3, 13.0, 59.8)]),
    ([(5035.0, -334.9), (5026.0, -335.3), (5008.7, -336.2), (4990.8, -337.1)], [(5026.0, -335.3, 13.0, 59.8), (5008.7, -336.2, 13.0, 59.7)]),
    ([(4976.4, 0.2), (4986.4, 0.2), (5003.0, 0.2), (5010.6, 0.2), (5014.5, 1.6)], [(4986.4, 0.2, 13.0, 55.4), (5003.0, 0.2, 13.0, 55.4)]),
    ([(5015.1, 38.0), (5005.1, 38.0), (4988.4, 38.0), (4976.9, 38.0)], [(5005.1, 38.0, 13.0, 55.2), (4988.4, 38.0, 13.0, 55.2)]),
    ([(4980.1, 125.5), (5001.1, 125.5), (5019.1, 125.5), (5027.1, 125.5)], [(5001.1, 125.5, 13.0, 54.3), (5019.1, 125.5, 13.0, 54.0)]),
    ([(5046.6, 162.5), (5028.6, 162.5), (5010.3, 162.5), (5000.8, 162.5)], [(5028.6, 162.5, 13.0, 53.6), (5010.3, 162.5, 13.0, 53.7)]),
    ([(5052.1, 602.7), (5066.6, 602.9), (5083.4, 603.2), (5102.9, 603.5)], [(5066.6, 602.9, 13.0, 46.1), (5083.4, 603.2, 13.0, 46.4)]),
    ([(5098.0, 623.4), (5080.5, 623.2), (5064.0, 622.9), (5046.5, 622.6)], [(5080.5, 623.2, 13.0, 46.1), (5064.0, 622.9, 13.0, 46.1)]),
    ([(5013.5, 838.5), (5032.3, 841.0), (5049.2, 843.3), (5068.0, 845.9)], [(5032.3, 841.0, 13.0, 47.3), (5049.2, 843.3, 13.0, 47.2)]),
    ([(5052.7, 953.8), (5032.9, 951.1), (5016.9, 948.9), (4998.6, 946.4)], [(5032.9, 951.1, 13.0, 47.1), (5016.9, 948.9, 13.0, 47.1)]),
    ([(4969.1, 1178.6), (4982.9, 1180.9), (5000.8, 1183.8), (5017.1, 1186.4)], [(4982.9, 1180.9, 13.0, 45.3), (5000.8, 1183.8, 13.0, 45.3)]),
    ([(5012.0, 1227.7), (4994.3, 1224.8), (4977.2, 1222.0), (4964.9, 1220.0)], [(4994.3, 1224.8, 13.0, 45.1), (4977.2, 1222.0, 13.0, 45.4)]),
    ([(4707.6, 2250.1), (4714.7, 2258.6), (4731.9, 2266.6), (4733.9, 2268.9)], [(4714.7, 2258.6, 13.0, 40.6), (4731.9, 2266.6, 13.0, 41.1)]),
    ([(4549.3, 2384.3), (4542.0, 2372.4), (4534.5, 2357.8), (4525.9, 2343.7)], [(4542.0, 2372.4, 13.0, 41.7), (4534.5, 2357.8, 13.0, 41.9)]),
    ([(4352.6, 2473.2), (4363.4, 2485.7), (4365.1, 2487.5)], [(4363.4, 2485.7, 13.0, 42.9)]),
    ([(4380.0, 2485.2), (4386.0, 2491.8), (4387.7, 2493.7)], [(4386.0, 2491.8, 13.0, 42.8)]),
    ([(4218.3, 2611.6), (4216.6, 2609.7), (4210.7, 2603.0)], [(4216.6, 2609.7, 13.0, 42.5)]),
    ([(4218.5, 2637.1), (4217.2, 2635.6), (4211.3, 2628.8)], [(4217.2, 2635.6, 13.0, 42.2)]),
    ([(4060.0, 2747.3), (4067.8, 2755.1), (4077.9, 2765.3), (4082.8, 2770.3)], [(4067.8, 2755.1, 13.0, 42.2), (4077.9, 2765.3, 13.0, 42.1)]),
    ([(4038.1, 2819.9), (4033.2, 2813.6), (4020.8, 2801.4), (4015.9, 2795.1)], [(4033.2, 2813.6, 13.0, 44.3), (4020.8, 2801.4, 13.0, 44.4)])
]
WALLS = [LineString(here(*line)) for line, _ in _walls]
MOUTHS = [(west._arch(line, x, z, w + 1.4), w, 5.3 if w > 8 else 4.6, floor) for line, arches in _walls for x, z, w, floor in arches]
WALLS += [LineString(here(*line)) for line in (
    # On both sides of the ways down to the underpasses at the Seine, where the survey ends: the Pont de Courbevoie and the Pont Marechal Juin.
    ((-5940.9, -4726.1), (-5943.2, -4721.7), (-5955.0, -4712.6), (-5988.9, -4684.0), (-6021.1, -4652.5)), ((-5945.8, -4732.4), (-5950.5, -4731.2), (-5962.5, -4721.9), (-5997.3, -4692.6), (-6018.8, -4671.6)),
    ((-5965.8, -4732.0), (-5969.3, -4726.4), (-5977.2, -4719.8), (-6001.6, -4698.2), (-6016.9, -4684.3)), ((-5970.1, -4737.5), (-5975.2, -4736.7), (-5984.6, -4729.2), (-6023.0, -4695.0)),
    ((-5734.6, -4385.8), (-5740.5, -4386.7), (-5803.5, -4335.8)), ((-5725.3, -4375.3), (-5727.6, -4371.1), (-5790.4, -4319.8)),
    ((-5892.8, -4755.3), (-5887.4, -4756.9), (-5823.1, -4789.3), (-5807.1, -4797.9)), ((-5897.1, -4763.8), (-5892.8, -4767.6), (-5828.5, -4800.0), (-5805.0, -4812.7)),
    ((-5889.4, -4788.7), (-5885.6, -4793.4), (-5826.8, -4823.3)), ((-5886.2, -4782.5), (-5880.2, -4782.7), (-5813.3, -4816.6)),
    ((-5679.1, -4431.4), (-5676.1, -4436.6), (-5613.0, -4482.4)), ((-5669.8, -4419.0), (-5664.3, -4419.9), (-5596.0, -4469.0)),
    ((-4899.5, -5012.1), (-4901.5, -5010.5), (-4912.5, -5003), (-4922, -4996)),                                   # the quay at the Pont de Levallois
    ((2992.8, -4784.7), (3049.9, -4783.8), (3088.9, -4782.7), (3139.9, -4782.0), (3215.0, -4780.6)),              # Boulevard Macdonald, below the main line to the east
    ((3627.0, -4074.9), (3632.0, -4048.4), (3634.3, -4030.6), (3639.6, -3998.1), (3642.0, -3980.7)),              # the edge of the park of la Villette
    ((5069.0, -1004.6), (5076.9, -1009.1), (5086.1, -1016.5), (5101.6, -1030.9), (5119.7, -1041.6), (5129.6, -1048.4), (5135, -1054), (5140.5, -1060), (5147, -1064.2), (5152.5, -1069), (5158.5, -1075), (5168, -1082)),          # a terrace at Bagnolet
    ((4800.2, -3441), (4801.6, -3438), (4803.6, -3429), (4807, -3418), (4808.6, -3411), (4809.4, -3407)))]                       # Rue Jules Auffret, above the way down to Rue des Pommiers

# Porte des Lilas: the covers on both sides of the square are of 2007. Before, the ring road lay open there. Two trenches with walls, each from the end of today's cover to an
# arch below the square; their floor rises to the south.
_ring = LineString(here((4569, -2713.5), (4634, -2562), (4703, -2382)))
_trenches = [ops.substring(_ring, a, b) for a, b in ((0, 99.5), (242, _ring.length))]
TRENCHES = [l.buffer(18.3, cap_style="flat", join_style="mitre") for l in _trenches]
SLIPS = [(g, lambda x, y: np.interp(6861800 - y, (-2715, -2380), (102.2, 111.1))) for g in TRENCHES]
WALLS += [l.offset_curve(s, join_style="mitre") for l in _trenches for s in (18.3, -18.3)]
WALLS += [LineString(here(*q)) for q in (((4590.1, -2618.4), (4623.7, -2632.8)), ((4677.4, -2499.7), (4643.6, -2486.7)))]
MOUTHS += [(west._arch(q, *p, 14.4), 13.0, 5.3, floor) for q, p, floor in ((((4590.1, -2618.4), (4623.7, -2632.8)), (4598.5, -2622.0), 104.6), (((4590.1, -2618.4), (4623.7, -2632.8)), (4615.2, -2629.2), 104.6),
    (((4677.4, -2499.7), (4643.6, -2486.7)), (4668.8, -2496.4), 108.0), (((4677.4, -2499.7), (4643.6, -2486.7)), (4652.2, -2490.0), 108.0))]

# --- Underpasses ----------------------------------------------------------------------------------
# These pieces of the register are not there: a street on a slab, footbridges, turns of today, and the ways into tunnels that were dug or are of no use here.
GONE = {343434250, 2008250645, 186952, 187825, 188800,
    258236860, 2215649187, 2215649188, 177216, 258236862,      # Boulevard Macdonald at the Porte de la Villette: one roadway instead of the ramp and the lanes beside it
    178225, 178226, 178587, 179572, 179576, 179600, 179070,                # beneath the viaduct at the Porte de Pantin
    2223863047, 2277289326, 2291985952, 2223863032, 2291985953,       # at the Pont d'Asnieres
    # What is left of today's streets at the edges of the lost quarters (north_yards.py): Levallois, Batignolles, Porte de Clichy, Hébert and Évangile.
    518218, 313043066, 322493577, 178518, 328159440, 295348373, 320846038, 178200, 320846039, 230200590, 294693152, 177642, 177634, 2101350364, 2334043667, 338286984,
    177225, 220050399, 2000085793, 230208710,                 # the towpaths below Boulevard Macdonald
    312835593, 312835594, 349394737, 2001931531, 312835595, 312835596, 339151875, 349394736, 349394738, 2008250639, 2001931522, 338524758,          # Rue d'Aubervilliers: one roadway instead of two with a lawn
    230209262, 230209263, 189985, 518421, 518426, 518451,     # Rue Charles Renouvier and Boulevard Saint-Denis at Courbevoie, on their bridges over other streets: see OVER
    356694091, 356694092, 2775430, 2775432, 196716, 2769885, 2769883, 2769912,
    229738747, 229738753, 9790382, 9790387, 9790388,       # service roads through the garden on Quai Saint-Bernard, which made asphalt of it
    182758,                   # a path of today at the Porte Maillot
    258461784,                # Allée Geneviève Anthonioz de Gaulle, laid across the place of the church at the Porte des Lilas
    178413, 2492777110}                                       # the front of the church on Place Jules Joffrin, a way through the yards of Pantin
# Houses and halls that stand across a street today: Rue Adolphe Lalyre, Rue Marius Aufan, a street without a name at Saint-Denis, Rue de la Grenade (since the Sixties), Rue Mouraud, Rue des Rasselins.
GAPS = [(*here(a, b), w) for a, b, w in (((-5186.6, -5441.1), (-5195.9, -5456.6), 8.0), ((-4795.2, -4646.9), (-4784.0, -4631.4), 7.0), ((1090.3, -5629.0), (1090.6, -5588.0), 9.0),
    ((3879.4, -3755.7), (3892.6, -3754.8), 6.4), ((4568.8, -93.5), (4559.1, -81.4), 6.4), ((4566.8, -59.2), (4579.5, -48.2), 6.4))]
# Bridges of streets over other streets, which overpasses.py draws: from, to, width, height. The street below is the ground, and nobody drives up there.
OVER = [(*here(a, b), w, z) for a, b, w, z in (((3984.5, -772.2), (4004.5, -781.5), 11.8, 87.85), ((-6021.3, -4875.9), (-6000, -4886.9), 12.4, 45.22))]
# These are paved, but nobody drives there: they go down to an arch. Both banks at the Pont de Courbevoie, Boulevard Serurier at the Porte de Pantin. The quay of Levallois is filled.
EMPTY = {519426, 519493, 519496, 519501, 519404, 519405, 520643, 520646, 312870193, 178219, 518254, 518268, 518305, 518329}
WALLS += [LineString(here(*q)) for q in (((3653.8, -4157.2), (3662.2, -4162.8)), ((3717.6, -3708.5), (3708.4, -3707.5)))]
MOUTHS += [(LineString(here(*q)), 7.0, 4.6, floor) for q, floor in ((((3653.8, -4157.2), (3662.2, -4162.8)), 56.7), (((3717.6, -3708.5), (3708.4, -3707.5)), 52.9))]
# Rue des Pommiers passes below Rue Jules Auffret: it ends at an arch on both sides.
_pommiers = (((4798.3, -3391.8), (4794.9, -3402.2)), 71.4), (((4809.4, -3407.0), (4812.8, -3396.6)), 71.4)
WALLS += [LineString(here(*q)) for q, _ in _pommiers]
MOUTHS += [(LineString(here(*q)), 6.4, 4.2, floor) for q, floor in _pommiers]
# Slip roads that pass below a street beside the ring road, through arches of their own (the edges of these bridges come from the scan).
MOUTHS += [(LineString(here(*q)), w, 4.6, floor) for q, w, floor in (
    (((1031.6, -5077.0), (1031.0, -5089.8)), 8.0, 38.8), (((1052.4, -5078.4), (1050.4, -5068.4)), 8.0, 38.3),                                         # west of the Porte de la Chapelle
    (((5006.2, -1391.1), (4999.5, -1379.8)), 8.0, 82.2), (((4990.2, -1409.9), (4998.3, -1419.6)), 8.0, 82.5),                                         # Porte des Lilas
    (((4941.7, -1352.0), (4953.7, -1366.4)), 8.0, 81.1), (((4948.3, -1320.3), (4936.4, -1306.0)), 8.0, 79.5),
    (((4925.2, -1071.1), (4941.0, -1056.5)), 8.0, 72.1), (((4951.4, -1014.6), (4937.8, -1027.0)), 8.0, 70.5),                                         # Porte de Bagnolet
    (((5008.4, -962.8), (4998.4, -972.5)), 8.0, 68.3), (((4998.7, -1001.5), (5008.9, -992.5)), 8.0, 69.3),
    (((5021.4, -951.7), (5011.9, -959.3)), 8.0, 67.5),
    (((5016.4, -988.6), (5027.4, -979.4)), 8.0, 68.4),
    (((5016.3, 838.7), (5026.4, 840.2)), 8.0, 47.4),                                                                                                  # Porte de Vincennes
    (((5010.4, 948.0), (5000.3, 946.6)), 8.0, 47.5),
    (((5051.9, 953.8), (5041.8, 952.4)), 8.0, 47.4),
    (((5058.4, 844.6), (5068.5, 846.0)), 8.0, 47.5))]
_hull = lambda wide, *lines: shapely.union_all([LineString(here(*q)).buffer(wide, cap_style="flat") for q in lines]).convex_hull
LEVELLED = [_hull(8.5, ((2850, -4896.5), (2962, -4859))), _hull(8.5, ((3222, -4766), (3235, -4760), (3300, -4746))),            # Boulevard Macdonald
    _hull(5.5, ((-4836, -5023), (-4745, -5070)), ((-4825, -5012.5), (-4742, -5054))), _hull(5.5, ((-4901, -4986.5), (-4990, -4938)), ((-4897, -4980), (-4985, -4926))),      # the quay of Levallois
    _hull(6.0, ((-4127, -5429), (-4086, -5458)), ((-4133, -5435), (-4086, -5461))), _hull(6.0, ((-4050, -5486), (-3995, -5527))),       # at the Pont d'Asnieres
    _hull(6.0, ((3446, -5461.5), (3496, -5528))), _hull(6.5, ((3911, 844), (3931, 865))),                         # Avenue Jean Jaures at Aubervilliers, a car park below Boulevard de Picpus
    # Two trenches at Bagnolet: Rue Jean Jaures below Avenue Gambetta, and the way into a shopping centre of today.
    LineString(here((5066.3, -1364.8), (5052.7, -1382.0), (5041.0, -1400.8), (5033.5, -1417.1), (5027.2, -1435.6), (5022.4, -1450.9), (5019.0, -1471.1), (5017.4, -1500.0), (5017.5, -1517.8), (5018.5, -1535.6))).buffer(6.5),
    LineString(here((5172.5, -1262.8), (5154.3, -1270.2), (5132.9, -1279.7), (5124.6, -1284.5), (5117.2, -1290.9), (5095.8, -1310.0), (5082.0, -1324.3))).buffer(7.0)]
# The great rock of the zoo, which the scan takes for ground: monuments_north_east.py draws it.
ROCK = Polygon([(657395 + x, 6859460 + y) for x, y in ((-9, 28), (5, 30), (12, 26), (29, 23), (32, 10), (32, 0), (32, -15), (32, -30), (31, -44), (10, -50), (-1, -43), (-9, -29), (-22, -24), (-33, -18), (-38, -4), (-38, 6), (-30, 13), (-18, 21))])
# The quay of Courbevoie has disappeared under the terrace of a housing estate, and Rue de Montempoivre under a garden.
_doumer = here((-6118.3, -4574.3), (-6171, -4498), (-6180, -4486), (-6234, -4410), (-6305, -4309.3), (-6312.2, -4296.7))
_montempoivre = here((4451, 1627), (4412, 1631.4))
_below_plaza = here((4412, 1631.4), (4362, 1634.5))
SLIPS += [(LineString(_doumer).buffer(6.5, cap_style="flat"), lambda x, y: np.full(x.shape, 28.8)), (LineString(_montempoivre).buffer(5.5, cap_style="flat"), lambda x, y: np.full(x.shape, 41.6)),
    (LineString(_below_plaza).buffer(5.5, cap_style="flat"), lambda x, y: np.interp(x, (656362, 656412), (40.5, 41.6)))]
WALLS += [LineString(_doumer).offset_curve(-6.5), *(LineString(g).offset_curve(s) for g in (_montempoivre, _below_plaza) for s in (5.5, -5.5))]
_aubervilliers = here((1839.4, -4907.3), (1849.9, -4888.8), (1850.7, -4860.9), (1851.5, -4830.1), (1852.0, -4798.8), (1853.5, -4748.0))
_fork = here((1865.0, -4683.9), (1861.5, -4706), (1856.5, -4730), (1853.5, -4748.0))
_slip = here((4788.5, -3452.7), (4795.1, -3451.9), (4797.6, -3451.2), (4799.1, -3450.0), (4801.9, -3442.1), (4806.7, -3426.4), (4811.3, -3412.8), (4813.5, -3408.8), (4815.5, -3407.5), (4819.1, -3406.8), (4825.7, -3405.1))
OURS = [("Quai Du Président Paul Doumer", _doumer[:5], 3, 9.0, False), ("Quai Du Président Paul Doumer", _doumer[4:], 3, 9.0, False), ("Rue Sainte-Marie", [_doumer[4], *here((-6319.4, -4300.5))], 1, 3.5, False),
    ("Rue de Montempoivre", [_montempoivre[0], _montempoivre[1]], 1, 3.5, False),
    ("Boulevard Macdonald", here((2956.3, -4861.5), (2986.2, -4839.4)), 2, 7.0, False), ("Boulevard Macdonald", here((2971, -4866.8), (2956.3, -4861.5)), 2, 7.0, False),
    ("Boulevard Macdonald", here((3209.4, -4774.2), (3235.3, -4760.5)), 4, 12.0, True),
    ("Rue d'Aubervilliers", _aubervilliers, 2, 10.0, True), ("Rue d'Aubervilliers", _fork, 1, 5.0, False), ("Rue des Pommiers", _slip, 2, 5.5, True)]
_west_end, _east_end = here((2805, -4911), (2956.3, -4861.5)), here((3209.4, -4774.2), (3235.3, -4760.5), (3300, -4746))
SCRUBBED = [Polygon(here((1843.5, -4892), (1906, -4892), (1906, -4735), (1874, -4697), (1873, -4685.7), (1854, -4685.7), (1854, -4663), (1845.5, -4663), (1843.5, -4745))), LineString(_west_end).buffer(12.5, cap_style="flat"), LineString(_east_end).buffer(9.5, cap_style="flat"), *(g for g, _ in SLIPS), *LEVELLED[4:], LineString(_below_plaza).buffer(4.6, cap_style="flat")]
PAVING = [LineString(_aubervilliers[1:]).buffer(5.0), LineString(here((1853.5, -4748), (1852.6, -4659))).buffer(6.0), LineString(here((1866.4, -4680), (1866.2, -4687), (1862.5, -4706), (1857.5, -4730), (1853.5, -4748))).buffer(4.6), LineString(_west_end).buffer(6.6), LineString(_east_end).buffer(6.4), LineString(here((2956.3, -4861.5), (2986.2, -4839.4))).buffer(4), LineString(here((2971, -4866.8), (2956.3, -4861.5))).buffer(4),
    LineString(_montempoivre).buffer(2.4, cap_style="flat"), LineString(_below_plaza).buffer(3.5, cap_style="flat"), *(g.buffer(-.5, join_style="mitre") for g in TRENCHES)]

# The Porte de Vincennes: one square over the ring road, with a roundabout and two ways across. The survey has the walls and the curbs around the two openings in it.
_round = here((5011.8, 859.0), (5000.5, 864.0), (4990.4, 872.7), (4986.2, 879.5), (4982.9, 888.9), (4982.6, 900.5), (4984.3, 906.6), (4987.7, 912.4), (4994.2, 918.9), (5001.5, 924.2), (5010.0, 928.8), (5020.8, 932.6),
    (5034.0, 934.6), (5044.6, 934.6), (5055.6, 932.9), (5067.9, 928.9), (5074.6, 923.0), (5079.7, 916.2), (5083.0, 906.1), (5083.4, 900.4), (5082.7, 891.8), (5079.7, 884.4), (5075.0, 878.0), (5065.5, 869.7), (5051.7, 863.5),
    (5032.9, 858.8), (5022.7, 858.2), (5011.8, 859.0))
SCRUBBED.append(shapely.union_all([Polygon(_round).buffer(7.5), Polygon(here((5013, 842.5), (5058, 848.5), (5058, 866), (5013, 862))), Polygon(here((5003, 925), (5054, 932), (5054, 945), (5003, 944)))]))
PAVING += [Polygon(_round).buffer(7.5).difference(Polygon(_round).buffer(-7.2))] + [LineString(here(*q)).buffer(3.8) for q in (((5011.8, 859), (5014.4, 869.7), (5024.9, 882.4), (5042.6, 895.5), (5052.7, 901.1), (5077.4, 905.6), (5083, 906.1)),
    ((4986.2, 879.5), (4996, 883.1), (5012, 889.4), (5021.1, 894.2), (5034.3, 904.3), (5048.2, 916.9), (5056.6, 926.7), (5060.1, 931.7)))] + [LineString(here((4985.5, 918), (4978.5, 925.3))).buffer(1.7, cap_style="flat")]
# Two covers of the ring road (Porte d'Asnières, Avenue Courteline) and a street under the tracks at Aubervilliers, where the survey's lines of what lies below cut the
# roadway off from both its ends: the roadway, and the islands in it.
for _way, _islands in ((((-3256.4, -4215.1), (-3233.6, -4237.1), (-3203.0, -4203.3), (-3227.4, -4179.7)), [LineString(here((-3242.6, -4223.4), (-3219.8, -4195.0))).buffer(2.0)]),
        (((4989.3, 1191.3), (5006.4, 1194.0), (5003.6, 1217.6), (4986.4, 1215.1)), [Polygon(here((4990.3, 1204.4), (5001.4, 1202.6), (5013.6, 1204.7), (5013.1, 1208.3), (4990.7, 1205.6)))]),
        (((2972.4, -4842.8), (2974.9, -4839.3), (2974.9, -4835.5), (2965.3, -4821.8), (3001.0, -4821.3), (3014.8, -4839.3), (3018.3, -4847.7), (2987.4, -4853.7), (2987.4, -4849.9), (2984.6, -4846.6), (2981.4, -4846.4), (2984.6, -4842.1)),
            [LineString(here((2990.5, -4831.9), (2982.0, -4820.3))).buffer(1.6)])):
    SCRUBBED.append(shapely.union_all([Polygon(here(*_way)), *_islands]))
    PAVING.append(SCRUBBED[-1].difference(shapely.union_all(_islands)))

# Two roadways on the Quai du Marechal Joffre, where the houses left room for one in the plan.
_joffre = LineString(here((-4835.7, -5293.9), (-4860.6, -5285.3), (-4890.1, -5276.9), (-4928.1, -5267.1)))
SCRUBBED.append(_joffre.buffer(6.0, cap_style="flat"))
_corner = LineString(here((-4895.6, -5016.8), (-4895.3, -5012), (-4898, -5007.5))).buffer(1.7, cap_style="flat")            # at the Pont de Levallois
SCRUBBED.append(_corner)
# The foot of the walls between two streets that the survey draws as one: at Rue Jules Auffret and below the terrace at Bagnolet.
SCRUBBED += [LineString(here(*q)).buffer(.7, cap_style="flat") for q in (((4801.6, -3438), (4803.6, -3429), (4807, -3418), (4808.6, -3411), (4809.4, -3407)),
    ((5076.9, -1009.1), (5086.1, -1016.5), (5101.6, -1030.9), (5119.7, -1041.6), (5129.6, -1048.4), (5135, -1054), (5140.5, -1060), (5147, -1064.2), (5152.5, -1069), (5158.5, -1075), (5168, -1082)))]
PAVING.append(_corner)
# Streets that stopped a few metres before the city's border, between the register's widths and the survey's curbs: half the width, and the way across.
_joints = [LineString(here(*line)).buffer(half, cap_style="flat", join_style="mitre") for half, line in (
    (3.6, ((-749.5, -5216.5), (-748.1, -5212.5), (-746.5, -5208.2), (-743.1, -5198.9), (-741.8, -5195.5))),                 # Rue Charles Schmidt, to the Porte de Montmartre
    (3.6, ((2898, -5292), (2899.1, -5290.6), (2902.3, -5286.4), (2914.6, -5269.8), (2927, -5253.4))),                       # Boulevard de la Commanderie
    (2.8, ((5003.3, -1952.5), (4990.5, -1961.1), (4984.5, -1965.2))),                                                         # Rue Marie-Anne Colombier
    (3.6, ((486.8, -5249), (487.4, -5245.1), (489.7, -5229.4), (494, -5221.6))),                                            # Rue des Poissonniers
    (2.6, ((-1331.6, -5205.5), (-1336.9, -5197.2), (-1338.4, -5193.3), (-1340.3, -5189.2), (-1343, -5185.7))),              # Rue Lafontaine, on both sides of its island
    (2.6, ((-1331.6, -5205.5), (-1327.2, -5201), (-1320, -5192), (-1318.6, -5188.5), (-1318.7, -5186.4), (-1319.8, -5182))),
    (2.8, ((-4291, -3707.5), (-4275.5, -3687.4))),                                                                          # Rue Danton
    (2.6, ((4291, -2979.5), (4288.1, -2978.5), (4274, -2974.4), (4262, -2971))))]                                           # Avenue du Belvédère
SCRUBBED += _joints
PAVING += _joints
PAVING.append(_joffre.buffer(4.0, cap_style="flat").union(_joffre.buffer(7.0, single_sided=True)))

# --- Bridges --------------------------------------------------------------------------------------
# As in west.py. The Pont de Levallois goes on as a viaduct over the quays of Courbevoie.
SEINE = {name: (width, *here(a, b), ways) for name, width, a, b, ways in (
    ("PONT DE COURBEVOIE", 33.5, (-5915.6, -4734.1), (-5830.6, -4602.1), ((-13.5, 13.5),)),
    ("PONT MARECHAL JUIN", 31.5, (-5738, -4462.7), (-5713.4, -4421.5), ((-12.5, 12.5),)),
    ("PONT DE LEVALLOIS", 15.3, (-5112.2, -5328.2), (-4892.4, -5021.1), ((-5.0, 5.0),)),
    ("PONT D'ASNIERES", 14.0, (-4080, -5486), (-4200, -5644), ((-5.5, 5.5),)))}
_viaduct = ops.substring(LineString(SEINE["PONT DE LEVALLOIS"][1:3]), 30, 153)
_side = lambda s: list(_viaduct.offset_curve(s).coords)
UNDER = [([_side(7.65)[0], _side(7.65)[-1], _side(-7.65)[-1], _side(-7.65)[0]], (28.3, 28.2))]
UNDER_STREETS = ("TRONROUT0000000000518315", "TRONROUT0000002003067251", "TRONROUT0000000000517378")
# Over the canals and the Lac Daumesnil, and those without a name of their own in the register, by where their line starts.
CANAL_BRIDGES = {name: (width, *here(a, b)) for name, width, a, b in (
    ("Boulevard Macdonald, canal Saint-Denis", 36.0, (2664, -4924), (2731, -4924)), ("AV CORENTIN CARIOU", 46.0, (2797.4, -4593.3), (2852.6, -4616.7)),
    ("Boulevard Macdonald, canal de l'Ourcq", 29.0, (3541, -4606), (3579.5, -4500)), ("Avenue du Général Leclerc, Pantin", 25.0, (4080, -4562), (4087, -4603)),
    ("PONT DELIZY", 14.0, (4720.5, -4512), (4718.5, -4465)), ("pont de l'île de Reuilly", 4.0, (4852, 2645), (4886, 2637)), ("pont de l'île de Bercy", 4.0, (5071, 2764), (5066, 2800)))}
UNNAMED = {(654674, 6866723): "Boulevard Macdonald, canal Saint-Denis", (655541, 6866402): "Boulevard Macdonald, canal de l'Ourcq", (656080, 6866377): "Avenue du Général Leclerc, Pantin",
    (656846, 6859154): "pont de l'île de Reuilly", (657072, 6859031): "pont de l'île de Bercy"}
ROADWAYS = {"Boulevard Macdonald, canal Saint-Denis": ((-6.2, 6.2),), "Avenue du Général Leclerc, Pantin": ((-9.0, 9.0),), "PONT DELIZY": ((-4.6, 4.6),)}
# The last lock of the canal Saint-Denis: the gate, the way up, and the levels below and above it. And the level of the Lac Daumesnil.
LOCK = ((654899.0, 6866169.0), (30, -90), 41.9, 51.8)
DAUMESNIL = ((657080.0, 6859128.0), 47.2)
SAINT_MANDE = ((657676.0, 6860352.0), 42.95)

# --- What is younger than 1984 --------------------------------------------------------------------
LATER = (316912444, 356564522, 2496155735, 253249420,               # what stands on the covers at the Porte des Lilas, and the hospital beside them
    245123056, 240742907, 240742908, 240743049,           # flats of 2008 in the church of Les Lilas, and of 1995 right across the viaduct of Avenue Daumesnil
    356588007, 356588008, 348420461,                      # the low wings of a tower at Levallois that monuments replaced by workshops (`later_plaza`)
    # The rest of that hospital, Robert Debre, opened in 1988: all but the church between its wings.
    *(240771000 + n for n in (204, 206, 207, 209, 210, 211, 213, 214, 215, 216, 217, 219, 220, 222, 223, 227, 228, 231, 234, 235, 237, 238, 241, 242, 250, 251, 254, 255, 256, 353, 359, 384)),
    *(253249000 + n for n in (404, 422, 423, 424, 425, 426, 427, 428, 429, 430, 431, 432, 433, 434, 435)), 356564607, 2011665713,
    2496153784, 245950270, 334846964,                     # an arena at the Porte de la Chapelle, a shopping centre inside a junction of the motorway at Bagnolet, a hall on the tracks of Charenton
    # The huts of the fairground, and the houses of the new zoo.
    *(2496155484 + n for n in (0, 4, 5, 6, 7, 8, 11, 12, 15, 16, 17, 21, 24, 26, 27, 28, 29)), 333564787, 356563550, 356563551, 356563562, 356563563, 356563559, 356563533, 356563516)

# --- Woods and gardens ----------------------------------------------------------------------------
# Grass, whatever the survey says: the ground of the later hospital at the Porte des Lilas, and the roof of the reservoir beside it.
MEADOWS = [Polygon(here((4128, -2895), (4175, -2962), (4240, -2917), (4330, -2872), (4470, -2820), (4470, -2612), (4400, -2628), (4300, -2645), (4205, -2650), (4165, -2676), (4140, -2720), (4124, -2800))),
    Polygon(here((4797, -985), (4925, -985), (4925, -668), (4797, -668))),                    # the sports ground of Rue Louis Lumière, today a building site
    Polygon(here((3640, 1800), (3850, 2010), (3790, 2090), (3600, 1880))),                    # a housing estate among trees at Rue de Charenton
    Polygon(here((-6060, 130), (-5930, 330), (-5915, 560), (-6060, 575), (-6240, 580), (-6150, 380), (-6125, 140)))]                  # the villas of Montmorency at Auteuil, each in its garden
FAIR = [(28, here((4262, 2492), (4640, 2992))), (24, here((4200, 2808), (4300, 2775), (4420, 2720), (4618, 2655))), (16, here((4290, 2802), (4480, 2842)))]        # the gravel of the funfair: width, line
OTHER_GARDENS = ("Jardin Rachmaninov", "Jardin Claire Motte", "Parc des Impressionnistes", "Parc Marcel Bich", "Jardin Chance Milly", "Promenade Amália Rodrigues", "Jardin Ilan Halimi", "Jardin Frida Kahlo",
    "Square Claude Bernard", "Jardin du Ver Têtu", "Jardin Curial", "Forêt Linéaire", "Jardin Serge Gainsbourg", "Jardin Paul Didier", "Jardin Jane Vialle", "Jardin Anaïs Nin", "Jardin Mary Cassatt",
    "Jardin Solange Faladé", "Parc des Berges", "Jardin de Marianne", "Parc Simone Veil", "Jardin Clémence-Annick Burgard", "Square du 21 Avril 1944", "Jardin Promenade Cesária Évora",
    "Parc Josette et Maurice Audin", "Jardin Cristino Garcia", "Jardin Mélinée Manouchian", "Jardin Marguerite Huré", "Jardin Hans et Sophie Scholl", "Parc Chapelle Charbon", "Jardin Nicole Maestracci",
    "Jardin Paule Minck", "Jardin Nusch Éluard", "le Bois de Charonne", "Promenade Ney", "Parc Foucault", "Parc Lucie Aubrac", "Square Raymond Queneau", "Parc du Vieux Cimetière",
    "Jardin Casque d'Or", "Jardin de la Gare de Charonne", "Jardin Naturel Pierre Emmanuel", "Jardin Janis Joplin", "Square Emily Dickinson", "Parc des Cinq Continents-Jacques Chirac")
