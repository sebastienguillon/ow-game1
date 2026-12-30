"""The south of the city as it was in 1984, from the Porte de Vanves over Montrouge, Gentilly and the Porte d'Italie to the bridges of Charenton. Tables for ground.py, of the same
kinds as those of west.py and north_east.py.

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
# From the Porte de Brancion to the Seine, the motorways A6a and A6b that leave it, and the A4 along the river at Charenton. No traffic on the slip roads here either.
OPEN = shapely.union_all([box(648540, 6856800, 655290, 6858590), box(655290, 6856800, 657800, 6858700)])
DUG = Polygon()
BRIDGES = [(*here(a, b), w, *ends) for a, b, w, *ends in (
    ((-2730.2, 3367.2), (-2770, 3399.2), 27.5), ((-2343.3, 3545.8), (-2306.5, 3515.9), 50.3), ((-1857.1, 3674.1), (-1828.9, 3738.9), 50.0),            # Avenue Georges Lafenestre, Porte de Châtillon, Porte de Montrouge
    ((-1620.3, 3760.8), (-1630.5, 3784.4), 25.0), ((-1514.7, 3837.2), (-1518.0, 3788.0), 39.7),                                                   # Rue de la Légion Étrangère, Porte d'Orléans
    ((1003.6, 4250.5), (1010.8, 4283.8), 24.5), ((1053, 4256), (1060.5, 4289), 18.8), ((1083.5, 4260), (1090.3, 4291.4), 18.6),       # Porte d'Italie
    ((1485.2, 4097.0), (1510.0, 4143.0), 42.9, (59.0, 59.2)), ((1995, 3908), (1957.5, 3879), 37.0),                                               # Porte de Choisy, Porte d'Ivry
    ((4861.2, 4086.4), (4847.1, 4132.8), 10.9), ((5391.7, 4177.5), (5390.4, 4127.0), 32.0, (39.0, 38.5)))]                                        # the way to the Ile Martinet, Pont de Charenton
_walls = [
    ([(3253.5, 3049.7), (3261.5, 3050.9), (3269.4, 3052.0)], [(3261.5, 3050.9, 7.6, 33.1)]),        # a slip road under the ring road at the Quai de Bercy
    ([(3303.9, 3145.9), (3298.5, 3151.7), (3293.1, 3157.6)], [(3298.5, 3151.7, 7.6, 28.4)]),
    ([(-2782.0, 3391.2), (-2771.1, 3382.4), (-2760.0, 3373.5), (-2751.4, 3366.6)], [(-2771.1, 3382.4, 13.0, 60.8), (-2760.0, 3373.5, 13.0, 60.7)]),
    ([(-2717.5, 3374.6), (-2729.2, 3384.0), (-2740.1, 3392.8), (-2748.7, 3399.7)], [(-2729.2, 3384.0, 13.0, 60.8), (-2740.1, 3392.8, 13.0, 60.5)]),
    ([(-2365.9, 3531.8), (-2358.5, 3525.7), (-2347.3, 3516.7), (-2343.7, 3513.7)], [(-2358.5, 3525.7, 13.0, 59.8), (-2347.3, 3516.7, 13.0, 59.5)]),
    ([(-2284.0, 3530.0), (-2291.7, 3536.3), (-2302.7, 3545.2), (-2306.2, 3548.1)], [(-2291.7, 3536.3, 13.0, 59.9), (-2302.7, 3545.2, 13.0, 59.6)]),
    ([(-3987.4, 2959.5), (-3984.1, 2953.1), (-3978.2, 2941.9), (-3976.2, 2938.0)], [(-3984.1, 2953.1, 13.0, 52.2), (-3978.2, 2941.9, 13.0, 52.0)]),                  # below the Place des Insurgés de Varsovie
    ([(-3894.4, 2971.9), (-3896.8, 2978.2), (-3901.3, 2989.4), (-3903.8, 2995.7)], [(-3896.8, 2978.2, 13.0, 52.5), (-3901.3, 2989.4, 13.0, 52.6)]),
    ([(-1868.8, 3710.0), (-1871.8, 3703.1), (-1877.7, 3689.2), (-1880.5, 3682.7)], [(-1871.8, 3703.1, 13.0, 64.1), (-1877.7, 3689.2, 13.0, 63.8)]),
    ([(-1818.8, 3699.6), (-1815.2, 3707.8), (-1809.4, 3721.7), (-1806.2, 3729.2)], [(-1815.2, 3707.8, 13.0, 64.0), (-1809.4, 3721.7, 13.0, 64.2)]),
    ([(-1642.9, 3781.6), (-1640.2, 3775.4), (-1634.8, 3762.8), (-1632.2, 3756.8)], [(-1640.2, 3775.4, 13.0, 66.6), (-1634.8, 3762.8, 13.0, 66.3)]),
    ([(-1608.6, 3765.2), (-1611.0, 3770.9), (-1616.5, 3783.6), (-1618.4, 3787.9)], [(-1611.0, 3770.9, 13.0, 66.2), (-1616.5, 3783.6, 13.0, 66.5)]),
    ([(-1535.9, 3817.2), (-1536.3, 3811.2), (-1537.3, 3796.7), (-1538.2, 3783.3)], [(-1536.3, 3811.2, 13.0, 66.1), (-1537.3, 3796.7, 13.0, 65.8)]),
    ([(-1497.0, 3804.9), (-1496.6, 3810.9), (-1495.1, 3833.4)], [(-1496.6, 3810.9, 13.0, 66.1), (-1495.7, 3824.9, 13.0, 66.4)]),
    ([(1980.3, 3873.2), (1986.6, 3878.1), (2003.9, 3891.5), (2010.6, 3896.7)], [(1986.6, 3878.1, 13.0, 56.4), (2003.9, 3891.5, 13.0, 56.4)]),
    ([(1972.0, 3913.6), (1966.9, 3909.6), (1949.5, 3896.2), (1941.6, 3890.1)], [(1966.9, 3909.6, 13.0, 56.6), (1949.5, 3896.2, 13.0, 56.8)]),
    ([(4842.6, 4128.9), (4845.8, 4118.3), (4852.1, 4097.7), (4855.0, 4088.2)], [(4845.8, 4118.3, 13.0, 30.9), (4852.1, 4097.7, 13.0, 31.2)]),
    ([(4865.7, 4090.3), (4862.7, 4100.3), (4856.2, 4121.5), (4853.0, 4132.0)], [(4862.7, 4100.3, 13.0, 31.1), (4856.2, 4121.5, 13.0, 30.8)]),
    ([(1509.1, 4096.2), (1515.5, 4108.1), (1523.6, 4123.1), (1528.8, 4132.8)], [(1515.5, 4108.1, 13.0, 53.3), (1523.6, 4123.1, 13.0, 53.0)]),
    ([(-875.7, 4131.6), (-871.7, 4127.8), (-867.7, 4124.0)], [(-871.7, 4127.8, 13.0, 74.3)]),
    ([(1489.9, 4151.0), (1485.4, 4142.6), (1477.1, 4127.3), (1469.5, 4113.2)], [(1485.4, 4142.6, 13.0, 52.6), (1477.1, 4127.3, 13.0, 53.0)]),
    ([(5376.5, 4163.8), (5376.2, 4154.9), (5375.5, 4137.8), (5375.0, 4126.3)], [(5376.2, 4154.9, 13.0, 30.5), (5375.5, 4137.8, 13.0, 30.7)]),
    ([(5405.6, 4126.7), (5406.1, 4138.2), (5406.8, 4155.6), (5407.2, 4164.6)], [(5406.1, 4138.2, 13.0, 30.9), (5406.8, 4155.6, 13.0, 30.8)]),
    ([(-799.1, 4148.3), (-795.6, 4141.6), (-791.7, 4134.1)], [(-795.6, 4141.6, 13.0, 72.2)]),
    ([(-551.7, 4166.3), (-552.1, 4170.3), (-552.6, 4176.8)], [(-552.1, 4170.3, 5.6, 68.2)]),
    ([(-592.0, 4185.3), (-592.1, 4190.3), (-592.2, 4197.7)], [(-592.1, 4190.3, 5.6, 68.2)]),
    ([(-685.0, 4215.5), (-696.6, 4218.7), (-704.3, 4220.8)], [(-696.6, 4218.7, 13.0, 68.8)]),
    ([(-647.6, 4227.6), (-656.6, 4222.1), (-663.0, 4218.2)], [(-656.6, 4222.1, 5.6, 68.0)]),
    ([(-697.0, 4240.4), (-706.0, 4240.6), (-712.0, 4240.7)], [(-706.0, 4240.6, 13.0, 68.7)]),
    ([(1092.3, 4246.3), (1091.3, 4252.8), (1089.9, 4261.7)], [(1091.3, 4252.8, 13.0, 54.1)]),
    ([(997.4, 4279.7), (996.2, 4274.2), (995.3, 4270.0), (992.3, 4256.2), (990.6, 4248.4)], [(996.2, 4274.2, 13.0, 54.0), (992.3, 4256.2, 13.0, 54.0)]),
    ([(1016.6, 4252.8), (1018.0, 4259.2), (1021.1, 4273.3), (1021.4, 4275.0), (1023.6, 4285.3)], [(1018.0, 4259.2, 13.0, 54.4), (1021.1, 4273.3, 13.0, 54.5)]),
    ([(1050.3, 4286.5), (1048.1, 4276.8), (1044.8, 4262.3), (1043.0, 4254.4)], [(1048.1, 4276.8, 13.0, 54.8), (1044.8, 4262.3, 13.0, 54.6)]),
    ([(1063.0, 4257.7), (1064.6, 4264.5), (1067.9, 4279.2), (1070.5, 4290.4)], [(1064.6, 4264.5, 13.0, 54.7), (1067.9, 4279.2, 13.0, 54.9)]),
    ([(1080.4, 4289.8), (1078.4, 4280.5), (1075.2, 4265.6), (1073.8, 4259.2)], [(1078.4, 4280.5, 13.0, 55.0), (1075.2, 4265.6, 13.0, 54.8)]),
    ([(1090.3, 4247.7), (1094.7, 4267.7), (1098.0, 4282.9), (1099.9, 4291.7)], [(1094.7, 4267.7, 13.0, 54.8), (1098.0, 4282.9, 13.0, 55.0)]),
    ([(932.1, 4266.1), (932.3, 4275.1)], [(932.3, 4275.1, 13.0, 53.2)]),
    ([(-705.7, 4328.1), (-710.0, 4327.0), (-717.8, 4325.1)], [(-710.0, 4327.0, 5.6, 61.7)]),
    ([(740.7, 4339.0), (737.1, 4337.1), (727.3, 4332.2), (724.3, 4330.5)], [(737.1, 4337.1, 8.6, 44.0), (727.3, 4332.2, 8.6, 44.0)]),
    ([(625.2, 4506.1), (632.9, 4510.8), (642.1, 4515.8), (645.8, 4517.5), (648.8, 4519.3)], [(632.9, 4510.8, 13.0, 47.0), (645.8, 4517.5, 5.6, 47.2)]),
    ([(4912.0, 4082.5), (4930.0, 4083.6), (4955.0, 4082.0)], [(4930.0, 4083.6, 6.0, 31.4)]),                                                      # the Quai des Carrières over a slip road
    ([(4958.0, 4094.5), (4952.2, 4095.2), (4945.0, 4096.0), (4915.0, 4097.0)], [(4952.2, 4095.2, 6.0, 30.7)]),
    # The motorway goes on to the Quai de Bercy below the slip roads of the ring road, and the quay below Rue de Dijon.
    ([(3181.8, 3017.5), (3185.4, 3013.5), (3191.3, 3006.8), (3195.0, 3002.7)], [(3185.4, 3013.5, 7.6, 27.5), (3191.3, 3006.8, 7.6, 27.3)]),
    ([(3341.2, 3143.2), (3336.6, 3146.1), (3331.8, 3149.2), (3330.6, 3145.7), (3326.4, 3148.5), (3322.0, 3151.4)], [(3336.6, 3146.1, 7.6, 30.0), (3326.4, 3148.5, 7.6, 29.9)]),
    ([(2922.4, 2679.8), (2928.2, 2675.0), (2933.9, 2670.1)], [(2928.2, 2675.0, 11.1, 28.9)]), ([(2962.0, 2704.6), (2956.1, 2709.2), (2950.1, 2713.7)], [(2956.1, 2709.2, 11.1, 29.6)])
]
WALLS = [LineString(here(*line)) for line, _ in _walls]
# Between a street and what lies beside it: a slip road at the Porte d'Italie, the Parc Kellermann, the railway at Vanves, the street below Avenue Pierre Masse, the ring road's slip roads, the yards of Ivry.
WALLS += [LineString(here(*line)) for line in (((1104, 4288), (1120, 4293.5), (1140, 4295.5), (1228, 4297.5)), ((545, 4096), (573, 4118), (597, 4138), (612, 4152), (622, 4168)), ((-3349, 3231), (-3336.5, 3217.8), (-3328, 3220.5), (-3316, 3225.8), (-3304, 3231), (-3296, 3234.5)),
    ((-2400, 3479.7), (-2413, 3475.8), (-2430, 3470)), ((-988.3, 3972), (-1003.6, 4010.5)), ((-974, 3982), (-990, 4019.5)), ((838, 4261), (850, 4262.6), (876.5, 4265.2)),
    ((652, 4268.5), (664, 4271), (671, 4274), (678, 4277.5), (686, 4284.5), (692, 4290.5)), ((-1870.2, 3706.9), (-1879, 3706.3), (-1886.5, 3707.5)),
    ((4852.3, 4132), (4855.5, 4133.6), (4870, 4138), (4882, 4141.8)), ((3064, 3807.5), (3072, 3802.5), (3079, 3798.2), (3084, 3794.6), (3092, 3790.6), (3100, 3787.5)),
    ((534, 4102.4), (543.5, 4107.5), (563.3, 4118.5), (577, 4126.5)),
    # The ramps of the bridges of Conflans, and the quay on the island of Alfortville.
    ((3927.6, 3671.3), (3931, 3662), (3936, 3653), (3941, 3643.5), (3946.5, 3634), (3950, 3629.5)), ((3914.6, 3665), (3915.5, 3659), (3921.5, 3652.5), (3927, 3643)),
    ((4083, 3689.5), (4073, 3700), (4063.5, 3709.7), (4054.5, 3719.5), (4049, 3726)), ((3905.5, 3969), (3903.2, 3970.6), (3904.4, 3973.2)), ((3893.5, 3961), (3887, 3961.3), (3880, 3959.5)),
    ((4767.3, 4536), (4763, 4546), (4762.3, 4556), (4760.5, 4566), (4757.6, 4576), (4756.6, 4586), (4755.5, 4594)))]
MOUTHS = [(west._arch(line, x, z, w + 1.4), w, 5.3 if w > 8 else 4.6, floor) for line, arches in _walls for x, z, w, floor in arches]

# The cover between the Porte de Brancion and the Porte de Vanves is of 2008. Before, the ring road lay open there: a trench from Rue Julia Bartet to the avenue, and another one from the
# avenue to where it lies open today. The piece below the railway stays covered.
_ring = LineString(here((-3270.5, 3202), (-3068, 3273.7), (-3041.5, 3283)))
_trenches = [ops.substring(_ring, 58, 172), ops.substring(_ring, 202, _ring.length)]
_floor = lambda x, y: np.interp(x, (648570, 648778, 648895, 648960), (55.0, 57.3, 60.3, 62.1))
TRENCHES = [l.buffer(18.3, cap_style="flat", join_style="mitre") for l in _trenches]
SLIPS = [(g, _floor) for g in TRENCHES]
WALLS += [l.offset_curve(s, join_style="mitre") for l in _trenches for s in (18.3, -18.3)]


def _end(line, at, side):
    """The wall across a trench, and its two arches. side: 1 if the road goes on from there along the line."""
    p, q = (np.array(line.interpolate(min(max(at + e, 0), line.length)).coords[0]) for e in (-1, 1))
    d = (q - p) / np.hypot(*(q - p)) * side
    c, left = np.array(line.interpolate(at).coords[0]), np.array([-d[1], d[0]])
    arches = [LineString([c + left * (m - 8.0) * -1, c + left * (m + 8.0) * -1]) for m in (-9.2, 9.2)]             # wide enough for the slip road beside the lanes
    return LineString([c + left * 18.3, c - left * 18.3]), [(a, 14.6, 5.3, float(_floor(c[0], c[1]))) for a in arches]


for _line, _at, _side in ((_trenches[0], 0, 1), (_trenches[0], _trenches[0].length, -1), (_trenches[1], 0, 1)):
    _wall, _arches = _end(_line, _at, _side)
    WALLS.append(_wall)
    MOUTHS += _arches

# Slip roads and the motorway below a street or a bridge, through arches of their own.
MOUTHS += [(LineString(here(*q)), w, 4.6, floor) for q, w, floor in (
    (((997.3, 4279.4), (995.1, 4269.1)), 8.0, 54.1), (((1020.4, 4269.8), (1022.4, 4280.0)), 8.0, 54.5),                                               # Porte d'Italie
    (((-3254.5, 3234.1), (-3250.7, 3224.6)), 8.0, 55.8), (((-3220.1, 3233.3), (-3223.5, 3242.9)), 8.0, 56.0),                                         # Porte de Vanves
    (((3358.3, 3142.7), (3347.7, 3142.1)), 8.0, 29.5), (((3345.5, 3121.1), (3355.7, 3117.5)), 8.0, 29.0),                                             # Quai d'Ivry
    (((3880.5, 3733.2), (3889.8, 3714.6)), 18.0, 33.6), (((3902.3, 3722.3), (3892.9, 3740.8)), 18.0, 33.6), (((4000.9, 3800.0), (4012.5, 3782.7)), 18.0, 33.6), (((4025.4, 3789.3), (4013.8, 3806.7)), 18.0, 33.6), # the motorway below both Ponts de Conflans
    (((4036.2, 3773.2), (4024.6, 3790.6)), 18.0, 33.3), (((4011.6, 3784.0), (4023.2, 3766.7)), 18.0, 33.2), (((3911.1, 3704.8), (3901.8, 3723.3)), 18.0, 33.1), (((3889.2, 3715.8), (3898.6, 3697.2)), 18.0, 33.1),
    (((4039.5, 3768.2), (4035.8, 3773.8)), 5.6, 32.9), (((4023.8, 3765.8), (4027.5, 3760.2)), 5.6, 33.0))]

# Streets on bridges over the railways, whose ground the scan does not have, or below a railway on its embankment, where the scan has the embankment: from, to, width, the heights of the ends.
RAMPS = [(*here(a, b), w, ends) for a, b, w, ends in (
    ((4497.3, 3448.0), (4463.9, 3497.8), 15.0, (51.6, 53.0)), ((4346.3, 3367.5), (4290.1, 3445.3), 15.0, (51.3, 50.1)),                           # Charenton: Rue du Président Kennedy, Avenue de la Liberté,
    ((4714.6, 3629.0), (4681.5, 3663.8), 15.0, (49.7, 48.0)), ((4858.6, 3792.9), (4838.9, 3830.0), 15.0, (45.4, 44.1)),                           # Rue des Bordeaux, Rue Victor Hugo
    ((3065.7, 3798.8), (2910.2, 3897.2), 16.0, (37.6, 38.5)), ((3288.0, 4420.3), (3248.0, 4445.0), 20.0, (39.9, 39.2)), ((3248.0, 4445.0), (3226.5, 4468.7), 20.0, (39.2, 38.4)),        # Ivry: Rue Victor Hugo, Avenue Georges Gosnat
    ((2500.0, 3274.5), (2592.0, 3237.0), 34.0, (42.9, 42.7)),                                                                                     # Boulevard du Général Jean Simon
    ((-5593.8, 4444.0), (-5593.1, 4480.0), 14.0, (83.9, 84.0)), ((-5806.5, 4461.4), (-5821.5, 4513.3), 16.0, (90.0, 90.1)),                       # Issy
    ((-3624.6, 4380.8), (-3592.1, 4357.5), 14.0, (71.7, 70.8)), ((-3378.2, 4731.1), (-3355.0, 4698.5), 20.0, (76.1, 75.1)),                       # below: Rue Guy Moquet, Avenue Pierre Brossolette,
    ((714.0, 3748.5), (734.0, 3770.5), 6.0, (49.3, 53.5)),                                                                                        # beside Boulevard Kellermann, on a slope
    ((3445.4, 4641.5), (3406.0, 4668.0), 12.0, (30.4, 30.4)), ((3406.0, 4668.0), (3372.0, 4691.8), 12.0, (30.4, 31.4)),                           # Rue Denis Papin
    ((4903.0, 4090.0), (4968.0, 4086.5), 15.0, (36.8, 35.1)), ((5323.0, 4174.6), (5371.0, 4174.4), 17.0, (35.5, 39.0)), ((-1886.0, 3713.5), (-1862.0, 3716.0), 14.0, (70.3, 70.2)), ((1228.0, 4302.5), (1130.0, 4300.5), 8.0, (60.3, 60.9)), ((1130.0, 4300.5), (1095.0, 4292.5), 8.0, (60.9, 61.5)))]         # Quai des Carrières, Porte d'Italie

# All of these differ from the ground around by more than a building site may (`Levels.strange`), and so does the street that dives under Avenue Pierre Masse.
SURE = [(LineString([a, b]), w / 2) for a, b, w, _ in RAMPS] + [(LineString(here((-977.5, 3966), (-1000.5, 4031))), 7.5)]

# Footbridges over the ring road and the motorway, drawn by overpasses.py: between the Cité universitaire and Gentilly, and at the Chaperon Vert.
OVER = [(*here(a, b), w, z) for a, b, w, z in (((-917.5, 4097.6), (-875.5, 4056.0), 3.5, 84.9), ((-706.2, 4220.5), (-689.4, 4166.3), 4.9, 82.2),
    ((-724.5, 4545.4), (-742.8, 4546.2), 3.2, 79.3), ((-751.7, 4546.5), (-769.8, 4547.3), 3.2, 79.6))]

# The ring road's viaduct at Rue Bruneseau: in the register these pieces lie on the ground, and the scan has the deck for a hill.
VIADUCT = {2005132559, 2005132562, 2005132566, 2205739562}
_hill = Polygon(here((2940, 3196), (2962, 3180), (2998, 3180), (3012, 3203), (3019, 3216), (3019, 3228), (3000, 3238), (2990, 3245), (2975, 3245), (2955, 3238), (2940, 3232), (2934, 3214)))

# Streets built since, by their numbers in the register. The Fort d'Issy was the army's until 2009.
GONE = {343048036, 356587971, 343048033, 258241115, 258241112, 258241114, 343048038, 2223872372,
    229551058,                                                           # the way into an underground car park at Vanves
    2223538476, 2489933182, 2489788749, 2489788752, 2489788747,          # Avenue de l'Industrie and Rue du 17 Octobre 1961, through the works of Ivry
    330316674, 2101617399,                                               # Allée Paris-Ivry, through the junction of the ring road
    247070517, 4410478, 4410477, 4410486, 4411051,                       # slip roads at the bridges of Conflans and Charenton: their decks lay across those of the bridges
    4411626, 293989014, 2498977232, 4411054, 4411621,
    2496155027, 207362, 322587713, 207365}                               # Avenue Ernest Reyer in four pieces at the Porte d'Orléans: see OURS
# These lead under a house, or into one.
NOT_FOR_CARS = tuple("TRONROUT%016d" % k for k in (536076, 534536, 206856, 224678783, 240167578, 292572926, 2002161724, 2492243195, 537241, 538403, 351834300, 534891, 2002161614,
    2207099378, 2207099380,
    207347, 207348, 2321989184,                                          # through the bus station at the Porte d'Orléans
    2496155398, 2496155407, 2499837641, 208223,                          # lanes of today for buses and bicycles: Quai Marcel Boyer, Rue Jacques Destrée
    208208, 4412520, 4412518, 4412521, 4412490,                          # beside another street at the Porte d'Italie
    224663345, 224663347, 4413451,                                       # around a car park in Ivry
    312636220, 311996308,                                                # Avenue Georges Gosnat, a stub before the tunnel under the houses
    247070525, 2321353999,                                               # the Passage de l'Arcade and the low quay at the bridges of Conflans and Ivry
    229551242, 536156, 4411087,                                          # ramps and yards in Malakoff, Châtillon and Ivry
    240167162,                                                           # below the motorway at Conflans
    357374926, 357374927,                                                # a second way across Boulevard Jourdan, 28 m from the first
    517255,                                                              # Rue Gustave Eiffel in Asnières: the only way into a quarter whose ways out lie beyond the map
    2002161617, 2002161620, 2002161618, 2002161616))                     # a square in Clamart, laid out anew
# Junctions in two halves (`ONE` in roads.py): the Porte d'Ivry, Boulevard Jourdan, Rue Bruneseau, Le Kremlin-Bicêtre, the Quai des Carrières, Avenue Georges Gosnat, Malakoff, Montrouge, Vanves and the Pont des Vignerons.
ONE = tuple("TRONROUT%016d" % k for k in (207570, 207319, 322520199, 317831975, 4414426, 4414414, 240167576, 4411649, 4411668, 4413387, 4413382, 2498479592, 536024, 536035, 535969, 534777, 537644, 537640,
    537617, 537620, 2204268161))
# One-way streets of today that lead into a quarter whose other ways out lie beyond the map: Rue Louis Rousseau and Rue Voltaire in Ivry.
BOTH_WAYS = tuple("TRONROUT%016d" % k for k in (4414315, 4414313, 4414320))
EMPTY, GAPS, SCRUBBED, PAVING = set(), [], [_hill], [g.buffer(-.5, join_style="mitre") for g in TRENCHES]
SCRUBBED += TRENCHES
# What is left of today's slip roads at the bridge of Conflans.
LEVELLED = [_hill] + [Polygon(here(*c)) for c in (((3890, 3677), (3909, 3677), (3897, 3700), (3888, 3697)), ((3915, 3697), (3927, 3696), (3927, 3716), (3908, 3716)))]
# Walls across a street or beside it: below the Parc Kellermann, along the railway at Vanves, at the Porte d'Orléans, a low quay at Alfortville, and Rue Jacques Destrée's lower lane for buses.
SCRUBBED += [Polygon(here(*c)) for c in (((537, 4100), (545, 4096), (573, 4118), (597, 4138), (590, 4135.5), (562.6, 4118.6), (547.5, 4109)),
    ((-3345, 3212.8), (-3322, 3220.5), (-3296, 3230.8), (-3285, 3234.5), (-3287, 3240.5), (-3300, 3237), (-3356, 3221.5), (-3353, 3210)),
    ((-1537.5, 3790), (-1526, 3790), (-1526, 3798.5), (-1537.3, 3798.5)),
    ((4755, 4530), (4767, 4530), (4767, 4536), (4767.5, 4546), (4764, 4556), (4760.8, 4571.8), (4757, 4590), (4755.7, 4604), (4752, 4604), (4752.5, 4580)))]
PAVING.append(Polygon(here((-1534.2, 3790), (-1526, 3790), (-1526, 3798.5), (-1533.7, 3798.5))))
SCRUBBED.append(LineString(here((600.5, 4162.5), (636.8, 4192.8), (681.5, 4241.6))).buffer(2.8, cap_style="flat"))
# The foot of the walls between the ramps at Conflans and the streets below them, which the survey draws as one: without it the walls were dropped and the ramp ran down across the lanes.
SCRUBBED += [LineString(here(*c)).buffer(.8, cap_style="flat") for c in (((3929.5, 3666), (3931, 3662), (3936, 3653), (3941, 3643.5), (3946.5, 3634), (3950, 3629.5)),
    ((4083, 3689.5), (4073, 3700), (4063.5, 3709.7), (4054.5, 3719.5), (4049, 3726)))]
# Boulevard Masséna's southern roadway where a yard of 1984 reached over it.
PAVING.append(LineString(here((2505, 3283.3), (2535, 3269.5))).buffer(4.2, cap_style="flat"))
OURS = [(name, here(*line), lanes, wide, both) for name, line, lanes, wide, both in (("Avenue Ernest Reyer", ((-1605.1, 3561.2), (-1584.0, 3568.9), (-1566.7, 3575.0)), 3, 10.5, True),)]
# The end of Rue Jacques Destrée's way up to the Porte d'Italie, with a wall across it in the survey.
_destree = LineString(here((760.3, 4264.2), (772.0, 4260.4), (784.6, 4258.7), (800.0, 4260.4)))
SCRUBBED.append(_destree.buffer(3.8, cap_style="flat"))
PAVING.append(SCRUBBED[-1])
# Avenue André Rivoire, a street through the Cité universitaire: the survey has it as one of its drives.
_rivoire = LineString(here((-884, 3696), (-920.5, 3811), (-937.2, 3861.9), (-958.1, 3917.6), (-983, 3981)))
SCRUBBED.append(_rivoire.buffer(6.2, cap_style="flat", join_style="mitre"))
PAVING.append(_rivoire.buffer(3.7, cap_style="flat", join_style="mitre"))

# --- Bridges --------------------------------------------------------------------------------------
# As in west.py. The two bridges of Conflans have one name in the register and go on over the motorway and the quay, and the footbridge to Charenton bends at its pier. Two cross a street
# instead of water (DRY): Boulevard Kellermann the Poterne des Peupliers, a gate in the last city wall, and Avenue Pierre Masse the street into Gentilly.
SEINE = {name: (width, *here(a, b), ways) for name, width, a, b, ways in (
    ("pont de Conflans aval", 14.5, (3798.8, 3911.3), (3921.5, 3668.0), ((-5.2, 5.2),)), ("pont de Conflans amont", 14.5, (3899.5, 3965.0), (4047.0, 3744.0), ((-5.2, 5.2),)),
    ("PONT D'IVRY", 20.0, (4617.5, 4473.9), (4758.5, 4474.8), ((-6.0, 6.0),)), ("PONT DE CHARENTON", 32.0, (5392.3, 4263.0), (5391.7, 4177.5), ((-11.0, 11.0),)),
    ("passerelle d'Ivry", 3.5, (4427.5, 4192.5), (4450.8, 4121.9), ()), ("passerelle de Charenton", 3.5, (4450.8, 4121.9), (4506.0, 4044.0), ()), ("PLE D'ALFORTVILLE", 3.0, (4914.2, 4321.0), (4922.3, 4231.6), ()),
    ("pont des Peupliers", 35.2, (484.0, 3724.9), (438.0, 3724.9), ((-11.6, .6),)), ("pont Pierre Masse", 10.5, (-1009.5, 4016.5), (-987.0, 4027.4), ((-3.7, 3.7),)))}
DRY = {"pont des Peupliers", "pont Pierre Masse"}
DECKS = shapely.union_all([LineString(q[1:3]).buffer(q[0] / 2, cap_style="flat") for q in SEINE.values()])
# The streets below those two, as far as the deck: the survey has a curb across them there.
_below = [g for line in (((463.1, 3705.5), (464.0, 3746.5)), ((-1004.0, 4044.5), (-998.8, 4028.0), (-983.0, 3981.0)))
    for g in shapely.get_parts(LineString(here(*line)).buffer(3.7, cap_style="flat", join_style="mitre").difference(DECKS))]
SCRUBBED += _below
PAVING += _below
SCRUBBED.append(Polygon(here((-3204.0, 3198.4), (-3199.2, 3197.0), (-3199.2, 3201.5), (-3203.0, 3202.6))))          # the end of a wall on the edge between two sheets, Porte Brancion
_quay = lambda name, u, v, w: [list(ops.substring(LineString(SEINE[name][1:3]), u, v).offset_curve(s).coords) for s in (w, -w)]
_under = lambda name, u, v: (lambda l, r: [l[0], l[-1], r[-1], r[0]])(*_quay(name, u, v, SEINE[name][0] / 2 + .05))
UNDER = [(_under(name, u, v), floor) for name, u, v, floor in (("pont de Conflans aval", 1.0, 42, (32.2, 31.6)), ("pont de Conflans amont", 1.0, 26, (32.3, 32.0)), ("PONT D'IVRY", 4.0, 16, (31.75, 31.75)),
    ("pont de Conflans aval", 272, 245, (33.7, 33.0)), ("pont de Conflans aval", 245, 222, (33.0, 33.0)), ("pont de Conflans aval", 222, 178.4, (33.0, 33.9)),
    ("pont de Conflans amont", 265.2, 245, (34.1, 33.6)), ("pont de Conflans amont", 245, 228, (33.6, 33.1)), ("pont de Conflans amont", 228, 175, (33.1, 33.9)),
    ("pont des Peupliers", 14, 27, (38.0, 38.0)), ("pont Pierre Masse", 6, 21, (76.45, 76.45)))]
UNDER_STREETS = tuple("TRONROUT%016d" % k for k in (2000243657, 311996348, 4413339, 240167883, 2207004928, 247070524, 2478349105, 4410468, 4410460, 4410459, 247070523, 247070518, 247070519, 247070522, 240167177, 240165522,
    229901579, 208325, 2276210118))
UNNAMED = {"TRONROUT%016d" % n: name for name, ids in (("pont de Conflans aval", (4410484, 2000243639, 4410470, 2499240528)), ("pont de Conflans amont", (4411042, 4411044, 2478349104, 4411046, 4410472)),
    ("passerelle d'Ivry", (224575589,)), ("passerelle de Charenton", (313495695,))) for n in ids}
ROADWAYS = {}
LANDINGS = {"PLE D'ALFORTVILLE": (8.0, 5.0), "passerelle d'Ivry": (8.0, 0.0), "passerelle de Charenton": (0.0, 10.0)}

# --- What is younger than 1984 --------------------------------------------------------------------
LATER = (2321958950,                                                     # the new incinerator of Ivry, of 2023: the one of 1969 still stands beside it
    2498479771, 2498479870, 334846866, 334846950,                                                 # blocks of flats on the ground of the works of Ivry and of the sheds of Charenton
    # Boulevard Masséna and Rue Bruneseau: towers and blocks inside the junction of the ring road.
    2496155150, 2322758644, *(2205739500 + n for n in (22, 24, 25, 26, 29, 34, 35, 36, 37, 38)), 2340583629, 2496155146, 2496155216, 2496155262, 2322758643, 241915453, 2011655128, 2496155196, 2496155187, 2496155246, 2322758646,
    2322758671, 2322758669, 2496154951, 2011652838, 2496154967, 2496154986,                       # houses of students added to the Cité universitaire
    356563403, 241904517, 241904193, 241904528, 241904733,                                        # on the slab over the Petite Ceinture at the Place de Rungis
    244335842, 244335855, 244335845,                                                              # the mall in the works of Ivry, across Rue Westermeyer
    4304030, 229898942,                                                                           # Chinagora, the pagodas at the confluence, of 1992
    # Towers of flats in Ivry and Charenton, and a hotel.
    2321961876, 2206220424, 2498479900, 2498479917, 2498479709, 2498479810, 2498479814, 2498479809, 2498479334, 2223588635, 2498479869)

# --- Gardens --------------------------------------------------------------------------------------
GARDENS, OTHER_GARDENS = {}, ()
# The Cité universitaire: the drives between its houses made asphalt of all its lawns. But for the court and the terrace of the Maison internationale.
CITE = Polygon(here((-960, 3690), (-870, 3690), (-150, 3895), (-150, 4190), (-640, 4176), (-760, 4152), (-900, 4060), (-985, 3975)))
NO_SHOPS = CITE.buffer(12)                                              # students live there
MEADOWS = [CITE
    .difference(shapely.union_all([Polygon(here((-612, 3790), (-548, 3808), (-568, 3890), (-640, 3868))), Polygon(here((-672, 3942), (-664, 3920), (-570, 3950), (-578, 3972)))]))]
# Where the river's bed is no bed in the scan: 2 to 3 m above the water, at the confluence. And at the edge of the scan by the Pont d'Asnières, whose deck it joins to the bank with slopes over the water.
SHOAL = shapely.union_all([Polygon(here((3800, 3820), (3960, 3860), (4080, 3790), (4600, 3960), (4600, 4260), (4300, 4260), (3800, 3990))),
    Polygon(here((-4240, -5680), (-3700, -5680), (-3700, -5560), (-4060, -5490), (-4130, -5470), (-4240, -5520)))])
# The lake of the Parc Montsouris, the ponds of the Parc Kellermann, of the Parc Léon Salagnac at Malakoff and of the Parc Frédéric Pic at Vanves: a point of each and its level.
LAKES = [((651498.0, 6858333.0), 53.7), ((652605.0, 6857768.0), 39.2), ((648024.0, 6857242.0), 79.9), ((647219.0, 6857884.0), 49.2)]
