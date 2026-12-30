// Cuts the door out of a car whose body is one mesh. The car is drawn twice while a door is open: once without what belongs to it, and
// once with nothing else, turned about the hinge (CarDoor). The outline comes from DoorShapes (tools/vehicle_doors.py): the left front door
// seen from the side. The one on the right is its mirror image.

const int DOOR_MOST = 40;                     // MOST in vehicle_doors.py

uniform vec2 door_line[DOOR_MOST];            // z and y of the outline's points
uniform int door_points = 0;
uniform vec4 door_box = vec4(0.0);            // the least z and y, then the greatest
uniform vec2 door_grid = vec2(6.0, 8.0);      // points of door_deep along and up
uniform sampler2D door_deep : hint_default_black, filter_linear, repeat_disable;      // how far in the door reaches (x)
uniform vec3 door_mirror_from = vec3(9.0);    // the box of the mirror, which stands out beyond the outline
uniform vec3 door_mirror_to = vec3(9.0);
uniform int door_parts = 0;                   // boxes of what belongs to the door further in: a ledge, an arm rest
uniform vec3 door_part_from[2];
uniform vec3 door_part_to[2];
uniform float door_split = 0.0;               // where the two leaves of a bus door meet (z)
uniform vec3 door_well_from = vec3(9.0);      // the floor of a bus above the step behind its door: gone while the door is open
uniform vec3 door_well_to = vec3(9.0);
instance uniform vec2 door : instance_index(1) = vec2(0.0);       // x: which side has the open door (-1 left, 1 right). y: 0 for the car without the door, 1 for the door, 2 and 3 for its front and its rear leaf

bool in_door(vec3 p) {
	if (p.x > -0.3) {
		return false;
	}
	if (all(greaterThan(p, door_mirror_from)) && all(lessThan(p, door_mirror_to))) {
		return true;
	}
	for (int i = 0; i < door_parts; i++) {
		if (all(greaterThan(p, door_part_from[i])) && all(lessThan(p, door_part_to[i]))) {
			return true;
		}
	}
	vec2 q = p.zy;
	if (any(lessThan(q, door_box.xy)) || any(greaterThan(q, door_box.zw))) {
		return false;
	}
	vec2 at = (q - door_box.xy) / (door_box.zw - door_box.xy);
	if (p.x > texture(door_deep, (at * (door_grid - 1.0) + 0.5) / door_grid).r) {
		return false;
	}
	bool inside = false;
	vec2 a = door_line[door_points - 1];
	for (int i = 0; i < door_points; i++) {
		vec2 b = door_line[i];
		if ((a.y > q.y) != (b.y > q.y) && q.x < (b.x - a.x) * (q.y - a.y) / (b.y - a.y) + a.x) {
			inside = !inside;
		}
		a = b;
	}
	return inside;
}

// Whether this point of the car is to be left out. `p` is where it is on the car with its doors shut.
bool not_here(vec3 p) {
	vec3 q = vec3(-door.x * p.x, p.yz);
	bool with_it = in_door(q);
	if (!with_it && all(greaterThan(q, door_well_from)) && all(lessThan(q, door_well_to))) {
		return true;
	}
	if (door.y < 0.5) {
		return with_it;
	}
	return !with_it || (door.y > 1.5 && (q.z > door_split) != (door.y > 2.5));
}
