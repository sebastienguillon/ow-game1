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
## Cars that stand at one address only: each in the fitting space nearest to it, and once somebody has taken it, it is gone.
const ONE_OF_A_KIND := [
	["trafic_sos", Vector3(-189.0, 0.0, -2028.0)],    # 17 rue du Faubourg-Montmartre, Paris 9e
	["trafic_sos", Vector3(4985.0, 0.0, 2391.0)],     # the main gate of the zoo of Vincennes
	["mustang_marginal", CanalYard.PARK],             # Le Marginal, 9 TL 75, off rue Louis Girard
]
const AROUND := 60.0            ## They stand no further than this from there (m).

var _traffic: ParisTraffic
var _roads: ParisRoads
var _state := PackedByteArray()
var _checked := PackedByteArray()
var _place_ready := PackedByteArray()
var _has_shadow := PackedByteArray()
var _has_ground := PackedByteArray()
var one_of_a_kind := {}         ## Space -> the kind of ONE_OF_A_KIND that stands there.
var _placed := {}               ## Numbers in ONE_OF_A_KIND that have been given a space, or for which there is none.
var _kind := {}                 ## Space -> VehicleFactory kind (populated lazily while active).
var _paint := {}                ## Space -> Color (populated lazily while active).
var _batch := {}                ## Space -> InstanceBatch (populated lazily while shown as COPY).
var _place := {}                ## Space -> Transform3D (populated lazily while active).
var _yaw_off := {}              ## Space -> float (populated lazily while active).
var _pos_off := {}              ## Space -> float (populated lazily while active).
var _grid: SpatialGrid          ## Flat CSR spatial grid of candidate parking spaces.
var _occ := {}                  ## Vector2i (OCC_CELL) -> PackedFloat32Array of footprints [cx, y, cz, fx, fz, hl, hw].
var _lane_blocks := {}          ## Vector2i (100 m) -> [lane_segs, lane_grid, turn_segs, turn_grid] at OCC_CELL.
var _shown: Array[int] = []     ## Spaces with a copy or a real car.
var _real := {}                 ## Space -> Vehicle
var _movers: Array[Vehicle] = []
var _last := Vector3(INF, 0.0, 0.0)
var _evict_at := Vector3(INF, 0.0, 0.0)
var _spec_rng := RandomNumberGenerator.new()


static func _space_hash(i: int) -> int:
	var h := (i ^ 1984) & 0xFFFFFFFF
	h = ((h ^ (h >> 16)) * 0x45D9F3B) & 0xFFFFFFFF
	h = ((h ^ (h >> 16)) * 0x45D9F3B) & 0xFFFFFFFF
	return (h ^ (h >> 16)) & 0xFFFFFFFF


func _init(traffic: ParisTraffic) -> void:
	_traffic = traffic
	_roads = traffic.roads
	var spaces := _roads.spaces
	var n := spaces.size()
	_state.resize(n)
	_checked.resize(n)
	_place_ready.resize(n)
	_has_shadow.resize(n)
	_has_ground.resize(n)
	for i in _roads.bus_spaces:
		_state[i] = TAKEN
	var inv_cell := 1.0 / CELL
	var full_cut := int(FULL * 4294967295.0)
	var cx := PackedInt32Array()
	var cz := PackedInt32Array()
	var ids := PackedInt32Array()
	cx.resize(n)
	cz.resize(n)
	ids.resize(n)
	var kept := 0
	for i in n:
		if _state[i] == TAKEN or (i < _roads.generated_spaces and _space_hash(i) > full_cut):
			_state[i] = TAKEN
			continue
		var p := spaces[i]
		cx[kept] = floori(p.x * inv_cell)
		cz[kept] = floori(p.z * inv_cell)
		ids[kept] = i
		kept += 1
	cx.resize(kept)
	cz.resize(kept)
	ids.resize(kept)
	_grid = SpatialGrid.build(cx, cz, ids, CELL)
	for station: Dictionary in FireStations.STATIONS:
		for gate: Array in station.clear:
			_keep_clear(gate[0], gate[1])


## Nobody ever parks within `reach` of `at`.
func _keep_clear(at: Vector3, reach: float) -> void:
	var box := _grid.range_for(at.x, at.z, reach)
	for gz in range(box.z, box.w + 1):
		for gx in range(box.x, box.y + 1):
			for idx in range(_grid.at[gz * _grid.cols + gx], _grid.at[gz * _grid.cols + gx + 1]):
				var i := _grid.items[idx]
				if _roads.spaces[i].distance_to(at) < reach and not _roads.bays.has(i):
					_state[i] = TAKEN


## Gives each car of ONE_OF_A_KIND its space as soon as the player comes near, before any space around it is given away.
func _place_the_rare(focus: Vector3) -> void:
	for n in ONE_OF_A_KIND.size():
		var at: Vector3 = ONE_OF_A_KIND[n][1]
		if _placed.has(n) or Vector2(at.x - focus.x, at.z - focus.z).length() > SEEN + AROUND + 20.0:
			continue
		_placed[n] = true
		var close: Array[Array] = []
		var box := _grid.range_for(at.x, at.z, AROUND)
		for gz in range(box.z, box.w + 1):
			for gx in range(box.x, box.y + 1):
				var ci := gz * _grid.cols + gx
				for idx in range(_grid.at[ci], _grid.at[ci + 1]):
					var i := _grid.items[idx]
					var d := Vector2(_roads.spaces[i].x - at.x, _roads.spaces[i].z - at.z).length()
					if d < AROUND and not _roads.bays.has(i) and _state[i] == AWAY and _checked[i] == 0:
						close.append([d, i])
		close.sort()
		for c in close:
			var i: int = c[1]
			one_of_a_kind[i] = ONE_OF_A_KIND[n][0]
			if _validate_space(i):
				break
			one_of_a_kind.erase(i)
			_checked[i] = 0           # an ordinary car may still fit


## Deterministically generates kind, paint, and slight parking jitter for space `i` on first visibility.
func _ensure_spec(i: int) -> void:
	if _kind.has(i):
		return
	_spec_rng.seed = _space_hash(i) ^ 0x517CC1B7
	var p := _roads.spaces[i]
	var kind: String = one_of_a_kind[i] if one_of_a_kind.has(i) else _roads.bays[i] if _roads.bays.has(i) else VehicleFactory.random_kind(_spec_rng, p, "parking")
	_kind[i] = kind
	_paint[i] = VehicleFactory.random_color(kind, _spec_rng)
	var fixed := p == CanalYard.PARK
	_yaw_off[i] = 0.0 if fixed else _spec_rng.randf_range(-0.02, 0.02)
	_pos_off[i] = 0.0 if fixed else _spec_rng.randf_range(-0.25, 0.25)


func _forget_active(i: int) -> void:
	_kind.erase(i)
	_paint.erase(i)
	_batch.erase(i)
	_place.erase(i)
	_yaw_off.erase(i)
	_pos_off.erase(i)
	_place_ready[i] = 0


## Computes and caches the ground-aligned Transform3D of space `i` on first visibility.
func _ensure_place(i: int) -> Transform3D:
	if _place_ready[i] == 0:
		_ensure_spec(i)
		var p := _roads.spaces[i]
		var w := _roads.space_ways[i]
		var f := Vector3(w.x, 0.0, w.y).normalized().rotated(Vector3.UP, float(_yaw_off[i]))
		var q := p + f * float(_pos_off[i])
		var qy := City.ground_height(q.x, q.z)
		if absf(qy - p.y) < 0.6:
			q.y = qy
		f.y = (City.ground_height(q.x + f.x, q.z + f.z) - City.ground_height(q.x - f.x, q.z - f.z)) * 0.5
		_store_place(i, q, f)
	return _place[i]


func _store_place(i: int, q: Vector3, f: Vector3) -> void:
	f = f.normalized() if absf(f.y) < 0.25 else Vector3(f.x, 0.0, f.z).normalized()
	var r := f.cross(Vector3.UP).normalized()
	if i >= _roads.generated_spaces or one_of_a_kind.has(i):
		# These may stand with one side on the curb. Fit the parked body to both wheel tracks.
		var wheels := VehicleFactory._wheel_mounts(VehicleFactory.preset_of(_kind[i]))
		for k in wheels.size():
			var p := q + r * wheels[k].x - f * wheels[k].z
			p.y = City.ground_height(p.x, p.z)
			wheels[k] = p
		q = (wheels[0] + wheels[1] + wheels[2] + wheels[3]) * 0.25
		f = (wheels[0] + wheels[1] - wheels[2] - wheels[3]).normalized()
		var across := (wheels[1] - wheels[0]) + (wheels[3] - wheels[2])
		r = (across - f * across.dot(f)).normalized()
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
	_ensure_spec(i)
	var p := _roads.spaces[i]
	var w := _roads.space_ways[i]
	var f := Vector3(w.x, 0.0, w.y).normalized().rotated(Vector3.UP, float(_yaw_off[i]))
	var pr := VehicleFactory.preset_of(_kind[i])
	var hl := float(pr["length"]) * 0.5
	var hw := float(pr["width"]) * 0.5
	var bz := float(pr.get("body_z", 0.0))
	var cx := p.x + f.x * (float(_pos_off[i]) - bz)
	var cz := p.z + f.z * (float(_pos_off[i]) - bz)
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
			_forget_active(i)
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
			var fp: PackedFloat32Array = list
			for oi in range(0, fp.size(), 7):
				if absf(fp[oi + 1] - p.y) > 2.5:
					continue
				var rx := fp[oi] - cx
				var rz := fp[oi + 2] - cz
				if rx * rx + rz * rz > 49.0:
					continue
				var fx2 := fp[oi + 3]
				var fz2 := fp[oi + 4]
				var hl2 := fp[oi + 5]
				var hw2 := fp[oi + 6]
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
				_forget_active(i)
				return false
	var q := p + f * float(_pos_off[i])
	var qy := City.ground_height(q.x, q.z)
	if absf(qy - p.y) < 0.6:
		q.y = qy
	f.y = (City.ground_height(q.x + f.x, q.z + f.z) - City.ground_height(q.x - f.x, q.z - f.z)) * 0.5
	if absf(f.y) > MAX_SLOPE:
		_forget_active(i)
		return false
	_store_place(i, q, f)
	var okey := Vector2i(gx, gz)
	var ob: PackedFloat32Array = _occ.get(okey, PackedFloat32Array())
	var at := ob.size()
	ob.resize(at + 7)
	ob[at] = cx
	ob[at + 1] = p.y
	ob[at + 2] = cz
	ob[at + 3] = f.x
	ob[at + 4] = f.z
	ob[at + 5] = hl_pad
	ob[at + 6] = hw_pad
	_occ[okey] = ob
	return true


## Everything around the player at once, for the start of the game.
func fill() -> void:
	_look_around(1 << 20, 1 << 20)


func tick(count: int) -> void:
	if count % 10 == 3:
		_look_around(2, 8)
	if not _real.is_empty():
		_movers.clear()
		for other in _traffic.cars:
			if other.linear_velocity.length_squared() >= 0.16:
				_movers.append(other)
		for i: int in _real.keys():
			_watch(i)


func _look_around(most: int, most_validate := 1 << 20) -> void:
	var focus := _traffic.focus
	var seen_out2 := (SEEN + 20.0) * (SEEN + 20.0)
	var near2 := NEAR * NEAR
	var detail_in2 := TrafficManager.DETAIL_RANGE * TrafficManager.DETAIL_RANGE
	var detail_out2 := TrafficManager.DETAIL_OUT * TrafficManager.DETAIL_OUT
	var shad_in2 := TrafficManager.SHADOW_REACH * TrafficManager.SHADOW_REACH
	var shad_out2 := (TrafficManager.SHADOW_REACH + 12.0) * (TrafficManager.SHADOW_REACH + 12.0)
	for k in range(_shown.size() - 1, -1, -1):
		var i := _shown[k]
		var d2 := (_place[i] as Transform3D).origin.distance_squared_to(focus)
		if _state[i] == COPY:
			if d2 > seen_out2:
				(_batch[i] as InstanceBatch).remove(-1 - i)
				_drop_shadow(i)
				_drop_ground(i)
				_state[i] = AWAY
				_shown.remove_at(k)
				_forget_active(i)
			elif d2 < near2 and most > 0:
				if _space_blocked(i):
					continue
				most -= 1
				(_batch[i] as InstanceBatch).remove(-1 - i)
				_batch.erase(i)
				_make_real(i)
			else:
				var fleet: TrafficManager.Fleet = _traffic.fleet_of(_kind[i])
				var cur: InstanceBatch = _batch[i]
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
			_forget_active(i)
	if _last.distance_squared_to(focus) < 100.0:
		return
	if _evict_at.distance_squared_to(focus) > 10000.0:
		_evict_caches(focus)
	_place_the_rare(focus)
	var seen2 := SEEN * SEEN
	var spaces := _roads.spaces
	var box := _grid.range_for(focus.x, focus.z, SEEN)
	var cols := _grid.cols
	var g_at := _grid.at
	var g_items := _grid.items
	var capped := false
	for gz in range(box.z, box.w + 1):
		var row := gz * cols
		for gx in range(box.x, box.y + 1):
			var ci := row + gx
			for idx in range(g_at[ci], g_at[ci + 1]):
				var i := g_items[idx]
				if _state[i] == AWAY:
					var d2 := spaces[i].distance_squared_to(focus)
					if d2 < seen2:
						if _checked[i] == 0:
							if most_validate <= 0:
								capped = true
								continue
							most_validate -= 1
							if not _validate_space(i):
								_state[i] = TAKEN
								continue
						_ensure_place(i)
						var fleet: TrafficManager.Fleet = _traffic.fleet_of(_kind[i])
						var want := fleet.detail if d2 < detail_in2 else (fleet.close if d2 < shad_in2 else fleet.distant)
						_copy(i, want)
						_state[i] = COPY
						_shown.append(i)
	if not capped:
		_last = focus


## Frees distant cached lane-segment blocks and settled overlap cells so exploration RAM stays bounded.
func _evict_caches(focus: Vector3) -> void:
	_evict_at = focus
	var b_lim2 := (SEEN + 220.0) * (SEEN + 220.0)
	for b: Vector2i in _lane_blocks.keys():
		var bx := (b.x + 0.5) * ParisRoads.LANE_CELL - focus.x
		var bz := (b.y + 0.5) * ParisRoads.LANE_CELL - focus.z
		if bx * bx + bz * bz > b_lim2:
			_lane_blocks.erase(b)
	var o_lim2 := (SEEN + 260.0) * (SEEN + 260.0)
	var spaces := _roads.spaces
	var cols := _grid.cols
	var g_at := _grid.at
	var g_items := _grid.items
	for okey: Vector2i in _occ.keys():
		var ox := (okey.x + 0.5) * OCC_CELL
		var oz := (okey.y + 0.5) * OCC_CELL
		var dx := ox - focus.x
		var dz := oz - focus.z
		if dx * dx + dz * dz <= o_lim2:
			continue
		# Safe to evict once no unchecked AWAY space within 16 m could still query this cell.
		var box := _grid.range_for(ox, oz, 16.0)
		var pending := false
		for gz in range(box.z, box.w + 1):
			var row := gz * cols
			for gx in range(box.x, box.y + 1):
				var ci := row + gx
				for idx in range(g_at[ci], g_at[ci + 1]):
					var si := g_items[idx]
					if _state[si] == AWAY and _checked[si] == 0:
						var sp := spaces[si]
						if absf(sp.x - ox) < 16.0 and absf(sp.z - oz) < 16.0:
							pending = true
							break
				if pending:
					break
			if pending:
				break
		if not pending:
			_occ.erase(okey)


## How far one can go to the left (x) and to the right (y) of a line before a parked car is in the way, up to `most` metres. Unlike a look at the bodies, this knows
## the copies too: only the cars next to the player have a body. `way` is flat and of unit length.
func room_beside(from: Vector3, way: Vector3, length: float, most: float) -> Vector2:
	var room := Vector2(most, most)
	var x := from.x + way.x * length * 0.5
	var z := from.z + way.z * length * 0.5
	var reach := length * 0.5 + 3.0
	for gz in range(floori((z - reach) / OCC_CELL), floori((z + reach) / OCC_CELL) + 1):
		for gx in range(floori((x - reach) / OCC_CELL), floori((x + reach) / OCC_CELL) + 1):
			var list: Variant = _occ.get(Vector2i(gx, gz))
			if list == null:
				continue
			var fp: PackedFloat32Array = list
			for oi in range(0, fp.size(), 7):
				if absf(fp[oi + 1] - from.y) > 2.5:
					continue
				var rx := fp[oi] - from.x
				var rz := fp[oi + 2] - from.z
				var dot := absf(fp[oi + 3] * way.x + fp[oi + 4] * way.z)
				var across := absf(fp[oi + 3] * way.z - fp[oi + 4] * way.x)
				var half := fp[oi + 5] * dot + fp[oi + 6] * across
				var along := rx * way.x + rz * way.z
				if along + half < 0.0 or along - half > length:
					continue
				var side := rz * way.x - rx * way.z
				var out := maxf(absf(side) - fp[oi + 5] * across - fp[oi + 6] * dot, 0.0)
				if side > 0.0:
					room.y = minf(room.y, out)
				else:
					room.x = minf(room.x, out)
	return room


## True when an active physics car already occupies space `i` so we never materialize a solid car inside it.
func _space_blocked(i: int) -> bool:
	var pl: Transform3D = _place[i]
	var pr := VehicleFactory.preset_of(_kind[i])
	var hl := float(pr["length"]) * 0.5 + 0.35
	var hw := float(pr["width"]) * 0.5 + 0.25
	var pos := pl.origin + pl.basis.z * float(pr.get("body_z", 0.0))
	var fwd := -pl.basis.z
	for other in _traffic.cars:
		if absf(other.global_position.y - pos.y) > 2.5:
			continue
		if other.global_position.distance_squared_to(pos) > pow(hl + other.furthest() + 1.5, 2.0):
			continue
		if other.overlaps(pos, fwd, hl, hw):
			return true
	return false


## Unlifted road-level transform for MultiMesh car batches (matches Vehicle.body_mesh local.y).
func _copy_place(i: int) -> Transform3D:
	var pl: Transform3D = _place[i]
	return Transform3D(pl.basis, pl.origin - pl.basis.y * VehicleFactory.ride_height(_kind[i]))


func _copy(i: int, to: InstanceBatch) -> void:
	var p: Color = _paint[i]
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
	if to == fleet.detail:
		if _has_ground[i] == 0:
			_traffic.car_grounds.add(-1 - i, xf, fleet.ground_data)
			_has_ground[i] = 1
	else:
		_drop_ground(i)


func _drop_shadow(i: int) -> void:
	if _has_shadow[i] == 1:
		_traffic.fleet_of(_kind[i]).shadow.remove(-1 - i)
		_has_shadow[i] = 0


func _drop_ground(i: int) -> void:
	if _has_ground[i] == 1:
		_traffic.car_grounds.remove(-1 - i)
		_has_ground[i] = 0


func _make_real(i: int) -> void:
	_drop_shadow(i)
	_drop_ground(i)
	var pl: Transform3D = _place[i]
	var v := _traffic.borrow_vehicle(_kind[i], _paint[i])
	v.place(pl.origin, -pl.basis.z)
	v.global_transform = pl
	v.reset_physics_interpolation()
	v.reset_inputs(true)
	v.stand_still(true)
	_real[i] = v
	_state[i] = REAL


## Gives the car of a space back when the player is far, and lets it go when someone drives it away or hits it.
func _watch(i: int) -> void:
	var v: Vehicle = _real[i]
	if v.controller != null or v.occupied or v.claimed:
		_let_go(i, v)
		return
	var d2 := (_place[i] as Transform3D).origin.distance_squared_to(_traffic.focus)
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
	for other in _movers:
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
	var reach := other.furthest() + v.half_extents.z + sp * horizon + 0.6
	if rel.length_squared() > reach * reach:
		return false
	var dot := rel.dot(vel)
	var pad := 0.28 if other.controller == null else 0.14
	if other.rear != null and TrafficManager._boxes_overlap(other.rear.pos + vel * minf(horizon, 0.1), other.rear.fwd,
			other.rear.half_length + 0.1, other.rear.half_width + pad, v.global_position, v.heading(), v.half_extents.z, v.half_extents.x):
		return true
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
	_forget_active(i)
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
