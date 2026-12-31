class_name FireStations
## The fire stations of Paris whose gates stand open (tools/paris/fire_stations.py and the stations_*.py build them): which trucks wait in their garages, and where nobody parks.

## "trucks": the kind of each, the middle of its bay, and the way out of it (x, z). Bays that are missing here are empty: there one can drive in.
## Every station has one ladder truck (berliet770), except Rousseau: when it comes out, its ladder would reach the house across the narrow Rue du Jour.
## "way": the points (x, z) a truck passes on its way from the garage through the yard and the gate into the street. None where the garage opens on a street with room to turn in.
## "clear": the curb before each gate, and how far around it nobody parks (m).
const STATIONS := [
	{
		"name": "Caserne Blanche, 28 rue Blanche, 9e",         # the second, third and fifth of five bays, counted from the left
		"trucks": [
			["jn90", Vector3(-990.53, 11.52, -2696.04), Vector2(-0.9656, 0.26)],
			["berliet770", Vector3(-989.55, 11.51, -2692.42), Vector2(-0.9656, 0.26)],
			["jn90", Vector3(-987.61, 11.52, -2685.22), Vector2(-0.9656, 0.26)],
		],
		"way": [Vector2(-1007.0, -2688.3), Vector2(-1015.7, -2686.0)],
		"clear": [[Vector3(-1015.7, 11.5, -2686.0), 6.5]],
	},
	{
		"name": "Caserne de Montmartre, 12 rue Carpeaux, 18e",
		"trucks": [
			["jn90", Vector3(-931.18, 31.23, -4107.06), Vector2(-0.5298, -0.8481)],
			["berliet770", Vector3(-935.43, 31.22, -4104.41), Vector2(-0.5298, -0.8481)],
			["jn90", Vector3(-943.91, 31.21, -4099.11), Vector2(-0.5298, -0.8481)],
		],
		"way": [],
		"clear": [[Vector3(-940.8, 31.2, -4117.0), 8.0], [Vector3(-948.4, 31.2, -4112.2), 8.0], [Vector3(-933.2, 31.2, -4121.7), 6.5]],
	},
	{
		"name": "Caserne de Chaligny, 26 rue de Chaligny, 12e",
		"trucks": [
			["jn90", Vector3(2801.38, 9.17, 792.42), Vector2(-0.9918, -0.1275)],
			["berliet770", Vector3(2800.85, 9.16, 796.53), Vector2(-0.9918, -0.1275)],
			["jn90", Vector3(2799.79, 9.14, 804.79), Vector2(-0.9918, -0.1275)],
		],
		"way": [],
		"clear": [[Vector3(2790.8, 9.0, 793.2), 7.5], [Vector3(2789.8, 9.0, 801.2), 7.5]],
	},
	{
		"name": "Caserne du Vieux-Colombier, 11 rue du Vieux-Colombier, 6e",
		"trucks": [
			["jn90", Vector3(-1043.19, 8.39, 340.09), Vector2(0.4102, -0.9120)],
			["berliet770", Vector3(-1061.64, 8.54, 331.36), Vector2(0.4102, -0.9120)],
		],
		"way": [],
		"clear": [[Vector3(-1039.1, 8.3, 331.0), 6.5], [Vector3(-1055.2, 8.3, 323.7), 7.5]],
	},
	{
		"name": "Caserne Dauphine, 8 rue Mesnil, 16e",
		"trucks": [
			["jn90", Vector3(-4493.72, 30.86, -1601.94), Vector2(0.9098, 0.4150)],
			["berliet770", Vector3(-4490.12, 30.81, -1608.86), Vector2(0.9098, 0.4150)],
		],
		"way": [Vector2(-4486.1, -1591.3), Vector2(-4489.9, -1583.1)],
		"clear": [[Vector3(-4482.3, 30.8, -1601.0), 9.0]],
	},
	{
		"name": "Caserne Rousseau, 21 rue du Jour, 1er",
		"trucks": [
			["jn90", Vector3(-65.12, 5.87, -1060.22), Vector2(0.6082, 0.7938)],
			["jn90", Vector3(-58.83, 5.85, -1065.04), Vector2(0.6082, 0.7938)],
		],
		"way": [],
		"clear": [[Vector3(-55.3, 5.7, -1053.9), 8.0], [Vector3(-63.6, 5.7, -1047.5), 6.5], [Vector3(-98.4, 5.7, -1112.8), 6.5]],
	},
	{
		"name": "Caserne Masséna, 37 boulevard Masséna, 13e",
		"trucks": [
			["jn90", Vector3(2120.44, 19.60, 3546.00), Vector2(0.8993, -0.4374)],
			["berliet770", Vector3(2115.20, 19.70, 3535.23), Vector2(0.8993, -0.4374)],
			["jn90", Vector3(2104.63, 19.90, 3513.50), Vector2(0.8993, -0.4374)],
		],
		"way": [],
		"clear": [[Vector3(2144.1, 19.7, 3540.9), 9.0], [Vector3(2138.8, 19.7, 3530.1), 9.0], [Vector3(2133.6, 19.7, 3519.3), 9.0], [Vector3(2128.3, 19.7, 3508.5), 9.0], [Vector3(2123.1, 19.7, 3497.7), 9.0]],
	},
	{
		"name": "Caserne de Sévigné, 7 rue de Sévigné, 4e",
		"trucks": [
			["berliet770", Vector3(1151.70, 7.84, -125.45), Vector2(0.8821, 0.4710)],
			["jn90", Vector3(1154.01, 7.86, -129.77), Vector2(0.8821, 0.4710)],
		],
		"way": [Vector2(1165.9, -119.8), Vector2(1173.9, -115.6), Vector2(1186.2, -109.0)],
		"clear": [[Vector3(1186.2, 7.5, -109.0), 6.5], [Vector3(1207.7, 7.5, -149.3), 6.5]],
	},
	{
		"name": "Caserne de Port-Royal, 55 boulevard de Port-Royal, 13e",
		"trucks": [
			["jn90", Vector3(-180.41, 19.41, 1875.79), Vector2(0.3135, -0.9496)],
			["berliet770", Vector3(-184.92, 19.45, 1874.30), Vector2(0.3135, -0.9496)],
		],
		"way": [Vector2(-179.7, 1862.3), Vector2(-177.2, 1854.7), Vector2(-172.5, 1840.5)],
		"clear": [[Vector3(-172.5, 19.2, 1840.5), 6.5], [Vector3(-123.9, 19.2, 1856.5), 6.5]],
	},
	{
		"name": "Caserne de Champerret, 1 place Jules-Renard, 17e",
		"trucks": [
			["jn90", Vector3(-4211.24, 6.30, -3427.04), Vector2(0.6798, 0.7334)],
			["berliet770", Vector3(-4201.85, 6.32, -3435.74), Vector2(0.6798, 0.7334)],
			["jn90", Vector3(-4196.28, 6.34, -3440.91), Vector2(0.6798, 0.7334)],
			["jn90", Vector3(-4193.64, 6.34, -3443.35), Vector2(0.6798, 0.7334)],
		],
		"way": [Vector2(-4192.1, -3403.5), Vector2(-4199.1, -3399.2), Vector2(-4209.6, -3395.9), Vector2(-4244.9, -3384.9), Vector2(-4252.5, -3382.5), Vector2(-4271.6, -3376.5)],
		"clear": [[Vector3(-4269.7, 6.1, -3377.1), 7.0]],
	},
]


## Adds the bays to the parking spaces of the city.
static func add_bays(roads: ParisRoads) -> void:
	for station: Dictionary in STATIONS:
		for truck: Array in station.trucks:
			roads.bays[roads.spaces.size()] = truck[0]
			roads.spaces.append(truck[1])
			roads.space_ways.append(truck[2])
