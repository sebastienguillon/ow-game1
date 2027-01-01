class_name UnderSkin
extends RefCounted
## The walls, floors and vaults of what lies below the ground, as a worker thread draws them (UnderStation, RailTunnel): a surface for under.gdshader with the light of the lamps worked out
## at each of its corners, and the triangles that people and the camera run into. All places count from the same origin.

enum { PLAIN, TILE, MOUTON, FLAT, UPRIGHT, PAINT, ASPHALT, STEP, STONES, STEEL, SHEETS, NORD, SLABS }      ## Parts of under.gdshader.

const CELL := 1.6                         ## The light is worked out every so many metres.
const RISER := 0.17
const SPRING := 1.92                      ## Of a corridor: so high its walls are (m),
const ROUND := 0.36                       ## and its vault rises by this much of half its width.
const PLINTH := 0.14
const BELOW := 0.22                       ## Walls go on so far below the floor: steps lie in there.
const FEW := 7                            ## Pieces of a vault.
const MOST := 2.0                         ## The brightest that a corner can say.

const FLOOR_TINT := Color(0.115, 0.112, 0.106)
const PLINTH_TINT := Color(0.050, 0.050, 0.048)
const STEP_TINT := Color(0.215, 0.205, 0.185)

var v := PackedVector3Array()
var n := PackedVector3Array()
var c := PackedColorArray()
var uv := PackedVector2Array()
var uv2 := PackedVector2Array()
var i := PackedInt32Array()
var hits := PackedVector3Array()

var lamps := PackedVector3Array()         ## Of the room that is being drawn,
var strong := 2.2                         ## how strong they are,
var least := 0.20                         ## and what comes back from its walls.
var risers := STEP_TINT * 0.62            ## The colour of what is upright in stairs.
var bars := 0.0                           ## That of the bars between sheets of metal (BARS in under.gdshader).


## The light at a place that looks along `normal`.
func glow(p: Vector3, normal: Vector3) -> float:
	var out := least * (0.90 + 0.10 * normal.y)
	for q in lamps:
		var d := q - p
		var e := d.length_squared()
		if e < 100.0:
			var far := sqrt(e + 0.01)
			# They hang under a reflector: little of their light goes up.
			var down := 0.22 + 0.78 * smoothstep(-0.25, 0.45, d.y / far)
			out += strong * down * (0.20 + 0.80 * maxf(normal.dot(d) / far, 0.0)) / (e + 0.9)
	return out


func _corner(p: Vector3, normal: Vector3, tint: Color, part: int, at: Vector2, more: float) -> void:
	v.append(p)
	n.append(normal)
	c.append(Color(tint.r, tint.g, tint.b, clampf(glow(p, normal) / MOST, 0.0, 1.0)))
	uv.append(at)
	uv2.append(Vector2(part, bars if part == SHEETS else more))


## A flat piece a, b, c, d, whose front looks along `hint`, in cells. at: the place of each corner in the pattern (m). `more`: a number for the shader.
func patch(a: Vector3, b: Vector3, e: Vector3, d: Vector3, hint: Vector3, tint: Color, part: int, at: PackedVector2Array, more := 0.0, cell := CELL) -> void:
	var across := (e - a).cross(d - b)
	if across.length_squared() < 0.0000001:
		return
	var normal := across.normalized()
	var turned := normal.dot(hint) < 0.0
	if turned:
		normal = -normal
	var nu := maxi(ceili(maxf(a.distance_to(b), d.distance_to(e)) / cell), 1)
	var nv := maxi(ceili(maxf(a.distance_to(d), b.distance_to(e)) / cell), 1)
	var first := v.size()
	for y in nv + 1:
		var g := float(y) / nv
		for x in nu + 1:
			var f := float(x) / nu
			_corner(a.lerp(b, f).lerp(d.lerp(e, f), g), normal, tint, part, at[0].lerp(at[1], f).lerp(at[3].lerp(at[2], f), g), more)
	for y in nv:
		for x in nu:
			var q := first + y * (nu + 1) + x
			_two(q, q + 1, q + nu + 2, q + nu + 1, turned)


## Two triangles. a, b, c, d go round them; without `turned` their front is where that looks counterclockwise.
func _two(a: int, b: int, e: int, d: int, turned: bool) -> void:
	for q: int in ([a, b, e, a, e, d] if turned else [a, e, b, a, d, e]):
		i.append(q)


## The same for whoever runs into it. No cells.
func wall(a: Vector3, b: Vector3, e: Vector3, d: Vector3, hint: Vector3) -> void:
	solid(hits, a, b, e, d, hint)


static func solid(to: PackedVector3Array, a: Vector3, b: Vector3, e: Vector3, d: Vector3, hint: Vector3) -> void:
	var normal := (e - a).cross(d - b)
	if normal.length_squared() < 0.0000001:
		return
	to.append_array(PackedVector3Array([a, b, e, a, e, d]) if normal.dot(hint) < 0.0 else PackedVector3Array([a, e, b, a, d, e]))


func both(a: Vector3, b: Vector3, e: Vector3, d: Vector3, hint: Vector3, tint: Color, part: int, at: PackedVector2Array, more := 0.0, cell := CELL) -> void:
	patch(a, b, e, d, hint, tint, part, at, more, cell)
	wall(a, b, e, d, hint)


## A grid of corners with a normal each, `wide` of them in a row. Its front is where those look.
func sheet(p: PackedVector3Array, normals: PackedVector3Array, at: PackedVector2Array, wide: int, tint: Color, part: int) -> void:
	var first := v.size()
	for k in p.size():
		_corner(p[k], normals[k], tint, part, at[k], 0.0)
	for y in p.size() / wide - 1:
		for x in wide - 1:
			var q := y * wide + x
			var turned := (p[q + wide + 1] - p[q]).cross(p[q + wide] - p[q + 1]).dot(normals[q] + normals[q + wide + 1]) < 0.0
			_two(first + q, first + q + 1, first + q + wide + 1, first + q + wide, turned)


## How high a corridor is at z: along the edges of its vault, not the curve that these follow, or walls and vault don't meet.
static func arch(z: float, half: float) -> float:
	var u := clampf(z / half, -1.0, 1.0)
	var k := mini(floori(acos(-u) / PI * FEW), FEW - 1)
	var a := PI * k / FEW
	var b := PI * (k + 1) / FEW
	return SPRING + ROUND * half * lerpf(sin(a), sin(b), clampf((u + cos(a)) / (cos(a) - cos(b)), 0.0, 1.0))


## A corridor along the middle of its floor, from one wall that it is let into to another. `first` and `last` are the ways of those walls, seen towards the left of whoever goes in there.
## Pieces of the path steeper than 1 : 4 are stairs.
func corridor(path: PackedVector3Array, half: float, first: Vector3, last: Vector3, tint: Color, part: int) -> void:
	var lefts := PackedVector3Array()
	for k in path.size() - 1:
		var way := Vector3(path[k + 1].x - path[k].x, 0.0, path[k + 1].z - path[k].z).normalized()
		lefts.append(Vector3(way.z, 0.0, -way.x))
	# At each point, the way from the middle to the left wall.
	var across := PackedVector3Array()
	for k in path.size():
		var a := first if k == 0 else (last if k == path.size() - 1 else lefts[k - 1] + lefts[k]).normalized()
		var left := lefts[mini(k, lefts.size() - 1)]
		across.append(a * half / maxf(a.dot(left), 0.35) if a.dot(left) > 0.0 else -a * half / maxf(-a.dot(left), 0.35))
	var shape := PackedVector2Array([Vector2(1.0, PLINTH), Vector2(1.0, SPRING)])
	var looks := PackedVector2Array([Vector2(-1.0, 0.0), Vector2(-1.0, 0.0)])
	for k in range(1, FEW + 1):
		var angle := PI * k / FEW
		shape.append(Vector2(cos(angle), SPRING + ROUND * half * sin(angle)))
		looks.append(-Vector2(cos(angle) * ROUND, sin(angle)).normalized())
	shape.append(Vector2(-1.0, PLINTH))
	looks.append(Vector2(1.0, 0.0))
	var rows := PackedFloat32Array([PLINTH])
	for k in range(1, shape.size()):
		rows.append(rows[-1] + Vector2((shape[k].x - shape[k - 1].x) * half, shape[k].y - shape[k - 1].y).length())
	var far := 0.0
	for k in path.size() - 1:
		var a := path[k]
		var b := path[k + 1]
		var long := Vector2(b.x - a.x, b.z - a.z).length()
		if long < 0.001:
			continue
		var left := lefts[k]
		var steps := maxi(ceili(long / CELL), 1)
		var p := PackedVector3Array()
		var normals := PackedVector3Array()
		var at := PackedVector2Array()
		var wide := shape.size()
		for j in steps + 1:
			var f := float(j) / steps
			var middle := a.lerp(b, f)
			var o := across[k].lerp(across[k + 1], f)
			for q in wide:
				p.append(middle + o * shape[q].x + Vector3.UP * shape[q].y)
				normals.append(left * looks[q].x + Vector3.UP * looks[q].y)
				at.append(Vector2(far + f * long, rows[q]))
		sheet(p, normals, at, wide, tint, part)
		var low := Vector3.DOWN * BELOW
		for q in wide - 1:
			wall(a + across[k] * shape[q].x + Vector3.UP * shape[q].y, b + across[k + 1] * shape[q].x + Vector3.UP * shape[q].y, b + across[k + 1] * shape[q + 1].x + Vector3.UP * shape[q + 1].y,
				a + across[k] * shape[q + 1].x + Vector3.UP * shape[q + 1].y, -(left * (shape[q].x + shape[q + 1].x) + Vector3.UP * (0.0 if q == 0 or q == wide - 2 else 1.0)))
		for side: float in [-1.0, 1.0]:
			var u := PackedVector2Array([Vector2(far, 0.0), Vector2(far + long, 0.0), Vector2(far + long, PLINTH), Vector2(far, PLINTH)])
			var o0 := across[k] * side
			var o1 := across[k + 1] * side
			patch(a + o0 + low, b + o1 + low, b + o1 + Vector3.UP * PLINTH, a + o0 + Vector3.UP * PLINTH, left * -side, PLINTH_TINT, PLAIN, u)
			wall(a + o0 + low, b + o1 + low, b + o1 + Vector3.UP * PLINTH, a + o0 + Vector3.UP * PLINTH, left * -side)
		if absf(b.y - a.y) > 0.25 * long:
			flight(a, b, across[k], across[k + 1], long)
		else:
			both(a + across[k], b + across[k + 1], b - across[k + 1], a - across[k], Vector3.UP, FLOOR_TINT, ASPHALT, _plan(a + across[k], b + across[k + 1], b - across[k + 1], a - across[k]))
		far += long


static func _plan(a: Vector3, b: Vector3, e: Vector3, d: Vector3) -> PackedVector2Array:
	return PackedVector2Array([Vector2(a.x, a.z), Vector2(b.x, b.z), Vector2(e.x, e.z), Vector2(d.x, d.z)])


## Stairs from a to b, up or down, `first` and `last` to the left of the middle there. A ramp through the middle of the steps is what one walks on.
func flight(a: Vector3, b: Vector3, first: Vector3, last: Vector3, long: float) -> void:
	var count := maxi(roundi(absf(b.y - a.y) / RISER), 1)
	var down := b.y < a.y
	var way := Vector3(b.x - a.x, 0.0, b.z - a.z) / long
	var tread := long / count
	var wide := first.length() * 2.0
	for k in count:
		var y0 := lerpf(a.y, b.y, float(k) / count)
		var y1 := lerpf(a.y, b.y, float(k + 1) / count)
		var p := Vector3(a.x, y1, a.z) + way * tread * k
		var q := p + way * tread
		var u := first.lerp(last, float(k) / count)
		var w := first.lerp(last, float(k + 1) / count)
		var edge := PackedVector2Array([Vector2(0.0, tread), Vector2(0.0, 0.0), Vector2(wide, 0.0), Vector2(wide, tread)])
		if not down:
			edge = PackedVector2Array([Vector2(0.0, 0.0), Vector2(0.0, tread), Vector2(wide, tread), Vector2(wide, 0.0)])
		patch(p + u, q + w, q - w, p - u, Vector3.UP, STEP_TINT, STEP, edge, 0.0, 2.2)
		var lower := Vector3.UP * (y0 - y1)
		patch(p + u, p - u, p - u + lower, p + u + lower, way if down else -way, risers, PLAIN, edge, 0.0, 2.2)
	var half := Vector3.UP * RISER * (-0.5 if down else 0.5)
	wall(a + first + half, b + last + half, b - last + half, a - first + half, Vector3.UP)
	# It goes on a little behind the last step, so that nobody stumbles.
	var more := way * 0.35
	wall(b + last, b + last + more, b - last + more, b - last, Vector3.UP)


## An upright wall from p along `way`, `long` metres of it, as high as `top` says at each place, seen from where `hint` looks. Each of `holes`: its middle along the wall, half its width there, how
## high its floor lies above that of the wall, and half the width of the corridor behind it, whose vault it follows, or 0 and how high it is. `bends`: where else `top` has a corner.
func pierced(p: Vector3, way: Vector3, long: float, top: Callable, hint: Vector3, holes: Array, tint: Color, part: int, plinth := true, bends := PackedFloat32Array()) -> void:
	var cuts := PackedFloat32Array([0.0, long])
	cuts.append_array(bends)
	for k in range(1, ceili(long / CELL)):
		cuts.append(long * k / ceili(long / CELL))
	for h: Array in holes:
		for k in FEW + 1:
			cuts.append(h[0] - h[1] * cos(PI * k / FEW))
	cuts.sort()
	for k in cuts.size() - 1:
		var a := cuts[k]
		var b := cuts[k + 1]
		if b - a < 0.0001 or a < -0.001 or b > long + 0.001:       # narrow ones count, too: left out, they were a slit beside a door (Exelmans)
			continue
		var foot := Vector2.ZERO
		var solid := true                     # there is a wall from the floor on
		var m := (a + b) * 0.5
		for h: Array in holes:
			if absf(m - h[0]) < h[1]:
				var z0: float = clampf((a - h[0]) / h[1], -1.0, 1.0)
				var z1: float = clampf((b - h[0]) / h[1], -1.0, 1.0)
				foot = Vector2(h[2] + (arch(z0 * h[3], h[3]) if h[3] > 0.0 else h[4]), h[2] + (arch(z1 * h[3], h[3]) if h[3] > 0.0 else h[4]))
				solid = false
				if h[2] > 0.05:
					# Its threshold lies higher than the floor.
					_upright(p, way, a, b, Vector2.ZERO, Vector2(h[2], h[2]), hint, tint, part)
		var high := Vector2(top.call(a), top.call(b))
		if solid and plinth:
			_upright(p, way, a, b, Vector2(-0.02, -0.02), Vector2(PLINTH, PLINTH), hint, PLINTH_TINT, PLAIN)
			foot = Vector2(PLINTH, PLINTH)
		foot = foot.min(high)
		if high.x - foot.x > 0.002 or high.y - foot.y > 0.002:
			_upright(p, way, a, b, foot, high, hint, tint, part)


func _upright(p: Vector3, way: Vector3, a: float, b: float, low: Vector2, high: Vector2, hint: Vector3, tint: Color, part: int) -> void:
	both(p + way * a + Vector3.UP * low.x, p + way * b + Vector3.UP * low.y, p + way * b + Vector3.UP * high.y, p + way * a + Vector3.UP * high.x, hint, tint, part,
		PackedVector2Array([Vector2(a, low.x), Vector2(b, low.y), Vector2(b, high.y), Vector2(a, high.x)]))


func commit() -> ArrayMesh:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = v
	arrays[Mesh.ARRAY_NORMAL] = n
	arrays[Mesh.ARRAY_COLOR] = c
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_TEX_UV2] = uv2
	arrays[Mesh.ARRAY_INDEX] = i
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh
