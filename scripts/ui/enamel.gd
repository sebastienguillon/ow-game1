class_name Enamel
extends RefCounted
## What stands in the street and tells the player something while they play: plates, direction signs, panels.
## Paper is for the map. StreetPlate, DirectionSign and Speedometer draw themselves, the rest are labels in these boxes.

const PLATE: Font = preload("res://assets/fonts/FjallaOne-Regular.ttf")      ## As on the plates of the city's houses (street_things.py).
const SIGN: Font = preload("res://assets/fonts/BarlowSemiCondensed-SemiBold.ttf")
const PLACE: Font = preload("res://assets/fonts/BarlowSemiCondensed-SemiBoldItalic.ttf")    ## Signs name streets and quarters in italics.

const BLUE := Color("1c4488")
const GREEN := Color("1d6a43")
const WHITE := Color("f7f6ee")
const SHEET_METAL := Color("fbfbf7")      ## The white of a direction sign.
const BLACK := Color("14141a")

## How bright all of this is at night, under the lamps of the street.
const NIGHT := Color(0.76, 0.73, 0.68)


## A flat box with a soft shadow. `inside` is the room around its text (left and right, above and below).
static func box(fill: Color, border := Color.TRANSPARENT, width := 0, inside := Vector2.ZERO, corner := 2, shadow := 6) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fill
	s.border_color = border
	s.set_border_width_all(width)
	s.set_corner_radius_all(corner)
	s.content_margin_left = inside.x
	s.content_margin_right = inside.x
	s.content_margin_top = inside.y
	s.content_margin_bottom = inside.y
	s.shadow_color = Color(0.0, 0.0, 0.0, 0.4)
	s.shadow_size = shadow
	s.shadow_offset = Vector2(0.0, 2.0)
	return s


static func letters(font: Font, font_size: int, color: Color) -> LabelSettings:
	var l := LabelSettings.new()
	l.font = font
	l.font_size = font_size
	l.font_color = color
	return l


static func width_of(font: Font, text: String, font_size: int) -> float:
	return font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x


## The text, or as much of its beginning as there is room for.
static func fit(font: Font, text: String, room: float, font_size: int) -> String:
	if width_of(font, text, font_size) <= room:
		return text
	var trimmed := text
	while trimmed.length() > 3 and width_of(font, trimmed + "…", font_size) > room:
		trimmed = trimmed.left(trimmed.length() - 1)
	return trimmed.strip_edges() + "…"


## How a name stands on a plate: its one or two rows, and at the end the height of its letters. `one`: in a single row, and the `least` there before it takes two.
static func in_rows(text: String, room: float, one: int, least: int, two: int) -> PackedStringArray:
	var font_size := one
	while font_size > least and width_of(PLATE, text, font_size) > room:
		font_size -= 1
	var rows := PackedStringArray([text])
	if width_of(PLATE, text, font_size) > room:
		rows = in_two(text)
		font_size = mini(font_size, two)
		for row in rows:
			while font_size > 8 and width_of(PLATE, row, font_size) > room:
				font_size -= 1
	rows.append(str(font_size))
	return rows


## A name in two rows of about the same length, as the city breaks it on its plates (`names_picture` in street_things.py).
static func in_two(text: String) -> PackedStringArray:
	var best := -1
	var least := 1 << 30
	var at := text.find(" ")
	while at >= 0:
		var off := absi(at - (text.length() - at - 1))
		if off < least:
			least = off
			best = at
		at = text.find(" ", at + 1)
	return PackedStringArray([text]) if best < 0 else PackedStringArray([text.left(best), text.substr(best + 1)])
