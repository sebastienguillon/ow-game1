class_name CityChunk
extends Node3D
## One 200 x 200 m piece of the city. Far away it is only a mesh; near the
## player ChunkBuilder.add_detail() gives it trees and collision.

var key := Vector2i.ZERO
var full := false
var detail: Node3D = null
## Boxes (local space) that become colliders when the chunk gets its detail.
var collider_boxes: Array[AABB] = []
## Tree dictionaries from City.block_trees() (world space).
var trees: Array = []
