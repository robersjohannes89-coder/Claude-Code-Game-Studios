# PROTOTYPE - NOT FOR PRODUCTION
class_name GunRig
extends RefCounted
## Moves the parts of one weapon in the player's hands: bolt or slide, handle, trigger, magazine, belt, shells, and says where the two hands are.
## What a weapon has and how far it travels stands in data/gun_parts.json; geometry of all parts is in gun coordinates.

static var DATA := {}
var d: Dictionary
var root: Node3D
var part := {}               ## name -> node
var mag: Node3D              ## the fitted magazine, standard or big
var ev: Array[String] = []   ## what happened this frame: sounds and jolts for the player to act on
var kind := ""               ## action
var hands := {}              ## R and L: [Transform3D, pose]
var home := {}
var held := false            ## finger on the trigger
var bolt := 0.0              ## 0 closed .. 1 all the way back
var left := 0                ## rounds in the gun
var shell: Node3D
var _shot := 9.0
var _cyc := 0.08
var _trig := 0.0
var _dust := 0.0
var _u := -1.0               ## reload 0..1, below 0: not reloading
var _was := -1.0
var _empty := false
var _count := 0              ## shells to load
var _sel := 0.0
var _man := -1.0             ## working the action by hand after a shot, seconds
var _belt: Array[Vector3] = []
var _mag_t := Transform3D.IDENTITY
var _hold_mag: Transform3D
var _spat := true
var _cap := 30

static func data() -> Dictionary:
	if DATA.is_empty(): DATA = JSON.parse_string(FileAccess.get_file_as_string("res://data/gun_parts.json"))
	return DATA
static func v(a) -> Vector3: return Vector3(a[0], a[1], a[2])
static func seg(u: float, a: float, b: float) -> float: return smoothstep(a, b, u)
## value over keys [[time, value], ...]
static func track(u: float, k: Array) -> float:
	if u <= k[0][0]: return k[0][1]
	for i in range(1, k.size()):
		if u <= k[i][0]: return lerpf(k[i - 1][1], k[i][1], smoothstep(k[i - 1][0], k[i][0], u))
	return k[-1][1]
## a hand by the place its palm holds, where the fingers point and where its back faces
static func palm(at: Vector3, fingers: Vector3, back: Vector3, reach := Vector3(0, -0.032, -0.088)) -> Transform3D:
	var z := -fingers.normalized(); var y := (back - z * back.dot(z)).normalized(); var b := Basis(y.cross(z), y, z)
	return Transform3D(b, at - b * reach)
static func hand(at: Vector3, fingers: Vector3, back: Vector3) -> Transform3D: return palm(at, fingers, back, Vector3.ZERO)

func _init(r: Node3D, model: String, w: Dictionary, slot: String) -> void:
	root = r; d = data().get(model, {}); kind = d.get("action", "gas"); _cap = int(w.mag)
	for nm in ["bolt", "handle", "dust", "trigger", "hammer", "slide", "barrel", "release", "magrel", "selector", "pump", "lifter", "cover", "ammo", "cyl", "crane", "rod", "latch"]:
		var q := r.find_child(nm, true, false) as Node3D; if q: part[nm] = q
	for i in 9: for nm in ["belt", "ammo", "round"]: var q := r.find_child(nm + str(i), true, false) as Node3D; if q: part[nm + str(i)] = q
	for p in d.get("belt", []): _belt.append(v(p))
	var big := r.find_child("magbig", true, false) as Node3D; mag = r.find_child("mag", true, false) as Node3D
	if big and big.visible: mag = big
	if kind == "pump": mag = null # its big one is only a longer tube
	_cyc = minf(0.085, 60.0 / float(w.rpm) * 0.92)
	var small := not slot in ["rifle", "smg"]
	var h := v(w.hand); var stock := Transform3D(Basis(Vector3.RIGHT, -0.262), Vector3(0, -0.052, 0.046) if small else Vector3(0, h.y - 0.016, h.z - 0.062)); var f := v(w.fore)
	home.R = FpHand.at("grip", stock); home.L = FpHand.at("fore_pistol", stock) if small else FpHand.at("fore", Transform3D(Basis.IDENTITY, Vector3(0, f.y + 0.079, f.z - 0.06)))
	home.lp = "fore_pistol" if small else "fore"
	if model == "designator": home.lp = "mag"; home.R = palm(h, Vector3(-0.15, 0.62, -0.78), Vector3(1, 0.1, 0)); home.L = palm(f, Vector3(0.15, 0.62, -0.78), Vector3(-1, 0.1, 0)) # like field glasses
	var m: Dictionary = d.get("mag", {}); var g: Vector3 = v(m.get("grab", [-0.01, -0.12, -0.09])); g.x = v(m.get("well", [0, 0, 0])).x
	_hold_mag = FpHand.at("mag", Transform3D(Basis.IDENTITY if g.y < 0.03 else Basis(Vector3.BACK, -1.25) * Basis(Vector3.RIGHT, PI * 0.5), g)) # one that lies flat on top is taken from above
	_rear = g.z > 0.1 and not small; _top = g.y >= 0.03
	if kind == "pump": shell = (load("res://assets/models/round_12.glb") as PackedScene).instantiate(); GameAssets.dress(shell); root.add_child(shell); shell.visible = false
	if kind == "revolver": shell = (load("res://assets/models/loader.glb") as PackedScene).instantiate(); _tips = shell.find_child("rounds", true, false)
	if kind == "launcher": shell = (load("res://assets/models/round_40.glb") as PackedScene).instantiate()
	if kind in ["revolver", "launcher"]: GameAssets.dress(shell); root.add_child(shell); shell.visible = false
	left = _cap; bolt = _rest(); _apply()

## where the bolt stays by itself
func _rest() -> float:
	if d.get("openbolt", false): return 1.0
	return 1.0 if d.get("lock", false) and left <= 0 else 0.0

func fire() -> void:
	left -= 1; _shot = 0.0; _spat = false
	_step += 1
	if kind in ["revolver", "launcher"]: _spat = true # these keep their cases until they are opened
	if kind == "pump" or kind == "bolt": _man = 0.0; _shot = 9.0
func reload(missing: int) -> void:
	_empty = left <= 0; _u = 0.0; _was = 0.0; _count = maxi(1, missing); _man = -1.0
func stop() -> void:
	_u = -1.0; _open = 0.0; _push = 0.0
	if shell: shell.visible = false
	_man = -1.0; _mag_t = Transform3D.IDENTITY; bolt = _rest(); if mag: mag.visible = true
func drawn() -> void: _sel = 1.0
func chambers() -> bool: return kind not in ["pump", "belt", "taser", "revolver", "launcher"]
func busy() -> bool: return _man >= 0.0

## how long a change takes, as a share of the full one: a round left in the chamber saves working the action
func share(missing: int) -> float:
	if kind == "pump": return (0.35 if left <= 0 else 0.18) + 0.65 * missing / float(_cap)
	return 1.0 if left <= 0 or kind in ["belt", "revolver", "launcher"] else 0.84

func _past(t: float) -> bool: return _was < t and _u >= t
func _put(nm: String, turn: float, travel := -1.0) -> void:
	if not part.has(nm): return
	var q: Dictionary = d.get("parts", {}).get(nm, {}); if q.is_empty(): return
	var r: Vector3 = v(q.get("rot", [0, 0, 0])) * turn; var p := v(q.get("pivot", [0, 0, 0])); var b := Basis.from_euler(r * PI / 180.0)
	part[nm].transform = Transform3D(b, p - b * p + v(q.get("move", [0, 0, 0])) * (turn if travel < 0.0 else travel))
func _grab(nm: String) -> Vector3: return v(d.get("parts", {}).get(nm, {}).get("grab", [0.02, 0.03, -0.05]))

## 0 seated, 1 out of the well, 2 at the belt
func _mag_at(k: float) -> Transform3D:
	var m: Dictionary = d.get("mag", {}); var p := v(m.get("pivot", [0, 0, 0])); var a := clampf(k, 0, 1); var far := clampf(k - 1.0, 0, 1); var out := v(m.get("out", [0, -0.16, 0.01]))
	var b := Basis.from_euler(v(m.get("rot", [0, 0, 0])) * minf(1.0, a * 1.8) * PI / 180.0)
	var t := Transform3D(b, p - b * p + out * (a if not m.has("rot") else maxf(0.0, a * 1.4 - 0.4)))
	var side := Vector3(-0.12, -0.34, 0.16) if out.y <= 0.0 else Vector3(-0.30, -0.12, 0.10)
	return Transform3D(Basis.from_euler(Vector3(0.5, 0.3, 0.5) * far), side * far) * t

func tick(dt: float, trigger: bool, aiming: bool, reload_u: float) -> void:
	ev.clear(); _shot += dt; _sel = move_toward(_sel, 0.0, dt * 3.0)
	_trig = move_toward(_trig, 1.0 if trigger else 0.0, dt * (22.0 if trigger else 12.0))
	hands.R = [home.R, "mag" if home.lp == "mag" else "trigger_in" if trigger or aiming else "trigger_out"]; hands.L = [home.L, home.lp]
	if reload_u >= 0.0 and _u >= 0.0:
		_u = reload_u
		match kind:
			"pump": _shells()
			"belt": _box()
			"revolver": _wheel()
			"launcher": _break()
			_: _change()
		_was = _u
	elif _man >= 0.0: _man += dt; _by_hand()
	else:
		var r := _rest(); var b := _cyc * 0.42
		if d.get("openbolt", false): bolt = r if _shot > _cyc else (1.0 - _shot / b if _shot < b else clampf((_shot - b) / b, 0, 1))
		elif _shot < b: bolt = _shot / b
		else: bolt = r if r > 0.5 else clampf(1.0 - (_shot - b) / (_cyc * 0.5), 0, 1)
		if not _spat and _shot >= b * (0.8 if kind != "belt" else 1.4): _spat = true; if kind != "taser": ev.append("case")
	if bolt > 0.2: _dust = minf(1.0, _dust + dt * 18.0)
	_apply()

## bolt action and pump: the hand does it
func _by_hand() -> void:
	var t := _man; var was := t - 0.017
	if kind == "pump":
		if t > 0.17 and was <= 0.17: ev.append("s:pump")
		bolt = track(t, [[0.16, 0.0], [0.30, 1.0], [0.34, 1.0], [0.48, 0.0]])
		if not _spat and t > 0.27: _spat = true; ev.append("case")
		if t > 0.5: _man = -1.0
		return
	if t > 0.46 and was <= 0.46: ev.append("s:bolt")
	var turn := track(t, [[0.40, 0.0], [0.50, 1.0], [0.84, 1.0], [0.94, 0.0]]); bolt = track(t, [[0.50, 0.0], [0.62, 1.0], [0.68, 1.0], [0.84, 0.0]])
	_turn = turn; _knob(track(t, [[0.16, 0.0], [0.38, 1.0], [0.96, 1.0], [1.16, 0.0]]))
	if not _spat and t > 0.6: _spat = true; ev.append("case")
	if t > 1.18: _man = -1.0; _turn = 0.0
var _turn := 0.0
func _knob(k: float) -> void:
	var nm := "bolt" if kind == "bolt" else "handle"; var at := _grab(nm); _put(nm, _turn if kind == "bolt" else bolt, bolt); if part.has(nm): at = part[nm].transform * at
	var t := FpHand.at("bolt", Transform3D(Basis(Vector3.BACK, -0.9), at)); hands.R = [(home.R as Transform3D).interpolate_with(t, k), "bolt" if k > 0.4 else "trigger_out"]

## magazine out, magazine in, and when the chamber is empty the action
func _change() -> void:
	var u := _u; var k := 0.0; var H: Transform3D = home.L; var pose: String = home.lp
	if _empty:
		if _past(0.09): ev.append("s:out"); ev.append("drop")
		mag.visible = u < 0.09 or u > 0.27
		k = track(u, [[0.27, 2.0], [0.43, 1.0], [0.50, 0.14], [0.53, 0.14], [0.56, 0.0]])
		if u < 0.09: k = 0.0
		if _past(0.55): ev.append("s:in"); ev.append("jolt")
		_mag_t = _mag_at(k); var on := _mag_at(track(u, [[0.0, 2.0], [0.27, 2.0], [0.43, 1.0], [0.50, 0.14], [0.53, 0.14], [0.56, 0.0]])) * _hold_mag
		if u < 0.24: H = H.interpolate_with(on, seg(u, 0.03, 0.22)); pose = "open" if u > 0.05 else pose
		else: H = on; pose = "mag"
		var act := part.has("handle") and not part.has("release") or kind == "bolt"
		if kind == "bolt":
			if u > 0.58: _turn = track(u, [[0.70, 0.0], [0.74, 1.0], [0.86, 1.0], [0.90, 0.0]]); bolt = track(u, [[0.74, 0.0], [0.79, 1.0], [0.81, 1.0], [0.86, 0.0]]); _knob(track(u, [[0.58, 0.0], [0.68, 1.0], [0.91, 1.0], [1.0, 0.0]])); if _past(0.75): ev.append("s:bolt")
			if u > 0.60: H = on.interpolate_with(home.L, seg(u, 0.60, 0.80)); pose = home.lp if u > 0.7 else "open"
		elif act:
			var right := _grab("handle").x > 0.012; bolt = track(u, [[0.70, _rest()], [0.77, 1.0], [0.80, 1.0], [0.825, 0.0]])
			if _past(0.76): ev.append("s:bolt")
			if _past(0.82): ev.append("jolt")
			if right:
				_knob(track(u, [[0.58, 0.0], [0.69, 1.0], [0.80, 1.0], [0.95, 0.0]]))
				if u > 0.60: H = on.interpolate_with(home.L, seg(u, 0.60, 0.80)); pose = home.lp if u > 0.7 else "open"
			elif u > 0.59:
				_put("handle", bolt); var g := part.handle.transform * _grab("handle") as Vector3; var t := FpHand.at("pinch", Transform3D(Basis(Vector3.BACK, 0.7), g))
				H = on.interpolate_with(t, seg(u, 0.59, 0.69)) if u < 0.80 else t.interpolate_with(home.L, seg(u, 0.81, 0.98)); pose = "pinch" if u < 0.88 else home.lp
		else:
			var side := part.has("slide"); bolt = 0.0 if u > 0.76 else 1.0
			_put("release", track(u, [[0.70, 0.0], [0.745, 1.0], [0.80, 1.0], [0.84, 0.0]]))
			if _past(0.755): ev.append("s:bolt"); ev.append("jolt")
			if side:
				if u > 0.58: H = on.interpolate_with(home.L, seg(u, 0.58, 0.74)); pose = home.lp if u > 0.66 else "open"
			elif u > 0.59:
				var c := v(d.get("parts", {}).get("release", {}).get("grab", d.get("parts", {}).get("release", {}).get("pivot", [-0.02, 0.0, -0.05]))); var t := palm(c, Vector3(0.35, 0.35, -0.85), Vector3(-1, 0.1, 0.0), Vector3(0.015, -0.022, -0.10))
				H = on.interpolate_with(t, seg(u, 0.59, 0.70)) if u < 0.78 else t.interpolate_with(home.L, seg(u, 0.79, 0.98)); pose = "press" if u < 0.86 else home.lp
	else: # rounds left: the old one goes back to the belt
		mag.visible = true
		if _past(0.15): ev.append("s:out")
		if _past(0.79): ev.append("s:in"); ev.append("jolt")
		k = track(u, [[0.15, 0.0], [0.27, 1.0], [0.42, 2.0], [0.50, 2.0], [0.66, 1.0], [0.74, 0.14], [0.77, 0.14], [0.80, 0.0]]); _mag_t = _mag_at(k); var on := _mag_t * _hold_mag
		if u < 0.15: H = H.interpolate_with(on, seg(u, 0.0, 0.13)); pose = "open" if u < 0.09 else "mag"
		elif u < 0.82: H = on; pose = "mag"
		else: H = on.interpolate_with(home.L, seg(u, 0.82, 0.99)); pose = home.lp if u > 0.9 else "open"
	_put("magrel", track(u, [[0.05, 0.0], [0.08, 1.0], [0.18, 1.0], [0.22, 0.0]])); hands.L = [H, pose]
	if u >= 0.56 and _empty or u >= 0.5 and not _empty: left = maxi(left, 1) # the new one is full to look at

## belt gun: cover up, box off, box on, belt in, cover down, cock
func _box() -> void:
	var u := _u; var c := track(u, [[0.09, 0.0], [0.17, 1.0], [0.68, 1.0], [0.735, 0.0]]); _put("cover", c); bolt = track(u, [[0.0, 1.0], [0.02, 0.0]]) if u < 0.5 and _empty else (1.0 if u < 0.5 else 0.0)
	if _past(0.10): ev.append("s:out")
	if _past(0.52): ev.append("s:in"); ev.append("jolt")
	if _past(0.73): ev.append("s:in"); ev.append("jolt")
	var k := track(u, [[0.20, 0.0], [0.28, 1.0], [0.36, 2.0], [0.40, 2.0], [0.49, 1.0], [0.53, 0.0]]); _mag_t = _mag_at(k)
	_lay = 0.0 if u < 0.2 else (track(u, [[0.55, 0.0], [0.65, 1.0]]) if u > 0.36 else -1.0)
	if u > 0.40: left = _cap
	var q: Dictionary = d.get("parts", {}).get("cover", {}); var lid: Vector3 = v(q.get("grab", [0.0, 0.062, 0.05])); _put("cover", minf(c, 0.32)); if part.has("cover"): lid = part.cover.transform * lid # the hand only starts it, it swings on by itself
	_put("cover", c)
	var L1 := FpHand.at("pinch", Transform3D(Basis.from_euler(Vector3(0.75, -0.85, 0.0)) * Basis(Vector3.BACK, 0.35), lid)); var L2 := _mag_t * _hold_mag; var L3 := FpHand.at("pinch", Transform3D(Basis(Vector3.BACK, 0.45), Vector3(-0.030, 0.046, -0.12)))
	var H: Transform3D = home.L; var pose := "open"
	if u < 0.17: H = H.interpolate_with(L1, seg(u, 0.0, 0.08)); pose = "pinch" if u > 0.05 else "fore"
	elif u < 0.55: H = L1.interpolate_with(L2, seg(u, 0.17, 0.21)); pose = "mag"
	elif u < 0.66: H = L2.interpolate_with(L3, seg(u, 0.55, 0.60)); pose = "pinch"
	elif u < 0.75: H = L3.interpolate_with(L1, seg(u, 0.655, 0.68)); pose = "slap"
	else: H = L1.interpolate_with(home.L, seg(u, 0.75, 0.86)); pose = "fore" if u > 0.8 else "open"
	hands.L = [H, pose]
	if u > 0.76:
		bolt = track(u, [[0.86, 0.0], [0.92, 1.0]]); _handle = track(u, [[0.86, 0.0], [0.92, 1.0], [0.95, 0.0]]); var b := bolt; bolt = _handle; _knob(track(u, [[0.77, 0.0], [0.85, 1.0], [0.95, 1.0], [1.0, 0.0]])); bolt = b
		if _past(0.87): ev.append("s:bolt")
var _lay := 0.0              ## the belt: 0 in the box, 1 laid in, below 0 gone
var _handle := 0.0

## one shell after the other into the tube, and the pump if the chamber is empty
func _shells() -> void:
	var tail := 0.16 if _empty else 0.04; var lead := 0.06; var span := (1.0 - tail - lead) / _count; var x := (_u - lead) / span; var i := int(floor(x)); var f := x - i
	var w: Vector3 = v(d.mag.well) if d.has("mag") else Vector3(0, -0.03, -0.07); var into := w + Vector3(0, 0.034, -0.045)
	var away := Transform3D(Basis.from_euler(Vector3(-0.5, 0.2, 0.0)), w + Vector3(-0.12, -0.30, 0.14)); var at := Transform3D(Basis.from_euler(Vector3(0.35, 0, 0)), w + Vector3(0, -0.030, 0.030)); var gone := Transform3D(Basis.IDENTITY, into)
	var hold := FpHand.at("shell", Transform3D(Basis(Vector3.RIGHT, -PI * 0.5), Vector3.ZERO)); var H: Transform3D = home.L; shell.visible = false; var lift := 0.0
	if x < 0.0: H = H.interpolate_with(away * hold, seg(_u, 0.0, lead))
	elif i < _count:
		var s := away.interpolate_with(at, seg(f, 0.05, 0.42)).interpolate_with(gone, seg(f, 0.45, 0.70)); shell.visible = f < 0.72; shell.transform = s; lift = track(f, [[0.40, 0.0], [0.5, 1.0], [0.72, 1.0], [0.8, 0.0]])
		H = s * hold if f < 0.70 else (gone * hold).interpolate_with(away * hold, seg(f, 0.72, 1.0))
		if f > 0.55 and _seen < i + 1: _seen = i + 1; ev.append("s:shell"); left = maxi(left, 0) + 1
	else:
		H = (away * hold).interpolate_with(home.L, seg(_u, 1.0 - tail, 1.0 - tail * 0.55))
		if _empty: bolt = track((_u - 1.0 + tail) / tail, [[0.45, 0.0], [0.65, 1.0], [0.72, 1.0], [0.92, 0.0]]); if _past(1.0 - tail * 0.5): ev.append("s:pump"); ev.append("jolt")
	if x < 0.0: _seen = 0
	_put("lifter", lift); hands.L = [H, "shell" if shell.visible else "open"]
	if i >= _count and _u > 1.0 - tail * 0.6: hands.L[1] = home.lp
var _seen := 0
var _rear := false           ## magazine behind the grip
var _top := false            ## magazine on top

## the left hand holds something between its fingertips, coming from below and the left so that one sees what it does
static func _offer(p: Vector3) -> Transform3D:
	var z := Vector3(-0.50, -0.60, 0.62).normalized(); var y := Vector3(-0.35, -0.55, -0.75); y = (y - z * y.dot(z)).normalized(); var b := Basis(y.cross(z), y, z)
	var a: Array = FpHand.poses()._prop.shell; return Transform3D(b, p - b * Vector3(a[9], a[10], a[11]))

## revolver: swing the cylinder out, push the cases out, six new ones from the loader, close it
var _step := 0               ## chambers turned so far
var _open := 0.0             ## cylinder or barrel open
var _push := 0.0             ## ejector rod
var _tips: Node3D            ## the cartridges in the loader
func _wheel() -> void:
	var u := _u; _put("latch", track(u, [[0.03, 0.0], [0.07, 1.0], [0.13, 1.0], [0.17, 0.0]])); _open = track(u, [[0.08, 0.0], [0.16, 1.0], [0.78, 1.0], [0.85, 0.0]]); _push = track(u, [[0.21, 0.0], [0.255, 1.0], [0.28, 1.0], [0.32, 0.0]])
	if _past(0.09): ev.append("s:rev_open")
	if _past(0.22): ev.append("s:rev_eject")
	if _past(0.25): for i in 6: ev.append("case")
	if _past(0.60): ev.append("s:rev_load"); ev.append("jolt"); left = _cap; _step = 0
	if _past(0.835): ev.append("s:rev_close"); ev.append("jolt")
	var C := _turned("crane", _open); var w := C * Transform3D(Basis.IDENTITY, v(d.mag.pivot)); var out := Transform3D(Basis.from_euler(Vector3(0.5, 0.3, 0.2)), Vector3(-0.13, -0.22, 0.10))
	var k := track(u, [[0.34, 0.0], [0.51, 0.75], [0.58, 1.0]]); var s := w; s.origin += Vector3(0, 0, 0.045) * (1.0 - seg(k, 0.75, 1.0)); s = out.interpolate_with(s, seg(k, 0.0, 0.75))
	if u > 0.62: s = w.interpolate_with(Transform3D(out.basis, w.origin + Vector3(-0.05, -0.30, 0.10)), seg(u, 0.62, 0.72)) # it is let go
	shell.visible = u > 0.34 and u < 0.72; shell.transform = s; if _tips: _tips.visible = u < 0.61
	var knob := _offer(s.origin + s.basis * Vector3(0, 0, 0.018) + Vector3(-0.004, -0.004, 0)); var axis := C * v(d.parts.cyl.pivot); var rod := _offer(axis + Vector3(-0.004, -0.006, -0.060 + 0.024 * _push)); var push := _offer(axis + Vector3(-0.022, -0.014, 0.0))
	var H: Transform3D = home.L; var pose := "open"
	if u < 0.08: H = H.interpolate_with(push, seg(u, 0.0, 0.08)); pose = home.lp if u < 0.03 else "open"
	elif u < 0.17: H = push
	elif u < 0.32: H = push.interpolate_with(rod, seg(u, 0.17, 0.21)); pose = "shell"
	elif u < 0.63: H = rod.interpolate_with(knob, seg(u, 0.32, 0.38)); pose = "shell"
	elif u < 0.86: H = knob.interpolate_with(push, seg(u, 0.64, 0.76)) if u < 0.77 else push
	else: H = push.interpolate_with(home.L, seg(u, 0.86, 0.98)); pose = home.lp if u > 0.9 else "open"
	hands.L = [H, pose]

## launcher: tip the barrel, the case falls out, one shell in, close it, cock it
func _break() -> void:
	var u := _u; _put("latch", track(u, [[0.05, 0.0], [0.09, 1.0], [0.15, 1.0], [0.19, 0.0]])); _open = track(u, [[0.10, 0.0], [0.20, 1.0], [0.68, 1.0], [0.77, 0.0]])
	if _past(0.10): ev.append("s:gl_open")
	if _past(0.20) and _empty: ev.append("case")
	if _past(0.57): ev.append("s:gl_in"); ev.append("jolt")
	if _past(0.755): ev.append("s:gl_close"); ev.append("jolt")
	if _past(0.87): left = 1; ev.append("s:cock")
	var B := _turned("barrel", _open); var in_ := B * Transform3D(Basis.IDENTITY, v(d.mag.well)); var wait := B * Transform3D(Basis.IDENTITY, v(d.mag.well) + v(d.mag.out)); var away := Transform3D(Basis.from_euler(Vector3(-0.4, 0.3, 0.2)), Vector3(-0.17, -0.30, 0.12))
	var s := away.interpolate_with(wait, seg(u, 0.30, 0.46)).interpolate_with(in_, seg(u, 0.48, 0.57)); shell.visible = u > 0.28; shell.transform = s
	var L1 := B * (home.L as Transform3D); var L2 := _offer(s.origin + s.basis * Vector3(-0.012, -0.014, -0.010)); var H := L1; var pose: String = home.lp
	if u > 0.22 and u < 0.58: H = L1.interpolate_with(L2, seg(u, 0.22, 0.29)); pose = "shell"
	elif u >= 0.58: H = L2.interpolate_with(L1, seg(u, 0.58, 0.67)); pose = home.lp if u > 0.63 else "open"
	hands.L = [H, pose]
	var c := track(u, [[0.80, 0.0], [0.87, 1.0]]); _put("hammer", c); var k := track(u, [[0.76, 0.0], [0.81, 1.0], [0.88, 1.0], [0.97, 0.0]])
	if k > 0.0: hands.R = [(home.R as Transform3D).translated(Vector3(0, 0.022, 0.004 + 0.012 * c) * k), "trigger_out"] # the thumb reaches up
func _turned(nm: String, k: float) -> Transform3D:
	var q: Dictionary = d.parts[nm]; var p := v(q.pivot); var b := Basis.from_euler(v(q.rot) * k * PI / 180.0); return Transform3D(b, p - b * p)

func done(n: int) -> void:
	_open = 0.0; _push = 0.0
	if shell: shell.visible = false
	_u = -1.0; left = n; _mag_t = Transform3D.IDENTITY; _lay = 0.0; _turn = 0.0; _handle = 0.0; bolt = _rest(); if mag: mag.visible = true

func _apply() -> void:
	_put("bolt", _turn if kind == "bolt" else bolt, bolt); _put("slide", bolt); _put("dust", _dust); _put("trigger", _trig); _put("selector", _sel)
	if kind == "revolver":
		var C := _turned("crane", _open); var a := (_step - 1 + smoothstep(0.0, 0.07, _shot)) if _step > 0 else 0.0; var y := _turned("cyl", a); var o := Transform3D(Basis.IDENTITY, v(d.parts.rod.move) * _push)
		part.crane.transform = C; part.cyl.transform = C * y; part.rod.transform = C * o
		for i in 6: if part.has("round%d" % i): var q: Node3D = part["round%d" % i]; q.transform = C * o * y; q.visible = not (_u > 0.25 and _u < 0.60)
		_put("hammer", clampf(1.0 - _shot / 0.05, 0, 1) if _shot < 0.05 else (_trig if left <= 0 and _trig < 0.9 else 0.0))
		return
	if kind == "launcher":
		part.barrel.transform = _turned("barrel", _open); if _u < 0.0: _put("hammer", 1.0 if left > 0 else 0.0)
		elif _u < 0.8: _put("hammer", 0.0)
		return
	_put("barrel", clampf(bolt * 3.0, 0, 1)); _put("hammer", _trig if left <= 0 and bolt < 0.1 else 0.0); _put("pump", bolt)
	if part.has("handle"): _put("handle", bolt if _recip() or _u >= 0.0 and kind != "belt" else _handle)
	if kind == "pump": hands.L = [(hands.get("L", [home.L])[0] as Transform3D).translated(v(d.parts.pump.move) * bolt) if part.has("pump") and d.has("parts") else home.L, hands.get("L", [0, home.lp])[1]]
	if part.has("release") and _u < 0.0: _put("release", 1.0 if d.get("lock", false) and left <= 0 and kind != "ar" else 0.0)
	if mag: mag.transform = _mag_t
	if part.has("ammo"): part.ammo.transform = _mag_t; part.ammo.visible = mag != null and mag.visible and (left > 1 or _u > 0.27 and _empty)
	for i in 5: if part.has("ammo%d" % i): var q: Node3D = part["ammo%d" % i]; q.transform = _mag_t; q.visible = mag.visible and (left > i * _cap / 5 or _u > 0.27 and _empty or _u > 0.45)
	# the belt runs in by one pitch with every shot
	var s := clampf(_shot / _cyc, 0, 1)
	for i in _belt.size():
		if not part.has("belt%d" % i): continue
		var q: Node3D = part["belt%d" % i]; var from := _belt[mini(i + 1, _belt.size() - 1)]; q.visible = left > i and _lay >= 0.0
		q.transform = Transform3D(Basis.IDENTITY, (from - _belt[i]) * (1.0 - s)) if _u < 0.2 else _mag_t.translated_local((_belt[-1] - _belt[i] + Vector3(-0.004, 0.006, 0) * (_belt.size() - i)) * (1.0 - _lay)) # hangs out of the box until it is laid in
func _recip() -> bool: return d.get("parts", {}).get("handle", {}).get("recip", false)
func port() -> Vector3: return _turned("barrel", _open) * v(d.port) if kind == "launcher" else v(d.get("port", [0.018, 0.03, -0.07]))
func throw() -> Vector3: return v(d.get("eject", [2.2, 1.4, 0.6]))
func case_kind() -> String: return d.get("case", "556")

## how the whole weapon is held while the hands work on it: [offset, rotation]
func hold() -> Array:
	if _man >= 0.0: var k := track(_man, [[0.1, 0.0], [0.4, 1.0], [0.9, 1.0], [1.15, 0.0]]) if kind == "bolt" else 0.0; return [Vector3(-0.01, -0.012, 0.0) * k, Vector3(0.03, 0.03, 0.10) * k]
	if _u < 0.0: return [Vector3.ZERO, Vector3.ZERO]
	var s := track(_u, [[0.0, 0.0], [0.10, 1.0], [0.88, 1.0], [1.0, 0.0]]); var a := seg(_u, 0.58, 0.68) if _empty and kind != "pump" and kind != "belt" else 0.0; var small := part.has("slide")
	if kind == "revolver": # muzzle up for the empty ones, down for the new ones
		var dn := track(_u, [[0.28, 0.0], [0.40, 1.0], [0.74, 1.0], [0.88, 0.5]]); return [Vector3(-0.01, 0.055, -0.05).lerp(Vector3(-0.02, 0.085, -0.10), dn) * s, Vector3(0.55, 0.25, -0.30).lerp(Vector3(-0.05, 0.42, -0.35), dn) * s]
	if kind == "launcher": return [Vector3(-0.03, -0.02, -0.12) * s, Vector3(-0.06, 0.42, -0.12) * s]
	var p := Vector3(-0.035, 0.080, -0.08); var r := Vector3(0.30, 0.20, -0.52)
	if small: p = Vector3(-0.03, 0.075, -0.02); r = Vector3(0.34, 0.25, -0.40)
	if kind == "belt": p = Vector3(-0.05, 0.02, -0.09); r = Vector3(0.12, 0.22, -0.20)
	if kind == "pump": p = Vector3(-0.03, 0.085, -0.07); r = Vector3(0.24, 0.15, -0.80)
	if _rear: p = Vector3(-0.05, 0.13, -0.30); r = Vector3(0.42, 0.42, -0.62)
	if _top: p = Vector3(0.0, -0.01, -0.16); r = Vector3(0.10, 0.22, 0.16)
	var p2 := Vector3(-0.04, 0.045, -0.05); var r2 := Vector3(0.13, 0.14, 0.24 if not part.has("release") or small else -0.10)
	return [p.lerp(p2, a) * s, r.lerp(r2, a) * s]
