extends RefCounted
## Counts what no driver in Paris should do: drive past a red light, or into another car.

const LATE := 1.0              ## Who enters so soon after amber (s) couldn't stop any more.

var entered := 0               ## So many times a car drove onto a junction with lights...
var at_red := 0                ## ...and so many of them at red.
var clashes := 0               ## So many pairs of cars have stood in each other.
var where := {}                ## Junction -> how often somebody drove onto it at red.
var pairs: Array[String] = []  ## The first of the pairs, and where.
var _last := {}                ## Driver -> the way through the junction that was counted last.
var _met := {}
var _began := false


## Call it in every tick.
func watch(traffic: ParisTraffic, tick: int) -> void:
	var r := traffic.roads
	for d: AIDriver in traffic.drivers:
		if d.pending.is_empty():
			continue
		var w := d.pending[0] as ParisDriver.Way
		if not w.entered or _last.get(d.id) == w.turn:
			continue
		_last[d.id] = w.turn
		if not _began:
			continue      # It was on the junction before anybody looked: the light it entered at may have changed since.
		var n := w.key.x
		# Between junctions without room to wait drivers heed only the first light, and who makes way for a siren goes on at red.
		if r.node_lights[n] != ParisRoads.LIGHTS or w.inner or w.back > 0.0 or d._in_its_way:
			continue
		entered += 1
		if r.light(n, r.arm_phase[w.arm_in], traffic.time) == ParisRoads.RED and r.light(n, r.arm_phase[w.arm_in], traffic.time - LATE) == ParisRoads.RED:
			at_red += 1
			where[n] = where.get(n, 0) + 1
	_began = true
	if tick % 10 == 0:
		_look_for_clashes(traffic)


func _look_for_clashes(traffic: ParisTraffic) -> void:
	var all := traffic.drivers
	for a in all.size():
		var u := all[a]
		for b in a:
			var v := all[b]
			var dx := u.pos.x - v.pos.x
			var dz := u.pos.z - v.pos.z
			if dx * dx + dz * dz > 36.0 or absf(u.pos.y - v.pos.y) > 2.0 or u.over > 0.0 or v.over > 0.0:
				continue
			var key := Vector2i(mini(u.id, v.id), maxi(u.id, v.id))
			if _met.has(key) or not TrafficManager._boxes_overlap(u.pos, u.fwd, u.half_length - 0.4, u.half_width - 0.3, v.pos, v.fwd, v.half_length - 0.4, v.half_width - 0.3):
				continue
			_met[key] = true
			clashes += 1
			if pairs.size() < 5:
				pairs.append("%s and %s at (%.0f, %.0f)" % [u.kind, v.kind, u.pos.x, u.pos.z])


func told() -> String:
	return "%d of %d drove past a red light, %d pairs of cars in each other" % [at_red, entered, clashes]
