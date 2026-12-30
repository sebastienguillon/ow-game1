class_name FilmRoute
extends RefCounted
## The way of "C'était un rendez-vous" (Claude Lelouch, 1976): from the ring road before the exit to the Porte Dauphine through the whole city to the Sacré-Cœur.
##
## The streets are those that both the French and the English Wikipedia list. The line was put together from the lanes of the map (2026-12-30), against
## their direction where the film goes against it (400 m), and across the hilltop, which has no lanes, along what is free on the finished ground.
## It depends on where the streets lie, not on any numbers of lanes, so a new bake leaves it right. RendezVous is the game around it.

const STOP := Vector3(-174.8, 95.1, -3528.7)     ## At the top of the stairs, before the basilica.

## Where the two cars stand: on the hard shoulder below the roof right before the exit (RingRoof), 145 m from its end, one behind the other. There the film
## begins: it shows this mouth from as far, and the wall of the exit three seconds later. The long tunnel at the Porte de la Muette, 550 m before, is the wrong one.
## Kind, paint, place on the ground.
const CARS: Array[Array] = [
	["f275", "Rosso Cina", Vector3(-5534.1, 12.77, -1588.7)],
	["w116", "Astralsilber", Vector3(-5542.8, 13.02, -1575.3)],
]
const FACING := Vector3(0.533, 0.0, -0.846)      ## Which way they look.
const SHOULDER := 0.75                           ## The lane beside them leaves them so much more room (m)...
const SWERVE := 25.0                             ## ...and takes so long to move over (m).

## x and z of the points of the line, one after the other.
const LINE: Array[float] = [
	-5533.9, -1590.9, -5500.5, -1641.6, -5437.6, -1725.7, -5419.0, -1745.2, -5387.0, -1773.9, -5334.6, -1833.0, -5312.4, -1851.6, -5266.9, -1878.7,
	-5245.2, -1899.4, -5236.3, -1905.8, -5230.7, -1908.0, -5225.7, -1907.9, -5205.2, -1897.7, -5187.8, -1893.4, -5172.8, -1893.5, -5158.3, -1897.2,
	-5144.6, -1905.4, -5134.0, -1917.3, -5128.0, -1929.9, -5124.4, -1949.5, -5121.5, -1954.7, -5114.6, -1958.6, -5087.6, -1966.1, -4511.6, -2056.3,
	-4463.0, -2062.1, -4399.0, -2073.4, -3906.0, -2150.5, -3875.6, -2156.4, -3798.5, -2168.6, -3787.6, -2169.3, -3780.9, -2167.5, -3772.7, -2161.8,
	-3761.8, -2142.7, -3749.3, -2129.9, -3734.8, -2121.2, -3719.5, -2116.5, -3701.6, -2115.7, -3684.1, -2119.7, -3670.8, -2126.7, -3655.1, -2140.5,
	-3649.8, -2143.2, -3640.9, -2143.5, -3631.4, -2140.2, -3278.4, -1965.3, -3019.6, -1839.0, -2968.2, -1812.2, -2857.2, -1759.3, -2622.7, -1642.4,
	-2555.5, -1611.4, -2468.6, -1568.3, -2440.5, -1553.1, -2422.2, -1545.1, -2389.5, -1527.7, -2350.4, -1510.0, -2318.3, -1491.6, -2284.2, -1474.9,
	-2243.8, -1457.4, -2005.3, -1339.8, -1923.5, -1297.6, -1907.2, -1286.1, -1882.8, -1277.3, -1857.4, -1265.5, -1848.0, -1258.2, -1845.7, -1253.8,
	-1845.0, -1248.9, -1846.2, -1243.1, -1860.8, -1206.9, -1863.6, -1196.3, -1863.0, -1179.4, -1854.6, -1159.2, -1853.4, -1150.3, -1856.6, -1137.8,
	-1876.1, -1096.1, -1875.1, -1091.4, -1869.0, -1086.3, -1842.7, -1071.9, -1774.4, -1038.6, -1657.4, -977.5, -1629.1, -967.7, -1541.4, -923.9,
	-1505.5, -904.1, -1343.5, -823.5, -1223.2, -762.3, -1154.4, -725.6, -1136.2, -720.2, -1105.2, -706.2, -1086.9, -701.4, -933.2, -650.1,
	-908.3, -642.8, -901.4, -642.4, -897.7, -646.9, -873.2, -710.3, -803.9, -845.5, -776.4, -883.6, -767.6, -900.4, -760.6, -917.0,
	-757.0, -939.7, -748.0, -963.0, -743.7, -992.6, -750.9, -1019.6, -756.8, -1030.0, -759.9, -1038.5, -777.5, -1103.1, -781.5, -1122.7,
	-788.3, -1141.5, -837.8, -1321.8, -842.0, -1349.4, -854.5, -1383.1, -867.6, -1431.4, -871.8, -1454.0, -878.4, -1469.6, -909.9, -1584.3,
	-914.6, -1610.9, -923.9, -1634.0, -930.9, -1665.2, -953.6, -1746.1, -953.9, -1754.0, -950.2, -1770.6, -950.1, -1778.6, -960.2, -1827.5,
	-967.5, -1854.5, -968.0, -1864.5, -962.1, -1881.4, -940.8, -1956.5, -932.0, -1998.5, -919.0, -2040.6, -908.3, -2067.5, -906.9, -2080.4,
	-910.0, -2097.0, -934.9, -2180.4, -944.4, -2225.4, -966.4, -2297.1, -975.2, -2335.0, -985.4, -2366.4, -990.2, -2388.9, -998.3, -2413.6,
	-1004.6, -2440.8, -1004.6, -2447.8, -1001.5, -2458.3, -977.7, -2477.9, -972.2, -2486.3, -970.3, -2494.0, -978.3, -2537.2, -995.3, -2602.0,
	-995.6, -2609.9, -992.8, -2619.5, -986.3, -2631.9, -936.0, -2706.5, -857.8, -2800.1, -824.2, -2838.4, -679.5, -2989.3, -615.6, -3059.6,
	-607.2, -3066.6, -591.3, -3072.4, -584.1, -3077.7, -570.2, -3098.4, -567.0, -3106.8, -566.2, -3113.7, -568.2, -3119.3, -572.9, -3122.9,
	-609.5, -3132.8, -626.3, -3139.4, -770.8, -3205.6, -880.3, -3257.1, -917.8, -3275.9, -939.3, -3284.1, -986.0, -3299.0, -1131.6, -3352.1,
	-1137.4, -3353.4, -1150.3, -3353.3, -1155.2, -3358.1, -1155.5, -3363.9, -1149.8, -3374.5, -1143.1, -3383.1, -1089.8, -3434.5, -1070.6, -3456.2,
	-955.8, -3566.1, -929.6, -3597.7, -918.3, -3615.4, -777.5, -3875.7, -771.5, -3883.7, -762.4, -3891.5, -751.9, -3897.2, -742.3, -3900.1,
	-625.6, -3907.1, -618.7, -3905.9, -614.5, -3900.6, -614.5, -3892.7, -619.9, -3885.7, -646.5, -3877.4, -665.1, -3869.9, -681.7, -3860.8,
	-697.2, -3849.7, -708.8, -3834.8, -713.6, -3822.8, -722.1, -3813.1, -724.7, -3801.5, -723.2, -3784.7, -720.0, -3776.2, -715.0, -3768.8,
	-702.1, -3756.3, -673.6, -3741.9, -604.4, -3710.8, -592.8, -3703.0, -587.7, -3691.5, -575.8, -3691.1, -570.0, -3689.4, -559.0, -3682.5,
	-511.8, -3661.2, -504.1, -3659.0, -485.6, -3645.5, -475.2, -3642.0, -464.6, -3636.2, -456.0, -3633.7, -446.5, -3626.5, -441.6, -3625.5,
	-430.7, -3627.0, -421.8, -3626.6, -404.5, -3621.5, -395.4, -3621.1, -370.1, -3611.3, -357.3, -3598.5, -349.3, -3592.7, -322.2, -3582.5,
	-306.5, -3580.2, -298.0, -3571.6, -298.8, -3553.7, -294.3, -3534.0, -292.1, -3529.5, -288.1, -3526.6, -264.2, -3525.3, -251.1, -3516.5,
	-236.8, -3512.2, -227.9, -3511.8, -219.2, -3513.6, -202.7, -3526.4, -174.8, -3528.7,
]

## The places one has to come past, in this order: metres from the start, and how close to the line (m). So a short cut is no use, while on a wide avenue
## any lane will do. There is one behind every corner, and never more than 330 m between two.
const GATES: Array[Array] = [
	[480, 26], [626, 50], [898, 50], [1170, 50], [1441, 50], [1713, 50], [1985, 60], [2137, 60], [2467, 42], [2797, 42], [3126, 42], [3456, 42],
	[3786, 42], [4116, 60], [4400, 26], [4651, 26], [4903, 26], [5154, 26], [5405, 26], [5733, 26], [5820, 26], [6099, 26], [6379, 26], [6659, 26],
	[6911, 26], [7105, 26], [7299, 26], [7383, 26], [7486, 26], [7799, 26], [8113, 26], [8344, 26], [8575, 26], [8805, 26], [9075, 26], [9345, 26],
	[9614, 26], [9787, 26], [9958, 26], [10266, 26], [10320, 26],
]

## What the GPS says: metres from the start, the kind of turn, and the street behind it.
const TURNS: Array[Array] = [
	[84, GpsRouter.Turn.SLIGHT_RIGHT, "Porte Dauphine"],
	[445, GpsRouter.Turn.RIGHT, "Place du Maréchal de Lattre de Tassigny"],
	[590, GpsRouter.Turn.RIGHT, "Avenue Foch"],
	[1955, GpsRouter.Turn.RIGHT, "Place Charles de Gaulle"],
	[2111, GpsRouter.Turn.RIGHT, "Avenue des Champs Élysées"],
	[4118, GpsRouter.Turn.RIGHT, "Place de la Concorde"],
	[4402, GpsRouter.Turn.STRAIGHT, "Quai des Tuileries"],
	[5372, GpsRouter.Turn.LEFT, "Place du Carrousel"],
	[5731, GpsRouter.Turn.STRAIGHT, "Rue de Rohan"],
	[5761, GpsRouter.Turn.SLIGHT_LEFT, "Avenue de l'Opéra"],
	[6664, GpsRouter.Turn.SLIGHT_RIGHT, "Rue Halévy"],
	[6882, GpsRouter.Turn.SLIGHT_LEFT, "Rue de la Chaussée d'Antin"],
	[7279, GpsRouter.Turn.RIGHT, "Place d'Estienne d'Orves"],
	[7326, GpsRouter.Turn.LEFT, "Rue Blanche"],
	[7448, GpsRouter.Turn.SLIGHT_RIGHT, "Rue Pigalle"],
	[8115, GpsRouter.Turn.LEFT, "Boulevard de Clichy"],
	[8758, GpsRouter.Turn.RIGHT, "Rue Caulaincourt"],
	[9582, GpsRouter.Turn.RIGHT, "Avenue Junot"],
	[9932, GpsRouter.Turn.STRAIGHT, "Rue Norvins"],
	[10253, GpsRouter.Turn.RIGHT, "Rue du Mont Cenis"],
	[10295, GpsRouter.Turn.LEFT, "Rue Azaïs"],
]


static func points() -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in range(0, LINE.size(), 2):
		out.append(Vector2(LINE[i], LINE[i + 1]))
	return out


## For GpsRouter.follow.
static func turns() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var line := points()
	for t in TURNS:
		out.append({"dist": float(t[0]), "pos": place(line, t[0]), "kind": t[1], "street": t[2]})
	return out


## The place `along` metres after the start.
static func place(line: PackedVector2Array, along: float) -> Vector2:
	for i in line.size() - 1:
		var piece := line[i].distance_to(line[i + 1])
		if along <= piece:
			return line[i].lerp(line[i + 1], along / piece)
		along -= piece
	return line[-1]


## The traffic passes the two cars without stopping: the outer lane of the ring road bends around them, whether they are there or not. Nobody notices 0.75 m.
static func clear_lane(roads: ParisRoads) -> void:
	var lane: int = roads.nearest(CARS[0][2])[0]
	var left := FACING.cross(Vector3.DOWN).normalized()
	var first: Vector3 = CARS[-1][2]
	var length := first.distance_to(CARS[0][2])
	for i in range(roads.lane_at[lane], roads.lane_at[lane + 1]):
		var along := (roads.lane_points[i] - first).dot(FACING)
		var off := maxf(-along, along - length) - 6.0
		roads.lane_points[i] += left * SHOULDER * (1.0 - smoothstep(0.0, SWERVE, off))
