# PROTOTYPE - NOT FOR PRODUCTION
extends Node3D
## Title, briefing, pause, options and debriefing around the mission.

## keys that have to work while the game stands still (PC)
class Keys extends Node:
	var cb: Callable
	func _input(ev: InputEvent) -> void: if ev is InputEventKey and ev.pressed and not ev.echo: cb.call(ev)

var ui: CanvasLayer
var page: Control
var game: Game
var bg: Node3D
var mission := {}
var missions: Array = []
var best := {}
var level := 1
var quality := 1
var fps := 1
var t := 0.0
var _cam: Camera3D
var _show: Node3D             ## weapon turning in the armoury
var _slot := "rifle"
var _second := false          ## war tab: the second weapon is on show
var F: Font
var FM: Font
var _bot := false
var _esc := Callable()        ## what Esc does on this page (PC)
const INK := Color(0.93, 0.95, 0.96)
const AMB := Color(0.98, 0.76, 0.42)

func _ready() -> void:
	get_tree().set_auto_accept_quit(true); get_tree().quit_on_go_back = false
	F = load("res://assets/fonts/BarlowCondensed-SemiBold.ttf"); FM = load("res://assets/fonts/BarlowCondensed-Medium.ttf")
	add_child(Sfx.new()); Game.load_tuning(); GameAssets.load_level()
	missions = Missions.all() + Missions.snipers() + Missions.ops(); mission = missions[0]
	var c := ConfigFile.new()
	if c.load("user://settings.cfg") == OK: Game.sens = c.get_value("s", "sens", 1.0); quality = c.get_value("s", "quality", 1); GameAssets.bright = c.get_value("s", "bright", 1.0); Loadout.adopt(c.get_value("s", "kit", {})); level = c.get_value("s", "level", 1); town = c.get_value("s", "town", town); Game.pace = c.get_value("s", "pace", 1.0); Game.foes = c.get_value("s", "foes", 1); fps = c.get_value("s", "fps", 3 if quality == 0 else 1); Beams.level = c.get_value("s", "beams", 2); Hud.blur = c.get_value("s", "blur", 1.0); Game.daytime = c.get_value("s", "daytime", 0); Sfx.voice_vol = c.get_value("s", "voice", 1.0); best = c.get_value("s", "best", {}); Sniper.computer = c.get_value("s", "calc", true)
	_apply_quality()
	ui = CanvasLayer.new(); ui.layer = 20; add_child(ui)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bot="): _bot = true; var b := Node.new(); b.set_script(load("res://dev/bot.gd")); b.set("job", a.substr(6)); add_child(b)
	if _desk(): var k := Keys.new(); k.process_mode = Node.PROCESS_MODE_ALWAYS; k.cb = _key; add_child(k)
	title()

static func _desk() -> bool: return not OS.has_feature("mobile")
## F11 or Alt+Enter: full screen or window. Esc leaves the pause page
func _key(ev: InputEventKey) -> void:
	if ev.physical_keycode == KEY_F11 or ev.alt_pressed and ev.physical_keycode in [KEY_ENTER, KEY_KP_ENTER]:
		var full := DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if full else DisplayServer.WINDOW_MODE_FULLSCREEN); get_viewport().set_input_as_handled()
	elif ev.physical_keycode == KEY_ESCAPE and _esc.is_valid(): get_viewport().set_input_as_handled(); _esc.call()

func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_GO_BACK_REQUEST:
		if game and not game.over and not get_tree().paused: pause()
		elif game == null: get_tree().quit()
	elif w == NOTIFICATION_APPLICATION_PAUSED or w == NOTIFICATION_APPLICATION_FOCUS_OUT:
		if game and not game.over and not get_tree().paused and (OS.has_feature("mobile") or not _bot): pause()

func _apply_quality() -> void:
	var v := get_viewport(); v.scaling_3d_scale = [0.55, 0.75, 1.0][quality]; v.msaa_3d = Viewport.MSAA_DISABLED if quality == 0 else Viewport.MSAA_2X
	GameAssets.quality = quality; RenderingServer.global_shader_parameter_set("detail", 0.0 if quality == 0 else 1.0); get_tree().root.mesh_lod_threshold = [3.0, 1.5, 1.0][quality]
	Engine.max_fps = [30, 60, 90, 120][fps]

func _save() -> void:
	var c := ConfigFile.new(); c.set_value("s", "sens", Game.sens); c.set_value("s", "quality", quality); c.set_value("s", "bright", GameAssets.bright); c.set_value("s", "kit", Loadout.kit); c.set_value("s", "level", level); c.set_value("s", "town", town); c.set_value("s", "pace", Game.pace); c.set_value("s", "foes", Game.foes); c.set_value("s", "fps", fps); c.set_value("s", "beams", Beams.level); c.set_value("s", "blur", Hud.blur); c.set_value("s", "daytime", Game.daytime); c.set_value("s", "voice", Sfx.voice_vol); c.set_value("s", "best", best); c.set_value("s", "calc", Sniper.computer); c.save("user://settings.cfg")

func _process(dt: float) -> void:
	t += dt
	if _show and is_instance_valid(_show): _show.rotation.y = 1.05 + sin(t * 0.45) * 0.55
	if _cam and bg: _cam.position = Vector3(5.6 + sin(t * 0.07) * 0.9, 1.75, 24.2 + cos(t * 0.05) * 0.3); _cam.look_at(Vector3(2.6 + sin(t * 0.07) * 0.4, 1.75, 16)); _cam.rotation.z = 0

func _backdrop() -> void:
	if bg: return
	GameAssets.load_level("villa", Game.daytime == 2)
	bg = Node3D.new(); add_child(bg); bg.add_child(GameAssets.make_env()); bg.add_child(GameAssets.build_villa())
	for d in GameAssets.level.doors: if d.id == "d0": var q: Node3D = load("res://assets/models/door.glb").instantiate(); GameAssets.dress(q); q.position = Vector3(1.73, 0.014, 16); bg.add_child(q); GameAssets.set_probe(q, Vector3(0.35, 0.24, 0.16))
	_cam = Camera3D.new(); _cam.fov = 58; bg.add_child(_cam); _cam.current = true
	if Game.rainy(): var r := Game.new(); r._make_rain(); var rp: GPUParticles3D = r._rain; r.remove_child(rp); r.free(); bg.add_child(rp); rp.position = Vector3(4, 5.4, 21.4)
	Sfx.loop("rain", -9.0 if Game.rainy() else -80.0, not Game.rainy()); Sfx.loop("room", -60.0); Sfx.loop("tension", -20.0)

func _clear() -> void: 
	if page: page.queue_free()
	_esc = Callable()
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
	var b := _box(_left(), 70 if _desk() else 120, 520); _lab(b, "Einsatz\nNachtriegel", 100).add_theme_constant_override("line_spacing", -26)
	_lab(b, "Du gehst allein rein. Kein zweiter Versuch.", 27, Color(INK, 0.75), FM); var s := Control.new(); s.custom_minimum_size.y = 14; b.add_child(s)
	_btn(b, "Einsätze", select, true); _btn(b, "Ausrüstung", func(): armory(title)); _btn(b, "Einstellungen", func(): options(title))
	if _desk(): _btn(b, "Beenden", func(): get_tree().quit())

var _open := false           ## the page of the open world
var town := {"stage": 1, "done": []} ## what has been freed so far, kept only by leaving with the van
var _long := false           ## which list of missions is open
var _big := false            ## missions in several steps
var _war := false            ## the war missions
func select_s() -> void: _long = true; _open = false; _big = false; _war = false; select()
func select_o() -> void: _long = false; _open = false; _big = true; _war = false; select()
func select_c() -> void: _open = true; _war = false; select()
func select_w() -> void: _long = false; _open = false; _big = false; _war = true; select()
func _next_time() -> void:
	Game.daytime = (Game.daytime + 1) % 3; _save(); if bg and GameAssets.gold != (Game.daytime == 2): bg.queue_free(); bg = null; _cam = null; _backdrop()
	select()
func select() -> void:
	_clear(); _shade(0.94, 0.72); var x := _left(); var h := HBoxContainer.new(); h.position = Vector2(x, 44); h.add_theme_constant_override("separation", 40); page.add_child(h)
	h.add_theme_constant_override("separation", 12); _lab(h, "Einsätze", 58)
	for q in [[0, "Zugriff"], [3, "Großeinsatz"], [1, "Scharfschütze"], [2, "Offene Welt"], [4, "Krieg"]]:
		var tb := _btn(h, q[1], func(): _long = q[0] == 1; _open = q[0] == 2; _big = q[0] == 3; _war = q[0] == 4; select(), (4 if _war else 2 if _open else 3 if _big else int(_long)) == q[0], 120 if q[0] == 4 else 164)
		for st in ["normal", "hover", "pressed"]: var tx := tb.get_theme_stylebox(st) as StyleBoxFlat; tx.content_margin_left = 10; tx.content_margin_right = 10
		tb.alignment = HORIZONTAL_ALIGNMENT_CENTER; tb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if not _war: var dt := _btn(h, ["Zeit: Auftrag", "Zeit: Nacht", "Zeit: Abendsonne"][Game.daytime], _next_time, false, 236); dt.alignment = HORIZONTAL_ALIGNMENT_CENTER; dt.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var bk := _btn(h, "Zurück", title, false, 130); bk.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if _war: _war_page(x); return
	if _open: _town_page(x); return
	var g := GridContainer.new(); g.columns = 4 if not _long else 3; g.position = Vector2(x, 146); g.add_theme_constant_override("h_separation", 16); g.add_theme_constant_override("v_separation", 16); page.add_child(g)
	var w: float = minf(470.0, (get_viewport().get_visible_rect().size.x - x * 2.0 - 16.0 * (g.columns - 1)) / g.columns)
	for m in missions: if m.has("spot") == _long and m.has("stages") == _big: _card(g, m.title, m.kind, "Beste Note %d" % best[m.id] if best.has(m.id) else "Noch nicht geschafft", w, func(): mission = m; briefing())
	if _long: _card(g, "Zufallsauftrag", "Jedes Mal anders", "Beste Note %d" % best.zufall_s if best.has("zufall_s") else "Ort, Ziel und Streifen gemischt", w, func(): mission = Missions.random_sniper(level); briefing()); return
	if _big: _card(g, "Zufall", "Jedes Mal anders", "Beste Note %d" % best.zufall_op if best.has("zufall_op") else "Ort, Schritte und Gegner gemischt", w, func(): mission = Missions.random_op(level); briefing()); return
	_card(g, "Zufallseinsatz", "Jedes Mal anders", "Beste Note %d" % best.zufall if best.has("zufall") else "Ort, Ziele und Gegner gemischt", w, func(): mission = Missions.random(level); briefing())

## the quarter from above, the jobs beside it
var _houses: Array = []
const TK := 4.6
func _town_page(x: float) -> void:
	if mission.get("id", "") != "viertel" or mission.level != level or mission.stage != int(town.stage) or mission.jobs.filter(func(j): return j.before).size() != town.done.size(): mission = Missions.city(level, town)
	if _houses.is_empty(): _houses = JSON.parse_string(FileAccess.get_file_as_string("res://assets/level/viertel.json")).houses
	var mp := Control.new(); mp.position = Vector2(x, 146); mp.custom_minimum_size = Vector2(84, 110) * TK; mp.mouse_filter = Control.MOUSE_FILTER_IGNORE; page.add_child(mp)
	mp.draw.connect(func():
		mp.draw_rect(Rect2(Vector2.ZERO, Vector2(84, 110) * TK), Color(0.10, 0.12, 0.14, 0.9))
		for r in _houses: mp.draw_rect(Rect2((r[0] + 3.0) * TK, r[1] * TK, (r[2] - r[0]) * TK, (r[3] - r[1]) * TK), Color(0.27, 0.30, 0.33, 0.55))
		for i in mission.jobs.size():
			var j: Dictionary = mission.jobs[i]; var c := Color(0.6, 0.85, 0.65) if j.before else AMB
			for r in _houses: if absf(j.door[0] - (r[0] + r[2]) * 0.5) < (r[2] - r[0]) * 0.5 + 1.6 and absf(j.door[1] - (r[1] + r[3]) * 0.5) < (r[3] - r[1]) * 0.5 + 1.6: mp.draw_rect(Rect2((r[0] + 3.0) * TK, r[1] * TK, (r[2] - r[0]) * TK, (r[3] - r[1]) * TK), Color(c, 0.30))
			var q := Vector2(j.door[0] + 3.0, j.door[1]) * TK; mp.draw_circle(q, 13.0, c); mp.draw_string(F, q + Vector2(-5, 8), str(i + 1), HORIZONTAL_ALIGNMENT_CENTER, -1, 22, Color(0.06, 0.07, 0.08))
		var v := Vector2(mission.van[0] + 3.0, mission.van[1]) * TK; mp.draw_rect(Rect2(v - Vector2(7, 11), Vector2(14, 22)), Color(0.45, 0.7, 1.0)))
	var b := _box(x + 430, 140, 520, 8); _lab(b, "Das Viertel", 54); _lab(b, "Stufe %d, %d von 6 Häusern frei" % [int(town.stage), town.done.size()], 25, AMB, FM)
	for i in mission.jobs.size(): var j: Dictionary = mission.jobs[i]; var r := HBoxContainer.new(); r.add_theme_constant_override("separation", 14); b.add_child(r); _lab(r, "%d  %s" % [i + 1, j.name], 27, Color(0.6, 0.85, 0.65) if j.before else INK).custom_minimum_size.x = 230; _lab(r, "frei" if j.before else Missions.JOBS[j.type], 26, Color(INK, 0.75), FM)
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 12); b.add_child(h)
	for i in 3: _btn(h, ["Leicht", "Normal", "Schwer"][i], func(): level = i; _save(); select(), level == i, 150)
	var h2 := HBoxContainer.new(); h2.add_theme_constant_override("separation", 12); b.add_child(h2); _btn(h2, "Losfahren", play, true, 230); _btn(h2, "Ausrüstung", func(): armory(select), false, 230)
	var c := _box(x + 990, 150, 420, 9); _lab(c, "So läuft es", 28, AMB)
	for s in ["Die Reihenfolge bestimmst du. Der gelbe Punkt führt zum nächsten Ziel, " + ("die Tab-Taste wechselt es" if _desk() else "Tippen auf die Karte wechselt es"), "Jedes Haus hat eigene Uhren. Sie laufen erst, wenn du dort auffällst", "Fallen Schüsse, kommt nach einer Weile Verstärkung über die Straßen", "Am Einsatzwagen gibt es zweimal Munition, aber keine Heilung", "Abfahren geht jederzeit. Nur dann bleiben befreite Häuser frei. Stirbst du, ist alles seit der Abfahrt verloren"]: _lab(c, s, 24, INK, FM, 420)

func _card(p: Node, t1: String, t2: String, t3: String, w: float, cb: Callable) -> void:
	var b := _btn(p, "", cb, false, w); b.custom_minimum_size.y = 172; var v := VBoxContainer.new(); v.set_anchors_preset(Control.PRESET_FULL_RECT); v.offset_left = 24; v.offset_top = 14; v.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_theme_constant_override("separation", 4); b.add_child(v)
	_lab(v, t2.get_slice(":", 0), 23, AMB, FM); _lab(v, t1, 42); _lab(v, t3, 24, Color(INK, 0.65), FM)

func _war_page(x: float) -> void:
	var g := GridContainer.new(); g.columns = 3; g.position = Vector2(x, 146); g.add_theme_constant_override("h_separation", 16); g.add_theme_constant_override("v_separation", 16); page.add_child(g)
	var w: float = minf(470.0, (get_viewport().get_visible_rect().size.x - x * 2.0 - 32.0) / 3.0)
	for m in Missions.wars(): _card(g, m.title, m.kind, "Beste Note %d" % best[m.id] if best.has(m.id) else "Noch nicht geschafft", w, func(): mission = m; briefing())
	_card(g, "Zufallsgefecht", "Jedes Mal anders", "Beste Note %d" % best.zufall_w if best.has("zufall_w") else "Abschnitte und Gegner gemischt", w, func(): mission = Missions.random_war(level); briefing())

func armory(back: Callable) -> void:
	_clear(); _shade(0.95, 0.86); var x := _left(); var h := HBoxContainer.new(); h.position = Vector2(x, 32); h.add_theme_constant_override("separation", 14); page.add_child(h)
	_lab(h, "Ausrüstung  ", 58)
	for q in [["rifle", "Hauptwaffe"], ["pistol", "Pistole"], ["long", "Präzision"], ["gear", "Gerät"], ["team", "Team"], ["war", "Krieg"]]: _tab(h, q[1], func(): _slot = q[0]; armory(back), _slot == q[0], 150)
	_btn(h, "Fertig", func(): _save(); Loadout.war = false; back.call(), true, 150)
	var war := _slot == "war"; Loadout.war = war; var gun := ("smg" if _second else "rifle") if war else "rifle" if _slot == "long" else _slot # the weapon on show
	Loadout.sniper = _slot == "long"; var side := _slot == "pistol"; var crew := _slot in ["team", "gear"]; var gear := _slot == "gear"; var low := _slot == "rifle"; var b := _box(x, 116 if war else 120 if low else 128, 760, 6 if war else 9 if low else 10); var rh := 52 if war else 58 if low else 68
	var rows: Array = Loadout.GEAR if gear else Loadout.TEAM if crew else Loadout.LONG if _slot == "long" else Loadout.war_rows(_second) if war else (Loadout.SIDE if side else Loadout.MAIN)
	if war:
		if Loadout.is_long(Loadout.now(gun)[gun]): rows = [rows[0]] + Loadout.LONG.slice(1) # a precision rifle has its own glass, muzzle and rest
		var r := HBoxContainer.new(); r.add_theme_constant_override("separation", 8); b.add_child(r); _lab(r, "", 26).custom_minimum_size = Vector2(108, rh)
		for i in 2: _tab(r, ["Erste Waffe", "Zweite Waffe"][i], func(): _second = i == 1; _picked = ""; armory(back), _second == (i == 1), 316).custom_minimum_size.y = rh
	for row in rows:
		var r := HBoxContainer.new(); r.add_theme_constant_override("separation", 8); b.add_child(r); var l := _lab(r, row[1], 26, AMB, FM); l.custom_minimum_size = Vector2(108, rh); l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		var many: bool = row[2].size() > 5
		for oi in row[2].size():
			var o: Array = row[2][oi]
			if many and oi > 0 and oi % 4 == 0: r = HBoxContainer.new(); r.add_theme_constant_override("separation", 8); b.add_child(r); _lab(r, "", 26).custom_minimum_size = Vector2(108, minf(58, rh))
			var tb := _tab(r, o[1], func(): Loadout.kit[row[0]] = o[0]; _save(); _picked = o[1] + (": " + o[2] if o[2] != "" else ""); armory(back), Loadout.kit[row[0]] == o[0], (640.0 - 8.0 * ((4 if many else row[2].size()) - 1)) / (4.0 if many else maxf(3.0, row[2].size())))
			if low or war: tb.custom_minimum_size.y = rh
	if crew:
		_lab(b, _picked, 23, Color(INK, 0.7), FM, 740); _picked = ""
		for q in (["Tränengas füllt einen Raum. Wer keine Maske trägt, hustet, sieht nichts und gibt oft auf.", "Ohne eigene Maske trifft es auch dich. Beim Werfen setzt du sie von selbst auf.", "Lampen lassen sich ausschießen. Im Dunkeln sehen die Gegner nichts und feuern blind um sich.", "Mit der Nachtsicht siehst du sie trotzdem. Lampe und Laser verraten dich.", "Liegende Waffen sichern: Sonst greift jemand danach."] if gear else ["Das Team folgt dir in Reihe, stellt sich an Türen auf und sichert die Ecken.", "Es ruft Verdächtige an, fesselt, wer aufgibt, und schießt nur, wenn einer kämpft.", ("Im Einsatz öffnet H die Befehle, eine Zahl wählt: warten, flankieren, Rücken decken, auf Taser umstellen." if _desk() else "Links oben im Einsatz öffnet TEAM die Befehle: warten, flankieren, Rücken decken, auf Taser umstellen."), "Mit Blick auf eine Tür: mit Blendgranate stürmen oder seitlich öffnen lassen, dann gehst du zuerst.", "Jeder hat Weste, Gewehr und Taser. Leise ist es nur, wenn du mit Schalldämpfer gehst."]): _lab(b, q, 25, Color(INK, 0.85), FM, 740)
	# the weapon itself
	var vw := get_viewport().get_visible_rect().size.x; var w := minf(700.0, vw - x - 800.0); var vc := SubViewportContainer.new(); vc.stretch = true; vc.position = Vector2(x + 790, 120); vc.size = Vector2(w, 300); vc.mouse_filter = Control.MOUSE_FILTER_IGNORE; page.add_child(vc)
	var sv := SubViewport.new(); sv.own_world_3d = true; sv.transparent_bg = true; sv.msaa_3d = Viewport.MSAA_4X; vc.add_child(sv)
	var cam := Camera3D.new(); cam.fov = 26; cam.position = Vector3(0, 0.12, 0.58 if side else 1.32); sv.add_child(cam); cam.look_at_from_position(cam.position, Vector3(0, 0.0, 0)); cam.current = true
	for a in [[-35, -30, 2.2], [20, 150, 1.0], [-10, 70, 0.8]]: var li := DirectionalLight3D.new(); li.rotation_degrees = Vector3(a[0], a[1], 0); li.light_energy = a[2]; sv.add_child(li)
	_show = Node3D.new(); sv.add_child(_show); var g := _figure(sv, cam) if crew else Loadout.build(gun); GameAssets.set_probe(g, Vector3(0.42, 0.44, 0.48)); g.position = Vector3(0, -0.92, 0) if crew else Vector3(0, 0.03, 0.10) if side else Vector3(0, 0.02, 0.19); _show.add_child(g); _show.rotation.y = 1.05
	if crew: vc.size.y = 520; return
	# what it means in numbers
	var st := Loadout.stats(gun); var c := _box(x + 790, 432, w, 6)
	for q in [["Wucht", st.damage * sqrt(st.pellets) / 1.4], ["Kontrolle", 1.05 - st.recoil / 0.052], ["Präzision", 1.0 - st.spread_ads / 0.034 if st.pellets > 1 else 1.0 - st.spread_ads / 0.008], ["Anschlag", (st.ads_t / 11.0)], ["Lautlos", 1.0 - st.noise / 34.5]]:
		var r := HBoxContainer.new(); r.add_theme_constant_override("separation", 12); c.add_child(r); var l := _lab(r, q[0], 23, INK, FM); l.custom_minimum_size.x = 110
		var bar := ProgressBar.new(); bar.max_value = 1.0; bar.step = 0.01; bar.value = clampf(q[1], 0.04, 1.0); bar.show_percentage = false; bar.custom_minimum_size = Vector2(w - 130, 12); bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		for k in [["background", Color(1, 1, 1, 0.12)], ["fill", AMB]]: var sb := StyleBoxFlat.new(); sb.bg_color = k[1]; sb.set_corner_radius_all(3); bar.add_theme_stylebox_override(k[0], sb)
		r.add_child(bar)
	var key: String = Loadout.now(gun)[gun]; var n: int = st.mags - 1
	_lab(c, "1 Schuss, dazu %d Granaten" % n if key == "werfer" else "%d Schuss, dazu %d %s" % [st.mag, n, "Schnelllader" if key == "revolver" else "Füllungen" if key == "shotgun" else "Magazine"], 23, Color(INK, 0.7), FM)
	if war and _picked == "": _picked = "Im Krieg trägst du zwei Waffen deiner Wahl, die Pistole (Reiter „Pistole“) und das Laserzielgerät. Munition und Waffen Gefallener kannst du aufnehmen."
	_lab(c, _picked, 23, Color(INK, 0.7), FM, w); _picked = ""
var _picked := ""
func _figure(_sv: SubViewport, cam: Camera3D) -> Node3D:
	Game.load_tuning(); var m := Person.new(); _show.add_child(m); m.setup("officer"); m.arm(Loadout.issue(), false, Vector3.ZERO); if _slot == "gear": m.wear("gasmask", Loadout.kit.head != "nv"); m.wear("goggles", Loadout.kit.head != "mask")
	m.set_light(Vector3(0.42, 0.44, 0.48)); for i in 40: m.apply(0.05)
	_show.remove_child(m); for q in m.meshes: q.set_instance_shader_parameter("probe", Vector3(0.42, 0.44, 0.48))
	cam.position = Vector3(0, 0.25, 4.3); cam.look_at_from_position(cam.position, Vector3.ZERO); return m

func _tab(p: Node, s: String, cb: Callable, on: bool, w: float) -> Button:
	var b := _btn(p, s, cb, on, w); b.alignment = HORIZONTAL_ALIGNMENT_CENTER; b.add_theme_font_size_override("font_size", 25); b.clip_text = false
	for st in ["normal", "hover", "pressed"]: var x := b.get_theme_stylebox(st) as StyleBoxFlat; x.content_margin_left = 6; x.content_margin_right = 6
	return b

func briefing() -> void:
	if mission.has("war"): _brief_war(); return
	if mission.has("spot"): _brief_long(); return
	_clear(); _shade(0.94, 0.55); var x := _left(); var b := _box(x, 56, 640, 12)
	_lab(b, mission.kind, 25, AMB); _lab(b, mission.title, 62)
	for s in mission.brief: _lab(b, s, 26, Color(INK, 0.86), FM, 640)
	_lab(b, "Abends, tief stehende Sonne" if Game.is_gold(mission) else "Nachts, trocken" if mission.map in GameAssets.DRY else "Nachts, Regen", 24, AMB, FM)
	var rnd: bool = mission.id in ["zufall", "zufall_op"]; var again := func(): mission = Missions.random_op(level) if mission.id == "zufall_op" else Missions.random(level); briefing()
	if rnd:
		var r := HBoxContainer.new(); r.add_theme_constant_override("separation", 12); b.add_child(r)
		for i in 3: _btn(r, ["Leicht", "Normal", "Schwer"][i], func(): level = i; _save(); again.call(), level == i, 150)
	_btn(b, "Ausrüstung", func(): armory(briefing), false, 240).size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_lab(b, "%s mit %s, %s" % [Loadout.label("rifle"), "Kimme" if Loadout.kit.optic == "iron" else Loadout.label("optic"), Loadout.label("pistol")] + (", beide gedämpft" if Loadout.kit.muzzle == "supp" and Loadout.kit.p_muzzle == "supp" and Loadout.kit.rifle != "werfer" and Loadout.kit.pistol != "revolver" else ""), 23, Color(INK, 0.62), FM)
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 14); b.add_child(h); _btn(h, "Zugriff", play, true, 240); _btn(h, "Zurück", select, false, 200)
	if rnd: _btn(h, "Neu mischen", again, false, 220)
	var c := _box(x + 760, 100, 560, 9); _lab(c, "Auftrag", 30, AMB)
	for s in Missions.goal_text(mission): _lab(c, s, 26, INK, FM, 560)
	var q := Control.new(); q.custom_minimum_size.y = 12; c.add_child(q); _lab(c, "So gehst du vor", 30, AMB)
	for s in ["Spähen%s: unter der Tür durchsehen, bevor du öffnest" % (" (V halten)" if _desk() else ""), "Zögert einer: auf ihn zielen und rufen, dann gibt er eher auf", "Lampen ausschießen: im Dunkeln sehen sie nichts, du mit Nachtsicht schon", "Liegende Waffen sichern, sonst greift jemand danach", "Tote und Geiseln über Funk melden: gibt Punkte", "Kopf und Rumpf schalten sofort aus, Westen halten mehr"]: _lab(c, s, 26, INK, FM, 560)

func _brief_long() -> void:
	_clear(); _shade(0.95, 0.7); var x := _left(); var rnd: bool = mission.id == "zufall_s"; var again := func(): mission = Missions.random_sniper(level); briefing()
	var b := _box(x, 24 if rnd else 36, 640, 6)
	_lab(b, mission.kind, 25, AMB); _lab(b, mission.title, 60)
	for s in mission.brief: _lab(b, s, 26, Color(INK, 0.86), FM, 640)
	_lab(b, "Abends, tief stehende Sonne" if Game.is_gold(mission) else "Nachts, trocken" if mission.map in GameAssets.DRY else "Nachts, Regen", 24, AMB, FM)
	var far := Vector2(mission.spot[0] - mission.car[0], mission.spot[1] - mission.car[1]).length(); var wd: Array = mission.wind
	_lab(b, "Entfernung zum Ziel etwa %d m, Wind %d–%d m/s" % [snappedi(roundi(far), 10), wd[0], wd[1]], 25, INK, FM)
	if rnd:
		var r := HBoxContainer.new(); r.add_theme_constant_override("separation", 12); b.add_child(r)
		for i in 3: _btn(r, ["Leicht", "Normal", "Schwer"][i], func(): level = i; _save(); again.call(), level == i, 150)
	_lab(b, "Auftrag", 28, AMB)
	for s in Missions.goal_text(mission) + ["Abfahrt der Zielperson in etwa %d Minuten" % roundi(mission.depart / 60.0)]: _lab(b, s, 25, INK, FM, 640)
	var g := HBoxContainer.new(); g.add_theme_constant_override("separation", 14); b.add_child(g)
	_btn(g, "Ausrüstung", func(): _slot = "long"; armory(briefing), false, 240)
	_btn(g, "Ballistikrechner: " + ("An" if Sniper.computer else "Aus"), func(): Sniper.computer = not Sniper.computer; _save(); briefing(), false, 340)
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 14); b.add_child(h); _btn(h, "Los", play, true, 240); _btn(h, "Zurück", select_s, false, 200)
	if rnd: _btn(h, "Neu mischen", again, false, 220)
	# the picture to recognise the target by
	var c := _box(x + 730, 60, 300, 8); _lab(c, "Zielperson", 28, AMB); var vc := SubViewportContainer.new(); vc.stretch = true; vc.custom_minimum_size = Vector2(300, 420); vc.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.add_child(vc)
	var sv := SubViewport.new(); sv.own_world_3d = true; sv.msaa_3d = Viewport.MSAA_4X; vc.add_child(sv); var we := WorldEnvironment.new(); var en := Environment.new(); en.background_mode = Environment.BG_COLOR; en.background_color = Color(0.10, 0.115, 0.13); we.environment = en; sv.add_child(we)
	for a in [[-25, -35, 1.5], [10, 140, 0.8]]: var li := DirectionalLight3D.new(); li.rotation_degrees = Vector3(a[0], a[1], 0); li.light_energy = a[2]; sv.add_child(li)
	Game.load_tuning(); var m := Person.new(); sv.add_child(m); m.setup(mission.body); m.rotation.y = PI + 0.35
	for i in 40: m.apply(0.05)
	m.set_light(Vector3(0.5, 0.52, 0.55)); var cam := Camera3D.new(); cam.fov = 24; sv.add_child(cam); cam.look_at_from_position(Vector3(0, 1.4, 3.0), Vector3(0, 1.23, 0)); cam.current = true
	_lab(c, mission.look, 25, INK, FM, 300)
	if not Sniper.computer: _lab(c, _card_text(), 21, Color(INK, 0.75), FM, 300)
	var d := _box(x + 1070, 60, 380, 9); _lab(d, "So gehst du vor", 28, AMB)
	for s in ["Liegen im hohen Gras macht dich fast unsichtbar. Meide Lichtkegel, der gelbe Bogen zeigt Verdacht", ("Im Fernrohr zuerst messen (B), dann die Höhe am Turm einstellen (Bild auf / ab)" if _desk() else "Im Fernrohr zuerst MESSEN, dann die Höhe am Turm einstellen"), "Die Fahnen zeigen den Wind drüben: je waagrechter, desto stärker (ganz waagrecht ab 7 m/s)", "In den Wind vorhalten" + (": „Wind ~0,9 links“ heißt 0,9 Striche links zielen" if Sniper.computer else ""), "Auf eine Flaute warten, Luft anhalten, abdrücken", "Der Staub am Einschlag zeigt, wie du verbessern musst", "Wirst du entdeckt, flieht das Ziel zum Wagen"]: _lab(d, s, 23, INK, FM, 380)

## the war: orders, a sketch of the ground, and how to get through it
func _brief_war() -> void:
	_clear(); _shade(0.95, 0.78); var x := _left(); var rnd: bool = mission.id == "zufall_w"; var again := func(): mission = Missions.random_war(level); briefing()
	var b := _box(x, 40, 540, 9)
	_lab(b, mission.kind, 25, AMB); _lab(b, mission.title, 58 if F.get_string_size(mission.title, HORIZONTAL_ALIGNMENT_LEFT, -1, 58).x < 540.0 else 46)
	for s in mission.brief: _lab(b, s, 25, Color(INK, 0.86), FM, 540)
	_lab(b, "Früher Morgen, tief stehende Sonne, Dunst", 24, AMB, FM)
	if rnd:
		var r := HBoxContainer.new(); r.add_theme_constant_override("separation", 12); b.add_child(r)
		for i in 3: _btn(r, ["Leicht", "Normal", "Schwer"][i], func(): level = i; _save(); again.call(), level == i, 150)
	_btn(b, "Ausrüstung", func(): _slot = "war"; armory(briefing), false, 240).size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_lab(b, "%s, %s, %s, Laserzielgerät" % [Loadout.FULL[Loadout.kit.w_a], Loadout.FULL[Loadout.kit.w_b], Loadout.FULL[Loadout.kit.pistol]], 23, Color(INK, 0.62), FM, 540)
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 14); b.add_child(h); _btn(h, "Los", play, true, 180); _btn(h, "Zurück", select_w, false, 150)
	if rnd: _btn(h, "Neu mischen", again, false, 182)
	_sketch(Vector2(x + 572, 40), Vector2(310, 640), int(mission.war.from), int(mission.war.to))
	var c := _box(x + 916, 40, 516, 8); _lab(c, "Auftrag", 30, AMB)
	for s in Missions.goal_text(mission): _lab(c, s, 25, INK, FM, 516)
	var q := Control.new(); q.custom_minimum_size.y = 10; c.add_child(q); _lab(c, "So gehst du vor", 30, AMB)
	for s in ["Der Graben legt Dauerfeuer. Komm durch die Trichter, mit Rauch oder mit Artillerie heran.", "Scharfschützen blitzen beim Zielen auf. Siehst du das, sofort in Deckung.", "Laserzielgerät: den Laser drei Sekunden ruhig auf dem Ziel halten.", "Bleib 30 m vom Einschlag weg.", "Nachschub im genommenen Abschnitt: Munition und neue Platten. Dort stoßen auch frische Kräfte zu euch.", "Die Sanitäter kümmern sich um dich und jeden Verwundeten. Bist du schwer verwundet, bleib liegen: zweimal können sie dich retten.", "Befehl SPERRFEUER: schau auf die Stellung, dann hält der ganze Zug sie unten.", "Über gefallene Gegner gehen gibt Munition. Ihre Waffe nimmst du mit " + ("der Taste E." if _desk() else "der Aktionstaste."), "Schieß dicht an sie heran, dann bleiben sie unten."]: _lab(c, s, 24, Color(INK, 0.9), FM, 516)

## the five sectors from above, south at the bottom; lit is what this mission covers
const SECTORS := [["Wald", 205.0, 320.0], ["Graben", 140.0, 205.0], ["Stadtrand", 100.0, 140.0], ["Hauptstraße", 55.0, 100.0], ["Marktplatz", 0.0, 55.0]]
func _sketch(at: Vector2, size: Vector2, from: int, to: int) -> void:
	var mp := Control.new(); mp.position = at; mp.custom_minimum_size = size; mp.size = size; mp.mouse_filter = Control.MOUSE_FILTER_IGNORE; page.add_child(mp)
	mp.draw.connect(func():
		var W := size.x; var ky := size.y / 320.0
		var area := func(z0: float, z1: float, col: Color): mp.draw_rect(Rect2(0, z0 * ky, W, (z1 - z0) * ky), col)
		area.call(0.0, 140.0, Color(0.13, 0.14, 0.15)); area.call(140.0, 205.0, Color(0.17, 0.15, 0.10)); area.call(205.0, 320.0, Color(0.08, 0.13, 0.10))
		var r := RandomNumberGenerator.new(); r.seed = 7
		for i in 170: # wood
			var q := Vector2(8 + r.randf() * (W - 16), (210.0 + r.randf() * 106.0) * ky); var k := 5.0 + r.randf() * 3.0
			mp.draw_colored_polygon(PackedVector2Array([q + Vector2(0, -k), q + Vector2(k * 0.62, k * 0.6), q + Vector2(-k * 0.62, k * 0.6)]), Color(0.19, 0.31, 0.21))
		for i in 34: mp.draw_arc(Vector2(10 + r.randf() * (W - 20), (163.0 + r.randf() * 38.0) * ky), 2.5 + r.randf() * 4.0, 0, TAU, 14, Color(0.40, 0.35, 0.24), 1.6, true) # craters
		var line := PackedVector2Array(); for i in 17: line.append(Vector2(W * i / 16.0, (150.0 + (4.0 if i % 2 else -4.0)) * ky))
		mp.draw_polyline(line, Color(0.62, 0.52, 0.34), 5.0, true); mp.draw_polyline(line, Color(0.05, 0.04, 0.03), 2.0, true)
		for q in [[6, 114, 66, 20], [88, 108, 56, 18], [168, 118, 52, 18], [236, 106, 66, 26], [10, 84, 78, 22], [104, 70, 34, 24], [180, 74, 50, 26], [246, 64, 54, 34], [16, 56, 60, 22], [96, 98, 38, 12], [14, 8, 72, 34], [228, 6, 68, 36], [24, 46, 44, 7], [216, 46, 72, 12], [120, 4, 76, 16]]: mp.draw_rect(Rect2(q[0] / 310.0 * W, q[1] * ky, q[2] / 310.0 * W, q[3] * ky), Color(0.34, 0.36, 0.39))
		mp.draw_line(Vector2(W * 0.5, 45 * ky), Vector2(W * 0.5, 140 * ky), Color(0.21, 0.22, 0.23), 16.0) # main street
		mp.draw_rect(Rect2(W * 0.32, 22 * ky, W * 0.36, 26 * ky), Color(0.24, 0.24, 0.24))
		var fl := Vector2(W * 0.5, 40 * ky); mp.draw_line(fl, fl + Vector2(0, -30), INK, 2.0); mp.draw_colored_polygon(PackedVector2Array([fl + Vector2(1, -30), fl + Vector2(21, -25), fl + Vector2(1, -18)]), AMB)
		for i in SECTORS.size():
			var z0: float = SECTORS[i][1] * ky; var z1: float = SECTORS[i][2] * ky; var on := i >= from and i <= to
			if not on: mp.draw_rect(Rect2(0, z0, W, z1 - z0), Color(0.01, 0.015, 0.02, 0.55))
			if i > 0: mp.draw_dashed_line(Vector2(0, z1), Vector2(W, z1), Color(INK, 0.3), 1.5, 7.0)
			var cap := "%d  %s" % [i + 1, SECTORS[i][0]]; var tw := F.get_string_size(cap, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x; var o := Vector2(8, z0 + 6)
			mp.draw_rect(Rect2(o + Vector2(-4, -2), Vector2(tw + 10, 28)), Color(0.02, 0.03, 0.04, 0.78)); mp.draw_string(F, o + Vector2(0, 20), cap, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, AMB if on else Color(INK, 0.5))
		var top: float = SECTORS[to][1] * ky; var bot: float = SECTORS[from][2] * ky
		mp.draw_rect(Rect2(1.5, top + 1.5, W - 3, bot - top - 3), AMB, false, 3.0)
		var a := Vector2(W * 0.74, bot - 4); mp.draw_line(a, a + Vector2(0, -26), Color(0, 0, 0, 0.7), 10.0); mp.draw_line(a, a + Vector2(0, -26), AMB, 5.0)
		mp.draw_colored_polygon(PackedVector2Array([a + Vector2(0, -44), a + Vector2(13, -24), a + Vector2(-13, -24)]), AMB); mp.draw_string_outline(F, a + Vector2(18, -10), "Start", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, 6, Color(0, 0, 0, 0.8)); mp.draw_string(F, a + Vector2(18, -10), "Start", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, AMB))

## the turret settings of the chosen rifle, for those who count for themselves
func _card_text() -> String:
	Game.load_tuning(); Loadout.sniper = true; var w := Loadout.stats("rifle")
	var l := Sniper.card(w).map(func(q): return "%d m %s" % [q[0], ("%.1f" % q[1]).replace(".", ",")])
	return "Schusstafel, Höhe in mil:\n" + "   ".join(l.slice(0, 3)) + "\n" + "   ".join(l.slice(3))

func _slide(b: Node, lo: float, hi: float, v: float, text: Callable, set_: Callable) -> void:
	var l := _lab(b, text.call(v), 26, INK, FM); var s := HSlider.new(); s.min_value = lo; s.max_value = hi; s.step = 0.05; s.value = v; s.custom_minimum_size = Vector2(580, 50); s.value_changed.connect(func(x): set_.call(x); l.text = text.call(x)); b.add_child(s)

func _pick(b: Node, head: String, names: Array, cur: int, w: float, back: Callable, set_: Callable) -> void:
	_lab(b, head, 26, INK, FM); var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 10); b.add_child(h)
	for i in names.size(): _btn(h, names[i], func(): set_.call(i); _apply_quality(); _save(); options(back), cur == i, w)

func options(back: Callable) -> void:
	_clear(); _shade(0.94, 0.8); var x := _left(); var h := HBoxContainer.new(); h.position = Vector2(x, 36); h.add_theme_constant_override("separation", 40); page.add_child(h)
	_lab(h, "Einstellungen", 58); var ok := _btn(h, "Fertig", func(): _save(); back.call(), true, 170); ok.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if _desk(): _btn(h, "Tastatur", func(): _save(); keyboard(func(): options(back)), false, 200).size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var b := _box(x, 140, 600, 10); var pc := func(n: String) -> Callable: return func(v): return "%s %d %%" % [n, roundi(v * 100)]
	_slide(b, 0.7, 1.5, Game.pace, pc.call("Lauftempo"), func(v): Game.pace = v)
	_slide(b, 0.3, 2.5, Game.sens, pc.call("Umsehen: Empfindlichkeit"), func(v): Game.sens = v)
	_slide(b, 0.7, 2.2, GameAssets.bright, pc.call("Helligkeit"), func(v): GameAssets.set_bright(v))
	_slide(b, 0.0, 1.5, Sfx.voice_vol, pc.call("Stimmen: Lautstärke"), func(v): Sfx.voice_vol = v)
	var c := _box(x + 700, 140, 640, 10)
	_pick(c, "Gegner", ["Vorsichtig", "Realistisch", "Hart"], Game.foes, 190, back, func(i): Game.foes = i)
	_pick(c, "Grafik", ["Flüssig", "Ausgewogen", "Scharf"], quality, 190, back, func(i): quality = i)
	_pick(c, "Bilder pro Sekunde", ["30", "60", "90", "120"], fps, 140, back, func(i): fps = i)
	_pick(c, "Sichtbare Lichtkegel", ["Aus", "Einfach", "Voll"], Beams.level, 190, back, func(i): Beams.level = i)
	_pick(b, "Bewegungsunschärfe beim Rennen", ["Aus", "Leicht", "Stark"], roundi(Hud.blur), 190, back, func(i): Hud.blur = float(i))

## all keys (PC), reached from the options and the pause page
func keyboard(back: Callable) -> void:
	_clear(); _shade(0.97, 0.92); _esc = back; var x := _left(); var h := HBoxContainer.new(); h.position = Vector2(x, 36); h.add_theme_constant_override("separation", 40); page.add_child(h)
	_lab(h, "Tastatur", 58); _btn(h, "Zurück", back, true, 170).size_flags_vertical = Control.SIZE_SHRINK_CENTER
	for i in 2:
		var g := GridContainer.new(); g.columns = 2; g.position = Vector2(x + i * 700, 136); g.add_theme_constant_override("h_separation", 30); g.add_theme_constant_override("v_separation", 2); page.add_child(g)
		for q in Hud.KEYS[i]: _lab(g, q[0], 26, AMB); _lab(g, q[1], 26, INK, FM)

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
func resume() -> void:
	page.queue_free(); page = null; _esc = Callable(); get_tree().paused = false; if not game.hud.touch: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _pause_page() -> void:
	_clear(); _shade(0.9, 0.6); var b := _box(_left(), 130, 500); _lab(b, "Pause", 62)
	_btn(b, "Weiter", resume, true); _btn(b, "Einstellungen", func(): options(_pause_page)); if _desk(): _esc = resume; _btn(b, "Tastatur", func(): keyboard(_pause_page))
	if game.snipe and not Sniper.computer: _lab(b, _card_text(), 22, Color(INK, 0.8), FM, 500)
	_btn(b, "Einsatz neu starten", func(): get_tree().paused = false; play()); _btn(b, "Einsatz abbrechen", func(): get_tree().paused = false; game.queue_free(); game = null; Sfx.stop_loops(); _backdrop(); select())

func debrief(r: Dictionary) -> void:
	if r.has("city"): _town_back(r)
	elif r.won: best[mission.id] = mini(r.grade, best.get(mission.id, 9)); _save()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; Sfx.stop_loops(); Sfx.loop("rain", -16.0 if Game.rainy() else -80.0); _clear(); _shade(0.96, 0.8); var x := _left(); var b := _box(x, 80, 560, 10)
	_lab(b, "Einsatz erfolgreich" if r.won else "Einsatz gescheitert", 62, INK if r.won else Color(0.95, 0.42, 0.32))
	if r.won:
		_lab(b, "Note %d" % r.grade, 104, AMB); _lab(b, ["", "Sehr gut", "Gut", "Befriedigend", "Ausreichend", "Mangelhaft", ""][r.grade] + ", %d von 100 Punkten" % r.total, 28, Color(INK, 0.8), FM)
	else: _lab(b, r.why, 30, Color(INK, 0.85), FM, 540); _lab(b, "Was du seit der Abfahrt befreit hast, ist wieder verloren." if r.has("city") else "Es gibt keinen Kontrollpunkt. Der Einsatz beginnt von vorn.", 25, Color(INK, 0.65), FM, 540)
	var sp := Control.new(); sp.custom_minimum_size.y = 12; b.add_child(sp); var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 14); b.add_child(h); _btn(h, "Noch einmal", play, true, 250); _btn(h, "Einsätze", func(): game.queue_free(); game = null; _backdrop(); select(), false, 200)
	var g := GridContainer.new(); g.columns = 3; g.position = Vector2(x + 680, 96); g.add_theme_constant_override("h_separation", 34); g.add_theme_constant_override("v_separation", 10); page.add_child(g)
	var p: Dictionary = r.points; var rows: Array = _war_rows(r) if r.has("war") else [["Festgenommen", "%d von %d" % [r.arrests, r.enemies], p.arrests], ["Ausgeschaltet", str(r.kills), ""], ["Ziele", "%d von %d" % [r.goals.filter(func(q): return q[2]).size(), r.goals.size()], p.goals], ["Über Funk gemeldet", "%d von %d" % [r.reported, r.to_report], p.report], ["Waffen gesichert", "%d von %d" % [r.guns_safe, r.guns], p.guns], ["Team", ("vollzählig" if r.lost == 0 else "%d ausgefallen" % r.lost) if r.mates > 0 else "allein", p.team if p.team != 0 else ""], ["Eigener Zustand", "", p.self], ["Kein Alarm", "nein" if r.alarm else "ja", p.quiet], ["Unbewaffnete getroffen", str(r.bad), p.bad if r.bad else ""], ["Schüsse", str(r.shots), ""], ["Dauer", "%d:%02d" % [int(r.time) / 60, int(r.time) % 60], ""]]
	if r.has("sniper"): rows = [["Ziele", "%d von 3" % r.goals.filter(func(q): return q[2]).size(), p.goals], ["Schüsse bis zum Treffer", str(r.rounds) if r.goals[1][2] else "–", p.shot], ["Entfernung", "%d m" % r.range if r.range > 0 else "–", ""], ["Unentdeckt", "Nein" if r.seen else ("Bis zum Schuss" if r.chased else "Ja"), p.quiet], ["Wachen ausgeschaltet", str(r.others), p.only], ["Zustand", "Unverletzt" if p.self == 10 else "Getroffen", p.self], ["Zeit", "%d:%02d" % [int(r.time) / 60, int(r.time) % 60], ""]]
	if r.has("city"): rows = r.jobs.map(func(j): return [j[0], "war frei" if j[2] else {"done": "befreit", "lost": "verloren", "open": "offen"}[j[1]], ""]) + [["Aufträge", "%d erledigt" % r.won_jobs.size(), p.goals], ["Festgenommen", str(r.arrests), p.arrests], ["Ausgeschaltet", str(r.kills), ""], ["Über Funk gemeldet", "%d von %d" % [r.reported, r.to_report], p.report], ["Waffen gesichert", "%d von %d" % [r.guns_safe, r.guns], p.guns], ["Zustand", "", p.self], ["Dauer", "%d:%02d" % [int(r.time) / 60, int(r.time) % 60], ""]]
	for q in rows: _lab(g, q[0], 27, Color(INK, 0.7), FM); _lab(g, q[1], 27, INK, FM); _lab(g, ("%+d" % q[2]) if q[2] is int and r.won else "", 27, AMB)
## taken ground, the fallen and what the guns behind the lines did
func _war_rows(r: Dictionary) -> Array:
	var p: Dictionary = r.points
	var rows: Array = r.sectors.map(func(q): return [q[0], {"taken": "genommen", "lost": "verloren", "open": "offen"}.get(q[1], ""), ""])
	rows.append_array([["Abschnitte genommen", "%d von %d" % [r.sectors.filter(func(q): return q[1] == "taken").size(), r.sectors.size()], p.goals], ["Gegner ausgeschaltet", str(r.kills), ""], ["Feuerschläge", str(r.art), ""], ["Treffer durch Artillerie", str(r.art_kills), ""], ["Team", ("vollzählig" if r.get("lost", 0) == 0 else "%d ausgefallen" % r.lost) if r.mates > 0 else "allein", p.team if p.team != 0 else ""], ["Eigener Zustand", "", p.self], ["Dauer", "%d:%02d" % [int(r.time) / 60, int(r.time) % 60], p.quick]])
	if p.bad != 0: rows.append(["Abzüge", "", p.bad])
	return rows
## the freed houses stay free, the sixth one raises the stakes
func _town_back(r: Dictionary) -> void:
	if r.won:
		for k in r.won_jobs: if not town.done.has(k): town.done.append(k)
		if town.done.size() >= 6: town = {"stage": int(town.stage) + 1, "done": []}; r.full = true
	mission = Missions.city(level, town); _save()
func options_t() -> void: options(title)
func armory_w() -> void: _slot = "war"; armory(title)
func armory_t() -> void: _slot = "rifle"; armory(title)
func armory_l() -> void: _slot = "long"; armory(title)
func armory_c() -> void: _slot = "team"; armory(title)
func armory_g() -> void: _slot = "gear"; armory(title)
func armory_p() -> void: _slot = "pistol"; armory(title)
