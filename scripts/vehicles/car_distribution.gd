class_name CarDistribution
extends RefCounted
## Weighted vehicle spawning by rarity tier, neighborhood wealth profile, and context (traffic vs parking).
##
## Rules and how to update this file when adding new batches of cars are documented in
## docs/CAR_DISTRIBUTION.md. Precomputes cumulative tables per (profile, context) so picking a
## car during spawning or parking init does zero heap allocation.

## Base rarity weight and tier for every spawnable kind in VehicleFactory.KINDS.
## Higher weight = more common baseline. Tiers determine neighborhood & context multipliers.
## "only": the one profile where the car appears at all.
const CATALOG := {
	"renault4":    {"tier": "economy",   "weight": 0.79},
	"rolltop":     {"tier": "economy",   "weight": 0.73},
	"renault5":    {"tier": "economy",   "weight": 0.67},
	"laureate":    {"tier": "economy",   "weight": 0.33},
	"supercinq":   {"tier": "economy",   "weight": 0.07},     # on sale since October: one sees the first ones, and people turn round
	"fiesta":      {"tier": "economy",   "weight": 0.34},
	"hatch205":    {"tier": "economy",   "weight": 0.40},
	"cinquecento": {"tier": "economy",   "weight": 0.10},
	"mini":        {"tier": "economy",   "weight": 0.30},     # the English one that Paris took to: short enough for any gap
	"beetle":      {"tier": "economy",   "weight": 0.20},
	"samba":       {"tier": "economy",   "weight": 0.24},     # new in 1982, a good seller for two years
	"visa":        {"tier": "economy",   "weight": 0.36},     # this face since 1981: many still have the one of 1978
	"peugeot104":  {"tier": "economy",   "weight": 0.2},      # the coupé was the rare one of the three bodies, and the ZS the dear one
	"panda":       {"tier": "economy",   "weight": 0.20},     # on sale in France since 1980
	"a112":        {"tier": "economy",   "weight": 0.18},     # nearly 10,000 a year in France, and most of them for Paris
	"ami8":        {"tier": "economy",   "weight": 0.24},     # three quarters of a million built, but none since 1978, and they rusted like the 2CV
	"golf1":       {"tier": "compact",   "weight": 0.57},
	"renault9":    {"tier": "compact",   "weight": 0.60},
	"renault14":   {"tier": "compact",   "weight": 0.45},     # a million built until 1983, never much loved
	"renault11":   {"tier": "compact",   "weight": 0.48},
	"peugeot305":  {"tier": "compact",   "weight": 0.56},
	"horizon":     {"tier": "compact",   "weight": 0.42},
	"escort":      {"tier": "compact",   "weight": 0.34},     # the best seller of Europe, but France buys its own
	"alfasud":     {"tier": "compact",   "weight": 0.22},
	"delta":       {"tier": "compact",   "weight": 0.10},     # all Lancias together sold 9,208 in France that year
	"simca1100":   {"tier": "compact",   "weight": 0.35},     # over two million built, but none since 1981, and they rusted
	"gs":          {"tier": "family",    "weight": 0.53},
	"peugeot504":  {"tier": "family",    "weight": 0.57},
	"peugeot505":  {"tier": "family",    "weight": 0.45},
	"cx":          {"tier": "family",    "weight": 0.38},
	"solara":      {"tier": "family",    "weight": 0.32},
	"talbot1308":  {"tier": "family",    "weight": 0.36},
	"talbot1510":  {"tier": "family",    "weight": 0.22},     # built for less than three years
	"bx":          {"tier": "family",    "weight": 0.38},
	"renault12":   {"tier": "family",    "weight": 0.46},
	"renault16":   {"tier": "family",    "weight": 0.38},     # 1.85 million built until January 1980, and many families kept theirs
	"simca1301":   {"tier": "family",    "weight": 0.09},     # built until 1976, and by now most of them have rusted away
	"taunus":      {"tier": "family",    "weight": 0.22},     # the German family car of the seventies, a common sight in the east of France
	"audi80":      {"tier": "family",    "weight": 0.25},
	"renault20":   {"tier": "family",    "weight": 0.36},     # over 600,000 built, and the Renault 25 has only just arrived
	"rancho":      {"tier": "family",    "weight": 0.08},     # 57,792 built, half of them for France, and none older than seven years
	"espace":      {"tier": "family",    "weight": 0.03},     # the first ones were sold in the summer, and hardly anybody knew what to make of them
	"renault4_f4": {"tier": "utility",   "weight": 0.23},
	"renault4_ptt": {"tier": "utility",  "weight": 0.10},
	"renault12_police": {"tier": "utility", "weight": 0.09},
	"j7":          {"tier": "utility",   "weight": 0.14},
	"typeh":       {"tier": "utility",   "weight": 0.11},
	"estafette":   {"tier": "utility",   "weight": 0.13},
	"trafic":      {"tier": "utility",   "weight": 0.13},
	"j9":          {"tier": "utility",   "weight": 0.13},
	"sg2":         {"tier": "utility",   "weight": 0.08},
	"trafic_sos":  {"tier": "utility",   "weight": 0.0},     # never drawn: ParisParking.ONE_OF_A_KIND
	"jn90":        {"tier": "rescue",    "weight": 0.05},
	"berliet770":  {"tier": "rescue",    "weight": 0.02},
	"w123":        {"tier": "executive", "weight": 0.37},
	"e21":         {"tier": "executive", "weight": 0.25},
	"saab99":      {"tier": "executive", "weight": 0.19},
	"w115":        {"tier": "executive", "weight": 0.14},
	"volvo245":    {"tier": "executive", "weight": 0.16},
	"renault30":   {"tier": "executive", "weight": 0.15},     # one for every four of its smaller sister
	"renault25":   {"tier": "executive", "weight": 0.09},     # in the showrooms since the spring, and most of them have four cylinders
	"coupe":       {"tier": "sports",    "weight": 0.20},
	"ritmo":       {"tier": "sports",    "weight": 0.11},
	"manta":       {"tier": "sports",    "weight": 0.06},     # 5,248 built in all, ten years ago
	"mantab":      {"tier": "sports",    "weight": 0.13},     # half a million built, and the coupé a young family man could afford
	"mustang_marginal": {"tier": "sports", "weight": 0.0},    # never drawn: ParisParking.ONE_OF_A_KIND (Le Marginal, 9 TL 75)
	"a310":        {"tier": "sports",    "weight": 0.05},     # 9,276 built in eight years, about half of them for France
	"landau":      {"tier": "luxury",    "weight": 0.01, "only": "affluent"},   # an American car is a great rarity in Paris
	"corniche":    {"tier": "luxury",    "weight": 0.02},
	"camargue":    {"tier": "luxury",    "weight": 0.01},     # about 530 built in eleven years
	"w116":        {"tier": "luxury",    "weight": 0.03},
	"mulsanne":    {"tier": "luxury",    "weight": 0.015},
	"rangerover":  {"tier": "luxury",    "weight": 0.05},     # the smart way to the country house, and nobody else's
	"xj6":         {"tier": "luxury",    "weight": 0.04},     # Jaguar sold some 1,000 cars a year in France
	"xj12":        {"tier": "luxury",    "weight": 0.008},     # one for every ten with six cylinders, and the dearest Jaguar
	"targa":       {"tier": "exotic",    "weight": 0.025},   # one car in two versions, with the roof on or off: always the same weight
	"targa_open":  {"tier": "exotic",    "weight": 0.025},
	"v8gt":        {"tier": "exotic",    "weight": 0.025},
	"porsche911":  {"tier": "exotic",    "weight": 0.025},   # in two versions as well
	"porsche911_open": {"tier": "exotic", "weight": 0.025},
	"f275":        {"tier": "exotic",    "weight": 0.01},     # some 450 built, twenty years before
	"countach":    {"tier": "exotic",    "weight": 0.02},     # the importer in Paris sold 15 of them in three years
	"testarossa":  {"tier": "exotic",    "weight": 0.02},     # shown at the Lido on 2 October 1984: some 110 were built that year
	"sc10":        {"tier": "bus",       "weight": 1.00},
	"pr180":       {"tier": "bus",       "weight": 0.50},
	"peugeot504_taxi": {"tier": "taxi",  "weight": 0.24},
	"peugeot505_taxi": {"tier": "taxi",  "weight": 0.28},
	"w123_taxi":   {"tier": "taxi",      "weight": 0.14},
	"talbot1510_taxi": {"tier": "taxi",  "weight": 0.10},
}

## Multipliers per neighborhood wealth/character profile (see ParisDistricts.INFO and City.Zone).
const PROFILE_MULT := {
	"affluent": {
		"economy": 0.65, "compact": 0.85, "family": 1.05, "utility": 0.45,
		"executive": 2.40, "sports": 2.20, "luxury": 3.20, "exotic": 4.50, "taxi": 1.30,
	},
	"historic": {
		"economy": 1.00, "compact": 1.05, "family": 1.05, "utility": 0.95,
		"executive": 0.90, "sports": 0.90, "luxury": 0.70, "exotic": 0.60, "taxi": 1.15,
	},
	"popular": {
		"economy": 1.35, "compact": 1.15, "family": 0.85, "utility": 1.55,
		"executive": 0.35, "sports": 0.40, "luxury": 0.20, "exotic": 0.10, "taxi": 0.65,
	},
}

## Context modifiers: "traffic" (moving streets) vs "parking" (static curb spaces).
const CONTEXT_MULT := {
	"traffic": {"bus": 0.0},                     # a bus depends on the lane: ParisTraffic.BUSES
	"parking": {"exotic": 0.70, "bus": 0.0, "taxi": 0.0, "rescue": 0.0},
}

## Vehicles at work. Nobody starts the game with one of them.
const AT_WORK := ["jn90", "berliet770", "trafic_sos", "mustang_marginal", "renault4_ptt", "renault12_police", "sc10", "pr180", "peugeot504_taxi", "peugeot505_taxi", "w123_taxi", "talbot1510_taxi"]

## Precomputed cumulative weight tables keyed by "<profile>:<context>" -> PackedFloat32Array.
static var _tables := {}


## Picks a vehicle kind for world position `pos` and `context` ("traffic" or "parking").
static func pick(rg: RandomNumberGenerator, pos: Vector3, context := "traffic") -> String:
	return pick_for_profile(rg, profile_at(pos), context)


## Picks a vehicle kind using a known neighborhood profile ("affluent", "historic", "popular").
static func pick_for_profile(rg: RandomNumberGenerator, profile: String, context := "traffic") -> String:
	var cdf := _table(profile, context)
	var r := rg.randf() * cdf[cdf.size() - 1]
	var i := cdf.bsearch(r)
	return VehicleFactory.KINDS[mini(i, VehicleFactory.KINDS.size() - 1)]


## The car that stands beside the player at the start: any car of the traffic at `pos`, as common as it is there.
static func pick_starter(rg: RandomNumberGenerator, pos: Vector3) -> String:
	var kind := pick(rg, pos)
	while kind in AT_WORK:
		kind = pick(rg, pos)
	return kind


## Neighborhood profile at world position `pos` (Paris arrondissement or invented-city zone).
static func profile_at(pos: Vector3) -> String:
	if City.paris != null:
		var arr := ParisDistricts.fast_at_xz(pos.x, pos.z)
		return ParisDistricts.profile(arr)
	match City.block_zone(City.block_of(pos)):
		City.Zone.DOWNTOWN, City.Zone.PARK:
			return "affluent"
		City.Zone.INDUSTRIAL:
			return "popular"
		_:
			return "historic"


## Effective normalized probability share for every kind in `profile` and `context` (for tests & docs).
static func shares_for(profile: String, context := "traffic") -> Dictionary:
	var weights := _raw_weights(profile, context)
	var total := 0.0
	for w in weights:
		total += w
	var out := {}
	for i in VehicleFactory.KINDS.size():
		out[VehicleFactory.KINDS[i]] = weights[i] / maxf(total, 1e-6)
	return out


## Tier name of `kind` ("economy", "compact", "family", "utility", "executive", "sports", "luxury", "exotic", "bus", "taxi", "rescue").
static func tier_of(kind: String) -> String:
	return String(CATALOG[kind]["tier"]) if CATALOG.has(kind) else "compact"


## Base rarity weight of `kind`.
static func base_weight(kind: String) -> float:
	return float(CATALOG[kind]["weight"]) if CATALOG.has(kind) else 0.5


static func _raw_weights(profile: String, context: String) -> PackedFloat32Array:
	var pm: Dictionary = PROFILE_MULT.get(profile, PROFILE_MULT["historic"])
	var cm: Dictionary = CONTEXT_MULT.get(context, CONTEXT_MULT["traffic"])
	var out := PackedFloat32Array()
	out.resize(VehicleFactory.KINDS.size())
	for i in VehicleFactory.KINDS.size():
		var kind: String = VehicleFactory.KINDS[i]
		var entry: Dictionary = CATALOG.get(kind, {"tier": "compact", "weight": 0.5})
		var tier: String = entry["tier"]
		var w := float(entry["weight"]) * float(pm.get(tier, 1.0)) * float(cm.get(tier, 1.0))
		out[i] = maxf(w, 0.0) if entry.get("only", profile) == profile else 0.0
	return out


static func _table(profile: String, context: String) -> PackedFloat32Array:
	var key := "%s:%s" % [profile, context]
	var cached: Variant = _tables.get(key)
	if cached != null:
		return cached as PackedFloat32Array
	var raw := _raw_weights(profile, context)
	var cdf := PackedFloat32Array()
	cdf.resize(raw.size())
	var acc := 0.0
	for i in raw.size():
		acc += raw[i]
		cdf[i] = acc
	_tables[key] = cdf
	return cdf
