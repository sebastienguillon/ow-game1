class_name StreetPlate
extends Control
## The street the player is in, as the blue enamel plate with the green rim that hangs at its corners. It always has the same size,
## so that nothing above it moves: a long name stands in two rows. Drawn anew only when the street changes.

const SIZE := Vector2(220.0, 78.0)
const RIM := 5.0
const ONE_ROW := 30                 ## Height of the letters (px): of a name in one row, and the smallest there before it takes two.
const ONE_ROW_LEAST := 23
const TWO_ROWS := 19

var street := ""
var arrondissement := ""            ## "4e", "1er", or "" in the suburbs: their plates name none.


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false


func show_street(to: String, number: String) -> void:
	if to == street and number == arrondissement:
		return
	street = to
	arrondissement = number
	visible = not street.is_empty()
	queue_redraw()


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, SIZE)
	draw_style_box(Enamel.box(Enamel.GREEN, Color("0c2f1d"), 1), r)
	var field := r.grow(-RIM)
	draw_rect(field, Enamel.BLUE)
	draw_rect(field.grow(-1.0), Color(Enamel.WHITE, 0.92), false, 1.5)
	var middle := field.get_center()
	if not arrondissement.is_empty():
		_draw_arrondissement(Vector2(middle.x, field.position.y + 17.0))
		middle.y += 7.0

	var rows := Enamel.in_rows(street.to_upper(), field.size.x - 16.0, ONE_ROW, ONE_ROW_LEAST, TWO_ROWS)
	var font_size := int(rows[-1])
	rows.resize(rows.size() - 1)
	for i in rows.size():
		var base := middle.y + (i - (rows.size() - 1) * 0.5) * 21.0 + font_size * 0.41
		draw_string(Enamel.PLATE, Vector2(field.position.x, base), rows[i], HORIZONTAL_ALIGNMENT_CENTER, field.size.x, font_size, Enamel.WHITE)


## "4e Arrt" with small raised letters, as the city writes it.
func _draw_arrondissement(at: Vector2) -> void:
	var digits := arrondissement.rstrip("er")
	var parts: Array[String] = [digits, arrondissement.substr(digits.length()), " Arr", "t"]
	var sizes := [13, 9, 13, 9]
	var width := 0.0
	for i in 4:
		width += Enamel.width_of(Enamel.PLATE, parts[i], sizes[i])
	at.x -= width * 0.5
	for i in 4:
		draw_string(Enamel.PLATE, at - Vector2(0.0, 4.0 * (i % 2)), parts[i], HORIZONTAL_ALIGNMENT_LEFT, -1, sizes[i], Enamel.WHITE)
		at.x += Enamel.width_of(Enamel.PLATE, parts[i], sizes[i])
