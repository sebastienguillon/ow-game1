class_name BoardingAct
extends Node3D
## Somebody gets into a car by one of its front doors, or out of it.
##
## The act is a table of times: where the hips are and which way they face, when a foot leaves the ground and where it lands, what a
## hand holds, how far the door is open. Puppet works out the rest for every picture. The person hangs on the body of the car
## meanwhile, so the act fits a car that still rolls.
##
## Into a bus one climbs by the folding door at the front on the right, and walks to the wheel.
##
## Places are worked out as (o, y, z): o is how far out from the middle of the car on the side of the door, y above the road, z towards the rear.

signal seated            ## On the seat, with the door about to fall shut: the car may go.
signal outside           ## On their feet beside the car.
signal finished
signal opened            ## The latch gives way.
signal cleared           ## Out of the way of whoever is pulled out of the car.
signal shut              ## The door falls into the lock.

const HIP := 0.965       ## Height of the hips, standing.
const TIGHT := 0.17      ## From the head bone to the top of the hair.
const SLIDE := 0.75      ## How long it takes to move over to the other seat (s).
const OPEN := 0.80       ## Until this moment the person stands beside the open door, and may wait there (s).
const ROBBING := 0.34    ## It takes so much longer from further back (s).
const BOW := 0.28        ## How long it takes to duck under the roof, and to come up again (s).
const LEAN := 0.5        ## How long it takes to lie back in a very low car (s).

var person: Person
var vehicle: Vehicle
var side := -1
var door: CarDoor
var time := 0.0
var length := 2.0
var pace := 1.0
var wait_at := INF              ## Goes no further than this moment, until somebody else is out of the way.
var stand_by := OPEN            ## The moment to wait at, for a robber.
var partner: BoardingAct        ## Whoever is being pulled out of the car...
var _collar := Vector3.INF      ## ...and where they are held.
var is_seated := false
var is_outside := false

var _puppet: Puppet
var _entering := true
var _rough := false             ## A robbery, from either side.
var _outer := Puppet.LEFT
var _seat := Vector3.ZERO       ## In o, y, z.
var _recline := 0.0             ## How far one lies back in it (rad).
var _far_seat := Vector3.ZERO   ## The wheel, if the door is on the other side.
var _hips: Array = []           ## [time, Vector4(o, y, z, turn: 0 looks ahead, 1 at the car, -1 away from it)]
var _steps: Array = [[], []]    ## Per foot: [from, to, place, basis, lift]
var _holds: Array = []          ## [arm, what, taken from, held from, let go from, gone]
var _doors: Array = []          ## [time, how far open]
var _sits: Array = []           ## [time, 0 standing .. 1 sitting]
var _bow: Array = []            ## [time, how far the back is bent]
var _marks: Array = []          ## [time, name]
var _start_share := 0.0         ## Until when the first pose fades.
var _pose_seated := "drive"
var _up := Basis.IDENTITY       ## The car may stand on a slope, people stay upright.
var _roof := Vector2(0.6, 9.0)  ## The upper edge of the opening: o and y.
var _under := Vector2.INF       ## From when until when the head is below it.
var _sill := 0.3
var _hip_basis: Array[Basis] = []        ## Standing and sitting.
var _foot_basis: Array = []
var _foot_at: Array = []                 ## Of the sitting person, from the hips.
var _first_feet: Array = []
var _shin_low := 0.0


## `who` gets into `v` by the door on that side, wherever they stand now.
## If they are `robbing` the driver, they step further back first and may wait there (see `wait_at`).
static func enter(who: Person, v: Vehicle, side_: int, robbing := false) -> BoardingAct:
	return _make(who, v, side_, true, robbing)


## `who` gets out. `who` need not be in the tree yet. If they are thrown out, somebody else holds the door.
static func leave(who: Person, v: Vehicle, side_: int, thrown := false) -> BoardingAct:
	return _make(who, v, side_, false, thrown)


static func _make(who: Person, v: Vehicle, side_: int, entering: bool, rough: bool) -> BoardingAct:
	var act := BoardingAct.new()
	act.name = "Boarding"
	act.person = who
	act.vehicle = v
	act.side = side_
	act._entering = entering
	act._rough = rough
	act.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	var there := Transform3D.IDENTITY
	if who.is_inside_tree():
		there = v.body_mesh.global_transform.affine_inverse() * who.global_transform
	v.body_mesh.add_child(act)
	if who.get_parent() != null:
		who.get_parent().remove_child(who)
	act.add_child(who)
	who.transform = Transform3D.IDENTITY
	act._begin(there)
	return act


# --- Places ----------------------------------------------------------------------------------------------------

## From o, y, z to the frame of the skeleton.
func _at(o: float, y: float, z: float) -> Vector3:
	return Vector3(-side * o, y, -z)


static func _to_skeleton(p: Vector3) -> Vector3:
	return Vector3(-p.x, p.y, -p.z)


## Where to stand to open the door: o and z (see _at), and the height of the ground there is up to the caller.
static func stand_at(v: Vehicle, side_: int) -> Vector2:
	var h := CarDoor.shut_handle(v, side_)
	if CarDoor.shape_of(v).has("split"):
		return Vector2(absf(h.x) + 0.46, h.z + 0.05)
	if side_ in VehicleFactory.preset_of(v.preset).get("sliding_doors", []):
		return Vector2(absf(h.x) + 0.42, h.z + 0.24)
	return Vector2(absf(h.x) + 0.44, h.z + 0.16)


## Where one stands after getting out, in the frame of the car's body.
static func out_at(v: Vehicle, side_: int) -> Vector3:
	var seat: Vector3 = VehicleFactory.preset_of(v.preset)["seat"]
	var shape := CarDoor.shape_of(v)
	if shape.has("split"):
		return Vector3(side_ * (absf(CarDoor.shut_handle(v, side_).x) + 0.6), 0.0, CarDoor._box(shape).get_center().x)
	return Vector3(side_ * (absf(CarDoor.shut_handle(v, side_).x) + 0.46), 0.0, seat.z + 0.10)


## The ground at o and z, in the frame of the car.
func _ground(o: float, z: float) -> float:
	var body := vehicle.body_mesh.global_transform
	var q := PhysicsRayQueryParameters3D.create(body * Vector3(side * o, 1.1, z), body * Vector3(side * o, -0.9, z), Layers.WORLD)
	var hit := vehicle.get_world_3d().direct_space_state.intersect_ray(q)
	return (body.affine_inverse() * (hit["position"] as Vector3)).y if not hit.is_empty() else 0.0


func _begin(there: Transform3D) -> void:
	_puppet = person.hold_still()
	_outer = Puppet.LEFT if side < 0 else Puppet.RIGHT
	var body := vehicle.body_mesh.global_transform.basis.orthonormalized()
	var up := _to_skeleton(body.inverse() * Vector3.UP)
	_up = Basis(Quaternion(Vector3.UP, up)) if up.y < 0.9999 else Basis.IDENTITY
	# As the person came: in the frame of the car.
	var half := Basis(Vector3.UP, PI)
	var came := Transform3D(half) * there * Transform3D(half)
	var first := came * _puppet.place(_puppet.pelvis)
	for k in 2:
		_first_feet.append(came * _puppet.place(_puppet.legs[k].end))
	var first_yaw := there.basis.get_euler().y

	var preset := VehicleFactory.preset_of(vehicle.preset)
	var seat: Vector3 = preset["seat"]
	var shape := CarDoor.shape_of(vehicle)
	var bus := shape.has("split")
	var across := signf(seat.x) != side and not bus      # the door of the passenger
	_seat = Vector3(absf(seat.x), seat.y, seat.z) if not bus else Vector3(seat.x * side, seat.y, seat.z)
	_far_seat = Vector3(-absf(seat.x), seat.y, seat.z)
	_recline = preset.get("recline", 0.0)
	if across:
		_pose_seated = "sit"
	_measure()
	if not bus:
		_look_at_opening(shape)
	if not (_rough and not _entering):
		door = CarDoor.on(vehicle, side)
	if bus and _entering:
		_plan_in_bus(shape, first, first_yaw)
	elif bus:
		_plan_out_bus(shape)
	elif _entering:
		_plan_in(shape, first, first_yaw, across)
	else:
		_plan_out(shape, across)
	if not bus and _roof.y < 3.0:
		_find_roof()
	_show(0.0)


## Reads from the clips how the person stands and sits.
func _measure() -> void:
	for clip: String in ["idle", _pose_seated]:
		var h := _puppet.hips_of(clip)
		_hip_basis.append(h.basis)
		_puppet.mix(clip, clip, 0.0)
		_puppet.put_hips(h.origin, h.basis)
		var bases := []
		var places := []
		for k in 2:
			var f := _puppet.place(_puppet.legs[k].end)
			bases.append(f.basis)
			places.append(f.origin - h.origin)
		_foot_basis.append(bases)
		_foot_at.append(places)


## How far one gets up from the seat to move over to the other: the head stays below the roof of a low car.
func _rise() -> float:
	return clampf(_roof.y - _seat.y - 0.805, -0.005, 0.12)


func _look_at_opening(shape: Dictionary) -> void:
	var line: Array = shape["line"]
	_sill = INF
	var best := -INF
	var above := -INF      # the opening's edge right over the seat: in an open car that is the door, and its highest point the screen's pillar
	for i in line.size() / 2:
		var z: float = line[i * 2]
		var y: float = line[i * 2 + 1]
		_sill = minf(_sill, y)
		if y > best and absf(z - _seat.z) < 0.4:
			best = y
			_roof = Vector2(-float(shape["edge"][i]), y)
		var k := (i + 1) % (line.size() / 2)
		var z2: float = line[k * 2]
		if (z > _seat.z) != (z2 > _seat.z):
			above = maxf(above, lerpf(y, line[k * 2 + 1], (_seat.z - z) / (z2 - z)))
	if minf(best, above if above > -INF else best) < float(shape["belt"]) + 0.15:
		_roof.y = 9.0      # no roof


## When the head passes below the edge of the roof. That follows from the way of the hips alone: with the place of the bent head
## itself, everybody folded up at a stroke, because bending brings it further in, where it has to be lower still.
func _find_roof() -> void:
	const STEP := 0.03
	const WIDE := 0.13
	var ends: float = _sits[1][0] if _entering else _sits[1][0] + 0.1
	for i in int(ends / STEP):
		var h := _along(_hips, i * STEP)
		var ahead := sin(h.w * PI * 0.5)
		var a := h.x - 0.15 * ahead      # upright
		var b := h.x - 0.50 * ahead      # bent
		if minf(a, b) < _roof.x + WIDE and maxf(a, b) > _roof.x - WIDE:
			if _under.x == INF:
				_under = Vector2(i * STEP, i * STEP)
			_under.y = i * STEP
	if _under.x == INF:
		return
	# Not before they step in, and upright again on the seat.
	var starts: float = _sits[0][0] - 0.14 if _entering else _hips[0][0]
	_under.x = maxf(_under.x, starts + BOW)
	_under.y = clampf(_under.y, _under.x, maxf(ends - 0.1, _under.x))


# --- The two acts ----------------------------------------------------------------------------------------------

func _plan_in(shape: Dictionary, first: Transform3D, first_yaw: float, across: bool) -> void:
	var o_skin := absf(CarDoor.shut_handle(vehicle, side).x)
	var stand := stand_at(vehicle, side)
	var high := _seat.y > 0.8             # a van: one climbs in
	var step_z := _seat.z - 0.12
	var g := _ground(stand.x, stand.y)
	var g2 := _ground(o_skin + 0.18, step_z)
	var turn := first_yaw / (side * PI * 0.5)      # 1 looks at the car
	turn = 1.0 + wrapf(turn - 1.0, -2.0, 2.0)
	var from := Vector4(-side * first.origin.x, first.origin.y, -first.origin.z, turn)
	var back := 0.0 if door.slides else 0.16
	_hips = [
		[0.0, from],
		[0.24, Vector4(stand.x, g + HIP, stand.y, 0.95)],
		[0.56, Vector4(stand.x + 0.04, g + HIP - 0.01, stand.y + back, 0.85)],
		[0.98, Vector4(o_skin + 0.10, maxf(g2 + HIP - 0.13, _seat.y + 0.10), _seat.z + 0.06, 0.42)],
		[1.22, Vector4(lerpf(_seat.x, o_skin, 0.45), _seat.y + 0.13, _seat.z + 0.03, 0.20)],
		[1.42, Vector4(_seat.x, _seat.y, _seat.z, 0.0)]]
	var a := _outer
	var b := 1 - _outer
	_foot(a, 0.02, 0.20, stand.x, g, stand.y, -0.11, 0.9, 0.05)
	_foot(b, 0.10, 0.28, stand.x, g, stand.y, 0.11, 0.9, 0.05)
	_foot(a, 0.56, 0.86, o_skin + 0.20, g2, step_z, 0.0, 0.45, 0.09)
	_foot_in(b, 0.78, 1.16)
	_foot_in(a, 1.10 if high else 1.24, 1.52)
	_doors = [[0.24, 0.0], [0.36, 0.12], [0.78, 1.0], [1.42, 1.0], [1.88, 0.0]]
	_holds = [
		[a, "handle", 0.06, 0.24, 0.52, 0.72],
		[a, "grip", 1.36, 1.56, 1.86, 2.04]]
	_sits = [[0.60, 0.0], [1.40, 1.0]]
	_bow = [[0.10, 0.0], [0.28, 0.12], [0.60, 0.08], [1.05, 0.55 if not high else 0.3], [1.42, 0.0]]
	_marks = [[0.25, "opened"], [1.50, "seated"], [1.86, "shut"]]
	_start_share = 0.22
	length = 2.06
	if _rough:
		_rob(stand, g)
	if across:
		_marks = [[0.25, "opened"], [1.86, "shut"], [1.90 + SLIDE * 0.75, "seated"]]
		_hips.append_array([[1.80, _hips[-1][1]], [1.80 + SLIDE * 0.5, Vector4(0.0, _seat.y + _rise(), _seat.z - 0.02, 0.0)],
			[1.80 + SLIDE, Vector4(_far_seat.x, _seat.y, _seat.z, 0.0)]])
		_slide_foot(b, 1.84, 1.84 + SLIDE * 0.55)
		_slide_foot(a, 1.84 + SLIDE * 0.4, 1.84 + SLIDE)
		length = 2.02 + SLIDE


func _plan_out(shape: Dictionary, across: bool) -> void:
	var o_skin := absf(CarDoor.shut_handle(vehicle, side).x)
	var stand := stand_at(vehicle, side)
	var step_z := _seat.z - 0.14
	var off := SLIDE if across else 0.0
	var g := _ground(o_skin + 0.24, step_z)
	var g2 := _ground(o_skin + 0.45, _seat.z + 0.05)
	var g3 := _ground(stand.x + 0.1, stand.y + 0.16)
	_hips = []
	if across:
		_hips = [[0.0, Vector4(_far_seat.x, _seat.y, _seat.z, 0.0)], [SLIDE * 0.5, Vector4(0.0, _seat.y + _rise(), _seat.z - 0.02, 0.0)]]
	_hips.append_array([
		[off, Vector4(_seat.x, _seat.y, _seat.z, 0.0)],
		[off + 0.24, Vector4(_seat.x + 0.02, _seat.y + 0.01, _seat.z, -0.12)],
		[off + 0.56, Vector4(lerpf(_seat.x, o_skin, 0.5), _seat.y + 0.14, _seat.z, -0.42)],
		[off + 0.84, Vector4(o_skin + 0.12, maxf(g + HIP - 0.12, _seat.y + 0.05), _seat.z, -0.55)],
		[off + 1.10, Vector4(o_skin + 0.46, g2 + HIP, _seat.z + 0.10, -0.40)],
		[off + 1.42, Vector4(stand.x + 0.14, g3 + HIP, stand.y + 0.20, 0.35)],
		[off + 1.80, Vector4(stand.x + 0.10, g3 + HIP, stand.y + 0.18, 0.55)]])
	var a := _outer
	var b := 1 - _outer
	for k in 2:
		_steps[k].append([-1.0, 0.0, _seated_foot(k, _far_seat if across else _seat), _foot_basis[1][k], 0.0])
	if across:
		_steps[a].append([0.02, SLIDE * 0.55, _seated_foot(a, _seat), _foot_basis[1][a], 0.06])
		_steps[b].append([SLIDE * 0.4, SLIDE, _seated_foot(b, _seat), _foot_basis[1][b], 0.06])
	_foot(a, off + 0.24, off + 0.56, o_skin + 0.24, g, step_z, 0.0, -0.35, 0.0, true)
	_foot(b, off + 0.66, off + 1.02, o_skin + 0.46, g2, _seat.z + 0.05, 0.0, -0.4, 0.0, true)
	_foot(a, off + 1.02, off + 1.24, stand.x + 0.14, g3, stand.y + 0.20, -0.12, 0.2, 0.07)
	_foot(b, off + 1.18, off + 1.42, stand.x + 0.14, g3, stand.y + 0.20, 0.12, 0.5, 0.07)
	_doors = [[off + 0.10, 0.0], [off + 0.50, 1.0], [off + 1.24, 1.0], [off + 1.68, 0.0]]
	_holds = [
		[a, "grip", off, off + 0.12, off + 0.38, off + 0.60],
		[a, "edge", off + 1.08, off + 1.32, off + 1.66, off + 1.80]]
	_sits = [[off + 0.30, 1.0], [off + 1.05, 0.0]]
	_bow = [[off + 0.10, 0.0], [off + 0.50, 0.5], [off + 0.78, 0.45], [off + 1.10, 0.0]]
	_marks = [[off + 0.10, "opened"], [off + 1.08, "outside"], [off + 1.67, "shut"]]
	length = off + 1.82
	if _rough:
		_doors = []
		_holds = []
		_marks = [[off + 1.08, "outside"]]


## The button beside the door, up the step, past the engine or the desk, and down on the seat.
func _plan_in_bus(shape: Dictionary, first: Transform3D, first_yaw: float) -> void:
	var skin := absf(CarDoor.shut_handle(vehicle, side).x)
	var stand := stand_at(vehicle, side)
	var z := CarDoor._box(shape).get_center().x
	var zs := _seat.z
	var f: float = shape["floor"]
	var s := CarDoor.STEP
	var g := _ground(stand.x, stand.y)
	var g2 := _ground(skin + 0.3, z)
	var turn := 1.0 + wrapf(first_yaw / (side * PI * 0.5) - 1.0, -2.0, 2.0)
	var a := _outer
	var b := 1 - _outer
	_hips = [
		[0.0, Vector4(-side * first.origin.x, first.origin.y, -first.origin.z, turn)],
		[0.24, Vector4(stand.x, g + HIP, stand.y, 0.95)]]
	_foot(a, 0.02, 0.18, stand.x, g, stand.y, -0.11, 0.9, 0.05)
	_foot(b, 0.08, 0.24, stand.x, g, stand.y, 0.11, 0.9, 0.05)
	var t := 0.40
	_marks = [[0.30, "opened"]]
	if _rough:      # aside, until the driver is out
		t = 0.66
		stand_by = 0.62
		var back := Vector4(stand.x + 0.30, g + HIP, stand.y - 0.45, 0.72)
		_hips.append_array([[0.56, back], [0.64, back]])
		_foot(a, 0.28, 0.44, back.x, g, back.z, -0.11, 0.7, 0.05)
		_foot(b, 0.40, 0.56, back.x, g, back.z, 0.11, 0.7, 0.05)
		_marks.append([0.34, "cleared"])
	_hips.append_array([
		[t + 0.25, Vector4(skin + 0.42, g2 + HIP - 0.02, z, 1.0)],
		[t + 0.62, Vector4(skin - 0.02, s + HIP - 0.06, z, 1.0)],
		[t + 0.98, Vector4(skin - 0.46, f + HIP - 0.05, z + 0.06, 1.05)],
		[t + 1.40, Vector4(0.28, f + HIP, zs + 0.10, 1.15)],
		[t + 1.75, Vector4(-0.05, f + HIP - 0.02, zs + 0.12, 0.9)],
		[t + 2.10, Vector4(-0.34, _seat.y + 0.24, zs + 0.04, 0.45)],
		[t + 2.45, Vector4(_seat.x, _seat.y, zs, 0.0)]])
	_foot(a, t, t + 0.24, skin + 0.30, g2, z, 0.1, 1.0, 0.07)
	_foot(b, t + 0.20, t + 0.50, skin - 0.14, s, z, 0.1, 1.0, 0.14)
	_foot(a, t + 0.46, t + 0.80, skin - 0.52, f, z + 0.02, 0.1, 1.0, 0.16)
	_foot(b, t + 0.76, t + 1.08, skin - 0.80, f, z + 0.12, 0.1, 1.1, 0.07)
	_foot(a, t + 1.04, t + 1.36, 0.15, f, zs + 0.08, 0.1, 1.1, 0.07)
	_foot(b, t + 1.32, t + 1.62, -0.10, f, zs + 0.10, 0.1, 0.9, 0.07)
	_foot_in(a, t + 1.62, t + 2.0)
	_foot_in(b, t + 1.90, t + 2.35)
	_doors = [[0.30, 0.0], [0.85, 1.0], [t + 2.0, 1.0], [t + 2.5, 0.0]]
	_holds = [[a, "handle", 0.06, 0.24, 0.32, 0.48]]
	_sits = [[t + 1.70, 0.0], [t + 2.40, 1.0]]
	_bow = [[t + 0.30, 0.0], [t + 0.60, 0.2], [t + 1.0, 0.05], [t + 1.75, 0.05], [t + 2.10, 0.4], [t + 2.45, 0.0]]
	_marks.append_array([[t + 2.45, "seated"], [t + 2.49, "shut"]])
	_start_share = 0.22
	length = t + 2.55


## The same way back. The door stays open: whoever drives no longer reaches it, so it shuts by itself.
func _plan_out_bus(shape: Dictionary) -> void:
	var skin := absf(CarDoor.shut_handle(vehicle, side).x)
	var z := CarDoor._box(shape).get_center().x
	var zs := _seat.z
	var f: float = shape["floor"]
	var s := CarDoor.STEP
	var g := _ground(skin + 0.45, z)
	var a := _outer
	var b := 1 - _outer
	_hips = [
		[0.0, Vector4(_seat.x, _seat.y, zs, 0.0)],
		[0.30, Vector4(-0.36, _seat.y + 0.22, zs + 0.04, -0.25)],
		[0.65, Vector4(-0.05, f + HIP - 0.03, zs + 0.12, -0.7)],
		[1.00, Vector4(0.30, f + HIP, zs + 0.08, -1.0)],
		[1.38, Vector4(skin - 0.46, f + HIP - 0.03, z + 0.04, -1.0)],
		[1.72, Vector4(skin - 0.04, s + HIP - 0.08, z, -1.0)],
		[2.05, Vector4(skin + 0.42, g + HIP - 0.02, z, -1.0)],
		[2.35, Vector4(skin + 0.72, g + HIP, z, -1.0)]]
	for k in 2:
		_steps[k].append([-1.0, 0.0, _seated_foot(k, _seat), _foot_basis[1][k], 0.0])
	_foot(a, 0.08, 0.42, -0.02, f, zs + 0.10, 0.1, -0.6, 0.10)
	_foot(b, 0.34, 0.66, 0.22, f, zs + 0.10, 0.1, -0.9, 0.10)
	_foot(a, 0.64, 0.98, 0.50, f, z + 0.10, 0.1, -1.0, 0.07)
	_foot(b, 0.95, 1.28, skin - 0.44, f, z, 0.1, -1.0, 0.07)
	_foot(a, 1.25, 1.58, skin - 0.14, s, z, 0.1, -1.0, 0.10)
	_foot(b, 1.54, 1.90, skin + 0.30, g, z, 0.1, -1.0, 0.12)
	_foot(a, 1.86, 2.14, skin + 0.72, g, z, 0.1, -1.0, 0.07)
	_foot(b, 2.10, 2.34, skin + 0.72, g, z, 0.1, -1.0, 0.07)
	_doors = [[0.10, 0.0], [0.65, 1.0]]
	_sits = [[0.10, 1.0], [0.62, 0.0]]
	_bow = [[0.0, 0.0], [0.30, 0.4], [0.65, 0.05], [1.45, 0.05], [1.70, 0.2], [2.0, 0.0]]
	_marks = [[0.10, "opened"], [2.06, "outside"]]
	length = 2.36
	if _rough:
		_marks = [[2.06, "outside"]]


## Changes the way in for somebody who pulls out the driver: a step back from the open door, an arm that reaches for the collar, and
## then everything else a little later.
func _rob(stand: Vector2, g: float) -> void:
	var back := Vector4(stand.x + 0.22, g + HIP - 0.02, stand.y + 0.52, 0.72)
	for table: Array in [_hips, _doors, _sits, _bow, _marks]:
		for row: Array in table:
			if row[0] >= 0.56 and not (table == _doors and row[0] < 0.9):
				row[0] += ROBBING
	for k in 2:
		for s: Array in _steps[k]:
			if s[0] >= 0.5:
				s[0] += ROBBING
				s[1] += ROBBING
	for i in range(2, 6):
		_holds[1][i] += ROBBING
	_hips[2] = [0.54, back]
	_hips.insert(3, [OPEN + 0.04, back])
	_foot(_outer, 0.32, 0.48, back.x, g, back.z, -0.11, 0.7, 0.05)
	_foot(1 - _outer, 0.42, 0.58, back.x, g, back.z, 0.11, 0.7, 0.05)
	for k in 2:
		_steps[k].sort_custom(func(p: Array, q: Array) -> bool: return p[0] < q[0])
	_holds.append([_outer, "collar", 0.60, 0.78, OPEN + 0.02, OPEN + 0.3])
	_marks.append([0.60, "cleared"])
	length += ROBBING


## A step to o, z on the ground at height `g`: `beside` that place as the person stands there, turned by `turn` (1 looks at the car).
func _foot(k: int, from: float, to: float, o: float, g: float, z: float, beside: float, turn: float, lift: float, over_sill := false) -> void:
	var yaw := turn * side * PI * 0.5
	var across := Basis(Vector3.UP, yaw) * Vector3(0.115 if k == Puppet.LEFT else -0.115, 0.0, 0.0) if beside != 0.0 else Vector3.ZERO
	var ankle: float = HIP + (_foot_at[0][k] as Vector3).y
	var up := lift
	if over_sill:
		var inside := _seated_foot(k, _seat).y
		up = maxf(maxf(_sill, inside - 0.09) + 0.16 - (g + ankle + inside) * 0.5, 0.05)
	_steps[k].append([from, to, _at(o, g + ankle, z) + across, _up * Basis(Vector3.UP, yaw) * (_foot_basis[0][k] as Basis), up])


func _seated_foot(k: int, seat: Vector3) -> Vector3:
	var p := _at(seat.x, seat.y, seat.z) + (_foot_at[1][k] as Vector3)
	p.y = maxf(p.y, _sill + 0.05) if _seat.y < 0.8 else p.y
	return p


func _foot_in(k: int, from: float, to: float) -> void:
	var p := _seated_foot(k, _seat)
	var last: Vector3 = _steps[k][-1][2]
	var over := maxf(_sill, p.y - 0.09)      # in a van the floor behind the sill is higher
	_steps[k].append([from, to, p, _foot_basis[1][k], maxf(over + 0.18 - (p.y + last.y) * 0.5, 0.06)])


func _slide_foot(k: int, from: float, to: float) -> void:
	_steps[k].append([from, to, _seated_foot(k, _far_seat), _foot_basis[1][k], 0.06])


# --- Playing it ------------------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	var before := time
	time = minf(time + delta * pace, minf(length, maxf(wait_at, time)))
	_show(time)
	for m: Array in _marks:
		if before < m[0] and time >= m[0]:
			if m[1] == "seated":
				is_seated = true
			elif m[1] == "outside":
				is_outside = true
			emit_signal(m[1])
	if time >= length:
		set_process(false)
		finished.emit()


static func _ease(from: float, to: float, t: float) -> float:
	return smoothstep(from, to, t)


## Between the moments of a table, without a jolt.
static func _level(table: Array, t: float) -> float:
	if t <= table[0][0]:
		return table[0][1]
	for i in range(1, table.size()):
		if t < table[i][0]:
			return lerpf(table[i - 1][1], table[i][1], smoothstep(table[i - 1][0], table[i][0], t))
	return table[-1][1]


## A smooth way through the places of a table.
static func _along(table: Array, t: float) -> Vector4:
	var n := table.size()
	if t <= table[0][0]:
		return table[0][1]
	if t >= table[n - 1][0]:
		return table[n - 1][1]
	var i := 0
	while t >= table[i + 1][0]:
		i += 1
	var dt: float = table[i + 1][0] - table[i][0]
	var a := _slope(table, i) * dt
	var b := _slope(table, i + 1) * dt
	var p: Vector4 = table[i][1]
	var q: Vector4 = table[i + 1][1]
	var u: float = (t - table[i][0]) / dt
	var u2 := u * u
	var u3 := u2 * u
	return p * (2.0 * u3 - 3.0 * u2 + 1.0) + a * (u3 - 2.0 * u2 + u) + q * (3.0 * u2 - 2.0 * u3) + b * (u3 - u2)


static func _slope(table: Array, i: int) -> Vector4:
	if i == 0 or i == table.size() - 1:
		return Vector4.ZERO
	var before: Vector4 = (table[i][1] - table[i - 1][1]) / (table[i][0] - table[i - 1][0])
	var after: Vector4 = (table[i + 1][1] - table[i][1]) / (table[i + 1][0] - table[i][0])
	var out := (before + after) * 0.5
	for k in 4:
		if before[k] * after[k] <= 0.0:
			out[k] = 0.0      # a turning point: never beyond it
		else:
			out[k] = signf(out[k]) * minf(absf(out[k]), 3.0 * minf(absf(before[k]), absf(after[k])))
	return out


func _show(t: float) -> void:
	if door != null and is_instance_valid(door) and vehicle.door == door:
		var share := _level(_doors, t)
		if t > (_doors[-2][0] as float):
			var u := clampf((t - _doors[-2][0]) / (_doors[-1][0] - _doors[-2][0]), 0.0, 1.0)
			share = lerpf(_doors[-2][1], _doors[-1][1], u * u)      # it falls into the lock
		door.openness = share * door.most
	var sit := _level(_sits, t)
	var seated_clip := _pose_seated
	var seated_hips := _hip_basis[1]
	if _pose_seated == "sit" and (t > 1.8 if _entering else t < SLIDE):
		var over := _ease(1.8, 1.8 + SLIDE, t) if _entering else 1.0 - _ease(0.0, SLIDE, t)
		_puppet.mix("sit", "drive", over)
		seated_hips = seated_hips.slerp(_puppet.hips_of("drive").basis, over)      # or they snap into the driver's posture at the end
	else:
		_puppet.mix("idle", seated_clip, sit, 1.0 - _ease(0.0, _start_share, t) if _start_share > 0.0 else 0.0)
	var h := _along(_hips, t)
	var yaw := h.w * side * PI * 0.5
	var facing := Basis(Vector3.UP, yaw)
	var upright := Basis.IDENTITY.slerp(_up, 1.0 - sit)
	_puppet.put_hips(_at(h.x, h.y, h.z), upright * facing * _hip_basis[0].slerp(seated_hips, sit))
	var ahead := facing * Vector3(0.0, 0.0, 1.0)
	var right := facing * Vector3(1.0, 0.0, 0.0)
	_puppet.bend(right, _level(_bow, t))
	_duck(right, t)
	_lie_back(right, _recline * sit * _leaning(t), t)
	for k in 2:
		var f := _foot_now(k, t)
		# Where the sill is higher than the seat, the knees of whoever turns to the door must point up, or one of them goes through the sill.
		var up := 0.35 + 3.0 * maxf(f.origin.y - h.y + 0.1, 0.0)
		_puppet.reach(_puppet.legs[k], f.origin, ahead + Vector3.UP * up + right * (0.12 if k == Puppet.LEFT else -0.12))
		_puppet.turn(_puppet.legs[k].end, f.basis)
	for hold: Array in _holds:
		var share := _ease(hold[2], hold[3], t) * (1.0 - _ease(hold[4], hold[5], t))
		if share > 0.0:
			_hold(hold[0], hold[1], share, right, ahead)


## In a car so low that one lies in it: how far they lean back already. Only once the head is through the opening: bent forward from there, it first
## rises, so that `_duck` found one pose or the other, and the head jumped by half a metre.
func _leaning(t: float) -> float:
	if _under.x == INF:
		return 1.0
	return _ease(_under.y, _under.y + LEAN, t) if _entering else 1.0 - _ease(maxf(_under.x - LEAN, 0.0), _under.x, t)


## Between bent forward and lying back they sit upright for a moment, and the hair came through the roof: they sink into the seat by as much.
func _lie_back(right: Vector3, angle: float, t: float) -> void:
	_puppet.lie_back(right, angle)
	if _recline == 0.0 or _under.x == INF or (t < _under.y if _entering else t > _under.x):
		return
	var over := _top() - _roof.y + 0.03
	if over > 0.0:
		var hips := _puppet.place(_puppet.pelvis)
		_puppet.put_hips(hips.origin + Vector3.DOWN * over, hips.basis.orthonormalized())


## The top of the hair, or the back of a head that looks at the ground.
func _top() -> float:
	var at := _puppet.place(_puppet.head)
	return maxf(at.origin.y + at.basis.y.normalized().y * TIGHT, at.origin.y + 0.10)


## Bends the back further, so that the head fits under the roof on the way through the opening.
func _duck(right: Vector3, t: float) -> void:
	if t <= _under.x - BOW or t >= _under.y + BOW:
		return
	var top := _top()
	var low := (top - _roof.y + 0.03) * _ease(_under.x - BOW, _under.x, t) * (1.0 - _ease(_under.y, _under.y + BOW, t))
	if low <= 0.0:
		return
	var goal := top - low
	var bent := 0.0
	var lever := 0.42      # how much lower the head gets per radian
	for i in 6:
		var more := clampf((top - goal) / lever, -bent, 0.5)
		if absf(more) < 0.002:
			return
		_puppet.bend(right, more, 0.7)
		bent += more
		var now := _top()
		lever = clampf((top - now) / more, 0.15, 0.8)
		top = now


func _foot_now(k: int, t: float) -> Transform3D:
	var at: Transform3D = _first_feet[k] if _entering else Transform3D(_steps[k][0][3], _steps[k][0][2])
	for s: Array in _steps[k]:
		if t <= s[0]:
			break
		var u := smoothstep(s[0], s[1], t)
		var p: Vector3 = at.origin.lerp(s[2], u) + Vector3.UP * s[4] * sin(PI * minf((t - s[0]) / (s[1] - s[0]), 1.0))
		at = Transform3D(at.basis.orthonormalized().slerp(s[3], u), p)
	return at


func _hold(k: int, what: String, share: float, right: Vector3, ahead: Vector3) -> void:
	var to := Vector3.ZERO
	match what:
		"handle":
			to = _to_skeleton(door.handle())
		"grip":
			to = _to_skeleton(door.grip())
		"edge":
			to = _to_skeleton(door.edge())
		"collar":
			# Once they run off, the hand sinks from where it was.
			if is_instance_valid(partner) and partner.is_processing():
				_collar = partner._puppet.place(partner._puppet.arms[partner._outer].root).origin
			if not _collar.is_finite():
				return
			to = _collar
	var arm := _puppet.arms[k]
	var shoulder := _puppet.place(arm.root).origin
	to -= (to - shoulder).normalized() * 0.09      # the wrist stays behind the fingers
	_puppet.reach(arm, to, Vector3.DOWN - ahead * 0.4 + right * (0.5 if k == Puppet.LEFT else -0.5), share)


## Where the person is, for the camera and for whoever takes over: on the ground below the hips.
func feet() -> Transform3D:
	var h := _along(_hips, time)
	var body := vehicle.body_mesh.global_transform
	var at := body * Vector3(side * h.x, 0.0, h.z)
	var way := body.basis * (Basis(Vector3.UP, h.w * side * PI * 0.5) * Vector3.FORWARD)
	way.y = 0.0
	return Transform3D(Basis.looking_at(way.normalized()), at)


## The same place on the ground that is really there, such as a gutter or a sidewalk.
func standing() -> Transform3D:
	var h := _along(_hips, time)
	var at := feet()
	at.origin = vehicle.body_mesh.global_transform * Vector3(side * h.x, _ground(h.x, h.z), h.z)
	return at


## Gives the person back. Whoever calls this puts them somewhere.
func release() -> Person:
	set_process(false)
	# Back to their clips while they are still in the tree: a skeleton outside doesn't notice that its bones move. For one picture the
	# hips were still where the act had them, and the person flashed up more than a metre from where they stood.
	person.let_go()
	_puppet.skel.force_update_all_bone_transforms()
	remove_child(person)
	queue_free()
	return person
