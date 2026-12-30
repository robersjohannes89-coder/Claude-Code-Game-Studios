# PROTOTYPE - NOT FOR PRODUCTION
class_name Op
extends Node
## A mission in several steps. Each step has its own goals, clocks and surprises; what goes wrong in one changes the next.
## Goals: use (an object), hack (start it, then stay near), free, escort, reach, hold, capture, clear.

var g: Game
var stages: Array = []
var i := -1                  ## the step they are at
var st := {}
var t := 0.0                 ## seconds in this step
var clock := -1.0            ## seconds left for this step, below 0: none
var items := {}              ## card, code
var state: Array = []        ## per step: open / done / lost
var wards: Array = []        ## hostages who follow the officer: entries of g.hostages
var exit := Vector3.ZERO
var far := Vector3.ZERO
var over_ := false
var _run := 0.0              ## progress of hack or hold, seconds
var _due: Array = []         ## [seconds until, event]
var _crumbs: PackedVector3Array = []
var _calls: Array = []       ## lines for headquarters that wait for their turn
var _loud := false
var _edges: Array = []

const VERB := {"evidence": ["BEWEISE SICHERN", 1.4], "bomb": ["ENTSCHÄRFEN", 3.5], "card": ["KARTE NEHMEN", 0.7], "case": ["KOFFER ÖFFNEN", 2.0], "panel": ["STROM EINSCHALTEN", 1.8], "cutter": ["STROM ABSCHALTEN", 1.8], "term": ["ÜBERTRAGUNG STARTEN", 1.6], "jammer": ["SENDER ABSCHALTEN", 1.4], "console": ["TÜREN ENTRIEGELN", 1.6]}
const MODEL := {"evidence": "laptop", "bomb": "bomb", "card": "prop_card", "case": "prop_case", "panel": "prop_panel", "cutter": "prop_panel", "term": "prop_server", "jammer": "prop_jammer", "console": "prop_console"}
const LATER := ["panel", "cutter", "term", "jammer", "console"] ## these do nothing before their step
const LOST := {"free": "Geiseln", "capture": "Zielperson", "use": "Fund"}

func setup(gm: Game, m: Dictionary) -> void:
	g = gm; stages = m.stages; exit = Vector3(m.start[0], 0, m.start[1]); var M := Missions.place(m.map)
	for q in stages: state.append("open")
	far = exit
	for s in M.starts: var p := Vector3(s[0], 0, s[1]); if _flat(p, exit) > _flat(far, exit): far = p
	_edges = M.get("edges", M.starts); _crumbs = [exit]
	for d in g.doors: if d.id in m.get("locked", []): d.lock = "card"
	for o in g.objs: # a rack or a desk stands in the way
		if not o.type in ["term", "console"]: continue
		var sz := Vector3(0.6, 1.9, 0.8) if o.type == "term" else Vector3(1.4, 1.05, 0.75); var b := StaticBody3D.new(); b.collision_layer = 1; b.collision_mask = 0; var c := CollisionShape3D.new(); var h := BoxShape3D.new(); h.size = sz; c.shape = h; c.position.y = sz.y * 0.5; b.add_child(c); g.add_child(b); b.transform = o.node.transform
		var w := Vector3(sz.x, 0, sz.z) if absf(o.node.basis.z.z) > 0.7 else Vector3(sz.z, 0, sz.x); var p: Vector3 = o.pos; var x := -w.x * 0.5 - 0.2
		while x <= w.x * 0.5 + 0.2:
			var z := -w.z * 0.5 - 0.2
			while z <= w.z * 0.5 + 0.2:
				var q := g._cell(p + Vector3(x, 0, z)); z += 0.2
				if g._astar.is_in_boundsv(q): g._astar.set_point_solid(q)
			x += 0.2

static func _flat(a: Vector3, b: Vector3) -> float: return Vector2(a.x - b.x, a.z - b.z).length()
func begin() -> void: _next()
func _at(q: Dictionary) -> Vector3:
	var a = q.get("at", "start")
	return far if a is String and a == "far" else exit if a is String else Vector3(a[0], 0, a[1])
func _where(q: Dictionary) -> String: return q.get("name", "Ausgang")

# ---------- steps ----------
func _next() -> void:
	i += 1; t = 0.0; _run = 0.0; 
	if i >= stages.size(): st = {}; over_ = true; return
	st = stages[i]; clock = float(st.get("time", -1.0)); g.hostage_t = Game.T.hostage_time + 25.0; g.evidence_t = Game.T.evidence_time + 15.0; g.escape_t = Game.T.escape_time + 45.0
	if st.has("radio"): _call(st.radio)
	for e in st.get("events", []): _due.append([float(e.get("delay", 0.0)), e])
	if g.alarm_on: for e in st.get("loud", []): _due.append([float(e.get("delay", 0.0)), e])
	for q in st.goals:
		if q.t == "escort":
			_cop("follow", "Kommen Sie mit! Bleiben Sie hinter mir!")
			for k in q.who: follow(g.hostages[int(k)])
	if _loud == false and g.alarm_on: _loud = true

func _call(k: String) -> void: if k != "": _calls.append(k)

func _finish(ok: bool, why := "") -> void:
	state[i] = "done" if ok else "lost"; if why != "": g.sub(why)
	if ok: _call(st.get("done", ""))
	if ok and st.goals[0].t == "hold" and not g.team.alive().is_empty(): _mate("holdok", "Sieht ruhig aus.")
	else: _call("op_lost")
	for q in st.goals: if q.t == "escort": for k in q.who: _leave(g.hostages[int(k)])
	if not ok and st.get("must", false): g.finish(false, why if why != "" else "Das Ziel ist verloren."); return
	if ok and st.get("any", false): _drop_rest()
	_next()

## in a choice whatever was not taken is gone
func _drop_rest() -> void:
	for q in st.goals:
		if _ok(q): continue
		if q.t == "use" and g.objs[int(q.o)].type == "evidence": var o: Dictionary = g.objs[int(q.o)]; o.st = "burnt"; o.node.visible = false; g.sub("Die Beweise sind vernichtet.")
		if q.t == "capture": _escape(q.tag); g.sub("Die Zielperson ist entkommen.")
func _escape(tag: String) -> void:
	for e in g.enemies: if e.info.get("tag", "") == tag and not e.done(): g.enemies.erase(e); e.queue_free(); return

func _ok(q: Dictionary) -> bool:
	match q.t:
		"use": return g.objs[int(q.o)].st == "safe"
		"hack": return g.objs[int(q.o)].st == "safe" and _run >= float(q.secs)
		"hold": return _run >= float(q.secs)
		"free": return q.who.all(func(k): return g.hostages[int(k)].safe or g.hostages[int(k)].dead) and q.who.any(func(k): return g.hostages[int(k)].safe)
		"escort": return q.who.all(func(k): return g.hostages[int(k)].dead or g.hostages[int(k)].has("out")) and q.who.any(func(k): return g.hostages[int(k)].has("out"))
		"reach": return _flat(g.player.position, _at(q)) < float(q.get("r", 2.6))
		"capture": return g.enemies.any(func(e): return e.info.get("tag", "") == q.tag and e.st == Enemy.S.CUFFED)
		"clear": return g.enemies.all(func(e): return e.done() or e.info.has("civ") or q.has("tag") and e.info.get("tag", "") != q.tag)
	return false
func _gone(q: Dictionary) -> bool:
	match q.t:
		"use": return g.objs[int(q.o)].st == "burnt"
		"free", "escort": return q.who.all(func(k): return g.hostages[int(k)].dead)
		"capture": return not g.enemies.any(func(e): return e.info.get("tag", "") == q.tag and e.st != Enemy.S.DEAD)
	return false

## does this object, hostage or man belong to what is going on now? Clocks run only for those
func now_obj(o: Dictionary) -> bool: return _any(func(q): return q.t in ["use", "hack"] and is_same(g.objs[int(q.o)], o))
func now_host(x: Dictionary) -> bool: return _any(func(q): return q.t == "free" and q.who.any(func(k): return is_same(g.hostages[int(k)], x)))
func now_vip(e: Enemy) -> bool: return _any(func(q): return q.t == "capture" and q.tag == e.info.get("tag", ""))
func _any(f: Callable) -> bool: return not st.is_empty() and st.goals.any(f)

# ---------- things to handle ----------
## where one looks and reaches: the front of what stands at a wall
func touch(o: Dictionary) -> Vector3:
	var q: Array = {"panel": [0.4, 0.28], "cutter": [0.4, 0.28], "term": [1.1, 0.5], "console": [0.95, 0.4]}.get(o.type, [0.25, 0.0]); return o.pos + Vector3(0, q[0], 0) + (o.node as Node3D).basis.z * q[1]
func use_of(o: Dictionary) -> Dictionary:
	if o.type in LATER and not now_obj(o): return {}
	var v: Array = VERB[o.type]; var need: String = o.get("needs", "")
	if need != "" and not items.has(need): return {"k": "none", "t": {"code": "CODE FEHLT", "card": "KARTE FEHLT"}[need], "o": o, "d": 1.0}
	return {"k": "obj", "t": v[0], "o": o, "d": v[1]}
func on_use(o: Dictionary) -> void:
	match o.type:
		"card": give("card"); o.node.visible = false; _cop("card", "Karte gesichert.")
		"case": give("code"); _cop("code", "Ich habe den Code.")
		"panel": light(true); _cop("power", "Strom läuft.")
		"cutter": light(false)
		"term": _cop("hack", "Übertragung läuft."); Sfx.at("hack", o.pos + Vector3.UP, -6.0)
		"jammer": _cop("jammer", "Störsender ist aus.")
		"console": give("card"); Sfx.ui("lock", 0.0); for d in g.doors: if d.lock != "": d.lock = ""
func _cop(k: String, s: String) -> void: g.sub(s); Sfx.ui("v/cop_" + k, -5.0); g.voice_t = 1.5
func give(k: String) -> void: items[k] = true
## whoever caught him, and even before it is his turn
func _search() -> void:
	for w in stages:
		for q in w.goals: if q.t == "capture" and q.has("gives") and not items.has(q.gives) and _ok(q): give(q.gives); _cop("code", "Ich habe den Code.")

func light(on: bool) -> void:
	if not on: Sfx.ui("power_down", 0.0); Twist.dark(g, false); return
	var p := g.props; for k in p.lamp_on.size(): p.lamp_on[k] = p._broken.find(k) < 0
	GameAssets.light_lamps(p.lamp_on); g.relight(); Sfx.ui("power_up", 0.0)
	for e in g.enemies: if e.active() and e.st == Enemy.S.IDLE and randf() < 0.4: e.st = Enemy.S.SUSPECT; e.meter = 0.4; e._heard_t = 5.0; e.react = 1.2; e.last_seen = g.player.position

func _event(e: Dictionary) -> void:
	if e.has("wave"):
		if g.enemies.filter(func(x): return x.active()).size() < 15:
			if Twist.wave(g, _edges, int(e.wave)) == 0: # they would appear before his eyes: a little later
				if int(e.get("tries", 0)) < 8: var w: Dictionary = e.duplicate(); w.tries = int(e.get("tries", 0)) + 1; _due.append([3.0, w])
				return
			if e.get("tell", true): _mate("incoming", "Sie kommen! Aufpassen!") if not g.team.alive().is_empty() else _call("late")
	if e.has("hunt"):
		var l := g.enemies.filter(func(x): return x.active() and x.weapon != null and x.stun <= 0.0 and x.st == Enemy.S.IDLE and not x.info.has("holds") and not x.vip); l.sort_custom(func(a, b): return a.position.distance_to(g.player.position) < b.position.distance_to(g.player.position))
		for x in l.slice(0, int(e.hunt)): Twist.send(x, g.player.position + Vector3(randf_range(-2, 2), 0, randf_range(-2, 2)))
	if e.has("dark"): Sfx.ui("power_down", 0.0); Twist.dark(g)
	if e.has("alarm"): g.alarm()
	if e.has("lock"):
		var n := 0
		for d in g.doors: if d.steel and not d.is_open(): d.lock = "card"; n += 1
		if n > 0: items.erase("card"); Sfx.ui("lock", 0.0); _call("op_lock")
	if e.has("say"): _call(e.say)
func _mate(k: String, s: String) -> void: var a: Mate = g.team.alive()[0]; a.say(k, 1, s)

# ---------- people who come along ----------
func follow(x: Dictionary) -> void:
	if x.dead or x.has("ward"): return
	x.ward = true; x.hp = 2; x.scare = 0.0; x.path = PackedVector3Array(); x.pi = 0; x.re = 0.0; x.erase("out"); wards.append(x); x.node.pose = "ready"; x.node.look_yaw = 0.0
	if wards.size() == 1: get_tree().create_timer(2.2, false).timeout.connect(func(): if not g.over and not x.dead: Sfx.at("v/host%d_follow" % x.v, x.node.head_pos(), 1.0); g.sub("%s: Ich bleibe hinter Ihnen." % x.name))
func _leave(x: Dictionary) -> void:
	if not x.has("ward"): return
	wards.erase(x); x.erase("ward"); x.node.speed = 0.0; x.node.pose = "ready" if not x.dead else "dead"
func ward_hit(x: Dictionary) -> void:
	x.hp -= 1; x.node.flinch = 1.0; x.scare = 4.0; Sfx.at("flesh", x.node.position + Vector3.UP, 0.0)
	if x.hp > 0: Sfx.at("v/host%d_hurt" % x.v, x.node.head_pos(), 3.0); g.sub("%s ist getroffen!" % x.name); return
	_leave(x); g._kill_hostage(x, "%s ist tot." % x.name); if st.get("must", false): g.hq("op_dead"); g.finish(false, "%s ist tot. Du solltest sie lebend rausbringen." % x.name if x.v == 0 else "%s ist tot. Du solltest ihn lebend rausbringen." % x.name)
## is somebody who walks with him in the way of a shot of theirs? distance or INF
func ward_in(o: Vector3, d: Vector3, lim: float) -> Dictionary:
	for x in wards:
		var n: Person = x.node; var cp := Geometry3D.get_closest_points_between_segments(o, o + d * lim, n.bone("hips"), n.head_pos())
		if cp[0].distance_to(cp[1]) < 0.19: return {"t": (cp[0] - o).dot(d), "x": x}
	return {}

func _trail(dist: float) -> Vector3:
	var a := g.player.position; var left := dist
	for k in range(_crumbs.size() - 1, -1, -1):
		var b := _crumbs[k]; var l := _flat(a, b); if l >= left: return a.lerp(b, left / l)
		left -= l; a = b
	return a
func _walk(dt: float) -> void:
	if _crumbs[-1].distance_to(g.player.position) > 0.4: _crumbs.append(g.player.position); if _crumbs.size() > 60: _crumbs.remove_at(0)
	var goal := Vector3.INF; for q in st.get("goals", []): if q.t == "escort": goal = _at(q)
	for k in wards.size():
		var x: Dictionary = wards[k]; var n: Person = x.node; x.scare = maxf(0.0, x.scare - dt)
		if (Engine.get_physics_frames() + k * 5) % 12 == 0:
			n.set_light(GameAssets.light_at(n.position + Vector3(0, 0.9, 0)) * 1.15)
			if g.enemies.any(func(e): return e.active() and e.st == Enemy.S.FIGHT and e.position.distance_to(n.position) < 16.0 and g.clear(e.eye(), n.position + Vector3(0, 1.2, 0))):
				if x.scare <= 0.0 and g.voice_t <= 0.0: g.voice_t = 1.5; Sfx.at("v/host%d_scared" % x.v, n.head_pos(), 0.0)
				x.scare = maxf(x.scare, 1.4)
		if x.scare > 0.0: n.pose = "low"; n.speed = 0.0; continue
		n.pose = "ready"
		var to := _trail(1.5 + 0.85 * (k + g.team.alive().size() * 0.8)); var pd := _flat(n.position, g.player.position)
		if goal != Vector3.INF and _flat(n.position, goal) < 5.5 and _flat(g.player.position, goal) < 9.0: to = goal # sees the way out and goes
		var d := _flat(n.position, to); x.re -= dt
		if goal != Vector3.INF and _flat(n.position, goal) < 1.5: x.out = true; n.visible = false; n.speed = 0.0; wards.erase(x); x.erase("ward"); n.position = goal; return
		if d < (0.5 if n.speed > 0.1 else 0.9): n.speed = 0.0; continue
		if x.re <= 0.0: x.re = 0.6; x.path = g.find_path(n.position, to, true); x.pi = 1 if x.path.size() > 1 else 0
		while x.pi < x.path.size() and _flat(x.path[x.pi], n.position) < 0.2: x.pi += 1
		if x.pi >= x.path.size(): n.speed = 0.0; continue
		var w: Vector3 = x.path[x.pi] - n.position; w.y = 0.0; w = w.normalized(); var dr := g.door_near(n.position + w * 0.5, 0.7)
		if dr and not dr.is_open():
			if dr.barred(): n.speed = 0.0; continue
			dr.set_open(true)
		if dr and dr.amount < 0.5: n.speed = 0.0; continue
		var v := clampf(1.2 + (pd - 2.0) * 0.8, 1.4, 4.0); n.speed = move_toward(n.speed, v, dt * 7.0); var nx := n.position + w * n.speed * dt
		if wards.any(func(o): return not is_same(o, x) and o.node.position.distance_to(nx) < 0.5 and wards.find(o) < k) and _flat(nx, g.player.position) > 0.8: n.speed = 0.0; continue
		n.position = nx; n.rotation.y = lerp_angle(n.rotation.y, atan2(-w.x, -w.z), 1.0 - exp(-dt * 8.0))
		x.step = x.get("step", 0.0) - dt * n.speed
		if x.step <= 0.0: x.step = 0.72; Sfx.at("step_%s%d" % [g.floor_at(n.position), randi() % 4], n.position, -10.0, 1.05, g.muffled(n.position))

# ---------- every frame ----------
func tick(dt: float) -> void:
	if not _calls.is_empty() and g.voice_t <= 0.0: g.voice_t = 3.4; g.hq(_calls.pop_front())
	_walk(dt); _search()
	for q in _due.duplicate(): q[0] -= dt; if q[0] <= 0.0: _due.erase(q); _event(q[1])
	if over_ or g.over: return
	t += dt
	if g.alarm_on and not _loud:
		_loud = true; if t > 3.0: _call("op_loud")
		for e in st.get("loud", []): _due.append([float(e.get("delay", 0.0)), e])
	for q in st.goals:
		if q.t == "hack" and g.objs[int(q.o)].st == "safe" or q.t == "hold" and (_run > 0.0 or _in(q)):
			var was := _run; if _in(q) or q.t == "hold" and _run == 0.0: _run += dt
			if was == 0.0: _run = maxf(_run, 0.01); if q.t == "hold": _call("op_hold"); g.alarm()
			for w in q.get("waves", []): if was < float(w[0]) and _run >= float(w[0]): _event({"wave": w[1]})
			if q.t == "hack" and int(was / 9.0) != int(_run / 9.0): Sfx.at("hack", g.objs[int(q.o)].pos + Vector3.UP, -10.0)
	if clock >= 0.0:
		clock -= dt; var b := bombs()
		if not b.is_empty():
			g._beep -= dt; if g._beep <= 0.0: g._beep = clampf(clock / 120.0, 0.25, 1.0); Sfx.at("beep", b[0].pos + Vector3(0, 0.2, 0), 0.0, 1.0, g.muffled(b[0].pos))
		if clock < 40.0 and clock + dt >= 40.0 and b.is_empty(): _call("op_time")
		if clock <= 0.0:
			if not b.is_empty(): g.player.flash = 1.0; Sfx.ui("bang", 6.0, 0.6); g.finish(false, "Die Bombe ist explodiert."); return
			clock = -1.0; _finish(false, "Die Zeit ist abgelaufen."); return
	var oks: int = st.goals.filter(_ok).size(); var gone: int = st.goals.filter(func(q): return not _ok(q) and _gone(q)).size()
	if st.get("any", false):
		if oks > 0: _finish(true)
		elif gone == st.goals.size(): _finish(false)
	elif oks == st.goals.size(): _finish(true)
	elif gone > 0 and oks + gone == st.goals.size(): _finish(false)
func bombs() -> Array: return g.objs.filter(func(o): return o.type == "bomb" and o.st == "open" and now_obj(o))
## near enough to look after it: the same room, or a few steps away
func _in(q: Dictionary) -> bool:
	var p: Vector3 = g.objs[int(q.o)].pos if q.t == "hack" else _at(q)
	return g.officers().any(func(o): return _flat(o.position, p) < 5.0 or g.room_at(o.position) == g.room_at(p) and _flat(o.position, p) < 12.0) if q.t == "hack" else _flat(g.player.position, p) < 5.0 or g.room_at(g.player.position) == g.room_at(p)

func vip_left(e: Enemy) -> void:
	var tag: String = e.info.get("tag", ""); _escape(tag); _finish(false, "Die Zielperson ist entkommen.")
func on_down(e: Enemy) -> void:
	if e.vip: g.hq("vipdead"); g.sub("Die Zielperson ist tot. Wir brauchten sie lebend.")
	elif not e.lawful: g.hq("bad")

# ---------- what the officer is told ----------
func _name(q: Dictionary) -> Array:
	match q.t:
		"use": return [{"evidence": "Beweise sichern", "bomb": "Bombe entschärfen", "card": "Schlüsselkarte finden", "case": "Koffer mit Code finden", "panel": "Strom einschalten", "cutter": "Strom abschalten", "jammer": "Störsender abschalten", "console": "Türen entriegeln", "term": "Rechner bedienen"}[g.objs[int(q.o)].type], ""]
		"hack": return ["Daten übertragen", "%d %%" % mini(100, int(_run / float(q.secs) * 100.0)) if g.objs[int(q.o)].st == "safe" else ""]
		"hold": return ["Stellung halten", "" if _run == 0.0 else Hud.clock(maxf(0.0, float(q.secs) - _run))]
		"free": return ["Geiseln sichern", "%d/%d" % [q.who.filter(func(k): return g.hostages[int(k)].safe).size(), q.who.size()]]
		"escort": return ["Rausbringen", "%d/%d" % [q.who.filter(func(k): return g.hostages[int(k)].has("out")).size(), q.who.size()]]
		"reach": return ["Zum Ziel: " + _where(q), ""]
		"capture": return ["Zielperson fassen", ""]
		"clear": var l := g.enemies.filter(func(e): return not e.info.has("civ") and (not q.has("tag") or e.info.get("tag", "") == q.tag)); return ["Verdächtige", "%d/%d" % [l.filter(func(e): return e.done()).size(), l.size()]]
	return ["", ""]
func goal_list() -> Array: return [] if st.is_empty() else st.goals.map(func(q): var n := _name(q); return [n[0], n[1], _ok(q), _gone(q)])
func title() -> String: return "Alles erledigt" if st.is_empty() else "Schritt %d von %d: %s" % [i + 1, stages.size(), st.title]
func all_goals() -> Array:
	var l := []; for k in stages.size(): l.append([stages[k].title, "", state[k] == "done", state[k] == "lost"])
	return l
func clocks() -> Array:
	var l := []
	if clock >= 0.0: l.append(["Bombe" if not bombs().is_empty() else "Zeit", clock])
	for q in st.get("goals", []):
		if q.t == "hold" and _run > 0.0: l.append(["Halten" if _in(q) else "Zurück zur Stellung", maxf(0.0, float(q.secs) - _run)])
		if q.t == "hack" and g.objs[int(q.o)].st == "safe": l.append(["Übertragung" if _in(q) else "Verbindung bricht ab, zurück zum Rechner", maxf(0.0, float(q.secs) - _run)])
	return l
## places on the plan are known from the start; what has to be found is only shown after a while
func aim_point() -> Array:
	var best := []; var bd := 999.0; var told := t > 70.0
	for q in st.get("goals", []):
		if _ok(q) and q.t != "hold" or _gone(q): continue
		var l := []
		match q.t:
			"reach", "hold", "escort": l = [[_at(q), _where(q)]]
			"use", "hack":
				var o: Dictionary = g.objs[int(q.o)]; if o.type in LATER or told: l = [[Vector3(o.pos.x, 0, o.pos.z), {"panel": "Schaltschrank", "cutter": "Schaltschrank", "term": "Rechner", "jammer": "Störsender", "console": "Leitstand", "bomb": "Bombe", "card": "Karte", "case": "Koffer", "evidence": "Beweise"}[o.type]]]
			"free": if told: for k in q.who: var x: Dictionary = g.hostages[int(k)]; if not x.safe and not x.dead: l.append([x.node.position, "Geisel"])
			"capture": if told: for e in g.enemies: if e.info.get("tag", "") == q.tag and not e.done(): l.append([e.position, "Zielperson"])
		for a in l: var d := _flat(a[0], g.player.position); if d < bd: bd = d; best = a
	return best if bd > 2.2 else []

func score(p: Dictionary) -> void:
	p.goals = roundi(40.0 * state.count("done") / maxf(1.0, stages.size())); p.quiet = 0 if g.alarm_on else 5
func brief(r: Dictionary) -> void: r.op = true; r.goals = all_goals(); r.wards = g.hostages.filter(func(x): return x.has("out")).size()
