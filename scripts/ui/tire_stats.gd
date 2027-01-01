class_name TireStats
extends Control
## The player's tire readings under the clock (F3). Draw only when the rounded values change.

const SIZE := Vector2(382, 148)
const WHEELS := ["AV G", "AV D", "AR G", "AR D"]
const OUTLINE := Color(0, 0, 0, 0.88)
const LIMIT := Color("ffce72")
const CLEAR := Color("a6f1dc")

var _car := 0
var _delay := 0.0
var _rpm := 0
var _cause := ""
var _rows: Array[Vector4i] = [Vector4i.ZERO, Vector4i.ZERO, Vector4i.ZERO, Vector4i.ZERO]


func sample(v: Vehicle, engine: Drivetrain, delta: float) -> void:
	_delay -= delta
	if visible and _car == v.get_instance_id() and _delay > 0.0:
		return
	_car = v.get_instance_id()
	_delay = 0.1
	var t := v.tires
	var rpm := roundi(engine.rpm) if engine != null else 0
	var cause := ""
	if v.slide > 0.22:
		if t.brake > maxf(t.corner, t.power):
			cause = "Freinage"
		elif t.power > t.corner:
			cause = "Patinage"
		else:
			cause = "Virage"
	var changed := not visible or rpm != _rpm or cause != _cause
	_rpm = rpm
	_cause = cause
	for i in Vehicle.WHEELS:
		# Signed slip angle. Suppress the meaningless angle of a tire nearly at rest.
		var angle := atan2(t.lateral[i], absf(t.road[i])) if absf(t.road[i]) + absf(t.lateral[i]) > 0.5 else 0.0
		var reading := Vector4i(roundi(t.road[i] * 3.6), roundi(v.tread_speed[i] * 3.6),
			roundi(rad_to_deg(angle)), roundi(t.grip[i] * 100.0))
		if _rows[i] != reading:
			_rows[i] = reading
			changed = true
	show()
	if changed:
		queue_redraw()


func _draw() -> void:
	_text(0, 16, "PNEUS", CLEAR)
	_text(66, 16, "%d tr/min" % _rpm)
	_text(382, 16, _cause, LIMIT, true)
	_text(114, 43, "Sol km/h", Color.WHITE, true)
	_text(204, 43, "Roue km/h", Color.WHITE, true)
	_text(265, 43, "Dérive", Color.WHITE, true)
	_text(382, 43, "Adh. utilisée", Color.WHITE, true)
	for i in Vehicle.WHEELS:
		var y := 66 + i * 24
		var row := _rows[i]
		_text(0, y, WHEELS[i])
		if row.w < 0:
			_text(382, y, "Sans appui", LIMIT, true)
			continue
		_text(114, y, str(row.x), Color.WHITE, true)
		_text(204, y, str(row.y), LIMIT if absi(row.x - row.y) > 2 else Color.WHITE, true)
		_text(265, y, "%d°" % row.z, Color.WHITE, true)
		var ink := LIMIT if row.w >= 95 else CLEAR
		_text(320, y, "%d %%" % row.w, ink, true)
		draw_rect(Rect2(328, y - 10, 54, 9), OUTLINE)
		draw_rect(Rect2(330, y - 8, row.w * 0.5, 5), ink)


func _text(x: int, y: int, text: String, ink := Color.WHITE, align_right := false) -> void:
	var pos := Vector2(x, y)
	if align_right:
		pos.x -= Enamel.width_of(Paper.BOLD, text, 16)
	draw_string_outline(Paper.BOLD, pos, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, 4, OUTLINE)
	draw_string(Paper.BOLD, pos, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, ink)
