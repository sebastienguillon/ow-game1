class_name RailPlots
## Houses of the baked map that stand where a line needs the room. The survey has whatever is built of stone below a viaduct as a house: the towers at both ends of line 2's bridges over the railways, whose walls and windows
## stood right between the tracks, the brick house at La Chapelle through which one really enters the station, the offices below the viaduct at Stalingrad. Each goes with its walls, roof and shops when a chunk is read,
## and pavement takes its place, because the ground of the map has a hole below every house.
## So does the plain house that the map has over the stairs of Pelleport and of Saint-Fargeau, where Charles Plumet's stand now (RailStairs.house).
## Bel-Air has a trench instead, and needs only the first half of this (RailRoom.without_house).

## For each line: from where to where along it, and from where to where to its left (m). Each must reach a little beyond the walls of all houses it means.
const GONE := {
	"2": [Vector4(6660.2, 6668.9, -7.6, 7.5), Vector4(6816.7, 6825.2, -7.6, 7.5), Vector4(6909.1, 6924.3, -5.6, 6.2), Vector4(7119.4, 7128.0, -7.9, 6.9), Vector4(7200.0, 7208.6, -7.8, 7.1),
		Vector4(7327.6, 7335.7, -8.2, -4.0), Vector4(7416.7, 7438.3, -4.3, 3.4)],
	# A pier in the Salpêtrière, two halls before the Gare d'Austerlitz, a wall that stands in the cutting before the Quai de la Rapée, and the roofs and the ticket hall of that station (RailQuay draws them). The last two lie side by side, or the kiosk on the square would go too.
	# The halls were being torn down when the scan was made: the roof of one lay on the ground and ran up to the viaduct above it, like a sail.
	"5": [Vector4(1326.5, 1334.5, -4.2, 4.2), Vector4(1565.0, 1640.5, -31.2, 16.2), Vector4(1562.0, 1642.0, 12.0, 73.0),
		Vector4(2138.0, 2146.0, 3.2, 10.7), Vector4(2349.5, 2426.5, 1.5, 12.2), Vector4(2327.5, 2398.4, -23.5, 0.5), Vector4(2380.0, 2431.5, -10.4, 1.8)],
	# The station at Malakoff with its hall: RailMalakoff draws it.
	"13": [Vector4(634.6, 716.8, -12.9, 7.3)],
}
## The same for a house that stands askew, in parts that hold its outline together: the middle of both ends in the game, and half the width (m). What lies lower than that at their feet stays.
## The station at the Bastille: one roof of today over the cutting and the corner behind it. The canal goes on below. RailBastille draws it, and everything that comes in its place.
const ASKEW := {
	"1": [[Vector3(1631.42, 2.0, 266.34), Vector3(1709.32, 2.0, 291.92), 13.475], [Vector3(1690.83, 2.0, 287.35), Vector3(1709.35, 2.0, 293.43), 14.9]],
}
## Stairs in the street that would end inside a station's vault, right above its platform: they and their ironwork go, and these four corners of the sidewalk, in the order of the outline, close the hole.
## Saint-Marcel lies hardly 6 m below the street, because the line comes up into the open right behind it. One goes in by the other stairs, across the boulevard.
## At Buttes-Chaumont the survey has six steps that end at the wall of the house with the lifts, 1.4 m below the sidewalk. Ours begin in the same place and lead the other way.
## At the Château de Vincennes it has the real stairs as if they were any outdoors: some steps down into a pit with a parapet. Beside it the ground dips by 0.8 m in front of a low wall, which VINCENNES fills up.
## At the Bastille four of them make the sidewalk towards the Place as it was: today flower beds stand there, and a window in the ground over the canal.
const LIDS := {
	"1": [
		[Vector3(1641.9, 10.5703, 255.4), Vector3(1672.0, 10.7792, 245.5), Vector3(1664.5, 10.83, 281.6), Vector3(1638.9, 10.55, 260.2)],
		[Vector3(1672.0, 10.7792, 245.5), Vector3(1696.0, 10.7917, 251.8), Vector3(1692.0, 10.7633, 291.0), Vector3(1664.5, 10.83, 281.6)],
		[Vector3(1693.300, 10.7725, 278.265), Vector3(1712.234, 10.7211, 284.482), Vector3(1709.238, 10.9057, 293.497), Vector3(1692.312, 10.7656, 287.939)],
		[Vector3(1709.238, 10.9057, 293.497), Vector3(1704.665, 10.9108, 307.257), Vector3(1703.530, 10.91, 306.880), Vector3(1708.099, 10.90, 293.119)],
		[Vector3(6900.88, 23.32, 1180.42), Vector3(6898.45, 23.42, 1182.67), Vector3(6894.85, 23.29, 1178.47), Vector3(6897.40, 23.30, 1176.34)],                     # Château de Vincennes
	],
	"5": [[Vector3(1091.96, 18.05, 1786.12), Vector3(1088.43, 17.94, 1784.38), Vector3(1086.31, 18.15, 1788.70), Vector3(1089.85, 18.26, 1790.43)]],
	"7bis": [[Vector3(2625.60, 64.76, -2605.60), Vector3(2620.30, 64.74, -2609.20), Vector3(2625.00, 65.14, -2617.10), Vector3(2630.50, 65.22, -2614.10)]],
}
## Low walls that the survey of today has right before some stairs: they go the same way, and the sidewalk is closed over them. The first two corners are those of one end.
const BARRED := {
	"13": [[Vector3(-1466.0, 33.355, -3705.0), Vector3(-1466.0, 33.372, -3706.45), Vector3(-1458.4, 33.297, -3708.2), Vector3(-1458.2, 33.309, -3706.7)]],       # La Fourche
}
## Where the map has nothing below a house that is gone, and no lid lies either: outlines that are filled up as they are, with whatever is dug out there left open.
const FILLED := {"1": [RailBastille.TERRACE, VINCENNES]}
const VINCENNES: Array[Vector3] = [Vector3(6894.85, 23.29, 1178.47), Vector3(6898.45, 23.42, 1182.67), Vector3(6900.0, 23.39, 1187.0), Vector3(6893.41, 23.09, 1178.90)]
const BEHIND := {"5": 4.6, "7bis": 2.9}          ## The corridor at the foot of such stairs reaches so far beyond the hole (m).
const SPACED := 0.5                      ## From one point along the edge of a pavement to the next (m).
const PAVED := Color(0.117, 0.115, 0.110, 0.0)
const ASPHALT := Vector2(6.0, 0.0)


static func boxes(line: RailLine) -> Array[RailRoom.Box]:
	var out: Array[RailRoom.Box] = []
	for row: Vector4 in GONE.get(line.name, []):
		var middle := (row.z + row.w) * 0.5
		out.append(RailRoom.Box.new(line.at(row.x, middle), line.at(row.y, middle), (row.w - row.z) * 0.5, false))
	var last: RailRoom.Box
	for row: Array in ASKEW.get(line.name, []):
		var part := RailRoom.Box.new(row[0], row[1], row[2], false)
		part.low = row[0].y
		part.also = last
		last = part
		out.append(part)
	for one in line.stairs:
		if one.house != null:
			out.append(one.house)
	out.append_array(lids(line))
	for c: Array in BARRED.get(line.name, []):
		var from := (c[0] + c[1]) * 0.5 as Vector3
		var to := (c[2] + c[3]) * 0.5 as Vector3
		var way := (to - from).normalized()
		out.append(RailRoom.Box.new(from - way * 0.5, to + way * 0.5, maxf(c[0].distance_to(c[1]), c[2].distance_to(c[3])) * 0.5 + 0.2, false))
	return out


## What goes together with these stairs. The first two corners of a lid are at their top.
static func lids(line: RailLine) -> Array[RailRoom.Box]:
	var out: Array[RailRoom.Box] = []
	for c: Array in LIDS.get(line.name, []):
		var top := (c[0] + c[1]) * 0.5 as Vector3
		var foot := (c[2] + c[3]) * 0.5 as Vector3
		var down := (foot - top).normalized()
		if BEHIND.has(line.name):
			out.append(RailRoom.Box.new(top - down * 0.4, foot + down * BEHIND[line.name], c[0].distance_to(c[1]) * 0.5 + 0.4, false))
			continue
		# No stairs, only a piece of ground, of any shape: the box holds its corners.
		var on := Vector2.ZERO
		var wide := 0.0
		for p: Vector3 in c:
			var at := (p - top).dot(down)
			on = Vector2(minf(on.x, at), maxf(on.y, at))
			wide = maxf(wide, (p - top - down * at).length())
		var box := RailRoom.Box.new(top + down * (on.x - 0.4), top + down * (on.y + 0.4), wide + 0.4, false)
		box.low = top.y - 2.0
		out.append(box)
	return out


## The heights to stand on of a sheet, as in RailStairs.settle: level again where these stairs led down.
static func settle(line: RailLine, heights: PackedByteArray, from: Vector2, row: int) -> void:
	for c: Array in LIDS.get(line.name, []) + FILLED.get(line.name, []):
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


## The outlines of these houses, as long as their walls are there. Those of ASKEW get no pavement of their own.
static func outlines(d: Dictionary, all: Array, shift: Vector3) -> Array[PackedVector3Array]:
	var those := all.filter(func(box: RailRoom.Box) -> bool: return box.low == -INF)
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
	return rings(from, to, home)


## Takes the ground out where the lids go. They are returned with every point of the ground that is left along their edges: so no slit stays open between the two, and no step.
static func open_lids(d: Dictionary, those: Array, shift: Vector3) -> Array[PackedVector3Array]:
	var out: Array[PackedVector3Array] = []
	var here := []                        # all of them are dug out before the first one is measured: two can share an edge
	for all: Array in LIDS.values() + BARRED.values():
		for c: Array in all:
			if those.any(func(box: RailRoom.Box) -> bool: return c.all(func(p: Vector3) -> bool: return box.has(p.x, p.z))):
				var hole := RailCut.Hole.new()
				hole.half = 0.0
				hole.bottom = Vector2.ZERO
				hole.beside = Vector2(-1.0, -1.0)
				hole.box = Rect2(c[0].x, c[0].z, 0.0, 0.0)
				for p: Vector3 in c:
					hole.corners.append(Vector2(p.x, p.z))
					hole.box = hole.box.expand(hole.corners[-1])
				RailCut.dig(d, [hole] as Array[RailCut.Hole], shift, [MeshBuilder.new(), MeshBuilder.new()])
				here.append(c)
	for all: Array in FILLED.values():
		for c: Array in all:
			if those.any(func(box: RailRoom.Box) -> bool: return box.has(c[1].x, c[1].z)):
				here.append(c)
	for c: Array in here:
		out.append(_rim(d, PackedVector3Array(c), shift))
	return out


static func _rim(d: Dictionary, corners: PackedVector3Array, shift: Vector3) -> PackedVector3Array:
	var v: PackedVector3Array = d["v"]
	var index: PackedInt32Array = d["i"]
	var ground := int(d["ground"]) * 3
	var out := PackedVector3Array()
	for k in corners.size():
		var a := corners[k] + shift
		var b := corners[(k + 1) % corners.size()] + shift
		var way := Vector2(b.x - a.x, b.z - a.z)
		var long := way.length()
		way /= long
		var there := {0: a}                   # by how far along the edge, in steps of 5 mm
		for i in ground:
			var p := v[index[i]]
			var off := Vector2(p.x - a.x, p.z - a.z)
			var on := off.dot(way)
			if absf(off.cross(way)) > 0.003 or on < -0.003 or on > long - 0.003 or absf(p.y - lerpf(a.y, b.y, on / long)) > 0.3:
				continue
			var at := roundi(on * 200.0)
			if not there.has(at) or at == 0:
				there[at] = p
		var places := there.keys()
		places.sort()
		for at: int in places:
			out.append(there[at])
	return out


## Pavement where they stood, but for what is dug out there.
static func pave(those: Array[PackedVector3Array], holes: Array, shift: Vector3, seen: MeshBuilder, solid: MeshBuilder) -> void:
	for ring in those:
		var tris := triangles(ring, holes, shift)
		for k in range(0, tris.size(), 3):
			for mb: MeshBuilder in [seen, solid]:
				mb.add_tri(tris[k], tris[k + 1], tris[k + 2], Vector3.UP, PAVED, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, ASPHALT)


## An outline without its holes, in triangles. Every point of the outline is a corner of one, so that they meet the ground around it exactly. A hole may lie anywhere: across the edge or in the middle.
static func triangles(ring: PackedVector3Array, holes: Array, shift: Vector3) -> PackedVector3Array:
	var flat := PackedVector2Array()
	var box := Rect2(Vector2(ring[0].x, ring[0].z), Vector2.ZERO)
	for p in ring:
		flat.append(Vector2(p.x, p.z))
		box = box.expand(flat[-1])
	var dug: Array[PackedVector2Array] = []
	for h: RailCut.Hole in holes:
		var out := PackedVector2Array()
		for c in h.corners:
			out.append(c + Vector2(shift.x, shift.z))
		var around := Rect2(out[0], Vector2.ZERO)
		for c in out:
			around = around.expand(c)
		if around.intersects(box, true):
			dug.append(out)
	# Corners that are still there know how high the ground lies.
	var high := PackedVector3Array()
	for p in ring:
		if not dug.any(func(h: PackedVector2Array) -> bool: return Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), h)):
			high.append(p)
	if high.is_empty():
		return PackedVector3Array()
	var at := PackedVector3Array(high)
	for i in ring.size():
		_along(at, ring[i], ring[(i + 1) % ring.size()], dug)
	# The edges of the holes, and where they cross the outline.
	for h in dug:
		for i in h.size():
			var a := h[i]
			var b := h[(i + 1) % h.size()]
			var on := PackedFloat32Array([0.0])
			for k in ring.size():
				var q: Variant = Geometry2D.segment_intersects_segment(a, b, flat[k], flat[(k + 1) % ring.size()])
				if q != null:
					on.append(a.distance_to(q))
					var e := ring[k].lerp(ring[(k + 1) % ring.size()], flat[k].distance_to(q) / maxf(flat[k].distance_to(flat[(k + 1) % ring.size()]), 0.001))
					at.append(Vector3(q.x, e.y, q.y))
			var steps := ceili(a.distance_to(b) / SPACED)
			for k in steps:
				var q := a.lerp(b, float(k) / steps)
				if Geometry2D.is_point_in_polygon(q, flat) and not dug.any(func(o: PackedVector2Array) -> bool: return o != h and Geometry2D.is_point_in_polygon(q, o)):
					if not Array(on).any(func(o: float) -> bool: return o > 0.0 and absf(a.distance_to(q) - o) < 0.02):
						at.append(Vector3(q.x, _height(q, high), q.y))
	var points := PackedVector2Array()
	var middle := box.get_center()            # small numbers are exact ones
	for p in at:
		points.append(Vector2(p.x, p.z) - middle)
	var out := PackedVector3Array()
	var index := Geometry2D.triangulate_delaunay(points)
	for k in range(0, index.size(), 3):
		var a := points[index[k]]
		var b := points[index[k + 1]]
		var c := points[index[k + 2]]
		if absf((b - a).cross(c - a)) < 0.00002:
			continue
		var q := (a + b + c) / 3.0 + middle
		if Geometry2D.is_point_in_polygon(q, flat) and not dug.any(func(h: PackedVector2Array) -> bool: return Geometry2D.is_point_in_polygon(q, h)):
			for j in 3:
				out.append(at[index[k + j]])
	return out


## Points between two corners of an outline, so close that no triangle leaves it.
static func _along(at: PackedVector3Array, a: Vector3, b: Vector3, dug: Array[PackedVector2Array]) -> void:
	var steps := ceili(Vector2(a.x - b.x, a.z - b.z).length() / SPACED)
	for k in range(1, steps):
		var p := a.lerp(b, float(k) / steps)
		if not dug.any(func(h: PackedVector2Array) -> bool: return Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), h)):
			at.append(p)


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
		if box.takes(a - shift) and box.takes(b - shift) and box.takes(c - shift):
			return true
	return false
