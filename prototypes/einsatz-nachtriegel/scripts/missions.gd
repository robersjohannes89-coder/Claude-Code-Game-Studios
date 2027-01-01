# PROTOTYPE - NOT FOR PRODUCTION
class_name Missions
extends RefCounted
## Fixed missions from data/missions and a generator that mixes new ones from data/maps.json.

static func all() -> Array:
	var l := []
	for f in ["nachtriegel", "stille_post", "hafenlicht", "zeitzuender", "letzte_schicht", "hochhaus", "flughafen", "klinik", "schutzgeld", "doppelschlag"]:
		l.append(JSON.parse_string(FileAccess.get_file_as_string("res://data/missions/%s.json" % f)))
	return l

## precision missions: data/sniper.json holds places and people, this puts one night together
static func _sj() -> Dictionary: return JSON.parse_string(FileAccess.get_file_as_string("res://data/sniper.json"))
static func snipers() -> Array:
	var J := _sj(); var l := []
	for c in J.missions: var m: Dictionary = c.duplicate(true); m.kind = J.maps[c.map].name; l.append(_frame(m, J))
	return l
static func _frame(m: Dictionary, J: Dictionary) -> Dictionary:
	var M: Dictionary = J.maps[m.map]; m.cfg = {"spot": m.spot, "start": m.start}; m.look = J.looks[m.body][0]; m.where = M.spots[m.spot][3]; m.spot = M.spots[m.spot]; m.start = M.starts[m.start]; m.car = M.car; m.flags = M.get("flags", [])
	m.merge({"goals": ["sniper"], "radio": "sn_start", "hostages": [], "objects": [], "enemies": []}, true); return m
static func random_sniper(level: int, sd := 0) -> Dictionary:
	var r := RandomNumberGenerator.new(); r.seed = sd if sd else int(Time.get_unix_time_from_system() * 1000.0); var J := _sj(); var mn: String = J.maps.keys()[r.randi() % 2]; var M: Dictionary = J.maps[mn]
	var m := {"id": "zufall_s", "map": mn, "kind": "Zufallsauftrag", "spot": r.randi() % M.spots.size(), "start": r.randi() % M.starts.size(), "body": J.looks.keys()[r.randi() % J.looks.size()], "posts": 2 + level, "patrols": 2 + level, "civs": r.randi() % 3, "depart": 560 - level * 70 - r.randi() % 60}
	m.title = ["Langer Atem", "Schwarzes Glas", "Eine Kugel", "Nordwind", "Kaltes Auge", "Letzter Gang", "Fadenkreuz", "Tote Stunde"][r.randi() % 8]; m.brief = [M.name + ". %d Bewaffnete, davon %d auf Streife." % [m.posts + m.patrols + 1, m.patrols], "Ort, Ziel, Streifen und Abfahrt werden jedes Mal neu gemischt."]
	if r.randf() < 0.4: m.time = "gold"
	m.wind = [[1, 3], [2, 5], [4, 8]][level]
	return _frame(m, J)
## who stands and walks where tonight
static func cast(m: Dictionary) -> Dictionary:
	var v := m.duplicate(true); var J := _sj(); var M: Dictionary = J.maps[m.map]; var P: Array = M.posts.duplicate(); P.shuffle(); var R: Array = M.patrols.duplicate(true); R.shuffle(); var C: Array = M.civs.duplicate(); C.shuffle(); var W: Array = M.mark.duplicate(); W.shuffle()
	var walk := W.slice(0, 3 + randi() % 2).map(func(q): return [q[0], q[1], randf_range(9, 17)])
	v.enemies = [{"kind": "boss", "body": m.body, "weapon": J.looks[m.body][1], "pos": [walk[0][0], walk[0][1], 180], "route": walk, "vip": true, "mark": true}]
	var looks := ["guard", "jacket", "striped", "sweater", "shooter"]; looks.erase(m.body)
	for i in mini(int(m.posts), P.size()): v.enemies.append({"kind": ["guard", "guard", "shooter"][randi() % 3], "body": looks[randi() % looks.size()], "weapon": ["ak", "mp", "pistol"][randi() % 3], "pos": P[i]})
	# patrols near the way in come first, so that the approach is never empty
	var a := Vector2(m.start[0], m.start[1]); var b := Vector2(m.spot[0], m.spot[1]); var near := func(q): var c := Vector2((q[0][0] + q[1][0] + q[2][0]) / 3.0, (q[0][1] + q[1][1] + q[2][1]) / 3.0); return c.distance_to(Geometry2D.get_closest_point_to_segment(c, a, b))
	R = R.filter(func(q): return q.filter(func(c): return Vector2(c[0] - a.x, c[1] - a.y).length() > 32.0).size() > 1) # nobody passes the place where he starts
	R.sort_custom(func(x, y): return near.call(x) < near.call(y)); var first: Array = R.slice(0, 3); first.shuffle(); R = first.slice(0, 2) + first.slice(2) + R.slice(3)
	for i in mini(int(m.patrols), R.size()):
		var q: Array = R[i].map(func(c): return [c[0] + randf_range(-1.5, 1.5), c[1] + randf_range(-1.5, 1.5), randf_range(3, 8)]); if randf() < 0.5: q.reverse()
		var k := randi() % 3; q = q.slice(k) + q.slice(0, k); if Vector2(q[0][0] - a.x, q[0][1] - a.y).length() < 16.0: q = q.slice(1) + q.slice(0, 1)
		v.enemies.append({"kind": "guard", "body": looks[randi() % looks.size()], "weapon": ["ak", "mp"][randi() % 2], "pos": [q[0][0], q[0][1], 0], "route": q, "torch": true})
	var folk := ["hostage_f", "striped", "sweater", "hostage_m"]; folk.erase(m.body)
	for i in mini(int(m.civs), C.size()): var e := {"kind": "civ", "body": folk[i % folk.size()], "weapon": "", "pos": C[i], "civ": true}; var q: Array = C[(i + 1) % C.size()]; e.route = [[C[i][0], C[i][1], randf_range(10, 20)], [q[0] + 1.2, q[1] + 1.0, randf_range(8, 16)]]; v.enemies.append(e)
	return v

## the field: one map, five ways to play it
const WARS := [
	["Morgengrauen", "Der ganze Angriff", 0, 4, 1.0, ["Eine Kleinstadt an der Front. Der Gegner hält den Wald, einen Schützengraben und die Häuser.", "Kämpf dich durch den Wald, nimm den Graben und dann die Stadt, Straße für Straße.", "Mit dem Lasergerät rufst du Artillerie. Genommene Stellungen haben Munition."]],
	["Stilles Unterholz", "Nur der Wald", 0, 0, 1.15, ["Vor dem Graben liegt ein Vorposten im Wald. Streifen und Scharfschützen sichern ihn.", "Nimm den Vorposten, bevor der Hauptangriff beginnt."]],
	["Nasser Lehm", "Der Graben", 1, 1, 1.3, ["Der Wald ist genommen. Vor dir liegen offenes Feld und ein Graben mit Maschinengewehren.", "Nutze Trichter, Hohlweg und Nebel. Halte den Graben gegen den Gegenangriff."]],
	["Haus um Haus", "Die Stadt", 2, 4, 1.0, ["Der Graben ist gefallen. Jetzt geht es in die Stadt.", "Nimm den Stadtrand, die Hauptstraße und den Marktplatz mit der Kommandantur."]],
	["Kalter Blick", "Gegen die Scharfschützen", 1, 3, 0.75, ["Scharfschützen halten den Vormarsch auf. Achte auf das Aufblitzen ihrer Zielfernrohre.", "Schalte sie aus und bring den Zug bis auf die Hauptstraße."]]]
static func _war(i: int) -> Dictionary:
	var w: Array = WARS[i]; var m := {"id": "krieg%d" % i, "title": w[0], "kind": w[1], "brief": w[5], "map": "front", "time": "gold", "radio": "war_start" if w[2] == 0 else "war_trench" if w[2] == 1 else "war_trench_ok", "war": {"from": w[2], "to": w[3], "foes": w[4]}, "start": [100, 310, 0], "enemies": [], "hostages": [], "objects": [], "goals": ["war"]}
	if i == 4: m.war.scharf = 1
	return m
static func wars() -> Array: return range(WARS.size()).map(func(i): return _war(i))
static func random_war(level: int) -> Dictionary:
	var a := randi() % 4; var b := mini(4, a + 1 + randi() % 2); var N := ["Wald", "Graben", "Stadtrand", "Hauptstraße", "Marktplatz"]; var m := _war(0); m.id = "zufall_w"; m.kind = "Zufallsauftrag"; m.title = ["Grauer Horizont", "Schweres Wetter", "Letzte Anhöhe", "Kaltes Eisen", "Roter Lehm", "Früher Nebel"][randi() % 6]
	m.war = {"from": a, "to": b, "foes": [0.85, 1.05, 1.3][level], "scharf": randi() % 3}; m.radio = ["war_start", "war_trench", "war_trench_ok", "war_edge_ok"][a]; m.brief = ["Abschnitte: %s." % " → ".join(N.slice(a, b + 1)), "Wer sich hält und wo die Scharfschützen sitzen, ist jedes Mal anders."]; return m

static func _vj() -> Dictionary: return JSON.parse_string(FileAccess.get_file_as_string("res://data/viertel.json"))
const PAIRS := [["bar", "sp"], ["we", "wo"], ["la", "pa"], ["bar", "we"], ["sp", "wo"]]
## the places of a map; in the quarter only those of the given houses
static func place(mn: String, parts: Array = []) -> Dictionary:
	if mn != "viertel": return JSON.parse_string(FileAccess.get_file_as_string("res://data/maps.json"))[mn]
	var J := _vj(); var M := {"name": " und ".join(parts.map(func(k): return J.parts[k].name)), "radio": "start_two", "starts": [], "foes": [], "hostages": [], "objects": [], "floor": []}
	for k in parts:
		var q: Dictionary = J.parts[k]; M.starts.append(q.start)
		for n in ["foes", "hostages", "objects", "floor"]: M[n] += q[n]
	M.edges = J.edges; M.patrols = J.patrols; return M

## the open world: every house has a job, the briefing shows which
const JOBS := {"hostages": "Geiseln befreien", "evidence": "Beweise sichern", "bomb": "Bombe entschärfen", "capture": "Zielperson fassen", "clear": "Haus räumen"}
static func city(level: int, state: Dictionary, sd := 0) -> Dictionary:
	var r := RandomNumberGenerator.new(); r.seed = sd if sd else int(Time.get_unix_time_from_system() * 1000.0); var J := _vj(); var stage := int(state.get("stage", 1)); var free: Array = state.get("done", [])
	var types := ["hostages", "evidence", "bomb", "clear", ["hostages", "evidence", "clear"][r.randi() % 3]]; for i in range(types.size() - 1, 0, -1): var k := r.randi() % (i + 1); var t = types[i]; types[i] = types[k]; types[k] = t
	var m := {"id": "viertel", "city": true, "map": "viertel", "kind": "Offene Welt", "title": "Das Viertel", "goals": [], "radio": "city", "level": level, "stage": stage, "start": J.start, "van": J.van, "edges": J.edges, "jobs": [], "hostages": [], "objects": [], "enemies": []}
	for h in J.parts: m.jobs.append({"id": h, "name": J.parts[h].name, "door": J.parts[h].door, "type": "capture" if h == "pa" else types.pop_back(), "before": h in free})
	return m
## fills the houses, new every time
static func cast_city(m: Dictionary) -> Dictionary:
	var v := m.duplicate(true); var J := _vj(); var soft := []; var hard := []; var n0 := 4 + int(m.level) + mini(3, int(m.stage) - 1)
	for i in v.jobs.size():
		var j: Dictionary = v.jobs[i]; if j.before: continue
		var M: Dictionary = J.parts[j.id]; var fs: Array = M.foes.duplicate(); fs.shuffle(); var hs: Array = M.hostages.duplicate(); hs.shuffle(); var os: Array = M.objects.duplicate(); os.shuffle(); var fl: Array = M.floor.duplicate(); fl.shuffle(); var mine := []; var near := []
		match j.type:
			"hostages": for k in 1 + randi() % 2:
				v.hostages.append({"kind": ["hostage_f", "hostage_m"][(k + i) % 2], "pos": hs[k], "name": "Geisel", "job": i})
				near.append([hs[k], v.hostages.size() - 1])
			"evidence": for k in 1 + randi() % 2: v.objects.append({"type": "evidence", "pos": os[k], "job": i})
			"bomb": v.objects.append({"type": "bomb", "pos": fl[0], "job": i})
			"capture": mine.append({"kind": "boss", "weapon": "pistol", "pos": fs.pop_back(), "vip": true})
		var taken: Array = hs.slice(0, 2) + os.slice(0, 2).map(func(o): return [o[0], o[2]]) + [[fl[0][0], fl[0][2]]]; fs = fs.filter(func(p): return taken.all(func(q): return Vector2(p[0] - q[0], p[1] - q[1]).length() > 0.9))
		for q in near: fs.sort_custom(func(a, b): return Vector2(a[0] - q[0][0], a[1] - q[0][1]).length() < Vector2(b[0] - q[0][0], b[1] - q[0][1]).length()); mine.append({"kind": "guard", "weapon": "pistol", "pos": fs.pop_front(), "holds": q[1]})
		fs.shuffle()
		while mine.size() < n0 + randi() % 2 and not fs.is_empty():
			mine.append({"kind": ["guard", "guard", "shooter", "guard", "heavy"][randi() % 5], "weapon": "ak", "pos": fs.pop_back()})
			if randf() < 0.35 and not fs.is_empty(): var a: Array = mine[-1].pos; var b: Array = fs[-1]; mine[-1].route = [[a[0], a[1], randf_range(3, 8)], [b[0], b[1], randf_range(3, 8)]]
		if j.type == "evidence": mine[-1].burner = true
		if j.type == "hostages" and hs.size() > 2 and randf() < 0.3: mine.append(sham(hs[2]))
		for e in mine: arm(e, soft, hard); e.job = i; v.enemies.append(e)
	var R: Array = J.patrols.duplicate(true); R.shuffle(); var a := Vector2(v.start[0], v.start[1])
	for i in mini(3 + int(m.level), R.size()): # two men each, one with a lamp
		var q: Array = R[i].map(func(c): return [c[0], c[1], randf_range(3, 8)]); if randf() < 0.5: q.reverse()
		if Vector2(q[0][0], q[0][1]).distance_to(a) < 18.0: q = q.slice(2) + q.slice(0, 2)
		for k in 2:
			var e := {"kind": "guard", "weapon": "pistol", "pos": [q[0][0] + k * 1.1, q[0][1] + k * 0.6, 0], "route": q.map(func(c): return [c[0] + k * 1.1, c[1] + k * 0.6, c[2]]), "street": true}; arm(e, soft, hard); if e.kind in ["unarmed", "ambusher"]: e.kind = "guard"; e.weapon = "pistol45"
			if k == 0: e.torch = true
			v.enemies.append(e)
	var C: Array = J.folk.duplicate(); C.shuffle()
	for i in 3: var q: Array = C[(i + 1) % C.size()]; v.enemies.append({"kind": "civ", "body": ["hostage_f", "striped", "sweater"][i], "weapon": "", "civ": true, "pos": [C[i][0], C[i][1], 0], "route": [[C[i][0], C[i][1], randf_range(8, 16)], [q[0] + 0.8, q[1] + 0.6, randf_range(8, 16)]]})
	v.out = randi() % 4; v.ajar = JSON.parse_string(FileAccess.get_file_as_string("res://assets/level/viertel.json")).doors.filter(func(d): return d.a != "aussen" and randf() < 0.18).map(func(d): return d.id)
	return v
## one of them kneels among the hostages and keeps his pistol under the shirt
static func sham(p: Array) -> Dictionary: return {"kind": "guard", "weapon": "pistol", "pos": p, "sham": true, "body": ["hostage_m", "sweater", "striped"][randi() % 3], "courage": 0.75}

# ---------- missions in several steps ----------
## data/ops.json only says what there is to do; who and what is where is dealt out anew at every start
static func ops() -> Array: return JSON.parse_string(FileAccess.get_file_as_string("res://data/ops.json")).map(func(m): return _op_frame(m))
static func _op_frame(m: Dictionary) -> Dictionary:
	m.merge({"goals": [], "radio": "op_start", "enemies": [], "start": place(m.map).starts[0]}, true); return m
const TABLE := {"card": "objects", "case": "objects", "evidence": "objects", "bomb": "floor", "jammer": "floor", "panel": "walls", "cutter": "walls", "term": "racks", "console": "racks"}
static func room_of(p: Vector2) -> String:
	for k in GameAssets.level.rooms: var q: Array = GameAssets.level.rooms[k].rect; if p.x >= q[0] and p.x <= q[2] and p.y >= q[1] and p.y <= q[3]: return k
	return "aussen"
static func cast_op(m: Dictionary) -> Dictionary:
	var v := m.duplicate(true); var M := place(v.map); var shut: Array = M.get("steel_rooms", []) if v.has("locks") else []; v.steel = M.get("steel", []) if v.has("locks") else []; v.locked = v.steel
	v.start = M.starts[randi() % M.starts.size()]; var s0 := Vector2(v.start[0], v.start[1]); var used: Array[Vector2] = []; var rooms := {}
	## one of these places: behind the steel doors, in front of them or anywhere; not beside another one, rather in a room of its own
	var deal := func(l: Array, z: int, lock: String, gap: float) -> Array:
		var best: Array = l[randi() % l.size()]; var bs := -99.0
		for q in l:
			var p := Vector2(q[0], q[z]); var r := room_of(p); var s := randf() * 3.0 - 4.0 * float(rooms.get(r, 0)) - (6.0 if p.distance_to(s0) < 9.0 else 0.0) - (40.0 if used.any(func(u): return u.distance_to(p) < gap) else 0.0)
			if lock == "in" and not r in shut or lock == "out" and r in shut: s -= 20.0
			if s > bs: bs = s; best = q
		var b := Vector2(best[0], best[z]); used.append(b); rooms[room_of(b)] = int(rooms.get(room_of(b), 0)) + 1; return best
	for o in v.objects: o.pos = deal.call(M[TABLE[o.type]], 2, o.get("locked", ""), 1.6)
	for k in v.hostages.size():
		var h: Dictionary = v.hostages[k]; h.pos = deal.call(M.hostages, 1, h.get("locked", ""), 1.0); if not h.has("kind"): h.kind = "hostage_f" if String(h.name).begins_with("Frau") or String(h.name).begins_with("Beamtin") else "hostage_m"
	var holds: Array = M.holds.filter(func(q): return not room_of(Vector2(q[0], q[1])) in shut); if holds.is_empty(): holds = M.holds
	holds.sort_custom(func(a, b): return Vector2(a[0], a[1]).distance_to(s0) > Vector2(b[0], b[1]).distance_to(s0)); var hold: Array = holds[randi() % mini(2, holds.size())]
	var fs: Array = M.foes.filter(func(p): return used.all(func(q): return q.distance_to(Vector2(p[0], p[1])) > 0.9)); fs.shuffle(); var soft := []; var hard := []; var amb := 0; v.enemies = []
	var near := func(p: Vector2) -> Array:
		var b := 0
		for k in fs.size(): if Vector2(fs[k][0], fs[k][1]).distance_to(p) < Vector2(fs[b][0], fs[b][1]).distance_to(p): b = k
		return fs.pop_at(b)
	for st in v.stages: for q in st.goals:
		if q.t == "capture":
			var far := 0; for k in fs.size(): if Vector2(fs[k][0], fs[k][1]).distance_to(s0) * randf_range(0.6, 1.0) > Vector2(fs[far][0], fs[far][1]).distance_to(s0) * 0.8: far = k
			v.enemies.append({"kind": "boss", "weapon": "pistol", "pos": fs.pop_at(far), "vip": true, "tag": q.tag})
		if q.get("at", "") is String and q.get("at", "") == "hold": q.at = [hold[0], hold[1]]; q.name = hold[2]
	for k in v.hostages.size():
		if not v.hostages[k].get("guard", true): continue
		var p: Array = v.hostages[k].pos; v.enemies.append({"kind": "heavy" if k == 1 else "guard", "weapon": "ak" if k == 1 else "pistol", "pos": near.call(Vector2(p[0], p[1])), "holds": k})
	var burn := false
	for o in v.objects:
		if v.enemies.size() >= int(v.foes): break
		var e := {"kind": ["guard", "shooter"][randi() % 2], "weapon": "ak", "pos": near.call(Vector2(o.pos[0], o.pos[2]))}; if o.type == "evidence" and not burn: burn = true; e.burner = true
		v.enemies.append(e)
	while v.enemies.size() < int(v.foes) and not fs.is_empty():
		var p: Array = fs.pop_back(); var e := {"kind": ["guard", "shooter", "guard", "heavy" if v.enemies.size() % 5 == 0 else "guard"][randi() % 4], "weapon": "ak", "pos": p}
		if randf() < 0.45 and not fs.is_empty(): var q: Array = fs[randi() % fs.size()]; e.route = [[p[0], p[1], randf_range(3, 8)], [q[0], q[1], randf_range(3, 8)]]
		v.enemies.append(e)
	for k in v.enemies.size(): var e: Dictionary = v.enemies[k]; amb = arm(e, soft, hard, amb); if v.get("dark", false) and k % 3 == 1: e.torch = true
	v.out = "all" if v.get("dark", false) else randi() % 3
	var ds: Array = GameAssets.level.doors.filter(func(d): return d.a != "aussen" and d.b != "aussen" and not d.id in v.steel).map(func(d): return d.id); ds.shuffle(); v.ajar = ds.slice(0, randi() % 5); v.twist = {}
	return v

const OP_MAPS := ["ubahn", "jva", "hochhaus", "flughafen", "klinik", "lager", "villa"]
static var _last_op := ""
## a long mission put together from building blocks: something that opens the way, two or three jobs, an end under pressure
static func random_op(level: int, sd := 0) -> Dictionary:
	var r := RandomNumberGenerator.new(); r.seed = sd if sd else int(Time.get_unix_time_from_system() * 1000.0); var names: Array = OP_MAPS.duplicate(); if sd == 0: names.erase(_last_op)
	var mn: String = names[r.randi() % names.size()]; _last_op = mn; var M := place(mn); var w := 2 + level
	var m := {"id": "zufall_op", "map": mn, "seed": r.seed, "foes": 8 + level * 2 + (3 if mn in ["ubahn", "jva"] else 0), "hostages": [], "objects": [], "stages": []}
	var obj := func(d: Dictionary) -> int: m.objects.append(d); return m.objects.size() - 1
	var step := func(title: String, goals: Array, more := {}): var s := {"title": title, "goals": goals}; s.merge(more); m.stages.append(s)
	var mix := func(l: Array) -> Array:
		for k in range(l.size() - 1, 0, -1): var q := r.randi() % (k + 1); var t = l[k]; l[k] = l[q]; l[q] = t
		return l
	match r.randi() % 4: # the way in
		0: m.dark = true; step.call("Strom einschalten", [{"t": "use", "o": obj.call({"type": "panel"})}], {"radio": "op_power", "done": "op_power_ok"})
		1: m.locks = true; step.call("Schlüsselkarte finden", [{"t": "use", "o": obj.call({"type": "card", "locked": "out"})}], {"radio": "op_card", "done": "op_card_ok", "loud": [{"hunt": 2, "delay": 4}]})
		2: step.call("Störsender abschalten", [{"t": "use", "o": obj.call({"type": "jammer"})}], {"radio": "op_jammer", "done": "op_jammer_ok"})
		3: step.call("Strom abschalten", [{"t": "use", "o": obj.call({"type": "cutter"})}], {"radio": "op_cut", "loud": [{"wave": w, "delay": 20}]})
	var n := 2 + r.randi() % 2; var folk := []; var code := false
	for k: String in mix.call(["free", "free", "capture", "evidence", "hack", "hold", "choice"]).slice(0, 7):
		if n <= 0: break
		if k == "free" and not folk.is_empty() or k == "capture" and code: continue
		n -= 1; var ev := []; if r.randi() % 4 == 0: ev = [{"wave": w, "delay": r.randf_range(10, 30)}]
		if ev.is_empty() and r.randf() < 0.5: ev = [{"hunt": 1 + level, "delay": r.randf_range(3, 10)}]
		match k:
			"free":
				for q in 2 + r.randi() % 2: m.hostages.append({"name": ["Frau Hoffmann", "Herr Demir", "Frau Novak"][q]}); folk.append(q)
				step.call("Geiseln sichern", [{"t": "free", "who": folk}], {"radio": "op_hosts", "events": ev})
			"capture": code = true; step.call("Zielperson fassen", [{"t": "capture", "tag": "chef", "gives": "code"}], {"radio": "op_capture", "events": ev})
			"evidence":
				var g := []
				for q in 1 + r.randi() % 2: g.append({"t": "use", "o": obj.call({"type": "evidence"})})
				step.call("Beweise sichern", g, {"radio": "op_evidence", "events": ev})
			"hack": step.call("Daten übertragen", [{"t": "hack", "o": obj.call({"type": "term"}), "secs": 50 + level * 10, "waves": [[5, w], [30, w]]}], {"radio": "op_hack", "done": "op_hack_ok"})
			"hold": step.call("Stellung halten", [{"t": "hold", "at": "hold", "secs": 50 + level * 12, "waves": [[4, w], [28, w]]}], {"done": "op_hold_ok"})
			"choice": step.call("Akten oder Anführer", [{"t": "use", "o": obj.call({"type": "evidence"})}, {"t": "capture", "tag": "zwei"}], {"any": true, "radio": "op_choice", "time": 120 - level * 10})
	var last := r.randi() % 3 # the end
	if last == 0:
		if not code: step.call("Code finden", [{"t": "use", "o": obj.call({"type": "case"})}], {"radio": "op_code", "done": "op_code_ok", "time": 190 - level * 15})
		step.call("Bombe entschärfen", [{"t": "use", "o": obj.call({"type": "bomb", "needs": "code"})}], {"must": true, "time": 170 - level * 15, "radio": "op_bombs" if code else "", "events": [{"dark": 1, "delay": 8}] if r.randf() < 0.5 and not m.get("dark", false) else [{"wave": w, "delay": 6}]})
	if folk.is_empty() and last != 0: step.call("Zum Ausgang", [{"t": "reach", "at": "far"}], {"radio": "op_exit", "events": [{"wave": w, "delay": 3}]})
	elif not folk.is_empty(): step.call("Geiseln rausbringen", [{"t": "escort", "who": folk, "at": "start" if last == 1 else "far"}], {"radio": "op_escort", "done": "op_escort_ok", "events": [{"wave": w, "delay": 6}, {"wave": w, "delay": 32}]})
	m.kind = "Großeinsatz, jedes Mal anders"; m.title = ["Stahlnetz", "Langer Schatten", "Schwarze Stunde", "Dominostein", "Kettenglied", "Tiefflug", "Hohlraum", "Brandmauer", "Doppelter Boden", "Nullpunkt"][r.randi() % 10]
	m.brief = [M.name + ". Mindestens %d Bewaffnete, dazu Leute von außen, sobald es laut wird." % m.foes, "%d Schritte. Was in einem schiefgeht, macht den nächsten schwerer." % m.stages.size()]
	if not m.get("dark", false) and r.randf() < 0.35: m.time = "gold"
	return _op_frame(m)

static var _last := ""
static func random(level: int, sd := 0) -> Dictionary:
	var r := RandomNumberGenerator.new(); r.seed = sd if sd else int(Time.get_unix_time_from_system() * 1000.0)
	var names: Array = ["villa", "lager", "hochhaus", "flughafen", "klinik", "ubahn", "jva", "viertel", "viertel"]; if sd == 0: names.erase(_last) # never the same place twice in a row
	var mn: String = names[r.randi() % names.size()]; _last = mn; var parts: Array = PAIRS[r.randi() % PAIRS.size()] if mn == "viertel" else []; var M := place(mn, parts)
	var goals: Array = [["hostages", "clear"], ["evidence", "clear"], ["capture", "evidence"], ["bomb", "hostages"], ["bomb", "clear"], ["capture", "clear"], ["hostages", "evidence"]][r.randi() % 7]
	var m := {"id": "zufall", "map": mn, "seed": r.seed, "goals": goals, "radio": M.radio, "bomb_time": 330 - level * 40, "hostages": [], "objects": [], "enemies": [], "start": M.starts[r.randi() % M.starts.size()]}
	if mn == "viertel": m.parts = parts
	var pick := func(l: Array) -> Array: return l.pop_at(r.randi() % l.size())
	var hs: Array = M.hostages.duplicate(); var obs: Array = M.objects.duplicate(); var fl: Array = M.floor.duplicate(); var fs: Array = M.foes.duplicate()
	if goals.has("hostages"):
		for i in 1 + r.randi() % 2: m.hostages.append({"kind": ["hostage_f", "hostage_m"][i], "pos": pick.call(hs), "name": ["Geisel Hoffmann", "Geisel Demir"][i]})
	if goals.has("evidence"): for i in 1 + r.randi() % 2: m.objects.append({"type": "evidence", "pos": pick.call(obs)})
	if goals.has("bomb"): m.objects.append({"type": "bomb", "pos": pick.call(fl)}); m.radio = "bomb"
	var taken: Array = m.hostages.map(func(h): return h.pos) + m.objects.map(func(o): return [o.pos[0], o.pos[2]])
	fs = fs.filter(func(p): return taken.all(func(q): return Vector2(p[0] - q[0], p[1] - q[1]).length() > 0.9))
	if goals.has("capture"):
		fs.sort_custom(func(a, b): return a[1] < b[1]); var v: Array = fs.pop_at(r.randi() % 4)
		m.enemies.append({"kind": "boss", "weapon": "pistol", "pos": v, "vip": true}); m.radio = "vip"
	for i in m.hostages.size(): # somebody stands guard over each hostage
		var h: Array = m.hostages[i].pos; fs.sort_custom(func(a, b): return Vector2(a[0] - h[0], a[1] - h[1]).length() < Vector2(b[0] - h[0], b[1] - h[1]).length())
		m.enemies.append({"kind": "heavy" if level > 0 and i == 0 else "guard", "weapon": "ak" if level > 0 else "pistol", "pos": fs.pop_front(), "holds": i})
	var n := 5 + level * 2 + (3 if mn == "viertel" else 0)
	while m.enemies.size() < n and not fs.is_empty():
		var p: Array = pick.call(fs); var k: String = ["guard", "guard", "shooter", "guard", "heavy" if level > 0 else "shooter"][r.randi() % 5]
		var e := {"kind": k, "weapon": "pistol" if k == "guard" and r.randf() < 0.6 else "ak", "pos": p}
		if r.randf() < 0.45 and not fs.is_empty():
			var q: Array = fs[r.randi() % fs.size()]; e.route = [[p[0], p[1], r.randf_range(3, 7)], [q[0], q[1], r.randf_range(3, 7)]]
		if r.randf() < 0.14 and k == "guard": e.fake = true; e.courage = 0.0; e.weapon = "pistol"
		m.enemies.append(e)
	if goals.has("evidence"): m.enemies[-1].burner = true
	if r.randf() < 0.22: # power cut: nobody sees, except those who brought a lamp
		m.out = "all"; if m.radio == M.radio: m.radio = "dark"
		for i in m.enemies.size(): if i % 3 == 1 and i < 9: m.enemies[i].torch = true
	m.kind = "Zufallseinsatz"; m.title = ["Nachtfalter", "Kaltfront", "Roter Faden", "Blindgänger", "Eisregen", "Grauzone", "Schwarzlicht", "Endstation", "Glasfront", "Leerlauf", "Kurzschluss", "Dritte Wache"][r.randi() % 12]
	m.brief = [M.name + ". %d Verdächtige gemeldet, die Lage ist unklar." % m.enemies.size(), "Der Strom ist ausgefallen. Einige von ihnen haben Lampen." if m.has("out") else "Jeder Zufallseinsatz ist anders: Ort, Ziele und Gegner werden neu gemischt."]
	if not m.has("out") and r.randf() < 0.4: m.time = "gold"
	return m

## temperaments come from two shuffled decks, so that no two in a row are alike
const SOFT := ["hothead", "quitter", "runner", "unarmed", "rookie", "guard", "runner", "unarmed", "hothead"]
const HARD := ["shooter", "hothead", "marksman", "breaker", "ambusher", "pro"]
static func _deal(deck: Array, src: Array) -> String:
	if deck.is_empty(): deck.append_array(src); deck.shuffle()
	return deck.pop_back()

## gives him a temperament and the weapon that goes with it
static func arm(e: Dictionary, soft: Array, hard: Array, amb := 0) -> int:
	if e.get("vip", false) or e.has("sham"): return amb
	var fixed: bool = e.has("holds") or e.get("burner", false)
	if e.kind == "guard": e.kind = _deal(soft, SOFT)
	elif e.kind == "shooter": e.kind = _deal(hard, HARD)
	if e.has("holds") and e.kind in ["unarmed", "quitter", "runner", "hothead"]: e.kind = ["guard", "rookie"][randi() % 2]
	if e.get("burner", false) and e.kind in ["unarmed", "quitter"]: e.kind = "runner"
	if e.kind == "ambusher": amb += 1; if amb > 1 or fixed: e.kind = "shooter"
	match e.kind:
		"rookie", "runner", "quitter": e.weapon = ["pistol", "pistol", "mp"][randi() % 3]
		"guard": e.weapon = ["pistol", "pistol45", "mp", "ak", "pistol57", "pistol99", "pistol357"][randi() % 7]
		"shooter": e.weapon = ["ak", "mp"][randi() % 2]
		"hothead": e.weapon = ["mp", "mp", "ak"][randi() % 3]
		"breaker": e.weapon = ["shotgun", "autoflinte"][randi() % 2]
		"marksman": e.weapon = "ak"
		"ambusher": e.weapon = ["mp", "pistol45", "pistol99"][randi() % 3]
		"pro": e.weapon = ["mp", "ak"][randi() % 2]
		"unarmed": e.weapon = ""
	if e.kind == "pro": e.weapon = ["kompakt", "bullpup", "pdw", "kampf"][randi() % 4]
	elif e.weapon == "ak": e.weapon = ["ak", "ak", "ostgewehr", "ostgewehr", "kompakt", "bullpup", "kampf"][randi() % 7]
	elif e.weapon == "mp": e.weapon = ["mp", "mp45", "pdw"][randi() % 3]
	return amb

## every start is different: temperaments, weapons, places, way in, open doors, dead lamps
static func vary(m: Dictionary) -> Dictionary: return m.duplicate(true) if m.has("war") else m if m.has("raw") else secure(cast(m) if m.has("spot") else cast_city(m) if m.has("city") else cast_op(m) if m.has("stages") else _vary(m))

# ---------- a safe place to begin ----------
const NEAR := 7.5            ## nobody armed stands or passes closer than this to the start
const SEEN := 30.0           ## nor in plain sight of it within this distance
static var _tall: Array = [] ## walls and closed doors as rectangles seen from above
static func _walls(v: Dictionary) -> void:
	_tall = []
	for q in GameAssets.level.solids: if q[6] != "glass" and q[1] < 1.3 and q[4] > 1.7: _tall.append(Rect2(q[0], q[2], q[3] - q[0], q[5] - q[2]))
	for d in GameAssets.level.doors:
		if d.id in v.get("ajar", []): continue
		_tall.append(Rect2(float(d.s) - 0.55, float(d.c) - 0.1, 1.1, 0.2) if d.axis == "x" else Rect2(float(d.c) - 0.1, float(d.s) - 0.55, 0.2, 1.1))
static func _sees(a: Vector2, b: Vector2) -> bool:
	for q: Rect2 in _tall:
		if q.position.x > maxf(a.x, b.x) or q.end.x < minf(a.x, b.x) or q.position.y > maxf(a.y, b.y) or q.end.y < minf(a.y, b.y): continue
		var c := [q.position, Vector2(q.end.x, q.position.y), q.end, Vector2(q.position.x, q.end.y)]
		for i in 4: if Geometry2D.segment_intersects_segment(a, b, c[i], c[(i + 1) % 4]) != null: return false
	return true
static func risky(p: Array, st: Array) -> bool:
	var a := Vector2(p[0], p[1]); var b := Vector2(st[0], st[1]); var d := a.distance_to(b)
	return d < NEAR or d < SEEN and _sees(a, b)
## how many armed men could trouble him right at the start
static func threats(v: Dictionary, st: Array) -> Array: return v.enemies.filter(func(e): return not e.get("civ", false) and (risky(e.pos, st) or e.get("route", []).any(func(w): return risky(w, st))))
## takes the best of the ways in and moves everybody else out of sight of it
static func secure(v: Dictionary) -> Dictionary:
	if v.has("spot"): # out in the open: patrols keep away from the place where he starts
		for e in v.enemies:
			if e.get("civ", false) or not e.has("route") or e.get("vip", false): continue
			var w: Array = e.route.filter(func(q): return Vector2(q[0] - v.start[0], q[1] - v.start[1]).length() > 30.0)
			if w.is_empty(): continue
			e.route = w; e.pos = [w[0][0], w[0][1], 0]
			if w.size() < 2: e.erase("route")
		return v
	var M: Dictionary = {"starts": [v.start], "foes": []} if v.has("city") else place(v.map, v.get("parts", [])); var room := func(p: Array) -> String:
		for k in GameAssets.level.rooms: var q: Array = GameAssets.level.rooms[k].rect; if p[0] >= q[0] and p[0] <= q[2] and p[1] >= q[1] and p[1] <= q[3]: return k
		return "aussen"
	_walls(v); var stuck := func(e: Dictionary) -> bool: return e.has("holds") or e.has("sham") or e.get("vip", false)
	var best: Array = v.start; var bn := 99.0
	for st in M.starts: # those who cannot be moved weigh most
		var l := threats(v, st); var n: float = l.size() + 10.0 * l.filter(func(e): return stuck.call(e) and risky(e.pos, st)).size() + (0.0 if st == v.start else 0.5)
		if n < bn: bn = n; best = st
	v.start = best; var here: String = room.call(best)
	if here != "aussen": # the doors of the first room are shut
		v.ajar = v.get("ajar", []).filter(func(id): return not GameAssets.level.doors.any(func(d): return d.id == id and here in [d.a, d.b])); _walls(v)
	var free: Array = M.foes.filter(func(p): return not risky(p, best)); free.shuffle()
	for e in threats(v, best):
		if e.has("route"):
			e.route = e.route.filter(func(w): return not risky(w, best))
			if not e.route.is_empty() and not stuck.call(e) and risky(e.pos, best): e.pos = [e.route[0][0], e.route[0][1], e.pos[2]]
			if e.route.size() < 2: e.erase("route")
		if not risky(e.pos, best) or e.has("holds") or e.has("sham"): continue
		for p in free: if v.enemies.all(func(o): return Vector2(p[0] - o.pos[0], p[1] - o.pos[1]).length() > 1.2) and v.hostages.all(func(o): return Vector2(p[0] - o.pos[0], p[1] - o.pos[1]).length() > 0.9): e.pos = p; break
	for e in threats(v, best): # whoever holds a hostage goes with her to another place
		if not e.has("holds") and not e.has("sham"): continue
		if e.has("sham"): v.enemies.erase(e); continue
		for p in M.hostages:
			if risky(p, best) or v.hostages.any(func(o): return Vector2(p[0] - o.pos[0], p[1] - o.pos[1]).length() < 0.9): continue
			var by: Array = free.filter(func(q): return v.enemies.all(func(o): return Vector2(q[0] - o.pos[0], q[1] - o.pos[1]).length() > 1.0)); if by.is_empty(): break
			by.sort_custom(func(x, y): return Vector2(x[0] - p[0], x[1] - p[1]).length() < Vector2(y[0] - p[0], y[1] - p[1]).length()); v.hostages[int(e.holds)].pos = p; e.pos = by[0]; break
	if threats(v, best).size() > 0 and v.has("city"): for e in threats(v, best): v.enemies.erase(e) # a patrol without a way of its own
	return v

static func _vary(m: Dictionary) -> Dictionary:
	var v := m.duplicate(true); var M := place(v.map, v.get("parts", [])); var fs: Array = M.foes.duplicate(); fs.shuffle(); var soft := []; var hard := []
	v.start = M.starts[randi() % M.starts.size()]; var far := func(p, d: float) -> bool: return Vector2(p[0] - v.start[0], p[1] - v.start[1]).length() > d
	var used: Array = v.enemies.map(func(e): return e.pos) + v.hostages.map(func(h): return h.pos) + v.objects.map(func(o): return [o.pos[0], o.pos[2]]) + [v.start]; var amb := 0
	for e in v.enemies:
		var fixed: bool = e.has("holds") or e.get("burner", false) or e.get("vip", false)
		if not e.get("vip", false) and not e.get("fake", false):
			amb = arm(e, soft, hard, amb)
		if not fixed and randf() < 0.65 or not far.call(e.pos, 5.0):
			for p in fs: if used.all(func(q): return Vector2(p[0] - q[0], p[1] - q[1]).length() > 1.2) and far.call(p, 6.0): e.pos = p; e.erase("route"); used.append(p); break
		if not e.has("route") and not fixed and randf() < 0.35: var q: Array = fs[randi() % fs.size()]; if far.call(q, 6.0): e.route = [[e.pos[0], e.pos[1], randf_range(3, 8)], [q[0], q[1], randf_range(3, 8)]]
	var ds: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/level/%s.json" % v.map)).doors.filter(func(d): return d.a != "aussen" and d.b != "aussen").map(func(d): return d.id); ds.shuffle(); v.ajar = ds.slice(0, randi() % 4)
	if not v.has("out"): v.out = randi() % 3
	if v.id != "nachtriegel" and not v.has("twist"): # the first mission stays plain
		var tw := {}; var at: Array = M.get("edges", M.starts)
		if randf() < 0.4: tw.late = {"t": randf_range(35, 75), "n": 2 + randi() % 2, "at": at}
		elif randf() < 0.3 and v.out is not String: tw.cut = randf_range(40, 110)
		v.twist = tw
		var free: Array = M.hostages.filter(func(p): return used.all(func(q): return Vector2(p[0] - q[0], p[1] - q[1]).length() > 1.0))
		if v.goals.has("hostages") and not free.is_empty() and randf() < 0.3: v.enemies.append(sham(free[randi() % free.size()]))
	if v.map == "viertel": # a patrol in the street between the houses
		var c := Vector2(v.start[0], v.start[1]); var R: Array = M.patrols.duplicate(true); R.sort_custom(func(x, y): return Vector2(x[1][0], x[1][1]).distance_to(c) < Vector2(y[1][0], y[1][1]).distance_to(c)); var q: Array = R[randi() % 3].map(func(k): return [k[0], k[1], randf_range(3, 8)]); q.sort_custom(func(x, y): return Vector2(x[0], x[1]).distance_to(c) > Vector2(y[0], y[1]).distance_to(c))
		for k in 2:
			var e := {"kind": "guard", "weapon": ["ak", "mp"][k], "pos": [q[0][0] + k, q[0][1] + 0.6 * k, 0], "route": q.map(func(w): return [w[0] + k, w[1] + 0.6 * k, w[2]])}; if k == 0: e.torch = true
			v.enemies.append(e)
	return v

static func goal_text(m: Dictionary) -> Array:
	if m.has("war"): var N := ["Vorposten im Wald nehmen", "Schützengraben nehmen und halten", "Stadtrand nehmen", "Hauptstraße nehmen und halten", "Marktplatz nehmen, Fahne hissen"]; return N.slice(int(m.war.from), int(m.war.to) + 1)
	if m.has("spot"): return ["Unerkannt %s erreichen" % m.where, "Zielperson erkennen und ausschalten", "Zum Startpunkt zurückziehen"]
	if m.has("stages"): return range(m.stages.size()).map(func(k): return "%d.  %s" % [k + 1, m.stages[k].title])
	if m.has("city"): return m.jobs.map(func(j): return "%s: %s" % [j.name, "frei" if j.before else JOBS[j.type]])
	var h: int = m.hostages.size(); var ev: int = m.objects.filter(func(o): return o.type == "evidence").size(); var l := []
	for g in m.goals:
		l.append({"hostages": "Geisel lebend sichern" if h == 1 else "Alle %d Geiseln lebend sichern" % h, "evidence": "Beweise sichern" if ev == 1 else "%d Beweisstücke sichern" % ev, "bomb": "Bombe finden und entschärfen", "capture": "Zielperson lebend festnehmen", "clear": "Alle Verdächtigen festnehmen oder ausschalten"}[g])
	return l
