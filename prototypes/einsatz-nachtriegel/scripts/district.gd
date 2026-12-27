# PROTOTYPE - NOT FOR PRODUCTION
class_name District
extends Node
## The open world: a quarter held by a gang. Six houses, each with its own job, in any order. Who leaves by the van keeps what is done.

var g: Game
var jobs: Array = []         ## {id, name, type, door, foes, hosts, objs, st: open / done / lost, t: clock, hot, told}
var van := Vector3.ZERO
var edges: Array = []
var calm := 0.0              ## seconds since anybody fought
var waves := 0
var next_wave := 0.0
var ever := false            ## was there any alarm
var pick := 0                ## the job the marker points to
var refills := 2
var _say := []
var _n := 0

func setup(gm: Game, m: Dictionary) -> void:
	g = gm; van = Vector3(m.van[0], 0, m.van[1]); edges = m.edges
	for q in m.jobs:
		var j: Dictionary = q.duplicate(); j.door = Vector3(q.door[0], 0, q.door[1]); j.st = "done" if q.get("before", false) else "open"; j.hot = false; j.t = 0.0; j.foes = []; j.hosts = []; j.objs = []; jobs.append(j)
	for e in g.enemies: if e.info.has("job"): jobs[int(e.info.job)].foes.append(e)
	for i in g.hostages.size(): jobs[int(m.hostages[i].job)].hosts.append(g.hostages[i])
	for i in g.objs.size(): jobs[int(m.objects[i].job)].objs.append(g.objs[i])
	for j in jobs: j.t = {"bomb": 300.0, "evidence": 95.0, "hostages": 170.0, "capture": 130.0}.get(j.type, 0.0)
	_nearest()

static func flat(a: Vector3, b: Vector3) -> float: return Vector2(a.x - b.x, a.z - b.z).length()
func house_of(p: Vector3) -> String: var r := g.room_at(p); return "" if r == "aussen" else r.get_slice("_", 0)
func job_in(h: String) -> Dictionary:
	for j in jobs: if j.id == h: return j
	return {}
func open_jobs() -> Array: return jobs.filter(func(j): return j.st == "open")
func won() -> Array: return jobs.filter(func(j): return j.st == "done" and not j.get("before", false))
func at_van() -> bool: return flat(g.player.position, van) < 4.2

## the marker follows the nearest open job; the button moves it on
func _nearest() -> void:
	var b := 999.0
	for i in jobs.size(): if jobs[i].st == "open": var d := flat(g.player.position, jobs[i].door); if d < b: b = d; pick = i
func next() -> void:
	for k in range(1, jobs.size() + 1): var i := (pick + k) % jobs.size(); if jobs[i].st == "open": pick = i; g.sub("Nächstes Ziel: %s, %s." % [jobs[i].name, Missions.JOBS[jobs[i].type]]); return
func aim_point() -> Array:
	if open_jobs().is_empty(): return [van, "Einsatzwagen"]
	var j: Dictionary = jobs[pick]; return [] if house_of(g.player.position) == j.id else [j.door, j.name]

# ---------- events ----------
func on_alarm() -> void:
	calm = 0.0; if not ever: g.hq("city_alarm")
	ever = true; if next_wave <= 0.0: next_wave = 50.0 - 8.0 * Game.foes

func _finish(j: Dictionary, ok: bool, why := "") -> void:
	if j.st != "open": return
	j.st = "done" if ok else "lost"; j.hot = false; if why != "": g.sub(why)
	_say.append("city_job" if ok else "city_lost"); if jobs[pick] == j: _nearest()

func on_down(e: Enemy) -> void:
	if e.vip: _finish(jobs[int(e.info.job)], false, "Die Zielperson ist tot. Wir brauchten sie lebend.")
	elif e.info.has("civ") or not e.lawful: g.hq("bad")

func _done(j: Dictionary) -> bool:
	match j.type:
		"hostages": return j.hosts.all(func(x): return x.safe)
		"evidence", "bomb": return j.objs.all(func(o): return o.st == "safe")
		"capture": return j.foes.any(func(e): return e.vip and e.st == Enemy.S.CUFFED)
	return j.foes.all(func(e): return e.done())

## each house has its own clock; it runs once they are warned there
func tick(dt: float) -> void:
	_n += 1; var here := house_of(g.player.position)
	if _n % 6 == 0: _sleep()
	for i in jobs.size():
		var j: Dictionary = jobs[i]
		if j.st != "open": continue
		if _done(j): _finish(j, true); continue
		if j.id == here and pick != i: pick = i
		if j.type == "hostages" and j.hosts.any(func(x): return x.dead): _finish(j, false); continue
		if not j.hot:
			if j.type == "bomb":
				if j.id == here: j.hot = true; g.hq("city_bomb")
			elif g.alarm_on and (j.id == here or j.foes.any(func(e): return e.st == Enemy.S.FIGHT)): j.hot = true
			continue
		if j.type == "clear" or j.type != "bomb" and not j.foes.any(func(e): return _minds(j, e)): continue
		j.t -= dt
		if j.type == "bomb":
			g._beep -= dt
			if g._beep <= 0.0: g._beep = clampf(j.t / 120.0, 0.25, 1.0); Sfx.at("beep", j.objs[0].pos + Vector3(0, 0.2, 0), 0.0, 1.0, g.muffled(j.objs[0].pos))
		if j.t <= 0.0: _too_late(j, here)
	if g.alarm_on:
		calm = 0.0 if g.enemies.any(func(e): return e.st == Enemy.S.FIGHT and e.active() and flat(e.position, g.player.position) < 45.0) else calm + dt
		next_wave -= dt
		if next_wave <= 0.0 and waves < 3 and calm < 20.0:
			next_wave = 75.0; if Twist.wave(g, edges, 2 + (1 if Game.foes > 0 else 0)) > 0: waves += 1; g.hq("late")
		if calm > 40.0: # nobody has seen him for a while
			g.alarm_on = false; calm = 0.0; next_wave = 0.0; waves = 0; Sfx.loop("tension", -80.0); _say.append("city_calm")
			for e in g.enemies: if e.st == Enemy.S.SUSPECT and e.info.has("late"): e.goal = Vector3.INF; e.route = [[e.position.x, e.position.z, 6.0], [edges[0][0], edges[0][1], 8.0]]
	if not _say.is_empty() and g.voice_t <= 0.0: g.voice_t = 3.6; g.hq(_say.pop_front())

## who could do the harm this clock counts down to
func _minds(j: Dictionary, e: Enemy) -> bool:
	if not e.active() or e.stun > 0.0: return false
	return e.info.has("holds") if j.type == "hostages" else e.info.get("burner", false) if j.type == "evidence" else e.vip
func _too_late(j: Dictionary, here: String) -> void:
	match j.type:
		"bomb":
			Sfx.ui("bang", 6.0, 0.6); j.objs[0].st = "burnt"; j.objs[0].node.visible = false
			if j.id == here: g.player.flash = 1.0; g.finish(false, "Die Bombe ist explodiert."); return
			_finish(j, false, "Die Bombe ist explodiert.")
		"evidence": for o in j.objs: if o.st == "open": o.st = "burnt"; o.node.visible = false
		"hostages": for x in j.hosts: if not x.safe and not x.dead: Sfx.shot("ak", x.node.position, 6.0, 1.0, true); g._kill_hostage(x, "Du warst zu langsam. Eine Geisel wurde getötet."); break
		"capture": for e in j.foes: if e.vip and e.active(): if e.visible and g.clear(g.player.head(), e.eye()): j.t = 12.0; return
	if j.type == "capture": for e in j.foes: if e.vip: g.enemies.erase(e); e.queue_free(); j.foes.erase(e); break
	if j.type != "bomb": _finish(j, false, {"evidence": "Die Beweise sind vernichtet.", "capture": "Die Zielperson ist entkommen."}.get(j.type, ""))

## far from everything they stand still and cost nothing
func _sleep() -> void:
	var p := g.player.position
	for e in g.enemies:
		var far := flat(e.position, p) > 46.0 and e.st in [Enemy.S.IDLE, Enemy.S.CUFFED, Enemy.S.DEAD, Enemy.S.GIVEUP] and not e.info.has("late")
		if far == (e.process_mode == Node.PROCESS_MODE_DISABLED): continue
		e.process_mode = Node.PROCESS_MODE_DISABLED if far else Node.PROCESS_MODE_INHERIT; e.asleep = far

# ---------- the van ----------
func uses() -> Array: return [{"k": "refill", "t": "MUNITION HOLEN (%d)" % refills, "o": self, "d": 1.5}] if refills > 0 and at_van() and short() else []
func short() -> bool:
	var p := g.player
	for k in p.guns: if p.guns[k].mags < int(p.W[k].mags) - 1: return true
	var gk: Array = Loadout.GAS[Loadout.kit.gren]; return p.bangs < int(gk[0]) or p.gases < int(gk[1])
func refill() -> void:
	var p := g.player; refills -= 1; Sfx.ui("gun_safe", 0.0); var gk: Array = Loadout.GAS[Loadout.kit.gren]; p.bangs = gk[0]; p.gases = gk[1]
	for k in p.guns: p.guns[k] = {"n": int(p.W[k].mag), "mags": int(p.W[k].mags) - 1}
	g.sub("Munition und Granaten aufgefüllt.")
func leave() -> void:
	if g.over or g._end_t >= 0.0 or not at_van(): return
	if won().is_empty(): g.finish(false, "Du bist ohne Ergebnis abgefahren."); return
	g._end_t = 2.6; g.hq("city_out")

# ---------- numbers ----------
func goal_list() -> Array: return jobs.map(func(j): return [j.name, _state(j), j.st == "done", j.st == "lost"])
func _state(j: Dictionary) -> String:
	if j.st == "done": return "frei"
	if j.st == "lost": return "verloren"
	if j.type == "clear": return "Räumen %d/%d" % [j.foes.filter(func(e): return e.done()).size(), j.foes.size()]
	return {"hostages": "Geiseln %d/%d" % [j.hosts.filter(func(x): return x.safe).size(), j.hosts.size()], "evidence": "Beweise %d/%d" % [j.objs.filter(func(o): return o.st == "safe").size(), j.objs.size()], "bomb": "Bombe", "capture": "Zielperson"}[j.type]
func clocks() -> Array: return jobs.filter(func(j): return j.st == "open" and j.hot and j.type != "clear" and (j.type == "bomb" or j.foes.any(func(e): return _minds(j, e))))

func score(p: Dictionary) -> void:
	var w := won().size(); var lost := jobs.filter(func(j): return j.st == "lost").size()
	p.goals = clampi(18 * w - 8 * lost, 0, 54); p.quiet = 0 if ever else 6
func brief(r: Dictionary) -> void:
	r.city = true; r.won_jobs = won().map(func(j): return j.id); r.jobs = jobs.map(func(j): return [j.name, j.st, j.get("before", false)]); r.total = clampi(r.total, 0, 100)
