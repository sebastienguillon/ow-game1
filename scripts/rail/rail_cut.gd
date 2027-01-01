class_name RailCut
## Makes room for the trains in what the baked map has: digs the cuttings out down to the tracks, opens the mouths of the tunnels, and takes away what stands in the way.
## The scan that the ground comes from had station roofs and slopes for the floor of the cuttings, and metro.py put a black board before every tunnel. All of it happens to
## what a chunk's file holds, on the worker thread that reads it.

const FLOOR := -0.16                      ## Of a cutting. All heights count from the top of the rails.
const WALL := Color(0.235, 0.215, 0.185, 0.3)
const VAULT := Color(0.16, 0.15, 0.135, 0.6)
const STONE := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)
const DARK := 0.03                        ## What is left of the daylight at the end of what one sees of a tunnel,
const FADES := 17.0                       ## and after how many metres.
const STEP := 2.0
const JAMB := 0.45
const PARAPET := 1.0
const SPRING := 2.7                       ## Where the walls of a tunnel go over into its vault,
const RISE := 1.45                        ## how much higher that is in the middle,
const HALF := 3.75                        ## and half its width.
const CEILING := 4.35                     ## Of the wide opening at Passy, which has the platforms in it.


## A piece of ground to dig out: four corners in the plan (xz), at the end `a` the right and at the end `b` the left one first when seen from there.
class Hole:
	var corners: PackedVector2Array       ## a right, b right, b left, a left.
	var bottom: Vector2                   ## The height of the floor at both ends.
	var half: float
	var beside: Vector2                   ## Half the width of what is dug out beyond each end, or -1 if nothing closes that end.
	var box: Rect2


## Of a line: the holes that its cuttings need.
static func holes(line: RailLine) -> Array[Hole]:
	var out: Array[Hole] = []
	for n in line.dug.size():
		var row := line.dug[n]
		var first := out.size()
		for piece in line.pieces(row.x, row.y):
			var h := Hole.new()
			h.half = row.z
			for q: Vector2 in [Vector2(piece.x, -row.z), Vector2(piece.y, -row.z), Vector2(piece.y, row.z), Vector2(piece.x, row.z)]:
				var p := line.at(q.x, q.y)
				h.corners.append(Vector2(p.x, p.z))
			h.bottom = Vector2(line.at(piece.x, 0.0).y + FLOOR, line.at(piece.y, 0.0).y + FLOOR)
			h.beside = Vector2(-1.0, -1.0)
			h.box = Rect2(h.corners[0], Vector2.ZERO)
			for p in h.corners:
				h.box = h.box.expand(p)
			out.append(h)
		if n > 0 and absf(line.dug[n - 1].y - row.x) < 0.01:
			out[first].beside.x = line.dug[n - 1].z
		if n + 1 < line.dug.size() and absf(line.dug[n + 1].x - row.y) < 0.01:
			out[-1].beside.y = line.dug[n + 1].z
	return out


## Takes the ground out of the holes. Where it is cut, a wall goes down to the floor.
static func dig(d: Dictionary, those: Array[Hole], shift: Vector3, walls: Array[MeshBuilder]) -> void:
	var v: PackedVector3Array = d["v"]
	var n: PackedVector3Array = d["n"]
	var c: PackedColorArray = d["c"]
	var u: PackedVector2Array = d["u"]
	var index: PackedInt32Array = d["i"]
	var ground: int = d["ground"]
	var off := Vector2(shift.x, shift.z)
	var all := those[0].box
	for h in those:
		all = all.merge(h.box)
	all.position += off
	var out := PackedInt32Array()
	for i in range(0, ground * 3, 3):
		var a := v[index[i]]
		var b := v[index[i + 1]]
		var e := v[index[i + 2]]
		var lo := Vector2(minf(a.x, minf(b.x, e.x)), minf(a.z, minf(b.z, e.z)))
		var hi := Vector2(maxf(a.x, maxf(b.x, e.x)), maxf(a.z, maxf(b.z, e.z)))
		var cut := false
		if hi.x > all.position.x and lo.x < all.end.x and hi.y > all.position.y and lo.y < all.end.y:
			var pieces: Array[PackedVector3Array] = [PackedVector3Array([a, b, e])]
			for h in those:
				var box := h.box
				if hi.x <= box.position.x + off.x or lo.x >= box.end.x + off.x or hi.y <= box.position.y + off.y or lo.y >= box.end.y + off.y:
					continue
				var next: Array[PackedVector3Array] = []
				for p in pieces:
					cut = _outside(p, h, shift, next, walls) or cut
				pieces = next
			if cut:
				for p in pieces:
					var first := v.size()
					for q in p:
						var w := _shares(q, a, b, e)
						v.append(q)
						n.append((n[index[i]] * w.x + n[index[i + 1]] * w.y + n[index[i + 2]] * w.z).normalized())
						c.append(c[index[i]] * w.x + c[index[i + 1]] * w.y + c[index[i + 2]] * w.z)
						u.append(u[index[i]])
					for k in range(1, p.size() - 1):
						if (p[k] - p[0]).cross(p[k + 1] - p[0]).length_squared() > 0.000004:
							out.append_array([first, first + k, first + k + 1])
		if not cut:
			out.append_array([index[i], index[i + 1], index[i + 2]])
	d["ground"] = out.size() / 3
	out.append_array(index.slice(ground * 3))
	d["i"] = out
	d["v"] = v
	d["n"] = n
	d["c"] = c
	d["u"] = u


## Takes whatever of the ground lies in a box out of a chunk, and closes nothing. `at`: where the box stands in the chunk; `box`: two corners.
static func open(d: Dictionary, at: Transform3D, box: Array) -> void:
	var v: PackedVector3Array = d["v"]
	var n: PackedVector3Array = d["n"]
	var c: PackedColorArray = d["c"]
	var u: PackedVector2Array = d["u"]
	var index: PackedInt32Array = d["i"]
	var ground: int = d["ground"]
	var back := at.affine_inverse()
	var out := PackedInt32Array()
	for i in range(0, ground * 3, 3):
		var a := v[index[i]]
		var b := v[index[i + 1]]
		var e := v[index[i + 2]]
		var t := PackedVector3Array([back * a, back * b, back * e])
		if not RailGallery._touches(t, box):
			out.append_array([index[i], index[i + 1], index[i + 2]])
			continue
		for p in RailGallery._without(t, box):
			var first := v.size()
			for q in p:
				var place := at * q
				var w := _shares(place, a, b, e)
				v.append(place)
				n.append((n[index[i]] * w.x + n[index[i + 1]] * w.y + n[index[i + 2]] * w.z).normalized())
				c.append(c[index[i]] * w.x + c[index[i + 1]] * w.y + c[index[i + 2]] * w.z)
				u.append(u[index[i]])
			for k in range(1, p.size() - 1):
				if (p[k] - p[0]).cross(p[k + 1] - p[0]).length_squared() > 0.000004:
					out.append_array([first, first + k, first + k + 1])
	d["ground"] = out.size() / 3
	out.append_array(index.slice(ground * 3))
	d["i"] = out
	d["v"] = v
	d["n"] = n
	d["c"] = c
	d["u"] = u


## What each corner of a triangle has to do with a point on it. It may stand upright.
static func _shares(q: Vector3, a: Vector3, b: Vector3, e: Vector3) -> Vector3:
	var across := (b - a).cross(e - a)
	var all := across.length_squared()
	if all < 0.0000001:
		return Vector3(1.0, 0.0, 0.0)
	var y := (q - a).cross(e - a).dot(across) / all
	var z := (b - a).cross(q - a).dot(across) / all
	return Vector3(1.0 - y - z, y, z)


## Puts the parts of a polygon outside a hole into `out`. False if nothing of it lies inside: then it is put there whole.
static func _outside(p: PackedVector3Array, h: Hole, shift: Vector3, out: Array[PackedVector3Array], walls: Array[MeshBuilder]) -> bool:
	var parts: Array[PackedVector3Array] = []
	var left := p
	var cuts: Array[PackedVector3Array] = []
	# First the two ends, then the sides: so the cuts along the sides are as long as the hole.
	for k: int in [3, 1, 0, 2]:
		var from := h.corners[k] + Vector2(shift.x, shift.z)
		var to := h.corners[(k + 1) % 4] + Vector2(shift.x, shift.z)
		var way := (to - from).normalized()
		var side := Vector2(-way.y, way.x) * (1.0 if (h.corners[(k + 2) % 4] - h.corners[k]).dot(Vector2(-way.y, way.x)) > 0.0 else -1.0)
		var within := PackedVector3Array()
		var beyond := PackedVector3Array()
		var edge := PackedVector3Array()
		var last := left[-1]
		var was := (Vector2(last.x, last.z) - from).dot(side)
		for q in left:
			var is_ := (Vector2(q.x, q.z) - from).dot(side)
			if (was > 0.0) != (is_ > 0.0):
				var m := last.lerp(q, was / (was - is_))
				within.append(m)
				beyond.append(m)
				edge.append(m)
			if is_ > 0.0:
				within.append(q)
			else:
				beyond.append(q)
			last = q
			was = is_
		if within.size() < 3:
			out.append(p)
			return false
		if beyond.size() >= 3:
			parts.append(beyond)
			if edge.size() == 2:
				cuts.append(PackedVector3Array([edge[0], edge[1], Vector3(k, side.x, side.y)]))
		left = within
	out.append_array(parts)
	for e in cuts:
		_close(e[0], e[1], int(e[2].x), Vector3(e[2].y, 0.0, e[2].z), h, shift, walls)
	return true


## A wall from a cut through the ground down to the floor of the hole.
static func _close(p: Vector3, q: Vector3, side: int, inwards: Vector3, h: Hole, shift: Vector3, walls: Array[MeshBuilder]) -> void:
	var a := (h.corners[0] + h.corners[3]) * 0.5 + Vector2(shift.x, shift.z)
	var b := (h.corners[1] + h.corners[2]) * 0.5 + Vector2(shift.x, shift.z)
	var way := (b - a) / maxf((b - a).length_squared(), 0.0001)
	var pieces: Array[PackedVector3Array] = [PackedVector3Array([p, q])]
	if side == 1 or side == 3:
		var inner := h.beside.x if side == 3 else h.beside.y
		if inner < 0.0:
			return
		# Beside a narrower hole there is a wall on its left and its right only.
		var across := Vector2(way.y, -way.x).normalized()
		var middle := a if side == 3 else b
		var op := (Vector2(p.x, p.z) - middle).dot(across)
		var oq := (Vector2(q.x, q.z) - middle).dot(across)
		pieces.clear()
		for s: float in [-1.0, 1.0]:
			var kp := clampf((s * inner - op) / (oq - op) if absf(oq - op) > 0.001 else 0.0, 0.0, 1.0)
			var out_p := op * s > inner
			var out_q := oq * s > inner
			if out_p or out_q:
				pieces.append(PackedVector3Array([p if out_p else p.lerp(q, kp), q if out_q else p.lerp(q, kp)]))
	for e in pieces:
		if Vector2(e[1].x - e[0].x, e[1].z - e[0].z).length() < 0.01:
			continue
		var low: Array[Vector3] = []
		for t in e:
			var at := (Vector2(t.x, t.z) - a).dot(way)
			low.append(Vector3(t.x, minf(lerpf(h.bottom.x, h.bottom.y, clampf(at, 0.0, 1.0)), t.y), t.z))
		if maxf(e[0].y - low[0].y, e[1].y - low[1].y) > 0.02:
			for mb in walls:
				_quad(mb, low[0], low[1], e[1], e[0], inwards, WALL)


## Drops the triangles above the ground that lie wholly in one of these: where a railing of the viaduct ran along the edge of a platform, and the black boards.
## Each of `where`: line, from, to, the least and the greatest distance from its middle, from which height to which, and true if what is solid there goes, too.
static func clear(d: Dictionary, where: Array, lines: Array[RailLine], shift: Vector3) -> void:
	var pieces: Array[PackedFloat32Array] = []
	var hard: Array[PackedFloat32Array] = []
	var all := AABB()
	for w: Array in where:
		for one in boxes_of(lines[w[0]], w[1], w[2], PackedFloat32Array([w[3], w[4], w[5], w[6]]), shift):
			pieces.append(one)
			if w.size() > 7:
				hard.append(one)
			var a := Vector3(one[0], one[1], one[2])
			var box := AABB(a, Vector3.ZERO).expand(a + Vector3(one[3] * one[6] * one[6], one[5], one[4] * one[6] * one[6])).grow(w[4] + 0.5)
			box = box.expand(a + Vector3.UP * (w[5] + minf(one[5], 0.0))).expand(a + Vector3.UP * (w[6] + maxf(one[5], 0.0)))
			all = box if all.size == Vector3.ZERO else all.merge(box)
	var v: PackedVector3Array = d["v"]
	var index: PackedInt32Array = d["i"]
	var out := index.slice(0, int(d["ground"]) * 3)
	for i in range(int(d["ground"]) * 3, index.size(), 3):
		if all.has_point(v[index[i]]):
			if _in_one(v[index[i]], pieces) & _in_one(v[index[i + 1]], pieces) & _in_one(v[index[i + 2]], pieces) != 0:
				continue
		out.append(index[i])
		out.append(index[i + 1])
		out.append(index[i + 2])
	d["i"] = out
	if hard.is_empty():
		return
	var hits: PackedVector3Array = d["hit"]
	var left := PackedVector3Array()
	for i in range(0, hits.size(), 3):
		if not (all.has_point(hits[i]) and _in_one(hits[i], hard) != 0 and _in_one(hits[i + 1], hard) != 0 and _in_one(hits[i + 2], hard) != 0):
			left.append_array(hits.slice(i, i + 3))
	d["hit"] = left


## Cuts whatever stands above the ground along the sides of these boxes, and takes away what is inside: a deck or a track that reaches across the wall beside a line, of which `clear` leaves every triangle alone. What is solid is cut as well.
## Each of `where`: line, from, to, half the width, from which height to which.
static func split(d: Dictionary, where: Array, lines: Array[RailLine], shift: Vector3) -> void:
	var places: Array[Transform3D] = []
	var back: Array[Transform3D] = []
	var boxes: Array[Array] = []
	var around: Array[AABB] = []
	var all := AABB()
	for w: Array in where:
		for piece in lines[w[0]].pieces(w[1], w[2]):
			var a := lines[w[0]].at(piece.x, 0.0) + shift
			var b := lines[w[0]].at(piece.y, 0.0) + shift
			var ahead := Vector3(b.x - a.x, 0.0, b.z - a.z)
			var long := ahead.length()
			ahead /= long
			var at := Transform3D(Basis(ahead, Vector3.UP, ahead.cross(Vector3.UP)), a)
			# In a bend two boxes side by side would leave a wedge.
			var box := [Vector3(-0.2, w[4] + minf(b.y - a.y, 0.0), -w[3]), Vector3(long + 0.2, w[5] + maxf(b.y - a.y, 0.0), w[3])]
			places.append(at)
			back.append(at.affine_inverse())
			boxes.append(box)
			around.append(at * AABB(box[0], box[1] - box[0]))
			all = around[-1] if places.size() == 1 else all.merge(around[-1])
	var v: PackedVector3Array = d["v"]
	var n: PackedVector3Array = d["n"]
	var c: PackedColorArray = d["c"]
	var u: PackedVector2Array = d["u"]
	var index: PackedInt32Array = d["i"]
	var out := index.slice(0, int(d["ground"]) * 3)
	for i in range(int(d["ground"]) * 3, index.size(), 3):
		var a := v[index[i]]
		var b := v[index[i + 1]]
		var e := v[index[i + 2]]
		var parts := _cut_up(a, b, e, all, around, places, back, boxes)
		if parts.size() == 1 and parts[0].is_empty():
			out.append_array([index[i], index[i + 1], index[i + 2]])
			continue
		for p in parts:
			var first := v.size()
			for q in p:
				var w := _shares(q, a, b, e)
				v.append(q)
				n.append((n[index[i]] * w.x + n[index[i + 1]] * w.y + n[index[i + 2]] * w.z).normalized())
				c.append(c[index[i]] * w.x + c[index[i + 1]] * w.y + c[index[i + 2]] * w.z)
				u.append(u[index[i]])
			for k in range(1, p.size() - 1):
				if (p[k] - p[0]).cross(p[k + 1] - p[0]).length_squared() > 0.000004:
					out.append_array([first, first + k, first + k + 1])
	d["i"] = out
	d["v"] = v
	d["n"] = n
	d["c"] = c
	d["u"] = u
	var hits: PackedVector3Array = d["hit"]
	var left := PackedVector3Array()
	for i in range(0, hits.size(), 3):
		var parts := _cut_up(hits[i], hits[i + 1], hits[i + 2], all, around, places, back, boxes)
		if parts.size() == 1 and parts[0].is_empty():
			left.append_array(hits.slice(i, i + 3))
		else:
			for p in parts:
				for k in range(1, p.size() - 1):
					left.append_array([p[0], p[k], p[k + 1]])
	d["hit"] = left


## What of a triangle lies outside all of these boxes. A single empty piece means: it touches none.
static func _cut_up(a: Vector3, b: Vector3, e: Vector3, all: AABB, around: Array[AABB], places: Array[Transform3D], back: Array[Transform3D], boxes: Array[Array]) -> Array[PackedVector3Array]:
	var whole: Array[PackedVector3Array] = [PackedVector3Array()]
	var low := a.min(b).min(e)
	var its := AABB(low, a.max(b).max(e) - low).grow(0.001)
	if not all.intersects(its):
		return whole
	var was_cut := false
	var parts: Array[PackedVector3Array] = [PackedVector3Array([a, b, e])]
	for m in places.size():
		if not around[m].intersects(its):
			continue
		var next: Array[PackedVector3Array] = []
		for p in parts:
			var t := back[m] * p
			if not _reaches(t, boxes[m]):
				next.append(p)
				continue
			was_cut = true
			for q in RailGallery._without(t, boxes[m]):
				next.append(places[m] * q)
		parts = next
	return parts if was_cut else whole


## Whether something of a flat piece lies within a box.
static func _reaches(t: PackedVector3Array, box: Array) -> bool:
	if not RailGallery._touches(t, box):
		return false
	var rest := t
	for axis: int in 3:
		for k in 2:
			var edge: float = box[k][axis]
			var sign_ := 1.0 if k == 0 else -1.0
			var within := PackedVector3Array()
			var last := rest[-1]
			for q in rest:
				var was := (last[axis] - edge) * sign_
				var is_ := (q[axis] - edge) * sign_
				if (was > 0.0) != (is_ > 0.0):
					within.append(last.lerp(q, was / (was - is_)))
				if is_ > 0.0:
					within.append(q)
				last = q
			if within.size() < 3:
				return false
			rest = within
	return true


## The pieces of a line between two places, as _in_one wants them. room: the least and the greatest distance from its middle, from which height to which.
static func boxes_of(line: RailLine, from: float, to: float, room: PackedFloat32Array, shift: Vector3) -> Array[PackedFloat32Array]:
	var out: Array[PackedFloat32Array] = []
	for piece in line.pieces(from, to):
		var a := line.at(piece.x, 0.0) + shift
		var b := line.at(piece.y, 0.0) + shift
		var way := (b - a) / maxf((b - a).length_squared(), 0.0001)
		out.append(PackedFloat32Array([a.x, a.y, a.z, way.x, way.z, b.y - a.y, (b - a).length(), room[0], room[1], room[2], room[3]]))
	return out


## Where a point lies in one of these pieces: how far along it (0 to 1), to the side of it, and above the rails.
static func place_in(q: Vector3, p: PackedFloat32Array) -> Vector3:
	var dx := q.x - p[0]
	var dz := q.z - p[2]
	var t := dx * p[3] + dz * p[4]
	return Vector3(t, (dx * p[4] - dz * p[3]) * p[6], q.y - p[1] - p[5] * t)


## 0 if a point lies in none of them, or else on which side of the line it may be: 1 on the left, 2 on the right, 3 if one of them means both. The deck reaches from one railing to the other.
static func _in_one(q: Vector3, pieces: Array[PackedFloat32Array]) -> int:
	var out := 0
	for p in pieces:
		var dx := q.x - p[0]
		var dz := q.z - p[2]
		var t := dx * p[3] + dz * p[4]
		var o := (dx * p[4] - dz * p[3]) * p[6]
		# On the outer side of a bend two pieces leave a wedge open, up to 0.4 m wide at the railing.
		var more := (0.3 + 0.03 * absf(o)) / p[6]
		if t < -more or t > 1.0 + more:
			continue
		var y := q.y - p[1] - p[5] * t
		if absf(o) > p[7] and absf(o) < p[8] and y > p[9] and y < p[10]:
			out |= 3 if p[7] < 0.0 else (2 if o < 0.0 else 1)
			if out == 3:
				break
	return out


## How much daylight there is at a place on the line: less and less in a tunnel.
static func light(line: RailLine, s: float) -> float:
	for m in line.mouths:
		var deep := (s - m.x) * m.y
		if deep > 0.0 and deep < m.z + 1.0:
			return maxf(DARK, pow(1.0 - minf(deep / FADES, 1.0), 2.0))
	return 1.0


## Half the width of the tunnel at a place in a mouth: where platforms end at it, it is as wide as they are (add_mouth).
static func half_at(line: RailLine, s: float) -> float:
	for m in line.mouths:
		var deep := (s - m.x) * m.y
		if deep > 0.0 and deep < m.z + 0.01:
			return line.dug_at(m.x - m.y * 1.0) - 0.3 if PassyStation.has_mouth(line, m) else HALF
	return HALF


## The end of a cutting: the wall under the street with its opening, and the tunnel behind it as far as one sees in.
static func add_mouth(line: RailLine, m: Vector4, shift: Vector3, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var wide := line.dug_at(m.x - m.y * 1.0)
	if wide == 0.0:
		wide = RailStation.INSIDE             # the platforms of the Bastille go on below the street as far as here
	var platforms := PassyStation.has_mouth(line, m)
	var outline := PackedVector2Array()
	if platforms:
		outline = PackedVector2Array([Vector2(-wide + 0.3, FLOOR), Vector2(-wide + 0.3, CEILING), Vector2(wide - 0.3, CEILING), Vector2(wide - 0.3, FLOOR)])
	else:
		outline.append(Vector2(-HALF, FLOOR))
		for k in 13:
			var angle := PI * (1.0 - k / 12.0)
			outline.append(Vector2(HALF * cos(angle), SPRING + RISE * sin(angle)))
		outline.append(Vector2(HALF, FLOOR))
	var way := m.y
	var place := func(deep: float, o: float, y: float) -> Vector3:
		return line.at(m.x + deep * way, o) + Vector3.UP * y + shift
	var out: Vector3 = (place.call(0.0, 0.0, 0.0) - place.call(1.0, 0.0, 0.0)).normalized()
	# The front, strip by strip across, up to a parapet above the street.
	var top := m.w + (0.18 if platforms else PARAPET)
	var station := RailStation.house_at(line, m)
	if station >= 0:
		top = RailStation.house_floor(line, station) - 0.1
	var edge := wide + (JAMB if not platforms else 0.0)
	var strips := PackedVector2Array([Vector2(-edge, FLOOR), Vector2(outline[0].x, FLOOR)])
	strips.append_array(outline.slice(1, outline.size() - 1))
	strips.append_array([Vector2(outline[-1].x, FLOOR), Vector2(edge, FLOOR)])
	for k in strips.size() - 1:
		var p := strips[k]
		var q := strips[k + 1]
		if q.x - p.x < 0.001:
			continue
		for mb: MeshBuilder in [seen, solid]:
			_quad(mb, place.call(0.0, p.x, p.y), place.call(0.0, q.x, q.y), place.call(0.0, q.x, top), place.call(0.0, p.x, top), out, WALL)
	for mb: MeshBuilder in [seen, solid]:
		_quad(mb, place.call(0.0, -edge, top), place.call(0.0, edge, top), place.call(0.4, edge, top), place.call(0.4, -edge, top), Vector3.UP, WALL)
		_quad(mb, place.call(0.4, -edge, top), place.call(0.4, edge, top), place.call(0.4, edge, top - 1.6), place.call(0.4, -edge, top - 1.6), -out, WALL)
		for s: float in [-1.0, 1.0]:
			var aside: Vector3 = (place.call(0.0, s, 0.0) - place.call(0.0, 0.0, 0.0)).normalized()
			_quad(mb, place.call(0.0, s * edge, top), place.call(0.4, s * edge, top), place.call(0.4, s * edge, top - 1.6), place.call(0.0, s * edge, top - 1.6), aside, WALL)
	# The tunnel.
	var steps := ceili(m.z / STEP)
	for i in steps:
		var a := m.z * i / steps
		var b := m.z * (i + 1) / steps
		var tint := VAULT * light(line, m.x + (a + b) * 0.5 * way)
		for k in outline.size() - 1:
			var p := outline[k]
			var q := outline[k + 1]
			var middle := (p + q) * 0.5
			var inwards: Vector3 = place.call(a, 0.0, 1.8) - place.call(a, middle.x, middle.y)
			var flat := (place.call(a, q.x, q.y) - place.call(a, p.x, p.y)).cross(out) as Vector3
			flat = flat.normalized() * signf(flat.dot(inwards))
			_quad(seen, place.call(a, p.x, p.y), place.call(a, q.x, q.y), place.call(b, q.x, q.y), place.call(b, p.x, p.y), flat, tint)
			if k == 0 or k == outline.size() - 2:
				_quad(solid, place.call(a, p.x, p.y), place.call(a, q.x, q.y), place.call(b, q.x, q.y), place.call(b, p.x, p.y), flat, tint)
		_quad(solid, place.call(a, outline[0].x, FLOOR), place.call(b, outline[0].x, FLOOR), place.call(b, outline[-1].x, FLOOR), place.call(a, outline[-1].x, FLOOR), Vector3.UP, tint)
	# What one sees at the end of that, and what stops everybody there while the tunnel behind it isn't built, is RailTunnel's.


static func _quad(mb: MeshBuilder, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, tint: Color) -> void:
	mb.add_quad(a, b, c, d, n, tint, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, STONE)
