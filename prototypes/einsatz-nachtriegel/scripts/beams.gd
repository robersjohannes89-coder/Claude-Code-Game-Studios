# PROTOTYPE - NOT FOR PRODUCTION
class_name Beams
extends Node3D
## Visible light: haze under the ceiling lamps, moonlight behind the windows, the beams of hand lamps.

static var level := 2           ## 0 off, 1 simple, 2 full; from the settings
const MAX := [0, 4, 9]
var g: Game
var _m := []                    ## material seen from outside, from inside
var _air: MeshInstance3D
var _all := []                  ## {n: node, lamp: index or -1, room, c: middle, r: reach}
var _t := 0.0
var _torches := {}
var _box: BoxMesh

func setup(gm: Game) -> void:
	g = gm; if level == 0: return
	_box = BoxMesh.new(); _box.size = Vector3.ONE
	for f in ["beam", "beam_in"]: var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % f); m.set_shader_parameter("steps", 4 if level == 1 else 7); m.render_priority = 3; _m.append(m)
	var L := GameAssets.level; var ls: Array = L.get("lamps", [])
	for i in ls.size():
		var a := Vector3(ls[i].a[0], ls[i].a[1], ls[i].a[2]); var b := Vector3(ls[i].b[0], ls[i].b[1], ls[i].b[2]); var c := (a + b) * 0.5; var room := g.room_at(c)
		if room == "": continue
		var col := _tone(c - Vector3(0, minf(1.0, c.y * 0.5), 0))
		if a.y > 1.9:
			var h := a.y - 0.05; var hx := (b.x - a.x) * 0.5; var hz := (b.z - a.z) * 0.5; var wide := 0.5; var top := a.y + 0.01
			_add(i, room, Transform3D(Basis.from_scale(Vector3((hx + wide * h) * 2.0, h, (hz + wide * h) * 2.0)), Vector3(c.x, top - h * 0.5, c.z)), Vector4(hx, hz, wide, 0), col, 0.26)
		else: _add(i, room, Transform3D(Basis.from_scale(Vector3.ONE * 2.2), c), Vector4(0, 0, 0, 3), col, 0.10)
	for q in L.glass:
		if q.size() > 6 and q[6]: continue
		var a := Vector3(q[0], q[1], q[2]); var b := Vector3(q[3], q[4], q[5]); var c := (a + b) * 0.5; var along := Vector3.RIGHT if absf(b.x - a.x) > absf(b.z - a.z) else Vector3.BACK; var inn := along.cross(Vector3.UP)
		var ra := g.room_at(c + inn * 0.6); var rb := g.room_at(c - inn * 0.6); var room := ra if ra != "aussen" and ra != "" else rb
		if room == "aussen" or room == "" or (ra == rb): continue
		if room == rb: inn = -inn
		var wide := absf((b - a).dot(along)); var high := b.y - a.y; var d := (inn + Vector3.DOWN * 0.62 + along * 0.22).normalized(); var ln := minf(4.2, b.y / absf(d.y)); var pw := 0.034; var tone := Color(0.50, 0.68, 1.0)
		if GameAssets.gold: # the evening sun, where it reaches the window
			d = -GameAssets.sun; if d.dot(inn) < 0.12 or GameAssets.sun_at(c + inn * 0.25) + GameAssets.sun_at(c + inn * 0.7) < 0.3: continue
			ln = minf(9.0, b.y / absf(d.y)); pw = 0.085; tone = Color(1.0, 0.56, 0.24)
		_add(-1, room, Transform3D(Basis(along * wide, Vector3.UP * high, -d * ln), c + d * ln * 0.5), Vector4(maxf(1.0, roundf(wide / 1.1)), 0, 0, 1), tone, pw)
	_air = MeshInstance3D.new(); var qm := QuadMesh.new(); _air.mesh = qm; var am := ShaderMaterial.new(); am.shader = load("res://shaders/torchair.gdshader"); am.render_priority = 4; _air.material_override = am; _air.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _air.extra_cull_margin = 100.0; add_child(_air)

static func _tone(p: Vector3) -> Color:
	var l := GameAssets.light_at(p); var m := maxf(l.x, maxf(l.y, l.z)); return Color(1, 0.95, 0.88) if m < 0.01 else Color(l.x / m, l.y / m, l.z / m)

func _add(lamp: int, room: String, x: Transform3D, shape: Vector4, col: Color, power: float) -> MeshInstance3D:
	var n := MeshInstance3D.new(); n.mesh = _box; n.material_override = _m[0]; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(n); n.transform = x
	n.set_instance_shader_parameter("shape", shape); n.set_instance_shader_parameter("colour", col.linear_to_srgb()); n.set_instance_shader_parameter("power", power); _wall(n, room)
	_all.append({"n": n, "lamp": lamp, "room": room, "c": x.origin, "x": x.affine_inverse(), "on": false}); n.visible = false; return n

func _wall(n: MeshInstance3D, room: String) -> void:
	var R: Dictionary = GameAssets.level.rooms.get(room, {}); if R.has("rect"): var q: Array = R.rect; n.set_instance_shader_parameter("clip", Vector4(q[0], q[1], q[2], q[3]))

func _process(dt: float) -> void:
	if level == 0 or g.player == null: return
	var cp := g.player.cam.global_position; _t -= dt
	if _t <= 0.0: # which ones are worth drawing
		_t = 0.15; var near := []
		for q in _all:
			q.on = g.shown.has(q.room) and (q.lamp < 0 or g.props.lamp_on[q.lamp])
			if q.on: near.append([cp.distance_squared_to(q.c) * (1.0 if q.lamp >= 0 else 1.6), q])
		near.sort_custom(func(a, b): return a[0] < b[0])
		for i in near.size(): if i >= MAX[level] or near[i][0] > 260.0: near[i][1].on = false
	for q in _all:
		q.n.visible = q.on
		if q.on: _inside(q.n, (q.x as Transform3D) * cp)
	for e in g.enemies:
		if e.lamp == null: continue
		if not _torches.has(e):
			var n := MeshInstance3D.new(); n.mesh = _box; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(n); _torches[e] = n
			n.set_instance_shader_parameter("shape", Vector4(0.035, 0.035, 0.20, 2)); n.set_instance_shader_parameter("colour", Color(1.0, 0.95, 0.85)); n.set_instance_shader_parameter("power", 0.55)
		var n: MeshInstance3D = _torches[e]; n.visible = e.visible and e.lamp.visible
		if n.visible:
			var x: Transform3D = e.lamp.global_transform.orthonormalized(); var f := -x.basis.z; var ln := 7.0
			var hit := g.ray(x.origin, x.origin + f * ln, 1 | 8 | 4); if not hit.is_empty(): ln = maxf(0.4, x.origin.distance_to(hit.position))
			var w := (0.035 + 0.20 * ln) * 2.0; n.global_transform = Transform3D(x.basis * Basis.from_scale(Vector3(w, w, ln)), x.origin + f * ln * 0.5); _inside(n, n.global_transform.affine_inverse() * cp)
	var p := g.player; _air.visible = p.torch.visible and p.torch_on and p.hp > 0.0 and p.peek == null
	if _air.visible: _air.global_position = cp; var m := _air.material_override as ShaderMaterial; m.set_shader_parameter("far", p._near); m.set_shader_parameter("power", 0.0055 * (1.0 + 2.5 * p.choke)); m.set_shader_parameter("at", p.torch.position)

func _inside(n: MeshInstance3D, l: Vector3) -> void: n.material_override = _m[1 if absf(l.x) < 0.53 and absf(l.y) < 0.53 and absf(l.z) < 0.53 else 0]
