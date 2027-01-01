# PROTOTYPE - NOT FOR PRODUCTION
class_name Mate
extends Person
## A colleague from the unit. Stays with the officer, covers, calls out, cuffs. Fires only at somebody who is fighting.

var idx := 0
var call_name := ""
var hp := 100.0
var armor := 3
var crouched := false
var ads := true
var torch_on := false
var thr: Enemy = null        ## whom he is covering
var thr_t := 0.0             ## how long already
var job: Enemy = null        ## whom he goes to cuff
var job_t := 0.0
var work_t := 0.0            ## the same for guns, hostages and bodies
var quiet := false           ## a silencer sits on his rifle
var task := {}               ## a hostage to secure or a body to look at: {k, o, pos, kind}
var pick := {}               ## the weapon he goes to secure
var darts := 2
var goal := Vector3.INF
var face := 0.0              ## where to look when nothing happens
var vel := Vector3.ZERO
var _path: PackedVector3Array = []
var _pi := 0
var _re := 0.0
var _pgoal := Vector3.INF
var _think := 0.0
var _burst := 0
var _fire := 0.0
var _duck := 0.0
var _step := 0.0
var _yaw := 0.0
var _seen := {}

func init_mate(i: int, p: Vector3, yaw: float) -> void:
	idx = i; call_name = ["Berg", "Wolf", "Kern"][i]; var c: Dictionary = Game.T.mates; hp = c.hp; armor = int(c.armor); darts = int(c.darts)
	quiet = Loadout.kit.muzzle == "supp" and not Loadout.war; setup("kamerad" if Loadout.war else "officer"); gun_kind = "mg" if Loadout.war and i == 2 else "rifle"; mag = full()
	if gun_kind == "mg": var mw2 := GameAssets.gun("mg"); GameAssets.dress(mw2); arm(mw2, false, Vector3(0, 0.03, TIPS.mg))
	else: arm(Loadout.issue(quiet), false, _tip())
	scale = Vector3.ONE * [1.02, 0.97, 1.0][i]; position = Game.on_ground(p); _yaw = yaw; face = yaw; rotation.y = yaw; _think = i * 0.05

func _tip() -> Vector3: return Vector3(0, 0.027, -0.72 if quiet else -0.56)
## screws the silencer on; it stays on afterwards
func silence() -> void:
	if quiet or not alive() or gun_kind == "mg": return
	quiet = true; var w := Loadout.issue(true); Sfx.at("gun_safe", position + Vector3.UP, -10.0); _fire = maxf(_fire, 1.2)
	if _gun.is_empty(): weapon.queue_free(); arm(w, false, _tip()); GameAssets.set_probe(w, _lp)
	else: _gun[0].queue_free(); w.visible = false; skel.add_child(w); GameAssets.set_probe(w, _lp); _gun = [w, _tip()]

var _gun: Array = []         ## [node, muzzle] while the taser is in his hands
## changes what he holds; the rifle hangs out of sight meanwhile
func hold_taser(on: bool) -> void:
	if on == not _gun.is_empty() or on and darts <= 0 or not alive(): return
	if on: _gun = [weapon, muzzle]; weapon.visible = false; arm(Loadout.build("taser"), true, Vector3(0, 0.03, -0.16)); GameAssets.set_probe(weapon, _lp)
	else: weapon.queue_free(); weapon = _gun[0]; muzzle = _gun[1]; pistol = false; weapon.visible = true; _gun = []
	Sfx.at("gun_safe", position + Vector3.UP, -8.0)

func mask_up() -> void: wear("gasmask")
func alive() -> bool: return hp > 0.0
func head() -> Vector3: return position + Vector3(0, 1.1 if pose == "low" else 1.6, 0)
func aim_dir() -> Vector3: return Vector3(-sin(rotation.y), 0, -cos(rotation.y)) if thr == null else (thr.bone("chest") - head()).normalized()
func moving() -> bool: return vel.length() > 1.0
func laser() -> bool: return false

func say(n: String, variants := 1, txt := "", db := 0.0) -> void:
	if Game.me.team.say_t > 0.0 and txt == "": return
	Game.me.team.say_t = 1.6; var i := str(randi() % variants) if variants > 1 else ""
	Sfx.at("v/mate%d_%s%s" % [idx, n, i], head(), db - (9.0 if Game.me.team.hush() else 0.0), 1.0, Game.me.muffled(position))
	if txt != "": Game.me.sub(call_name + ": " + txt)

## one of the suspects (or the officer by mistake) has hit him
func shot_at(_dir: Vector3, mul := 1.0, by_player := false) -> void:
	if not alive() or Game.me.over: return
	flinch = 1.0; var c: Dictionary = Game.T.mates
	if by_player: Game.me.friendly += 1; say("ff", 1, "Nicht schießen! Ich bin's!", 2.0)
	if armor > 0 and randf() < c.torso_share: armor -= 1; Sfx.at("armor", position + Vector3.UP, 0.0)
	else: hp -= c.hit_damage * mul; Sfx.at("flesh", position + Vector3.UP, 0.0); if alive() and not by_player: say("hit", 1, "Ich bin getroffen!", 2.0)
	_duck = 1.2
	if hp <= 0.0: _fall()

## a pressure wave, k 0..1
func blast_hit(k: float) -> void:
	if not alive(): return
	armor = maxi(0, armor - 1); hp -= k * 130.0; flinch = 1.0; _duck = 2.0; if hp > 0.0: say("hit", 1, "Ich bin getroffen!", 2.0); return
	_fall()

## In the field most who are hit lie there wounded, and a medic has time to get to them. Elsewhere it is over
var bleed := 0.0             ## seconds he still has, lying there
var tended := false          ## somebody is looking after him
var gun_kind := "rifle"
var think_gap := 0.12
func _fall() -> void:
	hold_taser(false); hp = 0.0; speed = 0.0; vel = Vector3.ZERO; job = null; thr = null; var w := Game.me.war; Sfx.at("fall", position, -2.0)
	if w and randf() < float(Game.T.war.wounded): bleed = float(Game.T.war.bleed); pose = "hurt"; w.men.lost(self)
	else: _die()
	if not self is Ally: Game.me.team.lost(self)
func _die() -> void: bleed = 0.0; tended = false; pose = "dead"; drop_weapon(Game.me); if Game.me.war: Game.me.war.men.gone(self)

func hit_by(o: Vector3, d: Vector3) -> float: ## distance along a shot, or INF
	if not alive(): return INF
	if Game.me.war: # a bullet that goes past keeps his head down
		var r := position + Vector3(0, 1.2, 0) - o; var al := r.dot(d); if al > 0.0 and (r - d * al).length() < 1.6 and randf() < 0.3: _duck = maxf(_duck, 0.9)
	for q in [[bone("hips"), bone("neck"), 0.2], [head_pos(), head_pos() + Vector3(0, 0.03, 0), 0.13]]:
		var cp := Geometry3D.get_closest_points_between_segments(o, o + d * (60.0 if Game.me.war == null else 200.0), q[0], q[1])
		if cp[0].distance_to(cp[1]) < q[2]: return (cp[0] - o).dot(d)
	return INF

func _physics_process(dt: float) -> void:
	if Game.me == null: return
	if Game.me.war: var y := GameAssets.ground(position); position.y = y if y > position.y else move_toward(position.y, y, dt * 4.5)
	if not alive() or Game.me.over:
		speed = 0.0
		if bleed > 0.0 and not tended and not Game.me.over: bleed -= dt; if bleed <= 0.0: _die()
		if visible: apply(dt)
	else:
		_think -= dt; _fire -= dt; _duck -= dt
		if _think <= 0.0: _think = think_gap; _scan()
		_act(dt)
		rotation.y = lerp_angle(rotation.y, _yaw, 1.0 - exp(-dt * 8.0))
		if visible: apply(dt)
		if speed > 0.1:
			_step -= dt * speed
			if _step <= 0.0:
				_step = 0.75; var fl := Game.me.floor_at(position); Sfx.at("step_%s%d" % [fl, randi() % 4], position, -11.0, 1.0, Game.me.muffled(position))
				Game.me.noise(position, (1.6 if speed < 2.4 or Game.me.player.crouched else 3.2) * (float(Game.T.mates.quiet_noise) if Game.me.team.quiet else 1.0))

# ---------- eyes ----------
func _scan() -> void:
	var best: Enemy = null; var bs := 0.0
	for e in Game.me.enemies:
		if e.done(): continue
		var v := e.position - position; var d := v.length()
		if e.asleep or d > (17.0 if Game.me.war == null else float(Game.T.war.mate_see)) or (d > 4.0 and absf(angle_difference(rotation.y, atan2(-v.x, -v.z))) > 1.25 and e != thr): continue
		var s := {Enemy.S.FIGHT: 60.0, Enemy.S.HOLD: 40.0, Enemy.S.SUSPECT: 25.0, Enemy.S.IDLE: 22.0, Enemy.S.GIVEUP: 8.0}[e.st] as float - d + (3.0 if e == thr else 0.0)
		if s > bs and Game.me.clear(head(), e.eye()) and (Game.me.props.clouds.is_empty() or Game.me.props.fog(head(), e.eye()) < 2.4): best = e; bs = s
	var tg := Game.me.team.target; if tg and not tg.done() and (Game.me.clear(head(), tg.eye()) or Game.me.clear(head(), tg.bone("chest"))): best = tg
	if best != thr: thr = best; thr_t = 0.0; _burst = 0; _fire = maxf(_fire, randf_range(0.35, 0.7))
	if thr: thr_t += think_gap; Game.me.team.spotted(self, thr); if Game.me.war: Game.me.war.men.seen(thr)

## the chest if it can be seen from there, else the face
func aim_point(e: Enemy, from: Vector3) -> Vector3:
	var c := e.bone("chest"); return c if Game.me.clear(from, c) else e.eye()

## nobody of ours and no hostage near the line of fire
func _safe(o: Vector3, to: Vector3, more := 0.0) -> bool: ## more: spare room, for picking a place
	for x in Game.me.hostages: # more room, and also behind him
		if not x.dead: var h := Vector2(x.node.position.x, x.node.position.z); var s := Vector2(o.x, o.z); var u := (Vector2(to.x, to.z) - s).normalized(); if h.distance_to(Geometry2D.get_closest_point_to_segment(h, s, s + u * 16.0)) < 0.75 + more and Game.me.clear(o, x.node.position + Vector3.UP): return false
	if Game.me.war and o.distance_to(to) > 25.0: more += 0.15
	var l: Array = [Game.me.player.position]
	for m in Game.me.friends(): if m != self and m.alive(): l.append(m.position)
	for e in Game.me.enemies: if e != thr and e.st in [Enemy.S.GIVEUP, Enemy.S.CUFFED]: l.append(e.position)
	var a := Vector2(o.x, o.z); var b := Vector2(to.x, to.z)
	for p in l:
		var q := Vector2(p.x, p.z); if q.distance_to(Geometry2D.get_closest_point_to_segment(q, a, b + (b - a).normalized() * 0.6)) < 0.45 + more: return false
	return true

func _act(dt: float) -> void:
	var g := Game.me; var team := g.team; var p := g.player
	crouched = false; ads = thr != null
	if g.war: _field(dt); return
	# 1. somebody is fighting, or the order was to shoot him: stand, aim, answer in short bursts
	var told := thr != null and thr == team.target
	if told and team.place(self).distance_to(position) > 0.22: _go(dt, team.place(self), 2.4); return
	if thr and (told or thr.st == Enemy.S.FIGHT) and not thr.done():
		_stay(dt); _yaw = _to(thr.position); var d := thr.position.distance_to(position)
		var c := aim_point(thr, head())
		aim_pitch = clampf((c.y - head().y + 0.15) / maxf(0.6, d), -0.7, 0.6)
		pose = "low" if _duck > 0.0 and _burst <= 0 else "aim"; crouched = pose == "low"
		if told:
			hold_taser(false)
			if absf(angle_difference(rotation.y, _yaw)) < 0.12 and _fire <= 0.0 and thr_t > 0.4:
				if not _safe(head(), c): _fire = 0.15; return
				if _burst <= 0: _burst = 2
				_burst -= 1; _fire = 0.14 if _burst > 0 else randf_range(0.45, 0.8); _duck = 0.0; _shoot(c)
			return
		if thr.stun > 0.0: _work(dt); return
		if team.less and d < 7.0 and darts > 0 and thr_t > 0.25: # the order was: taser
			if _fire <= 0.0 and _safe(head(), c): _tase()
			return
		if d < 6.0 and darts > 0 and (thr.vip or thr_t < 0.5 and randf() < 0.01) and _fire <= 0.0 and _safe(head(), c): _tase(); return
		if thr.vip: team.shout(self, thr); return # is needed alive
		if team.less and thr_t < float(Game.T.mates.wait) + 1.3: return # too far for it: only then the gun
		hold_taser(false)
		if thr_t > float(Game.T.mates.wait) and _fire <= 0.0 and pose == "aim" and g.clear(head(), c):
			if not _safe(head(), c): _fire = 0.15; return
			if _burst <= 0: _burst = 2
			_burst -= 1; _fire = 0.13 if _burst > 0 else randf_range(0.9, 1.6); _shoot(c)
			if _burst <= 0 and randf() < 0.45: _duck = 0.8
		return
	# 2. undecided: hold him at gunpoint and talk, the taser before the gun
	if thr and thr.st == Enemy.S.HOLD:
		_stay(dt); pose = "aim"; _yaw = _to(thr.position); team.shout(self, thr)
		if thr_t > (1.0 if team.less or team.quiet else 3.2) and thr.position.distance_to(position) < (7.0 if team.less or team.quiet else 5.5) and darts > 0 and _fire <= 0.0 and _safe(head(), thr.bone("chest")) and team.may_tase(thr): _tase()
		return
	# 3. knows nothing yet: only watch him, unless we are going in
	if thr and thr.st in [Enemy.S.IDLE, Enemy.S.SUSPECT] and thr.stun <= 0.0:
		if (team.phase == "enter" or g.alarm_on) and not team.hush(): team.shout(self, thr)
		if thr.position.distance_to(position) < 7.0: _stay(dt); pose = "aim"; _yaw = _to(thr.position); return
	_work(dt)

## in the field: from cover to cover beside the officer. Nobody opens fire before the first shot, unless they are found
func _field(dt: float) -> void:
	var g := Game.me; var team := g.team; var told := thr != null and thr == team.target; goal = team.place(self); var d := Vector2(goal.x - position.x, goal.z - position.z).length()
	var far := g.player.position.distance_to(position) > 26.0
	if d > (0.35 if team.posted else 1.2) and (speed > 0.1 or d > 1.0) and (not told or d > 6.0) and (_duck <= 0.0 or far): _go(dt, goal, clampf(team.pace_for(self, d) * (1.25 if g.alarm_on else 1.0), 2.0, 5.6)); return
	if tended: _stay(dt); pose = "low"; crouched = true; return
	_engage(dt)

## stands or crouches where he is: fires at whom he sees, else on places that have to be kept down, else he watches
var mag := 30
var _aim_s := Vector3.INF    ## the place under fire
var _look_s := 0.0
func full() -> int: return 100 if gun_kind == "mg" else 30
func _engage(dt: float) -> void:
	var g := Game.me; var team := g.team; var told := thr != null and thr == team.target; _stay(dt); _look_s -= dt
	if mag <= 0: # his own pause is the moment for the others
		mag = -1; _fire = 5.0 if gun_kind == "mg" else 2.8; if randf() < 0.3: g.war.men.talk(self, "mate%d_load0" % idx, "")
	if mag < 0: pose = "low"; crouched = true; if _fire <= 0.0: mag = full()
	if mag < 0: return
	var open_fire := thr != null and not thr.done() and thr.st != Enemy.S.GIVEUP and (told or thr.st == Enemy.S.FIGHT or g.alarm_on or thr.position.distance_to(position) < 9.0)
	if not open_fire:
		if _look_s <= 0.0 and _burst <= 0: _look_s = 0.7 + idx * 0.1; _aim_s = g.war.men.fire_at(self)
		if _aim_s != Vector3.INF: _keep_down(); return
		_yaw = _to(thr.position) if thr else lerp_angle(face, face + sin(g.time * 0.6 + idx * 2.0) * 0.35, 1.0); aim_pitch = 0.0
		pose = "low" if g.player.crouched or team.posted and g.war.known_t < 12.0 or self is Ally and g.alarm_on else "ready"; crouched = pose == "low"; return
	_aim_s = Vector3.INF; _yaw = _to(thr.position); var c := aim_point(thr, position + Vector3(0, 1.6, 0)); var dist := thr.position.distance_to(position); aim_pitch = clampf((c.y - position.y - 1.45) / maxf(0.6, dist), -0.7, 0.6)
	pose = "low" if _duck > 0.0 and _burst <= 0 else "aim"; crouched = pose == "low"
	if pose == "low" or _fire > 0.0 or thr_t < 0.6 or absf(angle_difference(rotation.y, _yaw)) > 0.12 or not g.clear(head(), c): return
	if not _safe(head(), c): _fire = 0.2; return
	if _burst <= 0: _burst = 7 if gun_kind == "mg" else 3 if dist < 40.0 else 2; if randf() < 0.08: say("suppr0", 1, "" if self is Ally else "Ich gebe Feuerschutz!")
	_burst -= 1; _fire = 0.12 if _burst > 0 else randf_range(0.8, 1.7); _shoot(c)
	if _burst <= 0 and randf() < 0.5: _duck = randf_range(0.7, 1.6)
## longer bursts on a place, so that nobody there lifts his head
func _keep_down() -> void:
	var g := Game.me; _yaw = _to(_aim_s); var at := _aim_s + Vector3(0, 0.9, 0); aim_pitch = clampf((at.y - position.y - 1.45) / maxf(0.6, at.distance_to(position)), -0.7, 0.6)
	pose = "low" if _duck > 0.0 and _burst <= 0 else "aim"; crouched = pose == "low"; if pose == "low" or _fire > 0.0 or absf(angle_difference(rotation.y, _yaw)) > 0.12: return
	if _burst <= 0:
		if not _safe(head(), at, 0.3): _fire = 0.6; _look_s = 0.0; return
		_burst = randi_range(9, 15) if gun_kind == "mg" else randi_range(3, 5); if randf() < 0.1: g.war.men.talk(self, "mate%d_supp%d" % [idx, randi() % 2], "" if self is Ally else "Sperrfeuer! Ich halte sie unten!")
	_burst -= 1; _fire = (0.09 if gun_kind == "mg" else 0.13) if _burst > 0 else randf_range(0.5, 1.1) if gun_kind == "mg" else randf_range(0.9, 1.9)
	_shoot(at + Vector3(randfn(0, 0.5), randfn(0, 0.18), randfn(0, 0.5))); if _burst <= 0 and randf() < 0.35: _duck = randf_range(0.6, 1.3)
## nobody of them has a free line to him here
func _safe_here() -> bool: var g := Game.me; var th: Vector3 = g.war.men.nearest_mark(position, 80.0); return th == Vector3.INF or not g.clear(th + Vector3(0, 1.5, 0), position + Vector3(0, 0.6, 0))

func _work(dt: float) -> void:
	var team := Game.me.team; if team.less and _gun.is_empty() and darts > 0 and thr == null: hold_taser(true)
	elif not _gun.is_empty() and (darts <= 0 or not team.less): hold_taser(false)
	if job and (job.done() or not (job.st == Enemy.S.GIVEUP or job.stun > 0.6)): job = null
	if job == null: job = team.next_cuff(self); job_t = 0.0
	if job:
		if job.position.distance_to(position) < 0.95:
			_stay(dt); _yaw = _to(job.position); pose = "low"; job_t += dt / 1.5
			if job_t >= 1.0: job.cuff(); job = null; say("cuffed", 1, "Er ist gefesselt.")
		else: _go(dt, job.position, 2.6)
		return
	if not pick.is_empty() and (pick.safe or not Game.me.props.guns.any(func(q): return is_same(q, pick))): pick = {}
	if pick.is_empty() and thr == null and Engine.get_physics_frames() % 15 == idx: pick = team.next_gun(self); work_t = work_t if pick.is_empty() else 0.0
	if not pick.is_empty():
		if Vector2(pick.pos.x - position.x, pick.pos.z - position.z).length() < 0.95:
			_stay(dt); _yaw = _to(pick.pos); pose = "low"; work_t += dt
			if work_t >= 0.9: Game.me.props.secure(pick); pick = {}; Game.me.voice_t = maxf(Game.me.voice_t, 1.2); say("gun", 1, "Waffe gesichert.")
		else: _go(dt, pick.pos, 2.3); work_t -= dt * 0.1; if work_t < -0.8: pick = {}
		return
	if not task.is_empty() and not team.open_task(task): task = {}
	if task.is_empty() and thr == null and Engine.get_physics_frames() % 15 == (idx + 7) % 15: task = team.next_task(self); work_t = 0.0
	if not task.is_empty():
		var v := Vector2(task.pos.x - position.x, task.pos.z - position.z).length(); var c: Dictionary = Game.T.mates; var free: bool = task.k == "free"
		if v < (1.2 if free else 1.5) + (0.4 if work_t > 0.0 else 0.0): # once there, small steps aside do not count
			_stay(dt); _yaw = _to(task.pos); pose = "low" if v > 0.3 else "ready"; work_t = maxf(work_t, 0.0) + dt
			if free and work_t >= float(c.free_time): Game.me.free_hostage(task.o); task = {}; say("host", 1, "Die Geisel ist gesichert.")
			elif not free and work_t >= float(c.check_time) and Game.me.voice_t <= 0.0 and team.say_t <= 0.0: var t := task; task = {}; Game.me.report(t.o, t.kind, self)
		else: _go(dt, task.pos, 2.3); work_t -= dt * 0.1; if work_t < -1.2: team.skip(self, task.o); task = {}
		return
	goal = team.place(self)
	var d := Vector2(goal.x - position.x, goal.z - position.z).length(); var near := 0.3 if team.phase != "" or team.posted else 0.55
	if goal != Vector3.INF and d > near and (speed > 0.1 or d > near + 0.35): _go(dt, goal, team.pace_for(self, d))
	else:
		_stay(dt); _yaw = lerp_angle(face, face + sin(Game.me.time * 0.6 + idx * 2.0) * 0.35, 1.0)
		pose = "aim" if thr or team.phase in ["stack", "watch", "ready"] else ("low" if Game.me.player.crouched else "ready"); aim_pitch = 0.0; crouched = pose == "low"
		if thr and thr.st == Enemy.S.GIVEUP: _yaw = _to(thr.position)

func _to(p: Vector3) -> float: return atan2(-(p.x - position.x), -(p.z - position.z))

# ---------- legs ----------
func _stay(dt: float) -> void: speed = 0.0; vel = Vector3.ZERO; look_yaw = move_toward(look_yaw, 0.0, dt); _apart(dt)

func _go(dt: float, to: Vector3, v: float) -> void:
	_re -= dt
	if _pgoal == Vector3.INF or _re <= 0.0 or _pgoal.distance_to(to) > 0.6: _re = 0.7; _pgoal = to; _path = Game.me.find_path(position, to, true); _pi = 1 if _path.size() > 1 else 0
	while _pi < _path.size() and Vector2(_path[_pi].x - position.x, _path[_pi].z - position.z).length() < 0.2: _pi += 1
	if _pi >= _path.size(): _stay(dt); return
	var t := _path[_pi]; var w := Vector3(t.x - position.x, 0, t.z - position.z).normalized()
	var dr := Game.me.door_near(position + w * 0.55, 0.7)
	if dr and dr == Game.me.team._door and Game.me.team.phase in ["flank", "ready"]: dr = null # that one stays shut for now
	if dr and not dr.is_open():
		if dr.barred() or dr.armed: _stay(dt); return
		if Game.me.team.phase == "stack": _stay(dt); return
		dr.set_open(true); Game.me.noise(dr.mid, 1.0 if Game.me.team.quiet else 2.0)
	if dr and dr.amount < 0.5: speed = 0.0; vel = Vector3.ZERO; _yaw = _to(t); pose = "ready"; return
	if Game.me.team.hush(): v = minf(v, maxf(float(Game.T.mates.quiet_pace), Game.me.player.velocity.length() * 1.05))
	vel = vel.lerp(w * v, 1.0 - exp(-dt * 9.0)); speed = vel.length(); var n := position + vel * dt
	if _gives_way(position + w * 0.3, dt): _stay(dt); pose = "ready"; return # a fixed look ahead, so the wait does not flicker with his speed
	if Game.me.walkable(n) or not Game.me.walkable(position): position = n
	else: position += w * v * dt
	pose = "aim" if thr or Game.me.team.phase == "enter" else "ready"; _yaw = _to(t + w * 0.4); _apart(dt)

## waits before stepping into the officer's line of fire: long while he aims or shoots, else only a moment
var _lane_t := 0.0
func _gives_way(n: Vector3, dt: float) -> bool:
	var team := Game.me.team
	if not Team.clear_lane or team.lane(position) or not team.lane(n): _lane_t = maxf(0.0, _lane_t - dt * 0.3); return false
	var limit := 9.0 if team.hot > 0.0 else 1.2
	_lane_t += dt; if _lane_t < limit: return true
	_lane_t = maxf(_lane_t, limit + 0.6); return false # waited long enough: the way stays open for a moment, else he stops again at once

## makes room for the officer and the others, never stands in the way
func _apart(dt: float) -> void:
	var push := Vector3.ZERO; var p := Game.me.player
	var l: Array = [[p.position, 0.75]]; for m in Game.me.friends(): if m != self and m.alive(): l.append([m.position, 0.6])
	for e in Game.me.enemies: if e != job and not e.done(): l.append([e.position, 0.55])
	for q in l:
		var v := Vector3(position.x - q[0].x, 0, position.z - q[0].z); var d := v.length()
		if d < q[1]: push += (v / d if d > 0.02 else Vector3(1, 0, 0).rotated(Vector3.UP, idx)) * (q[1] - d) * 7.0
	# out of the officer's line of fire
	var f := p.aim_dir(); var r := position - p.position; var al := r.dot(Vector3(f.x, 0, f.z).normalized())
	if al > 0.25 and (al < 14.0 and Game.me.team.hot > 0.0 or al < 3.0) and Team.clear_lane:
		var side := r - Vector3(f.x, 0, f.z).normalized() * al; side.y = 0.0
		var w := 0.65 + 0.015 * al
		if side.length() < w:
			var out := (side.normalized() if side.length() > 0.02 else Vector3(-f.z, 0, f.x)) * (0.8 + (w - side.length()) * 4.0)
			if speed > 0.1: var go := vel.normalized(); out -= go * minf(out.dot(go), 0.0) # never against his own walk, or he hangs at the edge
			push += out
	if push == Vector3.ZERO: return
	push = push.limit_length(3.0)
	for a in [0.0, 0.9, -0.9, 1.5, -1.5]:
		var n := position + push.rotated(Vector3.UP, a) * dt
		if Game.me.walkable(n + push.rotated(Vector3.UP, a).normalized() * 0.08): position = n; return

# ---------- hands ----------
func _shoot(at: Vector3) -> void:
	var g := Game.me; var o := head(); var c: Dictionary = Game.T.mates
	var sp: float = c.spread * (1.0 if g.war == null else float(Game.T.war.ally_spread)); var d := (at - o).normalized(); d = (d + Vector3(randfn(0, sp), randfn(0, sp), randfn(0, sp)) * 0.7).normalized()
	for x in g.hostages: # finger off the trigger when the very line of this shot passes a hostage
		if x.dead: continue
		var cp := Geometry3D.get_closest_points_between_segments(o, o + d * 40.0, x.node.bone("hips"), x.node.head_pos())
		if cp[0].distance_to(cp[1]) < 0.4: _burst = 0; _fire = 0.4; return
	flinch = 0.3; var m := muzzle_pos(); mag -= 1; var near := m.distance_to(g.player.position) < 45.0
	if gun_kind == "mg": if mag % 2 == 0: Sfx.shot("mgn", m, 3.0, randf_range(1.02, 1.08), g.muffled(position)) # two rounds in one recording
	elif near or _burst % 2 == 0: Sfx.shot("rifle_s" if quiet else gun_kind if gun_kind == "mp45" else "rifle", m, 4.0 if near else 1.0, randf_range(0.95, 1.04), g.muffled(position))
	if near: spit("rifle")
	if not quiet: g.muzzle_flash(m)
	if g.war and gun_kind == "mg" and mag % 5 == 0: g.war.tracer(o, d)
	g.noise(position, 26.0 * (float(Game.T.suppressor.noise) if quiet else 1.0), true)
	g.bullet(o, d, self, c.damage * (float(Game.T.war.ally_dmg) if self is Ally else 1.0))

func _tase() -> void:
	darts -= 1; _fire = 1.6; say("taser", 1, "Taser, Taser!", 2.0); var o := head(); Game.me.taser_shot(o, (thr.bone("chest") - o).normalized(), self)
