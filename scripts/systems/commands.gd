class_name Commands
extends RefCounted
## What can be typed into the command line, and what is suggested meanwhile. CommandLine shows it, Game.run_command does it.
##
## A new command needs an entry in LIST, its choices in _choices(), and a branch in Game.run_command.
## The name of a choice is enough: "cx" suggests the same as "voiture cx", and "louvre" the same as "gps louvre".

const LIST := {"voiture": "tous les véhicules", "gps": "tous les lieux"}      ## With what it offers.
## Other words for a command, which are understood and not suggested. The first one had an English name until 2026-12-29.
const SAME := {"spawn": "voiture"}
## Two of the open cars are the same model as a closed one.
const REMARKS := {"targa_open": "toit ouvert", "porsche911_open": "toit ouvert"}
## Other words that find a vehicle.
const ALSO := {
	"rolltop": "deuche deudeuche", "golf1": "vw", "beetle": "vw beetle kafer", "renault4": "4l", "renault4_f4": "van fourgonnette",
	"renault4_ptt": "van fourgonnette poste mail", "renault12_police": "wagon pie", "volvo245": "wagon break", "sc10": "bus autobus", "pr180": "bus autobus articulé",
	"landau": "limousine", "corniche": "convertible cabriolet décapotable", "targa": "gts", "targa_open": "open cabriolet décapotable", "porsche911_open": "open cabriolet décapotable",
	"j7": "van fourgon", "j9": "van fourgon", "typeh": "van fourgon hy tube", "estafette": "van fourgon",
	"trafic": "van fourgon", "trafic_sos": "van fourgon breakdown dépanneuse", "sg2": "van truck fourgon camionnette", "w123_taxi": "cab", "peugeot504_taxi": "cab", "peugeot505_taxi": "cab", "talbot1510_taxi": "cab simca", "talbot1510": "simca",
	"countach": "lambo lp500 lp 500 s", "renault20": "r20", "renault30": "r30", "rancho": "matra simca", "w116": "limousine classe s", "mulsanne": "limousine", "f275": "berlinetta v12", "testarossa": "flat 12", "camargue": "pininfarina",
	"panda": "fiat giugiaro",
	"rangerover": "land rover 4x4 tout terrain",
	"a310": "renault",
	"xj6": "xj 6 limousine",
	"xj12": "xj 12 v12 limousine",
	"a112": "lancia",
	"jn90": "fire truck engine firetruck lorry camion pompiers", "berliet770": "fire truck ladder firetruck lorry camion pompiers grande échelle",
}
const PLAIN := {"é": "e", "è": "e", "ê": "e", "ë": "e", "à": "a", "â": "a", "ä": "a", "î": "i", "ï": "i", "ô": "o", "ö": "o", "ù": "u", "û": "u", "ü": "u", "ç": "c", "œ": "oe", "ÿ": "y",
	"-": " ", "(": " ", ")": " ", "_": " ", "'": " ", "’": " ", ",": " ", ".": " "}
const NO_MATCH := 1000

static var recent := {}                    ## Command -> its latest choices, the last one first: on top as long as nothing is typed.
static var _known := {}                    ## Choice -> [its words, the same without spaces, its initials with whole numbers, words of ALSO]


## The suggestions for what is typed, the best one first: {"text": to complete the line, "label", "command", "choice"}.
## Without a "choice" it is a command that still wants one. `only`: the command is known, and what is typed is a choice.
static func suggest(typed: String, only := "") -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var line := typed.strip_edges(true, false)
	if not only.is_empty():
		_add_choices(out, only, line)
		for f in out:
			f["text"] = f["label"]
		return out
	var space := line.find(" ")
	var first := (line if space < 0 else line.left(space)).to_lower()
	first = SAME.get(first, first)
	if space >= 0 and LIST.has(first) and _works(first):
		_add_choices(out, first, line.substr(space + 1))
		return out
	for command: String in LIST:
		if command.begins_with(first) and space < 0 and _works(command):
			out.append({"text": command + " ", "label": command, "command": command, "choice": ""})
	_add_choices(out, "voiture", line)
	if not line.is_empty() and _works("gps"):
		_add_choices(out, "gps", line)
	return out


static func remember(command: String, choice: String) -> void:
	var latest: Array = recent.get_or_add(command, [])
	latest.erase(choice)
	latest.push_front(choice)
	if latest.size() > 5:
		latest.pop_back()


## The invented city has no places with a name of their own.
static func _works(command: String) -> bool:
	return command != "gps" or City.paris != null


## How a choice is called in the list.
static func label_of(kind: String) -> String:
	var label := VehicleFactory.display_name(kind)
	return "%s (%s)" % [label, REMARKS[kind]] if REMARKS.has(kind) else label


static func _add_choices(out: Array[Dictionary], command: String, query: String) -> void:
	if command == "gps":
		_add_places(out, query)
		return
	var words := _words(query)
	var latest: Array = recent.get(command, [])
	var found := []
	for choice: String in VehicleFactory.KINDS:
		var rank := _rank(choice, words)
		if rank < NO_MATCH:
			if words.is_empty() and latest.has(choice):
				rank = latest.find(choice) - latest.size()
			found.append([rank * 10 + (0 if words.is_empty() else (_known[choice][0] as PackedStringArray).size()), plain(label_of(choice)), choice])
	# By rank, the plain models before the longer names of their variants, then by name, with the numbers in their order: Renault 5 before Renault 11.
	found.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0] if a[0] != b[0] else a[1].naturalnocasecmp_to(b[1]) < 0)
	for f: Array in found:
		var label := label_of(f[2])
		out.append({"text": "%s %s" % [command, label], "label": label, "command": command, "choice": f[2]})


## Places are too many to look at one by one like the vehicles: ParisPlaces has its own way.
static func _add_places(out: Array[Dictionary], query: String) -> void:
	var labels: Array = recent.get("gps", []).duplicate() if _words(query).is_empty() else []
	for i in ParisPlaces.find(query):
		if not labels.has(ParisPlaces.label(i)):
			labels.append(ParisPlaces.label(i))
	for label: String in labels:
		out.append({"text": "gps " + label, "label": label, "command": "gps", "choice": label})


## How well a choice fits: every word that was typed must be found in it somewhere. 0 is best.
static func _rank(choice: String, typed: PackedStringArray) -> int:
	if not _known.has(choice):
		_known[choice] = _describe(choice)
	var known: Array = _known[choice]
	var rank := 0
	for word in typed:
		var best := NO_MATCH
		for own: String in known[0]:
			if own.begins_with(word):
				best = 0 if own == word else mini(best, 1)
		if best == NO_MATCH:
			for other: String in known[3]:
				if other.begins_with(word):
					best = 2
		if best == NO_MATCH:
			# "renault5" and "r5"
			if (known[1] as String).begins_with(word) or (known[2] as String).begins_with(word):
				best = 2
			elif word.length() > 1 and (known[1] as String).contains(word):
				best = 3
			else:
				return NO_MATCH
		rank += best
	return rank


static func _describe(choice: String) -> Array:
	var words := _words(label_of(choice))
	var initials := ""
	for w in words:
		initials += w if w[0].is_valid_int() else w[0]
	return [words, "".join(words), initials, _words("%s %s" % [ALSO.get(choice, ""), choice])]


static func _words(text: String) -> PackedStringArray:
	return plain(text).split(" ", false)


## In small letters without accents, which not every keyboard has, and nothing but spaces between words.
static func plain(text: String) -> String:
	var out := text.to_lower()
	for c: String in PLAIN:
		out = out.replace(c, PLAIN[c])
	return out
