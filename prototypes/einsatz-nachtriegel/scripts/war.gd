# PROTOTYPE - NOT FOR PRODUCTION
class_name War
extends Node
## A platoon takes a town: wood, trench, outskirts, main street, market square. One part after the other falls, the enemy
## falls back, strikes back, and holds the next line. Places come from data/front.json (made with the map).

static var file := "res://data/front.json" ## dev: another place
var g: Game
var D := {}
var sectors: Array = []      ## {id, name, st: wait / now / taken, foes, hold, r, line, src}
var i := 0
var last := 0
var nests: Array = []        ## {pos, yaw, arc, sector, node, gun, man, dead, cd}
var targets: Array = []      ## {type, pos, sector, node, st}
var boxes: Array = []        ## {pos, node, used}: ammunition and plates at taken places
var flag := {}
var glints: Array = []
var dangers: Array = []
var down := 0                ## enemies out of action
var wood := 0                ## hits of the long rifle
var hold_t := -1.0           ## a counterattack is on or about to come
var known := Vector3.ZERO    ## where they believe him to be
var known_t := 99.0
var men: Platoon = null      ## the platoon that attacks with him
var _queue: Array = []
var _tracked: Array = []
var _say: Array = []
var _n := 0
var _fire_t := 9.0           ## seconds since his last loud shot
var _throw_t := 0.0
var _told := {}
var _end := -1.0
var _wind := Vector3.ZERO
var _begin := Vector3.ZERO
var _hill := 0.0
var _mood := 0.0

static func data() -> Dictionary: return JSON.parse_string(FileAccess.get_file_as_string(file))
static func v3(a: Array) -> Vector3: return Game.on_ground(Vector3(a[0], 0, a[1]))
static func flat(a: Vector3, b: Vector3) -> float: return Vector2(a.x - b.x, a.z - b.z).length()

func setup(gm: Game, m: Dictionary) -> void:
	g = gm; D = data(); i = int(m.war.from); last = int(m.war.to); _wind = Vector3(randf_range(0.4, 2.4), 0, 0).rotated(Vector3.UP, randf() * TAU)
	for k in D.sectors.size():
		var s: Dictionary = D.sectors[k]; sectors.append({"id": s.id, "name": s.name, "st": "taken" if k < i else "wait", "foes": [], "n": 0, "hold": v3(s.hold), "r": float(s.hold[2]), "line": float(s.line), "src": s})
	if i > 0: var h: Vector3 = sectors[i - 1].hold; m.start = [h.x, h.z, 0.0]
	else: var q: Array = D.starts[randi() % D.starts.size()]; m.start = q
	_begin = v3(m.start)

## the men of the first part are there from the beginning, the others come while nobody is near
func begin() -> void:
	for t in D.get("targets", []):
		var k := _index(t.sector); if k < i or k > last: continue
		var n := _model({"gun": "prop_gun", "radio": "prop_radio_mil", "depot": "prop_depot"}[t.type], v3([t.pos[0], t.pos[2]]) if is_zero_approx(t.pos[1]) else Vector3(t.pos[0], t.pos[1], t.pos[2]), deg_to_rad(t.pos[3])); targets.append({"type": t.type, "pos": n.position, "sector": k, "node": n, "st": "open"})
		_solid(n, {"gun": Vector3(1.7, 1.3, 2.6), "radio": Vector3(0.7, 0.8, 0.5), "depot": Vector3(2.4, 1.3, 1.8)}[t.type])
	for k in range(i, last + 1):
		for q in D.sectors[k].mg:
			var p := v3(q); var y := deg_to_rad(q[2]); var n := _model("prop_mg_nest", p + Vector3(-sin(y), 0, -cos(y)) * 0.75, y); var gun := n.find_child("gun", true, false) as Node3D
			nests.append({"pos": p, "yaw": y, "arc": deg_to_rad(q[3] * 0.5), "sector": k, "node": n, "gun": gun, "man": null, "dead": false, "cd": 0.0})
	if last == sectors.size() - 1 and D.has("flag"): var f: Array = D.flag; flag = {"pos": Vector3(f[0], f[1], f[2]), "node": _model("prop_flag", Vector3(f[0], f[1], f[2]), 0.0), "up": 0.0, "done": false}; var c = flag.node.find_child("cloth", true, false); flag.cloth = c; if c: c.visible = false; flag.top = c.position.y
	_fill(i); for d in _queue: _spawn(d)
	_queue = []; if i < last: _fill(i + 1)
	sectors[i].st = "now"

func _index(id: String) -> int:
	for k in D.sectors.size(): if D.sectors[k].id == id: return k
	return 0
func _model(n: String, p: Vector3, yaw: float) -> Node3D:
	var f := "res://assets/models/%s.glb" % n; var q: Node3D
	if ResourceLoader.exists(f): q = (load(f) as PackedScene).instantiate(); GameAssets.dress(q)
	else: q = Node3D.new(); var mi := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(1, 0.9, 0.5); mi.mesh = b; mi.position.y = 0.45; q.add_child(mi)
	g.add_child(q); q.position = p; q.rotation.y = yaw; GameAssets.set_probe(q, GameAssets.light_at(p + Vector3(0, 0.6, 0))); return q
func _solid(n: Node3D, size: Vector3) -> void:
	var b := StaticBody3D.new(); b.collision_layer = Game.LEGS; b.collision_mask = 0; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = size; c.shape = s; c.position.y = size.y * 0.5; b.add_child(c); n.add_child(b); Game.exact(n)

## who defends a part: guns, marksmen, grenadiers, an officer, riflemen, patrols
func _fill(k: int) -> void:
	var s: Dictionary = D.sectors[k]; var n := roundi(float(Game.T.war.counts[k]) * float(g.mission.war.get("foes", 1.0)) * [0.8, 1.0, 1.25][Game.foes]); sectors[k].n = 0
	var add := func(d: Dictionary): d.sector = k; _queue.append(d); sectors[k].n += 1
	for q in nests: if q.sector == k: add.call({"kind": "mg", "weapon": "mg", "role": "mg", "pos": [q.pos.x, q.pos.z, rad_to_deg(q.yaw)], "seat": q})
	var P: Array = s.perch.duplicate(); P.shuffle()
	for q in P.slice(0, [1, 1, 2, 2, 2][k] + int(Game.foes == 2) + int(g.mission.war.get("scharf", 0))): add.call({"kind": "scharf", "weapon": "sr", "role": "scharf", "pos": [q[0], q[2], q[3]], "perch": q})
	var R: Array = s.get("routes", []).duplicate(); R.shuffle()
	for q in R.slice(0, 2): for j in 2: var w: Array = q.map(func(c): return [c[0] + j * 1.3, c[1] + j * 0.8, c[2] if c.size() > 2 else 4.0]); add.call({"kind": "soldat", "weapon": "ak", "pos": [w[0][0], w[0][1], 0], "route": w})
	var F: Array = s.foes.duplicate(); F.shuffle()
	F = F.filter(func(p): return flat(Vector3(p[0], 0, p[1]), _begin) > 42.0 and nests.all(func(q): return flat(Vector3(p[0], 0, p[1]), q.pos) > 1.4))
	if P.is_empty(): for j in 1 + int(g.mission.war.get("scharf", 0)): if F.size() > 6: add.call({"kind": "scharf", "weapon": "sr", "role": "scharf", "pos": F.pop_back()}) # no high place here: from among the others
	var kinds := ["offizier", "grenadier", "grenadier", "veteran", "soldat", "soldat", "soldat", "veteran", "grenadier"]
	for j in maxi(0, mini(n - int(sectors[k].n), F.size())): var kd: String = kinds[j % kinds.size()]; add.call({"kind": kd, "weapon": "pistol" if kd == "offizier" else ["ak", "ostgewehr", "ak", "kampf"][randi() % 4], "role": {"offizier": "off", "grenadier": "gren"}.get(kd, ""), "pos": F[j]})

func _spawn(d: Dictionary) -> Soldier:
	var e := Soldier.new(); g.add_child(e); e.init_enemy(d); g.enemies.append(e); sectors[d.sector].foes.append(e); e.set_light(GameAssets.light_at(e.position + Vector3(0, 0.9, 0)) * 1.15); _rest_one(e); return e

## once the walls stand: nobody looks at the place where he starts
func settle() -> int:
	var p := g.player; var ok := func(q: Vector3) -> bool: return g.enemies.all(func(e): return flat(e.position, q) > 150.0 or not g.clear(q + Vector3(0, 1.6, 0), e.position + Vector3(0, 1.6, 0)))
	if ok.call(p.position): return 0
	for k in 160:
		var a := k * 2.4; var r := 1.5 + sqrt(k) * 2.2; var q := g.free_pos(p.position + Vector3(cos(a), 0, sin(a)) * r); if q.z < p.position.z - 12.0 or not ok.call(q) or g.find_path(p.position, q).is_empty(): continue
		for m in men.men: m.position = g.free_pos(q + m.position - p.position)
		for s in men.squads: s.at = q
		p.position = q; p._pp = q; p._pc = q; g._home = q; for m in g.team.alive(): m.position = g.team._beside(q, Vector3([-1.6, 1.6, 0.0][m.idx], 0, [1.2, 1.4, 2.4][m.idx]))
		return 1
	return -1

# ---------- what they know ----------
func wind(_p: Vector3) -> Vector3: return _wind * (1.0 + 0.25 * sin(g.time * 0.7))
func fired(quiet: bool) -> void: if not quiet: _fire_t = 0.0
func on_alarm() -> void: known = g.player.position; known_t = 0.0
## about where he is, never exactly
func guess(off: float) -> Vector3: var p := known if known != Vector3.ZERO else g.player.position; return Game.on_ground(p + Vector3(randfn(0, off), 0, randfn(0, off)) * 0.6)
func call_out(src: Enemy) -> void:
	known = src.last_seen; known_t = 0.0
	for e in g.enemies:
		if e != src and not e.asleep and e.active() and e.st != Enemy.S.FIGHT and e.position.distance_to(src.position) < 38.0:
			e.last_seen = src.last_seen + Vector3(randfn(0, 2), 0, randfn(0, 2)); e.meter = 0.6; e._heard_t = 9.0; e.dug = true; e.path = []; e.goal = Vector3.INF; e.react = randf_range(0.3, 1.2); e.tac = "stand"; if e.st == Enemy.S.IDLE: e.st = Enemy.S.SUSPECT
## 0 = nothing to see, 1 = a man in the open
func exposure(p: Node3D) -> float:
	var low: bool = p.head().y - p.position.y < 1.3; var flat_: bool = p.head().y - p.position.y < 0.7; var x := 0.24 if flat_ else 0.55 if low else 1.0
	if GameAssets.in_bush(p.position): x *= 0.25 if low else 0.6
	elif GameAssets.in_grass(p.position): x *= 0.45 if low else 0.8
	if p.moving(): x *= 1.25
	if p == g.player:
		if g.player.sprinting: x *= 1.35
		if _fire_t < 2.0: x = maxf(x, 0.55) # the flash and the dust give him away
	return x
## the ground a machine gun should cover now, or INF
func barrage(e: Soldier) -> Vector3:
	if not g.alarm_on or e.sector != i: return Vector3.INF
	var l := men.alive(); var m = l[randi() % l.size()] if not l.is_empty() else null; var other: bool = m != null and (known_t > 25.0 or randf() < 0.6); if not other and known_t > 25.0: return Vector3.INF
	var at := guess(6.0) if not other else Game.on_ground(m.position + Vector3(randfn(0, 5.0), 0, randfn(0, 5.0))); var d := flat(at, e.position); if d < 8.0 or d > float(Game.T.war.see_mg) or absf(angle_difference(e.seat.yaw, e._yaw_to(at))) > e.seat.arc: return Vector3.INF
	return at
func may_throw() -> bool:
	if _throw_t > 0.0: return false
	_throw_t = 5.0; return true
func track(b: RigidBody3D, t: float) -> void: _tracked.append({"b": b, "t": t})

# ---------- frame ----------
func _living(k: int) -> Array: return sectors[k].foes.filter(func(e): return e.active())
func tick(dt: float) -> void:
	men.tick(dt); _n += 1; known_t += dt; _fire_t += dt; _throw_t -= dt; var p := g.player
	if not _queue.is_empty() and _n % 5 == 0: _spawn(_queue.pop_front())
	if _n % 9 == 0: _rest()
	if _n % 30 == 0: _guns(); _air()
	for e in g.enemies: if e.sees and e.foe == p: known = p.position; known_t = 0.0
	_warn(dt); _flag(dt)
	if _n % 15 == 0: _advance(0.25)
	for q in nests: if q.gun and q.man and is_instance_valid(q.man) and q.man.active() and flat(q.man.position, q.pos) < 0.6: q.gun.global_rotation = Vector3(q.man.aim_pitch if q.man.pose == "aim" else -0.1, q.man.rotation.y, 0)
	if not _say.is_empty() and g.voice_t <= 0.0: g.voice_t = 3.4; g.hq(_say.pop_front())
	if _end > 0.0: _end -= dt; if _end <= 0.0: g.finish(true, "")

## far from everything they stand still and cost nothing
func _rest_one(e: Soldier) -> void:
	if e.st == Enemy.S.DEAD: return
	var far := flat(e.position, g.player.position) > (190.0 if e.role in ["mg", "scharf"] else float(Game.T.war.sleep)) or e.sector > i and e.role == ""
	if e.sector > i + 1 or e.sector > i and flat(e.position, g.player.position) > 130.0: far = true
	if far and e.errand != Vector3.INF: far = false
	if far == e.asleep: return
	e.asleep = far; e.process_mode = Node.PROCESS_MODE_DISABLED if far else Node.PROCESS_MODE_INHERIT
func _rest() -> void: for e in g.enemies: _rest_one(e)

## a gun without a man: somebody near takes over after a while
func _guns() -> void:
	for q in nests:
		if q.dead or q.sector > i or q.man and is_instance_valid(q.man) and q.man.active(): q.cd = randf_range(7.0, 13.0); continue
		q.cd -= 0.5; if q.cd > 0.0: continue
		var best: Soldier = null; var bd := 17.0
		for e in sectors[q.sector].foes: if e.active() and e.role in ["", "gren"] and not e.asleep and not e.pinned() and e.errand == Vector3.INF and e.weapon: var d := flat(e.position, q.pos); if d < bd: bd = d; best = e
		q.cd = 4.0; if best == null: continue
		best.seat = q; q.man = best; best.role = "mg"; best.cfg.merge({"mg": 1, "mag": 70, "rate": 0.085, "spread": 0.03}, true); best.ammo = 50; best.path = []; best.shots_left = 0; best.st = Enemy.S.FIGHT; best.cover = Vector3.INF

func _strength(k: int) -> float: return float(_living(k).size() + _queue.filter(func(d): return d.sector == k).size()) / maxf(1.0, sectors[k].n)
func _advance(dt: float) -> void:
	if _end > 0.0 or i > last: return
	var s: Dictionary = sectors[i]; var p := g.player.position; var left := _living(i); var at: bool = flat(p, s.hold) < s.r + 2.0
	if hold_t >= 0.0: # they strike back
		hold_t -= dt; var wave := left.filter(func(e): return e.info.has("wave"))
		if not s.has("came") and hold_t < 38.0: s.came = true; _counter()
		elif s.has("came") and (wave.is_empty() and _queue.is_empty() or hold_t <= 0.0): hold_t = -1.0; for e in wave: _fall_back(e)
		if hold_t < 0.0: _taken()
		return
	if not s.has("near") and p.z < s.line + 14.0: # first sight of the next line
		s.near = true; if s.id == "graben": _say.append("war_trench")
	var part := _strength(i)
	if part < 0.34 and not s.has("broke"): # most are gone: the rest fall back to the next line
		s.broke = true; var run := left.filter(func(e): return e.role != "scharf" and not e.pinned() or randf() < 0.4)
		if i < last and not run.is_empty(): _say.append("war_back"); run[0].say("w_back", 1, 6.0, true); for e in run: _fall_back(e)
	var close := left.filter(func(e): return flat(e.position, s.hold) < s.r + 7.0 and e.role != "scharf")
	_near = close
	var round_ := left.filter(func(e): return flat(e.position, s.hold) < 42.0 and e.role != "scharf").size() # the crews far out on the wings do not hold this place
	if not at and flat(p, s.hold) < 45.0 and men.alive().filter(func(m): return flat(m.position, s.hold) < s.r + 2.0).size() >= 3: at = true # the platoon holds it for him
	if at and ((part < 0.5 or part < 0.8 and round_ <= 2) and close.is_empty() or left.is_empty()):
		if s.id in ["graben", "strasse"] and int(Game.T.war.counter) > 0 and not s.has("came"): hold_t = 46.0; g.sub("Stellung genommen. Rechne mit einem Gegenangriff."); Sfx.ui("v/rep_taken", -3.0); g.voice_t = 2.4; _supply(s)
		else: _taken()

func _fall_back(e: Soldier) -> void:
	if i >= last: return
	e.back = true; if not e.seat.is_empty(): e.seat.man = null; e.seat = {}
	e.role = "" if e.role == "mg" else e.role; sectors[i].foes.erase(e); e.sector = i + 1; sectors[i + 1].foes.append(e); sectors[i + 1].n += 1; if e.perch != Vector3.INF: return
	var F: Array = sectors[i + 1].src.foes; e.go(g.free_pos(v3(F[randi() % F.size()])), e.cfg.speed * 1.5)

func _counter() -> void:
	_say.push_front("war_counter"); var s: Dictionary = sectors[i]; var L: Array = s.src["in"].filter(func(q): return flat(v3(q), g.player.position) > 24.0 and not g.clear(g.player.head(), v3(q) + Vector3(0, 1.5, 0)))
	if L.is_empty(): L = s.src["in"]
	var a := v3(L[randi() % L.size()]); Sfx.at("whistle_attack", a + Vector3(0, 1.6, 0), 14.0); var n := int(Game.T.war.counter) + Game.foes
	for j in n:
		var at := g.free_pos(a + Vector3(randf_range(-3, 3), 0, randf_range(-3, 3))); var e := _spawn({"kind": ["soldat", "veteran", "soldat", "grenadier"][j % 4], "weapon": "ak", "pos": [at.x, at.z, 180], "wave": true, "late": true, "sector": i}); sectors[i].n += 1
		Twist.send(e, s.hold + Vector3(randf_range(-5, 5), 0, randf_range(-5, 5)))

func _supply(s: Dictionary) -> void:
	if s.has("box"): return
	s.box = true; var at := g.free_pos(s.hold + Vector3(randf_range(-2, 2), 0, randf_range(-1, 2))); boxes.append({"pos": at, "node": _model("prop_ammo", at, randf() * TAU), "used": false}); g.art.more()
	var gone := g.team.mates.filter(func(m): return not m.alive()) # one man from the rear closes the gap
	men.refill(); gone = gone.filter(func(m): return m.bleed <= 0.0); if not gone.is_empty(): g.team.join(gone[0], g.free_pos(g.player.position + Vector3(0, 0, 5)))

func _taken() -> void:
	var s: Dictionary = sectors[i]; _supply(s)
	if i == last:
		if not flag.is_empty() and not flag.done:
			s.flag = true; if not _told.has("flag"): _told.flag = true; g.sub("Der Platz ist frei. Hisse die Fahne.")
		else: s.st = "taken"; _finish()
		return
	s.st = "taken"; if s.id not in ["graben", "strasse"]: Sfx.ui("v/rep_taken", -3.0); g.voice_t = 2.4; g.sub("Stellung genommen. Wir rücken vor.")
	_say.append({"wald": "war_wood", "graben": "war_trench_ok", "rand": "war_edge_ok", "strasse": "war_street_ok"}.get(s.id, "war_wood")); i += 1; sectors[i].st = "now"; if i < last: _fill(i + 1)
	g.alarm_on = g.enemies.any(func(e): return e.st == Enemy.S.FIGHT and not e.asleep)
func _finish() -> void: if _end < 0.0: _end = 4.5; _say = ["war_done"] if last == sectors.size() - 1 else []; if last < sectors.size() - 1: g.hq("done")

# ---------- things to do by hand ----------
func uses() -> Array:
	var p := g.player.position; var l := []
	for b in boxes: if not b.used and flat(p, b.pos) < 1.9 and short(): l.append({"k": "supply", "t": "MUNITION UND PLATTEN", "o": b, "d": 1.6})
	if sectors[i].has("flag") and not flag.done and flat(p, flag.pos) < 2.4: l.append({"k": "flag", "t": "FAHNE HISSEN", "o": flag, "d": 3.0})
	for t in targets: if t.st == "open" and flat(p, t.pos) < 2.7 and g.player.charges > 0: l.append({"k": "blow", "t": "LADUNG SETZEN", "o": t, "d": 1.8})
	return l
func short() -> bool:
	var p := g.player; return p.armor < int(Game.T.war.armor) or p.frags < int(Game.T.war.frags) or p.smokes < int(Game.T.war.smokes) or p.slots.any(func(k): return k != "des" and p.guns[k].mags < int(p.W[k].mags) - 1)
func on_use(u: Dictionary) -> void:
	var p := g.player
	match u.k:
		"supply":
			u.o.used = true; Sfx.ui("gun_safe", 0.0); p.armor = int(Game.T.war.armor); p.frags = int(Game.T.war.frags); p.smokes = int(Game.T.war.smokes); p.charges = maxi(p.charges, 2); g.sub("Munition, Granaten und Platten aufgefüllt.")
			for k in p.slots: if k != "des": p.guns[k] = {"n": int(p.W[k].mag), "mags": int(p.W[k].mags) - 1}
			for m in g.officers(): if m != p: m.armor = int(Game.T.mates.armor)
		"flag": flag.done = true; flag.up = 0.001; Sfx.at("flag", flag.pos + Vector3(0, 3, 0), 6.0); if flag.cloth: flag.cloth.visible = true
		"blow":
			p.charges -= 1; u.o.st = "set"; g.sub("Ladung sitzt! Zurück!"); Sfx.ui("v/cop_charge", -4.0); _tracked.append({"at": u.o.pos, "t": 6.0})
			for k in 6: Sfx.at("charge_beep", u.o.pos + Vector3.UP, 0.0, 1.0 + 0.1 * k); await get_tree().create_timer(1.0, false).timeout; if g.over: return
			_destroy(u.o)
func _flag(dt: float) -> void:
	if flag.is_empty() or not flag.done or flag.up >= 1.0: return
	flag.up = minf(1.0, flag.up + dt / 3.5)
	if flag.cloth: flag.cloth.position.y = lerpf(2.2, flag.top, smoothstep(0.0, 1.0, flag.up))
	if flag.up >= 1.0: sectors[i].st = "taken"; _finish()

func _destroy(t: Dictionary, mine := true) -> void:
	if t.st == "gone": return
	t.st = "gone"; t.node.visible = false; for c in t.node.find_children("*", "StaticBody3D", true, false): c.queue_free()
	if t.type != "radio": blast(t.pos, t.type, mine, "", t)
	_say.append("war_target"); if t.type == "gun": for k in [1.2, 2.0]: g.get_tree().create_timer(k).timeout.connect(func(): if not g.over: Sfx.at("impact", t.pos, 4.0, 0.6))

# ---------- what goes off ----------
## a shell, a grenade or a store of ammunition. Earth and walls protect: who lies in a trench survives a near one
func blast(p: Vector3, what: String, mine: bool, src := "", from := {}) -> int:
	var B: Array = Game.T.war.blast[what]; var big := what != "frag"; var o := p + Vector3(0, 0.7 if big else 0.35, 0); var n := 0; var pd := p.distance_to(g.player.position)
	_boom(p, what, pd)
	for e in g.enemies:
		if e.done() or e.asleep: continue
		var d := e.position.distance_to(p); if d > B[2]: continue
		e.pin = maxf(e.pin, 1.7 * (1.0 - d / B[2]) + 0.3)
		if d < B[1]:
			var open := g.clear(o, e.position + Vector3(0, 0.9, 0)) or g.clear(o, e.eye()); var k: float = 4.0 if d < B[0] else 2.2 * (1.0 - (d - B[0]) / (B[1] - B[0])); if not open: k *= 0.15 if d > B[0] * 0.6 else 0.7
			if k > 0.12: e.by_own = not mine; e.armor = 0 if k > 1.0 else e.armor; e.damage(k, "torso", (e.position - p).normalized()); e.by_own = false; if e.st == Enemy.S.DEAD: n += 1
		elif e.st in [Enemy.S.IDLE, Enemy.S.SUSPECT]: e.hear(g.player.position if mine else p, 400.0, true)
	for m in g.officers():
		var d: float = m.position.distance_to(p); if d > B[1]: continue
		var k: float = clampf(1.25 * (1.0 - d / B[1]), 0.0, 1.0); if not g.clear(o, m.head()) and not g.clear(o, m.position + Vector3(0, 0.4, 0)): k *= 0.12
		if k < 0.06: continue
		if m == g.player: g.player.blast_hit(k, (m.position - p).normalized())
		else: m.blast_hit(k)
	g.player.shake(clampf(1.1 * (1.0 - pd / (B[2] * 2.2)), 0.0, 1.0))
	for t in targets: if t.st != "gone" and not is_same(t, from) and flat(t.pos, p) < B[0] * 0.9 and what != "frag": g.get_tree().create_timer(0.35, false).timeout.connect(func(): _destroy(t))
	for q in nests:
		if not q.dead and flat(q.pos, p) < B[0] * 0.6 and big: q.dead = true; if q.gun: q.gun.visible = false
	return n
func _boom(p: Vector3, what: String, pd: float) -> void:
	var big := what != "frag"; var f := g._flashes[0]; f.global_position = p + Vector3(0, 1.2, 0); f.light_color = Color(1, 0.75, 0.45); f.light_energy = 26.0 if big else 12.0; f.omni_range = 22.0 if big else 10.0
	var nm := ("art_hit" if big else "frag") + ("_f" if big and pd > 45.0 else ""); var c := 3 if nm == "art_hit" else 2; var k := randi() % c; var snd := nm + ("" if k == 0 else str(k))
	g.get_tree().create_timer(maxf(0.01, pd / 343.0), false).timeout.connect(func(): Sfx.at(snd, p + Vector3(0, 1, 0), 8.0 if big else 5.0, randf_range(0.94, 1.05), false, [22.0 if big else 10.0, 0.0, 3.0]); if pd < 25.0: Sfx.ui("dirt", -4.0 - pd * 0.4))
	g.fx_blast(p, 1.0 if big else 0.42)

## glints of marksmen and what is about to go off, for the display
func _warn(dt: float) -> void:
	var pp := g.player.position; glints = []; dangers = []
	for e in g.enemies: if e is Soldier and e.aim_k > 0.12 and e.foe == g.player and e.active(): glints.append({"pos": e.eye(), "k": e.aim_k}); if e.aim_k > 0.35: _glint(e)
	if not glints.is_empty() and not _told.has("sniper"): _told.sniper = true; _say.push_front("war_sniper")
	for q in _tracked.duplicate():
		q.t -= dt; if q.t <= 0.0 or q.has("b") and not is_instance_valid(q.b): _tracked.erase(q); continue
		var at: Vector3 = q.b.global_position if q.has("b") else q.at; if flat(at, pp) < 12.0: dangers.append({"pos": at, "t": q.t, "k": "gren"}); if q.t < 2.6 and not q.has("said"): q.said = true; for m in g.team.alive(): if m.position.distance_to(at) < 14.0: m.say("gren", 1, "Granate!"); break
	for q in g.art.shells: if flat(q.pos, pp) < 32.0: dangers.append({"pos": q.pos, "t": q.t, "k": "art"})
var _gl: Array = []
func _glint(e: Soldier) -> void:
	if fmod(g.time, 0.5) > 0.16 or _n % 4: return
	var q := MeshInstance3D.new(); var m := QuadMesh.new(); var s := 0.22 + e.position.distance_to(g.player.position) * 0.012; m.size = Vector2(s, s); q.mesh = m; q.material_override = Game.flash_mat(); q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.add_child(q); q.position = e.eye() + e.fwd() * 0.6; g.get_tree().create_timer(0.09).timeout.connect(q.queue_free)
func tracer(o: Vector3, d: Vector3) -> void:
	var h := g.ray(o, o + d * 160.0, 1 | Game.GND); var far: float = 160.0 if h.is_empty() else o.distance_to(h.position); var q := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(0.035, 0.035, 3.0); q.mesh = b; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if _tm == null: _tm = StandardMaterial3D.new(); _tm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; _tm.albedo_color = Color(3.2, 1.7, 0.6); _tm.disable_fog = true
	q.material_override = _tm; g.add_child(q); q.look_at_from_position(o + d * 2.0, o + d * 5.0, Vector3.UP); var t := q.create_tween(); t.tween_property(q, "position", o + d * maxf(2.0, far - 1.0), far / 420.0); t.tween_callback(q.queue_free)
static var _tm: StandardMaterial3D

## the front never sleeps
func _air() -> void:
	var z := g.player.position.z; Sfx.loop("war_far", -13.0); Sfx.loop("forest", lerpf(-40.0, -15.0, smoothstep(190.0, 225.0, z)), false); Sfx.loop("town_fire", lerpf(-14.0, -45.0, smoothstep(120.0, 175.0, z)))
	_hill -= 0.5; if _hill <= 0.0: _hill = randf_range(6.0, 16.0); var a := randf() * TAU; Sfx.shot(["ak_f", "mgn", "rifle"][randi() % 3], g.player.position + Vector3(cos(a), 0, -absf(sin(a))) * randf_range(190.0, 260.0), -6.0)
func floor_at(p: Vector3) -> String:
	var k := "mud" if p.z > 138.0 and p.z < 206.0 else "leaf" if p.z >= 206.0 else "ground"; return k if ResourceLoader.exists("res://assets/sounds/step_%s0.wav" % k) else "ground"

func on_down(e: Enemy) -> void:
	down += 1
	for o in sectors[mini(i, sectors.size() - 1)].foes: if o != e and o.active() and not o.asleep and o.position.distance_to(e.position) < 12.0: o.courage = maxf(0.2, o.courage - 0.05); if randf() < 0.2: o.say("w_med", 1, 4.0)

# ---------- read-outs ----------
func title() -> String: return "Abschnitt %d von %d: %s" % [i - int(g.mission.war.from) + 1, last - int(g.mission.war.from) + 1, sectors[mini(i, last)].name]
var _near := []               ## who still holds the place itself
func aim_point() -> Array:
	if i > last: return []
	var s: Dictionary = sectors[i]; if s.has("flag") and not flag.done: return [flag.pos, "Fahnenmast"]
	if hold_t < 0.0 and flat(g.player.position, s.hold) < s.r + 6.0 and not _near.is_empty() and _strength(i) < 0.5: # only a few are left in here: the comrades point them out
		var e: Soldier = null; for x in _near: if is_instance_valid(x) and x.active() and (e == null or flat(x.position, g.player.position) < flat(e.position, g.player.position)): e = x
		if e: return [e.position, "Gegner"]
	return [] if flat(g.player.position, s.hold) < s.r and hold_t < 0.0 else [s.hold, s.name]
func clocks() -> Array: return [["Halten", hold_t]] if hold_t >= 0.0 else []
func calm() -> bool: return known_t > 8.0
func goal_list() -> Array:
	var s: Dictionary = sectors[mini(i, last)]; var l := [["Stellung halten" if hold_t >= 0.0 else "Fahne hissen" if s.has("flag") else "Stellung nehmen", "noch %d" % _living(i).filter(func(e): return e.role != "scharf" or not e.back).size() if hold_t < 0.0 and not s.has("flag") else "", s.st == "taken", false]]
	for t in targets: if t.sector == i: l.append([{"gun": "Geschütz sprengen", "radio": "Funkstelle zerstören", "depot": "Munitionslager sprengen"}[t.type], "", t.st == "gone", false])
	return l
func score(p: Dictionary) -> void:
	var n := last - int(g.mission.war.from) + 1; var won := sectors.filter(func(s): return s.st == "taken").size() - int(g.mission.war.from); var t := targets.filter(func(q): return q.st == "gone").size(); var lost := g.team.mates.filter(func(q): return not q.alive()).size() + g.team.fallen
	p.goals = roundi(45.0 * won / n + (10.0 * t / targets.size() if not targets.is_empty() else 10.0)); p.self = roundi(15.0 * (g.player.armor / float(Game.T.war.armor) * 0.4 + clampf(g.player.hp / 100.0, 0, 1) * 0.6)); p.team = maxi(-10, 15 - 6 * lost); p.quick = roundi(15.0 * clampf(1.6 - g._mission_t / (260.0 * n), 0.0, 1.0)) if won == n else 0
	p.arrests = 0; p.quiet = p.quick; p.report = 0; p.guns = 0; p.bad = -5 * g.friendly
func brief(r: Dictionary) -> void:
	r.merge({"war": true, "sectors": range(int(g.mission.war.from), last + 1).map(func(k): return [sectors[k].name, "taken" if sectors[k].st == "taken" else "lost" if k == i else "open"]), "art": g.art.used, "art_kills": g.art.kills, "targets": [targets.filter(func(q): return q.st == "gone").size(), targets.size()], "kills": down, "lost": g.team.mates.filter(func(q): return not q.alive()).size() + g.team.fallen}, true)
