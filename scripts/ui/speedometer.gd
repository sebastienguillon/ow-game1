class_name Speedometer
extends Control
## A round speedometer whose scale fits the car: only strokes, numbers and a needle, so that it hides little of the street. High up in the air it shows the height
## above the street, too, and a mark outside of the scale shows the speed that is set there. Its strokes are a shader and its numbers never change, so all that moves is a needle that turns: no drawing per frame.

const SIZE := 196.0
const RADIUS := SIZE * 0.5
const SWEEP := 1.5 * PI             ## dial.gdshader has it too.
const SCALES := [100, 120, 140, 160, 180, 200, 220, 240, 280, 320]
const NUMBERS := Color("f2f0e4")
const NUMBERS_LIT := Color("d3ecc0")    ## At night a small green lamp shines behind them.
const NEEDLE := Color("ff5a1f")
const EDGE := Color(0.0, 0.0, 0.0, 0.75)       ## Around the numbers, as around the strokes (dial.gdshader): there may be a white wall behind.

var top := 0                        ## Where the scale ends (km/h).
var shown := 0.0                    ## Where the needle stands (km/h).
var height := -1                    ## The metres it shows, or -1.
var set_to := -1.0                  ## Where the mark stands (km/h), or -1: only in the air can one set a speed.
var _strokes: ShaderMaterial
var _numbers: Control
var _height: Label
var _needle: Node2D
var _mark: Node2D


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(SIZE, SIZE)
	visible = false


func _ready() -> void:
	_strokes = ShaderMaterial.new()
	_strokes.shader = preload("res://shaders/dial.gdshader")
	var reach := 0.92
	_strokes.set_shader_parameter("reach", reach)
	var square := ColorRect.new()
	square.material = _strokes
	square.mouse_filter = Control.MOUSE_FILTER_IGNORE
	square.size = Vector2.ONE * SIZE * reach
	square.position = Vector2.ONE * SIZE * (1.0 - reach) * 0.5
	add_child(square)
	_numbers = Control.new()
	_numbers.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_numbers.modulate = NUMBERS
	_numbers.draw.connect(_draw_numbers)
	add_child(_numbers)
	_height = Label.new()
	_height.label_settings = Enamel.letters(Enamel.SIGN, 18, NUMBERS)
	_height.label_settings.outline_size = 5
	_height.label_settings.outline_color = EDGE
	_height.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_height.size = Vector2(80.0, 22.0)
	_height.position = Vector2(RADIUS - 40.0, RADIUS + 54.0)
	_height.visible = false
	add_child(_height)
	_needle = Node2D.new()
	_needle.position = Vector2(RADIUS, RADIUS)
	_needle.rotation = -SWEEP * 0.5
	_needle.draw.connect(_draw_needle)
	add_child(_needle)
	_mark = Node2D.new()
	_mark.position = Vector2(RADIUS, RADIUS)
	_mark.visible = false
	_mark.draw.connect(_draw_mark)
	add_child(_mark)


## For a car that reaches `fastest` (km/h): the needle starts at 0.
func fit_to(fastest: float) -> void:
	shown = 0.0
	var ends: int = SCALES[-1]
	for s: int in SCALES:
		if s >= fastest * 1.03:
			ends = s
			break
	if ends == top:
		return
	top = ends
	_strokes.set_shader_parameter("top", float(top))
	_strokes.set_shader_parameter("fine", _between() / 4.0)
	_numbers.queue_redraw()


func show_speed(kmh: float, delta: float) -> void:
	shown = lerpf(shown, kmh, 1.0 - exp(-delta * 14.0))      # a needle has some weight
	var angle := angle_of(shown)
	if absf(angle - _needle.rotation) > 0.0004:
		_needle.rotation = angle


func show_height(metres: int) -> void:
	if metres == height:
		return
	height = metres
	_height.visible = height >= 0
	_height.text = "%d m" % height


func show_set(kmh: float) -> void:
	if kmh == set_to:
		return
	set_to = kmh
	_mark.visible = kmh >= 0.0
	_mark.rotation = angle_of(kmh)


func set_night(night: float) -> void:
	_numbers.modulate = NUMBERS.lerp(NUMBERS_LIT, night)


## From straight up (radians). The needle stops a little past the end of the scale.
func angle_of(kmh: float) -> float:
	return clampf(kmh / maxf(top, 1.0), 0.0, 1.02) * SWEEP - SWEEP * 0.5


## The km/h from number to number: on a long scale they would touch.
func _between() -> int:
	return 20 if top <= 220 else 40


func _draw_numbers() -> void:
	var crowded := top > 180
	var font_size := 15 if crowded else 18
	for v in range(0, top + 1, _between()):
		var a := angle_of(v)
		var at := Vector2(RADIUS, RADIUS) + Vector2(sin(a), -cos(a)) * RADIUS * (0.61 if crowded else 0.57)
		_write(str(v), at + Vector2(-20.0, font_size * 0.35), 40.0, font_size)
	_write("km/h", Vector2(RADIUS - 30.0, RADIUS + 50.0), 60.0, 15)


func _write(text: String, at: Vector2, width: float, font_size: int) -> void:
	_numbers.draw_string_outline(Enamel.SIGN, at, text, HORIZONTAL_ALIGNMENT_CENTER, width, font_size, 5, EDGE)
	_numbers.draw_string(Enamel.SIGN, at, text, HORIZONTAL_ALIGNMENT_CENTER, width, font_size)


## A small arrow at the rim that points at the scale.
func _draw_mark() -> void:
	var shape := PackedVector2Array([Vector2(0.0, -89.0), Vector2(-7.5, -101.0), Vector2(7.5, -101.0)])
	_mark.draw_colored_polygon(shape, NEEDLE)
	shape.append(shape[0])
	_mark.draw_polyline(shape, Color(0.0, 0.0, 0.0, 0.75), 1.5, true)


func _draw_needle() -> void:
	var shape := PackedVector2Array([Vector2(-3.2, 21.0), Vector2(-1.3, -78.0), Vector2(1.3, -78.0), Vector2(3.2, 21.0)])
	_needle.draw_colored_polygon(shape, NEEDLE)
	shape.append(shape[0])
	_needle.draw_polyline(shape, NEEDLE, 1.0, true)
	_needle.draw_circle(Vector2.ZERO, 11.0, Color("050506"), true, -1.0, true)
	_needle.draw_circle(Vector2.ZERO, 10.0, Color("2a2b2f"), true, -1.0, true)
