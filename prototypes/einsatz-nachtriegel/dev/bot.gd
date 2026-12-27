# PROTOTYPE - NOT FOR PRODUCTION
extends Node
# dev only: scripted checks. --bot=<file.json> : list of [cmd, args...]
var job := ""
func _ready() -> void:
	var L: Array = JSON.parse_string(FileAccess.get_file_as_string(job)); var m = get_parent()
	for c in L:
		var g: Game = m.game
		match c[0]:
			"wait": await get_tree().create_timer(c[1]).timeout
			"shot":
				for i in 2: await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png(c[1])
			"call": m.call(c[1])
			"mission": m.mission = m.missions[c[1]]
			"random": m.mission = Missions.random(c[1], c[2])
			"supp": Game.supp = c[1]
			"play": m.play(); while m.game == null or m.page != null: await get_tree().process_frame
			"tp": g.player.position = Vector3(c[1], 0.02, c[2]); g.player.yaw = deg_to_rad(c[3]); g.player.pitch = deg_to_rad(c[4])
			"act": g.player.act(c[1])
			"door": for d in g.doors: if d.id == c[1]: d.set_open(c[2], c[3])
			"freeze": for e in g.enemies: e.set_physics_process(false)
			"set": g.player.set(c[1], c[2])
			"peek": g.set_peek(c[1])
			"use": g.use_held = c[1]
			"touch": _t(c[1], Vector2(c[2], c[3]), c[4])
			"drag": var e := InputEventScreenDrag.new(); e.index = c[1]; e.position = Vector2(c[2], c[3]); e.relative = Vector2(c[4], c[5]); Input.parse_input_event(e)
			"fight": g.enemies[int(c[1])]._enter_fight(0.2, g.player.position)
			"giveup": g.enemies[int(c[1])].give_up()
			"print": print("VP ", get_viewport().get_visible_rect().size, " win ", get_window().size, " pos ", g.player.position, " d0 ", g.doors[0].target); print("STATE t=%.1f room=%s hp=%s armor=%d alarm=%s use=%s door=%s en=%s goals=%s fps=%d" % [g.time, g.room_at(g.player.position), g.player.hp, g.player.armor, g.alarm_on, g.use.get("k", "-"), g.door_use.id if g.door_use else "-", str(g.enemies.map(func(e): return Enemy.S.keys()[e.st])), str(g.goal_list()), Engine.get_frames_per_second()])
			"pstat": print("P gun=%s ads=%s reload=%.1f bangs=%d yaw=%.2f fire=%s flash=%.2f" % [g.player.guns, g.player.ads, g.player.reload_t, g.player.bangs, g.player.yaw, g.player.fire_held, g.player.flash])
			"auto": await _auto(g, c[1])
	get_tree().quit()
func _t(i: int, p: Vector2, d: bool) -> void: var e := InputEventScreenTouch.new(); e.index = i; e.position = p; e.pressed = d; Input.parse_input_event(e)
# plays the whole mission through the player's own verbs: walk, open, aim, shoot, shout, cuff, secure
func _auto(g: Game, limit: float) -> void:
	var dbg = null; var p := g.player; g.hold_input = true; var path := PackedVector3Array(); var pi_ := 0; var re := 0.0; var t0 := g.time; var opened := 0
	var lp := -9.0
	while not g.over and g.time - t0 < limit:
		if g.time - lp > 6.0: lp = g.time; print("  t=%.0f pos=%s use=%s ut=%.2f door=%s foe=%s path=%d/%d mv=%s vel=%s hp=%.0f/%d en=%s" % [g.time, p.position, g.use.get("k", "-"), g.use_t, g.door_use.id if g.door_use else "-", str(dbg), pi_, path.size(), p.move_in, p.velocity, p.hp, p.armor, g.enemies.map(func(e): return str(e.st) + ("s" if e.stun > 0 else ""))])
		await get_tree().physics_frame; re -= 1.0 / 60.0
		var foe: Enemy = null; var fd := 99.0
		for e in g.enemies: if e.active() and (e.st == Enemy.S.FIGHT or e.position.distance_to(p.position) < 8.0) and g.clear(p.head(), e.eye()) and e.position.distance_to(p.position) < fd: foe = e; fd = e.position.distance_to(p.position)
		p.fire_held = false; dbg = [g.enemies.find(foe), fd] if foe else null
		if foe and foe.st != Enemy.S.GIVEUP:
			var v: Vector3 = foe.bone("chest") - p.cam.global_position; p.yaw = lerp_angle(p.yaw, atan2(-v.x, -v.z), 0.12); p.pitch = lerpf(p.pitch, atan2(v.y, Vector2(v.x, v.z).length()), 0.12); p.ads = true; p.move_in = Vector2.ZERO
			if g.shout_cd <= 0 and fd < 8.0 and (foe.st != Enemy.S.FIGHT or foe.courage < 0): p.act("shout")
			if foe.vip and fd < 6 and p.bangs > 0 and foe.stun <= 0: p.act("bang"); await get_tree().create_timer(1.6).timeout
			if foe.vip and foe.st == Enemy.S.FIGHT: g.use_held = true; p.move_in = Vector2(0, -1) if fd > 1.2 else Vector2.ZERO
			if not foe.vip and foe.st == Enemy.S.FIGHT and foe.stun <= 0 and foe.courage > -1 and p.aim_dir().angle_to(v) < 0.03: p.fire_held = int(g.time * 6) % 2 == 0
			continue
		p.ads = false
		var tg := Vector3.INF; var bd := 999.0
		for e in g.enemies: if e.st == Enemy.S.GIVEUP and e.position.distance_to(p.position) < 6.0: tg = e.position; bd = 0
		if tg == Vector3.INF:
			var c := []
			for x in g.hostages: if not x.safe: c.append(x.node.position)
			for o in g.objs: if o.st == "open": c.append(Vector3(o.pos.x, 0, o.pos.z))
			for e in g.enemies: if not e.done() and (g.mission.goals.has("clear") or e.vip): c.append(e.position)
			for q in c: if q.distance_to(p.position) < bd: bd = q.distance_to(p.position); tg = q
		if tg == Vector3.INF: p.move_in = Vector2.ZERO; continue
		if not g.use.is_empty(): g.use_held = true; p.move_in = Vector2.ZERO; continue
		g.use_held = false
		if re <= 0.0: re = 0.7; path = g.find_path(p.position, tg); pi_ = 0
		while pi_ < path.size() and Vector2(path[pi_].x - p.position.x, path[pi_].z - p.position.z).length() < 0.2: pi_ += 1
		var to := path[pi_] if pi_ < path.size() else tg
		var w := to - p.position; p.yaw = lerp_angle(p.yaw, atan2(-w.x, -w.z), 0.15); p.pitch = lerpf(p.pitch, -0.1, 0.1)
		if g.door_use and not g.door_use.is_open() and absf(angle_difference(p.yaw, atan2(-w.x, -w.z))) < 0.4: g.door_action("open"); opened += 1
		p.move_in = Vector2(0, -1) if pi_ < path.size() and absf(angle_difference(p.yaw, atan2(-w.x, -w.z))) < 0.5 else Vector2.ZERO
	print("AUTO over=%s time=%.0f doors=%d hp=%.0f armor=%d alarm=%s goals=%s en=%s pos=%s" % [g.over, g.time - t0, opened, p.hp, p.armor, g.alarm_on, g.goal_list(), g.enemies.map(func(e): return Enemy.S.keys()[e.st]), p.position])
