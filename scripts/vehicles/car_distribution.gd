class_name CarDistribution
extends RefCounted
## Weighted vehicle spawning by rarity tier, neighborhood wealth profile, and context (traffic vs parking).
##
## Rules and how to update this file when adding new batches of cars are documented in
## docs/CAR_DISTRIBUTION.md. Precomputes cumulative tables per (profile, context) so picking a
## car during spawning or parking init does zero heap allocation.

## Base rarity weight and tier for every spawnable kind in VehicleFactory.KINDS.
## Higher weight = more common baseline. Tiers determine neighborhood & context multipliers.
const CATALOG := {
	"rolltop":     {"tier": "economy",   "weight": 1.05},
	"renault5":    {"tier": "economy",   "weight": 0.80},
	"laureate":    {"tier": "economy",   "weight": 0.60},
	"fiesta":      {"tier": "economy",   "weight": 0.60},
	"hatch205":    {"tier": "economy",   "weight": 0.55},
	"cinquecento": {"tier": "economy",   "weight": 0.20},
	"golf1":       {"tier": "compact",   "weight": 0.85},
	"renault9":    {"tier": "compact",   "weight": 0.85},
	"renault11":   {"tier": "compact",   "weight": 0.75},
	"gs":          {"tier": "family",    "weight": 0.95},
	"peugeot504":  {"tier": "family",    "weight": 1.00},
	"solara":      {"tier": "family",    "weight": 0.75},
	"bx":          {"tier": "family",    "weight": 0.65},
	"j7":          {"tier": "utility",   "weight": 0.65},
	"w123":        {"tier": "executive", "weight": 0.45},
	"e21":         {"tier": "executive", "weight": 0.30},
	"saab99":      {"tier": "executive", "weight": 0.25},
	"coupe":       {"tier": "sports",    "weight": 0.32},
	"landau":      {"tier": "luxury",    "weight": 0.18},
	"targa":       {"tier": "exotic",    "weight": 0.05},
	"v8gt":        {"tier": "exotic",    "weight": 0.03},
	"taxi":        {"tier": "taxi",      "weight": 0.90},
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
	"traffic": {"taxi": 1.0},
	"parking": {"taxi": 0.0, "exotic": 0.70},
}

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


## Tier name of `kind` ("economy", "compact", "family", "utility", "executive", "sports", "luxury", "exotic", "taxi").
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
		out[i] = maxf(w, 0.0)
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
