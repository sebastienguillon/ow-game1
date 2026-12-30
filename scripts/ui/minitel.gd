class_name Minitel
extends Control
## The terminal that shows the menus: a beige case around a screen of 25 rows with 40 characters each, in eight shades of grey.
## Whatever stands on it is written into cells with `put` and drawn by minitel.gdshader. There are no other letters, sizes or shades, as on the real one.
## MinitelMenu makes a menu of it, CommandLine the directory. The characters and the roofs of Paris come from tools/minitel.py.

const COLUMNS := 40
const ROWS := 25
const DOTS := Vector2(8.0, 10.0)          ## Of a character.
const DOT := 3.0                          ## The size of a dot on the screen, at a height of 900.
const MARGIN := Vector2(7.0, 5.0)         ## Dots of glass around the characters. The same as in minitel.gdshader.
const RIM := 12.0                         ## The dark frame around the glass...
const CASE := 30.0                        ## ...and the beige one around that.

## Shades: 0 is black.
const DARK := 1
const GREY := 3
const LIGHT := 5
const WHITE := 7

## How a character is drawn. The same numbers as in minitel.gdshader and tools/minitel.py.
const WIDE := 1
const TALL := 2
const RIGHT_HALF := 4
const LOWER_HALF := 8
const BLINKING := 16
const MOSAIC := 64

const FONT: Texture2D = preload("res://assets/ui/minitel_font.png")
const ROOFS: Texture2D = preload("res://assets/ui/minitel_paris.png")
const GLASS: Shader = preload("res://shaders/minitel.gdshader")
## The characters of the font are in the order of Latin-1. These sit where Latin-1 has none.
const ELSEWHERE := {"’": 0x92, "‘": 0x91, "“": 0x93, "”": 0x94, "…": 0x85, "–": 0x96, "—": 0x97, "œ": 0x9C, "Œ": 0x8C, "ÿ": 0xFF, "←": 0x81, "→": 0x8D, "↑": 0x8F, "↓": 0x90}
const LINE_TIME := 0.012                  ## A page arrives row by row, as through a modem, but a hundred times as fast.

var _cells := Image.create_empty(COLUMNS, ROWS, false, Image.FORMAT_RGB8)
var _picture := ImageTexture.create_from_image(_cells)
var _glass := ColorRect.new()
var _changed := false
var _arriving: Tween
var _mouse_from := Vector2.INF            ## Where the mouse rested when the page came.


func _init() -> void:
	var inner := (Vector2(COLUMNS, ROWS) * DOTS + MARGIN * 2.0) * DOT
	custom_minimum_size = inner + Vector2.ONE * (RIM + CASE) * 2.0
	var m := ShaderMaterial.new()
	m.shader = GLASS
	m.set_shader_parameter("cells", _picture)
	m.set_shader_parameter("font", FONT)
	_glass.material = m
	_glass.position = Vector2.ONE * (RIM + CASE)
	_glass.size = inner
	_glass.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_glass)


func _draw() -> void:
	var whole := Rect2(Vector2.ZERO, custom_minimum_size)
	draw_style_box(Enamel.box(Color("b3a78c"), Color.TRANSPARENT, 0, Vector2.ZERO, 26, 30), whole)
	draw_style_box(Enamel.box(Color("cdc2a8"), Color.TRANSPARENT, 0, Vector2.ZERO, 24, 0), whole.grow_individual(-1.0, -1.0, -2.0, -5.0))
	draw_style_box(Enamel.box(Color("8f856d"), Color.TRANSPARENT, 0, Vector2.ZERO, 30, 0), whole.grow(-CASE + 3.0))
	draw_style_box(Enamel.box(Color("26241f"), Color.TRANSPARENT, 0, Vector2.ZERO, 28, 0), whole.grow(-CASE))


func clear() -> void:
	_cells.fill(Color.BLACK)
	put(38, 0, "C", WHITE)      # connected: the terminal's own row says so
	_touch()


## Writes `text` from a cell on, and gives the column behind it. What lies beyond the screen is cut off. `size`: WIDE, TALL or both, for letters of twice the size;
## a wide one takes two columns, a tall one the row below as well.
func put(column: int, row: int, text: String, shade := LIGHT, ground := 0, size := 0) -> int:
	var wide := 2 if size & WIDE else 1
	var tall := 2 if size & TALL else 1
	for c in text:
		for y in tall:
			for x in wide:
				put_cell(column + x, row + y, code_of(c), shade, ground, size | (RIGHT_HALF if x > 0 else 0) | (LOWER_HALF if y > 0 else 0))
		column += wide
	return column


## The same, ending before `column`.
func put_left_of(column: int, row: int, text: String, shade := LIGHT, ground := 0) -> void:
	put(column - text.length(), row, text, shade, ground)


func put_cell(column: int, row: int, code: int, shade: int, ground: int, how: int) -> void:
	if column < 0 or column >= COLUMNS or row < 0 or row >= ROWS:
		return
	_cells.set_pixel(column, row, Color8(code, shade | ground << 3, how))
	_touch()


## A line across the screen.
func put_line(row: int, shade := DARK) -> void:
	put(0, row, "—".repeat(COLUMNS), shade)


## A picture made of characters, from a row on (see tools/minitel.py).
func put_picture(row: int, picture: Texture2D) -> void:
	var from := picture.get_image()
	from.convert(Image.FORMAT_RGB8)
	_cells.blit_rect(from, Rect2i(Vector2i.ZERO, from.get_size()), Vector2i(0, row))
	_touch()


## Black letters on white, for a key: the name on the keyboard of today, and what it is on the Minitel. Ends before `column`, and gives its place in cells.
func put_key(column: int, row: int, key: String, called: String) -> Rect2i:
	var label := " %s " % called
	put_left_of(column, row, label, 0, WHITE)
	put_left_of(column - label.length() - 1, row, key, GREY)
	var from := column - label.length() - 1 - key.length()
	return Rect2i(from, row, column - from, 1)


## Lets the page arrive row by row. Nothing waits for it.
func arrive() -> void:
	_mouse_from = Vector2.INF
	if _arriving != null:
		_arriving.kill()
	_arriving = create_tween()
	_arriving.tween_method(func(rows: float) -> void: _glass.material.set_shader_parameter("arrived", rows), 0.0, float(ROWS), LINE_TIME * ROWS)


## Whether the player moves the mouse. It may rest above a line when a page comes, which must not choose that line.
func is_mouse_moved(to: Vector2) -> bool:
	if _mouse_from == Vector2.INF:
		_mouse_from = to
	elif to.distance_to(_mouse_from) > 3.0:
		_mouse_from = Vector2(-INF, 0.0)      # from here on, every time
	return _mouse_from.x == -INF


## The cell below a place on this control. Beyond the screen it is one that doesn't exist.
func cell_at(at: Vector2) -> Vector2i:
	return Vector2i((((at - _glass.position) / DOT - MARGIN) / DOTS).floor())


## What stands in a row, without the spaces at its end. For the tests.
func read(row: int) -> String:
	var out := ""
	for x in COLUMNS:
		var c := _cells.get_pixel(x, row)
		var how := c.b8
		if how & (MOSAIC | RIGHT_HALF | LOWER_HALF) == 0:
			var where: Variant = ELSEWHERE.find_key(c.r8)
			out += where if where != null else String.chr(maxi(c.r8, 32))
	return out.rstrip(" ")


static func code_of(c: String) -> int:
	return ELSEWHERE.get(c, c.unicode_at(0) if c.unicode_at(0) < 256 else 0x3F)      # else a question mark


## `text` in rows of at most `width` characters. A word that is longer than a row is cut.
static func in_rows(text: String, width: int) -> PackedStringArray:
	var rows := PackedStringArray()
	width = maxi(width, 1)
	for part in text.split("\n"):
		var row := ""
		for word in part.split(" ", false):
			while word.length() > width:
				if not row.is_empty():
					rows.append(row)
					row = ""
				rows.append(word.left(width))
				word = word.substr(width)
			if not row.is_empty() and row.length() + 1 + word.length() > width:
				rows.append(row)
				row = ""
			row += (" " if not row.is_empty() else "") + word
		rows.append(row)
	return rows


func _touch() -> void:
	if not _changed:
		_changed = true
		_show.call_deferred()      # once, however much is written


func _show() -> void:
	_changed = false
	_picture.update(_cells)
