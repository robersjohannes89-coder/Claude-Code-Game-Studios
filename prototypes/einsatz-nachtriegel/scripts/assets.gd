# PROTOTYPE - NOT FOR PRODUCTION
class_name GameAssets
extends RefCounted
## Loads the level data and hands out shared materials.

static var level := {}
static var _mats := {}
static var _probe: PackedFloat32Array
static var _p := {}

static var level_name := ""
static func load_level(n := "villa") -> void:
	if level_name == n: return
	level_name = n
	for k in _mats.keys(): if String(k).left(2) in ["L_", "V_"]: _mats.erase(k)
	level = JSON.parse_string(FileAccess.get_file_as_string("res://assets/level/%s.json" % n))
	_p = level.probes
	_off = PackedFloat32Array(_p.get("off", [])); _make_dim()
	_probe = PackedFloat32Array(_p.rgb); _h = PackedFloat32Array(level.height.h) if level.has("height") else PackedFloat32Array()

## Lamps that can be shot. Each fitting knows its share of the light at every place (baked by tools/villa.py).
static var _off: PackedFloat32Array
static var _dim: Image
static var _lamp: Image
static var dim_tex: ImageTexture
static var lamp_tex: ImageTexture
static var _k: PackedFloat32Array  ## what is left of the lamp light, on the probe grid
static func _make_dim() -> void:
	_dim = Image.create(int(_p.nx), int(_p.nz), false, Image.FORMAT_R8); _dim.fill(Color.WHITE); _lamp = Image.create(128, 1, false, Image.FORMAT_R8); _lamp.fill(Color.WHITE)
	dim_tex = ImageTexture.create_from_image(_dim); lamp_tex = ImageTexture.create_from_image(_lamp); _k.resize(int(_p.nx) * int(_p.nz)); _k.fill(1.0)
	for l in level.get("lamps", []): if l.f is String: l.f = Marshalls.base64_to_raw(l.f)
## sets which fittings burn; states: one bool per fitting
static func light_lamps(states: Array) -> void:
	var nx := int(_p.nx); _k.fill(1.0); _lamp.fill(Color.WHITE)
	for i in states.size():
		if states[i]: continue
		_lamp.set_pixel(i + 1, 0, Color.BLACK); var l: Dictionary = level.lamps[i]; var w := int(l.r[2]); var f: PackedByteArray = l.f
		for z in int(l.r[3]): for x in w: _k[(z + int(l.r[1])) * nx + x + int(l.r[0])] -= f[z * w + x] / 255.0
	_ceiling(states)
	for i in _k.size(): var v := clampf(_k[i], 0.0, 1.0); _k[i] = v; _dim.set_pixel(i % nx, i / nx, Color(v, v, v))
	dim_tex.update(_dim); lamp_tex.update(_lamp)
## the ceiling as every shiny surface sees it: one picture with all burning lamps, one that tells the rooms apart
static var _ceil: ImageTexture
static func _ceiling(states: Array) -> void:
	var G: Array = level.get("grid", [104, 110]); var w := float(G[0]) * 0.25; var h := float(G[1]) * 0.25; var im := Image.create(int(w * 10.0), int(h * 10.0), false, Image.FORMAT_RGBA8); im.fill(Color.BLACK)
	var ls: Array = level.get("lamps", [])
	for i in ls.size():
		if (i < states.size() and not states[i]) or ls[i].a[1] < 1.9: continue
		var a: Array = ls[i].a; var b: Array = ls[i].b; var l := light_at(Vector3((a[0] + b[0]) * 0.5, a[1] * 0.5, (a[2] + b[2]) * 0.5)); var m := maxf(0.001, maxf(l.x, maxf(l.y, l.z)))
		im.fill_rect(Rect2i(int((a[0] + 3.0) * 10.0), int(a[2] * 10.0), maxi(1, roundi((b[0] - a[0]) * 10.0)), maxi(1, roundi((b[2] - a[2]) * 10.0))), Color(l.x / m, l.y / m, l.z / m))
	im.generate_mipmaps(); _ceil = ImageTexture.create_from_image(im); RenderingServer.global_shader_parameter_set("ceil_tex", _ceil)
	RenderingServer.global_shader_parameter_set("ceil_rect", Vector4(-3.0, 0.0, 1.0 / w, 1.0 / h)); RenderingServer.global_shader_parameter_set("ceil_h", float(level.get("h", 2.9)) - 0.05)
	if _rooms_of == level_name: return
	_rooms_of = level_name; var q := Image.create(int(w * 10.0), int(h * 10.0), false, Image.FORMAT_R8); q.fill(Color.BLACK); var n := 0
	for k in level.rooms: n += 1; if level.rooms[k].has("rect"): var r: Array = level.rooms[k].rect; q.fill_rect(Rect2i(roundi((r[0] + 3.0) * 10.0), roundi(r[1] * 10.0), roundi((r[2] - r[0]) * 10.0), roundi((r[3] - r[1]) * 10.0)), Color(n * 12.0 / 255.0, 0, 0))
	_room = ImageTexture.create_from_image(q); RenderingServer.global_shader_parameter_set("room_tex", _room)
static var _rooms_of := ""
static var _room: ImageTexture

## 1 = all lamps around here burn, 0 = none
static func lit(p: Vector3) -> float:
	if _off.is_empty(): return 1.0
	return _k[clampi(roundi((p.z - _p.z0) / _p.step), 0, int(_p.nz) - 1) * int(_p.nx) + clampi(roundi((p.x - _p.x0) / _p.step), 0, int(_p.nx) - 1)]

## Height of the terrain; indoor levels are flat.
static var _h: PackedFloat32Array
static func ground(p: Vector3) -> float:
	if _h.is_empty(): return 0.0
	var H: Dictionary = level.height; var fx := clampf(p.x - H.x0, 0, H.nx - 1.001); var fz := clampf(p.z - H.z0, 0, H.nz - 1.001); var x := int(fx); var z := int(fz); fx -= x; fz -= z; var n := int(H.nx); var i := z * n + x
	return lerpf(lerpf(_h[i], _h[i + 1], fx), lerpf(_h[i + n], _h[i + n + 1], fx), fz)
static func in_grass(p: Vector3) -> bool:
	for r in level.get("grass", []): if p.x > r[0] and p.x < r[2] and p.z > r[1] and p.z < r[3]: return true
	return false

## Baked light (linear RGB) at a point, for things that move.
static func light_at(p: Vector3) -> Vector3:
	var fx := clampf((p.x - _p.x0) / _p.step, 0, _p.nx - 1.001)
	var fz := clampf((p.z - _p.z0) / _p.step, 0, _p.nz - 1.001)
	var nx := int(_p.nx); var nz := int(_p.nz)
	var x := int(fx); var z := int(fz); fx -= x; fz -= z
	var lay := clampf((p.y - ground(p) - 0.4) / 1.0, 0, 1)
	var out := Vector3.ZERO
	for ly in 2:
		var wl := lay if ly == 1 else 1.0 - lay
		if wl <= 0.0: continue
		var tot := 0.0; var acc := Vector3.ZERO
		for c in 4:
			var cx := c & 1; var cz := c >> 1
			var w := (fx if cx else 1.0 - fx) * (fz if cz else 1.0 - fz)
			var i := (ly * nx * nz + (z + cz) * nx + x + cx) * 3
			var v := Vector3(_probe[i], _probe[i + 1], _probe[i + 2])
			if not _off.is_empty(): var k := _k[(z + cz) * nx + x + cx]; if k < 0.995: v = v * k + Vector3(0.77, 1.02, 1.57) * _off[i / 3] * (1.0 - k) + Vector3.ONE * 0.0007
			if v.x + v.y + v.z < 0.002: w *= 0.02 # inside a wall
			acc += v * w; tot += w
		out += acc / maxf(tot, 0.0001) * wl
	return out

static func tex(name: String) -> Texture2D:
	return load("res://assets/textures/" + name)

static func mat(name: String) -> Material:
	if _mats.has(name): return _mats[name]
	var m := ShaderMaterial.new()
	var kind := name.left(2); var base := name.substr(2)
	if kind == "L_" or kind == "V_":
		var d: Dictionary = level.mats[base]
		m.shader = load("res://shaders/lightmapped.gdshader" if kind == "L_" else ("res://shaders/leaves.gdshader" if d.get("two", 0) else "res://shaders/vertexlit.gdshader"))
		_fill(m, d.tex, d.scale, Vector3(d.tint[0], d.tint[1], d.tint[2]), d.rough, d.metal)
		m.set_shader_parameter("glow", d.glow)
		m.set_shader_parameter("lum", d.get("lum", 0.0)); m.set_shader_parameter("dim", dim_tex); m.set_shader_parameter("lamps", lamp_tex); m.set_shader_parameter("dim_rect", Vector4(_p.x0 - _p.step * 0.5, _p.z0 - _p.step * 0.5, 1.0 / (_p.nx * _p.step), 1.0 / (_p.nz * _p.step)))
		if kind == "L_": m.set_shader_parameter("lightmap", load("res://assets/level/%s_light.png" % level_name))
	else:
		var d: Array = DYN.get(name, DYN["gun_poly"])
		m.shader = load("res://shaders/gun.gdshader" if name.begins_with("gun_") and name != "gun_dot" else "res://shaders/dynamic.gdshader")
		_fill(m, d[0], d[1], d[2], d[3], d[4])
		if d.size() > 5: m.set_shader_parameter("glow", d[5])
	_mats[name] = m
	return m

static func _fill(m: ShaderMaterial, t: String, s: float, c: Vector3, r: float, me: float) -> void:
	if t in ["fir", "tuft", "twig"]: m.set_shader_parameter("tex_a", tex(t + "_a.png")) # plants are cut-outs
	else: m.set_shader_parameter("tex_a", tex(t + "_a.jpg")); m.set_shader_parameter("tex_n", tex(t + "_n.png"))
	m.set_shader_parameter("uv_scale", s); m.set_shader_parameter("tint", c)
	m.set_shader_parameter("rough_mul", r); m.set_shader_parameter("metal", me)

const DYN := {
	"gun_metal": ["metal", 7.0, Vector3(0.060, 0.061, 0.065), 1.15, 0.8], "gun_dark": ["polymer", 7.0, Vector3(0.012, 0.012, 0.013), 1.2, 0.0],
	"gun_poly": ["polymer", 9.0, Vector3(0.050, 0.050, 0.052), 1.05, 0.0], "rubber": ["polymer", 7.0, Vector3(0.03, 0.03, 0.03), 1.5, 0.0],
	"gun_tan": ["polymer", 9.0, Vector3(0.30, 0.235, 0.165), 1.05, 0.0], "gun_steel": ["metal", 7.0, Vector3(0.19, 0.19, 0.195), 0.8, 1.0],
	"gun_smoke": ["polymer", 5.0, Vector3(0.13, 0.105, 0.075), 0.45, 0.0], "gun_brass": ["metal", 3.0, Vector3(0.62, 0.42, 0.18), 0.7, 0.9],
	"gun_glass": ["polymer", 5.0, Vector3(0.012, 0.018, 0.035), 0.35, 1.0],
	"gun_supp": ["metal", 7.0, Vector3(0.075, 0.072, 0.070), 1.25, 0.8], "gun_red": ["polymer", 5.0, Vector3(0.55, 0.06, 0.04), 0.9, 0.0], "gun_dot": ["polymer", 5.0, Vector3(0.5, 1.0, 0.55), 1.0, 0.0, 0.5],
	"gun_wood": ["wood", 3.0, Vector3(0.75, 0.52, 0.36), 0.8, 0.0], "lens": ["polymer", 1.0, Vector3(0.9, 0.95, 1.0), 0.3, 0.0, 0.4],
	"door": ["paint", 0.8, Vector3(0.96, 0.95, 0.92), 1.0, 0.0], "brass": ["metal", 2.0, Vector3(1.0, 0.72, 0.38), 0.8, 0.9],
	"glove": ["leather", 1.6, Vector3(0.11, 0.115, 0.11), 1.35, 0.0], "sleeve": ["sleeve", 1.1, Vector3(0.13, 0.155, 0.17), 1.0, 0.0],
	"screen": ["paint", 1.0, Vector3(0.35, 0.6, 1.0), 0.4, 0.0, 0.7], "paper": ["paint", 2.0, Vector3(1.0, 1.0, 0.96), 1.6, 0.0],
	"vest": ["sleeve", 1.0, Vector3(0.16, 0.17, 0.13), 1.0, 0.0], "pouch": ["sleeve", 3.0, Vector3(0.15, 0.155, 0.12), 1.0, 0.0],
	"gun_yellow": ["polymer", 9.0, Vector3(0.62, 0.44, 0.02), 1.0, 0.0],
	"p_vest": ["sleeve", 1.0, Vector3(0.055, 0.062, 0.08), 1.0, 0.0], "p_pouch": ["sleeve", 3.0, Vector3(0.045, 0.05, 0.062), 1.0, 0.0],
	"p_helmet": ["polymer", 4.0, Vector3(0.045, 0.052, 0.068), 1.0, 0.0], "p_mask": ["sleeve", 1.5, Vector3(0.035, 0.036, 0.042), 1.0, 0.0],
	"rubber_mask": ["polymer", 7.0, Vector3(0.022, 0.024, 0.024), 1.15, 0.0], "visor": ["polymer", 1.0, Vector3(0.03, 0.045, 0.05), 0.22, 0.6], "gas_can": ["paint", 1.0, Vector3(0.40, 0.42, 0.44), 0.8, 0.2], "gas_band": ["paint", 1.0, Vector3(0.60, 0.42, 0.05), 1.0, 0.0],
	"helmet": ["polymer", 4.0, Vector3(0.17, 0.18, 0.15), 1.1, 0.0], "mask": ["sleeve", 1.5, Vector3(0.10, 0.10, 0.11), 1.0, 0.0],
}

## Paint every surface of an imported model with our own materials.
static func dress(root: Node) -> void:
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		for i in mi.mesh.get_surface_count():
			var im := mi.mesh.surface_get_material(i)
			if im: mi.set_surface_override_material(i, mat(im.resource_name))

static func set_probe(root: Node, c: Vector3) -> void:
	for n in root.find_children("*", "MeshInstance3D", true, false):
		(n as MeshInstance3D).set_instance_shader_parameter("probe", c)

static var bright := 1.0
static var _env: Environment
static func set_bright(v: float) -> void:
	bright = v
	_nv_env(_nv_on)

static func make_env() -> WorldEnvironment:
	var w := WorldEnvironment.new(); var e := Environment.new()
	var sk := ShaderMaterial.new(); sk.shader = load("res://shaders/sky.gdshader"); var sy := Sky.new(); sy.sky_material = sk; sy.radiance_size = Sky.RADIANCE_SIZE_32; e.background_mode = Environment.BG_SKY; e.sky = sy; e.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED; e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	e.tonemap_mode = Environment.TONE_MAPPER_ACES; e.tonemap_exposure = 1.9 * bright; _env = e; e.tonemap_white = 6.0
	e.glow_enabled = true; e.glow_intensity = 0.55; e.glow_bloom = 0.04; e.glow_hdr_threshold = 1.1; e.glow_strength = 0.95
	e.fog_enabled = true; e.fog_light_color = Color(0.05, 0.07, 0.10); e.fog_density = 0.0055 if level.has("height") or not level.get("yard", true) else 0.012; e.fog_sky_affect = 0.0
	_nv_env(false); w.environment = e
	return w

## Goggles down: the picture turns to one colour, dark places get gain, lamps bloom.
static var _tube: GradientTexture1D
static var _nv_on := false
static func night_vision(on: bool) -> void:
	RenderingServer.global_shader_parameter_set("nv", 1.0 if on else 0.0); _nv_env(on)
static func _nv_env(on: bool) -> void:
	_nv_on = on
	if _env == null: return
	if _tube == null: _tube = GradientTexture1D.new(); var g := Gradient.new(); g.set_color(0, Color(0.012, 0.03, 0.02)); g.set_color(1, Color(0.88, 1.0, 0.86)); g.add_point(0.5, Color(0.22, 0.66, 0.34)); _tube.gradient = g
	_env.adjustment_enabled = on; _env.adjustment_saturation = 0.0; _env.adjustment_contrast = 1.12; _env.adjustment_color_correction = _tube; _env.tonemap_exposure = 1.9 * bright * (2.1 if on else 1.0); _env.glow_intensity = 1.1 if on else 0.55; _env.glow_hdr_threshold = 0.8 if on else 1.1

static func make_torch() -> SpotLight3D:
	var s := SpotLight3D.new()
	s.light_color = Color(0.90, 0.95, 1.0); s.light_energy = 7.0; s.spot_range = 22.0; s.spot_angle = 27.0; s.spot_angle_attenuation = 1.4; s.spot_attenuation = 0.6
	s.shadow_enabled = true; s.shadow_bias = 0.03; s.shadow_normal_bias = 1.0; s.light_projector = load("res://assets/textures/beam.png"); s.light_specular = 0.6
	s.light_cull_mask = 0xFFFFF & ~2
	return s

## Rooms as separate nodes (named after the room) so the game can hide what no open door shows.
static func build_villa() -> Node3D:
	var v: Node3D = (load("res://assets/level/%s.glb" % level_name) as PackedScene).instantiate()
	dress(v)
	for g in level.glass:
		var mi := MeshInstance3D.new(); var q := QuadMesh.new(); var a := Vector3(g[0], g[1], g[2]); var b := Vector3(g[3], g[4], g[5]); var d := b - a
		q.size = Vector2(maxf(absf(d.x), absf(d.z)), d.y); mi.mesh = q; mi.position = (a + b) * 0.5
		if absf(d.z) > absf(d.x): mi.rotation.y = PI * 0.5
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/glass.gdshader"); if g.size() > 6 and g[6]: m.set_shader_parameter("dry", 1.0)
		mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.name = "glass"
		v.add_child(mi)
	return v
