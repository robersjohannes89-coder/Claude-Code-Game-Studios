# PROTOTYPE - NOT FOR PRODUCTION
class_name Missions
extends RefCounted
## Fixed missions from data/missions and a generator that mixes new ones from data/maps.json.

static func all() -> Array:
	var l := []
	for f in ["nachtriegel", "stille_post", "hafenlicht", "zeitzuender", "letzte_schicht"]:
		l.append(JSON.parse_string(FileAccess.get_file_as_string("res://data/missions/%s.json" % f)))
	return l

static func random(level: int, sd := 0) -> Dictionary:
	var r := RandomNumberGenerator.new(); r.seed = sd if sd else int(Time.get_unix_time_from_system() * 1000.0)
	var maps: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps.json"))
	var mn: String = maps.keys()[r.randi() % maps.size()]; var M: Dictionary = maps[mn]
	var goals: Array = [["hostages", "clear"], ["evidence", "clear"], ["capture", "evidence"], ["bomb", "hostages"], ["bomb", "clear"], ["capture", "clear"], ["hostages", "evidence"]][r.randi() % 7]
	var m := {"id": "zufall", "map": mn, "seed": r.seed, "goals": goals, "radio": "start2" if mn == "lager" else "start", "bomb_time": 330 - level * 40, "hostages": [], "objects": [], "enemies": [], "start": M.starts[r.randi() % M.starts.size()]}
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
	m.kind = "Zufallseinsatz"; m.title = ["Nachtfalter", "Kaltfront", "Roter Faden", "Blindgänger", "Eisregen", "Grauzone", "Schwarzlicht", "Endstation"][r.randi() % 8]
	m.brief = [M.name + ". %d Verdächtige gemeldet, die Lage ist unklar." % m.enemies.size(), "Jeder Zufallseinsatz ist anders: Ort, Ziele und Gegner werden neu gemischt."]
	return m

static func goal_text(m: Dictionary) -> Array:
	var h: int = m.hostages.size(); var ev: int = m.objects.filter(func(o): return o.type == "evidence").size(); var l := []
	for g in m.goals:
		l.append({"hostages": "Geisel lebend sichern" if h == 1 else "Alle %d Geiseln lebend sichern" % h, "evidence": "Beweise sichern" if ev == 1 else "%d Beweisstücke sichern" % ev, "bomb": "Bombe finden und entschärfen", "capture": "Zielperson lebend festnehmen", "clear": "Alle Verdächtigen festnehmen oder ausschalten"}[g])
	return l
