extends RefCounted
## Do the animals of the zoo behave? Watches all of them for some minutes: nobody may leave its enclosure, stand in a wall or in somebody else, or be stuck. test_all.gd uses it, and so can a script of its own.

const TICK := 1.0 / 60.0


## `zoo`: a ZooAnimals that is loaded. Returns {"outside", "overlaps", "stuck": lists of what is wrong, "did": how the time went, "moved": how many walked at all}.
static func watch(zoo: ZooAnimals, minutes: float) -> Dictionary:
	zoo.set_physics_process(false)
	for k in zoo._kinds:
		k.seen = INF            # else those far away stand still
	var outside := {}
	var overlaps := {}
	var stuck := {}
	var did := {}
	var start := PackedVector2Array()
	var moved := {}
	var since := {}
	for a in zoo.animals:
		start.append(a.at)
	for i in int(minutes * 60.0 / TICK):
		zoo._physics_process(TICK)
		if i % 20 != 0:
			continue
		for a in zoo.animals:
			did[a.doing] = did.get(a.doing, 0) + 1
			if a.at.distance_to(start[a.number]) > 1.0:
				moved[a.number] = true
			if a.yard.room_at(a.at.x, a.at.y) < a.kind.wide * 0.8:
				outside["%s in %s" % [a.kind.name, a.yard.name]] = a.at
			var way := Vector2(-sin(a.yaw), -cos(a.yaw)) * (a.kind.long - a.kind.wide)
			for end: Vector2 in [a.at + way, a.at - way]:
				if a.yard.room_at(end.x, end.y) <= 0.0:
					outside["one end of %s in %s" % [a.kind.name, a.yard.name]] = outside.get("one end of %s in %s" % [a.kind.name, a.yard.name], 0) + 1
			if a.doing == ZooAnimals.GOING:
				since[a.number] = since.get(a.number, 0) + 1
				if since[a.number] * 20 * TICK > 70.0:
					stuck["%s in %s" % [a.kind.name, a.yard.name]] = a.at
			else:
				since.erase(a.number)
			for b in a.yard.animals:
				if b.number <= a.number or absf(a.deep - b.deep) > 0.4 or a.at.distance_to(b.at) > a.kind.long + b.kind.long:
					continue
				var other := Vector2(-sin(b.yaw), -cos(b.yaw)) * (b.kind.long - b.kind.wide)
				var q := Geometry2D.get_closest_points_between_segments(a.at - way, a.at + way, b.at - other, b.at + other)
				var gap := q[0].distance_to(q[1]) - a.kind.wide - b.kind.wide
				if gap < -0.1:
					var who := "%s and %s in %s" % [a.kind.name, b.kind.name, a.yard.name]
					overlaps[who] = minf(overlaps.get(who, 0.0), gap)
	return {"outside": outside, "overlaps": overlaps, "stuck": stuck, "did": did, "moved": moved.size()}


## Somebody climbs in beside a shy one: how much further away it is after `secs`, or INF if there is none of that kind.
static func scare(zoo: ZooAnimals, kind: String, secs := 6.0) -> float:
	for a in zoo.animals:
		if a.kind.name == kind and a.doing == ZooAnimals.IDLE and a.yard.room_at(a.at.x, a.at.y) > a.kind.long:
			var from := a.at + Vector2.from_angle(a.yaw) * (a.kind.long + 1.0)
			if a.yard.room_at(from.x, from.y) <= 0.0:
				continue
			zoo.focus = Vector3(from.x, a.yard.high_at(from.x, from.y), from.y)
			var before := a.at.distance_to(from)
			for i in int(secs / TICK):
				zoo._physics_process(TICK)
			return a.at.distance_to(from) - before
	return INF
