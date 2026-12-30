extends SceneTree
## Diagnostic: finds building boxes whose walls overlap on the same plane (z-fighting).

func _initialize() -> void:
	var overlaps := 0
	var coplanar := 0
	var examples: Array[String] = []
	for bz in range(-City.half_blocks, City.half_blocks):
		for bx in range(-City.half_blocks, City.half_blocks):
			var list := City.block_buildings(Vector2i(bx, bz))
			for i in list.size():
				for j in range(i + 1, list.size()):
					var a: Dictionary = list[i]
					var b: Dictionary = list[j]
					var amin: Vector3 = a["min"]
					var amax: Vector3 = a["max"]
					var bmin: Vector3 = b["min"]
					var bmax: Vector3 = b["max"]
					var ox := minf(amax.x, bmax.x) - maxf(amin.x, bmin.x)
					var oy := minf(amax.y, bmax.y) - maxf(amin.y, bmin.y)
					var oz := minf(amax.z, bmax.z) - maxf(amin.z, bmin.z)
					if ox > 0.01 and oy > 0.01 and oz > 0.01:
						overlaps += 1
						if examples.size() < 8:
							examples.append("block %d,%d: %s..%s and %s..%s (zone %d)" % [bx, bz, amin, amax, bmin, bmax, City.block_zone(Vector2i(bx, bz))])
					# Shared wall planes with overlapping extents
					for axis in 3:
						var same := absf(amin[axis] - bmin[axis]) < 0.01 or absf(amax[axis] - bmax[axis]) < 0.01 \
							or absf(amin[axis] - bmax[axis]) < 0.01 or absf(amax[axis] - bmin[axis]) < 0.01
						if same and oy > 0.01 and ((axis == 0 and oz > 0.01) or (axis == 2 and ox > 0.01)):
							coplanar += 1
	print("volume overlaps: %d, coplanar wall overlaps: %d" % [overlaps, coplanar])
	for e in examples:
		print("  ", e)
	quit()
