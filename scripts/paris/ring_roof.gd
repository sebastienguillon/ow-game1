class_name RingRoof
## The roof over the northbound side of the ring road before the exit to the Porte Dauphine: beams of concrete from the wall of the cutting to a wall on
## the median, 200 m long, from one footbridge into the Bois de Boulogne to the next. "C'était un rendez-vous" begins in the dark below it (FilmRoute).
## The survey of the streets has only the footbridges, and so has the baked map. Like the hoardings (ParisPosters), the roof goes into its chunks when they are read.

const FROM := Vector3(-5571.7, 0.0, -1553.3)
const AHEAD := Vector3(0.533364, 0.0, -0.845886)
const ASIDE := Vector3(0.845886, 0.0, 0.533364)

## How far along, then to the right of the line through FROM: the parapet on the median, and the wall of the cutting (m). Measured on the finished map.
const SECTIONS: Array[Vector3] = [
	Vector3(-16.0, 1.95, 18.2), Vector3(-6.0, 1.10, 18.15), Vector3(0.0, 0.56, 18.47), Vector3(12.0, -0.44, 18.34), Vector3(24.0, -1.19, 17.92), Vector3(36.0, -1.59, 17.68),
	Vector3(48.0, -1.47, 17.56), Vector3(66.0, -1.11, 17.38), Vector3(84.0, -0.73, 17.20), Vector3(96.0, -0.47, 17.26), Vector3(108.0, -0.06, 17.59), Vector3(120.0, 0.63, 18.10),
	Vector3(132.0, 1.46, 18.57), Vector3(144.0, 2.28, 18.92), Vector3(156.0, 3.11, 19.68), Vector3(168.0, 3.93, 19.80), Vector3(174.0, 4.37, 20.00), Vector3(180.0, 4.82, 20.58), Vector3(184.5, 5.18, 21.20)]
## Its upper side at both ends, on the median and at the cutting (m): just below the footbridges.
const TOP: Array[Vector2] = [Vector2(19.55, 20.0), Vector2(16.75, 17.55)]

const BAY := 6.0                          ## From beam to beam (m).
const SLAB := 0.30
const BEAM := Vector2(0.45, 0.45)         ## Width, and how far it hangs below the slab.
const RIB := Vector2(0.30, 0.22)          ## What one sees of it from above.
const WALL := 1.65                        ## As good as the whole median. With a thin wall the light of the tunnel came out on its far side: see `darken`.
const BEHIND := 0.35                      ## The wall's face behind that of the parapet.
const LEDGE := 0.15                       ## The slab reaches so far beyond the wall...
const INTO := 0.30                        ## ...and into the cutting's.
const ABOVE := 2.4                        ## The light takes the street above for so much higher (m): what lies less than 2.5 m below that street, it counts as open.

## Where two sheets of the map meet, the bake left out a piece of the parapet beside the shoulder: both ends of the gap, metres along and to the right, and their upper edge.
const GAP: Array[Vector3] = [Vector3(63.55, 14.276, 13.51), Vector3(65.44, 14.319, 13.48)]
const THICK := 0.28
const PARAPET := Color(0.40, 0.395, 0.375, 0.0)

const PALE := Color(0.62 / 3.0, 0.61 / 3.0, 0.58 / 3.0, 1.0)
const GREY := Color(0.40 / 3.0, 0.40 / 3.0, 0.375 / 3.0, 1.0)       ## The slab from above, with dirt and moss.


static func length() -> float:
	return SECTIONS[-1].x - SECTIONS[0].x


## The section `s` metres along.
static func section(s: float) -> Vector3:
	for i in SECTIONS.size() - 1:
		if s <= SECTIONS[i + 1].x:
			return SECTIONS[i].lerp(SECTIONS[i + 1], maxf(s - SECTIONS[i].x, 0.0) / (SECTIONS[i + 1].x - SECTIONS[i].x))
	return SECTIONS[-1]


## The upper side of the slab, `o` metres to the right of the line.
static func top(s: float, o: float) -> float:
	var at := section(s)
	var ends := TOP[0].lerp(TOP[1], clampf((s - SECTIONS[0].x) / length(), 0.0, 1.0))
	return lerpf(ends.x, ends.y, clampf((o - at.y) / (at.z - at.y), 0.0, 1.0))


static func place(s: float, o: float, y: float) -> Vector3:
	return FROM + AHEAD * s + ASIDE * o + Vector3.UP * y


## Puts what belongs to this chunk into what its file holds: triangles to see and to run into. Runs on worker threads.
static func stand_in(key: Vector2i, d: Dictionary) -> void:
	if not Rect2(key.x * City.CHUNK, key.y * City.CHUNK, City.CHUNK, City.CHUNK).intersects(Rect2(-5600.0, -1730.0, 140.0, 200.0)):
		return
	var seen := MeshBuilder.new()
	var solid := MeshBuilder.new()
	var shift := Vector3(key.x, 0.0, key.y) * -City.CHUNK
	var bays := ceili(length() / BAY)
	for i in bays:
		var a := SECTIONS[0].x + i * BAY
		var b := minf(a + BAY, SECTIONS[-1].x)
		var m := section((a + b) * 0.5)
		if City.chunk_of(place(m.x, (m.y + m.z) * 0.5, 0.0)) == key:
			_bay(seen, solid, shift, a, b, i > 0)
	if City.chunk_of(place(GAP[0].x, GAP[0].y, 0.0)) == key:
		_close_gap(seen, solid, shift)
	if not seen.is_empty():
		seen.add_to_chunk(d)
		solid.add_to_hits(d["hit"])


static func _close_gap(seen: MeshBuilder, solid: MeshBuilder, shift: Vector3) -> void:
	var at := func(i: int, o: float, y: float) -> Vector3: return place(GAP[i].x, GAP[i].y + o, GAP[i].z + y) + shift
	for c: Array in [[at.call(0, 0.0, -1.05), at.call(1, 0.0, -1.05), at.call(1, 0.0, 0.0), at.call(0, 0.0, 0.0), -ASIDE],
			[at.call(0, THICK, -1.05), at.call(1, THICK, -1.05), at.call(1, THICK, 0.0), at.call(0, THICK, 0.0), ASIDE],
			[at.call(0, 0.0, 0.0), at.call(1, 0.0, 0.0), at.call(1, THICK, 0.0), at.call(0, THICK, 0.0), Vector3.UP]]:
		seen.add_quad(c[0], c[1], c[2], c[3], c[4], PARAPET, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2(ParisLook.CONCRETE, ParisDetail.SURFACE))
		solid.add_quad(c[0], c[1], c[2], c[3], c[4], Color.WHITE)


## The piece from a to b, with the beam at a.
static func _bay(seen: MeshBuilder, solid: MeshBuilder, shift: Vector3, a: float, b: float, beam: bool) -> void:
	var p := section(a)
	var q := section(b)
	var concrete := Vector2(ParisLook.CONCRETE, ParisDetail.SURFACE)
	# A line across the road at each end: outer edge of the slab, both faces of the wall, the cutting.
	var wall := BEHIND + WALL
	var at := func(s: float, o: float, below: float) -> Vector3: return place(s, o, top(s, o) - below) + shift
	var foot := func(s: float, o: float) -> Vector3: return place(s, o, 10.8) + shift
	var quad := func(c: Array, n: Vector3, tint: Color, stops: bool) -> void:
		seen.add_quad(c[0], c[1], c[2], c[3], n, tint, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, concrete)
		if stops:
			solid.add_quad(c[0], c[1], c[2], c[3], n, Color.WHITE)
	var p0 := p.y - wall - LEDGE
	var q0 := q.y - wall - LEDGE
	var p1 := p.z + INTO
	var q1 := q.z + INTO
	quad.call([at.call(a, p0, 0.0), at.call(b, q0, 0.0), at.call(b, q1, 0.0), at.call(a, p1, 0.0)], Vector3.UP, GREY, true)
	quad.call([at.call(a, p0, SLAB), at.call(b, q0, SLAB), at.call(b, q1, SLAB), at.call(a, p1, SLAB)], Vector3.DOWN, PALE, true)
	# The edge above the other carriageway, with a low kerb on it.
	quad.call([at.call(a, p0, SLAB), at.call(b, q0, SLAB), at.call(b, q0, -RIB.y), at.call(a, p0, -RIB.y)], -ASIDE, PALE, true)
	quad.call([at.call(a, p0, -RIB.y), at.call(b, q0, -RIB.y), at.call(b, q0 + RIB.x, -RIB.y), at.call(a, p0 + RIB.x, -RIB.y)], Vector3.UP, PALE, true)
	quad.call([at.call(a, p0 + RIB.x, 0.0), at.call(b, q0 + RIB.x, 0.0), at.call(b, q0 + RIB.x, -RIB.y), at.call(a, p0 + RIB.x, -RIB.y)], ASIDE, PALE, false)
	# The wall on the median.
	quad.call([foot.call(a, p.y - wall), foot.call(b, q.y - wall), at.call(b, q.y - wall, SLAB), at.call(a, p.y - wall, SLAB)], -ASIDE, PALE, true)
	quad.call([foot.call(a, p.y - BEHIND), foot.call(b, q.y - BEHIND), at.call(b, q.y - BEHIND, SLAB), at.call(a, p.y - BEHIND, SLAB)], ASIDE, PALE, true)
	if not beam:
		return
	# The beam: a rib on the slab and a deeper one below it.
	var o0 := p.y - BEHIND
	for side: float in [-0.5, 0.5]:
		var s := a + BEAM.x * side
		quad.call([at.call(s, o0, SLAB), at.call(s, p1, SLAB), at.call(s, p1, SLAB + BEAM.y), at.call(s, o0, SLAB + BEAM.y)], AHEAD * signf(side), PALE, false)
		s = a + RIB.x * side
		quad.call([at.call(s, p0, 0.0), at.call(s, p1, 0.0), at.call(s, p1, -RIB.y), at.call(s, p0, -RIB.y)], AHEAD * signf(side), PALE, false)
	quad.call([at.call(a - BEAM.x * 0.5, o0, SLAB + BEAM.y), at.call(a + BEAM.x * 0.5, o0, SLAB + BEAM.y), at.call(a + BEAM.x * 0.5, p1, SLAB + BEAM.y), at.call(a - BEAM.x * 0.5, p1, SLAB + BEAM.y)],
		Vector3.DOWN, PALE, true)
	quad.call([at.call(a - RIB.x * 0.5, p0, -RIB.y), at.call(a + RIB.x * 0.5, p0, -RIB.y), at.call(a + RIB.x * 0.5, p1, -RIB.y), at.call(a - RIB.x * 0.5, p1, -RIB.y)], Vector3.UP, PALE, false)


## The picture of the street heights has the road below. With the roof in it, the light knows that the road is covered (city_covered), and no street lamp shines in.
## `bytes`: one sheet of it, a pixel per metre, height and lamp light in half floats.
static func darken(corner: Vector2, size: Vector2i, bytes: PackedByteArray) -> void:
	if not Rect2(corner, size).intersects(Rect2(-5600.0, -1730.0, 140.0, 200.0)):
		return
	for z in range(maxi(int(-1730.0 - corner.y), 0), mini(int(-1530.0 - corner.y), size.y)):
		for x in range(maxi(int(-5600.0 - corner.x), 0), mini(int(-5460.0 - corner.x), size.x)):
			var p := Vector3(corner.x + x + 0.5, 0.0, corner.y + z + 0.5) - FROM
			var s := p.dot(AHEAD)
			if s < SECTIONS[0].x or s > SECTIONS[-1].x:
				continue
			var o := p.dot(ASIDE)
			var at := section(s)
			# A pixel is as wide as a wall is thick: the edge of what is covered runs through the middle of both walls, or one sees its steps in the light.
			if o > at.y - BEHIND - WALL * 0.5 and o < at.z + INTO * 2.0:
				var i := (z * size.x + x) * 4
				bytes.encode_half(i, top(s, minf(o, at.z)) + ABOVE)
				bytes.encode_half(i + 2, 0.0)
