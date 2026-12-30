class_name CommandLine
extends CanvasLayer
## The electronic directory on the Minitel: a line to type into, with suggestions that follow every letter (see Commands). The game stands still while it is open.
## Up and Down choose, Tab completes, Enter or a click runs, Esc closes. The city map opens it too, to look for a place only.

signal chosen(command: String, choice: String)

const FIELD := 8                          ## The first column of what one types...
const LETTERS := 30                       ## ...and how much of it one sees.
const TOP := 7                            ## The rows of the list: from here...
const END := 21                           ## ...to the one before this.
const FROM := 1
const TO := 39

var page := Minitel.new()
var line := LineEdit.new()                ## Hears what is typed, with everything a keyboard can do. One sees what the page shows of it.
var found: Array[Dictionary] = []
var at := 0                               ## The chosen suggestion.
var _first := 0                           ## The first one on the page.
var _rows: Array[int] = []                ## For each row of the list, the suggestion there.
var _keys: Array[Array] = []              ## Those at the bottom: [where, what a click does]
var _from := Vector2.ZERO                 ## Where the player is.
var _only := ""                           ## The command it was opened for, or "" for all of them.
var _seen := Vector3i.ZERO                ## The caret and the selection that the page shows.
var _mouse_before := Input.MOUSE_MODE_VISIBLE
var _paused_before := false
var _focus_before: Control


func _ready() -> void:
	layer = 21
	visible = false
	process_mode = Node.PROCESS_MODE_WHEN_PAUSED

	var dim := ColorRect.new()
	dim.color = Color(0.0, 0.0, 0.0, 0.4)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.gui_input.connect(func(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed:
			close())
	add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	center.add_child(page)
	page.gui_input.connect(_on_mouse)

	line.context_menu_enabled = false
	line.self_modulate.a = 0.0
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.text_changed.connect(_suggest)
	line.gui_input.connect(_on_key)
	add_child(line)


## `only`: a command, if the player wants nothing else. They needn't type it then. `from`: where they are, for the distances.
func open(only := "", from := Vector2.ZERO) -> void:
	if visible:
		return
	_only = only
	_from = from
	_mouse_before = Input.mouse_mode
	_paused_before = get_tree().paused
	_focus_before = get_viewport().gui_get_focus_owner()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	get_tree().paused = true
	visible = true
	line.clear()
	_suggest("")
	page.arrive()
	line.grab_focus()
	line.edit()


func close() -> void:
	if not visible:
		return
	visible = false
	line.release_focus()
	get_tree().paused = _paused_before
	Input.mouse_mode = _mouse_before
	if is_instance_valid(_focus_before) and _focus_before.is_visible_in_tree():
		_focus_before.grab_focus()


## The suggestion that Enter would take, or an empty one.
func selected() -> Dictionary:
	return found[at] if at < found.size() else {}


func _suggest(typed: String) -> void:
	found = Commands.suggest(typed, _only)
	at = 0
	_first = 0
	_write()


func _select(index: int) -> void:
	at = clampi(index, 0, maxi(found.size() - 1, 0))
	_write()


func _process(_delta: float) -> void:
	if visible and _seen != _caret():      # the line doesn't tell when it moves
		_write()


func _caret() -> Vector3i:
	return Vector3i(line.caret_column, line.get_selection_from_column() if line.has_selection() else -1, line.get_selection_to_column() if line.has_selection() else -1)


## Writes the whole page anew.
func _write() -> void:
	page.clear()
	var places := City.paris != null
	page.put(FROM + 1, 1, "Annuaire", Minitel.WHITE, 0, Minitel.WIDE | Minitel.TALL)
	page.put_left_of(TO - 1, 1, "VÉHICULES" if _only.is_empty() else "LIEUX", Minitel.GREY)
	page.put_left_of(TO - 1, 2, "ET RUES" if not _only.is_empty() else "LIEUX ET RUES" if places else "", Minitel.GREY)
	page.put_line(3)
	_write_field()
	_first = clampi(_first, at - (END - TOP) + 1, at)      # names of two rows can ask for a later one
	while not _write_list():
		_first += 1
	page.put_line(END)
	_write_keys()


## The name that is typed, with dots where there is room for more, and a blinking caret.
func _write_field() -> void:
	_seen = _caret()
	page.put(FROM + 1, 5, "Nom :", Minitel.GREY)
	var text := line.text
	var cut := maxi(maxi(_seen.x, 0) - LETTERS + 1, 0)
	for k in LETTERS:
		var c := cut + k
		var there := c < text.length()
		var marked := c >= _seen.y and c < _seen.z
		page.put(FIELD + k, 5, text[c] if there else ".", 0 if marked else Minitel.WHITE if there else Minitel.GREY, Minitel.WHITE if marked else 0, Minitel.BLINKING if c == _seen.x else 0)


## Writes the suggestions from `_first` on. False if the chosen one is not among them.
func _write_list() -> bool:
	_rows.clear()
	if found.is_empty():
		page.put(FROM + 1, TOP + 1, "Rien ne porte ce nom.", Minitel.LIGHT)
		page.put(FROM + 1, TOP + 2, "Moins de lettres trouvent davantage.", Minitel.LIGHT)
		return true
	var mixed := found.any(func(f: Dictionary) -> bool: return f["command"] == "gps" and f["choice"] != "")
	var row := TOP
	var i := _first
	while i < found.size():
		var entry := _entry(found[i], mixed)
		if row + entry.size() - 1 > END:
			break
		var ink := 0 if i == at else Minitel.WHITE
		var ground := Minitel.WHITE if i == at else 0
		for k in entry.size() - 1:
			page.put(FROM, row, " ".repeat(TO - FROM), ink, ground)
			page.put(FROM + (1 if k == 0 else 3), row, entry[k], ink, ground)
			if k == 0:
				page.put_left_of(TO - 1, row, entry[-1], 0 if i == at else Minitel.LIGHT, ground)
			_rows.append(i)
			row += 1
		i += 1
	if at < i:
		return true
	for y in range(TOP, END):
		page.put(0, y, " ".repeat(Minitel.COLUMNS))
	return false


## How a suggestion stands in the list: its name in one or two rows, and what stands to the right of the first.
func _entry(f: Dictionary, mixed: bool) -> PackedStringArray:
	var called: String = f["choice"]
	var right := ""
	if called.is_empty():
		return PackedStringArray([f["command"] + " …", Commands.LIST[f["command"]]])
	if f["command"] == "gps":
		var number := ParisPlaces.number_of(called)
		var where := called.trim_prefix(ParisPlaces.name(number)).trim_prefix(" (").trim_suffix(")").replace(", ", " ")
		called = ParisPlaces.name(number)
		right = beside(called, where) + "%8s" % _distance(number)
	else:
		called = Commands.label_of(called)
		right = "véhicule" if mixed else ""
	var rows := in_two(called, TO - FROM - 3 - right.length())
	rows.append(right)
	return rows


## Where a place is, short enough to leave room for the first word of its name and for the distance: a boulevard in Issy-les-Moulineaux needs that.
static func beside(called: String, where: String) -> String:
	var room := TO - FROM - 3 - 8 - called.get_slice(" ", 0).length()
	return where if where.length() <= room else where.left(room - 1) + "…"


## A name in one row of at most `room` characters, or in two if it needs them. The second one has the whole width.
static func in_two(text: String, room: int) -> PackedStringArray:
	if text.length() <= room:
		return PackedStringArray([text])
	var first := Minitel.in_rows(text, room)[0]
	return PackedStringArray([first, text.substr(first.length()).strip_edges()])


## As the crow flies. The ring road is wherever one gets onto it, and to look for that place takes too long for a list.
func _distance(number: int) -> String:
	if number == ParisPlaces.ring():
		return ""
	var m := ParisPlaces.at(number).distance_to(_from)
	return "%d m" % (roundi(m / 10.0) * 10) if m < 995.0 else ("%.1f km" % (m / 1000.0)).replace(".", ",")


func _write_keys() -> void:
	_keys.clear()
	if found.size() > _shown():
		page.put(FROM + 1, 22, "%d à %d sur %d" % [_first + 1, _first + _shown(), found.size()], Minitel.GREY)
		_keys.append([page.put_key(TO, 22, "Page suivante", "SUITE"), _turn.bind(1)])
	if not found.is_empty():
		page.put(FROM + 1, 23, "Tab : compléter", Minitel.GREY)
		_keys.append([page.put_key(FROM + 15, 24, "Entrée", "ENVOI"), _accept])
	_keys.append([page.put_key(TO, 24, "Échap", "RETOUR"), close])


## How many suggestions are on the page.
func _shown() -> int:
	return 0 if _rows.is_empty() else _rows[-1] - _first + 1


## To the next page or the one before, and from the last one to the first.
func _turn(by: int) -> void:
	if by > 0:
		var next := _first + _shown()
		_first = next if next < found.size() else 0
	else:
		_first = maxi(_first - maxi(_shown(), 1), 0)
	at = _first
	_write()


## Hears the keys before the line does.
func _on_key(event: InputEvent) -> void:
	if event.is_action("command_line"):
		if event.is_action_pressed("command_line"):
			close()
	elif event.is_action_pressed("ui_cancel"):
		close()
	elif event.is_action_pressed("ui_text_submit"):
		_accept()
	elif event is InputEventKey and event.pressed and not found.is_empty():
		match (event as InputEventKey).keycode:
			KEY_UP: _select(posmod(at - 1, found.size()))
			KEY_DOWN: _select(posmod(at + 1, found.size()))
			KEY_PAGEUP: _turn(-1)
			KEY_PAGEDOWN: _turn(1)
			KEY_TAB: _complete()
			_: return
	else:
		return
	line.accept_event()


func _on_mouse(event: InputEvent) -> void:
	if not event is InputEventMouse:
		return
	page.accept_event()
	var cell := page.cell_at(event.position)
	var row := cell.y - TOP
	var on := _rows[row] if row >= 0 and row < _rows.size() and cell.x >= FROM and cell.x < TO else -1
	if event is InputEventMouseMotion:
		if page.is_mouse_moved(event.position) and on >= 0 and on != at:
			_select(on)
		return
	var button := event as InputEventMouseButton
	if not button.pressed:
		return
	if button.button_index == MOUSE_BUTTON_WHEEL_DOWN and _first + _shown() < found.size() or button.button_index == MOUSE_BUTTON_WHEEL_UP and _first > 0:
		_first += 1 if button.button_index == MOUSE_BUTTON_WHEEL_DOWN else -1
		at = clampi(at, _first, _first + _shown() - 1)
		_write()
	elif button.button_index == MOUSE_BUTTON_LEFT:
		if on >= 0:
			at = on
			_accept()
			return
		for key in _keys:
			if (key[0] as Rect2i).has_point(cell):
				key[1].call()
				return


func _complete() -> void:
	line.text = selected()["text"]
	line.caret_column = line.text.length()
	_suggest(line.text)


func _accept() -> void:
	var f := selected()
	if f.is_empty():
		return
	if String(f["choice"]).is_empty():
		_complete()      # a command that still wants to know what
		return
	close()
	Commands.remember(f["command"], f["choice"])
	chosen.emit(f["command"], f["choice"])


## Only runs while the game stands still; Game opens the line. For a gamepad, whose buttons the line does not hear.
func _unhandled_input(event: InputEvent) -> void:
	if visible and (event.is_action_pressed("pause") or event.is_action_pressed("ui_cancel")):
		close()
		get_viewport().set_input_as_handled()
