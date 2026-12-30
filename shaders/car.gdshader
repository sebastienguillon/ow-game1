// Every part of a car except its glass, in one material. The code is in car.gdshaderinc, shared with car_door.gdshader.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://shaders/car.gdshaderinc"
