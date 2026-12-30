class_name CarDoor
extends Node3D
## A front door of a car while it is not shut. Its parent is the car's body.
##
## The body of a car is a single mesh. While a door is open, it is drawn twice: without the door, and once more with nothing but the
## door, turned about its hinge (door.gdshaderinc). What one sees only then is made here from the outline of the door (DoorShapes): the
## edges of the door and of its opening, and the inside of the door. A car whose doors are shut costs nothing.
##
## The doors of the Countach don't swing out but lift, like the blades of scissors. They need no room beside the car, only above it.
##
## A bus has its door at the front on the right: two leaves that fold inwards, with a step behind them.
##
## Whoever opens a door writes `openness`; swing_shut() lets it fall shut and removes it.

const GRID := Vector2i(6, 8)              ## In vehicle_doors.py: the points at which the skin is measured, along and up.
const SWING := deg_to_rad(62.0)
const LIFT := deg_to_rad(52.0)            ## A door that lifts turns so far, about its upper front corner.
const ENOUGH := 0.5                       ## Nobody gets through a door that opens less than this.
const SLAM := 0.32                        ## How long a door takes to fall shut (s).
const OUT := 0.075                        ## A sliding door first moves this far out of its opening (m).
const FOLD := deg_to_rad(82.0)            ## The leaves of a bus door turn so far...
const HISS := 0.6                         ## ...and take so long to shut (s).
const STEP := 0.36                        ## Height of the step behind them...
const STEP_DEEP := 0.33                   ## ...and how far in it ends (m).
const PARTITION := 1.2         # how high the wall before the folded door of an SC 10 is
const PAINT := 0                          ## Parts of car.gdshaderinc.
const TRIM := 1
const CHROME := 2
const CABIN := 6
const RUBBER := 8
const SEAT := 9

signal shut

static var _meshes := {}                  ## Model and side -> [the opening, the door], as far as the car's own mesh doesn't have them.

var vehicle: Vehicle
var side := -1                            ## -1 left, 1 right.
var openness := 0.0: set = _open_to
var most := 1.0                           ## As far as it opens: something may stand beside the car.
var slides := false
var lifts := false
var hinge := Vector3.ZERO
var folds := ""                           ## "pair" or "apart", for a bus.
var _leaf: Node3D
var _leaf2: Node3D                        ## The rear one of a bus door.
var _skins: Array[MeshInstance3D] = []    ## Whatever wears the paint of the car.
var _falling := false
var _speed := 0.0


## Whether cars of this kind have doors that open.
static func has_doors(kind: String) -> bool:
	return DoorShapes.SHAPES.has(VehicleFactory.preset_of(kind)["model"])


## The sides on which one gets in: that of the driver first.
static func sides(kind: String) -> Array:
	return [1] if DoorShapes.SHAPES[VehicleFactory.preset_of(kind)["model"]].has("split") else [-1, 1]


static func shape_of(v: Vehicle) -> Dictionary:
	return DoorShapes.SHAPES[VehicleFactory.preset_of(v.preset)["model"]]


## The door of `v` on that side, still shut. A car has one at a time.
static func on(v: Vehicle, which: int) -> CarDoor:
	if v.door != null:
		if v.door.side == which:
			v.door._falling = false
			return v.door
		v.door.remove()
	var d := CarDoor.new()
	d.name = "Door"
	d.vehicle = v
	d.side = which
	d.slides = which in VehicleFactory.preset_of(v.preset).get("sliding_doors", [])
	d.lifts = VehicleFactory.preset_of(v.preset).get("scissor_doors", false)
	d.most = room(v, which)
	d.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF      # moves with every picture, as the arms do that hold it
	v.door = d
	v.body_mesh.add_child(d)
	return d


func _ready() -> void:
	var model: String = VehicleFactory.preset_of(vehicle.preset)["model"]
	var body := vehicle.body_mesh
	var glass := body.get_node("Glass") as MeshInstance3D
	var parts := _meshes_of(model, side)
	hinge = _hinge_of(DoorShapes.SHAPES[model], side, lifts)
	folds = DoorShapes.SHAPES[model].get("folds", "")
	var materials := Look.open_car_materials(model)
	_wear(body, materials[0], 0.0)
	_wear(glass, materials[1], 0.0)
	_copy(self, parts[0], Vector3.ZERO)
	_leaf = _leaf_of(body, glass, parts[1], materials, hinge, 1.0 if folds.is_empty() else 2.0)
	if not folds.is_empty():
		_leaf2 = _leaf_of(body, glass, parts[1], materials, _hinge2(), 3.0)
	_open_to(openness)
	refresh_paint()


## A part of the door that turns about `at`: which one says door.gdshaderinc.
func _leaf_of(body: MeshInstance3D, glass: MeshInstance3D, inside: Mesh, materials: Array, at: Vector3, which: float) -> Node3D:
	var leaf := Node3D.new()
	leaf.position = at
	add_child(leaf)
	_wear(_copy(leaf, body.mesh, -at), materials[0], which)
	var pane := _copy(leaf, glass.mesh, -at)
	_wear(pane, materials[1], which)
	if glass.mesh.get_surface_count() > 1:
		pane.set_surface_override_material(1, materials[0])      # the tax sticker stays on the windscreen
	var lining := _copy(leaf, inside, -at)
	lining.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	if which > 1.0:
		_wear(lining, materials[0], which)
	return leaf


## Where the rear leaf of a bus is hinged: to the other leaf, or to the edge of the opening.
func _hinge2() -> Vector3:
	var shape := shape_of(vehicle)
	return Vector3(hinge.x, 0.0, shape["split"] if folds == "pair" else _box(shape).end.x)


func _copy(parent: Node3D, mesh: Mesh, at: Vector3) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.position = at
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visibility_range_end = VehicleFactory.MID_RANGE
	parent.add_child(mi)
	_skins.append(mi)
	return mi


func _wear(mi: MeshInstance3D, material: Material, only_door: float) -> void:
	mi.set_surface_override_material(0, material)
	mi.set_instance_shader_parameter("door", Vector2(side, only_door))


## The paint and the lamps of the car (Vehicle._show_look).
func refresh_paint() -> void:
	var look: Variant = vehicle.body_mesh.get_instance_shader_parameter("look")
	for mi in _skins:
		mi.set_instance_shader_parameter("look", look)


func _open_to(share: float) -> void:
	openness = clampf(share, 0.0, 1.0)
	if _leaf == null:
		return
	if folds.is_empty():
		_leaf.transform = _placed(openness)
		return
	var turn := openness * FOLD
	_leaf.transform = Transform3D(Basis(Vector3.UP, -side * turn), hinge)
	var at := _hinge2()
	if folds == "pair":
		# Its far edge stays in the opening.
		var first := at.z - hinge.z
		var second := _box(shape_of(vehicle)).end.x - at.z
		at = _leaf.transform * Vector3(0.0, 0.0, first)
		turn = asin(minf(first / second * sin(turn), 1.0))
	_leaf2.transform = Transform3D(Basis(Vector3.UP, side * turn), at)


func _placed(share: float) -> Transform3D:
	if slides:
		var out := smoothstep(0.0, 0.18, share) * OUT
		return Transform3D(Basis.IDENTITY, hinge + Vector3(side * out, 0.0, maxf(share - 0.08, 0.0) / 0.92 * _length() * 0.9))
	if lifts:
		return Transform3D(Basis(Vector3.RIGHT, -share * LIFT), hinge)
	return Transform3D(Basis(Vector3.UP, side * share * SWING), hinge)


func _length() -> float:
	var line: Array = shape_of(vehicle)["line"]
	var from := INF
	var to := -INF
	for i in range(0, line.size(), 2):
		from = minf(from, line[i])
		to = maxf(to, line[i])
	return to - from


## Lets go of the door: it falls shut by itself and is gone.
func swing_shut() -> void:
	_falling = true
	_speed = 0.0


func _process(delta: float) -> void:
	if not _falling:
		return
	var takes := SLAM if folds.is_empty() else HISS
	_speed += delta * 2.0 / (takes * takes)
	openness -= _speed * delta
	if openness <= 0.0:
		shut.emit()
		remove()


## Shuts it at once, without a sound.
func remove() -> void:
	if vehicle == null or vehicle.door != self:
		return
	vehicle.door = null
	for mi: MeshInstance3D in [vehicle.body_mesh, vehicle.body_mesh.get_node("Glass")]:
		mi.set_surface_override_material(0, null)
	hide()
	queue_free()


# --- Places on the door, in the frame of the car's body --------------------------------------------------------

## Where one pulls it from outside.
func handle() -> Vector3:
	if not folds.is_empty():
		return shut_handle(vehicle, side)      # a button beside it
	return _handle(vehicle, side, _placed(openness), hinge)


static func _handle(v: Vehicle, side_: int, at: Transform3D, hinge_: Vector3) -> Vector3:
	var shape := shape_of(v)
	var h: Array = shape["handle"]
	return at * (Vector3(-side_ * (sample(shape, "skin", h[0], h[1]) - 0.035), h[1], h[0]) - hinge_)


## The same while the door is shut.
static func shut_handle(v: Vehicle, side_: int) -> Vector3:
	return _handle(v, side_, Transform3D.IDENTITY, Vector3.ZERO)


## Where one pulls it shut from the seat.
func grip() -> Vector3:
	var shape := shape_of(vehicle)
	var box := _box(shape)
	var z := lerpf(box.position.x, box.end.x, 0.62) if not slides else box.position.x + 0.12
	var y: float = float(shape["belt"]) - 0.17
	return _placed(openness) * (Vector3(-side * (_card_at(shape, z, y) + 0.04), y, z) - hinge)


## Where one pushes it shut from outside: its edge, a little below the window.
func edge() -> Vector3:
	var shape := shape_of(vehicle)
	var box := _box(shape)
	var z := box.end.x - 0.06 if not slides else box.position.x + 0.06
	var y: float = float(shape["belt"]) + 0.02
	if lifts:
		z = box.end.x - 0.16      # the lower part of its rear edge is what one can reach
		y -= 0.25
	return _placed(openness) * (Vector3(-side * (sample(shape, "skin", z, y) - 0.01), y, z) - hinge)


## How far the door of `v` can open before it touches something (0 to 1).
static func room(v: Vehicle, side_: int) -> float:
	var shape := shape_of(v)
	if side_ in VehicleFactory.preset_of(v.preset).get("sliding_doors", []) or shape.has("split"):
		return 1.0
	var box := _box(shape)
	var from := _hinge_of(shape, side_)
	var body := v.body_mesh.global_transform
	var space := v.get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.new()
	q.collision_mask = Layers.WORLD | Layers.VEHICLES
	q.exclude = [v.get_rid()]
	const STEPS := 9
	if VehicleFactory.preset_of(v.preset).get("scissor_doors", false):
		from = _hinge_of(shape, side_, true)
		var far := Vector3(0.0, box.end.y - from.y, box.end.x - from.z)
		q.from = body * from
		for i in range(1, STEPS + 1):
			q.to = body * (from + Basis(Vector3.RIGHT, -LIFT * i / STEPS) * far)
			if not space.intersect_ray(q).is_empty():
				return float(i - 1) / STEPS
		return 1.0
	for i in range(1, STEPS + 1):
		var way := Basis(Vector3.UP, side_ * SWING * i / STEPS) * Vector3(0.0, 0.0, box.size.x + 0.04)
		for y: float in [0.5, 0.95]:
			q.from = body * Vector3(from.x, y, from.z)
			q.to = body * Vector3(from.x + way.x, y, from.z + way.z)
			if not space.intersect_ray(q).is_empty():
				return float(i - 1) / STEPS
	return 1.0


# --- Its shape -------------------------------------------------------------------------------------------------

## The box of the outline: x along the car (z), y up.
static func _box(shape: Dictionary) -> Rect2:
	var line: Array = shape["line"]
	var box := Rect2(line[0], line[1], 0.0, 0.0)
	for i in range(2, line.size(), 2):
		box = box.expand(Vector2(line[i], line[i + 1]))
	return box


## "skin" or "deep" at a point of the left door.
static func sample(shape: Dictionary, what: String, z: float, y: float) -> float:
	var box := _box(shape)
	var u := clampf((z - box.position.x) / box.size.x, 0.0, 1.0) * (GRID.x - 1)
	var w := clampf((y - box.position.y) / box.size.y, 0.0, 1.0) * (GRID.y - 1)
	var i := mini(int(u), GRID.x - 2)
	var k := mini(int(w), GRID.y - 2)
	var a: Array = shape[what]
	var n := k * GRID.x + i
	return lerpf(lerpf(a[n], a[n + 1], u - i), lerpf(a[n + GRID.x], a[n + GRID.x + 1], u - i), w - k)


## x of the riser behind the step of a bus. The side of the bus narrows towards its nose.
static func riser(shape: Dictionary) -> float:
	return maxf(shape["skin"][0], shape["skin"][GRID.x - 1]) + STEP_DEEP


## x of the lining at a point.
static func _card_at(shape: Dictionary, z: float, y: float) -> float:
	var t: Array = shape["card"]
	for i in range(0, t.size(), 9):
		var a := Vector3(t[i + 2], t[i + 1], t[i])
		var b := Vector3(t[i + 5], t[i + 4], t[i + 3])
		var c := Vector3(t[i + 8], t[i + 7], t[i + 6])
		var d := (b.y - c.y) * (a.x - c.x) + (c.x - b.x) * (a.y - c.y)
		if absf(d) < 1e-9:
			continue
		var u := ((b.y - c.y) * (z - c.x) + (c.x - b.x) * (y - c.y)) / d
		var v := ((c.y - a.y) * (z - c.x) + (a.x - c.x) * (y - c.y)) / d
		if u >= -1e-4 and v >= -1e-4 and u + v <= 1.0001:
			return u * a.z + v * b.z + (1.0 - u - v) * c.z
	return sample(shape, "skin", z, y) + sample(shape, "deep", z, y)


static func _hinge_of(shape: Dictionary, side_: int, lifts_ := false) -> Vector3:
	var line: Array = shape["line"]
	var z := INF
	var x := 0.0
	var y := 0.0
	for i in line.size() / 2:
		if line[i * 2] < z:
			z = line[i * 2]
			x = shape["edge"][i]
			y = line[i * 2 + 1]
	return Vector3(-side_ * (x + 0.03), y if lifts_ else 0.0, z + 0.01)


static func _meshes_of(model: String, side_: int) -> Array:
	var key := model + ("<" if side_ < 0 else ">")
	if not _meshes.has(key):
		var shape: Dictionary = DoorShapes.SHAPES[model]
		_meshes[key] = [_opening(shape, side_, model), _inside(shape, side_, model)]
	return _meshes[key]


## The edge of the opening, with its seal, and metal wherever one would look into the hollow body.
static func _opening(shape: Dictionary, side_: int, model: String) -> ArrayMesh:
	var b := Builder.new(side_)
	b.edge(shape, true)
	if shape.has("split"):
		b.well(shape)
	b.panel(shape, "bare", PAINT if VehicleFactory.preset_of(model)["seat"].y > 0.8 else CABIN, 0.45, 0.0, false)
	return b.mesh(Look.car_material(model))


## The edge of the door and its lining, with an arm rest, the winder of the window and the handle.
static func _inside(shape: Dictionary, side_: int, model: String) -> ArrayMesh:
	var b := Builder.new(side_)
	b.edge(shape, false)
	if shape.has("split"):
		b.panel(shape, "frame", PAINT, 0.6, -0.004, true)      # inside the volume that turns along (Look.open_car_materials)
		b.meeting(shape)
		return b.mesh(Look.car_material(model))
	b.panel(shape, "card", VehicleFactory.preset_of(model).get("lining", SEAT), 0.6, 0.004, true)
	b.panel(shape, "frame", PAINT, 0.6, 0.004, true)
	var box := _box(shape)
	var belt: float = shape["belt"]
	var at := func(share: float, down: float) -> Vector3:
		var z := lerpf(box.position.x, box.end.x, share)
		return Vector3(_card_at(shape, z, belt - down), belt - down, z)
	b.box(at.call(0.62, 0.20) + Vector3(0.025, 0.0, 0.0), Vector3(0.055, 0.045, box.size.x * 0.36), CABIN, 0.6)
	b.box(at.call(0.55, 0.02) + Vector3(0.0, 0.0, 0.0), Vector3(0.03, 0.03, box.size.x * 0.72), CABIN, 0.7)
	b.box(at.call(0.40, 0.10) + Vector3(0.018, 0.0, 0.0), Vector3(0.016, 0.022, 0.10), CHROME, 0.7)
	b.box(at.call(0.36, 0.27) + Vector3(0.022, 0.0, 0.0), Vector3(0.014, 0.11, 0.018), CHROME, 0.7)
	b.box(at.call(0.36, 0.32) + Vector3(0.040, 0.0, 0.0), Vector3(0.030, 0.022, 0.022), TRIM, 0.7)
	return b.mesh(Look.car_material(model))


## Collects faces for the left side of a car, or their mirror image for the right one.
class Builder:
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var uvs := PackedVector2Array()
	var flip: float

	func _init(side_: int) -> void:
		flip = -side_

	## A triangle that is seen from where `n` points.
	func triangle(a: Vector3, b: Vector3, c: Vector3, n: Vector3, part: int, sky: float) -> void:
		var m := Vector3(flip, 1.0, 1.0)
		a *= m
		b *= m
		c *= m
		n *= m
		if (c - a).cross(b - a).dot(n) < 0.0:
			var d := b
			b = c
			c = d
		for p: Vector3 in [a, b, c]:
			points.append(p)
			normals.append(n)
			colors.append(Color(sky, 0.0, 0.0))
			uvs.append(Vector2(part, 0.0))

	func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, part: int, sky: float) -> void:
		triangle(a, b, c, n, part, sky)
		triangle(a, c, d, n, part, sky)

	## Along the outline, from the skin as deep as the door is: of the opening, which looks inwards, or of the door.
	func edge(shape: Dictionary, opening: bool) -> void:
		var line: Array = shape["line"]
		var n := line.size() / 2
		var middle := CarDoor._box(shape).get_center()
		var turn := 0.0
		for i in n:
			var k := (i + 1) % n
			turn += line[i * 2] * line[k * 2 + 1] - line[k * 2] * line[i * 2 + 1]
		for i in n:
			var k := (i + 1) % n
			var a := Vector2(line[i * 2], line[i * 2 + 1])
			var b := Vector2(line[k * 2], line[k * 2 + 1])
			var across := Vector2(b.y - a.y, a.x - b.x).normalized() * signf(turn)      # out of the door
			if not opening:
				a -= across * 0.004
				b -= across * 0.004
			var way := Vector3(0.0, across.y, across.x) * (-1.0 if opening else 1.0)
			var xa: float = shape["edge"][i]
			var xb: float = shape["edge"][k]
			var da := CarDoor.sample(shape, "deep", a.x, a.y)
			var db := CarDoor.sample(shape, "deep", b.x, b.y)
			# Paint, then the seal, then paint again.
			var steps: Array = [[0.002, 0.45, PAINT], [0.45, 0.72, RUBBER], [0.72, 1.0, PAINT if opening else CABIN]]
			for s: Array in steps:
				quad(Vector3(xa + da * s[0], a.y, a.x), Vector3(xb + db * s[0], b.y, b.x), Vector3(xb + db * s[1], b.y, b.x), Vector3(xa + da * s[1], a.y, a.x),
					way, s[2], lerpf(0.75, 0.4, s[0]) if a.distance_to(middle) > 0.0 else 0.5)

	## The step behind the door of a bus.
	func well(shape: Dictionary) -> void:
		var box := CarDoor._box(shape)
		var front: float = shape["skin"][0] + shape["deep"][0]      # behind the door, at its front edge and at its rear one
		var rear: float = shape["skin"][CarDoor.GRID.x - 1] + shape["deep"][0]
		var far := CarDoor.riser(shape)
		var high: float = shape["floor"]
		var a := box.position.x
		var b := box.end.x
		quad(Vector3(front, box.position.y, a), Vector3(rear, box.position.y, b), Vector3(rear, CarDoor.STEP, b), Vector3(front, CarDoor.STEP, a), Vector3.LEFT, CHROME, 0.6)
		quad(Vector3(front, CarDoor.STEP, a), Vector3(rear, CarDoor.STEP, b), Vector3(far, CarDoor.STEP, b), Vector3(far, CarDoor.STEP, a), Vector3.UP, CABIN, 0.5)
		quad(Vector3(far, CarDoor.STEP, a), Vector3(far, CarDoor.STEP, b), Vector3(far, high, b), Vector3(far, high, a), Vector3.LEFT, CABIN, 0.4)
		for z: float in [a, b]:
			var from := front if z == a else rear
			var top := high
			if z == a and shape["folds"] == "pair":      # the leaves fold up before a partition, or one looks past them into the hollow nose
				z -= 0.012
				top = PARTITION
			quad(Vector3(from, CarDoor.STEP, z), Vector3(far, CarDoor.STEP, z), Vector3(far, top, z), Vector3(from, top, z), Vector3(0.0, 0.0, 1.0 if from == front else -1.0), CABIN, 0.35)

	## The edges of the leaves of a bus door where they meet.
	func meeting(shape: Dictionary) -> void:
		var box := CarDoor._box(shape)
		var z: float = shape["split"]
		for s: float in [-1.0, 1.0]:
			var at := z + s * 0.003
			for i in 8:
				var low := lerpf(box.position.y, box.end.y, i / 8.0)
				var high := lerpf(box.position.y, box.end.y, (i + 1) / 8.0)
				var a := CarDoor.sample(shape, "skin", at, low) + 0.002
				var b := CarDoor.sample(shape, "skin", at, high) + 0.002
				var da := CarDoor.sample(shape, "deep", at, low) - 0.006
				var db := CarDoor.sample(shape, "deep", at, high) - 0.006
				quad(Vector3(a, low, at), Vector3(b, high, at), Vector3(b + db, high, at), Vector3(a + da, low, at), Vector3(0.0, 0.0, -s), RUBBER, 0.5)

	## Triangles across the door, `off` further in than it reaches.
	func panel(shape: Dictionary, what: String, part: int, sky: float, off: float, inwards: bool) -> void:
		var t: Array = shape[what]
		var n := Vector3.RIGHT if inwards else Vector3.LEFT
		for i in range(0, t.size(), 9):
			var p: Array[Vector3] = []
			for k in range(i, i + 9, 3):
				p.append(Vector3(t[k] + off, t[k + 1], t[k + 2]))
			triangle(p[0], p[1], p[2], n, part, sky)

	func box(at: Vector3, size: Vector3, part: int, sky: float) -> void:
		var h := size * 0.5
		for axis in 3:
			for s: float in [-1.0, 1.0]:
				var n := Vector3.ZERO
				n[axis] = s
				var u := Vector3.ZERO
				var w := Vector3.ZERO
				u[(axis + 1) % 3] = h[(axis + 1) % 3]
				w[(axis + 2) % 3] = h[(axis + 2) % 3]
				var c := at + n * h[axis]
				quad(c - u - w, c + u - w, c + u + w, c - u + w, n, part, sky)

	func mesh(material: Material) -> ArrayMesh:
		var arrays: Array = []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = points
		arrays[Mesh.ARRAY_NORMAL] = normals
		arrays[Mesh.ARRAY_COLOR] = colors
		arrays[Mesh.ARRAY_TEX_UV] = uvs
		var out := ArrayMesh.new()
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		out.surface_set_material(0, material)
		return out
