class_name MinitelMenu
extends Minitel
## A page of the Minitel to choose from: numbered lines, the chosen one in black on white, and what it does below them.
## Works with the mouse, the keyboard (arrows, Enter, or the number of a line) and a gamepad. Whoever shows it calls `open`.

signal left                               ## The key at the bottom that leads back was clicked. Esc is for whoever shows the page.

const FROM := 1                           ## The first column of the lines...
const TO := 39                            ## ...and the one behind their last.
const HELP := 17                          ## The first row of the explanation, and how many it has.
const HELP_ROWS := 5
const BAR := 20                           ## Characters of a gauge from 0 to 100.

var at := 0                               ## The chosen line.
var back := ""                            ## The name of the key that leads back, if there is one.
var _lines: Array[Dictionary] = []        ## {"name", "row", "help", "shows": what stands on its right, "step": what left and right do, "act": what Enter does, "gauge": its value from 0 to 100}
var _headings := {}                       ## Row -> what stands there above the lines that follow.
var _next := 0                            ## The row for the next line...
var _apart := 1                           ## ...and how many rows it is from one to the next.
var _keys: Array[Array] = []              ## Those at the bottom: [where, what a click does]
var _held := false                        ## Enter or the mouse button went down here. The line acts when it goes up, or the player would jump with the same button.


func _init() -> void:
	super()
	focus_mode = Control.FOCUS_ALL
	add_theme_stylebox_override("focus", StyleBoxEmpty.new())


## Shows the page from the start.
func open() -> void:
	show()
	at = 0
	_held = false
	refresh()
	arrive()
	grab_focus()


## Where the first line stands, and how far apart they are.
func start_at(row: int, apart := 1) -> void:
	_next = row
	_apart = apart


## What the lines after it have in common.
func add_heading(text: String) -> void:
	if not _lines.is_empty():
		_next += 1
	_headings[_next] = text.to_upper()
	_next += 1


## A line that does something.
func add_line(text: String, act: Callable, help := "", shows := Callable()) -> void:
	_lines.append({"name": text, "row": _next, "help": help, "act": act, "shows": shows})
	_next += _apart


## A setting that is on or off. `value` is asked whenever the page is written: a key in the game may change it too.
func add_toggle(text: String, help: String, value: Callable, changed: Callable) -> void:
	var turn := func(_by := 1) -> void: changed.call(not value.call())
	add_line(text, turn, help, func() -> String: return "oui" if value.call() else "non")
	_lines[-1]["step"] = turn


## A setting with a few named values. Enter goes to the next one, left and right go back and forth.
func add_choice(text: String, help: String, names: Array[String], value: Callable, changed: Callable) -> void:
	var step := func(by := 1) -> void: changed.call(posmod(value.call() + by, names.size()))
	add_line(text, step, help, func() -> String: return "< %s >" % names[value.call()])
	_lines[-1]["step"] = step


## A setting from 0 to 100, with a bar. Left and right change it, or a click on the bar.
func add_gauge(text: String, help: String, value: Callable, changed: Callable) -> void:
	add_line(text, Callable(), help, func() -> String: return "%3d" % value.call())
	_lines[-1]["step"] = func(by: int) -> void: changed.call(clampi(value.call() + by * 5, 0, 100))
	_lines[-1]["gauge"] = value
	_lines[-1]["set"] = changed


## The name of the chosen line.
func chosen() -> String:
	return _lines[at]["name"]


## Writes the whole page anew.
func refresh() -> void:
	clear()
	_write_head()
	for row: int in _headings:
		put(FROM + 1, row, _headings[row], GREY)
	for i in _lines.size():
		_write_line(i)
	var help := in_rows(String(_lines[at]["help"]).replace(" :", "\u00a0:"), TO - FROM - 1)      # a French colon never begins a row
	for i in mini(help.size(), HELP_ROWS):
		put(FROM + 1, HELP + i, help[i], LIGHT)
	_keys.clear()
	var row := ROWS - 2 if back.is_empty() else ROWS - 3
	put(put(FROM + 1, row, "Votre choix : ", GREY), row, str(at + 1), WHITE)
	_keys.append([put_key(TO, row, "Entrée", "ENVOI"), _act])
	if not back.is_empty():
		_keys.append([put_key(TO, ROWS - 1, "Échap", back), left.emit])


## What stands above the lines.
func _write_head() -> void:
	pass


func _write_line(i: int) -> void:
	var l := _lines[i]
	var row: int = l["row"]
	var ink := 0 if i == at else LIGHT
	var ground := WHITE if i == at else 0
	put(FROM, row, " ".repeat(TO - FROM), ink, ground)
	put(FROM + 1, row, str(i + 1), ink, ground)
	put(FROM + 4, row, l["name"], ink if i == at else WHITE, ground)
	if (l["shows"] as Callable).is_valid():
		put_left_of(TO - 1, row, l["shows"].call(), ink, ground)
	if l.has("gauge"):
		var full: int = l["gauge"].call() / 5
		put(_bar_from() - 1, row, " ".repeat(BAR + 2))      # the bar looks the same on the chosen line
		for k in BAR:
			put_cell(_bar_from() + k, row, 0x3F if k < full else 0x30, WHITE if k < full else GREY, 0, MOSAIC)


static func _bar_from() -> int:
	return TO - 5 - BAR


func choose(i: int) -> void:
	if i != at:
		at = i
		refresh()


func _act() -> void:
	if (_lines[at]["act"] as Callable).is_valid():
		_lines[at]["act"].call()
		refresh()


func _step(by: int) -> void:
	if _lines[at].has("step"):
		_lines[at]["step"].call(by)
		refresh()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouse:
		_on_mouse(event)
	elif _went(event, "ui_up"):
		choose(posmod(at - 1, _lines.size()))
	elif _went(event, "ui_down"):
		choose(posmod(at + 1, _lines.size()))
	elif _went(event, "ui_left"):
		_step(-1)
	elif _went(event, "ui_right"):
		_step(1)
	elif event.is_action_pressed("ui_accept"):
		_held = true
	elif event.is_action_released("ui_accept"):
		if _held:
			_held = false
			_act()
	elif event is InputEventKey and event.pressed and _number_of(event) in range(1, _lines.size() + 1):
		choose(_number_of(event) - 1)
	else:
		return
	if is_inside_tree():
		accept_event()


## Once for a push of the stick, and again and again for a key that is held.
static func _went(event: InputEvent, action: String) -> bool:
	return Input.is_action_just_pressed(action) if event is InputEventJoypadMotion else event.is_action_pressed(action, true)


## The number of a key above the letters, whatever a keyboard prints there without Shift (& on a French one), or on the right.
static func _number_of(event: InputEventKey) -> int:
	if event.physical_keycode >= KEY_1 and event.physical_keycode <= KEY_9:
		return event.physical_keycode - KEY_0
	return event.keycode - (KEY_KP_0 if event.keycode >= KEY_KP_1 and event.keycode <= KEY_KP_9 else KEY_0)


func _on_mouse(event: InputEventMouse) -> void:
	var cell := cell_at(event.position)
	var on := -1
	for i in _lines.size():
		if _lines[i]["row"] == cell.y and cell.x >= FROM and cell.x < TO:
			on = i
	if on >= 0 and (event is InputEventMouseButton or is_mouse_moved(event.position) and not _held):
		choose(on)
	var pulling: bool = event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT != 0
	var clicked: bool = event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT
	if on == at and _lines[at].has("gauge") and (pulling or clicked and event.pressed):
		var part := cell.x - _bar_from() + 1
		if part >= 0 and part <= BAR:
			_lines[at]["set"].call(part * 5)
			refresh()
	elif clicked and event.pressed:
		_held = true
	elif clicked and _held:
		_held = false
		if on == at:
			_act()
		for key in _keys:
			if (key[0] as Rect2i).has_point(cell):
				key[1].call()
				return
