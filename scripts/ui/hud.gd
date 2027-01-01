class_name Hud
extends CanvasLayer
## On-screen info. What tells the player something while they play looks like a thing from the street (Enamel): the street's plate,
## the direction sign of the GPS, the speedometer. The time, the car's name, a new arrondissement and what a key does are plain text, so that they hide little.

const VEHICLE_FADE_IN := 0.22
const VEHICLE_HOLD := 2.6
const VEHICLE_FADE_OUT := 0.75
const DISTRICT_FADE_IN := 0.30
const DISTRICT_HOLD := 2.8
const DISTRICT_FADE_OUT := 0.90
const EDGE := 24.0             ## Between everything and the edge of the screen.
const DIAL_ROOM := Vector2(12.0, 20.0)     ## So far the outermost strokes of the dial stay inside its square, on the right and below.
const NOTICE := 2.6            ## How long a message stays (s).
const LATE := Color("ff5a48")  ## The countdown, once the time is up.

var dial: Speedometer
var clock: Label               ## "18 h 04", as one writes it in France.
var countdown: Label           ## What is left of the time, below the clock, as long as there is a limit.
var time := ""                 ## The same as "18:04", for the map and the Minitel.
var prompt_label: Label        ## What a key does right now, or a message.
var stats_label: Label
var tire_stats: TireStats
var help_label: Label
var plate: StreetPlate         ## The street and its arrondissement, above the minimap.
var place := ""                ## The same in one line, for the margin of the big map.
var vehicle_label: Label       ## Make and model for some seconds after getting in, above the speedometer.
var district_label: Label      ## A new arrondissement or a result for some seconds, at the top. Plain text: a panel there hid too much of the street.
var minimap: Minimap
var direction: DirectionSign   ## The next turn, above the street's plate.
var show_stats := false
var night := 0.0               ## 0 by day, 1 at night: paper is darker then.
var _help_timer := 14.0
var _vehicle_timer := -1.0
var _vehicle_base_bottom := -EDGE - Speedometer.SIZE + DIAL_ROOM.y - 4.0
var _prompt := ""
var _notice := ""
var _notice_left := 0.0
var _district_timer := -1.0
var _district_hold := DISTRICT_HOLD
var _seconds := 0              ## What the countdown shows.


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
	minimap.add_margin()

	plate = StreetPlate.new()
	_pin(plate, root, Control.PRESET_BOTTOM_LEFT, StreetPlate.SIZE, Vector2(EDGE, -EDGE - 220.0 - 8.0))
	direction = DirectionSign.new()
	_pin(direction, root, Control.PRESET_BOTTOM_LEFT, DirectionSign.SIZE, Vector2(EDGE, 0.0))
	_place_direction()
	dial = Speedometer.new()
	_pin(dial, root, Control.PRESET_BOTTOM_RIGHT, dial.custom_minimum_size, Vector2(-EDGE, -EDGE) + DIAL_ROOM)
	clock = Label.new()
	clock.mouse_filter = Control.MOUSE_FILTER_IGNORE
	clock.label_settings = outlined(28)
	clock.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_pin(clock, root, Control.PRESET_TOP_RIGHT, Vector2(140.0, 36.0), Vector2(-EDGE, EDGE - 6.0))
	countdown = Label.new()
	countdown.mouse_filter = Control.MOUSE_FILTER_IGNORE
	countdown.label_settings = outlined(28)
	countdown.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	countdown.visible = false
	_pin(countdown, root, Control.PRESET_TOP_RIGHT, Vector2(140.0, 36.0), Vector2(-EDGE, EDGE + 30.0))

	vehicle_label = _label(root, Control.PRESET_BOTTOM_RIGHT)
	vehicle_label.label_settings = outlined(22)
	vehicle_label.offset_bottom = _vehicle_base_bottom
	vehicle_label.visible = false
	prompt_label = _label(root, Control.PRESET_CENTER_BOTTOM)
	prompt_label.label_settings = outlined(22)
	prompt_label.offset_bottom = -90.0
	prompt_label.visible = false
	stats_label = _label(root, Control.PRESET_TOP_LEFT)
	stats_label.label_settings = outlined(16)
	help_label = _label(root, Control.PRESET_TOP_LEFT)
	help_label.label_settings = outlined(19)
	help_label.offset_top = 60.0

	district_label = _label(root, Control.PRESET_CENTER_TOP)
	district_label.label_settings = outlined(26)
	district_label.offset_top = EDGE
	district_label.visible = false


## Puts something of a fixed size into a corner. `at` is where its own corner lies, from that of the screen.
func _pin(what: Control, root: Control, corner: Control.LayoutPreset, its_size: Vector2, at: Vector2) -> void:
	root.add_child(what)
	what.set_anchors_preset(corner)
	var from := at
	if corner == Control.PRESET_BOTTOM_RIGHT or corner == Control.PRESET_TOP_RIGHT:
		from.x -= its_size.x
	if corner == Control.PRESET_BOTTOM_RIGHT or corner == Control.PRESET_BOTTOM_LEFT:
		from.y -= its_size.y
	what.offset_left = from.x
	what.offset_top = from.y
	what.offset_right = from.x + its_size.x
	what.offset_bottom = from.y + its_size.y


## Plain text over the picture: white with a dark edge, so that it can be read on anything.
static func outlined(font_size: int) -> LabelSettings:
	var ls := Enamel.letters(Paper.TEXT, font_size, Color.WHITE)
	ls.outline_size = maxi(4, font_size / 4)
	ls.outline_color = Color(0.0, 0.0, 0.0, 0.88)
	return ls


func _label(parent: Control, preset: Control.LayoutPreset) -> Label:
	var l := Label.new()
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(l)
	l.set_anchors_and_offsets_preset(preset, Control.PRESET_MODE_MINSIZE, int(EDGE))
	match preset:
		Control.PRESET_BOTTOM_RIGHT:
			l.grow_horizontal = Control.GROW_DIRECTION_BEGIN
			l.grow_vertical = Control.GROW_DIRECTION_BEGIN
		Control.PRESET_CENTER_BOTTOM:
			l.grow_horizontal = Control.GROW_DIRECTION_BOTH
			l.grow_vertical = Control.GROW_DIRECTION_BEGIN
		Control.PRESET_CENTER_TOP:
			l.grow_horizontal = Control.GROW_DIRECTION_BOTH
	return l


## The sign hangs above the street's plate, or right above the map where there is none.
func _place_direction() -> void:
	var bottom := -EDGE - 220.0 - 8.0 - (StreetPlate.SIZE.y + 8.0 if plate.visible else 0.0)
	if direction.offset_bottom != bottom:
		direction.offset_top = bottom - DirectionSign.SIZE.y
		direction.offset_bottom = bottom


## Where the player is. A place without a street's name shows that of the arrondissement.
func show_place(street: String, arrondissement: int) -> void:
	var number := ParisDistricts.ordinal(arrondissement)
	plate.show_street(street if not street.is_empty() else ParisDistricts.subtitle(arrondissement), number)
	if not street.is_empty() and not number.is_empty():
		place = "%s · %s" % [street, number]
	else:
		place = street if not street.is_empty() else ParisDistricts.title(arrondissement)
	_place_direction()


func show_time(to: String) -> void:
	if to != time:
		time = to
		clock.text = "%d h %s" % [int(to.left(2)), to.right(2)]


## So many seconds are left. Below 0 it says how late it is.
func show_countdown(left: float) -> void:
	var seconds := ceili(left)
	if countdown.visible and seconds == _seconds:
		return
	_seconds = seconds
	countdown.visible = true
	countdown.text = "%s%d:%02d" % ["+" if seconds < 0 else "", absi(seconds) / 60, absi(seconds) % 60]
	countdown.label_settings.font_color = LATE if seconds <= 0 else Color.WHITE


func hide_countdown() -> void:
	countdown.visible = false


## What a key does right now, or "".
func show_prompt(text: String) -> void:
	_prompt = text
	_show_text()


## A message for some seconds, instead of the prompt.
func tell(text: String) -> void:
	_notice = text
	_notice_left = NOTICE
	_show_text()


func _show_text() -> void:
	var text := _notice if _notice_left > 0.0 else _prompt
	if text != prompt_label.text:
		prompt_label.text = text
		prompt_label.reset_size()
	prompt_label.visible = not text.is_empty()


func show_vehicle(title: String) -> void:
	if title.is_empty():
		return
	vehicle_label.text = title
	vehicle_label.reset_size()
	_vehicle_timer = 0.0
	vehicle_label.visible = true
	vehicle_label.modulate.a = 0.0


func clear_vehicle() -> void:
	var fade_start := VEHICLE_FADE_IN + VEHICLE_HOLD
	if _vehicle_timer >= 0.0 and _vehicle_timer < fade_start:
		_vehicle_timer = fade_start


## "Hôtel-de-Ville", "4e arrondissement": one line, "4e arrondissement · Hôtel-de-Ville".
func show_district(title: String, number: String) -> void:
	if not title.is_empty():
		announce("%s · %s" % [number, title])


## One line at the top of the screen, for `hold` seconds.
func announce(text: String, hold := DISTRICT_HOLD) -> void:
	_district_hold = hold
	district_label.text = text
	district_label.reset_size()
	_district_timer = 0.0
	district_label.visible = true
	district_label.modulate.a = 0.0


func update_gps(gps: GpsRouter) -> void:
	direction.sync(gps)


func show_gps_arrived(where: String) -> void:
	direction.show_arrived(where)


func set_night(to: float) -> void:
	if is_equal_approx(to, night):
		return
	night = to
	minimap.modulate = Color.WHITE.lerp(Paper.DASHBOARD, night)
	var lamps := Color.WHITE.lerp(Enamel.NIGHT, night)
	plate.modulate = lamps
	direction.self_modulate = lamps      # `modulate` fades it
	dial.set_night(night)


## Below the clock and the optional countdown, clear of the help at the left.
func update_tires(v: Vehicle, engine: Drivetrain, delta: float) -> void:
	if not show_stats or v == null or v.tires == null:
		if tire_stats != null and tire_stats.visible:
			tire_stats.hide()
		return
	if tire_stats == null:
		tire_stats = TireStats.new()
		tire_stats.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_pin(tire_stats, clock.get_parent(), Control.PRESET_TOP_RIGHT, TireStats.SIZE, Vector2(-EDGE, 104.0))
	tire_stats.sample(v, engine, delta)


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
	direction.step(delta)
	if _notice_left > 0.0:
		_notice_left -= delta
		_show_text()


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
	var total := DISTRICT_FADE_IN + _district_hold + DISTRICT_FADE_OUT
	if _district_timer >= total:
		_district_timer = -1.0
		district_label.visible = false
		return
	var a := 1.0
	if _district_timer < DISTRICT_FADE_IN:
		a = smoothstep(0.0, 1.0, _district_timer / DISTRICT_FADE_IN)
	elif _district_timer > DISTRICT_FADE_IN + _district_hold:
		a = 1.0 - smoothstep(0.0, 1.0, (_district_timer - DISTRICT_FADE_IN - _district_hold) / DISTRICT_FADE_OUT)
	district_label.modulate.a = a
