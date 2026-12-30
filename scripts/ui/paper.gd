class_name Paper
extends RefCounted
## What is printed: the city plan (CityMap), and the same plan in the corner of the screen (Minimap).
## They look like a folding map of Paris of the 1980s: buff houses, white streets, a red felt-tip for the way.
## The colours of the plan itself are in minimap.gdshader (`printed`).

const TEXT: Font = preload("res://assets/fonts/BarlowSemiCondensed-Medium.ttf")
const BOLD: Font = preload("res://assets/fonts/BarlowSemiCondensed-SemiBold.ttf")

const SHEET := Color("fbf4e2")      ## The paper. The shader has it too (`sheet`).
const HALO := Color("fdf9ee")       ## Around letters and symbols, so that they stand out from the streets.
const INK := Color("2a2632")
const FADED := Color("6f6874")      ## Ink for what matters less.
const GRID := Color("2c62ad")       ## The squares and their letters and numbers.
const LANDMARK := Color("8e1b2b")
const RIVER := Color("1d5f93")
const FELT_TIP := Color("e2331f")   ## The way to the destination.
const PLAYER := Color("17479e")
const PARKING := Color("1c58b8")    ## The sign with the P: where the player's car stands.
const CAR := Color("5b5560")

## How bright paper is at night, on the dashboard and under a reading lamp: white glared in the dark street.
const DASHBOARD := Color(0.66, 0.61, 0.56)
const LAMP := Color(0.90, 0.86, 0.78)


## Text whose odd parts are written in bold: the keys in a line that explains them. Returns where it ends.
static func write(on: CanvasItem, at: Vector2, parts: Array[String], font_size: int, bold := GRID, plain := INK) -> float:
	for i in parts.size():
		var font := BOLD if i % 2 == 0 else TEXT
		on.draw_string(font, at, parts[i], HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, bold if i % 2 == 0 else plain)
		at.x += font.get_string_size(parts[i], HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
	return at.x


static func width_of(parts: Array[String], font_size: int) -> float:
	var width := 0.0
	for i in parts.size():
		width += (BOLD if i % 2 == 0 else TEXT).get_string_size(parts[i], HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
	return width


## The shade along a fold of the sheet, across its width.
static func fold() -> GradientTexture2D:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.46, 0.495, 0.505, 0.54, 1.0])
	g.colors = PackedColorArray([Color("6b5a3a00"), Color("6b5a3a26"), Color("6b5a3a38"), Color("ffffff66"), Color("6b5a3a14"), Color("6b5a3a00")])
	var t := GradientTexture2D.new()
	t.width = 128
	t.height = 1
	t.gradient = g
	return t
