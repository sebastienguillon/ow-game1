class_name VehicleSpawner
extends RefCounted
## Finds room for a vehicle that was asked for (see Commands) and puts it there. Only runs when asked, so it may look at many places.

const NEAREST := 4.0            ## From the player on foot to the middle of the vehicle (m)...
const FARTHEST := 16.0          ## ...and at most, before a lane nearby is taken instead.
const LANES_WITHIN := 80.0
const SHIFTS: Array[float] = [0.0, 1.0, -1.0, 2.0, -2.0, 3.5, -3.5, 5.0, -5.0, 7.0, -7.0]      ## A longer vehicle may not fit where the shorter one was (m).
const BESIDE := 0.25            ## Free on every side of it (m).
const ABOVE_CURBS := 0.35       ## What is lower on the road is in nobody's way (m).

static var _box := BoxShape3D.new()
static var _query := PhysicsShapeQueryParameters3D.new()


## The road under the middle of a new vehicle before the player on foot, or on a lane nearby. Null if there is no room.
static func before_player(game: Node3D, kind: String) -> Variant:
	var player: Player = game.player
	var at := player.global_position
	var ahead := Vector3.FORWARD.rotated(Vector3.UP, game.rig.yaw)
	var along: Vector3 = City.nearest_lane(at)["dir"]      # it stands like the cars around it
	var eye := at + Vector3.UP * 1.5
	var space := game.get_world_3d().direct_space_state
	var r := NEAREST
	while r <= FARTHEST:
		for angle: float in [0.0, 0.3, -0.3, 0.6, -0.6, 0.9, -0.9]:
			var p := at + ahead.rotated(Vector3.UP, angle) * r
			var road: Variant = _ground(kind, p, along)
			if road == null or absf(road.origin.y - at.y) > 1.5 or not _is_free(game, kind, road):
				continue
			# Not behind a wall, or inside a house.
			var ray := PhysicsRayQueryParameters3D.create(eye, road.origin + Vector3.UP * 1.2, Layers.WORLD)
			if space.intersect_ray(ray).is_empty():
				return road
		r += 1.0
	return on_lane(game, kind, at)


## The same on the nearest lane with room.
static func on_lane(game: Node3D, kind: String, at: Vector3) -> Variant:
	var best: Variant = null
	var best_d := INF
	var r := 0.0
	while r <= LANES_WITHIN and best == null:
		for i in 8:
			var lane := City.nearest_lane(at + Vector3.FORWARD.rotated(Vector3.UP, i * TAU / 8.0) * r)
			var p: Vector3 = lane["pos"]
			var d := p.distance_squared_to(at)
			if d >= best_d or game.chunks.is_coming_at(p):
				continue
			var road := Transform3D(Basis.looking_at(lane["dir"], Vector3.UP), p)
			var ground: Variant = _ground(kind, p, lane["dir"])
			if ground != null and absf(ground.origin.y - p.y) < 1.0:      # else the lane passes below a bridge
				road = ground
			if not game.traffic._occupied(p, _back(kind) + 4.0) and _is_free(game, kind, road):
				best = road
				best_d = d
		r += 8.0
	return best


## The road under a new vehicle that takes the place of `old`.
static func instead_of(game: Node3D, kind: String, old: Vehicle) -> Variant:
	if not old.is_flipped():
		for shift in SHIFTS:
			var road := old.on_road().translated_local(Vector3(0.0, 0.0, -shift))
			if _is_free(game, kind, road, old):
				return road
	return on_lane(game, kind, old.global_position)


## Puts a vehicle on the road at `road`, tilted like it.
static func put(v: Vehicle, road: Transform3D) -> void:
	v.place(road.origin, -road.basis.z)
	v.global_transform = Transform3D(road.basis, road.origin + road.basis.y * (v.ride_height + 0.1))
	if v.rear != null:
		v.rear.straighten(v.on_road())
		v.rear_view.settle(v, v.on_road())
	v.reset_physics_interpolation()


## How far it reaches ahead of its middle, and behind it with all its parts.
static func _front(kind: String) -> float:
	var p := VehicleFactory.preset_of(kind)
	return float(p["length"]) * 0.5 - float(p.get("body_z", 0.0))


static func _back(kind: String) -> float:
	var p := VehicleFactory.preset_of(kind)
	if p.has("rear"):
		var rear := VehicleFactory.preset_of(p["rear"])
		return float(rear["joint"]) + float(rear["reach"]) + float(rear["middle"]) + float(rear["length"]) * 0.5
	return float(p["length"]) * 0.5 + float(p.get("body_z", 0.0))


## The ground there as a road, tilted along the vehicle. Null where it is no even slope: at a wall, on stairs or over the river.
static func _ground(kind: String, p: Vector3, dir: Vector3) -> Variant:
	dir = Vector3(dir.x, 0.0, dir.z).normalized()
	var a := p + dir * _front(kind)
	var b := p - dir * _back(kind)
	var side := dir.cross(Vector3.UP) * float(VehicleFactory.preset_of(kind)["width"]) * 0.5
	a.y = City.ground_height(a.x, a.z)
	b.y = City.ground_height(b.x, b.z)
	if absf(a.y - b.y) > a.distance_to(b) * 0.2:
		return null
	p.y = lerpf(b.y, a.y, _back(kind) / (_front(kind) + _back(kind)))
	for q: Vector3 in [p, p + side, p - side]:
		if absf(City.ground_height(q.x, q.z) - p.y) > 0.3:
			return null
	return Transform3D(Basis.looking_at(a - b, Vector3.UP), p)


## Whether nothing solid stands there, and nobody.
static func _is_free(game: Node3D, kind: String, road: Transform3D, but: Vehicle = null) -> bool:
	var p := VehicleFactory.preset_of(kind)
	var top := float(p["clearance"]) + float(p["body_h"]) + maxf(float(p["cabin_h"]), float(p.get("box_h", 0.0)))
	var front := _front(kind)
	var back := _back(kind)
	_box.size = Vector3(float(p["width"]) + BESIDE * 2.0, top - ABOVE_CURBS, front + back + BESIDE * 2.0)
	_query.shape = _box
	_query.transform = road.translated_local(Vector3(0.0, (top + ABOVE_CURBS) * 0.5, (back - front) * 0.5))
	_query.collision_mask = Layers.WORLD | Layers.VEHICLES | Layers.PLAYER | Layers.PEDESTRIANS
	_query.exclude = [but.get_rid()] if but != null else []
	var space := game.get_world_3d().direct_space_state
	if not space.intersect_shape(_query, 1).is_empty():
		return false
	# Walls have one side for the physics: a box whose middle lies inside a house sees none of them. The middle of the articulated bus
	# is 3.6 m behind `road`, and a corner of a house stood right through it.
	var middle := _query.transform.origin
	var ray := PhysicsRayQueryParameters3D.create(middle + road.basis.z * (front - back) * 0.5, middle, Layers.WORLD)
	return space.intersect_ray(ray).is_empty()
