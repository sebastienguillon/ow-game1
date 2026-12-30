class_name MapNames
extends RefCounted
## The names of streets, squares and the river on the big map.
##
## Where they can stand is worked out beforehand (tools/paris/map_names.py): straight stretches of each street, from long to short. Here only those in
## view are looked at. A name stands where its letters fit its stretch and nothing else is written, the largest streets first.
## The big map stands still until somebody moves it, and the game is paused meanwhile: none of this costs anything on the road.

const FONT_SIZES := [14, 16]    ## of small and of large streets
const LARGE := 9000.0           ## From this size on (m² of roadway and lanes within 600 m).
const LEAST_ROOM := 44.0        ## px: no name is shorter.
const STRAY := 5.0              ## So far a street may bend away from its name (px).
const APART := 480.0            ## The same name comes again after so much (px).
const OVER := 1.12              ## A name may be so much longer than its stretch: few streets end or bend right there.
const STREETS_FROM := 0.13      ## px per metre. Below, landmarks fill the map, and only the river and the ring road are named.
const SLIDES: Array[float] = [0.0, 0.5, -0.5, 1.0, -1.0]    ## Where a name may stand on its stretch: in the middle, or towards the ends.
const LANDMARK := 400.0         ## The square around a landmark of its name, this near (m), needs none of its own.
const SQUARES: Array[String] = ["Place", "Square", "Parvis", "Pont", "Parc"]
const CELL := 9.0               ## px: what is written is noted in squares of this size.

var shown := PackedInt32Array()         ## The places that carry a name now...
var shown_at := PackedVector2Array()    ## ...and where its middle is (px).
var _lines_shown: Array[TextLine] = []
var _names: PackedStringArray
var _short: PackedStringArray           ## The same as French maps write them where there is little room: "Bd Saint-Germain".
var _name: PackedInt32Array
var _rank: PackedInt32Array
var _at: PackedVector2Array
var _angle: PackedFloat32Array
var _room: PackedFloat32Array
var _off: PackedFloat32Array
var _size: PackedFloat32Array
var _cells: PackedInt32Array            ## Where the places of each square of the map begin.
var _cell: float
var _across: int
var _corner: Vector2
var _river: int                         ## The numbers of these two names.
var _ring: int
var _landmarks: Dictionary
var _lines := {}                        ## The letters of each name, once somebody has seen it: 4 * its number + 1 if large + 2 if short -> TextLine
var _own := {}                          ## The landmark that a square is named after: number of the name -> its place, or INF
var _taken := PackedByteArray()
var _wide: int
var _high: int
var _from: Vector2                      ## The corner of the first square of _taken (px). It moves with the map, or names would come and go while one drags it.


func _init(landmarks: Dictionary) -> void:
	_landmarks = landmarks
	_corner = City.paris.corner
	var d := ParisMap.read("labels.bin")
	var all := (d["names"] as PackedByteArray).get_string_from_utf8()
	_names = all.split("\n")
	_short = all.replace("Boulevard ", "Bd ").replace("Avenue ", "Av. ").split("\n")
	_name = d["name"]
	_rank = d["rank"]
	_at = d["at"]
	_angle = d["angle"]
	_room = d["room"]
	_off = d["off"]
	_size = d["size"]
	_cells = d["cells"]
	_cell = d["cell"]
	_across = d["across"]
	_river = _names.find("La Seine")
	_ring = _names.find(ParisMap.RING_ROAD)


## Begins a new picture of `size` pixels with `center` in its middle.
func clear(center: Vector2, scale: float, size: Vector2) -> void:
	var origin := size * 0.5 - center * scale
	_from = Vector2(fposmod(origin.x, CELL), fposmod(origin.y, CELL)) - Vector2(CELL, CELL)
	_wide = int(size.x / CELL) + 3
	_high = int(size.y / CELL) + 3
	_taken.resize(_wide * _high)
	_taken.fill(0)


## Nothing may be written there.
func take(box: Rect2) -> void:
	var a := ((box.position - _from) / CELL).floor()
	var b := ((box.end - _from) / CELL).floor()
	for y in range(maxi(int(a.y), 0), mini(int(b.y), _high - 1) + 1):
		for x in range(maxi(int(a.x), 0), mini(int(b.x), _wide - 1) + 1):
			_taken[y * _wide + x] = 1


## Finds a place for as many names as there is room for.
func choose(center: Vector2, scale: float, size: Vector2) -> void:
	shown.clear()
	shown_at.clear()
	_lines_shown.clear()
	var half := size * 0.5 / scale
	var least := LEAST_ROOM / scale
	var few := scale < STREETS_FROM
	var bend := STRAY / scale
	var rows := _cells.size() / _across
	var a := ((center - half - _corner) / _cell).floor()
	var b := ((center + half - _corner) / _cell).floor()
	var found := PackedInt64Array()
	for cz in range(maxi(int(a.y), 0), mini(int(b.y), rows - 1) + 1):
		for cx in range(maxi(int(a.x), 0), mini(int(b.x), _across - 1) + 1):
			var c := cz * _across + cx
			for i in range(_cells[c], _cells[c + 1]):
				if _room[i] < least:
					break
				if _off[i] <= bend and (not few or _name[i] == _river or _name[i] == _ring):
					found.append(_rank[i] << 24 | i)
	found.sort()
	var stand := {}                    # number of the name -> where it stands already
	var mid := size * 0.5
	for f in found:
		var i := f & 0xFFFFFF
		var at := mid + (_at[i] - center) * scale
		if at.x < 0.0 or at.y < 0.0 or at.x > size.x or at.y > size.y:
			continue
		var n := _name[i]
		var room := _room[i] * scale * OVER
		var large := int(_size[i] >= LARGE)
		if _short[n].length() * FONT_SIZES[large] * 0.4 > room:
			continue                   # No need to measure it.
		var line := _line(n, large)
		var length := line.get_line_width()
		if length > room and _short[n] != _names[n]:
			line = _line(n, large, 2)
			length = line.get_line_width()
		if length > room or _at[i].distance_to(_own[n]) < LANDMARK:
			continue
		var along := Vector2.from_angle(_angle[i])
		var reach := Vector2(absf(along.x) * length + absf(along.y) * 16.0, absf(along.y) * length + absf(along.x) * 16.0) * 0.5 + Vector2(4.0, 4.0)
		var spare := maxf(room / OVER - length, 0.0) * 0.5
		for s in SLIDES:
			var to := at + along * (spare * s)
			if to.x >= reach.x and to.y >= reach.y and to.x <= size.x - reach.x and to.y <= size.y - reach.y \
					and not (stand.has(n) and _is_near(to, stand[n])) and _free(to, along, length * 0.5):
				_note(to, along, length * 0.5)
				if not stand.has(n):
					stand[n] = PackedVector2Array()
				stand[n].append(to)
				shown.append(i)
				shown_at.append(to)
				_lines_shown.append(line)
				break
			if spare < CELL:
				break


func draw(on: CanvasItem) -> void:
	var item := on.get_canvas_item()
	for k in shown.size():
		var i := shown[k]
		var line := _lines_shown[k]
		var from := -Vector2(line.get_line_width(), line.get_size().y) * 0.5
		on.draw_set_transform(shown_at[k], _angle[i])
		line.draw_outline(item, from, 4, Color(Paper.HALO, 0.9))
		line.draw(item, from, Paper.RIVER if _name[i] == _river else Paper.INK)
	on.draw_set_transform(Vector2.ZERO)


## The outline of a name on the screen, for the tests. k: its place in `shown`.
func box(k: int) -> PackedVector2Array:
	var half := Vector2(_lines_shown[k].get_line_width() * 0.5, 6.0)
	return Transform2D(_angle[shown[k]], shown_at[k]) * PackedVector2Array([-half, Vector2(half.x, -half.y), half, Vector2(-half.x, half.y)])


func title(k: int) -> String:
	return _names[_name[shown[k]]]


func _line(n: int, large: int, short := 0) -> TextLine:
	var key := n * 4 + large + short
	var line: TextLine = _lines.get(key)
	if line == null:
		line = TextLine.new()
		line.add_string(_short[n] if short > 0 else _names[n], Paper.BOLD if large > 0 else Paper.TEXT, FONT_SIZES[large])
		_lines[key] = line
		if not _own.has(n):
			_own[n] = _landmark_of(_names[n])
	return line


## "Bastille" has a dot of its own: the Place de la Bastille around it needs no name.
func _landmark_of(street: String) -> Vector2:
	var its := street.replace("'", "’")
	if _landmarks.has(its):
		return _landmarks[its]
	if street.get_slice(" ", 0) in SQUARES:
		for title: String in _landmarks:
			if its.ends_with(title) or its.ends_with(title.get_slice(" ", 1)) and title.begins_with("Place "):
				return _landmarks[title]
	return Vector2.INF


func _is_near(at: Vector2, others: PackedVector2Array) -> bool:
	for other in others:
		if at.distance_squared_to(other) < APART * APART:
			return true
	return false


func _free(at: Vector2, along: Vector2, half: float) -> bool:
	var side := along.orthogonal() * 5.0
	var p := (at - along * half - _from) / CELL
	var q := side / CELL
	var step := along * 8.0 / CELL
	for k in int(half * 0.25) + 2:
		if _taken[int(p.y + q.y) * _wide + int(p.x + q.x)] != 0 or _taken[int(p.y - q.y) * _wide + int(p.x - q.x)] != 0:
			return false
		p += step
	return true


func _note(at: Vector2, along: Vector2, half: float) -> void:
	var p := (at - along * half - _from) / CELL
	var q := along.orthogonal() * 8.0 / CELL
	var step := along * 6.0 / CELL
	for k in int(half / 3.0) + 2:
		for s in [-1.0, 0.0, 1.0]:
			_taken[int(p.y + q.y * s) * _wide + int(p.x + q.x * s)] = 1
		p += step
