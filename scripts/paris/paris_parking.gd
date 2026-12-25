class_name ParisParking
extends RefCounted
## The cars parked along the streets of Paris. Far away they are copies in the batches of TrafficManager;
## near the player they are real Vehicles that stand still and cost nothing until someone needs them.

enum { AWAY, COPY, REAL, TAKEN }

const SEEN := 230.0             ## Parked cars are shown up to here (m)...
const NEAR := 16.0              ## ...and are real ones closer than this.
const FULL := 0.86              ## Share of the spaces in use.
const CELL := 50.0

var _traffic: ParisTraffic
var _state := PackedByteArray()
var _kind: Array[String] = []
var _paint := PackedColorArray()
var _batch: Array[InstanceBatch] = []
var _place: Array[Transform3D] = []
var _cells := {}                ## Vector2i -> Array of spaces
var _shown: Array[int] = []     ## Spaces with a copy or a real car.
var _real := {}                 ## Space -> Vehicle
var _last := Vector3(INF, 0.0, 0.0)


func _init(traffic: ParisTraffic) -> void:
	_traffic = traffic
	var roads := traffic.roads
	var rng := RandomNumberGenerator.new()
	rng.seed = 1984
	var n := roads.spaces.size()
	_state.resize(n)
	_batch.resize(n)
	for i in n:
		var kind := VehicleFactory.random_kind(rng)
		if kind == "taxi":
			kind = "rolltop"
		_kind.append(kind)
		_paint.append(VehicleFactory.random_color(kind, rng))
		var p := roads.spaces[i]
		var f := Vector3(roads.space_ways[i].x, 0.0, roads.space_ways[i].y).normalized()
		f = f.rotated(Vector3.UP, rng.randf_range(-0.02, 0.02))
		f.y = (City.ground_height(p.x + f.x, p.z + f.z) - City.ground_height(p.x - f.x, p.z - f.z)) * 0.5
		f = f.normalized() if absf(f.y) < 0.25 else Vector3(f.x, 0.0, f.z).normalized()
		var r := f.cross(Vector3.UP).normalized()
		var up := r.cross(f)
		_place.append(Transform3D(r, up, -f, p + f * rng.randf_range(-0.25, 0.25) + up * VehicleFactory.ride_height(kind)))
		if rng.randf() > FULL:
			_state[i] = TAKEN
			continue
		var c := Vector2i(floori(p.x / CELL), floori(p.z / CELL))
		if not _cells.has(c):
			_cells[c] = []
		(_cells[c] as Array).append(i)


## Everything around the player at once, for the start of the game.
func fill() -> void:
	_look_around(1 << 20)


func tick(count: int) -> void:
	if count % 10 == 0:
		_look_around(3)
	for i: int in _real:
		_watch(i)


func _look_around(most: int) -> void:
	var focus := _traffic.focus
	var seen_out2 := (SEEN + 20.0) * (SEEN + 20.0)
	var near2 := NEAR * NEAR
	var shad_in2 := TrafficManager.SHADOW_REACH * TrafficManager.SHADOW_REACH
	var shad_out2 := (TrafficManager.SHADOW_REACH + 12.0) * (TrafficManager.SHADOW_REACH + 12.0)
	for k in range(_shown.size() - 1, -1, -1):
		var i := _shown[k]
		var d2 := _place[i].origin.distance_squared_to(focus)
		if _state[i] == COPY:
			if d2 > seen_out2:
				_batch[i].remove(-1 - i)
				_state[i] = AWAY
				_shown.remove_at(k)
			elif d2 < near2 and most > 0:
				most -= 1
				_batch[i].remove(-1 - i)
				_make_real(i)
			else:
				var fleet: TrafficManager.Fleet = _traffic.fleet_of(_kind[i])
				var want := fleet.close if d2 < (shad_out2 if _batch[i] == fleet.close else shad_in2) else fleet.distant
				if want != _batch[i]:
					_batch[i].remove(-1 - i)
					_copy(i, want)
		elif _state[i] == TAKEN:
			_shown.remove_at(k)
	if _last.distance_squared_to(focus) < 100.0:
		return
	_last = focus
	var seen2 := SEEN * SEEN
	var reach := ceili(SEEN / CELL)
	var c := Vector2i(floori(focus.x / CELL), floori(focus.z / CELL))
	for dz in range(-reach, reach + 1):
		for dx in range(-reach, reach + 1):
			for i: int in _cells.get(c + Vector2i(dx, dz), []):
				if _state[i] == AWAY:
					var d2 := _place[i].origin.distance_squared_to(focus)
					if d2 < seen2:
						var fleet: TrafficManager.Fleet = _traffic.fleet_of(_kind[i])
						_copy(i, fleet.close if d2 < shad_in2 else fleet.distant)
						_state[i] = COPY
						_shown.append(i)


func _copy(i: int, to: InstanceBatch) -> void:
	var p := _paint[i]
	_batch[i] = to
	to.add(-1 - i, _place[i], Color(p.r, p.g, p.b, 0.0))


func _make_real(i: int) -> void:
	var v := _traffic.borrow_vehicle(_kind[i], _paint[i])
	v.place(_place[i].origin, -_place[i].basis.z)
	v.global_transform = _place[i]
	v.reset_physics_interpolation()
	v.reset_inputs(true)
	v.stand_still(true)
	_real[i] = v
	_state[i] = REAL


## Gives the car of a space back when the player is far, and lets it go when someone drives it away or hits it.
func _watch(i: int) -> void:
	var v: Vehicle = _real[i]
	if v.controller != null or v.occupied:
		_let_go(i, v)
		return
	var d2 := _place[i].origin.distance_squared_to(_traffic.focus)
	if d2 > (NEAR + 10.0) * (NEAR + 10.0):
		_real.erase(i)
		v.stand_still(false)
		_traffic.return_vehicle(v)
		_copy(i, _traffic.fleet_of(_kind[i]).close)
		_state[i] = COPY
		return
	# Wake it when a fast car comes close: it must give way when hit.
	for other in _traffic.cars:
		if other != v and other.controller == null and other.linear_velocity.length_squared() > 4.0:
			var reach := 5.0 + other.linear_velocity.length() * 0.15
			if other.global_position.distance_squared_to(v.global_position) < reach * reach:
				_let_go(i, v)
				return


## From now on it is a car without a driver, like any other.
func _let_go(i: int, v: Vehicle) -> void:
	_real.erase(i)
	_shown.erase(i)
	_state[i] = TAKEN
	v.stand_still(false)
	if not _traffic.cars.has(v):
		_traffic.cars.append(v)


func count(state: int) -> int:
	return _state.count(state)


## The parked car nearest to `p` that is a real one, or null.
func nearest(p: Vector3, within: float) -> Vehicle:
	var best: Vehicle = null
	for v: Vehicle in _real.values():
		var d := v.distance_to_body(p)
		if d < within:
			best = v
			within = d
	return best
