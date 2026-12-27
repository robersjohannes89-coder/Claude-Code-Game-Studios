# PROTOTYPE - NOT FOR PRODUCTION
class_name Missions
extends RefCounted
## Fixed missions from data/missions and a generator that mixes new ones from data/maps.json.

static func all() -> Array:
	var l := []
	for f in ["nachtriegel", "stille_post", "hafenlicht", "zeitzuender", "letzte_schicht", "hochhaus", "flughafen", "klinik"]:
		l.append(JSON.parse_string(FileAccess.get_file_as_string("res://data/missions/%s.json" % f)))
	return l

## precision missions: data/sniper.json holds places and people, this puts one night together
static func _sj() -> Dictionary: return JSON.parse_string(FileAccess.get_file_as_string("res://data/sniper.json"))
static func snipers() -> Array:
	var J := _sj(); var l := []
	for c in J.missions: var m: Dictionary = c.duplicate(true); m.kind = J.maps[c.map].name; l.append(_frame(m, J))
	return l
static func _frame(m: Dictionary, J: Dictionary) -> Dictionary:
	var M: Dictionary = J.maps[m.map]; m.cfg = {"spot": m.spot, "start": m.start}; m.look = J.looks[m.body][0]; m.where = M.spots[m.spot][3]; m.spot = M.spots[m.spot]; m.start = M.starts[m.start]; m.car = M.car
	m.merge({"goals": ["sniper"], "radio": "sn_start", "hostages": [], "objects": [], "enemies": []}, true); return m
static func random_sniper(level: int, sd := 0) -> Dictionary:
	var r := RandomNumberGenerator.new(); r.seed = sd if sd else int(Time.get_unix_time_from_system() * 1000.0); var J := _sj(); var mn: String = J.maps.keys()[r.randi() % 2]; var M: Dictionary = J.maps[mn]
	var m := {"id": "zufall_s", "map": mn, "kind": "Zufallsauftrag", "spot": r.randi() % M.spots.size(), "start": r.randi() % M.starts.size(), "body": J.looks.keys()[r.randi() % J.looks.size()], "posts": 2 + level, "patrols": 2 + level, "civs": r.randi() % 3, "depart": 560 - level * 70 - r.randi() % 60}
	m.title = ["Langer Atem", "Schwarzes Glas", "Eine Kugel", "Nordwind", "Kaltes Auge", "Letzter Gang", "Fadenkreuz", "Tote Stunde"][r.randi() % 8]; m.brief = [M.name + ". %d Bewaffnete, davon %d auf Streife." % [m.posts + m.patrols + 1, m.patrols], "Ort, Ziel, Streifen und Abfahrt werden jedes Mal neu gemischt."]
	if r.randf() < 0.4: m.time = "gold"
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
	R.sort_custom(func(x, y): return near.call(x) < near.call(y)); var first: Array = R.slice(0, 3); first.shuffle(); R = first.slice(0, 2) + first.slice(2) + R.slice(3)
	for i in mini(int(m.patrols), R.size()):
		var q: Array = R[i].map(func(c): return [c[0] + randf_range(-1.5, 1.5), c[1] + randf_range(-1.5, 1.5), randf_range(3, 8)]); if randf() < 0.5: q.reverse()
		var k := randi() % 3; q = q.slice(k) + q.slice(0, k); if Vector2(q[0][0] - a.x, q[0][1] - a.y).length() < 16.0: q = q.slice(1) + q.slice(0, 1)
		v.enemies.append({"kind": "guard", "body": looks[randi() % looks.size()], "weapon": ["ak", "mp"][randi() % 2], "pos": [q[0][0], q[0][1], 0], "route": q, "torch": true})
	var folk := ["hostage_f", "striped", "sweater", "hostage_m"]; folk.erase(m.body)
	for i in mini(int(m.civs), C.size()): var e := {"kind": "civ", "body": folk[i % folk.size()], "weapon": "", "pos": C[i], "civ": true}; var q: Array = C[(i + 1) % C.size()]; e.route = [[C[i][0], C[i][1], randf_range(10, 20)], [q[0] + 1.2, q[1] + 1.0, randf_range(8, 16)]]; v.enemies.append(e)
	return v

static var _last := ""
static func random(level: int, sd := 0) -> Dictionary:
	var r := RandomNumberGenerator.new(); r.seed = sd if sd else int(Time.get_unix_time_from_system() * 1000.0)
	var maps: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps.json"))
	var names: Array = maps.keys(); if sd == 0: names.erase(_last) # never the same place twice in a row
	var mn: String = names[r.randi() % names.size()]; _last = mn; var M: Dictionary = maps[mn]
	var goals: Array = [["hostages", "clear"], ["evidence", "clear"], ["capture", "evidence"], ["bomb", "hostages"], ["bomb", "clear"], ["capture", "clear"], ["hostages", "evidence"]][r.randi() % 7]
	var m := {"id": "zufall", "map": mn, "seed": r.seed, "goals": goals, "radio": M.radio, "bomb_time": 330 - level * 40, "hostages": [], "objects": [], "enemies": [], "start": M.starts[r.randi() % M.starts.size()]}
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
	var n := 5 + level * 2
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

## every start is different: temperaments, weapons, places, way in, open doors, dead lamps
static func vary(m: Dictionary) -> Dictionary:
	if m.has("spot"): return cast(m)
	var v := m.duplicate(true); var maps: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps.json")); var M: Dictionary = maps[v.map]; var fs: Array = M.foes.duplicate(); fs.shuffle(); var soft := []; var hard := []
	v.start = M.starts[randi() % M.starts.size()]; var far := func(p, d: float) -> bool: return Vector2(p[0] - v.start[0], p[1] - v.start[1]).length() > d
	var used: Array = v.enemies.map(func(e): return e.pos) + v.hostages.map(func(h): return h.pos) + v.objects.map(func(o): return [o.pos[0], o.pos[2]]) + [v.start]; var amb := 0
	for e in v.enemies:
		var fixed: bool = e.has("holds") or e.get("burner", false) or e.get("vip", false)
		if not e.get("vip", false) and not e.get("fake", false):
			if e.kind == "guard": e.kind = _deal(soft, SOFT)
			elif e.kind == "shooter": e.kind = _deal(hard, HARD)
			if e.has("holds") and e.kind in ["unarmed", "quitter", "runner", "hothead"]: e.kind = ["guard", "rookie"][randi() % 2]
			if e.get("burner", false) and e.kind in ["unarmed", "quitter"]: e.kind = "runner"
			if e.kind == "ambusher": amb += 1; if amb > 1 or fixed: e.kind = "shooter"
			match e.kind:
				"rookie", "runner", "quitter": e.weapon = ["pistol", "pistol", "mp"][randi() % 3]
				"guard": e.weapon = ["pistol", "pistol45", "mp", "ak", "pistol57", "pistol99"][randi() % 6]
				"shooter": e.weapon = ["ak", "mp"][randi() % 2]
				"hothead": e.weapon = ["mp", "mp", "ak"][randi() % 3]
				"breaker": e.weapon = "shotgun"
				"marksman": e.weapon = "ak"
				"ambusher": e.weapon = ["mp", "pistol45", "pistol99"][randi() % 3]
				"pro": e.weapon = ["mp", "ak"][randi() % 2]
				"unarmed": e.weapon = ""
			if e.kind == "pro": e.weapon = ["kompakt", "bullpup", "pdw", "kampf"][randi() % 4]
			elif e.weapon == "ak": e.weapon = ["ak", "ak", "ak", "kompakt", "bullpup", "kampf"][randi() % 6]
			elif e.weapon == "mp": e.weapon = ["mp", "mp", "pdw"][randi() % 3]
		if not fixed and randf() < 0.65 or not far.call(e.pos, 5.0):
			for p in fs: if used.all(func(q): return Vector2(p[0] - q[0], p[1] - q[1]).length() > 1.2) and far.call(p, 6.0): e.pos = p; e.erase("route"); used.append(p); break
		if not e.has("route") and not fixed and randf() < 0.35: var q: Array = fs[randi() % fs.size()]; if far.call(q, 6.0): e.route = [[e.pos[0], e.pos[1], randf_range(3, 8)], [q[0], q[1], randf_range(3, 8)]]
	var ds: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/level/%s.json" % v.map)).doors.filter(func(d): return d.a != "aussen" and d.b != "aussen").map(func(d): return d.id); ds.shuffle(); v.ajar = ds.slice(0, randi() % 4)
	if not v.has("out"): v.out = randi() % 3
	return v

static func goal_text(m: Dictionary) -> Array:
	if m.has("spot"): return ["Unerkannt %s erreichen" % m.where, "Zielperson erkennen und ausschalten", "Zum Startpunkt zurückziehen"]
	var h: int = m.hostages.size(); var ev: int = m.objects.filter(func(o): return o.type == "evidence").size(); var l := []
	for g in m.goals:
		l.append({"hostages": "Geisel lebend sichern" if h == 1 else "Alle %d Geiseln lebend sichern" % h, "evidence": "Beweise sichern" if ev == 1 else "%d Beweisstücke sichern" % ev, "bomb": "Bombe finden und entschärfen", "capture": "Zielperson lebend festnehmen", "clear": "Alle Verdächtigen festnehmen oder ausschalten"}[g])
	return l
