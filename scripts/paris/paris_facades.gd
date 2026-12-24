class_name ParisFacades
extends RefCounted
## The measures of a facade: how many bays and floors, where the door and the shops are.
## Both versions of a wall use them: flat (paris_wall.gdshader) and modelled (ParisDetail).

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


## What paris_wall.gdshader needs besides the measures.
func code() -> float:
	return style + (8 if street else 0) + (16 if shops else 0) + 32 * (door + 1)
