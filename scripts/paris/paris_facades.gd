class_name ParisFacades
extends RefCounted
## The measures of a facade: how many bays and floors, where the door and the shops are.
## Both versions of a wall use them: flat (paris_wall.gdshader) and modelled (ParisDetail).

const FOUNDATION := 0.7         ## Walls go this deep below the lowest ground next to them.

## Styles of buildings, as in tools/paris/buildings.py.
enum { OLD, RESTORATION, HAUSSMANN, MODERN, MONUMENT, INTERWAR }
const BAY := [2.35, 2.5, 2.75, 3.0, 4.2, 2.9]      ## Usual distance between windows (m), by style.

# The numbers of a wall in a chunk's file: both ends (x, y of the ground, z), on a street or not, its building.
const WALL := 8
# Those of a building: height of its ground floor and gutter, height of the ground floor, number and height
# of the others, style, seed, kind of roof, tint, height of the roof.
const HOME := 12

var a := Vector3.ZERO           ## Left end, seen from outside, on the ground.
var b := Vector3.ZERO
var length := 0.0
var along := Vector3.RIGHT
var out := Vector3.BACK
var street := false
var base := 0.0                 ## Height of the ground floor's floor.
var eave := 0.0
var first := 0.0                ## Height of the ground floor...
var each := 0.0                 ## ...and of the others.
var floors := 0
var style := OLD
var seed_ := 0
var roof := 0
var rise := 0.0
var tint := Color.WHITE
var bays := 0
var bay := 0.0                  ## Width of a bay.
var shops := false
var door := -1                  ## Which bay has the door.


func read(walls: PackedFloat32Array, i: int, homes: PackedFloat32Array) -> void:
	i *= WALL
	a = Vector3(walls[i], walls[i + 1], walls[i + 2])
	b = Vector3(walls[i + 3], walls[i + 4], walls[i + 5])
	street = walls[i + 6] > 0.5
	along = Vector3(b.x - a.x, 0.0, b.z - a.z)
	length = along.length()
	along /= length
	out = Vector3(-along.z, 0.0, along.x)
	var h := int(walls[i + 7]) * HOME
	base = homes[h]
	eave = homes[h + 1]
	first = homes[h + 2]
	floors = int(homes[h + 3])
	each = homes[h + 4]
	style = int(homes[h + 5])
	seed_ = int(homes[h + 6])
	roof = int(homes[h + 7])
	tint = Color(homes[h + 8], homes[h + 9], homes[h + 10])
	rise = homes[h + 11]
	var blind := style == MONUMENT and floors == 0 and length < 12.0      # fountains, statues
	bays = 0 if blind or length < 1.7 or eave - base < 2.4 else maxi(roundi(length / BAY[style]), 1)
	bay = length / bays if bays > 0 else 0.0
	shops = street and length > 3.4 and style != MONUMENT and first > 3.0 and (seed_ * 7) % 10 < (4 if style == MODERN else 7)
	door = (seed_ * 13 + int(length)) % bays if street and bays > 1 else -1


## Makes the front of a house end above this height, wherever the ground on that side lies higher than the house's floor: on a slope it goes on below the street, and into the métro. Its lowest storeys go and the windows of
## the others stay where they are. It gets a row of its own in `homes`, because the other walls of the house keep theirs.
static func lift(d: Dictionary, wall: int, above: float) -> void:
	var walls: PackedFloat32Array = d["walls"]
	var homes: PackedFloat32Array = d["homes"]
	var i := wall * WALL
	var h := int(walls[i + 7]) * HOME
	var home := homes.slice(h, h + HOME)
	while home[0] - FOUNDATION < above and home[3] >= 1.0:
		home[0] += home[2]
		home[2] = home[4]
		home[3] -= 1.0
	if home[0] - FOUNDATION < above:
		home[0] = minf(above + FOUNDATION, home[1] - 1.0)
	walls[i + 7] = homes.size() / HOME
	homes.append_array(home)
	for k: int in [1, 4]:
		walls[i + k] = maxf(walls[i + k], above + FOUNDATION)
	d["walls"] = walls
	d["homes"] = homes


## What paris_wall.gdshader needs besides the measures.
func code() -> float:
	return style + (8 if street else 0) + (16 if shops else 0) + 32 * (door + 1)


# --- All walls of a file at once ------------------------------------------------------------------
# These run on several threads at a time. They are methods because Godot looks up an object in a table with a lock whenever other
# code touches one of its variables, and they fill arrays instead of joining small ones ([a, b, c, d]): both made the threads wait
# for each other, so that sixteen of them took longer than one.

## The surface of the walls on the street, of all the others (`courts`), of every wall (`all`), or of those seen from afar with
## the chunk of each (`chunk_of`). Empty if there are none.
func flat(walls: PackedFloat32Array, homes: PackedFloat32Array, courts: bool, chunk_of: PackedInt32Array, all: bool) -> Array:
	var pieces := not chunk_of.is_empty()
	var every := pieces or all
	var count := walls.size() / WALL
	var kept := 0
	for i in count:
		var w := i * WALL
		if not every and (walls[w + 6] > 0.5) == courts:
			continue
		var h := int(walls[w + 7]) * HOME
		if homes[h + 1] <= minf(walls[w + 1], walls[w + 4]) + 0.05 and homes[h + 1] <= homes[h] + 0.05:
			continue
		kept += 1
	if kept == 0:
		return []
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var spec := PackedFloat32Array()
	var chunk := PackedFloat32Array()
	var index := PackedInt32Array()
	v.resize(kept * 4)
	n.resize(kept * 4)
	c.resize(kept * 4)
	uv.resize(kept * 4)
	uv2.resize(kept * 4)
	spec.resize(kept * 16)
	chunk.resize(kept * 4 if pieces else 0)
	index.resize(kept * 6)
	var at := 0
	var next := 0
	for i in count:
		var w := i * WALL
		if not every and (walls[w + 6] > 0.5) == courts:
			continue
		read(walls, i, homes)
		if eave <= minf(a.y, b.y) + 0.05 and eave <= base + 0.05:
			continue
		var y0 := minf(minf(a.y, b.y), base) - FOUNDATION
		v[at] = Vector3(a.x, y0, a.z)
		v[at + 1] = Vector3(b.x, y0, b.z)
		v[at + 2] = Vector3(b.x, eave, b.z)
		v[at + 3] = Vector3(a.x, eave, a.z)
		uv[at] = Vector2(0.0, y0 - base)
		uv[at + 1] = Vector2(bays, y0 - base)
		uv[at + 2] = Vector2(bays, eave - base)
		uv[at + 3] = Vector2(0.0, eave - base)
		var paint := Color(tint.r / 3.0, tint.g / 3.0, tint.b / 3.0, seed_ / 255.0)
		var tall := Vector2(floors, roof)
		var kind := code()
		for k in range(at, at + 4):
			n[k] = out
			c[k] = paint
			uv2[k] = tall
			spec[k * 4] = first
			spec[k * 4 + 1] = each
			spec[k * 4 + 2] = bay
			spec[k * 4 + 3] = kind
			if pieces:
				chunk[k] = chunk_of[i]
		index[next] = at
		index[next + 1] = at + 2
		index[next + 2] = at + 1
		index[next + 3] = at
		index[next + 4] = at + 3
		index[next + 5] = at + 2
		at += 4
		next += 6
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = v
	arrays[Mesh.ARRAY_NORMAL] = n
	arrays[Mesh.ARRAY_COLOR] = c
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_TEX_UV2] = uv2
	arrays[Mesh.ARRAY_CUSTOM0] = spec
	arrays[Mesh.ARRAY_INDEX] = index
	if pieces:
		arrays[Mesh.ARRAY_CUSTOM1] = chunk
	return arrays


## Inset walls for Godot's software occlusion culling.
func block_view(walls: PackedFloat32Array, homes: PackedFloat32Array, verts: PackedVector3Array, indices: PackedInt32Array) -> void:
	for i in walls.size() / WALL:
		read(walls, i, homes)
		if length < 3.0:
			continue
		var y0 := minf(a.y, b.y) - 0.5
		var y1 := eave - 0.6
		if y1 - y0 < 4.0:
			continue
		var back := out * -0.85
		var p := a + along * 0.5 + back
		var q := b - along * 0.5 + back
		var at := verts.size()
		verts.append(Vector3(p.x, y0, p.z))
		verts.append(Vector3(q.x, y0, q.z))
		verts.append(Vector3(q.x, y1, q.z))
		verts.append(Vector3(p.x, y1, p.z))
		indices.append(at)
		indices.append(at + 2)
		indices.append(at + 1)
		indices.append(at)
		indices.append(at + 3)
		indices.append(at + 2)


## What to collide with, sorted into `squares` of `cell` meters, `side` of them next to each other.
func solid(walls: PackedFloat32Array, homes: PackedFloat32Array, squares: Array[PackedVector3Array], side: int, cell: float) -> void:
	for i in walls.size() / WALL:
		read(walls, i, homes)
		var low := minf(a.y, b.y)
		if eave <= low + 0.15:
			continue
		var y0 := low - FOUNDATION
		var p := Vector3(a.x, y0, a.z)
		var q := Vector3(b.x, y0, b.z)
		var up := Vector3(0.0, eave - y0, 0.0)
		var m := (p + q) * 0.5
		var square := squares[clampi(int(m.z / cell), 0, side - 1) * side + clampi(int(m.x / cell), 0, side - 1)]
		square.append(p)
		square.append(q + up)
		square.append(q)
		square.append(p)
		square.append(p + up)
		square.append(q + up)
