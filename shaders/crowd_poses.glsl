#[compute]
#version 450
// Bends the light copy of a person into all poses of its clips at once: the table that person_far.gdshader reads (see CrowdPoses).

layout(local_size_x = 64, local_size_y = 1, local_size_z = 1) in;

layout(set = 0, binding = 0, std430) restrict readonly buffer Points { float points[]; };        // x, y, z
layout(set = 0, binding = 1, std430) restrict readonly buffer Normals { float normals[]; };      // the same
layout(set = 0, binding = 2, std430) restrict readonly buffer Bones { int bones[]; };            // 4 per point
layout(set = 0, binding = 3, std430) restrict readonly buffer Weights { float weights[]; };      // the same
layout(set = 0, binding = 4, std430) restrict readonly buffer Matrices { float matrices[]; };    // 12 per bone, pose after pose: the columns
layout(set = 0, binding = 5, std430) restrict writeonly buffer Table { uint table[]; };          // RGBAH: a row of positions and one of normals per pose

layout(push_constant, std430) uniform Params {
	int count;      // points
	int poses;
	int binds;      // bones per pose
	int unused;
} p;

vec3 column(int at) {
	return vec3(matrices[at], matrices[at + 1], matrices[at + 2]);
}

void put(int at, vec3 v) {
	table[at * 2] = packHalf2x16(v.xy);
	table[at * 2 + 1] = packHalf2x16(vec2(v.z, 1.0));
}

void main() {
	int v = int(gl_GlobalInvocationID.x);
	int pose = int(gl_GlobalInvocationID.y);
	if (v >= p.count) {
		return;
	}
	vec3 point = vec3(points[v * 3], points[v * 3 + 1], points[v * 3 + 2]);
	vec3 normal = vec3(normals[v * 3], normals[v * 3 + 1], normals[v * 3 + 2]);
	vec3 to = vec3(0.0);
	vec3 up = vec3(0.0);
	float all = 0.0;
	for (int k = 0; k < 4; k++) {
		float w = weights[v * 4 + k];
		if (w > 0.0) {
			int at = (pose * p.binds + bones[v * 4 + k]) * 12;
			mat3 turn = mat3(column(at), column(at + 3), column(at + 6));
			to += w * (turn * point + column(at + 9));
			up += w * (turn * normal);
			all += w;
		}
	}
	put(pose * 2 * p.count + v, to / all);
	put((pose * 2 + 1) * p.count + v, normalize(up));
}
