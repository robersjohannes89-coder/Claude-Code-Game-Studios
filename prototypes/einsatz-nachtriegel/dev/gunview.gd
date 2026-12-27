# PROTOTYPE - NOT FOR PRODUCTION
extends Node3D
## models on a grey ground, seen from the side: godot --path . -s is not needed, run scene dev/gunview.tscn -- out.png name name …
func _ready() -> void:
	RenderingServer.global_shader_parameter_set("sun_dir", Vector3(-0.5, 0.6, 0.6).normalized()); RenderingServer.global_shader_parameter_set("sun_col", Vector3(1.6, 1.5, 1.4))
	var a := OS.get_cmdline_user_args(); var cam := Camera3D.new(); add_child(cam); cam.fov = 28; var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color(0.16, 0.17, 0.19); e.environment.tonemap_mode = Environment.TONE_MAPPER_ACES; e.environment.tonemap_exposure = 1.5; add_child(e)
	var n := a.size() - 1; var rows := int(ceil(n / 2.0))
	for i in n:
		var m: Node3D = (load("res://assets/models/%s.glb" % a[i + 1]) as PackedScene).instantiate(); add_child(m); GameAssets.dress(m); var big := m.find_child("magbig", true, false) as Node3D; if big: big.visible = false
		var bb := AABB(); for q in m.find_children("*", "MeshInstance3D", true, false): if q.visible: bb = bb.merge(q.get_aabb()) if bb.size != Vector3.ZERO else q.get_aabb()
		var s := 0.80 / maxf(bb.size.z, maxf(bb.size.y * 1.6, bb.size.x)); m.scale = Vector3.ONE * s; m.rotation = Vector3(0.0, 0.42, 0.22); m.position = Vector3(1.0, (rows * 0.5 - 0.5 - i / 2) * 0.52, 0.5 - (i % 2) * 1.0) - m.basis * bb.get_center(); GameAssets.set_probe(m, Vector3(0.30, 0.32, 0.36), 1.0)
	cam.position = Vector3(4.6, 0.12, 0.0); cam.look_at(Vector3(0, 0, 0)); cam.fov = 14.0 * rows * 0.62
	for i in 8: await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(a[0]); get_tree().quit()
