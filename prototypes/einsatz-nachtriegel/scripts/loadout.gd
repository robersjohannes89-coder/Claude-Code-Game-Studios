# PROTOTYPE - NOT FOR PRODUCTION
class_name Loadout
extends RefCounted
## What the player carries: numbers for the game and a finished model for hands and menu.

static var DATA := {}
static var kit := {"rifle": "rifle", "optic": "dot", "muzzle": "supp", "grip": "none", "laser": "none", "mag": "std", "pistol": "p9", "p_optic": "iron", "p_muzzle": "supp", "team": "2"}
## [key, label, [[id, name, what it does]]]
const MAIN := [["rifle", "Waffe", [["rifle", "Sturmgewehr", "Ausgewogen, auch auf Distanz präzise"], ["mp", "MP", "Wenig Rückstoß und wendig, dafür weniger Wucht"], ["shotgun", "Flinte", "Verheerend auf kurze Distanz, lädt langsam"]]],
	["optic", "Visier", [["iron", "Kimme", "Offenes Visier, freie Sicht zur Seite"], ["dot", "Rotpunkt", "Schnell am Ziel"], ["holo", "Holo", "Großes Sichtfenster mit Ring"], ["x2", "2-fach", "Leichte Vergrößerung"], ["x4", "4-fach", "Für lange Flure, zielt langsamer an"]]],
	["muzzle", "Mündung", [["none", "Ohne", "Laut, volle Wucht"], ["supp", "Schalldämpfer", "Leise Schüsse, etwas weniger Wucht"], ["comp", "Kompensator", "Ein Drittel weniger Rückstoß, lauter"]]],
	["grip", "Griff", [["none", "Ohne", ""], ["vert", "Senkrecht", "Weniger Rückstoß"], ["angle", "Schräg", "Zielt schneller an"]]],
	["laser", "Laser", [["none", "Ohne", ""], ["laser", "Laser", "Genauer aus der Hüfte und schüchtert ein"]]],
	["mag", "Magazin", [["std", "Normal", ""], ["big", "Groß", "Mehr Schuss, lädt langsamer"]]]]
const SIDE := [["pistol", "Waffe", [["p9", "Dienstpistole", "15 Schuss, gut zu beherrschen"], ["p45", "Schwere Pistole", "8 Schuss mit viel Wucht"]]],
	["p_optic", "Visier", [["iron", "Kimme", "Leuchtpunkte für dunkle Räume"], ["mini", "Rotpunkt", "Schnell am Ziel"]]],
	["p_muzzle", "Mündung", [["none", "Ohne", "Laut, volle Wucht"], ["supp", "Schalldämpfer", "Leise Schüsse, etwas weniger Wucht"], ["comp", "Kompensator", "Weniger Rückstoß, lauter"]]]]

const TEAM := [["team", "Kollegen", [["0", "Allein", "Du gehst allein rein"], ["1", "Einer", "Ein Kollege deckt dich"], ["2", "Zwei", "Zwei Kollegen, einer sichert nach hinten"], ["3", "Drei", "Volles Team, in engen Räumen wird es eng"]]]]

static func data() -> Dictionary:
	if DATA.is_empty(): DATA = JSON.parse_string(FileAccess.get_file_as_string("res://data/weapons.json"))
	return DATA

static func adopt(k: Dictionary) -> void:
	for list in [MAIN, SIDE, TEAM]: for row in list: if k.has(row[0]) and row[2].any(func(o): return o[0] == k[row[0]]): kit[row[0]] = k[row[0]]

static func label(key: String) -> String:
	for list in [MAIN, SIDE]: for row in list: if row[0] == key: for o in row[2]: if o[0] == kit[key]: return o[1]
	return ""

static func stats(slot: String) -> Dictionary:
	if slot == "taser": var z: Dictionary = data().taser.duplicate(); z.merge({"optic_id": "iron", "suppressed": false, "laser_on": true, "zoom": 1.0, "fov": 62.0, "sight": Vector3(0, -0.0505, z.eye), "tip": Vector3(0, z.muzzle[0], z.muzzle[1])}); return z
	var w: Dictionary = data()[kit[slot]].duplicate(); var side := slot == "pistol"
	var mz: String = kit.p_muzzle if side else kit.muzzle; w.optic_id = kit.p_optic if side else kit.optic
	w.suppressed = mz == "supp"; w.laser_on = not side and kit.laser == "laser"; w.zoom = 1.0; w.fov = 60.0 if side else 54.0
	if mz == "supp": w.damage *= Game.T.suppressor.damage; w.noise *= Game.T.suppressor.noise
	if mz == "comp": w.recoil *= 0.67; w.noise *= 1.15
	if not side:
		if kit.grip == "vert": w.recoil *= 0.8
		if kit.grip == "angle": w.ads_t *= 1.35
		if kit.mag == "big": w.mag = w.big; w.reload *= 1.2; w.move *= 0.98
		if w.laser_on: w.spread_hip *= 0.55 if w.pellets == 1 else 0.8
		if kit.optic == "x2": w.fov = 30.0; w.zoom = 2.0; w.ads_t *= 0.85; w.spread_ads *= 0.85
		if kit.optic == "x4": w.fov = 16.0; w.zoom = 4.0; w.ads_t *= 0.65; w.spread_ads *= 0.7
		if kit.optic == "iron": w.ads_t *= 1.1
	var line: float = 0.0404 if not side else (0.0475 - w.optic[0] if kit.p_optic == "iron" else 0.0205)
	w.sight = Vector3(0, -(w.optic[0] + line), w.eye); w.tip = Vector3(0, w.muzzle[0], w.muzzle[1] - (w.supp[1] if mz == "supp" else 0.03) - 0.02)
	return w

## the rifle of the colleagues: red dot, foregrip, and as quiet as yours
static func issue() -> Node3D:
	var k := kit; kit = kit.duplicate(); kit.merge({"rifle": "rifle", "optic": "dot", "grip": "vert", "laser": "none", "mag": "std"}, true); var n := build("rifle"); kit = k; return n

static func build(slot: String) -> Node3D:
	if slot == "taser": var z: Node3D = (load("res://assets/models/taser.glb") as PackedScene).instantiate(); GameAssets.dress(z); return z
	var w: Dictionary = data()[kit[slot]]; var side := slot == "pistol"
	var root: Node3D = (load("res://assets/models/%s.glb" % w.model) as PackedScene).instantiate()
	var on := {"mag": kit.mag == "std", "magbig": kit.mag == "big", "iron": kit.optic == "iron"}
	for n in on: var q := root.find_child(n, true, false) as Node3D; if q: q.visible = on[n]
	var add := func(n: String, p: Vector3): var a: Node3D = (load("res://assets/models/att_%s.glb" % n) as PackedScene).instantiate(); a.position = p; root.add_child(a)
	var op: String = kit.p_optic if side else kit.optic
	if op != "iron": add.call(op, Vector3(0, w.optic[0], w.optic[1] + (0.02 if op == "x4" else 0.0)))
	var mz: String = kit.p_muzzle if side else kit.muzzle; var mp := Vector3(0, w.muzzle[0], w.muzzle[1])
	if mz == "supp": add.call(w.supp[0], mp)
	elif mz == "comp": add.call("comp9" if side else "comp", mp - Vector3(0, 0, 0.006))
	if not side:
		if kit.laser == "laser": add.call("laser", Vector3(0, w.laser[0], w.laser[1]))
		if kit.grip != "none": add.call(kit.grip, Vector3(0, w.grip[0], w.grip[1]))
	GameAssets.dress(root); return root
