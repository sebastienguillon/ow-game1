class_name GpsCard
extends Control
## Compact turn-by-turn GPS navigation card rendered above the minimap.
## Only redraws when the displayed maneuver, rounded distance, or fade changes.

const FADE_IN := 0.22
const HOLD := 2.4
const FADE_OUT := 0.75
const CARD_BG := Color(0.065, 0.095, 0.135, 0.84)
const CARD_BORDER := Color(0.84, 0.28, 0.98, 0.55)
const PAPER := Color("f6f5ea")
const SUBTEXT := Color("d7dde4")
const MUTED := Color("d6a4e8")

var _bold := FontVariation.new()
var _active := false
var _turn_kind: int = GpsRouter.Turn.STRAIGHT
var _primary := ""
var _secondary := ""
var _total := ""
var _arrived_mode := false
var _arrived_timer := -1.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bold.base_font = ThemeDB.fallback_font
	_bold.variation_embolden = 0.65
	visible = false


func sync(gps: GpsRouter) -> void:
	if gps == null or not gps.active:
		_active = false
		if _arrived_timer < 0.0:
			visible = false
		return
	_arrived_timer = -1.0
	_arrived_mode = false
	_active = true
	visible = true
	modulate.a = 1.0

	var kind := gps.next_turn_kind
	var primary := GpsRouter.format_distance(gps.next_turn_dist)
	var total := "" if kind == GpsRouter.Turn.ARRIVE else GpsRouter.format_distance(gps.remaining_distance)
	var secondary := gps.next_turn_street
	if kind == GpsRouter.Turn.ARRIVE:
		if gps.next_turn_dist < 30.0:
			primary = "Arriving"
		secondary = gps.destination_name if not gps.destination_name.is_empty() else "Destination"
	elif secondary.is_empty():
		secondary = GpsRouter.turn_label(kind)

	if kind != _turn_kind or primary != _primary or secondary != _secondary or total != _total:
		_turn_kind = kind
		_primary = primary
		_secondary = secondary
		_total = total
		queue_redraw()


func show_arrived(place: String) -> void:
	_active = false
	_arrived_mode = true
	_arrived_timer = 0.0
	_turn_kind = GpsRouter.Turn.ARRIVE
	_primary = "Arrived"
	_secondary = place if not place.is_empty() else "Destination"
	_total = ""
	visible = true
	modulate.a = 0.0
	queue_redraw()


func step(delta: float) -> void:
	if _arrived_timer < 0.0:
		return
	_arrived_timer += delta
	var total_t := FADE_IN + HOLD + FADE_OUT
	if _arrived_timer >= total_t:
		_arrived_timer = -1.0
		_arrived_mode = false
		if not _active:
			visible = false
		return
	var a := 1.0
	if _arrived_timer < FADE_IN:
		a = smoothstep(0.0, 1.0, _arrived_timer / FADE_IN)
	elif _arrived_timer > FADE_IN + HOLD:
		a = 1.0 - smoothstep(0.0, 1.0, (_arrived_timer - FADE_IN - HOLD) / FADE_OUT)
	modulate.a = a


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	var accent := MenuStyle.ACCENT if _arrived_mode else Minimap.ROUTE_COLOR
	var border := Color(accent, 0.65)
	draw_rect(r, CARD_BG, true)
	draw_rect(Rect2(0.0, 0.0, 4.0, size.y), accent, true)
	draw_rect(r, border, false, 1.5)

	_draw_turn_icon(Vector2(27.0, size.y * 0.5), _turn_kind, accent)

	var font := ThemeDB.fallback_font
	var text_x := 50.0
	var right_pad := 10.0
	var max_w := size.x - text_x - right_pad

	if not _total.is_empty():
		var tw := font.get_string_size(_total, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
		draw_string(font, Vector2(size.x - right_pad - tw, 25.0), _total, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, MUTED)
		draw_string(_bold, Vector2(text_x, 26.0), _primary, HORIZONTAL_ALIGNMENT_LEFT, maxf(max_w - tw - 8.0, 40.0), 19, PAPER)
	else:
		draw_string(_bold, Vector2(text_x, 26.0), _primary, HORIZONTAL_ALIGNMENT_LEFT, max_w, 19, accent if _arrived_mode else PAPER)

	var label := _fit_text(font, _secondary, max_w, 14)
	draw_string(font, Vector2(text_x, 48.0), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, SUBTEXT)


static func _fit_text(font: Font, text: String, max_w: float, font_size: int) -> String:
	if font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x <= max_w:
		return text
	var trimmed := text
	while trimmed.length() > 3 and font.get_string_size(trimmed + "…", HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x > max_w:
		trimmed = trimmed.left(trimmed.length() - 1)
	return trimmed.strip_edges() + "…"


func _draw_turn_icon(c: Vector2, kind: int, accent: Color) -> void:
	match kind:
		GpsRouter.Turn.ARRIVE:
			draw_circle(c, 12.0, Color(accent, 0.25), true, -1.0, true)
			draw_circle(c, 8.0, accent, true, -1.0, true)
			draw_circle(c, 3.2, PAPER, true, -1.0, true)
		GpsRouter.Turn.STRAIGHT:
			draw_line(c + Vector2(0.0, 14.0), c + Vector2(0.0, -7.0), PAPER, 3.5, true)
			_draw_head(c + Vector2(0.0, -14.0), Vector2.UP, PAPER)
		GpsRouter.Turn.RIGHT:
			draw_polyline(PackedVector2Array([
				c + Vector2(-6.0, 14.0), c + Vector2(-6.0, -2.0), c + Vector2(-4.0, -5.0), c + Vector2(7.0, -5.0),
			]), PAPER, 3.5, true)
			_draw_head(c + Vector2(14.0, -5.0), Vector2.RIGHT, PAPER)
		GpsRouter.Turn.LEFT:
			draw_polyline(PackedVector2Array([
				c + Vector2(6.0, 14.0), c + Vector2(6.0, -2.0), c + Vector2(4.0, -5.0), c + Vector2(-7.0, -5.0),
			]), PAPER, 3.5, true)
			_draw_head(c + Vector2(-14.0, -5.0), Vector2.LEFT, PAPER)
		GpsRouter.Turn.SLIGHT_RIGHT:
			draw_line(c + Vector2(-4.0, 14.0), c + Vector2(-4.0, -11.0), Color(PAPER, 0.28), 2.5, true)
			draw_polyline(PackedVector2Array([
				c + Vector2(-4.0, 14.0), c + Vector2(-4.0, 2.0), c + Vector2(6.0, -8.0),
			]), PAPER, 3.5, true)
			_draw_head(c + Vector2(11.0, -13.0), Vector2(1.0, -1.0).normalized(), PAPER)
		GpsRouter.Turn.SLIGHT_LEFT:
			draw_line(c + Vector2(4.0, 14.0), c + Vector2(4.0, -11.0), Color(PAPER, 0.28), 2.5, true)
			draw_polyline(PackedVector2Array([
				c + Vector2(4.0, 14.0), c + Vector2(4.0, 2.0), c + Vector2(-6.0, -8.0),
			]), PAPER, 3.5, true)
			_draw_head(c + Vector2(-11.0, -13.0), Vector2(-1.0, -1.0).normalized(), PAPER)
		GpsRouter.Turn.UTURN:
			draw_polyline(PackedVector2Array([
				c + Vector2(6.0, 14.0), c + Vector2(6.0, -5.0), c + Vector2(3.0, -10.0),
				c + Vector2(-3.0, -10.0), c + Vector2(-6.0, -5.0), c + Vector2(-6.0, 5.0),
			]), PAPER, 3.5, true)
			_draw_head(c + Vector2(-6.0, 12.0), Vector2.DOWN, PAPER)


func _draw_head(tip: Vector2, dir: Vector2, color: Color) -> void:
	var side := Vector2(-dir.y, dir.x)
	draw_colored_polygon(PackedVector2Array([
		tip,
		tip - dir * 9.0 + side * 6.5,
		tip - dir * 9.0 - side * 6.5,
	]), color)
