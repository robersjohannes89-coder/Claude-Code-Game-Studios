# PROTOTYPE - NOT FOR PRODUCTION
class_name GameAssets
extends RefCounted
## Loads the level data and hands out shared materials.

static var level := {}
static var _mats := {}
static var _probe: PackedFloat32Array
static var _p := {}

static var level_name := ""
const DRY := ["hochhaus", "flughafen", "klinik", "ubahn", "jva"] ## no rain there at night
static var gold := false            ## the last hour of sun instead of night
static var sun := Vector3.ZERO     ## towards the sun
static var sun_col := Vector3.ZERO
static var _off_tint := Vector3(0.77, 1.02, 1.57)
static var _vis: PackedFloat32Array ## how much of the sun reaches a place, on the probe grid
static var dir := "res://assets/level/" ## dev: another place for a level still in the making
## numbers come as a list or, on the large map, as base64 of floats
static func f32(d: Dictionary, k: String) -> PackedFloat32Array:
	return Marshalls.base64_to_raw(d[k + "64"]).to_float32_array() if d.has(k + "64") else PackedFloat32Array(d.get(k, []))
static func load_level(n := "villa", evening := false) -> void:
	if level_name == n and gold == evening: return
	level_name = n; gold = evening; _rooms_of = ""
	for k in _mats.keys(): if String(k).left(2) in ["L_", "V_"]: _mats.erase(k)
	level = JSON.parse_string(FileAccess.get_file_as_string(dir + "%s.json" % n))
	if gold: level.merge(JSON.parse_string(FileAccess.get_file_as_string(dir + "%s_gold.json" % n)), true)
	_p = level.probes; var su: Dictionary = level.get("sun", {}); _vis = f32(su, "vis")
	sun = Vector3(su.dir[0], su.dir[1], su.dir[2]) if gold else Vector3.UP; sun_col = Vector3(su.col[0], su.col[1], su.col[2]) if gold else Vector3.ZERO; if level.has("off_tint"): _off_tint = Vector3(level.off_tint[0], level.off_tint[1], level.off_tint[2])
	RenderingServer.global_shader_parameter_set("sun_dir", sun); RenderingServer.global_shader_parameter_set("sun_col", sun_col); RenderingServer.global_shader_parameter_set("off_tint", _off_tint); RenderingServer.global_shader_parameter_set("rain", 0.0 if gold or n in DRY else 1.0)
	var gp: Dictionary = level.get("gap", {}); gap_z = gp.get("z", 0.0); gap = gp.get("len", 0.0)
	_far = level.get("far", {}); _fh = PackedFloat32Array(_far.get("h", []))
	_off = f32(_p, "off"); _make_dim()
	_probe = f32(_p, "rgb"); _index(); _h = f32(level.height, "h") if level.has("height") else PackedFloat32Array()

## A valley between two blocks (sniper maps): baked grids are folded, they skip it.
static var gap_z := 0.0            ## where the north block ends
static var gap := 0.0              ## how wide the valley is, 0 = none
static var _far := {}
static var _fh: PackedFloat32Array
## world z -> z of the folded grids
static func fold(z: float) -> float:
	if gap == 0.0 or z <= gap_z: return z
	return z - gap if z >= gap_z + gap else gap_z
static func unfold(z: float) -> float: return z if gap == 0.0 or z <= gap_z else z + gap
## the land anywhere: the baked blocks, and the coarse heights around and between them
static func land(p: Vector3) -> float:
	if _fh.is_empty() or (p.x >= -3.0 and p.x <= 81.0 and (p.z >= 0.0 and p.z <= gap_z or p.z >= gap_z + gap + 1.0 and p.z <= 110.0 + gap)): return ground(p)
	var st: float = _far.step; var nx := int(_far.nx); var fx := clampf((p.x - _far.x0) / st, 0.0, nx - 1.001); var fz := clampf((p.z - _far.z0) / st, 0.0, _far.nz - 1.001); var x := int(fx); var z := int(fz); fx -= x; fz -= z; var i := z * nx + x
	return lerpf(lerpf(_fh[i], _fh[i + 1], fx), lerpf(_fh[i + nx], _fh[i + nx + 1], fx), fz)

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
	var G: Array = level.get("grid", [104, 110]); var w := float(G[0]) * 0.25; var h := float(G[1]) * 0.25; var S := 4.0 if level.has("blocked") else 10.0; var im := Image.create(int(w * S), int(h * S), false, Image.FORMAT_RGBA8); im.fill(Color.BLACK)
	var ls: Array = level.get("lamps", [])
	for i in ls.size():
		if (i < states.size() and not states[i]) or ls[i].a[1] < 1.9: continue
		var a: Array = ls[i].a; var b: Array = ls[i].b; var l := light_at(Vector3((a[0] + b[0]) * 0.5, a[1] * 0.5, (a[2] + b[2]) * 0.5)); var m := maxf(0.001, maxf(l.x, maxf(l.y, l.z)))
		im.fill_rect(Rect2i(int((a[0] + 3.0) * S), int(a[2] * S), maxi(1, roundi((b[0] - a[0]) * S)), maxi(1, roundi((b[2] - a[2]) * S))), Color(l.x / m, l.y / m, l.z / m))
	im.generate_mipmaps(); _ceil = ImageTexture.create_from_image(im); RenderingServer.global_shader_parameter_set("ceil_tex", _ceil)
	RenderingServer.global_shader_parameter_set("ceil_rect", Vector4(-3.0, 0.0, 1.0 / w, 1.0 / h)); RenderingServer.global_shader_parameter_set("ceil_h", float(level.get("h", 2.9)) - 0.05)
	if _rooms_of == level_name: return
	_rooms_of = level_name; var q := Image.create(int(w * S), int(h * S), false, Image.FORMAT_R8); q.fill(Color.BLACK); var n := 0
	for k in level.rooms: n += 1; if level.rooms[k].has("rect"): var r: Array = level.rooms[k].rect; q.fill_rect(Rect2i(roundi((r[0] + 3.0) * S), roundi(r[1] * S), roundi((r[2] - r[0]) * S), roundi((r[3] - r[1]) * S)), Color(n * 4.0 / 255.0, 0, 0))
	_room = ImageTexture.create_from_image(q); RenderingServer.global_shader_parameter_set("room_tex", _room)
static var _rooms_of := ""
static var _room: ImageTexture

## 1 = all lamps around here burn, 0 = none
static func lit(p: Vector3) -> float:
	if _off.is_empty(): return 1.0
	var i := clampi(roundi((fold(p.z) - _p.z0) / _p.step), 0, int(_p.nz) - 1) * int(_p.nx) + clampi(roundi((p.x - _p.x0) / _p.step), 0, int(_p.nx) - 1)
	return maxf(_k[i], clampf(_off[i + int(_p.nx) * int(_p.nz)] * 7.0, 0.0, 1.0)) if gold else _k[i] # by day the windows are enough to see
## 1 = full sun, 0 = shade
static func sun_at(p: Vector3) -> float:
	if _vis.is_empty(): return 0.0
	var fx := clampf((p.x - _p.x0) / _p.step, 0, _p.nx - 1.001); var fz := clampf((fold(p.z) - _p.z0) / _p.step, 0, _p.nz - 1.001); var nx := int(_p.nx); var x := int(fx); var z := int(fz); fx -= x; fz -= z
	var i := (nx * int(_p.nz) if p.y - ground(p) > 0.9 else 0) + z * nx + x
	return lerpf(lerpf(_vis[i], _vis[i + 1], fx), lerpf(_vis[i + nx], _vis[i + nx + 1], fx), fz)

## Height of the terrain; indoor levels are flat.
static var _h: PackedFloat32Array
static func ground(p: Vector3) -> float:
	if _h.is_empty(): return 0.0
	var H: Dictionary = level.height; var fx := clampf(p.x - H.x0, 0, H.nx - 1.001); var fz := clampf(fold(p.z) - H.z0, 0, H.nz - 1.001); var x := int(fx); var z := int(fz); fx -= x; fz -= z; var n := int(H.nx); var i := z * n + x
	return lerpf(lerpf(_h[i], _h[i + 1], fx), lerpf(_h[i + n], _h[i + n + 1], fx), fz)
static func in_grass(p: Vector3) -> bool:
	for r in _grass.get(_tile(p.x, p.z), []): if p.x > r[0] and p.x < r[2] and p.z > r[1] and p.z < r[3]: return true
	return false
## thick undergrowth
static func in_bush(p: Vector3) -> bool:
	for r in _bush.get(_tile(p.x, p.z), []): if Vector2(p.x - r[0], p.z - r[1]).length() < r[2]: return true
	return false
## rooms, grass and bushes by tiles of 8 m, so that a question costs the same on a large map
static var _rooms := {}
static var _grass := {}
static var _bush := {}
static func _tile(x: float, z: float) -> Vector2i: return Vector2i(floori(x / 8.0), floori(z / 8.0))
static func _put(d: Dictionary, r: Array, v) -> void:
	var a := _tile(r[0], r[1]); var b := _tile(r[2], r[3])
	for x in range(a.x, b.x + 1): for z in range(a.y, b.y + 1): var k := Vector2i(x, z); if not d.has(k): d[k] = []
	for x in range(a.x, b.x + 1): for z in range(a.y, b.y + 1): d[Vector2i(x, z)].append(v)
static func _index() -> void:
	_rooms = {}; _grass = {}; _bush = {}
	for k in level.get("rooms", {}): var r = level.rooms[k].get("rect"); if r: _put(_rooms, r, [k, r])
	for r in level.get("grass", []): _put(_grass, r, r)
	for r in level.get("bush", []): _put(_bush, [r[0] - r[2], r[1] - r[2], r[0] + r[2], r[1] + r[2]], r)
static func room_at(p: Vector3) -> String:
	for q in _rooms.get(_tile(p.x, p.z), []): var r: Array = q[1]; if p.x >= r[0] and p.x <= r[2] and p.z >= r[1] and p.z <= r[3]: return q[0]
	return "aussen"

## Baked light (linear RGB) at a point, for things that move.
static func light_at(p: Vector3) -> Vector3:
	var fx := clampf((p.x - _p.x0) / _p.step, 0, _p.nx - 1.001)
	var fz := clampf((fold(p.z) - _p.z0) / _p.step, 0, _p.nz - 1.001)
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
			if not _off.is_empty(): var k := _k[(z + cz) * nx + x + cx]; if k < 0.995: v = v * k + _off_tint * _off[i / 3] * (1.0 - k) + Vector3.ONE * 0.0007
			if v.x + v.y + v.z < 0.002: w *= 0.02 # inside a wall
			acc += v * w; tot += w
		out += acc / maxf(tot, 0.0001) * wl
	return out + sun_col * 0.16 * sun_at(p) if gold else out

static func tex(name: String) -> Texture2D:
	return load("res://assets/textures/" + name)

static func mat(name: String) -> Material:
	if _mats.has(name): return _mats[name]
	var m := ShaderMaterial.new()
	var kind := name.left(2); var base := name.substr(2)
	if kind == "L_" or kind == "V_":
		var d: Dictionary = level.mats[base]
		m.shader = load("res://shaders/lightmapped.gdshader" if kind == "L_" else ("res://shaders/leaves.gdshader" if d.get("two", 0) else "res://shaders/vertexlit.gdshader"))
		if d.has("shader"): m.shader = load("res://shaders/%s.gdshader" % d.shader) # the ground of the large map: four surfaces in one; houses from afar
		for i in d.get("pics", []).size(): m.set_shader_parameter("a%d" % i, tex(d.pics[i] + "_a.jpg")); m.set_shader_parameter("n%d" % i, tex(d.pics[i] + "_n.png")); m.set_shader_parameter("t%d" % i, Vector3(d.tints[i][0], d.tints[i][1], d.tints[i][2])); m.set_shader_parameter("rep", Vector4(d.rep[0], d.rep[1], d.rep[2], d.rep[3]))
		_fill(m, d.tex, d.scale, Vector3(d.tint[0], d.tint[1], d.tint[2]), d.rough, d.metal)
		m.set_shader_parameter("glow", d.glow * (0.5 if gold else 1.0))
		m.set_shader_parameter("lum", d.get("lum", 0.0) * (0.12 if gold and d.tex == "city" else 1.0)); m.set_shader_parameter("dim", dim_tex); m.set_shader_parameter("lamps", lamp_tex); m.set_shader_parameter("dim_rect", Vector4(_p.x0 - _p.step * 0.5, _p.z0 - _p.step * 0.5, 1.0 / (_p.nx * _p.step), 1.0 / (_p.nz * _p.step)))
		var tag := level_name + ("_gold" if gold else "")
		if kind == "L_": m.set_shader_parameter("lightmap", load("res://assets/level/%s_light.png" % tag))
		else: m.set_shader_parameter("vlight", load("res://assets/level/%s_v.png" % tag))
	else:
		var d: Array = DYN.get(name, DYN["gun_poly"])
		m.shader = load("res://shaders/gun.gdshader" if name.begins_with("gun_") and name != "gun_dot" else "res://shaders/dynamic.gdshader")
		_fill(m, d[0], d[1], d[2], d[3], d[4])
		if d.size() > 5: m.set_shader_parameter("glow", d[5])
		if name.begins_with("gun_"): m.set_shader_parameter("tex_b", tex("gunsteel_a.jpg"))
	_mats[name] = m
	return m

static func _fill(m: ShaderMaterial, t: String, s: float, c: Vector3, r: float, me: float) -> void:
	if t in ["fir", "tuft", "twig"]: m.set_shader_parameter("tex_a", tex(t + "_a.png")) # plants are cut-outs
	else: m.set_shader_parameter("tex_a", tex(t + "_a.jpg")); m.set_shader_parameter("tex_n", tex(t + "_n.png"))
	m.set_shader_parameter("uv_scale", s); m.set_shader_parameter("tint", c)
	m.set_shader_parameter("rough_mul", r); m.set_shader_parameter("metal", me); layer(m, t)

static var _lay := {}
## what lies on and under a surface, from data/materials.json
static func layer(m: ShaderMaterial, t: String) -> void:
	if _lay.is_empty(): _lay = JSON.parse_string(FileAccess.get_file_as_string("res://data/materials.json"))
	m.set_shader_parameter("tex_m", tex("layers_m.png")); if not _lay.has(t): return
	var d: Dictionary = _lay[t]; var s: Array = d.soil; m.set_shader_parameter("soil", Vector4(s[0], s[1], s[2], s[3])); m.set_shader_parameter("outdoor", float(d.get("outdoor", 0)))
	if d.has("under"): var u: Array = d.under; m.set_shader_parameter("tex_b", tex(u[0] + "_a.jpg")); m.set_shader_parameter("under", Vector4(u[1], u[3], u[4], u[5])); m.set_shader_parameter("under_tint", Vector3(u[2][0], u[2][1], u[2][2]))

const DYN := {"gun_olive": ["gunmetal", 5.0, Vector3(0.150, 0.160, 0.105), 1.15, 0.0], "gun_crate": ["planks", 1.6, Vector3(1.05, 1.25, 1.05), 1.1, 0.0],
	"gun_case": ["gunmetal", 4.0, Vector3(0.46, 0.29, 0.11), 0.8, 0.35], "gun_tarp": ["sleeve", 1.4, Vector3(0.215, 0.218, 0.155), 1.1, 0.0], "flag": ["sleeve", 1.2, Vector3(3.3, 3.3, 3.2), 1.0, 0.0],
	
# weapons: scans of phosphated steel, bare steel, grained plastic, rubber and oiled walnut
	"gun_metal": ["gunmetal", 7.0, Vector3(0.105, 0.107, 0.114), 1.0, 0.85], "gun_dark": ["gunpoly", 7.0, Vector3(0.016, 0.016, 0.017), 1.2, 0.0],
	"gun_poly": ["gunpoly", 9.0, Vector3(0.056, 0.056, 0.059), 1.0, 0.0], "rubber": ["gunrubber", 7.0, Vector3(0.036, 0.035, 0.034), 1.2, 0.0],
	"gun_tan": ["gunpoly", 9.0, Vector3(0.34, 0.265, 0.180), 1.0, 0.0], "gun_steel": ["gunsteel", 7.0, Vector3(0.42, 0.42, 0.43), 0.8, 1.0],
	"gun_smoke": ["polymer", 5.0, Vector3(0.13, 0.105, 0.075), 0.45, 0.0], "gun_brass": ["gunsteel", 4.0, Vector3(1.1, 0.72, 0.30), 0.7, 0.9],
	"gun_glass": ["polymer", 5.0, Vector3(0.012, 0.018, 0.035), 0.35, 1.0],
	"gun_supp": ["gunmetal", 7.0, Vector3(0.115, 0.108, 0.102), 1.1, 0.8], "gun_red": ["gunpoly", 5.0, Vector3(0.55, 0.06, 0.04), 0.9, 0.0], "gun_dot": ["polymer", 5.0, Vector3(0.5, 1.0, 0.55), 1.0, 0.0, 0.5],
	"gun_wood": ["walnut", 4.5, Vector3(1.15, 1.02, 0.92), 0.75, 0.0], "lens": ["polymer", 1.0, Vector3(0.9, 0.95, 1.0), 0.3, 0.0, 0.4],
	"door": ["paint", 0.8, Vector3(0.96, 0.95, 0.92), 1.0, 0.0], "brass": ["metal", 2.0, Vector3(1.0, 0.72, 0.38), 0.8, 0.9],
	"glove": ["leather", 1.6, Vector3(0.11, 0.115, 0.11), 1.35, 0.0], "sleeve": ["sleeve", 1.1, Vector3(0.13, 0.155, 0.17), 1.0, 0.0],
	"screen": ["paint", 1.0, Vector3(0.35, 0.6, 1.0), 0.4, 0.0, 0.7], "paper": ["paint", 2.0, Vector3(1.0, 1.0, 0.96), 1.6, 0.0],
	"vest": ["sleeve", 1.0, Vector3(0.16, 0.17, 0.13), 1.0, 0.0], "pouch": ["sleeve", 3.0, Vector3(0.15, 0.155, 0.12), 1.0, 0.0],
	"gun_medcloth": ["sleeve", 2.2, Vector3(0.175, 0.195, 0.085), 1.2, 0.0], "gun_web": ["sleeve", 3.5, Vector3(0.105, 0.115, 0.055), 1.1, 0.0], "gun_medwhite": ["sleeve", 4.0, Vector3(1.6, 1.58, 1.48), 1.1, 0.0], "gun_medgreen": ["sleeve", 4.0, Vector3(0.015, 0.55, 0.21), 1.1, 0.0],
	"gun_yellow": ["gunpoly", 9.0, Vector3(0.62, 0.44, 0.02), 1.0, 0.0],
	"p_vest": ["sleeve", 1.0, Vector3(0.055, 0.062, 0.08), 1.0, 0.0], "p_pouch": ["sleeve", 3.0, Vector3(0.045, 0.05, 0.062), 1.0, 0.0],
	"p_helmet": ["polymer", 4.0, Vector3(0.045, 0.052, 0.068), 1.0, 0.0], "p_mask": ["sleeve", 1.5, Vector3(0.035, 0.036, 0.042), 1.0, 0.0],
	"rubber_mask": ["polymer", 7.0, Vector3(0.022, 0.024, 0.024), 1.15, 0.0], "visor": ["polymer", 1.0, Vector3(0.03, 0.045, 0.05), 0.22, 0.6], "gas_can": ["paint", 1.0, Vector3(0.40, 0.42, 0.44), 0.8, 0.2], "gas_band": ["paint", 1.0, Vector3(0.60, 0.42, 0.05), 1.0, 0.0],
	"helmet": ["polymer", 4.0, Vector3(0.17, 0.18, 0.15), 1.1, 0.0], "mask": ["sleeve", 1.5, Vector3(0.10, 0.10, 0.11), 1.0, 0.0],
}

## a weapon for other people: all parts in one piece, that is cheaper to draw
static func gun(kind: String) -> Node3D:
	var p := "res://assets/models/%s_w.glb" % kind
	return (load(p if ResourceLoader.exists(p) else "res://assets/models/%s.glb" % kind) as PackedScene).instantiate()

## Paint every surface of an imported model with our own materials.
static func dress(root: Node) -> void:
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		for i in mi.mesh.get_surface_count():
			var im := mi.mesh.surface_get_material(i)
			if im: mi.set_surface_override_material(i, mat(im.resource_name))

static func set_probe(root: Node, c: Vector3, s := -1.0) -> void:
	if s < 0.0: s = sun_at((root as Node3D).global_position + Vector3.UP * 0.3) if gold and root is Node3D and root.is_inside_tree() else 0.0
	for n in root.find_children("*", "MeshInstance3D", true, false):
		(n as MeshInstance3D).set_instance_shader_parameter("probe", c); (n as MeshInstance3D).set_instance_shader_parameter("sunv", s)

static var bright := 1.0
static var _env: Environment
static func set_bright(v: float) -> void:
	bright = v
	_nv_env(_nv_on)

## evening: the eye opens wider where little sun gets in
const EVE := {"front": 1.36, "hochhaus": 1.9, "klinik": 1.9, "lager": 1.9, "ubahn": 1.9, "jva": 1.9}
static var quality := 2 ## what the player has chosen: how thick and how far the small things stand
static func _expo() -> float: return EVE.get(level_name, 1.25) if gold else 1.9
static func make_env() -> WorldEnvironment:
	var w := WorldEnvironment.new(); var e := Environment.new()
	var sk := ShaderMaterial.new(); sk.shader = load("res://shaders/%s.gdshader" % (String(level.get("env", {}).get("sky", "sky_gold")) if gold else "sky")); var sy := Sky.new(); sy.sky_material = sk; sy.radiance_size = Sky.RADIANCE_SIZE_32; e.background_mode = Environment.BG_SKY; e.sky = sy; e.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED; e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	e.tonemap_mode = Environment.TONE_MAPPER_ACES; e.tonemap_exposure = _expo() * bright; _env = e; e.tonemap_white = 6.0
	e.glow_enabled = true; e.glow_intensity = 0.55; e.glow_bloom = 0.04; e.glow_hdr_threshold = 1.1; e.glow_strength = 0.95
	e.fog_enabled = true; e.fog_light_color = Color(0.05, 0.07, 0.10); e.fog_density = 0.0055 if level.has("height") or not level.get("yard", true) else 0.012; e.fog_sky_affect = 0.0
	if gold: e.fog_light_color = Color(0.62, 0.40, 0.24); e.fog_density *= 0.55; e.fog_sun_scatter = 0.0
	if level.has("env"): var v: Dictionary = level.env; e.fog_light_color = Color(v.fog[0], v.fog[1], v.fog[2]); e.fog_density = v.fog_density
	if level.has("gap"): e.fog_density = 0.0008 if gold else 0.0013 # one has to see across the valley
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
	_env.adjustment_enabled = on; _env.adjustment_saturation = 0.0; _env.adjustment_contrast = 1.12; _env.adjustment_color_correction = _tube; _env.tonemap_exposure = (_expo() if not on else 1.9 if gold else 4.0) * bright; _env.glow_intensity = 1.1 if on else 0.55; _env.glow_hdr_threshold = 0.8 if on else 1.1

static func make_torch() -> SpotLight3D:
	var s := SpotLight3D.new()
	s.light_color = Color(0.90, 0.95, 1.0); s.light_energy = 7.0; s.spot_range = 22.0; s.spot_angle = 27.0; s.spot_angle_attenuation = 1.4; s.spot_attenuation = 0.6
	s.shadow_enabled = true; s.shadow_bias = 0.03; s.shadow_normal_bias = 1.0; s.light_projector = load("res://assets/textures/beam.png"); s.light_specular = 0.6
	s.light_cull_mask = 0xFFFFF & ~2
	return s

## Rooms as separate nodes (named after the room) so the game can hide what no open door shows.
## dev: a bare room made of grey blocks, to watch one behaviour at a time (dev/bot.gd)
static func _gray() -> Node3D:
	var r := Node3D.new(); var m := StandardMaterial3D.new(); m.albedo_color = Color(0.75, 0.75, 0.74); var f := StandardMaterial3D.new(); f.albedo_color = Color(0.42, 0.43, 0.44)
	var l := DirectionalLight3D.new(); l.rotation = Vector3(-0.9, 0.5, 0); l.shadow_enabled = true; r.add_child(l)
	if level.has("height"): # dev: the land as it is
		var H: Dictionary = level.height; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var n := int(H.nx)
		for z in int(H.nz): for x in n: st.add_vertex(Vector3(H.x0 + x, _h[z * n + x], H.z0 + z))
		for z in int(H.nz) - 1: for x in n - 1: var i := z * n + x; for k in [i, i + 1, i + n, i + 1, i + n + 1, i + n]: st.add_index(k)
		st.generate_normals(); var t := MeshInstance3D.new(); t.mesh = st.commit(); t.material_override = f; r.add_child(t)
	for s in ([] if level.has("height") else [[-3, -0.1, 0, 37, 0.0, 40, "floor"]]) + level.solids:
		var q := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(s[3] - s[0], s[4] - s[1], s[5] - s[2]); q.mesh = b; q.position = Vector3(s[0] + s[3], s[1] + s[4], s[2] + s[5]) * 0.5; q.material_override = f if s[6] == "floor" else m; r.add_child(q)
	return r

static func build_villa() -> Node3D:
	if level.has("gray") or not dir.begins_with("res:"): return _gray()
	var v: Node3D = (load(dir + "%s.glb" % level_name) as PackedScene).instantiate()
	dress(v)
	for g in level.glass:
		var mi := MeshInstance3D.new(); var q := QuadMesh.new(); var a := Vector3(g[0], g[1], g[2]); var b := Vector3(g[3], g[4], g[5]); var d := b - a
		q.size = Vector2(maxf(absf(d.x), absf(d.z)), d.y); mi.mesh = q; mi.position = (a + b) * 0.5
		if absf(d.z) > absf(d.x): mi.rotation.y = PI * 0.5
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/glass.gdshader"); if g.size() > 6 and g[6]: m.set_shader_parameter("dry", 1.0)
		mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.name = "glass"
		v.add_child(mi)
	if FileAccess.file_exists("res://assets/level/%s_inst.json" % level_name): var sc := Scatter.new(); v.add_child(sc); sc.setup(level_name, [0.45, 0.8, 1.0][quality], [0.75, 0.9, 1.0][quality]); Scatter.tune(v)
	return v
