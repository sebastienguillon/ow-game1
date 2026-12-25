class_name ParisParking
extends RefCounted
## The cars parked along the streets of Paris. Far away they are copies in the batches of TrafficManager;
## near the player they are real Vehicles that stand still and cost nothing until someone needs them.

enum { AWAY, COPY, REAL, TAKEN }

const SEEN := 230.0             ## Parked cars are shown up to here (m)...
const NEAR := 16.0              ## ...and are real ones closer than this.
const FULL := 0.86              ## Share of the spaces in use.
const CELL := 50.0
const OCC_CELL := 10.0          ## Grid cell for parked-vs-parked overlap rejection (m).
const CLEAR_LEN := 0.25         ## Extra half-length clearance between parked cars (0.50 m bumper gap).
const CLEAR_WID := 0.14         ## Extra half-width clearance between parked cars (0.28 m side gap).
const MAX_SLOPE := 0.22         ## Reject impossible steep stairs/retaining-wall spots.

var _traffic: ParisTraffic
var _roads: ParisRoads
var _state := PackedByteArray()
var _checked := PackedByteArray()
var _kind: Array[String] = []
var _paint := PackedColorArray()
var _batch: Array[InstanceBatch] = []
var _has_shadow := PackedByteArray()
var _place: Array[Transform3D] = []
var _place_ready := PackedByteArray()
var _yaw_off := PackedFloat32Array()
var _pos_off := PackedFloat32Array()
var _cells := {}                ## Vector2i -> Array of spaces
var _occ := {}                  ## Vector2i (OCC_CELL) -> Array of accepted footprints [cx, y, cz, fx, fz, hl, hw]
var _lane_blocks := {}          ## Vector2i (100 m) -> [lane_segs, lane_grid, turn_segs, turn_grid] at OCC_CELL
var _shown: Array[int] = []     ## Spaces with a copy or a real car.
var _real := {}                 ## Space -> Vehicle
var _last := Vector3(INF, 0.0, 0.0)


func _init(traffic: ParisTraffic) -> void:
	_traffic = traffic
	_roads = traffic.roads
	var spaces := _roads.spaces
	var rng := RandomNumberGenerator.new()
	rng.seed = 1984
	var n := spaces.size()
	_state.resize(n)
	_checked.resize(n)
	_batch.resize(n)
	_has_shadow.resize(n)
	_place.resize(n)
	_place_ready.resize(n)
	_yaw_off.resize(n)
	_pos_off.resize(n)
	_kind.resize(n)
	_paint.resize(n)
	var inv_cell := 1.0 / CELL
	for i in n:
		var p := spaces[i]
		var kind := VehicleFactory.random_kind(rng, p, "parking")
		_kind[i] = kind
		_paint[i] = VehicleFactory.random_color(kind, rng)
		_yaw_off[i] = rng.randf_range(-0.02, 0.02)
		_pos_off[i] = rng.randf_range(-0.25, 0.25)
		if rng.randf() > FULL:
			_state[i] = TAKEN
			continue
		var c := Vector2i(floori(p.x * inv_cell), floori(p.z * inv_cell))
		var bucket: Variant = _cells.get(c)
		if bucket == null:
			_cells[c] = [i]
		else:
			(bucket as Array).append(i)


## Computes and caches the ground-aligned Transform3D of space `i` on first visibility.
func _ensure_place(i: int) -> Transform3D:
	if _place_ready[i] == 0:
		var p := _roads.spaces[i]
		var w := _roads.space_ways[i]
		var f := Vector3(w.x, 0.0, w.y).normalized().rotated(Vector3.UP, _yaw_off[i])
		var q := p + f * _pos_off[i]
		var qy := City.ground_height(q.x, q.z)
		if absf(qy - p.y) < 0.6:
			q.y = qy
		f.y = (City.ground_height(q.x + f.x, q.z + f.z) - City.ground_height(q.x - f.x, q.z - f.z)) * 0.5
		_store_place(i, q, f)
	return _place[i]


func _store_place(i: int, q: Vector3, f: Vector3) -> void:
	f = f.normalized() if absf(f.y) < 0.25 else Vector3(f.x, 0.0, f.z).normalized()
	var r := f.cross(Vector3.UP).normalized()
	var up := r.cross(f)
	_place[i] = Transform3D(r, up, -f, q + up * VehicleFactory.ride_height(_kind[i]))
	_place_ready[i] = 1


## Inserts segment (a, b) into a 10 m sub-grid (padded by 2.5 m) so space checks inspect only ~2–6 nearby segments.
static func _grid_add_seg(grid: Dictionary, a: Vector3, b: Vector3, segs: PackedVector3Array) -> void:
	var sid := segs.size()
	segs.append(a)
	segs.append(b)
	var x0 := floori((minf(a.x, b.x) - 2.5) / OCC_CELL)
	var x1 := floori((maxf(a.x, b.x) + 2.5) / OCC_CELL)
	var z0 := floori((minf(a.z, b.z) - 2.5) / OCC_CELL)
	var z1 := floori((maxf(a.z, b.z) + 2.5) / OCC_CELL)
	for gz in range(z0, z1 + 1):
		for gx in range(x0, x1 + 1):
			var k := Vector2i(gx, gz)
			var arr: Variant = grid.get(k)
			if arr == null:
				grid[k] = [sid]
			else:
				(arr as Array).append(sid)


## Gathers lane and junction turn segments touching a 100 m block once, indexed in 10 m subcells.
func _lanes_for_block(b: Vector2i) -> Array:
	var cached: Variant = _lane_blocks.get(b)
	if cached != null:
		return cached as Array
	const BSIZE := ParisRoads.LANE_CELL
	var min_x := b.x * BSIZE - 8.0
	var max_x := (b.x + 1) * BSIZE + 8.0
	var min_z := b.y * BSIZE - 8.0
	var max_z := (b.y + 1) * BSIZE + 8.0
	var center := Vector3((b.x + 0.5) * BSIZE, 0.0, (b.y + 0.5) * BSIZE)
	var lane_segs := PackedVector3Array()
	var turn_segs := PackedVector3Array()
	var lane_grid := {}
	var turn_grid := {}
	var seen_turns := {}
	var lpts := _roads.lane_points
	var tpts := _roads.turn_points
	for l in _roads.lanes_near(center, BSIZE * 0.75 + 12.0):
		var a_idx := _roads.lane_at[l]
		var b_idx := _roads.lane_at[l + 1]
		for k in range(a_idx, b_idx - 1):
			var a := lpts[k]
			var b_pt := lpts[k + 1]
			if maxf(a.x, b_pt.x) < min_x or minf(a.x, b_pt.x) > max_x or maxf(a.z, b_pt.z) < min_z or minf(a.z, b_pt.z) > max_z:
				continue
			_grid_add_seg(lane_grid, a, b_pt, lane_segs)
		for ti in _roads.turns[l]:
			if seen_turns.has(ti):
				continue
			seen_turns[ti] = true
			var ta := _roads.turn_at[ti]
			var tb := _roads.turn_at[ti + 1]
			for k in range(ta, tb - 1):
				var a := tpts[k]
				var b_pt := tpts[k + 1]
				if maxf(a.x, b_pt.x) < min_x or minf(a.x, b_pt.x) > max_x or maxf(a.z, b_pt.z) < min_z or minf(a.z, b_pt.z) > max_z:
					continue
				_grid_add_seg(turn_grid, a, b_pt, turn_segs)
	var out := [lane_segs, lane_grid, turn_segs, turn_grid]
	_lane_blocks[b] = out
	return out


## True if any segment in subcell `grid[sub]` comes closer than `min_dist` horizontally to (px, py, pz).
static func _near_grid_segs(segs: PackedVector3Array, grid: Dictionary, px: float, py: float, pz: float, min_dist: float) -> bool:
	var ids: Variant = grid.get(Vector2i(floori(px / OCC_CELL), floori(pz / OCC_CELL)))
	if ids == null:
		return false
	var min_d2 := min_dist * min_dist
	for sid: int in ids:
		var a := segs[sid]
		var b := segs[sid + 1]
		if absf((a.y + b.y) * 0.5 - py) > 2.5:
			continue
		var abx := b.x - a.x
		var abz := b.z - a.z
		var l2 := abx * abx + abz * abz
		var t := clampf(((px - a.x) * abx + (pz - a.z) * abz) / maxf(l2, 1e-6), 0.0, 1.0)
		var dx := px - (a.x + abx * t)
		var dz := pz - (a.z + abz * t)
		if dx * dx + dz * dz < min_d2:
			return true
	return false


## Lazily validates space `i` on first visibility: rejects overlaps with other parked cars, traffic lanes,
## junction turns, and impossible steep wall/stair slopes so cars never spawn intersecting and pile up.
func _validate_space(i: int) -> bool:
	_checked[i] = 1
	var p := _roads.spaces[i]
	var w := _roads.space_ways[i]
	var f := Vector3(w.x, 0.0, w.y).normalized().rotated(Vector3.UP, _yaw_off[i])
	var pr := VehicleFactory.preset_of(_kind[i])
	var hl := float(pr["length"]) * 0.5
	var hw := float(pr["width"]) * 0.5
	var bz := float(pr.get("body_z", 0.0))
	var cx := p.x + f.x * (_pos_off[i] - bz)
	var cz := p.z + f.z * (_pos_off[i] - bz)
	var bkey := Vector2i(floori(cx / ParisRoads.LANE_CELL), floori(cz / ParisRoads.LANE_CELL))
	var segs := _lanes_for_block(bkey)
	var lane_segs: PackedVector3Array = segs[0]
	var lane_grid: Dictionary = segs[1]
	var turn_segs: PackedVector3Array = segs[2]
	var turn_grid: Dictionary = segs[3]
	var lane_lim := hw + 0.80
	var turn_lim := hw + 0.65
	var end_off := maxf(hl - 0.5, 0.0)
	for s: float in [0.0, end_off, -end_off]:
		var sx := cx + f.x * s
		var sz := cz + f.z * s
		if _near_grid_segs(lane_segs, lane_grid, sx, p.y, sz, lane_lim) or _near_grid_segs(turn_segs, turn_grid, sx, p.y, sz, turn_lim):
			return false
	var hl_pad := hl + CLEAR_LEN
	var hw_pad := hw + CLEAR_WID
	var gx := floori(cx / OCC_CELL)
	var gz := floori(cz / OCC_CELL)
	for dz in range(-1, 2):
		for dx in range(-1, 2):
			var list: Variant = _occ.get(Vector2i(gx + dx, gz + dz))
			if list == null:
				continue
			for o: Array in list:
				if absf(float(o[1]) - p.y) > 2.5:
					continue
				var rx: float = float(o[0]) - cx
				var rz: float = float(o[2]) - cz
				if rx * rx + rz * rz > 49.0:
					continue
				var fx2: float = o[3]
				var fz2: float = o[4]
				var hl2: float = o[5]
				var hw2: float = o[6]
				var dot_ff := absf(f.x * fx2 + f.z * fz2)
				var dot_fr := absf(f.x * (-fz2) + f.z * fx2)
				if absf(rx * f.x + rz * f.z) >= hl_pad + hl2 * dot_ff + hw2 * dot_fr:
					continue
				if absf(rx * (-f.z) + rz * f.x) >= hw_pad + hl2 * dot_fr + hw2 * dot_ff:
					continue
				if absf(rx * fx2 + rz * fz2) >= hl2 + hl_pad * dot_ff + hw_pad * dot_fr:
					continue
				if absf(rx * (-fz2) + rz * fx2) >= hw2 + hl_pad * dot_fr + hw_pad * dot_ff:
					continue
				return false
	var q := p + f * _pos_off[i]
	var qy := City.ground_height(q.x, q.z)
	if absf(qy - p.y) < 0.6:
		q.y = qy
	f.y = (City.ground_height(q.x + f.x, q.z + f.z) - City.ground_height(q.x - f.x, q.z - f.z)) * 0.5
	if absf(f.y) > MAX_SLOPE:
		return false
	_store_place(i, q, f)
	var okey := Vector2i(gx, gz)
	var entry := [cx, p.y, cz, f.x, f.z, hl_pad, hw_pad]
	var ob: Variant = _occ.get(okey)
	if ob == null:
		_occ[okey] = [entry]
	else:
		(ob as Array).append(entry)
	return true


## Everything around the player at once, for the start of the game.
func fill() -> void:
	_look_around(1 << 20)


func tick(count: int) -> void:
	if count % 10 == 0:
		_look_around(3)
	for i: int in _real.keys():
		_watch(i)


func _look_around(most: int) -> void:
	var focus := _traffic.focus
	var seen_out2 := (SEEN + 20.0) * (SEEN + 20.0)
	var near2 := NEAR * NEAR
	var detail_in2 := TrafficManager.DETAIL_RANGE * TrafficManager.DETAIL_RANGE
	var detail_out2 := TrafficManager.DETAIL_OUT * TrafficManager.DETAIL_OUT
	var shad_in2 := TrafficManager.SHADOW_REACH * TrafficManager.SHADOW_REACH
	var shad_out2 := (TrafficManager.SHADOW_REACH + 12.0) * (TrafficManager.SHADOW_REACH + 12.0)
	for k in range(_shown.size() - 1, -1, -1):
		var i := _shown[k]
		var d2 := _place[i].origin.distance_squared_to(focus)
		if _state[i] == COPY:
			if d2 > seen_out2:
				_batch[i].remove(-1 - i)
				_drop_shadow(i)
				_state[i] = AWAY
				_shown.remove_at(k)
			elif d2 < near2 and most > 0:
				if _space_blocked(i):
					continue
				most -= 1
				_batch[i].remove(-1 - i)
				_make_real(i)
			else:
				var fleet: TrafficManager.Fleet = _traffic.fleet_of(_kind[i])
				var cur := _batch[i]
				var want: InstanceBatch
				if d2 < (detail_out2 if cur == fleet.detail else detail_in2):
					want = fleet.detail
				elif d2 < (shad_out2 if cur != fleet.distant else shad_in2):
					want = fleet.close
				else:
					want = fleet.distant
				if want != cur:
					cur.remove(-1 - i)
					_copy(i, want)
		elif _state[i] == TAKEN:
			_shown.remove_at(k)
	if _last.distance_squared_to(focus) < 100.0:
		return
	_last = focus
	var seen2 := SEEN * SEEN
	var reach := ceili(SEEN / CELL)
	var c := Vector2i(floori(focus.x / CELL), floori(focus.z / CELL))
	var spaces := _roads.spaces
	for dz in range(-reach, reach + 1):
		for dx in range(-reach, reach + 1):
			var cell_key := c + Vector2i(dx, dz)
			for i: int in _cells.get(cell_key, []):
				if _state[i] == AWAY:
					var d2 := spaces[i].distance_squared_to(focus)
					if d2 < seen2:
						if _checked[i] == 0 and not _validate_space(i):
							_state[i] = TAKEN
							continue
						_ensure_place(i)
						var fleet: TrafficManager.Fleet = _traffic.fleet_of(_kind[i])
						var want := fleet.detail if d2 < detail_in2 else (fleet.close if d2 < shad_in2 else fleet.distant)
						_copy(i, want)
						_state[i] = COPY
						_shown.append(i)


## True when an active physics car already occupies space `i` so we never materialize a solid car inside it.
func _space_blocked(i: int) -> bool:
	var pl := _place[i]
	var pr := VehicleFactory.preset_of(_kind[i])
	var hl := float(pr["length"]) * 0.5 + 0.35
	var hw := float(pr["width"]) * 0.5 + 0.25
	var pos := pl.origin + pl.basis.z * float(pr.get("body_z", 0.0))
	var fwd := -pl.basis.z
	for other in _traffic.cars:
		if absf(other.global_position.y - pos.y) > 2.5:
			continue
		if other.global_position.distance_squared_to(pos) > 42.0:
			continue
		if TrafficManager._boxes_overlap(pos, fwd, hl, hw, other.global_position, other.heading(), other.half_extents.z, other.half_extents.x):
			return true
	return false


## Unlifted road-level transform for MultiMesh car batches (matches Vehicle.body_mesh local.y).
func _copy_place(i: int) -> Transform3D:
	var pl := _place[i]
	return Transform3D(pl.basis, pl.origin - pl.basis.y * VehicleFactory.ride_height(_kind[i]))


func _copy(i: int, to: InstanceBatch) -> void:
	var p := _paint[i]
	var xf := _copy_place(i)
	var fleet: TrafficManager.Fleet = _traffic.fleet_of(_kind[i])
	_batch[i] = to
	to.add(-1 - i, xf, Color(p.r, p.g, p.b, 0.0))
	if to != fleet.distant:
		if _has_shadow[i] == 0:
			fleet.shadow.add(-1 - i, xf, Color.WHITE)
			_has_shadow[i] = 1
	else:
		_drop_shadow(i)


func _drop_shadow(i: int) -> void:
	if _has_shadow[i] == 1:
		_traffic.fleet_of(_kind[i]).shadow.remove(-1 - i)
		_has_shadow[i] = 0


func _make_real(i: int) -> void:
	_drop_shadow(i)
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
		var fleet: TrafficManager.Fleet = _traffic.fleet_of(_kind[i])
		var want := fleet.detail if d2 < TrafficManager.DETAIL_OUT * TrafficManager.DETAIL_OUT else (fleet.close if d2 < TrafficManager.SHADOW_REACH * TrafficManager.SHADOW_REACH else fleet.distant)
		_copy(i, want)
		_state[i] = COPY
		return
	# Wake only when a moving car is actually on a collision course with `v`, never for cars merely passing by.
	for other in _traffic.cars:
		if other != v and _approaching_hit(other, v):
			_let_go(i, v)
			return


## Swept-OBB check: true when `other` is about to collide with static parked car `v` within the next ~0.22 s.
static func _approaching_hit(other: Vehicle, v: Vehicle) -> bool:
	var vel := other.linear_velocity
	var sp2 := vel.length_squared()
	if sp2 < 0.16:
		return false
	var rel := v.global_position - other.global_position
	if absf(rel.y) > 2.5:
		return false
	var sp := sqrt(sp2)
	var horizon := minf(0.22, 0.08 + sp * 0.008)
	var reach := other.half_extents.z + v.half_extents.z + sp * horizon + 0.6
	if rel.length_squared() > reach * reach:
		return false
	var dot := rel.dot(vel)
	var pad := 0.28 if other.controller == null else 0.14
	if dot <= 0.0:
		return TrafficManager._boxes_overlap(other.global_position, other.heading(),
			other.half_extents.z + 0.08, other.half_extents.x + 0.08,
			v.global_position, v.heading(), v.half_extents.z, v.half_extents.x)
	var t := clampf(dot / sp2, 0.0, horizon)
	var pred := other.global_position + vel * t
	return TrafficManager._boxes_overlap(pred, other.heading(),
		other.half_extents.z + pad, other.half_extents.x + pad,
		v.global_position, v.heading(), v.half_extents.z, v.half_extents.x)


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
