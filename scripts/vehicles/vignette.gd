class_name Vignette
extends RefCounted
## The vignette of 1984: the sticker that said the yearly car tax was paid, on the inside of the windscreen in its lower corner on the
## passenger's side. tools/vignette.py draws it and finds its place on every model (VignettePlaces). Taxis have the free one with a G.
## Buses, the State's own cars and the Lincoln with its American plates have none.
##
## It is part of the car's meshes, in the material of the body, so that it lies in the shadow like the rest of the car: a second surface of
## the glass close by, and a few triangles of the body from 16 m on. Its front lies a hair before the pane, for nothing can be drawn in
## the glass itself, and shines like it. Its brown back is what one sees through the rear window.

const PART := 39                   ## Its number in car.gdshaderinc.
const MARK := 8                    ## The first cell in UV.y: 1 to 5 mark emblems, lettering and corners there (tools/blender/badges.py).
const RIM := 10.0 / 255.0          ## Paper around the hexagon in its cell of the picture (tools/vignette.py).
## Its middle and its corners, round from the top, as shares of its width and height.
const HEXAGON: Array[Vector2] = [Vector2(0.0, 0.0), Vector2(0.0, 0.5), Vector2(0.5, 0.25), Vector2(0.5, -0.25),
	Vector2(0.0, -0.5), Vector2(-0.5, -0.25), Vector2(-0.5, 0.25)]
const BEHIND := 0.3                ## How much daylight its back gets, in the cabin.


static func wears(model: String) -> bool:
	return VignettePlaces.PLACES.has(model)


## Front and back as arrays for a mesh, in the space of the model (road at y = 0).
static func arrays_of(model: String) -> Array:
	var place: Dictionary = VignettePlaces.PLACES[model]
	var at: Array = place["at"]
	var towards: Array = place["normals"]
	var lift: Array = place["lift"]
	var vertices := PackedVector3Array()
	var normals := PackedVector3Array()
	var uvs := PackedVector2Array()
	var colors := PackedColorArray()
	var indices := PackedInt32Array()
	for side in 2:
		var first := vertices.size()
		for i in HEXAGON.size():
			var n := Vector3(towards[i * 3], towards[i * 3 + 1], towards[i * 3 + 2]).normalized()
			vertices.append(Vector3(at[i * 3], at[i * 3 + 1], at[i * 3 + 2]) + n * (lift[0] if side == 0 else -lift[1]))
			normals.append(n if side == 0 else -n)
			uvs.append(Vector2(PART, MARK + (place["cell"] if side == 0 else VignettePlaces.BACK)))
			var u := Vector2(0.5 + HEXAGON[i].x * (1.0 - 2.0 * RIM), 0.5 - HEXAGON[i].y * (1.0 - 2.0 * RIM))
			colors.append(Color(u.x, u.y, 1.0 if side == 0 else BEHIND))
		for i in range(1, HEXAGON.size()):
			var next := i % (HEXAGON.size() - 1) + 1
			indices.append_array([first, first + i, first + next] if side == 0 else [first, first + next, first + i])
	var out := []
	out.resize(Mesh.ARRAY_MAX)
	out[Mesh.ARRAY_VERTEX] = vertices
	out[Mesh.ARRAY_NORMAL] = normals
	out[Mesh.ARRAY_TEX_UV] = uvs
	out[Mesh.ARRAY_COLOR] = colors
	out[Mesh.ARRAY_INDEX] = indices
	return out


## A copy of a body's arrays with the sticker on it (or the same arrays, if the model has none).
static func added(body: Array, model: String) -> Array:
	if not wears(model):
		return body
	var out := body.duplicate(true)      # deep, or the sticker would end up in the cache of the simplified cars, too
	var more := arrays_of(model)
	var first := (out[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
	for kind: int in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_COLOR]:
		out[kind].append_array(more[kind])
	for i: int in more[Mesh.ARRAY_INDEX]:
		out[Mesh.ARRAY_INDEX].append(first + i)
	return out
