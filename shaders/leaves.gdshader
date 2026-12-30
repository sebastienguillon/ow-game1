// The leaves of nearby trees, layers and layers of them. Without alpha_to_coverage: it doubles their cost
// (up to 3 ms under a tree), and with leaves this large nobody sees a difference.
shader_type spatial;
render_mode cull_disabled, diffuse_burley;

#include "res://shaders/leaves.gdshaderinc"
