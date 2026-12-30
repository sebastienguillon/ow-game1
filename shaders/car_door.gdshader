// A car with an open door: its body without the door, or nothing but the door (see door.gdshaderinc).
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#define DOOR
#include "res://shaders/car.gdshaderinc"
