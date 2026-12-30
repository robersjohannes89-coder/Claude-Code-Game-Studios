# PROTOTYPE - NOT FOR PRODUCTION
class_name Brass
extends Node3D
## Spent cases and dropped magazines: fly, bounce and stay where they land.

const KEEP := 36             ## cases of one kind that stay lying about
const MAGS := 6
var _mm := {}                ## kind -> {m: MultiMeshInstance3D, i: next}
var _fly: Array = []
var _mags: Array = []
var _snd := 0.0
var landed := 0

func _pool(k: String) -> Dictionary:
	if _mm.has(k): return _mm[k]
	var src: Node3D = (load("res://assets/models/case_%s.glb" % k) as PackedScene).instantiate(); var mi := src.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = mi.mesh; mm.instance_count = KEEP
	for i in KEEP: mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * 0.001), Vector3(0, -50, 0)))
	var n := MultiMeshInstance3D.new(); n.multimesh = mm; n.material_override = GameAssets.mat("gun_brass" if k != "40" else "gun_metal"); n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.custom_aabb = AABB(Vector3(-400, -40, -400), Vector3(800, 80, 800)); add_child(n); src.free()
	_mm[k] = {"m": n, "i": 0}; return _mm[k]

func spit(k: String, t: Transform3D, vel: Vector3) -> void:
	var p := _pool(k); var i: int = p.i; p.i = (i + 1) % KEEP
	_fly = _fly.filter(func(f): return f.get("k", "") != k or f.i != i)
	_fly.append({"k": k, "i": i, "t": t, "v": vel, "w": Vector3(randf_range(-25, 25), randf_range(-14, 14), randf_range(-8, 8)), "n": 0, "a": 0.0, "r": 0.004})
	GameAssets.set_probe(p.m, GameAssets.light_at(t.origin) * 0.9 + Vector3.ONE * 0.012)

## takes the node over
func drop(src: Node3D, t: Transform3D, vel: Vector3) -> void:
	var c := src.duplicate() as Node3D; c.visible = true; var ms: Array = [c] if c is MeshInstance3D else c.find_children("*", "MeshInstance3D", true, false); var box: AABB = ms[0].mesh.get_aabb(); var mid := box.get_center()
	for q in ms: q.layers = 1; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var m := Node3D.new(); m.add_child(c); c.transform = Transform3D(Basis.IDENTITY, -mid); t = t.translated_local(mid)
	add_child(m); m.global_transform = t; GameAssets.set_probe(m, GameAssets.light_at(t.origin)); _mags.append(m); if _mags.size() > MAGS: _mags.pop_front().queue_free()
	_fly.append({"m": m, "t": t, "v": vel, "w": Vector3(randf_range(-2, 2), randf_range(-1, 1), randf_range(-3, 3)), "n": 0, "a": 0.0, "r": box.size.x * 0.5})

func _process(dt: float) -> void:
	_snd -= dt; dt = minf(dt, 0.05)
	for f in _fly.duplicate():
		f.a += dt; var t: Transform3D = f.t; f.v.y -= 9.8 * dt; var to: Vector3 = t.origin + f.v * dt; var hit := Game.me.ray(t.origin, to + f.v.normalized() * f.r, 1 | 2 | 4 | Game.GND) if Game.me else {}
		if f.has("m") and not is_instance_valid(f.m): _fly.erase(f); continue
		t.basis = Basis.from_euler(f.w * dt) * t.basis
		if not hit.is_empty():
			var n: Vector3 = hit.normal; var into: float = f.v.dot(n); to = hit.position + n * f.r; f.n += 1; f.v = (f.v - n * into) * 0.55 - n * into * (0.34 if f.has("k") else 0.12); f.w *= 0.5
			if _snd <= 0.0 and into < -0.6: _snd = 0.05; Sfx.at("bounce", to, -18.0 if f.has("k") else -7.0, randf_range(2.3, 2.9) if f.has("k") else randf_range(0.75, 0.9))
			if n.y > 0.6 and (f.n > 3 or f.v.length() < 0.5): _lie(f, t, to); continue
		t.origin = to; f.t = t; _put(f)
		if f.a > 4.0: _fly.erase(f)
func _lie(f: Dictionary, t: Transform3D, at: Vector3) -> void: # flat on the ground
	var z := t.basis.z; z.y = 0.0; z = z.normalized() if z.length() > 0.05 else Vector3.RIGHT; var up := Vector3.UP
	if f.has("m"): up = Vector3.UP.cross(z).normalized() # a magazine lies on its side
	f.t = Transform3D(Basis.looking_at(-z, up), at); _put(f); _fly.erase(f); landed += 1
func _put(f: Dictionary) -> void:
	if f.has("m"): f.m.global_transform = f.t
	else: (_mm[f.k].m as MultiMeshInstance3D).multimesh.set_instance_transform(f.i, f.t)
