class_name RailStation
## The stations of line 6 (and of line 2, with the walls and roofs of RailCanopy) above the streets as one enters them: two platforms under a pitched roof, whose middle is of glass, between walls of white tiles; and the stairs that lead there
## from the street. Drawn after photos (research folder, Metro/Stations of line 6). They all follow one plan from 1906. Passy has a script of its own (PassyStation).
##
## metro.py had slabs with a flat roof here, too short for a train and with no way up. RailBed takes those away, and puts all this into the chunks when they are read, on worker threads:
## `add` what one sees from afar and runs into, `add_fittings` what one sees from close by. Everything is counted along RailPen's axes: x from the middle of the platforms towards the
## end where the stairs are, y from the top of the rails, z from the middle of the line outwards.

## HALL: below the viaduct hangs a hall. One stair leads up to it from the middle of the boulevard, and one from there to each platform. STEPS: a stair from the street to each platform.
## HOUSE: the line lies in a cutting, and a house stands above it, with a stair down to each platform. WINGS: the platforms lie about as high as the street, and a covered passage leads from the end of
## each to it (RailTrench). QUAY: Quai de la Rapée (RailQuay). GALLERY: the station in the hall of the Gare d'Austerlitz (RailGallery). BANK: Malakoff-Rue Étienne Dolet (RailMalakoff). BASIN: Bastille (RailBastille). Those four have hardly more in
## common with the others than their platforms.
enum { HALL, STEPS, HOUSE, WINGS, QUAY, GALLERY, BANK, BASIN }

const LONG := 38.0                        ## Half the length of the platforms (m).
const BAYS := 19
const BAY := 2.0 * LONG / BAYS
const EDGE := 3.1                         ## Of a platform, from the middle of the line,
const INSIDE := 7.46                      ## its wall,
const OUTSIDE := 7.75
const LEVEL := 0.91                       ## and its height.
const WALL_TOP := 4.35
const EAVES := Vector2(8.05, 4.32)        ## The roof: distance from the middle, height.
const RIDGE := Vector2(0.0, 8.10)
const GLASS := 4.0                        ## So far from the middle the panes begin.
const ARCH := Vector2(3.9, 4.05)          ## The flat arch over the tracks at both ends: half its width, the height of its feet,
const ARCH_RISE := 0.85                   ## and how much higher it is in the middle.
const NEAR := 4.55                        ## The stairs to the platforms, beside the viaduct: from here
const FAR := 7.45                         ## to there.
const CUT_LIP := 2.75                     ## In a cutting there is a roof over each platform, as at Passy.

const SLOPE := 0.5                        ## Of all stairs. A step is 17 cm high.
const RISER := 0.17
const FLOOR := -3.9                       ## Of a hall.
const HALL_AT := LONG + (LEVEL - FLOOR) / SLOPE
const HALL_LONG := 6.0
const HALL_ROOF := -1.42
const COLUMN := 2.6                       ## Of what carries it. At Chevaleret cars pass 4.6 m from the middle.
const MOUTH := 1.5                        ## Half the width of the stairs in the middle.
const HEAD := 2.62                        ## Room above the steps.

const HOUSE_HIGH := 3.2
const HOUSE_WIDE := 7.75

const FLOOR_TINT := Color(0.105, 0.102, 0.098, 0.5)
const EDGE_TINT := Color(0.46, 0.45, 0.41, 0.5)
const STEP_TINT := Color(0.20, 0.195, 0.18, 0.45)
const IRON := Color(0.115, 0.135, 0.135, 0.35)
const DARK := Color(0.030, 0.036, 0.036, 0.35)
const TILES := Color(0.62, 0.61, 0.56, 0.75)
const PLINTH := Color(0.055, 0.060, 0.060, 0.6)
const BOARDS := Color(0.36, 0.36, 0.33, 0.30)
const PANES := Color(0.190, 0.198, 0.165, 1.0)
const PANEL := Color(0.20, 0.225, 0.22, 0.40)
const BRICK := Color(0.62, 0.52, 0.34, 0.4)
const PALE := Color(0.36, 0.34, 0.30, 0.35)
const ROOF := Color(0.17, 0.18, 0.19, 0.5)
const BENCH := Color(0.13, 0.022, 0.016, 0.5)
const LAMP_BLUE := Color(0.012, 0.055, 0.16, 0.2)

const LIT := Vector2(4.0, 14.0)           ## Styles of paris.gdshader: a plain surface that the lamps of a station light at night,
const TILED := Vector2(3.0, 14.0)         ## white tiles,
const SHEER := Vector2(1.0, 11.0)         ## and panes that shine at night.
const PAINT := Vector2(0.55, 3.0)
const INDOORS := 2.0                      ## So much more has the style of what the lamps light all day, because no daylight gets there: see indoors().

enum { PLAIN, WIRED, SIGN, PAPER, GLOW, LATTICE }         ## Parts of station.gdshader.

## For each station: what kind it is, at which end its stairs are (1: towards Nation, as in reality except at Dupleix), and whether the lowest flight begins below the platforms, not beyond them.
const PLAN := {
	"Bir-Hakeim": [HALL, -1.0, false], "Dupleix": [HALL, 1.0, false], "La Motte-Picquet-Grenelle": [HALL, -1.0, false], "Cambronne": [HALL, -1.0, true],
	"Sèvres-Lecourbe": [HALL, 1.0, false], "Saint-Jacques": [HOUSE, -1.0, false], "Glacière": [HALL, -1.0, true], "Corvisart": [STEPS, -1.0, false],
	"Nationale": [HALL, -1.0, false], "Chevaleret": [HALL, -1.0, false], "Quai de la Gare": [HALL, 1.0, true], "Bel-Air": [WINGS, 1.0, false],
	"Barbès-Rochechouart": [HALL, 1.0, false], "La Chapelle": [HALL, -1.0, false], "Stalingrad": [HALL, -1.0, false], "Jaurès": [HALL, 1.0, false],
	"Gare d'Orléans-Austerlitz": [GALLERY, 1.0, false], "Quai de la Rapée": [QUAY, -1.0, false], "Malakoff-Rue Étienne Dolet": [BANK, -1.0, false],
	"Bastille": [BASIN, -1.0, false],
}
## Those of line 2 are three years older, with a roof of glass over each platform instead of one over all (RailCanopy). Their halls and stairs are the same. The real ones are at the other end at Barbès, where our boulevard
## has its lanes. At La Chapelle one really enters through a house of brick below the tracks: RailPlots takes it away.
const OLDER: Array[String] = ["Barbès-Rochechouart", "La Chapelle", "Stalingrad", "Jaurès"]

## From the foot of the stairs people have no footpath: it lies on the strip in the middle of the boulevard. These are their ways from there (x and z of RailPen, z towards their own side of the station if the stairs are
## there twice). With `true` the way leads to the end of a crosswalk, where the crowd takes them over. Elsewhere there is none that one gets to without stepping in front of the cars: the way goes on below the viaduct, and
## Passengers lets people come and go there where nobody sees it. At Bel-Air both sides differ.
const STREET := {
	"Bir-Hakeim": [true, Vector2(61.2, -5.5), Vector2(61.2, -8.6), Vector2(62.5, -9.6)], "La Motte-Picquet-Grenelle": [true, Vector2(66.4, -10.1)], "Cambronne": [true, Vector2(25.0, 7.9)],
	"Sèvres-Lecourbe": [true, Vector2(64.5, 3.5), Vector2(56.0, 5.0), Vector2(20.0, 5.2), Vector2(10.2, 8.4)], "Saint-Jacques": [true, Vector2(60.4, 7.5), Vector2(58.4, 9.3), Vector2(53.8, 10.2), Vector2(51.6, 10.2), Vector2(48.6, 8.7)],
	"Dupleix": [false, Vector2(108.0, 0.0)], "Glacière": [false, Vector2(-8.0, 0.0)], "Corvisart": [false, Vector2(104.0, 5.5)], "Nationale": [false, Vector2(62.5, 3.5), Vector2(56.0, 4.6), Vector2(14.0, 4.6)],
	"Chevaleret": [false, Vector2(82.0, 0.0)], "Quai de la Gare": [false, Vector2(-8.0, 0.0)],
	"Barbès-Rochechouart": [true, Vector2(62.5, 5.0), Vector2(59.6, 8.6)], "La Chapelle": [true, Vector2(62.7, 10.0)], "Stalingrad": [true, Vector2(64.7, 0.2)],
	"Jaurès": [false, Vector2(104.0, 0.0)],
	"Gare d'Orléans-Austerlitz": [true, Vector2(45.8, -5.6)], "Quai de la Rapée": [true, Vector2(54.0, -14.0)], "Malakoff-Rue Étienne Dolet": [true, Vector2(43.7, -11.0)],
	"Bastille": [true, Vector2(23.0, 9.6)], "Bastille on the right": [true, Vector2(23.0, 9.6)],
	"Bel-Air": [true, Vector2(56.0, 6.4), Vector2(98.0, 6.2), Vector2(100.8, 8.1)], "Bel-Air on the right": [true, Vector2(69.0, 6.2), Vector2(176.0, 6.2), Vector2(178.9, 7.6)],
}

## The survey has footpaths right across the foot of these stairs.
const IN_THE_WAY: Array[String] = ["Stalingrad"]

static var _material: ShaderMaterial


static func warm_up() -> void:
	if _material == null:
		_material = ShaderMaterial.new()
		_material.shader = load("res://shaders/station.gdshader")
		_material.set_shader_parameter("signs", load("res://assets/trains/station_signs.png"))


static func set_night(night: float) -> void:
	if _material != null:
		_material.set_shader_parameter("night", night)


static func material() -> ShaderMaterial:
	return _material


static func has(line: RailLine, station: int) -> bool:
	return line.station_open[station] == 1 and PLAN.has(line.stations[station])


static func pen(line: RailLine, station: int, shift: Vector3) -> RailPen:
	return RailPen.new(line, line.station_at[station], PLAN[line.stations[station]][1], shift)


## Its pieces, each of which goes into the chunk that its middle lies in: from where to where along x.
static func pieces(line: RailLine, station: int) -> PackedVector2Array:
	match PLAN[line.stations[station]][0]:
		QUAY:
			return RailQuay.pieces()
		GALLERY:
			return RailGallery.pieces()
		BANK:
			return RailMalakoff.pieces()
		BASIN:
			return RailBastille.pieces()
	var out := PackedVector2Array()
	for i in BAYS:
		out.append(Vector2(-LONG + i * BAY, -LONG + (i + 1) * BAY))
	if PLAN[line.stations[station]][0] == WINGS:
		return out
	out.append(Vector2(LONG, foot(line, station, 1).x))
	out.append(Vector2(LONG, foot(line, station, -1).x))
	match PLAN[line.stations[station]][0]:
		HALL:
			out.append(Vector2(HALL_AT, HALL_AT + HALL_LONG))
			var f := foot(line, station, 0)
			out.append(Vector2(hall_door(line, station), f.x))
		HOUSE:
			out.append(house(line, station))
	if OLDER.has(line.stations[station]):
		out.append_array(RailCanopy.pieces(line, station))
	return out


## The end of the hall that the stairs from the street reach.
static func hall_door(line: RailLine, station: int) -> float:
	return HALL_AT if PLAN[line.stations[station]][2] else HALL_AT + HALL_LONG


## Where a flight ends that leads from a platform (side 1 or -1) or from the hall (0): x and y.
static func foot(line: RailLine, station: int, side: int) -> Vector2:
	var plan: Array = PLAN[line.stations[station]]
	match plan[0]:
		HALL:
			if side != 0:
				return Vector2(HALL_AT, FLOOR)
			var from := hall_door(line, station)
			var way := -1.0 if plan[2] else 1.0
			for k in 400:
				var x := from + way * k * 0.05
				var y := FLOOR - SLOPE * k * 0.05
				if y <= line.street_beside(station, plan[1], 0, x):
					return Vector2(x, y)
		STEPS:
			for k in 400:
				var y := LEVEL - SLOPE * k * 0.05
				if y <= line.street_beside(station, plan[1], side, LONG + k * 0.05):
					return Vector2(LONG + k * 0.05, y)
		HOUSE:
			var y := house_floor(line, station)
			return Vector2(LONG + (y - LEVEL) / SLOPE, y)
		WINGS:
			return RailTrench.foot(pen(line, station, Vector3.ZERO), side)
	return Vector2(LONG, LEVEL)


static func house_floor(line: RailLine, station: int) -> float:
	return line.street_beside(station, PLAN[line.stations[station]][1], 0, _mouth_x(line, station) + 1.5) + 0.02


## Where the tunnel begins beyond the stairs, measured along x.
static func _mouth_x(line: RailLine, station: int) -> float:
	var best := INF
	for m in line.mouths:
		var x: float = (m.x - line.station_at[station]) * PLAN[line.stations[station]][1]
		if x > 0.0:
			best = minf(best, x)
	return best


static func house(line: RailLine, station: int) -> Vector2:
	return Vector2(foot(line, station, 1).x, _mouth_x(line, station))


## The station whose house stands right before a mouth of a tunnel, or -1.
static func house_at(line: RailLine, m: Vector4) -> int:
	for i in line.stations.size():
		if has(line, i) and PLAN[line.stations[i]][0] == HOUSE and absf(line.station_at[i] + _mouth_x(line, i) * PLAN[line.stations[i]][1] - m.x) < 0.5:
			return i
	return -1


## What of the baked map must go: rows for RailCut.clear.
static func in_the_way(line: RailLine, n: int, station: int) -> Array:
	var s := line.station_at[station]
	if PLAN[line.stations[station]][0] in [BANK, BASIN]:
		return []                         # RailPlots and RailBank
	if PLAN[line.stations[station]][0] == WINGS:
		return [[n, s + RailTrench.FROM, s + RailTrench.TO, -1.0, 9.0, -1.0, 9.0]]          # the roof of the house that stands there
	if PLAN[line.stations[station]][0] == GALLERY:
		return [[n, s - 46.0, s + 46.0, 2.95, 9.4, -1.4, 6.7], [n, s - 46.0, s + 46.0, -1.0, 9.4, 3.8, 6.7]]
	var low := -4.8 if line.dug_at(s) > 0.0 or line.street_beside(station, -1.0, 1, 30.0) > -5.0 else -1.3
	return [[n, s - 42.0, s + 42.0, 4.5, 8.7, low, 6.7], [n, s - 38.2, s + 38.2, 2.95, 8.7, low, 6.7], [n, s - 42.0, s + 42.0, -1.0, 8.7, 4.6, 6.7]]


## Where a station has a floor of its own, and RailPlots may lay no pavement in place of the survey's house.
static func floors(line: RailLine, station: int) -> Array[RailCut.Hole]:
	match PLAN[line.stations[station]][0]:
		QUAY:
			return RailQuay.floors(line, station)
		BANK:
			return RailMalakoff.floors(line, station)
		BASIN:
			return RailBastille.floors(line, station)
	return []


# --- What one sees from afar and runs into ---

static func add(line: RailLine, station: int, piece: int, shift: Vector3, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var p := pen(line, station, shift)
	var kind: int = PLAN[line.stations[station]][0]
	if kind == QUAY:
		RailQuay.add(p, piece, seen, solid)
		return
	if kind == GALLERY:
		RailGallery.add(p, piece, seen, solid)
		return
	if kind == BANK:
		RailMalakoff.add(p, piece, seen, solid)
		return
	if kind == BASIN:
		RailBastille.add(p, piece, seen, solid)
		return
	if piece < BAYS and OLDER.has(line.stations[station]):
		RailCanopy.add_bay(p, piece, seen, solid)
	elif piece < BAYS:
		_bay(p, piece, kind, station, seen, solid)
	elif piece < BAYS + 2:
		_side_stairs(p, 1.0 if piece == BAYS else -1.0, kind, foot(line, station, 1 if piece == BAYS else -1), seen, solid)
	elif kind == HOUSE:
		_house(p, house(line, station), house_floor(line, station), seen, solid)
	elif piece == BAYS + 2:
		_hall(p, PLAN[line.stations[station]][2], seen, solid)
	elif piece > BAYS + 3:
		RailCanopy.add_stone(p, station, piece - BAYS - 4, seen, solid)
	else:
		_middle_stairs(p, hall_door(line, station), foot(line, station, 0), seen, solid)


static func roof_at(z: float) -> float:
	return lerpf(RIDGE.y, EAVES.y, z / EAVES.x)


static func _bay(p: RailPen, i: int, kind: int, station: int, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var a := -LONG + i * BAY
	var b := a + BAY
	var first := i == 0
	var last := i == BAYS - 1
	var asphalt := Vector2(ParisLook.ASPHALT, ParisDetail.SURFACE)
	var lime := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)
	var brick := Vector2(ParisLook.BRICK, ParisDetail.SURFACE)
	var zinc := Vector2(ParisLook.ZINC, ParisDetail.SURFACE)
	var ends := (RailPen.START if first else 0) | (RailPen.END if last else 0)
	var cutting := kind == HOUSE or kind == WINGS
	for side: float in [-1.0, 1.0]:
		platform(p, side, a, b, ends, seen, solid)
		# The wall. Its iron posts and the piers outside stand at the ends of the bays.
		p.box(seen, side, a, b, INSIDE, OUTSIDE, LEVEL, LEVEL + 0.24, PLINTH, LIT, RailPen.NEAR)
		p.box(seen, side, a, b, INSIDE, OUTSIDE, LEVEL + 0.24, 3.42, TILES, TILED, RailPen.NEAR)
		p.box(seen, side, a, b, INSIDE, OUTSIDE, 3.42, WALL_TOP, DARK, LIT, RailPen.NEAR)
		p.box(solid, side, a, b, INSIDE, OUTSIDE, LEVEL, WALL_TOP, TILES, lime, RailPen.NEAR | RailPen.FAR | ends)
		if not cutting:
			p.box(seen, side, a, b, OUTSIDE - 0.05, OUTSIDE, -0.35, 3.95, BRICK, brick, RailPen.FAR | ends)
			p.box(seen, side, a, b, INSIDE, OUTSIDE + 0.06, 3.95, 4.24, PALE, lime, RailPen.BELOW | RailPen.FAR | ends)
			p.box(seen, side, a, b, INSIDE, OUTSIDE + 0.08, -0.62, -0.35, PALE, lime, RailPen.TOP | RailPen.BELOW | RailPen.FAR | ends)
			p.box(seen, side, a - 0.28 if not first else a, a + 0.28, OUTSIDE, OUTSIDE + 0.14, -0.35, 3.95, PALE, lime, RailPen.SIDES | RailPen.ENDS)
			if last:
				p.box(seen, side, b - 0.28, b, OUTSIDE, OUTSIDE + 0.14, -0.35, 3.95, PALE, lime, RailPen.SIDES | RailPen.ENDS)
			var low := p.line.street_beside(station, p.way if a + b > 0.0 else -p.way, int(side), absf(a + b) * 0.5)
			if low > -5.0:
				# On an embankment the wall goes on down to the street.
				for mb: MeshBuilder in [seen, solid]:
					p.box(mb, side, a, b, OUTSIDE - 0.2, OUTSIDE, low - 0.6, -0.35, PALE, lime, RailPen.FAR | ends)
			else:
				girders(p, side, a, b, ends, IRON, seen)
		if kind == WINGS:
			RailTrench.outer_wall(p, side, a, b, seen)
		if cutting:
			_platform_roof(p, side, a, b, i, first or last, seen, solid)
			continue
		# The roof: sheet metal over the platforms, glass over the tracks.
		var bend := Vector2(GLASS, roof_at(GLASS))
		p.slope(seen, side, a, b, EAVES, bend, true, ROOF, zinc)
		p.slope(seen, side, a, b, bend, RIDGE, true, PANES, SHEER)
		var under := Vector2(0.0, -0.10)
		p.slope(seen, side, a, b, EAVES + under, bend + under, false, BOARDS, LIT)
		for upper: bool in [true, false]:
			p.slope(solid, side, a, b, EAVES, RIDGE, upper, ROOF, lime)
		p.box(seen, side, a, b, EAVES.x - 0.02, EAVES.x + 0.10, EAVES.y - 0.15, EAVES.y + 0.03, IRON, PAINT, RailPen.TOP | RailPen.BELOW | RailPen.FAR | ends)
		p.box(seen, side, a, b, OUTSIDE, EAVES.x, 4.2, 4.24, IRON, PAINT, RailPen.BELOW)
	if not cutting:
		p.box(seen, 1.0, a, b, -0.16, 0.16, RIDGE.y - 0.05, RIDGE.y + 0.07, IRON, PAINT, RailPen.TOP | RailPen.SIDES | ends)
	if first or last:
		_end(p, a if first else b, last, cutting, seen, solid)


## One bay of a platform: asphalt with an edge of pale stone, on girders.
static func platform(p: RailPen, side: float, a: float, b: float, ends: int, seen: MeshBuilder, solid: MeshBuilder) -> void:
	p.box(seen, side, a, b, EDGE + 0.42, INSIDE, 0.0, LEVEL, FLOOR_TINT, LIT, RailPen.TOP)
	p.box(seen, side, a, b, EDGE, EDGE + 0.42, LEVEL - 0.2, LEVEL, EDGE_TINT, LIT, RailPen.TOP | RailPen.NEAR | ends)
	p.box(seen, side, a, b, EDGE + 0.10, EDGE + 0.42, -0.16, LEVEL - 0.2, DARK, LIT, RailPen.NEAR | ends)
	p.box(seen, side, a, b, EDGE + 0.42, INSIDE, -0.3, LEVEL, IRON, PAINT, ends)
	p.box(solid, side, a, b, EDGE, INSIDE, -0.16, LEVEL, IRON, Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE), RailPen.TOP | RailPen.NEAR | ends)


## What carries it beside the viaduct.
static func girders(p: RailPen, side: float, a: float, b: float, ends: int, tint: Color, seen: MeshBuilder) -> void:
	p.box(seen, side, a, b, 4.2, OUTSIDE, -1.05, -0.3, tint, PAINT, RailPen.BELOW | ends)
	p.box(seen, side, a, b, OUTSIDE - 0.2, OUTSIDE + 0.03, -1.35, -0.62, tint, PAINT, RailPen.BELOW | RailPen.NEAR | RailPen.FAR | ends)
	for x: float in [a + 0.06, a + BAY * 0.5]:
		p.slant(seen, side, x, x + 0.14, 4.2, OUTSIDE - 0.1, -1.62, -1.05, -1.62, -1.05, tint, PAINT, RailPen.BELOW | RailPen.FAR | RailPen.ENDS)


## A roof over one platform on a row of columns, higher in the middle than at its edges, open towards the tracks.
static func _platform_roof(p: RailPen, side: float, a: float, b: float, i: int, closed: bool, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var zinc := Vector2(ParisLook.ZINC, ParisDetail.SURFACE)
	var outer := Vector2(7.86, 4.42)
	var top := Vector2(5.55, 5.28)
	var lip := Vector2(CUT_LIP, 4.66)
	var under := Vector2(0.0, -0.09)
	for q: Array in [[outer, top], [top, lip]]:
		p.slope(seen, side, a, b, q[0], q[1], true, ROOF, zinc)
		p.slope(seen, side, a, b, q[0] + under, q[1] + under, false, BOARDS, LIT)
		for upper: bool in [true, false]:
			p.slope(solid, side, a, b, q[0], q[1], upper, ROOF, zinc)
	p.box(seen, side, a, b, lip.x, lip.x + 0.05, lip.y - 0.24, lip.y + 0.02, IRON, PAINT, RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
	if i % 2 == 0:
		var x := a + 0.4
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, side, x, x + 0.14, 4.68, 4.82, LEVEL, 5.0, IRON, PAINT, RailPen.SIDES | RailPen.ENDS)
		p.box(seen, side, x + 0.02, x + 0.12, 2.9, 7.4, 4.42, 4.54, IRON, PAINT, RailPen.BELOW | RailPen.ENDS)
	if closed:
		var x := a if i == 0 else b
		for q: Array in [[outer, top], [top, lip]]:
			for looks: float in [-1.0, 1.0]:
				p.quad(seen, Vector3(x, lip.y - 0.24, side * q[0].x), Vector3(x, lip.y - 0.24, side * q[1].x), Vector3(x, q[1].y, side * q[1].x), Vector3(x, maxf(q[0].y, lip.y - 0.24), side * q[0].x),
					Vector3(looks, 0.0, 0.0), DARK, PAINT)


## The lower edge of what closes a station at its ends, at z metres from the middle.
static func arch_at(z: float) -> float:
	return ARCH.y + ARCH_RISE * (1.0 - pow(z / ARCH.x, 2.0)) if z < ARCH.x else 3.42


## One end of the platforms: a pane of glass under the roof with a flat arch over the tracks; below it a wall, or the way to the stairs.
static func _end(p: RailPen, x: float, stairs: bool, cutting: bool, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var out := 1.0 if stairs else -1.0
	var lime := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)
	for side: float in [-1.0, 1.0]:
		if not cutting:
			var at := PackedFloat32Array([0.0, 1.0, 2.0, 3.0, ARCH.x - 0.001, ARCH.x + 0.001, 5.6, INSIDE + 0.02, EAVES.x - 0.3])
			for k in at.size() - 1:
				var z0 := at[k]
				var z1 := at[k + 1]
				if z1 - z0 < 0.01:
					continue
				var a := Vector3(x, arch_at(z0) if z0 < INSIDE else WALL_TOP - 0.2, side * z0)
				var b := Vector3(x, arch_at(z1) if z0 < INSIDE else WALL_TOP - 0.2, side * z1)
				var c := Vector3(x, roof_at(z1) - 0.02, side * z1)
				var d := Vector3(x, roof_at(z0) - 0.02, side * z0)
				p.quad(seen, a, b, c, d, Vector3(out, 0.0, 0.0), PANES if z0 < ARCH.x else PANEL, SHEER if z0 < ARCH.x else PAINT)
				if z0 >= ARCH.x:
					p.quad(seen, a - Vector3(out * 0.06, 0.0, 0.0), b - Vector3(out * 0.06, 0.0, 0.0), c - Vector3(out * 0.06, 0.0, 0.0), d - Vector3(out * 0.06, 0.0, 0.0), Vector3(-out, 0.0, 0.0), PANEL, LIT)
				for looks: float in [-1.0, 1.0]:
					p.quad(solid, a, b, c, d, Vector3(looks, 0.0, 0.0), PANEL, lime)
				if z0 < ARCH.x:
					# The iron of the arch.
					var h := Vector3(0.0, 0.20, 0.0)
					var o := Vector3(out * 0.08, 0.0, 0.0)
					p.quad(seen, a + o, b + o, b + o + h, a + o + h, Vector3(out, 0.0, 0.0), IRON, PAINT)
					p.quad(seen, a - o, b - o, b - o + h, a - o + h, Vector3(-out, 0.0, 0.0), IRON, LIT)
					p.quad(seen, a - o, b - o, b + o, a + o, Vector3.DOWN, IRON, LIT)
			p.box(seen, side, x - 0.09, x + 0.09, ARCH.x - 0.05, ARCH.x + 0.13, LEVEL, ARCH.y + 0.1, IRON, LIT, RailPen.SIDES | RailPen.ENDS)
		var gate := ARCH.x if not cutting else NEAR
		_barrier(p, side, x, seen, solid)
		if stairs:
			for mb: MeshBuilder in [seen, solid]:
				p.box(mb, side, x - 0.08, x + 0.08, NEAR - 0.14, NEAR, LEVEL, 3.44 if not cutting else 4.5, IRON, LIT, RailPen.SIDES | RailPen.ENDS)
		else:
			p.box(seen, side, x, x + 0.12, gate, INSIDE, LEVEL, 3.44 if not cutting else 4.5, TILES, TILED, RailPen.END)
			p.box(seen, side, x, x + 0.12, gate, INSIDE, LEVEL, 3.44 if not cutting else 4.5, PANEL, PAINT, RailPen.START | RailPen.NEAR)
			p.box(solid, side, x, x + 0.12, gate, INSIDE, LEVEL - 0.1, 3.44 if not cutting else 4.5, TILES, lime, RailPen.ENDS | RailPen.NEAR)


## A railing at the end of a platform keeps people off the viaduct.
static func _barrier(p: RailPen, side: float, x: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	for y: float in [0.12, 0.62, 1.05]:
		p.box(seen, side, x - 0.03, x + 0.03, EDGE + 0.12, NEAR, LEVEL + y - 0.03, LEVEL + y + 0.03, IRON, LIT, RailPen.TOP | RailPen.BELOW | RailPen.ENDS | RailPen.NEAR)
	for k in 9:
		var z := lerpf(EDGE + 0.14, NEAR - 0.03, k / 8.0)
		p.box(seen, side, x - 0.015, x + 0.015, z - 0.015, z + 0.015, LEVEL, LEVEL + 1.05, IRON, LIT, RailPen.SIDES | RailPen.ENDS)
	p.box(solid, side, x - 0.05, x + 0.05, EDGE + 0.1, NEAR, LEVEL - 0.1, LEVEL + 2.0, IRON, Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE), RailPen.SIDES | RailPen.ENDS)


## Steps between two places, down (or up) to x1. A ramp through the middle of them is what one walks on.
static func _steps(p: RailPen, side: float, near: float, far: float, x0: float, y0: float, x1: float, y1: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var n := maxi(roundi(absf(y1 - y0) / RISER), 1)
	var down := y1 < y0
	for k in n:
		var a := lerpf(x0, x1, float(k) / n)
		var b := lerpf(x0, x1, float(k + 1) / n)
		var y := lerpf(y0, y1, float(k + 1) / n)
		var before := lerpf(y0, y1, float(k) / n)
		p.box(seen, side, a, b, near, far, y, y, STEP_TINT, LIT, RailPen.TOP)
		p.quad(seen, Vector3(a, y, side * near), Vector3(a, y, side * far), Vector3(a, before, side * far), Vector3(a, before, side * near), Vector3(signf(x1 - x0) * (1.0 if down else -1.0), 0.0, 0.0), STEP_TINT * 0.7, LIT)
	var lime := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)
	# It begins a little before the first step and ends a little behind the last one, so that nobody stumbles.
	var more := 0.35 * signf(x1 - x0)
	var half := RISER * (-0.5 if down else 0.5)
	p.quad(solid, Vector3(x0, y0 + half, side * near), Vector3(x1, y1 + half, side * near), Vector3(x1, y1 + half, side * far), Vector3(x0, y0 + half, side * far), Vector3.UP, STEP_TINT, lime)
	p.quad(solid, Vector3(x1, y1, side * near), Vector3(x1 + more, y1, side * near), Vector3(x1 + more, y1, side * far), Vector3(x1, y1, side * far), Vector3.UP, STEP_TINT, lime)


## A sheet beside a flight: iron below, panes above.
static func _screen(p: RailPen, side: float, z: float, x0: float, y0: float, x1: float, y1: float, high: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var lime := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)
	p.slant(seen, side, x0, x1, z - 0.03, z + 0.03, y0 - 0.42, y0 + 1.0, y1 - 0.42, y1 + 1.0, PANEL, LIT, RailPen.SIDES | RailPen.ENDS)
	p.slant(seen, side, x0, x1, z - 0.05, z + 0.05, y0 + 1.0, y0 + 1.08, y1 + 1.0, y1 + 1.08, IRON, LIT, RailPen.SIDES | RailPen.ENDS | RailPen.TOP)
	p.slant(seen, side, x0, x1, z - 0.012, z + 0.012, y0 + 1.08, y0 + high, y1 + 1.08, y1 + high, PANES, SHEER, RailPen.SIDES)
	var posts := maxi(roundi(absf(x1 - x0) / 1.25), 1)
	for k in posts + 1:
		var f := float(k) / posts
		var x := lerpf(x0, x1, f)
		var y := lerpf(y0, y1, f)
		p.box(seen, side, x - 0.03, x + 0.03, z - 0.045, z + 0.045, y + 1.0, y + high, IRON, LIT, RailPen.SIDES | RailPen.ENDS)
	p.slant(solid, side, x0, x1, z - 0.04, z + 0.04, y0 - 0.42, y0 + high, y1 - 0.42, y1 + high, PANEL, lime, RailPen.SIDES | RailPen.ENDS)


## From a platform to the hall, the street or the house.
static func _side_stairs(p: RailPen, side: float, kind: int, to: Vector2, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var zinc := Vector2(ParisLook.ZINC, ParisDetail.SURFACE)
	_steps(p, side, NEAR, FAR, LONG, LEVEL, to.x, to.y, seen, solid)
	if kind == HOUSE:
		# Between the wall of the cutting and a parapet towards the track, under the open sky.
		for z: float in [NEAR - 0.06, FAR + 0.06]:
			for mb: MeshBuilder in [seen, solid]:
				p.slant(mb, side, LONG, to.x, z - 0.07, z + 0.07, LEVEL - 0.5, LEVEL + 1.05, to.y - 0.5, to.y + 1.05, PANEL, LIT, RailPen.SIDES | RailPen.ENDS | RailPen.TOP)
		p.slant(seen, side, LONG, to.x, NEAR, FAR, LEVEL - 0.45, LEVEL, to.y - 0.45, to.y, IRON, PAINT, RailPen.BELOW)
		return
	p.slant(seen, side, LONG, to.x, NEAR, FAR, LEVEL - 0.42, LEVEL, to.y - 0.42, to.y, IRON, PAINT, RailPen.BELOW)
	for z: float in [NEAR - 0.04, FAR + 0.04]:
		_screen(p, side, z, LONG, LEVEL, to.x, to.y, HEAD, seen, solid)
	# The roof goes down with the steps, and begins under the station's.
	var top := HEAD + 0.02
	p.slant(seen, side, LONG, to.x, NEAR - 0.18, FAR + 0.22, LEVEL + top, LEVEL + top + 0.09, to.y + top, to.y + top + 0.09, ROOF, zinc, RailPen.TOP)
	p.slant(seen, side, LONG, to.x, NEAR - 0.18, FAR + 0.22, LEVEL + top, LEVEL + top + 0.09, to.y + top, to.y + top + 0.09, IRON, PAINT, RailPen.SIDES | RailPen.ENDS)
	p.slant(seen, side, LONG, to.x, NEAR - 0.18, FAR + 0.22, LEVEL + top, LEVEL + top, to.y + top, to.y + top, BOARDS, LIT, RailPen.BELOW)
	p.slant(solid, side, LONG, to.x, NEAR - 0.1, FAR + 0.1, LEVEL + top, LEVEL + top + 0.09, to.y + top, to.y + top + 0.09, IRON, zinc, RailPen.TOP | RailPen.BELOW)
	if kind == STEPS:
		# On the street a frame around the entrance.
		for z: float in [NEAR - 0.18, FAR + 0.06]:
			for mb: MeshBuilder in [seen, solid]:
				p.box(mb, side, to.x - 0.12, to.x + 0.12, z, z + 0.16, to.y - 0.8, to.y + HEAD + 0.55, IRON, LIT, RailPen.SIDES | RailPen.ENDS | RailPen.TOP)
		p.box(seen, side, to.x - 0.10, to.x + 0.10, NEAR - 0.02, FAR + 0.06, to.y + HEAD - 0.08, to.y + HEAD + 0.5, IRON, LIT, RailPen.ENDS | RailPen.TOP | RailPen.BELOW)


## A line of gates that one goes through between two boxes of steel, along z or along x.
static func barriers(turned: bool) -> PackedVector2Array:
	return PackedVector2Array([Vector2(HALL_AT + 0.62, 3.15), Vector2(HALL_AT + 1.87, 3.15), Vector2(HALL_AT + 3.12, 3.15), Vector2(HALL_AT + 4.37, 3.15), Vector2(HALL_AT + 5.55, 3.15)]) if turned \
		else PackedVector2Array([Vector2(HALL_AT + 2.0, 2.05), Vector2(HALL_AT + 2.0, 3.30), Vector2(HALL_AT + 2.0, 4.55), Vector2(HALL_AT + 2.0, 5.80), Vector2(HALL_AT + 2.0, 7.05)])


static func _hall(p: RailPen, turned: bool, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var a := HALL_AT
	var b := HALL_AT + HALL_LONG
	var lime := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)
	var zinc := Vector2(ParisLook.ZINC, ParisDetail.SURFACE)
	var wide := FAR + 0.08
	# The floor on its beams, and what carries it.
	p.box(seen, 1.0, a, b, -wide, wide, FLOOR - 0.28, FLOOR, FLOOR_TINT, LIT, RailPen.TOP)
	p.box(seen, 1.0, a, b, -wide, wide, FLOOR - 0.28, FLOOR, IRON, PAINT, RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
	for side: float in [-1.0, 1.0]:
		p.box(solid, side, a, b, 0.0, wide, FLOOR - 0.28, FLOOR, FLOOR_TINT, lime, RailPen.TOP | RailPen.BELOW | RailPen.FAR | RailPen.ENDS)
	for x: float in [a + 0.35, b - 0.55]:
		p.box(seen, 1.0, x, x + 0.2, -wide + 0.1, wide - 0.1, FLOOR - 0.72, FLOOR - 0.28, IRON, PAINT, RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
		for side: float in [-1.0, 1.0]:
			for mb: MeshBuilder in [seen, solid]:
				p.box(mb, side, x - 0.05, x + 0.25, COLUMN - 0.15, COLUMN + 0.15, FLOOR - 7.5, FLOOR - 0.7, IRON, PAINT, RailPen.SIDES | RailPen.ENDS)
	for side: float in [-1.0, 1.0]:
		# Its walls: iron below, panes above. The deck of the viaduct is its ceiling in the middle.
		_screen(p, side, FAR + 0.04, a, FLOOR, b, FLOOR, HALL_ROOF - FLOOR, seen, solid)
		p.slope(seen, side, a, b, Vector2(4.1, HALL_ROOF + 0.25), Vector2(wide + 0.2, HALL_ROOF + 0.08), true, ROOF, zinc)
		p.slope(seen, side, a, b, Vector2(4.1, HALL_ROOF + 0.06), Vector2(wide + 0.2, HALL_ROOF), false, BOARDS, LIT)
		p.box(seen, side, a, b, wide + 0.12, wide + 0.2, HALL_ROOF, HALL_ROOF + 0.08, IRON, PAINT, RailPen.FAR | RailPen.ENDS)
		p.slope(solid, side, a, b, Vector2(4.1, HALL_ROOF + 0.25), Vector2(wide + 0.2, HALL_ROOF + 0.08), true, ROOF, lime)
		# Across the line: at the end of the platforms between the flights, and at the far end. One of them has the stairs from the street in it.
		_across(p, side, a, MOUTH + 0.05 if turned else 0.0, NEAR - 0.02, seen, solid)
		_across(p, side, b, 0.0 if turned else MOUTH + 0.05, wide, seen, solid)
	# The ticket office stands with its back to the closed wall.
	var from := b - 1.75 if turned else a + 0.06
	var to := b - 0.06 if turned else a + 1.75
	var front := from if turned else to
	var looks := -1.0 if turned else 1.0
	var half := 1.45 if turned else 1.7
	p.box(seen, 1.0, from, to, -half, half, FLOOR, FLOOR + 1.02, Color(0.055, 0.105, 0.075, 0.5), LIT, RailPen.SIDES | RailPen.ENDS)
	p.box(seen, 1.0, from, to, -half, half, FLOOR + 1.02, FLOOR + 1.95, Color(0.34, 0.36, 0.30, 1.0), SHEER, RailPen.SIDES | RailPen.ENDS)
	p.box(seen, 1.0, from - 0.05, to + 0.05, -half - 0.05, half + 0.05, FLOOR + 1.95, FLOOR + 2.32, Color(0.055, 0.105, 0.075, 0.5), LIT, RailPen.TOP | RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
	p.box(solid, 1.0, from, to, -half, half, FLOOR, FLOOR + 2.5, PANEL, lime, RailPen.SIDES | RailPen.ENDS)
	p.box(seen, 1.0, minf(front, front + looks * 0.22), maxf(front, front + looks * 0.22), -half * 0.8, half * 0.8, FLOOR + 0.98, FLOOR + 1.03, Color(0.10, 0.055, 0.03, 0.5), LIT, RailPen.TOP | RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
	for x: float in [-0.75, 0.75]:
		p.quad(seen, Vector3(front + looks * 0.012, FLOOR + 1.08, x - 0.42), Vector3(front + looks * 0.012, FLOOR + 1.08, x + 0.42), Vector3(front + looks * 0.012, FLOOR + 1.82, x + 0.42), Vector3(front + looks * 0.012, FLOOR + 1.82, x - 0.42),
			Vector3(looks, 0.0, 0.0), Color(0.04, 0.045, 0.045, 0.9), LIT)
	# The gates.
	var steel := Color(0.33, 0.335, 0.33, 0.6)
	for q in barriers(turned):
		var half_x := 0.11 if turned else 0.62
		var half_z := 0.62 if turned else 0.11
		for side: float in [-1.0, 1.0]:
			p.box(seen, side, q.x - half_x, q.x + half_x, q.y - half_z, q.y + half_z, FLOOR, FLOOR + 0.98, steel, LIT, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
			p.box(seen, side, q.x - half_x - 0.01, q.x + half_x + 0.01, q.y - half_z - 0.01, q.y + half_z + 0.01, FLOOR + 0.80, FLOOR + 0.88, Color(0.42, 0.18, 0.02, 0.6), LIT, RailPen.SIDES | RailPen.ENDS)
			p.pointed(solid, q.x, side * q.y, 0.64, 0.12, turned, FLOOR, FLOOR + 1.5, steel, lime)


## A wall across the line, from z0 to z1 beside its middle.
static func _across(p: RailPen, side: float, x: float, z0: float, z1: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var lime := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)
	p.box(seen, side, x - 0.03, x + 0.03, z0, z1, FLOOR - 0.2, FLOOR + 1.0, PANEL, LIT, RailPen.ENDS | RailPen.SIDES)
	p.box(seen, side, x - 0.05, x + 0.05, z0, z1, FLOOR + 1.0, FLOOR + 1.08, IRON, LIT, RailPen.ENDS | RailPen.SIDES | RailPen.TOP)
	p.box(seen, side, x - 0.012, x + 0.012, z0, z1, FLOOR + 1.08, HALL_ROOF + 0.05, PANES, SHEER, RailPen.ENDS)
	var posts := maxi(roundi((z1 - z0) / 1.2), 1)
	for k in posts + 1:
		var z := lerpf(z0 + 0.03, z1 - 0.03, float(k) / posts)
		p.box(seen, side, x - 0.045, x + 0.045, z - 0.03, z + 0.03, FLOOR + 1.0, HALL_ROOF + (0.28 if z < 4.0 else 0.05), IRON, LIT, RailPen.SIDES | RailPen.ENDS)
	p.box(solid, side, x - 0.04, x + 0.04, z0, z1, FLOOR - 0.2, HALL_ROOF + 0.3, PANEL, lime, RailPen.ENDS | RailPen.SIDES)


## From the middle of the boulevard up to the hall.
static func _middle_stairs(p: RailPen, from: float, to: Vector2, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var out := signf(to.x - from)
	_steps(p, 1.0, -MOUTH, MOUTH, from, FLOOR, to.x, to.y, seen, solid)
	var x0 := from
	var y0 := FLOOR
	var lime := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)
	p.slant(seen, 1.0, x0, to.x, -MOUTH, MOUTH, y0 - 0.4, y0, to.y - 0.4, to.y, IRON, PAINT, RailPen.BELOW)
	for side: float in [-1.0, 1.0]:
		p.slant(seen, side, x0, to.x, MOUTH, MOUTH + 0.09, y0 - 0.45, y0 + 0.16, to.y - 0.45, to.y + 0.16, IRON, PAINT, RailPen.SIDES | RailPen.TOP | RailPen.BELOW | RailPen.ENDS)
		p.slant(seen, side, x0, to.x, MOUTH + 0.01, MOUTH + 0.08, y0 + 0.96, y0 + 1.03, to.y + 0.96, to.y + 1.03, BENCH, LIT, RailPen.SIDES | RailPen.TOP | RailPen.BELOW | RailPen.ENDS)
		p.slant(seen, side, x0, to.x, MOUTH + 0.03, MOUTH + 0.06, y0 + 0.52, y0 + 0.56, to.y + 0.52, to.y + 0.56, IRON, LIT, RailPen.SIDES | RailPen.TOP | RailPen.BELOW)
		var posts := maxi(roundi(absf(to.x - x0) / 1.1), 1)
		for k in posts + 1:
			var x := lerpf(x0 + out * 0.04, to.x - out * 0.04, float(k) / posts)
			var y := lerpf(y0, to.y, float(k) / posts)
			p.box(seen, side, x - 0.03, x + 0.03, MOUTH + 0.015, MOUTH + 0.075, y - 0.1, y + 0.98, IRON, LIT, RailPen.SIDES | RailPen.ENDS)
		p.slant(solid, side, x0, to.x, MOUTH, MOUTH + 0.09, y0 - 0.45, y0 + 1.3, to.y - 0.45, to.y + 1.3, IRON, lime, RailPen.SIDES | RailPen.TOP | RailPen.ENDS)
	# Nobody runs into its underside: a wall closes the room where one can't stand.
	var low := to.x - out * minf(2.2 / SLOPE, absf(to.x - x0) - 0.1)
	var top := to.y + absf(to.x - low) * SLOPE - 0.42
	for mb: MeshBuilder in [seen, solid]:
		p.box(mb, 1.0, low - 0.04, low + 0.04, -MOUTH, MOUTH, to.y - 0.6, top, PANEL, PAINT, RailPen.ENDS)
		for side: float in [-1.0, 1.0]:
			p.slant(mb, side, minf(low, to.x), maxf(low, to.x), MOUTH + 0.02, MOUTH + 0.05, to.y - 0.6, (top if low < to.x else to.y - 0.4), to.y - 0.6, (to.y - 0.4 if low < to.x else top), PANEL, PAINT, RailPen.SIDES)


## The house over the cutting: brick between posts of iron, with a door for those who come and one for those who leave.
static func _house(p: RailPen, span: Vector2, y: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var a := span.x
	var b := span.y - 0.5
	var lime := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)
	var brick := Vector2(ParisLook.BRICK, ParisDetail.SURFACE)
	var zinc := Vector2(ParisLook.ZINC, ParisDetail.SURFACE)
	var top := y + HOUSE_HIGH
	var w := HOUSE_WIDE
	p.box(seen, 1.0, a, span.y + 0.9, -w, w, y - 0.45, y, FLOOR_TINT, LIT, RailPen.TOP)
	p.box(seen, 1.0, a, span.y, -w, w, y - 0.45, y, DARK, PAINT, RailPen.BELOW | RailPen.START)
	for side: float in [-1.0, 1.0]:
		p.box(solid, side, a, span.y + 0.9, 0.0, w, y - 0.45, y, FLOOR_TINT, lime, RailPen.TOP | RailPen.BELOW | RailPen.START)
		# The side walls stand on stone that goes down into the slope.
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, side, a, b, w - 0.3, w, y - 5.0, y + 0.5, PALE, lime, RailPen.FAR | RailPen.ENDS)
			p.box(mb, side, a, b, w - 0.28, w - 0.02, y + 0.5, top, BRICK, brick, RailPen.FAR | RailPen.ENDS)
			p.box(mb, side, a, b, w - 0.28, w - 0.02, y, top, TILES, TILED, RailPen.NEAR)
		# The front: a door on each side of the middle.
		for part: Array in [[0.0, 1.7], [3.7, w - 0.02]]:
			for mb: MeshBuilder in [seen, solid]:
				p.box(mb, side, b - 0.25, b, part[0], part[1], y, top, BRICK, brick, RailPen.END | RailPen.SIDES)
				p.box(mb, side, b - 0.25, b, part[0], part[1], y, top, TILES, TILED, RailPen.START)
			p.box(seen, side, b - 0.02, b + 0.05, part[0], part[1], y, y + 0.5, PALE, lime, RailPen.END | RailPen.TOP | RailPen.SIDES)
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, side, b - 0.25, b, 1.7, 3.7, y + 2.3, top, IRON, LIT, RailPen.ENDS | RailPen.BELOW)
		for z: float in [1.62, 3.66, w - 0.12]:
			p.box(seen, side, b - 0.02, b + 0.08, z, z + 0.12, y, top, IRON, PAINT, RailPen.SIDES | RailPen.END)
		# The wall above the tracks: open where the stairs go down.
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, side, a, a + 0.22, 0.0, NEAR, y, top, BRICK, brick, RailPen.START | RailPen.SIDES)
			p.box(mb, side, a, a + 0.22, 0.0, NEAR, y, top, TILES, TILED, RailPen.END)
			p.box(mb, side, a, a + 0.22, NEAR, FAR, y + 2.4, top, IRON, LIT, RailPen.ENDS | RailPen.BELOW)
		# A hipped roof of zinc.
		var over := 0.45
		var high := top + 1.5
		var from := a - over
		var to := b + over
		p.quad(seen, Vector3(from, top, side * (w + over)), Vector3(to, top, side * (w + over)), Vector3(to - 2.6, high, side * 2.0), Vector3(from + 2.6, high, side * 2.0), Vector3(0.0, 1.0, side), ROOF, zinc)
		p.quad(seen, Vector3(from + 2.6, high, 0.0), Vector3(to - 2.6, high, 0.0), Vector3(to - 2.6, high, side * 2.0), Vector3(from + 2.6, high, side * 2.0), Vector3.UP, ROOF, zinc)
		for e: Array in [[from, from + 2.6, -1.0], [to, to - 2.6, 1.0]]:
			p.quad(seen, Vector3(e[0], top, 0.0), Vector3(e[0], top, side * (w + over)), Vector3(e[1], high, side * 2.0), Vector3(e[1], high, 0.0), Vector3(e[2], 1.0, 0.0), ROOF, zinc)
		p.box(seen, side, from, to, 0.0, w + over, top - 0.02, top + 0.02, BOARDS, LIT, RailPen.BELOW)
		p.box(seen, side, from, to, w + over - 0.05, w + over + 0.03, top - 0.10, top + 0.04, IRON, PAINT, RailPen.SIDES | RailPen.ENDS | RailPen.BELOW)
		p.box(seen, side, to - 0.05, to + 0.03, 0.0, w + over, top - 0.10, top + 0.04, IRON, PAINT, RailPen.END | RailPen.BELOW)
		for upper: int in [RailPen.TOP, RailPen.BELOW]:
			p.box(solid, side, from, to, 0.0, w + over, top, top, ROOF, lime, upper)
	# The ticket office.
	p.box(seen, 1.0, a + 0.24, a + 1.8, -1.7, 1.7, y, y + 1.02, Color(0.055, 0.105, 0.075, 0.5), LIT, RailPen.SIDES | RailPen.END)
	p.box(seen, 1.0, a + 0.24, a + 1.8, -1.7, 1.7, y + 1.02, y + 1.95, Color(0.34, 0.36, 0.30, 1.0), SHEER, RailPen.SIDES | RailPen.END)
	p.box(seen, 1.0, a + 0.24, a + 1.85, -1.75, 1.75, y + 1.95, y + 2.4, Color(0.055, 0.105, 0.075, 0.5), LIT, RailPen.TOP | RailPen.SIDES | RailPen.END)
	p.box(solid, 1.0, a + 0.24, a + 1.8, -1.7, 1.7, y, y + 2.6, PANEL, lime, RailPen.SIDES | RailPen.ENDS)


# --- What one sees from close by ---

## Roof trusses, benches, lamps, plates and posters, for one piece. `mb` gets the shader station.gdshader.
static func add_fittings(line: RailLine, station: int, piece: int, shift: Vector3, mb: MeshBuilder) -> void:
	var p := pen(line, station, shift)
	var title := line.stations[station]
	var kind: int = PLAN[title][0]
	if kind == QUAY:
		RailQuay.add_fittings(p, title, piece, mb)
		return
	if kind == GALLERY:
		RailGallery.add_fittings(p, title, piece, mb)
		return
	if kind == BANK:
		RailMalakoff.add_fittings(p, title, piece, mb)
		return
	if kind == BASIN:
		RailBastille.add_fittings(p, title, piece, mb)
		return
	if piece < BAYS:
		if OLDER.has(title):
			RailCanopy.fit_bay(p, piece, title, mb)
		else:
			_fit_bay(p, piece, kind == HOUSE or kind == WINGS, title, mb)
		return
	var side := 1.0 if piece == BAYS else -1.0
	if piece < BAYS + 2:
		var y := 3.22 if kind != HOUSE else 4.2
		p.sign_at(mb, "SORTIE", LONG - 0.10, y, side * 6.0, 1.30, 0.31, Vector2(-1.0, 0.0), 0.8, SIGN)
		p.sign_at(mb, "PASSAGE INTERDIT", LONG - 0.07, LEVEL + 1.28, side * 3.85, 0.95, 0.23, Vector2(-1.0, 0.0), 0.8, SIGN)
		if kind == HALL:
			# Before the lowest step, on the side of the hall.
			p.sign_at(mb, _bound_for(p, side), HALL_AT + 0.10, FLOOR + 2.30, side * 6.0, 1.75, 0.32, Vector2(1.0, 0.0), 0.8, SIGN)
			for k in 3:
				_tube(p, mb, LONG + 1.8 + k * 3.0, LEVEL - (1.8 + k * 3.0) * SLOPE + HEAD - 0.12, side * 6.0, true)
		elif kind == STEPS:
			var f := foot(line, station, 1 if side > 0.0 else -1)
			p.sign_at(mb, title, f.x + 0.11, f.y + HEAD + 0.21, side * 6.0, 2.5, 0.456, Vector2(1.0, 0.0), 0.8, SIGN)
			for k in 2:
				_tube(p, mb, LONG + 1.8 + k * 3.0, LEVEL - (1.8 + k * 3.0) * SLOPE + HEAD - 0.12, side * 6.0, true)
		return
	if kind == HALL and piece == BAYS + 2:
		_fit_hall(p, PLAN[title][2], title, mb)
	elif kind == HOUSE:
		var span := house(line, station)
		var y := house_floor(line, station)
		var x := span.y - 0.5 + 0.10
		p.sign_at(mb, "METROPOLITAIN", x, y + 2.72, 0.0, 3.2, 0.29, Vector2(1.0, 0.0), 0.7, SIGN)
		p.sign_at(mb, title, x, y + 2.35, 0.0, 2.2, 0.40, Vector2(1.0, 0.0), 0.7, SIGN)
		p.sign_at(mb, "ENTRÉE", x, y + 2.75, 2.7, 1.3, 0.31, Vector2(1.0, 0.0), 0.7, SIGN)
		p.sign_at(mb, "SORTIE", x, y + 2.75, -2.7, 1.3, 0.31, Vector2(1.0, 0.0), 0.7, SIGN)
		p.sign_at(mb, "GUICHET", span.x + 1.86, y + 2.17, 0.0, 1.2, 0.29, Vector2(1.0, 0.0), 0.8, SIGN)
		for s: float in [-1.0, 1.0]:
			p.sign_at(mb, _bound_for(p, s), span.x + 0.24, y + 2.62, s * 6.0, 1.75, 0.32, Vector2(1.0, 0.0), 0.8, SIGN)
			_tube(p, mb, span.x + 4.6, y + HOUSE_HIGH - 0.12, s * 3.6, false)
			p.sign_at(mb, "plan " + p.line.name, (span.x + span.y) * 0.5, y + 1.75, s * (HOUSE_WIDE - 0.30), 3.6, 0.226, Vector2(0.0, -s), 0.9, SIGN)


## Which trains stop at a platform: they keep to the right.
static func direction_at(line: RailLine, side: float) -> int:
	return 0 if side == line.side else 1


## The end of the line that they go to.
static func _bound_for(p: RailPen, side: float) -> String:
	var station := p.line.station_at.find(p.middle)
	var direction := direction_at(p.line, side)
	if p.line.is_last(direction, station):
		return p.line.name + " terminus"
	return p.line.name + " to " + p.line.towards(direction, station)


static func _fit_bay(p: RailPen, i: int, cutting: bool, title: String, mb: MeshBuilder) -> void:
	var a := -LONG + i * BAY
	var b := a + BAY
	var m := (a + b) * 0.5
	var iron := Color(IRON.r, IRON.g, IRON.b, 0.5)
	var plain := Vector2(PLAIN, 0.0)
	for side: float in [-1.0, 1.0]:
		if not cutting:
			var top := Vector2(GLASS, roof_at(GLASS) - 0.06)
			var ridge := RIDGE + Vector2(0.0, -0.06)
			var long := top.distance_to(ridge)
			p.slope(mb, side, a, b, top, ridge, false, Color.WHITE, Vector2(WIRED, 0.0), PackedVector2Array([Vector2(a, 0.0), Vector2(b, 0.0), Vector2(b, long), Vector2(a, long)]))
			# Trusses.
			_rafter(p, mb, side, a, EAVES + Vector2(-0.6, -0.12), ridge, iron, plain)
			_brace(p, mb, side, a, iron, plain)
			for q: Array in [[GLASS, roof_at(GLASS) - 0.62, 0.46], [2.0, roof_at(2.0) - 0.40, 0.26], [INSIDE - 0.16, 3.50, 0.72]]:
				for looks: float in [-1.0, 1.0]:
					var z: float = side * q[0]
					p.quad(mb, Vector3(a, q[1], z), Vector3(b, q[1], z), Vector3(b, q[1] + q[2], z), Vector3(a, q[1] + q[2], z), Vector3(0.0, 0.0, looks), iron, Vector2(LATTICE, 0.0),
						PackedVector2Array([Vector2(a, 0.0), Vector2(b, 0.0), Vector2(b, 1.0), Vector2(a, 1.0)]))
			if side > 0.0:
				p.box(mb, 1.0, a, b, -0.09, 0.09, RIDGE.y - 0.30, RIDGE.y - 0.12, iron, plain, RailPen.BELOW | RailPen.SIDES)
		furnish(p, i, BAYS, m, side, roof_at(5.0) - 0.15 if not cutting else 4.95, title, mb)


## The lamps over one bay of a platform (`hangs`: where they hang from), and what is on its wall (if it has one) and before it. posters: in every so many bays.
static func furnish(p: RailPen, i: int, bays: int, m: float, side: float, hangs: float, title: String, mb: MeshBuilder, long := BAY, wall := true, posters := 1) -> void:
	var iron := Color(IRON.r, IRON.g, IRON.b, 0.5)
	var plain := Vector2(PLAIN, 0.0)
	# Tubes over the edge, enamel lamps between them.
	if i % 2 == 0:
		_tube(p, mb, m, 3.95, side * 4.6, false, hangs)
	else:
		_lamp(p, mb, Vector3(m, 3.85, side * 6.1), hangs - 0.4)
	# On the wall: plates with the name in every third bay, posters elsewhere. Benches below the names.
	if not wall:
		pass
	elif (i + 1) % 3 == 0:
		p.box(mb, side, m - 1.29, m + 1.29, INSIDE - 0.05, INSIDE - 0.012, 2.62, 3.10, iron, plain, RailPen.TOP | RailPen.BELOW | RailPen.ENDS)
		p.sign_at(mb, title, m, 2.86, side * (INSIDE - 0.052), 2.55, 0.466, Vector2(0.0, -side), 0.85, SIGN)
		_bench(p, mb, side, m)
	elif i > 0 and i < bays - 1 and i % posters == 0:
		var which := posmod(i * 5 + (3 if side > 0.0 else 0) + hash(title) % 8, StationSigns.POSTERS)
		var half := minf(1.56, long * 0.5 - 0.01)
		p.box(mb, side, m - half, m + half, INSIDE - 0.045, INSIDE, 1.18, 3.38, Color(0.10, 0.10, 0.095, 0.7), plain, RailPen.TOP | RailPen.BELOW | RailPen.ENDS | RailPen.NEAR)
		p.sign_at(mb, "poster_%d" % which, m, 2.28, side * (INSIDE - 0.05), 2.0 * half - 0.16, (2.0 * half - 0.16) * 0.7027, Vector2(0.0, -side), 0.85, PAPER)
	if i == 5 or i == bays - 5:
		# Where the trains go, on a board that hangs across the platform.
		for looks: float in [-1.0, 1.0]:
			p.sign_at(mb, _bound_for(p, side), m + looks * 0.03 + 0.8, 3.38, side * 5.3, 1.9, 0.347, Vector2(looks, 0.0), 0.8, SIGN)
		p.box(mb, side, m + 0.77, m + 0.83, 4.33, 6.27, 3.19, 3.57, iron, plain, RailPen.TOP | RailPen.BELOW | RailPen.SIDES)
		for z: float in [4.6, 6.0]:
			p.box(mb, side, m + 0.785, m + 0.815, z - 0.012, z + 0.012, 3.57, hangs - 0.15, iron, plain, RailPen.SIDES | RailPen.ENDS)


static func _rafter(p: RailPen, mb: MeshBuilder, side: float, x: float, from: Vector2, to: Vector2, tint: Color, finish: Vector2) -> void:
	var a0 := Vector3(x - 0.045, from.y, side * from.x)
	var b0 := Vector3(x - 0.045, to.y, side * to.x)
	var wide := Vector3(0.09, 0.0, 0.0)
	var deep := Vector3(0.0, -0.17, 0.0)
	p.quad(mb, a0 + deep, b0 + deep, b0 + deep + wide, a0 + deep + wide, Vector3.DOWN, tint, finish)
	p.quad(mb, a0, b0, b0 + deep, a0 + deep, Vector3.LEFT, tint, finish)
	p.quad(mb, a0 + wide, b0 + wide, b0 + deep + wide, a0 + deep + wide, Vector3.RIGHT, tint, finish)


## The bent iron that carries the roof from the wall.
static func _brace(p: RailPen, mb: MeshBuilder, side: float, x: float, tint: Color, finish: Vector2) -> void:
	var last := Vector2(INSIDE - 0.10, LEVEL)
	var n := 8
	for k in range(1, n + 1):
		var t := float(k) / n
		var next := Vector2(INSIDE - 0.10, 2.5) if k == 1 else Vector2(INSIDE - 0.10, 2.5).bezier_interpolate(Vector2(INSIDE - 0.12, 3.9), Vector2(6.6, 5.0), Vector2(4.9, roof_at(4.9) - 0.2), (t - 1.0 / n) / (1.0 - 1.0 / n))
		var way := (next - last).normalized() * 0.055
		var across := Vector2(way.y, -way.x)
		var q := PackedVector2Array([last - across, next - across, next + across, last + across])
		for looks: float in [-1.0, 1.0]:
			var at := x + looks * 0.04
			p.quad(mb, Vector3(at, q[0].y, side * q[0].x), Vector3(at, q[1].y, side * q[1].x), Vector3(at, q[2].y, side * q[2].x), Vector3(at, q[3].y, side * q[3].x), Vector3(looks, 0.0, 0.0), tint, finish)
		# The edge that one sees from the platform.
		var in_ := Vector2(-absf(across.x) - 0.001, -absf(across.y))
		var e0 := last + in_
		var e1 := next + in_
		p.quad(mb, Vector3(x - 0.04, e0.y, side * e0.x), Vector3(x - 0.04, e1.y, side * e1.x), Vector3(x + 0.04, e1.y, side * e1.x), Vector3(x + 0.04, e0.y, side * e0.x), Vector3(0.0, -0.3, -side), tint, finish)
		last = next


## What of a mesh for a chunk belongs to a closed room, from one point of it on: no daylight gets there, and its lamps are on all day (paris.gdshader).
static func indoors(mb: MeshBuilder, from: int) -> void:
	for i in range(from, mb.size()):
		if mb.uv2s[i] == LIT or mb.uv2s[i] == TILED:
			mb.uv2s[i] = Vector2(mb.uv2s[i].x + INDOORS, mb.uv2s[i].y)


## The same for what add_fittings puts there (station.gdshader).
static func lamps_on(mb: MeshBuilder, from: int) -> void:
	for i in range(from, mb.size()):
		mb.uv2s[i] = Vector2(mb.uv2s[i].x, 1.0)


## A fluorescent tube along (or across) the platform, under its white reflector.
static func _tube(p: RailPen, mb: MeshBuilder, x: float, y: float, z: float, across: bool, up_to := -100.0) -> void:
	var plain := Vector2(PLAIN, 0.0)
	var white := Color(0.45, 0.45, 0.42, 0.6)
	var lx := 0.07 if across else 0.66
	var lz := 0.66 if across else 0.07
	p.box(mb, 1.0, x - lx, x + lx, z - lz, z + lz, y, y + 0.07, white, plain, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
	p.box(mb, 1.0, x - lx * 0.94, x + lx * 0.94, z - lz * 0.94, z + lz * 0.94, y - 0.03, y, Color.WHITE, Vector2(GLOW, 0.0), RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
	if up_to > y:
		for k: float in [-0.5, 0.5]:
			p.box(mb, 1.0, x + k - 0.01, x + k + 0.01, z - 0.01, z + 0.01, y + 0.07, up_to, DARK, plain, RailPen.SIDES | RailPen.ENDS)


## An enamel lamp on its pipe.
static func _lamp(p: RailPen, mb: MeshBuilder, at: Vector3, up_to: float) -> void:
	var plain := Vector2(PLAIN, 0.0)
	var rings := [[0.035, 0.24], [0.06, 0.17], [0.20, 0.03], [0.215, 0.0]]
	p.box(mb, 1.0, at.x - 0.012, at.x + 0.012, at.z - 0.012, at.z + 0.012, at.y + 0.22, up_to, DARK, plain, RailPen.SIDES | RailPen.ENDS)
	for k in 8:
		var c0 := Vector2.from_angle(TAU * k / 8.0)
		var c1 := Vector2.from_angle(TAU * (k + 1) / 8.0)
		var mid := (c0 + c1) * 0.5
		for r in 3:
			var o: Array = rings[r]
			var u: Array = rings[r + 1]
			p.quad(mb, at + Vector3(c0.x * u[0], u[1], c0.y * u[0]), at + Vector3(c1.x * u[0], u[1], c1.y * u[0]), at + Vector3(c1.x * o[0], o[1], c1.y * o[0]), at + Vector3(c0.x * o[0], o[1], c0.y * o[0]),
				Vector3(mid.x, 0.6, mid.y), LAMP_BLUE, plain)
		p.quad(mb, at + Vector3(c0.x * 0.21, 0.004, c0.y * 0.21), at + Vector3(c1.x * 0.21, 0.004, c1.y * 0.21), at + Vector3(c1.x * 0.07, 0.03, c1.y * 0.07), at + Vector3(c0.x * 0.07, 0.03, c0.y * 0.07), Vector3.DOWN, Color(0.6, 0.6, 0.56, 1.0), plain)
		p.quad(mb, at + Vector3(c0.x * 0.07, 0.03, c0.y * 0.07), at + Vector3(c1.x * 0.07, 0.03, c1.y * 0.07), at + Vector3(0.0, -0.035, 0.0), at + Vector3(0.0, -0.035, 0.0), Vector3.DOWN, Color.WHITE, Vector2(GLOW, 0.0))


## Slats on two feet of iron, with a back.
static func _bench(p: RailPen, mb: MeshBuilder, side: float, m: float) -> void:
	var plain := Vector2(PLAIN, 0.0)
	var from := m - 1.5
	var to := m + 1.5
	for k in 4:
		var z := INSIDE - 0.30 - k * 0.105
		p.box(mb, side, from, to, z - 0.085, z, LEVEL + 0.42, LEVEL + 0.45, BENCH, plain, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
	for k in 3:
		var y := LEVEL + 0.55 + k * 0.105
		p.box(mb, side, from, to, INSIDE - 0.23 + k * 0.025, INSIDE - 0.205 + k * 0.025, y, y + 0.085, BENCH, plain, RailPen.TOP | RailPen.NEAR | RailPen.ENDS)
	for x: float in [from + 0.35, to - 0.35]:
		p.box(mb, side, x - 0.02, x + 0.02, INSIDE - 0.68, INSIDE - 0.18, LEVEL + 0.36, LEVEL + 0.42, DARK, plain, RailPen.BELOW | RailPen.NEAR | RailPen.ENDS)
		for z: float in [0.64, 0.24]:
			p.box(mb, side, x - 0.02, x + 0.02, INSIDE - z - 0.02, INSIDE - z + 0.02, LEVEL, LEVEL + 0.38, DARK, plain, RailPen.SIDES | RailPen.ENDS)


## On foot from the street to the end of a platform, in the city: `side` is 1 for the one on the left of the line and -1 for the one on the right. Every flight of stairs is one straight piece of it.
static func way_up(line: RailLine, station: int, side: float) -> PackedVector3Array:
	var out := PackedVector3Array()
	if not has(line, station):
		# Passy: in by the door in the wall, from the stairs of Rue de l'Alboni.
		var bay := PassyStation.bays(line)[PassyStation.DOOR]
		for z: float in [9.4, 6.0]:
			out.append(line.at((bay.x + bay.y) * 0.5, side * z) + Vector3.UP * LEVEL)
		return out
	var p := pen(line, station, Vector3.ZERO)
	var plan: Array = PLAN[line.stations[station]]
	var a := HALL_AT
	var at: Array[Vector3] = []
	match plan[0]:
		HALL:
			var f := foot(line, station, 0)
			if plan[2]:
				at = [Vector3(f.x - 2.0, f.y, 0.0), Vector3(f.x, f.y, 0.0), Vector3(a, FLOOR, 0.0), Vector3(a + 1.245, FLOOR, 0.0), Vector3(a + 1.245, FLOOR, side * 4.4)]
			else:
				at = [Vector3(f.x + 2.0, f.y, 0.0), Vector3(f.x, f.y, 0.0), Vector3(a + HALL_LONG, FLOOR, 0.0), Vector3(a + 5.4, FLOOR, 0.0), Vector3(a + 3.4, FLOOR, side * 3.925), Vector3(a + 0.8, FLOOR, side * 3.925)]
			at.append(Vector3(a + 0.6, FLOOR, side * 6.0))
			at.append(Vector3(a, FLOOR, side * 6.0))
		STEPS:
			var f := foot(line, station, int(side))
			at = [Vector3(f.x + 2.0, f.y, side * 6.0), Vector3(f.x, f.y, side * 6.0)]
		HOUSE:
			var h := house(line, station)
			var y := house_floor(line, station)
			at = [Vector3(h.y + 2.0, y, side * 2.7), Vector3(h.y - 1.5, y, side * 2.7), Vector3(h.x + 1.0, y, side * 6.0), Vector3(h.x, y, side * 6.0)]
		WINGS:
			var f := foot(line, station, int(side))
			var x := RailTrench.wing(side)
			for q: float in [x + 2.0, x, RailTrench.OFFICE.y + 0.6, RailTrench.OFFICE.x - 0.4]:
				at.append(Vector3(q, RailTrench.rel(p, q, RailTrench.floor_at(p, side, minf(q, x))), side * 6.4))
			at.append(Vector3(f.x, f.y, side * 6.0))
		QUAY:
			at = RailQuay.way_up(p, side)
		GALLERY:
			at = RailGallery.way_up(side)
		BANK:
			at = RailMalakoff.way_up(side)
		BASIN:
			at = RailBastille.way_up(p, side)
	if plan[0] not in [QUAY, GALLERY, BANK, BASIN]:
		at.append(Vector3(LONG, LEVEL, side * 6.0))
		at.append(Vector3(LONG - 1.0, LEVEL, side * 6.0))
	for q in at:
		out.append(p.at(q.x, q.y, q.z))
	return out


static func to_street(line: RailLine, station: int, side: float) -> Array:
	var title := line.stations[station]
	return STREET[title + " on the right"] if side < 0.0 and STREET.has(title + " on the right") else STREET[title]


## The way from the street to the foot of those stairs (see STREET), on the plan: it has no heights. Empty where they end on a sidewalk.
static func street(line: RailLine, station: int, side: float) -> PackedVector3Array:
	var out := PackedVector3Array()
	if not has(line, station):
		return out
	var p := pen(line, station, Vector3.ZERO)
	var plan: Array = PLAN[line.stations[station]]
	var from := Vector2.ZERO
	match plan[0]:
		HALL:
			from = Vector2(foot(line, station, 0).x + (-2.0 if plan[2] else 2.0), 0.0)
		STEPS:
			from = Vector2(foot(line, station, int(side)).x + 2.0, 6.0)
		HOUSE:
			from = Vector2(house(line, station).y + 2.0, 2.7)
		WINGS:
			from = Vector2(RailTrench.wing(side) + 2.0, 6.4)
		QUAY:
			from = Vector2(54.0, -RailQuay.SHELL - 2.0)
		GALLERY:
			from = RailGallery.BEFORE
		BANK:
			from = RailMalakoff.before()
		BASIN:
			from = RailBastille.before()
	var twice := side if plan[0] in [STEPS, HOUSE, WINGS, BASIN] else 1.0
	for q: Vector2 in to_street(line, station, side).slice(1):
		var pieces_ := ceili(from.distance_to(q) / 6.0)
		for k in range(1, pieces_ + 1):
			var at := from.lerp(q, float(k) / pieces_)
			out.append(p.at(at.x, 0.0, at.y * twice))
		from = q
	for k in out.size():
		out[k].y = 0.0
	out.reverse()
	return out


## From where on a platform is only half as wide (x), because stairs come up in it: RailQuay, RailMalakoff.
static func narrow(line: RailLine, station: int, side: float) -> float:
	if not has(line, station):
		return INF
	match PLAN[line.stations[station]][0]:
		QUAY:
			return RailQuay.NARROW if side > 0.0 else INF
		BANK:
			return RailMalakoff.NARROW
	return INF


## Where people sit: x and z of the seats in a station, and the side they look to.
static func seats(line: RailLine, station: int) -> PackedVector3Array:
	if has(line, station) and PLAN[line.stations[station]][0] == BASIN:
		return RailBastille.seats()
	var out := PackedVector3Array()
	for i in BAYS:
		if (i + 1) % 3 == 0:
			for side: float in [-1.0, 1.0]:
				if -LONG + (i + 1) * BAY > narrow(line, station, side):
					continue
				for k: float in [-1.0, 0.0, 1.0]:
					out.append(Vector3(-LONG + (i + 0.5) * BAY + k, side * (INSIDE - 0.42), side))
	return out


static func _fit_hall(p: RailPen, turned: bool, title: String, mb: MeshBuilder) -> void:
	var x := HALL_AT if turned else HALL_AT + HALL_LONG
	var out := -1.0 if turned else 1.0
	var plain := Vector2(PLAIN, 0.0)
	# Above the stairs from the street.
	p.box(mb, 1.0, x - 0.05, x + 0.05, -1.72, 1.72, FLOOR + 2.02, FLOOR + 2.72, IRON, plain, RailPen.ENDS | RailPen.SIDES | RailPen.BELOW | RailPen.TOP)
	p.sign_at(mb, "METROPOLITAIN", x + out * 0.055, FLOOR + 2.55, 0.0, 3.2, 0.29, Vector2(out, 0.0), 0.8, SIGN)
	p.sign_at(mb, title, x + out * 0.055, FLOOR + 2.22, 0.0, 1.9, 0.347, Vector2(out, 0.0), 0.8, SIGN)
	p.sign_at(mb, "SORTIE", x - out * 0.055, FLOOR + 2.35, 0.0, 1.5, 0.36, Vector2(-out, 0.0), 0.8, SIGN)
	var office := HALL_AT + HALL_LONG - 1.80 if turned else HALL_AT + 1.80
	p.sign_at(mb, "GUICHET", office - (0.012 if turned else -0.012), FLOOR + 2.135, 0.0, 1.2, 0.29, Vector2(-1.0 if turned else 1.0, 0.0), 0.8, SIGN)
	for side: float in [-1.0, 1.0]:
		p.sign_at(mb, "plan " + p.line.name, HALL_AT + 3.0, FLOOR + 1.65, side * (FAR - 0.02), 3.6, 0.226, Vector2(0.0, -side), 0.9, SIGN)
		_tube(p, mb, HALL_AT + 3.0, HALL_ROOF - 0.08, side * 5.6, false)
		_tube(p, mb, HALL_AT + 3.0, -1.72, side * 1.9, false, -1.12)


# --- Lamps, and what must keep out of the way ---

## The lamps of the stations near a place, as ParisMap.lamps_near returns those of the streets: they light the people on the platforms.
static func lamps_near(lines: Array[RailLine], from: Vector3, reach: float, out: Array) -> void:
	for line in lines:
		for i in line.stations.size():
			if line.station_open[i] != 1:
				continue
			var middle := line.at(line.station_at[i], 0.0)
			var low := RailMalakoff.FLOOR if has(line, i) and PLAN[line.stations[i]][0] == BANK else FLOOR
			if Vector2(middle.x - from.x, middle.z - from.z).length() > reach + 65.0 or from.y < middle.y + low - 1.0 or from.y > middle.y + 9.0:
				continue
			var p := pen(line, i, Vector3.ZERO) if has(line, i) else RailPen.new(line, line.station_at[i], 1.0, Vector3.ZERO)
			for k in range(1, BAYS, 3):
				for side: float in [-1.0, 1.0]:
					_lamp_near(p.at(-LONG + (k + 0.5) * BAY, 4.4, side * 5.4), 0.22, from, reach, out)
			if has(line, i) and PLAN[line.stations[i]][0] == HALL:
				for side: float in [-1.0, 1.0]:
					_lamp_near(p.at(HALL_AT + 3.0, HALL_ROOF - 0.1, side * 4.4), 0.12, from, reach, out)
			elif has(line, i) and PLAN[line.stations[i]][0] == QUAY:
				_lamp_near(p.at(52.0, RailTrench.rel(p, 52.0, RailQuay.CEILING - 0.2), -7.4), 0.2, from, reach, out)
			elif has(line, i) and PLAN[line.stations[i]][0] == GALLERY:
				_lamp_near(p.at(34.0, RailGallery.CEILING - 0.2, 0.0), 0.2, from, reach, out)
			elif has(line, i) and PLAN[line.stations[i]][0] == BANK:
				for at in RailMalakoff.lamps():
					_lamp_near(p.at(at.x, at.y, at.z), 0.2, from, reach, out)
			elif has(line, i) and PLAN[line.stations[i]][0] == BASIN:
				for at in RailBastille.lamps():
					_lamp_near(p.at(at.x, at.y, at.z), 0.2, from, reach, out)
			elif has(line, i) and PLAN[line.stations[i]][0] == WINGS:
				for side: float in [-1.0, 1.0]:
					for k in range(0, int(RailTrench.wing(side) - LONG), 8):
						_lamp_near(p.at(LONG + 4.0 + k, RailTrench.rel(p, LONG + 4.0 + k, RailTrench.roof(p, side, k == 0)) - 0.2, side * 6.2), 0.14, from, reach, out)


static func _lamp_near(at: Vector3, strength: float, from: Vector3, reach: float, out: Array) -> void:
	if Vector2(at.x - from.x, at.z - from.z).length() < reach:
		out.append(Vector4(at.x, at.y, at.z, strength))


## How far from the middle of the line no tree may reach at a place (m), and how far below the rails that begins.
static func room(line: RailLine, s: float) -> Vector2:
	var bridge := RailTruss.room(line, s)
	if bridge == Vector2.ZERO:
		bridge = RailMarne.room(line, s)
	if bridge != Vector2.ZERO:
		return bridge
	for i in line.stations.size():
		var x := s - line.station_at[i]
		if absf(x) > 75.0 or line.station_open[i] != 1:
			continue
		if not has(line, i):
			return Vector2(8.4, 1.4) if absf(x) < 40.5 else RailBed.DECK
		var plan: Array = PLAN[line.stations[i]]
		x *= plan[1]
		if plan[0] == QUAY and x < -LONG - 1.5:
			return RailBed.DECK
		if plan[0] == QUAY:
			return Vector2(8.4 if x < RailQuay.HALL.x - 1.0 else 11.2, 1.6) if x < RailQuay.HALL.y + 1.0 else RailBed.DECK
		if plan[0] == GALLERY:
			return Vector2(9.8, 7.5) if absf(x) < 45.0 else RailBed.DECK
		if plan[0] == BANK:
			return RailMalakoff.room(x)
		if plan[0] == BASIN:
			return RailBastille.room(x)
		if plan[0] == WINGS:
			return Vector2(8.1, 1.6) if x > -LONG - 1.0 and x < RailTrench.wing(-1.0) else RailBed.DECK
		if x > LONG - 1.0 and x < maxf(foot(line, i, 1).x, HALL_AT + HALL_LONG if plan[0] == HALL else 0.0) + 1.0:
			return Vector2(8.4, -FLOOR + 1.0 if plan[0] == HALL else 9.0)
		return Vector2(8.4, 1.6) if absf(x) < LONG + 1.5 else RailBed.DECK
	return RailBed.DECK


## The ground that the stairs take: from x to x and half their width, for the footpaths, the parked cars and what stands on the sidewalk.
static func footprints(line: RailLine, station: int) -> Array[Vector4]:
	var out: Array[Vector4] = []
	match PLAN[line.stations[station]][0]:
		HALL:
			var f := foot(line, station, 0)
			var x := hall_door(line, station)
			var way := signf(f.x - x)
			out.append(Vector4(minf(x + way * 0.5, f.x + way * 1.2), maxf(x + way * 0.5, f.x + way * 1.2), 0.0, MOUTH + 0.35))
			for q: float in [HALL_AT + 0.45, HALL_AT + HALL_LONG - 0.45]:
				for side: float in [-1.0, 1.0]:
					out.append(Vector4(q - 0.4, q + 0.4, side * COLUMN, 0.45))
			for pier in line.piers_of(station):
				var at: float = pier.x * PLAN[line.stations[station]][1]
				out.append(Vector4(at - RailCanopy.PIER_HALF, at + RailCanopy.PIER_HALF, (pier.y + pier.z) * 0.5, absf(pier.z - pier.y) * 0.5))
		STEPS:
			for side: float in [-1.0, 1.0]:
				out.append(Vector4(LONG - 4.0, foot(line, station, int(side)).x + 1.4, side * 6.0, 1.9))
		HOUSE:
			var h := house(line, station)
			out.append(Vector4(LONG, h.y + 1.0, 0.0, HOUSE_WIDE + 0.3))
		WINGS:
			out.append(Vector4(RailTrench.FROM, RailTrench.wing(1.0) + 0.6, 0.0, OUTSIDE + 0.15))
			out.append(Vector4(RailTrench.wing(1.0) + 0.6, RailTrench.wing(-1.0) + 0.6, -2.0, OUTSIDE - 2.0))
		QUAY:
			out.append(Vector4(RailQuay.NECK, RailQuay.HALL.y + 0.3, -(RailQuay.SHELL + 0.4) * 0.5, (RailQuay.SHELL + 0.4) * 0.5))
			# The strip between the cutting and the low wall beside it is 1.3 m wide and leads nowhere: a path went along it and over the end of that wall.
			out.append(Vector4(-26.0, 4.0, 9.65, 1.55))
		GALLERY:
			out.append_array(RailGallery.footprints())
		BANK:
			out.append_array(RailMalakoff.footprints())
		BASIN:
			out.append_array(RailBastille.footprints())
	return out
