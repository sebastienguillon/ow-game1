// The leaves of distant trees: smooth edges keep them from shimmering.
shader_type spatial;
render_mode cull_disabled, diffuse_burley, alpha_to_coverage;

#define SMOOTH_EDGES
#include "res://shaders/leaves.gdshaderinc"
