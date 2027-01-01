# PROTOTYPE - NOT FOR PRODUCTION
class_name Sfx
extends Node
## Positional sound with cheap wall muffling. Guns are real recordings (tools/shots.py, tools/guns.py), the rest is
## synthesised (tools/sounds.py).

static var me: Sfx
var _p3: Array[AudioStreamPlayer3D] = []
var _p2: Array[AudioStreamPlayer] = []
var _i := 0
var _j := 0
var _lib := {}
var _loops := {}

func _ready() -> void:
	me = self
	if AudioServer.get_bus_index("Room") < 0:
		AudioServer.add_bus(); var b := AudioServer.bus_count - 1
		AudioServer.set_bus_name(b, "Room"); AudioServer.set_bus_send(b, "Master")
		var r := AudioEffectReverb.new(); r.room_size = 0.35; r.wet = 0.12; r.damping = 0.6; AudioServer.add_bus_effect(b, r)
		AudioServer.add_bus(); b = AudioServer.bus_count - 1
		AudioServer.set_bus_name(b, "Muffled"); AudioServer.set_bus_send(b, "Master")
		var f := AudioEffectLowPassFilter.new(); f.cutoff_hz = 750.0; AudioServer.add_bus_effect(b, f)
		var h := AudioEffectHardLimiter.new(); h.ceiling_db = -0.6; h.release = 0.08; AudioServer.add_bus_effect(0, h) # several guns at once must not crackle
	for k in 20:
		var p := AudioStreamPlayer3D.new(); p.unit_size = 5.0; p.max_distance = 45.0; p.max_db = 3.0; p.attenuation_filter_db = -10.0; add_child(p); _p3.append(p)
	for k in 8:
		var p := AudioStreamPlayer.new(); add_child(p); _p2.append(p)

static func s(n: String) -> AudioStream:
	if not me._lib.has(n): var f := ("res://assets/voices/%s.wav" % n.substr(2)) if n.begins_with("v/") else ("res://assets/sounds/%s.wav" % n); me._lib[n] = load(f) if ResourceLoader.exists(f) else null
	return me._lib[n]

## guns were recorded several times: name, name1, name2; no two shots in a row are the same take
const GUNS := ["pistol", "p45", "rifle", "ak", "mp", "pdw", "heavy", "mg", "sr", "shotgun", "r357", "mp45", "mp45_s", "autofl", "autofl_s", "ost", "ost_s", "am50", "am50_s", "werfer", "rifle_s", "mp_s", "pistol_s", "sr_s", "shotgun_s", "mgn"]
const SAME := {"heavy_s": "sr_s", "pdw_s": "mp_s", "mg_s": "rifle_s", "p45_s": "pistol_s", "r357_s": "r357"}
const FAR := 26.0           ## from here on one hears the recording made far from the gun
static var _last := {}
static func take(n: String) -> String:
	var c := 2 if n.ends_with("_f") else 3; var k: int = (int(_last.get(n, 0)) + 1 + randi() % (c - 1)) % c; _last[n] = k; return n if k == 0 else n + str(k)

static var voice_vol := 1.0    ## spoken lines, from the settings
static func _vv(n: String) -> float: return linear_to_db(maxf(voice_vol, 0.001)) if n.begins_with("v/") else 0.0

static func at(n: String, pos: Vector3, db := 0.0, pitch := 1.0, muffled := false, far := []) -> void: ## far: [unit size, distance, loudest] of a sound recorded outdoors, no room added
	if me == null: return
	var p := me._p3[me._i]; me._i = (me._i + 1) % me._p3.size()
	p.stream = s(n); if p.stream == null: return
	p.global_position = pos; p.unit_size = far[0] if far else 5.0; p.max_distance = far[1] if far else 45.0; p.max_db = far[2] if far else 3.0; p.volume_db = db + _vv(n) - (6.0 if muffled else 0.0); p.pitch_scale = pitch; p.bus = "Muffled" if muffled else "Master" if far else "Room"; p.play() # all of it before it plays: a bus changed in flight races with the sound thread

## one shot: in a room, outdoors or far away. pos INF = the gun in the player's own hands
static func shot(n: String, pos: Vector3, db := 0.0, pitch := 1.0, muffled := false) -> void:
	if me == null: return
	var g := Game.me; var own := pos == Vector3.INF; var from := g.player.position if own else pos; var d := 0.0 if own else pos.distance_to(g.player.position)
	n = SAME.get(n, n)
	if d > FAR and not n.ends_with("_s"): n += "_f"
	elif g.room_at(from) != "aussen": n += "_i"
	n = take(n)
	if own: ui(n, db, pitch); return
	if d > 40.0:
		await me.get_tree().create_timer(d / 343.0, false).timeout # sound is slow
		if me == null: return
	at(n, pos, db, pitch, muffled, [8.0, 0.0, 0.5]) # the room is in the recording

## loads what will be fired, so that the first shot does not stutter
static func warm(l: Array) -> void:
	for n in l:
		n = SAME.get(n, n)
		if not n in GUNS: continue
		for v in ["", "_i"]: for k in 3: s(n + v + ("" if k == 0 else str(k)))
		if not n.ends_with("_s"): for k in 2: s(n + "_f" + ("" if k == 0 else str(k)))

static func ui(n: String, db := 0.0, pitch := 1.0) -> void:
	if me == null: return
	var p := me._p2[me._j]; me._j = (me._j + 1) % me._p2.size()
	p.stream = s(n); if p.stream == null: return
	p.volume_db = db + _vv(n); p.pitch_scale = pitch; p.play()

## now: jump to the volume instead of fading
static func loop(n: String, db: float, now := false) -> void:
	if me == null: return
	if not me._loops.has(n):
		if s(n) == null: return
		var p := AudioStreamPlayer.new(); var w: AudioStreamWAV = s(n).duplicate()
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_begin = 0; w.loop_end = int(w.get_length() * w.mix_rate); p.stream = w; p.volume_db = -60; me.add_child(p); p.play(); me._loops[n] = [p, db]
	me._loops[n][1] = db
	if now: me._loops[n][0].volume_db = db

static func stop_loops() -> void:
	if me: for k in me._loops: me._loops[k][1] = -80.0

func _process(dt: float) -> void:
	for k in _loops: _loops[k][0].volume_db = move_toward(_loops[k][0].volume_db, _loops[k][1], dt * 30.0)
