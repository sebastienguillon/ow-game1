class_name Hud
extends CanvasLayer
## On-screen info: speedometer, prompts, clock, minimap, help, stats, and brief vehicle / district banners.

const VEHICLE_FADE_IN := 0.22
const VEHICLE_HOLD := 2.6
const VEHICLE_FADE_OUT := 0.75
const DISTRICT_FADE_IN := 0.30
const DISTRICT_HOLD := 2.8
const DISTRICT_FADE_OUT := 0.90

var speed_label: Label
var prompt_label: Label
var clock_label: Label
var stats_label: Label
var help_label: Label
var place_label: Label         ## The street (and arrondissement in Paris), above the minimap.
var vehicle_label: Label       ## Brief make + model banner above the speedometer on entering a vehicle.
var district_box: VBoxContainer
var district_label: Label      ## Brief arrondissement heading at top-center on entering a new arrondissement.
var district_sub_label: Label  ## Official quarter subtitle under the arrondissement heading.
var minimap: Minimap
var gps_card: GpsCard          ## Turn-by-turn GPS card above the minimap when routing is active.
var show_stats := false
var _help_timer := 14.0
var _vehicle_timer := -1.0
var _vehicle_base_bottom := -86.0
var _district_timer := -1.0
var _district_base_top := 28.0


func _ready() -> void:
	layer = 10
	var root := Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)

	minimap = Minimap.new()
	minimap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	minimap.clip_contents = true
	minimap.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	minimap.offset_left = 24.0
	minimap.offset_top = -244.0
	minimap.offset_right = 244.0
	minimap.offset_bottom = -24.0
	root.add_child(minimap)

	place_label = _label(root, 20, Control.PRESET_BOTTOM_LEFT)
	place_label.offset_top = -280.0
	place_label.offset_bottom = -250.0
	gps_card = GpsCard.new()
	gps_card.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	gps_card.offset_left = 24.0
	gps_card.offset_right = 244.0
	gps_card.offset_top = -350.0
	gps_card.offset_bottom = -286.0
	root.add_child(gps_card)
	speed_label = _label(root, 40, Control.PRESET_BOTTOM_RIGHT)
	speed_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	vehicle_label = _label(root, 28, Control.PRESET_BOTTOM_RIGHT, MenuStyle.ACCENT)
	vehicle_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	vehicle_label.offset_bottom = _vehicle_base_bottom
	vehicle_label.visible = false
	prompt_label = _label(root, 22, Control.PRESET_CENTER_BOTTOM)
	prompt_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	prompt_label.offset_bottom = -90.0
	clock_label = _label(root, 26, Control.PRESET_TOP_RIGHT)
	clock_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	stats_label = _label(root, 15, Control.PRESET_TOP_LEFT)
	help_label = _label(root, 17, Control.PRESET_TOP_LEFT)
	help_label.offset_top = 60.0

	district_box = VBoxContainer.new()
	district_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	district_box.add_theme_constant_override("separation", 0)
	district_box.set_anchors_preset(Control.PRESET_CENTER_TOP)
	district_box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	district_box.offset_top = _district_base_top
	district_box.visible = false
	root.add_child(district_box)
	district_label = _styled_label(30, Color(0.98, 0.97, 0.94))
	district_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	district_box.add_child(district_label)
	district_sub_label = _styled_label(18, Color(0.96, 0.86, 0.56))
	district_sub_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	district_box.add_child(district_sub_label)


func _styled_label(font_size: int, color := Color.WHITE) -> Label:
	var l := Label.new()
	var ls := LabelSettings.new()
	ls.font_size = font_size
	ls.font_color = color
	ls.outline_size = maxi(4, font_size / 5)
	ls.outline_color = Color(0.0, 0.0, 0.0, 0.88)
	l.label_settings = ls
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


func _label(parent: Control, font_size: int, preset: Control.LayoutPreset, color := Color.WHITE) -> Label:
	var l := _styled_label(font_size, color)
	parent.add_child(l)
	l.set_anchors_and_offsets_preset(preset, Control.PRESET_MODE_MINSIZE, 24)
	match preset:
		Control.PRESET_BOTTOM_RIGHT:
			l.grow_horizontal = Control.GROW_DIRECTION_BEGIN
			l.grow_vertical = Control.GROW_DIRECTION_BEGIN
		Control.PRESET_TOP_RIGHT:
			l.grow_horizontal = Control.GROW_DIRECTION_BEGIN
		Control.PRESET_CENTER_BOTTOM:
			l.grow_horizontal = Control.GROW_DIRECTION_BOTH
			l.grow_vertical = Control.GROW_DIRECTION_BEGIN
	return l


func show_vehicle(title: String) -> void:
	if title.is_empty():
		return
	vehicle_label.text = title
	_vehicle_timer = 0.0
	vehicle_label.visible = true
	vehicle_label.modulate.a = 0.0


func clear_vehicle() -> void:
	var fade_start := VEHICLE_FADE_IN + VEHICLE_HOLD
	if _vehicle_timer >= 0.0 and _vehicle_timer < fade_start:
		_vehicle_timer = fade_start


func show_district(title: String, subtitle := "") -> void:
	if title.is_empty():
		return
	district_label.text = title
	district_sub_label.text = subtitle
	district_sub_label.visible = not subtitle.is_empty()
	_district_timer = 0.0
	district_box.visible = true
	district_box.modulate.a = 0.0


func update_gps(gps: GpsRouter) -> void:
	if gps_card == null:
		return
	var base_bottom := -252.0 if place_label.text.is_empty() else -286.0
	gps_card.offset_bottom = base_bottom
	gps_card.offset_top = base_bottom - 64.0
	gps_card.sync(gps)


func show_gps_arrived(place: String) -> void:
	if gps_card == null:
		return
	var base_bottom := -252.0 if place_label.text.is_empty() else -286.0
	gps_card.offset_bottom = base_bottom
	gps_card.offset_top = base_bottom - 64.0
	gps_card.show_arrived(place)


func toggle_help() -> void:
	_help_timer = 0.0 if help_label.visible else 1e9


func set_help_text(text: String) -> void:
	help_label.text = text


func _process(delta: float) -> void:
	_help_timer -= delta
	help_label.visible = _help_timer > 0.0
	stats_label.visible = show_stats
	_step_vehicle_banner(delta)
	_step_district_banner(delta)
	if gps_card != null:
		gps_card.step(delta)


func _step_vehicle_banner(delta: float) -> void:
	if _vehicle_timer < 0.0:
		return
	_vehicle_timer += delta
	var total := VEHICLE_FADE_IN + VEHICLE_HOLD + VEHICLE_FADE_OUT
	if _vehicle_timer >= total:
		_vehicle_timer = -1.0
		vehicle_label.visible = false
		return
	var a := 1.0
	var lift := 0.0
	if _vehicle_timer < VEHICLE_FADE_IN:
		var t := _vehicle_timer / VEHICLE_FADE_IN
		a = smoothstep(0.0, 1.0, t)
		lift = (1.0 - a) * 10.0
	elif _vehicle_timer > VEHICLE_FADE_IN + VEHICLE_HOLD:
		a = 1.0 - smoothstep(0.0, 1.0, (_vehicle_timer - VEHICLE_FADE_IN - VEHICLE_HOLD) / VEHICLE_FADE_OUT)
	vehicle_label.modulate.a = a
	vehicle_label.offset_bottom = _vehicle_base_bottom + lift


func _step_district_banner(delta: float) -> void:
	if _district_timer < 0.0:
		return
	_district_timer += delta
	var total := DISTRICT_FADE_IN + DISTRICT_HOLD + DISTRICT_FADE_OUT
	if _district_timer >= total:
		_district_timer = -1.0
		district_box.visible = false
		return
	var a := 1.0
	var drop := 0.0
	if _district_timer < DISTRICT_FADE_IN:
		var t := _district_timer / DISTRICT_FADE_IN
		a = smoothstep(0.0, 1.0, t)
		drop = -(1.0 - a) * 8.0
	elif _district_timer > DISTRICT_FADE_IN + DISTRICT_HOLD:
		a = 1.0 - smoothstep(0.0, 1.0, (_district_timer - DISTRICT_FADE_IN - DISTRICT_HOLD) / DISTRICT_FADE_OUT)
	district_box.modulate.a = a
	district_box.offset_top = _district_base_top + drop
