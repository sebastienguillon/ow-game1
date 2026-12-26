class_name SignNames
extends RefCounted
## The names of shops, streets and avenues. tools/blender/signs.py reads the lists below and
## draws them into assets/surfaces/signs.png, one per cell, in this order: shops, streets, avenues.

const COLUMNS := 4
const ROWS := 32
const ASPECT := 8.0          ## Width of a cell / its height.

const SHOPS := [
	"CORNER DELI", "HARDWARE", "BOOKS", "PHARMACY", "BARBER", "FLOWERS", "COFFEE", "BAKERY",
	"LAUNDRY", "NOODLE BAR", "RECORDS", "OPTICIAN", "SHOE REPAIR", "GROCERY", "TAILOR", "PIZZA",
	"THRIFT", "BICYCLES", "TEA HOUSE", "CAMERAS", "BUTCHER", "FISH MARKET", "DINER", "TOYS",
	"JEWELER", "PET SUPPLY", "DRY CLEANER", "WINE CELLAR", "ART SUPPLY", "SALON", "TATTOO", "GUITARS",
	"ANTIQUES", "ICE CREAM", "DENTIST", "PAWN SHOP", "LOCKSMITH", "TACOS", "STATIONERY", "KITCHENWARE",
	"FABRICS", "GYM", "BURGERS", "SUSHI", "LIGHTING", "SNEAKERS",
]
## Streets run east-west; the first one is the northernmost. Avenues run north-south and have numbers.
const STREETS := [
	"HARBOR ST", "CANAL ST", "ELM ST", "MILL ST", "CEDAR ST", "FOUNDRY ST", "WILLOW ST", "UNION ST",
	"MAPLE ST", "CHAPEL ST", "BIRCH ST", "STATION ST", "GARDEN ST", "WALNUT ST", "BRIDGE ST", "LINDEN ST",
	"MARKET ST", "PARK ST", "CHERRY ST", "HIGH ST", "GRAND ST", "LAUREL ST", "COURT ST", "SPRUCE ST",
	"THEATER ST", "ASPEN ST", "SCHOOL ST", "HAZEL ST", "ORCHARD ST", "PRINTERS ST", "IVY ST", "QUARRY ST",
	"POPLAR ST", "TANNER ST", "MEADOW ST", "ROPE ST", "ALDER ST", "KILN ST", "SYCAMORE ST", "FERRY ST", "OCEAN ST",
]
const AVENUES := 41


## The cell with the name of the road along edge `edge` of a block (see StreetLayout).
static func of_road(b: Vector2i, edge: int) -> int:
	if edge % 2 == 0:
		var road := b.y + (1 if edge == 2 else 0)
		return SHOPS.size() + posmod(road + City.DEFAULT_HALF_BLOCKS, STREETS.size())
	var avenue := b.x + (1 if edge == 1 else 0)
	return SHOPS.size() + STREETS.size() + posmod(avenue + City.DEFAULT_HALF_BLOCKS, AVENUES)


## Human-readable name of the east-west street at grid coordinate `iz` (z = iz * City.BLOCK).
static func street_name(iz: int) -> String:
	var raw: String = STREETS[posmod(iz + City.DEFAULT_HALF_BLOCKS, STREETS.size())]
	return raw.to_lower().capitalize()


## Human-readable name of the north-south avenue at grid coordinate `ix` (x = ix * City.BLOCK).
static func avenue_name(ix: int) -> String:
	var n := posmod(ix + City.DEFAULT_HALF_BLOCKS, AVENUES) + 1
	var rem100 := n % 100
	var suffix := "th"
	if rem100 < 11 or rem100 > 13:
		match n % 10:
			1: suffix = "st"
			2: suffix = "nd"
			3: suffix = "rd"
	return "%d%s Ave" % [n, suffix]


## Name of the nearest street or intersection at world position (x, z) in the invented city.
static func place_at(at: Vector2) -> String:
	var b := City.block_of(Vector3(at.x, 0.0, at.y))
	if City.CENTRAL_PARK.has_point(b):
		return "Central Park"
	var ix := clampi(roundi(at.x / City.BLOCK), -City.half_blocks, City.half_blocks)
	var iz := clampi(roundi(at.y / City.BLOCK), -City.half_blocks, City.half_blocks)
	var dx := absf(at.x - ix * City.BLOCK)
	var dz := absf(at.y - iz * City.BLOCK)
	if dx < 22.0 and dz < 22.0:
		return "%s & %s" % [street_name(iz), avenue_name(ix)]
	return avenue_name(ix) if dx < dz else street_name(iz)
