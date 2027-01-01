# PROTOTYPE - NOT FOR PRODUCTION
class_name Loadout
extends RefCounted
## What the player carries: numbers for the game and a finished model for hands and menu.

static var DATA := {}
static var kit := {"rifle": "rifle", "optic": "dot", "muzzle": "supp", "grip": "none", "laser": "none", "mag": "std", "pistol": "p9", "p_optic": "iron", "p_muzzle": "supp", "team": "2", "s_rifle": "sr", "s_optic": "x25", "s_muzzle": "supp", "s_pod": "bipod", "gren": "mix", "head": "both", "w_a": "sr", "w_b": "mp", "wa_optic": "dot", "wa_muzzle": "supp", "wa_grip": "none", "wa_laser": "none", "wa_mag": "std", "wb_optic": "dot", "wb_muzzle": "none", "wb_grip": "vert", "wb_laser": "none", "wb_mag": "std"}
static var war := false      ## in the field: two long arms of one's choice (slots rifle and smg), pistol and the laser that calls the guns
static var sniper := false   ## on a precision mission the long rifle replaces the main weapon
static func now(slot := "") -> Dictionary:
	if war and slot != "pistol":
		var k := kit.duplicate(); k.smg = kit.w_b; var p := "wb_" if slot == "smg" else "wa_"; var key: String = kit.w_b if slot == "smg" else kit.w_a
		k["smg" if slot == "smg" else "rifle"] = key
		if is_long(key): k.merge({"optic": kit.s_optic, "muzzle": kit.s_muzzle, "grip": kit.s_pod, "laser": "none", "mag": "std"}, true)
		else: for q in ["optic", "muzzle", "grip", "laser", "mag"]: k[q] = kit[p + q]
		return k
	if not sniper: return kit
	var k := kit.duplicate(); k.merge({"rifle": kit.s_rifle, "optic": kit.s_optic, "muzzle": kit.s_muzzle, "grip": kit.s_pod, "laser": "none", "mag": "std"}, true); return k
## a precision rifle: wind, turret, variable scope. Only ever in the slot "rifle"
static func is_long(key: String) -> bool: return data()[key].has("v0")

# ---------- what is in a slot: {gun, optic, muzzle, grip, laser, mag}, so that guns can change in the field ----------
static func held_of(slot: String) -> Dictionary:
	var K := now(slot); var side := slot == "pistol"
	return {"gun": K[slot], "optic": K.p_optic if side else K.optic, "muzzle": K.p_muzzle if side else K.muzzle, "grip": "none" if side else K.grip, "laser": "none" if side else K.laser, "mag": "std" if side else K.mag}
static func with_held(slot: String, h: Dictionary) -> Dictionary:
	var k := kit.duplicate(); k[slot] = h.gun
	if slot == "pistol": k.p_optic = h.optic; k.p_muzzle = h.muzzle
	else: for q in ["optic", "muzzle", "grip", "laser", "mag"]: k[q] = h[q]
	return k
## an enemy's weapon (model name) as the player holds it. There is no AK for the hands: the eastern rifle stands in
const FROM := {"pistol": "p9", "pistol45": "p45", "pistol57": "p57", "pistol99": "p99", "pistol357": "revolver", "ak": "ostgewehr"}
static func key_of(kind: String) -> String: return FROM.get(kind, kind)
## the model that lies on the ground for a weapon of his, by the names the enemies know
static func lay_kind(key: String) -> String: var m: String = data()[key].model; return "pistol357" if m == "revolver" else m
## name on the pick-up button, and on the small swap button
const FULL := {"rifle": "Sturmgewehr", "kompakt": "Kompaktgewehr", "bullpup": "Bullpup", "kampf": "Kampfgewehr 7,62", "mg": "MG", "mp": "MP", "pdw": "P90", "ostgewehr": "Ost 7,62", "autoflinte": "Autoflinte", "mp45": "MP .45", "werfer": "Werfer", "shotgun": "Flinte", "am50": "Gewehr .50", "sr": "Repetiergewehr", "wa": "WA 2000", "p9": "Dienstpistole", "p45": "Pistole .45", "p57": "Five-seveN", "p99": "P99", "revolver": "Revolver"}
const SHORT := {"rifle": "GEWEHR", "kompakt": "KOMPAKT", "bullpup": "BULLPUP", "kampf": "7,62", "mg": "MG", "mp": "MP", "pdw": "P90", "ostgewehr": "OST 7,62", "autoflinte": "AUTOFL.", "mp45": "MP .45", "werfer": "WERFER", "shotgun": "FLINTE", "am50": ".50", "sr": "REPETIER", "wa": "WA 2000", "p9": "PISTOLE", "p45": "PIST. .45", "p57": "FIVE-7", "p99": "P99", "revolver": "REVOLVER"}
## [key, label, [[id, name, what it does]]]
const MAIN := [["rifle", "Waffe", [["rifle", "Sturmgewehr", "Ausgewogen, auch auf Distanz präzise"], ["kompakt", "Kompakt", "Kurzes Sturmgewehr, schnell im Anschlag, stößt stärker"], ["bullpup", "Bullpup", "Magazin hinter dem Griff: kurz und ruhig, lädt langsamer"], ["kampf", "7,62", "Kampfgewehr mit 20 Schuss, geht eher durch Westen, schwer und laut"], ["mg", "MG", "100 Schuss im Gurtkasten: hält einen Flur frei, schwer, langes Nachladen"], ["mp", "MP", "Wenig Rückstoß und wendig, dafür weniger Wucht"], ["pdw", "P90", "50 Schuss, sehr kurz und wendig, wenig Wucht je Treffer"], ["ostgewehr", "Ost 7,62", "Wuchtig und unverwüstlich, stößt stark, lauter Spannhebel rechts"], ["autoflinte", "Autoflinte", "8 Schuss Schrot im Magazin, schnell hintereinander, tritt kräftig"], ["mp45", "MP .45", "Langsame, schwere Kugeln: gedämpft sehr leise"], ["werfer", "Werfer", "Schießt Gas- oder Blendgranaten durch den Raum, je nach Granatenwahl. Verletzt niemanden"], ["shotgun", "Flinte", "Verheerend auf kurze Distanz, lädt langsam"]]],
	["optic", "Visier", [["iron", "Kimme", "Offenes Visier, freie Sicht zur Seite"], ["dot", "Rotpunkt", "Schnell am Ziel"], ["holo", "Holo", "Großes Sichtfenster mit Ring"], ["x2", "2-fach", "Leichte Vergrößerung"], ["x4", "4-fach", "Für lange Flure, zielt langsamer an"]]],
	["muzzle", "Mündung", [["none", "Ohne", "Laut, volle Wucht"], ["supp", "Schalldämpfer", "Leise Schüsse, etwas weniger Wucht"], ["comp", "Kompensator", "Ein Drittel weniger Rückstoß, lauter"]]],
	["grip", "Griff", [["none", "Ohne", ""], ["vert", "Senkrecht", "Weniger Rückstoß"], ["angle", "Schräg", "Zielt schneller an"]]],
	["laser", "Laser", [["none", "Ohne", ""], ["laser", "Laser", "Genauer aus der Hüfte und schüchtert ein"]]],
	["mag", "Magazin", [["std", "Normal", ""], ["big", "Groß", "Mehr Schuss, lädt langsamer"]]]]
const SIDE := [["pistol", "Waffe", [["revolver", "Revolver", "6 Schuss mit sehr viel Wucht, lädt langsam, kein Schalldämpfer"], ["p9", "Dienst", "15 Schuss, gut zu beherrschen"], ["p45", "Schwer", "8 Schuss mit viel Wucht"], ["p57", "Five-seveN", "20 Schuss, kaum Rückstoß, etwas weniger Wucht"], ["p99", "P99", "16 Schuss, schnell gezogen und schnell geladen"]]],
	["p_optic", "Visier", [["iron", "Kimme", "Leuchtpunkte für dunkle Räume"], ["mini", "Rotpunkt", "Schnell am Ziel"]]],
	["p_muzzle", "Mündung", [["none", "Ohne", "Laut, volle Wucht"], ["supp", "Schalldämpfer", "Leise Schüsse, etwas weniger Wucht"], ["comp", "Kompensator", "Weniger Rückstoß, lauter"]]]]

const LONG := [["s_rifle", "Gewehr", [["am50", ".50", "Fliegt sehr weit und flach, schwer, stößt hart, 5 Schuss"], ["sr", "Repetierer", "Sehr präzise, nach jedem Schuss wird repetiert"], ["wa", "WA 2000", "Halbautomat mit 6 Schuss: schneller zweiter Schuss, etwas mehr Streuung"]]],
	["s_optic", "Fernrohr", [["x15", "5–15-fach", "Leichter und schneller im Anschlag, für den Überblick"], ["x25", "5–25-fach", "Gesichter auf große Distanz, langsamer und etwas unruhiger"]]],
	["s_muzzle", "Mündung", [["none", "Ohne", "Der Knall verrät dich auf dem ganzen Gelände"], ["supp", "Schalldämpfer", "Kaum zu hören: Wachen fallen unbemerkt, solange niemand sie findet"]]],
	["s_pod", "Auflage", [["none", "Ohne", "Schneller im Anschlag"], ["bipod", "Zweibein", "Ruhig im Hocken und Liegen"]]]]
## the war's own choices: first and second weapon, each with its own attachments
static func war_rows(second: bool) -> Array:
	var guns: Array = [] if second else LONG[0][2].duplicate()
	for o in MAIN[0][2]: guns.append([o[0], o[1], "Verschießt Sprenggranaten, die beim Aufschlag zünden. Halte Abstand" if o[0] == "werfer" else o[2]])
	var l := [["w_b" if second else "w_a", "Waffe", guns]]
	for row in MAIN.slice(1): l.append([("wb_" if second else "wa_") + row[0], row[1], row[2]])
	return l
const TEAM := [["team", "Kollegen", [["0", "Allein", "Du gehst allein rein"], ["1", "Einer", "Ein Kollege deckt dich"], ["2", "Zwei", "Zwei Kollegen, einer sichert nach hinten"], ["3", "Drei", "Volles Team, in engen Räumen wird es eng"]]]]

const GEAR := [["gren", "Granaten", [["mix", "Gemischt", "2 Blendgranaten und 2 Tränengas"], ["bang", "Blend", "4 Blendgranaten"], ["gas", "Tränengas", "4 Gasgranaten"]]],
	["head", "Kopf", [["nv", "Nachtsicht", "Sehen im Dunkeln, aber kein Schutz vor Gas"], ["mask", "Gasmaske", "Schutz vor Gas, aber keine Nachtsicht"], ["both", "Beides", "Etwas schwerer, dafür für alles bereit"]]]]
const GAS := {"mix": [2, 2], "bang": [4, 0], "gas": [0, 4]} ## flashbangs, tear gas
static func has_nv() -> bool: return kit.head != "mask" and not war
static func has_mask() -> bool: return kit.head != "nv" and not sniper and not war

static func data() -> Dictionary:
	if DATA.is_empty(): DATA = JSON.parse_string(FileAccess.get_file_as_string("res://data/weapons.json"))
	return DATA

static func adopt(k: Dictionary) -> void:
	var old := {}
	for q in [["w_smg", "w_b"], ["w_muzzle", "wb_muzzle"]]: if k.has(q[0]) and not k.has(q[1]): old[q[1]] = k[q[0]] # a save from before both weapons could be chosen
	if not old.is_empty(): k = k.merged(old)
	for list in [MAIN, SIDE, TEAM, LONG, GEAR, war_rows(false), war_rows(true)]: for row in list: if k.has(row[0]) and row[2].any(func(o): return o[0] == k[row[0]]): kit[row[0]] = k[row[0]]

static func label(key: String) -> String:
	for list in [MAIN, SIDE, LONG, war_rows(false), war_rows(true)]: for row in list: if row[0] == key: for o in row[2]: if o[0] == kit[key]: return o[1]
	return ""

## some weapons do not take everything
static func _muzzle(K: Dictionary, side: bool, w: Dictionary) -> String: return "none" if w.model in ["revolver", "werfer"] else K.p_muzzle if side else K.muzzle
static func _optic(K: Dictionary, w: Dictionary) -> String: return "dot" if w.model == "werfer" and K.optic in ["x2", "x4"] else K.optic

static func stats(slot: String, of := {}) -> Dictionary:
	if slot == "des": var y: Dictionary = data().designator.duplicate(); y.merge({"optic_id": "iron", "suppressed": false, "laser_on": false, "zoom": 1.0, "fov": 24.0, "sight": Vector3(0, y.optic[0], y.eye), "tip": Vector3(0, y.muzzle[0], y.muzzle[1])}); return y
	if slot == "taser": var z: Dictionary = data().taser.duplicate(); z.merge({"optic_id": "iron", "suppressed": false, "laser_on": true, "zoom": 1.0, "fov": 62.0, "sight": Vector3(0, -0.0505, z.eye), "tip": Vector3(0, z.muzzle[0], z.muzzle[1])}); return z
	var K := of if not of.is_empty() else now(slot); var w: Dictionary = data()[K[slot]].duplicate(); var side := slot == "pistol"
	var mz := _muzzle(K, side, w); w.optic_id = K.p_optic if side else _optic(K, w); K = K.duplicate(); K.optic = _optic(K, w)
	w.suppressed = mz == "supp"; w.laser_on = not side and K.laser == "laser"; w.zoom = 1.0; w.fov = 60.0 if side else 54.0
	if mz == "supp": w.damage *= Game.T.suppressor.damage; w.noise *= Game.T.suppressor.noise
	if mz == "comp": w.recoil *= 0.67; w.noise *= 1.15
	if not side:
		if K.grip == "vert": w.recoil *= 0.8
		if K.grip == "angle": w.ads_t *= 1.35
		if K.mag == "big": w.mag = w.big; w.reload *= 1.2; w.move *= 0.98
		if w.laser_on: w.spread_hip *= 0.55 if w.pellets == 1 else 0.8
		if K.optic == "x2": w.fov = 30.0; w.zoom = 2.0; w.ads_t *= 0.85; w.spread_ads *= 0.85
		if K.optic == "x4": w.fov = 16.0; w.zoom = 4.0; w.ads_t *= 0.65; w.spread_ads *= 0.7
		if K.optic == "x15" or K.optic == "x25": # variable: the game sets zoom and fov by the step, it starts at 10
			w.fov = 8.3; w.zoom = 10.0; w.steps = [5, 10, 15] if K.optic == "x15" else [5, 10, 15, 20, 25]
			if K.optic == "x25": w.ads_t *= 0.85; w.sway = 1.1
		if K.optic == "iron": w.ads_t *= 1.1
	var line: float = 0.0404 if not side else (0.0475 - w.optic[0] if K.p_optic == "iron" else 0.0205)
	w.sight = Vector3(0, -(w.optic[0] + line), w.eye); w.tip = Vector3(0, w.muzzle[0], w.muzzle[1] - (w.supp[1] if mz == "supp" else 0.03) - 0.02)
	return w

## the rifle of the colleagues: red dot, foregrip, and as quiet as yours
static func issue(quiet := false) -> Node3D:
	var k := kit; var q := sniper; var q2 := war; sniper = false; war = false; kit = kit.duplicate(); kit.merge({"rifle": "rifle", "optic": "dot", "grip": "vert", "laser": "none", "mag": "std", "muzzle": "supp" if quiet else kit.muzzle}, true); var n := build("rifle", true); kit = k; sniper = q; war = q2; return n

const MODEL := {"x15": "x6", "x25": "x10"} ## the variable scopes wear the tubes of the old ones
static func build(slot: String, plain := false, of := {}) -> Node3D:
	if slot == "taser": var z: Node3D = (load("res://assets/models/taser.glb") as PackedScene).instantiate(); GameAssets.dress(z); return z
	if slot == "des": var y: Node3D = (load("res://assets/models/designator.glb" if ResourceLoader.exists("res://assets/models/designator.glb") else "res://assets/models/taser.glb") as PackedScene).instantiate(); GameAssets.dress(y); return y
	var K := (of if not of.is_empty() else now(slot)).duplicate(); var w: Dictionary = data()[K[slot]]; var side := slot == "pistol"; K.optic = _optic(K, w)
	var root: Node3D = GameAssets.gun(w.model) if plain else (load("res://assets/models/%s.glb" % w.model) as PackedScene).instantiate()
	var on := {"mag": K.mag == "std" or side or root.find_child("magbig", true, false) == null, "magbig": K.mag == "big" and not side, "iron": K.optic == "iron"}
	for n in on: var q := root.find_child(n, true, false) as Node3D; if q: q.visible = on[n]
	var lid := root.find_child("cover", true, false) as Node3D # what sits on the feed cover swings with it
	if lid: var ir := root.find_child("iron", true, false); if ir: ir.get_parent().remove_child(ir); ir.owner = null; lid.add_child(ir)
	if side: lid = root.find_child("slide", true, false)
	var add := func(n: String, p: Vector3): var a: Node3D = (load("res://assets/models/att_%s.glb" % n) as PackedScene).instantiate(); a.position = p; (lid if lid and n != "laser" and p.z > w.muzzle[1] + 0.1 and p.y > 0.03 else root).add_child(a)
	var op: String = K.p_optic if side else K.optic
	if op != "iron": add.call(MODEL.get(op, op), Vector3(0, w.optic[0], w.optic[1] + (0.02 if op == "x4" else 0.0)))
	var mz := _muzzle(K, side, w); var mp := Vector3(0, w.muzzle[0], w.muzzle[1])
	if mz == "supp": add.call(w.supp[0], mp)
	elif mz == "comp": add.call("comp9" if side else "comp", mp - Vector3(0, 0, 0.006))
	if not side:
		if K.laser == "laser": add.call("laser", Vector3(0, w.laser[0], w.laser[1]))
		if K.grip != "none":
			var tube := root.find_child("barrel", true, false) as Node3D if w.model == "werfer" else null; if tube: lid = tube # it tips with the barrel
			var a: Node3D = (load("res://assets/models/att_%s.glb" % K.grip) as PackedScene).instantiate(); a.position = Vector3(0, w.grip[0], w.grip[1]); (tube if tube else root).add_child(a)
	GameAssets.dress(root); return root
