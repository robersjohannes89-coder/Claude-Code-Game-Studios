# PROTOTYPE - NOT FOR PRODUCTION
class_name Sniper
extends Node
## A precision mission: get to a firing position unseen, recognise the right person, one shot, get out.

var g: Game
var spot := Vector3.ZERO
var spot_r := 4.0
var way_out := Vector3.ZERO
var car := Vector3.ZERO
var mark: Enemy
var reached := false
var killed := false
var seen := false            ## they knew before the target was down
var ever := false            ## they knew at any time
var chased := false          ## found on the way back
var out := false
var leaving := false
var depart := 480.0
var others := 0              ## anybody else who died
var rounds := 0              ## shots with the long rifle until the target was down
var guess := Vector3.ZERO    ## where they believe the shooter is
var _gone := -1.0
var _end := -1.0
var _hunt := 0.0
var _panic := false

func setup(gm: Game, m: Dictionary) -> void:
	g = gm; spot = Game.on_ground(Vector3(m.spot[0], 0, m.spot[1])); spot_r = m.spot[2]; way_out = Game.on_ground(Vector3(m.start[0], 0, m.start[1])); car = Game.on_ground(Vector3(m.car[0], 0, m.car[1])); depart = m.depart
	for e in g.enemies: if e.info.has("mark"): mark = e

static func flat(a: Vector3, b: Vector3) -> float: return Vector2(a.x - b.x, a.z - b.z).length()

# ---------- being seen ----------
## 0 = part of the landscape, 1 = in plain view; light, stance and grass
func exposure() -> float:
	var p := g.player; var S: Dictionary = Game.T.sniper; var l := GameAssets.light_at(p.position + Vector3(0, 0.7, 0)); var lum := clampf(l.dot(Vector3(0.3, 0.6, 0.1)) * (0.6 if GameAssets.gold else 1.3), 0.24, 1.0)
	if p.torch_on: lum = 1.3
	var k := "prone" if p.prone else ("crouch" if p.crouched else "stand"); var x: float = lum * float(S[k]) * (1.0 if p.moving() else 0.75) * (1.5 if p.sprinting else 1.0)
	if GameAssets.in_grass(p.position): x *= float(S["grass_" + k])
	return x

func sight(e: Enemy, dist: float, ang: float) -> float:
	var p := g.player; var x := exposure()
	if e.lamp and e.lamp.visible and ang < 17.0 and dist < 20.0: x *= 1.0 + 1.6 * (1.0 - dist / 20.0)
	if dist < 2.5: x = maxf(x * 3.0, 0.35)
	var r: float = x * clampf(1.6 - dist / 24.0, 0.0, 1.5) * (1.0 if ang < 30.0 else 0.5) * (0.6 if e.info.has("civ") or e.vip else 1.0) * float(Game.T.detect_rate) * [0.75, 1.0, 1.35][Game.foes]
	return r if r > 0.12 or p.torch_on else 0.0

# ---------- events ----------
var silent := true          ## his last shot could not be heard down there
func fired(quiet: bool) -> void:
	silent = quiet
	if not killed: rounds += 1
	guess = g.player.position

## a round that hits the ground beside somebody is noticed
func missed(at: Vector3) -> void:
	for e in g.enemies: if e.active() and e.position.distance_to(at) < 6.0: e.hear(at, 14.0 if silent else 30.0, not silent)

func on_down(e: Enemy) -> void:
	if e.info.has("civ"): g.hq("sn_civ"); g.finish(false, "Du hast einen Unbeteiligten getroffen."); return
	if e == mark:
		killed = true; _gone = -1.0; Sfx.ui("v/rep_mark", -3.0); g.voice_t = 4.0; g.sub("Zentrale, Zielperson ausgeschaltet."); guess = g.player.position
		get_tree().create_timer(2.7).timeout.connect(func(): if not g.over: g.hq("sn_kill"))
	else:
		others += 1
		if not g.alarm_on: Sfx.ui("v/rep_dead0", -4.0); g.voice_t = 3.0; g.sub("Zentrale, eine Wache ausgeschaltet.")
	# a silent hit: only who looks that way notices, goes to see, and calls out once he has found the body
	for o in g.enemies:
		var v := e.position - o.position
		if o != e and o.active() and v.length() < 16.0 and (not silent or o.fwd().angle_to(Vector3(v.x, 0, v.z)) < 0.9) and g.clear(o.eye(), e.position + Vector3(0, 0.7, 0)): o.hear(e.position, 17.0 if silent else 30.0, not silent)

func on_alarm() -> void:
	ever = true; _hunt = 1.0
	if guess == Vector3.ZERO: guess = g.player.position
	if not killed and not seen:
		seen = true; g.hq("sn_seen"); leaving = true
		if mark.active(): mark.go(car, 3.3)
	if not _panic:
		_panic = true
		for e in g.enemies: if e.info.has("civ") and e.active(): e.go(g.free_pos(e.position + Vector3(randf_range(-4, 4), 0, -3)), 3.0)

## men with lamps comb the ground around the place they suspect, never knowing it exactly
func _search() -> void:
	var l := g.enemies.filter(func(e): return e.st in [Enemy.S.IDLE, Enemy.S.SUSPECT] and not e.sees and not e.vip and not e.info.has("civ") and e.stun <= 0.0 and e.errand == Vector3.INF)
	l.sort_custom(func(a, b): return a.position.distance_to(guess) < b.position.distance_to(guess))
	for i in mini(3, l.size()):
		var e: Enemy = l[i]; var a := randf() * TAU; var at := g.free_pos(guess + Vector3(cos(a), 0, sin(a)) * randf_range(5.0, 15.0))
		e.st = Enemy.S.SUSPECT; e.last_seen = at; e.meter = maxf(e.meter, 0.36); e._heard_t = 14.0; e.dug = false; e.react = 0.0; e.wait_t = 0.0; e.goal = at; e._route_to(at)

func tick(dt: float) -> void:
	var p := g.player
	for e in g.enemies: if e.sees and e.st == Enemy.S.FIGHT: guess = p.position; chased = true
	if not reached and flat(p.position, spot) < spot_r:
		reached = true
		if not killed: Sfx.ui("v/rep_pos", -3.0); g.voice_t = 3.0; g.sub("Zentrale, Stellung erreicht."); get_tree().create_timer(2.2).timeout.connect(func(): if not g.over and not killed: g.hq("sn_pos"))
	if not killed and mark.active():
		if not leaving:
			depart -= dt
			if depart <= 0.0: leaving = true; g.hq("sn_car"); mark.go(car, 1.3)
		elif mark.arrived:
			if _gone < 0.0: _gone = 5.0
			_gone -= dt
			if _gone <= 0.0: g.hq("gone"); g.finish(false, "Die Zielperson ist entkommen."); return
	elif not killed and mark.done(): killed = true
	if g.alarm_on: _hunt -= dt; if _hunt <= 0.0: _hunt = 12.0; _search()
	if killed and _end < 0.0 and flat(p.position, way_out) < 5.0: out = true; _end = 2.6; g.hq("sn_done")
	if _end > 0.0: _end -= dt; if _end <= 0.0: g.finish(true, "")

# ---------- read-outs ----------
func aim_point() -> Array:
	if killed: return [way_out, "Abholung"]
	if not reached: return [spot, "Stellung"]
	return []
func goal_list() -> Array:
	var p := g.player.position
	return [["Stellung erreichen", "" if reached else "%d m" % flat(p, spot), reached, killed and not reached], ["Ziel ausschalten", "", killed, false], ["Zurückziehen", "%d m" % flat(p, way_out) if killed and not out else "", out, false]]

func score(p: Dictionary) -> void:
	p.arrests = 0; p.team = 0; p.report = 0; p.bad = 0; p.quiet = 0 if seen else (15 if chased else 25)
	p.shot = clampi(25 - 10 * (rounds - 1), 0, 25) if killed else 0; p.only = 0 if ever and others > 0 else 10
func brief(r: Dictionary) -> void: r.merge({"sniper": true, "rounds": rounds, "others": others, "seen": seen, "chased": chased, "reached": reached})
