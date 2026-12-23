class_name StreetLayout
extends RefCounted
## Where street lamps, signs and furniture stand, for the realistic look. Like City, it
## computes everything from the block's coordinates and runs on worker threads.
##
## A block has four edges, walked clockwise as seen from above. A spot on an edge is
## given by u, the distance from the crossing where the edge starts, and d, the distance
## from the middle of the street. Edge 0 is the north side, 1 east, 2 south, 3 west.
##
## Pedestrians walk between 9.2 and 10.6 m from the middle of the street: whatever stands
## there is in their way, so furniture stays between the curb and MAX_SIDE.

const LAMPS := [11.4, 37.4, 63.4]     ## u of the lamps on every edge. Also in city_light.gdshaderinc.
const LAMP_SIDE := 7.5
const LAMP_HEAD := Vector3(0.0, 7.95, 2.45)   ## Where its light comes from, seen from the lamp's foot.
const STOP_AT := 87.7                 ## The stop sign stands where drivers arrive.
const CURB := 7.75
const MAX_SIDE := 8.95
const TREE_SIDE := 8.2

## Half the room each thing takes along the street (m).
const ROOM := {"bin": 0.45, "hydrant": 0.4, "mailbox": 0.5, "bench": 1.1, "newsbox": 0.7, "bikerack": 1.1}
## What each zone gets, per edge: [kind, chance, how many at most].
const FURNITURE := {
	City.Zone.DOWNTOWN: [["bin", 0.9, 2], ["hydrant", 0.8, 1], ["mailbox", 0.35, 1], ["bench", 0.7, 3], ["newsbox", 0.6, 1], ["bikerack", 0.6, 2]],
	City.Zone.MIDTOWN: [["bin", 0.7, 1], ["hydrant", 0.8, 1], ["mailbox", 0.3, 1], ["bench", 0.4, 2], ["newsbox", 0.3, 1], ["bikerack", 0.4, 1]],
	City.Zone.RESIDENTIAL: [["hydrant", 0.5, 1], ["mailbox", 0.12, 1], ["bin", 0.08, 1]],
	City.Zone.INDUSTRIAL: [["hydrant", 0.6, 1], ["bin", 0.1, 1]],
	City.Zone.PARK: [["bench", 1.0, 3], ["bin", 1.0, 2], ["hydrant", 0.4, 1], ["bikerack", 0.4, 2]],
}


## Direction of an edge, clockwise around the block.
static func along(edge: int) -> Vector3:
	return [Vector3.RIGHT, Vector3.BACK, Vector3.LEFT, Vector3.FORWARD][edge]


## From the street towards the middle of the block.
static func inward(edge: int) -> Vector3:
	return [Vector3.BACK, Vector3.LEFT, Vector3.FORWARD, Vector3.RIGHT][edge]


## A spot on the sidewalk, in world coordinates.
static func spot(b: Vector2i, edge: int, u: float, d: float) -> Vector3:
	var start: Vector2i = b + [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1)][edge]
	return Vector3(start.x * City.BLOCK, City.CURB_H, start.y * City.BLOCK) + along(edge) * u + inward(edge) * d


## Rotation around Y of something whose front (+Z) faces the street.
static func facing_street(edge: int) -> float:
	return PI - edge * PI * 0.5


## Moves a street tree along the edge until it leaves room for the lamps and the stop sign.
static func clear_of_posts(u: float) -> float:
	for at: float in LAMPS:
		if absf(u - at) < 2.4:
			return at + 2.4 * (1.0 if u >= at else -1.0)
	if absf(u - STOP_AT) < 1.8:
		return STOP_AT - 1.8
	return u


## Lamps, signs and furniture of a block: [kind, position (m, world), rotation around Y].
static func props(b: Vector2i) -> Array:
	var out: Array = []
	var zone := City.block_zone(b)
	if zone < 0:
		return out
	var rg := City.rng(b.x, b.y, 53)
	var trees: Array = [[], [], [], []]
	for t: Dictionary in City.block_trees(b):
		if t.has("edge"):
			trees[t["edge"]].append(t["u"])
	for edge in 4:
		var yaw := facing_street(edge)
		for u: float in LAMPS:
			out.append(["lamp", spot(b, edge, u, LAMP_SIDE), yaw])
		out.append(["stop", spot(b, edge, STOP_AT, 7.55), yaw + PI * 0.5])
		var taken: Array = [[STOP_AT, 0.6]]      # [u, half the room]
		for u: float in LAMPS:
			taken.append([u, 0.4])
		for u: float in trees[edge]:
			taken.append([u, 0.7])
		for item: Array in FURNITURE[zone]:
			var kind: String = item[0]
			for i in int(item[2]):
				if rg.randf() > float(item[1]):
					continue
				# Bins and racks belong near the crossings, the rest anywhere.
				var u := rg.randf_range(13.0, 24.0) if kind == "bin" and i == 0 else rg.randf_range(14.0, 84.0)
				u = _free_spot(taken, u, ROOM[kind])
				if u < 0.0:
					continue
				taken.append([u, ROOM[kind]])
				match kind:
					"bench":
						out.append([kind, spot(b, edge, u, 7.85), yaw + PI])     # it faces the sidewalk
					"newsbox":
						out.append([kind, spot(b, edge, u - 0.32, CURB), yaw + PI])
						out.append([kind, spot(b, edge, u + 0.32, CURB), yaw + PI])
					"bikerack":
						out.append([kind, spot(b, edge, u - 0.45, 7.8), yaw + PI * 0.5])
						out.append([kind, spot(b, edge, u + 0.45, 7.8), yaw + PI * 0.5])
					_:
						out.append([kind, spot(b, edge, u, CURB), yaw + PI if kind == "mailbox" else yaw])
	return out


## The first free place at or after `u`, or -1.
static func _free_spot(taken: Array, u: float, room: float) -> float:
	for i in 12:
		var clash := false
		for t: Array in taken:
			if absf(t[0] - u) < float(t[1]) + room + 0.25:
				u = float(t[0]) + float(t[1]) + room + 0.3
				clash = true
				break
		if not clash:
			return u if u < 85.0 else -1.0
	return -1.0


## Collision box of a prop, around its foot.
static func collision_box(kind: String) -> AABB:
	match kind:
		"lamp":
			return AABB(Vector3(-0.12, 0.0, -0.12), Vector3(0.24, 8.0, 0.24))
		"stop":
			return AABB(Vector3(-0.08, 0.0, -0.08), Vector3(0.16, 3.2, 0.16))
		"hydrant":
			return AABB(Vector3(-0.2, 0.0, -0.2), Vector3(0.4, 0.76, 0.4))
		"bin":
			return AABB(Vector3(-0.3, 0.0, -0.3), Vector3(0.6, 0.87, 0.6))
		"bench":
			return AABB(Vector3(-0.88, 0.0, -0.29), Vector3(1.76, 0.86, 0.54))
		"mailbox":
			return AABB(Vector3(-0.27, 0.0, -0.27), Vector3(0.54, 1.3, 0.54))
		"newsbox":
			return AABB(Vector3(-0.26, 0.0, -0.24), Vector3(0.52, 1.2, 0.48))
	return AABB(Vector3(-0.42, 0.0, -0.05), Vector3(0.84, 0.86, 0.1))      # bikerack


## The lamps whose foot is within `reach` of p: their light sources, in world coordinates.
static func lamps_near(p: Vector3, reach: float) -> PackedVector3Array:
	var out := PackedVector3Array()
	var from := City.block_of(p - Vector3(reach, 0.0, reach))
	var to := City.block_of(p + Vector3(reach, 0.0, reach))
	for z in range(from.y, to.y + 1):
		for x in range(from.x, to.x + 1):
			var b := Vector2i(x, z)
			if not City.block_valid(b):
				continue
			for edge in 4:
				var head := spot(b, edge, 0.0, LAMP_SIDE - LAMP_HEAD.z)
				var dir := along(edge)
				for u: float in LAMPS:
					var at := head + dir * u
					if Vector2(at.x - p.x, at.z - p.z).length_squared() < reach * reach:
						out.append(at + Vector3(0.0, LAMP_HEAD.y, 0.0))
	return out


# --- Parks --------------------------------------------------------------------------------------

const PLAZA := 8.5         ## Radius of the paved circle in the middle of a park (m).
const BASIN := 2.6         ## Radius of the fountain or flower bed on it.
const PATH_W := 3.0


## The paths of a park: [from, to, width], relative to the block's north-west corner.
static func paths(b: Vector2i) -> Array:
	if City.block_zone(b) != City.Zone.PARK:
		return []
	var lo := City.LOT_INSET
	var hi := City.BLOCK - lo
	var mid := City.BLOCK * 0.5
	var out: Array = []
	var plan := City.hash3(b.x, b.y, 61) % 3
	if plan != 1:
		out.append([Vector2(lo, mid), Vector2(mid - PLAZA + 0.4, mid), PATH_W])
		out.append([Vector2(mid + PLAZA - 0.4, mid), Vector2(hi, mid), PATH_W])
		out.append([Vector2(mid, lo), Vector2(mid, mid - PLAZA + 0.4), PATH_W])
		out.append([Vector2(mid, mid + PLAZA - 0.4), Vector2(mid, hi), PATH_W])
	if plan != 0:
		var r := (PLAZA - 0.5) * sqrt(0.5)
		for d: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			# It stops where its edges reach the sides of the lot. GroundBuilder adds the tip.
			out.append([Vector2(mid, mid) + d * r, Vector2(mid, mid) + d * (mid - lo - PATH_W * 0.5 * sqrt(0.5)), PATH_W])
	return out


static func has_fountain(b: Vector2i) -> bool:
	return City.hash3(b.x, b.y, 62) % 5 < 3


## False when p (world) is within `margin` of a park's paths or plaza.
static func off_the_paths(b: Vector2i, p: Vector3, margin: float) -> bool:
	var at := Vector2(p.x - b.x * City.BLOCK, p.z - b.y * City.BLOCK)
	if at.distance_to(Vector2.ONE * City.BLOCK * 0.5) < PLAZA + margin:
		return false
	for path: Array in paths(b):
		if Geometry2D.get_closest_point_to_segment(at, path[0], path[1]).distance_to(at) < float(path[2]) * 0.5 + margin:
			return false
	return true


## Benches and bins of a park, away from the street. Same form as props().
static func park_props(b: Vector2i) -> Array:
	var out: Array = []
	if City.block_zone(b) != City.Zone.PARK:
		return out
	var corner := Vector3(b.x * City.BLOCK, City.CURB_H + 0.03, b.y * City.BLOCK)
	var mid := corner + Vector3(City.BLOCK, 0.0, City.BLOCK) * 0.5
	for i in 8:
		# Around the plaza, between the paths, facing the middle.
		var ang := (i + 0.5) * TAU / 8.0
		var dir := Vector3(sin(ang), 0.0, cos(ang))
		out.append(["bench" if i % 4 != 3 else "bin", mid + dir * (PLAZA - 0.9), ang + PI])
	for path: Array in paths(b):
		var from: Vector2 = path[0]
		var to: Vector2 = path[1]
		var t := (to - from).normalized()
		var side := t.orthogonal()
		for k in 2:
			var s := 1.0 if k == 0 else -1.0
			var at := from.lerp(to, 0.35 + 0.3 * k) + side * s * (PATH_W * 0.5 + 0.55)
			# Its front looks at the path.
			out.append(["bench", corner + Vector3(at.x, 0.0, at.y), atan2(-side.x * s, -side.y * s)])
	return out


# --- Factory yards ------------------------------------------------------------------------------

const CONTAINER := Vector3(6.06, 2.59, 2.44)
const CONTAINER_COLORS := [Color(0.45, 0.14, 0.09), Color(0.13, 0.25, 0.42), Color(0.16, 0.33, 0.24),
	Color(0.66, 0.36, 0.12), Color(0.52, 0.53, 0.52), Color(0.36, 0.11, 0.13)]


## Shipping containers beside the warehouses: [lower corner, upper corner, color, seed].
static func containers(b: Vector2i) -> Array:
	var out: Array = []
	if City.block_zone(b) != City.Zone.INDUSTRIAL:
		return out
	var rg := City.rng(b.x, b.y, 67)
	var lo := Vector2(b.x, b.y) * City.BLOCK + Vector2.ONE * City.LOT_INSET
	var hi := lo + Vector2.ONE * City.LOT_SIZE
	for bd: Dictionary in City.block_buildings(b):
		var mn: Vector3 = bd["min"]
		var mx: Vector3 = bd["max"]
		if not bd["collide"] or mn.y > City.CURB_H + 0.01:
			continue
		for side in 4:
			# Only behind the building: trucks need the street side.
			var gap: float = [mn.z - lo.y, hi.y - mx.z, mn.x - lo.x, hi.x - mx.x][side]
			if gap < 10.0 or rg.randf() < 0.35:
				continue
			var long_x := side < 2
			var length := (mx.x - mn.x) if long_x else (mx.z - mn.z)
			var count := mini(floori((length - 1.0) / (CONTAINER.x + 0.35)), 4)
			for i in count:
				if rg.randf() < 0.35:
					continue
				var along_ := 0.5 + i * (CONTAINER.x + 0.35) + rg.randf_range(0.0, 0.25)
				var size := CONTAINER if long_x else Vector3(CONTAINER.z, CONTAINER.y, CONTAINER.x)
				var at: Vector3 = [Vector3(mn.x + along_, 0.0, mn.z - 0.4 - CONTAINER.z), Vector3(mn.x + along_, 0.0, mx.z + 0.4),
					Vector3(mn.x - 0.4 - CONTAINER.z, 0.0, mn.z + along_), Vector3(mx.x + 0.4, 0.0, mn.z + along_)][side]
				at.y = City.CURB_H + 0.02
				for floor_ in rg.randi_range(1, 2):
					out.append([at, at + size, CONTAINER_COLORS[rg.randi_range(0, CONTAINER_COLORS.size() - 1)], rg.randf()])
					at.y += CONTAINER.y
	return out


## Collision boxes, besides the props: [lower corner, upper corner].
static func solids(b: Vector2i) -> Array:
	var out: Array = []
	for c: Array in containers(b):
		out.append([c[0], c[1]])
	if City.block_zone(b) == City.Zone.PARK:
		var mid := City.block_center(b)
		var r := BASIN * 0.88
		out.append([mid + Vector3(-r, 0.0, -r), mid + Vector3(r, City.CURB_H + 0.5, r)])
	return out
