class_name Wardrobe
extends RefCounted
## What people wear in the Paris of 1984.
##
## The models (Person.PEOPLE) come with grey cloth and grey hair. A look dyes them: the garment above, the one below, the hair
## and the skin. So sixteen models make over 120 different people, and none of them needs a picture of its own.
## Every look belongs to a kind of person (KINDS) and to an origin (ORIGINS); who walks where is up to PeopleDistribution.
## The rules for new looks are in docs/PEOPLE_DISTRIBUTION.md.

const KINDS := ["chic", "office", "everyday", "worker", "youth", "elder", "tourist"]
const ORIGINS := ["europe", "maghreb", "africa", "asia"]
const SLOTS := 8             ## Looks per model, at most: as many as person_far.gdshader has room for.
const PLAYER := 0            ## The look of the player, which nobody else in the city has.

## Hair, as the eye sees it.
const HAIR := {
	"black": "1b1716", "dark": "2f211a", "brown": "4a3324", "chestnut": "5d4130", "fair": "a07c4f", "blond": "c2a068",
	"red": "6e3a22", "grey": "8f8b86", "white": "d3cfc8", "salt": "57504b",
}
## Multiplied with the skin of the model, first of a European or Asian one, then of an African one.
const SKIN := {
	"": Vector3(1.15, 1.08, 1.02),
	"south": Vector3(1.07, 0.97, 0.87),       # Portugal, Spain, Italy, the Midi
	"olive": Vector3(0.92, 0.79, 0.67),       # the Maghreb
	"east": Vector3(1.08, 0.98, 0.84),        # Asia
	"brown": Vector3(0.62, 0.49, 0.39),       # its south, and people of mixed descent
	"deep": Vector3(1.30, 1.26, 1.22),
	"warm": Vector3(1.75, 1.66, 1.55),
	"light": Vector3(2.50, 2.35, 2.10),       # the Antilles, and people of mixed descent
}

## Model -> its looks: [kind, origin, weight among its kind, cloth above, cloth below, hair, skin].
const LOOKS := {
	"man_jacket": [      # field jacket, striped shirt, jeans
		["youth", "europe", 0.0, "63623f", "3f5878", "dark", ""],      # the player
		["youth", "europe", 1.0, "5b7898", "33404f", "brown", ""],     # all denim
		["everyday", "europe", 1.0, "b9a681", "56483b", "chestnut", ""],
		["youth", "europe", 0.8, "2a2a2c", "46648a", "dark", ""],
		["tourist", "europe", 0.8, "cfc3a6", "6f8cab", "fair", ""],
		["everyday", "europe", 0.9, "34425c", "6b6c6e", "dark", "south"],
		["everyday", "maghreb", 1.0, "73543a", "4d4f55", "black", "olive"],
		["youth", "maghreb", 1.0, "54708f", "3b5170", "black", "olive"],
	],
	"man_suit": [
		["chic", "europe", 1.0, "27314a", "27314a", "salt", ""],
		["chic", "europe", 0.8, "6d6f73", "6d6f73", "grey", ""],
		["office", "europe", 1.0, "565b63", "565b63", "brown", ""],
		["office", "europe", 0.8, "6e5a45", "6e5a45", "dark", "south"],
		["office", "europe", 0.9, "3f4c60", "3f4c60", "chestnut", ""],
		["chic", "europe", 0.8, "2b3550", "8b8a86", "fair", ""],       # a blazer
		["office", "maghreb", 0.8, "4c4d52", "4c4d52", "black", "olive"],
		["everyday", "maghreb", 0.6, "7a6348", "57493c", "black", "olive"],
	],
	"man_worker": [      # shirt and trousers of the same cloth: the "bleu de travail"
		["worker", "europe", 1.4, "355280", "355280", "brown", ""],
		["worker", "europe", 1.0, "667d9b", "667d9b", "dark", "south"],
		["worker", "europe", 0.5, "7c7f82", "7c7f82", "salt", ""],
		["worker", "europe", 0.4, "d9d4c6", "d9d4c6", "chestnut", ""], # a painter
		["worker", "europe", 0.4, "4e5a45", "4e5a45", "dark", ""],
		["worker", "maghreb", 1.3, "355280", "355280", "black", "olive"],
		["worker", "maghreb", 0.7, "6d747c", "6d747c", "salt", "olive"],
		["worker", "maghreb", 0.5, "52698a", "52698a", "black", "brown"],
	],
	"man_sweater": [
		["chic", "europe", 0.6, "2a3658", "b7a88a", "fair", ""],       # navy over beige: the good schools
		["youth", "europe", 1.0, "6e2430", "56585c", "brown", ""],
		["youth", "europe", 0.9, "232326", "232326", "dark", ""],      # all in black: Les Halles
		["everyday", "europe", 0.9, "4d5c46", "5e4a3a", "chestnut", ""],
		["youth", "europe", 0.7, "b98a3c", "3e4657", "blond", ""],
		["everyday", "europe", 0.8, "8c8e90", "39404e", "dark", "south"],
		["youth", "maghreb", 0.9, "7d2a2c", "3f434b", "black", "olive"],
		["everyday", "maghreb", 0.7, "4a5870", "6a5a4a", "black", "olive"],
	],
	"man_shirt": [       # polo shirt
		["tourist", "europe", 1.0, "e7e3d8", "b9a888", "fair", ""],
		["tourist", "europe", 0.8, "d9c98a", "8d8b84", "red", ""],
		["everyday", "europe", 1.0, "9db4c9", "55585f", "brown", ""],
		["worker", "europe", 0.8, "a8997f", "54473b", "dark", "south"],
		["everyday", "europe", 0.7, "3f6350", "7f7565", "salt", ""],
		["chic", "europe", 0.5, "f0eee6", "2f3b5a", "grey", ""],
		["everyday", "maghreb", 0.9, "d8d3c4", "5c5a58", "black", "olive"],
		["worker", "maghreb", 0.8, "7c5a41", "3f4654", "dark", "brown"],
	],
	"man_old": [         # double-breasted suit, flat cap
		["elder", "europe", 1.0, "6b6259", "6b6259", "grey", ""],
		["elder", "europe", 0.9, "3a4150", "3a4150", "white", ""],
		["elder", "europe", 0.8, "57565a", "57565a", "white", ""],
		["elder", "europe", 0.6, "8b7a60", "6a5c4a", "grey", "south"],
		["elder", "maghreb", 1.0, "6d5842", "5a5148", "white", "olive"],
		["elder", "maghreb", 0.8, "54565b", "54565b", "grey", "brown"],
	],
	"man_african": [     # striped shirt, jeans
		["everyday", "africa", 1.0, "dcd8cd", "394b69", "black", "deep"],
		["worker", "africa", 1.0, "5c7596", "3c4a63", "black", "deep"],
		["youth", "africa", 1.0, "7a2f34", "2f3a4e", "black", "warm"],
		["youth", "africa", 0.8, "d6c07a", "40597c", "black", "light"],
		["office", "africa", 0.8, "e8e6e0", "4a4b50", "black", "deep"],
		["everyday", "africa", 0.9, "5c6e54", "6b5a48", "black", "light"],
		["everyday", "africa", 0.8, "9a7a52", "37405a", "black", "warm"],
		["office", "africa", 0.5, "a9bccd", "34373f", "black", "light"],
	],
	"man_asian": [       # polo shirt, glasses
		["tourist", "asia", 1.2, "e8e5da", "7f7f7e", "black", "east"],
		["tourist", "asia", 1.0, "8fa9c4", "bcae92", "black", "east"],
		["everyday", "asia", 1.0, "7b8794", "3f434c", "black", "east"],
		["everyday", "asia", 0.8, "6b3438", "4f4f52", "black", "east"],
		["office", "asia", 1.0, "e9e8e4", "3a4152", "black", "east"],
		["youth", "asia", 1.0, "3d5b52", "445a7a", "black", "east"],
		["worker", "asia", 0.8, "a69c88", "3c3f47", "black", "east"],
		["elder", "asia", 0.6, "8a8172", "5a5550", "grey", "east"],
	],
	"woman_casual": [    # sweater, jeans
		["youth", "europe", 1.0, "ece2cc", "48658c", "chestnut", ""],
		["youth", "europe", 0.9, "272729", "33383f", "dark", ""],
		["tourist", "europe", 0.8, "9c3f4c", "5a789c", "blond", ""],
		["tourist", "europe", 0.8, "7fa0b5", "8aa0b8", "fair", ""],
		["everyday", "europe", 0.7, "4c6552", "3f587d", "red", ""],
		["youth", "maghreb", 1.0, "a86a3c", "3c5272", "black", "olive"],
		["youth", "maghreb", 0.7, "3a4a6e", "597598", "dark", "olive"],
		["youth", "africa", 0.4, "d9b25e", "42597b", "black", "brown"],
	],
	"woman_skirt": [     # striped blouse, full skirt below the knee
		["chic", "europe", 1.0, "efe9da", "2b3657", "fair", ""],       # white and navy
		["chic", "europe", 0.8, "dfc9b4", "7b5a3e", "blond", ""],
		["everyday", "europe", 1.0, "c98f8a", "5a5f6b", "brown", ""],
		["everyday", "europe", 0.9, "a9bfd0", "3e5a4a", "chestnut", ""],
		["office", "europe", 0.9, "ece7da", "6b2c38", "dark", ""],
		["worker", "europe", 0.9, "d6c9a0", "5c4736", "dark", "south"],
		["everyday", "maghreb", 0.9, "cf9a5e", "4a3b52", "black", "olive"],
		["youth", "europe", 0.7, "2b2b2d", "2b2b2d", "red", ""],
	],
	"woman_suit": [      # jacket and straight skirt, pearls
		["chic", "europe", 1.0, "2a3352", "2a3352", "blond", ""],
		["chic", "europe", 0.9, "d6c5a4", "d6c5a4", "chestnut", ""],
		["chic", "europe", 0.7, "2f5445", "2f5445", "grey", ""],
		["office", "europe", 1.0, "7e7f84", "7e7f84", "brown", ""],
		["office", "europe", 0.9, "7b2a35", "33343a", "dark", ""],
		["office", "europe", 0.7, "4a5872", "4a5872", "dark", "south"],
		["chic", "europe", 0.6, "a2453f", "a2453f", "fair", ""],
		["office", "maghreb", 0.7, "8b6f52", "57483a", "black", "olive"],
	],
	"woman_dress": [     # printed dress
		["everyday", "europe", 1.0, "41597f", "41597f", "brown", ""],
		["worker", "europe", 1.0, "8fa3b8", "8fa3b8", "dark", "south"],  # a concierge
		["everyday", "europe", 0.9, "8c3b4a", "8c3b4a", "chestnut", ""],
		["elder", "europe", 0.6, "6f5f7f", "6f5f7f", "grey", ""],
		["worker", "europe", 0.8, "4f7363", "4f7363", "red", ""],
		["everyday", "maghreb", 1.2, "b0683a", "b0683a", "black", "olive"],
		["worker", "maghreb", 0.9, "5b7f86", "5b7f86", "dark", "olive"],
		["everyday", "africa", 0.7, "c08a2e", "c08a2e", "black", "brown"],
	],
	"woman_blouse": [    # blouse, trousers
		["office", "europe", 1.0, "efeae0", "34394a", "brown", ""],
		["youth", "europe", 0.8, "ddb84e", "3c4a66", "dark", ""],
		["tourist", "europe", 1.0, "e8b9b0", "c9bfa8", "blond", ""],
		["worker", "europe", 0.9, "8fb0a6", "57504a", "chestnut", ""],
		["tourist", "europe", 0.8, "a8b9d2", "74757a", "fair", ""],
		["youth", "europe", 0.7, "3a3a3d", "8c8f95", "red", ""],
		["youth", "maghreb", 0.8, "e3d9c4", "4b3b38", "black", "olive"],
		["everyday", "maghreb", 0.8, "8a4a55", "44484f", "black", "olive"],
	],
	"woman_old": [       # sweater, full skirt, a perm
		["elder", "europe", 1.0, "7d6f82", "4d4a52", "white", ""],
		["elder", "europe", 0.9, "a99a86", "5b4c40", "grey", ""],
		["elder", "europe", 0.8, "2e3850", "61646b", "white", ""],
		["elder", "europe", 0.7, "2b2a2c", "2b2a2c", "grey", "south"],   # a widow of the south, in black
		["elder", "europe", 0.6, "8aa0ae", "4a5568", "white", ""],
		["elder", "maghreb", 1.0, "6d3f39", "4f4440", "grey", "olive"],
		["worker", "europe", 1.0, "5a7391", "474d5c", "dark", "south"],
		["worker", "europe", 0.8, "84625c", "5a5450", "salt", ""],
	],
	"woman_african": [   # striped blouse, straight skirt
		["everyday", "africa", 1.0, "d2913f", "4a2f33", "black", "deep"],
		["office", "africa", 1.0, "ece8dd", "2f3850", "black", "warm"],
		["worker", "africa", 0.9, "9fb7c9", "4d5a6d", "black", "deep"],      # an auxiliary nurse
		["youth", "africa", 1.0, "b8434a", "2b2c31", "black", "light"],
		["everyday", "africa", 0.9, "6f8f5c", "5c4a3b", "black", "light"],
		["office", "africa", 0.6, "d8b9ad", "5b5d64", "black", "light"],
		["elder", "africa", 0.4, "7c5b78", "3f3b45", "grey", "deep"],
	],
	"woman_asian": [     # blouse, trousers
		["tourist", "asia", 1.2, "f0ede4", "c0b49b", "black", "east"],
		["tourist", "asia", 1.0, "e6b8b6", "6f7278", "black", "east"],
		["everyday", "asia", 1.0, "6f93a0", "3b3e47", "black", "east"],
		["everyday", "asia", 0.8, "9c4a48", "44403f", "black", "east"],
		["office", "asia", 1.0, "e9e4d6", "343b52", "black", "east"],
		["youth", "asia", 1.0, "d9c069", "4a668c", "black", "east"],
		["worker", "asia", 0.8, "a9a08e", "4c4a4a", "black", "east"],
		["elder", "asia", 0.6, "7b7384", "47464b", "grey", "east"],
	],
}

## Every look has a number: its model and its place there, in the order of Person.PEOPLE.
static var _model := PackedInt32Array()
static var _slot := PackedInt32Array()
static var _first := PackedInt32Array()      ## Model -> its first look.


static func _static_init() -> void:
	for m in Person.PEOPLE.size():
		_first.append(_model.size())
		for k in (LOOKS[Person.PEOPLE[m]] as Array).size():
			_model.append(m)
			_slot.append(k)


static func size() -> int:
	return _model.size()


## The model that a look belongs to, as its number in Person.PEOPLE...
static func model_of(look: int) -> int:
	return _model[look]


## ...and its place among the looks of that model, which person_far.gdshader goes by.
static func slot_of(look: int) -> int:
	return _slot[look]


static func look_of(who: String, slot: int) -> int:
	return _first[Person.PEOPLE.find(who)] + slot


static func row(look: int) -> Array:
	return LOOKS[Person.PEOPLE[_model[look]]][_slot[look]]


static func kind_of(look: int) -> String:
	return row(look)[0]


static func origin_of(look: int) -> String:
	return row(look)[1]


static func weight_of(look: int) -> float:
	return row(look)[2]


static func is_woman(look: int) -> bool:
	return Person.PEOPLE[_model[look]].begins_with("woman")


## The four dyes of a look (linear): above, below, hair, skin.
static func dyes(look: int) -> PackedVector3Array:
	var r := row(look)
	return PackedVector3Array([_linear(r[3]), _linear(r[4]), _linear(HAIR[r[5]]), SKIN[r[6]]])


## The dyes of all looks of a model, for the shader of the light copies: `part` 0 above, 1 below, 2 hair, 3 skin.
static func palette(who: String, part: int) -> PackedVector3Array:
	var out := PackedVector3Array()
	for k in SLOTS:
		out.append(dyes(look_of(who, mini(k, (LOOKS[who] as Array).size() - 1)))[part])
	return out


static func _linear(hex: String) -> Vector3:
	var c := Color(hex).srgb_to_linear()
	return Vector3(c.r, c.g, c.b)
