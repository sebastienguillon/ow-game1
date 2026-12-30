class_name MetroTicket
extends CanvasLayer
## What one looks at while the city loads, at the start and in a jump across Paris: two second-class métro tickets on black, one of them with its back up.
## Time and destination are stamped on it, its brown stripe fills up meanwhile, and at the end the turnstile prints its bars over it.
##
## The main thread is busy all that time, so no node would be drawn. The ticket hands its pictures to the renderer itself and asks for a frame (`fill`).
## The tickets come from tools/ticket.py. The engine shows the same picture before the first script runs (boot.png).

const FILE := "res://assets/ui/ticket.png"
const SCREEN := Vector2(1600.0, 900.0)        ## All places are for a canvas of this size, in the middle of the screen.

# As tools/ticket.py prints them. In ticket.png:
const PICTURE := Vector2(1830, 1200)          ## The two tickets...
const DETAIL := 1.5                           ## ...with so many pixels per unit of the canvas.
const STRIPE := Rect2(4, 1204, 1134, 86)
const BARS := Rect2(4, 1298, 330, 176)
const DOT := Rect2(346, 1298, 32, 32)
# On the canvas: the ticket with its back up.
const SIZE := Vector2(756.0, 360.0)
const MIDDLE := Vector2(1006.0, 610.0)
const TURNED := 3.0                           ## Against the clock (degrees).
const AT_STRIPE := 0.375                      ## Where the stripe begins, of its height.

const RIM := 2.0                              ## So much of the clear rim goes along, or the edges are jagged (pixels of the picture).
const EDGE := 34.0                            ## Between what is stamped and the edges of the ticket.
const BROWN := Color("5c3020")
const LEAST := 700                            ## A jump that takes less time shows it for so long (ms): a yellow flash is no ticket.
const FADE := 0.4
const EVERY := 45                             ## Between two pictures of the stripe while the city loads (ms). Each takes about 4.5 ms.

## The one that is being filled, for whatever takes long: `MetroTicket.tell(i, count)`. Null the rest of the time.
static var filling: MetroTicket = null

var shown := false
var filled := 0.0                             ## How much of the stripe is brown (0 to 1).
var stamped := PackedStringArray()            ## Time, destination, and where that is.
var _whole := RID()                           # the canvas items: everything, black, the tickets, and what lies on the one with its back up
var _black := RID()
var _tickets := RID()
var _stripe := RID()
var _stamp := RID()
var _bars := RID()
var _picture: Texture2D
var _from := 0.0                              # the step that goes on fills the stripe from here...
var _to := 0.0                                # ...to here
var _drawn := 0                               # when it was last drawn while loading (ms)
var _taken := 0                               # when it came (ms): the engine's own time leaves out what blocked it
var _leaving := false
var _alpha := 1.0
var _starting := false


func _init() -> void:
	layer = 100
	process_mode = Node.PROCESS_MODE_ALWAYS


func _ready() -> void:
	set_process(shown)


func _enter_tree() -> void:
	_whole = _item(get_canvas())
	_black = _item(_whole)
	_tickets = _item(_whole)
	_stripe = _item(_whole)
	_stamp = _item(_whole)
	_bars = _item(_whole)
	RenderingServer.canvas_item_set_visible(_whole, false)


func _exit_tree() -> void:
	if filling == self:
		filling = null
	for item: RID in [_bars, _stamp, _stripe, _tickets, _black, _whole]:
		RenderingServer.free_rid(item)


func _item(parent: RID) -> RID:
	var item := RenderingServer.canvas_item_create()
	RenderingServer.canvas_item_set_parent(item, parent)
	RenderingServer.canvas_item_set_interpolated(item, false)      # else it moves to its place with the next ticks, and there are none
	return item


## Puts the ticket over everything at once. `starting`: the game has just been started, and nobody plays yet.
func take(starting := false) -> void:
	shown = true
	filled = 0.0
	filling = self
	_from = 0.0
	_to = 0.0
	_taken = Time.get_ticks_msec()
	_leaving = false
	_alpha = 1.0
	_starting = starting
	_picture = load(FILE)
	RenderingServer.canvas_item_clear(_tickets)
	RenderingServer.canvas_item_clear(_stamp)
	RenderingServer.canvas_item_clear(_bars)
	RenderingServer.canvas_item_add_texture_rect_region(_tickets, Rect2((SCREEN - PICTURE / DETAIL) * 0.5, PICTURE / DETAIL), _picture.get_rid(), Rect2(Vector2.ZERO, PICTURE))
	RenderingServer.canvas_item_set_modulate(_whole, Color.WHITE)
	RenderingServer.canvas_item_set_visible(_whole, true)
	get_viewport().disable_3d = true          # half a city, and nobody sees it
	set_process(true)
	_draw_now()


## What the machine writes on it: the time ("18:04"), the destination, and where that is ("9e ARRT  3,6 KM").
func stamp(time: String, destination: String, where: String) -> void:
	stamped = PackedStringArray([time, destination, where])
	RenderingServer.canvas_item_clear(_stamp)
	if DisplayServer.get_name() == "headless":
		return
	var left := EDGE - SIZE.x * 0.5
	var letters := Minitel.FONT.get_image()
	_write(letters, time, Vector2(left, -SIZE.y * 0.5 + 40.0), 6.6)
	var rows := rows_of(destination)
	var dot := dot_of(rows)
	var y := 34.0 if rows.size() == 1 else 20.0
	for row in rows:
		_write(letters, row, Vector2(left, y), dot)
		y += dot * 11.0
	_write(letters, where, Vector2(left, 131.0), 3.3)


## A destination in capitals, a long one in two rows.
static func rows_of(destination: String) -> PackedStringArray:
	var row := PackedStringArray([destination.to_upper().replace("Ÿ", "Y")])      # the Minitel has no capital for L’Haÿ-les-Roses
	return row if dot_of(row) >= 3.6 else Enamel.in_two(row[0])


## How large the dots of these rows may be to have room.
static func dot_of(rows: PackedStringArray) -> float:
	var dot := 6.2 if rows.size() == 1 else 4.6
	for row in rows:
		dot = minf(dot, (SIZE.x - EDGE * 2.0) / (maxf(row.length(), 1.0) * Minitel.DOTS.x))
	return dot


## A row of characters, printed dot by dot as by a needle printer. They are those of the Minitel.
func _write(letters: Image, text: String, at: Vector2, dot: float) -> void:
	for i in text.length():
		var code := Minitel.code_of(text[i])
		var from := Vector2i(code % 16, code / 16) * Vector2i(Minitel.DOTS)
		for y in int(Minitel.DOTS.y):
			for x in int(Minitel.DOTS.x):
				if letters.get_pixel(from.x + x, from.y + y).r > 0.5:
					var n := sin(float(x * 7 + y * 13 + i * 5)) * 0.5      # the needles don't all hit alike
					var middle := at + Vector2(i * Minitel.DOTS.x + x + 0.5, y + 0.5) * dot + Vector2(n, -n) * dot * 0.10
					RenderingServer.canvas_item_add_texture_rect_region(_stamp, Rect2(middle - Vector2.ONE * dot * 0.68, Vector2.ONE * dot * 1.36), _picture.get_rid(), DOT,
							Color(1.0, 1.0, 1.0, 0.92 + 0.16 * n))


## The step that ends here is done, and the one that begins now fills the stripe up to `to` (0 to 1).
func next(to: float) -> void:
	_from = _to
	_to = to
	fill(_from)


## Where the step that goes on is: `done` of `all`. For code that takes long and knows nothing of a ticket.
static func tell(done: int, all: int) -> void:
	if filling != null and all > 0:
		filling.fill(lerpf(filling._from, filling._to, float(done) / float(all)))


## Draws the stripe up to `to` (0 to 1), on the main thread. Cheap if it was drawn a moment ago.
func fill(to: float) -> void:
	if not shown:
		return
	filled = clampf(maxf(to, filled), 0.0, 1.0)
	if Time.get_ticks_msec() - _drawn >= EVERY:
		_draw_now()


func _draw_now() -> void:
	if DisplayServer.get_name() == "headless":
		return
	_lay_out()
	RenderingServer.force_draw()
	if _starting:
		DisplayServer.force_process_and_drop_events()      # or Windows says after five seconds that the game does not respond
	_drawn = Time.get_ticks_msec()


func _lay_out() -> void:
	var size := get_viewport().get_visible_rect().size
	var zoom := minf(size.x / SCREEN.x, size.y / SCREEN.y)
	var frame := Transform2D(0.0, Vector2.ONE * zoom, 0.0, (size - SCREEN * zoom) * 0.5)
	var ticket := frame * Transform2D(deg_to_rad(-TURNED), MIDDLE)
	RenderingServer.canvas_item_clear(_black)
	RenderingServer.canvas_item_add_rect(_black, Rect2(Vector2.ZERO, size), Color.BLACK)
	RenderingServer.canvas_item_set_transform(_tickets, frame)
	for item: RID in [_stripe, _stamp, _bars]:
		RenderingServer.canvas_item_set_transform(item, ticket)
	RenderingServer.canvas_item_clear(_stripe)
	var end := STRIPE.size.x * filled
	if end < 1.0:
		return
	var part := Rect2(STRIPE.position - Vector2.ONE * RIM, Vector2(RIM + end + (RIM if filled >= 1.0 else 0.0), STRIPE.size.y + RIM * 2.0))
	var corner := Vector2(-SIZE.x * 0.5, (AT_STRIPE - 0.5) * SIZE.y)
	RenderingServer.canvas_item_add_texture_rect_region(_stripe, Rect2(corner - Vector2.ONE * RIM / DETAIL, part.size / DETAIL), _picture.get_rid(), part)
	if filled < 1.0:
		var x := corner.x + end / DETAIL
		RenderingServer.canvas_item_add_line(_stripe, Vector2(x, corner.y + 1.0), Vector2(x, corner.y + STRIPE.size.y / DETAIL - 1.0), BROWN, 1.5, true)      # its end stands askew: this smooths it


## The stripe is full, and the turnstile prints its bars. The city is drawn below from now on.
func _cancel() -> void:
	if filling != self:
		return
	filling = null
	_starting = false
	filled = 1.0
	get_viewport().disable_3d = false
	var at := Vector2(SIZE.x * 0.5 - EDGE - BARS.size.x / DETAIL, -SIZE.y * 0.5 + 10.0)
	RenderingServer.canvas_item_add_texture_rect_region(_bars, Rect2(at, BARS.size / DETAIL), _picture.get_rid(), BARS)
	_lay_out()


## The city is there: the ticket makes way.
func leave() -> void:
	if not shown:
		return
	_cancel()
	_leaving = true


## Waits until the ticket has been seen for a moment, and the first `frames` of the city are drawn below it: after the start these take up to half a second each.
## False if the game has ended meanwhile.
func let_see(frames: int) -> bool:
	if DisplayServer.get_name() == "headless":
		return true
	_cancel()
	var n := 0
	while n < frames or Time.get_ticks_msec() - _taken < LEAST:
		await get_tree().process_frame
		if not is_inside_tree():
			return false
		n += 1
	return true


func _process(delta: float) -> void:
	if not _leaving:
		_lay_out()
		return
	_alpha -= minf(delta, 0.1) / FADE
	RenderingServer.canvas_item_set_modulate(_whole, Color(1.0, 1.0, 1.0, maxf(_alpha, 0.0)))
	if _alpha <= 0.0:
		put_away()


## Gone at once, with its picture.
func put_away() -> void:
	shown = false
	filling = null
	get_viewport().disable_3d = false
	set_process(false)
	RenderingServer.canvas_item_set_visible(_whole, false)
	for item: RID in [_tickets, _stripe, _stamp, _bars]:
		RenderingServer.canvas_item_clear(item)
	_picture = null
