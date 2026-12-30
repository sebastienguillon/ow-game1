class_name Flight
extends RefCounted
## A car in the air (see Vehicle.fly). An extra for looking at the city from above, which the finished game may do without:
## Settings.flying switches it off.
##
## The car flies at a constant speed: left and right turn it, accelerate and brake make it climb and sink. It stays solid, so walls stop it.
## It glides in silence: the engine is off (CarSounds) and the wheels stand still.
## Vehicle steps this instead of its wheels.

const SPEED := 100.0 / 3.6
const CLIMB := 14.0             ## Up and down, at most (m/s).
const TURN := 0.9               ## At most (radians per second).
const CEILING := 350.0          ## Just above the Eiffel Tower (m).
const CLEARANCE := 3.0          ## The middle of the car stays this far above the ground: over the roofs of other cars (m).
const EDGE := 40.0              ## Within this distance of the edge of the map the car is slowed down, and stopped at the edge (m).
const FALL := 25.0              ## Switched off high up, the car falls no faster than this (m/s)...
const TOUCHDOWN := 10.0         ## ...and is slowed down to this just above the ground. Faster, its floor hits the street before the springs can catch it (m/s).
const CUSHION := 50.0           ## How hard (m/s²): it takes the last 5 m.
const PICK_UP := 12.0           ## How fast it gets to SPEED (m/s²).
const HOLD := 40.0              ## How fast it follows its nose in a turn (m/s²).
const LIFT := 25.0              ## (m/s²)

var car: Vehicle
var _speed := 0.0
var _turn := 0.0                ## The steering, followed smoothly: -1 (left) .. 1.


func _init(v: Vehicle) -> void:
	car = v
	_speed = maxf(v.linear_velocity.dot(v.heading()), 0.0)


func step(delta: float) -> void:
	var at := car.global_position
	var vel := car.linear_velocity
	var ahead := car.heading()
	car.forward_speed = vel.dot(ahead)

	var climb := (car.throttle - car.brake_input) * CLIMB
	climb = maxf(minf(climb, (CEILING - at.y) * 1.5), (_floor_under(at, vel) + CLEARANCE - at.y) * 3.0)
	climb = move_toward(vel.y, clampf(climb, -CLIMB, CLIMB), LIFT * delta)

	# After a crash it has to pick up speed again, instead of pushing with all its might.
	_speed = move_toward(minf(_speed, maxf(car.forward_speed, 0.0) + 0.5), SPEED, PICK_UP * delta)
	var way := Vector3(vel.x, 0.0, vel.z).move_toward(_inside(at, ahead * _speed), HOLD * delta)
	way.y = climb
	car.linear_velocity = way

	# It leans into its turns, and lifts its nose when it climbs.
	_turn = move_toward(_turn, clampf(car.steer_input, -1.0, 1.0), 3.0 * delta)
	car.steer_angle = _turn * 0.35
	var lean := Basis.from_euler(Vector3(climb / SPEED * 0.6, atan2(-ahead.x, -ahead.z), _turn * -0.45))
	var off := (lean * car.global_basis.inverse()).get_rotation_quaternion()
	if off.w < 0.0:
		off = -off
	var spin := Vector3.DOWN * (_turn * TURN)
	if off.w < 0.99999:
		spin += off.get_axis() * minf(off.get_angle() * 6.0, 5.0)
	car.angular_velocity = spin

	var hanging := car.rest_length + car.wheel_radius
	for i in Vehicle.WHEELS:
		car.wheel_dist[i] = move_toward(car.wheel_dist[i], hanging, 0.8 * delta)


## What the car must not touch: the ground, a roof or a deck below it, here and where it will be in half a second.
func _floor_under(at: Vector3, vel: Vector3) -> float:
	var there := at + Vector3(vel.x * 0.5, 1.0, vel.z * 0.5)
	return maxf(_top_below(car, at), _top_below(car, there))


## How fast a car that was dropped may fall where it is now.
static func fall_limit(v: Vehicle) -> float:
	var at := v.global_position
	var room := maxf(at.y - _top_below(v, at) - v.rest_length - v.wheel_radius, 0.0)
	return minf(sqrt(TOUCHDOWN * TOUCHDOWN + 2.0 * CUSHION * room), FALL)


static func _top_below(v: Vehicle, p: Vector3) -> float:
	Vehicle.ray.from = p
	Vehicle.ray.to = p + Vector3.DOWN * 40.0
	var hit := v.get_world_3d().direct_space_state.intersect_ray(Vehicle.ray)
	if not hit.is_empty():
		return (hit["position"] as Vector3).y
	# High up, or over water. Under a bridge the ground is the bridge: then only the river is below.
	var ground := City.ground_height(p.x, p.z)
	return ground if ground < p.y else ParisMap.river_level(p.x, p.z)


## Takes away from `way` what leads out of the map.
static func _inside(at: Vector3, way: Vector3) -> Vector3:
	if City.paris != null:
		way.x *= City.paris.room(at, Vector2i(int(signf(way.x)), 0), EDGE) / EDGE
		way.z *= City.paris.room(at, Vector2i(0, int(signf(way.z))), EDGE) / EDGE
		return way
	var area := City.area()
	way.x *= clampf((area.end.x - at.x if way.x > 0.0 else at.x - area.position.x) / EDGE, 0.0, 1.0)
	way.z *= clampf((area.end.y - at.z if way.z > 0.0 else at.z - area.position.y) / EDGE, 0.0, 1.0)
	return way
