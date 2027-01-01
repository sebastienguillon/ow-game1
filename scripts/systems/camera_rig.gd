class_name CameraRig
extends Node3D
## Third-person camera. On foot it orbits the player (mouse / right stick).
## In a vehicle it keeps the view you chose, seen from the car: it turns with the car, with a little
## lag, and in the air it tilts with its nose. Getting in and center() put it behind the car; with Settings.auto_center it also goes back
## there when you stop looking around. How far behind it stays is the player's choice too
## (Settings.camera_distance, one key goes through them). The field of view widens with speed.

const DEFAULT_PITCH := -0.2
const PATIENCE := 1.5            ## Seconds without looking around before auto-center sets in.
const DISTANCES: Array[float] = [4.6, 6.8, 10.0]      ## Near, medium, far: from the middle of a car that stands still (m).
const BEYOND: Array[float] = [0.0, 1.4, 4.6]          ## A large vehicle is seen from at least this much further than whole() (m).
const STRETCH := 0.32            ## At full speed the camera is this much further away.
const SHOULDER := 0.45           ## On foot it looks past the player's right shoulder (m),
const CLEAR := 0.3               ## with so much room to the wall beside them. More than the ball at the arm has (0.25), less than the player (0.32).
const LENS := 0.12               ## So close it gets to a wall at the end of its arm, where the ball didn't stop it.
const IN_HEAD := 0.55            ## Closer than this it would look at the inside of the player's head.

var target: Node3D
var vehicle_mode := false
var yaw := 0.0
var pitch := DEFAULT_PITCH
var mouse_sensitivity := 0.0025
var distance_override := 0.0     ## > 0 forces a distance (screenshots).
var fixed := PackedFloat64Array()      ## See fix().
var camera: Camera3D
var arm: SpringArm3D
var _heading := 0.0              ## The car's direction, followed smoothly.
var _side := 0.0                 ## The view the player wants in a car: angle from behind it...
var _tilt := DEFAULT_PITCH       ## ...and pitch. The camera eases there.
var _nose := 0.0                 ## How far a flying car points up, followed smoothly: the view tilts with it.
var _idle := 0.0                 ## Seconds since the player last looked around.
var _dist := 4.5
var _pivot := Vector3.ZERO
var _head := Vector3.ZERO        ## Of the player, where it really is: _pivot follows it.
var _aside := 1.0                ## How much of the way to its place beside the head there is room for.
var _ball: PhysicsShapeQueryParameters3D
var _ray: PhysicsRayQueryParameters3D
var _hidden: Person              ## Whose body is not drawn, because the camera stands in it.
var _moving_over := 0.0          ## 1 when it has just turned to another target, 0 when it is there.
var beside: TrainRide            ## Knows the trains near the player. Null where there are none.
var _ride: TrainRide             ## Whoever rides a train is seen from inside it, see _in_train.
var _spot := Vector3.ZERO        ## The point it turns around, in the axes of the car,
var _car_yaw := 0.0              ## and which way that looks.
var _changed := 0
var _shows := -1                 ## The view that is on: what the player chose, or another one in a tunnel.


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	arm = SpringArm3D.new()
	arm.collision_mask = Layers.WORLD
	arm.margin = 0.3
	var sphere := SphereShape3D.new()
	sphere.radius = 0.25
	arm.shape = sphere
	add_child(arm)
	_ball = PhysicsShapeQueryParameters3D.new()
	_ball.shape = SphereShape3D.new()
	(_ball.shape as SphereShape3D).radius = CLEAR
	_ball.collision_mask = Layers.WORLD
	_ray = PhysicsRayQueryParameters3D.new()
	_ray.collision_mask = Layers.WORLD
	camera = Camera3D.new()
	camera.fov = 70.0
	camera.near = 0.1
	camera.far = 2500.0
	arm.add_child(camera)
	camera.current = true


## Turns to somebody or something else: at once, or `gently` from where it is.
func follow(t: Node3D, is_vehicle: bool, gently := false) -> void:
	target = t
	vehicle_mode = is_vehicle
	_moving_over = 1.0 if gently else 0.0
	if not gently:
		_pivot = t.global_position
	_heading = _heading_of(t.global_basis)
	_side = 0.0
	if not is_vehicle:
		pitch = clampf(pitch, -1.35, 0.5)
		_nose = 0.0


## The player has got into a train, and out of it.
func go_aboard(ride: TrainRide) -> void:
	_ride = ride
	_spot = ride.frame.affine_inverse() * _pivot
	_car_yaw = _heading_of(ride.frame.basis)
	_changed = ride.changed
	_shows = ride.view
	_moving_over = 1.0


func go_ashore() -> void:
	_ride = null
	_pivot = global_position
	_moving_over = 0.7
	arm.collision_mask = Layers.WORLD
	target.visual.visible = true


## Goes back behind the car.
func center() -> void:
	_side = 0.0
	_tilt = DEFAULT_PITCH


## How far above the car's origin the point lies that the camera turns around.
static func lift_of(v: Vehicle) -> float:
	return maxf(1.7, v.half_extents.y * 2.0 + 0.26)


## From here the car is just in view as a whole, down to its rear bumper, with the view at DEFAULT_PITCH.
static func whole(v: Vehicle) -> float:
	return v.furthest() * 1.26 + (lift_of(v) + v.ride_height) * 1.2 - 0.17


## The camera's distance from a car that stands still, for one of the DISTANCES.
static func distance_to(v: Vehicle, which: int) -> float:
	return maxf(DISTANCES[which], whole(v) + BEYOND[which])


static func _heading_of(b: Basis) -> float:
	return atan2(b.z.x, b.z.z)


## The player looks around. This moves the camera and the view it goes to alike, so that it stays there.
func _look(turn: float, tilt: float) -> void:
	yaw += turn
	pitch = clampf(pitch + tilt, _nose - 1.35, _nose + 0.5)
	if vehicle_mode:
		_side = wrapf(_side + turn, -PI, PI)
		_tilt = clampf(_tilt + tilt, -1.35, 0.5)
	_idle = 0.0


func _unhandled_input(event: InputEvent) -> void:
	var mm := event as InputEventMouseMotion
	if mm != null and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		# screen_relative: the UI's scale must not change the speed of the camera.
		_look(-mm.screen_relative.x * mouse_sensitivity, -mm.screen_relative.y * mouse_sensitivity)
	elif event.is_action_pressed("center_camera") and vehicle_mode:
		center()
	elif event.is_action_pressed("camera_distance") and vehicle_mode:
		Settings.camera_distance = (Settings.camera_distance + 1) % DISTANCES.size()
		Settings.save()
	elif event.is_action_pressed("camera_distance") and _ride != null:
		_ride.view = (_ride.view + 1) % 3


func _process(delta: float) -> void:
	if not fixed.is_empty():
		_stay()
		return
	if target == null or not is_instance_valid(target) or not target.is_inside_tree():
		return
	var look := Input.get_vector("look_left", "look_right", "look_up", "look_down")
	if look.length() > 0.1:
		_look(-look.x * 2.6 * delta, -look.y * 1.8 * delta)
	if _ride != null:
		_hide(null)
		_in_train(delta)
		return
	var t := target.get_global_transform_interpolated()
	_moving_over = move_toward(_moving_over, 0.0, delta / 0.9)
	var desired_dist := 4.3
	var fov := 70.0
	if vehicle_mode:
		var v := target as Vehicle
		var speed := v.linear_velocity.length()
		_idle += delta
		if Settings.auto_center and _idle > PATIENCE:
			center()
		var k := 1.0 - exp(-(2.0 + speed * 0.05) * delta)
		var side := lerp_angle(yaw - _heading, _side, k)
		_heading = lerp_angle(_heading, _heading_of(t.basis), k)
		yaw = _heading + side
		var tilt := lerpf(pitch - _nose, _tilt, 1.0 - exp(-2.0 * delta))
		_nose = lerpf(_nose, asin(clampf(-t.basis.z.y, -1.0, 1.0)) if v.flight != null else 0.0, 1.0 - exp(-5.0 * delta))
		pitch = tilt + _nose
		desired_dist = distance_to(v, Settings.camera_distance) + DISTANCES[Settings.camera_distance] * clampf(speed / 50.0, 0.0, 1.0) * STRETCH
		fov = 70.0 + clampf(speed / 45.0, 0.0, 1.0) * 14.0
		_pivot = _pivot.lerp(t.origin + Vector3.UP * lift_of(v), 1.0 - exp(-lerpf(14.0, 4.0, _moving_over) * delta))
		arm.position = Vector3(SHOULDER * _moving_over, 0.0, 0.0)
		arm.collision_mask = Layers.WORLD
	else:
		_head = t.origin + Vector3.UP * 1.55
		_pivot = _pivot.lerp(_head, 1.0 - exp(-lerpf(20.0, 4.0, _moving_over) * delta))
		arm.position = Vector3(SHOULDER * (1.0 - _moving_over), 0.0, 0.0)
		arm.collision_mask = Layers.WORLD
	if distance_override > 0.0:
		desired_dist = distance_override
		arm.collision_mask = 0
	_dist = lerpf(_dist, desired_dist, 1.0 - exp(-4.0 * delta))
	global_position = _pivot
	rotation = Vector3(clampf(pitch, -1.5, 1.5), yaw, 0.0)
	var room := _dist
	if vehicle_mode or distance_override > 0.0:
		_hide(null)
	else:
		room = _keep_inside(delta)
	if beside != null and distance_override <= 0.0:
		# A train that pushes a car across its front comes closer to the pivot than half a metre, and the camera looked out of it. Above a roof there is room for a shorter arm.
		_dist = minf(_dist, maxf(beside.clear_way(_pivot + basis * arm.position, basis.z, _dist + 0.3) - 0.3, 0.05 if vehicle_mode else 0.5))
	arm.spring_length = minf(_dist, room)
	camera.position.z = minf(camera.position.z, arm.spring_length)      # the arm itself only looks at its next tick, and by then the camera has turned into a wall
	camera.fov = lerpf(camera.fov, fov, 1.0 - exp(-3.0 * delta))


## Beside a wall there is no room at the player's shoulder. A wall is solid from one side only: behind it nothing held the camera any more, and one saw the corridor of a station from outside, with the
## city above it. So it gets to its place on a way that is free, straight from the player's head. Says how far the arm may reach from there.
func _keep_inside(delta: float) -> float:
	var way := _pivot + basis * arm.position - _head
	_ball.transform.origin = _head
	_ball.motion = way
	# The ball keeps clear of corners and posts, without a jolt. A ball that touches a wall already goes right through it, a ray doesn't: what that finds counts at once.
	var free := get_world_3d().direct_space_state.cast_motion(_ball)[0]
	var wall := maxf((_reach(_head, way, CLEAR) - CLEAR) / maxf(way.length(), 0.01), 0.0)
	_aside = minf(lerpf(_aside, free, 1.0 - exp((-6.0 if free > _aside else -16.0) * delta)), wall)
	arm.position = basis.inverse() * (_head + way * _aside - _pivot)
	var who := target as Player
	if who != null:
		_hide(who.visual if arm.get_hit_length() < IN_HEAD + (0.15 if _hidden != null else 0.0) else null)
	return maxf(_reach(_head + way * _aside, basis.z * _dist, LENS) - LENS, 0.0)


## How far one gets from a place on a way, and `more` beyond its end, until there is a wall.
func _reach(from: Vector3, way: Vector3, more: float) -> float:
	_ray.from = from
	_ray.to = from + way + way.normalized() * more
	var hit := get_world_3d().direct_space_state.intersect_ray(_ray)
	return hit.position.distance_to(from) if not hit.is_empty() else way.length() + more


func _hide(who: Person) -> void:
	if who == _hidden:
		return
	if is_instance_valid(_hidden):
		_hidden.show_body(true)
	_hidden = who
	if who != null:
		who.show_body(false)


const ROOM := Vector3(1.0, 1.4, 3.05)     ## Where the camera may be in a car of a train: so far to the sides, from this height to that. Its ends are those of the car.

## In a train everything counts in the axes of the car, and the view turns with it: from behind the player as far as the walls allow, through their eyes, or from outside as long as there is
## no tunnel. Between views it cuts, because on the way it would pass through a wall.
func _in_train(delta: float) -> void:
	var k := Engine.get_physics_interpolation_fraction()
	var f := _ride.frame_was.interpolate_with(_ride.frame, k)
	var turned := _heading_of(f.basis)
	var want := _ride.view if _ride.view != TrainRide.OUTSIDE or _ride.in_the_open() else TrainRide.SHOULDER
	var to := _ride.at_was.lerp(_ride.at, k)
	to.y += (1.2 if want == TrainRide.SHOULDER else 1.14) if _ride.seat != Vector3.INF else (1.55 if want == TrainRide.SHOULDER else 1.62)
	if want == TrainRide.OUTSIDE:
		to = Vector3(0.0, 2.3, 0.0)
	if want != _shows or _ride.changed != _changed:
		_shows = want
		_changed = _ride.changed
		_car_yaw = turned
		_spot = to
		_dist = 14.0 if want == TrainRide.OUTSIDE else 2.4
		_moving_over = 0.0
	yaw += wrapf(turned - _car_yaw, -PI, PI)
	_car_yaw = turned
	_moving_over = move_toward(_moving_over, 0.0, delta / 0.6)
	_spot = _spot.lerp(to, 1.0 - exp(-lerpf(16.0, 7.0, _moving_over) * delta))
	rotation = Vector3(pitch, yaw, 0.0)
	arm.position = Vector3.ZERO
	var spot := _spot
	if want == TrainRide.OUTSIDE:
		_dist = lerpf(_dist, 14.0, 1.0 - exp(-4.0 * delta))
	else:
		var back := f.basis.inverse() * basis.z
		var room := 0.0
		var low := Vector3(-ROOM.x, ROOM.y, 0.2 - _ride.kind.front_of(_ride.train.line.models[_ride.car]))
		var high := Vector3(ROOM.x, ROOM.z, _ride.kind.end - 0.18)
		if want == TrainRide.SHOULDER:
			spot += f.basis.inverse() * basis.x * 0.28
			if _moving_over <= 0.0:
				spot = spot.clamp(low, high)
			room = 2.6
			for axis in 3:
				if absf(back[axis]) > 0.001:
					room = minf(room, maxf(((high if back[axis] > 0.0 else low)[axis] - spot[axis]) / back[axis], 0.0))
		_dist = maxf(lerpf(_dist, room, 1.0 - exp(-8.0 * delta)), 0.0)
		if room < _dist:
			_dist = lerpf(room, _dist, _moving_over)
	global_position = f * spot
	arm.collision_mask = Layers.WORLD if want == TrainRide.OUTSIDE else 0
	arm.spring_length = _dist
	camera.fov = lerpf(camera.fov, 78.0 if want == TrainRide.EYES else 70.0, 1.0 - exp(-6.0 * delta))
	target.visual.visible = want == TrainRide.OUTSIDE or _dist > 0.7


## Nails the camera to a place, whatever its target does: "x,y,z,yaw,pitch,field of view", with the angles in degrees, as SceneFacts writes it down.
## Anything else sets it free again.
func fix(view: String) -> void:
	fixed = view.split_floats(",")
	if fixed.size() != 6:
		fixed.clear()
		arm.collision_mask = Layers.WORLD


func _stay() -> void:
	_hide(null)
	global_position = Vector3(fixed[0], fixed[1], fixed[2])
	yaw = deg_to_rad(fixed[3])
	pitch = deg_to_rad(fixed[4])
	rotation = Vector3(pitch, yaw, 0.0)
	arm.position = Vector3.ZERO
	arm.spring_length = 0.0
	arm.collision_mask = 0
	camera.position = Vector3.ZERO
	camera.fov = fixed[5]


## Puts the camera where the target is instantly, and right behind it if it is a car.
func snap() -> void:
	if target == null or _ride != null:
		return
	if vehicle_mode:
		_heading = _heading_of(target.global_basis)
		_side = 0.0
		yaw = _heading
	var lift := lift_of(target as Vehicle) if vehicle_mode else 1.55
	_pivot = target.global_position + Vector3.UP * lift
