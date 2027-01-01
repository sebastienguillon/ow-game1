class_name Terminus
extends Node3D
## A main station of the railway from the inside: halls, sheds and platforms, as tools/paris/gare_de_lyon.py draws them (assets/paris/station_lyon.bin). From the street one sees the landmark, whose
## open doors are cut out of it here. What one stands on and runs into is in the chunks (RailwayGround).
##
## It is there while the player is near. Its boards say which trains leave next, by the clock of the game.

const FILE := "station_lyon.bin"
const LOAD := 750.0                       ## It is read when the player comes this near (m),
const LET_GO := 950.0                     ## and let go beyond.
const SEEN := 460.0                       ## What is large is drawn up to here,
const SMALL := 130.0                      ## and what is small up to here.
const SHADED := 60.0
const CELLS := Vector2i(56, 8)            ## Letters on a board.
const ALPHABET := " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789ÉÈÊÀÂÔÎÇÛË-.,:'/()&"      ## As in tools/paris/terminus_signs.py.
const MIDDLE := Vector4(20.0, 214.0, 41.0, 25.2)  ## The row of columns between the sheds: from where to where along the tracks, where across them, and up to which height.
const ENDS := [26.0, 211.0]                       ## Where the sheds end,
const SPAN := Vector2(0.4, 81.6)                  ## how wide both are,
const LINTEL := 17.7                              ## and how high the trains' way is there (gable in gare_de_lyon.py).
const INSIDE := Rect2(-5.0, -4.0, 485.0, 90.0)     ## Where one is in the station (m along the tracks, and across them).
const FRONT := Vector4(-6.7, -5.3, 10.5, 14.6)    ## The open doors in the shell of the building: from where to where along the tracks, and the heights.

var focus := Vector3.ZERO
var hour := 12.0
var is_there := false
var boards := PackedVector3Array()        ## Where the boards hang.

var _here := Vector3.ZERO
var _task := -1
var _read := {}                           ## What the worker has made.
var _pieces: Array[MeshInstance3D]
var _night := -1.0
var _told := ""
var _letters := Image.create_empty(CELLS.x, CELLS.y, false, Image.FORMAT_R8)
var _board: ImageTexture

static var _materials: Array[ShaderMaterial]      ## For the hall, the sheds, and what lies in the open air.
static var _lamps := PackedVector3Array()         ## Where its lamps are, for the real lights around the player.
static var _bright := PackedFloat32Array()


func _init() -> void:
	name = "GareDeLyon"
	_here = Vector3(RailwayGround.station) if RailwayGround.station != Vector3.INF else Vector3.INF
	_board = ImageTexture.create_from_image(_letters)


## Reads the station, or lets it go. at_once: after a jump, when it has to be there.
func look(at_once := false) -> void:
	if _here == Vector3.INF:
		return
	var d := Vector2(focus.x - _here.x, focus.z - _here.z).length()
	if _task >= 0 and (at_once and d < LOAD or WorkerThreadPool.is_task_completed(_task)):
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
		_show()
	if not is_there and _task < 0 and d < LOAD:
		_prepare()
		_task = WorkerThreadPool.add_task(_build.bind(_read), false, "Gare de Lyon")
		if at_once:
			look(true)
	elif is_there and d > LET_GO:
		_let_go()


func _exit_tree() -> void:
	if _task >= 0:
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1


## On the main thread: whatever a worker loads stays in memory for good.
func _prepare() -> void:
	_read = {}
	if not _materials.is_empty():
		return
	var shader := load("res://shaders/terminus.gdshader") as Shader
	for k in 3:
		var m := ShaderMaterial.new()
		m.shader = shader
		ParisLook.dress(m)
		m.set_shader_parameter("room_kind", k)
		m.set_shader_parameter("signs", load("res://assets/trains/terminus_signs.png"))
		m.set_shader_parameter("flaps", load("res://assets/trains/terminus_flaps.png"))
		_materials.append(m)
	for m in _materials:
		m.set_shader_parameter("night", maxf(_night, 0.0))


static func _build(out: Dictionary) -> void:
	var d := ParisMap.read(FILE)
	out["axes"] = d["axes"]
	out["looks"] = d["looks"]
	out["parts"] = d["parts"]
	out["here"] = d["here"][0]
	out["lamps"] = d["lamps"]
	out["bright"] = d["bright"]
	out["boards"] = d["boards"]
	var meshes := {}
	for title: String in d["pieces"]:
		var p: Dictionary = d["pieces"][title]
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = p["v"]
		arrays[Mesh.ARRAY_NORMAL] = p["n"]
		arrays[Mesh.ARRAY_TEX_UV] = p["uv"]
		arrays[Mesh.ARRAY_TEX_UV2] = p["uv2"]
		arrays[Mesh.ARRAY_INDEX] = p["i"]
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		meshes[title] = mesh
	out["meshes"] = meshes


func _show() -> void:
	is_there = true
	var axes: PackedVector3Array = _read["axes"]
	var origin: Vector3 = _read["here"]
	for m in _materials:
		m.set_shader_parameter("corner", RailwayGround.corner)
		m.set_shader_parameter("along", axes[0])
		m.set_shader_parameter("across", axes[1])
		m.set_shader_parameter("looks", _read["looks"])
		m.set_shader_parameter("parts", _read["parts"])
		m.set_shader_parameter("board", _board)
	_lamps = _read["lamps"]
	_bright = _read["bright"]
	boards = _read["boards"]
	for title: String in _read["meshes"]:
		var mi := MeshInstance3D.new()
		var at := title.split(" ")
		mi.name = title.to_pascal_case()
		mi.mesh = _read["meshes"][title]
		mi.position = origin
		mi.material_override = _materials[0 if at[0] == "hall" else 1 if at[0] in ["head", "west", "east"] else 2]
		mi.visibility_range_end = SEEN if at[1] == "0" else SMALL
		mi.visibility_range_end += mi.mesh.get_aabb().size.length() * 0.5
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if at[0] in ["mid", "out", "far"] and at[1] == "0" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(mi)
		_pieces.append(mi)
	_read = {}


func _let_go() -> void:
	for mi in _pieces:
		mi.queue_free()
	_pieces.clear()
	_lamps = PackedVector3Array()
	_bright = PackedFloat32Array()
	is_there = false


func set_night(night: float) -> void:
	if absf(night - _night) > 0.002:
		_night = night
		for m in _materials:
			m.set_shader_parameter("night", night)


## rows: [hour, where to, number, where it stops, platform] of the next trains to leave. Returns whether the boards had to change.
func tell(rows: Array) -> bool:
	var text := text_of(rows)
	if text == _told:
		return false
	_told = text
	for i in text.length():
		_letters.set_pixel(i % CELLS.x, i / CELLS.x, Color8(maxi(ALPHABET.find(text[i]), 0), 0, 0))
	_board.update(_letters)
	return true


## Whether a place is in the station: in its halls, or on a platform.
func holds(p: Vector3) -> bool:
	return depth(p) >= 0.0 and p.y > 8.0 and p.y < 30.0


## How far inside the station a place is (m), or how far outside: then below 0.
func depth(p: Vector3) -> float:
	var q := p - RailwayGround.corner
	var at := Vector2(q.dot(RailwayGround.along), q.dot(RailwayGround.across))
	var off := Vector2(maxf(INSIDE.position.x - at.x, at.x - INSIDE.end.x), maxf(INSIDE.position.y - at.y, at.y - INSIDE.end.y))
	if off.x > 0.0 and off.y > 0.0:
		return -off.length()
	return -maxf(off.x, off.y)


## Of the clocks.
func turn_hands() -> void:
	for m in _materials:
		m.set_shader_parameter("hour", hour)


## The board as one long text, row by row.
static func text_of(rows: Array) -> String:
	var out := _line("DÉPART", "GRANDES LIGNES", "", "TRAIN", "VOIE")
	for k in CELLS.y - 1:
		if k < rows.size():
			var r: Array = rows[k]
			out += _line("%02d:%02d" % [int(r[0]), int(fmod(r[0], 1.0) * 60.0)], r[1], r[3], "TGV %d" % r[2], r[4])
		else:
			out += " ".repeat(CELLS.x)
	return out


static func _line(at: String, to: String, by: String, number: String, platform: String) -> String:
	# Of the places where it stops, as many as there is room for.
	while by.length() > 16 and by.contains(","):
		by = by.left(by.rfind(","))
	return ("%-7s%-21s%-17s%-7s%4s" % [at, to.left(20), by.left(16), number, platform]).to_upper().left(CELLS.x).rpad(CELLS.x)


## Lamps that shine on people and cars near `from`.
static func lamps_near(from: Vector3, reach: float, out: Array) -> void:
	var far := reach * reach
	for i in _lamps.size():
		var p := _lamps[i]
		var d := Vector2(p.x - from.x, p.z - from.z).length_squared()
		if d < far:
			out.append(Vector4(p.x, p.y, p.z, _bright[i] * 0.3))


static func _between(p: Vector3, side: float) -> bool:
	return absf(p.z * side - MIDDLE.z) < 1.3 and p.x > MIDDLE.x and p.x < MIDDLE.y and p.y < MIDDLE.w


## Whether a piece of the shell lies in the gable at the far end of the sheds. Of its inner side nothing stays, because one sees the glass of this station there.
static func _in_gable(q: PackedVector3Array) -> bool:
	for p in q:
		if absf(p.x - ENDS[1]) > 1.0 or p.y < LINTEL - 1.5:
			return false
	return true


## Cuts the open doors out of the shell that one sees from the street, and takes away the wall between its two sheds, which are one hall. d: a landmark, as its file holds it.
static func open_doors(d: Dictionary) -> void:
	if RailwayGround.station == Vector3.INF:
		return
	var origin: Vector3 = d["origin"][0]
	if Vector2(RailwayGround.station.x - origin.x, RailwayGround.station.z - origin.z).length() > 250.0 or (d["v"] as PackedVector3Array).is_empty():
		return
	var at := Transform3D(Basis(RailwayGround.along, Vector3.UP, RailwayGround.along.cross(Vector3.UP)), RailwayGround.corner - origin)
	var back := at.affine_inverse()
	var side := signf(RailwayGround.along.cross(Vector3.UP).dot(RailwayGround.across))
	var boxes: Array[Array] = []
	for k in range(0, RailwayGround.doors.size(), 2):
		var a := RailwayGround.doors[k] * side
		var b := RailwayGround.doors[k + 1] * side
		boxes.append([Vector3(FRONT.x, FRONT.z, minf(a, b)), Vector3(FRONT.y, FRONT.w, maxf(a, b))])
	# The stone at both ends of the sheds: below the glass it is open.
	for u: float in ENDS:
		var z := SPAN * side
		boxes.append([Vector3(u - 2.0, 2.0, minf(z.x, z.y)), Vector3(u + 2.0, LINTEL, maxf(z.x, z.y))])
	var whole := [boxes[0][0], boxes[0][1]]
	for box in boxes:
		whole = [(whole[0] as Vector3).min(box[0]), (whole[1] as Vector3).max(box[1])]
	var v: PackedVector3Array = d["v"]
	var n: PackedVector3Array = d["n"]
	var c: PackedColorArray = d["c"]
	var u: PackedVector2Array = d["u"]
	var index: PackedInt32Array = d["i"]
	var left := PackedInt32Array()
	for i in range(0, index.size(), 3):
		var t := PackedVector3Array([back * v[index[i]], back * v[index[i + 1]], back * v[index[i + 2]]])
		if _between(t[0], side) and _between(t[1], side) and _between(t[2], side):
			continue
		var inwards := (at.basis * Vector3.LEFT).dot(n[index[i]]) > 0.5
		if inwards and _in_gable(t):
			continue
		if not RailGallery._touches(t, whole):
			left.append_array([index[i], index[i + 1], index[i + 2]])
			continue
		var parts: Array[PackedVector3Array] = [t]
		var cut := false
		for box in boxes:
			var next: Array[PackedVector3Array] = []
			for q in parts:
				if RailGallery._touches(q, box):
					next.append_array(RailGallery._without(q, box))
					cut = true
				else:
					next.append(q)
			parts = next
		if not cut:
			left.append_array([index[i], index[i + 1], index[i + 2]])
			continue
		for q in parts:
			if inwards and _in_gable(q):
				continue
			var first := v.size()
			for k in q.size():
				var w := RailCut._shares(q[k], t[0], t[1], t[2])
				v.append(at * q[k])
				n.append((n[index[i]] * w.x + n[index[i + 1]] * w.y + n[index[i + 2]] * w.z).normalized())
				c.append(c[index[i]] * w.x + c[index[i + 1]] * w.y + c[index[i + 2]] * w.z)
				u.append(u[index[i]])
				if k > 1 and (q[k] - q[0]).cross(q[k - 1] - q[0]).length_squared() > 0.000004:
					left.append_array([first, first + k - 1, first + k])
	d["v"] = v
	d["n"] = n
	d["c"] = c
	d["u"] = u
	d["i"] = left
