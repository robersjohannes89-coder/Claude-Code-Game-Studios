# PROTOTYPE - NOT FOR PRODUCTION
class_name Sfx
extends Node
## Positional sound with cheap wall muffling. Sound files are synthesised (tools/sounds.py).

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
	for k in 20:
		var p := AudioStreamPlayer3D.new(); p.unit_size = 5.0; p.max_distance = 45.0; p.attenuation_filter_db = -10.0; add_child(p); _p3.append(p)
	for k in 8:
		var p := AudioStreamPlayer.new(); add_child(p); _p2.append(p)

static func s(n: String) -> AudioStream:
	if not me._lib.has(n): me._lib[n] = load(("res://assets/voices/%s.wav" % n.substr(2)) if n.begins_with("v/") else ("res://assets/sounds/%s.wav" % n))
	return me._lib[n]

## guns were recorded several times: name, name1, name2; no two shots in a row are the same take
const TAKES := {"rifle": 2, "heavy": 2, "ak": 2, "mp": 2, "pdw": 2, "pistol": 2, "rifle_s": 3, "mp_s": 3, "pistol_s": 3}
const SAME := {"heavy_s": "sr_s", "pdw_s": "mp_s"}
static var _last := {}
static func take(n: String) -> String:
	n = SAME.get(n, n)
	if not TAKES.has(n): return n
	var k: int = (int(_last.get(n, 0)) + 1 + randi() % maxi(1, TAKES[n] - 1)) % int(TAKES[n]); _last[n] = k; return n if k == 0 else n + str(k)

static var voice_vol := 1.0    ## spoken lines, from the settings
static func _vv(n: String) -> float: return linear_to_db(maxf(voice_vol, 0.001)) if n.begins_with("v/") else 0.0

static func at(n: String, pos: Vector3, db := 0.0, pitch := 1.0, muffled := false) -> void:
	if me == null: return
	var p := me._p3[me._i]; me._i = (me._i + 1) % me._p3.size()
	p.stream = s(n); p.global_position = pos; p.volume_db = db + _vv(n) - (6.0 if muffled else 0.0); p.pitch_scale = pitch; p.bus = "Muffled" if muffled else "Room"; p.play()

static func ui(n: String, db := 0.0, pitch := 1.0) -> void:
	if me == null: return
	var p := me._p2[me._j]; me._j = (me._j + 1) % me._p2.size()
	p.stream = s(n); p.volume_db = db + _vv(n); p.pitch_scale = pitch; p.play()

static func loop(n: String, db: float) -> void:
	if me == null: return
	if not me._loops.has(n):
		var p := AudioStreamPlayer.new(); var w: AudioStreamWAV = s(n).duplicate()
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_begin = 0; w.loop_end = int(w.get_length() * w.mix_rate); p.stream = w; p.volume_db = -60; me.add_child(p); p.play(); me._loops[n] = [p, db]
	me._loops[n][1] = db

static func stop_loops() -> void:
	if me: for k in me._loops: me._loops[k][1] = -80.0

func _process(dt: float) -> void:
	for k in _loops: _loops[k][0].volume_db = move_toward(_loops[k][0].volume_db, _loops[k][1], dt * 30.0)
