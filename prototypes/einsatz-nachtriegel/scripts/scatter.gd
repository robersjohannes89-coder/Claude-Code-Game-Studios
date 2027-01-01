# PROTOTYPE - NOT FOR PRODUCTION
class_name Scatter
extends Node3D
## Trees, bushes, grass, stones, bricks and sandbags of a big level: everything that stands a hundred times. One MultiMesh per kind and tile,
## the full mesh near by, a cheap one in the distance, nothing beyond. Data: assets/level/<level>_inst.json, written by tools/front.py.

const ROW := 9 ## x y z rot scale light.rgb sun
var _mats := {}
## density 0..1 thins out what only looks good (grass, litter, bricks) for weak phones; range_mul shortens every distance
func setup(level_name: String, density := 1.0, range_mul := 1.0) -> void:
	var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/level/%s_inst.json" % level_name))
	for k in J.kinds:
		if not J.items.has(k): continue
		var d: Dictionary = J.kinds[k]; var a := Marshalls.base64_to_raw(J.items[k]).to_float32_array(); var full := _mesh(d.glb, J.mats); var low: Mesh = _mesh(d.low, J.mats) if d.low != "" else null
		var size: float = d.get("tile", 25.0); var tiles := {}; var thin: float = density if d.get("thin", 0) else 1.0
		for i in a.size() / ROW:
			if thin < 1.0 and fposmod(i * 0.618034, 1.0) > thin: continue
			var key := Vector2i(floori(a[i * ROW] / size), floori(a[i * ROW + 2] / size)); if not tiles.has(key): tiles[key] = PackedInt32Array()
			tiles[key].append(i)
		var near := float(d.near) * range_mul; var far := float(d.far) * range_mul
		for key in tiles:
			var mid := Vector3((key.x + 0.5) * size, 0, (key.y + 0.5) * size); var buf := _rows(a, tiles[key], mid)
			if low: _put(k, full, buf, tiles[key].size(), mid, 0.0, near); _put(k, low, buf, tiles[key].size(), mid, near, far)
			else: _put(k, full, buf, tiles[key].size(), mid, 0.0, far)

	_far_tiles(level_name, range_mul)

## The level's own model: what is small goes early, whole tiles give way to one cheap surface each ("weit").
## Call it once with the node that GameAssets.build_villa() made.
const TILE := 28.6
static func _box(k: int, size: float) -> AABB: return AABB(Vector3(-3.0 + (k / 100) * size - 1.5, -6.0, (k % 100) * size - 1.5), Vector3(size + 3.0, 32.0, size + 3.0))
static func tune(model: Node, near := 62.0, small := 44.0) -> void:
	for n in model.find_children("*", "MeshInstance3D", true, false):
		var s := String(n.name); var k := 0
		if s.begins_with("feld_f"): n.custom_aabb = _box(int(s.substr(6)), 20.0); n.visibility_range_end = small; continue
		if s.begins_with("feld_g"): k = int(s.substr(6))
		elif GameAssets.level.rooms.has(s): var r: Array = GameAssets.level.rooms[s].rect; k = int(((r[0] + r[2]) * 0.5 + 3.0) / TILE) * 100 + int((r[1] + r[3]) * 0.5 / TILE)
		else: continue
		var b := _box(k, TILE); n.custom_aabb = b.grow(6.0) if not s.begins_with("feld_g") else b; n.visibility_range_end = near
func _far_tiles(level_name: String, mul: float) -> void:
	var f := "res://assets/level/%s_weit.glb" % level_name; if not ResourceLoader.exists(f): return
	var v: Node3D = (load(f) as PackedScene).instantiate(); GameAssets.dress(v); add_child(v)
	for n in v.find_children("weit_*", "MeshInstance3D", true, false): n.custom_aabb = _box(int(String(n.name).substr(5)), TILE); n.visibility_range_begin = 62.0 * mul; n.visibility_range_end = 215.0

func _put(n: String, mesh: Mesh, buf: PackedFloat32Array, count: int, mid: Vector3, from: float, to: float) -> void:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = mesh; mm.instance_count = count; mm.buffer = buf
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.position = mid; mi.name = n; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.visibility_range_begin = from; mi.visibility_range_end = to; mi.lod_bias = 4.0; add_child(mi) # the cheap version is made by hand, the automatic one eats the leaves

func _rows(a: PackedFloat32Array, ids: PackedInt32Array, mid: Vector3) -> PackedFloat32Array:
	var b := PackedFloat32Array(); b.resize(ids.size() * 16); var o := 0
	for i in ids:
		var q := i * ROW; var c := cos(a[q + 3]) * a[q + 4]; var s := sin(a[q + 3]) * a[q + 4]
		b[o] = c; b[o + 2] = s; b[o + 3] = a[q] - mid.x; b[o + 5] = a[q + 4]; b[o + 7] = a[q + 1]; b[o + 8] = -s; b[o + 10] = c; b[o + 11] = a[q + 2] - mid.z
		b[o + 12] = a[q + 5]; b[o + 13] = a[q + 6]; b[o + 14] = a[q + 7]; b[o + 15] = a[q + 8]; o += 16
	return b

func _mesh(file: String, mats: Dictionary) -> Mesh:
	var s: Node = (load("res://assets/level/" + file) as PackedScene).instantiate(); var m: Mesh = null
	for n in s.find_children("*", "MeshInstance3D", true, false): m = n.mesh
	for i in m.get_surface_count():
		var im := m.surface_get_material(i); if im and not im is ShaderMaterial: m.surface_set_material(i, _mat(im.resource_name, mats))
	s.free(); return m

func _mat(n: String, mats: Dictionary) -> Material:
	if _mats.has(n): return _mats[n]
	var m := ShaderMaterial.new(); _mats[n] = m
	if n == "flora": m.shader = load("res://shaders/flora.gdshader"); m.set_shader_parameter("tex_a", GameAssets.tex("flora_a.png")); return m
	var d: Dictionary = mats[n]; m.shader = load("res://shaders/ding.gdshader"); GameAssets._fill(m, d.tex, d.scale, Vector3(d.tint[0], d.tint[1], d.tint[2]), d.rough, d.metal); m.set_shader_parameter("moss", d.get("moss", 0.0)); return m
