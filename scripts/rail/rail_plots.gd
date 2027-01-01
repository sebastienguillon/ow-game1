class_name RailPlots
## Houses of the baked map that stand where a line needs the room. The survey has whatever is built of stone below a viaduct as a house: the towers at both ends of line 2's bridges over the railways, whose walls and windows
## stood right between the tracks, the brick house at La Chapelle through which one really enters the station, the offices below the viaduct at Stalingrad. Each goes with its walls, roof and shops when a chunk is read,
## and pavement takes its place, because the ground of the map has a hole below every house.
## Bel-Air has a trench instead, and needs only the first half of this (RailRoom.without_house).

## For each line: from where to where along it, and from where to where to its left (m). Each must reach a little beyond the walls of all houses it means.
const GONE := {
	"2": [Vector4(6660.2, 6668.9, -7.6, 7.5), Vector4(6816.7, 6825.2, -7.6, 7.5), Vector4(6909.1, 6924.3, -5.6, 6.2), Vector4(7119.4, 7128.0, -7.9, 6.9), Vector4(7200.0, 7208.6, -7.8, 7.1),
		Vector4(7327.6, 7335.7, -8.2, -4.0), Vector4(7416.7, 7438.3, -4.3, 3.4)],
	# A pier in the Salpêtrière, two halls before the Gare d'Austerlitz, a wall that stands in the cutting before the Quai de la Rapée, and the roofs and the ticket hall of that station (RailQuay draws them). The last two lie side by side, or the kiosk on the square would go too.
	# The halls were being torn down when the scan was made: the roof of one lay on the ground and ran up to the viaduct above it, like a sail.
	"5": [Vector4(1326.5, 1334.5, -4.2, 4.2), Vector4(1565.0, 1640.5, -31.2, 16.2), Vector4(1562.0, 1642.0, 12.0, 73.0),
		Vector4(2138.0, 2146.0, 3.2, 10.7), Vector4(2349.5, 2426.5, 1.5, 12.2), Vector4(2327.5, 2398.4, -23.5, 0.5), Vector4(2380.0, 2431.5, -10.4, 1.8)],
}
## Stairs in the street that would end inside a station's vault, right above its platform: they and their ironwork go, and these four corners of the sidewalk, in the order of the outline, close the hole.
## Saint-Marcel lies hardly 6 m below the street, because the line comes up into the open right behind it. One goes in by the other stairs, across the boulevard.
const LIDS := {
	"5": [[Vector3(1091.96, 18.05, 1786.12), Vector3(1088.43, 17.94, 1784.38), Vector3(1086.31, 18.15, 1788.70), Vector3(1089.85, 18.26, 1790.43)]],
}
const BEHIND := {"5": 4.6}          ## The corridor at the foot of such stairs reaches so far beyond the hole (m).
const PAVED := Color(0.117, 0.115, 0.110, 0.0)
const ASPHALT := Vector2(6.0, 0.0)


static func boxes(line: RailLine) -> Array[RailRoom.Box]:
	var out: Array[RailRoom.Box] = []
	for row: Vector4 in GONE.get(line.name, []):
		var middle := (row.z + row.w) * 0.5
		out.append(RailRoom.Box.new(line.at(row.x, middle), line.at(row.y, middle), (row.w - row.z) * 0.5, false))
	out.append_array(lids(line))
	return out


## What goes together with these stairs. The first two corners of a lid are at their top.
static func lids(line: RailLine) -> Array[RailRoom.Box]:
	var out: Array[RailRoom.Box] = []
	for c: Array in LIDS.get(line.name, []):
		var top := (c[0] + c[1]) * 0.5 as Vector3
		var foot := (c[2] + c[3]) * 0.5 as Vector3
		var down := (foot - top).normalized()
		out.append(RailRoom.Box.new(top - down * 0.4, foot + down * BEHIND[line.name], c[0].distance_to(c[1]) * 0.5 + 0.4, false))
	return out


## The heights to stand on of a sheet, as in RailStairs.settle: level again where these stairs led down.
static func settle(line: RailLine, heights: PackedByteArray, from: Vector2, row: int) -> void:
	for c: Array in LIDS.get(line.name, []):
		var corners := PackedVector3Array(c)
		var plan := PackedVector2Array()
		var box := Rect2(Vector2(corners[0].x, corners[0].z), Vector2.ZERO)
		for p in corners:
			plan.append(Vector2(p.x, p.z))
			box = box.expand(plan[-1])
		var rows := heights.size() / 2 / row
		for j in range(maxi(ceili((box.position.y - from.y) * 2.0), 0), mini(floori((box.end.y - from.y) * 2.0) + 1, rows)):
			for i in range(maxi(ceili((box.position.x - from.x) * 2.0), 0), mini(floori((box.end.x - from.x) * 2.0) + 1, row)):
				var p := from + Vector2(i, j) * 0.5
				if Geometry2D.is_point_in_polygon(p, plan):
					heights.encode_s16((j * row + i) * 2, roundi(_height(p, corners) * 100.0))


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


## The outlines of these houses, as long as their walls are there, and the lids over stairs.
static func outlines(d: Dictionary, those: Array, shift: Vector3) -> Array[PackedVector3Array]:
	var walls: PackedFloat32Array = d["walls"]
	var from := PackedVector3Array()
	var to := PackedVector3Array()
	var home := PackedFloat32Array()
	for i in range(0, walls.size(), ParisFacades.WALL):
		var a := Vector3(walls[i], walls[i + 1], walls[i + 2])
		var b := Vector3(walls[i + 3], walls[i + 4], walls[i + 5])
		if _inside(those, a, b, b, shift):
			from.append(a)
			to.append(b)
			home.append(walls[i + ParisFacades.WALL - 1])
	var out := rings(from, to, home)
	for all: Array in LIDS.values():
		for c: Array in all:
			if those.any(func(box: RailRoom.Box) -> bool: return c.all(func(p: Vector3) -> bool: return box.has(p.x, p.z))):
				var ring := PackedVector3Array()
				for p: Vector3 in c:
					ring.append(p + shift)
				out.append(ring)
	return out


## Pavement where they stood, but for what is dug out there.
static func pave(those: Array[PackedVector3Array], holes: Array, shift: Vector3, seen: MeshBuilder, solid: MeshBuilder) -> void:
	for ring in those:
		var flat := PackedVector2Array()
		for p in ring:
			flat.append(Vector2(p.x, p.z))
		var left: Array[PackedVector2Array] = [flat]
		var high := ring                      # corners that are still there: they know how high the ground lies
		for h: RailCut.Hole in holes:
			var out := PackedVector2Array()
			for c in h.corners:
				out.append(c + Vector2(shift.x, shift.z))
			var next: Array[PackedVector2Array] = []
			for part in left:
				next.append_array(Geometry2D.clip_polygons(part, out))
			left = next
			var clear_ := PackedVector3Array()
			for p in high:
				if not Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), out):
					clear_.append(p)
			high = clear_
		for part in left:
			if high.is_empty() or Geometry2D.is_polygon_clockwise(part) != Geometry2D.is_polygon_clockwise(left[0]):
				continue
			var tris := Geometry2D.triangulate_polygon(part)
			for k in range(0, tris.size(), 3):
				var c := PackedVector3Array()
				for j in 3:
					var q := part[tris[k + j]]
					c.append(Vector3(q.x, _height(q, high), q.y))
				for mb: MeshBuilder in [seen, solid]:
					mb.add_tri(c[0], c[1], c[2], Vector3.UP, PAVED, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, ASPHALT)


## The ground at a place between these corners: the nearer one is, the more it counts.
static func _height(q: Vector2, corners: PackedVector3Array) -> float:
	var sum := 0.0
	var all := 0.0
	for p in corners:
		var w := 1.0 / (Vector2(p.x, p.z).distance_squared_to(q) + 0.000001)
		sum += w * p.y
		all += w
	return sum / all


## The outlines that these walls make together. Where two could follow, it is the one of the same house (`home`).
static func rings(from: PackedVector3Array, to: PackedVector3Array, home: PackedFloat32Array) -> Array[PackedVector3Array]:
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
				if not used.has(m) and Vector2(from[m].x - to[at].x, from[m].z - to[at].z).length_squared() < 0.0004 and (next < 0 or home[next] != home[k]):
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
