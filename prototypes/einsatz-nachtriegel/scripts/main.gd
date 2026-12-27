# PROTOTYPE - NOT FOR PRODUCTION
extends Node3D
## Title, briefing, pause, options and debriefing around the mission.

var ui: CanvasLayer
var page: Control
var game: Game
var bg: Node3D
var mission := {}
var missions: Array = []
var best := {}
var level := 1
var quality := 1
var t := 0.0
var _cam: Camera3D
var F: Font
var FM: Font
const INK := Color(0.93, 0.95, 0.96)
const AMB := Color(0.98, 0.76, 0.42)

func _ready() -> void:
	get_tree().set_auto_accept_quit(true); get_tree().quit_on_go_back = false
	F = load("res://assets/fonts/BarlowCondensed-SemiBold.ttf"); FM = load("res://assets/fonts/BarlowCondensed-Medium.ttf")
	add_child(Sfx.new()); Game.load_tuning(); GameAssets.load_level()
	missions = Missions.all(); mission = missions[0]
	var c := ConfigFile.new()
	if c.load("user://settings.cfg") == OK: Game.sens = c.get_value("s", "sens", 1.0); quality = c.get_value("s", "quality", 1); GameAssets.bright = c.get_value("s", "bright", 1.0); Game.supp = c.get_value("s", "supp", true); level = c.get_value("s", "level", 1); best = c.get_value("s", "best", {})
	_apply_quality()
	ui = CanvasLayer.new(); ui.layer = 20; add_child(ui)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bot="): var b := Node.new(); b.set_script(load("res://dev/bot.gd")); b.set("job", a.substr(6)); add_child(b)
	title()

func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_GO_BACK_REQUEST:
		if game and not game.over and not get_tree().paused: pause()
		elif game == null: get_tree().quit()
	elif w == NOTIFICATION_APPLICATION_PAUSED or w == NOTIFICATION_APPLICATION_FOCUS_OUT:
		if game and not game.over and not get_tree().paused and OS.has_feature("mobile"): pause()

func _apply_quality() -> void:
	var v := get_viewport(); v.scaling_3d_scale = [0.55, 0.75, 1.0][quality]; v.msaa_3d = Viewport.MSAA_DISABLED if quality == 0 else Viewport.MSAA_2X
	Engine.max_fps = 0 if quality == 0 else 60 # "Flüssig" follows the screen, 90 or 120 Hz

func _save() -> void:
	var c := ConfigFile.new(); c.set_value("s", "sens", Game.sens); c.set_value("s", "quality", quality); c.set_value("s", "bright", GameAssets.bright); c.set_value("s", "supp", Game.supp); c.set_value("s", "level", level); c.set_value("s", "best", best); c.save("user://settings.cfg")

func _process(dt: float) -> void:
	t += dt
	if _cam and bg: _cam.position = Vector3(5.6 + sin(t * 0.07) * 0.9, 1.75, 24.2 + cos(t * 0.05) * 0.3); _cam.look_at(Vector3(2.6 + sin(t * 0.07) * 0.4, 1.75, 16)); _cam.rotation.z = 0

func _backdrop() -> void:
	if bg: return
	GameAssets.load_level("villa")
	bg = Node3D.new(); add_child(bg); bg.add_child(GameAssets.make_env()); bg.add_child(GameAssets.build_villa())
	for d in GameAssets.level.doors: if d.id == "d0": var q: Node3D = load("res://assets/models/door.glb").instantiate(); GameAssets.dress(q); q.position = Vector3(1.73, 0.014, 16); bg.add_child(q); GameAssets.set_probe(q, Vector3(0.35, 0.24, 0.16))
	_cam = Camera3D.new(); _cam.fov = 58; bg.add_child(_cam); _cam.current = true
	var r := Game.new(); r._make_rain(); var rp: GPUParticles3D = r._rain; r.remove_child(rp); r.free(); bg.add_child(rp); rp.position = Vector3(4, 5.4, 21.4)
	Sfx.loop("rain", -9.0); Sfx.loop("room", -60.0); Sfx.loop("tension", -20.0)

func _clear() -> void: 
	if page: page.queue_free()
	page = Control.new(); page.set_anchors_preset(Control.PRESET_FULL_RECT); ui.add_child(page)

func _shade(a0: float, a1: float) -> void:
	var r := TextureRect.new(); var g := Gradient.new(); g.set_color(0, Color(0.01, 0.015, 0.02, a0)); g.set_color(1, Color(0.01, 0.015, 0.02, a1)); var gt := GradientTexture2D.new(); gt.gradient = g; gt.fill_to = Vector2(1, 0); r.texture = gt; r.set_anchors_preset(Control.PRESET_FULL_RECT); r.stretch_mode = TextureRect.STRETCH_SCALE; page.add_child(r)

func _box(x: float, y: float, w: float, sep := 14) -> VBoxContainer:
	var b := VBoxContainer.new(); b.position = Vector2(x, y); b.custom_minimum_size.x = w; b.size.x = w; b.add_theme_constant_override("separation", sep); page.add_child(b); return b

func _lab(p: Node, s: String, sz: int, col := INK, f: Font = null, w := 0.0) -> Label:
	var l := Label.new(); l.text = s; l.add_theme_font_override("font", f if f else F); l.add_theme_font_size_override("font_size", sz); l.add_theme_color_override("font_color", col); l.add_theme_constant_override("line_spacing", 0)
	if w > 0: l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.custom_minimum_size.x = w
	p.add_child(l); return l

func _btn(p: Node, s: String, cb: Callable, main := false, w := 330.0) -> Button:
	var b := Button.new(); b.text = s; b.custom_minimum_size = Vector2(w, 68); b.focus_mode = Control.FOCUS_NONE; b.add_theme_font_override("font", F); b.add_theme_font_size_override("font_size", 30); b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	for st in ["normal", "hover", "pressed"]:
		var x := StyleBoxFlat.new(); x.content_margin_left = 24; x.content_margin_right = 24; x.set_corner_radius_all(4)
		x.bg_color = (AMB if main else Color(0.10, 0.13, 0.16, 0.86)); if st == "pressed": x.bg_color = x.bg_color.lightened(0.18)
		b.add_theme_stylebox_override(st, x); b.add_theme_color_override("font_%scolor" % ("" if st == "normal" else st + "_"), Color(0.08, 0.06, 0.03) if main else INK)
	b.pressed.connect(func(): Sfx.ui("dry", -10.0); cb.call()); p.add_child(b); return b

func _left() -> float:
	if OS.has_feature("mobile"): return maxf(84.0, DisplayServer.get_display_safe_area().position.x * get_viewport().get_visible_rect().size.x / DisplayServer.window_get_size().x + 40.0)
	return 84.0

func title() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; _backdrop(); _clear(); _shade(0.88, 0.0)
	var b := _box(_left(), 120, 520); _lab(b, "Einsatz\nNachtriegel", 100).add_theme_constant_override("line_spacing", -26)
	_lab(b, "Du gehst allein rein. Kein zweiter Versuch.", 27, Color(INK, 0.75), FM); var s := Control.new(); s.custom_minimum_size.y = 14; b.add_child(s)
	_btn(b, "Einsätze", select, true); _btn(b, "Einstellungen", func(): options(title))

func select() -> void:
	_clear(); _shade(0.94, 0.72); var x := _left(); var h := HBoxContainer.new(); h.position = Vector2(x, 44); h.add_theme_constant_override("separation", 40); page.add_child(h)
	_lab(h, "Einsätze", 62); var bk := _btn(h, "Zurück", title, false, 160); bk.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var g := GridContainer.new(); g.columns = 3; g.position = Vector2(x, 146); g.add_theme_constant_override("h_separation", 16); g.add_theme_constant_override("v_separation", 16); page.add_child(g)
	var w: float = minf(470.0, (get_viewport().get_visible_rect().size.x - x * 2.0 - 32.0) / 3.0)
	for m in missions: _card(g, m.title, m.kind, "Beste Note %d" % best[m.id] if best.has(m.id) else "Noch nicht geschafft", w, func(): mission = m; briefing())
	_card(g, "Zufallseinsatz", "Jedes Mal anders", "Beste Note %d" % best.zufall if best.has("zufall") else "Ort, Ziele und Gegner gemischt", w, func(): mission = Missions.random(level); briefing())

func _card(p: Node, t1: String, t2: String, t3: String, w: float, cb: Callable) -> void:
	var b := _btn(p, "", cb, false, w); b.custom_minimum_size.y = 196; var v := VBoxContainer.new(); v.set_anchors_preset(Control.PRESET_FULL_RECT); v.offset_left = 24; v.offset_top = 20; v.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_theme_constant_override("separation", 4); b.add_child(v)
	_lab(v, t2, 23, AMB, FM); _lab(v, t1, 42); _lab(v, t3, 24, Color(INK, 0.65), FM)

func briefing() -> void:
	_clear(); _shade(0.94, 0.55); var x := _left(); var b := _box(x, 56, 640, 12)
	_lab(b, mission.kind, 25, AMB); _lab(b, mission.title, 62)
	for s in mission.brief: _lab(b, s, 26, Color(INK, 0.86), FM, 640)
	var rnd: bool = mission.id == "zufall"
	if rnd:
		var r := HBoxContainer.new(); r.add_theme_constant_override("separation", 12); b.add_child(r)
		for i in 3: _btn(r, ["Leicht", "Normal", "Schwer"][i], func(): level = i; _save(); mission = Missions.random(level); briefing(), level == i, 150)
	_btn(b, "Schalldämpfer: " + ("an" if Game.supp else "aus"), func(): Game.supp = not Game.supp; _save(); briefing(), false, 330).size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_lab(b, "Leise Schüsse, etwas weniger Wucht" if Game.supp else "Volle Wucht, aber jeder Schuss löst Alarm aus", 23, Color(INK, 0.62), FM)
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 14); b.add_child(h); _btn(h, "Zugriff", play, true, 240); _btn(h, "Zurück", select, false, 200)
	if rnd: _btn(h, "Neu mischen", func(): mission = Missions.random(level); briefing(), false, 220)
	var c := _box(x + 760, 100, 560, 9); _lab(c, "Auftrag", 30, AMB)
	for s in Missions.goal_text(mission): _lab(c, s, 26, INK, FM, 560)
	var q := Control.new(); q.custom_minimum_size.y = 12; c.add_child(q); _lab(c, "So gehst du vor", 30, AMB)
	for s in ["Spähen: unter der Tür durchsehen, bevor du öffnest", "Rufen: wer überrascht ist, gibt eher auf", "Joystick ganz nach vorn: rennen, aber lauter", "Kopf und Rumpf schalten sofort aus, Westen halten mehr"]: _lab(c, s, 26, INK, FM, 560)

func options(back: Callable) -> void:
	_clear(); _shade(0.94, 0.7); var b := _box(_left(), 50, 640, 12); _lab(b, "Einstellungen", 62)
	var l := _lab(b, "", 27, INK, FM); var up := func(): l.text = "Umsehen: Empfindlichkeit %d %%" % roundi(Game.sens * 100)
	up.call(); var s := HSlider.new(); s.min_value = 0.3; s.max_value = 2.5; s.step = 0.05; s.value = Game.sens; s.custom_minimum_size = Vector2(560, 56); s.value_changed.connect(func(v): Game.sens = v; up.call()); b.add_child(s)
	var l2 := _lab(b, "", 27, INK, FM); var up2 := func(): l2.text = "Helligkeit %d %%" % roundi(GameAssets.bright * 100)
	up2.call(); var s2 := HSlider.new(); s2.min_value = 0.7; s2.max_value = 2.2; s2.step = 0.05; s2.value = GameAssets.bright; s2.custom_minimum_size = Vector2(560, 48); s2.value_changed.connect(func(v): GameAssets.set_bright(v); up2.call()); b.add_child(s2)
	_lab(b, "Grafik", 27, INK, FM); var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 12); b.add_child(h)
	for i in 3: _btn(h, ["Flüssig", "Ausgewogen", "Scharf"][i], func(): quality = i; _apply_quality(); options(back), quality == i, 178)
	_btn(b, "Fertig", func(): _save(); back.call())

func play() -> void:
	_clear(); _shade(1, 1); var l := _lab(_box(_left(), 320, 500), "Anfahrt …", 44); l.add_theme_color_override("font_color", AMB)
	await get_tree().process_frame; await get_tree().process_frame
	if game: game.queue_free(); await get_tree().process_frame
	if bg: bg.queue_free(); bg = null; _cam = null; await get_tree().process_frame
	game = Game.new(); add_child(game); game.start(mission); game.ended.connect(debrief); game.hud.pause_pressed.connect(pause)
	page.queue_free(); page = null

func opts() -> void: options(title)
func pause() -> void:
	if game == null or game.over: return
	game.hud.release_all(); get_tree().paused = true; ui.process_mode = Node.PROCESS_MODE_ALWAYS; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; _pause_page()

func _pause_page() -> void:
	_clear(); _shade(0.9, 0.6); var b := _box(_left(), 130, 500); _lab(b, "Pause", 62)
	_btn(b, "Weiter", func(): page.queue_free(); page = null; get_tree().paused = false; if not game.hud.touch: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED, true); _btn(b, "Einstellungen", func(): options(_pause_page))
	_btn(b, "Einsatz neu starten", func(): get_tree().paused = false; play()); _btn(b, "Einsatz abbrechen", func(): get_tree().paused = false; game.queue_free(); game = null; Sfx.stop_loops(); _backdrop(); select())

func debrief(r: Dictionary) -> void:
	if r.won: best[mission.id] = mini(r.grade, best.get(mission.id, 9)); _save()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; Sfx.stop_loops(); Sfx.loop("rain", -16.0); _clear(); _shade(0.96, 0.8); var x := _left(); var b := _box(x, 80, 560, 10)
	_lab(b, "Einsatz erfolgreich" if r.won else "Einsatz gescheitert", 62, INK if r.won else Color(0.95, 0.42, 0.32))
	if r.won:
		_lab(b, "Note %d" % r.grade, 104, AMB); _lab(b, ["", "Sehr gut", "Gut", "Befriedigend", "Ausreichend", "Mangelhaft", ""][r.grade] + ", %d von 100 Punkten" % r.total, 28, Color(INK, 0.8), FM)
	else: _lab(b, r.why, 30, Color(INK, 0.85), FM, 540); _lab(b, "Es gibt keinen Kontrollpunkt. Der Einsatz beginnt von vorn.", 25, Color(INK, 0.65), FM, 540)
	var sp := Control.new(); sp.custom_minimum_size.y = 12; b.add_child(sp); var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 14); b.add_child(h); _btn(h, "Noch einmal", play, true, 250); _btn(h, "Einsätze", func(): game.queue_free(); game = null; _backdrop(); select(), false, 200)
	var g := GridContainer.new(); g.columns = 3; g.position = Vector2(x + 680, 96); g.add_theme_constant_override("h_separation", 34); g.add_theme_constant_override("v_separation", 10); page.add_child(g)
	var p: Dictionary = r.points; var rows := [["Festgenommen", "%d von %d" % [r.arrests, r.enemies], p.arrests], ["Ausgeschaltet", str(r.kills), ""], ["Ziele", "%d von %d" % [r.goals.filter(func(q): return q[2]).size(), r.goals.size()], p.goals], ["Eigener Zustand", "", p.self], ["Kein Alarm", "nein" if r.alarm else "ja", p.quiet], ["Unbewaffnete getroffen", str(r.bad), p.bad if r.bad else ""], ["Schüsse", str(r.shots), ""], ["Dauer", "%d:%02d" % [int(r.time) / 60, int(r.time) % 60], ""]]
	for q in rows: _lab(g, q[0], 27, Color(INK, 0.7), FM); _lab(g, q[1], 27, INK, FM); _lab(g, ("%+d" % q[2]) if q[2] is int and r.won else "", 27, AMB)
