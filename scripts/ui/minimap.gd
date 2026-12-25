class_name Minimap
extends Control
## The city around the player, rotated so the camera looks up. CityMap uses the
## same plan and symbols at a different scale with north at the top.
## The map itself is drawn by minimap.gdshader from a texture with one pixel per
## city block, or in Paris from a plan with one pixel for 2 m. This script only draws the dots on top.

const PX_PER_M := 0.55
const ZONE_COLORS := [        # in the order of City.Zone
	Color(0.27, 0.29, 0.34), Color(0.31, 0.31, 0.34), Color(0.34, 0.35, 0.32),
	Color(0.33, 0.31, 0.27), Color(0.24, 0.42, 0.22),
]
const CAR := Color(0.9, 0.9, 0.9, 0.85)
const MY_CAR := Color(0.3, 0.6, 1.0)

var center := Vector3.ZERO
var view_yaw := 0.0
var heading_yaw := 0.0
var traffic: Array[AIDriver] = []
var marked: Vehicle            ## The player's parked car.
var _map: ColorRect
var _mat: ShaderMaterial
var _dot: GradientTexture2D


func _ready() -> void:
	_mat = ShaderMaterial.new()
	_mat.shader = preload("res://shaders/minimap.gdshader")
	if City.paris == null:
		var side := City.half_blocks * 2
		var img := Image.create_from_data(side, side, false, Image.FORMAT_R8, City.zone_map())
		_mat.set_shader_parameter("zones", ImageTexture.create_from_image(img))
	else:
		_mat.set_shader_parameter("plan", City.paris.plan)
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
			draw_texture_rect(_dot, Rect2(mid.x + px - 3.0, mid.y + py - 3.0, 6.0, 6.0), false, CAR)


func _draw_arrow(at: Vector2, angle: float, factor := 1.0) -> void:
	draw_set_transform(at, angle, Vector2.ONE * factor)
	var arrow := PackedVector2Array([Vector2(0.0, -11.0), Vector2(7.0, 7.0), Vector2(0.0, 3.0), Vector2(-7.0, 7.0)])
	draw_colored_polygon(arrow, MenuStyle.ACCENT)
	arrow.append(arrow[0])
	draw_polyline(arrow, Color(0.0, 0.0, 0.0, 0.8), 1.5)
	draw_set_transform(Vector2.ZERO)


func _draw() -> void:
	var mid := size * 0.5
	var c := cos(view_yaw) * PX_PER_M
	var s := sin(view_yaw) * PX_PER_M
	_draw_traffic(c, s)
	if marked != null and is_instance_valid(marked):
		var d := marked.global_position - center
		var at := (mid + Vector2(d.x * c - d.z * s, d.x * s + d.z * c)).clamp(Vector2(8.0, 8.0), size - Vector2(8.0, 8.0))
		draw_texture_rect(_dot, Rect2(at - Vector2(5.0, 5.0), Vector2(10.0, 10.0)), false, MY_CAR)
	_draw_arrow(mid, view_yaw - heading_yaw)
	# North marker on the rim
	var np := mid + Vector2(0.0, -1.0).rotated(view_yaw) * (minf(mid.x, mid.y) - 12.0)
	draw_texture_rect(_dot, Rect2(np - Vector2(9.0, 9.0), Vector2(18.0, 18.0)), false, Color(0.0, 0.0, 0.0, 0.6))
	draw_string(ThemeDB.fallback_font, np + Vector2(-5.0, 5.0), "N", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color.WHITE)
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.0, 0.0, 0.0, 0.7), false, 3.0)
