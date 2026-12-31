class_name RailTunnel
extends Node3D
## The tunnels as one sees them from a train. Nobody else gets in there, so they exist only around the train the player is in, and are built piece by piece ahead of it on worker threads.
## The stations below ground are vaults of white tiles; one can't get off there yet.
##
## The city goes on being drawn above, but the tunnel is closed all around: nothing of it is seen from in here. The first metres behind each mouth belong to the city's own mesh (RailCut.add_mouth). Where
## they end hangs a black board, so that nobody looks into nothing from outside, and that is taken away while the train of the player passes.

const PIECE := 38.0                       ## Of a tunnel (m).
const REACH := 170.0                      ## So far before and behind the middle of the train.
const STEP := 2.0
const BULBS := 14.0                       ## From one to the next, the same as in tunnel.gdshader.
const NEAR_MOUTH := 30.0                  ## So far behind a mouth the bulbs have their full light: nobody sees them from outside.
const FAR := RailStation.INSIDE
const SPRING := 3.46                      ## Of a station's vault: here its walls end,
const CROWN := 5.55                       ## and this is its middle.
const WALLS := Color(0.27, 0.245, 0.205)
const STEEL := Color(0.30, 0.295, 0.28)
const RUST := Color(0.10, 0.07, 0.055)
const BALLAST := Color(0.17, 0.15, 0.13)
const CABLE := Color(0.045, 0.045, 0.045)
const TILES := Color(0.66, 0.655, 0.60)
const FLOOR := Color(0.13, 0.128, 0.122)
const EDGE := Color(0.50, 0.49, 0.45)

enum { WALL, STEEL_PART, STONES, BULB, TILE, GROUND, PLAIN }      ## Parts of tunnel.gdshader.

var trains: Trains
var dark := 0.0                           ## 1 deep in a tunnel, 0 in the open.
var _pieces: Array[Piece]
var _caps: Array[MeshInstance3D]
var _cap_at: Array[Vector2]               ## Line and place of each.
var _material: ShaderMaterial
var _signs: ShaderMaterial
var _was := 0.0
var _is := 0.0
var _clock := 0


class Piece:
	var line: RailLine
	var from := 0.0
	var to := 0.0
	var station := -1
	var task := -1
	var mesh: ArrayMesh
	var things: ArrayMesh
	var node: Node3D


class Sheath:
	var base := 0.0                       ## Subtracted from every place along the line: with 13,000 m in them the joints of the tiles would tremble.
	var v := PackedVector3Array()
	var c := PackedColorArray()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var i := PackedInt32Array()


func _init(of: Trains) -> void:
	trains = of
	name = "Tunnel"
	for n in trains.lines.size():
		var line := trains.lines[n]
		var from := 0.0
		for k in line.open_air.size() + 1:
			var to := line.open_air[k].x if k < line.open_air.size() else line.length
			_cut_up(line, from, to)
			if k < line.open_air.size():
				from = line.open_air[k].y
		for m in line.mouths:
			_cap_at.append(Vector2(n, m.x + m.y * m.z))


## From one end of a tunnel to the other, with the stations as pieces of their own.
func _cut_up(line: RailLine, from: float, to: float) -> void:
	var at := from
	for i in line.stations.size() + 1:
		var s := line.station_at[i] if i < line.stations.size() else INF
		if i < line.stations.size() and (line.station_open[i] == 1 or s < from or s > to):
			continue
		var end := minf(s - RailStation.LONG, to)
		if end - at > 0.1:
			var parts := ceili((end - at) / PIECE)
			for k in parts:
				_add(line, lerpf(at, end, float(k) / parts), lerpf(at, end, float(k + 1) / parts), -1)
		if s == INF:
			return
		_add(line, maxf(s - RailStation.LONG, from), minf(s + RailStation.LONG, to), i)
		at = minf(s + RailStation.LONG, to)


func _add(line: RailLine, from: float, to: float, station: int) -> void:
	var p := Piece.new()
	p.line = line
	p.from = from
	p.to = to
	p.station = station
	_pieces.append(p)


func _ready() -> void:
	_material = ShaderMaterial.new()
	_material.shader = load("res://shaders/tunnel.gdshader")
	RailStation.warm_up()
	_signs = RailStation.material().duplicate()
	_signs.set_shader_parameter("night", 1.0)
	var black := StandardMaterial3D.new()
	black.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	black.albedo_color = Color(0.0015, 0.0014, 0.0012)
	black.cull_mode = BaseMaterial3D.CULL_DISABLED
	for at in _cap_at:
		var line := trains.lines[int(at.x)]
		var mb := MeshBuilder.new()
		var way := line.at(at.y + 1.0, 0.0) - line.at(at.y - 1.0, 0.0)
		mb.add_quad(line.at(at.y, -FAR) + Vector3.UP * RailCut.FLOOR, line.at(at.y, FAR) + Vector3.UP * RailCut.FLOOR, line.at(at.y, FAR) + Vector3.UP * RailCut.CEILING,
				line.at(at.y, -FAR) + Vector3.UP * RailCut.CEILING, way.normalized(), Color.BLACK, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO)
		var cap := MeshInstance3D.new()
		cap.mesh = mb.commit(null, black)
		cap.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		cap.visibility_range_end = 900.0
		add_child(cap)
		_caps.append(cap)


func _exit_tree() -> void:
	for p in _pieces:
		if p.task >= 0:
			WorkerThreadPool.wait_for_task_completion(p.task)
			p.task = -1


## After the trains have moved.
func step() -> void:
	var train := trains.ridden
	if train == null:
		if _clock > 0:
			_clock = 0
			dark = 0.0
			_put_away(null, 0.0)
			for cap in _caps:
				cap.visible = true
		return
	dark = darkness(train.line, TrainRide.place_of(train, trains.ridden_car))
	_was = _is if absf(train.s - _is) < 5.0 else train.s
	_is = train.s
	_clock += 1
	if _clock % 10 == 1:
		_put_away(train.line, train.s)
		for i in _caps.size():
			_caps[i].visible = trains.lines[int(_cap_at[i].x)] != train.line or absf(_cap_at[i].y - train.s) > 60.0
	for p in _pieces:
		if p.task >= 0 and WorkerThreadPool.is_task_completed(p.task):
			WorkerThreadPool.wait_for_task_completion(p.task)
			p.task = -1
			_show(p)
			break                         # one per tick


## Drops the pieces that are too far away, and has the others built, the nearest first.
func _put_away(line: RailLine, s: float) -> void:
	var best: Piece = null
	var near := REACH
	for p in _pieces:
		var off := maxf(maxf(p.from - s, s - p.to), 0.0) if p.line == line else INF
		if off > REACH + 20.0:
			if p.node != null:
				p.node.queue_free()
				p.node = null
		elif p.node == null and p.task < 0 and off < near:
			near = off
			best = p
	if best != null:
		best.task = WorkerThreadPool.add_task(_build.bind(best), false, "tunnel")


## All pieces around a place at once, for a train that has jumped there.
func build_now(line: RailLine, s: float) -> void:
	for p in _pieces:
		if p.line != line or maxf(p.from - s, s - p.to) > REACH or p.node != null:
			continue
		if p.task >= 0:
			WorkerThreadPool.wait_for_task_completion(p.task)
			p.task = -1
		else:
			_build(p)
		_show(p)


static func _base(p: Piece) -> float:
	return floorf(p.from / (2.0 * BULBS)) * 2.0 * BULBS


func _show(p: Piece) -> void:
	p.node = Node3D.new()
	add_child(p.node)
	p.node.position = p.line.at(p.from, 0.0)
	for k in 2:
		var mesh := p.mesh if k == 0 else p.things
		if mesh == null:
			continue
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = _material if k == 0 else _signs
		if k == 0:
			mi.set_instance_shader_parameter("base", _base(p))
		# No sun gets in, whatever the city above looks like from below.
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if k == 0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		p.node.add_child(mi)
	p.mesh = null
	p.things = null


func _process(_delta: float) -> void:
	var train := trains.ridden
	if train == null:
		return
	var s := lerpf(_was, _is, Engine.get_physics_interpolation_fraction())
	_material.set_shader_parameter("train", Vector3(s, train.line.track(train.direction), 1.0))


## How far a place on the line is in a tunnel: 0 in the open, 1 from where the mouths end.
static func darkness(line: RailLine, s: float) -> float:
	for room in line.open_air:
		if s > room.x and s < room.y:
			for m in line.mouths:
				var deep := (s - m.x) * m.y
				if deep > 0.0 and deep <= m.z + 0.5:
					return smoothstep(0.0, m.z, deep)
			return 0.0
	return 1.0


# --- Built on a worker thread --------------------------------------------------------------------

func _build(p: Piece) -> void:
	var skin := Sheath.new()
	skin.base = _base(p)
	var origin := p.line.at(p.from, 0.0)
	var steps := PackedFloat32Array()
	var n := maxi(ceili((p.to - p.from) / STEP), 1)
	for k in n + 1:
		steps.append(lerpf(p.from, p.to, float(k) / n))
	var outline := PackedVector2Array([Vector2(-RailCut.HALF, RailBed.TOP)])
	for k in 13:
		var angle := PI * (1.0 - k / 12.0)
		outline.append(Vector2(RailCut.HALF * cos(angle), RailCut.SPRING + RailCut.RISE * sin(angle)))
	outline.append(Vector2(RailCut.HALF, RailBed.TOP))
	if p.station < 0:
		for k in outline.size() - 1:
			_run(skin, p.line, origin, steps, outline[k], outline[k + 1], WALLS, WALL)
		for side: float in [-1.0, 1.0]:
			for y: float in [1.55, 1.70, 1.85, 3.05]:
				_bar(skin, p.line, origin, steps, side * (RailCut.HALF - 0.09), side * (RailCut.HALF - 0.03), y, y + 0.05, CABLE, STEEL_PART)
		for k in range(ceili(p.from / BULBS), floori(p.to / BULBS) + 1):
			var side := 1.0 if posmod(k, 2) == 1 else -1.0
			_bar(skin, p.line, origin, PackedFloat32Array([k * BULBS - 0.16, k * BULBS + 0.16]), side * (RailCut.HALF - 0.20), side * (RailCut.HALF - 0.05), 2.50, 2.62, Color.WHITE, BULB)
		for m in p.line.mouths:
			for end: float in [p.from, p.to]:
				if absf(m.x + m.y * m.z - end) < 0.1:
					# The first metres are wider where platforms reach into them.
					_front(skin, p.line, origin, end, -m.y, outline, RailCut.FLOOR, func(_z: float) -> float: return 4.6, WALLS, WALL)
	else:
		_station(skin, p, origin, steps, outline)
	_run(skin, p.line, origin, steps, Vector2(RailStation.EDGE if p.station >= 0 else RailCut.HALF, RailBed.TOP), Vector2(-RailStation.EDGE if p.station >= 0 else -RailCut.HALF, RailBed.TOP), BALLAST, STONES)
	for track: float in [-p.line.apart, p.line.apart]:
		for side: float in [-1.0, 1.0]:
			var m := track + side * RailBed.TREAD
			_bar(skin, p.line, origin, steps, m - RailBed.TREAD_HALF, m + RailBed.TREAD_HALF, RailBed.TOP, RailBed.TREAD_TOP, STEEL, STEEL_PART)
			_bar(skin, p.line, origin, steps, track + side * RailBed.BAR, track + side * (RailBed.BAR + RailBed.BAR_WIDE), RailBed.BAR_FOOT, RailBed.BAR_TOP, RUST, STEEL_PART)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = skin.v
	arrays[Mesh.ARRAY_COLOR] = skin.c
	arrays[Mesh.ARRAY_TEX_UV] = skin.uv
	arrays[Mesh.ARRAY_TEX_UV2] = skin.uv2
	arrays[Mesh.ARRAY_INDEX] = skin.i
	p.mesh = ArrayMesh.new()
	p.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	if p.station >= 0:
		p.things = _furnish(p, origin)


static func vault_at(z: float) -> float:
	return SPRING + (CROWN - SPRING) * sqrt(maxf(1.0 - z * z / (FAR * FAR), 0.0))


func _station(skin: Sheath, p: Piece, origin: Vector3, steps: PackedFloat32Array, tube: PackedVector2Array) -> void:
	var level := RailStation.LEVEL
	var vault := PackedVector2Array([Vector2(-FAR, level + 0.32), Vector2(-FAR, SPRING)])
	for k in range(1, 16):
		var z := -FAR * cos(PI * k / 16.0)
		vault.append(Vector2(z, vault_at(z)))
	vault.append_array([Vector2(FAR, SPRING), Vector2(FAR, level + 0.32)])
	var arc := 0.0
	for k in vault.size() - 1:
		# The rows of tiles go on around the vault, so their height is measured along it.
		_run(skin, p.line, origin, steps, vault[k], vault[k + 1], TILES, TILE, Vector2(arc, arc + vault[k].distance_to(vault[k + 1])))
		arc += vault[k].distance_to(vault[k + 1])
	for side: float in [-1.0, 1.0]:
		var wall := PackedVector2Array([Vector2(FAR * side, level + 0.32), Vector2(FAR * side, level), Vector2((RailStation.EDGE + 0.42) * side, level), Vector2(RailStation.EDGE * side, level),
				Vector2(RailStation.EDGE * side, RailBed.TOP)])
		var tints: Array[Color] = [RailStation.PLINTH, FLOOR, EDGE, FLOOR]
		for k in 4:
			var a := wall[k]
			var b := wall[k + 1]
			_run(skin, p.line, origin, steps, a if side > 0.0 else b, b if side > 0.0 else a, tints[k], GROUND if k == 1 else PLAIN)
	# The walls at both ends, around the tunnel, and the platforms' own ends in its opening.
	for end: float in [p.from, p.to]:
		var way := 1.0 if end == p.from else -1.0
		_front(skin, p.line, origin, end, way, tube, level, vault_at, TILES * 0.85, TILE)
		for side: float in [-1.0, 1.0]:
			_wall(skin, p.line, origin, end, -way, side * RailStation.EDGE, side * RailCut.HALF, Vector2.ONE * RailBed.TOP, Vector2.ONE * level, FLOOR, PLAIN)


## A wall across the line with the opening of the tunnel in it.
func _front(skin: Sheath, line: RailLine, origin: Vector3, s: float, way: float, tube: PackedVector2Array, foot: float, top: Callable, tint: Color, part: int) -> void:
	var strips := PackedFloat32Array([-FAR, -6.4, -5.2, -4.4])
	for q in tube.slice(1, tube.size() - 1):
		strips.append(q.x)
	strips.append_array([4.4, 5.2, 6.4, FAR])
	for k in strips.size() - 1:
		var a := strips[k]
		var b := strips[k + 1]
		var low := Vector2(foot, foot)
		if absf(a + b) * 0.5 < RailCut.HALF:
			low = Vector2(_arch(a), _arch(b))
		_wall(skin, line, origin, s, way, a, b, low, Vector2(top.call(a), top.call(b)), tint, part)


static func _arch(z: float) -> float:
	return RailCut.SPRING + RailCut.RISE * sqrt(maxf(1.0 - z * z / (RailCut.HALF * RailCut.HALF), 0.0))


## A piece of a wall across the line, from z = a to b. One sees it from where `way` points.
func _wall(skin: Sheath, line: RailLine, origin: Vector3, s: float, way: float, a: float, b: float, low: Vector2, high: Vector2, tint: Color, part: int) -> void:
	var first: int = skin.v.size()
	for q: Vector2 in [Vector2(a, low.x), Vector2(b, low.y), Vector2(b, high.y), Vector2(a, high.x)]:
		_point(skin, line, origin, s, q, tint, part, _bright(line, s), q.y)
	for q: int in ([0, 1, 2, 0, 2, 3] if (way < 0.0) == (a < b) else [0, 2, 1, 0, 3, 2]):
		skin.i.append(first + q)


func _furnish(p: Piece, origin: Vector3) -> ArrayMesh:
	var pen := RailPen.new(p.line, p.line.station_at[p.station], 1.0, -origin)
	var mb := MeshBuilder.new()
	for i in RailStation.BAYS:
		for side: float in [-1.0, 1.0]:
			RailStation.furnish(pen, i, RailStation.BAYS, -RailStation.LONG + (i + 0.5) * RailStation.BAY, side, 5.06, p.line.stations[p.station], mb)
	return mb.commit()


## A strip along the line between two points of its cross-section. Whoever stands inside sees its front if the points go around them from the right over the top to the left.
func _run(skin: Sheath, line: RailLine, origin: Vector3, steps: PackedFloat32Array, a: Vector2, b: Vector2, tint: Color, part: int, rows := Vector2.INF) -> void:
	var first: int = skin.v.size()
	for s in steps:
		var bright := _bright(line, s)
		_point(skin, line, origin, s, a, tint, part, bright, a.y if rows.x == INF else rows.x)
		_point(skin, line, origin, s, b, tint, part, bright, b.y if rows.x == INF else rows.y)
	for k in steps.size() - 1:
		var i := first + k * 2
		for q: int in [0, 2, 1, 1, 2, 3]:
			skin.i.append(i + q)


## A bar along the line: its top and both sides.
func _bar(skin: Sheath, line: RailLine, origin: Vector3, steps: PackedFloat32Array, l: float, r: float, low: float, high: float, tint: Color, part: int) -> void:
	var a := minf(l, r)
	var b := maxf(l, r)
	_run(skin, line, origin, steps, Vector2(b, low), Vector2(b, high), tint, part)
	_run(skin, line, origin, steps, Vector2(b, high), Vector2(a, high), tint, part)
	_run(skin, line, origin, steps, Vector2(a, high), Vector2(a, low), tint, part)
	if low > 1.0:
		_run(skin, line, origin, steps, Vector2(a, low), Vector2(b, low), tint, part)


func _point(skin: Sheath, line: RailLine, origin: Vector3, s: float, q: Vector2, tint: Color, part: int, bright: float, row: float) -> void:
	skin.v.append(line.at(s, q.x) - origin + Vector3.UP * q.y)
	skin.c.append(Color(tint.r, tint.g, tint.b, bright))
	skin.uv.append(Vector2(s - skin.base, q.x))
	skin.uv2.append(Vector2(part, row))


## How bright the bulbs are: not yet right behind a mouth.
static func _bright(line: RailLine, s: float) -> float:
	var out := 1.0
	for m in line.mouths:
		var deep := (s - m.x) * m.y - m.z
		if deep > -1.0 and deep < NEAR_MOUTH:
			out = clampf(deep / NEAR_MOUTH, 0.0, 1.0)
	return out
