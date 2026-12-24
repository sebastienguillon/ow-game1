class_name MenuStyle
extends RefCounted
## The parts menus are made of. All of them work with the mouse, the keyboard and a gamepad.

const ACCENT := Color(1.0, 0.85, 0.2)
const DARK := Color(0.12, 0.13, 0.16, 0.9)
const HOVER := Color(0.2, 0.21, 0.26, 0.95)
const PRESSED := Color(0.3, 0.31, 0.36, 0.95)


static func title(parent: Control, text: String) -> Label:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", 44)
	parent.add_child(l)
	return l


static func button(parent: Control, text: String, action := Callable()) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(300.0, 54.0)
	b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	b.add_theme_font_size_override("font_size", 24)
	b.add_theme_stylebox_override("normal", box(DARK))
	b.add_theme_stylebox_override("hover", box(HOVER))
	b.add_theme_stylebox_override("pressed", box(PRESSED))
	b.add_theme_stylebox_override("focus", ring())
	if action.is_valid():
		b.pressed.connect(action)
	b.mouse_entered.connect(b.grab_focus)   # one highlight, whichever device is used
	parent.add_child(b)
	return b


## A setting that is on or off, with a line or two that explain it.
static func toggle(parent: Control, text: String, explanation: String, value: bool, changed: Callable) -> Button:
	var b := button(parent, text)
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var state := Label.new()
	state.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	state.offset_right = -18.0
	state.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	state.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	state.add_theme_font_size_override("font_size", 24)
	b.add_child(state)
	var show := func(on: bool) -> void:
		state.text = "On" if on else "Off"
		state.add_theme_color_override("font_color", ACCENT if on else Color(0.75, 0.75, 0.78))
	b.toggle_mode = true
	b.set_pressed_no_signal(value)
	b.add_theme_stylebox_override("pressed", box(DARK))      # the word tells the state, not the background
	b.add_theme_stylebox_override("hover_pressed", box(HOVER))
	show.call(value)
	b.toggled.connect(show)
	b.toggled.connect(changed)
	_explain(parent, explanation)
	return b


## A setting from 0 to 100, with a line or two that explain it. Left and right change it.
static func slider(parent: Control, text: String, explanation: String, value: int, changed: Callable) -> HSlider:
	var row := PanelContainer.new()
	row.custom_minimum_size.y = 54.0
	row.add_theme_stylebox_override("panel", box(DARK))
	parent.add_child(row)
	var parts := HBoxContainer.new()
	parts.add_theme_constant_override("separation", 24)
	row.add_child(parts)
	var name_label := Label.new()
	name_label.text = text
	name_label.add_theme_font_size_override("font_size", 24)
	parts.add_child(name_label)
	var s := HSlider.new()
	s.max_value = 100.0
	s.step = 5.0
	s.value = value
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.size_flags_vertical = Control.SIZE_FILL
	parts.add_child(s)
	var number := Label.new()
	number.text = str(value)
	number.custom_minimum_size.x = 48.0
	number.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	number.add_theme_font_size_override("font_size", 24)
	number.add_theme_color_override("font_color", ACCENT)
	parts.add_child(number)
	s.value_changed.connect(func(v: float) -> void:
		number.text = str(int(v))
		changed.call(int(v)))
	s.focus_entered.connect(func() -> void: row.add_theme_stylebox_override("panel", _marked()))
	s.focus_exited.connect(func() -> void: row.add_theme_stylebox_override("panel", box(DARK)))
	s.mouse_entered.connect(s.grab_focus)
	_explain(parent, explanation)
	return s


static func _marked() -> StyleBoxFlat:
	var m := ring()
	m.draw_center = true
	m.bg_color = HOVER
	return m


static func _explain(parent: Control, explanation: String) -> void:
	var why := Label.new()
	why.text = explanation
	why.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	why.add_theme_font_size_override("font_size", 17)
	why.add_theme_color_override("font_color", Color(0.75, 0.75, 0.78))
	parent.add_child(why)


static func box(color: Color) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = color
	s.set_corner_radius_all(6)
	s.content_margin_left = 18.0
	s.content_margin_right = 18.0
	return s


## The outline of what has the focus.
static func ring() -> StyleBoxFlat:
	var s := box(Color.TRANSPARENT)
	s.draw_center = false
	s.border_color = ACCENT
	s.set_border_width_all(3)
	return s
