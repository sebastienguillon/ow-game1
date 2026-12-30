class_name ParisPosters
## Posters on hoardings, the painted panels around a building site, as one saw them all over Paris.
##
## A hoarding is drawn into the mesh of its chunk (stand_in), so it costs nothing more to draw and can be seen from as far as the houses. Its posters belong to
## the chunk's detail (build): the picture in a wooden frame, under a floodlight.
## Pictures lie in assets/posters, with the proportions of PICTURE. The tests _check_hoardings and _check_poster look at all of them.

## "line": the front of the hoarding on the ground, from left to right as one looks at it. Both ends touch a house.
## "seams": where two panels meet, by face, in meters from its left end. "posters": on which face, how far its middle is from the left end, and the picture.
const HOARDINGS := [
	{
		# As in a film of 1982: the poster hangs on the side of the avenue, and the hoarding turns into the cut-off corner to the right of it.
		"name": "34 avenue Montaigne, 8e",
		"line": [Vector3(-2857.99, 4.335, -1420.68), Vector3(-2858.09, 4.355, -1420.80), Vector3(-2861.60, 4.345, -1418.10), Vector3(-2861.60, 4.40, -1413.10), Vector3(-2860.85, 4.395, -1413.06)],
		"seams": [[], [1.15, 3.13], [2.5], []],
		"paint": Color(0.25, 0.34, 0.42),
		"posters": [[1, 2.20, "res://assets/posters/sos_detresse_amitie.webp"]],
	},
]

const HEIGHT := 3.3                       ## Of a hoarding above the highest point of its line (m).
const THICK := 0.05
const GAP := 0.04                         ## Between the panels and the sidewalk. A base board closes it from behind.
const SEAM := 0.014                       ## Not black, or it looks dashed at a steep angle.
const PICTURE := Vector2(3.16, 2.70)      ## What one sees of the paper.
const FOOT := 0.275                       ## Its lower edge above the sidewalk.
const FRAME := 0.045                      ## Width of the battens around it.
const PROUD := 0.055                      ## How far they stand off the panels...
const PAPER := 0.016                      ## ...and the paper.
const ROOM := 0.85                        ## A footpath keeps this far from a hoarding, as from the houses.

const PAINT := 0.35                       ## Roughness: the panels shine a little.
const DARK := Color(0.02, 0.022, 0.025, 1.0)
const FAR_PICTURE := Color(0.035, 0.035, 0.035, 1.0)      ## What a poster looks like before the detail is there.
const WOOD := Color(0.56, 0.49, 0.35)
const EDGE := Color(0.64, 0.57, 0.43)      ## The cut side of the battens, towards the picture.
const BLACK := Color(0.025, 0.025, 0.027)

## Kinds in poster.gdshader (UV2.x). UV2.y is the roughness.
enum { PRINT, PAINTED, LENS }

static var _shader: Shader
static var _glow: Shader
static var _sample: ArrayMesh             ## Keeps the shaders ready: the first poster must not hold up a frame.
## Path -> Texture2D, loaded at the start (4.5 MB each). What a worker thread loads with load() is never let go again (Godot 4.8).
static var _pictures := {}


static func warm_up() -> void:
	if _sample == null:
		_shader = load("res://shaders/poster.gdshader")
		_glow = load("res://shaders/poster_glow.gdshader")
		_sample = _poster(null, Rect2(-2.0, 0.0, 4.0, HEIGHT), Color.WHITE)
		for h: Dictionary in HOARDINGS:
			for poster: Array in h["posters"]:
				_pictures[poster[2]] = load(poster[2])


static func in_chunk(key: Vector2i) -> Array:
	return HOARDINGS.filter(func(h: Dictionary) -> bool: return City.chunk_of(h["line"][1]) == key)


## A place on face `f` of a hoarding, `u` from its left end: x runs to the right as one looks at it, z towards the one who looks.
static func on_face(h: Dictionary, f: int, u: float) -> Transform3D:
	var a: Vector3 = h["line"][f]
	var b: Vector3 = h["line"][f + 1]
	var t := Vector3(b.x - a.x, 0.0, b.z - a.z)
	var at := a.lerp(b, u / t.length())
	t = t.normalized()
	return Transform3D(Basis(t, Vector3.UP, t.cross(Vector3.UP)), at)


static func top_of(h: Dictionary) -> float:
	var y := -INF
	for p: Vector3 in h["line"]:
		y = maxf(y, p.y)
	return y + HEIGHT


## Puts the hoardings of a chunk into what its file holds: triangles to see and to run into. Runs on worker threads.
static func stand_in(key: Vector2i, d: Dictionary) -> void:
	for h: Dictionary in in_chunk(key):
		var seen := MeshBuilder.new()
		var solid := MeshBuilder.new()
		var shift := Vector3(key.x, 0.0, key.y) * -City.CHUNK
		_panels(h, shift, seen, solid)
		for poster: Array in h["posters"]:
			var at := on_face(h, poster[0], poster[1]).translated(shift)
			var half := PICTURE.x * 0.5 + FRAME * 0.5
			_quad(seen, at, [Vector3(-half, FOOT - FRAME * 0.5, 0.007), Vector3(half, FOOT - FRAME * 0.5, 0.007), Vector3(half, FOOT + PICTURE.y + FRAME * 0.5, 0.007),
				Vector3(-half, FOOT + PICTURE.y + FRAME * 0.5, 0.007)], Vector3.BACK, FAR_PICTURE, Vector2(0.8, ParisDetail.PAINTED))
		seen.add_to_chunk(d)
		solid.add_to_hits(d["hit"])


static func _panels(h: Dictionary, shift: Vector3, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var line: Array = h["line"]
	var top := top_of(h) + shift.y
	var paint: Color = h["paint"]
	var painted := Vector2(PAINT, ParisDetail.PAINTED)
	# The back of the panels: the same line, THICK further in, mitred at the corners.
	var inner := []
	for i in line.size():
		var n0 := on_face(h, maxi(i - 1, 0), 0.0).basis.z
		var n1 := on_face(h, mini(i, line.size() - 2), 0.0).basis.z
		var p: Vector3 = line[i]
		inner.append(p - (n0 + n1) / (1.0 + n0.dot(n1)) * THICK)
	for f in line.size() - 1:
		var at := on_face(h, f, 0.0)
		var n := at.basis.z
		var a: Vector3 = line[f] + shift
		var b: Vector3 = line[f + 1] + shift
		var a1: Vector3 = inner[f] + shift
		var b1: Vector3 = inner[f + 1] + shift
		var up := func(p: Vector3) -> Vector3: return Vector3(p.x, top, p.z)
		var length := Vector2(b.x - a.x, b.z - a.z).length()
		var stops := [0.0]
		stops.append_array(h["seams"][f])
		stops.append(length)
		for k in stops.size() - 1:
			# No two panels were painted on the same day.
			var tone := 1.0 + 0.05 * sin(f * 2.4 + k * 1.9)
			var p := a.lerp(b, (stops[k] + (SEAM * 0.5 if k > 0 else 0.0)) / length) + Vector3.UP * GAP
			var q := a.lerp(b, (stops[k + 1] - (SEAM * 0.5 if k < stops.size() - 2 else 0.0)) / length) + Vector3.UP * GAP
			seen.add_quad(p, q, up.call(q), up.call(p), n, Color(paint.r * tone, paint.g * tone, paint.b * tone, 1.0),
				Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, painted)
			if k > 0:
				var s := a.lerp(b, (stops[k] - 0.03) / length) - n * 0.012
				var e := a.lerp(b, (stops[k] + 0.03) / length) - n * 0.012
				seen.add_quad(s, e, up.call(e), up.call(s), n, Color(paint.r * 0.35, paint.g * 0.35, paint.b * 0.35, 1.0), Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, painted)
		var down := Vector3.DOWN * 0.15
		var lift := Vector3.UP * (GAP + 0.02)
		for face: Array in [
				[a1 + down, b1 + down, b1 + lift, a1 + lift, n, DARK],                                      # the base board
				[a1 + down, b1 + down, up.call(b1), up.call(a1), -n, Color(0.20, 0.15, 0.10, 1.0)],         # bare wood behind
				[up.call(a), up.call(b), up.call(b1), up.call(a1), Vector3.UP, Color(paint.r, paint.g, paint.b, 1.0)]]:
			seen.add_quad(face[0], face[1], face[2], face[3], face[4], face[5], Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2(0.6, ParisDetail.PAINTED))
		solid.add_quad(a + down, b + down, up.call(b), up.call(a), n, Color.WHITE)
		solid.add_quad(up.call(a), up.call(b), up.call(b1), up.call(a1), Vector3.UP, Color.WHITE)


## Adds the posters of a chunk to its detail. Runs on worker threads.
static func build(key: Vector2i, d: ChunkDetail) -> void:
	for h: Dictionary in in_chunk(key):
		for poster: Array in h["posters"]:
			var at := on_face(h, poster[0], poster[1]).translated(-d.origin)
			var length := on_face(h, poster[0], 0.0).origin.distance_to(h["line"][poster[0] + 1])
			var face := Rect2(-poster[1], 0.0, length, top_of(h) - d.origin.y - at.origin.y)
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = _poster(_pictures[poster[2]], face, h["paint"])
			mm.instance_count = 1
			mm.set_instance_transform(0, at)
			mm.custom_aabb = at * AABB(Vector3(face.position.x, 0.0, -0.1), Vector3(face.size.x, face.size.y + 0.1, 0.6))
			d.batches.append([mm, false])


## A framed picture with its lamp, and the lamplight on the panels around it (`face`), in the space of on_face().
static func _poster(picture: Texture2D, face: Rect2, paint: Color) -> ArrayMesh:
	var b := MeshBuilder.new()
	var here := Transform3D.IDENTITY
	var half := PICTURE.x * 0.5
	var top := FOOT + PICTURE.y
	# The paper goes on a little under the frame.
	var o := Vector2.ONE * 0.006 / PICTURE
	b.add_quad(Vector3(-half - 0.006, FOOT - 0.006, PAPER), Vector3(half + 0.006, FOOT - 0.006, PAPER), Vector3(half + 0.006, top + 0.006, PAPER), Vector3(-half - 0.006, top + 0.006, PAPER),
		Vector3.BACK, Color.WHITE, Vector2(-o.x, 1.0 + o.y), Vector2(1.0 + o.x, 1.0 + o.y), Vector2(1.0 + o.x, -o.y), -o, Vector2(PRINT, 0.0))
	# The battens, from the panel over their front to behind the paper: [how far outside the picture, how far off the panel, colour of the way there].
	var profile := [[FRAME, -0.01, WOOD], [FRAME, PROUD - 0.003, WOOD], [FRAME - 0.003, PROUD, WOOD], [0.002, PROUD, WOOD], [0.0, PROUD - 0.002, EDGE], [0.0, PAPER - 0.006, EDGE]]
	for i in range(1, profile.size()):
		_ring(b, profile[i - 1], profile[i])
	# A small floodlight on a thin arm.
	var metal := Vector2(PAINTED, 0.5)
	var lamp := lamp_at()
	var arm := lamp.y + 0.17
	_block(b, here, Vector3(-0.012, arm - 0.012, 0.0), Vector3(0.012, arm + 0.012, lamp.z + 0.012), BLACK, metal)
	_block(b, here, Vector3(-0.04, arm - 0.06, -0.002), Vector3(0.04, arm + 0.06, 0.010), BLACK, metal)
	_block(b, here, Vector3(-0.012, lamp.y + 0.06, lamp.z - 0.012), Vector3(0.012, arm - 0.012, lamp.z + 0.012), BLACK, metal)
	var tilt := Transform3D(Basis(Vector3.RIGHT, LEAN), lamp)
	_block(b, tilt, Vector3(-0.095, 0.0, -0.05), Vector3(0.095, 0.08, 0.05), BLACK, metal)
	for x: float in [-0.066, -0.022, 0.022, 0.066]:
		_block(b, tilt, Vector3(x - 0.006, 0.08, -0.04), Vector3(x + 0.006, 0.105, 0.04), BLACK, metal)
	_quad(b, tilt, [Vector3(-0.085, -0.002, -0.04), Vector3(0.085, -0.002, -0.04), Vector3(0.085, -0.002, 0.04), Vector3(-0.085, -0.002, 0.04)], Vector3.DOWN, Color.WHITE, Vector2(LENS, 0.2))
	var m := ShaderMaterial.new()
	m.shader = _shader
	m.set_shader_parameter("picture", picture)
	m.set_shader_parameter("lamp", lamp)
	var mesh := b.commit(null, m)
	var light := MeshBuilder.new()
	light.add_quad(Vector3(face.position.x, GAP, 0.005), Vector3(face.end.x, GAP, 0.005), Vector3(face.end.x, face.end.y, 0.005), Vector3(face.position.x, face.end.y, 0.005), Vector3.BACK, Color(paint.r, paint.g, paint.b))
	var g := ShaderMaterial.new()
	g.shader = _glow
	g.set_shader_parameter("lamp", lamp)
	return light.commit(mesh, g)


const LEAN := 0.75                        ## The lamp looks down and back at the picture.


static func lamp_at() -> Vector3:
	return Vector3(0.0, FOOT + PICTURE.y - 0.02, 0.52)


## One band of the frame around the picture, mitred at the corners.
static func _ring(b: MeshBuilder, p: Array, q: Array) -> void:
	var middle := Vector3(0.0, FOOT + PICTURE.y * 0.5, 0.0)
	for side: Vector2 in [Vector2.DOWN, Vector2.RIGHT, Vector2.UP, Vector2.LEFT]:
		var on := Vector2(-side.y, side.x)
		var corners := []
		for k: Array in [[p, -1.0], [p, 1.0], [q, 1.0], [q, -1.0]]:
			var c: Vector2 = (side + on * k[1]) * (PICTURE * 0.5 + Vector2.ONE * k[0][0])
			corners.append(middle + Vector3(c.x, c.y, k[0][1]))
		var n: Vector3 = (Vector3(side.x, side.y, 0.0) * (q[1] - p[1]) + Vector3.BACK * (p[0] - q[0])).normalized()
		_quad(b, Transform3D.IDENTITY, corners, n, q[2], Vector2(PAINTED, 0.55))


static func _block(b: MeshBuilder, at: Transform3D, lo: Vector3, hi: Vector3, color: Color, uv2: Vector2) -> void:
	var middle := (lo + hi) * 0.5
	var half := (hi - lo) * 0.5
	for axis in 3:
		var u := Vector3.ZERO
		var v := Vector3.ZERO
		u[(axis + 1) % 3] = half[(axis + 1) % 3]
		v[(axis + 2) % 3] = half[(axis + 2) % 3]
		for way: float in [-1.0, 1.0]:
			var n := Vector3.ZERO
			n[axis] = way
			var c := middle + n * half[axis]
			_quad(b, at, [c - u - v, c + u - v, c + u + v, c - u + v], n, color, uv2)


static func _quad(b: MeshBuilder, at: Transform3D, p: Array, n: Vector3, color: Color, uv2: Vector2) -> void:
	b.add_quad(at * p[0], at * p[1], at * p[2], at * p[3], at.basis * n, color, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, uv2)


# --- The footpaths --------------------------------------------------------------------------------

## The footpaths of the map lead along the houses. Moves those that a hoarding is in the way of, a few points of `walk` each.
static func clear_paths(roads: ParisRoads) -> void:
	for h: Dictionary in HOARDINGS:
		var line := outline(h)
		var close := roads.links_near(h["line"][1], 25.0)
		# Moving a point brings its other link closer or further away, so this takes a few rounds.
		for turn in 24:
			var moved := false
			for l in close:
				if roads.links[l + 2] >= 0:
					continue
				var a := roads.walk[roads.links[l]]
				var b := roads.walk[roads.links[l + 1]]
				var push := _push(line, a, b)
				if push.length() > 0.005:
					moved = true
					roads.walk[roads.links[l]] = a + push
					roads.walk[roads.links[l + 1]] = b + push
			if not moved:
				break


## The front of a hoarding from above.
static func outline(h: Dictionary) -> PackedVector2Array:
	var out := PackedVector2Array()
	for p: Vector3 in h["line"]:
		out.append(Vector2(p.x, p.z))
	return out


## How far a footpath from a to b must move to keep ROOM from the line.
static func _push(line: PackedVector2Array, a: Vector2, b: Vector2) -> Vector2:
	var best := ROOM
	var out := Vector2.ZERO
	for i in line.size() - 1:
		var q := Geometry2D.get_closest_points_between_segments(a, b, line[i], line[i + 1])
		var n := Vector2(line[i].y - line[i + 1].y, line[i + 1].x - line[i].x).normalized()        # outwards
		var gap := q[0].distance_to(q[1])
		var way := (q[0] - q[1]) / gap if gap > 0.02 else n
		if gap < best:
			best = gap
			out = way * (ROOM - gap)
	# A path that crosses the line, or lies behind it, goes to the front.
	for i in line.size() - 1:
		var on := (line[i + 1] - line[i]).normalized()
		var n := Vector2(-on.y, on.x)
		for p: Vector2 in [a, b]:
			var along := (p - line[i]).dot(on)
			var off := (p - line[i]).dot(n)
			if along > 0.0 and along < line[i].distance_to(line[i + 1]) and off < 0.0 and off > -1.5:
				return n * (ROOM - off)
	return out
