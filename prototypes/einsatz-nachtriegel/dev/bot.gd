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
			"supp": Loadout.kit.muzzle = "supp" if c[1] else "none"; Loadout.kit.p_muzzle = Loadout.kit.muzzle
			"kit": Loadout.adopt(c[1])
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
			"tac": var e := g.enemies[int(c[1])]; e.st = Enemy.S.FIGHT; e.tac = c[2]; e.tac_t = 99.0; e.process_mode = Node.PROCESS_MODE_INHERIT; e.last_seen = g.player.position; e.react = 99.0; e.shots_left = 3; e.lost_t = 0.0
			"killh": g._kill_hostage(g.hostages[int(c[1])], "Du hast eine Geisel getroffen.")
			"kill": g.enemies[int(c[1])].damage(9.0, "head", Vector3(0, 0, -1))
			"clear": g.team.clear_room(g.doors[int(c[1])])
			"team": Loadout.kit.team = str(c[1])
			"notice": g.enemies[int(c[1])]._notice()
			"foes": Game.foes = c[1]
			"duel": await _duel(g, c[1], c[2], c[3], c[4])
			"siege": await _siege(g, c[1])
			"mates": for q in g.team.mates: print("MATE ", q.position, " goal ", q.goal, " path ", q._path, " i ", q._pi, " sp ", q.speed, " thr ", q.thr, " walk ", g.walkable(q.position), " pose ", q.pose, " say ", g.find_path(q.position, q.goal))
			"lineup": # dev only: one of each look, seen up close
				var ks := ["guard", "jacket", "striped", "sweater", "shooter", "woman", "heavy"]; var guns := ["pistol", "mp", "shotgun", "pistol45", "ak", "pistol", "ak"]; g.player.torch_on = true; var f := g.player.aim_dir(); var rt := f.cross(Vector3.UP)
				for i in 7: var e := Enemy.new(); g.add_child(e); g.enemies.append(e); e.init_enemy({"kind": "guard", "body": ks[i], "weapon": guns[i], "pos": [0, 0, 0]}); e.position = g.player.position + f * 2.7 + rt * (i - 3) * 0.72; e.rotation.y = g.player.yaw + PI + (0.35 if i % 2 else -0.2); e.set_light(Vector3.ONE * 0.12); for q in 30: e.apply(0.05)
				for e in g.enemies: e.set_physics_process(false)
			"watch": var d := g.doors[int(c[1])]; g.team.clear_room(d); await get_tree().create_timer(2.5).timeout
			"tasetest":
				var e := g.enemies[0]; var p := g.player; p.act("taser"); e.position = g.free_pos(p.position + p.aim_dir() * 4.0); e.rotation.y = p.yaw + PI; e.set_light(Vector3.ONE * 0.15); await get_tree().create_timer(0.8).timeout
				for i in 20: var v: Vector3 = e.bone("chest") - p.head(); p.yaw = atan2(-v.x, -v.z); p.pitch = atan2(v.y, Vector2(v.x, v.z).length()); p.fire_held = i > 15; await get_tree().physics_frame
				p.fire_held = false; print("TASED cam=%s rec=%s pitch=%.2f chest=%s stun=%.1f st=%s armor=%d" % [p.cam.global_rotation, p._rec, p.pitch, e.bone("chest"), e.stun, Enemy.S.keys()[e.st], e.armor]); await get_tree().create_timer(0.15).timeout
			"order": print("ORDER ", g.team.order, " ", g.team.phase, " btn ", g.hud.btn.keys())
			"norender": get_viewport().disable_3d = true # dev only: input checks without the slow software renderer
			"crew": await _teamrun(g)
			"auto": await _auto(g, c[1])
	get_tree().quit()
func _t(i: int, p: Vector2, d: bool) -> void: var e := InputEventScreenTouch.new(); e.index = i; e.position = p; e.pressed = d; Input.parse_input_event(e)
# the officer only gives orders: the team clears room after room
func _teamrun(g: Game) -> void:
	var p := g.player; var seen := {g.room_at(p.position): true}; p.hp = 9999.0
	for k in 12:
		var d: Door = null; var bd := 99.0
		for q in g.doors: if (seen.has(q.a) != seen.has(q.b)) and q.mid.distance_to(p.position) < bd: bd = q.mid.distance_to(p.position); d = q
		if d == null or g.over: break
		var side: String = d.a if seen.has(d.a) else d.b; var s := g.team._side_of(d, side)
		p.position = g.free_pos(d.mid + d.normal * s * 1.6 + Vector3(-d.normal.z, 0, d.normal.x) * 1.0); p.yaw = atan2(-(d.mid.x - p.position.x), -(d.mid.z - p.position.z)); await get_tree().create_timer(1.2).timeout
		var t := g.time; g.team.clear_room(d); var tr := ""; var ph := ""
		while g.team.phase != "" and not g.over:
			if g.team.phase != ph: ph = g.team.phase; tr += " %s@%.1f" % [ph, g.time - t]
			await get_tree().physics_frame
		seen[d.other(side)] = true; print("ROOM %s %.1fs%s alarm=%s far=%.1f" % [d.other(side), g.time - t, tr, g.alarm_on, g.team.alive().map(func(m): return m.position.distance_to(g.team._spots.get(m, m.position))).max() if not g.team.alive().is_empty() else -1.0])
	print("CREW %s en=%s hostages=%s" % [g.team.mates.map(func(q): return [q.call_name, q.hp, q.armor, q.darts]), g.enemies.map(func(q): return "%s:%s" % [q.info.kind, Enemy.S.keys()[q.st]]), g.hostages.map(func(h): return h.dead)])

# plays the whole mission through the player's own verbs: walk, open, aim, shoot, shout, cuff, secure
func _auto(g: Game, limit: float) -> void:
	var lag := 0.0; var ahead := 0.0; var frames := 0.0
	var dbg = null; var p := g.player; g.hold_input = true; var path := PackedVector3Array(); var pi_ := 0; var re := 0.0; var t0 := g.time; var opened := 0
	var mp := p.position; var mt := g.time; var side := Vector2.ZERO; var side_t := 0.0 # caught on a corner: step aside
	var lp := -9.0; var lp0 := -9.0; var foe_: Enemy = null
	while not g.over and g.time - t0 < limit:
		if g.time - lp > 6.0: lp = g.time; if g.time > 80.0 and foe_: print("STUCK %s tac=%s sees=%s react=%.2f shots=%d lost=%.1f pose=%s vip=%s bangs=%d ads=%s stun=%.1f courage=%.2f tac_t=%.1f ang=%.3f cover=%s pos=%s hp=%.2f" % [foe_.info, foe_.tac, foe_.sees, foe_.react, foe_.shots_left, foe_.lost_t, foe_.pose, foe_.vip, p.bangs, p.ads, foe_.stun, foe_.courage, foe_.tac_t, p.aim_dir().angle_to(foe_.bone("chest") - p.cam.global_position), foe_.cover, foe_.position, foe_.hp])
		if g.time - lp0 > 6.0: lp0 = g.time; print("  t=%.0f pos=%s use=%s ut=%.2f door=%s foe=%s path=%d/%d mv=%s vel=%s hp=%.0f/%d en=%s" % [g.time, p.position, g.use.get("k", "-"), g.use_t, g.door_use.id if g.door_use else "-", str(dbg), pi_, path.size(), p.move_in, p.velocity, p.hp, p.armor, g.enemies.map(func(e): return str(e.st) + ("s" if e.stun > 0 else ""))])
		await get_tree().physics_frame; re -= 1.0 / 60.0; frames += 1.0
		for q in g.team.alive(): lag = maxf(lag, q.position.distance_to(p.position)); if (q.position - p.position).length() < 3.0 and p.aim_dir().angle_to(q.position + Vector3(0, 1.4, 0) - p.head()) < 0.15: ahead += 1.0 / 60.0
		var foe: Enemy = null; var fd := 99.0
		for e in g.enemies: if e.active() and (e.st == Enemy.S.FIGHT or e.position.distance_to(p.position) < 8.0) and g.clear(p.head(), e.eye()) and e.position.distance_to(p.position) < fd: foe = e; fd = e.position.distance_to(p.position)
		foe_ = foe; p.fire_held = false; dbg = [g.enemies.find(foe), fd] if foe else null
		if foe and foe.st != Enemy.S.GIVEUP:
			var v: Vector3 = (foe.bone("chest") if g.clear(p.cam.global_position, foe.bone("chest")) else foe.eye()) - p.cam.global_position; p.yaw = lerp_angle(p.yaw, atan2(-v.x, -v.z), 0.12); p.pitch = lerpf(p.pitch, atan2(v.y, Vector2(v.x, v.z).length()), 0.12); p.ads = true; p.move_in = Vector2.ZERO
			if g.shout_cd <= 0 and fd < 8.0 and foe.st != Enemy.S.FIGHT: p.act("shout")
			if foe.vip and fd < 6 and p.bangs > 0 and foe.stun <= 0: p.act("bang"); await get_tree().create_timer(1.6).timeout
			if foe.vip and foe.st == Enemy.S.FIGHT: g.use_held = true; p.move_in = Vector2(0, -1) if fd > 1.2 else Vector2.ZERO
			if not foe.vip and foe.st == Enemy.S.FIGHT and foe.stun <= 0 and foe.courage > -1 and p.aim_dir().angle_to(v) < 0.03: p.fire_held = int(g.time * 6) % 2 == 0
			continue
		p.ads = false
		var tg := Vector3.INF; var bd := 999.0
		for e in g.enemies: if e.st == Enemy.S.GIVEUP and e.position.distance_to(p.position) < bd: tg = e.position; bd = e.position.distance_to(p.position)
		if tg == Vector3.INF:
			var c := []
			for x in g.hostages: if not x.safe and not x.dead: c.append(x.node.position)
			for o in g.objs: if o.st == "open": c.append(Vector3(o.pos.x, 0, o.pos.z))
			for e in g.enemies: if not e.done() and (g.mission.goals.has("clear") or e.vip): c.append(e.position)
			for q in g.unreported(): c.append(q.pos)
			for q in c: if q.distance_to(p.position) < bd: bd = q.distance_to(p.position); tg = q
		if tg == Vector3.INF: p.move_in = Vector2.ZERO; continue
		if not g.use.is_empty(): g.use_held = true; p.move_in = Vector2.ZERO; continue
		g.use_held = false
		if re <= 0.0: re = 0.7; path = g.find_path(p.position, tg); pi_ = 0
		while pi_ < path.size() and Vector2(path[pi_].x - p.position.x, path[pi_].z - p.position.z).length() < 0.2: pi_ += 1
		var to := path[pi_] if pi_ < path.size() else tg
		var w := to - p.position; p.yaw = lerp_angle(p.yaw, atan2(-w.x, -w.z), 0.15); p.pitch = lerpf(p.pitch, -0.1, 0.1)
		if g.door_use and not g.door_use.is_open() and absf(angle_difference(p.yaw, atan2(-w.x, -w.z))) < 0.4: g.door_action("open"); opened += 1
		p.move_in = Vector2(0, -1.0 if w.length() > 0.8 else -0.5) if pi_ < path.size() and absf(angle_difference(p.yaw, atan2(-w.x, -w.z))) < 0.5 else Vector2.ZERO
		if p.position.distance_to(mp) > 0.5: mp = p.position; mt = g.time
		elif g.time - mt > 3.0: mt = g.time; side = Vector2.from_angle(randf() * TAU); side_t = 0.7
		if side_t > 0.0: side_t -= 1.0 / 60.0; p.move_in = side
	print("TEAM %s ff=%d lag=%.1f ahead=%.2f kinds=%s" % [g.team.mates.map(func(q): return [q.call_name, q.hp, q.armor, q.darts]), g.friendly, lag, ahead, g.enemies.map(func(q): return "%s/%s:%s:%s" % [q.info.kind, q.kind, q.info.weapon, Enemy.S.keys()[q.st]])])
	print("TOLD %d open %d" % [g._told.size(), g.unreported().size()]); print("AUTO over=%s time=%.0f doors=%d hp=%.0f armor=%d alarm=%s goals=%s en=%s pos=%s" % [g.over, g.time - t0, opened, p.hp, p.armor, g.alarm_on, g.goal_list(), g.enemies.map(func(e): return Enemy.S.keys()[e.st]), p.position])

## stand still after a loud shot: how many come running?
func _siege(g: Game, secs: float) -> void:
	g.noise(g.player.position, 26.0, true); var t0 := g.time; var near := 0; var d0 := g.enemies.map(func(e): return e.position.distance_to(g.player.position)); g.player.hp = 9999.0
	while g.time - t0 < secs:
		for i in 60: await get_tree().physics_frame
		near = maxi(near, g.enemies.filter(func(e): return e.active() and e.position.distance_to(g.player.position) < 4.0).size())
	print("SIEGE max_near=%d closer_by_3m=%d of %d  %s" % [near, range(g.enemies.size()).filter(func(i): return d0[i] - g.enemies[i].position.distance_to(g.player.position) > 3.0).size(), g.enemies.size(), g.enemies.map(func(e): return "%s/%s/%s%s" % [Enemy.S.keys()[e.st], e.tac, e.pose, "" if e.cover == Vector3.INF else "*"])])

## face one suspect: aim (and shout) or only look, and see what comes of it
func _duel(g: Game, i: int, dist: float, aim: bool, call_: bool) -> void:
	var e := g.enemies[i]; var p := g.player; g.hold_input = true; p.hp = 9999.0
	for o in g.enemies: if o != e: o.process_mode = Node.PROCESS_MODE_DISABLED; o.position = Vector3(-50, 0, -50)
	var at := Vector3.INF
	for k in 16: var q := e.position + Vector3(sin(k * TAU / 16), 0, cos(k * TAU / 16)) * dist; if at == Vector3.INF and g.walkable(q) and g.clear(q + Vector3(0, 1.6, 0), e.eye()): at = q
	if at == Vector3.INF: print("DUEL no room"); return
	p.position = at; e._notice(); var t0 := g.time; var first := "-"; var sh := -1.0; var tacs := {}
	while g.time - t0 < 25.0 and e.st != Enemy.S.GIVEUP:
		await get_tree().physics_frame; var v := e.bone("chest") - p.head(); p.yaw = atan2(-v.x, -v.z) + (0.0 if aim else 1.2); p.pitch = atan2(v.y, Vector2(v.x, v.z).length()); p.ads = aim
		if call_ and g.shout_cd <= 0.0: p.act("shout")
		if e.st == Enemy.S.FIGHT: tacs[e.tac] = true
		if e.fire_t > 0.0 and sh < 0.0: sh = g.time - t0
	print("DUEL %s aim=%s shout=%s end=%s t=%.1f shot_at=%.1f tacs=%s" % [e.info.kind, aim, call_, Enemy.S.keys()[e.st], g.time - t0, sh, tacs.keys()])
