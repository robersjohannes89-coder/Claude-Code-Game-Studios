# PROTOTYPE - NOT FOR PRODUCTION
class_name Platoon
extends Node
## The platoon that attacks beside the officer: two squads leap forward in turn, one runs while the other fires, each with a medic.
## It also keeps the book of wounded: who lies where, who is being looked after, and how often the officer himself can be saved.

var g: Game
var men: Array = []          ## Ally
var squads: Array = []       ## {at, route, k, st, t, goal}
var marks := {}              ## enemy -> {pos, t}: where somebody of ours has seen him
var rescue_t := 0.0          ## a medic is running: everybody fires
var saves := 0               ## how often the officer can still be brought back
var fallen := 0
var healed_n := 0
var kills := 0               ## enemies brought down by the platoon and his own men
var _n := 0
var _born := 0
var _plan: Array = []        ## men who need a new place, one per step: the search is dear
var _skip := {}
var _idle := 0.0
var _talk_t := 0.0
var _fill_t := 0.0

func setup(gm: Game) -> void:
	g = gm; var W: Dictionary = Game.T.war; saves = int(W.saves); var p := g.player.position; var b := Basis(Vector3.UP, g.player.yaw)
	for s in 2: squads.append({"at": p, "route": PackedVector3Array(), "k": 0, "st": "cover", "t": 0.0, "goal": Vector3.INF})
	for s in 2: for j in int(W.squad) + 1: _man(s, g.free_pos(p + b * Vector3((-1.0 if s == 0 else 1.0) * (5.0 + (j % 3) * 2.2), 0, 2.5 + (j / 3) * 2.6 + j * 0.3)), j == int(W.squad))

func _man(s: int, p: Vector3, doc: bool) -> Ally:
	var a := Ally.new(); g.add_child(a); a.init_ally(_born, s, p, g.player.yaw, doc); _born += 1; a.set_light(GameAssets.light_at(a.position + Vector3.UP) * 1.15); men.append(a); return a

func alive() -> Array: return men.filter(func(m): return m.alive())
func squad(s: int) -> Array: return men.filter(func(m): return m.squad == s and m.alive() and not m.medic)
func medics() -> Array: return men.filter(func(m): return m.medic and m.alive())

# ---------- what they know ----------
func seen(e: Enemy) -> void: marks[e] = {"pos": e.position, "t": g.time}
func nearest_mark(p: Vector3, reach: float) -> Vector3:
	var best := Vector3.INF; var bd := reach
	for e in marks: var d: float = marks[e].pos.distance_to(p); if d < bd and g.time - marks[e].t < 14.0: bd = d; best = marks[e].pos
	return best
## Fire on a place keeps heads down. Where to, for this man: the officer's order first, then the places where somebody has shown himself
func fire_at(m: Mate) -> Vector3:
	var team := g.team
	if team.supp_t > 0.0 and (not m is Ally or m.position.distance_to(g.player.position) < 45.0) and _can(m, team.supp_at): return team.supp_at
	if not g.alarm_on: return Vector3.INF
	var need := rescue_t > 0.0 or squads.any(func(s): return s.st == "move") or g.player.moving() or m.gun_kind == "mg"
	if not need: return Vector3.INF
	var best := Vector3.INF; var bs := 1e9
	for e in marks:
		var q: Dictionary = marks[e]; var age: float = g.time - q.t; if age > 12.0: continue
		var d: float = q.pos.distance_to(m.position); if d > 95.0 or d < 6.0: continue
		var s: float = d + age * 2.0 - (40.0 if e.info.get("role", "") == "mg" else 0.0); if s < bs and _can(m, q.pos): bs = s; best = q.pos
	return best
## the line has to get close to the place, or he only hits his own cover
func _can(m: Mate, at: Vector3) -> bool:
	var o: Vector3 = m.position + Vector3(0, 1.6, 0); var to := at + Vector3(0, 1.0, 0); var h := g.ray(o, to, 1 | 2 | Game.GND); return h.is_empty() or h.position.distance_to(to) < 3.0

func talk(m: Mate, v: String, txt: String) -> void:
	if txt == "" and _talk_t > 0.0: return
	_talk_t = 3.0; if ResourceLoader.exists("res://assets/voices/%s.wav" % v) or ResourceLoader.exists("res://assets/voices/%s.ogg" % v) or ResourceLoader.exists("res://assets/voices/%s.mp3" % v): Sfx.at("v/" + v, m.head(), 2.0, 1.0, g.muffled(m.position))
	if txt != "" and m.position.distance_to(g.player.position) < 40.0: g.sub(m.call_name + ": " + txt)

# ---------- frame ----------
func tick(dt: float) -> void:
	_n += 1; rescue_t -= dt; _talk_t -= dt; _fill_t -= dt; _idle = 0.0 if g.player.moving() else _idle + dt
	if _n % 4 == 0 and not _plan.is_empty(): var m = _plan.pop_front(); if is_instance_valid(m) and m.alive(): _place(m)
	for s in squads: s.t += dt
	if _fill_t <= 0.0: # losses are made good from the rear, a few at a time
		_fill_t = 20.0; if alive().size() < int(Game.T.war.squad) * 2 and not g.waiting() and g.war._end <= 0.0: _fill_t = float(Game.T.war.fill); refill(3)
	if _n % 15 == 0 and not g.waiting(): _lead()
	if _n % 120 == 0: for e in marks.keys(): if not is_instance_valid(e) or e.done() or g.time - marks[e].t > 20.0: marks.erase(e)
	for i in men.size(): if (_n + i) % 9 == 0 and men[i].visible: men[i].set_light(GameAssets.light_at(men[i].position + Vector3(0, 0.9, 0)) * 1.15)

func contact() -> bool: return g.alarm_on and marks.values().any(func(q): return g.time - q.t < 9.0)
## the squads in turn: one goes on while the other lies and fires. They may lead, but never leave the officer far behind
func _lead() -> void:
	var w := g.war; if w.i > w.last: return
	var P: Vector3 = w.sectors[w.i].hold; var R: float = w.sectors[w.i].r; var W: Dictionary = Game.T.war; var hot := contact(); var mine := War.flat(g.player.position, P); var lead: float = W.lead if g.alarm_on else W.lead_quiet if _idle < 20.0 else 12.0
	for s in squads.size():
		var q: Dictionary = squads[s]; var l := squad(s); if l.is_empty(): continue
		if q.goal != P: q.goal = P; q.route = g.find_path(q.at, P); q.k = 0
		var left := War.flat(q.at, P); var other: Dictionary = squads[1 - s]
		if q.st == "move":
			var there := l.filter(func(m): return m.there() and not _plan.has(m)).size()
			if there >= ceili(l.size() * 0.7) or q.t > 11.0: q.st = "cover"; q.t = 0.0; if randf() < 0.25: talk(l[0], "mate%d_set0" % l[0].idx, "")
			continue
		if q.t < (2.5 if hot else 0.6) or hot and other.st == "move": continue
		if left < R * 0.6 or left < mine - lead or left < R + 12.0 and mine > R + 26.0: # nor do they storm the place without him
			if q.t > 8.0: q.t = 0.0; for m in l: if not _plan.has(m) and hot and m.there() and not m._safe_here(): _plan.append(m)
			continue
		var step: float = 9.0 if hot else 14.0; if left > mine + 14.0: step = 22.0 # fell behind
		_bound(s, step); if hot and randf() < 0.45: talk(l[randi() % l.size()], "mate%d_adv%d" % [l[0].idx, randi() % 2], "")
func _bound(s: int, step: float) -> void:
	var q: Dictionary = squads[s]; var r: PackedVector3Array = q.route; if r.is_empty(): q.route = g.find_path(g.player.position, q.goal); q.k = 0; q.t = 0.0; return
	var at: Vector3 = q.at if War.flat(q.at, r[q.k]) < 60.0 else r[q.k]; var rest := step
	while q.k < r.size() - 1 and rest > 0.0:
		var d := War.flat(at, r[q.k + 1])
		if d > rest: at = at.lerp(r[q.k + 1], rest / d); rest = 0.0
		else: at = r[q.k + 1]; rest -= d; q.k += 1
	q.at = Game.on_ground(at); q.st = "move"; q.t = 0.0; for m in squad(s) + medics().filter(func(x): return x.squad == s): if not _plan.has(m): _plan.append(m)

## a place near the point the squad makes for: behind something, if there is anything
func _place(m: Ally) -> void:
	var q: Dictionary = squads[m.squad]; var l := squad(m.squad); var i: int = l.find(m); var P: Vector3 = q.goal if q.goal != Vector3.INF else m.position; var f := Vector3(P.x - q.at.x, 0, P.z - q.at.z); f = f.normalized() if f.length() > 3.0 else Vector3.FORWARD.rotated(Vector3.UP, m.idx * 2.1)
	var side := Vector3(-f.z, 0, f.x); var sg := -1.0 if m.squad == 0 else 1.0
	var want: Vector3 = q.at + side * (sg * (3.0 + i * 3.4)) + f * ((i % 2) * 2.0 - 1.0) if not m.medic else g.player.position + Vector3(0, 0, 5.0) + side * sg * 2.5 if m.squad == 0 else q.at - f * 7.0
	want = g.free_pos(want); var th := nearest_mark(want, 80.0); var look := f if th == Vector3.INF else Vector3(th.x - want.x, 0, th.z - want.z).normalized()
	if g.alarm_on: var c := g.cover_for(m, th + Vector3(0, 1.5, 0) if th != Vector3.INF else want + f * 40.0 + Vector3(0, 1.6, 0), 5.0, want); if not c.is_empty() and men.all(func(o): return o == m or not o.alive() or o.spot == Vector3.INF or War.flat(o.spot, c.at) > 1.3) and not g.team.lane(c.at): want = c.at
	m.send(want, look)

# ---------- the wounded ----------
func need_time(p) -> float: return float(Game.T.war.treat) * (1.0 if p == g.player and p.alive() else 1.25)
func needs(p) -> bool:
	if p is Player: return p.hp < 100.0 and not g.over
	return is_instance_valid(p) and (p.bleed > 0.0 if not p.alive() else p.hp < 75.0)
## the officer on the ground first, then whoever bleeds, then scratches
func next_patient(m: Ally):
	var best = null; var bs := 1e9
	for p in [g.player] + g.team.mates + men:
		if p == m or not needs(p) or men.any(func(o): return o != m and o.medic and o.alive() and is_same(o.patient, p)) or _skip.get([m, p], 0.0) > g.time: continue
		var d: float = p.position.distance_to(m.position); var down: bool = not p.alive(); if d > (150.0 if p == g.player else 70.0): continue
		if not down and (contact() and d > 30.0 or p == g.player and g.player.sprinting): continue
		var s: float = d + (0.0 if down else 60.0) - (200.0 if p == g.player and down else 20.0 if p == g.player else 0.0); if s < bs: bs = s; best = p
	if best != null and not best.alive(): rescue_t = 10.0
	return best
func give_up_on(m: Ally, p) -> void: _skip[[m, p]] = g.time + 8.0
func healed(m: Ally, p) -> void:
	healed_n += 1
	if p is Player:
		if p.alive(): p.hp = 100.0; talk(m, "sani_done0", "Der Verband sitzt. Weiter!")
		else: p.stand_up(float(Game.T.war.back_hp)); talk(m, "sani_done1", "Du bist wieder auf den Beinen. Los!")
		return
	p.hp = maxf(p.hp, 80.0 if p.alive() else 60.0); p.bleed = 0.0; p.armor = maxi(p.armor, 1); p.tended = false; p.pose = "low"; p._duck = 1.5
	talk(m, "sani_done%d" % (randi() % 2), ""); if randf() < 0.5: talk(p, "mate%d_thanks0" % p.idx, "")
func lost(_m: Mate) -> void: rescue_t = 6.0; if randf() < 0.6: talk(_m, "mate%d_medic%d" % [_m.idx, randi() % 2], "")
func gone(m: Mate) -> void: if m is Ally: fallen += 1

## can anybody still come for him? then he lies and waits instead of losing
func may_save() -> bool: return saves > 0 and medics().any(func(m): return m.position.distance_to(g.player.position) < 150.0)
func medic_dist() -> float:
	var b := 999.0; for m in medics(): if is_same(m.patient, g.player): b = minf(b, m.position.distance_to(g.player.position))
	return b
## the nearest medic drops everything else and comes to the officer
func to_him() -> void:
	var l := medics(); if l.is_empty(): return
	l.sort_custom(func(a, b): return a.position.distance_to(g.player.position) < b.position.distance_to(g.player.position)); for m in l: if is_same(m.patient, g.player): m._let_go()
	l[0]._let_go(); l[0].patient = g.player; l[0]._said = false; l[0].work = -1.0; _skip = {}
func call_medic() -> void:
	var l := medics(); if l.is_empty(): g.sub("Kein Sanitäter mehr einsatzfähig. Nachschub kommt mit der nächsten Stellung."); return
	Sfx.ui("v/cop_medic", -3.0); if g.player.hp >= 100.0 and not (g.team.mates + men).any(func(m): return m.hp < 75.0 and needs(m)): g.sub("Niemand ist verletzt."); return
	if g.player.hp < 100.0: to_him()

## a taken place brings up fresh men from the rear
func refill(most := 99) -> void:
	var W: Dictionary = Game.T.war; for m in men.duplicate(): if not m.alive() and m.bleed <= 0.0: men.erase(m) # the dead stay where they lie
	var p := g.player.position; var n := 0; var from: Vector3 = g.war.sectors[g.war.i - 1].hold if g.war.i > int(g.mission.war.from) else g._home; if War.flat(from, p) < 25.0: from = g.free_pos(p + Vector3(0, 0, 30.0))
	if most < 99 and War.flat(from, p) < 90.0 and g.player.aim_dir().angle_to(from - p) < 1.0 and g.clear(g.player.head(), from + Vector3(0, 1.6, 0)): _fill_t = 4.0; return # not out of thin air
	for s in 2:
		var miss := int(W.squad) - men.filter(func(m): return m.squad == s and not m.medic).size(); var doc := not men.any(func(m): return m.squad == s and m.medic)
		for j in range(miss + int(doc) - 1, -1, -1):
			if n >= most: break
			var a := _man(s, g.free_pos(from + Vector3(randf_range(-4, 4), 0, randf_range(-3, 3))), doc and j == miss); _plan.append(a); n += 1
	if n > 0: g.sub("Verstärkung rückt auf: %d Mann." % n if n > 1 else "Verstärkung rückt auf.")
