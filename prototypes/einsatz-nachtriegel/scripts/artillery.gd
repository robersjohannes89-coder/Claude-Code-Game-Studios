# PROTOTYPE - NOT FOR PRODUCTION
class_name Artillery
extends Node
## The guns behind the lines. He holds the laser on a place until they have it, then the shells come: high explosive or smoke.

var g: Game
var he := 3
var smoke := 2
var kind := "he"
var lock := 0.0
var state := "ready"         ## ready, wait: on its way, fire: falling
var eta := -1.0
var cool := 0.0
var dist := -1.0
var too_near := false
var at := Vector3.ZERO
var shells: Array = []       ## {pos, t, kind, said}
var used := 0
var kills := 0
var _on := false
var _n := 0
var _deny := 0.0
var _what := "he"

func _ready() -> void: var A: Dictionary = Game.T.war.art; he = int(A.he); smoke = int(A.smoke)
func more() -> void: he = mini(he + 1, 5); smoke = mini(smoke + 1, 4)
func left() -> int: return he if kind == "he" else smoke
func switch_kind() -> void: kind = "smoke" if kind == "he" else "he"; lock = 0.0; Sfx.ui("switch", -10.0)

## on: the trigger is held. The point under the cross is looked up all the time while the device is in his hands
func lase(on: bool, dt: float) -> void:
	var A: Dictionary = Game.T.war.art; _n += 1; _deny -= dt
	if g.player.cur != "des": lock = 0.0; _on = false; return
	g.player.lamp(1.0 if state != "ready" else 0.5 if on and fmod(g.time, 0.3) < 0.2 else 0.0)
	if on != _on: _on = on; Sfx.ui("des_on" if on else "dry", -10.0)
	if _n % 4 == 0:
		var o := g.player.cam.global_position; var d := g.player.aim_dir(); var h := g.ray(o, o + d * float(A.reach), 1 | 2 | Game.GND); dist = -1.0 if h.is_empty() else o.distance_to(h.position)
		var was := at; if not h.is_empty(): at = h.position
		if was.distance_to(at) > 5.0 + dist * 0.03: lock = 0.0 # it has to rest on one place
		var need := float(A.near) if kind == "he" else 12.0; too_near = dist > 0.0 and g.officers().any(func(m): return War.flat(m.position, at) < need)
	if not on or dist < 0.0 or state != "ready" or cool > 0.0 or left() <= 0 or too_near:
		lock = move_toward(lock, 0.0, dt * 2.0)
		if on and _deny <= 0.0:
			_deny = 5.0; if too_near: g.hq("art_near")
			elif left() <= 0: g.hq("art_no")
			elif cool > 0.0 and state == "ready": g.hq("art_wait")
		return
	lock += dt / float(A.lock); if _n % 12 == 0: Sfx.ui("des_tone", -20.0, 1.0 + lock * 0.5)
	if lock >= 1.0: lock = 0.0; call_in(at, kind)

func call_in(p: Vector3, what: String) -> void:
	var A: Dictionary = Game.T.war.art; _what = what; if g.over: return
	used += 1; state = "wait"; eta = float(A.eta); cool = float(A.cool); Sfx.ui("des_lock", -4.0); var i := randi() % 2
	if what == "he": he -= 1; Sfx.ui("v/rep_art_call%d" % i, -3.0); g.sub(["Ziel markiert. Erbitte Artilleriefeuer.", "Batterie, Feuer auf meine Markierung."][i])
	else: smoke -= 1; Sfx.ui("v/rep_smoke_call", -3.0); g.sub("Erbitte Nebel auf meine Markierung.")
	g.voice_t = 5.0; var n := int(A.shells) if what == "he" else 5; var t := eta; var row := Vector3(p.x - g.player.position.x, 0, p.z - g.player.position.z).normalized().rotated(Vector3.UP, PI * 0.5)
	for k in n: # smoke lies across his line of sight, shells around the place
		var off := row * (k - (n - 1) * 0.5) * 6.5 + Vector3(randfn(0, 1), 0, randfn(0, 1)) if what == "smoke" else Vector3(randfn(0, A.spread), 0, randfn(0, A.spread)).limit_length(float(A.spread) * 2.2) * (0.35 if k == 0 else 1.0)
		var q := p + off; var h := g.ray(Vector3(q.x, 80, q.z), Vector3(q.x, -10, q.z), 1 | 2 | Game.GND); shells.append({"pos": h.position if not h.is_empty() else Game.on_ground(q), "t": t, "kind": what}); t += randf_range(0.45, 1.1)
	await get_tree().create_timer(2.6, false).timeout
	if not g.over: g.hq("art_ok" if what == "he" else "art_smoke")
	await get_tree().create_timer(3.2, false).timeout
	if g.over: return
	g.hq("art_fire" if he > 0 or what != "he" else "art_last"); for k in 4: Sfx.ui(["art_fire_f", "art_fire_f1", "art_fire_f2"][k % 3], -12.0, randf_range(0.95, 1.05)); await get_tree().create_timer(0.35, false).timeout

func tick(dt: float) -> void:
	if state == "ready": cool = maxf(0.0, cool - dt); return
	eta -= dt; if eta <= 0.0: state = "fire"; eta = -1.0
	for q in shells.duplicate():
		q.t -= dt
		if q.t < 1.9 and not q.has("said"):
			q.said = true; Sfx.at(["art_whistle", "art_whistle1", "art_whistle2"][randi() % 3], q.pos + Vector3(0, 18, 0), 6.0, randf_range(0.98, 1.03)) # 1.9 s long, ends with the impact
			if q.kind == "he" and randf() < 0.3: for m in g.officers().slice(1): if War.flat(m.position, q.pos) < 45.0: m.say("w_incoming", 1, "Artillerie! Runter!"); m._duck = 3.0
			if q.kind == "he": for e in g.enemies: if e is Soldier and not e.asleep and War.flat(e.position, q.pos) < 24.0: e.incoming()
		if q.t > 0.0: continue
		shells.erase(q)
		if q.kind == "he": kills += g.war.blast(q.pos, "he", true)
		else: g.props.smoke(q.pos, 7.0, 42.0); g.fx_blast(q.pos, 0.3); Sfx.at("frag", q.pos, -6.0, 0.7)
	if shells.is_empty(): state = "ready"; eta = -1.0
