# PROTOTYPE - NOT FOR PRODUCTION
extends Node3D
# dev viewer: godot -- shots.json ; [[x,y,z,yaw,pitch,fov,name],...], optional people line-up
func env() -> WorldEnvironment:
	return GameAssets.make_env()
func _ready() -> void:
	GameAssets.load_level(); add_child(GameAssets.make_env()); add_child(GameAssets.build_villa())
	var job: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	var cam := Camera3D.new(); cam.near = 0.03; add_child(cam); cam.current = true
	if job.get("flash", true):
		var s := GameAssets.make_torch(); cam.add_child(s)
	var ps := []
	for p in job.get("people", []):
		var q := Person.new(); add_child(q); q.setup(p[0], p[5]); q.position = Vector3(p[1], 0, p[2]); q.rotation.y = deg_to_rad(p[3]); q.pose = p[4]; q.speed = p[6] if p.size() > 6 else 0.0
		q.set_light(GameAssets.light_at(q.position + Vector3.UP)); ps.append(q)
	for m in job.get("models", []):
		var n: Node3D = load("res://assets/models/%s.glb" % m[0]).instantiate(); add_child(n); GameAssets.dress(n); n.position = Vector3(m[1], m[2], m[3]); n.rotation.y = deg_to_rad(m[4]); GameAssets.set_probe(n, GameAssets.light_at(n.position))
	for i in 40:
		for q in ps: q.apply(0.05)
		if i % 20 == 0: await get_tree().process_frame
	for s in job.shots:
		cam.position = Vector3(s[0], s[1], s[2]); cam.rotation = Vector3(deg_to_rad(s[4]), deg_to_rad(s[3]), 0); cam.fov = s[5]
		for i in 3: await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(s[6])
	get_tree().quit()
