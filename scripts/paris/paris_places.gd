class_name ParisPlaces
extends RefCounted
## Where the GPS can lead to: the landmarks of the city map, the famous buildings (Monuments) and every street, found by a few letters of their names.
##
## The streets are in assets/paris/streets.bin (tools/paris/street_list.py). They are read when somebody asks for the first time.
## A search goes through all of them at every letter, so it asks whole strings for words instead of taking them apart.

const MOST := 50                ## So many suggestions at once.
const OTHER := 3                ## Rank of a word that is not in the name of a street, but in where it is. 0: a word of the name, 1: the beginning of one.
const SAME := 300.0             ## A square that a landmark is named after, this near to it, is not listed twice (m).
const FAMOUS := 110              ## What a famous building has against it beforehand: a name on the map comes before it, a street of the same name after it.
const BY_ANOTHER := 120          ## And if one of its other words was typed. The names that have the word itself come first.
const PART := 5                  ## And if its name begins with what it is: "Sorbonne" before "Chapelle de la Sorbonne".
const LESSER := 100              ## And a statue or a tomb: whoever types "Danton" wants the street.
const LESSER_WHAT := ["statue", "monument", "tombe", "tombes", "tombeau", "caserne"]
const OUTSIDE := 80              ## And what is not in Paris.
const KINDS := ["rue", "avenue", "ave", "av", "boulevard", "bd", "place", "square", "quai", "allee", "passage", "street"]      ## What people mix up.
const SMALL := ["rue", "avenue", "boulevard", "place", "de", "du", "des", "la", "le", "les", "l", "d", "et", "a", "aux", "au"]     ## Words that say little about a street.
const SHORT := {"st": "saint", "ste": "sainte", "bd": "boulevard", "bld": "boulevard", "blvd": "boulevard", "fbg": "faubourg", "fg": "faubourg",
	"pte": "porte", "sq": "square", "imp": "impasse", "gal": "general", "dr": "docteur", "mal": "marechal"}
## What a famous building is says little about which one it is, at the beginning of its name.
const WHAT := ["eglise", "chapelle", "basilique", "cathedrale", "temple", "synagogue", "couvent", "centre", "pont", "passerelle", "palais", "hotel", "musee", "lycee",
	"hopital", "mairie", "tour", "tours", "gare", "marche", "maison", "ambassade", "ministere", "piscine", "moulin"]
## Other words that find a landmark.
const ALSO := {
	"Arc de Triomphe": "etoile arch triumph", "Tour Eiffel": "tower champ de mars", "Invalides": "napoleon", "Louvre": "musee museum pyramide", "Notre-Dame": "cathedrale cathedral",
	"Hôtel de Ville": "mairie city hall", "Tour Montparnasse": "tower", "Luxembourg": "garden", "Jardin des Plantes": "garden", "Saint-Lazare": "gare station",
	"Opéra Garnier": "opera house", "Gare du Nord": "north station", "Gare de l’Est": "east station", "Gare de Lyon": "station", "Sacré-Cœur": "montmartre butte basilique",
	"Place du Tertre": "montmartre", "Père-Lachaise": "cimetiere cemetery", "Orsay": "musee museum",
	"Salpêtrière": "hopital hospital", "La Santé": "prison", "Marché aux Puces": "flea market clignancourt", "Gare d’Ivry": "station",
	"Buttes-Chaumont": "parc park",
}

static var _labels := PackedStringArray()       ## As one reads them. The landmarks come first, then the ring road, the famous buildings and the streets.
static var _names := PackedStringArray()        ## The same without where it is.
static var _at := PackedVector2Array()
static var _keys := PackedStringArray()         ## The words of the name, in plain letters, with a space before and after each.
static var _others := PackedStringArray()       ## The other words that find it.
static var _weight := PackedInt32Array()        ## What a place has against it beforehand: a hundred for every word that says something, and less for landmarks, Paris and long streets.
static var _where := PackedStringArray()        ## The words of where each famous building is.
static var _landmarks := 0                      ## How many there are. The next place is the ring road.
static var _streets := 0                        ## The number of the first street.


## The numbers of the places that fit, the best one first. Without a word: the landmarks.
static func find(typed: String, most := MOST) -> PackedInt32Array:
	_prepare()
	var words := plain(typed).split(" ", false)
	var out := PackedInt32Array()
	if words.is_empty():
		for i in _landmarks:
			out.append(i)
		return out
	# What to look for, for each word: the beginning of one, and the whole word.
	var begins: Array[PackedStringArray] = []
	var wholes: Array[PackedStringArray] = []
	for w in words:
		var forms := PackedStringArray([" " + w])
		if SHORT.has(w):
			forms.append(" " + SHORT[w])
		begins.append(forms)
		wholes.append(PackedStringArray(Array(forms).map(func(f: String) -> String: return f + " ")))
	var ranked := PackedInt64Array()
	var n := words.size()
	for i in _keys.size():
		var key := _keys[i]
		var rank := 0
		var in_name := 0
		var by_another := 0
		for w in n:
			var cost := -1
			for f in begins[w].size():
				if key.contains(begins[w][f]):
					cost = 0 if key.contains(wholes[w][f]) else 1
					in_name += 1
					break
			if cost < 0:
				if _others[i].contains(begins[w][0]):
					cost = OTHER if i >= _streets else 0 if _others[i].contains(wholes[w][0]) else 1
					by_another += BY_ANOTHER if i > _landmarks and i < _streets else 0
				elif i > _landmarks and i < _streets and _where[i - _landmarks - 1].contains(begins[w][0]):
					cost = OTHER
				else:
					rank = -1
					break
			rank += cost
		# "Clichy" alone doesn't mean all the streets there.
		if rank >= 0 and (in_name > 0 or i < _streets):
			ranked.append((rank * 1000 + _weight[i] + by_another) << 20 | i)
	if ranked.is_empty() and n > 1:
		if words[0].is_valid_int():
			return find(" ".join(words.slice(1)), most)       # The game knows no house numbers.
		var rest := Array(words).filter(func(w: String) -> bool: return not KINDS.has(w))
		if rest.size() < n and not rest.is_empty():
			return find(" ".join(rest), most)
	ranked.sort()
	# A completed line means that place alone: there are a Pont d'Issy and a Pont d'Issy-les-Moulineaux, and both lead to Issy.
	var same := _labels.find(typed)
	if same >= 0:
		out.append(same)
	for r in ranked:
		if out.size() >= most:
			break
		if r & 0xFFFFF != same:
			out.append(r & 0xFFFFF)
	return out


## The number of the place that is called exactly so in the list, or -1.
static func number_of(label: String) -> int:
	_prepare()
	return _labels.find(label)


static func label(i: int) -> String:
	return _labels[i]


static func name(i: int) -> String:
	return _names[i]


## Where it is. `from`: where the player is, for the ring road, which one wants to reach at its nearest point.
static func at(i: int, from := Vector2.ZERO) -> Vector2:
	if i != _landmarks:
		return _at[i]
	var roads := City.paris.roads
	var best := Vector2.ZERO
	var best_d := INF
	for l in roads.lanes:
		if roads.on_ring(l):
			for k in range(roads.lane_at[l], roads.lane_at[l + 1]):
				var p := Vector2(roads.lane_points[k].x, roads.lane_points[k].z)
				if p.distance_squared_to(from) < best_d:
					best_d = p.distance_squared_to(from)
					best = p
	return best


static func count() -> int:
	_prepare()
	return _labels.size()


## The number of the ring road, which comes after the names on the map.
static func ring() -> int:
	_prepare()
	return _landmarks


## The number of the first street.
static func first_street() -> int:
	_prepare()
	return _streets


## In small letters without accents, which not every keyboard has, and nothing but spaces between words.
static func plain(text: String) -> String:
	return Commands.plain(text)


static func _prepare() -> void:
	if not _labels.is_empty():
		return
	var places := CityMap.PLACES.merged(CityMap.LOCAL_PLACES)
	var titles: Array = places.keys()
	titles.sort_custom(func(a: String, b: String) -> bool: return plain(a) < plain(b))
	_landmarks = titles.size()
	var labels := PackedStringArray(titles)
	var others := PackedStringArray()
	for title: String in titles:
		_at.append(places[title])
		others.append(ALSO.get(title, ""))
	var d := ParisMap.read("streets.bin")
	var streets := (d["names"] as PackedByteArray).get_string_from_utf8().split("\n")
	var towns := (d["towns"] as PackedByteArray).get_string_from_utf8().split("\n")
	var where: PackedVector2Array = d["at"]
	var size: PackedInt32Array = d["size"]
	labels.append(ParisMap.RING_ROAD)
	others.append("paris ring road peripherique")
	_at.append(Vector2.ZERO)
	_names = labels.duplicate()
	var against := PackedInt32Array([150])       # What each place after the landmarks has against it: a landmark is the better answer, then Paris, then the longer street.
	var there := PackedStringArray()
	for m: Array in Monuments.LIST:
		_names.append(m[0])
		_at.append(Vector2(m[1], m[2]))
		labels.append("%s (%s)" % [m[0], m[3]])
		others.append(m[4])
		there.append(m[3])
		var paris := (m[3] as String).unicode_at(0) < 58          # a figure: "4e"
		var what := plain(m[0]).get_slice(" ", 0)
		against.append(FAMOUS + (LESSER if LESSER_WHAT.has(what) else PART if WHAT.has(what) else 0) + (0 if paris else OUTSIDE))
	_where = _spaced(there)
	_streets = _names.size()
	_keys = _spaced(_names)
	var known := {}
	for i in _streets:
		known[_keys[i]] = _at[i]
	var keys := _spaced(streets)
	for i in streets.size():
		if known.has(keys[i]) and where[i].distance_to(known[keys[i]]) < SAME:
			continue
		var paris := towns[i][0].is_valid_int() or towns[i] == "Paris"
		_names.append(streets[i])
		_keys.append(keys[i])
		_at.append(where[i])
		labels.append("%s (%s)" % [streets[i], towns[i]])
		others.append(towns[i] + " paris" if paris else towns[i])
		against.append(150 + (0 if paris else 40) + int(clampf(39.0 - 5.0 * log(size[i] / 1000.0) / log(2.0), 0.0, 39.0)))
	_others = _spaced(others)
	var telling := " " + " \n ".join(_keys) + " "
	for what: String in WHAT:
		telling = telling.replace("\n  %s " % what, "\n  ")
	for small: String in SMALL:
		telling = telling.replace(" %s " % small, " ")
	var kept := telling.split("\n")
	_weight.resize(labels.size())
	for i in labels.size():
		_weight[i] = kept[i].split(" ", false).size() * 100 + (0 if i < _landmarks else against[i - _landmarks])
	_labels = labels


## The words of each text, with a space before and after each. All at once: one long text is much faster than thousands of short ones.
static func _spaced(texts: PackedStringArray) -> PackedStringArray:
	var lines := plain("\n".join(texts)).split("\n")
	for i in lines.size():
		lines[i] = " %s " % " ".join(lines[i].split(" ", false))
	return lines
