# PROTOTYPE - NOT FOR PRODUCTION
class_name Ally
extends Mate
## A man of the platoon that attacks beside the officer: goes from cover to cover with his squad, lays fire, or looks after the wounded.
## Where he goes is decided by Platoon; here is how he gets there and what he does on the way.

var squad := 0
var medic := false
var spot := Vector3.INF      ## his place in the present bound
var out := Vector3.FORWARD   ## where the enemy is believed to be, seen from there
var patient = null           ## a Mate, or the player
var work := -1.0             ## seconds of treatment so far, below 0: not there yet
var smokes := 2
var _acc := 0.0
var _every := 0
var _halt := 0.0             ## stopped on the way to shoot
var _way: PackedVector3Array = []
var _wi := 0
var _smoke_cd := 0.0
var _said := false
var _jam := 0.0

func init_ally(i: int, sq: int, p: Vector3, yaw: float, doc: bool) -> void:
	idx = i % 3; squad = sq; medic = doc; call_name = "Sanitäter" if doc else ["Brandt", "Vogt", "Lang", "Jansen", "Roth", "Seidel", "Kranz", "Thoma", "Ebert", "Falk"][i % 10]
	var c: Dictionary = Game.T.mates; hp = c.hp; armor = int(Game.T.war.ally_armor); darts = 0; gun_kind = "mp45" if doc else "mg" if i % 4 == 3 else "rifle"; think_gap = 0.3
	setup("sani" if doc and LOOK.has("sani") else "kamerad_b" if LOOK.has("kamerad_b") and i % 2 else "kamerad"); var w := GameAssets.gun({"rifle": "rifle", "mg": "mg", "mp45": "mp45"}[gun_kind]); GameAssets.dress(w); var big := w.find_child("magbig", true, false) as Node3D; if big: big.visible = false
	arm(w, false, Vector3(0, 0.03, TIPS.get(gun_kind, -0.55))); short = doc; if doc and ResourceLoader.exists("res://assets/models/prop_medbag.glb"): wear("medbag")
	mag = full(); scale = Vector3.ONE * lerpf(0.96, 1.03, fposmod(i * 0.618, 1.0)); position = Game.on_ground(p); _yaw = yaw; face = yaw; rotation.y = yaw; _think = i * 0.04
	for m in meshes: m.set_instance_shader_parameter("dye", Vector3.ONE * lerpf(0.9, 1.08, fposmod(i * 0.37, 1.0)))

func chief() -> Node: return Game.me.war.men

func _physics_process(dt: float) -> void:
	if Game.me == null: return
	_acc += dt; _every -= 1; if _every > 0: return
	var far := position.distance_to(Game.me.player.position); _every = 1 if far < 22.0 or not alive() and bleed > 0.0 else 2 if far < 60.0 else 3; dt = _acc; _acc = 0.0
	super(dt)

## sent to a new place; the way is looked up once
func send(to: Vector3, look: Vector3) -> void:
	spot = to; out = look; _way = Game.me.find_path(position, to, true); _wi = 1 if _way.size() > 1 else 0; _halt = 0.0; _jam = 0.0
func there() -> bool: return _wi >= _way.size()

func _field(dt: float) -> void:
	_halt -= dt; _smoke_cd -= dt
	if medic and _tend(dt): return
	if tended: _stay(dt); pose = "low"; crouched = true; return
	if not there():
		var hot_ := thr != null and thr.st == Enemy.S.FIGHT
		if hot_ and _halt <= -4.5 and thr.position.distance_to(position) < 45.0 and not medic: _halt = randf_range(1.2, 2.4) # a short halt, a few rounds, on
		if _halt > 0.0 and hot_: _engage(dt); return
		_walk_on(dt, 4.5 if Game.me.alarm_on else 2.5); return
	if spot != Vector3.INF and War.flat(position, spot) > 1.6 and _duck <= 0.0: send(spot, out); return
	if medic and (thr == null or thr.position.distance_to(position) > 22.0): _stay(dt); pose = "low"; crouched = true; _yaw = atan2(-out.x, -out.z); return
	face = atan2(-out.x, -out.z); _engage(dt)

func _walk_on(dt: float, v: float) -> void:
	while _wi < _way.size() and War.flat(_way[_wi], position) < 0.25: _wi += 1
	if _wi >= _way.size(): _stay(dt); return
	var t := _way[_wi]; var w := Vector3(t.x - position.x, 0, t.z - position.z).normalized(); var g := Game.me
	var dr := g.door_near(position + w * 0.55, 0.7); if dr and not dr.is_open(): dr.set_open(true); g.noise(dr.mid, 2.0)
	if dr and dr.amount < 0.5: speed = 0.0; vel = Vector3.ZERO; _yaw = _to(t); pose = "ready"; return
	if _gives_way(position + w * 0.3, dt): _stay(dt); pose = "ready"; return
	vel = vel.lerp(w * v, 1.0 - exp(-dt * 8.0)); speed = vel.length(); var n := position + vel * dt; var was := position
	if g.walkable(n) or not g.walkable(position): position = n
	else: position += w * v * dt
	pose = "ready"; aim_pitch = 0.0; _yaw = _to(t + w * 0.4); _apart(dt)
	_jam = _jam + dt if was.distance_to(position) < v * dt * 0.2 else 0.0; if _jam > 2.5: _way = PackedVector3Array(); _jam = 0.0

# ---------- the medic ----------
## true while he has somebody to look after
func _tend(dt: float) -> bool:
	var g := Game.me; var c := chief()
	if patient != null and not c.needs(patient): _let_go()
	if patient == null: patient = c.next_patient(self); _said = false; work = -1.0; if patient != null: _way = PackedVector3Array(); _re = 0.0
	if patient == null: return false
	var me_: bool = patient == g.player; var at: Vector3 = patient.position; var d := War.flat(at, position)
	if not _said and d < 60.0: _said = true; c.talk(self, ("sani_you%d" % int(g.player.alive())) if me_ else "sani_come%d" % (randi() % 2), "" if not me_ else "Ich versorge dich. Bleib in Deckung." if g.player.alive() else "Bleib liegen, ich bin gleich bei dir!")
	if d < 1.25:
		_stay(dt); pose = "tend"; crouched = true; _yaw = _to(at); aim_pitch = 0.0
		if work < 0.0: work = 0.0; Sfx.at("bandage%d" % (randi() % 3), at + Vector3(0, 0.5, 0), 0.0); if randf() < 0.6: c.talk(self, "sani_work%d" % (randi() % 2), "")
		var hold_still: bool = not me_ or not patient.moving(); if not me_: patient.tended = true
		if hold_still: work += dt
		if work >= c.need_time(patient): c.healed(self, patient); _let_go()
		return true
	if not me_: patient.tended = false
	work = maxf(-1.0, work - dt * 2.0) if work >= 0.0 and d > 2.2 else work
	_re -= dt
	if _re <= 0.0 or there(): _re = 1.2; _way = g.find_path(position, g.free_pos(at + (position - at).normalized() * 0.8), true); _wi = 1 if _way.size() > 1 else 0
	if _way.is_empty(): c.give_up_on(self, patient); _let_go(); return false
	if smokes > 0 and _smoke_cd <= 0.0 and d < 16.0 and not (me_ and g.player.alive()): # into the line of fire, never into the enemy's face only
		var th: Vector3 = c.nearest_mark(at, 75.0); _smoke_cd = 4.0
		if th != Vector3.INF and g.clear(at + Vector3(0, 0.9, 0), th + Vector3(0, 1.3, 0)): smokes -= 1; _smoke_cd = 22.0; var u := Vector3(th.x - at.x, 0, th.z - at.z).normalized(); g.props.smoke(at + u * 4.5, 5.0, 24.0); Sfx.at("hiss", at + u * 4.5, 2.0)
	_walk_on(dt, 5.0); return true

func _let_go() -> void:
	if patient is Mate and is_instance_valid(patient): patient.tended = false
	patient = null; work = -1.0; _way = PackedVector3Array()
func _fall() -> void: _let_go(); super()
