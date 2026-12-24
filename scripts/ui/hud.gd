class_name Hud
extends CanvasLayer
## On-screen info: speedometer, prompts, clock, minimap, help and stats.

var speed_label: Label
var prompt_label: Label
var clock_label: Label
var stats_label: Label
var help_label: Label
var place_label: Label         ## The street, above the minimap.
var minimap: Minimap
var show_stats := false
var _help_timer := 14.0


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
	speed_label = _label(root, 40, Control.PRESET_BOTTOM_RIGHT)
	speed_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	prompt_label = _label(root, 22, Control.PRESET_CENTER_BOTTOM)
	prompt_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	prompt_label.offset_bottom = -90.0
	clock_label = _label(root, 26, Control.PRESET_TOP_RIGHT)
	clock_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	stats_label = _label(root, 15, Control.PRESET_TOP_LEFT)
	help_label = _label(root, 17, Control.PRESET_TOP_LEFT)
	help_label.offset_top = 60.0


func _label(parent: Control, font_size: int, preset: Control.LayoutPreset) -> Label:
	var l := Label.new()
	var ls := LabelSettings.new()
	ls.font_size = font_size
	ls.outline_size = maxi(4, font_size / 5)
	ls.outline_color = Color(0.0, 0.0, 0.0, 0.85)
	l.label_settings = ls
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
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


func toggle_help() -> void:
	_help_timer = 0.0 if help_label.visible else 1e9


func set_help_text(text: String) -> void:
	help_label.text = text


func _process(delta: float) -> void:
	_help_timer -= delta
	help_label.visible = _help_timer > 0.0
	stats_label.visible = show_stats
