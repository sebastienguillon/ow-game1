class_name Boarding
extends Node
## How the player gets into a car and out of it, from the key to the wheel: the way to a door, whoever sits there, the act itself
## (BoardingAct), the sounds and what happens if something is in the way.
##
## Nothing here may lock the player in: walking off cancels the way to the door, and where no door can be reached or opened, the
## player is in the car or out of it at once, as if there were no doors (Game._enter_vehicle, Game._exit_vehicle).

enum { IDLE, WALKING, ENTERING, LEAVING }

const STAY_CLEAR := 0.42          ## The way around a car keeps this far from it (m).
const THERE := 0.30               ## This close to the door the act begins (m).
const OTHER_DOOR := 7.0           ## The passenger's door is taken if it saves a longer way than this (m).
const PATIENCE := 7.0             ## The player gives up after this long (s).
const STUCK := 0.45               ## After standing against something for this long, they try another way (s).
const SLOW := 0.7                 ## A car rolls slower than this when one gets in (m/s).
const ROUGH := 1.65               ## How much faster a driver is out who is pulled.
const TOO_FAST := 3.0             ## From here on one jumps out (m/s).

var game: Node
var state := IDLE
var vehicle: Vehicle
var side := -1
var act: BoardingAct
var _way := 1.0                   ## Around the car clockwise or not.
var _turned := 0                  ## How many ways have been tried.
var _since := 0.0
var _stuck := 0.0
var _let_go := false              ## The player has let go of the keys since the start.
var _was_running := false
var _driver: BoardingAct          ## Whoever is thrown out.


func busy() -> bool:
	return state != IDLE


## The person belongs to an act: Player must not move.
func acting() -> bool:
	return state == ENTERING or state == LEAVING


# --- To the door ------------------------------------------------------------------------------------------------

## The player wants to drive `v`. False if there is no way to do it properly.
func begin(v: Vehicle) -> bool:
	if not CarDoor.has_doors(v.preset) or v.is_flipped() or v.flight != null or game.player.stun > 0.0:
		return false
	vehicle = v
	_turned = 0
	if not _choose_door():
		vehicle = null
		return false
	state = WALKING
	_since = 0.0
	_stuck = 0.0
	_let_go = false
	if v.controller != null:
		v.controller.halted = true
	return true


## The door with the shorter way that opens far enough and has room beside it. The driver's wins unless it is much further.
func _choose_door() -> bool:
	var sides := CarDoor.sides(vehicle.preset)
	var own: int = sides[0]
	var best := INF
	for s: int in sides:
		if s != own and vehicle.controller != null:
			break      # the driver has to get out on this side
		var far := INF
		var turn := 1.0
		if _is_free(s):
			for w: float in [1.0, -1.0]:
				var d := _length_of_way(s, w)
				if d < far:
					far = d
					turn = w
		var cost := far + (0.0 if s == own else OTHER_DOOR)
		if cost < best:
			best = cost
			side = s
			_way = turn
	return best < INF


func _is_free(s: int) -> bool:
	if CarDoor.room(vehicle, s) < CarDoor.ENOUGH:
		return false
	var at := BoardingAct.stand_at(vehicle, s)
	return is_clear(vehicle, Vector3(s * at.x, 0.0, at.y), game.player)


## Whether somebody has room to stand beside `v`, at a place in the frame of its body.
static func is_clear(v: Vehicle, at: Vector3, except: Player = null) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.24
	cap.height = 1.2
	q.shape = cap
	# From 0.4 m up: a curb is no obstacle.
	q.transform = Transform3D(Basis(), v.body_mesh.global_transform * at + Vector3.UP * 1.0)
	q.collision_mask = Layers.WORLD | Layers.VEHICLES
	q.exclude = [v.get_rid()] if except == null else [v.get_rid(), except.get_rid()]
	return v.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


## The player in the frame of the car, seen from above.
func _place() -> Vector2:
	var p: Vector3 = vehicle.body_mesh.global_transform.affine_inverse() * game.player.global_position
	return Vector2(p.x, p.z)


## The corners between the player and the door, going around one way, and the door.
func _corners(s: int, turn: float) -> PackedVector2Array:
	var preset := VehicleFactory.preset_of(vehicle.preset)
	var h := vehicle.half_extents
	var mid := float(preset.get("body_z", 0.0))
	var x := h.x + STAY_CLEAR
	var front := mid - h.z
	var back := mid + h.z if vehicle.rear == null else vehicle.furthest()      # with the rear part of an articulated bus
	var to := BoardingAct.stand_at(vehicle, s)
	var goal := Vector2(s * to.x, to.y)
	var from := _place()
	var ring := PackedVector2Array([Vector2(-x, front - STAY_CLEAR), Vector2(x, front - STAY_CLEAR), Vector2(x, back + STAY_CLEAR), Vector2(-x, back + STAY_CLEAR)])
	var out := PackedVector2Array()
	var box := Rect2(-h.x - 0.05, front - 0.05, h.x * 2.0 + 0.1, back - front + 0.1)
	var at := from
	for i in 5:
		if not _crosses(at, goal, box):
			break
		# The next corner that way around: the first one in reach whose angle lies ahead.
		var best := INF
		var next := Vector2.INF
		for c in ring:
			var ahead := wrapf((c.angle() - at.angle()) * turn, 0.0, TAU)
			if ahead > 0.02 and ahead < best:
				best = ahead
				next = c
		out.append(next)
		at = next
	out.append(goal)
	return out


static func _crosses(a: Vector2, b: Vector2, box: Rect2) -> bool:
	# Liang and Barsky's way to clip a line at a box.
	var d := b - a
	var from := 0.0
	var to := 1.0
	for k in 2:
		for s: float in [-1.0, 1.0]:
			var p := s * d[k]
			var q := (box.end[k] - a[k]) if s > 0.0 else (a[k] - box.position[k])
			if absf(p) < 1e-9:
				if q < 0.0:
					return false
				continue
			var t := q / p
			if p < 0.0:
				from = maxf(from, t)
			else:
				to = minf(to, t)
			if from > to:
				return false
	return to - from > 0.001


func _length_of_way(s: int, turn: float) -> float:
	var at := _place()
	var sum := 0.0
	for c in _corners(s, turn):
		if not _is_way(at, c):
			return INF
		sum += at.distance_to(c)
		at = c
	return sum


## Nothing stands between two places beside the car.
func _is_way(a: Vector2, b: Vector2) -> bool:
	var body := vehicle.body_mesh.global_transform
	var q := PhysicsRayQueryParameters3D.new()
	q.collision_mask = Layers.WORLD | Layers.VEHICLES
	q.exclude = [vehicle.get_rid(), game.player.get_rid()]
	q.from = body * Vector3(a.x, 0.75, a.y)
	q.to = body * Vector3(b.x, 0.75, b.y)
	return vehicle.get_world_3d().direct_space_state.intersect_ray(q).is_empty()


func _physics_process(delta: float) -> void:
	match state:
		WALKING:
			_walk(delta)
		ENTERING, LEAVING:
			_follow_act()


func _walk(delta: float) -> void:
	var player: Player = game.player
	_since += delta
	if not is_instance_valid(vehicle) or not vehicle.is_inside_tree() or not vehicle.visible or player.stun > 0.0 or _since > PATIENCE \
			or vehicle.distance_to_body(player.global_position + Vector3.UP * 0.9) > 7.0:
		cancel()
		return
	# Whoever steers again has changed their mind. The keys held at the start don't count.
	var steering := Input.get_vector("move_left", "move_right", "move_forward", "move_back").length() > 0.5 or Input.is_action_just_pressed("jump")
	if not steering:
		_let_go = true
	elif _let_go:
		cancel()
		return
	var way := _corners(side, _way)
	var at := _place()
	var next := way[0]
	if way.size() > 1 and at.distance_to(next) < 0.25:
		next = way[1]
	var left := at.distance_to(way[-1]) if way.size() == 1 else 9.0
	var speed := vehicle.linear_velocity.length()
	if left < THERE and speed < SLOW:
		_open()
		return
	player.ignore_vehicle(vehicle, 0.3)
	var there := vehicle.body_mesh.global_transform * Vector3(next.x, 0.0, next.y)
	player.guide = there
	player.guide_speed = (lerpf(1.6, player.run_speed, clampf((left - 0.2) / 1.1, 0.0, 1.0)) if left > 0.12 else 0.0) + speed * 0.5
	# Something in the way: around the other side, then the other door, and in the end no door at all.
	var slow := Vector2(player.velocity.x, player.velocity.z).length() < 0.5 and left > THERE
	_stuck = _stuck + delta if slow else 0.0
	if _stuck > STUCK:
		_stuck = 0.0
		_turned += 1
		if _turned == 1:
			_way = -_way
		elif _turned == 2 and vehicle.controller == null and -side in CarDoor.sides(vehicle.preset) and _is_free(-side):
			side = -side
		else:
			var v := vehicle
			cancel()
			game._enter_vehicle(v)


## Back to the player's own steps.
func cancel() -> void:
	if state != WALKING:
		return
	state = IDLE
	game.player.guide = Vector3.INF
	if is_instance_valid(vehicle) and vehicle.controller != null:
		vehicle.controller.halted = false
	vehicle = null


# --- In ---------------------------------------------------------------------------------------------------------

func _open() -> void:
	var player: Player = game.player
	var v := vehicle
	player.guide = Vector3.INF
	player.set_physics_process(false)      # or it still turns the person around in this tick
	state = ENTERING
	_was_running = v.controller != null
	v.claimed = true
	v.stand_still(false)
	game.traffic.keep_vehicle(v)
	if _was_running:
		game.city_sounds.robbed(player.global_position)      # the driver stays at the wheel until _throw_out
	else:
		v.reset_inputs(true)
	act = BoardingAct.enter(player.visual, v, side, _was_running)
	act.opened.connect(_on_opened)
	act.shut.connect(_on_shut)
	act.seated.connect(_on_seated)
	act.finished.connect(_on_in)
	if _was_running:
		act.wait_at = act.stand_by
		act.cleared.connect(_throw_out)


## The driver has to go first.
func _throw_out() -> void:
	var look := vehicle.driver_look
	_let_driver_go()
	_driver = BoardingAct.leave(Person.create(Person.PEOPLE[Wardrobe.model_of(look)], look), vehicle, side, true)
	_driver.pace = ROUGH
	act.partner = _driver
	_driver.outside.connect(_on_thrown_out.bind(look))


## Nobody is at the wheel now.
func _let_driver_go() -> void:
	vehicle.changing = true
	game.traffic.evict_driver(vehicle)
	vehicle.reset_inputs(true)
	vehicle.refresh_lights()


func _on_thrown_out(look: int) -> void:
	var feet := _driver.feet()
	var gone := _driver
	_driver = null
	# Behind the car, where the thief doesn't drive, and from there to the sidewalk.
	var v := vehicle
	var behind := v.body_mesh.global_transform * Vector3(side * (v.half_extents.x + 0.5), 0.0, v.half_extents.z + 1.6)
	var who: int = game.peds.join(feet.origin, look, feet.basis.get_euler().y, behind)
	act.wait_at = INF
	if game.peds.is_near(who):
		gone.release().queue_free()
		return
	# The crowd draws them from the next tick on. Until then they stay, or they are gone for a picture.
	get_tree().physics_frame.connect(func() -> void:
		if is_instance_valid(gone):
			gone.release().queue_free(), CONNECT_ONE_SHOT)


func _on_opened() -> void:
	game.sounds.latch(vehicle, true)


func _on_shut() -> void:
	game.sounds.latch(vehicle, false)


func _on_seated() -> void:
	vehicle.changing = true
	game._take_wheel(vehicle, _was_running, true)


func _on_in() -> void:
	var v := vehicle
	_give_back()
	if v.door != null:
		v.door.remove()


## Puts the person back into Player and ends the act.
func _give_back() -> void:
	var who := act.release()
	game.player.add_child(who)
	who.transform = Transform3D.IDENTITY
	act = null
	state = IDLE
	vehicle.changing = false
	vehicle.claimed = false
	vehicle = null


# --- Out --------------------------------------------------------------------------------------------------------

## The player leaves the car they drive. False if that has to happen at once: they jump, or no door opens.
func leave(v: Vehicle) -> bool:
	if not CarDoor.has_doors(v.preset) or v.is_flipped() or v.flight != null or v.linear_velocity.length() > TOO_FAST:
		return false
	side = 0
	for s: int in CarDoor.sides(v.preset):
		if CarDoor.room(v, s) >= CarDoor.ENOUGH and is_clear(v, BoardingAct.out_at(v, s)):
			side = s
			break
	if side == 0:
		return false
	vehicle = v
	state = LEAVING
	var player: Player = game.player
	v.changing = true
	v.claimed = true
	var who := player.visual
	player.remove_child(who)
	act = BoardingAct.leave(who, v, side)
	act.opened.connect(_on_opened)
	act.shut.connect(_on_shut)
	act.finished.connect(_on_out)
	var at := act.feet()
	game.add_child(player)
	player.teleport(at.origin)
	player.set_physics_process(false)
	game._leave_wheel(v, true)
	return true


func _on_out() -> void:
	_stand_beside()


## On their feet: from here on the player moves, and the door falls shut by itself if it is still open.
func _stand_beside() -> void:
	var player: Player = game.player
	var v := vehicle
	var at := act.standing()
	_give_back()
	player.set_physics_process(true)
	player.set_heading(-at.basis.z)
	player.teleport(at.origin)      # last, so that nothing glides there
	player.ignore_vehicle(v, 0.75)
	if v.door != null:
		if v.door.openness > 0.02:
			v.door.shut.connect(game.sounds.latch.bind(v, false))
			v.door.swing_shut()
		else:
			v.door.remove()


# --- During an act ----------------------------------------------------------------------------------------------

func _follow_act() -> void:
	var player: Player = game.player
	if player.is_inside_tree():
		player.set_physics_process(false)
		player.velocity = Vector3.ZERO
		player.global_position = act.feet().origin
	if state == LEAVING and act.is_outside and Input.get_vector("move_left", "move_right", "move_forward", "move_back").length() > 0.3:
		_stand_beside()


## Ends whatever is going on at once: before a jump across the map, for example.
func finish_now() -> void:
	match state:
		WALKING:
			cancel()
		ENTERING:
			if _driver != null:
				_driver.release().queue_free()
				_driver = null
			if not act.is_seated:
				if vehicle.controller != null:
					_let_driver_go()
				_on_seated()
			_on_in()
		LEAVING:
			_stand_beside()
			if game.last_vehicle != null and game.last_vehicle.door != null:
				game.last_vehicle.door.remove()
