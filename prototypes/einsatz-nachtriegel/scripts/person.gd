# PROTOTYPE - NOT FOR PRODUCTION
class_name Person
extends Node3D
## A MakeHuman figure posed by code: legs and arms by two-bone IK, everything blended.
## Skeleton space: the figure faces +Z, its left is +X (this node turns it to face -Z).

const LOOK := {
	"sweater": {"suit": "sweater_suit", "skin": "skin_a", "shoes": "shoes01", "hair": "hair_guard", "tint": Vector3(1.0, 0.94, 0.86)},
	"striped": {"suit": "striped_suit", "skin": "skin_b", "shoes": "shoes01", "hair": "hair_m", "tint": Vector3(1.25, 1.12, 1.05)},
	"jacket": {"suit": "jacket_suit", "skin": "skin_a", "shoes": "shoes02", "hair": "hair_guard", "tint": Vector3(1.25, 1.2, 1.0)},
	"woman": {"suit": "woman_suit", "skin": "skin_f", "shoes": "shoes01", "hair": "hair_f", "tint": Vector3(1.3, 1.1, 1.1)},
	"officer": {"suit": "sweater_suit", "skin": "skin_b", "shoes": "shoes02", "hair": "", "tint": Vector3(0.20, 0.25, 0.36)},
	"guard": {"suit": "guard_suit", "skin": "skin_a", "shoes": "shoes01", "hair": "hair_guard", "tint": Vector3(0.42, 0.42, 0.46)},
	"shooter": {"suit": "shooter_suit", "skin": "skin_b", "shoes": "shoes02", "hair": "", "tint": Vector3(0.6, 0.6, 0.6)},
	"soldat_a": {"suit": "soldat_a_suit", "kit": "soldat_a_kit", "skin": "skin_soldat_a", "shoes": "boots", "hair": "", "tint": Vector3(1, 1, 1)},
	"soldat_b": {"suit": "soldat_b_suit", "kit": "soldat_b_kit", "skin": "skin_soldat_b", "shoes": "boots", "hair": "", "tint": Vector3(1, 1, 1)},
	"offizier": {"suit": "offizier_suit", "kit": "offizier_kit", "skin": "skin_offizier", "shoes": "boots", "hair": "", "tint": Vector3(1, 1, 1)},
	"kamerad": {"suit": "kamerad_suit", "kit": "kamerad_kit", "skin": "skin_kamerad", "shoes": "boots", "hair": "", "tint": Vector3(1, 1, 1)},
	"kamerad_b": {"body": "kamerad", "suit": "kamerad_b_suit", "suit_n": "kamerad_suit_n", "kit": "kamerad_b_kit", "kit_n": "kamerad_kit_n", "skin": "skin_kamerad_b", "shoes": "boots", "hair": "", "tint": Vector3(1, 1, 1)},
	"sani": {"body": "kamerad", "suit": "kamerad_suit", "kit": "sani_kit", "kit_n": "kamerad_kit_n", "skin": "skin_kamerad", "shoes": "boots", "hair": "", "tint": Vector3(1, 1, 1)},
	"heavy": {"suit": "heavy_suit", "skin": "skin_b", "shoes": "shoes02", "hair": "", "tint": Vector3(0.6, 0.6, 0.6)},
	"hostage_f": {"suit": "hostage_f_suit", "skin": "skin_f", "shoes": "shoes04", "hair": "hair_f", "tint": Vector3(1, 1, 1)},
	"hostage_m": {"suit": "hostage_m_suit", "skin": "skin_a", "shoes": "shoes02", "hair": "hair_m", "tint": Vector3(1, 1, 1)},
}
static var _meta := {}
static var _mcache := {}

var kind := "guard"
var skel: Skeleton3D
var meshes: Array[MeshInstance3D] = []
var weapon: Node3D
var muzzle := Vector3(0, 0.02, -0.55)
var pistol := false
var pose := "ready"          ## ready, aim, up, kneel_up, cuffed, stunned, dead, bound
var speed := 0.0
var aim_pitch := 0.0
var look_yaw := 0.0
var flinch := 0.0
var death_dir := 1.0
var _phase := 0.0
var _b := {}
var _rest := {}
var _t := 0.0
var _cur := {}               ## smoothed pose parameters
var _hf := {}
var _legl := [0.0, 0.0]
var _arml := [0.0, 0.0]
var _hold := 1.0             ## weapon in hands (1) or dropped (0)
var _wx := Transform3D()

static func pmat(sh: String, a: String, n := "", rough := 1.0, sss := 0.0, who := "") -> ShaderMaterial:
	var key := sh + a + n + who
	if _mcache.has(key): return _mcache[key]
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/" + sh + ".gdshader")
	m.set_shader_parameter("tex_a", load("res://assets/people/" + a))
	if n != "": m.set_shader_parameter("tex_n", load("res://assets/people/" + n))
	elif sh != "suit": m.set_shader_parameter("use_n", 0.0)
	if sss > 0.0: m.set_shader_parameter("tex_b", GameAssets.tex("leather_n.png"))
	if sh == "suit": m.set_shader_parameter("tex_m", GameAssets.tex("layers_m.png")); m.set_shader_parameter("tex_w", GameAssets.tex("fabric_n.png"))
	m.set_shader_parameter("rough_mul", rough); m.set_shader_parameter("sss", sss)
	_mcache[key] = m
	return m

func setup(k: String, wpn := "") -> void:
	kind = k
	if _meta.is_empty(): _meta = JSON.parse_string(FileAccess.get_file_as_string("res://assets/people/meta.json"))
	var L: Dictionary = LOOK[k]
	var root: Node3D = (load("res://assets/people/%s.glb" % L.get("body", k)) as PackedScene).instantiate()
	root.rotation.y = PI
	add_child(root)
	skel = root.find_children("*", "Skeleton3D", true, false)[0]
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D; meshes.append(mi)
		mi.extra_cull_margin = 1.0
		if n.name.begins_with("fine"): mi.lod_bias = 100.0 # thinned out, strands leave bald spots
		for i in mi.mesh.get_surface_count():
			var nm: String = mi.mesh.surface_get_material(i).resource_name
			var m: Material
			match nm:
				"suit":
					m = pmat("suit", L.suit + ".jpg", L.get("suit_n", L.suit + "_n") + ".jpg" if not k in ["hostage_m", "offizier"] else "", 1.0, 0.0, k)
					(m as ShaderMaterial).set_shader_parameter("tint", L.tint)
				"kit": m = pmat("suit", L.kit + ".jpg", L.get("kit_n", L.kit + "_n") + ".jpg", 1.0, 0.0, k)
				"skin": m = pmat("dynamic", L.skin + ".jpg", "", 0.72, 1.0)
				"shoes": m = pmat("dynamic", L.shoes + ".jpg", "", 0.7)
				"eyes": m = pmat("dynamic", "eyes.jpg", "", 0.12)
				"hair": m = pmat("hair", L.hair + ".png", "", 0.8)
				"patch": m = pmat("dynamic", "patch.jpg", "", 1.0)
				"brows": m = pmat("hair", "brows.png")
				_: m = GameAssets.mat(nm)
			mi.set_surface_override_material(i, m)
	for b in skel.get_bone_count():
		_b[skel.get_bone_name(b)] = b
		_rest[skel.get_bone_name(b)] = skel.get_bone_global_rest(b).origin
	for s in ["L", "R"]:
		var h: Array = _meta[k].hand[s]
		_hf[s] = _frame(Vector3(h[0][0], h[0][1], h[0][2]), Vector3(h[1][0], h[1][1], h[1][2]))
	_legl = [(_rest.loleg_L - _rest.upleg_L).length(), (_rest.foot_L - _rest.loleg_L).length()]
	_arml = [(_rest.loarm_L - _rest.uparm_L).length(), (_rest.hand_L - _rest.loarm_L).length()]
	if wpn != "":
		pistol = wpn.begins_with("pistol"); short = wpn in ["pdw", "bullpup", "mp45"]
		weapon = GameAssets.gun(wpn)
		GameAssets.dress(weapon); skel.add_child(weapon)
		var big := weapon.find_child("magbig", true, false) as Node3D; if big: big.visible = false
		muzzle = Vector3(0, 0.03, -0.14) if pistol else Vector3(0, 0.03, TIPS.get(wpn, -0.55))
	_cur = _want(); apply(0.0)

const TIPS := {"mp": -0.43, "shotgun": -0.6, "kompakt": -0.45, "bullpup": -0.42, "kampf": -0.58, "pdw": -0.29, "ostgewehr": -0.56, "autoflinte": -0.62, "mp45": -0.32, "mg": -0.66, "sr": -0.82}
var short := false            ## the front hand sits close to the grip

## puts a finished weapon into the hands
func arm(w: Node3D, small: bool, tip: Vector3) -> void:
	weapon = w; pistol = small; muzzle = tip; skel.add_child(w); _cur = _want(); apply(0.0)

static func _frame(d: Vector3, side: Vector3) -> Basis:
	var z := d.normalized(); var y := (side - z * side.dot(z)).normalized()
	return Basis(y.cross(z), y, z)

func _want() -> Dictionary:
	var hh: float = _rest.hips.y
	var p := {"hip": Vector3(0, hh - 0.03, 0), "body": Quaternion.IDENTITY, "lean": 0.05, "twist": 0.0, "head": 0.0, "nod": 0.0,
		"fl": Vector3(0.12, 0, 0.05), "fr": Vector3(-0.12, 0, -0.06), "toe": 0.0, "hold": 1.0,
		"hl": Vector3(0.24, 0.92, 0.12), "hr": Vector3(-0.24, 0.92, 0.12), "hlf": Vector3(0, -1, 0.15), "hln": Vector3(-1, 0, 0), "hrf": Vector3(0, -1, 0.15), "hrn": Vector3(1, 0, 0),
		"wp": Vector3(-0.02, 1.02, 0.34) if pistol else Vector3(-0.1, 1.12, 0.26), "wd": Vector3(0.05, -0.75, 0.65) if pistol else Vector3(0.35, -0.55, 0.8), "kf": Vector3(0, 0, 1)}
	var sh: float = _rest.uparm_L.y
	match pose:
		"aim":
			p.lean = 0.14; p.twist = 0.0 if pistol else 0.32
			p.fl = Vector3(0.14, 0, 0.17); p.fr = Vector3(-0.15, 0, -0.17); p.hip.y -= 0.045
			p.wp = Vector3(-0.03, sh + 0.09, 0.46) if pistol else Vector3(-0.09, sh + 0.0, 0.24)
			p.wd = Vector3(0, aim_pitch, 1); p.nod = 0.1
		"low": # crouched behind something, gun up
			p.lean = 0.3; p.twist = 0.0 if pistol else 0.3; p.hip = Vector3(0, 0.47, -0.08); p.kf = Vector3(0, 0.15, 1)
			p.fl = Vector3(0.17, 0, 0.24); p.fr = Vector3(-0.16, 0.05, -0.26); p.toe = 0.35
			p.wp = Vector3(-0.03, sh + 0.02, 0.44) if pistol else Vector3(-0.09, sh - 0.06, 0.26); p.wd = Vector3(0, aim_pitch, 1); p.nod = -0.1
		"up":
			p.hold = 0.0; p.lean = -0.03
			p.hl = Vector3(0.36, sh + 0.34, 0.12); p.hr = Vector3(-0.36, sh + 0.34, 0.12)
			p.hlf = Vector3(0.1, 1, 0); p.hrf = Vector3(-0.1, 1, 0); p.hln = Vector3(0, 0, 1); p.hrn = Vector3(0, 0, 1)
		"kneel_up":
			p.hold = 0.0; p.hip = Vector3(0, 0.50, -0.05); p.lean = 0.03; p.kf = Vector3(0, -0.6, 1)
			p.fl = Vector3(0.12, 0.05, -0.42); p.fr = Vector3(-0.12, 0.05, -0.42); p.toe = 1.1
			p.hl = Vector3(0.2, 1.13, -0.10); p.hr = Vector3(-0.2, 1.13, -0.10)
			p.hlf = Vector3(-0.8, 0.5, -0.2); p.hrf = Vector3(0.8, 0.5, -0.2); p.hln = Vector3(0, 0, 1); p.hrn = Vector3(0, 0, 1)
		"cuffed", "bound":
			p.hold = 0.0; p.hip = Vector3(0, 0.36 if pose == "bound" else 0.42, -0.12); p.lean = 0.22 if pose == "cuffed" else 0.12; p.nod = 0.42; p.kf = Vector3(0, -0.6, 1)
			p.fl = Vector3(0.12, 0.05, -0.36); p.fr = Vector3(-0.12, 0.05, -0.36); p.toe = 1.1
			p.hl = Vector3(0.06, 0.50, -0.34); p.hr = Vector3(-0.06, 0.52, -0.34)
			p.hlf = Vector3(-0.5, -0.8, 0); p.hrf = Vector3(0.5, -0.8, 0); p.hln = Vector3(0, 0, -1); p.hrn = Vector3(0, 0, -1)
		"stunned":
			p.hold = 0.0 if weapon == null else 0.35; p.hip.y -= 0.2; p.lean = 0.55; p.nod = 0.5
			p.hl = Vector3(0.09, sh - 0.12, 0.36); p.hr = Vector3(-0.09, sh - 0.10, 0.38)
			p.hlf = Vector3(-0.3, 1, -0.1); p.hrf = Vector3(0.3, 1, -0.1); p.hln = Vector3(0, 0, -1); p.hrn = Vector3(0, 0, -1)
		"hurt": # on his back, one knee drawn up, both hands on the wound, the gun beside him
			p.hold = 0.0; p.hip = Vector3(0, 0.15, -0.3); p.body = Quaternion(Vector3.RIGHT, -PI * 0.5); p.lean = 0.1 + sin(_t * 2.3) * 0.03; p.nod = 0.35; p.head = sin(_t * 0.9) * 0.3
			p.fl = Vector3(0.2, 0.02, 0.28); p.fr = Vector3(-0.16, 0.06, 0.5); p.kf = Vector3(0.25, 1.0, 0.0); p.toe = -0.5
			p.hl = Vector3(0.05, 0.36, -0.5); p.hr = Vector3(-0.07, 0.35, -0.44); p.hlf = Vector3(-1, -0.2, 0.2); p.hrf = Vector3(1, -0.2, 0.2); p.hln = Vector3(0, -1, 0); p.hrn = Vector3(0, -1, 0)
			p.wp = Vector3(-0.62, 0.06, -0.25); p.wd = Vector3(0.25, 0.0, 1.0)
		"tend": # on his knees beside somebody, hands at work
			var j := sin(_t * 3.1) * 0.05; p.hold = 0.0; p.hip = Vector3(0, 0.46, -0.1); p.lean = 0.62; p.kf = Vector3(0, -0.3, 1); p.nod = 0.35; p.toe = 0.9
			p.fl = Vector3(0.14, 0.05, -0.3); p.fr = Vector3(-0.16, 0.0, 0.16)
			p.hl = Vector3(0.1, 0.34 + j, 0.5); p.hr = Vector3(-0.09, 0.34 - j, 0.52 + j); p.hlf = Vector3(-0.2, -0.5, 1); p.hrf = Vector3(0.2, -0.5, 1); p.hln = Vector3(0, -1, -0.2); p.hrn = Vector3(0, -1, -0.2)
			p.wp = Vector3(-0.28, 0.62, -0.18); p.wd = Vector3(0.1, -1.0, 0.2)
		"dead":
			var s := death_dir
			p.hold = 0.0; p.hip = Vector3(0, 0.13, -0.35 * s); p.body = Quaternion(Vector3.RIGHT, -PI * 0.5 * s); p.lean = 0.0; p.head = 0.7
			p.fl = Vector3(0.24, 0.07, 0.48 * s); p.fr = Vector3(-0.14, 0.06, 0.52 * s); p.kf = Vector3(0.7, 0.9, 0.0); p.toe = -0.9 * s
			p.hl = Vector3(0.58, 0.06, -0.72 * s); p.hr = Vector3(-0.42, 0.06, -0.48 * s)
			p.hlf = Vector3(0.8, 0, -0.4 * s); p.hrf = Vector3(-0.7, 0, 0.5 * s); p.hln = Vector3(0, s, 0); p.hrn = Vector3(0, s, 0)
	return p

func apply(dt: float) -> void:
	_t += dt
	var w := _want()
	var k := 1.0 - exp(-dt * (11.0 if pose == "dead" else 9.0)) if dt > 0.0 else 1.0
	for key in w:
		var a = _cur[key]
		if a is Quaternion: _cur[key] = a.slerp(w[key], k)
		else: _cur[key] = lerp(a, w[key], k)
	var c := _cur
	flinch = move_toward(flinch, 0.0, dt * 4.0)
	var body := Basis(c.body as Quaternion)
	var br := sin(_t * 1.7) * 0.006
	var hip: Vector3 = c.hip
	var fl: Vector3 = c.fl; var fr: Vector3 = c.fr
	var tl: float = c.toe; var tr: float = c.toe
	var sway := 0.0
	if speed > 0.05 and pose in ["ready", "aim", "stunned"]:
		_phase += dt * speed * 3.9 / maxf(0.75, minf(speed, 1.3))
		var st := clampf(speed * 0.24, 0.1, 0.42)
		var sl := sin(_phase); var cl := cos(_phase)
		fl = Vector3(0.09, maxf(0, cl) * 0.12, sl * st); fr = Vector3(-0.09, maxf(0, -cl) * 0.12, -sl * st)
		tl = -sl * 0.25 + maxf(0, cl) * 0.35; tr = sl * 0.25 + maxf(0, -cl) * 0.35
		hip.y += -0.025 + absf(cl) * 0.022; hip.x += cl * 0.018; sway = sl * 0.10
	var G := {}
	G.hips = body * Basis(Vector3.UP, sway)
	_setg("hips", G.hips, Basis.IDENTITY)
	skel.set_bone_pose_position(_b.hips, hip)
	var ln: float = c.lean + br - flinch * 0.25; var tw: float = c.twist
	G.spine = G.hips * Basis(Vector3.UP, -tw * 0.4 - sway) * Basis(Vector3.RIGHT, ln * 0.6)
	G.chest = G.spine * Basis(Vector3.UP, -tw * 0.6) * Basis(Vector3.RIGHT, ln * 0.5 + br)
	G.neck = G.chest * Basis(Vector3.UP, tw * 0.5) * Basis(Vector3.RIGHT, -ln * 0.4 + c.nod * 0.4)
	G.head = G.neck * Basis(Vector3.UP, tw * 0.5 + c.head + look_yaw) * Basis(Vector3.RIGHT, -ln * 0.4 + c.nod * 0.6)
	_setg("spine", G.spine, G.hips); _setg("chest", G.chest, G.spine); _setg("neck", G.neck, G.chest); _setg("head", G.head, G.neck)
	var pos := {}
	pos.spine = hip + G.hips * (_rest.spine - _rest.hips); pos.chest = pos.spine + G.spine * (_rest.chest - _rest.spine)
	# weapon in hand space
	var hold: float = c.hold
	if weapon and is_instance_valid(weapon) and weapon.get_parent() == skel:
		var wd: Vector3 = (c.wd as Vector3).normalized()
		var wp: Vector3 = c.wp + Vector3(0, br * 2.0 + hip.y - (_rest.hips.y - 0.03), -flinch * 0.05)
		weapon.transform = Transform3D(Basis.looking_at(wd, Vector3.UP), wp); _wx = weapon.transform
	for s in ["L", "R"]:
		var sg := 1.0 if s == "L" else -1.0
		var hpos: Vector3 = c["h" + s.to_lower()]; var hf: Vector3 = c["h%sf" % s.to_lower()]; var hn: Vector3 = c["h%sn" % s.to_lower()]
		if weapon and hold > 0.01:
			var X := _wx; var gp: Vector3; var gf: Vector3; var gn: Vector3
			if pistol:
				gp = X * Vector3(0.035 * -sg, -0.055 - (0.03 if s == "L" else 0.0), 0.10); gf = X.basis * Vector3(0.25 * sg, -0.1, -1); gn = X.basis * Vector3(sg * 1.0, 0, 0)
			elif s == "R": gp = X * Vector3(0.045, -0.075, 0.13); gf = X.basis * Vector3(-0.25, -0.15, -1); gn = X.basis * Vector3(-1, 0, 0)
			else: gp = X * Vector3(-0.055, -0.055, -0.13 if not short else -0.03); gf = X.basis * Vector3(0.45, 0.1, -1); gn = X.basis * Vector3(0.3, 1, 0)
			hpos = hpos.lerp(gp, hold); hf = hf.lerp(gf, hold); hn = hn.lerp(gn, hold)
		var cb: Basis = G.chest * Basis(Vector3.BACK, clampf((hpos.y - _rest["uparm_" + s].y) * 0.7, -0.05, 0.4) * sg)
		_setg("clav_" + s, cb, G.chest)
		var cp: Vector3 = pos.chest + G.chest * (_rest["clav_" + s] - _rest.chest)
		var sp: Vector3 = cp + cb * (_rest["uparm_" + s] - _rest["clav_" + s])
		var pole := Vector3(0.75 * sg, -1.0, -0.35)
		if pose in ["kneel_up", "up"]: pole = Vector3(1.0 * sg, -0.5, 0.25)
		elif pose in ["cuffed", "bound"]: pole = Vector3(0.8 * sg, 0, -1)
		elif pose == "dead": pole = Vector3(0.4 * sg, 0.3, -1)
		_limb("uparm_" + s, "loarm_" + s, "hand_" + s, sp, hpos, pole, Vector3(0, -0.3, -1), _arml, cb, _frame(hf, hn) * (_hf[s] as Basis).transposed())
		var up: Vector3 = hip + G.hips * (_rest["upleg_" + s] - _rest.hips)
		var ft: Vector3 = fl if s == "L" else fr; ft.y += _rest.foot_L.y
		var tq: float = tl if s == "L" else tr
		var kf: Vector3 = c.kf; kf.x = absf(kf.x) * sg + 0.14 * sg
		_limb("upleg_" + s, "loleg_" + s, "foot_" + s, up, ft, kf, Vector3(0, 0, 1), _legl, G.hips, Basis(Vector3.UP, 0.18 * sg) * Basis(Vector3.RIGHT, tq))

func _limb(a: String, b: String, e: String, A: Vector3, Tg: Vector3, pole: Vector3, rpole: Vector3, L: Array, parent: Basis, eb: Basis) -> void:
	var d := Tg - A; var l := clampf(d.length(), absf(L[0] - L[1]) + 0.02, (L[0] + L[1]) * 0.995); d = d.normalized()
	var ca := clampf((L[0] * L[0] + l * l - L[1] * L[1]) / (2.0 * L[0] * l), -1, 1)
	var pp := (pole - d * pole.dot(d)); pp = pp.normalized() if pp.length() > 0.01 else d.cross(Vector3.RIGHT).normalized()
	var K: Vector3 = A + (d * ca + pp * sqrt(1.0 - ca * ca)) * L[0]
	var E := A + d * l
	var r1: Vector3 = _rest[b] - _rest[a]; var r2: Vector3 = _rest[e] - _rest[b]
	var g1 := _frame(K - A, pp) * _frame(r1, rpole).transposed()
	var g2 := _frame(E - K, pp) * _frame(r2, rpole).transposed()
	_setg(a, g1, parent); _setg(b, g2, g1); _setg(e, eb, g2)

func _setg(n: String, g: Basis, parent: Basis) -> void:
	skel.set_bone_pose_rotation(_b[n], (parent.transposed() * g).orthonormalized().get_rotation_quaternion())

func bone(n: String) -> Vector3:
	return skel.global_transform * skel.get_bone_global_pose(_b[n]).origin

func head_pos() -> Vector3:
	return bone("head") + (skel.global_transform.basis * skel.get_bone_global_pose(_b.head).basis).y * 0.09

## the spent case, if anybody is near enough to see it
func spit(gun: String) -> void:
	var p := Game.me.player; if weapon == null or p == null or p.brass == null or p.position.distance_to(position) > 16.0: return
	var d: Dictionary = GunRig.data().get(gun, {}); if d.get("action", "") in ["pump", "bolt"]: return
	var t := weapon.global_transform.orthonormalized(); p.brass.spit(d.get("case", "556"), Transform3D(t.basis, t * GunRig.v(d.get("port", [0.018, 0.03, -0.07]))), t.basis * (GunRig.v(d.get("eject", [2.2, 1.4, 0.6])) * Vector3(randf_range(0.8, 1.2), randf_range(0.8, 1.2), 1.0)))

func muzzle_pos() -> Vector3:
	return weapon.global_transform * muzzle if weapon else bone("hand_R")

func set_light(c: Vector3) -> void:
	_lp = c; var s := GameAssets.sun_at(global_position + Vector3.UP) if GameAssets.gold and is_inside_tree() else 0.0
	for m in meshes: m.set_instance_shader_parameter("probe", c); m.set_instance_shader_parameter("sunv", s)
	for k in worn: GameAssets.set_probe(worn[k], c, s)
	if weapon: GameAssets.set_probe(weapon, c, s)

## gear on the head: gasmask or goggles, placed by the eyes of this figure; the medic's bag goes on the back
const BAG_AT := Vector3(0, 0.08, -0.142) ## from the chest bone, turned by PI about y
var worn := {}
func wear(n: String, on := true) -> void:
	if not worn.has(n):
		if not on: return
		if n == "medbag":
			var bat := BoneAttachment3D.new(); bat.bone_name = "chest"; skel.add_child(bat); var bag: Node3D = (load("res://assets/models/prop_medbag.glb") as PackedScene).instantiate(); GameAssets.dress(bag); bat.add_child(bag); worn[n] = bag
			bag.position = BAG_AT; bag.rotation.y = PI; GameAssets.set_probe(bag, _lp); return
		var at := BoneAttachment3D.new(); at.bone_name = "head"; skel.add_child(at); var m: Node3D = (load("res://assets/models/%s.glb" % n) as PackedScene).instantiate(); GameAssets.dress(m); at.add_child(m); worn[n] = m
		var z := 0.09
		for mi in meshes: for i in mi.mesh.get_surface_count(): if mi.mesh.surface_get_material(i).resource_name == "eyes": for v in (mi.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX] as PackedVector3Array): z = maxf(z, v.z)
		m.position = Vector3(0, float(_meta[kind].eye) - _rest.head.y, z - _rest.head.z - 0.006); GameAssets.set_probe(m, _lp)
	worn[n].visible = on
var _lp := Vector3.ONE * 0.1

func drop_weapon(world: Node3D) -> Vector3:
	if weapon == null: return Vector3.INF
	var w := weapon; weapon = null
	var t := w.global_transform
	w.get_parent().remove_child(w); world.add_child(w); w.global_transform = t
	var tw := w.create_tween().set_parallel()
	var to := Vector3(t.origin.x, 0, t.origin.z) - global_transform.basis.z * 0.35
	if Game.me and not Game.me.clear(global_position + Vector3(0, 0.9, 0), to + Vector3(0, 0.3, 0)): to = Vector3(global_position.x, 0, global_position.z) + global_transform.basis.x * 0.3 # not into the wall
	if Game.me and not Game.me.walkable(to): to = Game.me.free_pos(to if Game.me.room_at(to) == Game.me.room_at(global_position) else global_position) # never where nobody can pick it up
	to.y = GameAssets.ground(to) + 0.025
	tw.tween_property(w, "global_position", to, 0.45).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tw.tween_property(w, "rotation", Vector3(0, randf() * TAU, PI * 0.5), 0.45)
	return to
