# PROTOTYPE - NOT FOR PRODUCTION
class_name Ballistic
extends RefCounted
## A rifle bullet: gravity and drag along the speed against the air, so a cross wind carries it off.
## One object is one bullet in flight; the static functions are for turret, scope computer and bot.

const G := Vector3(0, -9.81, 0)
const STEP := 1.0 / 240.0
const ZERO := 100.0          ## the rifle is sighted in here

var p := Vector3.ZERO
var v := Vector3.ZERO
var v0 := 0.0
var k := 0.0                 ## drag per metre
var t := 0.0

## muzzle speed of a weapon from weapons.json / Loadout.stats
static func speed(w: Dictionary) -> float: return float(w.v0) * (0.98 if w.get("suppressed", false) else 1.0)

func _init(w: Dictionary, from := Vector3.ZERO, dir := Vector3.FORWARD) -> void:
	v0 = speed(w); k = w.k; p = from; v = dir * v0

func step(dt: float, wind: Vector3) -> void:
	var r := v - wind; var mid := v + (G - r * (k * r.length())) * dt * 0.5; r = mid - wind
	p += mid * dt; v += (G - r * (k * r.length())) * dt; t += dt

## turns a direction upwards by an angle (rad)
static func tilt(dir: Vector3, a: float) -> Vector3:
	var right := dir.cross(Vector3.UP); return dir if right.length() < 0.001 else dir.rotated(right.normalized(), a)

## without collisions: to the point `dist` metres (level) down the range. wind: Callable(pos) -> Vector3
static func fly(w: Dictionary, from: Vector3, dir: Vector3, wind: Callable, dist: float) -> Dictionary:
	var b := Ballistic.new(w, from, dir); var u := Vector3(dir.x, 0, dir.z).normalized(); var was := from; var along := 0.0; var t0 := 0.0
	while along < dist and b.t < 4.0:
		was = b.p; t0 = b.t; b.step(STEP, wind.call(b.p)); var next := (b.p - from).dot(u)
		if next >= dist: var f := (dist - along) / maxf(next - along, 0.0001); return {"at": was.lerp(b.p, f), "t": lerpf(t0, b.t, f), "v": b.v.length()}
		along = next
	return {"at": b.p, "t": b.t, "v": b.v.length()}

static var _zero := {}
## how far the barrel is tipped up so that the shot meets the cross at 100 m
static func zero(w: Dictionary) -> float:
	var key := Vector2(speed(w), w.k)
	if not _zero.has(key):
		var a := 0.0
		for i in 3: var r := fly(w, Vector3.ZERO, tilt(Vector3.FORWARD, a), func(_q): return Vector3.ZERO, ZERO); a -= r.at.y / ZERO
		_zero[key] = a
	return _zero[key]

## level shot from the zeroed rifle: drop (mil, below the cross), drift (mil, to the right), time (s).
## wind in the shooter's frame: x to the right, -z away from him
static func table(w: Dictionary, dist: float, wind := Vector3.ZERO) -> Dictionary:
	var r := fly(w, Vector3.ZERO, tilt(Vector3.FORWARD, zero(w)), func(_q): return wind, dist)
	return {"drop": -r.at.y / dist * 1000.0, "drift": r.at.x / dist * 1000.0, "t": r.t, "v": r.v}

## what it takes to hit `to`: launch direction, turret setting (mil) and how far right of it to aim (mil)
static func solve(w: Dictionary, from: Vector3, to: Vector3, wind: Callable) -> Dictionary:
	var line := to - from; var u := Vector3(line.x, 0, line.z); var dist := u.length(); var aim := line.normalized(); var t := 0.0
	for i in 4: var r := fly(w, from, aim, wind, dist); aim = (aim * line.length() - (r.at - to)).normalized(); t = r.t
	var pitch := atan2(aim.y, Vector2(aim.x, aim.z).length())
	return {"dir": aim, "t": t, "yaw": atan2(-aim.x, -aim.z), "pitch": pitch,
		"elev": (pitch - atan2(line.y, dist) - zero(w)) * 1000.0, "hold": angle_difference(atan2(-aim.x, -aim.z), atan2(-line.x, -line.z)) * 1000.0}
