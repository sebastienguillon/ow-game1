"""The suburbs that joined the map on 2026-12-31, as they were in 1984: La Défense, Puteaux, Suresnes, Saint-Cloud, Sèvres and Billancourt in the west, Romainville, Montreuil, Nogent, Joinville and the Marne in
the east. Tables for ground.py, of the same kinds as those of west.py, north_east.py and south.py.

Places are written as in the game: x to the east, z to the south (m). What stood here is known from the aerial photos of about 1968 and of 2000 to 2005 at the IGN, which are only to look at.
"""
import numpy as np
import shapely
from shapely import ops
from shapely.geometry import LineString, Polygon, box

import outer_bridges
import slab
import west

here = west.here
_ids = lambda *n: tuple("TRONROUT%016d" % k for k in n)

# --- The motorways --------------------------------------------------------------------------------
# To Normandy (A13) with its tunnel below Boulogne, to the north (A3) in its cutting through Romainville and Montreuil, and along the Marne (A4). No traffic on their slip roads.
OPEN = shapely.union_all([box(642000, 6859200, 643000, 6862300), box(657900, 6862600, 661700, 6864700), box(657800, 6857200, 659600, 6858700), box(661300, 6856900, 661700, 6859000)])
DUG = Polygon()
BRIDGES = [(*here(a, b), w, *ends) for a, b, w, *ends in (
    ((5818, -1275), (5786, -1362), 13.0, (112.0, 110.8)), ((6310, -1737), (6266, -1796), 31.0, (108.7, 110.4)),               # Rue Charles Delescluze, Avenue Pasteur
    ((6619, -1978), (6543, -2026), 13.0, (115.1, 115.1)), ((6985.5, -2250), (7003.5, -2338), 24.0, (115.6, 116.6)),          # Avenue Ferdinand Buisson, Boulevard Édouard Branly
    ((-9132.5, -2051.9), (-9104, -2023), 15.0, (64.8, 62.8)))]                                                                   # Avenue Franklin Roosevelt at Suresnes, below the railway
_walls = [
    ([(5804.5, -1292.8), (5800.7, -1303.3), (5794.1, -1321.2), (5789.9, -1332.4)], [(5800.7, -1303.3, 16.4, 104.2), (5794.1, -1321.2, 18.0, 104.0)]),
    ([(5802.1, -1337.1), (5806.2, -1325.8), (5812.8, -1308.0), (5816.7, -1297.5)], [(5806.2, -1325.8, 18.0, 104.5), (5812.8, -1308.0, 16.4, 104.8)]),
    ([(6603.8, -1979.9), (6596.2, -1984.7), (6582.6, -1993.3), (6565.8, -2003.9), (6555.1, -2010.7)], [(6596.2, -1984.7, 12.0, 109.2), (6582.6, -1993.3, 14.0, 109.3), (6565.8, -2003.9, 18.0, 109.5)]),
    ([(6566.4, -2018.9), (6577.1, -2012.2), (6593.9, -2001.6), (6607.7, -1992.9), (6615.3, -1988.0)], [(6577.1, -2012.2, 18.0, 110.3), (6593.9, -2001.6, 14.0, 110.3), (6607.7, -1992.9, 12.0, 110.1)]),
    ([(6976.5, -2265.7), (6979.0, -2278.1), (6984.3, -2304.2), (6987.4, -2319.1)], [(6979.0, -2278.1, 18.0, 110.5), (6984.3, -2304.2, 20.0, 110.1)]),
    ([(7015.3, -2335.6), (7013.2, -2325.4), (7007.8, -2299.0), (7005.2, -2286.6)], [(7013.2, -2325.4, 20.0, 109.5), (7007.8, -2299.0, 18.0, 109.7)]),
    # Below Avenue Pasteur, and the western end of the tunnel of Boulogne.
    ([(6298.0, -1727.5), (6290.4, -1737.7), (6274.7, -1758.7), (6264.6, -1772.2)], [(6287.5, -1741.6, 16.4, 102.3), (6275.5, -1757.7, 18.0, 102.9)]),
    ([(6282.0, -1794.0), (6296.9, -1774.0), (6311.0, -1755.1), (6320.0, -1743.0)], [(6300.4, -1769.3, 18.0, 103.2), (6312.5, -1753.1, 16.4, 102.8)]),
    ([(-8246.0, 637.0), (-8251.0, 621.4), (-8249.0, 602.0), (-8246.0, 588.0)], [(-8251.0, 621.4, 13.0, 33.3), (-8249.0, 602.0, 13.0, 33.3)])]
BRIDGES += [(*here(a, b), w, ends) for a, b, w, ends in outer_bridges.RAILWAYS + outer_bridges.STREETS + outer_bridges.WATER]
WALLS, MOUTHS = west.walls_of(_walls + outer_bridges.WALLS)
# Below these, no street goes on.
ABOVE = shapely.union_all([LineString(here(a, b)).buffer(w / 2 + .5, cap_style="flat") for a, b, w, _ in outer_bridges.STREETS])
# Those that go on through a passage, with everything that carries the street above them: from the outer face of one wall to that of the other.
THROUGH = [[(_ids(n)[0], wide, LineString(here(*line))) for n, wide, line in row] for row in outer_bridges.THROUGH + (slab.THROUGH,)]
MOUTHS = [m for m in MOUTHS if not any(m[0].distance(line) < 1 for row in THROUGH for _, _, line in row)]           # no dark arches there
CARRIED = shapely.union_all([LineString(here(a, b)).buffer(w / 2, cap_style="flat") for a, b, w, _ in outer_bridges.STREETS]
    + [LineString(here(*line)).buffer(.4, cap_style="flat", join_style="mitre") for line, _ in outer_bridges.WALLS]).buffer(.3, join_style="mitre").buffer(-.3, join_style="mitre").union(slab.CARRIED)
CUT, ON_TOP = set(_ids(*outer_bridges.CUT)), set(_ids(*outer_bridges.OPEN, *slab.OPEN))
# The A3 lies below a park at Romainville since 2010 or so, and one of its roadways further on below half a roof against the noise. Before, it was open to the sky from Rue Charles Delescluze on.
_south = LineString(here((5956.6, -1378.9), (5967.5, -1387.6), (5984.5, -1400.2), (6006.8, -1420.6), (6028.7, -1441.3), (6053.8, -1468.3), (6067.2, -1483.9), (6084.9, -1505.7), (6093.9, -1517.3)))
_north = LineString(here((5925.0, -1382.0), (5935.8, -1389.0), (5970.5, -1414.4), (5991.2, -1432.0), (6011.0, -1450.8), (6035.9, -1476.6), (6048.9, -1494.3), (6069.2, -1518.0), (6170.0, -1647.0), (6224.0, -1708.0),
    (6263.8, -1747.6), (6274.5, -1757.4)))
_beside = LineString(here((6069.2, -1518.0), (6078.0, -1539.9), (6110.9, -1588.0), (6137.7, -1625.3), (6158.5, -1655.9)))
_dug = shapely.union_all([_south.buffer(9.6, cap_style="flat"), _north.buffer(9.6, cap_style="flat"), _beside.buffer(3.4, cap_style="flat")]).buffer(5, join_style="mitre").buffer(-5, join_style="mitre").simplify(.1)
TRENCHES = [max(shapely.get_parts(_dug), key=lambda g: g.area)]
_along = lambda x, y: .7 * (np.asarray(x) - 652000 - 5930) - .714 * (6861800 - np.asarray(y) + 1385)
_floor = lambda x, y: np.interp(_along(x, y), (0, 29, 100, 150, 209, 252, 283, 331, 378, 421, 467, 510), (106.1, 106.8, 106.2, 105.4, 104.2, 103.4, 102.8, 101.9, 101.3, 101.4, 101.8, 102.3))
SLIPS = [(g, _floor) for g in TRENCHES]
# Its walls stand on the sides only, not where the road goes on, nor towards the other roadway.
_ends = shapely.union_all([LineString(here((6093.9, -1517.3), (6121, -1551), (6170, -1613), (6228, -1683), (6290, -1744))).buffer(11.5), shapely.Point(here((5925, -1382))[0]).buffer(10.5), shapely.Point(here((5956.6, -1378.9))[0]).buffer(10.5),
    shapely.Point(here((6274.5, -1757.4))[0]).buffer(10.5), shapely.Point(here((6158.5, -1655.9))[0]).buffer(4)])
WALLS += [l for l in shapely.get_parts(shapely.line_merge(TRENCHES[0].exterior.difference(_ends))) if l.length > 4]
# Between two streets side by side, one above the other: on the hill of Sèvres, and along the way below the station of Joinville. Then the walls beside the quays that pass under the bridges, and along
# roads that climb onto one: outside the city no survey has them, and without them the ground sloped down across the lanes. Read off the scan, where it steps down by more than 1 m.
BESIDE = [LineString(here(*q)) for q in (
    ((-9283.5, 3112.0), (-9281.2, 3122.8), (-9274.0, 3153.1), (-9267.2, 3188.3), (-9259.2, 3223.3), (-9249.2, 3260.3)),
    ((8680.2, 3900.4), (8700.0, 3893.8), (8722.9, 3887.6), (8752.4, 3878.7), (8781.9, 3873.0), (8802.0, 3871.3), (8822.0, 3870.5)),
    ((8822.0, 3886.0), (8804.3, 3887.5), (8784.6, 3889.0), (8756.2, 3895.2), (8726.9, 3905.0), (8700.0, 3914.3), (8688.0, 3918.9)),
    ((8620.0, 3939.0), (8631.4, 3931.7), (8646.7, 3921.3), (8663.3, 3911.3)), ((8671.0, 3927.6), (8654.2, 3936.4), (8639.0, 3947.0), (8628.0, 3954.0)),
    ((-6771.2, -3715.4), (-6768.8, -3719.3), (-6759.2, -3734.6), (-6755.1, -3742.5), (-6749.4, -3749.6), (-6747.6, -3753.4), (-6729.7, -3779.9)),       # the quays at the Pont de Neuilly
    ((-6792.4, -3675.6), (-6793.2, -3674.1), (-6814.6, -3636.4), (-6817.5, -3633.4), (-6837.9, -3603.8)),
    ((-6543.1, -3604.0), (-6541.4, -3607.3), (-6505.4, -3679.4), (-6497.3, -3693.3)),
    ((-6562.7, -3563.4), (-6563, -3562.6), (-6567.8, -3551.1), (-6572.2, -3544), (-6598.7, -3490), (-6604.5, -3475.1)),
    ((-7532.5, -2732.5), (-7516.9, -2751.6), (-7514.8, -2755.2), (-7509.1, -2761.2), (-7507, -2764.7), (-7501.4, -2770.5), (-7475.8, -2801.2)),       # at the Pont de Puteaux
    ((-7557.9, -2699.9), (-7561, -2697), (-7564, -2694.2), (-7568.9, -2687.5), (-7605.4, -2643.7)),
    ((-9067, 1354.5), (-9065.4, 1339.5), (-9063.5, 1333), (-9071.8, 1332.4), (-9073, 1328), (-9071.2, 1320), (-9069.3, 1316.3), (-9065.1, 1300.9), (-9064.7, 1296.8), (-9060.8, 1285.5), (-9060.4, 1281.4), (-9057.6, 1273.9)),       # at the Pont de Saint-Cloud
    ((-9072.8, 1384.1), (-9073.8, 1386.5), (-9077.6, 1395.9), (-9080.8, 1397.2), (-9081.7, 1404.9), (-9089.1, 1402.9), (-9092.3, 1404.2), (-9102, 1467.1)),
    ((-8885.3, 1377), (-8884.2, 1374), (-8883.2, 1371.3), (-8876.8, 1363), (-8870.4, 1337.2), (-8853.7, 1300.7)),
    ((-8891.3, 1406.9), (-8891.8, 1409), (-8892.8, 1413), (-8894.1, 1427), (-8897.3, 1429.6), (-8903, 1444.7), (-8907.4, 1451.5), (-8914.1, 1470.5)),
    ((-8635.9, 2729.8), (-8637.1, 2726.6), (-8649.2, 2695.4), (-8651.3, 2691.9), (-8655.1, 2676.2), (-8658.4, 2668.9), (-8661, 2657.1), (-8660.5, 2652.8), (-8664.3, 2641.3), (-8664.2, 2637.1), (-8667, 2625.5), (-8666.9, 2621.4), (-8670, 2605.6), (-8670, 2601.6), (-8677.1, 2562.2)),       # two walls at the Pont de Sèvres, a street between them
    ((-8615.6, 2772.9), (-8614.3, 2776.8), (-8602.8, 2798.1), (-8600.4, 2801.4), (-8597.1, 2808.7), (-8594.3, 2811.7), (-8583.4, 2828.4), (-8577.7, 2839.1), (-8567.4, 2851.5), (-8560.6, 2856.3), (-8556, 2863.1), (-8547.7, 2871.7), (-8543.1, 2878.3), (-8518.3, 2904.5), (-8513.2, 2910.7), (-8510.1, 2913.3)),
    ((-8646.4, 2734), (-8656.2, 2711.7), (-8659, 2699.9), (-8670.8, 2661.6), (-8672.1, 2653.6), (-8677, 2634.2), (-8680.7, 2606.4)),
    ((-8626.3, 2777.9), (-8618.2, 2794.7), (-8615.3, 2798.4), (-8613.8, 2802.9), (-8607.4, 2813.1), (-8604.1, 2815.8), (-8600.4, 2822.9), (-8594.8, 2828.8), (-8593.3, 2832.7), (-8586.5, 2842.6), (-8564.7, 2871.2), (-8550.8, 2885.8), (-8547.3, 2887.9), (-8542.1, 2894)),
    ((-8971.3, 2974.2), (-8974.1, 2980.4), (-8980.8, 2991.7), (-8993.1, 3009.8), (-9006.2, 3019.7), (-9008.6, 3023.2), (-9014.6, 3028.5), (-9031.5, 3039.5), (-9049.1, 3048.9)),       # the road up to Meudon
    ((-8945.3, 2985.4), (-8948.5, 2990.5), (-8949.8, 2994.7), (-8953.6, 3002.2), (-8956.8, 3005.1), (-8963.9, 3015.3), (-8969.1, 3021.4), (-8971, 3025)),
    ((-7607.4, -2671.3), (-7605.1, -2674.9), (-7596.8, -2684.4), (-7591.5, -2691.0), (-7587.8, -2693.4), (-7583.8, -2692.0), (-7581.6, -2688.6), (-7581.6, -2684.6), (-7588.6, -2675.3), (-7591.5, -2672.4)),       # where the quay of Puteaux dives under the junction
    ((-6781.5, -3751.5), (-6774.0, -3758.5), (-6768.0, -3764.5), (-6752.5, -3779.5)),       # above a yard at the foot of the Pont de Neuilly
    ((-8130.5, -4110.0), (-8130.0, -4100.0), (-8127.9, -4088.0), (-8127.2, -4084.0)),       # beside the boulevard around La Défense
    ((8815.0, 3688.7), (8825.0, 3710.7), (8839.0, 3748.7), (8853.0, 3785.7), (8865.0, 3823.7), (8868.0, 3834.0)),       # beside the avenue above the RER at Joinville
    ((-8330.0, 3609.7), (-8323.0, 3624.0), (-8316.0, 3638.5), (-8314.4, 3644.6)), ((-8335.2, 3629.0), (-8328.8, 3641.0), (-8327.6, 3647.0)),       # Rue Henri Savignac
    ((-8561.0, 2842.0), (-8557.0, 2846.0), (-8549.5, 2854.5), (-8545.5, 2860.0), (-8540.8, 2870.0), (-8536.5, 2875.5)),       # the other side of the quay that comes up again at Sèvres
    ((9083, 3871.1), (9288, 3874.1)),       # the avenue east of the Pont de Joinville
    ((9083, 3893.8), (9111.3, 3895.1), (9308, 3898.9), (9316, 3899.2), (9320, 3900.3)),)]
# Boulevard Patrick Devedjian and Rue Jacques Villon side by side, 5 to 8 m above a yard and Rue Paradis.
_above = [LineString(here(*q)) for q in (
    ((-7469.3, -3711.1), (-7500.9, -3704.3), (-7516.6, -3700.9), (-7540.0, -3694.7), (-7555.5, -3691.4), (-7575.3, -3687.7), (-7591.0, -3684.2), (-7598.4, -3681.4), (-7605.9, -3677.9), (-7616.9, -3672.0)),
    ((-7575.4, -3706.7), (-7567.6, -3708.2), (-7559.7, -3709.8), (-7540.7, -3714.3), (-7519.9, -3718.8), (-7508.1, -3721.4), (-7473.1, -3727.6)))]
# The boulevard around La Défense at Puteaux, between the slab and the roundabout below: three streets side by side, each some metres lower than the one before. The ground sloped from one to the next, right across their lanes.
_steps = [LineString(here(*q)) for q in (
    ((-7625.5, -3845.0), (-7616.2, -3862.6), (-7621.8, -3864.1), (-7627.0, -3869.0), (-7627.8, -3873.2), (-7621.5, -3879.8), (-7626.5, -3888.8), (-7632.9, -3880.3), (-7639.4, -3867.6), (-7647.5, -3849.0), (-7655.6, -3834.8), (-7665.2, -3814.6), (-7669.2, -3799.5), (-7670.0, -3782.3), (-7668.2, -3771.2),
        (-7663.2, -3757.1), (-7651.5, -3741.0), (-7639.4, -3730.9), (-7621.3, -3720.8), (-7603.1, -3714.2), (-7593.0, -3708.7), (-7578.9, -3706.6), (-7560.0, -3709.7)),
    ((-7603.6, -3958.0), (-7612.2, -3936.8), (-7623.3, -3917.6), (-7636.9, -3889.3), (-7643.5, -3876.2), (-7652.6, -3859.1), (-7662.7, -3840.9), (-7674.8, -3815.7), (-7682.8, -3798.5)))]
WALLS += BESIDE + _above + _steps + slab.WALLS
KEPT = shapely.union_all([line.buffer(.45) for line in _above + _steps + slab.WALLS + [LineString(here(*l)) for l, _ in outer_bridges.WALLS] if line in _above + _steps + slab.WALLS or any(line.distance(q) < 1 for row in THROUGH for _, _, q in row)])       # nobody opens these walls (ground.open_streets)
# The quay at the Pont de Neuilly passes below the boulevard: an arch at both ends.
MOUTHS += [(LineString(here(a, b)), w, 4.6, floor) for a, b, w, floor in (((-6787.0, -3759.0), (-6778.6, -3751.0), 8.0, 28.4), ((-6824.5, -3676.0), (-6845.0, -3682.6), 14.0, 28.4))]
# The avenue above the cutting of the RER at Joinville, which is covered here: averaged with it the avenue leaned by up to 4 m. And Rue Henri Savignac on its way up to the bridge over the railway at Meudon.
_down = [(8803.8, 3686.7, 47.2), (8817.8, 3718.5, 46.4), (8829.1, 3747.0, 44.9), (8843.1, 3784.0, 43.75), (8855.1, 3822.0, 42.6), (8863.0, 3852.0, 41.85)]
RAMPS = [(*here(a[:2], b[:2]), 21.0, (a[2], b[2])) for a, b in zip(_down, _down[1:])]
_up = [(-8340.7, 3602.5, 38.0), (-8333.6, 3616.8, 39.6), (-8329.3, 3625.8, 40.9), (-8324.9, 3634.9, 42.2), (-8321.4, 3644.9, 43.5)]
RAMPS += [(*here(a[:2], b[:2]), 13.0, (a[2], b[2])) for a, b in zip(_up, _up[1:])]
# The avenue at Neuilly over today's tunnel: the scan has the slab above it, up to 3 m higher than the streets beside it, and its mouth in the east. It gets the heights of those streets
# (how far along `_axis`, and how high), in pieces short enough for the margin of a sheet.
_axis = LineString(here((-6553.0, -3583.5), (-5906.2, -3264.0)))
_flat = np.arange(30, 717, 40)
_flat = [(*_axis.interpolate(s).coords[0], float(np.interp(s, (30, 60, 130, 210, 290, 530, 670, 710), (34.45, 34.0, 34.0, 33.85, 34.5, 34.9, 35.5, 35.55)))) for s in _flat]
RAMPS += [(a[:2], b[:2], 37.0, (a[2], b[2])) for a, b in zip(_flat, _flat[1:])]
RAMPS.append((*here((-8884.5, 1367.0), (-8888.6, 1378.0)), 5.0, (28.6, 28.57)))           # the quay right before the Pont de Saint-Cloud, where the scan goes over into the deck
SURE = [(LineString([a, b]), w / 2) for a, b, w, _ in BRIDGES + RAMPS] + slab.SURE
SURE.append((LineString(here((-9146.0, -2072.0), (-9131.0, -2049.0))), 4.5))       # Avenue Franklin Roosevelt at Suresnes, below the street beside it
# A ditch and banks on the edge of two sheets: one of them took the scan for a building site there, the other did not.
SURE += [(LineString(here(a, b)), w) for a, b, w in (((-8450.0, 187.0), (-8350.0, 224.0), 12.0), ((-7460.0, 3675.0), (-7340.0, 3632.0), 18.0), ((-7460.0, 3714.0), (-7340.0, 3678.0), 14.0), ((6530.0, 4197.0), (6670.0, 4188.0), 16.0),
    ((8560.0, 3915.0), (8640.0, 3915.0), 18.0), ((-6570.0, 3233.0), (-6475.0, 3163.0), 18.0), ((9176.0, 3160.0), (9164.0, 3240.0), 14.0),
    ((-8953.0, 2941.0), (-8926.0, 2946.5), 6.0))]
SURE += [(LineString(here((-7612.0, -3686.0), (-7540.0, -3703.0), (-7466.0, -3719.5))), 17.0)]       # the same boulevard: the scan took it for a building site, and it lay 8 m too low
# Footbridges over a motorway: at Romainville, and the two at Saint-Maurice. And the way from Meudon onto the Pont de Sèvres, over the quay: a deck that nobody drives on, or the quay would end there.
OVER = [(*here(a, b), w, z) for a, b, w, z in (((6024.0, -1517.5), (6091.0, -1467.0), 3.5, 110.6), ((6393.8, 4195.1), (6392.6, 4140.7), 3.0, 42.0), ((7065.6, 4236.0), (7074.6, 4169.0), 3.0, 44.6), ((-8959.0, 2908.0), (-8923.0, 2881.6), 10.0, 37.3))]

# --- Streets --------------------------------------------------------------------------------------
GONE = {
    533033, 532923, 532925,                                                                        # over the quay at Sèvres (see OVER), and one below the viaduct on the other bank
    229552927, 229552928, 229552932,                                                               # to Nanterre past the Grande Arche
    522028, 522036,                                                                                # a way onto the circular boulevard, below an office block
    2498126005, 2498126007, 2498126008, 2498127804, 2498127805,                                         # there twice, for the works on the tram to Montreuil
    2205625229, 2205625230, 2205625231, 2330934239, 2209787894,                                    # the bridge for the tram to Montreuil
    # The motorway below La Défense (1996) and the ways into its tunnel; the tunnel of Neuilly (1992) with its ramps.
    2327280200, 521830, 2327280199, 521833, 521837, 521864, 521870, 523060, 523062, 523036, 2489494980, 523025, 523061, 523001, 2277357717, 2492879916, 2492879917, 2498090165, 2498090168,
    521811, 521823, 524767,                                                                        # drives below the bridges on the islands
    533982, 534005, 534028,                                                                        # beside the road up to Meudon, onto it
    533950, 246725498, 109045364, 533772}                                                          # the new bridges of Billancourt
EMPTY = set()
# In the register these are motorways that hang together with no other: the bridges of Neuilly and Sèvres with the roads to them, and the way up to Meudon.
AS_STREETS = set(_ids(521804, 523058, 521807, 521878, 521877, 521885, 521881, 521834, 521832, 523000, 532928, 533026, 532934, 532950, 532967, 532969, 535366, 535374, 534027, 534026, 533974, 533981, 533980, 533975))
# Down into a garage below a house at Courbevoie, under the motorway at Saint-Cloud, two at La Défense that end below a slab, the forecourt of the station of Courbevoie, beside a street, an alley 3 m wide on the bank above the avenue at Suresnes, and the road down into the tunnel at the Quai du Point du Jour.
NOT_FOR_CARS, ONE, BOTH_WAYS, GAPS = _ids(519565, 530280, 348373074, 2489709568, 518542, 525551, 2200173374, 531708,
    224765649, 522042, 522081, 522083, 224765646, 522003, 522063, 2277351309), (), (), []       # the last ones: below today's slab at La Défense, out of a tunnel there, below a house, and a footpath
# Until the tunnel, the Avenue Charles de Gaulle ran on in the middle, eight lanes wide.
AVENUE = "AV CHARLES DE GAULLE"
_cross = [(-6222.2, -3447.5), (-6227.2, -3431.1), (-6232.0, -3415.3), (-6236.4, -3400.9)]
OURS = [("Avenue Charles de Gaulle", here(*line), lanes, wide, both) for line, lanes, wide, both in (
    ([(-6557.4, -3576.0), (-6495.4, -3544.2), _cross[2]], 4, 13.0, False), ([_cross[2], (-6092.2, -3346.7), (-5914.7, -3260.1)], 4, 13.0, False),
    ([(-5897.7, -3268.0), (-5976.2, -3305.2), (-6090.2, -3362.6), _cross[1]], 4, 13.0, False), ([_cross[1], (-6488.5, -3561.8), (-6548.9, -3590.9)], 4, 13.0, False),
    (_cross[:2], 4, 12.0, True), (_cross[1:3], 4, 12.0, True), (_cross[2:], 4, 12.0, True))]
_corner = Polygon(here((-6797.0, -3714.0), (-6782.2, -3709.5), (-6787.8, -3697.0), (-6793.5, -3700.5)))                       # where the street from Courbevoie turns onto the Pont de Neuilly
SCRUBBED = [*(l.buffer(.7, cap_style="flat") for l in BESIDE + _steps + slab.WALLS), *slab.PAVING, Polygon(here(*slab._court)), slab.HALL, _axis.buffer(18.5, cap_style="flat"), *(g.buffer(1) for g in TRENCHES), LineString(here((-9143.0, -1902.0), (-9138.5, -1911.0), (-9132.0, -1918.5))).buffer(1.5), _corner]
PAVING = [*slab.PAVING, Polygon(here(*slab._court)).buffer(-.7), _corner, shapely.union_all([_axis.buffer(16.0, cap_style="flat"), Polygon(here((-6543.6, -3601.0), (-6530.0, -3595.0), (-6516.0, -3587.5), (-6518.0, -3580.0), (-6547.0, -3594.0)))]), *(g.buffer(-.5, join_style="mitre") for g in TRENCHES)]
# The ramps of that tunnel and its slab, which is up to 3 m higher than the avenue.
LEVELLED = slab.LEVELLED + [Polygon(here((-7642.0, -3715.0), (-7607.0, -3707.0), (-7611.0, -3688.0), (-7642.0, -3694.0)))] + [Polygon(here((-6547.0, -3600.0), (-5945.0, -3303.0), (-5929.0, -3270.0), (-6551.0, -3565.0)))]

# --- Bridges --------------------------------------------------------------------------------------
# As in west.py. Those of Puteaux and Billancourt are two each, with an island in between. Where streets fan out above a quay the end of the bridge is wider: a piece of its own (WIDE), from the land to the wall of
# the river. Like the viaduct over the Place de la Libération at Sèvres it crosses streets only (DRY).
SEINE = {name: (width, *here(a, b), ways) for name, width, a, b, ways in (
    ("PONT DE NEUILLY", 45.7, (-6785.7, -3697.4), (-6552.5, -3583.5), ((-16.5, 15.5),)),
    ("pont de Puteaux nord", 26.7, (-7447.9, -2621.3), (-7537.6, -2707.1), ((-10.4, 10.4),)), ("quai du pont de Puteaux", 43.0, (-7545.9, -2717.7), (-7536.2, -2708.5), ()), ("pont de Puteaux sud", 25.9, (-7396.6, -2561.4), (-7287.2, -2491.5), ((-10.4, 10.4),)),
    ("PONT DE SURESNES", 31.1, (-8615.3, -1497.1), (-8420.6, -1414.5), ((-10.0, 10.0),)), ("PLE DE L'AVRE", 5.0, (-9060.3, 96.9), (-8818.6, 78.7), ()),
    ("PONT DE SAINT-CLOUD", 31.0, (-9071.4, 1369.0), (-8886.5, 1392.2), ((-13.9, 13.9),)), ("PONT DE SEVRES", 33.1, (-8636.5, 2756.0), (-8899.7, 2874.7), ((-15.2, 15.2),)), ("quai du pont de Sèvres", 48.0, (-8600.9, 2740.0), (-8636.5, 2756.0), ()),
    ("viaduc de Sèvres", 28.4, (-8941.5, 2948.0), (-8958.7, 2980.7), ((-12.3, 12.3),)),
    ("PONT DAYDE", 11.0, (-7971.1, 3249.5), (-8060.7, 3426.8), ((-3.5, 3.5),)), ("PONT SEIBERT", 9.0, (-8125.3, 3531.2), (-8195.7, 3654.5), ((-2.8, 2.8),)),
    ("PONT DE BILLANCOURT", 34.8, (-7170.1, 3218.5), (-7129.4, 3333.4), ((-11.0, 11.5),)), ("pont de Billancourt sud", 34.8, (-7074.0, 3504.2), (-7056.6, 3557.0), ((-11.0, 11.5),)),
    ("pont de Joinville", 23.7, (8890.0, 3878.9), (9090.0, 3882.9), ((-7.0, 7.0),)), ("PLE DE CHARENTONNEAU", 3.5, (7162.6, 4264.0), (7158.6, 4353.0), ()))}
WIDE = ("quai du pont de Puteaux", "quai du pont de Sèvres")
DRY = {*WIDE, "viaduc de Sèvres"}
DECKS = shapely.union_all([LineString(q[1:3]).buffer(q[0] / 2, cap_style="flat") for q in SEINE.values()])
_quay = lambda name, u, v, w: [list(ops.substring(LineString(SEINE[name][1:3]), u, v).offset_curve(s).coords) for s in (w, -w)]
_under = lambda name, u, v: (lambda l, r: [l[0], l[-1], r[-1], r[0]])(*_quay(name, u, v, SEINE[name][0] / 2 + .05))
# The quays below them: metres along the bridge, from the abutment to the wall of the river, and the height of the street there.
UNDER = [(_under(name, u, v), floor) for name, u, v, floor in (("PONT DE NEUILLY", 5.0, 20.7, (28.3, 28.2)), ("PONT DE NEUILLY", 259.3, 243.8, (28.4, 28.4)), ("quai du pont de Puteaux", 2.0, 13.3, (26.4, 26.4)),
    ("PONT DE SURESNES", 1.0, 31.0, (29.7, 29.5)), ("PLE DE L'AVRE", 1.0, 45.0, (30.1, 29.8)), ("PONT DE SAINT-CLOUD", 0.4, 15.0, (29.2, 29.0)), ("PONT DE SAINT-CLOUD", 185.7, 169.8, (28.6, 28.4)),
    ("quai du pont de Sèvres", 10.0, 28.0, (31.7, 31.4)), ("PONT DE SEVRES", 0.2, 13.5, (29.6, 29.4)), ("PONT DE SEVRES", 277.0, 249.0, (30.9, 30.95)), ("PONT DE SEVRES", 249.0, 203.0, (30.95, 29.0)),
    ("PONT DAYDE", 1.0, 80.0, (30.6, 30.4)), ("PONT SEIBERT", 139.0, 76.0, (31.2, 29.2)), ("pont de Joinville", 190.0, 160.0, (35.5, 35.2)))]
UNDER.append((here((-8962.0, 2956.3), (-8930.4, 2957.3), (-8944.1, 2983.2), (-8971.4, 2974.1)), (31.22, 31.65)))
# The same quays beside their bridge, where its end fans out over them: the scan sees the bridge there, and `ends_of_bridges` in terrain.py lifted the quay up to it.
LOW = [Polygon((lambda l, r: [l[0], l[-1], r[-1], r[0]])(*_quay(name, u, v, SEINE[name][0] / 2 + 25))) for name, u, v in (("PONT DE NEUILLY", 5.5, 24.0), ("PONT DE NEUILLY", 259.2, 240.0), ("quai du pont de Puteaux", 2.0, 13.4),
    ("quai du pont de Sèvres", 10.0, 28.0), ("PONT DE SEVRES", 1.0, 16.0), ("PONT SEIBERT", 139.0, 78.0), ("PONT DAYDE", 1.0, 80.0))]
# Those of Saint-Cloud reach beyond both ends of the deck, but not in the middle: there the street goes on.
LOW += list(shapely.get_parts([LineString(here(*line)).buffer(40.5, cap_style="flat").difference(LineString(here(*past)).buffer(15.6, cap_style="flat")) for line, past in (
    (((-9076.0, 1368.4), (-9052.2, 1371.4)), ((-9077.0, 1368.3), (-9071.4, 1369.0))), (((-8905.4, 1389.8), (-8881.6, 1392.8)), ((-8886.5, 1392.2), (-8880.6, 1392.9))))]))
UNDER_STREETS = _ids(523078, 521801, 523052, 2003067202, 526653, 526655, 531104, 530245, 530193, 532952, 532932, 2205958678, 532931, 533023, 533976, 323991522, 533028, 358734449, 341562120, 351831790, 4410873, 528482,
    521868, 530206, 530239, 533954, 533971, 533986, 534000, 323991525, 323991527)
UNNAMED = {k: name for name, ids in (("PONT DE NEUILLY", (521804, 523058, 521806, 521807, 521878, 521877, 521885, 521881)), ("pont de Puteaux nord", (524791, 524812, 524755, 524761, 524797, 524756)),
    ("pont de Puteaux sud", (524757, 524752, 183679)), ("PONT DE SEVRES", (532969, 532934, 532950, 532967, 532928, 533026)), ("PONT DE SAINT-CLOUD", (530231, 530235)),
    ("pont de Billancourt sud", (535144, 535163)), ("pont de Joinville", (2489619057, 2489619059))) for k in _ids(*ids)}
ROADWAYS = {}                                                # those of WIDE have the streets of the register
LANDINGS = {"PLE DE L'AVRE": (28.0, 20.0), "PLE DE CHARENTONNEAU": (12.0, 12.0)}

# How high a deck lies at its two ends (m above the sea), where the smoothed scan takes the trees and the water beside a narrow one for it: that of the Avre sagged down to 1.5 m above the quay.
DECK_ENDS = {"PLE DE L'AVRE": (38.0, 36.7)}

# --- Water ----------------------------------------------------------------------------------------
# The Marne lies higher than the Seine: its reaches between the weirs of Saint-Maurice and of Joinville, from the west (x of the game) and the level (m above the sea).
MARNE = ((5727.0, 29.4), (8150.0, 33.9))
MARNE_AREA = box(657727, 6857000, 661900, 6859300)
JOINVILLE = box(661549, 6856000, 661900, 6857360)            # below the weir again: 29.4
# The lake in the park of Rothschild at Boulogne.
LAKES = [((643431.0, 6861410.0), 27.1)]


def marne(x, y, level):
    """The level of the Marne, where it flows."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    there = (x > 652000 + MARNE[0][0]) & (y < 6859300)
    up = np.where((x > 661549) & (y < 6857360), 29.4, np.where(x - 652000 >= MARNE[1][0], MARNE[1][1], MARNE[0][1]))
    return np.where(there, up, level)


# --- What is younger than 1984 --------------------------------------------------------------------
# La Défense: the Grande Arche and what came after it, the towers Hekla, EDF, Majunga, Cœur Défense, D2, Saint-Gobain and The Link. And a few large ones elsewhere: the concert hall on the Ile Seguin, offices in Billancourt and Saint-Cloud.
LATER = (357971183, 2205929204, 2205929195, 2205929043, 445883, 445886, 444665, 444664, 444660, 444657, 390038, 241390038, 257873815, 241395679, 257873813, 257873818, 243390929, 318527601, 321125204, 356584703,
    2205929134, 2498090000, 2498090124, 2498089996, 2498090031, 2498089975, 2498090001, 2498090040, 2498090069, 321125208, 356584709, 2334478391, 2202180145, 356579560, 356579561,
    # La Défense: the Faubourg de l'Arche, Hekla, Trinity, Carpe Diem, Alto and Majunga. The register dates two of them by what stood there before. None is on the photos of 2003, but for the first row.
    241393391, 241395446, 241395708, 252619812, 242620740, 2498090099,
    321125708, 357971182, 2205929087, 321125217, 356584736, 2005212392, 356584707, 2003116248, 321288811, 356599643, 356599644, 356599645, 356599646, 356599647,
    # What stands today in the orchards of Montreuil, in the woods, on open ground and over the railways.
    2005316801, 2498127743, 2498127745, 2203392889, 2319296890, 2206220626, 2321961482, 2244759569, 2206220791, 2205929213, 2206220548, 2498126545, 2206299151)
# Towers of the first and second generation at La Défense, which the register dates by their last refit: as high as they are. And the one of UAP, 159 m, which was raised to 229 m since (First).
TOWERS = {241395624: None, 241395710: None, 241389312: None, 241389832: None, 241389206: None, 241389230: None, 241389833: None, 241621582: None, 241396773: None, 241397853: None, 444666: None, 241396785: 159.0,
    241396781: None, 243390919: None, 2202268307: 12.0}

# --- Gardens --------------------------------------------------------------------------------------
OTHER_GARDENS, MEADOWS = (), []
