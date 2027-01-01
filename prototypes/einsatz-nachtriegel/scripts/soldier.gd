# PROTOTYPE - NOT FOR PRODUCTION
class_name Soldier
extends Enemy
## A soldier in the field: sees far, fights from cover, throws grenades, lays fire on a place. Two of them are special:
## the machine gunner stays at his gun and keeps heads down, the marksman sits up high and takes his time.

var role := ""               ## "", mg, scharf, gren, off
var sector := -1
var seat := {}               ## the machine gun he serves, see War.nests
var perch := Vector3.INF
var aim_k := 0.0             ## how far the marksman is with his aim, 1 = he fires
var grens := 0
var back := false            ## has been told to fall back
var _gren_cd := 6.0
var _dead_t := 0.0
var _bob := 0.0
var _acc := 0.0
var _every := 0
var _sweep := 0.0
var _target := Vector3.INF

func init_enemy(d: Dictionary) -> void:
	super(d); role = d.get("role", ""); sector = d.get("sector", -1); voice = Game.me.enemies.size() % 3; grens = int(cfg.get("gren", 0)); relapse = false; fake = false; runs = 0
	for m in meshes: m.set_instance_shader_parameter("dye", Vector3.ONE * randf_range(0.88, 1.1)) # a uniform is a uniform
	if d.has("perch"): perch = Vector3(d.perch[0], d.perch[1], d.perch[2]); position = perch; _home = perch
	if d.has("seat"): _sit(d.seat)
func _sit(n: Dictionary) -> void:
	seat = n; n.man = self; role = "mg"; position = n.pos; _home = position; yaw_want = n.yaw; rotation.y = n.yaw; cfg.mg = 1

func floor_y() -> float: return perch.y if perch != Vector3.INF else GameAssets.ground(position)
func _place(dt: float) -> void:
	var y := floor_y(); position.y = y if y > position.y or perch != Vector3.INF else move_toward(position.y, y, dt * 5.0)
	_skip += _every; var d := position.distance_to(Game.me.player.position); var n := 1 if d < 26.0 or Game.me.player.ads_k > 0.5 else (3 if d < 60.0 else 6)
	if _skip < n: return
	var k := dt * _skip / maxf(1.0, _every); _skip = 0; if visible: apply(k)

func _physics_process(dt: float) -> void:
	if st == S.DEAD: # lies still after a moment and costs nothing any more
		_dead_t += dt; position.y = floor_y(); if _dead_t < 2.5: apply(dt)
		else: process_mode = Node.PROCESS_MODE_DISABLED
		return
	_acc += dt; _every -= 1; if _every > 0: return # far away thirty or twenty thoughts a second are enough
	var far := position.distance_to(Game.me.player.position); _every = 1 if far < 40.0 else 2 if far < 85.0 else 3; dt = _acc; _acc = 0.0
	super(dt)
	if errand != Vector3.INF and arrived: errand = Vector3.INF; back = false; dug = true; tac = "stand"; st = S.SUSPECT; last_seen = Game.me.war.guess(20.0); react = 0.5; cover = Vector3.INF
	_gren_cd -= dt; _bob += dt

# ---------- eyes ----------
var _turn := 0
## there are many of them now: the officer, the one he fights with, the nearest, and the rest in turn
func _sense() -> float:
	sees = false; var best := 0.0; var was := foe; var g := Game.me; var l: Array = g.officers(); var P: Player = g.player; var near = null; var nd := 1e9
	for m in l: var d: float = m.position.distance_squared_to(position); if d < nd: nd = d; near = m
	_turn += 1; var some := [near, was if was.alive() else P, l[_turn % l.size()], l[(_turn + l.size() / 2) % l.size()]]; if P.alive(): some.append(P)
	var seen := {}
	for p in some:
		if seen.has(p) or not p.alive(): continue
		seen[p] = true; var r := _look_for(p); if p == was and st == S.FIGHT: r *= 1.6
		if r > best: best = r; foe = p
	sees = best > 0.0; return best

func _look_for(p: Node3D) -> float:
	var g := Game.me; if g.grace > 0.0: return 0.0
	var W: Dictionary = Game.T.war; var e := eye(); var tg: Vector3 = p.head(); var d := tg - e; var dist := d.length(); var see: float = W.see_scharf if role == "scharf" else W.see_mg if role == "mg" else W.see
	if dist > see: return 0.0
	var ang := rad_to_deg(fwd().angle_to(Vector3(d.x, 0, d.z)))
	if ang > (85.0 if st == S.FIGHT else 60.0) and dist > 2.0: return 0.0
	var x: float = g.war.exposure(p) * clampf(1.5 - dist / (see * 0.72), 0.12, 1.5) * (1.0 if ang < 35.0 else 0.5); if dist < 6.0: x = maxf(x * 2.5, 0.5)
	if st == S.FIGHT and p == foe and lost_t < 1.5: x *= 2.0
	if x < (0.13 if p is Player else 0.1): return 0.0
	if not g.props.clouds.is_empty() and dist > 1.6 and g.props.fog(e, tg) > 2.0: return 0.0
	if not g.clear(e, tg) and not g.clear(e, p.position + Vector3(0, 0.95 if tg.y - p.position.y > 1.2 else 0.3, 0)): return 0.0
	return x * float(Game.T.detect_rate) * [0.75, 1.0, 1.3][Game.foes]

func _notice() -> void:
	last_seen = foe.position; if weapon == null: give_up(); return
	_enter_fight(cfg.react * Game.D.react * (1.0 + position.distance_to(foe.position) * 0.008), last_seen)
func _unarmed() -> void: give_up()
func _flee() -> bool: return false
## only at close quarters does anybody put his hands up
func give_up() -> void:
	if weapon and position.distance_to(foe.position) > 22.0: tac = "cover"; tac_t = 1.0; return
	super()

## keeps watch from his cover, up for a while and down again
func _dig_in(dt: float) -> void:
	if role in ["mg", "scharf"]: speed = 0.0; pose = "aim"; yaw_want = _yaw_to(last_seen) if role == "scharf" else _arc(_yaw_to(last_seen)); return
	super(dt)
	if tac == "wait": pose = "aim" if fmod(_bob + _home.x, 6.0) < 3.6 and not pinned() else "low"

# ---------- fight ----------
func _fight(dt: float) -> void:
	match role:
		"mg": _mg(dt); return
		"scharf": _mark(dt); return
	if grens > 0 and _gren_cd <= 0.0 and lost_t > 1.2 and lost_t < 12.0 and tac in ["hide", "cover"] and not pinned():
		var d := Vector2(last_seen.x - position.x, last_seen.z - position.z).length()
		if d > 9.0 and d < 31.0 and Game.me.war.may_throw(): _throw(last_seen, d)
		else: _gren_cd = 1.5
	super(dt)

func _throw(at: Vector3, d: float) -> void:
	grens -= 1; _gren_cd = randf_range(14.0, 22.0); say("w_gren", 1, 5.0, true); flinch = 0.8
	var o := position + Vector3(0, 1.9, 0); var to := at + Vector3(randfn(0, 1.0), 0, randfn(0, 1.0)); var u := Vector3(to.x - o.x, 0, to.z - o.z).normalized(); var h := to.y - o.y
	var a := deg_to_rad(48.0); var L := maxf(4.0, d - 3.0); var v := sqrt(9.81 * L * L / (2.0 * cos(a) * cos(a) * maxf(1.0, L * tan(a) - h))) # it rolls on for a bit
	var b := Game.me.throw_bang(o, (u * cos(a) + Vector3.UP * sin(a)) * v, "granate", false, false); Game.me.war.track(b, float(Game.T.war.fuse))

func _senses(dt: float) -> void:
	if _think <= 0.0: _think = 0.12; _sense()
	pin = maxf(0.0, pin - dt * float(Game.T.ai.calm)); lost_t = 0.0 if sees else lost_t + dt
	if sees: last_seen = foe.position
	speed = 0.0

func _arc(y: float) -> float: return seat.yaw + clampf(angle_difference(seat.yaw, y), -seat.arc, seat.arc)
## long bursts; without a man in sight he works over the place where he saw one, or the ground they have to cross
func _mg(dt: float) -> void:
	_senses(dt)
	if seat.get("dead", false): role = ""; tac = "cover"; tac_t = 1.0; return
	if position.distance_to(seat.pos) > 0.5: pose = "ready"; tac_t = 0.6; if path.is_empty(): _route_to(seat.pos)
	if position.distance_to(seat.pos) > 0.5 and _walk(dt, cfg.speed * 1.3): return
	if reload_t > 0.0: reload_t -= dt; pose = "low"; if reload_t <= 0.0: ammo = int(cfg.mag); tac_t = 0.5
	if reload_t > 0.0: return
	if pin > 1.0: pose = "low"; shots_left = 0; tac_t = 0.4; return # needs more than the others to go down
	pose = "aim"
	if shots_left > 0: _burst(dt); return
	tac_t -= dt; if tac_t > 0.0: return
	if sees and absf(angle_difference(seat.yaw, _yaw_to(foe.position))) < seat.arc + 0.15: react -= 0.1 + dt; _target = Vector3.INF; if react > 0.0: return
	elif lost_t < 11.0 and lost_t > 0.0: _target = last_seen
	else: _target = Game.me.war.barrage(self)
	if not sees and _target == Vector3.INF: yaw_want = seat.yaw + sin(_bob * 0.4) * seat.arc * 0.5; return
	if not sees and randf() < 0.35: say("w_supp", 2, 5.0)
	shots_left = randi_range(8, 15); _sweep = randf() * TAU; fire_t = 0.0
func _burst(dt: float) -> void:
	_sweep += dt * 2.6; var at := foe.position + Vector3(0, 1.0 if not foe.crouched else 0.7, 0) if sees and _target == Vector3.INF else (_target if _target != Vector3.INF else last_seen) + Vector3(0, 0.75, 0); var d := at - eye(); var flat := Vector2(d.x, d.z).length()
	yaw_want = _arc(atan2(-d.x, -d.z) + sin(_sweep) * (0.012 if sees else 2.4 / maxf(12.0, flat))); aim_pitch = clampf((d.y - 0.25) / maxf(1.0, flat), -0.5, 0.4)
	fire_t -= dt; if fire_t > 0.0 or absf(angle_difference(rotation.y, yaw_want)) > 0.12: return
	fire_t = cfg.rate; shots_left -= 1; ammo -= 1; rounds += 1; flinch = 0.25; var m := muzzle_pos(); var o := eye() + fwd() * 0.55
	if ammo % 2 == 0: Sfx.shot("mgn", m, 5.0, randf_range(0.97, 1.03), Game.me.muffled(position)) # two rounds in one recording
	Game.me.muzzle_flash(m); Game.me.alarm()
	var sp: float = cfg.spread * Game.D.spread * (1.0 if sees else 1.3); var dir := Vector3(-sin(yaw_want), d.y / maxf(1.0, flat), -cos(yaw_want)).normalized(); dir = (dir + Vector3(randfn(0, sp), randfn(0, sp * 0.6), randfn(0, sp)) * 0.7).normalized()
	if ammo % 4 == 0: Game.me.war.tracer(o, dir)
	Game.me.bullet(o, dir, self)
	if shots_left <= 0: tac_t = randf_range(0.7, 1.7); pin = maxf(0.0, pin - 0.1)
	if ammo <= 0: reload_t = 5.5; shots_left = 0; say("w_reload", 1, 5.0, true)

## the marksman: his glass flashes while he aims. Break the line or go flat, or he hits
func _mark(dt: float) -> void:
	_senses(dt); fire_t -= dt; tac_t -= dt
	if pinned(): pose = "low"; aim_k = 0.0; tac_t = randf_range(3.0, 6.0); return
	if tac_t > 0.0: pose = "low"; aim_k = 0.0; return
	pose = "aim"; yaw_want = _yaw_to(last_seen); var d: Vector3 = last_seen + Vector3(0, 1.2, 0) - eye(); aim_pitch = clampf(d.y / maxf(1.0, Vector2(d.x, d.z).length()), -0.8, 0.4)
	if not sees or fire_t > 0.0: aim_k = maxf(0.0, aim_k - dt * 0.7); return
	var dist := position.distance_to(foe.position); var need: float = lerpf(2.4, 4.4, clampf(dist / 170.0, 0, 1)) * Game.D.react
	aim_k += dt / need * (0.45 if foe.moving() else 1.0) * (0.7 if foe.crouched else 1.0)
	if aim_k < 1.0: return
	aim_k = 0.0; fire_t = cfg.gap; rounds += 1; flinch = 0.6; var m := muzzle_pos(); Sfx.shot("sr", m, 5.0, randf_range(0.97, 1.03), Game.me.muffled(position)); Game.me.muzzle_flash(m); Game.me.alarm()
	var o := eye() + fwd() * 0.3; var tgt := foe.position + Vector3(0, 1.15 if not foe.crouched else 0.75, 0); var sp: float = cfg.spread * Game.D.spread * (3.5 if foe.moving() else 1.0); var dir := (tgt - o).normalized()
	if rounds == 1: tgt += dir.cross(Vector3.UP).normalized() * (1.1 if randf() < 0.5 else -1.1); dir = (tgt - o).normalized() # the first one goes past: a crack, a warning
	Game.me.war.tracer(o, dir); Game.me.bullet(o, (dir + Vector3(randfn(0, sp), randfn(0, sp), randfn(0, sp))).normalized(), self)
	if randf() < 0.4: tac_t = randf_range(2.0, 4.5)

func near_miss(dist: float) -> void:
	super(dist)
	if st == S.SUSPECT and errand == Vector3.INF: last_seen = Game.me.war.guess(8.0)
## knows it is coming: down, and hope
func incoming() -> void:
	if not active(): return
	pin = maxf(pin, 1.3); if randf() < 0.3: say("w_art", 1, 5.0, true)
	if role == "" and tac != "flank" and st == S.FIGHT: tac = "cover"; tac_t = 1.5; _cover_cd = 0.0
