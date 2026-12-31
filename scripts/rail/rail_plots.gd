class_name RailPlots
## Houses of the baked map that stand where a line needs the room. The survey has whatever is built of stone below a viaduct as a house: the towers at both ends of line 2's bridges over the railways, whose walls and windows
## stood right between the tracks, the brick house at La Chapelle through which one really enters the station, the offices below the viaduct at Stalingrad. Each goes with its walls, roof and shops when a chunk is read,
## and pavement takes its place, because the ground of the map has a hole below every house.
## Bel-Air has a trench instead, and needs only the first half of this (RailRoom.without_house).

## For each line: from where to where along it, and from where to where to its left (m). Each must reach a little beyond the walls of all houses it means.
const GONE := {
	"2": [Vector4(6660.2, 6668.9, -7.6, 7.5), Vector4(6816.7, 6825.2, -7.6, 7.5), Vector4(6909.1, 6924.3, -5.6, 6.2), Vector4(7119.4, 7128.0, -7.9, 6.9), Vector4(7200.0, 7208.6, -7.8, 7.1),
		Vector4(7327.6, 7335.7, -8.2, -4.0), Vector4(7416.7, 7438.3, -4.3, 3.4)],
}
const PAVED := Color(0.117, 0.115, 0.110, 0.0)
const ASPHALT := Vector2(6.0, 0.0)


static func boxes(line: RailLine) -> Array[RailRoom.Box]:
	var out: Array[RailRoom.Box] = []
	for row: Vector4 in GONE.get(line.name, []):
		var middle := (row.z + row.w) * 0.5
		out.append(RailRoom.Box.new(line.at(row.x, middle), line.at(row.y, middle), (row.w - row.z) * 0.5, false))
	return out


## The roofs and whatever else of these houses is no wall of its own, out of a chunk. Before anything of the line is there.
static func clear(d: Dictionary, those: Array, shift: Vector3) -> void:
	var v: PackedVector3Array = d["v"]
	var u: PackedVector2Array = d["u"]
	var index: PackedInt32Array = d["i"]
	var out := index.slice(0, int(d["ground"]) * 3)
	for i in range(int(d["ground"]) * 3, index.size(), 3):
		if u[index[i]].distance_squared_to(RailDeck.PAINT) < 0.0001 or not _inside(those, v[index[i]], v[index[i + 1]], v[index[i + 2]], shift):
			out.append(index[i])
			out.append(index[i + 1])
			out.append(index[i + 2])
	d["i"] = out
	var hits: PackedVector3Array = d["hit"]
	var left := PackedVector3Array()
	for i in range(0, hits.size(), 3):
		if not _inside(those, hits[i], hits[i + 1], hits[i + 2], shift):
			left.append_array(hits.slice(i, i + 3))
	d["hit"] = left


## The outlines of these houses, as long as their walls are there.
static func outlines(d: Dictionary, those: Array, shift: Vector3) -> Array[PackedVector3Array]:
	var walls: PackedFloat32Array = d["walls"]
	var from := PackedVector3Array()
	var to := PackedVector3Array()
	for i in range(0, walls.size(), ParisFacades.WALL):
		var a := Vector3(walls[i], walls[i + 1], walls[i + 2])
		var b := Vector3(walls[i + 3], walls[i + 4], walls[i + 5])
		if _inside(those, a, b, b, shift):
			from.append(a)
			to.append(b)
	return rings(from, to)


static func pave(those: Array[PackedVector3Array], seen: MeshBuilder, solid: MeshBuilder) -> void:
	for ring in those:
		var flat := PackedVector2Array()
		for p in ring:
			flat.append(Vector2(p.x, p.z))
		var parts := Geometry2D.triangulate_polygon(flat)
		for k in range(0, parts.size(), 3):
			for mb: MeshBuilder in [seen, solid]:
				mb.add_tri(ring[parts[k]], ring[parts[k + 1]], ring[parts[k + 2]], Vector3.UP, PAVED, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, ASPHALT)


## The outlines that these walls make together.
static func rings(from: PackedVector3Array, to: PackedVector3Array) -> Array[PackedVector3Array]:
	var out: Array[PackedVector3Array] = []
	var used := {}
	for k in from.size():
		if used.has(k):
			continue
		var ring := PackedVector3Array()
		var at := k
		while at >= 0:
			used[at] = true
			ring.append(from[at])
			var next := -1
			for m in from.size():
				if not used.has(m) and Vector2(from[m].x - to[at].x, from[m].z - to[at].z).length_squared() < 0.0004:
					next = m
			at = next
		if ring.size() > 2:
			out.append(ring)
	return out


static func _inside(those: Array, a: Vector3, b: Vector3, c: Vector3, shift: Vector3) -> bool:
	for box: RailRoom.Box in those:
		if box.has(a.x - shift.x, a.z - shift.z) and box.has(b.x - shift.x, b.z - shift.z) and box.has(c.x - shift.x, c.z - shift.z):
			return true
	return false
