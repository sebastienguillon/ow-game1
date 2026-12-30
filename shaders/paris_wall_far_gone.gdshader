// The same for the suburbs close to the edge of the map while they fall apart: see Holodeck. Pixels that are left out cost time in the depth pass too,
// so only these few pieces use it.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#define FALLS_APART
#include "res://shaders/paris_wall_far.gdshaderinc"
