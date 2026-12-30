class_name Minimap
extends Control
## The city around the player, rotated so the camera looks up. CityMap uses the
## same plan and symbols at a different scale with north at the top.
## The map itself is drawn by minimap.gdshader from a texture with one pixel per
## city block, or in Paris from a plan with one pixel for 2 m. This script only draws the dots and GPS route on top.
## Both are a printed plan on paper (see Paper).

const PX_PER_M := 0.55
const ZONE_COLORS := [        # in the order of City.Zone
	Color("d9bfa6"), Color("e5d3ba"), Color("ece0c8"),
	Color("dcd3cf"), Color("b2d096"),
]

var center := Vector3.ZERO
var view_yaw := 0.0
var heading_yaw := 0.0
var driving := false
var traffic: Array[AIDriver] = []
var marked: Vehicle            ## The player's parked car.
var gps: GpsRouter             ## Active GPS router (optional).
var _map: ColorRect
var _mat: ShaderMaterial
var _dot: GradientTexture2D
var _clip_a := Vector2.ZERO
var _clip_b := Vector2.ZERO


func _ready() -> void:
	_mat = ShaderMaterial.new()
	_mat.shader = preload("res://shaders/minimap.gdshader")
	if City.paris == null:
		var side := City.half_blocks * 2
		var img := Image.create_from_data(side, side, false, Image.FORMAT_R8, City.zone_map())
		_mat.set_shader_parameter("zones", ImageTexture.create_from_image(img))
	else:
		_mat.set_shader_parameter("plan", City.paris.plan)
		_mat.set_shader_parameter("outline", ImageTexture.create_from_image(City.paris.outline()))
		_mat.set_shader_parameter("plan_area", Vector4(City.paris.corner.x, City.paris.corner.y, 1.0 / City.paris.size.x, 1.0 / City.paris.size.y))
	_mat.set_shader_parameter("half_blocks", float(City.half_blocks))
	_mat.set_shader_parameter("coast", City.coast)
	_mat.set_shader_parameter("zone_colors", PackedColorArray(ZONE_COLORS))
	_map = ColorRect.new()
	_map.material = _mat
	_map.show_behind_parent = true
	_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_map.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_map)
	_dot = GradientTexture2D.new()
	_dot.width = 16
	_dot.height = 16
	_dot.fill = GradientTexture2D.FILL_RADIAL
	_dot.fill_from = Vector2(0.5, 0.5)
	_dot.fill_to = Vector2(1.0, 0.5)
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.75, 1.0])
	g.colors = PackedColorArray([Color.WHITE, Color.WHITE, Color(1.0, 1.0, 1.0, 0.0)])
	_dot.gradient = g


## The margin of the sheet, a node of its own: it never changes, and the rest is drawn anew in every frame.
func add_margin() -> void:
	var margin := Control.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.mouse_filter = Control.MOUSE_FILTER_IGNORE
	margin.draw.connect(func() -> void:
		var sheet := Rect2(Vector2.ZERO, margin.size)
		margin.draw_rect(sheet.grow(-2.5), Paper.SHEET, false, 5.0)
		margin.draw_rect(sheet.grow(-5.0), Color(Paper.INK, 0.75), false, 1.0)
		margin.draw_rect(sheet.grow(-0.5), Color(Paper.INK, 0.55), false, 1.0))
	add_child(margin)


## Call after changing the variables above.
func refresh(pixels_per_metre := PX_PER_M) -> void:
	_mat.set_shader_parameter("center", Vector2(center.x, center.z))
	_mat.set_shader_parameter("yaw", view_yaw)
	_mat.set_shader_parameter("meters", size / pixels_per_metre)
	queue_redraw()


func _draw_traffic(c: float, s: float) -> void:
	var mid := size * 0.5
	for ai in traffic:
		var x := ai.pos.x - center.x
		var z := ai.pos.z - center.z
		var px := x * c - z * s
		var py := x * s + z * c
		if absf(px) < mid.x and absf(py) < mid.y:
			draw_texture_rect(_dot, Rect2(mid.x + px - 3.0, mid.y + py - 3.0, 6.0, 6.0), false, Paper.CAR)


func _draw_arrow(at: Vector2, angle: float, factor := 1.0) -> void:
	draw_set_transform(at, angle, Vector2.ONE * factor)
	var arrow := PackedVector2Array([Vector2(0.0, -11.0), Vector2(7.0, 7.0), Vector2(0.0, 3.0), Vector2(-7.0, 7.0)])
	draw_colored_polygon(arrow, Paper.PLAYER)
	arrow.append(arrow[0])
	draw_polyline(arrow, Color.WHITE, 1.5)
	draw_set_transform(Vector2.ZERO)


## The player's car: the road sign for a place to park.
func _draw_parking(at: Vector2, side := 15.0) -> void:
	var box := Rect2(at - Vector2.ONE * side * 0.5, Vector2.ONE * side)
	draw_rect(box.grow(1.5), Color.WHITE)
	draw_rect(box, Paper.PARKING)
	var font_size := roundi(side * 0.9)
	draw_string(Paper.BOLD, Vector2(box.position.x, at.y + font_size * 0.36), "P", HORIZONTAL_ALIGNMENT_CENTER, side, font_size, Color.WHITE)


func _draw_waypoint_pin(at: Vector2, factor := 1.0) -> void:
	draw_circle(at, 13.5 * factor, Color(Paper.FELT_TIP, 0.26), true, -1.0, true)
	draw_circle(at, 9.0 * factor, Paper.HALO, true, -1.0, true)
	draw_circle(at, 7.0 * factor, Paper.FELT_TIP, true, -1.0, true)
	draw_circle(at, 2.6 * factor, Paper.HALO, true, -1.0, true)


func _draw_dashed(a: Vector2, b: Vector2, dash := 7.0, gap := 5.0) -> void:
	var diff := b - a
	var total := diff.length()
	if total < 1.0:
		return
	var dir := diff / total
	var d := 0.0
	var step := dash + gap
	while d < total:
		var p0 := a + dir * d
		var p1 := a + dir * minf(d + dash, total)
		draw_line(p0, p1, Paper.HALO, 4.5, true)
		draw_line(p0, p1, Paper.FELT_TIP, 2.5, true)
		d += step


## Zero-allocation Liang-Barsky clip of segment (a, b) against `rect`. Stores clipped endpoints in `_clip_a`/`_clip_b`.
func _clip_seg(a: Vector2, b: Vector2, rect: Rect2) -> bool:
	var dx := b.x - a.x
	var dy := b.y - a.y
	var t0 := 0.0
	var t1 := 1.0
	# Left edge: p = -dx, q = a.x - rect.position.x
	var q0 := a.x - rect.position.x
	if absf(dx) < 1e-6:
		if q0 < 0.0 or rect.end.x - a.x < 0.0:
			return false
	else:
		var inv_dx := 1.0 / dx
		var tl := -q0 * inv_dx
		var tr := (rect.end.x - a.x) * inv_dx
		if dx > 0.0:
			if tl > t1 or tr < t0:
				return false
			if tl > t0: t0 = tl
			if tr < t1: t1 = tr
		else:
			if tr > t1 or tl < t0:
				return false
			if tr > t0: t0 = tr
			if tl < t1: t1 = tl
	var q2 := a.y - rect.position.y
	if absf(dy) < 1e-6:
		if q2 < 0.0 or rect.end.y - a.y < 0.0:
			return false
	else:
		var inv_dy := 1.0 / dy
		var tt := -q2 * inv_dy
		var tb := (rect.end.y - a.y) * inv_dy
		if dy > 0.0:
			if tt > t1 or tb < t0:
				return false
			if tt > t0: t0 = tt
			if tb < t1: t1 = tb
		else:
			if tb > t1 or tt < t0:
				return false
			if tb > t0: t0 = tb
			if tt < t1: t1 = tt
	_clip_a = Vector2(a.x + dx * t0, a.y + dy * t0)
	_clip_b = Vector2(a.x + dx * t1, a.y + dy * t1)
	return true


func _to_minimap(w: Vector2, mid: Vector2, c: float, s: float) -> Vector2:
	var x := w.x - center.x
	var z := w.y - center.z
	return Vector2(mid.x + x * c - z * s, mid.y + x * s + z * c)


func _draw_minimap_route(mid: Vector2, c: float, s: float) -> void:
	if gps == null or not gps.active or gps.points.size() < 2:
		return
	var pts := gps.points
	var n := pts.size()
	var bounds := Rect2(Vector2.ZERO, size).grow(12.0)

	# Collect contiguous visible polyline spans starting from the player's projected route point.
	var spans: Array[PackedVector2Array] = []
	var run := PackedVector2Array()
	var prev := _to_minimap(gps.progress_point, mid, c, s)
	var start_i := clampi(gps.progress_index + 1, 1, n - 1)
	for i in range(start_i, n):
		var cur := _to_minimap(pts[i], mid, c, s)
		if _clip_seg(prev, cur, bounds):
			if run.is_empty():
				run.append(_clip_a)
				run.append(_clip_b)
			elif run[run.size() - 1].distance_squared_to(_clip_a) < 1.5:
				run.append(_clip_b)
			else:
				spans.append(run)
				run = PackedVector2Array([_clip_a, _clip_b])
		elif not run.is_empty():
			spans.append(run)
			run = PackedVector2Array()
		prev = cur
	if not run.is_empty():
		spans.append(run)

	for span in spans:
		if span.size() >= 2:
			draw_polyline(span, Paper.HALO, 7.5, true)
	for span in spans:
		if span.size() >= 2:
			draw_polyline(span, Paper.FELT_TIP, 4.5, true)

	# Off-road dashed connector from player to road start (when walking inside a park/plaza).
	if gps.off_route_distance > 12.0:
		var start_px := _to_minimap(gps.progress_point, mid, c, s)
		if _clip_seg(mid, start_px, bounds):
			_draw_dashed(_clip_a, _clip_b, 6.0)

	# Off-road dashed connector from road end to exact destination pin.
	var end_w := pts[n - 1]
	if end_w.distance_to(gps.destination) > 10.0:
		var end_px := _to_minimap(end_w, mid, c, s)
		var dest_px := _to_minimap(gps.destination, mid, c, s)
		if _clip_seg(end_px, dest_px, bounds):
			_draw_dashed(_clip_a, _clip_b, 6.0)


func _draw_minimap_destination(mid: Vector2, c: float, s: float) -> void:
	if gps == null or not gps.active:
		return
	var dp := _to_minimap(gps.destination, mid, c, s)
	var inner := Rect2(Vector2.ONE * 16.0, size - Vector2.ONE * 32.0)
	if inner.has_point(dp):
		_draw_waypoint_pin(dp, 0.85)
	else:
		var rim := dp.clamp(inner.position, inner.end)
		_draw_waypoint_pin(rim, 0.75)


func _draw() -> void:
	var mid := size * 0.5
	var c := cos(view_yaw) * PX_PER_M
	var s := sin(view_yaw) * PX_PER_M
	_draw_minimap_route(mid, c, s)
	_draw_traffic(c, s)
	if marked != null and is_instance_valid(marked):
		var d := marked.global_position - center
		var at := Vector2(d.x * c - d.z * s, d.x * s + d.z * c)
		# Beside the arrow, not under it.
		if at.length_squared() < 400.0:
			at = (at if at != Vector2.ZERO else Vector2.RIGHT).normalized() * 20.0
		_draw_parking((mid + at).clamp(Vector2.ONE * 15.0, size - Vector2.ONE * 15.0))
	_draw_minimap_destination(mid, c, s)
	_draw_arrow(mid, view_yaw - heading_yaw, 1.2)
	# North marker on the rim
	var np := mid + Vector2(0.0, -1.0).rotated(view_yaw) * (minf(mid.x, mid.y) - 16.0)
	draw_texture_rect(_dot, Rect2(np - Vector2(11.0, 11.0), Vector2(22.0, 22.0)), false, Paper.INK)
	draw_texture_rect(_dot, Rect2(np - Vector2(9.5, 9.5), Vector2(19.0, 19.0)), false, Paper.SHEET)
	draw_string(Paper.BOLD, np + Vector2(-10.0, 5.0), "N", HORIZONTAL_ALIGNMENT_CENTER, 20.0, 14, Paper.INK)
