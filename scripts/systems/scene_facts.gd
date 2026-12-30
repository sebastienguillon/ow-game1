class_name SceneFacts
extends RefCounted
## What somebody who only sees a picture of the game needs to know about it: where it was taken, what stands in the middle of it, which cars are in view and
## in which version, and how to get the same view again. DebugShot writes it below the picture and into a file beside it.
##
## Nothing here runs unless a picture is taken.

const L93 := Vector3(652000.0, 28.0, 6861800.0)      ## tools/paris works in Lambert 93: X = x + 652000, Y = 6861800 - z, altitude = y + 28.
const BEHIND := 1500.0          ## The middle of the picture is looked for up to this far (m).
const SOLID := 400.0            ## The other points only as far as there is something to collide with (m).
const GRID := Vector2i(16, 9)   ## So many places all over the picture get their coordinates.
const IN_VIEW := 140.0          ## Cars up to here are listed (m)...
const MOST := 14                ## ...the nearest of them.
const COMPASS: Array[String] = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]


## Everything about this moment. `size`: that of the picture, in pixels. What is too far away to collide with is left to look_far().
static func collect(game: Node, size: Vector2i) -> Dictionary:
	var camera: Camera3D = game.rig.camera
	var body: Node3D = game.vehicle if game.vehicle != null else game.player
	var at := body.global_position
	var eye := camera.global_position
	var turn := camera.global_basis.get_euler()
	var out := {
		"about": "Metres; x: east, y: up, z: south. Yaw and pitch in degrees: yaw 0 looks north, 90 west. Pixels from the top left corner of the picture.",
		"taken": Time.get_datetime_string_from_system(),
		"size": [size.x, size.y],
		"version": version(),
		"player": _player(game, at),
		"place": place(at),
		"camera": {"at": _v(eye), "yaw": snappedf(rad_to_deg(turn.y), 0.01), "pitch": snappedf(rad_to_deg(turn.x), 0.01), "fov": snappedf(camera.fov, 0.01),
			"looks": compass(-camera.global_basis.z), "above_ground": snappedf(eye.y - City.ground_height(eye.x, eye.z), 0.01)},
	}
	var cars := _cars(game, camera, size)
	out["aim"] = _aim(game, camera, cars)
	if City.paris != null:
		out["lane"] = _lane(at)
	out["cars"] = cars.slice(0, MOST).map(_plain_car)
	out["points"] = _points(camera, size)
	# What stands before the world, and hides the middle of it.
	var menu: PauseMenu = game.pause_menu
	out["covered_by"] = "the command line" if game.command_line.visible else "" if not menu.visible else "the city map" if menu.city_map.visible else "a menu"
	out["game"] = {
		"clock": game.tod.clock_text(), "hour": snappedf(game.tod.hour, 0.01), "fps": Engine.get_frames_per_second(),
		"draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		"video_memory_mb": roundi(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1e6),
		"cars": game.traffic.drivers.size(), "cars_with_a_body": game.traffic.cars.size(), "people": game.peds.alive,
		"chunks": game.chunks.chunks.size(), "chunks_on_their_way": game.chunks.pending(), "paused": game.get_tree().paused,
		"graphics_card": RenderingServer.get_video_adapter_name(), "log": OS.get_user_data_dir().path_join("logs/godot.log"),
	}
	out["again"] = again(out)
	return out


## The lines below the picture: [what, text].
static func lines(f: Dictionary) -> Array:
	var p: Dictionary = f["player"]
	var w: Dictionary = f["place"]
	var c: Dictionary = f["camera"]
	var g: Dictionary = f["game"]
	var out := [["Player", "%s   %s" % [_xyz(p["at"]), p["does"]]]]
	var where: PackedStringArray = []
	for key: String in ["street", "district", "near"]:
		if not String(w.get(key, "")).is_empty():
			where.append(w[key])
	if w.has("lambert93"):
		where.append("sheet %s, chunk %s" % [w["sheet"], w["chunk"]])
		where.append("Lambert 93: %.1f, %.1f, altitude %.1f m" % w["lambert93"])
	out.append(["Place", "  |  ".join(where)])
	out.append(["Camera", "%s   looks %s   yaw %.1f, pitch %.1f, field of view %.0f" % [_xyz(c["at"]), c["looks"], c["yaw"], c["pitch"], c["fov"]]])
	if String(f["covered_by"]).is_empty():
		out.append(["Centre  +", _aim_text(f["aim"])])
	else:
		out.append(["Centre", "covered by %s   (behind it: %s)" % [f["covered_by"], _aim_text(f["aim"])]])
	if f.has("lane"):
		var l: Dictionary = f["lane"]
		out.append(["Lane", "%d, %.1f m from the player: %.0f of %.0f m, goes %s to junction %d%s" % [l["lane"], l["distance"], l["along"], l["length"], l["goes"], l["to_junction"],
			"  |  ring road" if l["ring"] else ""]])
	var cars: PackedStringArray = []
	for q: Dictionary in (f["cars"] as Array).slice(0, 4):
		cars.append("%s, %s, %.0f m (%d, %d)" % [q["name"], q["version"], q["distance"], q["pixel"][0], q["pixel"][1]])
	if not cars.is_empty():
		out.append(["Cars", "  |  ".join(cars)])
	out.append(["Game", "%s   %s   %d x %d   %d fps, %d draw calls   %s" % [g["clock"], String(f["taken"]).replace("T", " "), f["size"][0], f["size"][1], g["fps"], g["draw_calls"], f["version"]]])
	out.append(["Again", f["again"]])
	return out


# --- Where ---------------------------------------------------------------------------------------

## What the tools and the player call a place.
static func place(at: Vector3) -> Dictionary:
	if City.paris == null:
		return {"block": str(City.block_of(at)), "chunk": _pair(City.chunk_of(at))}
	var map := City.paris
	var side := map.sheet_size()
	var out := {
		"street": map.street_name(at), "district": ParisDistricts.title(ParisDistricts.at(at)), "near": "",
		"sheet": _pair(Vector2i(floori((at.x - map.corner.x) / side.x), floori((at.z - map.corner.y) / side.y))), "chunk": _pair(City.chunk_of(at)),
		"lambert93": [snappedf(L93.x + at.x, 0.01), snappedf(L93.z - at.z, 0.01), snappedf(at.y + L93.y, 0.01)],
		"on_the_map": map.holds(at.x, at.z),
	}
	var best := 400.0
	for places: Dictionary in [CityMap.PLACES, CityMap.LOCAL_PLACES]:
		for called: String in places:
			var d := Vector2(at.x, at.z).distance_to(places[called])
			if d < best:
				best = d
				out["near"] = "%d m from %s" % [roundi(d), called]
	return out


static func _player(game: Node, at: Vector3) -> Dictionary:
	var out := {"at": _v(at), "above_ground": snappedf(at.y - City.ground_height(at.x, at.z), 0.01)}
	var v: Vehicle = game.vehicle
	if v == null:
		out["does"] = "on foot%s" % (", faces " + compass(-(game.player as Player).visual.global_basis.z) if game.player.visual != null else "")
		return out
	out["car"] = _car(v.preset, v.paint)
	out["kmh"] = roundi(v.linear_velocity.length() * 3.6)
	out["faces"] = compass(v.heading())
	out["yaw"] = _yaw(v.global_transform)
	out["flies"] = v.flight != null
	out["does"] = "%s the %s (%s, %s) at %d km/h, faces %s%s" % ["flies" if v.flight != null else "drives", out["car"]["name"], v.preset, out["car"]["paint"], out["kmh"], out["faces"],
		"" if v.grounded_wheels == 4 or v.flight != null else ", %d wheels on the ground" % v.grounded_wheels]
	return out


static func _lane(at: Vector3) -> Dictionary:
	var r := City.paris.roads
	var near := r.nearest(at)
	var on := r.place_on(near[0], near[1])
	return {"lane": near[0], "along": snappedf(near[1], 0.1), "length": snappedf(r.length_of(near[0]), 0.1), "distance": snappedf(near[2], 0.1), "goes": compass(on[1]),
		"from_junction": r.arm_node[r.lane_from[near[0]]], "to_junction": r.arm_node[r.lane_to[near[0]]], "ring": r.on_ring(near[0])}


# --- What is in the picture ----------------------------------------------------------------------

## What the middle of the picture shows. Cars and people without a body are looked for one by one.
static func _aim(game: Node, camera: Camera3D, cars: Array) -> Dictionary:
	var eye := camera.global_position
	var way := -camera.global_basis.z
	var hit := _look(camera, eye, way, SOLID)
	var out := {"found": false, "distance": INF}
	if not hit.is_empty():
		out = _place_hit(hit["position"], hit["normal"], eye)
	for c: Dictionary in cars:
		# A car with a body has a shape that the line hit or missed. The others are boxes.
		var d := INF if c["body"] else _enters(c["box"], eye, way)
		if c["body"] and hit.get("collider") == c["is"]:
			d = out["distance"] - 0.001
		if d < out["distance"]:
			out = {"found": true, "distance": d, "what": "car", "car": _plain_car(c)}
			out["at"] = _v(eye + way * d)
	for i in PhoneBooths.around(eye, PhoneBooths.FAR) if City.paris != null else PackedInt32Array():
		if game.booths.broken.has(i):
			continue
		var d := _enters([PhoneBooths.stand_of(i), AABB(Vector3(-PhoneModel.HALF, 0.0, -PhoneModel.HALF), Vector3(PhoneModel.HALF * 2.0, PhoneModel.HEIGHT, PhoneModel.HALF * 2.0))], eye, way)
		if d < out["distance"] + 0.05:      # it is a little smaller than what stops a car
			out = {"found": true, "distance": d, "what": "booth", "booth": i, "at": _v(eye + way * d)}
	var crowd: PedestrianManager = game.peds
	for i in crowd.state.size():
		if crowd.state[i] == PedestrianManager.FREE:
			continue
		var stands := Transform3D(Basis(), crowd.pos[i])
		var d := _enters([stands, AABB(Vector3(-0.35, 0.0, -0.35), Vector3(0.7, 1.8, 0.7))], eye, way)
		if d < out["distance"]:
			var look := crowd._view.look_of(i)
			out = {"found": true, "distance": d, "what": "person", "person": Person.PEOPLE[Wardrobe.model_of(look)], "look": look, "at": _v(eye + way * d)}
	return out


## Looks for what one cannot collide with, in the files of the map: whatever is far away, and famous buildings, which are solid only up to 14 m above the ground.
## `sight`: the line of sight, see sight_of(). Takes up to a second: for a worker thread.
static func look_far(f: Dictionary, sight: Dictionary) -> void:
	if City.paris == null:
		return
	if not f["aim"]["found"]:
		_look_in_chunks(f, sight["eye"], sight["way"])
	_look_at_famous(f, sight["eye"], sight["way"], sight["famous"])


static func sight_of(game: Node) -> Dictionary:
	var camera: Camera3D = game.rig.camera
	var eye := camera.global_position
	var way := -camera.global_basis.z
	return {"eye": eye, "way": way, "famous": game.around.landmarks_on(eye, eye + way * BEHIND) if game.around != null else PackedInt32Array()}


static func _look_at_famous(f: Dictionary, eye: Vector3, way: Vector3, famous: PackedInt32Array) -> void:
	var aim: Dictionary = f["aim"]
	# The wall one collides with stands a little beside the one that is drawn.
	var best: float = aim["distance"] + (0.0 if aim.has("what") else 1.0) if aim["found"] else BEHIND
	for k in famous:
		var d := ParisMap.read("landmark_%d.bin" % k)
		var origin: Vector3 = d["origin"][0]
		var points: PackedVector3Array = d["v"]
		var index: PackedInt32Array = d["i"]
		for t in range(0, index.size(), 3):
			var a := points[index[t]]
			var b := points[index[t + 1]]
			var c := points[index[t + 2]]
			var there: Variant = Geometry3D.ray_intersects_triangle(eye - origin, way, a, b, c)
			if there != null and (eye - origin).distance_to(there) < best:
				best = (eye - origin).distance_to(there)
				var normal := (c - a).cross(b - a).normalized()
				f["aim"] = _place_hit(eye + way * best, normal if normal.dot(way) < 0.0 else -normal, eye)
				f["aim"]["landmark"] = "landmark_%d.bin" % k


static func _look_in_chunks(f: Dictionary, eye: Vector3, way: Vector3) -> void:
	var side := int(City.CHUNK / ParisChunks.HIT_CELL)
	var last := Vector2i(1 << 30, 0)
	var hits: Array[PackedVector3Array] = []
	var tried := {}
	var best := BEHIND
	var normal := Vector3.UP
	var d := 0.0
	while d < best + ParisChunks.HIT_CELL:
		var p := eye + way * d
		d += ParisChunks.HIT_CELL * 0.4
		if way.y > 0.0 and p.y > 260.0:
			break
		var k := City.chunk_of(p)
		if not City.paris.has_chunk(k):
			continue
		if k != last:
			last = k
			hits = ParisChunks._hits(ParisMap.read_chunk(k))
		var origin := Vector3(k.x * City.CHUNK, 0.0, k.y * City.CHUNK)
		var square := Vector2i(((Vector2(p.x, p.z) - Vector2(origin.x, origin.z)) / ParisChunks.HIT_CELL).floor())
		# A triangle belongs to the square of its middle: the ones beside it can reach into the way, too.
		for j in range(maxi(square.y - 1, 0), mini(square.y + 2, side)):
			for i in range(maxi(square.x - 1, 0), mini(square.x + 2, side)):
				var cell := Vector4i(k.x, k.y, i, j)
				if tried.has(cell):
					continue
				tried[cell] = true
				var faces := hits[j * side + i]
				for t in range(0, faces.size(), 3):
					var there: Variant = Geometry3D.ray_intersects_triangle(eye - origin, way, faces[t], faces[t + 1], faces[t + 2])
					if there == null:
						continue
					var far := (eye - origin).distance_to(there)
					var out := (faces[t + 2] - faces[t]).cross(faces[t + 1] - faces[t]).normalized()
					if far < best and out.dot(way) < 0.0:
						best = far
						normal = out
	if best < BEHIND:
		f["aim"] = _place_hit(eye + way * best, normal, eye)


## A place where a line of sight ends at the ground or at a wall.
static func _place_hit(p: Vector3, normal: Vector3, eye: Vector3) -> Dictionary:
	var out := {"found": true, "distance": eye.distance_to(p), "at": _v(p), "normal": _v(normal)}
	if City.paris != null:
		out["lambert93"] = [snappedf(L93.x + p.x, 0.01), snappedf(L93.z - p.z, 0.01), snappedf(p.y + L93.y, 0.01)]
		out["chunk"] = _pair(City.chunk_of(p))
	out["level"] = normal.y > 0.7
	if not out["level"]:
		out["faces"] = compass(normal)
	return out


## Adds what only the main thread may ask for: the height of the ground, and the names of places.
static func finish(f: Dictionary) -> void:
	var aim: Dictionary = f["aim"]
	if not aim["found"]:
		aim["distance"] = -1.0      # JSON knows no infinity
		return
	aim["distance"] = snappedf(aim["distance"], 0.01)
	if aim.has("what"):
		return
	var p := Vector3(aim["at"][0], aim["at"][1], aim["at"][2])
	aim["above_ground"] = snappedf(p.y - City.ground_height(p.x, p.z), 0.01)
	aim["what"] = "wall" if not aim["level"] else "ground" if absf(aim["above_ground"]) < 0.4 else "floor or roof"
	if City.paris == null:
		return
	if aim.has("landmark"):
		aim["what"] = "famous building"
		aim["near"] = place(p)["near"]
	elif aim["what"] == "ground":
		aim["what"] = ["ground (stone or asphalt)", "ground (gravel)", "ground (grass)"][City.paris.floor_at(p)]
	aim["street"] = City.paris.street_name(p)


## The coordinates of places all over the picture: [pixel x, pixel y, x, y, z, what it is]. Only where there is something to collide with.
static func _points(camera: Camera3D, size: Vector2i) -> Array:
	var out := []
	var eye := camera.global_position
	var up := tan(deg_to_rad(camera.fov) * 0.5)
	for j in GRID.y:
		for i in GRID.x:
			var pixel := Vector2(i + 0.5, j + 0.5) / Vector2(GRID) * Vector2(size)
			var on := (pixel - Vector2(size) * 0.5) / (size.y * 0.5) * up
			var hit := _look(camera, eye, (camera.global_basis * Vector3(on.x, -on.y, -1.0)).normalized(), SOLID)
			if hit.is_empty():
				continue
			var p: Vector3 = hit["position"]
			var what := "car" if hit["collider"] is Vehicle else "level" if hit["normal"].y > 0.7 else "wall"
			out.append([roundi(pixel.x), roundi(pixel.y), snappedf(p.x, 0.01), snappedf(p.y, 0.01), snappedf(p.z, 0.01), what])
	return out


static func _look(camera: Camera3D, eye: Vector3, way: Vector3, reach: float) -> Dictionary:
	return camera.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(eye, eye + way * reach, Layers.WORLD | Layers.VEHICLES))


# --- Cars ----------------------------------------------------------------------------------------

## The cars in the picture, the nearest first: moving, parked, and the player's.
static func _cars(game: Node, camera: Camera3D, size: Vector2i) -> Array:
	var out := []
	var tm: TrafficManager = game.traffic
	for ai in tm.drivers:
		if ai.vehicle == null:
			var version := "mid" if ai.rail == ai.fleet.detail else "far" if ai.rail == ai.fleet.close else "tiny"
			_add_car(out, camera, size, ai.kind, ai.paint, ai.rail_transform(), version, {"does": "drives", "kmh": roundi(ai.speed * 3.6), "body": false}, ai)
	for v in tm.cars:
		if not v.is_inside_tree():
			continue
		var does := "the player's" if v == game.vehicle else "drives" if v.controller != null else "stands"
		_add_car(out, camera, size, v.preset, v.paint, v.on_road(), "", {"does": does, "kmh": roundi(v.linear_velocity.length() * 3.6), "body": true, "is": v}, v.controller)
	if City.paris != null:
		var parking := (tm as ParisTraffic).parking
		for i in parking._shown:
			if parking._state[i] == ParisParking.COPY:
				var fleet := tm.fleet_of(parking._kind[i])
				var version := "mid" if parking._batch[i] == fleet.detail else "far" if parking._batch[i] == fleet.close else "tiny"
				_add_car(out, camera, size, parking._kind[i], parking._paint[i], parking._copy_place(i), version, {"does": "parked", "space": i, "body": false}, null)
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["distance"] < b["distance"])
	return out


## `on`: its place on the road, `version`: which of its meshes is drawn. A car with a body chooses that by its distance.
static func _add_car(out: Array, camera: Camera3D, size: Vector2i, kind: String, paint: Color, on: Transform3D, version: String, more: Dictionary, driver: AIDriver) -> void:
	var p := VehicleFactory.preset_of(kind)
	var tall := float(p["clearance"]) + float(p["body_h"]) + maxf(p.get("cabin_h", 0.0), p.get("box_h", 0.0))
	var middle := on * Vector3(0.0, tall * 0.5, float(p.get("body_z", 0.0)))
	var far := camera.global_position.distance_to(middle)
	if far > IN_VIEW or not camera.is_position_in_frustum(middle):
		return
	var sight := PhysicsRayQueryParameters3D.create(camera.global_position, middle, Layers.WORLD)
	if not camera.get_world_3d().direct_space_state.intersect_ray(sight).is_empty():
		return
	if version.is_empty():
		version = "near" if far < VehicleFactory.MID_RANGE else "mid" if far < VehicleFactory.DETAIL_RANGE else "far"
	var pixel := camera.unproject_position(middle) / camera.get_viewport().get_visible_rect().size * Vector2(size)
	var car := _car(kind, paint)
	car.merge({"version": version, "distance": snappedf(far, 0.1), "pixel": [roundi(pixel.x), roundi(pixel.y)], "at": _v(on.origin), "faces": compass(-on.basis.z), "yaw": _yaw(on)})
	car.merge(more)
	if driver != null:
		car["waits"] = snappedf(driver.wait_time, 0.1)
		if City.paris != null:
			car["lane"] = driver.lane
	var wide := float(p["width"])
	var long := float(p["length"])
	car["box"] = [on, AABB(Vector3(-wide * 0.5, 0.0, float(p.get("body_z", 0.0)) - long * 0.5), Vector3(wide, tall, long))]
	out.append(car)


static func _car(kind: String, paint: Color) -> Dictionary:
	var hex := "#" + paint.to_html(false)
	var at: int = (VehicleFactory.PALETTES.get(kind, []) as Array).find(paint)
	return {"kind": kind, "name": VehicleFactory.display_name(kind), "paint": hex if at < 0 else "%s %s" % [VehicleFactory.PAINT_NAMES[kind][at], hex], "hex": hex}


static func _plain_car(c: Dictionary) -> Dictionary:
	var out := c.duplicate()
	out.erase("box")
	out.erase("is")
	return out


## How far a line of sight goes before it enters a box ([its place, its AABB]), or INF.
static func _enters(box: Array, eye: Vector3, way: Vector3) -> float:
	var back := (box[0] as Transform3D).affine_inverse()
	var from := back * eye
	if (box[1] as AABB).has_point(from):
		return INF      # the camera is in it
	var at: Variant = (box[1] as AABB).intersects_ray(from, back.basis * way)
	return INF if at == null else ((box[0] as Transform3D) * (at as Vector3)).distance_to(eye)


# --- The same view again -------------------------------------------------------------------------

## Options that put the player there again, with the camera where it was (see Game).
static func again(f: Dictionary) -> String:
	var at: Array = f["player"]["at"]
	var c: Dictionary = f["camera"]
	var out := "--at=%.2f,%.2f --view=%.2f,%.2f,%.2f,%.2f,%.2f,%.2f --hour=%.2f" % [at[0], at[2], c["at"][0], c["at"][1], c["at"][2], c["yaw"], c["pitch"], c["fov"], f["game"]["hour"]]
	if f["player"].has("car"):
		out += " --car=%s --paint=%s" % [f["player"]["car"]["kind"], String(f["player"]["car"]["hex"]).trim_prefix("#")]
		if not f["player"]["flies"]:      # a flight goes on by itself, and one can't begin in the middle of it
			out += " --drive=%.2f,%.2f,%.2f,%.1f" % [at[0], at[1], at[2], f["player"]["yaw"]]
	return out if City.paris != null else out + " --city=invented"


## The commit and the branch the game runs from. Read from git's own files: starting git takes longer, and it may not be there.
static func version() -> String:
	var dir := ProjectSettings.globalize_path("res://.git")
	if FileAccess.file_exists(dir):      # a worktree: the file says where its folder is
		var to := FileAccess.get_file_as_string(dir).trim_prefix("gitdir:").strip_edges()
		dir = to if to.is_absolute_path() else dir.get_base_dir().path_join(to)
	if not FileAccess.file_exists(dir.path_join("HEAD")):
		return "exported game"
	var head := FileAccess.get_file_as_string(dir.path_join("HEAD")).strip_edges()
	if not head.begins_with("ref:"):
		return head.left(9)
	var ref := head.trim_prefix("ref:").strip_edges()
	var common := dir
	if FileAccess.file_exists(dir.path_join("commondir")):
		common = dir.path_join(FileAccess.get_file_as_string(dir.path_join("commondir")).strip_edges()).simplify_path()
	var commit := ""
	if FileAccess.file_exists(common.path_join(ref)):
		commit = FileAccess.get_file_as_string(common.path_join(ref))
	elif FileAccess.file_exists(common.path_join("packed-refs")):
		for line in FileAccess.get_file_as_string(common.path_join("packed-refs")).split("\n"):
			if line.ends_with(" " + ref):
				commit = line
	return "%s %s" % [commit.left(9), ref.trim_prefix("refs/heads/")]


# --- Words and numbers ---------------------------------------------------------------------------

static func compass(way: Vector3) -> String:
	return COMPASS[posmod(roundi(atan2(way.x, -way.z) / (PI / 4.0)), 8)]


static func _aim_text(a: Dictionary) -> String:
	if not a["found"]:
		return "nothing solid within %d m" % int(BEHIND)
	var out := "%s   %.1f m away" % [_xyz(a["at"]), a["distance"]]
	match String(a["what"]):
		"car":
			var c: Dictionary = a["car"]
			out += "   %s (%s, %s), version %s, %s%s" % [c["name"], c["kind"], c["paint"], c["version"], c["does"], " at %d km/h" % c["kmh"] if c.get("kmh", 0) > 0 else ""]
			if c.get("waits", 0.0) > 1.0:
				out += ", has waited for %d s" % roundi(c["waits"])
			return out + (", lane %d" % c["lane"] if c.has("lane") else "")
		"person":
			return out + "   %s, look %d" % [a["person"], a["look"]]
		"booth":
			return out + "   telephone booth %d" % a["booth"]
	out += "   " + a["what"]
	if a.has("faces"):
		out += " that faces %s" % a["faces"]
	if absf(a["above_ground"]) >= 0.4:
		out += ", %.1f m above the ground" % a["above_ground"]
	for key: String in ["landmark", "near", "street"]:
		if not String(a.get(key, "")).is_empty():
			out += "   " + a[key]
	return out


static func _yaw(on: Transform3D) -> float:
	return snappedf(rad_to_deg(on.basis.get_euler().y), 0.1)


static func _xyz(a: Array) -> String:
	return "x %.2f  y %.2f  z %.2f" % a


static func _v(p: Vector3) -> Array:
	return [snappedf(p.x, 0.01), snappedf(p.y, 0.01), snappedf(p.z, 0.01)]


## As in the names of the map's files.
static func _pair(at: Vector2i) -> String:
	return "%d_%d" % [at.x, at.y]
