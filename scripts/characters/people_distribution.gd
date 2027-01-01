class_name PeopleDistribution
extends RefCounted
## Who walks where: the people of a quarter by class, by what the quarter is for, and by where their families come from.
##
## The sources (the census of 1982 above all), what is known and what is estimated are in docs/PEOPLE_DISTRIBUTION.md.
## Every place has a profile. A profile says how common each kind of person is there and how many of a hundred are of each
## origin. The table of a profile is worked out once, so choosing somebody costs a search in a short array.

## kinds: how common each kind of Wardrobe.KINDS is. origins: percent of the people; all others come from Europe.
const PROFILES := {
	# The city as a whole. Drivers, and what no other profile knows better.
	"city": {
		"kinds": {"chic": 8, "office": 20, "everyday": 32, "worker": 13, "youth": 14, "elder": 11, "tourist": 2},
		"origins": {"maghreb": 5.0, "africa": 3.0, "asia": 2.0}},
	# The beaux quartiers, where people live.
	"bourgeois": {
		"kinds": {"chic": 42, "office": 18, "everyday": 12, "worker": 4, "youth": 8, "elder": 15, "tourist": 1},
		"origins": {"maghreb": 2.0, "africa": 1.5, "asia": 1.0}},
	# Offices, banks and department stores.
	"business": {
		"kinds": {"chic": 20, "office": 48, "everyday": 13, "worker": 4, "youth": 6, "elder": 3, "tourist": 6},
		"origins": {"maghreb": 3.0, "africa": 2.0, "asia": 2.5}},
	# Employees, teachers, shopkeepers.
	"middle": {
		"kinds": {"chic": 8, "office": 22, "everyday": 36, "worker": 9, "youth": 12, "elder": 13, "tourist": 0},
		"origins": {"maghreb": 4.0, "africa": 2.5, "asia": 1.5}},
	# The working-class arrondissements of the east and the north.
	"popular": {
		"kinds": {"chic": 1, "office": 11, "everyday": 37, "worker": 24, "youth": 14, "elder": 13, "tourist": 0},
		"origins": {"maghreb": 7.5, "africa": 4.5, "asia": 2.0}},
	# The factory towns around the city.
	"suburb": {
		"kinds": {"chic": 0, "office": 8, "everyday": 37, "worker": 33, "youth": 11, "elder": 11, "tourist": 0},
		"origins": {"maghreb": 9.0, "africa": 3.5, "asia": 1.0}},
	# The universities.
	"students": {
		"kinds": {"chic": 8, "office": 10, "everyday": 14, "worker": 2, "youth": 54, "elder": 5, "tourist": 7},
		"origins": {"maghreb": 4.0, "africa": 3.0, "asia": 2.5}},
	# Around the famous sights.
	"sights": {
		"kinds": {"chic": 6, "office": 10, "everyday": 13, "worker": 2, "youth": 10, "elder": 5, "tourist": 54},
		"origins": {"maghreb": 2.5, "africa": 2.0, "asia": 8.0}},
	# Les Halles and Beaubourg: the young of the whole region.
	"halles": {
		"kinds": {"chic": 3, "office": 14, "everyday": 17, "worker": 4, "youth": 48, "elder": 3, "tourist": 11},
		"origins": {"maghreb": 7.0, "africa": 5.0, "asia": 2.0}},
	# Workshops and wholesalers around the Porte Saint-Denis and in the Sentier.
	"faubourg": {
		"kinds": {"chic": 1, "office": 14, "everyday": 38, "worker": 27, "youth": 12, "elder": 8, "tourist": 0},
		"origins": {"maghreb": 13.0, "africa": 6.0, "asia": 2.5}},
	# Barbès and the Goutte d'Or, where a third of the residents were foreigners.
	"goutte_dor": {
		"kinds": {"chic": 0, "office": 5, "everyday": 45, "worker": 30, "youth": 11, "elder": 9, "tourist": 0},
		"origins": {"maghreb": 32.0, "africa": 12.0, "asia": 1.0}},
	"belleville": {
		"kinds": {"chic": 0, "office": 7, "everyday": 40, "worker": 28, "youth": 13, "elder": 12, "tourist": 0},
		"origins": {"maghreb": 18.0, "africa": 6.0, "asia": 6.0}},
	# The towers of the 13th, where the refugees from Indochina settled from 1975 on.
	"choisy": {
		"kinds": {"chic": 0, "office": 13, "everyday": 45, "worker": 19, "youth": 14, "elder": 9, "tourist": 0},
		"origins": {"maghreb": 4.0, "africa": 3.0, "asia": 35.0}},
	# At the wheel: see profile_of_car().
	"wealthy_driver": {
		"kinds": {"chic": 70, "office": 26, "everyday": 0, "worker": 0, "youth": 2, "elder": 2, "tourist": 0},
		"origins": {"maghreb": 1.0, "africa": 1.0, "asia": 1.0}},
	"van_driver": {
		"kinds": {"chic": 0, "office": 0, "everyday": 15, "worker": 80, "youth": 5, "elder": 0, "tourist": 0},
		"origins": {"maghreb": 8.0, "africa": 3.0, "asia": 1.0}, "men": .93},
}

## How many of a hundred people of each origin in the street are men. Most of those who had come from Africa to work had come alone.
const MEN := {"europe": .47, "maghreb": .62, "africa": .56, "asia": .5}

## Arrondissement -> profile. 0 is everything outside the city.
const ARRONDISSEMENTS := {
	0: "suburb", 1: "business", 2: "business", 3: "middle", 4: "middle", 5: "middle", 6: "bourgeois", 7: "bourgeois", 8: "bourgeois", 9: "middle",
	10: "popular", 11: "popular", 12: "middle", 13: "popular", 14: "middle", 15: "middle", 16: "bourgeois", 17: "middle", 18: "popular",
	19: "popular", 20: "popular",
}

## Places that differ from their arrondissement: x, z, radius (m), profile. The first that holds a point counts, so small ones come first.
## Towards the edge (the last third) they mix with what lies around.
const PLACES := [
	# The sights
	[-3762.0, -456.0, 420.0, "sights"],       # Eiffel Tower
	[-4330.0, -1070.0, 230.0, "sights"],      # Trocadéro
	[-3708.0, -2181.0, 260.0, "sights"],      # Arc de Triomphe
	[238.0, 133.0, 260.0, "sights"],          # Notre-Dame
	[-520.0, -660.0, 330.0, "sights"],        # Louvre
	[-1350.0, -1000.0, 330.0, "sights"],      # Tuileries
	[-1802.0, -1241.0, 230.0, "sights"],      # Concorde
	[-176.0, -3584.0, 300.0, "sights"],       # Sacré-Cœur, Place du Tertre
	[-608.0, -3110.0, 230.0, "sights"],       # Pigalle
	[-2443.0, -200.0, 280.0, "sights"],       # Invalides
	[1447.0, -119.0, 130.0, "sights"],        # Place des Vosges
	# The quarters of those who came from far
	[293.0, -3253.0, 200.0, "goutte_dor"],    # Barbès
	[560.0, -3600.0, 400.0, "goutte_dor"],
	[1096.0, -3322.0, 260.0, "goutte_dor"],   # La Chapelle
	[2288.0, -1934.0, 420.0, "belleville"],
	[1400.0, 3300.0, 600.0, "choisy"],        # between the avenues d'Ivry and de Choisy
	[560.0, -1900.0, 430.0, "faubourg"],      # Porte Saint-Denis, Château d'Eau
	[120.0, -1480.0, 330.0, "faubourg"],      # Sentier
	[900.0, -1280.0, 300.0, "faubourg"],      # Arts et Métiers, Temple
	# What a quarter is for
	[-60.0, -830.0, 340.0, "halles"],         # Les Halles
	[400.0, -710.0, 260.0, "halles"],         # Beaubourg
	[-270.0, 640.0, 520.0, "students"],       # Sorbonne, Boulevard Saint-Michel
	[630.0, 830.0, 300.0, "students"],        # Jussieu
	[-600.0, 3750.0, 330.0, "students"],      # Cité universitaire
	[-1018.0, -1959.0, 520.0, "business"],    # Opéra, the department stores
	[-1515.0, -2498.0, 330.0, "business"],    # Saint-Lazare
	[-7350.0, -4100.0, 800.0, "business"],    # La Défense
	[-2750.0, -1750.0, 700.0, "business"],    # Champs-Élysées
	[-1762.0, 1357.0, 330.0, "business"],     # Montparnasse
	[1979.0, 1108.0, 230.0, "business"],      # Gare de Lyon
	# Rich and poor beside their arrondissement
	[760.0, 280.0, 230.0, "bourgeois"],       # Île Saint-Louis
	[-3300.0, -3050.0, 850.0, "bourgeois"],   # Plaine Monceau, Ternes
	[-1700.0, -4400.0, 600.0, "popular"],     # the Épinettes
	[-5700.0, -3500.0, 1100.0, "bourgeois"],  # Neuilly
	[-5600.0, 3400.0, 1300.0, "middle"],      # Issy, Vanves
	[-7600.0, 1500.0, 1700.0, "middle"],      # Boulogne
	[5900.0, 1000.0, 1300.0, "middle"],       # Vincennes, Saint-Mandé
]
const CORE := .67            ## Up to this share of the radius nobody is taken for a neighbour.

static var _tables := {}                 ## Profile -> cumulative weights of all looks.


## A look (see Wardrobe) for someone at that place. `a` and `b` are random numbers from 0 to 1.
static func pick(x: float, z: float, a: float, b: float) -> int:
	return pick_from(profile_at(x, z, a), b)


static func pick_from(profile: String, b: float) -> int:
	var table := _table(profile)
	return mini(table.bsearch(b * table[table.size() - 1], false), table.size() - 1)


## The profile of a place. `a` (0 to 1) decides near the edge of one of the PLACES.
static func profile_at(x: float, z: float, a := .5) -> String:
	if City.paris == null:
		match City.block_zone(City.block_of(Vector3(x, 0.0, z))):
			City.Zone.DOWNTOWN:
				return "business"
			City.Zone.INDUSTRIAL:
				return "suburb"
		return "city"
	for p: Array in PLACES:
		var dx: float = x - p[0]
		var dz: float = z - p[1]
		var r: float = p[2]
		var d2 := dx * dx + dz * dz
		if d2 < r * r and (sqrt(d2) / r - CORE) / (1.0 - CORE) < a:
			return p[3]
	return ARRONDISSEMENTS[ParisDistricts.fast_at_xz(x, z)]


## Who sits at the wheel of a car.
static func profile_of_car(preset: String) -> String:
	match CarDistribution.tier_of(preset):
		"luxury", "exotic", "executive":
			return "wealthy_driver"
		"utility", "bus":
			return "van_driver"
	return "city"


## Share of each look (adds up to 1).
static func shares(profile: String) -> PackedFloat32Array:
	var spec: Dictionary = PROFILES[profile]
	var kinds: Dictionary = spec["kinds"]
	var origins: Dictionary = spec["origins"]
	var out := PackedFloat32Array()
	out.resize(Wardrobe.size())
	for origin: String in Wardrobe.ORIGINS:
		var share := 1.0
		if origins.has(origin):
			share = float(origins[origin]) / 100.0
		else:
			for o: String in origins:
				share -= float(origins[o]) / 100.0
		# Within an origin and a sex, the kinds decide, so that the origins come out exactly as they stand above. A kind that has
		# no look there leaves its share to the others.
		for woman: bool in [false, true]:
			var men: float = spec.get("men", MEN[origin])
			var most := {}
			for look in out.size():
				if Wardrobe.origin_of(look) == origin and Wardrobe.is_woman(look) == woman:
					var kind := Wardrobe.kind_of(look)
					most[kind] = most.get(kind, 0.0) + Wardrobe.weight_of(look)
			var total := 0.0
			for kind: String in most:
				total += float(kinds[kind])
			for look in out.size():
				if Wardrobe.origin_of(look) == origin and Wardrobe.is_woman(look) == woman:
					var kind := Wardrobe.kind_of(look)
					out[look] = share * (1.0 - men if woman else men) * float(kinds[kind]) / total * Wardrobe.weight_of(look) / float(most[kind])
	return out


static func _table(profile: String) -> PackedFloat32Array:
	var known: Variant = _tables.get(profile)
	if known != null:
		return known
	var table := shares(profile)
	for k in range(1, table.size()):
		table[k] += table[k - 1]
	_tables[profile] = table
	return table
