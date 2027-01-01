# PROTOTYPE - NOT FOR PRODUCTION
class_name Enemy
extends Person
## A suspect. Routine -> suspicious -> fight, or gives up. All numbers come from data/tuning.json.

## HOLD: has seen the officer, gun lowered, has not decided yet. This is the moment to talk them down.
enum S { IDLE, SUSPECT, FIGHT, GIVEUP, CUFFED, DEAD, HOLD }
var st := S.IDLE
var info := {}
var cfg := {}
var hp := 2.0
var armor := 0
var courage := 0.4
var meter := 0.0             ## how sure they are that somebody is here
var stun := 0.0
var react := 0.0
var fire_t := 0.0
var burst := 0
var spread_k := 1.0
var last_seen := Vector3.ZERO
var lost_t := 0.0
var route: Array = []
var ri := 0
var wait_t := 0.0
var path: PackedVector3Array = []
var pi_ := 0
var goal := Vector3.INF
var yaw_want := 0.0
var fake := false
var fake_t := 0.0
var sees := false
var lawful := true
var shout_cd := 0.0
var voice := 0
var vip := false
var foe: Node3D            ## the officer he is dealing with: the player or a colleague
var gunk := {}               ## sound and punch of his weapon
var shock := false           ## hit by the taser
var runs := 0                ## how often he may still run
var asleep := false          ## too far away to matter, see District
var sham := false            ## kneels among the hostages, but is none
var by_own := false          ## hit by one of his own people
var ammo := 0                ## rounds until a hothead has to reload, he does not count
var blind_t := 0.0
var cough_t := 0.0
var _gx := false
var gassed := 0.0            ## seconds in the gas so far
var grab := {}               ## the weapon he is after
var relapse := false         ## has given up, but not for good
var alone_t := 0.0
var _say_t := 0.0
var _think := 0.0
var tac := "stand"           ## in a fight: stand, move, hide, pop, push
var cover := Vector3.INF     ## where they duck
var peek_at := Vector3.INF   ## where they step out to shoot
var tac_t := 0.0
var shots_left := 0
var nerve := 0.0             ## seconds of hesitation left
var pressure := 0.0          ## how far they have been talked down, 1 = drops the gun
var dug := false             ## heard the shooting and waits in cover
var _cover_cd := 0.0
var _home := Vector3.ZERO
var _home_yaw := 0.0
var _step := 0.0
var reload_t := 0.0
var _strafe := 0.0
var _look_t := 0.0
var rounds := 0              ## fired so far
var pin := 0.0               ## bullets close by: above 0.6 he stays down
var wait_tok := 0.0          ## lets the others have their turn
var fl_at := Vector3.INF     ## where the way round ends
var _fl_best := 99.0
var _fl_n := 0
var _fl_path: PackedVector3Array = []
var _busy := 0.0             ## seconds of this fight
var _heard_t := 0.0

func init_enemy(d: Dictionary) -> void:
	info = d; cfg = Game.T.enemies[d.kind].duplicate(); var bodies: Array = cfg.body; setup(d.get("body", bodies[randi() % bodies.size()]), d.weapon); gunk = Game.T.enemy_guns.get(d.weapon, {})
	hp = cfg.hp; armor = int(cfg.armor); fake = d.get("fake", false); route = d.get("route", []); foe = Game.me.player
	# nobody is quite like the next one
	courage = d.get("courage", clampf(cfg.courage + randf_range(-0.12, 0.12), 0.05, 0.95)); cfg.react *= randf_range(0.8, 1.3); cfg.spread *= randf_range(0.8, 1.3); cfg.nerve *= randf_range(0.75, 1.3); scale = Vector3.ONE * randf_range(0.955, 1.045)
	var dye: Vector3 = [Vector3.ONE, Vector3(0.7, 0.82, 1.1), Vector3(1.3, 0.8, 0.65), Vector3(0.6, 0.6, 0.6), Vector3(0.82, 1.05, 0.72), Vector3(1.4, 1.35, 1.25)][randi() % 6]; if d.has("mark"): dye = Vector3.ONE; scale = Vector3.ONE
	for m in meshes: m.set_instance_shader_parameter("dye", dye)
	runs = int(cfg.get("flee", 0)); ammo = int(cfg.get("mag", 0)); relapse = cfg.courage > 0.1 and not fake and randf() < 0.12 + cfg.courage * 0.25
	if d.has("torch") and not GameAssets.gold: _lamp()
	if cfg.has("masked"): wear("gasmask")
	position = Game.me.free_pos(Vector3(d.pos[0], 0, d.pos[1])); voice = 3 if kind == "woman" else (2 if d.kind in ["heavy", "boss"] else Game.me.enemies.size() % 2); rotation.y = deg_to_rad(d.pos[2]); yaw_want = rotation.y; _home = position; _home_yaw = rotation.y; _think = randf() * 0.15; vip = d.get("vip", false)
	if d.has("sham"): sham = true; fake = true; relapse = false; runs = 0; st = S.GIVEUP; pose = "kneel_up"; react = 0.0; fake_t = 1.4; _hide_gun(); _cur = _want()
	elif cfg.has("ambush"): dug = true; st = S.SUSPECT; last_seen = foe.position; meter = 0.2 # lies in wait from the start

## speaks one of the recorded lines: a name plus how many variants exist
func say(n: String, variants := 1, db := 3.0, force := false) -> void:
	if not force and (_say_t > 0.0 or Game.me.voice_t > 0.0): return
	_say_t = 2.2; Game.me.voice_t = 0.7
	Sfx.at("v/foe%d_%s%s" % [voice, n, str(randi() % variants) if variants > 1 else ""], eye(), db, randf_range(0.97, 1.03), Game.me.muffled(position))

func kind_heavy() -> bool: return info.kind in ["heavy", "boss"]
func active() -> bool: return st in [S.IDLE, S.SUSPECT, S.FIGHT, S.HOLD]
func done() -> bool: return st in [S.CUFFED, S.DEAD]
func eye() -> Vector3: return position + Vector3(0, 1.0 if pose == "cuffed" else (1.12 if pose == "low" else 1.62), 0)
func fwd() -> Vector3: return -global_transform.basis.z

## a hand lamp: the beam for the ground, a bright point to be seen from afar
var lamp: SpotLight3D
func _lamp() -> void:
	lamp = SpotLight3D.new(); lamp.light_color = Color(1.0, 0.93, 0.8); lamp.light_energy = 6.0; lamp.spot_range = 20.0; lamp.spot_angle = 17.0; lamp.spot_angle_attenuation = 1.2; lamp.spot_attenuation = 0.7; lamp.shadow_enabled = false; lamp.position = Vector3(0.16, 1.18, -0.42); lamp.rotation.x = -0.13; add_child(lamp)
	var q := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(0.34, 0.34); q.mesh = qm; q.material_override = Game.flash_mat(); q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; lamp.add_child(q); q.position.z = -0.06; q.scale = Vector3.ONE * 0.6

## on his way somewhere whatever happens: the wagon, or a safe corner
var errand := Vector3.INF
var errand_v := 1.4
var arrived := false
var cry := -1.0              ## seconds until his call reaches everybody
func go(to: Vector3, v: float) -> void:
	errand = to; errand_v = v; arrived = false; _route_to(to); st = S.SUSPECT; look_yaw = 0.0; meter = 0.0

var _skip := 0
func _physics_process(dt: float) -> void:
	if Game.me == null or Game.me.over: return
	if lamp: lamp.visible = active() and stun <= 0.0
	if cry > 0.0 and active() and stun <= 0.0: cry -= dt; if cry <= 0.0: Game.me.alarm()
	if not foe.alive(): foe = Game.me.player
	_cover_cd -= dt; _say_t -= dt; _think -= dt; shout_cd = maxf(0, shout_cd - dt); _heard_t = maxf(0, _heard_t - dt)
	_breathe(dt)
	if stun > 0.0 and st != S.DEAD and st != S.CUFFED:
		stun -= dt; pose = "stunned"; speed = 0.0; path = []; if shock: flinch = randf_range(0.2, 0.9)
		if stun <= 0.0 and active(): _after_shock() if shock else _enter_fight(0.7, _guess(1.5) if st != S.FIGHT else last_seen)
		elif stun <= 0.0: pose = "kneel_up"
	elif errand != Vector3.INF and active():
		pose = "ready"; if arrived or not _walk(dt, errand_v): arrived = true; speed = 0.0; pose = "low" if info.has("civ") else "ready"
	else:
		match st:
			S.IDLE, S.SUSPECT: _calm(dt)
			S.FIGHT: _fight(dt)
			S.HOLD: _face_off(dt)
			S.GIVEUP: _giveup(dt)
	rotation.y = lerp_angle(rotation.y, yaw_want, 1.0 - exp(-dt * (7.0 if st == S.FIGHT else 4.0))) if st != S.DEAD else rotation.y
	if Game.me.war: _place(dt)
	elif Game.me.snipe:
		position.y = GameAssets.ground(position); _skip += 1 # far away and not in the scope: fewer poses
		var near := position.distance_to(Game.me.player.position) < 24.0 or Game.me.player.ads_k > 0.5
		if near or _skip % 3 == 0: apply(dt if near else dt * 3.0)
	elif visible or st == S.FIGHT:
		_skip += 1; var near := Game.me.city == null or position.distance_to(Game.me.player.position) < 24.0
		if near or (_skip + get_index()) % 3 == 0: apply(dt if near else dt * 3.0)
	if speed > 0.1:
		_step -= dt * speed
		if _step <= 0.0: _step = 0.75; Sfx.at("step_%s%d" % [Game.me.floor_at(position), randi() % 4], position, -5.0, 0.92, Game.me.muffled(position))

func _place(_dt: float) -> void: pass ## in the field, see Soldier
## lets go of the weapon, it stays where it falls
func _drop() -> void:
	if weapon == null: return
	weapon.visible = true; var w := weapon; var at := drop_weapon(Game.me); if Game.me.props: Game.me.props.add_gun(w, info.weapon, Vector3(at.x, GameAssets.ground(at), at.z))

# ---------- unarmed, in the dark, in the gas ----------
## no weapon in his hands: go for one, run, or give up
func _unarmed() -> void:
	var q := Game.me.props.gun_for(self, 8.0); last_seen = foe.position; var close := position.distance_to(foe.position) < 2.6 and sees
	if not q.is_empty() and not close and randf() < 0.3 + courage * 0.75: _go_grab(q)
	elif runs > 0 and _flee(): return
	else: give_up()
func _go_grab(q: Dictionary) -> void:
	grab = q; st = S.FIGHT; tac = "grab"; tac_t = 7.0; meter = 1.0; react = 0.45; speed = 0.0; look_yaw = 0.0; Game.me.leave_scout(self); _route_to(q.pos); say("grab", 1, 4.0, true); Game.me.sub("Er greift nach der Waffe!")
func _take(q: Dictionary) -> void:
	var w := Game.me.props.take(q); w.get_parent().remove_child(w); w.rotation = Vector3.ZERO; skel.add_child(w); weapon = w; info.weapon = q.kind; pistol = q.kind.begins_with("pistol"); short = q.kind in ["pdw", "bullpup", "mp45"]; gunk = Game.T.enemy_guns[q.kind]; muzzle = Vector3(0, 0.03, -0.14) if pistol else Vector3(0, 0.03, TIPS.get(q.kind, -0.55))
	grab = {}; relapse = false; Sfx.at("gun_safe", position + Vector3.UP * 0.5, -3.0); GameAssets.set_probe(w, _lp); courage = maxf(courage, 0.4); tac = "stand"; shots_left = int(cfg.burst); react = 0.65; spread_k = 1.6

## the light has just gone out around him
func blackout() -> void:
	if not active() or stun > 0.0 or errand != Vector3.INF or lamp: return
	if cfg.has("masked"): get_tree().create_timer(randf_range(1.0, 1.8)).timeout.connect(func(): if active() and lamp == null: _lamp(); say("who", 3))
	if weapon == null or cfg.has("quit") or courage < 0.2 and randf() < 0.4:
		if randf() < 0.55: give_up()
		else: st = S.FIGHT; tac = "dark"; tac_t = 14.0; last_seen = foe.position
		return
	Game.me.leave_scout(self); st = S.FIGHT; meter = 1.0; tac = "blind"; shots_left = int(randf_range(8, 18) * (1.4 if cfg.has("hot") else 1.0)) if randf() < 0.85 else 0; tac_t = 6.0; react = randf_range(0.25, 0.9); blind_t = randf() * TAU; last_seen = position + Basis(Vector3.UP, rotation.y) * Vector3(0, 0, -5); say("dark", 2, 5.0, true)

## fires at nothing in particular, round after round
func _spray(dt: float, wide: float) -> void:
	blind_t += dt; yaw_want = _yaw_to(last_seen) + sin(blind_t * 2.1) * wide; aim_pitch = sin(blind_t * 3.3) * 0.14; fire_t -= dt
	if fire_t > 0.0 or weapon == null: return
	shots_left -= 1; fire_t = maxf(cfg.rate, 0.13) * randf_range(0.8, 1.9); if info.weapon == "shotgun": fire_t = 0.9
	elif info.weapon == "autoflinte": fire_t = maxf(fire_t, 0.45)
	elif info.weapon == "pistol357": fire_t = maxf(fire_t, 0.55)
	var m := muzzle_pos(); flinch = 0.4; Sfx.shot(gunk.sound, m, 4.0, randf_range(0.94, 1.05), Game.me.muffled(position)); Game.me.muzzle_flash(m); spit(info.weapon); Game.me.alarm()
	var d := (fwd() + Vector3(0, aim_pitch, 0) + Vector3(randfn(0, 0.07), randfn(0, 0.05), randfn(0, 0.07))).normalized(); Game.me.bullet(eye() + fwd() * 0.2, d, self, -1.0, true)

func _breathe(dt: float) -> void:
	cough_t -= dt
	if cfg.has("masked") or done() or Game.me.props.clouds.is_empty(): return
	if (Engine.get_physics_frames() + get_index()) % 8 != 0 or Game.me.props.density(eye()) < 0.22: return
	if gassed == 0.0: say("gas", 1, 4.0, true); if cfg.has("hot") and active() and weapon: tac = "blind"; shots_left = 8; tac_t = 3.0; st = S.FIGHT; gassed = 0.1; return
	gassed += dt * 8.0
	if cough_t <= 0.0: cough_t = randf_range(1.2, 2.4); flinch = 0.8; Sfx.at("cough%d" % (3 if kind == "woman" else randi() % 3), eye(), 2.0, randf_range(0.94, 1.06), Game.me.muffled(position))
	if not active() or tac == "blind" and shots_left > 0 and gassed < 1.5: return
	if tac == "flee" and st == S.FIGHT: return # on his way out of it
	if st != S.FIGHT: st = S.FIGHT; Game.me.leave_scout(self)
	if gassed > 1.0 and not _gx: # once: does he stumble out, or stay on his knees?
		_gx = true; runs += 1
		if not info.has("holds") and randf() < 0.2 + courage * 0.65 and _flee(): stun = 0.0; return
	stun = maxf(stun, 1.8); tac = "cover"
	if gassed > 2.0 and randf() < dt * 8.0 * 0.16 * (1.15 - courage): stun = 0.0; give_up()

# ---------- senses ----------
func _sense() -> float:
	## detection per second, 0 when unseen
	sees = false; var best := 0.0; var was := foe
	for p in Game.me.officers():
		var r := _look_for(p)
		if r > 0.0 and p == was and st in [S.FIGHT, S.HOLD]: r *= 1.6 # stays with the one he is facing
		if r > best: best = r; foe = p
	sees = best > 0.0; return best

func _look_for(p: Node3D) -> float:
	if Game.me.grace > 0.0 or Game.across(position, p.position): return 0.0
	var e := eye(); var tg: Vector3 = p.head(); var d := tg - e; var dist := d.length()
	if dist > (26.0 if Game.me.city and Game.me.room_at(position) == "aussen" else 20.0 if Game.me.snipe == null else float(Game.T.sniper.see)): return 0.0
	var ang := rad_to_deg(fwd().angle_to(Vector3(d.x, 0, d.z)))
	if ang > (85.0 if st == S.FIGHT else 62.0) and dist > 1.1: return 0.0
	if not Game.me.clear(e, tg) and not Game.me.clear(e, p.position + Vector3(0, 0.9 if p.head().y - p.position.y > 0.7 else 0.25, 0)): return 0.0
	if Game.me.snipe: return Game.me.snipe.sight(self, dist, ang)
	var l := GameAssets.light_at(p.position + Vector3.UP); var k := GameAssets.lit(p.position); var lum := clampf(l.dot(Vector3(0.3, 0.6, 0.1)) * 3.2, lerpf(0.015, 0.12, k), 1.0)
	if p.torch_on: lum = 1.0
	elif lamp and lamp.visible and ang < 18.0 and dist < 12.0: lum = 0.9
	elif k < 0.5 and lum < 0.11 and dist > 2.2 and not p.laser(): return 0.0 # nothing but black
	if not Game.me.props.clouds.is_empty() and dist > 1.6 and Game.me.props.fog(e, tg) > 2.0: return 0.0
	var r: float = lum * clampf(1.6 - dist / 13.0, 0.12, 1.5) * (0.6 if p.crouched else 1.0) * (1.0 if ang < 35.0 else 0.45)
	return r * Game.T.detect_rate * (3.0 if dist < 2.5 else 1.0)

func hear(pos: Vector3, loud: float, gun := false) -> void:
	if Game.me.grace > 0.0 and not gun: return
	if Game.across(position, pos): # over the valley only a loud shot carries: they take cover where they are
		if gun and Game.me.snipe and active() and stun <= 0.0 and errand == Vector3.INF:
			cry = 0.5 if cry <= 0.0 else cry; last_seen = pos; meter = maxf(meter, 0.45); _heard_t = 6.0
			if not dug: dug = true; cover = Vector3.INF; tac = "stand"; st = S.SUSPECT; react = 0.4 + randf() * 0.5; goal = Vector3.INF; path = []; Game.me.leave_scout(self)
		return
	if info.has("civ") and Game.me.snipe == null:
		if gun and errand == Vector3.INF and active() and position.distance_to(pos) < 40.0: _scatter(pos)
		return
	if st == S.FIGHT and tac == "dark" and stun <= 0.0 and position.distance_to(pos) < maxf(loud, 5.0) and loud > 1.4: # cannot see, but can hear
		last_seen = pos; if weapon and shots_left <= 0 and randf() < 0.25 + courage * 0.5: shots_left = randi_range(2, 5); fire_t = randf_range(0.2, 0.5)
		return
	if st == S.HOLD:
		if gun and position.distance_to(pos) < loud: _break_nerve(false)
		return
	if not active() or stun > 0.0 or st == S.FIGHT or errand != Vector3.INF: return
	var d := position.distance_to(pos) * (1.0 if Game.me.clear(eye(), pos + Vector3.UP) else 1.7)
	if d > loud: return
	if gun and loud > 18.0 and Game.me.snipe == null and st != S.HOLD:
		if cfg.has("quit") and d < 14.0: Game.me.alarm(); give_up(); return
		if runs > 0 and weapon and not info.has("holds") and _flee(): Game.me.alarm(); return
		if weapon == null and not info.has("civ"): Game.me.alarm(); foe = Game.me.player; _unarmed(); return
	if cfg.has("hot") and weapon and Game.me.snipe == null and loud > 3.0 and d < 11.0 and st == S.SUSPECT: # shoots at every sound
		st = S.FIGHT; Game.me.leave_scout(self); last_seen = pos + Vector3.UP; tac = "blind"; shots_left = randi_range(5, 10); tac_t = 3.5; react = 0.3; meter = 1.0; path = []; look_yaw = 0.0; say("rage", 2, 4.0, true); return
	if Game.me.snipe and gun: cry = 0.5 if cry <= 0.0 else cry
	elif (gun or loud > 18.0) and not dug and not (info.has("late") and d > 9.0): dug = true; cover = Vector3.INF; tac = "stand"; Game.me.leave_scout(self)
	last_seen = pos; meter = maxf(meter, 0.45); _heard_t = 6.0
	if st == S.IDLE and loud > 4.5 and not cfg.has("ambush"): say("who", 3)
	st = S.SUSPECT; wait_t = 0.0; react = 0.6 + randf() * 0.5; goal = Vector3.INF; path = []
	if gun and loud > 18.0 and Game.me.snipe == null: Game.me.alarm()

# ---------- routine ----------
func _calm(dt: float) -> void:
	if _think <= 0.0:
		_think = 0.12; var r := _sense()
		if r > 0.0:
			meter += r * 0.12
			if meter > 0.3: last_seen = foe.position
		else: meter = maxf(0.0 if _heard_t <= 0.0 else 0.35, meter - 0.05)
		if meter >= 1.0: _notice(); return
		var body := Game.me.body_seen(self)
		if body and Game.me.snipe and cry <= 0.0 and not Game.me.alarm_on: cry = Game.T.sniper.found; Game.me.sub("Vorsicht: Eine Wache hat den Toten entdeckt.") # time to stop him before he calls the others
		if body: last_seen = body.position; meter = maxf(meter, 0.6); _heard_t = 8.0; say("who", 3, 3.0, true); st = S.SUSPECT; react = 0.9; goal = Vector3.INF; path = []
		if meter > 0.35 and st == S.IDLE: say("who", 3); st = S.SUSPECT; react = 0.8; goal = Vector3.INF; path = []
	if st == S.SUSPECT:
		pose = "aim" if _heard_t > 0.0 or meter > 0.5 else "ready"
		react -= dt
		if react > 0.0: yaw_want = _yaw_to(last_seen); speed = 0.0; return
		if dug: _dig_in(dt); return
		# only one of them goes to look, the others stay put and watch
		if goal == Vector3.INF and not info.has("holds") and not info.has("civ") and not vip and Game.me.take_scout(self): goal = last_seen; _route_to(goal)
		if goal == Vector3.INF: yaw_want = _yaw_to(last_seen)
		if _walk(dt, 2.5 if info.has("late") else 1.35 if not (Game.me.snipe and Game.me.alarm_on) else 2.3): return
		speed = 0.0; wait_t += dt; look_yaw = sin(wait_t * 1.6) * 0.8
		if wait_t > 5.0: say("clear"); Game.me.leave_scout(self); st = S.IDLE; meter = 0.0; look_yaw = 0.0; path = []; goal = Vector3.INF; wait_t = 0.0
		return
	pose = "ready"
	if info.get("burner", false) and Game.me.alarm_on: yaw_want = _yaw_to(Game.me.evidence_pos)
	if route.is_empty():
		if position.distance_to(_home) > 0.6:
			if path.is_empty(): _route_to(_home)
			_walk(dt, 1.2)
		else: speed = 0.0; yaw_want = _home_yaw + sin(Game.me.time * 0.35 + _home.x) * 0.3
		return
	if wait_t > 0.0:
		wait_t -= dt; speed = 0.0; _look_t += dt; look_yaw = sin(_look_t * 0.9) * 0.5; return
	var w: Array = route[ri]
	if path.is_empty(): _route_to(Vector3(w[0], 0, w[1]))
	if not _walk(dt, 1.05): wait_t = w[2]; ri = (ri + 1) % route.size(); path = []

## he knows where it came from, but only roughly
func _guess(off: float) -> Vector3: return foe.position + Vector3(randfn(0, off), 0, randfn(0, off)) * 0.6
func _yaw_to(p: Vector3) -> float: var d := p - position; return atan2(-d.x, -d.z)

func _route_to(p: Vector3) -> void: path = Game.me.find_path(position, p); pi_ = 0

func _walk(dt: float, v: float) -> bool:
	if pi_ >= path.size(): speed = 0.0; return false
	var t := path[pi_]; var d := Vector3(t.x - position.x, 0, t.z - position.z)
	if d.length() < 0.16: pi_ += 1; return pi_ < path.size()
	var dr := Game.me.door_near(position + d.normalized() * 0.5, 0.75)
	if dr and not dr.is_open(): dr.set_open(true, st == S.FIGHT and dr.amount == 0.0 and randf() < 0.3)
	if dr and dr.amount < 0.5: speed = 0.0; yaw_want = _yaw_to(t); return true
	for e in Game.me.enemies: # do not walk through one another
		if e != self and not e.done() and e.position.distance_to(position + d.normalized() * 0.35) < 0.5 and e.get_index() < get_index(): speed = 0.0; return true
	speed = v; position += d.normalized() * v * dt
	if st != S.FIGHT or not sees or tac in ["move", "flee", "flank"]: yaw_want = _yaw_to(t); look_yaw = move_toward(look_yaw, 0.0, dt)
	return true

# ---------- fight ----------
## a bullet has passed or struck close to him
func near_miss(dist: float) -> void:
	if not active() or stun > 0.0: return
	var k: float = Game.T.ai.pin * (1.3 - dist / float(Game.T.ai.pin_r)) * (1.25 - courage) * (0.45 if cfg.has("hot") or kind_heavy() else 1.0)
	var was := pinned(); pin = minf(pin + k, 1.8); flinch = maxf(flinch, 0.3)
	if pinned() and not was: Game.me.drop_token(self); if randf() < 0.4: say("w_pinned" if cfg.has("war") else "cover", 2)
	if st != S.FIGHT and weapon and not info.has("civ"): hear(foe.position, 30.0, true)
func pinned() -> bool: return pin > 0.6

## one goes round the side while the others keep the officer busy: a few places are tried, one per thought
func _seek_flank() -> void:
	if _fl_n >= 9:
		_fl_n = 0
		if _fl_best < 90.0 and Game.me.take_flank(self): tac = "flank"; tac_t = 14.0; path = _fl_path; pi_ = 0; cover = Vector3.INF; say("w_flank" if cfg.has("war") else "cover", 2, 3.0, true)
		_fl_best = 99.0; return
	if _fl_n == 0: _fl_best = 99.0
	_fl_n += 1; var v := Vector3(position.x - last_seen.x, 0, position.z - last_seen.z); var far := v.length(); v = v.normalized()
	var a := deg_to_rad(randf_range(65.0, 150.0)) * (1.0 if _fl_n % 2 else -1.0); var at := Game.me.free_pos(last_seen + v.rotated(Vector3.UP, a) * clampf(far * randf_range(0.45, 0.9), 3.5, 22.0))
	if at.distance_to(position) > 45.0: return
	var w := Game.me.find_path(position, at); if w.size() < 2 or w[-1].distance_to(at) > 0.6: return
	var ln := position.distance_to(w[0]); var open := 0.0; var eye_ := last_seen + Vector3(0, 1.5, 0)
	for i in range(1, w.size()):
		ln += w[i].distance_to(w[i - 1]); if w[i].distance_to(last_seen) < 3.0: return # that would be a charge
		if i % maxi(1, w.size() / 6) == 0 and Game.me.clear(eye_, w[i] + Vector3(0, 1.2, 0)): open += 1.0
	if ln > far * 3.5 + 12.0: return
	var s := ln * 0.25 + open * 2.5 + (0.0 if Game.me.clear(eye_, at + Vector3(0, 1.5, 0)) else 1.5)
	if s < _fl_best: _fl_best = s; _fl_path = w; fl_at = at
func _may_flank() -> bool: return weapon != null and not cfg.has("mg") and not cfg.has("hot") and Game.me.snipe == null and not info.has("holds") and not vip and not info.has("perch") and courage > 0.3 and not pinned() and _busy > 3.0 and Game.me.can_flank(self)

func _enter_fight(delay: float, at: Vector3) -> void:
	if not active(): return
	var fresh := st != S.FIGHT
	st = S.FIGHT; react = delay * randf_range(0.85, 1.25); last_seen = at; meter = 1.0; path = []; spread_k = 1.8; lost_t = 0.0; look_yaw = 0.0
	Game.me.leave_scout(self); tac = "stand"; shots_left = int(cfg.burst); tac_t = 0.0; _cover_cd = 0.0
	if fresh:
		_busy = 0.0; say("w_contact" if cfg.has("war") else "fight", 2 if cfg.has("war") else 3)
		Game.me.call_out(self)

## the officer has been noticed for certain: most hesitate, a few open fire at once
func _notice() -> void:
	last_seen = foe.position
	if info.has("civ") and Game.me.snipe == null: meter = 0.0; return # only somebody on his way home
	if Game.me.snipe:
		if cry <= 0.0 and not Game.me.alarm_on: cry = Game.T.sniper.cry
		if vip or info.has("civ"): say("who", 3, 4.0, true); meter = 0.9; return
		if position.distance_to(foe.position) > 12.0: _enter_fight(cfg.react * Game.D.react, last_seen); return
	if weapon == null: _unarmed(); return
	if cfg.has("quit"): give_up(); return
	if runs > 0 and not info.has("holds") and _flee(): return
	if cfg.has("hot") and not fake: say("rage", 2, 4.0, true); _enter_fight(cfg.react * Game.D.react, last_seen); return
	if fake or randf() > courage * (0.75 if Game.me.alarm_on or dug else 0.3) * Game.D.fire: _start_hold()
	else: _enter_fight(cfg.react * Game.D.react, last_seen)

## a passer-by runs from the shots and ducks somewhere
func _scatter(from: Vector3) -> void:
	var a := Vector3(position.x - from.x, 0, position.z - from.z).normalized(); go(Game.me.free_pos((position + a.rotated(Vector3.UP, randf_range(-0.7, 0.7)) * 16.0).clamp(Vector3(5, 0, 5), Vector3(73, 0, 106))), 3.4); say("flee", 2, 4.0)

## runs for another room and hides there
func _flee() -> bool:
	runs -= 1; var best := Vector3.INF; var bs := 3.0
	for k in GameAssets.level.rooms:
		var r: Array = GameAssets.level.rooms[k].rect; var c := Game.me.free_pos(Vector3(lerpf(r[0], r[2], randf_range(0.25, 0.75)), 0, lerpf(r[1], r[3], randf_range(0.25, 0.75)))); var d := c.distance_to(foe.position)
		if k == Game.me.room_at(position) or d < 5.0 or c.distance_to(position) > 24.0: continue
		var w := Game.me.find_path(position, c); if w.size() < 2 or w[-1].distance_to(c) > 0.6: continue
		var a := foe.position; var s := d - position.distance_to(c) * 0.5
		for i in mini(w.size(), 5): s -= maxf(0.0, 2.5 - w[i].distance_to(a)) * 2.0
		if s > bs: bs = s; best = c
	if best == Vector3.INF: return false
	st = S.FIGHT; tac = "flee"; react = 0.8; tac_t = 9.0; lost_t = 0.0; meter = 1.0; look_yaw = 0.0; Game.me.leave_scout(self); _route_to(best); say("flee", 2, 4.0, true); Game.me.call_out(self)
	if weapon and not vip and randf() < 0.3: _drop() # throws it away and runs
	return true

## the current has stopped: most have had enough
func _after_shock() -> void:
	shock = false
	if randf() < 0.85 - courage * 0.35: give_up()
	else: _enter_fight(0.9, _guess(1.0))

func tased() -> bool:
	if done(): return false
	Sfx.at("flesh", position + Vector3.UP, -6.0)
	if armor > 0 and randf() < 0.45:
		Game.me.sub("Die Weste hat den Taser abgehalten.")
		if active(): _enter_fight(0.5, foe.position)
	else:
		stun = Game.T.tase_time; shock = true; tac = "cover"; if active(): st = S.FIGHT
		say("hurt", 2, 3.0, true); return true
	return false

func _start_hold() -> void:
	st = S.HOLD; nerve = cfg.nerve * randf_range(0.8, 1.3) * Game.D.nerve * (0.7 if Game.me.alarm_on else 1.0); pressure = 0.0; speed = 0.0; path = []; look_yaw = 0.0; meter = 1.0
	Game.me.leave_scout(self); yaw_want = _yaw_to(last_seen); say("hold", 3, 3.0, true); Game.me.on_hold(self)

func _face_off(dt: float) -> void:
	pose = "ready"
	if _think <= 0.0: _think = 0.1; _sense()
	if sees: last_seen = foe.position
	yaw_want = _yaw_to(last_seen); var aimed := false; var v := Vector3.FORWARD * 9.0; var guns := 0
	for p in Game.me.officers(): # every barrel on him counts, but a second one counts less
		var w: Vector3 = bone("chest") - p.head()
		if w.length() < 14.0 and p.aim_dir().angle_to(w) < 0.2 and Game.me.clear(p.head(), eye()):
			pressure += dt * 0.12 * maxf(0.1, 1.2 - courage) * (1.5 if p.ads else 1.0) * (1.4 if w.length() < 4.5 else 1.0) * (1.25 if p.laser() else 1.0) * Game.D.yield * (1.0 if guns == 0 else 0.35)
			guns += 1; aimed = true; if w.length() < v.length(): v = w
	# slowly backs away from a gun that comes too close
	if aimed and v.length() < 3.0 and not info.has("holds"):
		var b := position + Vector3(v.x, 0, v.z).normalized() * dt * 0.7
		if Game.me.walkable(b): position = b; speed = 0.35
		else: speed = 0.0
	else: speed = 0.0
	nerve -= dt * (1.0 if aimed else 1.6)
	if pressure >= 1.0: give_up()
	elif nerve <= 0.0: _break_nerve(aimed)

func _break_nerve(aimed: bool) -> void:
	var r := randf()
	if aimed and r < (0.75 - courage * 0.7) * Game.D.yield: give_up(); return
	if weapon == null: _unarmed(); return
	_enter_fight(cfg.react * Game.D.react, last_seen)
	if r > courage * Game.D.fire: tac = "cover"

## a place out of the officer's sight, with a step to the side (or up) to shoot from
func _find_cover(threat: Vector3) -> bool:
	if _cover_cd > 0.0 or not Game.me.cover_slot(): return false
	_cover_cd = 3.0
	var c := Game.me.cover_for(self, threat, 2.0 if info.has("holds") else 6.0)
	if c.is_empty(): return false
	cover = c.at; peek_at = c.peek; return true

## finding the way he will come costs time: look it up twice a second at most
var _th := Vector3.INF
var _th_at := -9.0
func _threat() -> Vector3:
	if _th == Vector3.INF or Game.me.time > _th_at: _th = Game.me.threat_point(position, last_seen); _th_at = Game.me.time + randf_range(0.5, 0.8)
	return _th

func _dig_in(dt: float) -> void:
	var th := _threat()
	if tac == "stand" and _find_cover(th): tac = "move"; _route_to(cover)
	if tac == "move" and _walk(dt, cfg.speed): pose = "ready"; return
	tac = "wait" if tac == "move" else tac
	speed = 0.0; pose = "low" if tac == "wait" else "aim"; yaw_want = _yaw_to(th); look_yaw = sin(Game.me.time * 0.7 + _home.x) * 0.25

func _fight(dt: float) -> void:
	if _think <= 0.0:
		_think = 0.1; _sense()
		if tac == "hide" and not sees and _may_flank(): _seek_flank()
	var p := foe; tac_t -= dt; pin = maxf(0.0, pin - dt * float(Game.T.ai.calm)); wait_tok -= dt; _busy += dt
	if tac in ["blind", "dark"]:
		speed = 0.0; react -= dt
		if sees and foe.position.distance_to(position) < 14.0: tac = "stand"; shots_left = int(cfg.burst); react = 0.35; return
		if tac == "blind":
			pose = "aim"; if react <= 0.0 and shots_left > 0: _spray(dt, 1.0 if last_seen.distance_to(position) < 5.5 and GameAssets.lit(position) < 0.5 else 0.3)
			if shots_left <= 0 or tac_t <= 0.0: tac = "dark"; tac_t = randf_range(10.0, 18.0); shots_left = 0; if randf() < 0.5: say("dark", 2)
		else:
			pose = "aim" if shots_left > 0 else "low"; if shots_left > 0: _spray(dt, 0.2)
			else: yaw_want = _yaw_to(last_seen); look_yaw = sin(Game.me.time * 1.3 + _home.x) * 0.5
			if tac_t <= 0.0: tac = "cover"; tac_t = 1.0; lost_t = 5.0
		return
	if tac == "grab":
		pose = "ready"; react -= dt
		if grab.is_empty() or grab.safe or not Game.me.props.guns.any(func(q): return is_same(q, grab)): grab = {}; _unarmed(); return
		if react > 0.0: speed = 0.0; yaw_want = _yaw_to(grab.pos); return
		if Vector2(grab.pos.x - position.x, grab.pos.z - position.z).length() < 0.75: speed = 0.0; pose = "low"; blind_t += dt; if blind_t > 0.45: _take(grab)
		else: blind_t = 0.0; if not _walk(dt, 3.3): if tac_t < 6.0: give_up()
		return
	if weapon == null and tac not in ["flee", "hide"]: _unarmed(); return
	if reload_t > 0.0: # the magazine was empty before he noticed: this is the moment
		reload_t -= dt; pose = "low"; speed = 0.0; if reload_t <= 0.0: ammo = int(cfg.mag); react = 0.3; tac = "stand"; shots_left = int(cfg.burst)
		return
	if sees:
		last_seen = p.position; lost_t = 0.0
		var d: Vector3 = p.head() - eye(); aim_pitch = clampf((d.y - 0.25) / maxf(0.5, Vector2(d.x, d.z).length()), -0.8, 0.6)
		spread_k = maxf(0.75, spread_k - dt * 0.35); react -= dt
	else: lost_t += dt; react = maxf(react, 0.3); burst = 0
	if not sees: var dd := last_seen + Vector3(0, 1.2, 0) - eye(); aim_pitch = clampf((dd.y - 0.25) / maxf(0.5, Vector2(dd.x, dd.z).length()), -0.8, 0.6)
	if tac not in ["move", "flee", "flank"]: yaw_want = _yaw_to(last_seen)
	if pinned() and tac in ["stand", "pop", "push", "flank"] and not (sees and p.position.distance_to(position) < 4.0): # head down
		Game.me.leave_push(self); Game.me.leave_flank(self); Game.me.drop_token(self); shots_left = 0
		if cover != Vector3.INF and cover.distance_to(position) < 1.6: tac = "move"; tac_t = 1.2; path = [cover]; pi_ = 0
		else: tac = "cover"; tac_t = 0.8; _cover_cd = 0.0
	match tac:
		"flee":
			pose = "ready"
			if tac_t <= 0.0 or not _walk(dt, cfg.speed * 1.45): speed = 0.0; cover = Vector3.INF; tac = "hide"; tac_t = 6.0; courage = maxf(0.0, courage - 0.15); shots_left = 0
			elif sees and foe.position.distance_to(position) < 1.8: # cornered
				if randf() < 0.6 - courage * 0.5: give_up()
				else: tac = "stand"; shots_left = int(cfg.burst); react = 0.4
			return
		"stand": # caught in the open: one burst, then out of the line of fire
			pose = "aim"; speed = 0.0
			if sees and react <= 0.0 and shots_left > 0: _shoot(dt) if Game.me.token(self) else _yield()
			if cfg.has("hot") and shots_left <= 0 and lost_t < 1.5: shots_left = int(cfg.burst) # no thought of cover
			if shots_left <= 0 or lost_t > 1.0: tac = "cover"; tac_t = 1.2; Game.me.drop_token(self)
		"cover":
			if _find_cover(p.head() if sees else _threat()):
				tac = "move"; _route_to(cover); burst = 0; tac_t = 5.0
				if randf() < 0.6: say("cover", 2)
			elif tac_t <= 0.0: # nothing to hide behind: go low and fire in short bursts
				cover = Vector3.INF; tac = "hide"; tac_t = randf_range(0.8, 1.6)
			else: pose = "low"; speed = 0.0
		"move":
			pose = "ready"
			if tac_t <= 0.0 or not _walk(dt, cfg.speed * 1.35): speed = 0.0; tac = "hide"; tac_t = randf_range(1.2, 3.0) * Game.D.nerve
		"hide":
			pose = "low"; speed = 0.0
			if weapon == null: # has nothing to shoot with
				if sees and p.position.distance_to(position) < 6.0 or tac_t < -8.0: _unarmed()
				return
			if sees and runs > 0 and p.position.distance_to(position) < 7.0 and randf() < dt * 1.5 and _flee(): return
			if pinned() and not (sees and p.position.distance_to(position) < 4.0): tac_t = maxf(tac_t, 0.5); return # stays down until it is quiet
			if sees and react <= 0.3 and Game.me.token(self, true): pose = "aim" # comes up to fire, or he only hits his own cover
			if sees and react <= 0.0: # found in the hiding place
				if not Game.me.token(self): return # two are shooting already
				if shots_left <= 0: shots_left = int(cfg.burst)
				_shoot(dt)
				if shots_left <= 0: react = cfg.gap; tac = "cover"; tac_t = 0.5; Game.me.drop_token(self)
			elif tac_t <= 0.0:
				if lost_t > 14.0 and cfg.push >= 1.0 and not info.has("holds") and not Game.across(position, last_seen) and Game.me.take_push(self): tac = "push"; _route_to(last_seen); tac_t = 7.0
				elif lost_t > 9.0 and not Game.me.flank_on(self): # stays put and lets the officer come
					tac_t = randf_range(2.0, 5.0)
					if randf() < 0.35: say("taunt", 2)
				elif not Game.me.token(self): tac_t = randf_range(0.4, 1.0) # waits for his turn
				else:
					tac = "pop"; tac_t = 2.2; shots_left = int(cfg.burst); react = 0.45 * Game.D.react
					if peek_at != Vector3.INF and cover != Vector3.INF: path = [peek_at]; pi_ = 0
					else: path = []; pi_ = 0
		"pop":
			var walking := _walk(dt, 1.5); pose = "aim"; yaw_want = _yaw_to(last_seen)
			if not walking: speed = 0.0
			if not Game.me.token(self): shots_left = 0
			if sees and react <= 0.0 and shots_left > 0: _shoot(dt)
			elif not sees and not walking and tac_t < 1.5 and shots_left > 0 and (lost_t < 8.0 or Game.me.flank_on(self)) and _free_line(): _shoot(dt, last_seen) # at the place where he saw him last
			if shots_left <= 0 or tac_t <= 0.0:
				Game.me.drop_token(self)
				if cover != Vector3.INF: tac = "move"; tac_t = 1.5; path = [cover]; pi_ = 0
				else: tac = "hide"; tac_t = randf_range(1.0, 2.4)
		"flank": # round the side, out of sight as far as possible
			pose = "ready"
			if sees and react <= 0.2 and (p.position.distance_to(position) < 7.0 or pi_ >= path.size() - 1 or p.aim_dir().angle_to(eye() - p.head()) < 0.4): tac = "stand"; shots_left = int(cfg.burst); speed = 0.0; Game.me.leave_flank(self)
			elif tac_t <= 0.0 or not _walk(dt, cfg.speed * 1.25): Game.me.leave_flank(self); speed = 0.0; tac = "cover"; tac_t = 1.0; _busy = 0.0
		"push": # a single armoured one may advance, never the whole group
			pose = "aim"
			if sees: tac = "stand"; shots_left = int(cfg.burst); speed = 0.0; Game.me.leave_push(self)
			elif tac_t <= 0.0 or not _walk(dt, cfg.speed * 0.7): Game.me.leave_push(self); speed = 0.0; tac = "cover"; tac_t = 1.0; lost_t = 3.0

## two shoot, the others wait behind something
func _yield() -> void:
	if not cfg.has("hot"): tac = "cover"; tac_t = 1.2; shots_left = 0; burst = 0
## no wall right in front of the barrel
func _free_line() -> bool: var d := last_seen + Vector3(0, 1.2, 0) - eye(); return Game.me.clear(eye(), eye() + d.limit_length(maxf(2.5, d.length() * 0.5)))

## at: fires at a place instead of at a man
func _shoot(dt: float, at := Vector3.INF) -> void:
	fire_t -= dt
	if fire_t > 0.0 or weapon == null: return
	if cfg.has("mag"):
		if ammo <= 0: reload_t = 2.8; say("empty", 1, 4.0, true); Sfx.at("dry", position + Vector3.UP, 4.0); return
		ammo -= 1
	if burst <= 0: burst = int(cfg.burst)
	burst -= 1; shots_left -= 1; rounds += 1; fire_t = cfg.rate if burst > 0 else cfg.gap * randf_range(0.8, 1.3)
	var p := foe; var m := muzzle_pos(); var o := eye() + fwd() * 0.2
	flinch = 0.35
	Sfx.shot(gunk.sound, m, 4.0, randf_range(0.94, 1.05), Game.me.muffled(position)); Game.me.muzzle_flash(m); spit(info.weapon)
	Game.me.alarm()
	var tgt := p.position + Vector3(0, 0.95 if p.crouched else 1.3, 0) if at == Vector3.INF else at + Vector3(randfn(0, 0.3), 1.2, randfn(0, 0.3))
	var sp: float = cfg.spread * Game.D.spread * spread_k * (1.35 if p.moving() or at != Vector3.INF else 1.0) * (1.0 + pin * 0.6)
	var dir := (tgt - o).normalized(); dir = (dir + Vector3(randfn(0, sp), randfn(0, sp), randfn(0, sp)) * 0.7).normalized()
	Game.me.bullet(o, dir, self)

# ---------- giving up ----------
func shouted_at(from: Vector3, aimed: bool, weight := 1.0) -> void:
	if not active() or shout_cd > 0.0: return
	if info.has("civ") and Game.me.snipe == null: errand = Vector3.INF; give_up(); return
	shout_cd = 0.9
	if st == S.HOLD and stun <= 0.0: # already facing each other: words add up instead of a coin toss
		pressure += 0.36 * maxf(0.15, 1.15 - courage) * (1.0 if aimed else 0.35) * weight * (1.2 if Game.me.alone(self) else 1.0) * Game.D.yield; nerve += 0.4; return
	var ch := 0.42 - courage * 0.7
	if st != S.FIGHT: ch += 0.12
	elif tac in ["hide", "move", "flee"]: ch -= 0.15
	if not sees and st != S.HOLD: ch -= 0.2
	ch *= Game.D.yield
	if fwd().angle_to(from - position) > 1.4: ch += 0.15
	if stun > 0.0: ch += 0.5
	if hp < cfg.hp: ch += 0.25
	if reload_t > 0.0: ch += 0.3
	if tac == "grab": ch += 0.35
	if tac in ["dark", "blind"]: ch += 0.1
	if aimed: ch += 0.12
	ch -= 0.0 if Game.me.alone(self) else 0.12
	if Game.rng.randf() < ch * weight: give_up()
	elif stun <= 0.0 and st != S.FIGHT: last_seen = from; _start_hold()

func give_up() -> void:
	Game.me.leave_scout(self); st = S.GIVEUP; stun = 0.0; pose = "up"; speed = 0.0; path = []; react = 1.3; fake_t = Game.T.fake_delay; look_yaw = 0.0; yaw_want = _yaw_to(foe.position)
	shock = false
	if fake: _hide_gun()
	else: _drop()
	reload_t = 0.0; alone_t = 0.0
	if cfg.has("quit") or cfg.has("unarmed"): say("quit", 2, 4.0, true)
	else: say("give", 2, 4.0, true)
	Game.me.on_give_up(self)

func _hide_gun() -> void:
	## tucks the pistol away instead of dropping it: the tell is that no gun hits the floor
	if weapon: weapon.visible = false

func _giveup(dt: float) -> void:
	react -= dt
	if react <= 0.0 and pose == "up": pose = "kneel_up"
	if relapse and pose == "kneel_up" and gassed <= 0.0: # nobody looks: the weapon is so near
		if (Engine.get_physics_frames() + get_index()) % 10 == 0:
			alone_t = 0.0 if _watched() else alone_t + dt * 10.0
			if alone_t > 3.2: var q := Game.me.props.gun_for(self, 4.5); relapse = false; if not q.is_empty(): _go_grab(q)
	if fake and pose == "kneel_up":
		var p := foe
		if sham and (p.position.distance_to(position) > 6.5 or not Game.me.clear(eye(), p.head())): return
		if not _watched(): fake_t -= dt * (1.6 if sham and p.position.distance_to(position) < 3.0 else 1.0)
		nod_tell()
		if fake_t <= 0.0:
			fake = false; if weapon: weapon.visible = true
			st = S.FIGHT; tac = "stand"; shots_left = int(cfg.burst); pose = "aim"; react = 0.55; last_seen = p.position; spread_k = 1.2; say("trick", 1, 4.0, true); Game.me.sub("Er hat noch eine Waffe!")

func _watched() -> bool: return Game.me.officers().any(func(o): return o.aim_dir().angle_to(eye() - Vector3(0, 0.5, 0) - o.head()) < 0.35 and Game.me.clear(o.head(), eye()))
func nod_tell() -> void: look_yaw = sin(Game.me.time * 2.4) * 0.45

func cuff() -> void:
	st = S.CUFFED; stun = 0.0; pose = "cuffed"; fake = false; speed = 0.0; look_yaw = 0.0
	if weapon: weapon.visible = true; _drop()
	Sfx.at("zip", position + Vector3.UP * 0.6, 2.0)

# ---------- getting hit ----------
## nearest body part hit by a ray: {t, part} or empty
func hit_test(o: Vector3, d: Vector3, reach := 160.0) -> Dictionary:
	if st == S.DEAD: return {}
	if (position + Vector3(0, 0.9, 0) - o).cross(d).length() > 1.4: return {}
	var best := {}
	var h := head_pos()
	for q in [["head", h, h + Vector3(0, 0.03, 0), 0.125], ["torso", bone("hips"), bone("neck"), 0.185], ["leg", bone("upleg_L"), bone("loleg_L"), 0.1], ["leg", bone("upleg_R"), bone("loleg_R"), 0.1], ["leg", bone("loleg_L"), bone("foot_L"), 0.08], ["leg", bone("loleg_R"), bone("foot_R"), 0.08]]:
		var cp := Geometry3D.get_closest_points_between_segments(o, o + d * reach, q[1], q[2])
		if cp[0].distance_to(cp[1]) < q[3]:
			var t: float = (cp[0] - o).dot(d) - float(q[3]) * 0.6
			if best.is_empty() or t < best.t: best = {"t": t, "part": q[0]}
	return best

func damage(amount: float, part: String, dir: Vector3) -> void:
	if done(): return
	if part == "torso" and armor > 0 and amount < 2.5:
		armor -= 1; amount *= 0.15; Sfx.at("armor", position + Vector3.UP, 2.0)
	else: Sfx.at("flesh", position + Vector3.UP, 0.0)
	if part == "head": amount = 99.0 if amount >= cfg.head * 0.65 else amount * 1.5
	elif part == "torso": amount *= Game.T.torso_mul
	elif part == "leg": amount *= Game.T.leg_mul
	hp -= amount; burst = 0; fire_t = maxf(fire_t, 0.45); flinch = 1.0
	lawful = st in [S.FIGHT, S.SUSPECT, S.HOLD] or (st == S.IDLE and weapon != null)
	if weapon == null: lawful = st == S.FIGHT and tac == "grab" # nothing in his hands
	if st == S.GIVEUP: lawful = false
	if by_own: lawful = true
	if hp <= 0.0:
		st = S.DEAD; pose = "dead"; stun = 0.0; speed = 0.0; death_dir = 1.0 if dir.dot(fwd()) < 0.0 else -1.0
		if part != "head" and randf() < 0.5: say("hurt", 2, 1.0, true)
		Sfx.at("fall", position, -2.0)
		if weapon: weapon.visible = true; _drop()
		Game.me.on_down(self)
	else:
		say("hurt", 2, 3.0, true)
		if st != S.GIVEUP:
			var far := Game.across(position, foe.position) # nobody gives up to a man he cannot see over there
			if randf() < 0.55 - courage * 0.5 and not far: give_up()
			else:
				_enter_fight(0.9, _guess(1.0 + position.distance_to(foe.position) * 0.12)); tac = "cover"
				if far and cry <= 0.0 and not Game.me.alarm_on: cry = Game.T.sniper.cry # hit and alive: he shouts

func flashed(t: float) -> void:
	if done(): return
	stun = t; if active(): st = S.FIGHT; tac = "cover"
	say("blind", 2, 3.0, true)
