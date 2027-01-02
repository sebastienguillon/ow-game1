class_name Flight
extends RefCounted
## A car in the air (see Vehicle.fly). An extra for looking at the city from above, which the finished game may do without:
## Settings.flying switches it off.
##
## It flies like a plane, as far as that is fun: it goes where its nose points, the nose stays where one leaves it, and it banks into its turns. Unlike a plane
## it needs no speed to stay up, and neither climbing nor diving changes it: `lever` sets it, from 0 (the car hovers) to 300 km/h.
## By itself it keeps off the ground and the roofs below it, and pulls out of a dive in time. It stays solid, so walls stop it.
## It glides in silence: the engine is off (CarSounds) and the wheels stand still.
## Game sets `elevator` and `lever`, and Vehicle steps this instead of its wheels.

const NOTCHES: Array[float] = [0.0, 10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 80.0, 100.0, 130.0, 160.0, 200.0, 250.0, 300.0]      ## The speeds of the lever (km/h).
const FASTEST := 300.0          ## (km/h)
const PICK_UP := 14.0           ## How fast it gets to the speed that is set (m/s²)...
const SLOW_DOWN := 24.0         ## ...and down to it.
const STEEPEST := 1.22          ## How far the nose goes up and down (radians): beyond that nobody could tell where the car is heading.
const PITCH := 0.8              ## How fast it does (radians per second)...
const NEAR_LEVEL := 0.07        ## ...and this close to level, it levels itself when the keys are let go.
const TURN := 0.9               ## At most (radians per second).
const BANK := 0.95              ## At most (radians).
const BANKS_AT := 70.0 / 3.6    ## It leans all the way from this speed on, and not at all while it hovers (m/s).
const G_TURN := 30.0            ## A fast car turns less quickly, so that nothing pulls harder than this (m/s²)...
const G_PITCH := 45.0           ## ...nor than this when it pulls up.
const HOLD := 80.0              ## How fast it follows its nose (m/s²).
const RISE := 14.0              ## How fast it gets out of the way of a roof below it, at least (m/s).
const CEILING := 350.0          ## Just above the Eiffel Tower (m).
const CLEARANCE := 3.0          ## The middle of the car stays this far above the ground: over the roofs of other cars (m).
const LOOK_DOWN := 100.0        ## (m)
const EDGE := 250.0             ## It looks this far ahead for the edge of the map, where it is stopped (m).
const FALL := 25.0              ## Switched off high up, the car falls no faster than this (m/s)...
const TOUCHDOWN := 10.0         ## ...and is slowed down to this just above the ground. Faster, its floor hits the street before the springs can catch it (m/s).
const CUSHION := 50.0           ## How hard (m/s²): it takes the last 5 m.

var car: Vehicle
var elevator := 0.0             ## -1: nose down, 1: nose up.
var lever := 0.0                ## Which of the NOTCHES is set. In between: a speed in between.
var _speed := 0.0               ## (m/s)
var _nose := 0.0                ## Where the player points it: 0 is level (radians).
var _way := Vector3.ZERO        ## Where it went in the last tick.
var _turn := 0.0                ## The steering, followed smoothly: -1 (left) .. 1...
var _pull := 0.0                ## ...and so is the elevator.


## It takes off with the speed it has: a car that stands still hovers.
func _init(v: Vehicle) -> void:
	car = v
	_way = v.heading()
	_speed = maxf(v.linear_velocity.dot(_way), 0.0)
	var kmh := _speed * 3.6
	for i in NOTCHES.size():
		if absf(NOTCHES[i] - kmh) < absf(NOTCHES[int(lever)] - kmh):
			lever = i


## The speed that is set (km/h).
func set_speed() -> float:
	var i := mini(int(lever), NOTCHES.size() - 2)
	return lerpf(NOTCHES[i], NOTCHES[i + 1], lever - i)


## Moves the lever by a click of the mouse wheel or more, onto a notch. Wheels without clicks send small parts of one.
func shift(by: float) -> void:
	if absf(by) >= 1.0:
		lever = floorf(lever + 0.001) if by > 0.0 else ceilf(lever - 0.001)
	lever = clampf(lever + by, 0.0, NOTCHES.size() - 1.0)


## The player has changed to another car in the air.
func go_on(before: Flight) -> void:
	lever = before.lever
	_nose = before._nose
	_turn = before._turn


func step(delta: float) -> void:
	var at := car.global_position
	var vel := car.linear_velocity
	var ahead := car.heading()
	car.forward_speed = vel.dot(-car.global_basis.z)

	# After a crash it has to pick up speed again, instead of pushing with all its might.
	var wanted := set_speed() / 3.6
	_speed = move_toward(minf(_speed, maxf(vel.dot(_way), 0.0) + 0.5), wanted, (PICK_UP if wanted > _speed else SLOW_DOWN) * delta)

	_pull = move_toward(_pull, clampf(elevator, -1.0, 1.0), 5.0 * delta)
	if _pull != 0.0:
		_nose = clampf(_nose + _pull * minf(PITCH, G_PITCH / maxf(_speed, 1.0)) * delta, -STEEPEST, STEEPEST)
	elif absf(_nose) < NEAR_LEVEL:
		_nose = move_toward(_nose, 0.0, 0.1 * delta)

	# Up or down along the nose, as far as there is room. A car that points down or up reaches further than a level one.
	var to_top := CEILING - at.y
	var most := _in_time(to_top, 3.0) if to_top > 0.0 else maxf(to_top * 1.5, -RISE)
	var room := at.y - _floor_under(at, vel) - CLEARANCE - car.half_extents.z * absf(sin(_nose))
	var least := -_in_time(room, 3.0) if room > 0.0 else minf(room * -3.0, maxf(RISE, _speed * 0.5))
	var along := _speed * sin(_nose)
	var climb := maxf(minf(along, most), least)
	var shown := _nose
	if _speed > 1.0 and climb != along:
		var path := asin(clampf(climb / _speed, -1.0, 1.0))
		if climb > along:
			# Close to the ground it levels out, and stays level. Over a slope or a roof it rises, and then goes on as before.
			shown = maxf(_nose, minf(path, 0.6) * minf(_speed / BANKS_AT, 1.0))
			_nose = move_toward(_nose, clampf(path, _nose, maxf(_nose, 0.0)), 2.5 * delta)
		else:
			_nose = move_toward(_nose, clampf(path, minf(_nose, 0.0), _nose), 2.5 * delta)
	var goal := _inside(at, ahead * sqrt(maxf(_speed * _speed - climb * climb, 0.0)))
	goal.y = climb
	if goal.length_squared() > 0.01:
		_way = goal.normalized()
	car.linear_velocity = vel.move_toward(goal, HOLD * delta)

	_turn = move_toward(_turn, clampf(car.steer_input, -1.0, 1.0), 2.5 * delta)
	car.steer_angle = _turn * 0.35
	var lean := Basis.from_euler(Vector3(shown, atan2(-ahead.x, -ahead.z), _turn * -BANK * minf(_speed / BANKS_AT, 1.0)))
	car.angular_velocity = Vector3.DOWN * (_turn * minf(TURN, G_TURN / maxf(_speed, 1.0))) + _towards(car, lean, 9.0)

	for i in Vehicle.WHEELS:
		var hanging := car.rest_length + (car.wheel_radius if i < 2 else car.wheel_radius_rear)
		car.wheel_dist[i] = move_toward(car.wheel_dist[i], hanging, 0.8 * delta)


## The spin that brings `v` to `lean`.
static func _towards(v: Vehicle, lean: Basis, haste: float) -> Vector3:
	var off := (lean * v.global_basis.orthonormalized().inverse()).get_rotation_quaternion()
	if off.w < 0.0:
		off = -off
	return off.get_axis() * minf(off.get_angle() * haste, 5.0) if off.w < 0.99999 else Vector3.ZERO


## How fast it may go with so much room left, to stop in time and gently (m/s).
static func _in_time(room: float, gently: float) -> float:
	return minf(sqrt(80.0 * room), room * gently)


## What the car must not touch: the ground, a roof or a deck below it, here and where it will be soon.
func _floor_under(at: Vector3, vel: Vector3) -> float:
	var soon := Vector3(vel.x * 0.45, 1.0, vel.z * 0.45)
	var later := Vector3(vel.x * 0.9, 1.0, vel.z * 0.9)
	return maxf(_top_below(car, at), maxf(_top_below(car, at + soon), _top_below(car, at + later)))


## Dropped, whatever way its nose pointed, it comes down on its wheels.
static func fall(v: Vehicle, delta: float) -> void:
	var at := v.global_position
	var room := maxf(at.y - _top_below(v, at) - v.rest_length - maxf(v.wheel_radius, v.wheel_radius_rear), 0.0)
	# Out of a dive it doesn't stop dead in the air.
	var limit := minf(sqrt(TOUCHDOWN * TOUCHDOWN + 2.0 * CUSHION * room), maxf(FALL, -v.linear_velocity.y - 60.0 * delta))
	v.linear_velocity.y = maxf(v.linear_velocity.y, -limit)
	if v.linear_velocity.y > -1.0:
		return      # it has only just let go, or it lies on something: then it may tip over
	var ahead := v.heading()
	v.angular_velocity = _towards(v, Basis.from_euler(Vector3(0.0, atan2(-ahead.x, -ahead.z), 0.0)), 7.0)


static func _top_below(v: Vehicle, p: Vector3) -> float:
	Vehicle.ray.from = p
	Vehicle.ray.to = p + Vector3.DOWN * LOOK_DOWN
	var hit := v.get_world_3d().direct_space_state.intersect_ray(Vehicle.ray)
	if not hit.is_empty():
		return (hit["position"] as Vector3).y
	# High up, or over water. Under a bridge the ground is the bridge: then only the river is below.
	var ground := City.ground_height(p.x, p.z)
	return ground if ground < p.y else ParisMap.river_level(p.x, p.z)


## Takes away from `way` what leads out of the map.
static func _inside(at: Vector3, way: Vector3) -> Vector3:
	var room := Vector2(EDGE, EDGE)
	if City.paris != null:
		room = Vector2(City.paris.room(at, Vector2i(int(signf(way.x)), 0), EDGE), City.paris.room(at, Vector2i(0, int(signf(way.z))), EDGE))
	else:
		var area := City.area()
		room.x = maxf(area.end.x - at.x if way.x > 0.0 else at.x - area.position.x, 0.0)
		room.y = maxf(area.end.y - at.z if way.z > 0.0 else at.z - area.position.y, 0.0)
	var most := Vector2(_in_time(room.x, 1.5), _in_time(room.y, 1.5))
	return Vector3(clampf(way.x, -most.x, most.x), 0.0, clampf(way.z, -most.y, most.y))
