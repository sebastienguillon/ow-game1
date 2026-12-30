class_name DebugShot
extends CanvasLayer
## F12 saves what is on the screen, with a strip of facts below it: where it is, what stands in the middle, how to get there again (see SceneFacts).
## Such pictures are for whoever works on the game and was not there, above all for AI agents. The same facts lie beside the picture as a .json file, with more
## of them: the coordinates of 144 places all over the picture, and every car in view.
##
## The strip is below the picture and not on it, so that it hides nothing. Only a small cross marks the middle.

const BACK := Color(0.07, 0.08, 0.10)
const DIM := Color(0.62, 0.66, 0.72)
const INK := Color(0.96, 0.96, 0.94)
const LETTERS := 1.0 / 105.0         ## Their size as a share of the picture's width: still legible where an AI model sees it 1,570 pixels wide...
const SMALLEST := 13                 ## ...and in a small window.
const NOTE_TIME := 3.5               ## How long the player reads that it is saved (s).

static var folder := OS.get_system_dir(OS.SYSTEM_DIR_PICTURES).path_join("OW Game 1")      ## Tests use another one.

var game: Node
var busy := 0                        ## Pictures on their way to the disk.
var _taken := {}                     ## The names used so far.
var _note: Label
var _note_left := 0.0
var _jobs: Array[int] = []           ## Tasks of the WorkerThreadPool that still run.


## The text below a picture, line by line, in two columns.
class Strip:
	extends Control
	var lines: Array = []
	var letters := 15
	var _font: Font = ThemeDB.fallback_font

	func _left() -> float:
		return letters * 6.0

	func _text_width() -> float:
		return size.x - _left() - letters

	func _height_of(text: String) -> float:
		return _font.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, _text_width(), letters).y

	func fit(width: int) -> int:
		size.x = width
		var y := letters * 1.0
		for l: Array in lines:
			y += _height_of(l[1]) + letters * 0.15
		size.y = ceilf(y)
		return int(size.y)

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), BACK)
		var y := letters * 0.5
		for l: Array in lines:
			var base := Vector2(letters * 0.75, y + _font.get_ascent(letters))
			draw_string(_font, base, l[0], HORIZONTAL_ALIGNMENT_LEFT, -1, letters, DIM)
			draw_multiline_string(_font, Vector2(_left(), base.y), l[1], HORIZONTAL_ALIGNMENT_LEFT, _text_width(), letters, -1, INK)
			y += _height_of(l[1]) + letters * 0.15


func _ready() -> void:
	layer = 30
	process_mode = Node.PROCESS_MODE_ALWAYS      # the map and the menus stop the game
	_note = Label.new()
	_note.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP, Control.PRESET_MODE_MINSIZE, 24)
	_note.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_note.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_note.label_settings = Enamel.letters(Enamel.SIGN, 20, Enamel.BLACK)
	_note.add_theme_stylebox_override("normal", Enamel.box(Enamel.SHEET_METAL, Enamel.BLACK, 2, Vector2(14.0, 5.0), 3))
	_note.hide()
	add_child(_note)
	set_process(false)


func _exit_tree() -> void:
	for id in _jobs:
		WorkerThreadPool.wait_for_task_completion(id)
	_jobs.clear()


## Before anybody else hears the key, so that it works in the menus and while something is typed.
func _input(event: InputEvent) -> void:
	if event.is_action_pressed("debug_shot") and Settings.debug_shots:
		get_viewport().set_input_as_handled()
		take()


func _process(delta: float) -> void:
	_note_left -= delta
	if _note_left <= 0.0:
		_note.hide()
		set_process(false)


## Saves a picture and its facts, by default in `folder` under the time and the street. Returns the path of the picture, or "" if it could not be saved.
func take(path := "") -> String:
	busy += 1
	if _note.visible:
		_note.hide()                             # not in the next picture
		await get_tree().process_frame
	await _drawn()
	var picture := _picture_of(get_viewport())
	var facts := SceneFacts.collect(game, picture.get_size())
	await _work(SceneFacts.look_far.bind(facts, SceneFacts.sight_of(game)))
	SceneFacts.finish(facts)
	if path.is_empty():
		path = folder.path_join(_name(facts))
		while _taken.has(path):                  # two within a second
			path = path.get_basename() + "b.png"
		_taken[path] = true
	facts["picture"] = path.get_file()
	var strip := await _draw_strip(SceneFacts.lines(facts), picture.get_width())
	var failed := []
	await _work(_save.bind(picture, strip, facts, path, failed))
	busy -= 1
	_say("Impossible d’enregistrer l’image dans %s" % path.get_base_dir() if not failed.is_empty() else "Image enregistrée : %s" % path)
	return "" if not failed.is_empty() else path


func _say(text: String) -> void:
	print(text)
	_note.text = text
	_note.show()
	_note_left = NOTE_TIME
	set_process(true)


## Runs something on a worker thread. The game goes on meanwhile.
func _work(what: Callable) -> void:
	var id := WorkerThreadPool.add_task(what, false, "Debug picture")
	_jobs.append(id)
	while not WorkerThreadPool.is_task_completed(id):
		await get_tree().process_frame
	WorkerThreadPool.wait_for_task_completion(id)
	_jobs.erase(id)


## 2026-12-29_14-30-05_rue-blanche.png
static func _name(facts: Dictionary) -> String:
	var out := String(facts["taken"]).replace("T", "_").replace(":", "-")
	var street := String(facts["place"].get("street", ""))
	for c: String in Commands.PLAIN:
		street = street.to_lower().replace(c, Commands.PLAIN[c])
	var plain := ""
	for c in street:
		plain += c if c >= "a" and c <= "z" or c >= "0" and c <= "9" else "-"
	return "%s%s.png" % [out, "" if plain.is_empty() else "_" + plain]


func _draw_strip(lines: Array, width: int) -> Image:
	var strip := Strip.new()
	strip.lines = lines
	strip.letters = maxi(roundi(width * LETTERS), SMALLEST)
	var view := SubViewport.new()
	view.disable_3d = true
	view.size = Vector2i(width, strip.fit(width))
	view.render_target_update_mode = SubViewport.UPDATE_ONCE
	view.add_child(strip)
	add_child(view)
	await _drawn()
	var out := _picture_of(view)
	view.queue_free()
	return out


## Until the current frame is on the screen. Without a window there never is one.
func _drawn() -> void:
	if DisplayServer.get_name() == "headless":
		await get_tree().process_frame
	else:
		await RenderingServer.frame_post_draw


## Without a window the picture stays black. The facts are the same.
static func _picture_of(view: Viewport) -> Image:
	if DisplayServer.get_name() == "headless":
		return Image.create_empty(int(view.get_visible_rect().size.x), int(view.get_visible_rect().size.y), false, Image.FORMAT_RGB8)
	return view.get_texture().get_image()


## On a worker thread: packing a large picture takes half a second.
static func _save(picture: Image, strip: Image, facts: Dictionary, path: String, failed: Array) -> void:
	picture.convert(Image.FORMAT_RGB8)
	strip.convert(Image.FORMAT_RGB8)
	if String(facts["covered_by"]).is_empty():
		mark_middle(picture)
	var whole := Image.create_empty(picture.get_width(), picture.get_height() + strip.get_height(), false, Image.FORMAT_RGB8)
	whole.blit_rect(picture, Rect2i(Vector2i.ZERO, picture.get_size()), Vector2i.ZERO)
	whole.blit_rect(strip, Rect2i(Vector2i.ZERO, strip.get_size()), Vector2i(0, picture.get_height()))
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	if whole.save_png(path) != OK:
		failed.append(path)
		return
	var f := FileAccess.open(path.get_basename() + ".json", FileAccess.WRITE)
	if f == null:
		failed.append(path)
		return
	f.store_string(JSON.stringify(facts, "  ", false))


## Four short lines around the middle, white with a dark edge, that leave open what they point at.
static func mark_middle(picture: Image) -> void:
	var m := picture.get_size() / 2
	var thick := maxi(picture.get_width() / 1200, 1)
	var gap := thick * 7
	var long := thick * 11
	for color: Color in [Color.BLACK, Color.WHITE]:
		var edge := thick if color == Color.BLACK else 0
		for way: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var a := m + way * gap
			var b := m + way * (gap + long)
			var r := Rect2i(a.min(b), (b - a).abs()).grow(edge)
			r = r.grow_individual(0, thick / 2, 0, thick - thick / 2) if way.y == 0 else r.grow_individual(thick / 2, 0, thick - thick / 2, 0)
			picture.fill_rect(r, color)
