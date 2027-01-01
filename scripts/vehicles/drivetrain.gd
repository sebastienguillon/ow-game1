class_name Drivetrain
extends RefCounted
## Engine speed and gears of a car, worked out from how the car moves.
##
## They exist for the sound, and for the short pause in the pull when the player's car changes gear
## (Vehicle reads `pull`). The physics knows only a force and a top speed, so any car can have a
## Drivetrain, also one on rails. Its numbers are in the presets of VehicleFactory.

const SHIFT_TIME := 0.24        ## The clutch is down this long (s).
const HOLD_GEAR := 0.7          ## Shortest time between two shifts (s).
const CRANK_TIME := 0.6         ## The starter runs this long (s).
const CATCH_TIME := 0.35        ## Whoever starts with some gas (`gas`) lifts the foot this long after the engine has caught (s).

var idle := 850.0               ## Engine speed when nothing is asked of it (rpm).
var redline := 6000.0
var tops := PackedFloat32Array()        ## Speed at the redline in each gear (m/s).
var gas := 0.0                  ## How much gas the driver gives while starting: the engine roars before it settles down.

var running := true
var rpm := 0.0
var gear := 1                   ## 1 is the lowest; 0 is reverse.
var effort := 0.0               ## How hard the engine works, 0..1.
var pull := 1.0                 ## Share of the engine's force that reaches the wheels.
var cranking := 0.0             ## Time left on the starter.
var shifted := 0                ## +1 on upshift, -1 on downshift during the current tick.
var _catching := 0.0            ## Time left with that gas.
var _shifting := 0.0
var _since_shift := 0.0


func _init(preset: Dictionary) -> void:
	idle = preset["idle"]
	redline = preset["redline"]
	tops = PackedFloat32Array(preset["gears"])
	gas = preset.get("gas", 0.0)
	rpm = idle


func start() -> void:
	running = true
	cranking = CRANK_TIME
	rpm = 0.0
	effort = 0.0


func stop() -> void:
	running = false
	cranking = 0.0


## The right gear at once, for a car that is already moving.
func settle(speed: float) -> void:
	gear = 1
	while gear < tops.size() and redline * speed / tops[gear - 1] > redline * 0.5:
		gear += 1
	rpm = maxf(redline * absf(speed) / tops[gear - 1], idle)
	_shifting = 0.0


## One tick. `throttle` 0..1; `airborne`: the wheels turn freely.
func step(delta: float, speed: float, throttle: float, backwards := false, airborne := false, wheelspin := 0.0) -> void:
	_since_shift += delta
	pull = 1.0
	shifted = 0
	if not running:
		effort = 0.0
		rpm = maxf(rpm - (idle * 2.2 + maxf(rpm - idle, 0.0) * 2.0) * delta, 0.0)      # the faster it turns, the more its friction brakes it
		return
	if cranking > 0.0:
		cranking -= delta
		if cranking <= 0.0:
			rpm = idle * 1.75       # it catches, then settles down
			_catching = CATCH_TIME if gas > 0.0 else 0.0
		return
	if _catching > 0.0:
		_catching -= delta
		throttle = maxf(throttle, gas)

	if backwards:
		gear = 0
	elif gear == 0:
		gear = 1
	var turning := redline * absf(speed) / tops[maxi(gear - 1, 0)]
	var wanted := throttle
	var target := turning
	var quick := 14.0
	if _shifting > 0.0:
		_shifting -= delta
		pull = 0.2
		wanted = 0.0
	elif airborne:
		target = lerpf(idle, redline * 0.97, throttle)
		quick = 5.0 if target > rpm else 2.5
	else:
		if gear <= 1:
			# The clutch slips until the car has caught up with the engine.
			target = maxf(turning, lerpf(idle, redline * 0.42, throttle))
			if target > turning:
				quick = 6.0         # only the crank and its flywheel, but they are heavy
		# Add driven tire slip (m/s) above the clutch floor, even at launch. Shift on road speed alone.
		if wheelspin > 0.0 and throttle > 0.0:
			target += redline * wheelspin / tops[maxi(gear - 1, 0)]
		_choose_gear(turning, throttle)
	if target < rpm and turning < idle:
		quick = 4.0                 # nothing but its own friction slows the engine
	target = clampf(target, idle, redline * 1.04)
	rpm += (target - rpm) * (1.0 - exp(-quick * delta))
	effort += (wanted - effort) * (1.0 - exp(-13.0 * delta))


## Changes up late when the driver is in a hurry, early otherwise.
func _choose_gear(turning: float, throttle: float) -> void:
	if gear == 0 or _since_shift < HOLD_GEAR:
		return
	var up := redline * lerpf(0.42, 0.97, throttle)
	if turning > up and gear < tops.size():
		_shift(gear + 1)
		return
	var low := redline * lerpf(0.24, 0.44, throttle)
	var to := gear
	var there := turning
	while to > 1 and there < low and there * tops[to - 1] / tops[to - 2] < up * 0.9:
		there *= tops[to - 1] / tops[to - 2]
		to -= 1
	if to != gear:
		_shift(to)


func _shift(to: int) -> void:
	shifted = 1 if to > gear else -1
	if to < gear:
		rpm = minf(rpm * 1.12, redline * 0.96)     # brief rev-match blip on downshift
	gear = to
	_shifting = SHIFT_TIME
	_since_shift = 0.0
