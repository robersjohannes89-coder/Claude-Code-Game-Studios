# PROTOTYPE - NOT FOR PRODUCTION
extends Node
# dev only: scripted checks. --bot=<file.json> : list of [cmd, args...]
var job := ""
func _ready() -> void:
	var L: Array = JSON.parse_string(FileAccess.get_file_as_string(job)); var m = get_parent()
	for c in L:
		var g: Game = m.game
		match c[0]:
			"wait": # draws only the last frames; needs --fixed-fps
				var quick := "--fast" in OS.get_cmdline_user_args(); var fr := int(float(c[1]) * 60.0)
				if quick: RenderingServer.render_loop_enabled = false
				for i in fr: await get_tree().process_frame; if quick and i == fr - 7: RenderingServer.render_loop_enabled = true
				RenderingServer.render_loop_enabled = true
			"shot":
				for i in 2: await RenderingServer.frame_post_draw
				print("DRAW %s calls=%d prims=%d" % [String(c[1]).get_file(), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)])
				get_viewport().get_texture().get_image().save_png(c[1])
			"call": m.call(c[1])
			"strip": await _strip(g, c)
			"left": g.player.gun().n = int(c[1]); g.player._rigs[g.player.cur].left = int(c[1]); g.player._rigs[g.player.cur]._shot = 9.0; g.player._rigs[g.player.cur].bolt = g.player._rigs[g.player.cur]._rest()
			"nohud": g.hud.visible = false
			"time": Game.daytime = int(c[1]) # 0 as planned, 1 night, 2 evening sun
			"mission": m.mission = m.missions[c[1]]
			"sniper": m.mission = Missions.snipers()[c[1]]
			"rsniper": m.mission = Missions.random_sniper(c[1], c[2])
			"at": var q := Vector3(c[1], c[3], c[2]) if c.size() > 3 else Game.on_ground(Vector3(c[1], 0, c[2])) + Vector3(0, 1.2, 0); var v: Vector3 = q - (g.player.position + Vector3(0, g.player._eye, 0)); g.player.yaw = atan2(-v.x, -v.z); g.player.pitch = atan2(v.y, Vector2(v.x, v.z).length())
			"atmark": var v: Vector3 = g.snipe.mark.bone("chest") - (g.player.position + Vector3(0, g.player._eye, 0)); g.player.yaw = atan2(-v.x, -v.z); g.player.pitch = atan2(v.y, Vector2(v.x, v.z).length())
			"sightlines": _lines(g)
			"map": _map(g)
			"ball": await _ball(g)
			"post": var p := g.player; g.hold_input = true; p.position = g.snipe.spot; p._pp = p.position; p._pc = p.position; p.prone = true; p.crouched = true; p.ads = c.size() > 1; if c.size() > 1: p.set_zoom(c[1])
			"aim": var q: Vector3 = g.snipe.mark.bone("chest") if c.size() == 1 else Vector3(c[1], GameAssets.land(Vector3(c[1], 0, c[2])) + float(c[3]), c[2]); var v: Vector3 = q - g.player.cam.global_position; g.player.yaw = atan2(-v.x, -v.z); g.player.pitch = atan2(v.y, Vector2(v.x, v.z).length())
			"measure": g.player.measure()
			"dial": g.player.set_elev(c[1])
			"fire": g.player.fire_held = bool(c[1])
			"flights": for f in g.flights: print("FLIGHT done=%s at=%s from=%.0f m t=%.2f elev=%.1f say=%s" % [f.done, f.at, f.o.distance_to(f.b.p), f.b.t, g.player.elev, f.get("say", "")])
			"said": print("SAID ", g.hud.subs)
			"offshot": var p := g.player; var u: Vector3 = g.snipe.mark.bone("chest") - p.cam.global_position; var v := _lay(g, g.snipe.mark.bone("chest") + u.cross(Vector3.UP).normalized() * float(c[1]) + Vector3.UP * float(c[2])); p.yaw = atan2(-v.x, -v.z); p.pitch = atan2(v.y, Vector2(v.x, v.z).length()); var f := g.launch(p.cam.global_position, v, p.W.rifle, p.elev); await get_tree().create_timer(1.6).timeout; print("OFF %s,%s say=[%s] hit=%s impact=%s near=%s d_en=%.1f alarm=%s en=%s" % [c[1], c[2], f.get("say", ""), f.hit != null, f.at, g.snipe.near, g.enemies.map(func(e): return e.position.distance_to(f.at)).min(), g.alarm_on, str(g.enemies.map(func(e): return Enemy.S.keys()[e.st]))])
			"muzzle": Loadout.kit.s_muzzle = c[1]
			"nearmiss": g.snipe.missed(g.snipe.mark.position + Vector3(2, 0, 0)); await get_tree().create_timer(c[1]).timeout; print("NEAR n=%d alarm=%s en=%s" % [g.snipe.near, g.alarm_on, str(g.enemies.map(func(e): return Enemy.S.keys()[e.st]))])
			"calc": Sniper.computer = bool(c[1])
			"optic": Loadout.kit.s_optic = c[1]
			"rifle": Loadout.kit.s_rifle = c[1]
			"lamp": var e: Enemy = g.enemies.filter(func(x): return x.lamp != null)[0]; e.set_physics_process(false); e.position = Game.on_ground(Vector3(c[1], 0, c[2])); e.rotation.y = deg_to_rad(c[3]); e.set_light(GameAssets.light_at(e.position + Vector3(0, 0.9, 0)) * 1.15)
			"sn": var n := g.snipe; print("SN prone=%s crouch=%s ads=%.1f hold=%s breath=%.2f n=%d drift=%s killed=%s seen=%s leaving=%s over=%s dep=%.0f goals=%s" % [g.player.prone, g.player.crouched, g.player.ads_k, g.player.hold_b, g.player.breath, g.player.gun().n, g.player.drift, n.killed, n.seen, n.leaving, g.over, n.depart, g.goal_list().map(func(q): return q[2])])
			"orders": await _orders(g, c[1])
			"menu": m.call(c[1])
			"run": g.hold_input = true; g.player.move_in = Vector2(0, -1); g.player.run_key = true
			"look": m.mission = Missions._frame(Missions._sj().missions[0].duplicate(true).merged({"body": c[1], "kind": "Test"}, true), Missions._sj()); m.briefing()
			"cmd": g.props.call(c[1], Vector3(c[2], c[3], c[4]))
			"lampout": for i in g.props.lamp_on.size(): if g.props.lamp_on[i] and Vector2(GameAssets.level.lamps[i].a[0] - c[1], GameAssets.level.lamps[i].a[2] - c[2]).length() < c[3]: var a: Array = GameAssets.level.lamps[i].a; g.props.break_lamp(i, Vector3(a[0], a[1], a[2]))
			"spawn": var e := Enemy.new(); g.add_child(e); g.enemies.append(e); e.init_enemy({"kind": c[1], "weapon": c[2], "pos": [c[3], c[4], c[5]]}); e.set_light(GameAssets.light_at(e.position + Vector3(0, 0.9, 0)) * 1.15)
			"alone":
				for e in g.enemies: e.queue_free()
				g.enemies.clear()
			"tally": print("KINDS ", g.mission.map, " ", g.enemies.map(func(e): return "%s:%s:%s" % [e.info.kind, Enemy.S.keys()[e.st], e.tac if e.st == Enemy.S.FIGHT else "-"]), " guns ", g.props.guns.size(), " loose ", g.props.loose().size(), " choke ", snappedf(g.player.choke, 0.01), " mask ", g.player.masked, " nv ", g.player.nv, " lamps ", g.props.lamp_on.count(true), "/", g.props.lamp_on.size())
			"ai": await _ai(m, c[1])
			"warstub": GameAssets.dir = c[1] + "/"; War.file = c[1] + "/front_data.json"
			"gunsweep": await _gunsweep(g)
			"taketest": await _taketest(g)
			"tab2": m._second = bool(c[1]); m._slot = "war"; m.armory(m.title)
			"lay": g.props.lay(c[1], Game.on_ground(g.player.position + Vector3(0, 0, -float(c[2])).rotated(Vector3.UP, g.player.yaw)))
			"short": g.player.guns.smg.mags = 2; g.player._told_ammo = 9
			"held": print("HELD ", g.player.cur, " ", g.player.held, " ", g.player.guns)
			"war": m.mission = Missions.wars()[c[1]] if int(c[1]) >= 0 else Missions.random_war(1); var t0 := Time.get_ticks_msec(); await m.play(); await get_tree().physics_frame; print("WAR up in %d ms, foes %d" % [Time.get_ticks_msec() - t0, m.game.enemies.size()])
			"wmen": # the platoon in front of him: one wounded, the medic at work, the rest firing
				for e in g.enemies: e.process_mode = Node.PROCESS_MODE_DISABLED
				var M: Array = g.war.men.men; var po := g.player.position; var bs := Basis(Vector3.UP, g.player.yaw); var sp := [Vector3(-1.2, 0, -4.6), Vector3(-0.2, 0, -4.2), Vector3(2.0, 0, -7.0), Vector3(3.6, 0, -9.0), Vector3(-3.4, 0, -8.0)]; var who := [M[0], g.war.men.medics()[0], M[1], M[2], M[3]]
				for i in 5: who[i].position = Game.on_ground(po + bs * sp[i]); who[i].spot = who[i].position; who[i]._way = PackedVector3Array()
				who[0]._fall(); who[0].bleed = 70.0; who[0].pose = "hurt"; who[1].patient = who[0]
				g.team.supp_at = Game.on_ground(po + bs * Vector3(0, 0, -45)); g.team.supp_t = 14.0; g.alarm_on = true
			"tmenu": g.hud.toggle_menu()
			"wdown": g.player.hp = 1.0; g.player.armor = 0; g.player._hit_hard("Test")
			"wput": _put(g, Vector3(c[1], 0, c[2])); g.player.yaw = deg_to_rad(c[3]); g.player.pitch = deg_to_rad(c[4]); g.hold_input = true; g.player.hp = 1e6; g.grace = c[5] if c.size() > 5 else 999.0
			"wface": # stand in front of the first enemy of a kind or a role (or of a comrade) and look at him
				var who: Node3D = null; for x in (g.team.mates if c[1] == "kamerad" else g.enemies): if who == null and (c[1] == "kamerad" or x.role == c[1] or x.kind == c[1]): who = x
				if who: who.process_mode = Node.PROCESS_MODE_DISABLED; who.visible = true; var f := Vector3(sin(who.rotation.y), 0, cos(who.rotation.y)) * -1.0; _put(g, Game.on_ground(who.position + f * c[2])); g.player.yaw = atan2(f.x, f.z); g.player.pitch = deg_to_rad(c[3]); g.hold_input = true; g.player.hp = 1e6; g.grace = 999.0
				else: print("WFACE nobody ", c[1])
			"btns": # touch every button of the war by its place on the glass and say what it did
				for k in c[1]:
					if not g.hud.btn.has(k): print("P BTN %s missing" % k); continue
					var a := [g.player.cur, g.player.frags, g.player.smokes, g.player.prone, g.player.crouched, g.art.kind, g.art.used, g.props.clouds.size() if "clouds" in g.props else 0]; var at: Vector2 = g.hud.btn[k].c if g.hud.btn[k].has("c") else g.hud.btn[k].rect.get_center() if g.hud.btn[k].has("rect") else Vector2.ZERO
					_t(5, at, true); for i in 8: await get_tree().physics_frame
					_t(5, at, false); for i in 70: await get_tree().physics_frame
					print("P BTN %s %s -> %s" % [k, a, [g.player.cur, g.player.frags, g.player.smokes, g.player.prone, g.player.crouched, g.art.kind, g.art.used]])
			"wact": g.player.act(c[1])
			"blast": g.war.blast(Game.on_ground(Vector3(c[1], 0, c[2])), c[3], true)
			"wsmoke": g.props.smoke(Game.on_ground(Vector3(c[1], 0, c[2])), 7.0, 42.0)
			"supp": g.player.supp = c[1]
			"warrun": await _warrun(g, float(c[1]), c.size() > 2 and int(c[2]) == 1, c.size() > 2 and int(c[2]) == 2)
			"wart": await _wart(g, c[1])
			"beh": await _beh(g, c[1], c[2], c[3])
			"dep": g.snipe.depart = c[1]
			"killkind": for e in g.enemies: if e.info.has(c[1]): e.damage(9.0, "head", Vector3(0, 0, -1)); break
			"snipe": await _snipe(g, c[1], c[2] if c.size() > 2 else "sneak")
			"random": m.mission = Missions.random(c[1], c[2])
			"op": m.mission = m.missions.filter(func(q): return q.id == c[1])[0]
			"front": # in front of a thing of this kind, a locked door or a hostage
				var at := Vector3.ZERO; var n := Vector3.ZERO; g.hold_input = true
				if c[1] == "door": var d: Door = g.doors.filter(func(x): return x.lock != "")[int(c[2])]; at = d.mid + Vector3(0, 1.1, 0); n = Vector3(sin(d.base), 0, cos(d.base)); n *= -1.0 if g.find_path(g.player.position, d.mid + n * 1.2, true).is_empty() else 1.0
				elif c[1] == "host": var x: Dictionary = g.hostages[int(c[2])]; at = x.node.position + Vector3(0, 0.9, 0); n = -x.node.basis.z
				else: var o: Dictionary = g.objs.filter(func(q): return q.type == c[1])[int(c[2])]; at = g.op.touch(o); n = o.node.basis.z
				var q := g.free_pos(at * Vector3(1, 0, 1) + n * float(c[3])); g.player.position = q + Vector3(0, 0.01, 0); g.player._pp = g.player.position; g.player._pc = g.player.position; var v: Vector3 = at - (q + Vector3(0, g.player._eye, 0)); g.player.yaw = atan2(-v.x, -v.z); g.player.pitch = atan2(v.y, Vector2(v.x, v.z).length())
			"calm": for e in g.enemies: e.set_physics_process(false)
			"power": g.op.light(true)
			"give": g.op.give(c[1])
			"act": g.door_action(c[1])
			"debrief": g.finish(true, "")
			"randop": m.mission = Missions.random_op(c[1], c[2]); print("STAGES %s %s" % [m.mission.map, m.mission.stages.map(func(q): return q.title)])
			"supp": Loadout.kit.muzzle = "supp" if c[1] else "none"; Loadout.kit.p_muzzle = Loadout.kit.muzzle
			"kit": Loadout.adopt(c[1])
			"city": m.mission = Missions.city(c[1], {"stage": 1, "done": c[2] if c.size() > 2 else []}, 7)
			"van": for i in g.city.jobs.size(): if i < c[1]: g.city.jobs[i].st = "done" # dev only: as if done
			"twist": g.twist.cut = c[1]; g.twist.late = c[2]
			"safe": # how safe are the starts? before = without secure()
				var LL: Array = m.missions.filter(func(q): return not q.has("spot")) + [Missions.city(1, {}), Missions.city(2, {"stage": 3})]; for i in 14: LL.append(Missions.random(i % 3)); if i % 2: LL.append(Missions.random_op(i % 3))
				for q in LL:
					GameAssets.load_level(q.map, false); var n0 := 0; var n1 := 0; var bad := {}; var miss := 0
					for i in c[1]:
						var v := Missions.cast_city(q) if q.has("city") else Missions.cast_op(q) if q.has("stages") else Missions._vary(q); Missions._walls(v); n0 += Missions.threats(v, v.start).size(); var cnt: int = v.enemies.size(); v = Missions.secure(v); Missions._walls(v); miss += cnt - v.enemies.size()
						for e in Missions.threats(v, v.start): n1 += 1; bad["%s %s %s" % [v.start, e.pos, "route" if e.has("route") else "holds" if e.has("holds") else e.kind]] = 1
					print("SAFE %s/%s before %.2f after %.2f gone %d %s" % [q.id, q.map, float(n0) / c[1], float(n1) / c[1], miss, bad.keys().slice(0, 3)])
			"noyield": Team.clear_lane = false
			"kill": await _kill_test(g)
			"guards": await _guards(g)
			"idle": # nobody touches the controls: does anyone trouble the player or his team?
				var EY := [g.player.head()]; for q in g.team.alive(): EY.append(q.position + Vector3(0, 1.6, 0))
				var arm := g.enemies.filter(func(e): return not e.info.has("civ")); var near := 999.0; var seen := 0; var stuck := 0; var first := -1.0; var hp: float = g.player.hp; var who := ""
				for e in arm: near = minf(near, e.position.distance_to(g.player.position)); if EY.any(func(h): return h.distance_to(e.position) < 30.0 and g.clear(h, e.position + Vector3(0, 1.6, 0))): seen += 1; print("SEEN %s %s now %s holds %s st %d by %s" % [e.info.kind, e.info.pos, e.position, e.info.has("holds"), e.st, EY.map(func(h): return [h.snapped(Vector3.ONE * 0.1), g.clear(h, e.position + Vector3(0, 1.6, 0))])])
				for q in g.team.alive(): if g.find_path(q.position, g.player.position).is_empty() and q.position.distance_to(g.player.position) > 0.5: stuck += 1
				var t0 := 0.0
				while t0 < c[1]:
					await get_tree().process_frame; t0 += get_process_delta_time()
					if first < 0.0: for e in arm: if is_instance_valid(e) and e.st == Enemy.S.FIGHT: first = t0; who = "%s %s now %s sees %s foe %s at %s" % [e.info.kind, e.info.pos, e.position.snapped(Vector3.ONE * 0.1), e.sees, "player" if e.foe == g.player else "mate", e.foe.position.snapped(Vector3.ONE * 0.1)]
				print("IDLE %s start %s nearest %.1f in_sight %d mates_stuck %d first_fight %.1f %s hurt %s" % [g.mission.id, g.mission.start, near, seen, stuck, first, who, g.player.hp < hp])
			"alarm": g.alarm()
			"lod": get_viewport().mesh_lod_threshold = c[1]
			"hide":
				if c[1] == "foes": for e in g.enemies: e.visible = false; e.process_mode = Node.PROCESS_MODE_DISABLED
				elif c[1] == "team": for e in g.team.mates: e.visible = false; e.process_mode = Node.PROCESS_MODE_DISABLED
				else: for n in g.villa.get_children(): if String(n.name).begins_with(c[1]): for q in n.find_children("*", "MeshInstance3D", true, false) + [n]: if q is MeshInstance3D: q.layers = 0
			"tri": print("TRI ", c[1], " ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
			"leave": g.city.leave()
			"places": # every place of the quarter: free, and within reach?
				var J := Missions._vj(); var P := {"edge": J.edges, "folk": J.folk}; for r in J.patrols: P["patrol%d" % J.patrols.find(r)] = r
				for k in J.parts: for n in ["foes", "hostages", "floor"]: P[k + n] = J.parts[k][n]; P[k + "start"] = [J.parts[k].start]
				for k in P: for q in P[k]:
					var v := Vector3(q[0], 0, q[2] if k.ends_with("floor") and q.size() > 3 else q[1]); var w := g.find_path(g.free_pos(v), g.player.position)
					if not g.walkable(v) or w.is_empty() or w[-1].distance_to(g.player.position) > 1.0: print("PLACE %s %s free=%s way=%d" % [k, q, g.walkable(v), w.size()])
				print("PLACES checked ", P.size())
			"sham": var e := Enemy.new(); g.add_child(e); e.init_enemy(Missions.sham([c[1], c[2], c[3]])); g.enemies.append(e)
			"who": print("WHO n=%d lamps=%s %s" % [g.enemies.size(), g.props.lamp_on.count(true), g.enemies.filter(func(e): return e.sham or e.info.has("late")).map(func(e): return [e.info.kind, Enemy.S.keys()[e.st], e.pose, snappedf(e.position.distance_to(g.player.position), 0.1), e.fake_t , e.dug, e.path.size(), e.pi_, e.goal, e.wait_t, e.react, e.position, e.info.get("late"), e.weapon != null and e.weapon.visible])])
			"air":
				var L2 := {}; for k in ["rain", "room"]: L2[k] = [Sfx.me._loops[k][1], snappedf(Sfx.me._loops[k][0].volume_db, 0.1)] if Sfx.me._loops.has(k) else []
				var p: GPUParticles3D = g._rain if g else null; var bgr: int = m.bg.find_children("*", "GPUParticles3D", true, false).size() if m.bg else 0
				print("AIR ", c[1] if c.size() > 1 else "", " level=", GameAssets.level_name, " gold=", GameAssets.gold, " yard=", GameAssets.level.get("yard", true), " room=", g.cam_room if g else "-", " vis=", p.visible if p else bgr > 0, " rain=", L2.rain, " hum=", L2.room)
			"lose": g.finish(false, "Test")
			"play": m.play(); while m.game == null or m.page != null: await get_tree().process_frame
			"tp": g.player.position = Game.on_ground(Vector3(c[1], 0, c[2])) + Vector3(0, 0.02, 0); g.player.yaw = deg_to_rad(c[3]); g.player.pitch = deg_to_rad(c[4])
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
			"pstat": print("P elev %.1f zoom %s range %.0f " % [g.player.elev, g.player.W[g.player.cur].zoom, g.player.range_m]); print("P gun=%s ads=%s reload=%.1f bangs=%d yaw=%.2f fire=%s flash=%.2f speed=%.2f run=%s blur=%s" % [g.player.guns, g.player.ads, g.player.reload_t, g.player.bangs, g.player.yaw, g.player.fire_held, g.player.flash, Vector2(g.player.velocity.x, g.player.velocity.z).length(), g.player.sprinting, g.hud.speed.visible])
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
			"order": print("ORDER ", g.team.order, " supp ", snappedf(g.team.supp_t, 0.1), " ", g.team.phase, " btn ", g.hud.btn.keys())
			"norender": get_viewport().disable_3d = true # dev only: input checks without the slow software renderer
			"crew": await _teamrun(g)
			"hush": await _hush(g)
			"reach": _bad = []; for q in g.enemies.map(func(e): return [e.info.kind, e.position]) + g.hostages.map(func(h): return ["host", h.node.position]) + g.objs.map(func(o): return ["obj", Vector3(o.pos.x, 0, o.pos.z)]): var w := g.find_path(g.player.position, q[1]); if w.is_empty() or w[-1].distance_to(q[1]) > 0.9: _bad.append([q[0], q[1], w[-1] if w.size() else null])
			"reachm":
				var M: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps.json")); M = M.get("maps", M)[g.mission.map]; _bad = []
				for k in ["foes", "hostages", "objects"]: for q in M.get(k, []): var l: Array = q if q is Array else q.get("pos", [0, 0]); var v := Vector3(l[0], 0, l[-2] if l.size() > 2 else l[1]); var w := g.find_path(g.player.position, v); if w.is_empty() or w[-1].distance_to(v) > (1.5 if k == "objects" else 0.9): _bad.append([k, q])
				print("REACHM ", g.mission.map, " ", _bad)
			"reachp": print("REACH ", g.mission.map, " solid=", g.enemies.filter(func(e): return not g.walkable(e.position)).size(), " ", _bad)
			"auto": await _auto(g, c[1], c.size() > 2)
	get_tree().quit()
var _bad := []
func _t(i: int, p: Vector2, d: bool) -> void: var e := InputEventScreenTouch.new(); e.index = i; e.position = p; e.pressed = d; Input.parse_input_event(e)
## what one temperament does: how = see (meets the officer), dark (the lamps are shot), gas, noise (a loud shot next door)
func _beh(g: Game, k: String, how: String, secs: float) -> void:
	var p := g.player; p.hp = 9999.0; g.hold_input = true; var at := Vector3(3.0, 0, 9.8); var out := {}
	for n in 12:
		for e in g.enemies: e.queue_free()
		g.enemies.clear(); for q in g.props.guns: q.node.queue_free()
		g.props.guns.clear(); for c in g.props.clouds: c.t = 99.0
		for i in g.props.lamp_on.size(): g.props.lamp_on[i] = true
		GameAssets.light_lamps(g.props.lamp_on); g.alarm_on = false; p.position = at if how == "see" else Vector3(1.0, 0, 20.0); p.yaw = PI * 0.5; p.torch_on = false; for i in 10: await get_tree().physics_frame
		var e := Enemy.new(); g.add_child(e); g.enemies.append(e); e.init_enemy({"kind": k, "weapon": "" if k == "unarmed" else "mp", "pos": [8.0, 9.8, 90]}); if k == "unarmed": g.props.lay("pistol", g.free_pos(e.position + Vector3(2.5, 0, 0)))
		for i in 20: await get_tree().physics_frame
		if how == "see": e._notice()
		elif how == "dark": for i in g.props.lamp_on.size(): g.props.break_lamp(i, Vector3(8, 2.5, 9.8))
		elif how == "gas": g.props.gas(e.position)
		else: e.hear(e.position + Vector3(5, 0, 0), 26.0, true)
		var t0 := g.time; var tr := []; var last := ""; var rounds := 0; var fw := 0.0
		while g.time - t0 < secs and not g.over:
			await get_tree().physics_frame; var s: String = Enemy.S.keys()[e.st] + ("/" + e.tac if e.st == Enemy.S.FIGHT else "") + ("~" if e.stun > 0 else "")
			if e.fire_t > fw + 0.001 and e.fire_t > 0.05: rounds += 1
			fw = e.fire_t; if s != last: last = s; tr.append("%s@%.1f" % [s, g.time - t0])
		out[last] = out.get(last, 0) + 1; if n < 2: print("  BEH %s/%s shots=%d %s" % [k, how, rounds, " ".join(tr)])
		out["rounds"] = out.get("rounds", 0) + rounds
	print("BEH %s/%s %s" % [k, how, out])

# the officer only gives orders: the team clears room after room
## order "stay quiet", then a body, a loose gun and a hostage nearby: the colleagues have to look after all three on their own
func _hush(g: Game) -> void:
	var p := g.player; p.hp = 9999.0; var was: bool = g.team.mates[0].quiet; g.team.command("less"); await get_tree().create_timer(0.3).timeout; g.team.command("quiet"); await get_tree().create_timer(0.3).timeout; g.team.command("less"); await get_tree().create_timer(0.3).timeout
	print("HUSH silencer before=%s after=%s gun=%s vis=%s label=%s" % [was, g.team.mates.map(func(m): return m.quiet), g.team.mates.map(func(m): return m._gun.size()), g.team.mates.map(func(m): return m.weapon.visible and m.weapon.find_child("supp", true, false) != null), g.team.label(8)])
	for i in g.hostages.size() + 1:
		if g.over: break
		var x = g.hostages[i] if i < g.hostages.size() else null; var e: Enemy = null
		for q in g.enemies: if not q.done() and (x == null or g.room_at(q.position) == g.room_at(x.node.position)): e = q; break
		if e == null and x == null: break
		for q in g.enemies: if q != e and not q.done() and x and g.room_at(q.position) == g.room_at(x.node.position): q.damage(9.0, "head", Vector3.FORWARD)
		p.position = g.free_pos((x.node.position if x else e.position) + Vector3(1.6, 0, 0.4)); g.team._crumbs = [p.position]
		for m in g.team.mates: m.position = g.free_pos(p.position + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1))); m._path = []
		if e: e.damage(9.0, "head", Vector3.FORWARD)
		var t := 0.0
		while t < 24.0 and not g.over:
			await get_tree().create_timer(0.1).timeout; t += 0.1
			if fmod(t, 6.0) < 0.1: print("  HUSH ", g.team.mates.map(func(m): return [m.alive(), m.position, m.thr != null, m.job != null, m.pick.is_empty(), m.task.get("k", "-"), snappedf(m.work_t, 0.1), m.speed, m.task.get("pos"), m.pick.get("pos"), str(m.thr.st) if m.thr else "-"]), " vt=", g.voice_t, " st=", g.team.say_t, " loose=", g.props.loose().map(func(q): return q.pos), " host=", g.hostages.map(func(h): return h.node.position), " phase=", g.team.phase, " ", g.team.order)
			if (x == null or x.safe) and g.unreported().is_empty() and g.props.loose().is_empty(): break
		print("HUSH room=%s t=%.1f told=%d open=%d loose=%d host=%s alarm=%s over=%s" % [g.room_at(p.position), t, g._told.size(), g.unreported().size(), g.props.loose().size(), x.safe if x else "-", g.alarm_on, g.over])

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
func _auto(g: Game, limit: float, god := false) -> void:
	var hot_t := 0.0; var block := 0.0; var lag := 0.0; var ahead := 0.0; var frames := 0.0
	var dbg = null; var p := g.player; g.hold_input = true; var path := PackedVector3Array(); var pi_ := 0; var re := 0.0; var t0 := g.time; var opened := 0
	var mp := p.position; var mt := g.time; var side := Vector2.ZERO; var side_t := 0.0 # caught on a corner: step aside
	var lp := -9.0; var lp0 := -9.0; var foe_: Enemy = null; var stay := Vector3.INF
	while not g.over and g.time - t0 < limit:
		if g.time - lp > 6.0: lp = g.time; if g.time > 80.0 and foe_: print("STUCK st=%d meter=%.2f route=%s errand=%s fd=%.1f cd=%.1f " % [foe_.st, foe_.meter, foe_.route, foe_.errand, foe_.position.distance_to(p.position), g.shout_cd], "%s tac=%s sees=%s react=%.2f shots=%d lost=%.1f pose=%s vip=%s bangs=%d ads=%s stun=%.1f courage=%.2f tac_t=%.1f ang=%.3f cover=%s pos=%s hp=%.2f" % [foe_.info, foe_.tac, foe_.sees, foe_.react, foe_.shots_left, foe_.lost_t, foe_.pose, foe_.vip, p.bangs, p.ads, foe_.stun, foe_.courage, foe_.tac_t, p.aim_dir().angle_to(foe_.bone("chest") - p.cam.global_position), foe_.cover, foe_.position, foe_.hp])
		if g.time - lp0 > 6.0 and g.goals_met and g.time > 100.0: print("OPEN guns=%s unrep=%s room=%s end=%.1f voice=%.1f" % [g.props.loose().map(func(q): return [q.kind, q.pos, q.node.global_position, g.room_at(q.pos), g.walkable(q.pos), g._free_pos(q.pos)]), g.unreported().map(func(q): return [q.kind, q.pos, g._free_pos(q.pos)]), g.room_at(p.position), g._end_t, g.voice_t])
		if g.time - lp0 > 6.0 and g.time > 120.0 and g.door_use: print("DOOR %s open=%s ang=%.2f seg=%s path=%s near=%s" % [g.door_use.id, g.door_use.is_open(), g.door_use.get("angle") if g.door_use.get("angle") != null else -9.0, g.door_use.position, path, g.enemies.filter(func(e): return e.position.distance_to(p.position) < 2.5).map(func(e): return [e.position, e.st])])
		if g.time - lp0 > 6.0 and g.time > 250.0 and g.time - mt > 2.0:
			for jx in g.enemies.map(func(e): return [e, e.bone("chest"), Enemy.S.keys()[e.st]]) + g.hostages.map(func(h): return [h.node, h.node.bone("chest"), "host safe=%s" % h.safe]) + g.objs.map(func(o): return [o.type, o.pos + Vector3(0, 0.25, 0), o.st]):
				if jx[1].distance_to(g.player.position) < 3.0:
					var jh := g.ray(g.player.cam.global_position, jx[1], 11 | Game.GND); print("JAMNEAR ", jx[0], jx[1], jx[2], " cam ", g.player.cam.global_position, " hit ", jh.get("position"), " layer ", jh.collider.collision_layer if jh else 0)
		if g.time - lp0 > 6.0 and g.time > 250.0 and g.time - mt > 2.0: print("JAM peek=%s walk=%s slides=%s tg? held=%s wall=%s" % [p.peek, g.walkable(p.position), range(p.get_slide_collision_count()).map(func(i): var c = p.get_slide_collision(i); return [c.get_collider(), c.get_normal()]), g.use_held, p.cur]); 
		if g.time - lp0 > 6.0: lp0 = g.time; print("  t=%.0f pos=%s use=%s ut=%.2f door=%s foe=%s path=%d/%d mv=%s vel=%s hp=%.0f/%d en=%s" % [g.time, p.position, g.use.get("k", "-"), g.use_t, g.door_use.id if g.door_use else "-", str(dbg), pi_, path.size(), p.move_in, p.velocity, p.hp, p.armor, g.enemies.map(func(e): return str(e.st) + ("s" if e.stun > 0 else ""))])
		if g.city and g.time - mt > 20.0 and int(g.time * 60) % 1200 == 0: print("HANG pick=%s jobs=%s use=%s held=%s over=%s end=%.1f unrep=%d" % [g.city.pick, g.city.jobs.map(func(j): return [j.id, j.type, j.st, j.hot, j.objs.map(func(o): return o.st), j.hosts.map(func(x): return [x.safe, x.dead]), j.foes.map(func(e): return e.st)]), g.use, g.use_held, g.over, g._end_t, g.unreported().size()])
		await get_tree().physics_frame; re -= 1.0 / 60.0; frames += 1.0; if god: p.hp = 100.0; p.armor = 3; for k in p.guns: p.guns[k].mags = 4
		for q in g.team.alive(): lag = maxf(lag, q.position.distance_to(p.position)); if (q.position - p.position).length() < 3.0 and p.aim_dir().angle_to(q.position + Vector3(0, 1.4, 0) - p.head()) < 0.15: ahead += 1.0 / 60.0
		if g.team.hot > 0.0: hot_t += 1.0 / 60.0; if g.team.alive().any(func(q): return g.team.lane(q.position)): block += 1.0 / 60.0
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
			if g.op: # the steps of a long mission
				for q in g.op.st.get("goals", []):
					if g.op._ok(q) and q.t != "hold": continue
					match q.t:
						"use", "hack":
							var o: Dictionary = g.objs[int(q.o)]
							if o.st == "open" and (o.needs == "" or g.op.items.has(o.needs)): c.append(Vector3(o.pos.x, 0, o.pos.z))
							elif o.st == "safe" and not g.op._in(q): c.append(Vector3(o.pos.x, 0, o.pos.z))
						"free": for k in q.who: var x: Dictionary = g.hostages[int(k)]; if not x.safe and not x.dead: c.append(x.node.position)
						"hold": if not g.op._in(q): c.append(g.op._at(q))
						"escort", "reach":
							if g.op.wards.all(func(x): return x.node.position.distance_to(p.position) < 7.0): c.append(g.op._at(q))
						"capture", "clear": for e in g.enemies: if not e.done() and (q.t == "clear" or e.info.get("tag", "") == q.tag): c.append(e.position)
			elif g.city: # one job after the other, then back to the van
				if g.city.open_jobs().is_empty():
					c.append(g.city.van + Vector3(-2.4, 0, -2))
					if g.city.at_van(): g.city.leave()
				else:
					var j: Dictionary = g.city.jobs[g.city.pick]
					for x in j.hosts: if not x.safe and not x.dead: c.append(x.node.position)
					for o in j.objs: if o.st == "open": c.append(Vector3(o.pos.x, 0, o.pos.z))
					for e in j.foes: if not e.done() and (j.type == "clear" or e.vip): c.append(e.position)
			else: for x in g.hostages: if not x.safe and not x.dead: c.append(x.node.position)
			if g.city == null and g.op == null: for o in g.objs: if o.st == "open": c.append(Vector3(o.pos.x, 0, o.pos.z))
			if g.op == null: for e in g.enemies: if not e.done() and (g.mission.goals.has("clear") or e.vip): c.append(e.position)
			for q in g.unreported(): if g.op == null or c.is_empty() or q.pos.distance_to(p.position) < 1.0 or War.flat(([p.position] + Array(g.find_path(p.position, q.pos, not g.op.items.has("card"))))[-1], q.pos) < 2.0: c.append(q.pos) # not one who lies behind bars
			if g.goals_met: for q in g.props.loose(): c.append(q.pos)
			for q in c: var far: float = q.distance_to(p.position) - (8.0 if q.distance_to(stay) < 1.5 else 0.0); if far < bd: bd = far; tg = q # he keeps to what he has begun
			stay = tg
		if tg == Vector3.INF: p.move_in = Vector2.ZERO; continue
		if not g.use.is_empty() and g.use.k != "none": g.use_held = true; p.move_in = Vector2.ZERO; continue
		g.use_held = false
		if re <= 0.0: re = 0.7; path = g.find_path(p.position, tg, not (g.op and g.op.items.has("card"))); pi_ = 0
		while pi_ < path.size() and Vector2(path[pi_].x - p.position.x, path[pi_].z - p.position.z).length() < 0.2: pi_ += 1
		var to := path[pi_] if pi_ < path.size() else tg
		var w := to - p.position; p.yaw = lerp_angle(p.yaw, atan2(-w.x, -w.z), 0.15); p.pitch = lerpf(p.pitch, -0.1, 0.1)
		if g.door_use and not g.door_use.is_open() and absf(angle_difference(p.yaw, atan2(-w.x, -w.z))) < 0.4: g.door_action("charge" if g.door_use.barred() and not g.op.items.has(g.door_use.lock) and p.charges > 0 and not g.door_use.armed else "open"); opened += 1
		p.move_in = Vector2(0, -1.0 if w.length() > 0.8 else -0.5) if pi_ < path.size() and absf(angle_difference(p.yaw, atan2(-w.x, -w.z))) < 0.5 else Vector2.ZERO
		if p.position.distance_to(mp) > 0.5: mp = p.position; mt = g.time
		elif g.time - mt > 3.0: mt = g.time; side = Vector2.from_angle(randf() * TAU); side_t = 0.7
		if side_t > 0.0: side_t -= 1.0 / 60.0; p.move_in = side
	print("TEAM %s ff=%d lag=%.1f ahead=%.2f kinds=%s" % [g.team.mates.map(func(q): return [q.call_name, q.hp, q.armor, q.darts]), g.friendly, lag, ahead, g.enemies.map(func(q): return "%s/%s:%s:%s" % [q.info.kind, q.kind, q.info.weapon, Enemy.S.keys()[q.st]])])
	print("LANE hot %.1f blocked %.1f friendly %d" % [hot_t, block, g.friendly])
	if g.op: print("OP step=%d/%d state=%s hosts=%s items=%s charges=%d" % [g.op.i, g.op.stages.size(), g.op.state, g.hostages.map(func(x): return "dead" if x.dead else "out" if x.has("out") else "safe" if x.safe else "open"), g.op.items.keys(), p.charges])
	print("TOLD %d open %d" % [g._told.size(), g.unreported().size()]); print("AUTO over=%s time=%.0f doors=%d hp=%.0f armor=%d alarm=%s goals=%s en=%s pos=%s" % [g.over, g.time - t0, opened, p.hp, p.armor, g.alarm_on, g.goal_list(), g.enemies.map(func(e): return Enemy.S.keys()[e.st]), p.position])

## from each firing position: which places of the target can be seen
func _lines(g: Game) -> void:
	var J := Missions._sj(); var M: Dictionary = J.maps[GameAssets.level_name]
	for q in M.spots:
		var o := Game.on_ground(Vector3(q[0], 0, q[1])); var t := ""
		for h in [[1.0, "hock"], [0.4, "lieg"]]:
			t += " %s:" % h[1]
			for w in M.mark: t += "x" if g.clear(o + Vector3(0, h[0], 0), Game.on_ground(Vector3(w[0], 0, w[1])) + Vector3(0, 1.2, 0)) else "."
		for w in M.mark:
			var hh := g.ray(o + Vector3(0, 1, 0), Game.on_ground(Vector3(w[0], 0, w[1])) + Vector3(0, 1.2, 0), 1 | 2 | 8 | 64)
			if not hh.is_empty(): print("  HIDES ", w, " at ", hh.position)
		print("LINES %s h=%.1f%s" % [q[3], o.y, t])
	for r in M.patrols: for w in r: if not g.walkable(Vector3(w[0], 0, w[1])): print("BLOCKED ", w)
	for w in M.mark + M.posts + M.civs + M.starts + M.spots + [M.car]: if not g.walkable(Vector3(w[0], 0, w[1])): print("BLOCKED ", w)
	for a in M.starts: for b in M.spots: var w := g.find_path(Vector3(a[0], 0, a[1]), Vector3(b[0], 0, b[1])); print("WAY %s -> %s ends %.1f m off" % [a, b[3], Sniper.flat(w[-1], Vector3(b[0], 0, b[1]))])

## sneaks (or runs) to the position, waits for a clear view, fires once, walks back
func _snipe(g: Game, limit: float, how: String) -> void:
	var p := g.player; var n := g.snipe; g.hold_input = true; var t0 := g.time; var path := PackedVector3Array(); var i := 0; var re := 0.0; var t_in := -1.0; var t_hit := -1.0; var worst := 0.0; var lp := 0.0; var mp := p.position; var mt := g.time; var told := false
	var shot := []; var said := []
	while not g.over and g.time - t0 < limit:
		await get_tree().physics_frame; re -= 1.0 / 60.0
		for f in g.flights: if not shot.has(f): shot.append(f)
		for f in shot: if f.done and not said.has(f): said.append(f); print("SHOT t=%.0f d=%.0f flight %.2f s hit=%s %s elev=%.1f wind=%.1f %s" % [g.time - t0, f.o.distance_to(f.at), f.t, "-" if f.hit == null else ("mark" if f.hit == n.mark else f.hit.info.kind), f.part, p.elev, n.wind(p.position).length(), f.get("say", "")])
		var danger := 0.0; for e in g.enemies: if e.active(): danger = maxf(danger, e.meter if e.sees else 0.0)
		if not n.killed: worst = maxf(worst, danger)
		if n.seen and not told:
			told = true
			for e in g.enemies: if e.active() and e.meter > 0.5: print("SEENBY %s d=%.1f at=%s me=%s prone=%s crouch=%s x=%.2f meter=%.2f lamp=%s t=%.0f" % [e.info.get("kind", "?"), e.position.distance_to(p.position), e.position, p.position, p.prone, p.crouched, n.exposure(), e.meter, e.lamp != null, g.time - t0])
		if g.time - lp > 20.0: lp = g.time; print("  t=%.0f pos=%s reached=%s killed=%s alarm=%s danger=%.2f x=%.2f en=%s" % [g.time - t0, p.position, n.reached, n.killed, g.alarm_on, danger, n.exposure(), g.enemies.map(func(e): return "%s%s" % ["*" if e.vip else "", Enemy.S.keys()[e.st]])])
		if n.reached and t_in < 0.0: t_in = g.time - t0
		if n.killed and t_hit < 0.0: t_hit = g.time - t0
		if n.reached and not n.killed: # aim
			p.move_in = Vector2.ZERO; if not p.prone and g.clear(p.position + Vector3(0, 0.42, 0), n.mark.bone("chest")): p.act("prone")
			elif p.prone and not g.clear(p.position + Vector3(0, 0.42, 0), n.mark.bone("chest")): p.act("crouch")
			if p.reload_t <= 0.0: p.ads = true
			p.set_zoom(3); var still := n.mark.speed < 0.1
			var v := _lay(g, n.mark.bone("chest")); p.yaw = lerp_angle(p.yaw, atan2(-v.x, -v.z), 0.2); p.pitch = lerpf(p.pitch, atan2(v.y, Vector2(v.x, v.z).length()), 0.2); p.hold_b = still and (p.breath > 0.3 or p.hold_b and p.breath > 0.0)
			p.fire_held = p.ads_k > 0.99 and p.aim_dir().angle_to(v) < 0.0003 and still and g.flights.is_empty() and g.clear(p.cam.global_position, n.mark.bone("chest")) and int(g.time * 4) % 2 == 0
			continue
		p.fire_held = false; p.ads = false; p.hold_b = false
		if how == "sneak" and n.killed and g.enemies.any(func(e): return e.sees and e.st == Enemy.S.FIGHT): # found: run for it
			if p.crouched or p.prone: p.act("crouch")
		elif how == "sneak":
			if danger > 0.22 and not p.prone: p.act("prone")
			elif danger <= 0.01 and p.prone and g.enemies.all(func(e): return not e.active() or not e.sees and e.position.distance_to(p.position) > 9.0): p.act("prone")
			var close := g.enemies.any(func(e): return e.active() and e.position.distance_to(p.position) < 34.0)
			if not p.prone and p.crouched != close: p.act("crouch")
			if p.prone: # crawl off the line of a man who walks this way, else lie still
				p.move_in = Vector2.ZERO
				for e in g.enemies:
					var r := p.position - e.position; r.y = 0
					if e.active() and r.length() < 13.0 and e.speed > 0.2 and r.normalized().dot(e.fwd()) > 0.8:
						var s := e.fwd().cross(Vector3.UP); if s.dot(r) < 0.0: s = -s
						if not g.walkable(p.position + s * 1.5): s = -s
						p.yaw = lerp_angle(p.yaw, atan2(-s.x, -s.z), 0.2); p.move_in = Vector2(0, -1); break
				continue
		var tg: Vector3 = n.way_out if n.killed else n.spot
		if re <= 0.0: re = 1.0; path = _quiet(g, p.position, tg); i = 0
		while i < path.size() and Sniper.flat(path[i], p.position) < 0.3: i += 1
		var to: Vector3 = path[i] if i < path.size() else tg; var w := to - p.position; p.yaw = lerp_angle(p.yaw, atan2(-w.x, -w.z), 0.2); p.pitch = lerpf(p.pitch, -0.05, 0.1); p.move_in = Vector2(0, -1)
		if p.position.distance_to(mp) > 0.4: mp = p.position; mt = g.time
		elif g.time - mt > 3.0: mt = g.time; print("STUCK at %s to %s" % [p.position, to]); p.position = g.free_pos(p.position + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)))
	p.move_in = Vector2.ZERO
	print("SNIPE range=%.0f %s %s over=%s in=%.0f hit=%.0f end=%.0f rounds=%d reached=%s killed=%s out=%s seen=%s chased=%s worst=%.2f others=%d hp=%.0f/%d" % [n.hit_range, g.mission.title, how, g.over, t_in, t_hit, g.time - t0, n.rounds, n.reached, n.killed, n.out, n.seen, n.chased, worst, n.others, p.hp, p.armor])

## the folded grid and the two terrain bodies: heights, rays, paths, who stands where
func _map(g: Game) -> void:
	var zc := GameAssets.gap_z; var gap := GameAssets.gap; var n := g.snipe; var bad := 0; var worst := 0.0; var rays := 0
	for i in 600:
		var x := randf_range(0.0, 78.0); var z := randf_range(1.0, zc - 0.5) if i % 2 else randf_range(zc + gap + 1.5, gap + 108.0)
		var y := GameAssets.ground(Vector3(x, 0, z)); var h := g.ray(Vector3(x, y + 60.0, z), Vector3(x, y - 30.0, z), Game.GND)
		if h.is_empty(): bad += 1
		else: rays += 1; worst = maxf(worst, absf(h.position.y - y))
	var south := g.player.position; var north := n.car; var across := g.find_path(south, north); var past := 0
	for q in across: if Game.across(q, south): past += 1
	print("MAP gap z=%.0f len=%.0f rays=%d missed=%d worst=%.2f m; path south->north ends %s (%d points across); start %s spot %s d=%.0f" % [zc, gap, rays, bad, worst, across[-1] if across.size() else Vector3.INF, past, south, n.spot, Sniper.flat(n.spot, north)])
	var to_spot := g.find_path(south, n.spot); print("MAP start->spot %d points, end %.1f m off; spot walkable %s; car walkable %s" % [to_spot.size(), to_spot[-1].distance_to(n.spot) if to_spot.size() else -1.0, g.walkable(n.spot), g.walkable(n.car)])
	for e in g.enemies:
		var w := ""; var last := e.position
		for r in e.route:
			var t := Vector3(r[0], 0, r[1]); var p := g.find_path(last, t)
			if p.is_empty() or Vector2(p[-1].x - t.x, p[-1].z - t.z).length() > 1.0: w += " no way to %s" % t
			last = t
		var side := "north" if e.position.z < zc + gap * 0.5 else "south"
		if not g.walkable(e.position) or w != "": print("MAP %s %s at %s walkable=%s%s" % [e.info.kind, side, e.position, g.walkable(e.position), w])
	print("MAP enemies north %d south %d, start to nearest %.0f m" % [g.enemies.filter(func(e): return e.position.z < zc + gap * 0.5).size(), g.enemies.filter(func(e): return e.position.z > zc + gap * 0.5).size(), g.enemies.map(func(e): return e.position.distance_to(south)).min()])
	for e in g.enemies: if e.info.has("mark"):
		for eye in [1.6, 0.42]:
			var from: Vector3 = n.spot + Vector3(0, eye, 0); var ch := e.bone("chest"); var seen := 0; var l := GameAssets.level
			for r in e.route: if g.clear(from, Game.on_ground(Vector3(r[0], 0, r[1])) + Vector3(0, 1.3, 0)): seen += 1
			print("MAP mark from spot eye %.2f: clear=%s waypoints %d/%d range %.0f" % [eye, g.clear(from, ch), seen, e.route.size(), g.range_to(from, (ch - from).normalized())])
	var M: Dictionary = Missions._sj().maps[g.mission.map]; var off := []
	for k in ["mark", "posts", "civs", "starts", "spots", "patrols"]:
		for q in M[k]:
			for c in (q if k == "patrols" else [q]):
				var at := Vector3(c[0], 0, c[1]); var free := g.free_pos(at)
				if not g.walkable(at) or g.find_path(n.spot if Game.across(at, n.car) else n.car, at).is_empty(): off.append("%s [%s, %s] -> %.1f m" % [k, c[0], c[1], Vector2(free.x - at.x, free.z - at.z).length()])
				else:
					var w := g.find_path(n.spot if Game.across(at, n.car) else n.car, at)
					if Vector2(w[-1].x - at.x, w[-1].z - at.z).length() > 0.6: off.append("%s [%s, %s] unreachable, path ends %.1f m short" % [k, c[0], c[1], Vector2(w[-1].x - at.x, w[-1].z - at.z).length()])
	print("MAP points off the grid: ", off)
	for f in g.mission.get("flags", []): print("MAP flag %s land %.1f wind %s" % [f, GameAssets.land(Vector3(f[0], 0, f[1])), n.wind(Vector3(f[0], 0, f[1]))])

## sets the turret for `tg` in the true wind and returns where the cross has to point
func _lay(g: Game, tg: Vector3, windless := false) -> Vector3:
	var p := g.player; var w: Dictionary = p.W.rifle
	var s := Ballistic.solve(w, p.cam.global_position, tg, func(q): return Vector3.ZERO if windless else g.snipe.wind(q))
	p.set_elev(s.elev); var a: float = s.pitch - Ballistic.zero(w) - p.elev * 0.001
	return Vector3(-sin(s.yaw) * cos(a), sin(a), -cos(s.yaw) * cos(a))

## both rifles on paper, then twenty rounds each at a still mark from the firing position
func _ball(g: Game) -> void:
	var p := g.player; var n := g.snipe; g.hold_input = true
	for k in ["sr", "wa"]:
		var w: Dictionary = Loadout.data()[k].duplicate(); w.suppressed = Loadout.kit.s_muzzle == "supp"
		for d in [100, 200, 300, 400, 440, 500, 600]:
			var r := Ballistic.table(w, d, Vector3(4, 0, 0)); print("BALL %s %d m: drop %.2f mil, drift %.2f mil (%.2f m), t %.3f s, v %.0f" % [k, d, r.drop, r.drift, r.drift * d * 0.001, r.t, r.v])
	for e in g.enemies: e.set_physics_process(false)
	p.set_physics_process(false); p.position = n.spot; p.prone = true; p.crouched = true
	await get_tree().create_timer(0.5).timeout
	var from: Vector3 = n.spot + Vector3(0, 0.42, 0); var tg := n.mark.bone("chest"); var w: Dictionary = p.W.rifle
	var u := Vector3(tg.x - from.x, 0, tg.z - from.z).normalized(); var cross := u.cross(Vector3.UP)
	for mode in [["solved, breath held", 4.0, false, true], ["solved, no breath", 4.0, false, false], ["no wind correction, breath held", 5.0, true, true]]:
		n.force = cross * float(mode[1]); var s := Ballistic.solve(w, from, tg, func(_q): return Vector3.ZERO if mode[2] else n.force)
		var elev := clampf(snappedf(s.elev, 0.1), 0.0, 15.0); var a: float = s.pitch - Ballistic.zero(w) - elev * 0.001; var fl := []
		for i in 20:
			var amp: float = p.sway_amp() * (float(Game.T.sniper.sway_hold) if mode[3] else 1.0); var t := randf() * 500.0; var sp: float = w.spread_ads
			var drift := Vector2(sin(t * 0.93) * 0.6 + sin(t * 2.1 + 1.0) * 0.25, sin(t * 1.55) * 0.75 + sin(t * 3.7) * 0.12) * amp
			var dir := Basis.from_euler(Vector3(a + drift.y, s.yaw + drift.x, 0)) * Vector3.FORWARD
			fl.append(g.launch(from, (dir + Vector3(randfn(0, sp), randfn(0, sp), randfn(0, sp)) * 0.6).normalized(), w, elev, true))
		while fl.any(func(f): return not f.done): await get_tree().physics_frame
		var hits := fl.filter(func(f): return f.hit == n.mark)
		print("BALL %.0f m, %s, %.0f m/s: elev %.1f hold %.2f mil, hits %d/20 (head %d torso %d leg %d), t %.2f s, v %.0f" % [from.distance_to(tg), mode[0], mode[1], elev, s.hold, hits.size(), hits.filter(func(f): return f.part == "head").size(), hits.filter(func(f): return f.part == "torso").size(), hits.filter(func(f): return f.part == "leg").size(), s.t, hits[0].v if hits.size() else 0.0])
	n.force = Vector3.INF

## a way that keeps clear of the men who are out there right now
func _quiet(g: Game, a: Vector3, b: Vector3) -> PackedVector3Array:
	var w := g.find_path(a, b)
	for e in g.enemies:
		if not e.active() or e.position.distance_to(a) > 26.0: continue
		var c := Geometry3D.get_closest_point_to_segment(e.position, a, w[mini(3, w.size() - 1)] if w.size() > 1 else b)
		if c.distance_to(e.position) < 12.0:
			var away := (a - e.position); away.y = 0; var dir := (b - a).normalized(); var side := away - dir * away.dot(dir); side = side.normalized() if side.length() > 0.2 else Vector3(-dir.z, 0, dir.x)
			return g.find_path(a, g.free_pos(a + (side * 1.2 + dir * 0.7).normalized() * 10.0))
	return w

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

## every door of the level, one order each: where does it end?
func _orders(g: Game, k: String) -> void:
	var n := 0
	for d in g.doors:
		if n >= 4 or g.over: break
		if d.a == "aussen" or d.b == "aussen" or d.see_through(): continue
		n += 1; g.player.hp = 100.0; var s := 1.0 if n % 2 else -1.0; var at: Vector3 = g.free_pos(d.mid + d.normal * s * 1.6); g.player.position = at; g.player.yaw = atan2((d.normal * s).x, (d.normal * s).z)
		for m in g.team.mates: m.position = g.free_pos(at + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1))); m._path = []
		g.team.phase = ""; g.team.order = "follow"; await get_tree().create_timer(0.8).timeout
		var seen := []; var opened := false; var enter := false; var t := 0.0; g.team_door = d; g.team.command(k); var room := d.other(g.room_at(at))
		while t < 26.0:
			await get_tree().create_timer(0.1).timeout; t += 0.1; g.player.hp = 100.0; g.player.armor = 3; opened = opened or d.see_through()
			if seen.is_empty() or seen[-1] != g.team.phase: seen.append(g.team.phase)
			if k == "side" and g.team.phase == "watch" and not enter and t > 3.0: enter = true; g.player.position = g.free_pos(d.mid - d.normal * s * 1.3)
			if k == "flank" and g.team.phase == "ready" and not enter: enter = true; g.player.position = g.free_pos(d.mid - d.normal * s * 1.3)
			if g.team.phase == "" and t > 1.5: break
		print("ORDERS ", k, " ", d.a, ">", d.b, " ", seen, " offen=", opened, " over=", g.over, " t=", snappedf(t, 0.1), " order=", g.team.order, " in=", g.team.mates.filter(func(m): return g.room_at(m.position) == room).size(), " lebend=", g.team.alive().size(), " sub=", g.hud.sub_text if "sub_text" in g.hud else "")

## the order to shoot: for each foe, stand where he is in view and give it
func _kill_test(g: Game) -> void:
	for e in g.enemies.duplicate():
		if e.done() or e.vip or e.info.has("civ") or e.st == Enemy.S.GIVEUP: continue
		var at := Vector3.INF
		for r in [5.0, 7.0, 3.5]:
			for k in 16:
				var q: Vector3 = e.position + Vector3(r, 0, 0).rotated(Vector3.UP, TAU * k / 16.0)
				if at == Vector3.INF and g.walkable(q) and g.room_at(q) == g.room_at(e.position) and g.clear(q + Vector3(0, 1.6, 0), e.eye()): at = q
		if at == Vector3.INF: continue
		g.player.hp = 9999.0; g.player.position = at; var v: Vector3 = e.position - at; g.player.yaw = atan2(-v.x, -v.z); g.player.pitch = 0.0
		for q in g.team.alive(): q.position = g.team._beside(at, Vector3(0.9, 0, 1.0) if q.idx == 0 else Vector3(-0.9, 0, 1.0)); q.hp = 9999.0
		await get_tree().create_timer(0.1).timeout
		var st0: int = e.st; g.team.command("kill"); var tg: Enemy = g.team.target; var t := 0.0
		while t < 12.0 and tg and not tg.done() and tg.st != Enemy.S.GIVEUP and not g.over: await get_tree().physics_frame; t += 1.0 / 60.0
		print("KILL %s st0=%d picked=%s -> st=%d in %.1f s phase=%s" % [e.info.kind, st0, "him" if tg == e else "other" if tg else "none", tg.st if tg else -1, t, g.team.phase])
		if g.over: break
		await get_tree().create_timer(0.4).timeout

## from the firing position: shoot every guard on the other side, then look whether anybody has raised the alarm
func _guards(g: Game) -> void:
	var n := 0; var t0 := g.time; var p := g.player; g.hold_input = true; p.position = Game.on_ground(g.snipe.spot); p.act("prone"); p.ads = true; p.elev = 3.0
	await get_tree().create_timer(1.5).timeout
	var todo := g.enemies.filter(func(e): return Game.across(e.position, p.position) and not e.info.has("civ") and not e.vip); var all := todo.size()
	while not todo.is_empty() and not g.alarm_on:
		todo.sort_custom(func(a, b): return a.cry > b.cry); var e: Enemy = todo.pop_front(); var t := 0.0; var shot := false
		while t < 9.0 and not e.done() and not g.alarm_on:
			await get_tree().physics_frame; t += 1.0 / 60.0
			var o := p.cam.global_position; var to := e.bone("chest"); var d := Vector3.ZERO; var tt := 0.6
			for k in 2: var q := Ballistic.solve(p.W.rifle, o, to + e.fwd() * e.speed * tt, g.snipe.wind); tt = q.t; d = q.dir
			var a := Ballistic.tilt(d, -Ballistic.zero(p.W.rifle) - p.elev * 0.001); p.yaw = atan2(-a.x, -a.z) - p.drift.x; p.pitch = atan2(a.y, Vector2(a.x, a.z).length()) - p.drift.y
			p.fire_held = t > 0.4 and g.clear(o, to) and int(t * 1.2) % 2 == 1 and p.aim_dir().angle_to(a) < 0.0004
		p.fire_held = false
		if e.done(): n += 1
	print("GUARDS down %d of %d alarm %s after %.0f s over %s others %d rounds %d near %d" % [n, all, g.alarm_on, g.time - t0, g.over, g.snipe.others, g.snipe.rounds, g.snipe.near])

## contact sheet of a movement: ["strip", file, columns, "reload" or "fire", [seconds...]]; needs --fixed-fps 60
func _strip(g: Game, c: Array) -> void:
	var out: Image = null; var t := 0.0; var i := 0; var n: int = c[4].size(); var w := 0; var h := 0
	RenderingServer.render_loop_enabled = false # only the wanted frames are drawn; no GPU particles in this game
	if c[3] == "fire": g.player._fired = false; g.player.fire_held = true
	elif c[3] != "": g.player.act(c[3])
	while i < n:
		await get_tree().process_frame; t += 1.0 / 60.0
		if c[3] == "fire" and t > float(c[5]) if c.size() > 5 else false: g.player.fire_held = false
		if t < c[4][i]: continue
		RenderingServer.render_loop_enabled = true; await RenderingServer.frame_post_draw; t += 1.0 / 60.0; var im := get_viewport().get_texture().get_image(); RenderingServer.render_loop_enabled = false
		if c[3] == "reload": var gr: GunRig = g.player._rigs[g.player.cur]; print("U %d %.2f bolt %.2f L %s %s" % [i, gr._u, gr.bolt, gr.hands.L[0].origin, gr.hands.L[1]])
		im.convert(Image.FORMAT_RGB8); if out == null: w = im.get_width(); h = im.get_height(); out = Image.create(w * int(c[2]), h * ceili(n / float(c[2])), false, Image.FORMAT_RGB8)
		out.blit_rect(im, Rect2i(0, 0, w, h), Vector2i(i % int(c[2]) * w, i / int(c[2]) * h)); i += 1
	RenderingServer.render_loop_enabled = true; g.player.fire_held = false; out.save_png(c[1]); print("STRIP ", c[1])

# ---------- the field ----------
func _put(g: Game, p: Vector3) -> void: var q := g.free_pos(p); g.player.position = q; g.player._pp = q; g.player._pc = q
func _face(g: Game, at: Vector3) -> void: var v := at - g.player.cam.global_position; g.player.yaw = atan2(-v.x, -v.z); g.player.pitch = atan2(v.y, Vector2(v.x, v.z).length())
## plays the attack like a careful beginner: guns, shells, cover, then the next jump
func _warrun(g: Game, limit: float, god: bool, careful := false) -> void:
	var mp := Vector3.ZERO; var mt := 0.0; var shy := 0.0; var ditch: Array = w_ditch(g) if careful else []; if careful: g.player.act("crouch")
	g.hold_input = true; var p := g.player; var w := g.war; var t := 0.0; var path := PackedVector3Array(); var pi_ := 0; var re := 0.0; var hits := 0; var hp0 := p.hp + p.armor * 100.0; var slow := 0; var worst := 0; var seci := w.i; var secs := []; var arty := 0; var still := 0.0; var log_t := 0.0; var dn := 0; var tick_ := []
	while t < limit and not g.over:
		var u := Time.get_ticks_usec(); await get_tree().physics_frame; var ms := (Time.get_ticks_usec() - u) / 1000; if ms > 40: slow += 1
		tick_.append(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0); worst = maxi(worst, ms); t += 1.0 / 60.0; re -= 1.0 / 60.0; log_t -= 1.0 / 60.0; var h := p.hp + p.armor * 100.0; if h < hp0 - 1.0: hits += 1; shy = 4.0
		if ms > 60: print("WARSLOW t=%.1f %d ms tick %.0f plan %d" % [t, ms, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, w.men._plan.size()])
		hp0 = h
		if careful: # down on the belly under fire, up to a crouch when it is over
			shy -= 1.0 / 60.0; if p.supp > 0.75: shy = maxf(shy, 1.5)
			if shy <= 0.0 and not w.glints.is_empty() and fmod(t, 7.0) < 3.5: shy = 2.0 # a flash of glass: flat
			p.prone = shy > 0.0; p.crouched = true; if shy > 3.9 and p.smokes > 0 and g.time > 5.0: p.act("gas")
			if shy > 0.0 and p.armor < 3: p.fire_held = false; p.move_in = Vector2.ZERO; continue
		hp0 = h; if god: p.hp = 100.0; p.armor = maxi(p.armor, 2)
		if w.i != seci: secs.append([w.sectors[seci].id, snappedf(t, 1)]); seci = w.i; path = []
		if log_t <= 0.0: log_t = 60.0; print("WARMEN alive %d wounded %d dead %d healed %d saves %d squads %s lead %s by_ally %d" % [w.men.alive().size(), w.men.men.filter(func(m): return m.bleed > 0.0).size(), w.men.fallen, w.men.healed_n, w.men.saves, w.men.squads.map(func(q): return q.st + str(q.at.round())), w.men.alive().map(func(m): return int(p.position.z - m.position.z)), w.men.kills]); print("WARLOG t=%.0f sec=%d hold=%.0f left=%d down=%d hp=%.0f/%d mates=%d pos=%s d=%.0f %s" % [t, w.i, w.hold_t, w._living(mini(w.i, w.last)).size(), w.down, p.hp, p.armor, g.team.alive().size(), p.position.round(), War.flat(p.position, w.sectors[mini(w.i, w.last)].hold), p.cur])
		p.fire_held = false; p.move_in = Vector2.ZERO; p.run_key = false
		if log_t > 59.9 and t > 200.0: print("WARLEFT ", w._living(mini(w.i, w.last)).map(func(e): return [e.role, e.position.round(), Enemy.S.keys()[e.st], e.asleep, e.pinned(), e.info.has("wave")]), " queue ", w._queue.size(), " lying ", p.prone, " shy ", snappedf(shy, 0.1), " glints ", w.glints.size(), " supp ", snappedf(p.supp, 0.01), " part ", snappedf(w._strength(mini(w.i, w.last)), 0.01))
		var best: Enemy = null; var bd := 120.0
		for e in g.enemies: if e.active() and not e.asleep: var d := e.position.distance_to(p.position); if d < bd and (g.clear(p.head(), e.eye()) or g.clear(p.head(), e.bone("chest"))): best = e; bd = d
		var us := w.uses(); p.act("reload") if p.gun().n == 0 and p.reload_t <= 0.0 else null
		if best:
			var want := "rifle" if bd > 32.0 and p.guns.rifle.n + p.guns.rifle.mags > 0 else "smg" if p.guns.smg.n + p.guns.smg.mags > 0 else "pistol"; if p.cur != want: p.act("swap")
			p.ads = true; var c := best.bone("chest") if g.clear(p.cam.global_position, best.bone("chest")) else best.eye(); if p.cur == "rifle" and bd > 25.0: p.range_m = bd; p.measure()
			var v := _lay(g, c, true) if false else c; _face(g, v + Vector3(randfn(0, 1), randfn(0, 1), randfn(0, 1)) * bd * 0.004); still += 1.0 / 60.0
			if p.cur == want and still > 0.7 and fmod(t, 1.6 if want == "rifle" else 0.5) < 0.1 + float(want == "smg") * 0.2: p.fire_held = true
			if w.down != dn: dn = w.down; still = 0.3
			if still < 9.0: continue
			if still > 14.0: print("WARSTUCK at %s d=%.0f aim at chest=%s elev=%.1f n=%d pos=%s role=%s" % [best.position, bd, g.clear(p.cam.global_position, best.bone("chest")), p.elev, p.gun().n, p.position, best.role]); still = 0.0
		if best == null: still = 0.0
		p.ads = false; p.fire_held = false
		if not us.is_empty(): g.use_held = true; continue
		g.use_held = false
		if g.art.he > 0 and g.art.cool <= 0.0 and g.art.state == "ready" and _call(g): arty += 1
		if w._end > 0.0 or w.i > w.last: continue
		var s: Dictionary = w.sectors[w.i]; var goal: Vector3 = w.flag.pos if s.has("flag") else s.hold
		if s.has("box") and w.short() and w.boxes.any(func(b): return not b.used): goal = w.boxes.filter(func(b): return not b.used)[0].pos
		elif War.flat(p.position, goal) < 4.0 and not s.has("flag"): var L := w._living(w.i).filter(func(e): return e.role != "scharf"); goal = L[0].position if not L.is_empty() and w.hold_t < 0.0 else p.position
		if p.position.distance_to(mp) > 0.6: mp = p.position; mt = t
		elif t - mt > 15.0: mt = t; print("WARJAM at %s goal=%s path=%d/%d next=%s uses=%s prone=%s low=%s vel=%s walk=%s slides=%s" % [p.position, goal, pi_, path.size(), path[pi_] if pi_ < path.size() else null, us, p.prone, p.crouched, p.velocity, g.walkable(p.position), range(p.get_slide_collision_count()).map(func(j): return [p.get_slide_collision(j).get_normal(), p.get_slide_collision(j).get_position()])])
		if careful and w.sectors[w.i].id == "graben" and not ditch.is_empty() and p.position.z > 158.0:
			while not ditch.is_empty() and (War.flat(War.v3(ditch[0]), p.position) < 3.0 or ditch[0][1] > p.position.z + 4.0): ditch.pop_front(); re = 0.0
			if not ditch.is_empty(): goal = War.v3(ditch[0])
		var ap := w.aim_point(); if ap.size() > 1 and ap[1] == "Gegner": goal = ap[0]
		if re <= 0.0 or path.is_empty(): re = 3.0; path = g.find_path(p.position, goal); pi_ = 1
		while pi_ < path.size() and War.flat(path[pi_], p.position) < 0.5: pi_ += 1
		if pi_ < path.size(): var at := path[pi_] + Vector3(0, 1.5, 0); _face(g, Vector3(at.x, p.cam.global_position.y, at.z)); p.move_in = Vector2(0, -1); p.run_key = not careful and p.position.z < 205.0 and p.position.z > 152.0
	g.use_held = false; await get_tree().physics_frame; tick_.sort(); print("WARTICK median %.1f ms, 95%% %.1f ms, 99%% %.1f ms" % [tick_[tick_.size() / 2], tick_[int(tick_.size() * 0.95)], tick_[int(tick_.size() * 0.99)]])
	print("WARRUN over=%s won=%s t=%.0f sec=%d/%d secs=%s down=%d of %d hits=%d art=%d(+%d) ammo=%s slow=%d worst=%dms why=%s" % [g.over, g.report_card().won if g.has_method("report_card") else w._end, t, w.i, w.last, secs, w.down, g.enemies.size(), hits, g.art.used, g.art.kills, str(p.guns), slow, worst, g.hud.subs if "subs" in g.hud else ""])
func w_ditch(g: Game) -> Array: return (g.war.D.get("approach", {}).get("west ditch", []) as Array).duplicate()
func _call(g: Game) -> bool:
	for e in g.enemies: if e.active() and not e.asleep and e.st == Enemy.S.FIGHT and e.position.distance_to(g.player.position) > 34.0 and g.officers().all(func(m): return m.position.distance_to(e.position) > 27.0): g.art.call_in(e.position, "he"); return true
	return false
func _wart(g: Game, what: String) -> void:
	var p := g.player; var w := g.war; g.hold_input = true; var fr := func(n: int): for i in n: await get_tree().physics_frame
	match what:
		"medic": # a wounded ally, then the officer with a scratch, then the officer on the ground
			for e in g.enemies: e.process_mode = Node.PROCESS_MODE_DISABLED; e.position = Vector3(5, 0, 10)
			for who in [w.men.men[0], g.team.mates[0], p, p]:
				var down: bool = who != p or w.men.healed_n > 2; var h0: int = w.men.healed_n
				if who == p and not down: p.hp = 40.0
				elif who == p: p.hp = 1.0; p.armor = 0; p.hurt_by(w.men.men[1], 999.0) if p.has_method("hurt_by") else p._hit_hard("Test")
				else: who._fall(); who.bleed = 70.0; who.pose = "hurt"
				var t := 0.0
				while t < 45.0 and w.men.healed_n == h0 and not g.over: await get_tree().physics_frame; t += 1.0 / 60.0
				print("WART medic for %s: after %.1f s hp=%s over=%s alive=%s" % ["me" if who == p else who.call_name, t, who.hp, g.over, who.alive()])
		"supp": # the order, and do the heads stay down
			var e: Enemy = null; var r0 := 0
			for x in g.enemies: if x.active() and not x.asleep: x.process_mode = Node.PROCESS_MODE_DISABLED; if e == null or x.position.distance_to(p.position) < e.position.distance_to(p.position): e = x
			var at := e.position; _face(g, at + Vector3(0, 1.0, 0)); g.team.supp_at = at; g.team.supp_t = 14.0; for m in g.friends(): r0 += m.mag; m._look_s = 0.0
			e.process_mode = Node.PROCESS_MODE_INHERIT; var pm := 0.0; var n := 0
			for i in 600: await get_tree().physics_frame; pm = maxf(pm, e.pin); n += int(e.pinned())
			var r1 := 0; for m in g.friends(): r1 += m.mag
			print("WART supp: rounds about %d (less reloads), dist %.0f, pin max %.2f, pinned %d of 600 frames, dead %s" % [r0 - r1, at.distance_to(p.position), pm, n, e.st == Enemy.S.DEAD])
		"shots": # lines that used to end at a box and are free now
			var sp := g.get_world_3d().direct_space_state; var old := 0; var now := 0; var N := 20000
			for i in N:
				var b: Array = GameAssets.level.solids[g._loose_i[randi() % g._loose_i.size()]]; var c := Vector3(randf_range(b[0], b[3]), randf_range(b[1], b[4]), randf_range(b[2], b[5])); var d := Vector3(randfn(0, 1), randfn(0, 0.08), randfn(0, 1)).normalized() * 4.0
				var q := PhysicsRayQueryParameters3D.create(c - d, c + d, Game.LEGS); old += int(not sp.intersect_ray(q).is_empty()); now += int(not g.clear(c - d, c + d))
			print("WART shots at loose boxes: %d of %d met a box, %d meet something now" % [old, N, now])
		"nests": # can one walk out of every nest, every perch and every post again
			for k in w.D.sectors: for q in k.mg + k.foes: var at := Game.on_ground(War.v3(q)); var r := g.find_path(at, War.v3(k.hold)); if r.is_empty() or War.flat(r[-1], War.v3(k.hold)) > 1.0 or not g.walkable(at): print("WART shut in %s %s walkable=%s way=%d" % [k.id, at, g.walkable(at), r.size()])
			for x in g.enemies: x.st = Enemy.S.CUFFED; x.position = Vector3(5, 0, 10); x.process_mode = Node.PROCESS_MODE_DISABLED
			var n := 0
			for s in GameAssets.level.solids: # things that stand in the way although the map says one can walk there
				var gx: float = (s[0] + s[3]) * 0.5; var gz: float = (s[2] + s[5]) * 0.5
				for q in [Vector3(gx, 0, gz), Vector3(lerpf(s[0], s[3], 0.1), 0, gz), Vector3(lerpf(s[0], s[3], 0.9), 0, gz), Vector3(gx, 0, lerpf(s[2], s[5], 0.1)), Vector3(gx, 0, lerpf(s[2], s[5], 0.9))]:
					var y := GameAssets.ground(q); if s[4] > y + 0.05 and s[1] < y + 1.6 and g.walkable(q): n += 1; if n < 30: print("WART in the way: %s at %s ground %.2f" % [s, q, y])
			print("WART in the way %d" % n)
			for a in range(-4, 5): for b in range(-4, 5):
				var at := Game.on_ground(Vector3(98 + a * 0.25, 0, 27 + b * 0.25)); _put(g, at); await fr.call(2); var path := g.find_path(p.position, Vector3(99.8, 0, 18)); var k := 1
				for i in 400:
					await get_tree().physics_frame; while k < path.size() and War.flat(path[k], p.position) < 0.5: k += 1
					if k >= path.size(): break
					_face(g, Vector3(path[k].x, p.cam.global_position.y, path[k].z)); p.move_in = Vector2(0, -1)
				if k < path.size() or path.is_empty(): print("WART caught from %s walkable=%s at %s next %s path=%d" % [at, g.walkable(at), p.position, path[k] if k < path.size() else null, path.size()])
		"path":
			for k in w.sectors.size(): var u := Time.get_ticks_usec(); var q := g.find_path(p.position, w.sectors[k].hold); print("WART path to %s %d points %.1f ms end %.1f" % [w.sectors[k].id, q.size(), (Time.get_ticks_usec() - u) / 1000.0, War.flat(q[-1], w.sectors[k].hold) if q.size() else -1.0])
			var bad := 0; var far := 0
			for s in w.D.sectors: for f in s.foes: if g.find_path(War.v3(f), w.sectors[0].hold).is_empty(): bad += 1
			var u := Time.get_ticks_usec(); for i in 20: g.cover_for(g.team.mates[0], p.position + Vector3(0, 1.6, -60), 9.0)
			print("WART foes without a way: %d; cover search %.1f ms" % [bad, (Time.get_ticks_usec() - u) / 20000.0])
		"walk": # out of the trench along the way the map gives
			for x in g.enemies: x.st = Enemy.S.CUFFED; x.position = Vector3(5, 0, 10); x.process_mode = Node.PROCESS_MODE_DISABLED
			w._queue.clear(); var path := g.find_path(p.position, w.sectors[w.i].hold); var k := 1; var stuck := 0.0; var last := p.position
			for i in 3000:
				await get_tree().physics_frame; while k < path.size() and War.flat(path[k], p.position) < 0.5: k += 1
				if k >= path.size(): break
				_face(g, Vector3(path[k].x, p.cam.global_position.y, path[k].z)); p.move_in = Vector2(0, -1)
				if i % 30 == 29: stuck = stuck + 0.5 if p.position.distance_to(last) < 0.2 else 0.0; last = p.position; if stuck > 1.0: print("WART stuck at %s next %s steep here=%s there=%s walkable=%s ground ahead %.2f" % [p.position, path[k], Game.steep(p.position), Game.steep(path[k]), g.walkable(p.position), GameAssets.ground(p.position + (path[k] - p.position).normalized() * 0.3)]); stuck = 0.0; break
			print("WART walk arrived=%s left %.1f m" % [k >= path.size(), War.flat(p.position, w.sectors[w.i].hold)]); p.move_in = Vector2.ZERO
		"laser": # hold the laser on the trench until the shells come
			_put(g, Vector3(w.sectors[1].hold.x, 0, 199)); p.position.y = GameAssets.ground(p.position); await fr.call(5); p.act("des"); await fr.call(90); var tr: Vector3 = w.sectors[1].hold; var foe := w._living(1).size(); _face(g, tr + Vector3(0, 0.1, 1.5)); p.fire_held = true; var top := 0.0; var t := 0.0
			while g.art.used == 0 and t < 8.0: await get_tree().physics_frame; p.hp = 100; t += 1.0 / 60.0; top = maxf(top, g.art.lock); _face(g, tr + Vector3(0, 0.1, 1.5))
			p.fire_held = false; print("WART laser ok=%s cur=%s after %.1f s lock=%.2f dist=%.0f near=%s shells=%d" % [g.art.used == 1, p.cur, t, top, g.art.dist, g.art.too_near, g.art.shells.size()]); var most := 0
			while g.art.state != "ready": await get_tree().physics_frame; p.hp = 100; p.armor = 4; most = maxi(most, w.dangers.size())
			print("WART shells kills=%d living before %d after %d craters=%d cool=%.0f hp=%.0f" % [g.art.kills, foe, w._living(1).size(), g._craters.size(), g.art.cool, p.hp])
			_face(g, p.position + p.aim_dir() * Vector3(1, 0, 1) * 9.0); g.art.cool = 0.0; p.fire_held = true; await fr.call(300); print("WART near refused=%s used=%d near=%s dist=%.0f" % [g.art.used == 1, g.art.used, g.art.too_near, g.art.dist])
		"mg": # one gun, the player pops up and goes into cover: does it keep firing at the place
			print("WART nests ", w.nests.map(func(n): return [n.sector, n.pos, n.man]), " i=", w.i)
			var q: Dictionary = w.nests.filter(func(n): return n.sector == w.i)[0]; for e in g.enemies: if e != q.man: e.process_mode = Node.PROCESS_MODE_DISABLED; e.position = Vector3(5, 0, 10); e.st = Enemy.S.CUFFED
			for m in g.team.mates: m.position = Vector3(5, 0, 300); m.process_mode = Node.PROCESS_MODE_DISABLED
			var e: Soldier = q.man; for k in 60: _put(g, q.pos + Vector3(randf_range(-15, 15), 0, randf_range(38, 50))); if g.clear(e.eye(), g.player.position + Vector3(0, 1.3, 0)): break
			await fr.call(60); g.grace = 0.0; var r0 := e.rounds; var seen := 0; var sup := 0.0; var h := 0; var hp0 := p.hp + p.armor * 100
			for i in 420: await get_tree().physics_frame; seen += int(e.sees); sup = maxf(sup, p.supp); var hh := p.hp + p.armor * 100; h += int(hh < hp0); p.hp = 100; p.armor = 4; hp0 = 500.0
			print("WART mg open: sees=%d/420 rounds=%d supp=%.2f hits=%d st=%d" % [seen, e.rounds - r0, sup, h, e.st]); r0 = e.rounds; p.prone = true; p.crouched = true; e.sees = false
			var b := StaticBody3D.new(); b.collision_layer = 1; var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(6, 3, 0.5); cs.shape = bx; b.add_child(cs); g.add_child(b); b.position = p.position + Vector3(0, 1.2, -1.2); r0 = e.rounds; sup = 0.0
			for i in 480: await get_tree().physics_frame; sup = maxf(sup, p.supp)
			print("WART mg behind cover: rounds=%d still at the place, hidden=%s reload=%.1f" % [e.rounds - r0, not e.sees, e.reload_t])
			e.pin = 1.6; await fr.call(30); print("WART mg pinned low=%s" % (e.pose == "low")); e.damage(9.0, "head", Vector3.FORWARD); await fr.call(30); print("WART mg gunner dead=%s" % (e.st == Enemy.S.DEAD))
		"scharf":
			var e: Soldier = w._living(w.i).filter(func(x): return x.role == "scharf")[0]; for m in g.team.mates: m.position = Vector3(5, 0, 300); m.process_mode = Node.PROCESS_MODE_DISABLED
			for x in g.enemies: if x != e: x.process_mode = Node.PROCESS_MODE_DISABLED; x.st = Enemy.S.CUFFED
			for k in 60: _put(g, e.position + Vector3(randf_range(-20, 20), 0, randf_range(50, 75))); if g.clear(e.eye(), g.player.position + Vector3(0, 1.5, 0)): break
			g.grace = 0.0; e.asleep = false; e.process_mode = Node.PROCESS_MODE_INHERIT; var first := -1.0; var top := 0.0; var h := 0; var gl := 0; var hp0 := p.hp + p.armor * 100
			for i in 1800:
				await get_tree().physics_frame; top = maxf(top, e.aim_k); gl = maxi(gl, w.glints.size()); if e.rounds > 0 and first < 0.0: first = i / 60.0
				var hh := p.hp + p.armor * 100; h += int(hh < hp0); p.hp = 100; p.armor = 4; hp0 = 500.0
			print("WART scharf perch y=%.1f sees=%s first shot %.1f s rounds=%d hits=%d aim=%.2f glints=%d clear=%s" % [e.position.y, e.sees, first, e.rounds, h, top, gl, g.clear(e.eye(), p.head())])
		"gren":
			var e: Soldier = null; for x in w._living(w.i): if x.role == "gren": e = x
			for x in g.enemies: if x != e: x.process_mode = Node.PROCESS_MODE_DISABLED; x.st = Enemy.S.CUFFED
			_put(g, e.position + Vector3(0, 0, 18)); g.grace = 0.0; e.asleep = false; e.process_mode = Node.PROCESS_MODE_INHERIT; e._enter_fight(0.2, p.position); e.lost_t = 2.0; e.sees = false; e._gren_cd = 0.0; e.last_seen = p.position; e._throw(p.position, 18.0); var most := 0; var hit0 := p.hp + p.armor; var bpos := Vector3.ZERO
			for i in 260: await get_tree().physics_frame; most = maxi(most, w.dangers.size()); if not w._tracked.is_empty() and w._tracked[0].has("b") and is_instance_valid(w._tracked[0].b): bpos = w._tracked[0].b.global_position
			print("WART gren landed %.1f m off, warned=%d, armour/hp %s -> %s" % [War.flat(bpos, p.position), most, hit0, p.hp + p.armor])

# ---------- the grey room: one behaviour of the enemies at a time ----------
func _gray_room(m: Node, foes: Array, start: Array) -> Game:
	var S := [[-3, 0, 0, 37, 3, 0.4], [-3, 0, 39.6, 37, 3, 40], [-3, 0, 0, -2.6, 3, 40], [36.6, 0, 0, 37, 3, 40], [8, 0, 10, 10.4, 1.25, 11], [16, 0, 8, 17, 2.6, 11], [23, 0, 11, 25.5, 1.25, 12], [4, 0, 16, 5, 2.6, 19], [12, 0, 17, 15, 1.25, 18], [20, 0, 17, 21, 2.6, 20], [28, 0, 17, 31, 1.25, 18], [14, 0, 25, 20, 2.6, 25.6], [7, 0, 26, 9, 1.25, 27], [27, 0, 24, 28, 2.6, 28]]
	S = S.map(func(s): return s + ["wall"]); var nx := 41; var nz := 41; var rgb := []; rgb.resize(nx * nz * 6); rgb.fill(0.35)
	GameAssets.level_name = "grau"; GameAssets.gold = false; GameAssets.level = {"gray": true, "rooms": {}, "doors": [], "glass": [], "lamps": [], "solids": S, "mats": {}, "grid": [161, 161], "h": 3.0, "yard": true, "probes": {"x0": -3, "z0": 0, "step": 1, "nx": nx, "nz": nz, "rgb": rgb}}
	GameAssets._p = GameAssets.level.probes; GameAssets._probe = PackedFloat32Array(rgb); GameAssets._off = PackedFloat32Array(); GameAssets._h = PackedFloat32Array(); GameAssets._vis = PackedFloat32Array(); GameAssets._make_dim()
	m.mission = {"id": "grau", "raw": true, "map": "grau", "title": "Grauer Raum", "kind": "Test", "goals": [], "start": start, "enemies": foes.map(func(f): return {"kind": f[2], "weapon": f[3], "pos": [f[0], f[1], 180], "courage": f[4]}), "hostages": [], "objects": []}
	Game.daytime = 1; Loadout.kit.team = "0"; await m.play(); var g: Game = m.game; g.hold_input = true; g.player.hp = 1e9; g.player.torch_on = false; g.grace = 0.0
	await get_tree().physics_frame
	return g
func _wake(g: Game) -> void:
	for e in g.enemies: e.fake = false; e.relapse = false; e.runs = 0; e.yaw_want = e._yaw_to(g.player.position); e.rotation.y = e.yaw_want; e._enter_fight(0.4, g.player.position)
func _ai(m: Node, what: String) -> void:
	var foes := {"cover": [[9, 7, "guard", "ak", 0.6]], "peek": [[9, 7, "guard", "ak", 0.6]], "pin": [[9, 7, "guard", "ak", 0.6]], "last": [[9, 7, "guard", "ak", 0.6]],
		"tokens": [[6, 7, "guard", "ak", 0.6], [10, 6, "guard", "ak", 0.6], [14, 7, "guard", "ak", 0.6], [19, 7, "shooter", "ak", 0.6], [24, 8, "guard", "ak", 0.6], [29, 9, "guard", "ak", 0.6]],
		"flank": [[9, 7, "guard", "ak", 0.6], [18, 6, "guard", "ak", 0.6], [24, 8, "shooter", "ak", 0.6], [28, 8, "guard", "ak", 0.6]]}
	var g: Game = await _gray_room(m, foes[what], [17, 22, 0] if what != "flank" else [13.5, 19.6, 0]); var p := g.player; _wake(g); var e: Enemy = g.enemies[0]
	var fr := func(n: int): for i in n: await get_tree().physics_frame
	match what:
		"cover":
			var t := 0.0
			while t < 8.0 and not (e.tac == "hide"): await get_tree().physics_frame; t += 1.0 / 60.0
			await fr.call(20); print("AI cover ok=%s after %.1f s, line of sight=%s at %s" % [e.tac in ["hide", "pop"] and not g.clear(p.head(), e.position + Vector3(0, 1.05, 0)), t, g.clear(p.head(), e.position + Vector3(0, 1.05, 0)), e.position])
		"peek":
			var seq := []; var hot := 0; var low := 0; var last := ""
			for i in 1500:
				await get_tree().physics_frame; if e.tac != last: last = e.tac; seq.append(last)
				hot = e.rounds
				if e.pose == "low" and not g.clear(p.head(), e.eye()): low += 1
			print("AI peek ok=%s times up=%d share hidden=%.2f %s" % [seq.count("pop") >= 3 and hot > 0 and low > 300, seq.count("pop"), low / 1500.0, str(seq)])
		"pin":
			while e.tac != "hide": await get_tree().physics_frame
			await fr.call(30); var up := 0; var n := 0; var pops := 0; var aft := -1.0; var top := 0.0
			for i in 300:
				await get_tree().physics_frame; if i % 8 == 0: var to := e.position + Vector3(randf_range(-0.7, 0.7), 1.75, 0); g.bullet(p.head(), (to - p.head()).normalized(), null)
				if i > 60: n += 1; up += int(g.clear(p.head(), e.eye())); pops += int(e.tac == "pop"); top = maxf(top, e.pin)
			for i in 900: await get_tree().physics_frame; if e.tac == "pop": aft = i / 60.0; break
			print("AI pin ok=%s under fire: seen %d of %d ticks, pops=%d, pin=%.2f; up again after %.1f s" % [up == 0 and pops == 0 and aft > 0.0, up, n, pops, top, aft])
		"last":
			await fr.call(60); var old := p.position; e.sees = false; p.position = Vector3(29.5, 0.02, 27); p._pp = p.position; p._pc = p.position; var a := 0.0; var b := 0.0; var n := 0; var r0 := e.rounds; var blind := 0
			for i in 420:
				await get_tree().physics_frame; if i > 20 and e.sees: break
				if i > 40: n += 1; a += absf(angle_difference(e.rotation.y, e._yaw_to(old))); b += absf(angle_difference(e.rotation.y, e._yaw_to(p.position))); blind = e.rounds - r0
			print("AI last ok=%s off the old spot %.2f rad, off the new one %.2f rad, thinks he is %.1f m from the old spot, rounds fired there=%d" % [n > 100 and a / n < 0.15 and b / n > 0.25, a / maxi(1, n), b / maxi(1, n), e.last_seen.distance_to(old), blind])
		"tokens":
			var most := 0; var who := {}; var at := {}; var amm := {}
			for i in 2400:
				await get_tree().physics_frame
				for q in g.enemies: if q.burst != amm.get(q, 0): if q.burst < int(amm.get(q, 0)) or int(amm.get(q, 0)) == 0: at[q] = i; who[q] = int(who.get(q, 0)) + 1
				for q in g.enemies: amm[q] = q.burst
				most = maxi(most, g.enemies.filter(func(q): return at.has(q) and i - int(at[q]) < 20).size())
			print("AI tokens ok=%s most at once=%d of 6, had a turn=%d" % [most <= int(Game.D.tokens) and who.size() >= 4, most, who.size()])
		"flank":
			await fr.call(60); p.crouched = true; p.position.z = 18.9; p._pp = p.position; p._pc = p.position; await fr.call(30); var one: Enemy = null; var best := 0.0; var busy := 0; var t0 := -1.0; var seen_at := -1.0; var r1 := 0
			for i in 2400:
				await get_tree().physics_frame
				if g.flanker and one != g.flanker: one = g.flanker; t0 = i / 60.0; for q in g.enemies: if q != one: r1 += q.rounds
				if one:
					var o := Vector3.ZERO; var k := 0
					for q in g.enemies: if q != one: o += q.position - p.position; k += 1
					o /= k; var v := one.position - p.position; best = maxf(best, absf(angle_difference(atan2(o.x, o.z), atan2(v.x, v.z)))); busy = -r1; for q in g.enemies: if q != one: busy += q.rounds
					if one.sees and seen_at < 0.0: seen_at = i / 60.0
				if seen_at > 0.0: break
			print("AI flank ok=%s starts after %.1f s, comes from %.0f degrees off, sees him after %.1f s, others fired %d rounds" % [best > 0.9 and busy > 0, t0, rad_to_deg(best), seen_at, busy])

func _frames(n: int) -> void: for i in n: await get_tree().physics_frame
## dev: every first and second weapon of the war: build, numbers, fire, reload, aim, swap
func _gunsweep(g: Game) -> void:
	var p := g.player; g.hold_input = true; p.hp = 1e9; g.grace = 1e9
	var first: Array = Loadout.war_rows(false)[0][2]; var second: Array = Loadout.war_rows(true)[0][2]
	for i in first.size():
		Loadout.kit.w_a = first[i][0]; Loadout.kit.w_b = second[i % second.size()][0]
		for q in ["wa_optic", "wb_optic"]: Loadout.kit[q] = ["iron", "dot", "holo", "x2", "x4"][i % 5]
		Loadout.kit.wa_grip = ["none", "vert", "angle"][i % 3]; Loadout.kit.wa_laser = ["none", "laser"][i % 2]; Loadout.kit.wa_mag = ["std", "big"][i % 2]
		for sl in ["rifle", "smg"]:
			p.held[sl] = Loadout.held_of(sl); p.W[sl] = Loadout.stats(sl, p._of(sl)); p.guns[sl] = {"n": int(p.W[sl].mag), "mags": int(p.W[sl].mags) - 1}; p._make(sl)
		p.set_zoom(1)
		for sl in ["rifle", "smg"]:
			if p.cur != sl: p._draw(sl); await _frames(40)
			var w: Dictionary = p.W[sl]; p.pitch = 0.1; p.ads = true; await _frames(40); var k: float = p.ads_k
			var n0: int = p.guns[sl].n
			for j in 5: p.fire_held = true; await _frames(12); p.fire_held = false; await _frames(3)
			if w.has("v0"): p.measure(); await _frames(45)
			var n1: int = p.guns[sl].n; var long := p.long_gun(); var sw := p.sway_amp()
			p.act("reload"); var rl: bool = p.reload_t > 0.0; await _frames(int(float(p.reload_len) * 60) + 20)
			print("GUN %s %s ads=%.1f shot %d>%d reload=%s after=%d/%d long=%s zoom=%.0f sway=%.4f sup=%s" % [sl, p.held[sl].gun, k, n0, n1, rl, p.guns[sl].n, p.guns[sl].mags, long, w.zoom, sw, w.suppressed])
			p.ads = false
		p.act("swap"); await _frames(40); print("SWAP -> ", p.cur)
	p.act("des"); await _frames(40); p.act("des"); await _frames(40); print("DES back ", p.cur)
func _take_one(g: Game, q: Dictionary) -> bool:
	var ok := g.player.take_gun(q); await _frames(45); return ok
## dev: ammunition and guns off the ground, for every weapon the enemy has
func _taketest(g: Game) -> void:
	var p := g.player; g.hold_input = true; p.hp = 1e9; g.grace = 1e9; for e in g.enemies: e.process_mode = Node.PROCESS_MODE_DISABLED
	await _frames(20); var fails := 0
	var check := func(ok: bool, what: String): if not ok: fails += 1; print("FAIL ", what)
	for kind in Game.T.enemy_guns:
		var start := {}; for sl in p.held: start[sl] = p.held[sl].duplicate()
		for sl in p.held: p.guns[sl] = {"n": int(p.W[sl].mag), "mags": int(p.W[sl].mags) - 1}
		g.props.guns.clear()
		var at := Game.on_ground(p.position + Vector3(0, 0, -1.2).rotated(Vector3.UP, p.yaw))
		# all full: nothing is used up
		g.props.lay(kind, at); var q: Dictionary = g.props.guns[-1]; await _frames(5); check.call(int(q.get("ammo", 1)) == 1, kind + " eaten while full")
		p.guns.smg.mags = 2; await _frames(5); var tot := 0; for sl in p.held: tot += p.guns[sl].mags
		check.call(q.get("ammo", 1) == 0 and tot == 19 - 1 - 0 or q.get("ammo", 1) == 0, kind + " ammo")
		var m1: int = p.guns.smg.mags; await _frames(5); check.call(p.guns.smg.mags == m1, kind + " ammo twice")
		p.pitch = -0.6; var u := p.take_use(); check.call(not u.is_empty() and is_same(u.o, q), kind + " no use button")
		var before := p.cur; var had := {}; for sl in p.held: had[sl] = [p.held[sl].gun, p.guns[sl].n, p.guns[sl].mags]
		p.reload_t = 0.5; check.call(not p.take_gun(q), kind + " taken while reloading"); p.reload_t = 0.0
		check.call(await _take_one(g, q), kind + " take")
		var sl: String = p.cur; var key := Loadout.key_of(kind)
		check.call(p.held[sl].gun == key, kind + " held " + str(p.held[sl])); check.call(p.guns[sl].n >= 1 and p.guns[sl].n <= int(p.W[sl].mag) and p.guns[sl].mags >= 1, kind + " rounds " + str(p.guns[sl]))
		var got := [p.guns[sl].n, p.guns[sl].mags]; var label: String = u.get("t", "")
		p.ads = true; await _frames(30); p.fire_held = true; await _frames(10); p.fire_held = false; p.ads = false; await _frames(5); check.call(p.guns[sl].n < got[0], kind + " does not fire")
		var old: Dictionary = g.props.guns[-1]; check.call(old.has("own") and old.own.gun == had[sl][0], kind + " old one not laid down")
		check.call(g.props.gun_for(g.enemies[0], 999.0).is_empty(), kind + " enemy could grab his gun")
		check.call(g.props.loose().is_empty(), kind + " mates could collect")
		var left := [p.guns[sl].n, p.guns[sl].mags]
		await _frames(45); check.call(await _take_one(g, old), kind + " take back")
		check.call(p.held[sl].gun == had[sl][0] and p.guns[sl].n == had[sl][1] and p.guns[sl].mags == had[sl][2] and p.held[sl] == start[sl], kind + " back wrong %s %s want %s" % [p.held[sl], p.guns[sl], had[sl]])
		# the stranger's gun lies there again, with what was left in it
		var again: Dictionary = g.props.guns[-1]; check.call(again.has("own") and again.n == left[0] and again.mags == left[1], kind + " laid %s want %s" % [again.get("n"), left])
		print("TAKE %-10s slot=%-6s %s %s [%s] from=%s" % [kind, sl, got, p.W[sl].name, label, before])
		if p.cur != "rifle": p._draw("rifle"); await _frames(45)
	# with the second weapon in hand the second one is swapped, the first stays
	g.props.guns.clear(); p._draw("smg"); await _frames(45); g.props.lay("ak", Game.on_ground(p.position + Vector3(0, 0, -1.2).rotated(Vector3.UP, p.yaw))); await _frames(40); var first: Dictionary = p.held.rifle.duplicate(); await _take_one(g, g.props.guns[0]); check.call(p.cur == "smg" and p.held.smg.gun == "ostgewehr" and p.held.rifle == first, "take into smg %s %s" % [p.cur, p.held]); await _take_one(g, g.props.guns[-1]); p._draw("rifle"); await _frames(45)
	# supply box fills whatever he carries
	g.props.guns.clear(); g.props.lay("mg", Game.on_ground(p.position + Vector3(0, 0, -1.2).rotated(Vector3.UP, p.yaw))); await _frames(3); await _take_one(g, g.props.guns[0])
	var box := {"used": false}; p.guns[p.cur].n = 0; p.guns[p.cur].mags = 0; g.war.on_use({"k": "supply", "o": box}); check.call(p.guns[p.cur].n == int(p.W[p.cur].mag) and p.guns[p.cur].mags == 6, "supply %s" % [p.guns[p.cur]])
	# by the button, held down
	g.props.guns.clear(); g.props.lay("sr", Game.on_ground(p.position + Vector3(0, 0, -1.0).rotated(Vector3.UP, p.yaw))); await _frames(40); p.pitch = -0.9; await _frames(5); print("BTN ", g.use.get("t"), " ", g.hud.btn.has("use")); g.use_held = true; await _frames(90); g.use_held = false; await _frames(30); check.call(p.held.rifle.gun == "sr" and p.cur == "rifle" and p.long_gun(), "button sr " + str(p.held.rifle))
	# a gun a man really dropped
	g.props.guns.clear(); var e: Enemy = g.enemies.filter(func(x): return x.weapon != null)[0]; e.process_mode = Node.PROCESS_MODE_INHERIT; var kd: String = e.info.weapon; e.damage(99.0, "head", Vector3(0, 0, -1)); await _frames(90)
	check.call(g.props.guns.size() >= 1, "no drop")
	if g.props.guns.size() >= 1:
		var d: Dictionary = g.props.guns[-1]; _put(g, Game.on_ground(d.pos + Vector3(0, 0, 1.0))); p.yaw = 0.0; p.pitch = -0.8; p.guns.rifle.mags = 1; await _frames(20)
		print("DROP ", kd, " ammo=", d.get("ammo", 1), " use=", g.use.get("t"), " mags=", p.guns.rifle.mags)
		check.call(await _take_one(g, d), "take dropped"); print("HELD ", p.cur, " ", p.held[p.cur].gun, " ", p.guns[p.cur])
	print("TAKETEST fails=", fails)
