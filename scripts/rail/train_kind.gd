class_name TrainKind
extends RefCounted
## The sizes of a train that the game has to know: how its cars are strung together, and where one sits, stands and gets in. A line runs with one of them (RailLine.kind).
## The numbers are those of the scripts in tools/blender (mp73.py, mp59.py, mf77.py, ma51.py): change both together. In a car's own axes: -z is its front, x its right.

const LAYOUTS := 7                        ## So many ways there are to fill a car with people, see `layout`.

enum { MOTOR, TRAILER, INNER }            ## The models of its cars: with a cab, without one, and with a nose but no cab behind it (only in the articulated train).

var name := ""
var wheels := Vector3.ZERO                ## Their radius, and how far the two axles of a bogie are from the middle of the car (m).
var bogie := 5.0                          ## From the middle of a car to the middle of its bogies.
var pitch := 14.79                        ## From the middle of a car to the next.
var long := 16.24                         ## What a train of a single car would measure over its couplings.
var strung := PackedFloat32Array()        ## Where the cars of an articulated train are, from its middle towards the front (m). Empty: all are `pitch` apart.
var nose := 8.12                          ## So far a car with a cab reaches,
var end := 7.18                           ## and the inside of an end without one,
var cab := 6.55                           ## and that of an end with one,
var hall := 0.0                           ## or with a nose but no cab behind it.
var skin := 1.21                          ## Half the width.
var doors: Array[float] = []              ## Their middles.
var door_half := 0.62
var door_way := 0.63                      ## So far a leaf slides,
var door_out := 0.0                       ## and before that so far out of the wall.
var panes: Array[float] = []              ## The middles of the benches, two and two face to face.
var bench := Rect2(0.235, -0.79, 0.95, 1.58)      ## How much room those on one side take, from there.
var lounge := Rect2()                     ## The sofa along the right wall at the rear end; there is one on the other side too, and at the front end if that has no cab. Empty: there are none.
var seats: Array[Transform3D] = []        ## The back of each seat, at the height of the floor; whoever sits there looks along -z. First those on the benches, then those of the rear lounge, then the front one.
var on_benches := 0                       ## So many of them are on the benches,
var in_motor := 0                         ## and so many are in a car with a cab.
var roar := 0.0                           ## So much louder than the others it rolls, and its gears whine twice that (dB).

static var _all := {}


static func of(title: String) -> TrainKind:
	if not _all.has(title):
		var k := TrainKind.new()
		k.name = title
		if title == "mf77":
			k._make_white()
		elif title == "ma51":
			k._make_articulated()
		else:
			k._make_old(title.begins_with("mp"))
		k._put_seats()
		_all[title] = k
	return _all[title]


## The MP 73, the MP 59, the MP 55 and, on wheels of steel, the MF 67.
func _make_old(tyres: bool) -> void:
	wheels = Vector3(0.50, 4.25, 5.75) if tyres else Vector3(0.43, 4.0, 6.0)
	doors = [-5.625, -1.875, 1.875, 5.625]
	panes = [-3.75, 0.0, 3.75]


## The MF 77.
func _make_white() -> void:
	wheels = Vector3(0.43, 3.80, 5.80)
	bogie = 4.80
	pitch = 15.48
	long = 15.52
	nose = 7.40
	end = 7.05
	cab = 5.88
	skin = 1.246
	doors = [-4.33, 0.0, 4.33]
	door_half = 0.76
	door_way = 0.79
	door_out = 0.035
	panes = [-2.165, 2.165]
	bench = Rect2(0.235, -0.83, 0.95, 1.66)
	lounge = Rect2(0.62, 5.62, 0.53, 1.50)


## The MA 51: twice three bodies, on bogies that two of them share. All have their doors at the same places, and the long ones a third pair of benches at the front.
func _make_articulated() -> void:
	wheels = Vector3(0.43, 3.85, 6.15)
	pitch = 10.0
	long = 16.62
	strung = [28.48, 18.48, 8.48, -8.48, -18.48, -28.48]
	nose = 8.31
	end = 4.72
	cab = 5.50
	hall = 7.60
	doors = [-3.35, 0.0, 3.35]
	panes = [-1.675, 1.675, -4.85]
	roar = 3.5          # "As loud as a Sprague", everybody says who rode in it: a guess.


const SIDE: Array[float] = [0.41, 0.83]   ## The two seats of a bench, from the middle of the car.
const REST := 0.70                        ## From the middle between two benches to their backs.


func _put_seats() -> void:
	for middle in panes:
		for way: float in [-1.0, 1.0]:
			for side: float in [-1.0, 1.0]:
				for x in SIDE:
					seats.append(Transform3D(Basis(Vector3.UP, 0.0 if way > 0.0 else PI), Vector3(x * side, 0.0, middle + way * REST)))
	on_benches = seats.size()
	if lounge.has_area():
		for way: float in [1.0, -1.0]:
			for side: float in [-1.0, 1.0]:
				for n: float in [-1.0, 0.0, 1.0]:
					seats.append(Transform3D(Basis(Vector3.UP, side * PI * 0.5), Vector3(side * 1.0, 0.0, way * (lounge.get_center().y - 0.04 + n * 0.44))))
			if way > 0.0:
				in_motor = seats.size()
	else:
		in_motor = seats.size()


## How many cars a train has that is so long (m).
func cars_in(metres: float) -> int:
	return strung.size() if strung.size() > 0 else 1 + roundi((metres - long) / pitch)


## From the middle of a train to the middle of one of its cars, towards its front (m).
func middle_of(car: int, cars: int) -> float:
	return strung[car] if strung.size() > 0 else (0.5 * (cars - 1) - car) * pitch


## Whether a car runs backwards: the last one, and each that ends an element.
func is_turned(car: int, cars: int) -> bool:
	return car % 3 == 2 if strung.size() > 0 else car == cars - 1


func model_of(car: int, cars: int) -> int:
	if car == 0 or car == cars - 1:
		return MOTOR
	return INNER if strung.size() > 0 and car % 3 != 1 else TRAILER


## How far the room of the passengers reaches towards the front of such a model.
func front_of(model: int) -> float:
	return cab if model == MOTOR else (hall if model == INNER else end)


## And how far the car itself does.
func nose_of(model: int) -> float:
	return end if model == TRAILER else nose


## Whether there are benches around one of `panes` in such a model.
func has_bench(model: int, pane: float) -> bool:
	return -pane < front_of(model)


func nearest_door(z: float) -> float:
	var best := doors[0]
	for d in doors:
		if absf(z - d) < absf(z - best):
			best = d
	return best


## The middle between the benches that are nearest.
func nearest_pane(z: float) -> float:
	var best := panes[0]
	for p in panes:
		if absf(z - p) < absf(z - best):
			best = p
	return best


## Whether a place lies between the sofas at an end.
func in_lounge(z: float) -> bool:
	return lounge.has_area() and absf(z) > lounge.position.y - 0.1


## Where one steps who gets up from a seat, or is about to sit down on it. `at`: where they sit.
func before(at: Vector3) -> Vector3:
	if in_lounge(at.z):
		return Vector3(signf(at.x) * 0.28, TrainRide.FLOOR, at.z)
	var middle := nearest_pane(at.z)
	return Vector3(signf(at.x) * 0.08, TrainRide.FLOOR, middle + (at.z - middle) * 0.5)


## The place in the aisle that they pass on their way from there to z, or back.
func aisle(at: Vector3, z: float) -> Vector3:
	if in_lounge(at.z):
		return Vector3(0.0, TrainRide.FLOOR, signf(at.z) * (lounge.position.y - 0.3))
	var middle := nearest_pane(at.z)
	return Vector3(0.0, TrainRide.FLOOR, middle + signf(z - middle) * 1.0)


## Which way one looks from a seat (rad).
func facing(at: Vector3) -> float:
	if in_lounge(at.z):
		return signf(at.x) * PI * 0.5
	return 0.0 if at.z > nearest_pane(at.z) else PI


## How a car is filled with people: 0 is the only way for the older trains. The white ones have lounges, but none beside the driver, and their last car can't share the people of the first by turning them round.
## Nor can the long cars of the articulated train, which have more benches in front than behind.
func layout(car: int, cars: int) -> int:
	if strung.size() > 0:
		return 5 if car % 3 == 1 else (6 if is_turned(car, cars) else 4)
	if not lounge.has_area():
		return 0
	return 1 if car == 0 else (3 if car == cars - 1 else 2)


## The last of its ways.
func last_layout() -> int:
	return 6 if strung.size() > 0 else (3 if lounge.has_area() else 0)


## Which kind a way belongs to, and on which side the doors open on such a car.
static func kind_of(way: int) -> TrainKind:
	return of("mp73" if way == 0 else ("mf77" if way < 4 else "ma51"))


static func side_of(way: int) -> float:
	return -1.0 if way == 3 or way == 6 else 1.0


## How many seats such a car has: the first ones of the list.
func seats_in(way: int) -> int:
	if way == 5:
		return seats.size() - 2 * 2 * SIDE.size()
	return in_motor if way % 2 == 1 else seats.size()


## Half its width and its length, for whatever must not look into it.
func box(model: int) -> AABB:
	var front := pitch * 0.5 if model == TRAILER else maxf(nose, pitch * 0.5)
	return AABB(Vector3(-skin, 0.3, -front), Vector3(2.0 * skin, 3.2, front + pitch * 0.5))
