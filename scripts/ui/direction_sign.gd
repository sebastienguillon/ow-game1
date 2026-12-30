class_name DirectionSign
extends Control
## The next turn of the GPS, as a direction sign of the time: a white board with a black line, and the street's name in italics.
## As on the road, a square board with an arrow on it announces a turn, and near the junction the board itself is an arrow that points the way.
## A small board below says where the way leads, and how far it still is. Drawn anew only when something on them changes.

const FADE_IN := 0.22
const HOLD := 2.4
const FADE_OUT := 0.75

const SIZE := Vector2(380.0, 76.0)      ## Room for both boards.
const BOARD := 46.0                     ## Height of the upper one.
const TIP := 24.0
const AT_JUNCTION := 250.0              ## From here on the board points (m). Further away it looked as if one had to turn at once.
const LEAST := 220.0                    ## As wide as the map below.
const SMALL := 26.0
const SPACE := 14.0
const LETTERS := 21
const LEAST_LETTERS := 18

## How signs shorten a name that is too long for them.
const SHORT := {
	"Avenue ": "Av. ", "Boulevard ": "Bd ", "Place ": "Pl. ", "Square ": "Sq. ", "Faubourg ": "Fg ", "Passage ": "Pass. ", "Impasse ": "Imp. ",
	"Général ": "Gal ", "Maréchal ": "Mal ", "Docteur ": "Dr ", "Professeur ": "Pr ", "Président ": "Pdt ", "Commandant ": "Cdt ", "Colonel ": "Cel ", "Capitaine ": "Cne ",
}

var turn_kind: int = GpsRouter.Turn.STRAIGHT
var primary := ""                       ## How far it is to the turn, or "Arrivée".
var secondary := ""                     ## The street one turns into, or the destination.
var place := ""                         ## The small board: where the way leads...
var total := ""                         ## ...and how far that is.
var arrived := false
var points := false                     ## The board itself is the arrow.
var _active := false
var _arrived_timer := -1.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false


func sync(gps: GpsRouter) -> void:
	if gps == null or not gps.active:
		_active = false
		if _arrived_timer < 0.0:
			visible = false
		return
	_arrived_timer = -1.0
	_active = true
	visible = true
	modulate.a = 1.0

	var kind := gps.next_turn_kind
	var to := gps.destination_name if not gps.destination_name.is_empty() else "Destination"
	var near := GpsRouter.format_distance(gps.next_turn_dist)
	var street := gps.next_turn_street
	var far := GpsRouter.format_distance(gps.remaining_distance)
	if kind == GpsRouter.Turn.ARRIVE:
		if gps.next_turn_dist < 30.0:
			near = "Vous arrivez"
		street = to
		to = ""
		far = ""
	elif street.is_empty():
		street = GpsRouter.turn_label(kind)
	var pointing := (kind == GpsRouter.Turn.LEFT or kind == GpsRouter.Turn.RIGHT) and gps.next_turn_dist < AT_JUNCTION
	if arrived or pointing != points or kind != turn_kind or near != primary or street != secondary or far != total or to != place:
		arrived = false
		points = pointing
		_show(kind, near, street, to, far)


func show_arrived(at: String) -> void:
	_active = false
	arrived = true
	points = false
	_arrived_timer = 0.0
	visible = true
	modulate.a = 0.0
	_show(GpsRouter.Turn.ARRIVE, "Arrivée", at if not at.is_empty() else "Destination", "", "")


func step(delta: float) -> void:
	if _arrived_timer < 0.0:
		return
	_arrived_timer += delta
	if _arrived_timer >= FADE_IN + HOLD + FADE_OUT:
		_arrived_timer = -1.0
		arrived = false
		if not _active:
			visible = false
		return
	var a := 1.0
	if _arrived_timer < FADE_IN:
		a = smoothstep(0.0, 1.0, _arrived_timer / FADE_IN)
	elif _arrived_timer > FADE_IN + HOLD:
		a = 1.0 - smoothstep(0.0, 1.0, (_arrived_timer - FADE_IN - HOLD) / FADE_OUT)
	modulate.a = a


func _show(kind: int, near: String, street: String, to: String, far: String) -> void:
	turn_kind = kind
	primary = near
	secondary = street
	place = to
	total = far
	queue_redraw()


func _draw() -> void:
	var left := points and turn_kind == GpsRouter.Turn.LEFT
	var right := points and turn_kind == GpsRouter.Turn.RIGHT
	# A distance gets shorter all the time: the board must not change its width with it.
	var far := maxf(Enamel.width_of(Enamel.SIGN, primary, LETTERS), Enamel.width_of(Enamel.SIGN, "000 m", LETTERS))
	var before := TIP + 10.0 if left else (SPACE if right else 48.0)
	var after := TIP + 8.0 if right else SPACE
	var room := SIZE.x - before - after - far - SPACE
	var letters := LETTERS
	var street := secondary
	while letters > LEAST_LETTERS and Enamel.width_of(Enamel.PLACE, street, letters) > room:
		letters -= 1
	if Enamel.width_of(Enamel.PLACE, street, letters) > room:
		street = Enamel.fit(Enamel.PLACE, shortened(street), room, letters)
	var name_width := Enamel.width_of(Enamel.PLACE, street, letters)
	var width := clampf(before + name_width + SPACE + far + after, LEAST, SIZE.x)

	var y := SIZE.y - BOARD - (0.0 if place.is_empty() else SMALL + 4.0)
	_board(_outline(Rect2(0.0, y, width, BOARD), left, right))
	var base := y + BOARD * 0.5 + LETTERS * 0.35
	if left:
		draw_string(Enamel.SIGN, Vector2(before, base), primary, HORIZONTAL_ALIGNMENT_LEFT, -1, LETTERS, Enamel.BLACK)
		draw_string(Enamel.PLACE, Vector2(width - after - name_width, base), street, HORIZONTAL_ALIGNMENT_LEFT, -1, letters, Enamel.BLACK)
	else:
		draw_string(Enamel.PLACE, Vector2(before, base), street, HORIZONTAL_ALIGNMENT_LEFT, -1, letters, Enamel.BLACK)
		draw_string(Enamel.SIGN, Vector2(width - after - far, base), primary, HORIZONTAL_ALIGNMENT_RIGHT, far, LETTERS, Enamel.BLACK)
	if not points:
		_draw_symbol(Vector2(27.0, y + BOARD * 0.5))

	if place.is_empty():
		return
	var far_width := Enamel.width_of(Enamel.SIGN, total, 15)
	var to := Enamel.fit(Enamel.PLACE, place, SIZE.x - far_width - 34.0, 15)
	var r := Rect2(0.0, SIZE.y - SMALL, Enamel.width_of(Enamel.PLACE, to, 15) + far_width + 34.0, SMALL)
	_board(_outline(r, false, false), 2.5, 1.2)
	base = r.position.y + SMALL * 0.5 + 5.3
	draw_string(Enamel.PLACE, Vector2(10.0, base), to, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Enamel.BLACK)
	draw_string(Enamel.SIGN, Vector2(r.size.x - 10.0 - far_width, base), total, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Enamel.BLACK)


static func shortened(street: String) -> String:
	for word: String in SHORT:
		street = street.replace(word, SHORT[word])
	return street


static func _outline(r: Rect2, left: bool, right: bool) -> PackedVector2Array:
	var middle := r.position.y + r.size.y * 0.5
	if right:
		return [r.position, Vector2(r.end.x - TIP, r.position.y), Vector2(r.end.x, middle), Vector2(r.end.x - TIP, r.end.y), Vector2(r.position.x, r.end.y)]
	if left:
		return [Vector2(r.position.x + TIP, r.position.y), Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x + TIP, r.end.y), Vector2(r.position.x, middle)]
	return [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]


## White sheet metal with a black line a little inside its edge.
func _board(outline: PackedVector2Array, inset := 4.0, line := 2.0) -> void:
	for i in 3:
		var wider := Geometry2D.offset_polygon(outline, 1.0 + i * 1.5, Geometry2D.JOIN_ROUND)[0]
		for k in wider.size():
			wider[k].y += 2.0
		draw_colored_polygon(wider, Color(0.0, 0.0, 0.0, 0.14))
	draw_colored_polygon(outline, Enamel.SHEET_METAL)
	draw_polyline(_closed(outline), Enamel.SHEET_METAL, 1.0, true)
	draw_polyline(_closed(Geometry2D.offset_polygon(outline, -inset, Geometry2D.JOIN_MITER)[0]), Enamel.BLACK, line, true)


## Goes on a little beyond its start, or the corner there has a notch.
static func _closed(line: PackedVector2Array) -> PackedVector2Array:
	var out := line.duplicate()
	out.append(line[0])
	out.append(line[0] + (line[1] - line[0]).normalized())
	return out


func _draw_symbol(c: Vector2) -> void:
	match turn_kind:
		GpsRouter.Turn.ARRIVE:
			draw_circle(c, 11.0, Enamel.BLACK, true, -1.0, true)
			draw_circle(c, 7.5, Enamel.SHEET_METAL, true, -1.0, true)
			draw_circle(c, 4.5, Paper.FELT_TIP, true, -1.0, true)
		GpsRouter.Turn.STRAIGHT:
			_arrow([Vector2(0.0, 15.0), Vector2(0.0, -4.0)], c)
		GpsRouter.Turn.RIGHT:
			_arrow([Vector2(-8.0, 15.0), Vector2(-8.0, -1.0), Vector2(-6.0, -4.0), Vector2(3.0, -4.0)], c)
		GpsRouter.Turn.LEFT:
			_arrow([Vector2(8.0, 15.0), Vector2(8.0, -1.0), Vector2(6.0, -4.0), Vector2(-3.0, -4.0)], c)
		GpsRouter.Turn.SLIGHT_RIGHT:
			_arrow([Vector2(-7.0, 15.0), Vector2(-7.0, 5.0), Vector2(3.0, -5.0)], c)
		GpsRouter.Turn.SLIGHT_LEFT:
			_arrow([Vector2(7.0, 15.0), Vector2(7.0, 5.0), Vector2(-3.0, -5.0)], c)
		GpsRouter.Turn.UTURN:
			_arrow([Vector2(8.0, 14.0), Vector2(8.0, -6.0), Vector2(4.0, -11.0), Vector2(-3.0, -11.0), Vector2(-7.0, -6.0), Vector2(-7.0, 2.0)], c)


## A line that ends in an arrow's head.
func _arrow(points: PackedVector2Array, at: Vector2) -> void:
	for i in points.size():
		points[i] += at
	var tip := points[-1]
	var ahead := (tip - points[-2]).normalized()
	var beside := ahead.orthogonal() * 9.5
	draw_polyline(points, Enamel.BLACK, 5.5, true)
	draw_colored_polygon(PackedVector2Array([tip + ahead * 11.0, tip - ahead * 2.0 + beside, tip - ahead * 2.0 - beside]), Enamel.BLACK)
